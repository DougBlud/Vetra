"""
Vetra - Cliente Desktop Nativo
Abre o sistema de orçamentos em janela dedicada independente com suporte a
fixar na barra de tarefas (Pin to Taskbar) com ícone próprio e sem agrupar com o navegador.
Inclui API nativa do Windows para salvar propostas em PDF via diálogo 'Salvar Como'
e abertura automática do arquivo gerado no visualizador padrão.
"""
import os
import sys
import ctypes
from ctypes import wintypes
import re
import base64
import shutil
import subprocess
import threading
import webview

# 1. Definir AppUserModelID para o Windows identificar como aplicativo independente
try:
    APP_ID = "Vetra.SimuladorOrcamentos.App.1"
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
except Exception:
    pass


def obter_url_servidor():
    """Identifica o endereço do servidor a partir da variável de ambiente SERVER_URL ou config_servidor.ini."""
    env_url = os.environ.get("SERVER_URL", "").strip()
    if env_url:
        return env_url

    base_dir = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
    ini_path = os.path.join(base_dir, "config_servidor.ini")

    server_url = "http://localhost:5000"

    if os.path.exists(ini_path):
        try:
            with open(ini_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("SERVER_URL="):
                        server_url = line.split("=", 1)[1].strip()
                        return server_url
        except Exception:
            pass

    return server_url


class NativeAppApi:
    """API nativa exposta ao JavaScript para salvamento de arquivos e recursos do Windows."""

    def __init__(self):
        self._window = None

    def set_window(self, win):
        self._window = win

    def is_native(self):
        """Informa à interface que ela está rodando no cliente nativo executável."""
        return True

    def salvar_pdf_base64(self, b64_content, nome_sugerido="Proposta_Vetra.pdf"):
        """
        Abre o diálogo nativo do Windows 'Salvar Como' (GetSaveFileNameW via comdlg32.dll)
        em thread STA dedicada e vinculada à janela em primeiro plano.
        Salva o arquivo e o abre automaticamente com o visualizador padrão de PDF do Windows.
        """
        try:
            if not b64_content:
                return {"sucesso": False, "erro": "Conteúdo do arquivo PDF não recebido"}

            nome_limpo = re.sub(
                r'[\\/*?:"<>|]', "_", str(nome_sugerido or "Proposta_Vetra.pdf")
            ).strip()
            if not nome_limpo.lower().endswith(".pdf"):
                nome_limpo += ".pdf"

            pdf_bytes = base64.b64decode(b64_content)

            caminho_escolhido = [None]

            def sta_worker():
                try:
                    class OPENFILENAMEW(ctypes.Structure):
                        _fields_ = [
                            ("lStructSize", wintypes.DWORD),
                            ("hwndOwner", wintypes.HWND),
                            ("hInstance", wintypes.HINSTANCE),
                            ("lpstrFilter", wintypes.LPCWSTR),
                            ("lpstrCustomFilter", wintypes.LPWSTR),
                            ("nMaxCustFilter", wintypes.DWORD),
                            ("nFilterIndex", wintypes.DWORD),
                            ("lpstrFile", ctypes.c_void_p),
                            ("nMaxFile", wintypes.DWORD),
                            ("lpstrFileTitle", wintypes.LPWSTR),
                            ("nMaxFileTitle", wintypes.DWORD),
                            ("lpstrInitialDir", wintypes.LPCWSTR),
                            ("lpstrTitle", wintypes.LPCWSTR),
                            ("Flags", wintypes.DWORD),
                            ("nFileOffset", wintypes.WORD),
                            ("nFileExtension", wintypes.WORD),
                            ("lpstrDefExt", wintypes.LPCWSTR),
                            ("lCustData", wintypes.LPARAM),
                            ("lpfnHook", ctypes.c_void_p),
                            ("lpTemplateName", wintypes.LPCWSTR),
                            ("pvReserved", ctypes.c_void_p),
                            ("dwReserved", wintypes.DWORD),
                            ("FlagsEx", wintypes.DWORD),
                        ]

                    try:
                        ctypes.windll.ole32.CoInitializeEx(None, 2)  # COINIT_APARTMENTTHREADED
                    except Exception:
                        pass

                    buf_len = 4096
                    file_buffer = ctypes.create_unicode_buffer(nome_limpo, buf_len)

                    user_downloads = os.path.join(os.path.expanduser("~"), "Downloads")
                    pasta_inicial = (
                        user_downloads
                        if os.path.exists(user_downloads)
                        else os.path.expanduser("~")
                    )

                    hwnd = ctypes.windll.user32.GetForegroundWindow()

                    ofn = OPENFILENAMEW()
                    ofn.lStructSize = ctypes.sizeof(OPENFILENAMEW)
                    ofn.hwndOwner = hwnd
                    ofn.lpstrFilter = "Arquivo PDF (*.pdf)\0*.pdf\0Todos os Arquivos (*.*)\0*.*\0\0"
                    ofn.nFilterIndex = 1
                    ofn.lpstrFile = ctypes.cast(file_buffer, ctypes.c_void_p).value
                    ofn.nMaxFile = buf_len
                    ofn.lpstrInitialDir = pasta_inicial
                    ofn.lpstrTitle = "Salvar Proposta Comercial em PDF - Vetra"
                    ofn.lpstrDefExt = "pdf"
                    # OFN_OVERWRITEPROMPT (0x2) | OFN_NOCHANGEDIR (0x8) | OFN_PATHMUSTEXIST (0x800) | OFN_EXPLORER (0x80000)
                    ofn.Flags = 0x00000002 | 0x00000008 | 0x00000800 | 0x00080000

                    ok = ctypes.windll.comdlg32.GetSaveFileNameW(ctypes.byref(ofn))
                    if ok:
                        caminho_escolhido[0] = file_buffer.value
                except Exception:
                    pass

            t = threading.Thread(target=sta_worker)
            t.start()
            t.join()

            caminho_final = caminho_escolhido[0]

            if not caminho_final:
                return {"sucesso": False, "cancelado": True}

            if not caminho_final.lower().endswith(".pdf"):
                caminho_final += ".pdf"

            with open(caminho_final, "wb") as f:
                f.write(pdf_bytes)

            try:
                os.startfile(caminho_final)
            except Exception:
                pass

            return {
                "sucesso": True,
                "caminho": caminho_final,
                "nome": os.path.basename(caminho_final),
            }
        except Exception as e:
            return {"sucesso": False, "erro": str(e)}

    def imprimir(self):
        """Dispara a impressão nativa da janela."""
        try:
            if self._window:
                self._window.evaluate_js("window.print()")
            return {"sucesso": True}
        except Exception as e:
            return {"sucesso": False, "erro": str(e)}


def main():
    url = obter_url_servidor()

    # Habilitar suporte irrestrito a downloads e recursos no WebView2
    webview.settings["ALLOW_DOWNLOADS"] = True
    webview.settings["ALLOW_FILE_URLS"] = True

    api = NativeAppApi()

    # Criar janela nativa do aplicativo
    window = webview.create_window(
        title="Vetra - Simulador Comercial de Orçamentos de Rótulos",
        url=url,
        width=1366,
        height=850,
        min_size=(960, 600),
        confirm_close=False,
        text_select=True,
        js_api=api,
    )
    api.set_window(window)

    webview.start(private_mode=False)


if __name__ == "__main__":
    main()
