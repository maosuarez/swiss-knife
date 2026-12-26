# PyInstaller: una carpeta con tres ejecutables que comparten bibliotecas.
#   knife-gui  ventana        knife  terminal        knife-mcp  servidor MCP
# Uso: pyinstaller packaging/swiss-knife.spec --noconfirm

from PyInstaller.utils.hooks import collect_data_files, collect_submodules, copy_metadata

# Las herramientas se cargan con importlib, así que PyInstaller no las detecta solo
ocultos = collect_submodules("swiss_knife") + collect_submodules("mcp.server") + [
    "jwt", "pypdf", "qrcode", "qrcode.image.pil", "spellchecker", "tomli_w", "yaml",
]
datos = collect_data_files("swiss_knife") + collect_data_files("spellchecker") + copy_metadata("mcp")
# Complementos pesados: se usan desde la instalación de Python, no desde el instalador
excluidos = ["torch", "whisper", "rembg", "pyannote", "onnxruntime", "speech_recognition",
             "pydub", "pdf2docx", "cv2", "tkinter", "matplotlib", "numba", "scipy"]


def analizar(entrada):
    return Analysis([entrada], pathex=[".."], hiddenimports=ocultos, datas=datos, excludes=excluidos)


piezas = []
for nombre, entrada, consola in [
    ("knife-gui", "entrada_gui.py", False),
    ("knife", "entrada_cli.py", True),
    ("knife-mcp", "entrada_mcp.py", True),
]:
    analisis = analizar(entrada)
    piezas += [
        EXE(PYZ(analisis.pure), analisis.scripts, exclude_binaries=True, name=nombre, console=consola),
        analisis.binaries,
        analisis.datas,
    ]

COLLECT(*piezas, name="SwissKnife")
