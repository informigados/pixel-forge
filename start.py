import argparse
import os
import socket
import sys
import threading
import time
import webbrowser

from pathlib import Path

from setup_ffmpeg import download_ffmpeg
from app.utils import external_program_env, find_media_tool

MIN_PYTHON_VERSION = (3, 11)

def find_free_port(start_port=8000, max_port=8100):
    """
    Encontra uma porta livre disponível no sistema, começando de start_port.
    Tenta ligar o socket para garantir que a porta está realmente livre.
    """
    for port in range(start_port, max_port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                # Verifica disponibilidade apenas na interface local para manter o escopo do app em loopback.
                s.bind(('127.0.0.1', port))
                return port
            except OSError:
                continue
    return None

def open_browser(url):
    """Abre o navegador padrão após um breve delay."""
    time.sleep(2) # Aguarda o servidor iniciar
    print(f"Abrindo navegador em: {url}")
    if getattr(sys, "frozen", False) and sys.platform.startswith("linux"):
        import subprocess
        subprocess.Popen(["xdg-open", url], env=external_program_env())
    else:
        webbrowser.open(url)


def ensure_ffmpeg_available() -> bool:
    if all(find_media_tool(name) for name in ("ffmpeg", "ffprobe")):
        return True
    if getattr(sys, "frozen", False) or sys.platform != "win32":
        print("FFmpeg e FFprobe indispon?veis. Consulte as instru??es de instala??o.")
        return False
    try:
        download_ffmpeg()
    except Exception as exc:
        print(f"Falha durante configura??o autom?tica do FFmpeg: {exc}")
    return all(find_media_tool(name) for name in ("ffmpeg", "ffprobe"))


def ensure_supported_python_version(version_info=None) -> bool:
    current = version_info or sys.version_info
    current_version = tuple(current[:2]) if not hasattr(current, "major") else (current.major, current.minor)
    if current_version >= MIN_PYTHON_VERSION:
        return True

    if hasattr(current, "major"):
        detected = f"{current.major}.{current.minor}.{getattr(current, 'micro', 0)}"
    else:
        detected = ".".join(str(part) for part in current[:3])

    print(
        "Erro: Python "
        f"{MIN_PYTHON_VERSION[0]}.{MIN_PYTHON_VERSION[1]}+ e obrigatorio. "
        f"Versao detectada: {detected}"
    )
    return False


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Bootstrap do Pixel Forge.")
    parser.add_argument("--check-python", action="store_true", help="Verifica se a versao do Python e suportada.")
    parser.add_argument("--check-ffmpeg", action="store_true", help="Verifica se FFmpeg/FFprobe estao disponiveis.")
    parser.add_argument("--select-folder", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--folder-result-file", help=argparse.SUPPRESS)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--no-browser", action="store_true", help="Inicia somente o serviço local, sem janela.")
    mode.add_argument("--browser", action="store_true", help="Abre no navegador em vez da janela do aplicativo.")
    mode.add_argument("--desktop", action="store_true", help="Abre em uma janela nativa.")
    return parser


def main(argv=None) -> int:
    from app.desktop import prepare_desktop_logging
    prepare_desktop_logging()
    args = _build_arg_parser().parse_args(argv)

    if args.select_folder:
        if sys.stdout is not None:
            sys.stdout.reconfigure(encoding='utf-8')
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        try:
            folder = filedialog.askdirectory() or ''
            if args.folder_result_file:
                import json
                Path(args.folder_result_file).write_text(json.dumps({'path': folder}), encoding='utf-8')
            else:
                print(folder)
        finally:
            root.destroy()
        return 0

    if args.check_python or args.check_ffmpeg:
        if args.check_python and not ensure_supported_python_version():
            return 1
        if args.check_ffmpeg and not ensure_ffmpeg_available():
            return 1
        return 0

    if not ensure_supported_python_version():
        return 1
    if not ensure_ffmpeg_available() and sys.platform == "win32":
        return 1

    port = find_free_port()
    
    if port is None:
        print("Erro Crítico: Nenhuma porta disponível entre 8000 e 8100.")
        print("Por favor, feche algumas aplicações e tente novamente.")
        sys.exit(1)
        
    host = "127.0.0.1"
    url = f"http://localhost:{port}"
    reload_enabled = not getattr(sys, "frozen", False) and os.getenv("PIXEL_FORGE_DEV_RELOAD", "").strip().lower() in {"1", "true", "yes", "on"}

    if not args.no_browser and not args.browser and (sys.platform == 'win32' or args.desktop or (sys.platform == 'darwin' and getattr(sys, 'frozen', False))):
        from app.desktop import run_desktop, show_startup_error
        try:
            run_desktop(port)
            return 0
        except Exception as error:
            show_startup_error(error)
            return 1
    
    print("===================================================")
    print("  Pixel Forge - Equipe Informigados")
    print("  Iniciando sistema de forma inteligente...")
    print(f"  Porta selecionada: {port}")
    print(f"  Acesse: {url}")
    print("===================================================")
    
    if not args.no_browser:
        threading.Thread(target=open_browser, args=(url,), daemon=True).start()
    
    # reload deve ficar desativado por padrão para execução estável (produção/local final).
    # Use PIXEL_FORGE_DEV_RELOAD=1 apenas em desenvolvimento.
    try:
        import uvicorn
        if getattr(sys, "frozen", False):
            from app.main import app
            uvicorn.run(app, host=host, port=port, reload=False)
        else:
            uvicorn.run("app.main:app", host=host, port=port, reload=reload_enabled)
    except KeyboardInterrupt:
        print("\nSistema encerrado pelo usuário.")
    except Exception as e:
        print(f"\nErro ao iniciar o servidor: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
