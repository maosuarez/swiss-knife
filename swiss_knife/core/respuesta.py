"""
Salida --json: un único objeto en stdout, apto para scripts y agentes.

    {"ok": true,  "data": {...}}
    {"ok": false, "error": "..."}     (código de salida 1)
"""

import contextlib
import io
import json
import re
import sys

AYUDA_JSON = "Imprimir el resultado como un único objeto JSON en stdout"

_ANSI = re.compile(r"\x1b\[[0-9;]*m")


def extraer_error(salida: str) -> str:
    """Resume lo impreso por una herramienta: desde el primer ✗, sin colores ni saltos."""
    lineas = [linea.strip() for linea in _ANSI.sub("", salida).splitlines() if linea.strip()]
    inicio = next((i for i, linea in enumerate(lineas) if "✗" in linea), 0)
    texto = " ".join(lineas[inicio:])
    return texto[texto.find("✗") + 1:].strip().removeprefix("Error: ") or "la operación falló"


@contextlib.contextmanager
def errores_como_excepcion():
    """Convierte los sys.exit() y mensajes de una herramienta en ValueError."""
    captura = io.StringIO()
    try:
        with contextlib.redirect_stdout(captura), contextlib.redirect_stderr(captura):
            yield
    except SystemExit as e:
        if e.code not in (None, 0):
            raise ValueError(extraer_error(captura.getvalue())) from e


@contextlib.contextmanager
def respuesta_json(activo: bool):
    """Entrega un dict que la herramienta rellena; si --json está activo, lo publica."""
    datos: dict = {}
    if not activo:
        yield datos
        return
    try:
        with errores_como_excepcion():
            yield datos
    except Exception as e:
        print(json.dumps({"ok": False, "error": str(e) or type(e).__name__}, ensure_ascii=False))
        sys.exit(1)
    print(json.dumps({"ok": True, "data": datos}, ensure_ascii=False))
