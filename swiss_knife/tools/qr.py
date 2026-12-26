"""
qr — Generador de códigos QR
═══════════════════════════════════════════════════════════════
Codifica texto, URLs o datos como código QR.
Sin -o, renderiza en ASCII directamente en la terminal.
Con -o, guarda una imagen PNG.

Niveles ECC:  L (7%) · M (15%, default) · Q (25%) · H (30%)
Colores:      nombres CSS o hex (#rrggbb)

Ejemplos:
    knife qr "https://ejemplo.com"
    knife qr "texto secreto" -o salida.png
    knife qr "texto" --ecc H --fg-color "#003366" --bg-color "#ffffcc"
    knife qr "texto" --size 8 -o qr_pequeno.png
═══════════════════════════════════════════════════════════════
"""

import sys
import argparse
from pathlib import Path

from swiss_knife.core.deps import require
from swiss_knife.core.respuesta import AYUDA_JSON, respuesta_json
from swiss_knife.core.salida import AYUDA_FORCE, verificar_salida


# ─── Dependencias ─────────────────────────────────────────────────────────────

DEPENDENCIAS = {
    "qrcode": "qrcode",
    "rich": "rich",
}


# ─── Mapa de niveles de corrección de errores ─────────────────────────────────

_ECC_MAP = None  # Se inicializa al cargar qrcode para no importar en top-level


def _get_ecc(nivel: str):
    """Devuelve la constante qrcode correspondiente al nivel ECC solicitado."""
    qrcode = require("qrcode", DEPENDENCIAS["qrcode"])
    mapa = {
        "L": qrcode.constants.ERROR_CORRECT_L,
        "M": qrcode.constants.ERROR_CORRECT_M,
        "Q": qrcode.constants.ERROR_CORRECT_Q,
        "H": qrcode.constants.ERROR_CORRECT_H,
    }
    return mapa[nivel.upper()]


# ─── Lógica principal ─────────────────────────────────────────────────────────

def crear_qr(text: str, ecc: str = "M", size: int = 10):
    """Construye el objeto QR listo para renderizar (lo comparten CLI e interfaz)."""
    qrcode = require("qrcode", DEPENDENCIAS["qrcode"])
    qr = qrcode.QRCode(error_correction=_get_ecc(ecc), box_size=size, border=4)
    qr.add_data(text)
    qr.make(fit=True)
    return qr


def generar_qr(text: str, output: str | None, fg_color: str, bg_color: str,
               ecc: str, size: int) -> None:
    """Genera el QR: ASCII en terminal o PNG en disco según si se pasa output."""
    from rich.console import Console
    console = Console()

    qr = crear_qr(text, ecc, size)

    if output:
        # Guardar imagen PNG con colores personalizados
        img = qr.make_image(fill_color=fg_color, back_color=bg_color)
        img.save(output)
        console.print(f"[green]✓ QR guardado:[/green] [cyan]{output}[/cyan]")
        console.print(
            f"  [yellow]ECC {ecc.upper()} · {fg_color}/{bg_color} · box_size={size}[/yellow]"
        )
    else:
        # Renderizar ASCII directamente en la terminal
        console.print(f"[yellow]QR para:[/yellow] [cyan]{text}[/cyan]")
        qr.print_ascii(invert=True)
        console.print(
            f"[yellow]ECC {ecc.upper()} · usa [/yellow][cyan]-o archivo.png[/cyan]"
            f"[yellow] para guardar imagen[/yellow]"
        )


# ─── Punto de entrada CLI ─────────────────────────────────────────────────────

def run():
    parser = argparse.ArgumentParser(
        description="Genera un código QR en ASCII (terminal) o PNG (con -o).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Ejemplos:\n"
            '  knife qr "https://ejemplo.com"\n'
            '  knife qr "texto" -o salida.png\n'
            '  knife qr "texto" --ecc H --fg-color "#003366"\n'
        ),
    )
    parser.add_argument("text", help="Texto, URL o datos a codificar")
    parser.add_argument("-o", "--output", metavar="FILE",
                        help="Ruta del archivo PNG de salida (omitir = ASCII en terminal)")
    parser.add_argument("--fg-color", default="black", metavar="COLOR",
                        help="Color del módulo (default: black)")
    parser.add_argument("--bg-color", default="white", metavar="COLOR",
                        help="Color del fondo (default: white)")
    parser.add_argument("--ecc", default="M", choices=["L", "M", "Q", "H"],
                        help="Nivel de corrección de errores L/M/Q/H (default: M)")
    parser.add_argument("--size", type=int, default=10, metavar="PX",
                        help="Tamaño de cada módulo en px para PNG (default: 10)")

    parser.add_argument("--force", action="store_true", help=AYUDA_FORCE)
    parser.add_argument("--json", action="store_true", help=AYUDA_JSON)

    args = parser.parse_args()

    with respuesta_json(args.json) as datos:
        _ejecutar(args, datos)


def _ejecutar(args: argparse.Namespace, datos: dict) -> None:
    """Ejecuta la operación y anota en `datos` el resultado para --json."""
    if args.json and not args.output:
        raise ValueError("--json requiere -o para guardar la imagen")
    if args.output:
        verificar_salida(args.output, args.force)

    generar_qr(
        text=args.text,
        output=args.output,
        fg_color=args.fg_color,
        bg_color=args.bg_color,
        ecc=args.ecc,
        size=args.size,
    )
    if args.output:
        datos.update(output=str(Path(args.output).resolve()), text=args.text)
