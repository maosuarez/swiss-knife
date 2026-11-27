"""
🔢 hash — Hash de cadenas y archivos
═══════════════════════════════════════════════════════════════
Calcula el hash de un texto o de un archivo con uno o varios algoritmos.

Algoritmos:  md5 · sha1 · sha256 (default) · sha512 · blake2b
Entrada:     cadena directa o ruta de archivo (autodetección)

Ejemplos:
    knife hash "hola mundo"
    knife hash "hola mundo" --algo md5
    knife hash archivo.iso --algo sha256
    knife hash documento.pdf --all
    knife hash archivo.zip --algo sha256 --check 3a7bd3e2...
═══════════════════════════════════════════════════════════════
"""

import sys
import argparse
import hashlib
from pathlib import Path

from rich.console import Console

console = Console()


# ─── Dependencias ─────────────────────────────────────────────────────────────

DEPENDENCIAS: dict[str, str] = {
    "rich": "rich",
}

ALGOS = ["md5", "sha1", "sha256", "sha512", "blake2b"]
CHUNK = 1 << 16  # 64 KB


def hash_bytes_source(data: bytes | None, path: Path | None, algo: str) -> str:
    """Calcula el hash de un bloque de bytes o de un archivo (lectura por chunks)."""
    h = hashlib.new(algo)
    if path is not None:
        with open(path, "rb") as f:
            while chunk := f.read(CHUNK):
                h.update(chunk)
    else:
        h.update(data or b"")
    return h.hexdigest()


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife hash",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", help="Texto a hashear o ruta de archivo")
    parser.add_argument(
        "--algo", "-a",
        default="sha256",
        choices=ALGOS,
        help="Algoritmo de hash (default: sha256)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Calcular con todos los algoritmos disponibles",
    )
    parser.add_argument(
        "--check",
        metavar="HASH",
        help="Comparar contra un hash esperado (verificación de integridad)",
    )

    args = parser.parse_args()

    # Autodetección: si existe como archivo, hashea el archivo; si no, es texto.
    candidate = Path(args.input)
    is_file = candidate.exists() and candidate.is_file()
    path = candidate if is_file else None
    data = None if is_file else args.input.encode("utf-8")
    fuente = candidate.name if is_file else f'"{args.input}"'

    algos = ALGOS if args.all else [args.algo]

    console.print(f"[yellow]⏳ Hashing:[/yellow] {fuente}")
    resultados: dict[str, str] = {}
    for algo in algos:
        resultados[algo] = hash_bytes_source(data, path, algo)
        console.print(f"  [cyan]{algo:<8}[/cyan] [green]{resultados[algo]}[/green]")

    if args.check:
        esperado = args.check.strip().lower()
        obtenido = resultados[args.algo].lower()
        if esperado == obtenido:
            console.print("[green]✓ Coincide: el hash es idéntico.[/green]")
        else:
            console.print("[red]✗ NO coincide: el hash es distinto.[/red]")
            sys.exit(1)
