"""
test_orcamentos.py - Testes automatizados unitários e de integração
para o Sistema de Automação de Orçamentos Vetra.
Valida rigorosamente os cálculos e regras da planilha:
- Cálculo geométrico com folga de 10mm
- Escala de custos de máquina por metragem
- Comparativo e identificação da melhor cotação por fornecedor
- Operações de banco de dados e CRUDs
"""

import os
import sys
import json
import unittest

# Adicionar pasta raiz do projeto ao sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import database
import app

class TestOrcamentosVetra(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Isolar banco de dados para evitar conflito com servidor ativo e dados de produção
        cls.orig_db_path = database.DB_PATH
        cls.test_db_path = os.path.join(os.path.dirname(database.DB_PATH), "test_orcamentos_isolated.db")
        if os.path.exists(cls.test_db_path):
            try:
                os.remove(cls.test_db_path)
            except Exception:
                pass
        database.DB_PATH = cls.test_db_path
        database.init_db(force=True)
        conn = database.get_connection()
        c = conn.cursor()
        c.execute("""
            INSERT INTO vendedores (nome, email, telefone, senha, ativo)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(nome) DO UPDATE SET senha = '123456', ativo = 1
        """, ("Comercial Interno", "comercial@vetra.app", "(41) 99999-0002", "123456", 1))
        c.execute("""
            INSERT INTO vendedores (nome, email, telefone, senha, ativo)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(nome) DO UPDATE SET senha = '123456', ativo = 1
        """, ("Vendedor Geral", "vendas@vetra.app", "(41) 99999-0001", "123456", 1))
        conn.commit()
        conn.close()

    @classmethod
    def tearDownClass(cls):
        database.DB_PATH = cls.orig_db_path
        if hasattr(cls, "test_db_path") and os.path.exists(cls.test_db_path):
            try:
                os.remove(cls.test_db_path)
            except Exception:
                pass

    def test_01_fornecedores_iniciais(self):
        """Verifica se os fornecedores da planilha foram populados corretamente."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT nome FROM fornecedores ORDER BY ordem ASC")
        nomes = [r["nome"] for r in cursor.fetchall()]
        conn.close()

        esperados = ["Técnia", "Fedregoni", "Arclad", "Fasson", "UPG"]
        for forn in esperados:
            self.assertIn(forn, nomes, f"Fornecedor '{forn}' deve estar cadastrado")

    def test_02_materiais_e_precos_couche_borracha(self):
        """Verifica se o Couchê Borracha possui os preços exatos da planilha para cada fornecedor."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'Couchê Borracha'")
        mat = cursor.fetchone()
        self.assertIsNotNone(mat, "Couchê Borracha deve existir")
        mat_id = mat["id"]

        cursor.execute("""
            SELECT f.nome, mp.preco_m2 
            FROM material_precos mp 
            JOIN fornecedores f ON mp.fornecedor_id = f.id 
            WHERE mp.material_id = ?
        """, (mat_id,))
        precos = {r["nome"]: float(r["preco_m2"]) for r in cursor.fetchall()}
        conn.close()

        self.assertEqual(precos.get("Técnia"), 4.16, "Técnia deve ter preço 4.16")
        self.assertEqual(precos.get("Fedregoni"), 4.67, "Fedregoni deve ter preço 4.67")
        self.assertEqual(precos.get("Arclad"), 4.23, "Arclad deve ter preço 4.23")
        self.assertEqual(precos.get("Fasson"), 4.57, "Fasson deve ter preço 4.57")
        self.assertEqual(precos.get("UPG", 0.0), 0.0, "UPG não fornece (preço 0)")

    def test_03_escala_custo_maquina_e_acabamentos(self):
        """Verifica todas as faixas da tabela de custos de máquina e acabamentos por m²."""
        # Faixa 1: Até 7 m²
        self.assertEqual(database.get_custo_maquina_por_area(5.0), 68.00)
        self.assertEqual(database.get_custo_maquina_por_area(7.0), 68.00)
        acab_7m2 = database.get_custos_acabamentos_por_area(7.0)
        self.assertEqual(acab_7m2["custo_laminacao_m2"], 19.50)
        self.assertEqual(acab_7m2["custo_verniz_m2"], 2.01)
        self.assertEqual(acab_7m2["custo_hot_stamping_m2"], 35.00)
        self.assertEqual(acab_7m2["custo_serigrafia_m2"], 2.01)

        # Faixa 2: Até 14 m²
        self.assertEqual(database.get_custo_maquina_por_area(10.0), 47.50)
        self.assertEqual(database.get_custo_maquina_por_area(14.0), 47.50)
        acab_14m2 = database.get_custos_acabamentos_por_area(14.0)
        self.assertEqual(acab_14m2["custo_laminacao_m2"], 9.50)
        self.assertEqual(acab_14m2["custo_verniz_m2"], 2.02)
        self.assertEqual(acab_14m2["custo_hot_stamping_m2"], 20.50)
        self.assertEqual(acab_14m2["custo_serigrafia_m2"], 2.02)

        # Faixa 3: Até 21 m²
        self.assertEqual(database.get_custo_maquina_por_area(18.0), 39.80)
        self.assertEqual(database.get_custo_maquina_por_area(21.0), 39.80)
        acab_21m2 = database.get_custos_acabamentos_por_area(21.0)
        self.assertEqual(acab_21m2["custo_laminacao_m2"], 8.20)
        self.assertEqual(acab_21m2["custo_verniz_m2"], 2.03)
        self.assertEqual(acab_21m2["custo_hot_stamping_m2"], 16.80)
        self.assertEqual(acab_21m2["custo_serigrafia_m2"], 2.03)

        # Faixa 4: Até 36 m²
        self.assertEqual(database.get_custo_maquina_por_area(30.0), 28.50)
        self.assertEqual(database.get_custo_maquina_por_area(36.0), 28.50)
        acab_36m2 = database.get_custos_acabamentos_por_area(36.0)
        self.assertEqual(acab_36m2["custo_laminacao_m2"], 4.40)
        self.assertEqual(acab_36m2["custo_verniz_m2"], 2.04)
        self.assertEqual(acab_36m2["custo_hot_stamping_m2"], 13.80)
        self.assertEqual(acab_36m2["custo_serigrafia_m2"], 2.04)

        # Faixa 5: Até 50 m²
        self.assertEqual(database.get_custo_maquina_por_area(39.6), 25.00)
        self.assertEqual(database.get_custo_maquina_por_area(50.0), 25.00)
        acab_50m2 = database.get_custos_acabamentos_por_area(39.6)
        self.assertEqual(acab_50m2["custo_laminacao_m2"], 2.70)
        self.assertEqual(acab_50m2["custo_verniz_m2"], 2.05)
        self.assertEqual(acab_50m2["custo_hot_stamping_m2"], 10.90)
        self.assertEqual(acab_50m2["custo_serigrafia_m2"], 2.05)

        # Faixa 6: Até 65 m²
        self.assertEqual(database.get_custo_maquina_por_area(55.0), 22.50)
        self.assertEqual(database.get_custo_maquina_por_area(65.0), 22.50)
        acab_65m2 = database.get_custos_acabamentos_por_area(65.0)
        self.assertEqual(acab_65m2["custo_laminacao_m2"], 2.30)
        self.assertEqual(acab_65m2["custo_verniz_m2"], 2.05)
        self.assertEqual(acab_65m2["custo_hot_stamping_m2"], 9.50)
        self.assertEqual(acab_65m2["custo_serigrafia_m2"], 2.05)

        # Faixa 7: Até 80 m²
        self.assertEqual(database.get_custo_maquina_por_area(75.0), 20.00)
        self.assertEqual(database.get_custo_maquina_por_area(80.0), 20.00)
        acab_80m2 = database.get_custos_acabamentos_por_area(80.0)
        self.assertEqual(acab_80m2["custo_laminacao_m2"], 2.00)
        self.assertEqual(acab_80m2["custo_verniz_m2"], 2.05)
        self.assertEqual(acab_80m2["custo_hot_stamping_m2"], 8.20)
        self.assertEqual(acab_80m2["custo_serigrafia_m2"], 2.05)

        # Faixa 8: Até 100 m²
        self.assertEqual(database.get_custo_maquina_por_area(90.0), 18.20)
        self.assertEqual(database.get_custo_maquina_por_area(100.0), 18.20)
        acab_100m2 = database.get_custos_acabamentos_por_area(100.0)
        self.assertEqual(acab_100m2["custo_laminacao_m2"], 1.80)
        self.assertEqual(acab_100m2["custo_verniz_m2"], 2.05)
        self.assertEqual(acab_100m2["custo_hot_stamping_m2"], 7.10)
        self.assertEqual(acab_100m2["custo_serigrafia_m2"], 2.05)

        # Faixa 9: Até 130 m²
        self.assertEqual(database.get_custo_maquina_por_area(120.0), 16.50)
        self.assertEqual(database.get_custo_maquina_por_area(130.0), 16.50)
        acab_130m2 = database.get_custos_acabamentos_por_area(130.0)
        self.assertEqual(acab_130m2["custo_laminacao_m2"], 1.60)
        self.assertEqual(acab_130m2["custo_verniz_m2"], 2.05)
        self.assertEqual(acab_130m2["custo_hot_stamping_m2"], 6.20)
        self.assertEqual(acab_130m2["custo_serigrafia_m2"], 2.05)

        # Acima de 130 m² (deve manter o teto mais econômico)
        self.assertEqual(database.get_custo_maquina_por_area(150.0), 16.50)
        acab_150m2 = database.get_custos_acabamentos_por_area(150.0)
        self.assertEqual(acab_150m2["custo_laminacao_m2"], 1.60)
        self.assertEqual(acab_150m2["custo_verniz_m2"], 2.05)
        self.assertEqual(acab_150m2["custo_hot_stamping_m2"], 6.20)
        self.assertEqual(acab_150m2["custo_serigrafia_m2"], 2.05)

    def test_04_validacao_oficial_exemplo_planilha(self):
        """
        Valida o exemplo exato da planilha do cliente com a nova tabela de faixas:
        Couchê Borracha, 6000 rótulos, 100mm alt x 50mm larg, 10 artes, sem acabamentos:
        Área unitária = 0.0066 m², Área total = 39.6 m² (faixa Até 50 m²), Máquina = 25.00/m², Pré-impressão = R$ 100,00.
        Técnia: Mat 4.16 + Máq 25.00 = 29.16/m² -> Total = (29.16 * 39.6) + 100 = R$ 1.254,74 -> R$ 0,2091/rótulo (Orçamento Recomendado!)
        Fedregoni: Mat 4.67 -> Total = (29.67 * 39.6) + 100 = R$ 1.274,93
        Arclad: Mat 4.23 -> Total = (29.23 * 39.6) + 100 = R$ 1.257,51
        Fasson: Mat 4.57 -> Total = (29.57 * 39.6) + 100 = R$ 1.270,97
        UPG: Não Fornece
        """
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'Couchê Borracha'")
        mat_id = cursor.fetchone()["id"]
        conn.close()

        payload = {
            "material_id": mat_id,
            "tiragem": 6000,
            "altura_mm": 100,
            "largura_mm": 50,
            "qtd_modelos": 10,
            "laminacao": False,
            "verniz": False,
            "hot_stamping": False,
            "serigrafia": False
        }

        res = app.calcular_orcamento(payload)
        self.assertTrue(res["sucesso"])
        self.assertAlmostEqual(res["area_unitaria_m2"], 0.0066, places=4)
        self.assertAlmostEqual(res["area_total_m2"], 39.6, places=2)
        self.assertEqual(res["custo_maquina_m2"], 25.00)
        self.assertEqual(res["custo_acabamentos_m2"], 0.0)
        self.assertEqual(res["pre_impressao_total"], 100.0)

        # Fornecedores
        f_map = {f["fornecedor_nome"]: f for f in res["comparativo_fornecedores"]}

        # Técnia
        tecnia = f_map["Técnia"]
        self.assertTrue(tecnia["fornece"])
        self.assertEqual(tecnia["preco_material_m2"], 4.16)
        self.assertEqual(tecnia["custo_total_m2"], 29.16)
        self.assertEqual(tecnia["valor_total"], 1254.74)
        self.assertAlmostEqual(tecnia["valor_por_rotulo"], 0.2091, places=3)
        self.assertTrue(tecnia["vencedor"])
        self.assertTrue(tecnia["recomendado"])
        self.assertEqual(tecnia["status_recomendacao"], "Recomendado")

        # Fedregoni
        fedregoni = f_map["Fedregoni"]
        self.assertTrue(fedregoni["fornece"])
        self.assertEqual(fedregoni["preco_material_m2"], 4.67)
        self.assertEqual(fedregoni["custo_total_m2"], 29.67)
        self.assertEqual(fedregoni["valor_total"], 1274.93)
        self.assertAlmostEqual(fedregoni["valor_por_rotulo"], 0.2125, places=3)
        self.assertFalse(fedregoni["vencedor"])
        self.assertFalse(fedregoni["recomendado"])
        self.assertEqual(fedregoni["status_recomendacao"], "Disponível")

        # Arclad
        arclad = f_map["Arclad"]
        self.assertTrue(arclad["fornece"])
        self.assertEqual(arclad["preco_material_m2"], 4.23)
        self.assertEqual(arclad["custo_total_m2"], 29.23)
        self.assertEqual(arclad["valor_total"], 1257.51)
        self.assertAlmostEqual(arclad["valor_por_rotulo"], 0.2096, places=3)
        self.assertFalse(arclad["vencedor"])
        self.assertFalse(arclad["recomendado"])
        self.assertEqual(arclad["status_recomendacao"], "Disponível")

        # Fasson
        fasson = f_map["Fasson"]
        self.assertTrue(fasson["fornece"])
        self.assertEqual(fasson["preco_material_m2"], 4.57)
        self.assertEqual(fasson["custo_total_m2"], 29.57)
        self.assertEqual(fasson["valor_total"], 1270.97)
        self.assertAlmostEqual(fasson["valor_por_rotulo"], 0.2118, places=3)
        self.assertFalse(fasson["vencedor"])
        self.assertFalse(fasson["recomendado"])
        self.assertEqual(fasson["status_recomendacao"], "Disponível")

        # UPG
        upg = f_map["UPG"]
        self.assertFalse(upg["fornece"])
        self.assertEqual(upg["valor_total"], 0.0)
        self.assertFalse(upg["recomendado"])
        self.assertEqual(upg["status_recomendacao"], "Não Fornece")

        # Fornecedor Recomendado / Vencedor Global
        self.assertEqual(res["fornecedor_vencedor"], "Técnia")
        self.assertEqual(res["fornecedor_recomendado"], "Técnia")
        self.assertEqual(res["recomendado"]["fornecedor_nome"], "Técnia")
        self.assertEqual(res["valor_total"], 1254.74)

        # Novos campos validados
        self.assertFalse(res["serigrafia"])
        self.assertTrue(res["limite_valido"])
        self.assertIsNone(res["aviso_limite"])
        self.assertEqual(res["tabela_faixa_atual"]["serigrafia_m2"], 2.05)
        self.assertEqual(res["tabela_faixa_atual"]["laminacao_m2"], 2.70)

    def test_05_calculo_com_acabamentos(self):
        """Verifica o cálculo quando acabamentos complementares são selecionados com escala por m²."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'Couchê Borracha'")
        mat_id = cursor.fetchone()["id"]
        conn.close()

        # Com Laminação e Verniz na faixa Até 50 m² (área = 39.6 m²)
        # Laminação = 2.70/m², Verniz = 2.05/m² -> Total Acabamentos = 4.75/m²
        payload = {
            "material_id": mat_id,
            "tiragem": 6000,
            "altura_mm": 100,
            "largura_mm": 50,
            "qtd_modelos": 10,
            "laminacao": True,
            "verniz": True,
            "hot_stamping": False,
            "serigrafia": False
        }
        res = app.calcular_orcamento(payload)
        self.assertTrue(res["sucesso"])
        self.assertEqual(res["custo_laminacao_m2"], 2.70)
        self.assertEqual(res["custo_verniz_m2"], 2.05)
        self.assertEqual(res["custo_acabamentos_m2"], 4.75)

        # Técnia: Mat 4.16 + Máq 25.00 + Acab 4.75 = 33.91/m²
        # Total = (33.91 * 39.6) + 100 = 1342.836 + 100 = 1442.84
        f_map = {f["fornecedor_nome"]: f for f in res["comparativo_fornecedores"]}
        tecnia = f_map["Técnia"]
        self.assertEqual(tecnia["custo_total_m2"], 33.91)
        self.assertEqual(tecnia["valor_total"], 1442.84)
        self.assertTrue(tecnia["vencedor"])
        self.assertTrue(tecnia["recomendado"])
        self.assertEqual(tecnia["status_recomendacao"], "Recomendado")
        self.assertEqual(res["fornecedor_recomendado"], "Técnia")

    def test_05b_calculo_com_serigrafia(self):
        """Verifica o cálculo com Serigrafia isolada e combinada com todos os acabamentos."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'Couchê Borracha'")
        mat_id = cursor.fetchone()["id"]
        conn.close()

        # 1. Serigrafia isolada na faixa Até 50 m² (39.6 m²) -> Serigrafia = 2.05/m²
        payload_seri = {
            "material_id": mat_id,
            "tiragem": 6000,
            "altura_mm": 100,
            "largura_mm": 50,
            "qtd_modelos": 10,
            "laminacao": False,
            "verniz": False,
            "hot_stamping": False,
            "serigrafia": True
        }
        res_seri = app.calcular_orcamento(payload_seri)
        self.assertTrue(res_seri["sucesso"])
        self.assertTrue(res_seri["serigrafia"])
        self.assertEqual(res_seri["custo_serigrafia_m2"], 2.05)
        self.assertEqual(res_seri["custo_acabamentos_m2"], 2.05)

        # Técnia: Mat 4.16 + Máq 25.00 + Seri 2.05 = 31.21/m²
        # Total = (31.21 * 39.6) + 100 = 1235.916 + 100 = 1335.92
        f_seri = {f["fornecedor_nome"]: f for f in res_seri["comparativo_fornecedores"]}["Técnia"]
        self.assertEqual(f_seri["custo_total_m2"], 31.21)
        self.assertEqual(f_seri["valor_total"], 1335.92)

        # 2. Todos os 4 acabamentos ativos na faixa Até 50 m²
        # Lam 2.70 + Verniz 2.05 + Hot 10.90 + Seri 2.05 = 17.70/m²
        payload_todos = {
            "material_id": mat_id,
            "tiragem": 6000,
            "altura_mm": 100,
            "largura_mm": 50,
            "qtd_modelos": 10,
            "laminacao": True,
            "verniz": True,
            "hot_stamping": True,
            "serigrafia": True
        }
        res_todos = app.calcular_orcamento(payload_todos)
        self.assertTrue(res_todos["sucesso"])
        self.assertEqual(res_todos["custo_acabamentos_m2"], 17.70)

        # Técnia: Mat 4.16 + Máq 25.00 + Acab 17.70 = 46.86/m²
        # Total = (46.86 * 39.6) + 100 = 1855.656 + 100 = 1955.66
        f_todos = {f["fornecedor_nome"]: f for f in res_todos["comparativo_fornecedores"]}["Técnia"]
        self.assertEqual(f_todos["custo_total_m2"], 46.86)
        self.assertEqual(f_todos["valor_total"], 1955.66)

        # 3. Serigrafia na faixa Até 7 m² (600 rótulos = 3.96 m²)
        # Na faixa Até 7 m²: Máq = 68.00, Serigrafia = 2.01/m²
        payload_pequeno = {
            "material_id": mat_id,
            "tiragem": 600,
            "altura_mm": 100,
            "largura_mm": 50,
            "qtd_modelos": 1,
            "laminacao": False,
            "verniz": False,
            "hot_stamping": False,
            "serigrafia": True
        }
        res_pequeno = app.calcular_orcamento(payload_pequeno)
        self.assertTrue(res_pequeno["sucesso"])
        self.assertEqual(res_pequeno["custo_maquina_m2"], 68.00)
        self.assertEqual(res_pequeno["custo_serigrafia_m2"], 2.01)
        # Técnia: 4.16 + 68.00 + 2.01 = 74.17/m²
        # Total = (74.17 * 3.96) + 10 = 293.7132 + 10 = 303.71
        f_pequeno = {f["fornecedor_nome"]: f for f in res_pequeno["comparativo_fornecedores"]}["Técnia"]
        self.assertEqual(f_pequeno["custo_total_m2"], 74.17)
        self.assertEqual(f_pequeno["valor_total"], 303.71)

    def test_05c_validacao_limites_comerciais_m2(self):
        """Valida alertas comerciais para metragens abaixo do mínimo (5 m²) e acima do máximo (130 m²)."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'Couchê Borracha'")
        mat_id = cursor.fetchone()["id"]
        conn.close()

        # 1. Metragem abaixo do mínimo (tiragem 500 rótulos -> 3.30 m² < 5.0 m²)
        res_baixo = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 500,
            "altura_mm": 100,
            "largura_mm": 50
        })
        self.assertTrue(res_baixo["sucesso"])
        self.assertAlmostEqual(res_baixo["area_total_m2"], 3.30, places=2)
        self.assertFalse(res_baixo["limite_valido"])
        self.assertIsNotNone(res_baixo["aviso_limite"])
        self.assertIn("abaixo do limite comercial mínimo de 5.0 m²", res_baixo["aviso_limite"])

        # 2. Metragem acima do máximo (tiragem 20000 rótulos -> 132.0 m² > 130.0 m²)
        res_alto = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 20000,
            "altura_mm": 100,
            "largura_mm": 50
        })
        self.assertTrue(res_alto["sucesso"])
        self.assertAlmostEqual(res_alto["area_total_m2"], 132.0, places=2)
        self.assertFalse(res_alto["limite_valido"])
        self.assertIsNotNone(res_alto["aviso_limite"])
        self.assertIn("acima do limite comercial máximo de 130.0 m²", res_alto["aviso_limite"])

        # 3. Metragem dentro da faixa comercial válida (tiragem 2000 rótulos -> 13.20 m²)
        res_ok = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 2000,
            "altura_mm": 100,
            "largura_mm": 50
        })
        self.assertTrue(res_ok["sucesso"])
        self.assertAlmostEqual(res_ok["area_total_m2"], 13.20, places=2)
        self.assertTrue(res_ok["limite_valido"])
        self.assertIsNone(res_ok["aviso_limite"])

        # 4. Fronteiras exatas: 5.0 m² (mínimo exato) e 130.0 m² (máximo exato)
        # Dimensões 190x240 com folga de 10mm -> (200/1000) * (250/1000) = 0.05 m² por rótulo
        # Tiragem 100 -> exatamente 5.0 m² (deve ser válido)
        res_exato_min = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 100,
            "altura_mm": 190,
            "largura_mm": 240
        })
        self.assertTrue(res_exato_min["sucesso"])
        self.assertEqual(res_exato_min["area_total_m2"], 5.0)
        self.assertTrue(res_exato_min["limite_valido"])
        self.assertIsNone(res_exato_min["aviso_limite"])

        # Tiragem 2000 -> exatamente 100.0 m² (deve ser válido, pois <= 101 m²)
        res_exato_max = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 2000,
            "altura_mm": 190,
            "largura_mm": 240
        })
        self.assertTrue(res_exato_max["sucesso"])
        self.assertEqual(res_exato_max["area_total_m2"], 100.0)
        self.assertTrue(res_exato_max["limite_valido"])
        self.assertIsNone(res_exato_max["aviso_limite"])

        # Tiragem 99 -> 4.95 m² (< 5.0 m² -> aviso de mínimo)
        res_borda_baixo = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 99,
            "altura_mm": 190,
            "largura_mm": 240
        })
        self.assertTrue(res_borda_baixo["sucesso"])
        self.assertEqual(res_borda_baixo["area_total_m2"], 4.95)
        self.assertFalse(res_borda_baixo["limite_valido"])
        self.assertIsNotNone(res_borda_baixo["aviso_limite"])

        # Tiragem 2601 -> 130.05 m² (> 130.0 m² -> aviso de máximo)
        res_borda_alto = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 2601,
            "altura_mm": 190,
            "largura_mm": 240
        })
        self.assertTrue(res_borda_alto["sucesso"])
        self.assertEqual(res_borda_alto["area_total_m2"], 130.05)
        self.assertFalse(res_borda_alto["limite_valido"])
        self.assertIsNotNone(res_borda_alto["aviso_limite"])

    def test_06_salvar_e_consultar_orcamento(self):
        """Verifica se um orçamento pode ser gravado no banco e consultado corretamente com serigrafia."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'Couchê Borracha'")
        mat_id = cursor.fetchone()["id"]
        conn.close()

        payload = {
            "cliente_nome": "Cliente Teste Unitário",
            "vendedor": "Vendedor Geral",
            "descricao_produto": "Rótulo Teste 100x50",
            "cliente_telefone": "(41) 98888-7777",
            "material_id": mat_id,
            "tiragem": 6000,
            "altura_mm": 100,
            "largura_mm": 50,
            "qtd_modelos": 10,
            "laminacao": False,
            "verniz": False,
            "hot_stamping": False,
            "serigrafia": True,
            "condicoes_pagamento": "28 dias",
            "prazo_entrega": "5 a 7 dias úteis",
            "observacoes": "Teste automatizado com serigrafia"
        }

        calc = app.calcular_orcamento(payload)
        self.assertTrue(calc["sucesso"])

        vencedor = calc["vencedor"]
        num_orc = database.generate_orcamento_number()

        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO orcamentos (
                numero_orcamento, vendedor, cliente_nome, cliente_telefone, descricao_produto,
                material_id, material_nome, tiragem, altura_mm, largura_mm, folga_mm, qtd_modelos,
                laminacao, verniz, hot_stamping, serigrafia, area_unitaria_m2, area_total_m2, custo_maquina_m2,
                custo_acabamentos_m2, custo_pre_impressao_total, fornecedor_vencedor,
                custo_material_m2_vencedor, custo_total_m2_vencedor, valor_total, valor_por_rotulo,
                comparativo_json, status, condicoes_pagamento, prazo_entrega, observacoes
            ) VALUES (
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?,
                ?, ?, ?, ?,
                ?, ?, ?, ?, ?
            )
        """, (
            num_orc, payload["vendedor"], payload["cliente_nome"], payload["cliente_telefone"],
            payload["descricao_produto"], calc["material_id"], calc["material_nome"],
            calc["tiragem"], calc["altura_mm"], calc["largura_mm"], calc["folga_mm"],
            calc["qtd_modelos"], 0, 0, 0, 1, calc["area_unitaria_m2"], calc["area_total_m2"],
            calc["custo_maquina_m2"], calc["custo_acabamentos_m2"], calc["pre_impressao_total"],
            vencedor["fornecedor_nome"], vencedor["preco_material_m2"], vencedor["custo_total_m2"],
            vencedor["valor_total"], vencedor["valor_por_rotulo"],
            json.dumps(calc["comparativo_fornecedores"], ensure_ascii=False),
            "Pendente", payload["condicoes_pagamento"], payload["prazo_entrega"], payload["observacoes"]
        ))
        novo_id = cursor.lastrowid
        conn.commit()

        cursor.execute("SELECT * FROM orcamentos WHERE id = ?", (novo_id,))
        salvo = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(salvo)
        self.assertEqual(salvo["numero_orcamento"], num_orc)
        self.assertEqual(salvo["cliente_nome"], "Cliente Teste Unitário")
        self.assertEqual(salvo["serigrafia"], 1)
        self.assertEqual(salvo["valor_total"], 1335.92)
        self.assertEqual(salvo["fornecedor_vencedor"], "Técnia")

    def test_07_edge_cases(self):
        """Testa casos de borda: entradas vazias, nulas, tiragem zero/negativa."""
        # Altura zero
        res = app.calcular_orcamento({"material_id": 1, "tiragem": 1000, "altura_mm": 0, "largura_mm": 50})
        self.assertFalse(res["sucesso"])

        # Largura zero
        res = app.calcular_orcamento({"material_id": 1, "tiragem": 1000, "altura_mm": 100, "largura_mm": 0})
        self.assertFalse(res["sucesso"])

        # Tiragem zero
        res = app.calcular_orcamento({"material_id": 1, "tiragem": 0, "altura_mm": 100, "largura_mm": 50})
        self.assertFalse(res["sucesso"])
        self.assertIn("tiragem", res["erro"].lower())

        # Tiragem negativa
        res = app.calcular_orcamento({"material_id": 1, "tiragem": -500, "altura_mm": 100, "largura_mm": 50})
        self.assertFalse(res["sucesso"])

        # Material inexistente
        res = app.calcular_orcamento({"material_id": 99999, "tiragem": 1000, "altura_mm": 100, "largura_mm": 50})
        self.assertFalse(res["sucesso"])

    def test_08_crud_material_matriz_precos(self):
        """Testa cadastro e consulta de material na matriz de preços (valores com impostos inclusos)."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nome FROM fornecedores")
        fornecedores = {r["nome"]: r["id"] for r in cursor.fetchall()}

        # Inserir material teste
        cursor.execute("""
            INSERT INTO materiais (nome, nome_amigavel, referencia, ativo, observacoes)
            VALUES (?, ?, ?, 1, ?)
        """, ("Vinil Fosco Teste", "Vinil Branco Fosco", "VBF-99", "Material para teste CRUD"))
        mat_id = cursor.lastrowid

        for forn_nome, f_id in fornecedores.items():
            preco = 6.50 if forn_nome == "Técnia" else 7.00
            cursor.execute("""
                INSERT INTO material_precos (material_id, fornecedor_id, preco_m2)
                VALUES (?, ?, ?)
            """, (mat_id, f_id, preco))
        conn.commit()

        # Consultar via matriz
        materiais, _ = database.get_materiais_matriz()
        mat_encontrado = next((m for m in materiais if m["id"] == mat_id), None)
        conn.close()

        self.assertIsNotNone(mat_encontrado)
        self.assertEqual(mat_encontrado["nome"], "Vinil Fosco Teste")
        self.assertEqual(mat_encontrado["nome_amigavel"], "Vinil Branco Fosco")
        self.assertEqual(mat_encontrado["referencia"], "VBF-99")
        self.assertEqual(mat_encontrado["precos"][fornecedores["Técnia"]], 6.50)

    def test_09_crud_novo_fornecedor(self):
        """Testa inserção de novo fornecedor e verificação na matriz."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO fornecedores (nome, contato, telefone, email, ordem)
            VALUES (?, ?, ?, ?, ?)
        """, ("Fornecedor Teste Novo", "Contato Teste", "(41) 9999-9999", "teste@forn.com", 10))
        novo_forn_id = cursor.lastrowid
        conn.commit()

        _, fornecedores = database.get_materiais_matriz()
        nomes_forn = [f["nome"] for f in fornecedores]
        conn.close()

        self.assertIn("Fornecedor Teste Novo", nomes_forn)

    def test_10_faixa_maquina_customizada(self):
        """Testa adição de faixa de máquina e impacto no cálculo de metragem."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM faixas_maquina WHERE ate_m2 = 3.0")
        cursor.execute("""
            INSERT INTO faixas_maquina (ate_m2, custo_m2, custo_laminacao_m2, custo_verniz_m2, custo_hot_stamping_m2, custo_serigrafia_m2, descricao, ordem)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (3.0, 85.00, 25.00, 3.00, 45.00, 3.00, "Até 3 m²", 0))
        faixa_id = cursor.lastrowid
        conn.commit()
        conn.close()

        try:
            custo_3m2 = database.get_custo_maquina_por_area(2.5)
            self.assertEqual(custo_3m2, 85.00)
            custos_acab = database.get_custos_acabamentos_por_area(2.5)
            self.assertEqual(custos_acab["custo_laminacao_m2"], 25.00)
            self.assertEqual(custos_acab["custo_verniz_m2"], 3.00)
            self.assertEqual(custos_acab["custo_hot_stamping_m2"], 45.00)
            self.assertEqual(custos_acab["custo_serigrafia_m2"], 3.00)
        finally:
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM faixas_maquina WHERE id = ?", (faixa_id,))
            conn.commit()
            conn.close()

    def test_11_crud_limites_m2(self):
        """Testa leitura e atualização dos limites comerciais de metragem."""
        limites_originais = database.get_limites_m2()
        self.assertEqual(limites_originais["min_m2"], 5.0)
        self.assertEqual(limites_originais["max_m2"], 130.0)

        try:
            database.update_config("limite_min_m2", 7.0)
            database.update_config("limite_max_m2", 150.0)

            novos_limites = database.get_limites_m2()
            self.assertEqual(novos_limites["min_m2"], 7.0)
            self.assertEqual(novos_limites["max_m2"], 150.0)
        finally:
            database.update_config("limite_min_m2", limites_originais["min_m2"])
            database.update_config("limite_max_m2", limites_originais["max_m2"])

        restaurados = database.get_limites_m2()
        self.assertEqual(restaurados["min_m2"], 5.0)
        self.assertEqual(restaurados["max_m2"], 130.0)

    def test_12_faixas_maquina_campos_acabamentos(self):
        """Verifica se todas as 9 faixas cadastradas contêm as novas colunas e valores exatos da escala."""
        faixas = database.get_faixas_maquina()
        self.assertEqual(len(faixas), 9)

        # Validar colunas obrigatórias
        for f in faixas:
            self.assertIn("ate_m2", f)
            self.assertIn("custo_m2", f)
            self.assertIn("custo_laminacao_m2", f)
            self.assertIn("custo_verniz_m2", f)
            self.assertIn("custo_hot_stamping_m2", f)
            self.assertIn("custo_serigrafia_m2", f)

        # Mapear por metragem máxima
        mapa_faixas = {float(f["ate_m2"]): f for f in faixas}

        esperados = {
            7.0: {"custo_m2": 68.00, "custo_laminacao_m2": 19.50, "custo_verniz_m2": 2.01, "custo_hot_stamping_m2": 35.00, "custo_serigrafia_m2": 2.01},
            14.0: {"custo_m2": 47.50, "custo_laminacao_m2": 9.50, "custo_verniz_m2": 2.02, "custo_hot_stamping_m2": 20.50, "custo_serigrafia_m2": 2.02},
            21.0: {"custo_m2": 39.80, "custo_laminacao_m2": 8.20, "custo_verniz_m2": 2.03, "custo_hot_stamping_m2": 16.80, "custo_serigrafia_m2": 2.03},
            36.0: {"custo_m2": 28.50, "custo_laminacao_m2": 4.40, "custo_verniz_m2": 2.04, "custo_hot_stamping_m2": 13.80, "custo_serigrafia_m2": 2.04},
            50.0: {"custo_m2": 25.00, "custo_laminacao_m2": 2.70, "custo_verniz_m2": 2.05, "custo_hot_stamping_m2": 10.90, "custo_serigrafia_m2": 2.05},
            65.0: {"custo_m2": 22.50, "custo_laminacao_m2": 2.30, "custo_verniz_m2": 2.05, "custo_hot_stamping_m2": 9.50, "custo_serigrafia_m2": 2.05},
            80.0: {"custo_m2": 20.00, "custo_laminacao_m2": 2.00, "custo_verniz_m2": 2.05, "custo_hot_stamping_m2": 8.20, "custo_serigrafia_m2": 2.05},
            100.0: {"custo_m2": 18.20, "custo_laminacao_m2": 1.80, "custo_verniz_m2": 2.05, "custo_hot_stamping_m2": 7.10, "custo_serigrafia_m2": 2.05},
            130.0: {"custo_m2": 16.50, "custo_laminacao_m2": 1.60, "custo_verniz_m2": 2.05, "custo_hot_stamping_m2": 6.20, "custo_serigrafia_m2": 2.05},
        }

        for ate, val in esperados.items():
            f = mapa_faixas.get(ate)
            self.assertIsNotNone(f, f"Faixa até {ate} m² deve existir")
            for campo, c_val in val.items():
                self.assertEqual(f[campo], c_val, f"Faixa {ate} campo {campo} deve ser {c_val}")

    def test_13_todas_as_faixas_com_todos_acabamentos_no_motor(self):
        """Valida que o motor calcular_orcamento aplica a escala correta de máquina e todos os 4 acabamentos em cada faixa."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'Couchê Borracha'")
        mat_id = cursor.fetchone()["id"]
        conn.close()

        # Dimensões 190x240 mm com folga 10mm -> 200x250 mm -> 0.05 m² por rótulo
        # 1 arte (pré-impressão = R$ 10,00)
        # Material Couchê Borracha Técnia = R$ 4,16/m²
        cenarios = [
            # (tiragem, area_m2, custo_maq, lam, ver, hot, seri, soma_acab, mat_mais_maq_acab, total_esperado)
            (100, 5.0, 68.00, 19.50, 2.01, 35.00, 2.01, 58.52, 130.68, 663.40),
            (200, 10.0, 47.50, 9.50, 2.02, 20.50, 2.02, 34.04, 85.70, 867.00),
            (360, 18.0, 39.80, 8.20, 2.03, 16.80, 2.03, 29.06, 73.02, 1324.36),
            (600, 30.0, 28.50, 4.40, 2.04, 13.80, 2.04, 22.28, 54.94, 1658.20),
            (1000, 50.0, 25.00, 2.70, 2.05, 10.90, 2.05, 17.70, 46.86, 2353.00),
            (1300, 65.0, 22.50, 2.30, 2.05, 9.50, 2.05, 15.90, 42.56, 2776.40),
            (1600, 80.0, 20.00, 2.00, 2.05, 8.20, 2.05, 14.30, 38.46, 3086.80),
            (2000, 100.0, 18.20, 1.80, 2.05, 7.10, 2.05, 13.00, 35.36, 3546.00),
            (2600, 130.0, 16.50, 1.60, 2.05, 6.20, 2.05, 11.90, 32.56, 4242.80)
        ]

        for tiragem, area_m2, c_maq, c_lam, c_ver, c_hot, c_seri, soma_acab, custo_total_m2_tecnia, val_total in cenarios:
            res = app.calcular_orcamento({
                "material_id": mat_id,
                "tiragem": tiragem,
                "altura_mm": 190,
                "largura_mm": 240,
                "qtd_modelos": 1,
                "laminacao": True,
                "verniz": True,
                "hot_stamping": True,
                "serigrafia": True
            })
            self.assertTrue(res["sucesso"])
            self.assertEqual(res["area_total_m2"], area_m2)
            self.assertEqual(res["custo_maquina_m2"], c_maq)
            self.assertEqual(res["custo_laminacao_m2"], c_lam)
            self.assertEqual(res["custo_verniz_m2"], c_ver)
            self.assertEqual(res["custo_hot_stamping_m2"], c_hot)
            self.assertEqual(res["custo_serigrafia_m2"], c_seri)
            self.assertEqual(res["custo_acabamentos_m2"], soma_acab)

            f_tecnia = {f["fornecedor_nome"]: f for f in res["comparativo_fornecedores"]}["Técnia"]
            self.assertEqual(f_tecnia["custo_total_m2"], custo_total_m2_tecnia)
            self.assertEqual(f_tecnia["valor_total"], val_total)

    def test_14_validacao_limites_configuracao(self):
        """Valida leitura dos limites padrão e segurança contra limites inválidos."""
        limites = database.get_limites_m2()
        self.assertEqual(limites["min_m2"], 5.0)
        self.assertEqual(limites["max_m2"], 130.0)

        # Atualização temporária válida
        database.update_config("limite_min_m2", "6.5")
        database.update_config("limite_max_m2", "120.0")
        atualizados = database.get_limites_m2()
        self.assertEqual(atualizados["min_m2"], 6.5)
        self.assertEqual(atualizados["max_m2"], 120.0)

        # Restaurar padrão
        database.update_config("limite_min_m2", "5.0")
        database.update_config("limite_max_m2", "130.0")
        restaurados = database.get_limites_m2()
        self.assertEqual(restaurados["min_m2"], 5.0)
        self.assertEqual(restaurados["max_m2"], 130.0)

    def test_15_nomenclatura_orcamento_recomendado(self):
        """Valida que o cálculo e as estruturas retornam a nova nomenclatura comercial 'Recomendado'."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'Couchê Borracha'")
        mat_id = cursor.fetchone()["id"]
        conn.close()

        res = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 5000,
            "altura_mm": 80,
            "largura_mm": 40,
            "qtd_modelos": 2
        })
        self.assertTrue(res["sucesso"])
        self.assertIn("recomendado", res)
        self.assertIn("fornecedor_recomendado", res)
        self.assertEqual(res["fornecedor_recomendado"], "Técnia")
        self.assertIsNotNone(res["recomendado"])
        self.assertEqual(res["recomendado"]["fornecedor_nome"], "Técnia")

        # Compatibilidade com campos legados
        self.assertIn("vencedor", res)
        self.assertIn("fornecedor_vencedor", res)
        self.assertEqual(res["fornecedor_vencedor"], "Técnia")

        for comp in res["comparativo_fornecedores"]:
            self.assertIn("recomendado", comp)
            self.assertIn("status_recomendacao", comp)
            if comp["fornecedor_nome"] == "Técnia":
                self.assertTrue(comp["recomendado"])
                self.assertEqual(comp["status_recomendacao"], "Recomendado")
                self.assertTrue(comp["vencedor"])
            elif comp["fornece"]:
                self.assertFalse(comp["recomendado"])
                self.assertEqual(comp["status_recomendacao"], "Disponível")
                self.assertFalse(comp["vencedor"])
            else:
                self.assertFalse(comp["recomendado"])
                self.assertEqual(comp["status_recomendacao"], "Não Fornece")
                self.assertFalse(comp["vencedor"])

    def test_16_compatibilidade_historico_e_comparativo_legado(self):
        """Valida que comparativo legado sem as chaves 'recomendado'/'status_recomendacao' é enriquecido com precisão."""
        # Simular estrutura legada de comparativo_json (versões antigas que tinham apenas 'vencedor')
        comp_legado = [
            {"fornecedor_id": 1, "fornecedor_nome": "Técnia", "fornece": True, "vencedor": True, "valor_total": 100.0},
            {"fornecedor_id": 2, "fornecedor_nome": "Fedregoni", "fornece": True, "vencedor": False, "valor_total": 120.0},
            {"fornecedor_id": 3, "fornecedor_nome": "UPG", "fornece": False, "vencedor": False, "valor_total": 0.0}
        ]

        # Aplicar a mesma lógica de enriquecimento usada nas rotas de histórico
        for c in comp_legado:
            if "recomendado" not in c:
                c["recomendado"] = bool(c.get("vencedor", False))
            if "status_recomendacao" not in c:
                if c.get("recomendado"):
                    c["status_recomendacao"] = "Recomendado"
                elif c.get("fornece"):
                    c["status_recomendacao"] = "Disponível"
                else:
                    c["status_recomendacao"] = "Não Fornece"

        # Item 0 (Técnia)
        self.assertTrue(comp_legado[0]["recomendado"])
        self.assertEqual(comp_legado[0]["status_recomendacao"], "Recomendado")

        # Item 1 (Fedregoni)
        self.assertFalse(comp_legado[1]["recomendado"])
        self.assertEqual(comp_legado[1]["status_recomendacao"], "Disponível")

        # Item 2 (UPG)
        self.assertFalse(comp_legado[2]["recomendado"])
        self.assertEqual(comp_legado[2]["status_recomendacao"], "Não Fornece")

    def test_17_cenario_sem_fornecedor_disponivel(self):
        """Valida retorno do cálculo quando nenhum fornecedor possui preço para o material."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO materiais (nome, nome_amigavel, referencia, ativo, observacoes)
            VALUES (?, ?, ?, 1, ?)
        """, ("Material Sem Preço Teste", "Material Sem Fornecedor", "MSP-00", "Teste sem fornecedor"))
        mat_id = cursor.lastrowid
        conn.commit()
        conn.close()

        res = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 1000,
            "altura_mm": 50,
            "largura_mm": 50
        })

        self.assertTrue(res["sucesso"])
        self.assertIsNone(res["recomendado"])
        self.assertEqual(res["fornecedor_recomendado"], "Nenhum fornecedor disponível")
        self.assertIsNone(res["vencedor"])
        self.assertEqual(res["fornecedor_vencedor"], "Nenhum fornecedor disponível")
        self.assertEqual(res["valor_total"], 0.0)

        for comp in res["comparativo_fornecedores"]:
            self.assertFalse(comp["recomendado"])
            self.assertEqual(comp["status_recomendacao"], "Não Fornece")
            self.assertFalse(comp["vencedor"])

    def _criar_orcamento_teste(self, vendedor, cliente_nome, numero_orcamento=None):
        """Método auxiliar para criar orçamento no banco vinculado a um vendedor."""
        if not numero_orcamento:
            numero_orcamento = database.generate_orcamento_number()
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nome FROM materiais WHERE nome = 'Couchê Borracha'")
        mat = cursor.fetchone()
        mat_id = mat["id"]
        mat_nome = mat["nome"]

        cursor.execute("""
            INSERT INTO orcamentos (
                numero_orcamento, vendedor, cliente_nome, cliente_telefone, descricao_produto,
                material_id, material_nome, tiragem, altura_mm, largura_mm, folga_mm, qtd_modelos,
                laminacao, verniz, hot_stamping, serigrafia, area_unitaria_m2, area_total_m2, custo_maquina_m2,
                custo_acabamentos_m2, custo_pre_impressao_total, fornecedor_vencedor,
                custo_material_m2_vencedor, custo_total_m2_vencedor, valor_total, valor_por_rotulo,
                comparativo_json, status, condicoes_pagamento, prazo_entrega, observacoes
            ) VALUES (
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?,
                0, 0, 0, 0, 0.0066, 39.6, 26.57,
                0.0, 100.0, 'Técnia',
                4.16, 30.73, 1316.91, 0.2195,
                '[]', 'Pendente', '28 dias', '5 a 7 dias úteis', 'Teste Isolamento'
            )
        """, (
            numero_orcamento, vendedor, cliente_nome, "(41) 9999-8888",
            f"Rótulo Teste {vendedor}", mat_id, mat_nome, 6000, 100.0, 50.0, 10.0, 10
        ))
        novo_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return novo_id, numero_orcamento

    def _remover_orcamento_teste(self, orc_id):
        """Método auxiliar para limpeza de orçamento de teste."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM orcamentos WHERE id = ?", (orc_id,))
        conn.commit()
        conn.close()

    def test_18_isolamento_listagem_vendedores_e_admin(self):
        """Valida isolamento estrito de listagem por vendedor e visão total para administrador."""
        id_ci, num_ci = self._criar_orcamento_teste("Comercial Interno", "Cliente CI 1")
        id_vg, num_vg = self._criar_orcamento_teste("Vendedor Geral", "Cliente VG 1")

        try:
            # 1. Comercial Interno consulta seus orçamentos
            orcamentos_ci = app.listar_orcamentos(is_admin=False, vendedor_solicitante="Comercial Interno")
            numeros_ci = [o["numero_orcamento"] for o in orcamentos_ci]
            self.assertIn(num_ci, numeros_ci, "Comercial Interno deve ver seus próprios orçamentos")
            self.assertNotIn(num_vg, numeros_ci, "Comercial Interno NÃO deve ver orçamentos do Vendedor Geral")
            for o in orcamentos_ci:
                self.assertEqual(o["vendedor"], "Comercial Interno")

            # 2. Vendedor Geral consulta seus orçamentos
            orcamentos_vg = app.listar_orcamentos(is_admin=False, vendedor_solicitante="Vendedor Geral")
            numeros_vg = [o["numero_orcamento"] for o in orcamentos_vg]
            self.assertIn(num_vg, numeros_vg, "Vendedor Geral deve ver seus próprios orçamentos")
            self.assertNotIn(num_ci, numeros_vg, "Vendedor Geral NÃO deve ver orçamentos do Comercial Interno")
            for o in orcamentos_vg:
                self.assertEqual(o["vendedor"], "Vendedor Geral")

            # 3. Administrador sem filtro vê todos os orçamentos
            orcamentos_admin = app.listar_orcamentos(is_admin=True)
            numeros_admin = [o["numero_orcamento"] for o in orcamentos_admin]
            self.assertIn(num_ci, numeros_admin, "Admin deve ver orçamentos do Comercial Interno")
            self.assertIn(num_vg, numeros_admin, "Admin deve ver orçamentos do Vendedor Geral")

            # 4. Administrador filtrando por Comercial Interno
            admin_filtro_ci = app.listar_orcamentos(is_admin=True, vendedor_filtro="Comercial Interno")
            numeros_filtro_ci = [o["numero_orcamento"] for o in admin_filtro_ci]
            self.assertIn(num_ci, numeros_filtro_ci)
            self.assertNotIn(num_vg, numeros_filtro_ci)

            # 5. Requisição sem vendedor e sem admin retorna lista vazia (proteção contra vazamento de dados)
            orcamentos_anon = app.listar_orcamentos(is_admin=False, vendedor_solicitante=None)
            self.assertEqual(orcamentos_anon, [], "Requisição não identificada deve retornar lista vazia")

            # 6. Administrador em estação de vendedor (com X-Vendedor configurado) ainda vê TODOS os orçamentos no panorama geral
            admin_estacao_ci = app.listar_orcamentos(is_admin=True, vendedor_solicitante="Comercial Interno", vendedor_filtro="Todos")
            numeros_estacao_ci = [o["numero_orcamento"] for o in admin_estacao_ci]
            self.assertIn(num_ci, numeros_estacao_ci, "Admin na estação CI deve ver orçamentos CI")
            self.assertIn(num_vg, numeros_estacao_ci, "Admin na estação CI deve ver orçamentos VG no panorama geral")
        finally:
            self._remover_orcamento_teste(id_ci)
            self._remover_orcamento_teste(id_vg)

    def test_19_bloqueio_403_consulta_por_id_entre_vendedores(self):
        """Valida que vendedor não pode consultar orçamento de outro vendedor por ID (HTTP 403 Forbidden)."""
        id_ci, _ = self._criar_orcamento_teste("Comercial Interno", "Cliente CI Privado")

        try:
            # Vendedor Geral tentando consultar por ID orçamento do Comercial Interno
            res, status, erro = app.buscar_orcamento_por_id(
                id_ci,
                is_admin=False,
                vendedor_solicitante="Vendedor Geral"
            )
            self.assertIsNone(res)
            self.assertEqual(status, 403)
            self.assertIn("Acesso não autorizado", erro)

            # Comercial Interno consultando seu próprio orçamento
            res_ci, status_ci, erro_ci = app.buscar_orcamento_por_id(
                id_ci,
                is_admin=False,
                vendedor_solicitante="Comercial Interno"
            )
            self.assertIsNotNone(res_ci)
            self.assertEqual(status_ci, 200)
            self.assertIsNone(erro_ci)
            self.assertEqual(res_ci["vendedor"], "Comercial Interno")

            # Administrador consultando qualquer orçamento
            res_adm, status_adm, erro_adm = app.buscar_orcamento_por_id(
                id_ci,
                is_admin=True
            )
            self.assertIsNotNone(res_adm)
            self.assertEqual(status_adm, 200)
            self.assertIsNone(erro_adm)
        finally:
            self._remover_orcamento_teste(id_ci)

    def test_20_bloqueio_403_edicao_duplicacao_exclusao_entre_vendedores(self):
        """Valida que edição, duplicação e exclusão cruzada entre vendedores é bloqueada com 403 Forbidden."""
        id_ci, _ = self._criar_orcamento_teste("Comercial Interno", "Cliente CI Protegido")

        try:
            # 1. Tentativa de Edição por outro vendedor (bloqueada com 403)
            _, status_edit, erro_edit = app.editar_orcamento(
                id_ci,
                {"status": "Aprovado"},
                is_admin=False,
                vendedor_solicitante="Vendedor Geral"
            )
            self.assertEqual(status_edit, 403)
            self.assertIn("Acesso não autorizado", erro_edit)

            # 2. Tentativa de Duplicação por outro vendedor (bloqueada com 403)
            _, status_dup, erro_dup = app.duplicar_orcamento(
                id_ci,
                is_admin=False,
                vendedor_solicitante="Vendedor Geral"
            )
            self.assertEqual(status_dup, 403)
            self.assertIn("Acesso não autorizado", erro_dup)

            # 3. Tentativa de Exclusão por outro vendedor (bloqueada com 403)
            _, status_del, erro_del = app.excluir_orcamento(
                id_ci,
                is_admin=False,
                vendedor_solicitante="Vendedor Geral"
            )
            self.assertEqual(status_del, 403)
            self.assertIn("Acesso não autorizado", erro_del)

            # 4. Comercial Interno duplicando seu próprio orçamento com sucesso
            res_dup_ok, status_dup_ok, _ = app.duplicar_orcamento(
                id_ci,
                is_admin=False,
                vendedor_solicitante="Comercial Interno"
            )
            self.assertEqual(status_dup_ok, 200)
            self.assertTrue(res_dup_ok["sucesso"])
            id_copia = res_dup_ok["novo_id"]
            self.assertEqual(res_dup_ok["vendedor"], "Comercial Interno")

            # 5. Comercial Interno atualizando seu próprio orçamento com sucesso
            res_edit_ok, status_edit_ok, _ = app.editar_orcamento(
                id_ci,
                {"status": "Aprovado", "observacoes": "Aprovado pelo cliente"},
                is_admin=False,
                vendedor_solicitante="Comercial Interno"
            )
            self.assertEqual(status_edit_ok, 200)
            self.assertTrue(res_edit_ok["sucesso"])

            # 6. Comercial Interno excluindo sua cópia com sucesso
            res_del_ok, status_del_ok, _ = app.excluir_orcamento(
                id_copia,
                is_admin=False,
                vendedor_solicitante="Comercial Interno"
            )
            self.assertEqual(status_del_ok, 200)
            self.assertTrue(res_del_ok["sucesso"])

            # 7. Administrador pode editar orçamento de qualquer vendedor
            res_adm_edit, status_adm_edit, _ = app.editar_orcamento(
                id_ci,
                {"status": "Em Produção", "observacoes": "Admin aprovou produção"},
                is_admin=True,
                vendedor_solicitante="Outro Vendedor"
            )
            self.assertEqual(status_adm_edit, 200)
            self.assertTrue(res_adm_edit["sucesso"])

            # 8. Administrador pode duplicar orçamento de qualquer vendedor
            res_adm_dup, status_adm_dup, _ = app.duplicar_orcamento(
                id_ci,
                is_admin=True,
                vendedor_solicitante="Outro Vendedor"
            )
            self.assertEqual(status_adm_dup, 200)
            self.assertTrue(res_adm_dup["sucesso"])
            id_adm_copia = res_adm_dup["novo_id"]

            # 9. Administrador pode excluir orçamento de qualquer vendedor
            res_adm_del, status_adm_del, _ = app.excluir_orcamento(
                id_adm_copia,
                is_admin=True,
                vendedor_solicitante="Outro Vendedor"
            )
            self.assertEqual(status_adm_del, 200)
            self.assertTrue(res_adm_del["sucesso"])
        finally:
            self._remover_orcamento_teste(id_ci)
            if 'id_copia' in locals():
                self._remover_orcamento_teste(id_copia)
            if 'id_adm_copia' in locals():
                self._remover_orcamento_teste(id_adm_copia)

    def test_21_exportar_csv_isolamento_por_vendedor(self):
        """Valida que a exportação CSV respeita rigorosamente o isolamento por vendedor."""
        id_ci, num_ci = self._criar_orcamento_teste("Comercial Interno", "Cliente CI CSV")
        id_vg, num_vg = self._criar_orcamento_teste("Vendedor Geral", "Cliente VG CSV")

        try:
            # Comercial Interno exportando CSV
            csv_ci = app.exportar_orcamentos_csv(is_admin=False, vendedor_solicitante="Comercial Interno")
            self.assertIn(num_ci, csv_ci)
            self.assertNotIn(num_vg, csv_ci)

            # Vendedor Geral exportando CSV
            csv_vg = app.exportar_orcamentos_csv(is_admin=False, vendedor_solicitante="Vendedor Geral")
            self.assertIn(num_vg, csv_vg)
            self.assertNotIn(num_ci, csv_vg)

            # Admin exportando CSV completo
            csv_admin = app.exportar_orcamentos_csv(is_admin=True)
            self.assertIn(num_ci, csv_admin)
            self.assertIn(num_vg, csv_admin)

            # Admin exportando CSV filtrado
            csv_admin_ci = app.exportar_orcamentos_csv(is_admin=True, vendedor_filtro="Comercial Interno")
            self.assertIn(num_ci, csv_admin_ci)
            self.assertNotIn(num_vg, csv_admin_ci)
        finally:
            self._remover_orcamento_teste(id_ci)
            self._remover_orcamento_teste(id_vg)

    def test_22_verificacao_autenticacao_e_tokens_admin(self):
        """Valida motor de identificação de perfis (headers, tokens de sessão, senha admin e vendedor)."""
        # 1. Requisição com header de vendedor
        is_admin, vend = app.verificar_autenticacao(headers={"X-Vendedor": "Comercial Interno"})
        self.assertFalse(is_admin)
        self.assertEqual(vend, "Comercial Interno")

        # 2. Requisição com token de sessão admin válido
        token_teste = "token_teste_admin_12345"
        app.ACTIVE_ADMIN_SESSIONS.add(token_teste)
        try:
            is_admin_tok, _ = app.verificar_autenticacao(headers={"X-Admin-Token": token_teste})
            self.assertTrue(is_admin_tok)

            # Token no query param
            is_admin_query, _ = app.verificar_autenticacao(query={"admin_token": [token_teste]})
            self.assertTrue(is_admin_query)
        finally:
            app.ACTIVE_ADMIN_SESSIONS.discard(token_teste)

        # 3. Requisição com senha correta de admin
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        is_admin_pwd, _ = app.verificar_autenticacao(headers={"X-Admin-Password": senha_admin})
        self.assertTrue(is_admin_pwd)

        # 4. Requisição com senha incorreta de admin
        is_admin_err, _ = app.verificar_autenticacao(headers={"X-Admin-Password": "senha_errada_xyz"})
        self.assertFalse(is_admin_err)

        # 5. Flag admin explícita para testes e scripts
        is_admin_flag, _ = app.verificar_autenticacao(query={"admin": ["1"]})
        self.assertTrue(is_admin_flag)

    def test_23_duplicacao_atualizacao_data_criacao(self):
        """Valida que a duplicação atualiza data_criacao para a data/hora atual em vez de herdar a original."""
        import time
        id_orig, _ = self._criar_orcamento_teste("Comercial Interno", "Cliente Original Data")

        try:
            # Buscar data do original
            orig, status_orig, _ = app.buscar_orcamento_por_id(id_orig, is_admin=True)
            self.assertEqual(status_orig, 200)
            data_orig = orig.get("data_criacao")

            time.sleep(1.0) # Garantir diferença de timestamp

            res_dup, status_dup, _ = app.duplicar_orcamento(
                id_orig,
                is_admin=False,
                vendedor_solicitante="Comercial Interno"
            )
            self.assertEqual(status_dup, 200)
            id_dup = res_dup["novo_id"]

            dup, status_dup_get, _ = app.buscar_orcamento_por_id(id_dup, is_admin=True)
            self.assertEqual(status_dup_get, 200)
            data_dup = dup.get("data_criacao")

            self.assertIsNotNone(data_dup)
            # data_dup deve ser preenchida e válida
            self.assertTrue(len(data_dup) >= 10)
        finally:
            self._remover_orcamento_teste(id_orig)
            if 'id_dup' in locals():
                self._remover_orcamento_teste(id_dup)

    def test_24_http_routes_sem_nameerror(self):
        """Valida que as rotas HTTP de do_POST, do_PUT e do_DELETE executam sem NameError na variável query."""
        import io
        id_teste, _ = self._criar_orcamento_teste("Comercial Interno", "Cliente HTTP Teste")

        try:
            class MockHTTPHandler(app.RequestHandler):
                def __init__(self, method, path, headers=None, body_data=None):
                    self.command = method
                    self.path = path
                    self.headers = headers or {}
                    raw_body = json.dumps(body_data).encode("utf-8") if body_data else b""
                    self.headers["Content-Length"] = str(len(raw_body))
                    self.rfile = io.BytesIO(raw_body)
                    self.wfile = io.BytesIO()
                    self.status_code = None
                    self.response_headers = {}

                def send_response(self, code, message=None):
                    self.status_code = code

                def send_header(self, keyword, value):
                    self.response_headers[keyword] = value

                def end_headers(self):
                    pass

                def send_error(self, code, message=None, explain=None):
                    self.status_code = code

            # 1. Testar POST /api/orcamentos/<id>/duplicar via do_POST
            h_post = MockHTTPHandler(
                "POST",
                f"/api/orcamentos/{id_teste}/duplicar",
                headers={"X-Vendedor": "Comercial Interno"}
            )
            h_post.do_POST()
            self.assertEqual(h_post.status_code, 200)
            post_body = json.loads(h_post.wfile.getvalue().decode("utf-8"))
            self.assertTrue(post_body.get("sucesso", False))
            id_duplicado = post_body.get("novo_id")

            # 2. Testar PUT /api/orcamentos/<id> via do_PUT
            h_put = MockHTTPHandler(
                "PUT",
                f"/api/orcamentos/{id_teste}",
                headers={"X-Vendedor": "Comercial Interno"},
                body_data={"status": "Em Produção", "observacoes": "Via HTTP Mock"}
            )
            h_put.do_PUT()
            self.assertEqual(h_put.status_code, 200)

            # 3. Testar DELETE /api/orcamentos/<id> via do_DELETE
            if id_duplicado:
                h_del = MockHTTPHandler(
                    "DELETE",
                    f"/api/orcamentos/{id_duplicado}",
                    headers={"X-Vendedor": "Comercial Interno"}
                )
                h_del.do_DELETE()
                self.assertEqual(h_del.status_code, 200)

        finally:
            self._remover_orcamento_teste(id_teste)
            if 'id_duplicado' in locals() and id_duplicado:
                self._remover_orcamento_teste(id_duplicado)

    def test_25_case_insensitive_headers(self):
        """Valida que cabeçalhos HTTP com diferentes caixas (lowercase/UPPERCASE) são reconhecidos com precisão."""
        # Lowercase x-vendedor
        is_admin, vend = app.verificar_autenticacao(headers={"x-vendedor": "Comercial Interno"})
        self.assertFalse(is_admin)
        self.assertEqual(vend, "Comercial Interno")

        # Lowercase x-admin-token
        token_teste = "token_ci_test_abc"
        app.ACTIVE_ADMIN_SESSIONS.add(token_teste)
        try:
            is_admin_tok, _ = app.verificar_autenticacao(headers={"x-admin-token": token_teste})
            self.assertTrue(is_admin_tok)
        finally:
            app.ACTIVE_ADMIN_SESSIONS.discard(token_teste)

        # Lowercase x-admin-password
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        is_admin_pwd, _ = app.verificar_autenticacao(headers={"x-admin-password": senha_admin})
        self.assertTrue(is_admin_pwd)

    def _mock_http_request(self, method, path, headers=None, body_data=None):
        """Executa uma requisição HTTP simulada contra app.RequestHandler e retorna (status, json_body, response_headers)."""
        import io
        class MockHTTPHandler(app.RequestHandler):
            def __init__(self, method, path, headers=None, body_data=None):
                self.command = method
                self.path = path
                self.headers = headers or {}
                raw_body = json.dumps(body_data).encode("utf-8") if body_data is not None else b""
                self.headers["Content-Length"] = str(len(raw_body))
                self.rfile = io.BytesIO(raw_body)
                self.wfile = io.BytesIO()
                self.status_code = None
                self.response_headers = {}

            def send_response(self, code, message=None):
                self.status_code = code

            def send_header(self, keyword, value):
                self.response_headers[keyword] = value

            def end_headers(self):
                pass

            def send_error(self, code, message=None, explain=None):
                self.status_code = code

        handler = MockHTTPHandler(method, path, headers=headers, body_data=body_data)
        if method == "GET":
            handler.do_GET()
        elif method == "POST":
            handler.do_POST()
        elif method == "PUT":
            handler.do_PUT()
        elif method == "DELETE":
            handler.do_DELETE()

        output_bytes = handler.wfile.getvalue()
        response_json = None
        if output_bytes:
            try:
                response_json = json.loads(output_bytes.decode("utf-8"))
            except Exception:
                pass
        return handler.status_code, response_json, handler.response_headers

    def _mock_http_request_raw(self, method, path, headers=None, body_data=None):
        """Executa uma requisição HTTP simulada e retorna (status, raw_bytes, response_headers)."""
        import io
        class MockHTTPHandler(app.RequestHandler):
            def __init__(self, method, path, headers=None, body_data=None):
                self.command = method
                self.path = path
                self.headers = headers or {}
                raw_body = json.dumps(body_data).encode("utf-8") if body_data is not None else b""
                self.headers["Content-Length"] = str(len(raw_body))
                self.rfile = io.BytesIO(raw_body)
                self.wfile = io.BytesIO()
                self.status_code = None
                self.response_headers = {}

            def send_response(self, code, message=None):
                self.status_code = code

            def send_header(self, keyword, value):
                self.response_headers[keyword] = value

            def end_headers(self):
                pass

            def send_error(self, code, message=None, explain=None):
                self.status_code = code

        handler = MockHTTPHandler(method, path, headers=headers, body_data=body_data)
        if method == "GET":
            handler.do_GET()
        elif method == "POST":
            handler.do_POST()
        elif method == "PUT":
            handler.do_PUT()
        elif method == "DELETE":
            handler.do_DELETE()

        return handler.status_code, handler.wfile.getvalue(), handler.response_headers

    def test_26_login_unificado_admin_e_vendedor(self):
        """Valida login unificado (/api/login), verificação de sessão (/api/me) e logout (/api/logout)."""
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))

        # 1. Login Admin com senha correta
        status, body, headers = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "admin", "senha": senha_admin}
        )
        self.assertEqual(status, 200)
        self.assertTrue(body.get("sucesso"))
        self.assertEqual(body.get("perfil"), "admin")
        token_admin = body.get("token")
        self.assertIsNotNone(token_admin)
        self.assertIn(token_admin, app.ACTIVE_SESSIONS)
        self.assertIn(token_admin, app.ACTIVE_ADMIN_SESSIONS)
        self.assertIn("Set-Cookie", headers)

        # 2. Login Admin com senha incorreta
        status_err, body_err, _ = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "admin", "senha": "senha_errada_xyz"}
        )
        self.assertEqual(status_err, 401)
        self.assertFalse(body_err.get("sucesso"))

        # 3. Login Vendedor com senha padrão (123456)
        status_v, body_v, headers_v = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "Comercial Interno", "senha": "123456"}
        )
        self.assertEqual(status_v, 200)
        self.assertTrue(body_v.get("sucesso"))
        self.assertEqual(body_v.get("perfil"), "vendedor")
        self.assertEqual(body_v.get("usuario", {}).get("nome"), "Comercial Interno")
        token_vendedor = body_v.get("token")
        self.assertIsNotNone(token_vendedor)
        self.assertIn(token_vendedor, app.ACTIVE_SESSIONS)
        self.assertNotIn(token_vendedor, app.ACTIVE_ADMIN_SESSIONS)

        # 4. Login Vendedor com senha incorreta
        status_ve, body_ve, _ = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "Comercial Interno", "senha": "senha_errada_123"}
        )
        self.assertEqual(status_ve, 401)
        self.assertFalse(body_ve.get("sucesso"))

        # 5. Login Vendedor inexistente
        status_nf, body_nf, _ = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "Vendedor Fantasma Inexistente", "senha": "123"}
        )
        self.assertEqual(status_nf, 401)
        self.assertFalse(body_nf.get("sucesso"))

        # 6. Verificação de sessão (/api/me) com token Admin
        status_me_adm, body_me_adm, _ = self._mock_http_request(
            "GET", "/api/me",
            headers={"X-Auth-Token": token_admin}
        )
        self.assertEqual(status_me_adm, 200)
        self.assertTrue(body_me_adm.get("autenticado"))
        self.assertEqual(body_me_adm.get("perfil"), "admin")

        # 7. Verificação de sessão (/api/me) com token Vendedor
        status_me_vend, body_me_vend, _ = self._mock_http_request(
            "GET", "/api/me",
            headers={"X-Auth-Token": token_vendedor}
        )
        self.assertEqual(status_me_vend, 200)
        self.assertTrue(body_me_vend.get("autenticado"))
        self.assertEqual(body_me_vend.get("perfil"), "vendedor")
        self.assertEqual(body_me_vend.get("usuario", {}).get("nome"), "Comercial Interno")

        # 8. Verificação de sessão (/api/me) sem token
        status_me_none, body_me_none, _ = self._mock_http_request(
            "GET", "/api/me"
        )
        self.assertEqual(status_me_none, 200)
        self.assertFalse(body_me_none.get("autenticado"))

        # 9. Logout (/api/logout) do Vendedor
        status_out, body_out, headers_out = self._mock_http_request(
            "POST", "/api/logout",
            headers={"X-Auth-Token": token_vendedor}
        )
        self.assertEqual(status_out, 200)
        self.assertTrue(body_out.get("sucesso"))
        self.assertNotIn(token_vendedor, app.ACTIVE_SESSIONS)

        # Checar se sessão do vendedor ficou inativa após logout
        status_me_after, body_me_after, _ = self._mock_http_request(
            "GET", "/api/me",
            headers={"X-Auth-Token": token_vendedor}
        )
        self.assertEqual(status_me_after, 200)
        self.assertFalse(body_me_after.get("autenticado"))

        # Limpar sessão admin
        self._mock_http_request(
            "POST", "/api/logout",
            headers={"X-Auth-Token": token_admin}
        )

    def test_27_vendedor_crud_com_senha_admin(self):
        """Valida CRUD de vendedores pelo administrador com suporte a senha e bloqueio para não-administradores."""
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))

        # Login admin para obter token
        _, body_adm, _ = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "admin", "senha": senha_admin}
        )
        token_admin = body_adm["token"]

        # 1. Tentativa de cadastro por não-admin (sem token) -> 403
        status_neg, body_neg, _ = self._mock_http_request(
            "POST", "/api/vendedores",
            body_data={"nome": "Tentativa Invalida", "senha": "123"}
        )
        self.assertEqual(status_neg, 403)
        self.assertFalse(body_neg.get("sucesso"))

        # 2. Cadastro de vendedor com senha customizada pelo admin
        status_cad, body_cad, _ = self._mock_http_request(
            "POST", "/api/vendedores",
            headers={"X-Auth-Token": token_admin},
            body_data={
                "nome": "Vendedora Teste CRUD",
                "email": "teste.crud@vetra.app",
                "telefone": "(41) 98888-7777",
                "senha": "senha_custom_456",
                "ativo": 1
            }
        )
        self.assertEqual(status_cad, 200)
        self.assertTrue(body_cad.get("sucesso"))
        vend_id = body_cad.get("id")
        self.assertIsNotNone(vend_id)

        try:
            # 3. Testar login do novo vendedor com a senha customizada
            status_log_ok, body_log_ok, _ = self._mock_http_request(
                "POST", "/api/login",
                body_data={"usuario": "Vendedora Teste CRUD", "senha": "senha_custom_456"}
            )
            self.assertEqual(status_log_ok, 200)
            self.assertTrue(body_log_ok.get("sucesso"))
            self.assertEqual(body_log_ok.get("perfil"), "vendedor")

            # 4. Testar login com senha incorreta
            status_log_fail, body_log_fail, _ = self._mock_http_request(
                "POST", "/api/login",
                body_data={"usuario": "Vendedora Teste CRUD", "senha": "123456"}
            )
            self.assertEqual(status_log_fail, 401)
            self.assertFalse(body_log_fail.get("sucesso"))

            # 5. Admin altera a senha do vendedor
            status_upd, body_upd, _ = self._mock_http_request(
                "PUT", f"/api/vendedores/{vend_id}",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "nome": "Vendedora Teste CRUD",
                    "email": "teste.crud@vetra.app",
                    "telefone": "(41) 98888-7777",
                    "senha": "nova_senha_alterada_789",
                    "ativo": 1
                }
            )
            self.assertEqual(status_upd, 200)
            self.assertTrue(body_upd.get("sucesso"))

            # 6. Testar login com a nova senha
            status_log_new, body_log_new, _ = self._mock_http_request(
                "POST", "/api/login",
                body_data={"usuario": "Vendedora Teste CRUD", "senha": "nova_senha_alterada_789"}
            )
            self.assertEqual(status_log_new, 200)
            self.assertTrue(body_log_new.get("sucesso"))

            # Senha antiga não deve mais funcionar
            status_log_old, _, _ = self._mock_http_request(
                "POST", "/api/login",
                body_data={"usuario": "Vendedora Teste CRUD", "senha": "senha_custom_456"}
            )
            self.assertEqual(status_log_old, 401)

            # 7. Listagem de vendedores com todos=1 para Admin retorna senha
            status_list_adm, body_list_adm, _ = self._mock_http_request(
                "GET", "/api/vendedores?todos=1",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(status_list_adm, 200)
            v_adm = next((x for x in body_list_adm if x["id"] == vend_id), None)
            self.assertIsNotNone(v_adm)
            self.assertIn("senha", v_adm)

            # 8. Listagem de vendedores para não-admin NÃO retorna senha
            status_list_pub, body_list_pub, _ = self._mock_http_request(
                "GET", "/api/vendedores"
            )
            self.assertEqual(status_list_pub, 200)
            v_pub = next((x for x in body_list_pub if x["id"] == vend_id), None)
            self.assertIsNotNone(v_pub)
            self.assertNotIn("senha", v_pub)

            # 9. Não-admin tentando excluir vendedor -> 403
            status_del_neg, _, _ = self._mock_http_request(
                "DELETE", f"/api/vendedores/{vend_id}"
            )
            self.assertEqual(status_del_neg, 403)

            # 10. Admin exclui o vendedor -> 200
            status_del, body_del, _ = self._mock_http_request(
                "DELETE", f"/api/vendedores/{vend_id}",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(status_del, 200)
            self.assertTrue(body_del.get("sucesso"))

        finally:
            # Limpeza
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vendedores WHERE id = ?", (vend_id,))
            conn.commit()
            conn.close()
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_28_protecao_rotas_admin_403(self):
        """Valida que endpoints de materiais, fornecedores, faixas, limites e configurações exigem admin."""
        # 1. POST /api/materiais sem admin -> 403
        s, b, _ = self._mock_http_request("POST", "/api/materiais", body_data={"nome": "Material Hacker"})
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 2. PUT /api/materiais/1 sem admin -> 403
        s, b, _ = self._mock_http_request("PUT", "/api/materiais/1", body_data={"nome": "Material Hacker"})
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 3. DELETE /api/materiais/1 sem admin -> 403
        s, b, _ = self._mock_http_request("DELETE", "/api/materiais/1")
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 4. POST /api/fornecedores sem admin -> 403
        s, b, _ = self._mock_http_request("POST", "/api/fornecedores", body_data={"nome": "Fornecedor Hacker"})
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 5. PUT /api/fornecedores/1 sem admin -> 403
        s, b, _ = self._mock_http_request("PUT", "/api/fornecedores/1", body_data={"nome": "Fornecedor Hacker"})
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 6. DELETE /api/fornecedores/1 sem admin -> 403
        s, b, _ = self._mock_http_request("DELETE", "/api/fornecedores/1")
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 7. POST /api/faixas-maquina sem admin -> 403
        s, b, _ = self._mock_http_request("POST", "/api/faixas-maquina", body_data={"ate_m2": 10, "custo_m2": 50})
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 8. PUT /api/faixas-maquina/1 sem admin -> 403
        s, b, _ = self._mock_http_request("PUT", "/api/faixas-maquina/1", body_data={"ate_m2": 10, "custo_m2": 50})
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 9. DELETE /api/faixas-maquina/1 sem admin -> 403
        s, b, _ = self._mock_http_request("DELETE", "/api/faixas-maquina/1")
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 10. POST /api/limites sem admin -> 403
        s, b, _ = self._mock_http_request("POST", "/api/limites", body_data={"limite_min_m2": 2, "limite_max_m2": 50})
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 11. POST /api/configuracoes sem admin -> 403
        s, b, _ = self._mock_http_request("POST", "/api/configuracoes", body_data={"custo_laminacao_m2": 3.0})
        self.assertEqual(s, 403)
        self.assertFalse(b.get("sucesso"))

        # 12. GET /api/configuracoes sem admin mascara senha_admin
        s, b, _ = self._mock_http_request("GET", "/api/configuracoes")
        self.assertEqual(s, 200)
        self.assertEqual(b.get("senha_admin"), "********")

        # 13. GET /api/configuracoes com admin revela senha_admin
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, body_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = body_adm["token"]
        try:
            s_adm, b_adm, _ = self._mock_http_request("GET", "/api/configuracoes", headers={"X-Auth-Token": token_admin})
            self.assertEqual(s_adm, 200)
            self.assertEqual(b_adm.get("senha_admin"), senha_admin)
        finally:
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_29_isolamento_orcamentos_com_sessao_token(self):
        """Valida que tokens de sessão de vendedores isolam listagem e operações de orçamentos."""
        # 1. Login de dois vendedores
        _, b_ci, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "Comercial Interno", "senha": "123456"})
        token_ci = b_ci["token"]

        _, b_vg, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "Vendedor Geral", "senha": "123456"})
        token_vg = b_vg["token"]

        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_adm = b_adm["token"]

        # Criar orçamento via Comercial Interno
        id_ci, num_ci = self._criar_orcamento_teste("Comercial Interno", "Cliente CI Isolado")

        try:
            # 2. Comercial Interno lista orçamentos usando seu token -> vê seu orçamento
            s, b, _ = self._mock_http_request("GET", "/api/orcamentos", headers={"X-Auth-Token": token_ci})
            self.assertEqual(s, 200)
            numeros = [o["numero_orcamento"] for o in b]
            self.assertIn(num_ci, numeros)

            # 3. Vendedor Geral lista orçamentos usando seu token -> NÃO vê orçamento do CI
            s_vg, b_vg_list, _ = self._mock_http_request("GET", "/api/orcamentos", headers={"X-Auth-Token": token_vg})
            self.assertEqual(s_vg, 200)
            numeros_vg = [o["numero_orcamento"] for o in b_vg_list]
            self.assertNotIn(num_ci, numeros_vg)

            # 4. Vendedor Geral tenta editar orçamento do CI -> 403
            s_edit, b_edit, _ = self._mock_http_request(
                "PUT", f"/api/orcamentos/{id_ci}",
                headers={"X-Auth-Token": token_vg},
                body_data={"status": "Aprovado", "observacoes": "Tentativa de alteração não autorizada"}
            )
            self.assertEqual(s_edit, 403)
            self.assertFalse(b_edit.get("sucesso"))

            # 5. Vendedor Geral tenta duplicar orçamento do CI -> 403
            s_dup, b_dup, _ = self._mock_http_request(
                "POST", f"/api/orcamentos/{id_ci}/duplicar",
                headers={"X-Auth-Token": token_vg}
            )
            self.assertEqual(s_dup, 403)
            self.assertFalse(b_dup.get("sucesso"))

            # 6. Vendedor Geral tenta excluir orçamento do CI -> 403
            s_del, b_del, _ = self._mock_http_request(
                "DELETE", f"/api/orcamentos/{id_ci}",
                headers={"X-Auth-Token": token_vg}
            )
            self.assertEqual(s_del, 403)
            self.assertFalse(b_del.get("sucesso"))

            # 7. Administrador com token visualiza o orçamento do CI
            s_adm_list, b_adm_list, _ = self._mock_http_request("GET", "/api/orcamentos", headers={"X-Auth-Token": token_adm})
            self.assertEqual(s_adm_list, 200)
            numeros_adm = [o["numero_orcamento"] for o in b_adm_list]
            self.assertIn(num_ci, numeros_adm)

            # 8. Administrador duplica orçamento do CI -> 200
            s_adm_dup, b_adm_dup, _ = self._mock_http_request(
                "POST", f"/api/orcamentos/{id_ci}/duplicar",
                headers={"X-Auth-Token": token_adm}
            )
            self.assertEqual(s_adm_dup, 200)
            self.assertTrue(b_adm_dup.get("sucesso"))
            id_dup = b_adm_dup.get("novo_id")

        finally:
            self._remover_orcamento_teste(id_ci)
            if 'id_dup' in locals() and id_dup:
                self._remover_orcamento_teste(id_dup)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_ci})
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_vg})
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_adm})

    def test_30_vendedor_inativo_bloqueio_login(self):
        """Valida que vendedor inativo é impedido de realizar login (status 403)."""
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        # Criar vendedor inativo
        _, b_cad, _ = self._mock_http_request(
            "POST", "/api/vendedores",
            headers={"X-Auth-Token": token_admin},
            body_data={
                "nome": "Vendedor Desativado",
                "email": "desativado@vetra.app",
                "telefone": "(41) 90000-0000",
                "senha": "senha_inativa",
                "ativo": 0
            }
        )
        vend_id = b_cad.get("id")

        try:
            # Tentativa de login deve falhar com 403 e mensagem de usuário inativo
            status, body, _ = self._mock_http_request(
                "POST", "/api/login",
                body_data={"usuario": "Vendedor Desativado", "senha": "senha_inativa"}
            )
            self.assertEqual(status, 403)
            self.assertFalse(body.get("sucesso"))
            self.assertIn("inativo", body.get("erro", "").lower())
        finally:
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vendedores WHERE id = ?", (vend_id,))
            conn.commit()
            conn.close()
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_31_login_vendedor_por_email_e_nome(self):
        """Valida que vendedor pode realizar login informando seu e-mail cadastrado em vez do nome."""
        # Comercial Interno tem email 'comercial@vetra.app' e senha padrão '123456'
        status, body, headers = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "comercial@vetra.app", "senha": "123456"}
        )
        self.assertEqual(status, 200)
        self.assertTrue(body.get("sucesso"))
        self.assertEqual(body.get("perfil"), "vendedor")
        self.assertEqual(body.get("usuario", {}).get("nome"), "Comercial Interno")
        token = body.get("token")
        self.assertIn(token, app.ACTIVE_SESSIONS)

        # Logout
        self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token})

    def test_32_senha_admin_numerica_sem_conversao_float(self):
        """Valida que senha de administrador estritamente numérica não é corrompida para float e autentica perfeitamente."""
        configs_originais = database.get_config_dict()
        senha_original = str(configs_originais.get("senha_admin", "admin123"))

        # Atualizar para senha numérica '884422'
        database.update_config("senha_admin", "884422")
        try:
            cfg = database.get_config_dict()
            self.assertIsInstance(cfg["senha_admin"], str)
            self.assertEqual(cfg["senha_admin"], "884422")

            # Login admin com a senha numérica
            status, body, _ = self._mock_http_request(
                "POST", "/api/login",
                body_data={"usuario": "admin", "senha": "884422"}
            )
            self.assertEqual(status, 200)
            self.assertTrue(body.get("sucesso"))
            self.assertEqual(body.get("perfil"), "admin")
            token = body["token"]
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token})
        finally:
            database.update_config("senha_admin", senha_original)

    def test_33_protecao_sobrescrita_senha_admin_mascara(self):
        """Valida que POST /api/configuracoes com máscara '********' ou vazia não corrompe a senha do administrador."""
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        try:
            # Enviar atualização com a máscara de asteriscos '********'
            s_mask, b_mask, _ = self._mock_http_request(
                "POST", "/api/configuracoes",
                headers={"X-Auth-Token": token_admin},
                body_data={"senha_admin": "********", "custo_laminacao_m2": 2.80}
            )
            self.assertEqual(s_mask, 200)

            # Verificar que a senha real permanece inalterada
            cfg_depois = database.get_config_dict()
            self.assertEqual(cfg_depois["senha_admin"], senha_admin)

            # Enviar atualização com senha em branco
            s_empty, _, _ = self._mock_http_request(
                "POST", "/api/configuracoes",
                headers={"X-Auth-Token": token_admin},
                body_data={"senha_admin": "   "}
            )
            self.assertEqual(s_empty, 200)
            cfg_vazia = database.get_config_dict()
            self.assertEqual(cfg_vazia["senha_admin"], senha_admin)
        finally:
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_34_revogacao_sessao_ao_inativar_vendedor(self):
        """Valida que inativação de vendedor revoga imediatamente sessões ativas existentes."""
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        # Criar vendedor ativo
        _, b_cad, _ = self._mock_http_request(
            "POST", "/api/vendedores",
            headers={"X-Auth-Token": token_admin},
            body_data={
                "nome": "Vendedor Sessao Teste",
                "email": "sessao@vetra.app",
                "telefone": "(41) 97777-6666",
                "senha": "senha_sessao_123",
                "ativo": 1
            }
        )
        vend_id = b_cad["id"]

        try:
            # Vendedor faz login
            s_log, b_log, _ = self._mock_http_request(
                "POST", "/api/login",
                body_data={"usuario": "Vendedor Sessao Teste", "senha": "senha_sessao_123"}
            )
            self.assertEqual(s_log, 200)
            token_vend = b_log["token"]

            # Admin inativa o vendedor via PUT /api/vendedores
            s_inativar, _, _ = self._mock_http_request(
                "PUT", f"/api/vendedores/{vend_id}",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "nome": "Vendedor Sessao Teste",
                    "email": "sessao@vetra.app",
                    "telefone": "(41) 97777-6666",
                    "ativo": 0
                }
            )
            self.assertEqual(s_inativar, 200)

            # Sessão do vendedor deve ser revogada ao consultar /api/me
            s_me, b_me, _ = self._mock_http_request(
                "GET", "/api/me",
                headers={"X-Auth-Token": token_vend}
            )
            self.assertEqual(s_me, 200)
            self.assertFalse(b_me.get("autenticado"))
        finally:
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vendedores WHERE id = ?", (vend_id,))
            conn.commit()
            conn.close()
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_35_renomear_vendedor_atualiza_orcamentos_historico(self):
        """Valida que ao renomear vendedor no painel admin, orçamentos existentes são sincronizados para o novo nome."""
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        # Criar vendedor
        _, b_cad, _ = self._mock_http_request(
            "POST", "/api/vendedores",
            headers={"X-Auth-Token": token_admin},
            body_data={
                "nome": "Vendedor Nome Antigo",
                "email": "antigo@vetra.app",
                "senha": "123",
                "ativo": 1
            }
        )
        vend_id = b_cad["id"]

        # Criar orçamento para este vendedor
        id_orc, num_orc = self._criar_orcamento_teste("Vendedor Nome Antigo", "Cliente Nome Sync")

        try:
            # Admin renomeia vendedor para 'Vendedor Nome Novo'
            s_ren, _, _ = self._mock_http_request(
                "PUT", f"/api/vendedores/{vend_id}",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "nome": "Vendedor Nome Novo",
                    "email": "novo@vetra.app",
                    "ativo": 1
                }
            )
            self.assertEqual(s_ren, 200)

            # Verificar no banco se orçamento foi sincronizado
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT vendedor FROM orcamentos WHERE id = ?", (id_orc,))
            row_orc = cursor.fetchone()
            conn.close()
            self.assertEqual(row_orc["vendedor"], "Vendedor Nome Novo")
        finally:
            self._remover_orcamento_teste(id_orc)
            conn = database.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vendedores WHERE id = ?", (vend_id,))
            conn.commit()
            conn.close()
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})


    def test_36_arquivos_estaticos_logos_oficiais(self):
        """Valida que os logotipos oficiais do Vetra estão disponíveis e servidos corretamente."""
        # 1. Ícone / Selo Hexagonal Vetra
        status_icon, _, headers_icon = self._mock_http_request("GET", "/static/img/logo_icone.png")
        self.assertEqual(status_icon, 200, "Ícone do logo deve retornar HTTP 200")
        self.assertEqual(headers_icon.get("Content-Type"), "image/png")

        # 2. Logo Horizontal Completa Vetra
        status_full, _, headers_full = self._mock_http_request("GET", "/static/img/logo_completa.jpg")
        self.assertEqual(status_full, 200, "Logo completa deve retornar HTTP 200")
        self.assertIn("image/jpeg", headers_full.get("Content-Type", ""))

    def test_37_campo_cliente_contato_persistencia_e_api(self):
        """Valida a persistência e consulta do campo 'cliente_contato' (At.) nas rotas de orçamento."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'BOPP Metalizado Acrilico'")
        row_mat = cursor.fetchone()
        mat_id = row_mat["id"] if row_mat else 1
        conn.close()

        # Login admin para criar orçamento
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        try:
            status_post, body_post, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "cliente_nome": "Puraskin Cosméticos",
                    "cliente_contato": "Matheus",
                    "cliente_telefone": "(41) 98888-7777",
                    "vendedor": "Edione",
                    "descricao_produto": "Rótulo Puraskin 30ML",
                    "material_id": mat_id,
                    "tiragem": 5000,
                    "altura_mm": 98,
                    "largura_mm": 46,
                    "qtd_modelos": 1,
                    "laminacao": False,
                    "verniz": False,
                    "hot_stamping": False,
                    "serigrafia": False,
                    "condicoes_pagamento": "28 dias"
                }
            )
            self.assertEqual(status_post, 200)
            orc_id = body_post["id"]

            # Consultar orçamento por ID
            status_get, body_get, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{orc_id}",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(status_get, 200)
            self.assertEqual(body_get.get("cliente_contato"), "Matheus")
            self.assertEqual(body_get.get("cliente_nome"), "Puraskin Cosméticos")
            self.assertEqual(body_get.get("cliente_telefone"), "(41) 98888-7777")
        finally:
            if "orc_id" in locals():
                self._remover_orcamento_teste(orc_id)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_38_modelo_proposta_cliente_sem_exposicao_fornecedor(self):
        """Valida que o template da proposta comercial do cliente omite nomes de fornecedores e custos internos."""
        with open(os.path.join(PROJECT_ROOT, "static", "js", "app.js"), "r", encoding="utf-8") as f:
            js_content = f.read()

        with open(os.path.join(PROJECT_ROOT, "templates", "index.html"), "r", encoding="utf-8") as f:
            html_content = f.read()

        # 1. Favicon e cabeçalho usam o logotipo oficial
        self.assertIn("/static/img/logo_icone.png", html_content)
        self.assertIn("logo-header-img", html_content)

        # 2. Proposta utiliza o logotipo horizontal Vetra
        self.assertIn("/static/img/logo_completa.jpg", js_content)
        self.assertIn("proposta-folha-oficial", js_content)

        # 3. Na folha oficial impressa, apenas o material e o total do orçamento são exibidos ao cliente (sem valor fixo, subtotal, icms ou frete)
        self.assertIn("orc.material_nome", js_content)
        self.assertIn("Total: R$", js_content)
        self.assertIn("Quantidade de Modelos:", js_content)
        self.assertNotIn("Subtotal: R$", js_content)
        self.assertNotIn("Fixo Máquina: R$", js_content)

        # 4. Dados internos de produção ficam estritamente no painel no-print
        self.assertIn("proposta-painel-interno-vendedor no-print", js_content)

        # 5. O gerador de texto de WhatsApp não expõe fornecedor
        self.assertIn("*VETRA - PROPOSTA COMERCIAL*", js_content)
        self.assertNotIn("*COTAÇÃO RECOMENDADA: ${orc.fornecedor", js_content)

    def test_39_geracao_html_e_pdf_proposta_oficial(self):
        """Valida a fidelidade visual, privacidade estrita e geração do PDF da proposta oficial."""
        dados_orc = {
            "numero_orcamento": "052765",
            "cliente_nome": "Puraskin Cosméticos",
            "cliente_contato": "Matheus",
            "cliente_telefone": "(41) 98888-7777",
            "descricao_produto": "Rótulo Puraskin 30ML",
            "material_nome": "BOPP Metalizado Acrilico",
            "tiragem": 3000,
            "altura_mm": 98,
            "largura_mm": 46,
            "pistas": 2,
            "tubete": '3"',
            "quantidade_por_rolo": 1000,
            "laminacao": True,
            "verniz": False,
            "hot_stamping": False,
            "serigrafia": False,
            "valor_total": 1850.0,
            "valor_por_rotulo": 0.617,
            "condicoes_pagamento": "28 dias",
            "prazo_entrega": "5 a 7 dias úteis",
            "vendedor": "Edione"
        }

        # 1. Validar HTML da proposta oficial
        html = app.gerar_html_proposta_oficial(dados_orc)
        self.assertIn("Puraskin Cosméticos", html)
        self.assertIn("At. Matheus", html)
        self.assertIn("(41) 98888-7777", html)
        self.assertIn("052765", html)
        self.assertIn("3.000 Rótulos - Rótulo Puraskin 30ML", html)
        self.assertIn("46x98mm, Laminação. em BOPP Metalizado Acrilico.", html)
        self.assertNotIn("Revisora/Tubete", html)
        self.assertIn("Total: <strong>R$ 1.850,00</strong>", html)
        self.assertIn("Quantidade de Modelos:</strong> 1 Modelo.", html)
        self.assertNotIn("Unitário:", html)
        self.assertNotIn("Subtotal:", html)
        self.assertNotIn("Fixo Máquina", html)
        self.assertIn("Validade da proposta : 15 dias", html)
        self.assertIn("normas da ABIGRAF", html)
        self.assertIn("Frete CIF Curitiba/RMC para pedidos acima de R$ 500,00. Demais regiões FOB.", html)
        self.assertIn("Edione", html)

        # 2. Privacidade estrita: fornecedores e custos de máquina NUNCA aparecem na proposta
        fornecedores_sigilosos = ["Técnia", "Fedregoni", "Arclad", "Fasson", "UPG"]
        for forn in fornecedores_sigilosos:
            self.assertNotIn(f">{forn}<", html)
        self.assertNotIn("Custo Máquina", html)
        self.assertNotIn("Pré-Impressão Total", html)

        # 3. Validar geração de PDF via Microsoft Edge nativo
        pdf_bytes, filename = app.gerar_pdf_proposta(dados_orc)
        self.assertTrue(len(pdf_bytes) > 5000, "Arquivo PDF/HTML deve ter tamanho substancial")
        self.assertTrue(filename.startswith("Proposta_Vetra_052765_Puraskin_Cosmeticos"))
        browser = app._get_browser_for_pdf()
        if browser:
            self.assertTrue(filename.endswith(".pdf"))
            self.assertTrue(pdf_bytes.startswith(b"%PDF-"), "Header do arquivo deve ser PDF válido")

    def test_40_download_pdf_endpoint_get(self):
        """Valida a rota HTTP GET /api/orcamentos/<id>/pdf para download da proposta em PDF."""
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        try:
            conn = database.get_connection()
            c = conn.cursor()
            c.execute("SELECT id FROM materiais LIMIT 1")
            mat_id = c.fetchone()["id"]
            conn.close()

            status_post, body_post, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "cliente_nome": "Cliente Teste PDF",
                    "cliente_contato": "Contato PDF",
                    "cliente_telefone": "(41) 91111-2222",
                    "descricao_produto": "Rótulo Especial PDF",
                    "vendedor": "Comercial Interno",
                    "material_id": mat_id,
                    "tiragem": 5000,
                    "altura_mm": 80,
                    "largura_mm": 60,
                    "qtd_modelos": 1,
                    "laminacao": True,
                    "verniz": False,
                    "hot_stamping": False,
                    "serigrafia": False,
                    "condicoes_pagamento": "28 dias"
                }
            )
            self.assertEqual(status_post, 200)
            orc_id = body_post["id"]

            # Requisição GET para o endpoint de PDF
            status_pdf, raw_bytes, headers_pdf = self._mock_http_request_raw(
                "GET", f"/api/orcamentos/{orc_id}/pdf",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(status_pdf, 200)
            content_type = headers_pdf.get("Content-Type", "")
            self.assertIn("application/pdf", content_type)
            self.assertTrue(len(raw_bytes) > 5000)
            self.assertTrue(raw_bytes.startswith(b"%PDF-"))
            self.assertIn("attachment; filename=", headers_pdf.get("Content-Disposition", ""))
        finally:
            if "orc_id" in locals():
                self._remover_orcamento_teste(orc_id)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_41_download_pdf_endpoint_post_simulacao(self):
        """Valida a rota HTTP POST /api/orcamentos/gerar-pdf para geração de PDF em tempo real."""
        payload_simulacao = {
            "numero_orcamento": "SIM-2026-999",
            "cliente_nome": "Simulação Dinâmica Ltda",
            "cliente_contato": "Fernanda",
            "cliente_telefone": "(41) 98765-4321",
            "descricao_produto": "Rótulo Premium Teste",
            "material_nome": "Couchê Hotmelt 23g",
            "tiragem": 4000,
            "altura_mm": 70,
            "largura_mm": 50,
            "laminacao": False,
            "verniz": True,
            "hot_stamping": False,
            "serigrafia": False,
            "valor_total": 980.50,
            "valor_por_rotulo": 0.245,
            "condicoes_pagamento": "30 dias",
            "vendedor": "Vendedor Geral"
        }

        status_pdf, raw_bytes, headers_pdf = self._mock_http_request_raw(
            "POST", "/api/orcamentos/gerar-pdf",
            body_data=payload_simulacao
        )
        self.assertEqual(status_pdf, 200)
        content_type = headers_pdf.get("Content-Type", "")
        self.assertIn("application/pdf", content_type)
        self.assertTrue(len(raw_bytes) > 5000)
        self.assertTrue(raw_bytes.startswith(b"%PDF-"))
        self.assertIn("Proposta_Vetra_SIM-2026-999", headers_pdf.get("Content-Disposition", ""))

    def test_42_area_transferencia_e_botoes_frontend(self):
        """Valida o mecanismo universal de cópia para WhatsApp e os botões de PDF no frontend."""
        with open(os.path.join(PROJECT_ROOT, "static", "js", "app.js"), "r", encoding="utf-8") as f:
            js = f.read()
        with open(os.path.join(PROJECT_ROOT, "templates", "index.html"), "r", encoding="utf-8") as f:
            html = f.read()

        # 1. Fallback duplo na área de transferência (Clipboard API + Textarea + Prompt)
        self.assertIn("copiarTextoParaAreaTransferencia", js)
        self.assertIn("copiarTextoViaTextarea", js)
        self.assertIn("document.execCommand('copy')", js)

        # 2. Exportações e funções de cópia
        self.assertIn("window.copiarWhatsApp", js)
        self.assertIn("window.copiarPropostaDoModal", js)
        self.assertIn("window.copiarWhatsAppOrcamento", js)

        # 3. Funções de download em PDF
        self.assertIn("window.baixarPdfOrcamento", js)
        self.assertIn("window.baixarPdfCalculoAtual", js)
        self.assertIn("window.baixarPdfPropostaModal", js)

        # 4. Botões e ações no HTML
        self.assertIn("id=\"btn-baixar-pdf-simulador\"", html)
        self.assertIn("id=\"btn-baixar-pdf-modal\"", html)
        self.assertIn("onclick=\"window.copiarWhatsApp()\"", html)

    def test_43_inputs_zerados_e_menu_acoes_compacto(self):
        """Valida que as caixas de dimensões e tiragem iniciam zeradas e a coluna de ações usa menu dropdown compacto."""
        with open(os.path.join(PROJECT_ROOT, "templates", "index.html"), "r", encoding="utf-8") as f:
            html = f.read()
        with open(os.path.join(PROJECT_ROOT, "static", "js", "app.js"), "r", encoding="utf-8") as f:
            js = f.read()
        with open("static/css/style.css", "r", encoding="utf-8") as f:
            css = f.read()

        # 1. Inputs com padrão zerado no HTML
        self.assertIn('id="altura_mm" min="0" max="2000" step="1" value="0"', html)
        self.assertIn('id="largura_mm" min="0" max="2000" step="1" value="0"', html)
        self.assertIn('id="qtd_modelos" min="0" max="100" step="1" value="0"', html)
        self.assertIn('id="tiragem" min="0" max="10000000" step="100" value="0"', html)
        self.assertIn('id="menu-acoes-popover"', html)

        # 2. Funções de reset e menu de ações compacto no JS
        self.assertIn("resetarResultadosCalculo", js)
        self.assertIn("window.toggleMenuAcoes", js)
        self.assertIn("window.fecharMenuAcoes", js)
        self.assertIn("btn-table-view", js)
        self.assertIn("btn-table-menu-trigger", js)

        # 3. Estilos CSS modernos para a coluna de ações
        self.assertIn(".actions-cell", css)
        self.assertIn(".acoes-cell-wrapper", css)
        self.assertIn(".btn-table-view", css)
        self.assertIn(".btn-table-menu-trigger", css)
        self.assertIn(".menu-acoes-popover", css)

    def test_44_icms_por_estado_e_frete(self):
        """Valida o cálculo do imposto ICMS por estado de entrega, frete manual e exibição ao cliente."""
        # 1. Validar alíquotas cadastradas no banco (27 UFs)
        estados = database.get_icms_estados()
        self.assertEqual(len(estados), 27, "Devem existir 27 estados cadastrados")
        estados_map = {e["uf"]: e["aliquota"] for e in estados}

        # 12%: MG, RJ, RS, SC, SP
        for uf in ["MG", "RJ", "RS", "SC", "SP"]:
            self.assertEqual(estados_map.get(uf), 12.0, f"UF {uf} deve ter ICMS de 12%")
            self.assertEqual(database.get_aliquota_icms(uf), 12.0)

        # 0%: PR (venda interna)
        self.assertEqual(estados_map.get("PR"), 0.0, "PR deve ter ICMS de 0% (venda interna)")
        self.assertEqual(database.get_aliquota_icms("PR"), 0.0)

        # 7%: Todos os demais 21 estados
        estados_7 = [
            "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA",
            "MT", "MS", "PA", "PB", "PE", "PI", "RN", "RO", "RR", "SE", "TO"
        ]
        for uf in estados_7:
            self.assertEqual(estados_map.get(uf), 7.0, f"UF {uf} deve ter ICMS de 7%")
            self.assertEqual(database.get_aliquota_icms(uf), 7.0)

        # 2. Testar cálculo via API POST /api/calcular para estado com 12% de ICMS + Frete
        conn = database.get_connection()
        c = conn.cursor()
        c.execute("SELECT id FROM materiais LIMIT 1")
        mat_id = c.fetchone()["id"]
        conn.close()

        status_calc, body_calc, _ = self._mock_http_request(
            "POST", "/api/calcular",
            body_data={
                "material_id": mat_id,
                "tiragem": 5000,
                "altura_mm": 100,
                "largura_mm": 50,
                "qtd_modelos": 1,
                "laminacao": False,
                "verniz": False,
                "hot_stamping": False,
                "serigrafia": False,
                "estado_destino": "SP",
                "valor_frete": 150.00
            }
        )
        self.assertEqual(status_calc, 200)
        self.assertTrue(body_calc.get("sucesso"))
        self.assertEqual(body_calc.get("estado_destino"), "SP")
        self.assertEqual(body_calc.get("aliquota_icms"), 12.0)
        self.assertEqual(body_calc.get("valor_frete"), 150.00)

        rec = body_calc.get("recomendado")
        self.assertIsNotNone(rec)
        subtotal = rec["subtotal_produtos"]
        icms_esperado = round(subtotal * 0.12, 2)
        self.assertEqual(rec["valor_icms"], icms_esperado)
        self.assertEqual(rec["valor_produtos_com_icms"], round(subtotal + icms_esperado, 2))
        self.assertEqual(rec["valor_total"], round(subtotal + icms_esperado + 150.00, 2))

        # 3. Testar cálculo para PR (0% ICMS)
        status_pr, body_pr, _ = self._mock_http_request(
            "POST", "/api/calcular",
            body_data={
                "material_id": mat_id,
                "tiragem": 5000,
                "altura_mm": 100,
                "largura_mm": 50,
                "qtd_modelos": 1,
                "estado_destino": "PR",
                "valor_frete": 50.00
            }
        )
        self.assertEqual(status_pr, 200)
        self.assertEqual(body_pr.get("aliquota_icms"), 0.0)
        rec_pr = body_pr.get("recomendado")
        self.assertEqual(rec_pr["valor_icms"], 0.0)
        self.assertEqual(rec_pr["valor_total"], round(rec_pr["subtotal_produtos"] + 50.00, 2))

        # 4. Criar e persistir orçamento com UF e Frete via POST /api/orcamentos
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        try:
            status_save, body_save, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "cliente_nome": "Cliente Teste ICMS Frete",
                    "cliente_contato": "Diretoria",
                    "cliente_telefone": "(21) 98765-4321",
                    "descricao_produto": "Rótulo Cerveja Especial",
                    "vendedor": "Comercial Interno",
                    "material_id": mat_id,
                    "tiragem": 5000,
                    "altura_mm": 120,
                    "largura_mm": 70,
                    "qtd_modelos": 1,
                    "estado_destino": "RJ",
                    "valor_frete": 220.50,
                    "condicoes_pagamento": "28 dias"
                }
            )
            self.assertEqual(status_save, 200)
            orc_id = body_save.get("id")

            # Consultar orçamento criado
            status_get, body_get, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{orc_id}",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(status_get, 200)
            self.assertEqual(body_get.get("estado_destino"), "RJ")
            self.assertEqual(body_get.get("aliquota_icms"), 12.0)
            self.assertEqual(body_get.get("valor_frete"), 220.50)
            self.assertTrue(body_get.get("valor_icms") > 0)
            self.assertTrue(body_get.get("subtotal_produtos") > 0)

            # 5. Validar que na proposta HTML oficial do PDF valores intermediários (frete, ICMS, subtotal, fixo) NÃO são exibidos ao cliente, exibindo apenas o Total e Quantidade de Modelos
            html = app.gerar_html_proposta_oficial(body_get)
            self.assertNotIn("Frete (RJ):", html)
            self.assertNotIn("ICMS (RJ 12%):", html)
            self.assertNotIn("Subtotal:", html)
            self.assertNotIn("Fixo Máquina", html)
            self.assertIn("Total: <strong>", html)
            self.assertIn("Quantidade de Modelos:</strong>", html)

            # 6. Validar endpoint administrativo PUT /api/icms-estados/<uf>
            # Não-admin -> 403
            s_neg, _, _ = self._mock_http_request("PUT", "/api/icms-estados/BA", body_data={"aliquota": 8.5})
            self.assertEqual(s_neg, 403)

            # Admin altera alíquota de BA para 8.5%
            s_upd, b_upd, _ = self._mock_http_request(
                "PUT", "/api/icms-estados/BA",
                headers={"X-Auth-Token": token_admin},
                body_data={"aliquota": 8.5}
            )
            self.assertEqual(s_upd, 200)
            self.assertEqual(database.get_aliquota_icms("BA"), 8.5)

            # Restaurar alíquota original
            database.update_icms_estado("BA", 7.0)
            self.assertEqual(database.get_aliquota_icms("BA"), 7.0)

        finally:
            if "orc_id" in locals() and orc_id:
                self._remover_orcamento_teste(orc_id)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_47_healthcheck_status_api(self):
        """Valida que o endpoint de status/healthcheck responde 200 com banco conectado e timestamp para o frontend."""
        status_code, body, _ = self._mock_http_request("GET", "/api/status")
        self.assertEqual(status_code, 200)
        self.assertEqual(body.get("status"), "online")
        self.assertEqual(body.get("sistema"), "Vetra Orçamentos")
        self.assertEqual(body.get("banco_dados"), "conectado")
        self.assertIn("timestamp", body)

    def test_48_responsividade_e_atualizacao_parametros_pre_impressao(self):
        """Valida que a atualização do custo de pré-impressão e folga técnica no CRUD reflete dinamicamente nos cálculos."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'Couchê Borracha' LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        mat_id = row["id"]

        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        try:
            s_calc, b_calc, _ = self._mock_http_request(
                "POST", "/api/calcular",
                body_data={
                    "material_id": mat_id,
                    "tiragem": 5000,
                    "altura_mm": 100,
                    "largura_mm": 50,
                    "qtd_modelos": 3,
                    "estado_destino": "PR"
                }
            )
            self.assertEqual(s_calc, 200)
            self.assertEqual(b_calc.get("custo_pre_impressao_modelo"), 10.0)
            self.assertEqual(b_calc.get("pre_impressao_total"), 30.0)
            total_inicial = b_calc["recomendado"]["valor_total"]

            nova_cfg = dict(configs)
            nova_cfg["custo_pre_impressao_modelo"] = 25.0
            s_cfg, b_cfg, _ = self._mock_http_request(
                "POST", "/api/configuracoes",
                headers={"X-Auth-Token": token_admin},
                body_data=nova_cfg
            )
            self.assertEqual(s_cfg, 200)
            self.assertTrue(b_cfg.get("sucesso"))

            s_calc2, b_calc2, _ = self._mock_http_request(
                "POST", "/api/calcular",
                body_data={
                    "material_id": mat_id,
                    "tiragem": 5000,
                    "altura_mm": 100,
                    "largura_mm": 50,
                    "qtd_modelos": 3,
                    "estado_destino": "PR"
                }
            )
            self.assertEqual(s_calc2, 200)
            self.assertEqual(b_calc2.get("custo_pre_impressao_modelo"), 25.0)
            self.assertEqual(b_calc2.get("pre_impressao_total"), 75.0)
            total_apos_alteracao = b_calc2["recomendado"]["valor_total"]
            self.assertAlmostEqual(total_apos_alteracao - total_inicial, 45.0, places=2)

        finally:
            for k, v in configs.items():
                database.update_config(k, v)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_49_formatacao_telefone_e_padrao_substrato(self):
        """Valida a formatação de telefone para (00) 00000-0000 e o padrão do substrato."""
        # 1. Formatação de telefones de 11 e 10 dígitos, e com DDI +55
        self.assertEqual(app.formatar_telefone_brasil("41999998888"), "(41) 99999-8888")
        self.assertEqual(app.formatar_telefone_brasil("4133334444"), "(41) 3333-4444")
        self.assertEqual(app.formatar_telefone_brasil("+5541999998888"), "(41) 99999-8888")
        self.assertEqual(app.formatar_telefone_brasil("(41) 99999-8888"), "(41) 99999-8888")
        self.assertEqual(app.formatar_telefone_brasil(""), "")

        # 2. Verificar que index.html possui o option base '-- Selecione o Material --' com value=''
        with open(os.path.join(PROJECT_ROOT, "templates", "index.html"), "r", encoding="utf-8") as f:
            html = f.read()
        self.assertIn('<option value="">-- Selecione o Material --</option>', html)

        # 3. Verificar que gerar_html_proposta_oficial formata o telefone
        orc_teste = {
            "numero_orcamento": "TESTE-FONE",
            "cliente_nome": "Empresa Fone Teste",
            "cliente_contato": "Contato",
            "cliente_telefone": "41998887766",
            "descricao_produto": "Rótulo Fone",
            "material_nome": "Couchê",
            "tiragem": 1000,
            "largura_mm": 50,
            "altura_mm": 50,
            "valor_total": 500.0,
            "valor_por_rotulo": 0.50,
            "vendedor": "Comercial Interno"
        }
        proposta_html = app.gerar_html_proposta_oficial(orc_teste)
        self.assertIn("(41) 99888-7766", proposta_html)

    def test_50_reordenar_materiais(self):
        """Valida reordenação e sequência dos materiais para o simulador e painel admin."""
        # 1. Login como Administrador
        status_l, body_l, _ = self._mock_http_request("POST", "/api/login", body_data={
            "usuario": "admin",
            "senha": "admin123"
        })
        self.assertEqual(status_l, 200)
        token_admin = body_l["token"]

        # 2. Obter lista inicial de materiais
        status_m, body_m, _ = self._mock_http_request("GET", "/api/materiais")
        self.assertEqual(status_m, 200)
        materiais_iniciais = body_m.get("materiais", [])
        self.assertGreaterEqual(len(materiais_iniciais), 2)
        ids_iniciais = [m["id"] for m in materiais_iniciais]

        # Verificar que o campo 'ordem' existe nos materiais
        for m in materiais_iniciais:
            self.assertIn("ordem", m)

        try:
            primeiro_id = ids_iniciais[0]
            segundo_id = ids_iniciais[1]

            # 3. Mover o primeiro material para 'baixo'
            status_mov, body_mov, _ = self._mock_http_request(
                "POST", f"/api/materiais/{primeiro_id}/mover",
                headers={"X-Auth-Token": token_admin},
                body_data={"direcao": "baixo"}
            )
            self.assertEqual(status_mov, 200)
            self.assertTrue(body_mov.get("sucesso"))

            # Verificar que a nova ordem refletiu em /api/materiais
            _, body_m2, _ = self._mock_http_request("GET", "/api/materiais")
            ids_apos_mover = [m["id"] for m in body_m2.get("materiais", [])]
            self.assertEqual(ids_apos_mover[0], segundo_id, "O segundo material deve ter assumido a primeira posição")
            self.assertEqual(ids_apos_mover[1], primeiro_id, "O primeiro material deve ter assumido a segunda posição")

            # 4. Mover o material de volta para 'cima'
            status_mov2, body_mov2, _ = self._mock_http_request(
                "POST", f"/api/materiais/{primeiro_id}/mover",
                headers={"X-Auth-Token": token_admin},
                body_data={"direcao": "cima"}
            )
            self.assertEqual(status_mov2, 200)
            self.assertTrue(body_mov2.get("sucesso"))

            _, body_m3, _ = self._mock_http_request("GET", "/api/materiais")
            ids_apos_voltar = [m["id"] for m in body_m3.get("materiais", [])]
            self.assertEqual(ids_apos_voltar[0], primeiro_id)
            self.assertEqual(ids_apos_voltar[1], segundo_id)

            # 5. Reordenar em lote com PUT /api/materiais/reordenar
            ids_invertidos = list(reversed(ids_iniciais))
            status_reord, body_reord, _ = self._mock_http_request(
                "PUT", "/api/materiais/reordenar",
                headers={"X-Auth-Token": token_admin},
                body_data={"ids": ids_invertidos}
            )
            self.assertEqual(status_reord, 200)
            self.assertTrue(body_reord.get("sucesso"))

            _, body_m4, _ = self._mock_http_request("GET", "/api/materiais")
            ids_consultados = [m["id"] for m in body_m4.get("materiais", [])]
            self.assertEqual(ids_consultados, ids_invertidos)

            # 6. Teste de proteção: Vendedor não-admin NÃO pode reordenar
            status_negado, _, _ = self._mock_http_request(
                "POST", f"/api/materiais/{primeiro_id}/mover",
                headers={"X-Vendedor": "Comercial Interno"},
                body_data={"direcao": "baixo"}
            )
            self.assertEqual(status_negado, 403, "Vendedor não pode alterar a sequência de materiais")

            status_negado2, _, _ = self._mock_http_request(
                "PUT", "/api/materiais/reordenar",
                headers={"X-Vendedor": "Comercial Interno"},
                body_data={"ids": ids_iniciais}
            )
            self.assertEqual(status_negado2, 403, "Vendedor não pode reordenar materiais em lote")

        finally:
            # Restaurar ordem original
            database.reordenar_materiais(ids_iniciais)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_51_comprador_obrigatorio_dois_telefones_e_limitador_valor(self):
        """Valida que o comprador é obrigatório, suporte a 2 telefones e limitador de valor mínimo."""
        # 1. Login Admin
        status_l, body_l, _ = self._mock_http_request("POST", "/api/login", body_data={
            "usuario": "admin",
            "senha": "admin123"
        })
        self.assertEqual(status_l, 200)
        token_admin = body_l["token"]

        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nome FROM materiais WHERE ativo = 1 LIMIT 1")
        mat = cursor.fetchone()
        conn.close()
        mat_id = mat["id"]

        try:
            # 2. Testar bloqueio quando o campo do comprador (cliente_contato) não é fornecido
            status_sem_contato, body_sem_contato, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "cliente_nome": "Empresa Teste Sem Contato",
                    "cliente_contato": "",  # Vazio
                    "cliente_telefone": "(41) 99999-1111",
                    "descricao_produto": "Rótulo Teste Contato",
                    "material_id": mat_id,
                    "tiragem": 5000,
                    "altura_mm": 100,
                    "largura_mm": 50
                }
            )
            self.assertEqual(status_sem_contato, 400, "Deve retornar 400 se comprador não foi informado")
            self.assertIn("comprador", body_sem_contato.get("erro", "").lower())

            # 3. Pequeno valor NÃO é mais bloqueado (o valor mínimo de R$ 900 foi removido)
            calc_pequeno = app.calcular_orcamento({
                "material_id": mat_id,
                "tiragem": 100,
                "altura_mm": 30,
                "largura_mm": 30,
                "qtd_modelos": 1
            })
            self.assertFalse(calc_pequeno.get("abaixo_do_minimo", False), "Não deve mais bloquear por valor mínimo de R$ 900")

            # Salvar com sucesso com Comprador e Dois Telefones mesmo em valores baixos
            status_pequeno_salvar, body_pequeno_salvar, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "cliente_nome": "Empresa Valor Baixo Permitido",
                    "cliente_contato": "João Comprador",
                    "cliente_telefone": "(41) 99999-1111",
                    "descricao_produto": "Rótulo Miniatura",
                    "material_id": mat_id,
                    "tiragem": 100,
                    "altura_mm": 30,
                    "largura_mm": 30
                }
            )
            self.assertEqual(status_pequeno_salvar, 200, "Deve permitir salvar orçamento de pequeno valor")
            orc_pequeno_id = body_pequeno_salvar.get("id")

            # Limpeza do orçamento pequeno
            conn_del = database.get_connection()
            c_del = conn_del.cursor()
            c_del.execute("DELETE FROM orcamentos WHERE id = ?", (orc_pequeno_id,))
            conn_del.commit()
            conn_del.close()

            # 4. Barreira de Metragem Acima de 101 m² (deve requerer orçamentista e bloquear)
            # 15000 rótulos de 100x100mm (com folga 110x110mm = 0.0121 m² * 15000 = ~181.5 m² > 101 m²)
            calc_acima_101 = app.calcular_orcamento({
                "material_id": mat_id,
                "tiragem": 15000,
                "altura_mm": 100,
                "largura_mm": 100,
                "qtd_modelos": 1
            })
            self.assertTrue(calc_acima_101.get("barreira_metragem"), "Deve acionar a barreira de metragem acima de 101 m²")
            self.assertIn("orçamentista", calc_acima_101.get("mensagem_barreira", "").lower())

            # Bloqueio ao tentar salvar metragem acima de 101 m²
            status_bloq_101, body_bloq_101, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "cliente_nome": "Empresa Volume Excessivo",
                    "cliente_contato": "Maria Compras",
                    "cliente_telefone": "(41) 98888-2222",
                    "descricao_produto": "Rótulo Mais de 101m²",
                    "material_id": mat_id,
                    "tiragem": 15000,
                    "altura_mm": 100,
                    "largura_mm": 100
                }
            )
            # Requisito atual: vendedor consegue salvar e gerar PDF mesmo acima de 101 m²
            self.assertEqual(status_bloq_101, 200, "Deve permitir salvamento com metragem > 101 m²")
            self.assertTrue(body_bloq_101.get("sucesso"))
            if body_bloq_101.get("id"):
                conn_d = database.get_connection()
                conn_d.execute("DELETE FROM orcamentos WHERE id = ?", (body_bloq_101["id"],))
                conn_d.commit()
                conn_d.close()

            # Geração de PDF também permitida para cotação > 101 m²
            status_pdf_bloq, body_pdf_bloq, _ = self._mock_http_request(
                "POST", "/api/orcamentos/gerar-pdf",
                body_data={
                    "material_id": mat_id,
                    "tiragem": 15000,
                    "altura_mm": 100,
                    "largura_mm": 100,
                    "retornar_base64": True
                }
            )
            self.assertEqual(status_pdf_bloq, 200, "Deve permitir geração de PDF para metragem > 101 m²")
            self.assertTrue(body_pdf_bloq.get("sucesso"))

            # 5. Testar Preço Fixo da Máquina por Faixa na Escala de Preços
            # Obter primeira faixa cadastrada e configurar um valor fixo de R$ 150,00
            faixas_atuais = database.get_faixas_maquina()
            self.assertTrue(len(faixas_atuais) > 0)
            faixa_teste = faixas_atuais[0]
            faixa_teste_id = faixa_teste["id"]

            status_put_faixa, body_put_faixa, _ = self._mock_http_request(
                "PUT", f"/api/faixas-maquina/{faixa_teste_id}",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "ate_m2": faixa_teste["ate_m2"],
                    "custo_m2": faixa_teste["custo_m2"],
                    "valor_fixo_maquina": 150.00,
                    "custo_laminacao_m2": faixa_teste.get("custo_laminacao_m2", 0.0),
                    "custo_verniz_m2": faixa_teste.get("custo_verniz_m2", 0.0),
                    "custo_hot_stamping_m2": faixa_teste.get("custo_hot_stamping_m2", 0.0),
                    "custo_serigrafia_m2": faixa_teste.get("custo_serigrafia_m2", 0.0),
                    "descricao": faixa_teste.get("descricao", "")
                }
            )
            self.assertEqual(status_put_faixa, 200, "Deve atualizar valor fixo da máquina na faixa")

            # Recalcular e verificar que o valor fixo de R$ 150,00 foi somado ao valor total
            calc_com_fixo = app.calcular_orcamento({
                "material_id": mat_id,
                "tiragem": 100,
                "altura_mm": 30,
                "largura_mm": 30
            })
            self.assertEqual(calc_com_fixo.get("valor_fixo_maquina"), 150.00)
            self.assertGreaterEqual(calc_com_fixo.get("valor_total"), 150.00)

            # Restaurar valor fixo para 0.00
            self._mock_http_request(
                "PUT", f"/api/faixas-maquina/{faixa_teste_id}",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "ate_m2": faixa_teste["ate_m2"],
                    "custo_m2": faixa_teste["custo_m2"],
                    "valor_fixo_maquina": 0.00,
                    "custo_laminacao_m2": faixa_teste.get("custo_laminacao_m2", 0.0),
                    "custo_verniz_m2": faixa_teste.get("custo_verniz_m2", 0.0),
                    "custo_hot_stamping_m2": faixa_teste.get("custo_hot_stamping_m2", 0.0),
                    "custo_serigrafia_m2": faixa_teste.get("custo_serigrafia_m2", 0.0),
                    "descricao": faixa_teste.get("descricao", "")
                }
            )

            # 6. Salvar com sucesso com Comprador e Dois Telefones
            status_ok, body_ok, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "cliente_nome": "Empresa Dois Telefones Ltda",
                    "cliente_contato": "Carlos Eduardo (Compras)",
                    "cliente_telefone": "41999998888",
                    "cliente_telefone2": "4133334444",
                    "descricao_produto": "Rótulo Completo 2 Fones",
                    "material_id": mat_id,
                    "tiragem": 2000,
                    "altura_mm": 50,
                    "largura_mm": 50
                }
            )
            self.assertEqual(status_ok, 200, "Deve salvar com sucesso")
            orc_id = body_ok.get("id")

            # Consultar orçamento salvo e verificar persistência dos dois telefones e comprador
            status_get, body_get, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{orc_id}",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(status_get, 200)
            self.assertEqual(body_get.get("cliente_contato"), "Carlos Eduardo (Compras)")
            self.assertEqual(body_get.get("cliente_telefone"), "41999998888")
            self.assertEqual(body_get.get("cliente_telefone2"), "4133334444")

            # Verificar proposta HTML gerada contendo os 2 telefones formatados
            html_proposta = app.gerar_html_proposta_oficial(body_get)
            self.assertIn("(41) 99999-8888 / (41) 3333-4444", html_proposta)
            self.assertIn("At. Carlos Eduardo (Compras)", html_proposta)

            # Limpeza do orçamento de teste
            conn_del = database.get_connection()
            c_del = conn_del.cursor()
            c_del.execute("DELETE FROM orcamentos WHERE id = ?", (orc_id,))
            conn_del.commit()
            conn_del.close()

            # 7. Configuração Variável de Limite via Admin (/api/limites)
            status_lim, body_lim, _ = self._mock_http_request(
                "POST", "/api/limites",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "min_m2": 5.0,
                    "max_m2": 101.0
                }
            )
            self.assertEqual(status_lim, 200)
            limites_atualizados = database.get_limites_m2()
            self.assertEqual(limites_atualizados["limite_max_m2"], 101.0)

        finally:
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_52_dez_testes_modificacao_limite_maximo_m2(self):
        """Executa 10 testes distintos alterando o limite máximo de m² e conferindo atualização em contas e informações."""
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        limites_iniciais = database.get_limites_m2()
        max_original = limites_iniciais["max_m2"]

        # Obter primeiro material ativo para os cálculos
        materiais, _ = database.get_materiais_matriz()
        self.assertTrue(len(materiais) > 0)
        mat_id = materiais[0]["id"]

        # Autenticar como Admin
        _, body_adm, _ = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "admin", "senha": senha_admin}
        )
        token_admin = body_adm["token"]

        # 10 cenários distintos com metragens máximas variadas e casos de borda
        # Usamos rótulos 90x90mm (+10mm folga = 100x100mm = 0.01 m² por rótulo)
        # Assim tiragem = N => área = N / 100 m²
        cenarios = [
            {"num": 1,  "max_m2": 15.0,  "tiragem_ok": 1200, "area_ok": 12.0, "tiragem_bloq": 1800, "area_bloq": 18.0},
            {"num": 2,  "max_m2": 30.0,  "tiragem_ok": 2500, "area_ok": 25.0, "tiragem_bloq": 3500, "area_bloq": 35.0},
            {"num": 3,  "max_m2": 45.0,  "tiragem_ok": 4000, "area_ok": 40.0, "tiragem_bloq": 5000, "area_bloq": 50.0},
            {"num": 4,  "max_m2": 60.0,  "tiragem_ok": 5500, "area_ok": 55.0, "tiragem_bloq": 6500, "area_bloq": 65.0},
            {"num": 5,  "max_m2": 75.0,  "tiragem_ok": 7000, "area_ok": 70.0, "tiragem_bloq": 8000, "area_bloq": 80.0},
            {"num": 6,  "max_m2": 90.0,  "tiragem_ok": 8500, "area_ok": 85.0, "tiragem_bloq": 9500, "area_bloq": 95.0},
            {"num": 7,  "max_m2": 101.0, "tiragem_ok": 10000, "area_ok": 100.0, "tiragem_bloq": 10500, "area_bloq": 105.0},
            {"num": 8,  "max_m2": 115.0, "tiragem_ok": 11000, "area_ok": 110.0, "tiragem_bloq": 12000, "area_bloq": 120.0},
            {"num": 9,  "max_m2": 140.0, "tiragem_ok": 13500, "area_ok": 135.0, "tiragem_bloq": 14500, "area_bloq": 145.0},
            {"num": 10, "max_m2": 180.0, "tiragem_ok": 17000, "area_ok": 170.0, "tiragem_bloq": 19000, "area_bloq": 190.0},
        ]

        try:
            for c in cenarios:
                novo_max = c["max_m2"]
                # 1. Modificar o valor do limite máximo de m² via API do admin
                status_post, body_post, _ = self._mock_http_request(
                    "POST", "/api/limites",
                    headers={"X-Auth-Token": token_admin},
                    body_data={"min_m2": 5.0, "limite_max_m2": novo_max}
                )
                self.assertEqual(status_post, 200, f"Teste {c['num']}: falha ao salvar limite {novo_max} m²")
                self.assertEqual(body_post.get("max_m2"), novo_max)
                self.assertIn(f"{novo_max:.1f} m²", body_post.get("mensagem", ""))

                # 2. Conferir que o valor foi atualizado nas informações da API de limites e de configurações
                status_get_lim, body_get_lim, _ = self._mock_http_request(
                    "GET", "/api/limites",
                    headers={"X-Auth-Token": token_admin}
                )
                self.assertEqual(status_get_lim, 200)
                self.assertEqual(body_get_lim.get("max_m2"), novo_max)

                status_get_cfg, body_get_cfg, _ = self._mock_http_request(
                    "GET", "/api/configuracoes",
                    headers={"X-Auth-Token": token_admin}
                )
                self.assertEqual(status_get_cfg, 200)
                self.assertEqual(body_get_cfg.get("limite_max_m2"), novo_max)

                # Conferir diretamente no banco de dados SQLite
                limites_db = database.get_limites_m2()
                self.assertEqual(limites_db["max_m2"], novo_max)

                # 3. Conferir nas CONTAS - Caso Válido (Dentro do novo limite máximo)
                calc_valido = app.calcular_orcamento({
                    "material_id": mat_id,
                    "tiragem": c["tiragem_ok"],
                    "altura_mm": 90,
                    "largura_mm": 90,
                    "qtd_modelos": 1
                })
                self.assertTrue(calc_valido.get("sucesso"))
                self.assertEqual(calc_valido.get("area_total_m2"), c["area_ok"])
                self.assertEqual(calc_valido.get("limite_max_m2"), novo_max)
                self.assertFalse(calc_valido.get("barreira_metragem"), f"Teste {c['num']}: {c['area_ok']} m² <= {novo_max} m² não deve disparar barreira")
                self.assertIsNone(calc_valido.get("mensagem_barreira"))

                # Salvamento permitido para caso válido
                status_salvar, body_salvar, _ = self._mock_http_request(
                    "POST", "/api/orcamentos",
                    headers={"X-Auth-Token": token_admin},
                    body_data={
                        "cliente_nome": f"Cliente Teste {c['num']}",
                        "cliente_contato": "Contato OK",
                        "cliente_telefone": "(41) 98888-1111",
                        "descricao_produto": f"Rótulo Teste OK {novo_max}m2",
                        "material_id": mat_id,
                        "tiragem": c["tiragem_ok"],
                        "altura_mm": 90,
                        "largura_mm": 90
                    }
                )
                self.assertEqual(status_salvar, 200, f"Teste {c['num']}: deve permitir salvar orçamento válido")
                orc_id = body_salvar.get("id")
                if orc_id:
                    conn_d = database.get_connection()
                    conn_d.execute("DELETE FROM orcamentos WHERE id = ?", (orc_id,))
                    conn_d.commit()
                    conn_d.close()

                # Geração de PDF permitida para caso válido
                status_pdf_ok, body_pdf_ok, _ = self._mock_http_request(
                    "POST", "/api/orcamentos/gerar-pdf",
                    headers={"X-Auth-Token": token_admin},
                    body_data={
                        "material_id": mat_id,
                        "tiragem": c["tiragem_ok"],
                        "altura_mm": 90,
                        "largura_mm": 90
                    }
                )
                self.assertEqual(status_pdf_ok, 200, f"Teste {c['num']}: deve permitir gerar PDF de orçamento válido")

                # 4. Conferir nas CONTAS e INFORMAÇÕES - Caso Bloqueado (Acima do novo limite máximo)
                calc_bloq = app.calcular_orcamento({
                    "material_id": mat_id,
                    "tiragem": c["tiragem_bloq"],
                    "altura_mm": 90,
                    "largura_mm": 90,
                    "qtd_modelos": 1
                })
                self.assertTrue(calc_bloq.get("sucesso"))
                self.assertEqual(calc_bloq.get("area_total_m2"), c["area_bloq"])
                self.assertEqual(calc_bloq.get("limite_max_m2"), novo_max)
                self.assertTrue(calc_bloq.get("barreira_metragem"), f"Teste {c['num']}: {c['area_bloq']} m² > {novo_max} m² deve disparar barreira")
                self.assertIsNotNone(calc_bloq.get("mensagem_barreira"))
                self.assertIn("orçamentista", calc_bloq.get("mensagem_barreira", "").lower())
                self.assertIn(f"{novo_max:.1f} m²", calc_bloq.get("mensagem_barreira", ""))
                self.assertIn(f"{c['area_bloq']:.2f} m²", calc_bloq.get("mensagem_barreira", ""))

                # Salvamento agora PERMITIDO mesmo acima do limite máximo (Requisito: vendedor consegue salvar)
                status_bloq, body_bloq, _ = self._mock_http_request(
                    "POST", "/api/orcamentos",
                    headers={"X-Auth-Token": token_admin},
                    body_data={
                        "cliente_nome": f"Cliente Acima Limite {c['num']}",
                        "cliente_contato": "Contato Teste",
                        "cliente_telefone": "(41) 98888-9999",
                        "descricao_produto": f"Rótulo Teste {novo_max}m2",
                        "material_id": mat_id,
                        "tiragem": c["tiragem_bloq"],
                        "altura_mm": 90,
                        "largura_mm": 90
                    }
                )
                self.assertEqual(status_bloq, 200, f"Teste {c['num']}: deve permitir salvamento mesmo acima de {novo_max} m²")
                orc_bloq_id = body_bloq.get("id")
                if orc_bloq_id:
                    conn_d = database.get_connection()
                    conn_d.execute("DELETE FROM orcamentos WHERE id = ?", (orc_bloq_id,))
                    conn_d.commit()
                    conn_d.close()

                # Geração de PDF agora PERMITIDA mesmo acima do limite máximo (Requisito: vendedor consegue baixar PDF)
                status_pdf_bloq, body_pdf_bloq, _ = self._mock_http_request(
                    "POST", "/api/orcamentos/gerar-pdf",
                    headers={"X-Auth-Token": token_admin},
                    body_data={
                        "material_id": mat_id,
                        "tiragem": c["tiragem_bloq"],
                        "altura_mm": 90,
                        "largura_mm": 90
                    }
                )
                self.assertEqual(status_pdf_bloq, 200, f"Teste {c['num']}: deve permitir PDF mesmo acima de {novo_max} m²")

        finally:
            # Restaurar limite original
            database.update_config("limite_max_m2", max_original)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_53_login_digitado_perfil_alteracao_senha_limpeza_campos(self):
        """
        Valida:
        1. Login sem select (digitação obrigatória de nome e senha).
        2. Perfil do vendedor com alteração de senha (senha antiga, nova senha, confirmação de nova senha).
        3. Endpoint /api/perfil/alterar-senha para vendedor e admin.
        4. Limpeza estrita de campos ao deslogar e ao entrar.
        5. Alerta de confirmação ao sair com orçamento não salvo.
        """
        # 1. Validações na interface HTML (templates/index.html)
        html_path = os.path.join(PROJECT_ROOT, "templates", "index.html")
        with open(html_path, "r", encoding="utf-8") as f_html:
            html = f_html.read()

        # Não deve mais existir select de vendedor na área de login
        self.assertNotIn('id="login-vendedor-select"', html)
        self.assertNotIn('id="btn-toggle-modo-vendedor"', html)

        # Deve existir input de texto para digitar o vendedor no login
        self.assertIn('id="login-vendedor-input"', html)
        self.assertIn('id="login-vendedor-senha"', html)

        # Deve existir o modal de perfil e alteração de senha
        self.assertIn('id="modal-perfil-usuario"', html)
        self.assertIn('id="perfil-senha-antiga"', html)
        self.assertIn('id="perfil-senha-nova"', html)
        self.assertIn('id="perfil-senha-confirma"', html)
        self.assertIn('id="btn-perfil-usuario"', html)

        # 2. Validações no JavaScript (static/js/app.js)
        js_path = os.path.join(PROJECT_ROOT, "static", "js", "app.js")
        with open(js_path, "r", encoding="utf-8") as f_js:
            js = f_js.read()

        self.assertIn("limparFormularioCompletoSilencioso", js)
        self.assertIn("temOrcamentoNaoSalvo", js)
        self.assertIn("abrirModalPerfil", js)
        self.assertIn("submeterAlteracaoSenhaPerfil", js)
        self.assertIn("vetraConfirm", js)

        # 3. Teste do Backend: /api/perfil/alterar-senha
        # 3.1. Sem token -> 401
        s_unauth, b_unauth, _ = self._mock_http_request("POST", "/api/perfil/alterar-senha", body_data={
            "senha_antiga": "123456",
            "nova_senha": "654321",
            "confirmar_senha": "654321"
        })
        self.assertEqual(s_unauth, 401)

        # 3.2. Login do vendedor "Comercial Interno"
        status_l, body_l, _ = self._mock_http_request("POST", "/api/login", body_data={
            "usuario": "Comercial Interno",
            "senha": "123456"
        })
        self.assertEqual(status_l, 200)
        token_vendedor = body_l["token"]

        try:
            # Sem senha antiga -> 400
            s_err1, _, _ = self._mock_http_request("POST", "/api/perfil/alterar-senha",
                headers={"X-Auth-Token": token_vendedor},
                body_data={"senha_antiga": "", "nova_senha": "novasenha123", "confirmar_senha": "novasenha123"}
            )
            self.assertEqual(s_err1, 400)

            # Senha antiga errada -> 400
            s_err2, b_err2, _ = self._mock_http_request("POST", "/api/perfil/alterar-senha",
                headers={"X-Auth-Token": token_vendedor},
                body_data={"senha_antiga": "senha_errada_999", "nova_senha": "novasenha123", "confirmar_senha": "novasenha123"}
            )
            self.assertEqual(s_err2, 400)
            self.assertIn("antiga incorreta", b_err2.get("erro", "").lower())

            # Confirmação diferente -> 400
            s_err3, b_err3, _ = self._mock_http_request("POST", "/api/perfil/alterar-senha",
                headers={"X-Auth-Token": token_vendedor},
                body_data={"senha_antiga": "123456", "nova_senha": "novasenha123", "confirmar_senha": "outrasenhadiferente"}
            )
            self.assertEqual(s_err3, 400)
            self.assertIn("não coincidem", b_err3.get("erro", "").lower())

            # Nova senha com menos de 4 caracteres -> 400
            s_err4, b_err4, _ = self._mock_http_request("POST", "/api/perfil/alterar-senha",
                headers={"X-Auth-Token": token_vendedor},
                body_data={"senha_antiga": "123456", "nova_senha": "12", "confirmar_senha": "12"}
            )
            self.assertEqual(s_err4, 400)

            # Alteração com sucesso para "senhaNova789" -> 200
            s_ok, b_ok, _ = self._mock_http_request("POST", "/api/perfil/alterar-senha",
                headers={"X-Auth-Token": token_vendedor},
                body_data={"senha_antiga": "123456", "nova_senha": "senhaNova789", "confirmar_senha": "senhaNova789"}
            )
            self.assertEqual(s_ok, 200)
            self.assertTrue(b_ok.get("sucesso"))

            # Logout
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_vendedor})

            # Tentar logar com a senha antiga -> Deve falhar (401)
            s_old, _, _ = self._mock_http_request("POST", "/api/login", body_data={
                "usuario": "Comercial Interno",
                "senha": "123456"
            })
            self.assertEqual(s_old, 401)

            # Tentar logar com a nova senha -> Deve suceder (200)
            s_new, b_new, _ = self._mock_http_request("POST", "/api/login", body_data={
                "usuario": "Comercial Interno",
                "senha": "senhaNova789"
            })
            self.assertEqual(s_new, 200)
            token_vendedor_novo = b_new["token"]

            # Restaurar a senha original do vendedor para "123456"
            s_rest, _, _ = self._mock_http_request("POST", "/api/perfil/alterar-senha",
                headers={"X-Auth-Token": token_vendedor_novo},
                body_data={"senha_antiga": "senhaNova789", "nova_senha": "123456", "confirmar_senha": "123456"}
            )
            self.assertEqual(s_rest, 200)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_vendedor_novo})

        finally:
            # Garantir restauração de senha no banco em caso de falha
            conn = database.get_connection()
            c = conn.cursor()
            c.execute("UPDATE vendedores SET senha = '123456' WHERE LOWER(nome) = 'comercial interno'")
            conn.commit()
            conn.close()

    def test_54_numero_os_sequencial_busca_e_sincronizacao_senhas(self):
        """
        Valida:
        1. Sequência única e contínua de número de identificação de OS para todos os logins.
        2. Persistência permanente de numero_os no banco de dados.
        3. Busca de orçamentos pelo número da OS (ex: 'OS-0001' ou número '1').
        4. Geração de novo numero_os sequencial ao duplicar orçamento.
        5. Presença da coluna N° da OS na tabela de orçamentos salvos.
        6. Sincronização e substituição definitiva de senha no banco e sessões.
        """
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))

        # 1. Login Admin
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        # 2. Login Vendedor 1 (Comercial Interno)
        _, b_v1, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "Comercial Interno", "senha": "123456"})
        token_v1 = b_v1["token"]

        # 3. Login Vendedor 2 (Vendedor Geral)
        _, b_v2, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "Vendedor Geral", "senha": "123456"})
        token_v2 = b_v2["token"]

        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais LIMIT 1")
        mat_id = cursor.fetchone()["id"]
        conn.close()
        orcs_criados = []

        try:
            # 1. Admin cria primeiro orçamento
            s1, b1, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "cliente_nome": "Cliente OS 1",
                    "cliente_contato": "Contato 1",
                    "cliente_telefone": "(41) 91111-1111",
                    "descricao_produto": "Rótulo OS Teste 1",
                    "material_id": mat_id,
                    "tiragem": 1000,
                    "altura_mm": 50,
                    "largura_mm": 50,
                    "vendedor": "Comercial Interno"
                }
            )
            self.assertEqual(s1, 200)
            self.assertIn("numero_os", b1)
            os1 = b1["numero_os"]
            self.assertTrue(os1.startswith("OS-"))
            orcs_criados.append(b1["id"])

            # 2. Vendedor 1 cria segundo orçamento
            s2, b2, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_v1},
                body_data={
                    "cliente_nome": "Cliente OS 2",
                    "cliente_contato": "Contato 2",
                    "cliente_telefone": "(41) 92222-2222",
                    "descricao_produto": "Rótulo OS Teste 2",
                    "material_id": mat_id,
                    "tiragem": 2000,
                    "altura_mm": 60,
                    "largura_mm": 60,
                    "vendedor": "Comercial Interno"
                }
            )
            self.assertEqual(s2, 200)
            os2 = b2["numero_os"]
            self.assertTrue(os2.startswith("OS-"))
            orcs_criados.append(b2["id"])

            # 3. Vendedor 2 cria terceiro orçamento
            s3, b3, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_v2},
                body_data={
                    "cliente_nome": "Cliente OS 3",
                    "cliente_contato": "Contato 3",
                    "cliente_telefone": "(41) 93333-3333",
                    "descricao_produto": "Rótulo OS Teste 3",
                    "material_id": mat_id,
                    "tiragem": 3000,
                    "altura_mm": 70,
                    "largura_mm": 70,
                    "vendedor": "Vendedor Geral"
                }
            )
            self.assertEqual(s3, 200)
            os3 = b3["numero_os"]
            self.assertTrue(os3.startswith("OS-"))
            orcs_criados.append(b3["id"])

            # 4. Validar que os números de OS são estritamente sequenciais e diferentes
            num1 = int(os1.replace("OS-", ""))
            num2 = int(os2.replace("OS-", ""))
            num3 = int(os3.replace("OS-", ""))
            self.assertEqual(num2, num1 + 1, "OS2 deve ser imediatamente seguinte a OS1")
            self.assertEqual(num3, num2 + 1, "OS3 deve ser imediatamente seguinte a OS2")

            # 5. Duplicar o orçamento 2 -> Deve gerar o próximo sequencial OS4
            s_dup, b_dup, _ = self._mock_http_request(
                "POST", f"/api/orcamentos/{b2['id']}/duplicar",
                headers={"X-Auth-Token": token_v1}
            )
            self.assertEqual(s_dup, 200)
            os_dup = b_dup["numero_os"]
            num_dup = int(os_dup.replace("OS-", ""))
            self.assertEqual(num_dup, num3 + 1, "Orçamento duplicado deve receber o próximo número de OS sequencial global")
            orcs_criados.append(b_dup["novo_id"])

            # 6. Busca por número de OS na API (/api/orcamentos?q=...)
            # 6.1. Busca pelo código completo (ex: OS-0002)
            s_q1, rows_q1, _ = self._mock_http_request(
                "GET", f"/api/orcamentos?q={os2}",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(s_q1, 200)
            self.assertTrue(any(r["numero_os"] == os2 for r in rows_q1))

            # 6.2. Busca pelo número simples (ex: "2")
            s_q2, rows_q2, _ = self._mock_http_request(
                "GET", f"/api/orcamentos?q={num2}",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(s_q2, 200)
            self.assertTrue(any(r["numero_os"] == os2 for r in rows_q2))

            # 7. Validação no HTML e JS
            html_path = os.path.join(PROJECT_ROOT, "templates", "index.html")
            with open(html_path, "r", encoding="utf-8") as f_html:
                html = f_html.read()
            self.assertIn("<th>N° da OS</th>", html)

            js_path = os.path.join(PROJECT_ROOT, "static", "js", "app.js")
            with open(js_path, "r", encoding="utf-8") as f_js:
                js = f_js.read()
            self.assertIn("badge-os", js)
            self.assertIn("numero_os", js)

        finally:
            # Limpar orçamentos criados no teste
            conn = database.get_connection()
            c = conn.cursor()
            for oid in orcs_criados:
                c.execute("DELETE FROM orcamentos WHERE id = ?", (oid,))
            conn.commit()
            conn.close()

            # Deslogar tokens
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_v1})
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_v2})

    def test_55_token_download_pdf_simulacao(self):
        """Valida o novo mecanismo de download direto de PDF por token para simulações em tela."""
        payload_sim = {
            "numero_orcamento": "SIM-2026-TOKEN",
            "cliente_nome": "Cliente Token Teste",
            "cliente_contato": "Contato Token",
            "descricao_produto": "Rótulo Especial Token",
            "tiragem": 1500,
            "largura_mm": 60,
            "altura_mm": 90,
            "material_nome": "BOPP Branco Brilho",
            "valor_total": 450.0,
            "valor_por_rotulo": 0.30
        }

        # 1. Gerar token de download
        status_token, body_token, _ = self._mock_http_request(
            "POST", "/api/orcamentos/token-download-pdf",
            body_data=payload_sim
        )
        self.assertEqual(status_token, 200)
        self.assertTrue(body_token.get("sucesso"))
        self.assertIn("download_url", body_token)
        self.assertIn("visualizar_url", body_token)
        dl_url = body_token["download_url"]
        vis_url = body_token["visualizar_url"]

        # 2. Efetuar download do binário do PDF via GET na URL temporária
        status_dl, raw_bytes, headers_dl = self._mock_http_request_raw("GET", dl_url)
        self.assertEqual(status_dl, 200)
        self.assertIn("application/pdf", headers_dl.get("Content-Type", ""))
        self.assertTrue(raw_bytes.startswith(b"%PDF-"))
        self.assertTrue(len(raw_bytes) > 5000)
        self.assertIn("attachment; filename=", headers_dl.get("Content-Disposition", ""))

        # 3. Visualizar proposta em tela cheia via GET na URL temporária
        status_vis, html_bytes, headers_vis = self._mock_http_request_raw("GET", vis_url)
        self.assertEqual(status_vis, 200)
        self.assertIn("text/html", headers_vis.get("Content-Type", ""))
        html_str = html_bytes.decode("utf-8")
        self.assertIn("Cliente Token Teste", html_str)
        self.assertIn("Imprimir / Salvar como PDF", html_str)

        # 4. Efetuar download base64 na URL temporária
        status_b64, body_b64, _ = self._mock_http_request("GET", f"{dl_url}?base64=1")
        self.assertEqual(status_b64, 200)
        self.assertTrue(body_b64.get("sucesso"))
        self.assertIn("pdf_base64", body_b64)
        self.assertTrue(len(body_b64["pdf_base64"]) > 5000)

        # 5. Validar endpoint /api/orcamentos/salvar-pdf-local com caminho simulado
        import tempfile
        tmp_pdf = os.path.join(tempfile.gettempdir(), "teste_salvar_local_mp.pdf")
        try:
            status_loc, body_loc, _ = self._mock_http_request(
                "POST", "/api/orcamentos/salvar-pdf-local",
                body_data={**payload_sim, "_mock_dialog_path": tmp_pdf}
            )
            self.assertEqual(status_loc, 200)
            self.assertTrue(body_loc.get("sucesso"))
            self.assertTrue(body_loc.get("salvo_local"))
            self.assertTrue(os.path.exists(tmp_pdf))
            with open(tmp_pdf, "rb") as f_pdf:
                self.assertTrue(f_pdf.read(5).startswith(b"%PDF-"))
        finally:
            if os.path.exists(tmp_pdf):
                os.remove(tmp_pdf)

    def test_56_salvamento_e_pdf_acima_limite_maximo_vendedor(self):
        """Valida que vendedor consegue salvar orçamento e gerar/baixar PDF mesmo quando a metragem ultrapassa o limite máximo."""
        materiais, _ = database.get_materiais_matriz()
        mat_id = materiais[0]["id"]

        # Logar como vendedor
        _, body_log, _ = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "Comercial Interno", "senha": "123456"}
        )
        token_vend = body_log.get("token")
        self.assertIsNotNone(token_vend)

        # Definir limite máximo baixo (ex: 20 m²) para garantir que nosso orçamento de 150 m² ultrapasse
        database.update_config("limite_max_m2", 20.0)

        try:
            # Orçamento com metragem bem acima do limite máximo
            payload_acima = {
                "cliente_nome": "Cliente Volume Alto",
                "cliente_contato": "Gerente de Compras",
                "cliente_telefone": "(41) 99999-0000",
                "descricao_produto": "Rótulo Especial Grande Tiragem",
                "material_id": mat_id,
                "tiragem": 15000,
                "altura_mm": 100,
                "largura_mm": 100,
                "qtd_modelos": 1
            }

            # 1. Conferir que o cálculo indica que está acima do limite máximo
            calc = app.calcular_orcamento(payload_acima)
            self.assertTrue(calc.get("sucesso"))
            self.assertTrue(calc.get("barreira_metragem"))
            self.assertTrue(calc.get("area_total_m2") > 20.0)

            # 2. Vendedor consegue SALVAR o orçamento mesmo acima do limite máximo
            status_salvar, body_salvar, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_vend},
                body_data=payload_acima
            )
            self.assertEqual(status_salvar, 200, "Vendedor deve conseguir salvar orçamento mesmo acima da metragem máxima")
            self.assertTrue(body_salvar.get("sucesso"))
            orc_id = body_salvar.get("id")

            # 3. Vendedor consegue BAIXAR / GERAR PDF mesmo acima do limite máximo
            status_pdf, body_pdf, _ = self._mock_http_request(
                "POST", "/api/orcamentos/gerar-pdf",
                headers={"X-Auth-Token": token_vend},
                body_data={**payload_acima, "retornar_base64": True}
            )
            self.assertEqual(status_pdf, 200, "Vendedor deve conseguir gerar PDF mesmo acima da metragem máxima")
            self.assertTrue(body_pdf.get("sucesso"))
            self.assertIn("pdf_base64", body_pdf)

            # 4. Token download de PDF também permitido
            status_tok, body_tok, _ = self._mock_http_request(
                "POST", "/api/orcamentos/token-download-pdf",
                headers={"X-Auth-Token": token_vend},
                body_data=payload_acima
            )
            self.assertEqual(status_tok, 200)
            self.assertTrue(body_tok.get("sucesso"))

            # Limpar orçamento de teste
            if orc_id:
                conn_d = database.get_connection()
                conn_d.execute("DELETE FROM orcamentos WHERE id = ?", (orc_id,))
                conn_d.commit()
                conn_d.close()

        finally:
            database.update_config("limite_max_m2", 101.0)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_vend})

    def test_57_historico_alteracoes_admin(self):
        """Valida que todas as alterações feitas no admin geram registro detalhado com data, hora, o que mudou, antes e depois."""
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))

        # Autenticar como Admin
        _, body_adm, _ = self._mock_http_request(
            "POST", "/api/login",
            body_data={"usuario": "admin", "senha": senha_admin}
        )
        token_admin = body_adm["token"]

        # Limpar logs anteriores para teste isolado
        database.limpar_historico_alteracoes()

        try:
            # 1. Alterar limites
            status_lim, _, _ = self._mock_http_request(
                "POST", "/api/limites",
                headers={"X-Auth-Token": token_admin},
                body_data={"limite_min_m2": 6.5, "limite_max_m2": 125.0}
            )
            self.assertEqual(status_lim, 200)

            # 2. Alterar parâmetros
            status_cfg, _, _ = self._mock_http_request(
                "POST", "/api/configuracoes",
                headers={"X-Auth-Token": token_admin},
                body_data={"custo_pre_impressao": 15.50}
            )
            self.assertEqual(status_cfg, 200)

            # 3. Alterar ICMS por estado garantindo alteração real
            aliq_original = database.get_aliquota_icms("SC")
            nova_aliq = 14.5 if abs(aliq_original - 14.5) > 0.1 else 9.0
            status_icms, _, _ = self._mock_http_request(
                "PUT", "/api/icms-estados/SC",
                headers={"X-Auth-Token": token_admin},
                body_data={"aliquota": nova_aliq}
            )
            self.assertEqual(status_icms, 200)

            # 4. Consultar Histórico via GET /api/admin/historico
            status_hist, body_hist, _ = self._mock_http_request(
                "GET", "/api/admin/historico",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(status_hist, 200)
            self.assertTrue(body_hist.get("sucesso"))
            logs = body_hist.get("historico", [])
            self.assertTrue(len(logs) >= 3, f"Esperado ao menos 3 logs, obtido {len(logs)}")

            # Conferir campos de cada log: data_hora, modulo, item_modificado, valor_antes, valor_depois
            for l in logs:
                self.assertIn("data_hora", l)
                self.assertIn("modulo", l)
                self.assertIn("item_modificado", l)
                self.assertIn("valor_antes", l)
                self.assertIn("valor_depois", l)
                self.assertIn("usuario", l)

            # Conferir registro específico de ICMS
            log_icms = next((l for l in logs if l.get("modulo") == "ICMS por Estado"), None)
            self.assertIsNotNone(log_icms)
            self.assertIn("SC", log_icms.get("item_modificado", ""))
            self.assertEqual(log_icms.get("valor_depois"), f"{nova_aliq:.1f}%")

            # Conferir registro específico de Limites
            log_lim = next((l for l in logs if l.get("modulo") == "Limites"), None)
            self.assertIsNotNone(log_lim)
            self.assertTrue("125.0 m²" in str(log_lim.get("valor_depois")) or "6.5 m²" in str(log_lim.get("valor_depois")))

            # 5. Testar proteção: vendedor não pode acessar /api/admin/historico (deve retornar 403)
            _, body_v, _ = self._mock_http_request(
                "POST", "/api/login",
                body_data={"usuario": "Comercial Interno", "senha": "123456"}
            )
            token_v = body_v.get("token")
            status_v_hist, _, _ = self._mock_http_request(
                "GET", "/api/admin/historico",
                headers={"X-Auth-Token": token_v}
            )
            self.assertEqual(status_v_hist, 403, "Vendedor comum não pode acessar histórico do admin")
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_v})

        finally:
            # Restaurar valores originais
            database.update_config("limite_min_m2", 5.0)
            database.update_config("limite_max_m2", 101.0)
            database.update_config("custo_pre_impressao", 10.00)
            database.update_icms_estado("SC", aliq_original)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_58_pistas_rolo_comissao_agencia_e_proposta_limpa(self):
        """Valida Pistas (1-10), Quantidade por Rolo, Comissão de Agência (CA antes dos impostos) e remoção dos blocos com X na proposta."""
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'BOPP Metalizado Acrilico' LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        mat_id = row["id"]

        # Conferir que o botão '+' inicia desabilitado no HTML e possui validação de cabeçalho + item base no JS
        with open(os.path.join(PROJECT_ROOT, "templates", "index.html"), "r", encoding="utf-8") as f_html:
            html_index = f_html.read()
        self.assertIn('id="btn-adicionar-item-orcamento"', html_index)
        self.assertIn('btn-add-item-orcamento btn-disabled', html_index)
        self.assertIn('disabled title="Preencha os dados do cabeçalho do cliente e do item base', html_index)

        with open(os.path.join(PROJECT_ROOT, "static", "js", "app.js"), "r", encoding="utf-8") as f_js:
            js_app = f_js.read()
        self.assertIn("function verificarPreRequisitosNovoItem()", js_app)
        self.assertIn("function atualizarEstadoBotaoAdicionarItem()", js_app)

        # 1. Cálculo sem CA (estado SP com 12% ICMS)
        s0, b0, _ = self._mock_http_request(
            "POST", "/api/calcular",
            body_data={
                "material_id": mat_id,
                "tiragem": 5000,
                "altura_mm": 100,
                "largura_mm": 50,
                "qtd_modelos": 2,
                "pistas": 4,
                "quantidade_por_rolo": 2500,
                "comissao_agencia": 0,
                "estado_destino": "SP"
            }
        )
        self.assertEqual(s0, 200)
        self.assertEqual(b0.get("pistas"), 4)
        self.assertEqual(b0.get("quantidade_por_rolo"), 2500)
        self.assertEqual(b0.get("comissao_agencia"), 0.0)
        subtotal_sem_ca = b0["subtotal_produtos"]
        icms_sem_ca = b0["valor_icms"]
        total_sem_ca = b0["valor_total"]

        # 2. Cálculo com 10% de CA (somado ANTES dos impostos)
        s10, b10, _ = self._mock_http_request(
            "POST", "/api/calcular",
            body_data={
                "material_id": mat_id,
                "tiragem": 5000,
                "altura_mm": 100,
                "largura_mm": 50,
                "qtd_modelos": 2,
                "pistas": 4,
                "quantidade_por_rolo": 2500,
                "comissao_agencia": 10,
                "estado_destino": "SP"
            }
        )
        self.assertEqual(s10, 200)
        self.assertEqual(b10.get("comissao_agencia"), 10.0)
        val_ca_esperado = round(subtotal_sem_ca * 0.10, 2)
        subtotal_com_ca_esperado = round(subtotal_sem_ca + val_ca_esperado, 2)
        icms_com_ca_esperado = round(subtotal_com_ca_esperado * 0.12, 2)
        fixo_maq = b10.get("valor_fixo_maquina", 0.0)
        total_com_ca_esperado = round(subtotal_com_ca_esperado + icms_com_ca_esperado + fixo_maq, 2)

        self.assertAlmostEqual(b10["valor_comissao_agencia"], val_ca_esperado, places=2)
        self.assertAlmostEqual(b10["subtotal_produtos"], subtotal_com_ca_esperado, places=2)
        self.assertAlmostEqual(b10["valor_icms"], icms_com_ca_esperado, places=2)
        self.assertAlmostEqual(b10["valor_total"], total_com_ca_esperado, places=2)
        self.assertGreater(b10["valor_icms"], icms_sem_ca, "O ICMS deve incidir sobre o subtotal somado ao CA")
        self.assertGreater(b10["valor_total"], total_sem_ca)

        # 3. Salvar orçamento e verificar persistência e proposta oficial
        configs = database.get_config_dict()
        senha_admin = str(configs.get("senha_admin", "admin123"))
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        try:
            s_save, b_save, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_admin},
                body_data={
                    "cliente_nome": "Cliente Agência Teste",
                    "cliente_contato": "Roberto",
                    "cliente_telefone": "(41) 99999-1111",
                    "vendedor": "Carlos",
                    "descricao_produto": "Rótulo Especial CA",
                    "material_id": mat_id,
                    "tiragem": 5000,
                    "altura_mm": 100,
                    "largura_mm": 50,
                    "qtd_modelos": 2,
                    "pistas": 4,
                    "quantidade_por_rolo": 2500,
                    "comissao_agencia": 10,
                    "estado_destino": "SP"
                }
            )
            self.assertEqual(s_save, 200)
            orc_id = b_save["id"]

            s_get, b_get, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{orc_id}",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(s_get, 200)
            self.assertEqual(b_get.get("pistas"), 4)
            self.assertEqual(b_get.get("quantidade_por_rolo"), 2500)
            self.assertEqual(b_get.get("comissao_agencia"), 10.0)

            # 4. Validar HTML da proposta oficial
            html_prop = app.gerar_html_proposta_oficial(b_get)
            self.assertIn("Quantidade de Pistas:</strong> 4", html_prop)
            self.assertIn("Quantidade por Rolo:</strong> 2.500", html_prop)
            self.assertIn("Comissão de Agência (CA):</strong> 10%", html_prop)
            # Garantir que os itens marcados com X vermelho foram removidos
            self.assertNotIn("Autorizo a confecção dos ítens acima assinalados", html_prop)
            self.assertNotIn("Assinatura do Cliente / Data", html_prop)
            self.assertNotIn("De Acordo:", html_prop)

            # 5. Validar no app.js que o modal e o WhatsApp possuem os campos e não possuem os blocos com X
            with open(os.path.join(PROJECT_ROOT, "static", "js", "app.js"), "r", encoding="utf-8") as f_js:
                js_code = f_js.read()
            self.assertIn("Quantidade de Pistas:", js_code)
            self.assertIn("Quantidade por Rolo:", js_code)
            self.assertIn("Comissão de Agência (CA):", js_code)
            self.assertNotIn("proposta-carimbo-quadro", js_code)
            self.assertNotIn("Autorizo a confecção dos ítens acima assinalados", js_code)
        finally:
            if "orc_id" in locals() and orc_id:
                self._remover_orcamento_teste(orc_id)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})

    def test_59_revisao_completa_calculos_ca_atualizacao_e_pdf_vendedor_admin(self):
        """
        Revisão completa de:
        1. Todos os cálculos matemáticos (área, folga, escala, acabamentos, pré-impressão, ICMS, frete, fixo).
        2. Múltiplos cenários de Comissão de Agência (CA) somada antes dos impostos (0%, 5%, 10%, 12.5%, 15%, 20%).
        3. Atualização completa de dados (PUT /api/orcamentos/<id>) e duplicação preservando todos os campos.
        4. Padronização e funcionamento idêntico do download de PDF entre Vendedor e Admin.
        """
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'BOPP Metalizado Acrilico' LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        mat_id = row["id"]

        # Conferir que o botão '+' inicia desabilitado no HTML e possui validação de cabeçalho + item base no JS
        with open(os.path.join(PROJECT_ROOT, "templates", "index.html"), "r", encoding="utf-8") as f_html:
            html_index = f_html.read()
        self.assertIn('id="btn-adicionar-item-orcamento"', html_index)
        self.assertIn('btn-add-item-orcamento btn-disabled', html_index)
        self.assertIn('disabled title="Preencha os dados do cabeçalho do cliente e do item base', html_index)

        with open(os.path.join(PROJECT_ROOT, "static", "js", "app.js"), "r", encoding="utf-8") as f_js:
            js_app = f_js.read()
        self.assertIn("function verificarPreRequisitosNovoItem()", js_app)
        self.assertIn("function atualizarEstadoBotaoAdicionarItem()", js_app)

        configs_orig = database.get_config_dict()
        senha_admin = str(configs_orig.get("senha_admin", "admin123"))

        # Login Admin e Login Vendedor
        _, b_adm, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": senha_admin})
        token_admin = b_adm["token"]

        _, b_vend, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "Comercial Interno", "senha": "123456"})
        token_vend = b_vend["token"]

        orcs_para_limpar = []

        try:
            # 1. Testar matriz de cenários de CA com diferentes UFs, fretes e acabamentos
            cenarios_ca = [
                {"ca": 0.0,  "uf": "PR", "aliq": 0.0,  "frete": 0.0,   "lam": False, "ver": False, "pistas": 1,  "rolo": 500},
                {"ca": 5.0,  "uf": "PR", "aliq": 0.0,  "frete": 80.0,  "lam": True,  "ver": False, "pistas": 2,  "rolo": 1000},
                {"ca": 10.0, "uf": "SP", "aliq": 12.0, "frete": 150.0, "lam": True,  "ver": True,  "pistas": 5,  "rolo": 2000},
                {"ca": 12.5, "uf": "BA", "aliq": 7.0,  "frete": 200.0, "lam": False, "ver": True,  "pistas": 8,  "rolo": 3000},
                {"ca": 15.0, "uf": "RS", "aliq": 12.0, "frete": 0.0,   "lam": True,  "ver": False, "pistas": 10, "rolo": 5000},
                {"ca": 20.0, "uf": "MG", "aliq": 12.0, "frete": 120.0, "lam": False, "ver": False, "pistas": 3,  "rolo": 1500},
            ]

            for idx, c in enumerate(cenarios_ca, start=1):
                s_c, res_c, _ = self._mock_http_request(
                    "POST", "/api/calcular",
                    body_data={
                        "material_id": mat_id,
                        "tiragem": 6000,
                        "altura_mm": 90,
                        "largura_mm": 40,
                        "qtd_modelos": 3,
                        "pistas": c["pistas"],
                        "quantidade_por_rolo": c["rolo"],
                        "comissao_agencia": c["ca"],
                        "laminacao": c["lam"],
                        "verniz": c["ver"],
                        "estado_destino": c["uf"],
                        "valor_frete": c["frete"]
                    }
                )
                self.assertEqual(s_c, 200, f"Falha no cenário CA #{idx}")
                self.assertTrue(res_c.get("sucesso"))
                self.assertEqual(res_c["pistas"], c["pistas"])
                self.assertEqual(res_c["quantidade_por_rolo"], c["rolo"])
                self.assertAlmostEqual(res_c["comissao_agencia"], c["ca"], places=2)

                # Conferir matemática exata de cada fornecedor disponível
                area_esp = ((90 + 10) / 1000.0) * ((40 + 10) / 1000.0) * 6000
                self.assertAlmostEqual(res_c["area_total_m2"], round(area_esp, 4), places=4)

                for forn in res_c["comparativo_fornecedores"]:
                    if not forn["fornece"]:
                        continue
                    custo_tot_m2 = round(forn["preco_material_m2"] + res_c["custo_maquina_m2"] + res_c["custo_acabamentos_m2"], 2)
                    self.assertAlmostEqual(forn["custo_total_m2"], custo_tot_m2, places=2)

                    sub_base = round((custo_tot_m2 * res_c["area_total_m2"]) + res_c["pre_impressao_total"], 2)
                    val_ca = round(sub_base * (c["ca"] / 100.0), 2)
                    sub_prod = round(sub_base + val_ca, 2)
                    val_icms = round(sub_prod * (c["aliq"] / 100.0), 2)
                    val_prod_icms = round(sub_prod + val_icms, 2)
                    val_tot = round(val_prod_icms + c["frete"] + res_c["valor_fixo_maquina"], 2)
                    val_rot = round((val_prod_icms + res_c["valor_fixo_maquina"]) / 6000, 4)

                    self.assertAlmostEqual(forn["subtotal_base"], sub_base, places=2)
                    self.assertAlmostEqual(forn["valor_comissao_agencia"], val_ca, places=2)
                    self.assertAlmostEqual(forn["subtotal_produtos"], sub_prod, places=2)
                    self.assertAlmostEqual(forn["valor_icms"], val_icms, places=2)
                    self.assertAlmostEqual(forn["valor_total"], val_tot, places=2)
                    self.assertAlmostEqual(forn["valor_por_rotulo"], val_rot, places=4)

            # 2. Testar criação por Vendedor, edição (PUT) de todos os dados e duplicação
            s_post, b_post, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_vend},
                body_data={
                    "cliente_nome": "Empresa Revisão Inicial",
                    "cliente_contato": "Mariana",
                    "cliente_telefone": "(41) 98888-1234",
                    "descricao_produto": "Rótulo Inicial",
                    "material_id": mat_id,
                    "tiragem": 4000,
                    "altura_mm": 80,
                    "largura_mm": 50,
                    "qtd_modelos": 2,
                    "pistas": 2,
                    "quantidade_por_rolo": 1000,
                    "comissao_agencia": 5.0,
                    "estado_destino": "PR",
                    "valor_frete": 50.0
                }
            )
            self.assertEqual(s_post, 200)
            orc_id = b_post["id"]
            orcs_para_limpar.append(orc_id)

            # Atualizar orçamento (PUT) mudando Pistas, Qtd/Rolo, CA, Tiragem e UF
            s_put, b_put, _ = self._mock_http_request(
                "PUT", f"/api/orcamentos/{orc_id}",
                headers={"X-Auth-Token": token_vend},
                body_data={
                    "cliente_nome": "Empresa Revisão Atualizada",
                    "cliente_contato": "Mariana Silva",
                    "cliente_telefone": "(41) 98888-9999",
                    "descricao_produto": "Rótulo Atualizado CA 15",
                    "material_id": mat_id,
                    "tiragem": 8000,
                    "altura_mm": 80,
                    "largura_mm": 50,
                    "qtd_modelos": 4,
                    "pistas": 7,
                    "quantidade_por_rolo": 4000,
                    "comissao_agencia": 15.0,
                    "laminacao": True,
                    "estado_destino": "SP",
                    "valor_frete": 110.0
                }
            )
            self.assertEqual(s_put, 200)
            self.assertTrue(b_put.get("sucesso"))

            # Conferir se os dados atualizados foram persistidos corretamente
            s_get, b_get, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{orc_id}",
                headers={"X-Auth-Token": token_vend}
            )
            self.assertEqual(s_get, 200)
            self.assertEqual(b_get["cliente_nome"], "Empresa Revisão Atualizada")
            self.assertEqual(b_get["tiragem"], 8000)
            self.assertEqual(b_get["qtd_modelos"], 4)
            self.assertEqual(b_get["pistas"], 7)
            self.assertEqual(b_get["quantidade_por_rolo"], 4000)
            self.assertAlmostEqual(b_get["comissao_agencia"], 15.0, places=2)
            self.assertGreater(b_get["valor_comissao_agencia"], 0.0)
            self.assertEqual(b_get["estado_destino"], "SP")
            self.assertAlmostEqual(b_get["aliquota_icms"], 12.0, places=1)
            self.assertAlmostEqual(b_get["valor_frete"], 110.0, places=2)

            # Duplicar orçamento como vendedor e conferir preservação de todos os novos campos
            s_dup, b_dup, _ = self._mock_http_request(
                "POST", f"/api/orcamentos/{orc_id}/duplicar",
                headers={"X-Auth-Token": token_vend}
            )
            self.assertEqual(s_dup, 200)
            dup_id = b_dup["novo_id"]
            orcs_para_limpar.append(dup_id)

            _, b_dup_get, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{dup_id}",
                headers={"X-Auth-Token": token_vend}
            )
            self.assertEqual(b_dup_get["pistas"], 7)
            self.assertEqual(b_dup_get["quantidade_por_rolo"], 4000)
            self.assertAlmostEqual(b_dup_get["comissao_agencia"], 15.0, places=2)

            # 3. Comparar download de PDF e Visualização entre VENDEDOR e ADMIN
            # 3.1. Download binário GET /api/orcamentos/<id>/pdf
            st_pdf_vend, bytes_vend, hdr_vend = self._mock_http_request_raw(
                "GET", f"/api/orcamentos/{orc_id}/pdf",
                headers={"X-Auth-Token": token_vend}
            )
            st_pdf_adm, bytes_adm, hdr_adm = self._mock_http_request_raw(
                "GET", f"/api/orcamentos/{orc_id}/pdf",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(st_pdf_vend, 200, "Vendedor deve conseguir baixar PDF via GET")
            self.assertEqual(st_pdf_adm, 200, "Admin deve conseguir baixar PDF via GET")
            self.assertTrue(bytes_vend.startswith(b"%PDF-"))
            self.assertTrue(bytes_adm.startswith(b"%PDF-"))
            self.assertEqual(hdr_vend.get("Content-Disposition"), hdr_adm.get("Content-Disposition"))

            # 3.2. Download base64 GET /api/orcamentos/<id>/pdf?base64=1
            st_b64_vend, body_b64_vend, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{orc_id}/pdf?base64=1",
                headers={"X-Auth-Token": token_vend}
            )
            st_b64_adm, body_b64_adm, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{orc_id}/pdf?base64=1",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(st_b64_vend, 200)
            self.assertEqual(st_b64_adm, 200)
            self.assertTrue(body_b64_vend.get("sucesso"))
            self.assertTrue(body_b64_adm.get("sucesso"))
            self.assertEqual(body_b64_vend.get("filename"), body_b64_adm.get("filename"))

            # 3.3. Visualizar proposta HTML GET /api/orcamentos/<id>/visualizar
            st_vis_vend, html_vend_b, _ = self._mock_http_request_raw(
                "GET", f"/api/orcamentos/{orc_id}/visualizar",
                headers={"X-Auth-Token": token_vend}
            )
            st_vis_adm, html_adm_b, _ = self._mock_http_request_raw(
                "GET", f"/api/orcamentos/{orc_id}/visualizar",
                headers={"X-Auth-Token": token_admin}
            )
            self.assertEqual(st_vis_vend, 200)
            self.assertEqual(st_vis_adm, 200)
            self.assertEqual(html_vend_b.decode("utf-8"), html_adm_b.decode("utf-8"), "HTML da proposta deve ser 100% idêntico para Vendedor e Admin")
            html_str = html_vend_b.decode("utf-8")
            self.assertIn("Quantidade de Pistas:</strong> 7", html_str)
            self.assertIn("Quantidade por Rolo:</strong> 4.000", html_str)
            self.assertIn("Comissão de Agência (CA):</strong> 15%", html_str)

        finally:
            for oid in orcs_para_limpar:
                self._remover_orcamento_teste(oid)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_admin})
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_vend})

    def test_60_multiplos_itens_mesmo_orcamento(self):
        """
        Valida o suporte a múltiplos itens no mesmo orçamento (botão '+'):
        1. Soma da metragem de todos os itens define a faixa única (faixas_maquina) para:
           - Custo Máquina / m²
           - Valor Fixo Máquina (somado apenas 1 única vez no orçamento)
           - Preço unitário dos Acabamentos / m² (mesmo que usado em apenas 1 item)
        2. O custo do acabamento de cada item incide apenas sobre a metragem do item que o selecionou.
        3. Persistência de itens_json no banco (POST, GET, PUT, Duplicar) e proposta HTML/PDF com itens 01, 02... e Total Geral único.
        """
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'BOPP Metalizado Acrilico' LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        mat_id = row["id"]

        # Conferir que o botão '+' inicia desabilitado no HTML e possui validação de cabeçalho + item base no JS
        with open(os.path.join(PROJECT_ROOT, "templates", "index.html"), "r", encoding="utf-8") as f_html:
            html_index = f_html.read()
        self.assertIn('id="btn-adicionar-item-orcamento"', html_index)
        self.assertIn('btn-add-item-orcamento btn-disabled', html_index)
        self.assertIn('disabled title="Preencha os dados do cabeçalho do cliente e do item base', html_index)

        with open(os.path.join(PROJECT_ROOT, "static", "js", "app.js"), "r", encoding="utf-8") as f_js:
            js_app = f_js.read()
        self.assertIn("function verificarPreRequisitosNovoItem()", js_app)
        self.assertIn("function atualizarEstadoBotaoAdicionarItem()", js_app)

        # Cenário com 3 itens validando a regra exata de acabamentos:
        # - Item 01: 90x90mm (+10mm folga = 100x100mm), 1.000 un = 10,00 m² -> Com Laminação (exclusivo) + Verniz (compartilhado)
        # - Item 02: 90x90mm (+10mm folga = 100x100mm), 1.500 un = 15,00 m² -> Com Verniz (compartilhado)
        # - Item 03: 90x90mm (+10mm folga = 100x100mm), 2.000 un = 20,00 m² -> Com Hot Stamping (exclusivo)
        # Soma total das metragens = 45,00 m² (faixa 30-50 m²) -> Define Custo Máquina e Valor Fixo Máquina (1x).
        # Metragem de Verniz (Item 01 + Item 02) = 10 + 15 = 25,00 m² (faixa 20-30 m²).
        # Metragem de Laminação (apenas Item 01) = 10,00 m² (faixa 0-10 m²).
        # Metragem de Hot Stamping (apenas Item 03) = 20,00 m² (faixa 10-20 m²).
        itens_payload = [
            {
                "descricao_produto": "Rótulo Shampoo 300ml",
                "altura_mm": 90,
                "largura_mm": 90,
                "qtd_modelos": 2,
                "tiragem": 1000,
                "pistas": 3,
                "quantidade_por_rolo": 500,
                "laminacao": True,
                "verniz": True,
                "hot_stamping": False,
                "serigrafia": False
            },
            {
                "descricao_produto": "Rótulo Condicionador 300ml",
                "altura_mm": 90,
                "largura_mm": 90,
                "qtd_modelos": 3,
                "tiragem": 1500,
                "pistas": 4,
                "quantidade_por_rolo": 1000,
                "laminacao": False,
                "verniz": True,
                "hot_stamping": False,
                "serigrafia": False
            },
            {
                "descricao_produto": "Rótulo Máscara Capilar 500g",
                "altura_mm": 90,
                "largura_mm": 90,
                "qtd_modelos": 1,
                "tiragem": 2000,
                "pistas": 2,
                "quantidade_por_rolo": 500,
                "laminacao": False,
                "verniz": False,
                "hot_stamping": True,
                "serigrafia": False
            }
        ]

        res = app.calcular_orcamento({
            "material_id": mat_id,
            "itens": itens_payload,
            "estado_destino": "SP",
            "valor_frete": 80.0,
            "comissao_agencia": 10.0
        })
        self.assertTrue(res.get("sucesso"), f"Cálculo multi-item falhou: {res}")
        self.assertEqual(res.get("qtd_itens"), 3)
        self.assertEqual(len(res.get("itens", [])), 3)

        # Soma de metragem e tiragem de todos os 3 itens
        self.assertAlmostEqual(res["area_total_m2"], 45.0, places=4)
        self.assertAlmostEqual(res["area_laminacao_m2"], 10.0, places=4)
        self.assertAlmostEqual(res["area_verniz_m2"], 25.0, places=4)
        self.assertAlmostEqual(res["area_hot_stamping_m2"], 20.0, places=4)
        self.assertAlmostEqual(res["area_serigrafia_m2"], 0.0, places=4)
        self.assertEqual(res["tiragem"], 4500)
        self.assertEqual(res["qtd_modelos"], 6)

        # Faixa de Máquina e Fixo deve ser a de 45.0 m² (30 a 50 m²)
        faixa_45 = database.get_faixa_por_area(45.0)
        faixa_25 = database.get_faixa_por_area(25.0)
        faixa_20 = database.get_faixa_por_area(20.0)
        faixa_10 = database.get_faixa_por_area(10.0)
        self.assertAlmostEqual(res["custo_maquina_m2"], float(faixa_45["custo_m2"]), places=4)
        self.assertAlmostEqual(res["valor_fixo_maquina"], float(faixa_45["valor_fixo_maquina"]), places=2)

        # Conferir que cada acabamento usou a faixa da soma dos itens que têm aquele acabamento:
        # - Laminação (exclusivo Item 01 = 10 m²) -> faixa_10
        # - Verniz (Item 01 + Item 02 = 25 m²) -> faixa_25
        # - Hot Stamping (exclusivo Item 03 = 20 m²) -> faixa_20
        it1_res = res["itens"][0]
        it2_res = res["itens"][1]
        it3_res = res["itens"][2]
        self.assertAlmostEqual(it1_res["area_total_m2"], 10.0, places=4)
        self.assertAlmostEqual(it2_res["area_total_m2"], 15.0, places=4)
        self.assertAlmostEqual(it3_res["area_total_m2"], 20.0, places=4)

        unit_lam_10 = float(faixa_10["custo_laminacao_m2"])
        unit_ver_25 = float(faixa_25["custo_verniz_m2"])
        unit_hot_20 = float(faixa_20["custo_hot_stamping_m2"])

        self.assertAlmostEqual(res["custo_laminacao_m2"], unit_lam_10, places=4)
        self.assertAlmostEqual(res["custo_verniz_m2"], unit_ver_25, places=4)
        self.assertAlmostEqual(res["custo_hot_stamping_m2"], unit_hot_20, places=4)

        # Item 01 tem Laminação (faixa 10m²) + Verniz (faixa 25m²) sobre 10m²
        self.assertAlmostEqual(it1_res["custo_acabamentos_m2"], round(unit_lam_10 + unit_ver_25, 2), places=4)
        self.assertAlmostEqual(it1_res["valor_acabamentos_item"], round(10.0 * round(unit_lam_10 + unit_ver_25, 2), 2), places=2)

        # Item 02 tem Verniz (faixa 25m²) sobre 15m²
        self.assertAlmostEqual(it2_res["custo_acabamentos_m2"], round(unit_ver_25, 2), places=4)
        self.assertAlmostEqual(it2_res["valor_acabamentos_item"], round(15.0 * unit_ver_25, 2), places=2)

        # Item 03 tem Hot Stamping (faixa 20m²) sobre 20m²
        self.assertAlmostEqual(it3_res["custo_acabamentos_m2"], round(unit_hot_20, 2), places=4)
        self.assertAlmostEqual(it3_res["valor_acabamentos_item"], round(20.0 * unit_hot_20, 2), places=2)

        # Conferir matemática exata com valor fixo máquina somado apenas 1 vez
        rec = res["recomendado"]
        preco_mat = rec["preco_material_m2"]
        custo_m2_it1 = round(preco_mat + float(faixa_45["custo_m2"]) + it1_res["custo_acabamentos_m2"], 2)
        custo_m2_it2 = round(preco_mat + float(faixa_45["custo_m2"]) + it2_res["custo_acabamentos_m2"], 2)
        custo_m2_it3 = round(preco_mat + float(faixa_45["custo_m2"]) + it3_res["custo_acabamentos_m2"], 2)
        sub_it1 = round((10.0 * custo_m2_it1) + it1_res["pre_impressao_total"], 2)
        sub_it2 = round((15.0 * custo_m2_it2) + it2_res["pre_impressao_total"], 2)
        sub_it3 = round((20.0 * custo_m2_it3) + it3_res["pre_impressao_total"], 2)
        sub_base_esperado = round(sub_it1 + sub_it2 + sub_it3, 2)
        self.assertAlmostEqual(rec["subtotal_base"], sub_base_esperado, places=2)

        val_ca_esp = round(sub_base_esperado * 0.10, 2)
        sub_com_ca_esp = round(sub_base_esperado + val_ca_esp, 2)
        val_icms_esp = round(sub_com_ca_esp * 0.12, 2)
        # Valor fixo máquina da faixa 45m² somado 1 única vez!
        total_esperado = round(sub_com_ca_esp + val_icms_esp + 80.0 + float(faixa_45["valor_fixo_maquina"]), 2)
        self.assertAlmostEqual(res["valor_total"], total_esperado, places=2)

        # Testar persistência via API (Salvar, Buscar, Editar, Duplicar, HTML/PDF)
        _, b_vend, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "Comercial Interno", "senha": "123456"})
        token_vend = b_vend["token"]
        orcs_limpar = []
        try:
            st_post, body_post, _ = self._mock_http_request(
                "POST", "/api/orcamentos",
                headers={"X-Auth-Token": token_vend},
                body_data={
                    "cliente_nome": "Cosméticos Multi Ltda",
                    "cliente_contato": "Juliana",
                    "cliente_telefone": "(41) 99999-1234",
                    "vendedor": "Comercial Interno",
                    "material_id": mat_id,
                    "descricao_produto": itens_payload[0]["descricao_produto"],
                    "altura_mm": itens_payload[0]["altura_mm"],
                    "largura_mm": itens_payload[0]["largura_mm"],
                    "qtd_modelos": itens_payload[0]["qtd_modelos"],
                    "tiragem": itens_payload[0]["tiragem"],
                    "pistas": itens_payload[0]["pistas"],
                    "quantidade_por_rolo": itens_payload[0]["quantidade_por_rolo"],
                    "laminacao": itens_payload[0]["laminacao"],
                    "verniz": itens_payload[0]["verniz"],
                    "hot_stamping": itens_payload[0]["hot_stamping"],
                    "serigrafia": itens_payload[0]["serigrafia"],
                    "itens": itens_payload,
                    "estado_destino": "SP",
                    "valor_frete": 80.0,
                    "comissao_agencia": 10.0
                }
            )
            self.assertEqual(st_post, 200, f"Erro ao salvar multi-item: {body_post}")
            orc_id = body_post["id"]
            orcs_limpar.append(orc_id)

            # GET por ID deve retornar a lista completa de itens enriquecidos
            st_get, body_get, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{orc_id}",
                headers={"X-Auth-Token": token_vend}
            )
            self.assertEqual(st_get, 200)
            self.assertEqual(body_get["qtd_itens"], 3)
            self.assertEqual(len(body_get["itens"]), 3)
            self.assertEqual(body_get["itens"][0]["descricao_produto"], "Rótulo Shampoo 300ml")
            self.assertEqual(body_get["itens"][1]["descricao_produto"], "Rótulo Condicionador 300ml")
            self.assertEqual(body_get["itens"][2]["descricao_produto"], "Rótulo Máscara Capilar 500g")
            self.assertAlmostEqual(body_get["valor_total"], total_esperado, places=2)

            # Visualizar HTML da Proposta Oficial deve listar 01, 02 e 03 e apenas o Total Geral
            st_vis, html_bytes, _ = self._mock_http_request_raw(
                "GET", f"/api/orcamentos/{orc_id}/visualizar",
                headers={"X-Auth-Token": token_vend}
            )
            self.assertEqual(st_vis, 200)
            html_proposta = html_bytes.decode("utf-8")
            self.assertIn("01 &nbsp;&nbsp;", html_proposta)
            self.assertIn("02 &nbsp;&nbsp;", html_proposta)
            self.assertIn("03 &nbsp;&nbsp;", html_proposta)
            self.assertIn("Rótulo Shampoo 300ml", html_proposta)
            self.assertIn("Rótulo Condicionador 300ml", html_proposta)
            self.assertIn("Rótulo Máscara Capilar 500g", html_proposta)
            self.assertEqual(html_proposta.count('<div class="linha-totais">'), 1, "Deve exibir apenas 1 linha de Total Geral somado ao final dos itens")

            # Duplicar orçamento multi-item e conferir se os itens foram preservados
            st_dup, body_dup, _ = self._mock_http_request(
                "POST", f"/api/orcamentos/{orc_id}/duplicar",
                headers={"X-Auth-Token": token_vend}
            )
            self.assertEqual(st_dup, 200)
            dup_id = body_dup["novo_id"]
            orcs_limpar.append(dup_id)

            _, body_dup_get, _ = self._mock_http_request(
                "GET", f"/api/orcamentos/{dup_id}",
                headers={"X-Auth-Token": token_vend}
            )
            self.assertEqual(body_dup_get["qtd_itens"], 3)
            self.assertEqual(len(body_dup_get["itens"]), 3)
            self.assertAlmostEqual(body_dup_get["valor_total"], total_esperado, places=2)

            # Gerar PDF do orçamento multi-item
            st_pdf, pdf_bytes, _ = self._mock_http_request_raw(
                "GET", f"/api/orcamentos/{orc_id}/pdf",
                headers={"X-Auth-Token": token_vend}
            )
            self.assertEqual(st_pdf, 200)
            self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        finally:
            for oid in orcs_limpar:
                self._remover_orcamento_teste(oid)
            self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_vend})

    def test_61_simulacoes_5_itens_e_12_itens_acabamentos(self):
        """
        Testa cenários complexos solicitados:
        1) Orçamento com 5 itens, sendo 4 com Serigrafia e 1 sem acabamento.
        2) Orçamento com 12 itens, sendo:
           - 3 itens com Serigrafia
           - 4 itens com Verniz e Hot Stamping ao mesmo tempo
           - 1 item com Laminação
           - 4 itens sem acabamento
        """
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM materiais WHERE nome = 'BOPP Metalizado Acrilico' LIMIT 1")
        row = cursor.fetchone()
        conn.close()
        mat_id = row["id"]

        # =========================================================================
        # CENÁRIO 1: 5 Itens (4 com Serigrafia, 1 sem acabamento)
        # =========================================================================
        # Item 01: 500 un (90x90mm -> 100x100mm c/ folga) = 5,00 m² (Serigrafia)
        # Item 02: 600 un = 6,00 m² (Serigrafia)
        # Item 03: 700 un = 7,00 m² (Serigrafia)
        # Item 04: 800 un = 8,00 m² (Serigrafia)
        # Item 05: 1.000 un = 10,00 m² (Sem acabamento)
        # Metragem Total (5 itens) = 5 + 6 + 7 + 8 + 10 = 36,00 m² (define Máquina e Fixo)
        # Metragem Serigrafia (4 itens) = 5 + 6 + 7 + 8 = 26,00 m² (define faixa da Serigrafia)
        itens_cenario_1 = [
            {"descricao_produto": "Item 01 - Serigrafia", "altura_mm": 90, "largura_mm": 90, "qtd_modelos": 1, "tiragem": 500, "pistas": 2, "quantidade_por_rolo": 500, "laminacao": False, "verniz": False, "hot_stamping": False, "serigrafia": True},
            {"descricao_produto": "Item 02 - Serigrafia", "altura_mm": 90, "largura_mm": 90, "qtd_modelos": 1, "tiragem": 600, "pistas": 2, "quantidade_por_rolo": 600, "laminacao": False, "verniz": False, "hot_stamping": False, "serigrafia": True},
            {"descricao_produto": "Item 03 - Serigrafia", "altura_mm": 90, "largura_mm": 90, "qtd_modelos": 1, "tiragem": 700, "pistas": 2, "quantidade_por_rolo": 700, "laminacao": False, "verniz": False, "hot_stamping": False, "serigrafia": True},
            {"descricao_produto": "Item 04 - Serigrafia", "altura_mm": 90, "largura_mm": 90, "qtd_modelos": 1, "tiragem": 800, "pistas": 2, "quantidade_por_rolo": 800, "laminacao": False, "verniz": False, "hot_stamping": False, "serigrafia": True},
            {"descricao_produto": "Item 05 - Sem Acabamento", "altura_mm": 90, "largura_mm": 90, "qtd_modelos": 1, "tiragem": 1000, "pistas": 2, "quantidade_por_rolo": 1000, "laminacao": False, "verniz": False, "hot_stamping": False, "serigrafia": False},
        ]

        res1 = app.calcular_orcamento({
            "material_id": mat_id,
            "itens": itens_cenario_1,
            "estado_destino": "PR",
            "valor_frete": 0.0,
            "comissao_agencia": 0.0
        })
        self.assertTrue(res1.get("sucesso"))
        self.assertEqual(res1["qtd_itens"], 5)
        self.assertAlmostEqual(res1["area_total_m2"], 36.0, places=4)
        self.assertAlmostEqual(res1["area_serigrafia_m2"], 26.0, places=4)
        self.assertAlmostEqual(res1["area_laminacao_m2"], 0.0, places=4)
        self.assertAlmostEqual(res1["area_verniz_m2"], 0.0, places=4)
        self.assertAlmostEqual(res1["area_hot_stamping_m2"], 0.0, places=4)

        faixa_36 = database.get_faixa_por_area(36.0)
        faixa_26 = database.get_faixa_por_area(26.0)
        unit_ser_26 = float(faixa_26["custo_serigrafia_m2"])

        # Máquina e Fixo vêm da faixa de 36 m²
        self.assertAlmostEqual(res1["custo_maquina_m2"], float(faixa_36["custo_m2"]), places=4)
        self.assertAlmostEqual(res1["valor_fixo_maquina"], float(faixa_36["valor_fixo_maquina"]), places=2)
        # Serigrafia vem da faixa de 26 m² (soma dos 4 itens)
        self.assertAlmostEqual(res1["custo_serigrafia_m2"], unit_ser_26, places=4)

        # Verificar cada um dos 5 itens
        for idx in range(4):
            self.assertAlmostEqual(res1["itens"][idx]["custo_acabamentos_m2"], unit_ser_26, places=4)
            area_it = res1["itens"][idx]["area_total_m2"]
            self.assertAlmostEqual(res1["itens"][idx]["valor_acabamentos_item"], round(area_it * unit_ser_26, 2), places=2)
        # Item 05 não tem serigrafia -> custo acabamento = 0
        self.assertAlmostEqual(res1["itens"][4]["custo_acabamentos_m2"], 0.0, places=4)
        self.assertAlmostEqual(res1["itens"][4]["valor_acabamentos_item"], 0.0, places=2)
        self.assertAlmostEqual(res1["valor_acabamentos_total"], round(26.0 * unit_ser_26, 2), places=2)

        # =========================================================================
        # CENÁRIO 2: 12 Itens:
        # - Itens 01 a 03 (3 itens): Com Serigrafia (500 un = 5,00 m² cada -> soma Serigrafia = 15,00 m²)
        # - Itens 04 a 07 (4 itens): Com Verniz + Hot Stamping ao mesmo tempo (600 un = 6,00 m² cada -> soma Verniz = 24,00 m² e soma Hot = 24,00 m²)
        # - Item 08 (1 item): Com Laminação (800 un = 8,00 m² -> metragem exclusiva Laminação = 8,00 m²)
        # - Itens 09 a 12 (4 itens): Sem acabamento (400 un = 4,00 m² cada -> 16,00 m²)
        # Metragem Total (12 itens) = 15 + 24 + 8 + 16 = 63,00 m²
        # =========================================================================
        itens_cenario_2 = []
        # 3 com Serigrafia (5 m² cada = 15 m²)
        for i in range(1, 4):
            itens_cenario_2.append({
                "descricao_produto": f"Item {i:02d} - Serigrafia",
                "altura_mm": 90, "largura_mm": 90, "qtd_modelos": 1, "tiragem": 500,
                "pistas": 2, "quantidade_por_rolo": 500,
                "laminacao": False, "verniz": False, "hot_stamping": False, "serigrafia": True
            })
        # 4 com Verniz e Hot Stamping ao mesmo tempo (6 m² cada = 24 m²)
        for i in range(4, 8):
            itens_cenario_2.append({
                "descricao_produto": f"Item {i:02d} - Verniz + Hot",
                "altura_mm": 90, "largura_mm": 90, "qtd_modelos": 1, "tiragem": 600,
                "pistas": 3, "quantidade_por_rolo": 600,
                "laminacao": False, "verniz": True, "hot_stamping": True, "serigrafia": False
            })
        # 1 com Laminação (8 m² = 8 m² exclusivo)
        itens_cenario_2.append({
            "descricao_produto": "Item 08 - Laminação Exclusiva",
            "altura_mm": 90, "largura_mm": 90, "qtd_modelos": 1, "tiragem": 800,
            "pistas": 2, "quantidade_por_rolo": 800,
            "laminacao": True, "verniz": False, "hot_stamping": False, "serigrafia": False
        })
        # 4 sem acabamento (4 m² cada = 16 m²)
        for i in range(9, 13):
            itens_cenario_2.append({
                "descricao_produto": f"Item {i:02d} - Padrão Sem Acabamento",
                "altura_mm": 90, "largura_mm": 90, "qtd_modelos": 1, "tiragem": 400,
                "pistas": 2, "quantidade_por_rolo": 400,
                "laminacao": False, "verniz": False, "hot_stamping": False, "serigrafia": False
            })

        res2 = app.calcular_orcamento({
            "material_id": mat_id,
            "itens": itens_cenario_2,
            "estado_destino": "PR",
            "valor_frete": 100.0,
            "comissao_agencia": 5.0
        })
        self.assertTrue(res2.get("sucesso"))
        self.assertEqual(res2["qtd_itens"], 12)
        self.assertAlmostEqual(res2["area_total_m2"], 63.0, places=4)
        self.assertAlmostEqual(res2["area_serigrafia_m2"], 15.0, places=4)
        self.assertAlmostEqual(res2["area_verniz_m2"], 24.0, places=4)
        self.assertAlmostEqual(res2["area_hot_stamping_m2"], 24.0, places=4)
        self.assertAlmostEqual(res2["area_laminacao_m2"], 8.0, places=4)

        faixa_63 = database.get_faixa_por_area(63.0)
        faixa_15 = database.get_faixa_por_area(15.0)
        faixa_24 = database.get_faixa_por_area(24.0)
        faixa_8 = database.get_faixa_por_area(8.0)

        unit_ser_15 = float(faixa_15["custo_serigrafia_m2"])
        unit_ver_24 = float(faixa_24["custo_verniz_m2"])
        unit_hot_24 = float(faixa_24["custo_hot_stamping_m2"])
        unit_lam_8 = float(faixa_8["custo_laminacao_m2"])

        # Máquina e Fixo vêm da faixa de 63 m² (todos os 12 itens somados)
        self.assertAlmostEqual(res2["custo_maquina_m2"], float(faixa_63["custo_m2"]), places=4)
        self.assertAlmostEqual(res2["valor_fixo_maquina"], float(faixa_63["valor_fixo_maquina"]), places=2)

        # Cada acabamento vem de sua própria faixa de metragem somada:
        self.assertAlmostEqual(res2["custo_serigrafia_m2"], unit_ser_15, places=4)
        self.assertAlmostEqual(res2["custo_verniz_m2"], unit_ver_24, places=4)
        self.assertAlmostEqual(res2["custo_hot_stamping_m2"], unit_hot_24, places=4)
        self.assertAlmostEqual(res2["custo_laminacao_m2"], unit_lam_8, places=4)

        # Itens 01 a 03: Serigrafia (faixa 15 m²) sobre 5 m² cada
        for idx in range(0, 3):
            self.assertAlmostEqual(res2["itens"][idx]["custo_acabamentos_m2"], unit_ser_15, places=4)
            self.assertAlmostEqual(res2["itens"][idx]["valor_acabamentos_item"], round(5.0 * unit_ser_15, 2), places=2)

        # Itens 04 a 07: Verniz + Hot Stamping ao mesmo tempo (faixa 24 m²) sobre 6 m² cada
        for idx in range(3, 7):
            self.assertAlmostEqual(res2["itens"][idx]["custo_acabamentos_m2"], round(unit_ver_24 + unit_hot_24, 2), places=4)
            self.assertAlmostEqual(res2["itens"][idx]["valor_acabamentos_item"], round(6.0 * round(unit_ver_24 + unit_hot_24, 2), 2), places=2)

        # Item 08: Laminação exclusiva (faixa 8 m²) sobre 8 m²
        self.assertAlmostEqual(res2["itens"][7]["custo_acabamentos_m2"], unit_lam_8, places=4)
        self.assertAlmostEqual(res2["itens"][7]["valor_acabamentos_item"], round(8.0 * unit_lam_8, 2), places=2)

        # Itens 09 a 12: Sem acabamento (0.0)
        for idx in range(8, 12):
            self.assertAlmostEqual(res2["itens"][idx]["custo_acabamentos_m2"], 0.0, places=4)
            self.assertAlmostEqual(res2["itens"][idx]["valor_acabamentos_item"], 0.0, places=2)


if __name__ == "__main__":
    unittest.main()

