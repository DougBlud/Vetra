import io
import json
import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import app
import database


class TesteAuditoriaCompletaSistema(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orig_db_path = database.DB_PATH
        cls.test_db_path = os.path.join(PROJECT_ROOT, "test_auditoria_isolated.db")
        if os.path.exists(cls.test_db_path):
            try:
                os.remove(cls.test_db_path)
            except Exception:
                pass
        database.DB_PATH = cls.test_db_path
        database.init_db(force=True)
        configs = database.get_config_dict()
        cls.senha_admin = str(configs.get("senha_admin", "admin123"))

    @classmethod
    def tearDownClass(cls):
        database.DB_PATH = cls.orig_db_path
        if hasattr(cls, "test_db_path") and os.path.exists(cls.test_db_path):
            try:
                os.remove(cls.test_db_path)
            except Exception:
                pass

    def _mock_http_request(self, method, path, headers=None, body_data=None):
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
                self.response_headers[keyword.lower()] = value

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
                self.response_headers[keyword.lower()] = value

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

    def _login_admin(self):
        s, b, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": self.senha_admin})
        self.assertEqual(s, 200, f"Falha login admin: {b}")
        return b["token"]

    def _login_vendedor(self, nome="Comercial Interno", senha="123456"):
        s, b, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": nome, "senha": senha})
        self.assertEqual(s, 200, f"Falha login vendedor: {b}")
        return b["token"]

    # =========================================================================
    # 1. TESTES DE AUTENTICAÇÃO E SESSÃO
    # =========================================================================
    def test_01_login_e_sessao(self):
        # 1.1 Login incorreto
        s, b, _ = self._mock_http_request("POST", "/api/login", body_data={"usuario": "admin", "senha": "senha_errada_123"})
        self.assertEqual(s, 401)
        self.assertFalse(b.get("sucesso"))

        # 1.2 Login admin correto
        token_adm = self._login_admin()
        self.assertTrue(len(token_adm) > 10)

        # 1.3 /api/me para admin
        s_me, b_me, _ = self._mock_http_request("GET", "/api/me", headers={"X-Auth-Token": token_adm})
        self.assertEqual(s_me, 200)
        self.assertTrue(b_me.get("autenticado"))
        self.assertEqual(b_me.get("perfil"), "admin")

        # 1.4 Login vendedor correto
        token_vend = self._login_vendedor()
        self.assertTrue(len(token_vend) > 10)

        # 1.5 /api/me para vendedor
        s_mev, b_mev, _ = self._mock_http_request("GET", "/api/me", headers={"X-Auth-Token": token_vend})
        self.assertEqual(s_mev, 200)
        self.assertTrue(b_mev.get("autenticado"))
        self.assertEqual(b_mev.get("perfil"), "vendedor")

        # 1.6 Alterar senha no perfil (para vendedor)
        s_alt, b_alt, _ = self._mock_http_request("POST", "/api/perfil/alterar-senha", headers={"X-Auth-Token": token_vend}, body_data={
            "senha_antiga": "123456",
            "nova_senha": "nova_senha_teste_123",
            "confirmar_senha": "nova_senha_teste_123"
        })
        self.assertEqual(s_alt, 200)
        self.assertTrue(b_alt.get("sucesso"))

        # Restaurar senha antiga do vendedor
        s_rest, b_rest, _ = self._mock_http_request("POST", "/api/perfil/alterar-senha", headers={"X-Auth-Token": token_vend}, body_data={
            "senha_antiga": "nova_senha_teste_123",
            "nova_senha": "123456",
            "confirmar_senha": "123456"
        })
        self.assertEqual(s_rest, 200)

        # 1.7 Logout
        s_out, b_out, _ = self._mock_http_request("POST", "/api/logout", headers={"X-Auth-Token": token_vend})
        self.assertEqual(s_out, 200)
        self.assertTrue(b_out.get("sucesso"))

    # =========================================================================
    # 2. TESTES DE MATERIAIS (ADMIN)
    # =========================================================================
    def test_02_crud_materiais_admin(self):
        token_adm = self._login_admin()
        
        # 2.1 Listar materiais
        s, b, _ = self._mock_http_request("GET", "/api/materiais")
        self.assertEqual(s, 200)
        self.assertIn("materiais", b)
        self.assertIn("fornecedores", b)

        # 2.2 Criar novo material
        novo_mat = {
            "nome": "Material Auditoria Teste XYZ",
            "precos": {
                str(b["fornecedores"][0]["id"]): 14.50
            }
        }
        s_post, b_post, _ = self._mock_http_request("POST", "/api/materiais", headers={"X-Auth-Token": token_adm}, body_data=novo_mat)
        self.assertEqual(s_post, 200, f"Erro ao criar material: {b_post}")
        self.assertTrue(b_post.get("sucesso"))
        mat_id = b_post["id"]

        try:
            # 2.3 Atualizar material
            upd_mat = {
                "nome": "Material Auditoria Teste XYZ Atualizado",
                "precos": {
                    str(b["fornecedores"][0]["id"]): 16.80
                }
            }
            s_put, b_put, _ = self._mock_http_request("PUT", f"/api/materiais/{mat_id}", headers={"X-Auth-Token": token_adm}, body_data=upd_mat)
            self.assertEqual(s_put, 200, f"Erro ao atualizar material: {b_put}")
            self.assertTrue(b_put.get("sucesso"))

            # 2.4 Mover material
            s_mov, b_mov, _ = self._mock_http_request("POST", f"/api/materiais/{mat_id}/mover", headers={"X-Auth-Token": token_adm}, body_data={"direcao": "cima"})
            self.assertEqual(s_mov, 200)

            # 2.5 Reordenar materiais
            s_reord, b_reord, _ = self._mock_http_request("PUT", "/api/materiais/reordenar", headers={"X-Auth-Token": token_adm}, body_data={"ids": [mat_id]})
            self.assertEqual(s_reord, 200)
        finally:
            # 2.6 Excluir material
            s_del, b_del, _ = self._mock_http_request("DELETE", f"/api/materiais/{mat_id}", headers={"X-Auth-Token": token_adm})
            self.assertEqual(s_del, 200, f"Erro ao excluir material: {b_del}")
            self.assertTrue(b_del.get("sucesso"))

    # =========================================================================
    # 3. TESTES DE FORNECEDORES (ADMIN)
    # =========================================================================
    def test_03_crud_fornecedores_admin(self):
        token_adm = self._login_admin()

        # 3.1 Criar fornecedor
        novo_forn = {
            "nome": "Fornecedor Auditoria Teste",
            "contato": "Contato Teste",
            "telefone": "(41) 98888-0000",
            "email": "forn@teste.com"
        }
        s_post, b_post, _ = self._mock_http_request("POST", "/api/fornecedores", headers={"X-Auth-Token": token_adm}, body_data=novo_forn)
        self.assertEqual(s_post, 200, f"Erro ao criar fornecedor: {b_post}")
        self.assertTrue(b_post.get("sucesso"))
        forn_id = b_post["id"]

        try:
            # 3.2 Atualizar fornecedor
            upd_forn = {
                "nome": "Fornecedor Auditoria Teste Atualizado",
                "contato": "Contato Novo",
                "telefone": "(41) 98888-1111",
                "email": "forn2@teste.com"
            }
            s_put, b_put, _ = self._mock_http_request("PUT", f"/api/fornecedores/{forn_id}", headers={"X-Auth-Token": token_adm}, body_data=upd_forn)
            self.assertEqual(s_put, 200)
            self.assertTrue(b_put.get("sucesso"))
        finally:
            # 3.3 Excluir fornecedor
            s_del, b_del, _ = self._mock_http_request("DELETE", f"/api/fornecedores/{forn_id}", headers={"X-Auth-Token": token_adm})
            self.assertEqual(s_del, 200)
            self.assertTrue(b_del.get("sucesso"))

    # =========================================================================
    # 4. TESTES DE FAIXAS DE MÁQUINA (ADMIN)
    # =========================================================================
    def test_04_crud_faixas_maquina_admin(self):
        token_adm = self._login_admin()

        # 4.1 Criar faixa
        nova_faixa = {
            "ate_m2": 999.0,
            "custo_m2": 15.00,
            "valor_fixo_maquina": 50.00,
            "custo_laminacao_m2": 1.50,
            "custo_verniz_m2": 1.80,
            "custo_hot_stamping_m2": 5.50,
            "custo_serigrafia_m2": 1.80,
            "descricao": "Faixa Teste Auditoria"
        }
        s_post, b_post, _ = self._mock_http_request("POST", "/api/faixas-maquina", headers={"X-Auth-Token": token_adm}, body_data=nova_faixa)
        self.assertEqual(s_post, 200, f"Erro ao criar faixa: {b_post}")
        self.assertTrue(b_post.get("sucesso"))
        faixa_id = b_post["id"]

        try:
            # 4.2 Atualizar faixa
            upd_faixa = {
                "ate_m2": 999.0,
                "custo_m2": 14.80,
                "valor_fixo_maquina": 45.00,
                "custo_laminacao_m2": 1.40,
                "custo_verniz_m2": 1.70,
                "custo_hot_stamping_m2": 5.20,
                "custo_serigrafia_m2": 1.70,
                "descricao": "Faixa Teste Atualizada"
            }
            s_put, b_put, _ = self._mock_http_request("PUT", f"/api/faixas-maquina/{faixa_id}", headers={"X-Auth-Token": token_adm}, body_data=upd_faixa)
            self.assertEqual(s_put, 200)
            self.assertTrue(b_put.get("sucesso"))
        finally:
            # 4.3 Excluir faixa
            s_del, b_del, _ = self._mock_http_request("DELETE", f"/api/faixas-maquina/{faixa_id}", headers={"X-Auth-Token": token_adm})
            self.assertEqual(s_del, 200)
            self.assertTrue(b_del.get("sucesso"))

    # =========================================================================
    # 5. TESTES DE VENDEDORES (ADMIN)
    # =========================================================================
    def test_05_crud_vendedores_admin(self):
        token_adm = self._login_admin()

        # 5.1 Criar vendedor
        novo_v = {
            "nome": "Vendedor Teste Aud",
            "email": "v_aud@teste.com",
            "telefone": "(41) 97777-1111",
            "senha": "senha_teste_123"
        }
        s_post, b_post, _ = self._mock_http_request("POST", "/api/vendedores", headers={"X-Auth-Token": token_adm}, body_data=novo_v)
        self.assertEqual(s_post, 200, f"Erro ao criar vendedor: {b_post}")
        self.assertTrue(b_post.get("sucesso"))
        vend_id = b_post["id"]

        try:
            # 5.2 Atualizar vendedor
            upd_v = {
                "nome": "Vendedor Teste Aud Atualizado",
                "email": "v_aud2@teste.com",
                "telefone": "(41) 97777-2222",
                "senha": "nova_senha_456"
            }
            s_put, b_put, _ = self._mock_http_request("PUT", f"/api/vendedores/{vend_id}", headers={"X-Auth-Token": token_adm}, body_data=upd_v)
            self.assertEqual(s_put, 200)
            self.assertTrue(b_put.get("sucesso"))
        finally:
            # 5.3 Excluir vendedor
            s_del, b_del, _ = self._mock_http_request("DELETE", f"/api/vendedores/{vend_id}", headers={"X-Auth-Token": token_adm})
            self.assertEqual(s_del, 200)
            self.assertTrue(b_del.get("sucesso"))

    # =========================================================================
    # 6. TESTES DE ICMS POR ESTADO (ADMIN)
    # =========================================================================
    def test_06_icms_estados_admin(self):
        token_adm = self._login_admin()

        # 6.1 Listar estados
        s, b, _ = self._mock_http_request("GET", "/api/icms-estados")
        self.assertEqual(s, 200)
        self.assertTrue(len(b) >= 27)

        # 6.2 Atualizar alíquota de SP
        s_sp, b_sp, _ = self._mock_http_request("PUT", "/api/icms-estados/SP", headers={"X-Auth-Token": token_adm}, body_data={"aliquota": 12.0})
        self.assertEqual(s_sp, 200)
        self.assertTrue(b_sp.get("sucesso"))

    # =========================================================================
    # 7. TESTES DE HISTÓRICO DE AUDITORIA (ADMIN)
    # =========================================================================
    def test_07_historico_admin_auditoria(self):
        token_adm = self._login_admin()

        # 7.1 Consultar histórico
        s, b, _ = self._mock_http_request("GET", "/api/admin/historico?limite=100", headers={"X-Auth-Token": token_adm})
        self.assertEqual(s, 200)
        self.assertTrue(b.get("sucesso"))
        self.assertIn("historico", b)
        logs = b["historico"]
        self.assertIsInstance(logs, list)

        # 7.2 Cada log deve ter campos de antes/depois, data_hora, usuario, modulo, acao
        if logs:
            log0 = logs[0]
            self.assertIn("data_hora", log0)
            self.assertIn("modulo", log0)
            self.assertIn("acao", log0)
            self.assertIn("item_modificado", log0)
            self.assertIn("valor_antes", log0)
            self.assertIn("valor_depois", log0)

    # =========================================================================
    # 8. TESTES DE CÁLCULO E SIMULAÇÃO DE ORÇAMENTOS
    # =========================================================================
    def test_08_calculo_orcamento_multiplos_cenarios(self):
        materiais, _ = database.get_materiais_matriz()
        self.assertTrue(len(materiais) > 0)
        mat_id = materiais[0]["id"]

        # 8.1 Cálculo básico 1 item sem acabamento
        calc1 = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 1000,
            "altura_mm": 100,
            "largura_mm": 50,
            "qtd_modelos": 1,
            "pistas": 1,
            "quantidade_por_rolo": 1000,
            "comissao_agencia": 0.0,
            "estado_destino": "PR"
        })
        self.assertTrue(calc1.get("sucesso"))
        self.assertEqual(calc1["qtd_itens"], 1)
        self.assertGreater(calc1["valor_total"], 0.0)

        # 8.2 Cálculo com CA e Frete
        calc2 = app.calcular_orcamento({
            "material_id": mat_id,
            "tiragem": 1000,
            "altura_mm": 100,
            "largura_mm": 50,
            "qtd_modelos": 1,
            "pistas": 1,
            "comissao_agencia": 10.0,
            "estado_destino": "SP",
            "valor_frete": 50.0
        })
        self.assertTrue(calc2.get("sucesso"))
        self.assertGreater(calc2["valor_total"], calc1["valor_total"])

        # 8.3 Cálculo com erro de entrada
        calc_err = app.calcular_orcamento({"material_id": 999999, "tiragem": 1000, "altura_mm": 100, "largura_mm": 50})
        self.assertFalse(calc_err.get("sucesso"))
        self.assertIn("Material", calc_err.get("erro"))

    # =========================================================================
    # 9. TESTES DE SALVAMENTO, BUSCA, EDIÇÃO, DUPLICAÇÃO E PDF DE ORÇAMENTOS
    # =========================================================================
    def test_09_ciclo_completo_orcamento(self):
        token_vend = self._login_vendedor()
        materiais, _ = database.get_materiais_matriz()
        mat_id = materiais[0]["id"]

        # 9.1 Salvar orçamento com 2 itens
        orc_payload = {
            "cliente_nome": "Cliente Teste Integracao Total",
            "cliente_contato": "Contato Aud",
            "cliente_telefone": "(41) 98888-7777",
            "descricao_produto": "Rótulo Primário Teste",
            "material_id": mat_id,
            "altura_mm": 80,
            "largura_mm": 40,
            "qtd_modelos": 1,
            "tiragem": 2000,
            "pistas": 3,
            "quantidade_por_rolo": 1000,
            "comissao_agencia": 5.0,
            "estado_destino": "PR",
            "valor_frete": 30.0,
            "itens": [
                {
                    "descricao_produto": "Rótulo Primário Teste",
                    "altura_mm": 80, "largura_mm": 40, "qtd_modelos": 1, "tiragem": 2000,
                    "pistas": 3, "quantidade_por_rolo": 1000,
                    "laminacao": True, "verniz": False, "hot_stamping": False, "serigrafia": False
                },
                {
                    "descricao_produto": "Rótulo Secundário Verso",
                    "altura_mm": 80, "largura_mm": 40, "qtd_modelos": 1, "tiragem": 2000,
                    "pistas": 3, "quantidade_por_rolo": 1000,
                    "laminacao": False, "verniz": True, "hot_stamping": False, "serigrafia": False
                }
            ]
        }
        s_post, b_post, _ = self._mock_http_request("POST", "/api/orcamentos", headers={"X-Auth-Token": token_vend}, body_data=orc_payload)
        self.assertEqual(s_post, 200, f"Erro salvar orcamento: {b_post}")
        self.assertTrue(b_post.get("sucesso"))
        orc_id = b_post["id"]

        try:
            # 9.2 Buscar orçamento por ID
            s_get, b_get, _ = self._mock_http_request("GET", f"/api/orcamentos/{orc_id}", headers={"X-Auth-Token": token_vend})
            self.assertEqual(s_get, 200)
            self.assertEqual(b_get["cliente_nome"], "Cliente Teste Integracao Total")
            self.assertEqual(len(b_get["itens"]), 2)

            # 9.3 Atualizar orçamento (PUT)
            orc_payload["cliente_nome"] = "Cliente Teste Integracao Total Atualizado"
            orc_payload["status"] = "Aprovado"
            s_put, b_put, _ = self._mock_http_request("PUT", f"/api/orcamentos/{orc_id}", headers={"X-Auth-Token": token_vend}, body_data=orc_payload)
            self.assertEqual(s_put, 200)
            self.assertTrue(b_put.get("sucesso"))

            # 9.4 Visualizar proposta comercial HTML
            s_vis, _, h_vis = self._mock_http_request_raw("GET", f"/api/orcamentos/{orc_id}/visualizar", headers={"X-Auth-Token": token_vend})
            self.assertEqual(s_vis, 200)
            self.assertIn("text/html", h_vis.get("content-type", ""))

            # 9.5 Baixar PDF
            s_pdf, _, h_pdf = self._mock_http_request_raw("GET", f"/api/orcamentos/{orc_id}/pdf", headers={"X-Auth-Token": token_vend})
            self.assertEqual(s_pdf, 200)
            self.assertIn("pdf", h_pdf.get("content-type", ""))

            # 9.6 Duplicar orçamento
            s_dup, b_dup, _ = self._mock_http_request("POST", f"/api/orcamentos/{orc_id}/duplicar", headers={"X-Auth-Token": token_vend})
            self.assertEqual(s_dup, 200)
            self.assertTrue(b_dup.get("sucesso"))
            dup_id = b_dup["novo_id"]
            # Excluir duplicata
            self._mock_http_request("DELETE", f"/api/orcamentos/{dup_id}", headers={"X-Auth-Token": token_vend})

        finally:
            # 9.7 Excluir orçamento original
            s_del, b_del, _ = self._mock_http_request("DELETE", f"/api/orcamentos/{orc_id}", headers={"X-Auth-Token": token_vend})
            self.assertEqual(s_del, 200)
            self.assertTrue(b_del.get("sucesso"))

    # =========================================================================
    # 10. TESTES DE CONFIGURAÇÕES E LIMITES (ADMIN)
    # =========================================================================
    def test_10_configuracoes_e_parametros_admin(self):
        token_adm = self._login_admin()

        # 10.1 Listar configurações
        s, b, _ = self._mock_http_request("GET", "/api/configuracoes", headers={"X-Auth-Token": token_adm})
        self.assertEqual(s, 200)
        self.assertIn("limite_min_m2", b)
        self.assertIn("limite_max_m2", b)

        # 10.2 Atualizar limites via /api/limites (PUT)
        s_lim, b_lim, _ = self._mock_http_request("PUT", "/api/limites", headers={"X-Auth-Token": token_adm}, body_data={
            "limite_min_m2": 5.0,
            "limite_max_m2": 130.0
        })
        self.assertEqual(s_lim, 200)
        self.assertTrue(b_lim.get("sucesso"))

        # 10.3 Atualizar parâmetros de acabamentos via /api/configuracoes (POST)
        s_cfg, b_cfg, _ = self._mock_http_request("POST", "/api/configuracoes", headers={"X-Auth-Token": token_adm}, body_data={
            "custo_laminacao_m2": 1.60,
            "custo_verniz_m2": 2.05,
            "custo_hot_stamping_m2": 6.20,
            "custo_serigrafia_m2": 2.05,
            "custo_pre_impressao_modelo": 10.00,
            "folga_padrao_mm": 10.0
        })
        self.assertEqual(s_cfg, 200)
        self.assertTrue(b_cfg.get("sucesso"))

if __name__ == '__main__':
    unittest.main()
