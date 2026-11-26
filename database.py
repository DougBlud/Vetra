"""
database.py - Gerenciamento de Banco de Dados SQLite para o Sistema de Orçamentos Vetra.
Modelagem fiel à planilha do cliente ('Planilha sem título.ods'):
- Matriz de Materiais x Fornecedores (Técnia, Fedregoni, Arclad, Fasson, UPG, etc.)
- Escala de Custo de Máquina por Metragem (m²)
- Custos de Acabamentos (Laminação, Verniz, Hot Stamping) e Pré-Impressão
- CRUD de Vendedores e Histórico Completo de Orçamentos
Suporta concorrência multiusuário (modo WAL) para Windows Server em rede local.
"""

import sqlite3
import os
import sys
import json
import re
import logging
import atexit
from datetime import datetime

logger = logging.getLogger(__name__)

# Se empacotado como executável (.exe), armazena o banco na pasta do executável
if getattr(sys, "frozen", False):
    DB_DIR = os.path.dirname(sys.executable)
else:
    DB_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(DB_DIR, "vetra_orcamentos.db")


def checkpoint_db():
    """Força a sincronização completa do arquivo WAL para o arquivo de banco principal (.db)."""
    try:
        conn = sqlite3.connect(DB_PATH, timeout=30.0)
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
        conn.close()
    except Exception as e:
        logger.error(f"Erro no checkpoint do WAL: {e}")


# Registra o checkpoint automático ao encerrar o processo Python
atexit.register(checkpoint_db)


def safe_float(val, default=0.0):
    """Converte valor para float tratando vírgulas, espaços e nulos com segurança."""
    if val is None:
        return default
    try:
        s = str(val).strip().replace(",", ".")
        return float(s) if s else default
    except (ValueError, TypeError):
        return default


def get_connection():
    """Retorna uma conexão SQLite configurada para concorrência em rede (WAL)."""
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    # Habilitar WAL (Write-Ahead Logging) para permitir leituras e gravações concorrentes sem travamentos
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=30000;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


_db_initialized = False


def init_db(force=False):
    """Cria as tabelas necessárias e popula dados padrão da planilha se o banco for novo."""
    global _db_initialized
    if _db_initialized and not force:
        return

    conn = get_connection()
    cursor = conn.cursor()

    # 1. Tabela de Fornecedores
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fornecedores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            contato TEXT,
            telefone TEXT,
            email TEXT,
            observacoes TEXT,
            ativo INTEGER DEFAULT 1,
            ordem INTEGER DEFAULT 0,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # 2. Tabela de Materiais (Aba 'preço materia')
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS materiais (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            nome_amigavel TEXT,
            referencia TEXT,
            ativo INTEGER DEFAULT 1,
            observacoes TEXT,
            ordem INTEGER DEFAULT 0,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # 3. Tabela de Preços por Fornecedor (Matriz Material x Fornecedor)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS material_precos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_id INTEGER NOT NULL,
            fornecedor_id INTEGER NOT NULL,
            preco_m2 REAL NOT NULL DEFAULT 0.0,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (material_id) REFERENCES materiais(id) ON DELETE CASCADE,
            FOREIGN KEY (fornecedor_id) REFERENCES fornecedores(id) ON DELETE CASCADE,
            UNIQUE(material_id, fornecedor_id)
        );
    """)

    # 4. Tabela de Escala de Custo de Máquina e Acabamentos por Metragem (Volume m²)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS faixas_maquina (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ate_m2 REAL NOT NULL,
            custo_m2 REAL NOT NULL,
            valor_fixo_maquina REAL DEFAULT 0.0,
            custo_laminacao_m2 REAL DEFAULT 0.0,
            custo_verniz_m2 REAL DEFAULT 0.0,
            custo_hot_stamping_m2 REAL DEFAULT 0.0,
            custo_serigrafia_m2 REAL DEFAULT 0.0,
            descricao TEXT,
            ordem INTEGER DEFAULT 0
        );
    """)

    # 5. Tabela de Configurações e Parâmetros de Custo
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS configuracoes (
            chave TEXT PRIMARY KEY,
            valor TEXT NOT NULL,
            descricao TEXT
        );
    """)

    # 6. Tabela de Vendedores
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendedores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            email TEXT,
            telefone TEXT,
            senha TEXT DEFAULT '123456',
            ativo INTEGER DEFAULT 1,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # 7. Tabela de Orçamentos Salvos (Histórico Comercial Fiel à Planilha)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orcamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_os TEXT,
            numero_orcamento TEXT UNIQUE NOT NULL,
            data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            vendedor TEXT NOT NULL,
            cliente_nome TEXT NOT NULL,
            cliente_contato TEXT,
            cliente_telefone TEXT,
            cliente_telefone2 TEXT,
            descricao_produto TEXT NOT NULL,
            
            -- Parâmetros da Planilha
            material_id INTEGER,
            material_nome TEXT NOT NULL,
            tiragem INTEGER NOT NULL,
            altura_mm REAL NOT NULL,
            largura_mm REAL NOT NULL,
            folga_mm REAL DEFAULT 10.0,
            qtd_modelos INTEGER DEFAULT 1,
            pistas INTEGER DEFAULT 1,
            quantidade_por_rolo INTEGER DEFAULT 0,
            laminacao INTEGER DEFAULT 0,
            verniz INTEGER DEFAULT 0,
            hot_stamping INTEGER DEFAULT 0,
            serigrafia INTEGER DEFAULT 0,
            
            -- Resultados Calculados
            area_unitaria_m2 REAL NOT NULL,
            area_total_m2 REAL NOT NULL,
            custo_maquina_m2 REAL NOT NULL,
            custo_acabamentos_m2 REAL NOT NULL,
            custo_pre_impressao_total REAL NOT NULL,
            
            -- Área de Cobrança, Tributação, Comissão de Agência (CA) & Frete
            comissao_agencia REAL DEFAULT 0.0,
            valor_comissao_agencia REAL DEFAULT 0.0,
            estado_destino TEXT DEFAULT 'PR',
            aliquota_icms REAL DEFAULT 0.0,
            valor_icms REAL DEFAULT 0.0,
            valor_frete REAL DEFAULT 0.0,
            subtotal_produtos REAL DEFAULT 0.0,
            valor_fixo_maquina REAL DEFAULT 0.0,
            
            -- Fornecedor Recomendado / Cotação Recomendada
            fornecedor_vencedor TEXT NOT NULL,
            custo_material_m2_vencedor REAL NOT NULL,
            custo_total_m2_vencedor REAL NOT NULL,
            valor_total REAL NOT NULL,
            valor_por_rotulo REAL NOT NULL,
            
            -- Comparativo Completo de Todos os Fornecedores e Lista de Itens em JSON
            comparativo_json TEXT,
            itens_json TEXT,
            
            -- Status Comercial
            status TEXT DEFAULT 'Pendente',
            condicoes_pagamento TEXT DEFAULT '28 dias',
            prazo_entrega TEXT DEFAULT '5 a 7 dias úteis',
            observacoes TEXT,
            
            FOREIGN KEY (material_id) REFERENCES materiais(id) ON DELETE SET NULL
        );
    """)

    # 8. Tabela de Alíquotas de ICMS por Estado (Vendas Interestaduais)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS icms_estados (
            uf TEXT PRIMARY KEY,
            nome TEXT NOT NULL,
            aliquota REAL NOT NULL DEFAULT 7.0,
            ativo INTEGER DEFAULT 1
        );
    """)

    # 9. Tabela de Sessões Ativas (mantém logins e tokens de autenticação persistentes)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessoes (
            token TEXT PRIMARY KEY,
            perfil TEXT NOT NULL,
            usuario_id INTEGER,
            dados_json TEXT NOT NULL,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # 10. Tabela de Histórico de Alterações do Admin (Auditoria com Antes e Depois)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historico_alteracoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora TEXT NOT NULL,
            usuario TEXT DEFAULT 'Administrador',
            modulo TEXT NOT NULL,
            acao TEXT NOT NULL,
            item_modificado TEXT NOT NULL,
            valor_antes TEXT,
            valor_depois TEXT,
            detalhes TEXT
        );
    """)

    # Migrações caso as tabelas já existam no arquivo SQLite
    cursor.execute("PRAGMA table_info(faixas_maquina)")
    cols_faixas = [r["name"] for r in cursor.fetchall()]
    if "valor_fixo_maquina" not in cols_faixas:
        cursor.execute("ALTER TABLE faixas_maquina ADD COLUMN valor_fixo_maquina REAL DEFAULT 0.0")
    if "custo_laminacao_m2" not in cols_faixas:
        cursor.execute("ALTER TABLE faixas_maquina ADD COLUMN custo_laminacao_m2 REAL DEFAULT 0.0")
    if "custo_verniz_m2" not in cols_faixas:
        cursor.execute("ALTER TABLE faixas_maquina ADD COLUMN custo_verniz_m2 REAL DEFAULT 0.0")
    if "custo_hot_stamping_m2" not in cols_faixas:
        cursor.execute("ALTER TABLE faixas_maquina ADD COLUMN custo_hot_stamping_m2 REAL DEFAULT 0.0")
    if "custo_serigrafia_m2" not in cols_faixas:
        cursor.execute("ALTER TABLE faixas_maquina ADD COLUMN custo_serigrafia_m2 REAL DEFAULT 0.0")

    cursor.execute("PRAGMA table_info(orcamentos)")
    cols_orc = [r["name"] for r in cursor.fetchall()]
    if "valor_fixo_maquina" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN valor_fixo_maquina REAL DEFAULT 0.0")
    if "serigrafia" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN serigrafia INTEGER DEFAULT 0")
    if "cliente_contato" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN cliente_contato TEXT")
    if "cliente_telefone2" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN cliente_telefone2 TEXT")
    if "estado_destino" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN estado_destino TEXT DEFAULT 'PR'")
    if "aliquota_icms" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN aliquota_icms REAL DEFAULT 0.0")
    if "valor_icms" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN valor_icms REAL DEFAULT 0.0")
    if "valor_frete" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN valor_frete REAL DEFAULT 0.0")
    if "subtotal_produtos" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN subtotal_produtos REAL DEFAULT 0.0")
    if "pistas" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN pistas INTEGER DEFAULT 1")
    if "quantidade_por_rolo" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN quantidade_por_rolo INTEGER DEFAULT 0")
    if "comissao_agencia" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN comissao_agencia REAL DEFAULT 0.0")
    if "valor_comissao_agencia" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN valor_comissao_agencia REAL DEFAULT 0.0")
    if "itens_json" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN itens_json TEXT")

    # Migração: remover colunas aliquota_icms e aliquota_ipi da tabela materiais (valores com impostos inclusos)
    cursor.execute("PRAGMA table_info(materiais)")
    cols_mat = [r["name"] for r in cursor.fetchall()]
    if "aliquota_icms" in cols_mat:
        try:
            cursor.execute("ALTER TABLE materiais DROP COLUMN aliquota_icms")
        except Exception:
            pass
    if "aliquota_ipi" in cols_mat:
        try:
            cursor.execute("ALTER TABLE materiais DROP COLUMN aliquota_ipi")
        except Exception:
            pass
    if "ordem" not in cols_mat:
        try:
            cursor.execute("ALTER TABLE materiais ADD COLUMN ordem INTEGER DEFAULT 0")
        except Exception:
            pass
    cursor.execute("UPDATE materiais SET ordem = id WHERE ordem IS NULL")

    # Migração: adicionar coluna senha na tabela vendedores
    cursor.execute("PRAGMA table_info(vendedores)")
    cols_vend = [r["name"] for r in cursor.fetchall()]
    if "senha" not in cols_vend:
        cursor.execute("ALTER TABLE vendedores ADD COLUMN senha TEXT DEFAULT '123456'")
        cursor.execute("UPDATE vendedores SET senha = '123456' WHERE senha IS NULL OR senha = ''")

    # Migração: adicionar coluna numero_os na tabela orcamentos com preenchimento sequencial único
    cursor.execute("PRAGMA table_info(orcamentos)")
    cols_orc = [r["name"] for r in cursor.fetchall()]
    if "numero_os" not in cols_orc:
        cursor.execute("ALTER TABLE orcamentos ADD COLUMN numero_os TEXT")
        cursor.execute("SELECT id FROM orcamentos ORDER BY id ASC")
        rows_legados = cursor.fetchall()
        for idx, row_leg in enumerate(rows_legados, start=1):
            cod_os = f"OS-{idx:04d}"
            cursor.execute("UPDATE orcamentos SET numero_os = ? WHERE id = ?", (cod_os, row_leg["id"]))

    conn.commit()

    # Inserir dados padrão caso as tabelas estejam vazias
    _seed_default_data(conn)
    conn.close()
    _db_initialized = True


def _seed_default_data(conn):
    """Popula os materiais, fornecedores, preços e faixas fiéis à planilha."""
    cursor = conn.cursor()

    # 1. Fornecedores da Planilha
    cursor.execute("SELECT COUNT(*) FROM fornecedores")
    if cursor.fetchone()[0] == 0:
        fornecedores_iniciais = [
            ("Técnia", "Comercial Técnia", "(11) 3000-0001", "vendas@tecnia.com.br", "Fornecedor autoadesivos", 1),
            ("Fedregoni", "Representante Fedregoni", "(11) 3000-0002", "vendas@fedregoni.com", "Linha Fedregoni autoadesivos", 2),
            ("Arclad", "Comercial Arclad", "(41) 3000-0003", "vendas@arclad.com.br", "Linha Arclad autoadesivos", 3),
            ("Fasson", "Representante Avery Fasson", "(11) 3000-0004", "vendas@fasson.com", "Linha Fasson autoadesivos", 4),
            ("UPG", "Comercial UPG", "(11) 3000-0005", "vendas@upg.com.br", "Linha UPG autoadesivos", 5)
        ]
        cursor.executemany("""
            INSERT INTO fornecedores (nome, contato, telefone, email, observacoes, ordem)
            VALUES (?, ?, ?, ?, ?, ?)
        """, fornecedores_iniciais)
        conn.commit()

    # Mapeamento de Fornecedores por Nome
    cursor.execute("SELECT id, nome FROM fornecedores")
    f_map = {row["nome"]: row["id"] for row in cursor.fetchall()}

    # 2. Materiais Reais da Aba 'preço materia' com Preços por Fornecedor (R$/m²)
    cursor.execute("SELECT COUNT(*) FROM materiais")
    if cursor.fetchone()[0] == 0:
        # Lista dos materiais com seus preços para cada fornecedor (com impostos inclusos)
        materiais_dados = [
            {
                "nome": "Couche acrilico",
                "nome_amigavel": "Couchê Acrílico (Glassine 60g)",
                "referencia": "TECGLOSS COUCHE 80 / TA1 / GLASSINE 60G",
                "precos": {
                    "Técnia": 4.23,
                    "Fedregoni": 4.04,
                    "Arclad": 4.53,
                    "Fasson": 4.57,
                    "UPG": 3.70
                }
            },
            {
                "nome": "Couchê Borracha",
                "nome_amigavel": "Couchê Borracha Hotmelt",
                "referencia": "TECGLOSS COUCHE 80 / TH1 / GLASSINE 60G",
                "precos": {
                    "Técnia": 4.16,
                    "Fedregoni": 4.67,
                    "Arclad": 4.23,
                    "Fasson": 4.57,
                    "UPG": 0.00
                }
            },
            {
                "nome": "Couchê Hotmelt 23g",
                "nome_amigavel": "Couchê Hotmelt 23g/m²",
                "referencia": "TECGLOSS COUCHE 80 / TH2 / GLASSINE 60G",
                "precos": {
                    "Técnia": 2.70,
                    "Fedregoni": 3.1644,
                    "Arclad": 0.00,
                    "Fasson": 0.00,
                    "UPG": 0.00
                }
            },
            {
                "nome": "BOPP Branco Perolizado Acrilico",
                "nome_amigavel": "BOPP Branco Perolizado Acrílico 60µm",
                "referencia": "TECFILM BOPP BRANCO BRILHO 60 / TA1 / GLASSINE 60G",
                "precos": {
                    "Técnia": 5.44,
                    "Fedregoni": 4.77,
                    "Arclad": 5.25,
                    "Fasson": 6.72,
                    "UPG": 4.18
                }
            },
            {
                "nome": "BOPP Branco Perolizado Borracha",
                "nome_amigavel": "BOPP Branco Perolizado Borracha 54µm",
                "referencia": "TECFILM BRANCO FOSCO 54 / TH1 / GLASSINE 60G",
                "precos": {
                    "Técnia": 5.15,
                    "Fedregoni": 5.32,
                    "Arclad": 5.15,
                    "Fasson": 6.72,
                    "UPG": 0.00
                }
            },
            {
                "nome": "BOPP Branco Fosco Borracha",
                "nome_amigavel": "BOPP Branco Fosco Borracha 54µm",
                "referencia": "TECFILM BRANCO FOSCO 54 / TH3 / GLASSINE 60G",
                "precos": {
                    "Técnia": 6.41,
                    "Fedregoni": 6.24,
                    "Arclad": 5.34,
                    "Fasson": 6.72,
                    "UPG": 0.00
                }
            },
            {
                "nome": "BOPP Branco Fosco Acrilico",
                "nome_amigavel": "BOPP Branco Fosco Acrílico 75µm",
                "referencia": "TECMAX BOPP BRANCO FOSCO 75 / TA1 / GLASSINE 60G",
                "precos": {
                    "Técnia": 5.44,
                    "Fedregoni": 5.39,
                    "Arclad": 4.89,
                    "Fasson": 6.21,
                    "UPG": 0.00
                }
            },
            {
                "nome": "BOPP Transparente Acrilico Glassine",
                "nome_amigavel": "BOPP Transparente Acrílico Glassine 50µm",
                "referencia": "TECFILM BOPP TRANSPARENTE BRILHO 50 / TA1 / GLASSINE 60G",
                "precos": {
                    "Técnia": 5.51,
                    "Fedregoni": 5.80,
                    "Arclad": 5.00,
                    "Fasson": 7.45,
                    "UPG": 4.18
                }
            },
            {
                "nome": "BOPP Transparente Acrilico Poliester",
                "nome_amigavel": "BOPP Transparente Acrílico Poliéster 50µm",
                "referencia": "TECFILM BOPP TRANSPARENTE BRILHO 50 / TA1 / POLIESTER 30F",
                "precos": {
                    "Técnia": 7.21,
                    "Fedregoni": 0.00,
                    "Arclad": 0.00,
                    "Fasson": 0.00,
                    "UPG": 0.00
                }
            },
            {
                "nome": "BOPP Metalizado Acrilico",
                "nome_amigavel": "BOPP Metalizado Acrílico Prata 50µm",
                "referencia": "TECFILM BOPP METAL BRILHO 50 / TA1 / GLASSINE 60G",
                "precos": {
                    "Técnia": 6.22,
                    "Fedregoni": 5.76,
                    "Arclad": 6.04,
                    "Fasson": 7.76,
                    "UPG": 4.18
                }
            },
            {
                "nome": "BOPP Metaliado Borracha",
                "nome_amigavel": "BOPP Metalizado Borracha Prata 50µm",
                "referencia": "TECFILM BOPP METAL BRILHO 50 / TA1 / GLASSINE 60G",
                "precos": {
                    "Técnia": 0.00,
                    "Fedregoni": 5.88,
                    "Arclad": 5.34,
                    "Fasson": 0.00,
                    "UPG": 0.00
                }
            }
        ]

        for idx, item in enumerate(materiais_dados, start=1):
            cursor.execute("""
                INSERT INTO materiais (nome, nome_amigavel, referencia, ativo, observacoes, ordem)
                VALUES (?, ?, ?, 1, ?, ?)
                ON CONFLICT(nome) DO UPDATE SET
                    nome_amigavel = excluded.nome_amigavel,
                    referencia = excluded.referencia
            """, (item["nome"], item["nome_amigavel"], item["referencia"], "Material cadastrado", idx))
            cursor.execute("SELECT id FROM materiais WHERE nome = ?", (item["nome"],))
            mat_id = cursor.fetchone()["id"]

            for forn_nome, preco in item["precos"].items():
                if forn_nome in f_map:
                    forn_id = f_map[forn_nome]
                    cursor.execute("""
                        INSERT INTO material_precos (material_id, fornecedor_id, preco_m2)
                        VALUES (?, ?, ?)
                        ON CONFLICT(material_id, fornecedor_id) DO UPDATE SET
                            preco_m2 = excluded.preco_m2
                    """, (mat_id, forn_id, float(preco)))
        conn.commit()

    # 3. Tabela de Escala de Custo de Máquina e Acabamentos por Metragem (Volume m²)
    faixas_padrao = [
        (7.0, 68.00, 19.50, 2.01, 35.00, 2.01, "Até 7 m²", 1),
        (14.0, 47.50, 9.50, 2.02, 20.50, 2.02, "Até 14 m²", 2),
        (21.0, 39.80, 8.20, 2.03, 16.80, 2.03, "Até 21 m²", 3),
        (36.0, 28.50, 4.40, 2.04, 13.80, 2.04, "Até 36 m²", 4),
        (50.0, 25.00, 2.70, 2.05, 10.90, 2.05, "Até 50 m²", 5),
        (65.0, 22.50, 2.30, 2.05, 9.50, 2.05, "Até 65 m²", 6),
        (80.0, 20.00, 2.00, 2.05, 8.20, 2.05, "Até 80 m²", 7),
        (100.0, 18.20, 1.80, 2.05, 7.10, 2.05, "Até 100 m²", 8),
        (130.0, 16.50, 1.60, 2.05, 6.20, 2.05, "Até 130 m² ou superior", 9)
    ]

    cursor.execute("SELECT COUNT(*) FROM faixas_maquina")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO faixas_maquina (ate_m2, custo_m2, custo_laminacao_m2, custo_verniz_m2, custo_hot_stamping_m2, custo_serigrafia_m2, descricao, ordem)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, faixas_padrao)
        conn.commit()

    # Sanitizar quaisquer valores nulos em colunas numéricas de faixas (apenas se houver nulos)
    cursor.execute("""
        SELECT COUNT(*) FROM faixas_maquina 
        WHERE custo_laminacao_m2 IS NULL OR custo_verniz_m2 IS NULL 
           OR custo_hot_stamping_m2 IS NULL OR custo_serigrafia_m2 IS NULL
    """)
    if cursor.fetchone()[0] > 0:
        cursor.execute("UPDATE faixas_maquina SET custo_laminacao_m2 = 0.0 WHERE custo_laminacao_m2 IS NULL")
        cursor.execute("UPDATE faixas_maquina SET custo_verniz_m2 = 0.0 WHERE custo_verniz_m2 IS NULL")
        cursor.execute("UPDATE faixas_maquina SET custo_hot_stamping_m2 = 0.0 WHERE custo_hot_stamping_m2 IS NULL")
        cursor.execute("UPDATE faixas_maquina SET custo_serigrafia_m2 = 0.0 WHERE custo_serigrafia_m2 IS NULL")
        conn.commit()

    # 4. Configurações e Custos de Acabamentos / Serviços da Planilha
    configs_padrao = {
        "custo_laminacao_m2": ("1.60", "Custo padrão de Laminação por m² (R$)"),
        "custo_verniz_m2": ("2.05", "Custo padrão de Verniz por m² (R$)"),
        "custo_hot_stamping_m2": ("6.20", "Custo padrão de Hot Stamping por m² (R$)"),
        "custo_serigrafia_m2": ("2.05", "Custo padrão de Serigrafia por m² (R$)"),
        "custo_pre_impressao_modelo": ("10.00", "Custo de Pré-Impressão por Modelo/Arte (R$)"),
        "folga_padrao_mm": ("10.0", "Folga técnica padrão somada na altura e largura (mm)"),
        "senha_admin": ("admin123", "Senha para acesso ao painel de administração"),
        "limite_min_m2": ("5.0", "Limite mínimo de metragem total permitida (m²)"),
        "limite_max_m2": ("130.0", "Limite máximo de metragem da escala de preços (m²)")
    }

    for chave, (valor, desc) in configs_padrao.items():
        cursor.execute("SELECT valor FROM configuracoes WHERE chave = ?", (chave,))
        if not cursor.fetchone():
            cursor.execute("""
                INSERT INTO configuracoes (chave, valor, descricao)
                VALUES (?, ?, ?)
            """, (chave, valor, desc))

    conn.commit()

    # 5. Vendedores Padrão
    cursor.execute("SELECT COUNT(*) FROM vendedores")
    if cursor.fetchone()[0] == 0:
        vendedores_iniciais = [
            ("Vendedor Geral", "vendas@vetra.app", "(41) 99999-0001", "123456", 1),
            ("Comercial Interno", "comercial@vetra.app", "(41) 99999-0002", "123456", 1)
        ]
        cursor.executemany("""
            INSERT INTO vendedores (nome, email, telefone, senha, ativo)
            VALUES (?, ?, ?, ?, ?)
        """, vendedores_iniciais)
        conn.commit()
    else:
        cursor.execute("SELECT COUNT(*) FROM vendedores WHERE senha IS NULL OR senha = ''")
        if cursor.fetchone()[0] > 0:
            cursor.execute("UPDATE vendedores SET senha = '123456' WHERE senha IS NULL OR senha = ''")
            conn.commit()

    # 6. Alíquotas de ICMS por Estado (Vendas Interestaduais)
    cursor.execute("SELECT COUNT(*) FROM icms_estados")
    if cursor.fetchone()[0] == 0:
        estados_iniciais = [
            ("AC", "Acre", 7.0, 1),
            ("AL", "Alagoas", 7.0, 1),
            ("AP", "Amapá", 7.0, 1),
            ("AM", "Amazonas", 7.0, 1),
            ("BA", "Bahia", 7.0, 1),
            ("CE", "Ceará", 7.0, 1),
            ("DF", "Distrito Federal", 7.0, 1),
            ("ES", "Espírito Santo", 7.0, 1),
            ("GO", "Goiás", 7.0, 1),
            ("MA", "Maranhão", 7.0, 1),
            ("MT", "Mato Grosso", 7.0, 1),
            ("MS", "Mato Grosso do Sul", 7.0, 1),
            ("MG", "Minas Gerais", 12.0, 1),
            ("PA", "Pará", 7.0, 1),
            ("PB", "Paraíba", 7.0, 1),
            ("PR", "Paraná", 0.0, 1),
            ("PE", "Pernambuco", 7.0, 1),
            ("PI", "Piauí", 7.0, 1),
            ("RJ", "Rio de Janeiro", 12.0, 1),
            ("RN", "Rio Grande do Norte", 7.0, 1),
            ("RS", "Rio Grande do Sul", 12.0, 1),
            ("RO", "Rondônia", 7.0, 1),
            ("RR", "Roraima", 7.0, 1),
            ("SC", "Santa Catarina", 12.0, 1),
            ("SP", "São Paulo", 12.0, 1),
            ("SE", "Sergipe", 7.0, 1),
            ("TO", "Tocantins", 7.0, 1)
        ]
        cursor.executemany("""
            INSERT INTO icms_estados (uf, nome, aliquota, ativo)
            VALUES (?, ?, ?, ?)
        """, estados_iniciais)
        conn.commit()


def autenticar_usuario(usuario, senha):
    """
    Autentica um usuário no sistema (Administrador ou Vendedor).
    Retorna (sucesso: bool, perfil: str, dados_usuario: dict, mensagem_erro: str).
    """
    u_str = str(usuario or "").strip()
    s_str = str(senha or "").strip()

    if not u_str or not s_str:
        return False, None, None, "Usuário e senha são obrigatórios."

    # 1. Checagem de Administrador
    if u_str.lower() == "admin":
        configs = get_config_dict()
        senha_correta = str(configs.get("senha_admin", "admin123"))
        if s_str == senha_correta:
            return True, "admin", {
                "id": 0,
                "nome": "Administrador",
                "usuario": "admin",
                "perfil": "admin"
            }, None
        return False, None, None, "Senha de administrador incorreta."

    # 2. Checagem de Vendedor
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, nome, email, telefone, senha, ativo 
        FROM vendedores 
        WHERE LOWER(nome) = LOWER(?) OR LOWER(email) = LOWER(?)
    """, (u_str, u_str))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return False, None, None, "Vendedor não encontrado."

    if not row["ativo"]:
        return False, None, None, "Usuário inativo. Contate o administrador."

    senha_salva = str(row["senha"] or "123456").strip()
    if s_str != senha_salva:
        return False, None, None, "Senha incorreta."

    return True, "vendedor", {
        "id": row["id"],
        "nome": row["nome"],
        "email": row["email"],
        "telefone": row["telefone"],
        "usuario": row["nome"],
        "perfil": "vendedor"
    }, None


def alterar_senha_usuario(usuario_id, perfil, senha_antiga, nova_senha):
    """
    Altera a senha de um usuário autenticado (administrador ou vendedor).
    Valida a senha antiga antes de autorizar a troca.
    Retorna (sucesso: bool, mensagem: str).
    """
    s_antiga = str(senha_antiga or "").strip()
    s_nova = str(nova_senha or "").strip()

    if not s_antiga:
        return False, "Por favor, informe a senha antiga/atual."
    if not s_nova:
        return False, "Por favor, informe a nova senha."
    if len(s_nova) < 4:
        return False, "A nova senha deve possuir no mínimo 4 caracteres."

    if perfil == "admin":
        configs = get_config_dict()
        senha_correta = str(configs.get("senha_admin", "admin123")).strip()
        if s_antiga != senha_correta:
            return False, "Senha antiga de administrador incorreta."

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE configuracoes SET valor = ? WHERE chave = 'senha_admin'", (s_nova,))
        conn.commit()
        conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
        conn.close()
        return True, "Senha de administrador atualizada com sucesso!"

    elif perfil == "vendedor":
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, senha FROM vendedores WHERE id = ?", (usuario_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return False, "Vendedor não encontrado no sistema."

        senha_salva = str(row["senha"] or "123456").strip()
        if s_antiga != senha_salva:
            conn.close()
            return False, "Senha antiga incorreta."

        cursor.execute("UPDATE vendedores SET senha = ? WHERE id = ?", (s_nova, usuario_id))
        conn.commit()
        conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
        conn.close()
        return True, "Senha alterada com sucesso!"

    return False, "Perfil de usuário não reconhecido."


def get_config_dict():
    """Retorna todas as configurações como um dicionário chave -> valor float/str."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT chave, valor FROM configuracoes")
    rows = cursor.fetchall()
    conn.close()

    cfg = {}
    for r in rows:
        key = r["chave"]
        val = r["valor"]
        if key == "senha_admin":
            cfg[key] = str(val)
            continue
        try:
            if "." in val or val.isdigit():
                cfg[key] = float(val)
            else:
                cfg[key] = val
        except ValueError:
            cfg[key] = val
    return cfg


def update_config(chave, valor):
    """Atualiza uma configuração específica garantindo persistência imediata."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO configuracoes (chave, valor) VALUES (?, ?)
        ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor
    """, (chave, str(valor)))
    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    conn.close()


def get_faixas_maquina():
    """Retorna a lista de faixas de custo de máquina e acabamentos ordenadas por metragem."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM faixas_maquina ORDER BY ate_m2 ASC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_faixa_por_area(area_m2):
    """
    Localiza a faixa de custos (máquina e acabamentos) para a área total calculada:
    - Se a área for menor ou igual à faixa, retorna aquela faixa.
    - Se a área ultrapassar todas as faixas cadastradas, retorna a faixa de maior volume (menor custo).
    """
    faixas = get_faixas_maquina()
    if not faixas:
        return {
            "ate_m2": 101.0,
            "custo_m2": 16.50,
            "valor_fixo_maquina": 0.0,
            "custo_laminacao_m2": 1.60,
            "custo_verniz_m2": 2.05,
            "custo_hot_stamping_m2": 6.20,
            "custo_serigrafia_m2": 2.05,
            "descricao": "Até 101 m²"
        }

    area_val = safe_float(area_m2)
    for f in faixas:
        if area_val <= safe_float(f.get("ate_m2")):
            return f

    # Se a área for superior à última faixa (ex: > 101m²), usa a última faixa
    return faixas[-1]


def get_valor_fixo_maquina_por_area(area_m2):
    """Localiza o valor fixo de máquina (R$) para a faixa de metragem calculada."""
    faixa = get_faixa_por_area(area_m2)
    return safe_float(faixa.get("valor_fixo_maquina"), 0.0)


def get_custo_maquina_por_area(area_m2):
    """
    Localiza o custo de máquina (R$/m²) para a área total calculada:
    - Se a área for menor ou igual à faixa, retorna o custo daquela faixa.
    - Se a área ultrapassar todas as faixas cadastradas, retorna a faixa de maior volume (menor custo).
    """
    faixa = get_faixa_por_area(area_m2)
    return safe_float(faixa.get("custo_m2"), 16.50)


def get_custos_acabamentos_por_area(area_m2):
    """
    Localiza os custos unitários dos acabamentos (R$/m²) para a área total calculada.
    """
    faixa = get_faixa_por_area(area_m2)
    return {
        "custo_laminacao_m2": safe_float(faixa.get("custo_laminacao_m2"), 0.0),
        "custo_verniz_m2": safe_float(faixa.get("custo_verniz_m2"), 0.0),
        "custo_hot_stamping_m2": safe_float(faixa.get("custo_hot_stamping_m2"), 0.0),
        "custo_serigrafia_m2": safe_float(faixa.get("custo_serigrafia_m2"), 0.0)
    }


def get_limites_m2():
    """Retorna os limites comerciais de metragem (m²)."""
    cfg = get_config_dict()
    min_m2 = safe_float(cfg.get("limite_min_m2"), 5.0)
    max_m2 = safe_float(cfg.get("limite_max_m2"), 130.0)
    return {
        "min_m2": min_m2,
        "max_m2": max_m2,
        "limite_min_m2": min_m2,
        "limite_max_m2": max_m2
    }


def get_materiais_matriz():
    """
    Retorna os materiais estruturados como matriz com os preços de cada fornecedor.
    Útil para exibir tabelas completas tanto no frontend do vendedor quanto no admin.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Obter todos os fornecedores
    cursor.execute("SELECT * FROM fornecedores ORDER BY ordem ASC, nome ASC")
    fornecedores = [dict(f) for f in cursor.fetchall()]

    # Obter materiais ordenados pela sequência definida pelo administrador
    cursor.execute("SELECT id, nome, nome_amigavel, referencia, ativo, observacoes, ordem, criado_em FROM materiais ORDER BY ordem ASC, id ASC")
    materiais = [dict(m) for m in cursor.fetchall()]

    # Obter preços
    cursor.execute("SELECT material_id, fornecedor_id, preco_m2 FROM material_precos")
    precos_raw = cursor.fetchall()

    conn.close()

    precos_map = {}
    for p in precos_raw:
        m_id = p["material_id"]
        f_id = p["fornecedor_id"]
        if m_id not in precos_map:
            precos_map[m_id] = {}
        precos_map[m_id][f_id] = float(p["preco_m2"])

    resultado = []
    for m in materiais:
        m_id = m["id"]
        m_precos = precos_map.get(m_id, {})
        precos_lista = []
        for f in fornecedores:
            p_val = m_precos.get(f["id"], 0.0)
            precos_lista.append({
                "fornecedor_id": f["id"],
                "fornecedor_nome": f["nome"],
                "preco_m2": p_val
            })
        
        m_copia = dict(m)
        m_copia["precos"] = m_precos
        m_copia["precos_detalhados"] = precos_lista
        resultado.append(m_copia)

    return resultado, fornecedores


def reordenar_materiais(lista_ids):
    """
    Atualiza a sequência/ordem dos materiais com base na lista ordenada de IDs fornecida.
    Garante que os materiais fiquem sequenciados de 1 até N.
    """
    if not lista_ids or not isinstance(lista_ids, list):
        return False
    conn = get_connection()
    cursor = conn.cursor()
    for idx, mat_id in enumerate(lista_ids, start=1):
        cursor.execute("UPDATE materiais SET ordem = ? WHERE id = ?", (idx, int(mat_id)))
    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    conn.close()
    return True


def mover_material_ordem(material_id, direcao):
    """
    Move o material para cima ou para baixo na ordenação visual.
    direcao: 'cima' ou 'baixo'
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, ordem FROM materiais ORDER BY ordem ASC, id ASC")
    rows = cursor.fetchall()
    ids = [r["id"] for r in rows]

    mat_id_int = int(material_id)
    if mat_id_int not in ids:
        conn.close()
        return False

    idx = ids.index(mat_id_int)
    if direcao == "cima" and idx > 0:
        ids[idx], ids[idx - 1] = ids[idx - 1], ids[idx]
    elif direcao == "baixo" and idx < len(ids) - 1:
        ids[idx], ids[idx + 1] = ids[idx + 1], ids[idx]
    else:
        conn.close()
        return True  # Já está no topo ou na base

    for nova_ordem, m_id in enumerate(ids, start=1):
        cursor.execute("UPDATE materiais SET ordem = ? WHERE id = ?", (nova_ordem, m_id))

    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    conn.close()
    return True


def generate_os_number():
    """
    Gera um número de identificação sequencial único para a OS (ex: OS-0001, OS-0002).
    A sequência é estritamente única, contínua e compartilhada por todos os orçamentos
    gerados por todos os logins e vendedores.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT numero_os FROM orcamentos 
        WHERE numero_os IS NOT NULL AND numero_os != ''
    """)
    rows = cursor.fetchall()
    maior_num = 0
    for r in rows:
        val = str(r["numero_os"] or "").strip()
        nums = re.findall(r"\d+", val)
        if nums:
            try:
                n = int(nums[-1])
                if n > maior_num:
                    maior_num = n
            except Exception:
                pass

    if maior_num == 0:
        cursor.execute("SELECT MAX(id) AS max_id, COUNT(*) AS total FROM orcamentos")
        r_tot = cursor.fetchone()
        tot = (r_tot["max_id"] or r_tot["total"] or 0) if r_tot else 0
        maior_num = tot

    novo_num = maior_num + 1
    conn.close()
    return f"OS-{novo_num:04d}"


def generate_orcamento_number():
    """Gera um número sequencial único para o orçamento (ex: ORC-2026-0001)."""
    conn = get_connection()
    cursor = conn.cursor()
    ano_atual = datetime.now().year
    prefixo = f"ORC-{ano_atual}-"

    cursor.execute("""
        SELECT numero_orcamento FROM orcamentos 
        WHERE numero_orcamento LIKE ?
        ORDER BY id DESC LIMIT 1
    """, (f"{prefixo}%",))

    row = cursor.fetchone()
    conn.close()

    if row and row["numero_orcamento"]:
        try:
            ultimo_num = int(row["numero_orcamento"].split("-")[-1])
            novo_num = ultimo_num + 1
        except Exception:
            novo_num = 1
    else:
        novo_num = 1

    return f"{prefixo}{novo_num:04d}"


def get_icms_estados():
    """Retorna a lista de estados com as respectivas alíquotas de ICMS cadastradas."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT uf, nome, aliquota, ativo FROM icms_estados ORDER BY nome ASC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_aliquota_icms(uf):
    """Retorna a alíquota de ICMS para a UF informada (float)."""
    if not uf:
        return 0.0
    uf_clean = str(uf).strip().upper()
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT aliquota FROM icms_estados WHERE uf = ? AND ativo = 1", (uf_clean,))
        row = cursor.fetchone()
        conn.close()
        if row is not None:
            return float(row["aliquota"])
    except Exception:
        pass

    # Fallback seguro com as regras da legislação interestadual
    if uf_clean in ("MG", "RJ", "RS", "SC", "SP"):
        return 12.0
    elif uf_clean == "PR":
        return 0.0
    return 7.0


def update_icms_estado(uf, aliquota):
    """Atualiza a alíquota de ICMS de um estado."""
    uf_clean = str(uf).strip().upper()
    aliq_val = float(aliquota)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE icms_estados SET aliquota = ? WHERE uf = ?", (aliq_val, uf_clean))
    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    conn.close()
    return True


def salvar_sessao(token, perfil, dados_usuario):
    """Persiste a sessão de login no SQLite para sobreviver a reinicializações do servidor."""
    if not token:
        return
    conn = get_connection()
    cursor = conn.cursor()
    u_id = dados_usuario.get("id") if isinstance(dados_usuario, dict) else None
    dados_str = json.dumps(dados_usuario, ensure_ascii=False) if isinstance(dados_usuario, dict) else "{}"
    cursor.execute("""
        INSERT INTO sessoes (token, perfil, usuario_id, dados_json, atualizado_em)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(token) DO UPDATE SET
            perfil = excluded.perfil,
            usuario_id = excluded.usuario_id,
            dados_json = excluded.dados_json,
            atualizado_em = CURRENT_TIMESTAMP
    """, (token, perfil, u_id, dados_str))
    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    conn.close()


def remover_sessao(token):
    """Remove a sessão do SQLite ao fazer logout."""
    if not token:
        return
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sessoes WHERE token = ?", (token,))
    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    conn.close()


def carregar_sessoes_ativas():
    """Carrega todas as sessões ativas persistidas no SQLite."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT token, perfil, dados_json FROM sessoes")
    rows = cursor.fetchall()
    conn.close()
    sessoes = {}
    admins = set()
    for r in rows:
        t = r["token"]
        p = r["perfil"]
        try:
            d = json.loads(r["dados_json"])
        except Exception:
            d = {"perfil": p}
        sessoes[t] = d
        if p == "admin":
            admins.add(t)
    return sessoes, admins


def registrar_log_alteracao(modulo, acao, item_modificado, valor_antes, valor_depois, usuario="Administrador", detalhes=None):
    """Registra uma alteração realizada pelo Administrador com valores de Antes e Depois."""
    conn = get_connection()
    cursor = conn.cursor()
    data_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO historico_alteracoes (data_hora, usuario, modulo, acao, item_modificado, valor_antes, valor_depois, detalhes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data_str,
        str(usuario or "Administrador"),
        str(modulo or "Geral"),
        str(acao or "Alteração"),
        str(item_modificado or ""),
        str(valor_antes) if valor_antes is not None else "-",
        str(valor_depois) if valor_depois is not None else "-",
        str(detalhes) if detalhes is not None else None
    ))
    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    conn.close()


def get_historico_alteracoes(limite=500, modulo=None, busca=None):
    """Retorna os logs de alterações ordenados do mais recente para o mais antigo."""
    conn = get_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM historico_alteracoes WHERE 1=1"
    params = []

    if modulo and modulo.strip() and modulo.strip().lower() != "todos":
        query += " AND modulo = ?"
        params.append(modulo.strip())

    if busca and busca.strip():
        termo = f"%{busca.strip()}%"
        query += " AND (item_modificado LIKE ? OR valor_antes LIKE ? OR valor_depois LIKE ? OR usuario LIKE ? OR modulo LIKE ? OR acao LIKE ?)"
        params.extend([termo, termo, termo, termo, termo, termo])

    query += " ORDER BY id DESC LIMIT ?"
    params.append(int(limite))

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    resultado = []
    for r in rows:
        dt_raw = r["data_hora"] or ""
        dt_formatada = dt_raw
        try:
            if " " in dt_raw and "-" in dt_raw:
                dpart, tpart = dt_raw.split(" ", 1)
                y, m, d = dpart.split("-")
                dt_formatada = f"{d}/{m}/{y} {tpart}"
        except Exception:
            dt_formatada = dt_raw

        resultado.append({
            "id": r["id"],
            "data_hora": dt_formatada,
            "data_hora_iso": dt_raw,
            "usuario": r["usuario"],
            "modulo": r["modulo"],
            "acao": r["acao"],
            "item_modificado": r["item_modificado"],
            "valor_antes": r["valor_antes"],
            "valor_depois": r["valor_depois"],
            "detalhes": r["detalhes"]
        })
    return resultado


def limpar_historico_alteracoes():
    """Remove todos os logs de histórico."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM historico_alteracoes")
    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    conn.close()
    return True



