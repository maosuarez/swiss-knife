"""
fetch — Descarga y extrae texto limpio de una URL
═══════════════════════════════════════════════════════════════
Descarga una pagina web y extrae su texto legible, eliminando
scripts, estilos y etiquetas HTML.

Modos de extraccion:
    default       BeautifulSoup get_text() (sin deps nuevas)
    --readability trafilatura: extrae el articulo principal limpio

Flags:
    url            URL de la pagina a descargar (requerido)
    -o / --output  Guardar texto en archivo en vez de imprimir
    --timeout      Segundos antes de abortar la peticion (default: 15)
    --readability  Usar trafilatura para extraccion de articulo principal

Ejemplos:
    knife fetch https://example.com
    knife fetch https://example.com -o articulo.txt
    knife fetch https://example.com --timeout 30
    knife fetch https://example.com --readability
    knife fetch https://example.com --readability -o articulo.txt
═══════════════════════════════════════════════════════════════
"""

import sys
import argparse
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from rich.console import Console

from swiss_knife.core.deps import require
from swiss_knife.core.salida import AYUDA_FORCE, verificar_salida

console = Console(stderr=True)


# ─── Dependencias ─────────────────────────────────────────────────────────────

DEPENDENCIAS = {
    "requests": "requests",
    "bs4": "beautifulsoup4",
    "trafilatura": "trafilatura",
    "rich": "rich",
}


# User-Agent que imita un navegador real para evitar bloqueos basicos
_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)


def _extraer_beautifulsoup(html: str) -> str:
    """Extrae texto limpio de HTML usando BeautifulSoup."""
    soup = BeautifulSoup(html, "html.parser")

    # Eliminar nodos que no aportan contenido legible
    for nodo in soup(["script", "style", "noscript"]):
        nodo.decompose()

    texto = soup.get_text(separator="\n")
    # Colapsar lineas vacias consecutivas
    lineas = [linea.strip() for linea in texto.splitlines() if linea.strip()]
    return "\n".join(lineas)


def _extraer_trafilatura(html: str, url: str) -> str:
    """Extrae el articulo principal usando trafilatura."""
    trafilatura = require("trafilatura", DEPENDENCIAS["trafilatura"], stderr=True)
    resultado = trafilatura.extract(html, url=url, include_comments=False)
    if not resultado:
        console.print("[yellow]⚠ trafilatura no pudo extraer contenido; usando BeautifulSoup como fallback.[/yellow]")
        return _extraer_beautifulsoup(html)
    return resultado


def descargar(url: str, timeout: int) -> str:
    """Descarga la URL y devuelve el HTML crudo. Maneja errores de red."""
    cabeceras = {"User-Agent": _USER_AGENT}
    try:
        respuesta = requests.get(url, headers=cabeceras, timeout=timeout)
    except requests.exceptions.Timeout:
        console.print(f"[red]✗ Timeout: la peticion supero {timeout}s sin respuesta.[/red]")
        console.print("  Prueba con un valor mayor: --timeout 30")
        sys.exit(1)
    except requests.exceptions.ConnectionError:
        console.print("[red]✗ Error de conexion: no se pudo alcanzar la URL.[/red]")
        console.print("  Verifica la URL y tu conexion a internet.")
        sys.exit(1)
    except requests.exceptions.RequestException as exc:
        console.print(f"[red]✗ Error de red: {exc}[/red]")
        sys.exit(1)

    if respuesta.status_code != 200:
        console.print(
            f"[red]✗ HTTP {respuesta.status_code}: el servidor rechazo la peticion.[/red]"
        )
        console.print(f"  URL: {url}")
        sys.exit(1)

    return respuesta.text


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife fetch",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "url",
        help="URL de la pagina a descargar",
    )
    parser.add_argument(
        "-o", "--output",
        metavar="FILE",
        help="Guardar texto extraido en este archivo (default: stdout)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=15,
        metavar="SEG",
        help="Segundos de espera maxima para la peticion (default: 15)",
    )
    parser.add_argument(
        "--readability",
        action="store_true",
        help="Usar trafilatura para extraer el articulo principal (requiere: pip install trafilatura)",
    )

    parser.add_argument("--force", action="store_true", help=AYUDA_FORCE)

    args = parser.parse_args()

    if args.output:
        verificar_salida(args.output, args.force)

    console.print(f"[yellow]⏳ Descargando:[/yellow] {args.url}")
    html = descargar(args.url, args.timeout)

    if args.readability:
        texto = _extraer_trafilatura(html, args.url)
    else:
        texto = _extraer_beautifulsoup(html)

    if args.output:
        ruta = Path(args.output)
        ruta.write_text(texto, encoding="utf-8")
        console.print(f"[cyan]✓ Texto guardado en:[/cyan] {ruta.resolve()}")
    else:
        # Salida limpia a stdout para que sea pipeable
        print(texto)
