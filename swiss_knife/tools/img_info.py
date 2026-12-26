"""
img-info — Metadata EXIF de imágenes
═══════════════════════════════════════════════════════════════
Lee y muestra metadata legible de imágenes (JPG, PNG, WEBP, TIFF).
Puede decodificar coordenadas GPS a lat/long decimal y generar
un enlace a Google Maps. También permite eliminar toda la metadata
de privacidad guardando una copia limpia con sufijo _clean.

Formatos entrada:   JPG · JPEG · PNG · WEBP · TIFF · BMP

Modos de uso:
    knife img-info foto.jpg            # Muestra metadata en tabla Rich
    knife img-info foto.jpg --strip    # Guarda copia sin metadata (foto_clean.jpg)

Ejemplos:
    knife img-info vacaciones.jpg
    knife img-info foto_privada.jpg --strip
═══════════════════════════════════════════════════════════════
"""

import sys
import argparse
from pathlib import Path

from swiss_knife.core.deps import require
from swiss_knife.core.salida import AYUDA_FORCE, verificar_salida


# ─── Dependencias ─────────────────────────────────────────────────────────────
DEPENDENCIAS = {
    "PIL": "Pillow",
    "rich": "rich",
}


FORMATOS_SOPORTADOS = {".jpg", ".jpeg", ".png", ".webp", ".tiff", ".tif", ".bmp"}


def _convertir_gps_a_decimal(coordenada, ref: str) -> float:
    """Convierte una coordenada GPS en formato IFD a grados decimales."""
    grados = float(coordenada[0])
    minutos = float(coordenada[1])
    segundos = float(coordenada[2])
    decimal = grados + (minutos / 60.0) + (segundos / 3600.0)
    if ref in ("S", "W"):
        decimal = -decimal
    return decimal


def _extraer_gps(exif_data: dict) -> tuple[float, float] | None:
    """Extrae lat/long decimales del bloque GPS del EXIF. Retorna None si no hay GPS."""
    from PIL.ExifTags import TAGS, GPSTAGS

    # Buscar el tag GPSInfo (tag_id = 34853)
    gps_tag_id = next((tid for tid, name in TAGS.items() if name == "GPSInfo"), None)
    if gps_tag_id is None or gps_tag_id not in exif_data:
        return None

    gps_raw = exif_data[gps_tag_id]
    if not isinstance(gps_raw, dict):
        return None

    # Traducir sub-tags GPS a nombres legibles
    gps_info = {GPSTAGS.get(k, k): v for k, v in gps_raw.items()}

    lat_vals = gps_info.get("GPSLatitude")
    lat_ref  = gps_info.get("GPSLatitudeRef", "N")
    lon_vals = gps_info.get("GPSLongitude")
    lon_ref  = gps_info.get("GPSLongitudeRef", "E")

    if not (lat_vals and lon_vals):
        return None

    lat = _convertir_gps_a_decimal(lat_vals, lat_ref)
    lon = _convertir_gps_a_decimal(lon_vals, lon_ref)
    return lat, lon


def _formatear_valor(value) -> str | None:
    """Formatea un valor EXIF para presentación. Retorna None si debe omitirse."""
    if isinstance(value, bytes):
        return None  # Omitir binarios largos
    if isinstance(value, tuple) and len(value) == 2:
        # Fracción IFD (numerador, denominador)
        return f"{value[0]}/{value[1]}"
    texto = str(value)
    if len(texto) > 120:
        return texto[:117] + "..."
    return texto


def mostrar_metadata(ruta: Path) -> None:
    """Lee y muestra en tabla Rich la metadata de una imagen."""
    require("PIL", DEPENDENCIAS["PIL"])
    from PIL import Image
    from PIL.ExifTags import TAGS
    from rich.console import Console
    from rich.table import Table

    console = Console()

    if not ruta.exists():
        console.print(f"[red]✗ Archivo no encontrado: {ruta}[/red]")
        sys.exit(1)

    if ruta.suffix.lower() not in FORMATOS_SOPORTADOS:
        console.print(f"[red]✗ Formato no soportado: {ruta.suffix}[/red]")
        console.print(f"  Formatos válidos: {', '.join(sorted(FORMATOS_SOPORTADOS))}")
        sys.exit(1)

    img = Image.open(ruta)

    # --- Tabla de información básica ---
    tabla_base = Table(title=f"[cyan]{ruta.name}[/cyan]", show_header=True, header_style="bold cyan")
    tabla_base.add_column("Campo",  style="bold", min_width=20)
    tabla_base.add_column("Valor",  min_width=30)

    tabla_base.add_row("Formato",     str(img.format or "Desconocido"))
    tabla_base.add_row("Modo",        str(img.mode))
    tabla_base.add_row("Dimensiones", f"{img.width} × {img.height} px")
    tabla_base.add_row("Tamaño",      f"{ruta.stat().st_size / 1024:.1f} KB")

    console.print()
    console.print(tabla_base)

    # --- Tabla EXIF ---
    # Intentar getexif() primero (API pública en Pillow >= 6.0), fallback a _getexif()
    exif_data: dict | None = None
    try:
        exif_obj = img.getexif()
        if exif_obj:
            exif_data = dict(exif_obj)
    except AttributeError:
        pass

    if not exif_data:
        try:
            exif_data = img._getexif()  # type: ignore[attr-defined]
        except AttributeError:
            pass

    if not exif_data:
        console.print("[yellow]  No se encontraron datos EXIF en esta imagen.[/yellow]\n")
        return

    tabla_exif = Table(title="[cyan]Tags EXIF[/cyan]", show_header=True, header_style="bold cyan")
    tabla_exif.add_column("Tag",   style="bold", min_width=20)
    tabla_exif.add_column("Valor", min_width=30)

    for tag_id, valor in exif_data.items():
        nombre_tag = TAGS.get(tag_id, str(tag_id))

        # Saltar el bloque GPSInfo completo (se procesa aparte más abajo)
        if nombre_tag == "GPSInfo":
            continue

        valor_fmt = _formatear_valor(valor)
        if valor_fmt is None:
            continue

        tabla_exif.add_row(nombre_tag, valor_fmt)

    console.print()
    console.print(tabla_exif)

    # --- Bloque GPS ---
    coords = _extraer_gps(exif_data)
    if coords:
        lat, lon = coords
        url_maps = f"https://www.google.com/maps?q={lat:.6f},{lon:.6f}"
        console.print()
        console.print(f"[cyan]Coordenadas GPS:[/cyan] {lat:.6f}, {lon:.6f}")
        console.print(f"[cyan]Google Maps:[/cyan]     [link={url_maps}]{url_maps}[/link]")

    console.print()


def strip_metadata(ruta: Path, forzar: bool = False) -> None:
    """Guarda una copia de la imagen SIN metadata EXIF con sufijo _clean."""
    require("PIL", DEPENDENCIAS["PIL"])
    from PIL import Image
    from rich.console import Console

    console = Console()

    if not ruta.exists():
        console.print(f"[red]✗ Archivo no encontrado: {ruta}[/red]")
        sys.exit(1)

    if ruta.suffix.lower() not in FORMATOS_SOPORTADOS:
        console.print(f"[red]✗ Formato no soportado: {ruta.suffix}[/red]")
        sys.exit(1)

    # Determinar ruta de salida: mismo directorio, sufijo _clean, misma extensión
    ruta_salida = verificar_salida(ruta.with_stem(ruta.stem + "_clean"), forzar, (ruta,))

    console.print(f"[yellow]Eliminando metadata de:[/yellow] {ruta.name}")

    img = Image.open(ruta)

    # Re-encodear sin metadata: abrir como datos puros y guardar nuevo
    # Crear imagen nueva con los mismos pixels pero sin ningún info adicional
    datos = list(img.getdata())
    img_limpia = Image.new(img.mode, img.size)
    img_limpia.putdata(datos)

    # Determinar formato de guardado
    fmt = img.format or ruta.suffix.lstrip(".").upper()
    if fmt.upper() in ("JPG",):
        fmt = "JPEG"

    img_limpia.save(ruta_salida, format=fmt)

    console.print(f"[green]✓ Copia limpia guardada:[/green] {ruta_salida.resolve()}")
    console.print(f"  Original:    {ruta.stat().st_size / 1024:.1f} KB")
    console.print(f"  Sin metadata: {ruta_salida.stat().st_size / 1024:.1f} KB\n")


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife img-info",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "input",
        help="Ruta a la imagen (JPG, PNG, WEBP, TIFF, BMP)",
    )
    parser.add_argument(
        "--strip",
        action="store_true",
        help="Guardar copia sin metadata EXIF con sufijo _clean",
    )

    parser.add_argument("--force", action="store_true", help=AYUDA_FORCE)

    args = parser.parse_args()
    ruta = Path(args.input)

    if args.strip:
        strip_metadata(ruta, args.force)
    else:
        mostrar_metadata(ruta)
