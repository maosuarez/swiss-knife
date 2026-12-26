#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║                     🔪 Swiss Knife CLI                       ║
║        Navaja suiza de herramientas para Windows/CLI         ║
╚══════════════════════════════════════════════════════════════╝

Uso:
    knife <herramienta> [opciones]
    knife --list
    knife <herramienta> --help

Herramientas disponibles:
    transcribe      Transcribe audio/video a texto (Whisper · timestamps · diarización · MD)
    rembg           Elimina el fondo de una imagen
    crypto	    Cifrar/descifrar/codificar un mensaje
    transform	    Convertir archivos (media, docs, JSON/YAML/TOML/CSV)
    clip	    Recortar Audio-Video
    find-dup	    Detectar archivos duplicados
    img-info	    Muestra/elimina metadata de imagenes
    compress	    Comprime imagenes y videos
    merge-pdf	    Une/divide/extrae paginas de PDFs
    fetch	    Descarga URL con texto limpio
    qr		    Generar codigos QR
    hash	    Hash de cadenas o archivos
    password	    Genera contraseñas/passphrases/UUID
    texts	    Transforma, analiza y revisa ortografía de textos
    gui		    Abre la interfaz de escritorio (--install crea el acceso)
"""

import sys
import argparse
import importlib
from pathlib import Path

from swiss_knife import __version__

# Windows cp1252 no puede encodear box-drawing ni emoji — forzar UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ─── Registro de herramientas ─────────────────────────────────────────────────
# Añade aquí cada nueva herramienta: "nombre": ("modulo", "descripcion")
TOOLS: dict[str, tuple[str, str]] = {
    "transcribe": (
        "swiss_knife.tools.transcribe",
        "Transcribe audio/video a texto (Whisper local · timestamps · diarización · export MD)",
    ),
    "rembg": (
        "swiss_knife.tools.rembg_tool",
        "Elimina el fondo de imágenes (JPG/PNG/WEBP) con IA local",
    ),
    "crypto": (
        "swiss_knife.tools.encryption",
        "Cifrado, descifrado y ataques (César, Vigenere, Afín, Rail Fence, Columnar, Base64)",
    ),
    "transform": (
        "swiss_knife.tools.transform",
        "Conversión de archivos: audio, video, docs, y datos (JSON·YAML·TOML·CSV·batch)",
    ),
    "clip": (
        "swiss_knife.tools.clip",
        "Recorta audio/video por tiempo sin pérdida de calidad (ffmpeg)",
    ),
    "find-dup": (
	"swiss_knife.tools.find_dup", "Detecta archivos duplicados por hash"
    ),
    "img-info": ("swiss_knife.tools.img_info", "Muestra metadata EXIF de imágenes"),
    "compress": ("swiss_knife.tools.compress", "Comprime imágenes y videos"),
    "merge-pdf": ("swiss_knife.tools.merge_pdf", "Une múltiples PDFs"),
    "fetch": ("swiss_knife.tools.fetch", "Descarga una URL como texto limpio"),
    "qr": ("swiss_knife.tools.qr", "Genera códigos QR"),
    "hash": ("swiss_knife.tools.hash", "Calcula hash de cadenas o archivos (MD5·SHA·BLAKE2)"),
    "password": ("swiss_knife.tools.password", "Genera contraseñas, passphrases o UUID seguros"),
    "texts": ("swiss_knife.tools.texts", "Transforma, limpia, analiza y revisa ortografía de textos"),
    "gui": ("swiss_knife.gui.comando", "Abre la interfaz de escritorio (--install crea el acceso en el menú)"),
}

BANNER = f"""
\033[33m╔══════════════════════════════════════════════════╗
║            🔪  Swiss Knife CLI  v{__version__}            ║
╚══════════════════════════════════════════════════╝\033[0m
"""


def list_tools() -> None:
    print(BANNER)
    print("\033[1mHerramientas disponibles:\033[0m\n")
    for name, (_, desc) in TOOLS.items():
        print(f"  \033[36m{name:<16}\033[0m {desc}")
    print()
    print("Uso:  \033[32mknife <herramienta> --help\033[0m  para ver opciones de cada tool")
    print()


def load_tool(name: str):
    """Importa dinámicamente el módulo de la herramienta solicitada."""
    if name not in TOOLS:
        print(f"\033[31m✗ Herramienta '{name}' no encontrada.\033[0m")
        print("  Ejecuta \033[33mknife --list\033[0m para ver las disponibles.")
        sys.exit(1)

    module_path, _ = TOOLS[name]
    try:
        return importlib.import_module(module_path)
    except ImportError as e:
        print(f"\033[31m✗ Error cargando '{name}': {e}\033[0m")
        print("  Verifica que las dependencias estén instaladas en el .venv")
        sys.exit(1)


def main() -> None:
    # Sin argumentos → mostrar lista
    if len(sys.argv) == 1:
        list_tools()
        sys.exit(0)

    # --list → mostrar lista
    if sys.argv[1] in ("--list", "-l"):
        list_tools()
        sys.exit(0)

    # --version
    if sys.argv[1] in ("--version", "-v"):
        print(f"Swiss Knife CLI v{__version__}")
        sys.exit(0)

    tool_name = sys.argv[1]

    # Pasar el control + argumentos restantes a la herramienta
    # sys.argv[2:] son los argumentos propios de la tool
    sys.argv = [f"knife {tool_name}"] + sys.argv[2:]

    module = load_tool(tool_name)

    if not hasattr(module, "run"):
        print(f"\033[31m✗ El módulo '{tool_name}' no expone una función run().\033[0m")
        sys.exit(1)

    module.run()


if __name__ == "__main__":
    main()
