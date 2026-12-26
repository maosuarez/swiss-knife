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

from swiss_knife.core.deps import require, require_binary
from swiss_knife.core.respuesta import AYUDA_JSON, respuesta_json
from swiss_knife.core.salida import AYUDA_FORCE, verificar_salida

console = Console()


# ─── Dependencias ─────────────────────────────────────────────────────────────

DEPENDENCIAS = {
    "PIL": "Pillow",
    "rich": "rich",
}

BINARIOS = {
    "ffmpeg": "conda install -c conda-forge ffmpeg",
    "oxipng": "conda install -c conda-forge oxipng",  # opcional; fallback a Pillow
}


# ─── Compresión por tipo ───────────────────────────────────────────────────────

def _comprimir_jpeg(input_path: Path, output: Path, quality: int) -> Path:
    """Comprime JPEG usando quality + optimize=True."""
    require("PIL", DEPENDENCIAS["PIL"])
    from PIL import Image, ImageOps
    img = Image.open(input_path)
    perfil_icc = img.info.get("icc_profile")
    # Aplicar la orientación EXIF: al guardar se pierde y la foto saldría girada
    img = ImageOps.exif_transpose(img)
    # Convertir a RGB si viene en modo RGBA o P (ej. PNG mal-derivado)
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    img.save(output, optimize=True, quality=quality, icc_profile=perfil_icc)
    return output


def _comprimir_png(input_path: Path, output: Path) -> Path:
    """
    Comprime PNG de forma lossless.
    Si oxipng está disponible lo usa (mejor ratio).
    Si no, fallback a Pillow optimize=True.
    """
    require("PIL", DEPENDENCIAS["PIL"])
    from PIL import Image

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


class CompresionCancelada(Exception):
    """El usuario detuvo la compresión."""


def calidad_a_crf(quality: int) -> int:
    """Mapea calidad 1-100 a CRF de x265: 85 → 28 (default de x265), 100 → 18."""
    if quality <= 85:
        return round(51 - quality * 23 / 85)
    return round(28 - (quality - 85) * 10 / 15)


def _comprimir_video(input_path: Path, output: Path, quality: int, cancelar=None) -> Path:
    """
    Comprime video usando libx265 con CRF.
    Mayor quality → menor CRF → mejor calidad (ver calidad_a_crf).
    `cancelar` es un threading.Event opcional que detiene ffmpeg.
    """
    require_binary("ffmpeg", BINARIOS["ffmpeg"])

    crf = calidad_a_crf(quality)

    comando = [
        "ffmpeg",
        "-nostdin",
        "-i", str(input_path),
        "-vcodec", "libx265",
        "-crf", str(crf),
        "-x265-params", "log-level=error",
        "-loglevel", "error",
        "-y",
        str(output),
    ]
    # stdin cerrado: en modo MCP pertenece al protocolo. Sin ventana de consola en Windows.
    proceso = subprocess.Popen(
        comando,
        stdin=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    while True:
        try:
            _, detalle = proceso.communicate(timeout=0.2)
            break
        except subprocess.TimeoutExpired:
            if cancelar is not None and cancelar.is_set():
                proceso.kill()
                proceso.communicate()
                raise CompresionCancelada from None
        except BaseException:
            proceso.kill()
            proceso.wait()
            raise
    if proceso.returncode != 0:
        lineas = detalle.decode(errors="replace").strip().splitlines()
        raise RuntimeError(lineas[-1] if lineas else f"ffmpeg terminó con código {proceso.returncode}")
    return output


# ─── Tabla de reporte ─────────────────────────────────────────────────────────

def _mostrar_tabla(input_path: Path, output_path: Path, nombre: str) -> None:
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
        nombre,
        _fmt(tam_original),
        _fmt(tam_comprimido),
        f"[green]{reduccion:.1f}%[/green]" if reduccion > 0 else f"[yellow]{reduccion:.1f}%[/yellow]",
    )

    console.print(tabla)


# ─── Dispatcher principal ─────────────────────────────────────────────────────

def _comprimir(input_path: Path, output: Path, quality: int, cancelar=None) -> Path:
    """Selecciona el método de compresión según extensión del archivo."""
    ext = input_path.suffix.lower()

    if ext in (".jpg", ".jpeg"):
        console.print(f"[yellow]Comprimiendo JPEG (quality={quality})…[/yellow]")
        return _comprimir_jpeg(input_path, output, quality)

    if ext == ".png":
        console.print("[yellow]Comprimiendo PNG (lossless)…[/yellow]")
        return _comprimir_png(input_path, output)

    if ext in (".mp4", ".mov", ".mkv"):
        crf = calidad_a_crf(quality)
        console.print(f"[yellow]Comprimiendo video (CRF={crf})…[/yellow]")
        return _comprimir_video(input_path, output, quality, cancelar)

    console.print(f"[red]✗ Formato no soportado: '{ext}'[/red]")
    console.print("[cyan]Formatos válidos: .jpg .jpeg .png .mp4 .mov .mkv[/cyan]")
    sys.exit(1)


def comprimir_archivo(input_path: Path, output: Path, quality: int, cancelar=None) -> bool:
    """Comprime a un temporal y lo publica solo si pesa menos que el original.

    Devuelve False (sin crear ni tocar la salida) cuando no se logra reducir el tamaño.
    """
    temporal = output.with_name(f".{output.stem}.parcial{input_path.suffix}")
    try:
        _comprimir(input_path, temporal, quality, cancelar)
        _mostrar_tabla(input_path, temporal, output.name)
        if temporal.stat().st_size >= input_path.stat().st_size:
            return False
        temporal.replace(output)
        return True
    finally:
        temporal.unlink(missing_ok=True)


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
        help="Calidad 1-100 (default: 85). Aplica a JPEG y video; ignorado en PNG.",
    )
    parser.add_argument(
        "-o", "--output",
        metavar="FILE",
        help="Archivo de salida (default: mismo nombre con sufijo _compressed)",
    )
    parser.add_argument("--force", action="store_true", help=AYUDA_FORCE)
    parser.add_argument("--json", action="store_true", help=AYUDA_JSON)

    args = parser.parse_args()

    with respuesta_json(args.json) as datos:
        _ejecutar(args, datos)


def _ejecutar(args: argparse.Namespace, datos: dict) -> None:
    """Ejecuta la operación y anota en `datos` el resultado para --json."""
    input_path = Path(args.input)

    if not input_path.exists():
        console.print(f"[red]✗ Archivo no encontrado: '{input_path}'[/red]")
        sys.exit(1)

    if not 1 <= args.quality <= 100:
        console.print("[red]✗ --quality debe estar entre 1 y 100.[/red]")
        sys.exit(1)

    output_path = Path(args.output) if args.output else input_path.with_name(
        f"{input_path.stem}_compressed{input_path.suffix}"
    )
    if output_path.suffix.lower() != input_path.suffix.lower():
        console.print(f"[red]✗ La salida debe conservar la extensión {input_path.suffix}[/red]")
        sys.exit(1)
    verificar_salida(output_path, args.force, (input_path,))

    try:
        guardado = comprimir_archivo(input_path, output_path, args.quality)
        datos.update(
            saved=guardado,
            original_bytes=input_path.stat().st_size,
            final_bytes=output_path.stat().st_size if guardado else None,
            output=str(output_path.resolve()) if guardado else None,
        )
        if guardado:
            console.print(f"[green]✓ Archivo comprimido: {output_path}[/green]")
        else:
            console.print(
                "[yellow]⚠ No se redujo el tamaño: el original ya está bien comprimido. "
                "No se guardó ningún archivo.[/yellow]"
            )
            if input_path.suffix.lower() != ".png":
                console.print("  Prueba con una calidad menor, por ejemplo: --quality 60")
    except Exception as e:
        console.print(f"[red]✗ Error inesperado: {e}[/red]")
        sys.exit(1)
