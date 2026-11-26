<p align="center">
  <img src="static/img/logo_completa.jpg" alt="Vetra" width="300">
</p>

# Vetra — Sistema de Automação de Orçamentos Industriais

Sistema web e API REST desenvolvido em Python puro para precificação industrial, simulação comercial de rótulos autoadesivos, comparação automatizada de fornecedores e gestão de propostas comerciais.

Projetado com arquitetura enxuta de zero dependências externas no backend (biblioteca padrão Python + SQLite), garantindo execução portátil, alta estabilidade em rede local e facilidade de manutenção.

---

## Principais Funcionalidades

### Simulador Comercial e Motor de Cálculo
- **Cálculo geométrico com folga técnica:** aplica folga configurável sobre altura e largura para apuração da área unitária e metragem total ($m^2$).
- **Múltiplos itens no mesmo orçamento:** permite adicionar múltiplos rótulos compartilhando o mesmo substrato base, com soma consolidada da metragem para enquadramento de faixa de máquina e cobrança única do custo fixo de máquina.
- **Agrupamento inteligente de acabamentos:** acabamentos complementares (Laminação, Verniz, Hot Stamping e Serigrafia) têm sua faixa de preço apurada pela metragem acumulada exclusivamente entre os itens que utilizam o respectivo acabamento.
- **Comparativo automático de fornecedores:** cruza a matriz de preços (Material x Fornecedor) em tempo real e destaca a opção comercial recomendada.
- **Parâmetros comerciais e tributários:** suporte a quantidade de pistas (1 a 10), quantidade por rolo, pré-impressão por modelo, comissão de agência (CA aplicada antes dos impostos), frete e ICMS interestadual por UF.
- **Geração de proposta comercial:** visualização imprimível, exportação em PDF oficial (sem exposição de custos internos ou fornecedores ao cliente) e formatação pronta para envio via WhatsApp.

### Gestão de Orçamentos e Controle de Acesso
- **Autenticação por perfil (Vendedor e Administrador):** sessões persistidas em banco com token de autenticação e controle de escopo de visualização.
- **Numeração sequencial de OS:** controle sequencial global de Ordens de Serviço com busca rápida, duplicação, edição, atualização de status e exportação em CSV.
- **Painel Administrativo completo:**
  - CRUD de materiais com matriz de preços por fornecedor e reordenação por arrastar-e-soltar.
  - CRUD de fornecedores, vendedores e faixas de escala de máquina/acabamentos.
  - Configuração de alíquotas de ICMS por estado, limites comerciais de metragem e parâmetros globais.
  - **Auditoria administrativa:** histórico completo com data, hora, módulo, ação e comparação de valores (antes e depois).

---

## Arquitetura e Estrutura do Repositório

```text
.
├── app.py                        # Servidor HTTP multithread, API REST, motor de cálculo e gerador de PDF
├── database.py                   # Camada de persistência SQLite, migrações automáticas e seed inicial
├── app_client.py                 # Cliente desktop opcional via WebView (Windows)
├── config_servidor.example.ini   # Modelo de configuração de endereço/porta do cliente
├── requirements.txt              # Dependências opcionais (servidor utiliza apenas stdlib)
├── templates/
│   └── index.html                # Interface SPA (Simulador, Histórico e Painel Administrativo)
├── static/
│   ├── css/
│   │   └── style.css             # Folha de estilos corporativa responsiva
│   ├── js/
│   │   └── app.js                # Lógica de interface, validações e consumo da API REST
│   ├── img/                      # Identidade visual e ícones
│   └── manifest.json             # Manifesto de aplicação web
└── tests/
    ├── test_orcamentos.py        # Suíte de 61 testes unitários, regressão e cálculos complexos
    └── test_auditoria_completa.py# Suíte de 10 testes de integração ponta-a-ponta
```

---

## Stack Tecnológica

- **Backend:** Python 3.10+ (`http.server.ThreadingHTTPServer`, `sqlite3`, `json`, `csv`, `secrets`)
- **Banco de Dados:** SQLite 3 em modo WAL com migrações idempotentes na inicialização
- **Frontend:** HTML5, CSS3 e JavaScript Vanilla (ES6+), com ícones vetoriais SVG inline
- **Geração de PDF:** Renderização HTML-to-PDF em A4 via engine headless do Microsoft Edge/Chromium
- **Testes:** `unittest` (biblioteca padrão Python) com bancos SQLite isolados por suíte

---

## Como Executar

### Pré-requisitos
- Python 3.10 ou superior instalado no PATH.

### 1. Clonar o repositório
```bash
git clone https://github.com/seu-usuario/vetra.git
cd vetra
```

### 2. Iniciar o servidor
```bash
python app.py
```
Por padrão, o servidor sobe na porta `5000`. Para especificar outra porta:
```bash
python app.py 5050
```

Acesse no navegador:
```text
http://localhost:5000
```

Na primeira execução, o arquivo `vetra_orcamentos.db` é criado automaticamente com a estrutura completa de tabelas, alíquotas de ICMS de todas as UFs, materiais de referência e credenciais iniciais de demonstração.

### Credenciais Padrão (Ambiente Inicial)
| Perfil | Usuário | Senha Inicial |
| :--- | :--- | :--- |
| Administrador | `admin` | `admin123` |
| Vendedor (Demo) | `Comercial Interno` | `123456` |

> Recomenda-se alterar as senhas padrão imediatamente após o primeiro acesso pelo menu de perfil ou painel administrativo.

---

## Executando os Testes Automatizados

O projeto conta com 71 testes automatizados cobrindo motor de cálculo, múltiplos itens, acabamentos compartilhados, comissão de agência, autenticação, CRUDs administrativos, auditoria e geração de PDF.

Para executar a suíte de integração rápida (10 testes):
```bash
python -m unittest tests.test_auditoria_completa
```

Para executar a suíte completa de regressão e integração (71 testes):
```bash
python -m unittest discover -s tests -v
```

Todos os testes utilizam bancos de dados temporários isolados e limpam os artefatos ao finalizar.

---

## Principais Endpoints da API REST

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `GET` | `/api/status` | Healthcheck do servidor e conexão com banco de dados |
| `POST` | `/api/login` | Autenticação de vendedor ou administrador |
| `GET` | `/api/me` | Validação da sessão ativa |
| `POST` | `/api/calcular` | Simulação de cálculo (item único ou múltiplos itens) |
| `GET` / `POST` | `/api/orcamentos` | Listagem (com busca/filtros) e criação de orçamentos |
| `GET` / `PUT` / `DELETE` | `/api/orcamentos/<id>` | Consulta, atualização e exclusão de orçamento |
| `POST` | `/api/orcamentos/gerar-pdf` | Geração de proposta comercial em PDF |
| `GET` / `POST` / `PUT` / `DELETE` | `/api/materiais` | Gestão da matriz de materiais e preços por fornecedor |
| `GET` / `POST` / `PUT` / `DELETE` | `/api/fornecedores` | Gestão de fornecedores |
| `GET` / `POST` / `PUT` / `DELETE` | `/api/faixas-maquina` | Gestão da escala de custos de máquina e acabamentos |
| `GET` / `POST` / `PUT` / `DELETE` | `/api/vendedores` | Gestão de vendedores e credenciais |
| `GET` / `PUT` | `/api/icms-estados` | Consulta e edição de alíquotas de ICMS por UF |
| `GET` | `/api/historico-admin` | Consulta de logs de auditoria administrativa |

---

## Licença

Distribuído sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE) para mais informações.
