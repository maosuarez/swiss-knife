"""
compress — Comprimir imágenes y video
═══════════════════════════════════════════════════════════════
Reduce el tamaño de imágenes (JPEG, PNG) y videos (MP4, MOV, MKV)
con control de calidad y reporte antes/después.

Formatos soportados:  JPEG · JPG · PNG · MP4 · MOV · MKV
Salida:               mismo directorio del input, sufijo _compressed

Ejemplos:
    knife compress foto.jpg
    knife compress foto.jpg --quality 70
    knife compress video.mp4 --quality 60
    knife compress imagen.png
═══════════════════════════════════════════════════════════════
"""

import sys
import argparse
import shutil
import subprocess
from pathlib import Path

from rich.console import Console
from rich.table import Table

console = Console()


# ─── Helpers de dependencias ──────────────────────────────────────────────────

def _require_binary(name: str, conda_pkg: str | None = None) -> None:
    """Verifica que un binario del sistema esté disponible o termina con hint accionable."""
    if not shutil.which(name):
        pkg = conda_pkg or name
        console.print(
            f"[red]✗ Binario requerido no encontrado: '{name}'[/red]\n"
            f"  Instálalo con: [cyan]conda install -c conda-forge {pkg}[/cyan]"
        )
        sys.exit(1)


# ─── Compresión por tipo ───────────────────────────────────────────────────────

def _comprimir_jpeg(input_path: Path, quality: int) -> Path:
    """Comprime JPEG usando quality + optimize=True."""
    from PIL import Image
    output = input_path.with_name(f"{input_path.stem}_compressed{input_path.suffix}")
    img = Image.open(input_path)
    # Convertir a RGB si viene en modo RGBA o P (ej. PNG mal-derivado)
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    img.save(output, optimize=True, quality=quality)
    return output


def _comprimir_png(input_path: Path) -> Path:
    """
    Comprime PNG de forma lossless.
    Si oxipng está disponible lo usa (mejor ratio).
    Si no, fallback a Pillow optimize=True.
    """
    from PIL import Image
    output = input_path.with_name(f"{input_path.stem}_compressed{input_path.suffix}")

    if shutil.which("oxipng"):
        # oxipng comprime in-place; primero copiamos el archivo de destino
        shutil.copy2(input_path, output)
        result = subprocess.run(
            ["oxipng", "--opt", "4", "--quiet", str(output)],
            capture_output=True
        )
        if result.returncode != 0:
            # Fallback silencioso si oxipng falla por algún motivo
            console.print("[yellow]⚠ oxipng falló, usando Pillow como fallback[/yellow]")
            img = Image.open(input_path)
            img.save(output, optimize=True)
    else:
        # quality no aplica a PNG — solo optimize
        img = Image.open(input_path)
        img.save(output, optimize=True)

    return output


def _comprimir_video(input_path: Path, quality: int) -> Path:
    """
    Comprime video usando libx265 con CRF.
    Mapea quality (0-100) a CRF (51-0): mayor quality → menor CRF → mejor calidad.
    Default quality=85 → CRF≈28 (buena calidad, buen ratio).
    """
    _require_binary("ffmpeg")
    output = input_path.with_name(f"{input_path.stem}_compressed{input_path.suffix}")

    # Mapear quality (0-100) a CRF (51-0)
    # quality=85 → crf=28; quality=100 → crf=0; quality=0 → crf=51
    crf = int(51 - (quality / 100) * 51)

    subprocess.run(
        [
            "ffmpeg",
            "-i", str(input_path),
            "-vcodec", "libx265",
            "-crf", str(crf),
            "-loglevel", "error",
            "-y",
            str(output),
        ],
        check=True,
    )
    return output


# ─── Tabla de reporte ─────────────────────────────────────────────────────────

def _mostrar_tabla(input_path: Path, output_path: Path) -> None:
    """Muestra tabla Rich con tamaño original, comprimido y % de reducción."""
    tam_original = input_path.stat().st_size
    tam_comprimido = output_path.stat().st_size
    reduccion = (1 - tam_comprimido / tam_original) * 100 if tam_original > 0 else 0

    def _fmt(n: int) -> str:
        if n >= 1_048_576:
            return f"{n / 1_048_576:.2f} MB"
        return f"{n / 1024:.1f} KB"

    tabla = Table(title="Resultado de compresión", show_header=True, header_style="bold cyan")
    tabla.add_column("Archivo", style="white")
    tabla.add_column("Original", justify="right")
    tabla.add_column("Comprimido", justify="right")
    tabla.add_column("Reducción", justify="right")

    tabla.add_row(
        output_path.name,
        _fmt(tam_original),
        _fmt(tam_comprimido),
        f"[green]{reduccion:.1f}%[/green]" if reduccion > 0 else f"[yellow]{reduccion:.1f}%[/yellow]",
    )

    console.print(tabla)


# ─── Dispatcher principal ─────────────────────────────────────────────────────

def _comprimir(input_path: Path, quality: int) -> Path:
    """Selecciona el método de compresión según extensión del archivo."""
    ext = input_path.suffix.lower()

    if ext in (".jpg", ".jpeg"):
        console.print(f"[yellow]Comprimiendo JPEG (quality={quality})…[/yellow]")
        return _comprimir_jpeg(input_path, quality)

    if ext == ".png":
        console.print("[yellow]Comprimiendo PNG (lossless)…[/yellow]")
        return _comprimir_png(input_path)

    if ext in (".mp4", ".mov", ".mkv"):
        crf = int(51 - (quality / 100) * 51)
        console.print(f"[yellow]Comprimiendo video (CRF={crf})…[/yellow]")
        return _comprimir_video(input_path, quality)

    console.print(f"[red]✗ Formato no soportado: '{ext}'[/red]")
    console.print("[cyan]Formatos válidos: .jpg .jpeg .png .mp4 .mov .mkv[/cyan]")
    sys.exit(1)


# ─── Entrypoint CLI ───────────────────────────────────────────────────────────

def run():
    parser = argparse.ArgumentParser(
        description="Comprimir imágenes (JPEG, PNG) y video (MP4, MOV, MKV)"
    )
    parser.add_argument("input", help="Archivo a comprimir")
    parser.add_argument(
        "--quality",
        type=int,
        default=85,
        help="Calidad 0-100 (default: 85). Aplica a JPEG y video; ignorado en PNG.",
    )
    args = parser.parse_args()

    input_path = Path(args.input)

    if not input_path.exists():
        console.print(f"[red]✗ Archivo no encontrado: '{input_path}'[/red]")
        sys.exit(1)

    try:
        output_path = _comprimir(input_path, args.quality)
        _mostrar_tabla(input_path, output_path)
        console.print(f"[green]✓ Archivo comprimido: {output_path}[/green]")
    except subprocess.CalledProcessError as e:
        console.print(f"[red]✗ Error al ejecutar proceso externo (código {e.returncode})[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]✗ Error inesperado: {e}[/red]")
        sys.exit(1)
