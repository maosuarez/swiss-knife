"""
merge-pdf — Operaciones sobre archivos PDF
═══════════════════════════════════════════════════════════════
Une, divide, extrae o elimina páginas de PDFs usando pypdf.

Operaciones (flags mutuamente excluyentes; default = merge):
    MERGE   (default)  une dos o más PDFs en uno
    SPLIT   --split    divide un PDF en múltiples archivos por rangos de páginas
    EXTRACT --extract  extrae páginas a un único PDF de salida
    DELETE  --delete   copia el PDF omitiendo las páginas indicadas

Sintaxis de rangos:
    Coma = lista de páginas/rangos.  Guion = rango inclusivo.  1-indexed.
    Ejemplos:  1,3,5-8   /   1-3,4-10   /   2,5

Ejemplos:
    knife merge-pdf a.pdf b.pdf c.pdf -o salida.pdf
    knife merge-pdf input.pdf --split 1-3,4-10
    knife merge-pdf input.pdf --extract 1,3,5-8 -o extraido.pdf
    knife merge-pdf input.pdf --delete 2,5 -o limpio.pdf
═══════════════════════════════════════════════════════════════
"""

import sys
import argparse
from pathlib import Path

from rich.console import Console

from swiss_knife.core.deps import require
from swiss_knife.core.salida import AYUDA_FORCE, verificar_salida

console = Console()


# ─── Dependencias ─────────────────────────────────────────────────────────────

DEPENDENCIAS = {
    "pypdf": "pypdf",
    "rich": "rich",
}


# ─── Parseo de rangos ─────────────────────────────────────────────────────────

def _parsear_rangos(spec: str) -> list[int]:
    """Convierte una especificación de rangos como '1,3,5-8' en lista de índices 0-based.

    Acepta: números individuales, rangos con guion (inclusivos), separados por coma.
    Las páginas en la especificación son 1-indexed; devuelve índices 0-based.
    """
    indices = []
    for parte in spec.split(","):
        parte = parte.strip()
        if "-" in parte:
            inicio, fin = parte.split("-", 1)
            indices.extend(range(int(inicio) - 1, int(fin)))
        else:
            indices.append(int(parte) - 1)
    return indices


def _label_rango(chunk: str) -> str:
    """Genera un sufijo de archivo seguro para un chunk de rango, ej. '1-3' -> 'p1_3'."""
    return "p" + chunk.strip().replace("-", "_")


# ─── Operaciones ──────────────────────────────────────────────────────────────

def _merge(archivos: list[Path], salida: Path) -> None:
    """Une una lista de PDFs en un único archivo de salida."""
    pypdf = require("pypdf", DEPENDENCIAS["pypdf"])
    PdfWriter = pypdf.PdfWriter

    escritor = PdfWriter()
    total_paginas = 0

    for ruta in archivos:
        if not ruta.exists():
            console.print(f"[red]Archivo no encontrado: {ruta}[/red]")
            sys.exit(1)
        lector = pypdf.PdfReader(str(ruta))
        for pagina in lector.pages:
            escritor.add_page(pagina)
        total_paginas += len(lector.pages)
        console.print(f"[yellow]  + {ruta.name} ({len(lector.pages)} págs)[/yellow]")

    with open(salida, "wb") as f:
        escritor.write(f)

    tam_kb = salida.stat().st_size // 1024
    console.print(f"[green]Merge completado.[/green]")
    console.print(f"[cyan]  Salida  :[/cyan] {salida}")
    console.print(f"[cyan]  Páginas :[/cyan] {total_paginas}")
    console.print(f"[cyan]  Tamaño  :[/cyan] {tam_kb} KB")


def _split(entrada: Path, spec: str, forzar: bool = False) -> None:
    """Divide el PDF de entrada generando un archivo por cada chunk del spec."""
    pypdf = require("pypdf", DEPENDENCIAS["pypdf"])

    if not entrada.exists():
        console.print(f"[red]Archivo no encontrado: {entrada}[/red]")
        sys.exit(1)

    lector = pypdf.PdfReader(str(entrada))
    total = len(lector.pages)
    chunks = [c.strip() for c in spec.split(",") if "-" in c or c.strip().isdigit()]

    # Re-parsear: cada elemento top-level separado por coma puede ser un rango
    # La lógica aquí es: cada segmento separado por coma es UN chunk (un archivo de salida).
    # Dentro de un chunk, si tiene guion es rango; si no, es página individual.
    archivos_salida = []

    for chunk in [c.strip() for c in spec.split(",")]:
        # Detectar si el chunk es solo un número o un rango X-Y
        if "-" in chunk:
            inicio_s, fin_s = chunk.split("-", 1)
            indices = list(range(int(inicio_s) - 1, int(fin_s)))
            label = f"p{inicio_s}_{fin_s}"
        else:
            indices = [int(chunk) - 1]
            label = f"p{chunk}"

        escritor = pypdf.PdfWriter()
        paginas_validas = 0
        for idx in indices:
            if 0 <= idx < total:
                escritor.add_page(lector.pages[idx])
                paginas_validas += 1

        nombre_salida = verificar_salida(
            entrada.parent / f"{entrada.stem}_{label}.pdf", forzar, (entrada,)
        )
        with open(nombre_salida, "wb") as f:
            escritor.write(f)

        tam_kb = nombre_salida.stat().st_size // 1024
        archivos_salida.append((nombre_salida, paginas_validas, tam_kb))
        console.print(f"[yellow]  → {nombre_salida.name} ({paginas_validas} págs)[/yellow]")

    console.print(f"[green]Split completado: {len(archivos_salida)} archivo(s).[/green]")
    for ruta, pags, kb in archivos_salida:
        console.print(f"[cyan]  {ruta.name}[/cyan] — {pags} págs · {kb} KB")


def _extract(entrada: Path, spec: str, salida: Path) -> None:
    """Extrae las páginas indicadas en spec y las escribe en un único PDF de salida."""
    pypdf = require("pypdf", DEPENDENCIAS["pypdf"])

    if not entrada.exists():
        console.print(f"[red]Archivo no encontrado: {entrada}[/red]")
        sys.exit(1)

    lector = pypdf.PdfReader(str(entrada))
    total = len(lector.pages)
    indices = _parsear_rangos(spec)

    escritor = pypdf.PdfWriter()
    paginas_validas = 0
    for idx in indices:
        if 0 <= idx < total:
            escritor.add_page(lector.pages[idx])
            paginas_validas += 1
        else:
            console.print(f"[red]Página {idx + 1} fuera de rango (el PDF tiene {total} págs); se omite.[/red]")

    with open(salida, "wb") as f:
        escritor.write(f)

    tam_kb = salida.stat().st_size // 1024
    console.print(f"[green]Extract completado.[/green]")
    console.print(f"[cyan]  Salida  :[/cyan] {salida}")
    console.print(f"[cyan]  Páginas :[/cyan] {paginas_validas}")
    console.print(f"[cyan]  Tamaño  :[/cyan] {tam_kb} KB")


def _delete(entrada: Path, spec: str, salida: Path) -> None:
    """Copia el PDF omitiendo las páginas indicadas en spec."""
    pypdf = require("pypdf", DEPENDENCIAS["pypdf"])

    if not entrada.exists():
        console.print(f"[red]Archivo no encontrado: {entrada}[/red]")
        sys.exit(1)

    lector = pypdf.PdfReader(str(entrada))
    total = len(lector.pages)
    indices_eliminar = set(_parsear_rangos(spec))

    escritor = pypdf.PdfWriter()
    paginas_escritas = 0
    for idx in range(total):
        if idx not in indices_eliminar:
            escritor.add_page(lector.pages[idx])
            paginas_escritas += 1

    with open(salida, "wb") as f:
        escritor.write(f)

    tam_kb = salida.stat().st_size // 1024
    eliminadas = len([i for i in indices_eliminar if 0 <= i < total])
    console.print(f"[green]Delete completado.[/green]")
    console.print(f"[cyan]  Salida         :[/cyan] {salida}")
    console.print(f"[cyan]  Páginas finales:[/cyan] {paginas_escritas}")
    console.print(f"[cyan]  Páginas borradas:[/cyan] {eliminadas}")
    console.print(f"[cyan]  Tamaño         :[/cyan] {tam_kb} KB")


# ─── Punto de entrada CLI ─────────────────────────────────────────────────────

def run():
    parser = argparse.ArgumentParser(
        description="Operaciones sobre PDFs: merge (default), split, extract, delete.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Ejemplos:\n"
            "  knife merge-pdf a.pdf b.pdf -o salida.pdf\n"
            "  knife merge-pdf doc.pdf --split 1-3,4-10\n"
            "  knife merge-pdf doc.pdf --extract 1,3,5-8 -o extraido.pdf\n"
            "  knife merge-pdf doc.pdf --delete 2,5 -o limpio.pdf"
        ),
    )

    parser.add_argument(
        "files",
        nargs="+",
        help="PDF(s) de entrada. Para merge: dos o más archivos. Para el resto: uno solo.",
    )
    parser.add_argument(
        "-o", "--output",
        default="merged.pdf",
        help="Archivo de salida (default: merged.pdf). No aplica a --split.",
    )

    # Flags de acción mutuamente excluyentes (sin subparsers)
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument(
        "--split",
        metavar="RANGOS",
        help="Divide el PDF en archivos separados. Ejemplo: --split 1-3,4-10",
    )
    grupo.add_argument(
        "--extract",
        metavar="RANGOS",
        help="Extrae páginas a un único PDF. Ejemplo: --extract 1,3,5-8",
    )
    grupo.add_argument(
        "--delete",
        metavar="PAGINAS",
        help="Elimina páginas del PDF. Ejemplo: --delete 2,5",
    )

    parser.add_argument("--force", action="store_true", help=AYUDA_FORCE)

    args = parser.parse_args()

    entrada = Path(args.files[0])

    if args.split:
        if len(args.files) > 1:
            console.print("[red]--split solo acepta un archivo de entrada.[/red]")
            sys.exit(1)
        console.print(f"[yellow]Dividiendo {entrada.name} ...[/yellow]")
        _split(entrada, args.split, args.force)

    elif args.extract:
        if len(args.files) > 1:
            console.print("[red]--extract solo acepta un archivo de entrada.[/red]")
            sys.exit(1)
        salida = verificar_salida(args.output, args.force, (entrada,))
        console.print(f"[yellow]Extrayendo páginas de {entrada.name} ...[/yellow]")
        _extract(entrada, args.extract, salida)

    elif args.delete:
        if len(args.files) > 1:
            console.print("[red]--delete solo acepta un archivo de entrada.[/red]")
            sys.exit(1)
        salida = verificar_salida(args.output, args.force, (entrada,))
        console.print(f"[yellow]Eliminando páginas de {entrada.name} ...[/yellow]")
        _delete(entrada, args.delete, salida)

    else:
        # Operación por defecto: MERGE
        archivos = [Path(f) for f in args.files]
        salida = verificar_salida(args.output, args.force, tuple(archivos))
        console.print(f"[yellow]Uniendo {len(archivos)} PDF(s) ...[/yellow]")
        _merge(archivos, salida)
