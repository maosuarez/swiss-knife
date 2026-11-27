import sys
import argparse
import hashlib
import json
from pathlib import Path
from collections import defaultdict

from rich.console import Console
from rich.table import Table
from rich import box

console = Console()


# ─── Dependencias ─────────────────────────────────────────────────────────────

DEPENDENCIAS: dict[str, str] = {
    "rich": "rich",
}


def _hash_archivo(path: Path) -> str:
    """Lee el archivo en chunks y devuelve su SHA-256."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def _formatear_tamano(bytes_: int) -> str:
    """Convierte bytes a unidad legible (KB, MB, GB)."""
    for unidad in ("B", "KB", "MB", "GB"):
        if bytes_ < 1024:
            return f"{bytes_:.1f} {unidad}"
        bytes_ /= 1024
    return f"{bytes_:.1f} TB"


def encontrar_duplicados(input_path: Path) -> list[dict]:
    """
    Estrategia en dos pasos:
    1. Agrupa todos los archivos por tamaño (descarta únicos sin hashear).
    2. Hashea SHA-256 solo los grupos con mas de un archivo.
    Devuelve lista de grupos: cada grupo es un dict con 'tamano' y 'archivos'.
    """
    # Paso 1: agrupar por tamaño
    por_tamano: dict[int, list[Path]] = defaultdict(list)
    for archivo in input_path.rglob("*"):
        if archivo.is_file():
            try:
                tamano = archivo.stat().st_size
                por_tamano[tamano].append(archivo)
            except OSError:
                # Archivos inaccesibles se omiten silenciosamente
                pass

    # Paso 2: hashear solo los grupos con mas de un archivo
    por_hash: dict[str, list[Path]] = defaultdict(list)
    candidatos = {t: archivos for t, archivos in por_tamano.items() if len(archivos) > 1}

    total_candidatos = sum(len(v) for v in candidatos.values())
    if total_candidatos > 0:
        console.print(
            f"[yellow]Hasheando {total_candidatos} archivo(s) candidato(s)...[/yellow]"
        )

    for tamano, archivos in candidatos.items():
        for archivo in archivos:
            try:
                h = _hash_archivo(archivo)
                por_hash[h].append(archivo)
            except OSError:
                pass

    # Construir resultado: solo grupos con mas de un archivo (duplicados reales)
    grupos = []
    for h, archivos in por_hash.items():
        if len(archivos) > 1:
            tamano = archivos[0].stat().st_size
            grupos.append({
                "hash": h,
                "tamano_bytes": tamano,
                "archivos": [str(a) for a in archivos],
            })

    # Ordenar por tamano descendente (los grupos mas pesados primero)
    grupos.sort(key=lambda g: g["tamano_bytes"], reverse=True)
    return grupos


def _mostrar_resultado(grupos: list[dict]) -> None:
    """Muestra los grupos de duplicados en formato Rich."""
    if not grupos:
        console.print("[green]No se encontraron duplicados.[/green]")
        return

    total_recuperable = sum(
        g["tamano_bytes"] * (len(g["archivos"]) - 1) for g in grupos
    )
    console.print(
        f"[cyan]Grupos de duplicados encontrados: {len(grupos)} | "
        f"Espacio recuperable: {_formatear_tamano(total_recuperable)}[/cyan]"
    )

    for i, grupo in enumerate(grupos, start=1):
        n_copias = len(grupo["archivos"])
        recuperable = grupo["tamano_bytes"] * (n_copias - 1)

        tabla = Table(
            title=(
                f"Grupo {i} — {n_copias} copias — "
                f"{_formatear_tamano(grupo['tamano_bytes'])} c/u — "
                f"Recuperable: {_formatear_tamano(recuperable)}"
            ),
            box=box.SIMPLE,
            show_header=False,
            title_style="bold yellow",
        )
        tabla.add_column("Ruta", style="white")

        for ruta in grupo["archivos"]:
            tabla.add_row(ruta)

        console.print(tabla)


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife find_dup",
        description="Detecta archivos duplicados en una carpeta (por SHA-256).",
    )
    parser.add_argument("input", help="Carpeta raiz a escanear")
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_out",
        help="Salida en JSON (pipeable)",
    )
    args = parser.parse_args()

    carpeta = Path(args.input)
    if not carpeta.is_dir():
        console.print(f"[red]✗ No es una carpeta valida: {carpeta}[/red]")
        sys.exit(1)

    console.print(f"[yellow]Escaneando:[/yellow] {carpeta}")

    grupos = encontrar_duplicados(carpeta)

    if args.json_out:
        print(json.dumps(grupos, indent=2, ensure_ascii=False))
    else:
        _mostrar_resultado(grupos)
