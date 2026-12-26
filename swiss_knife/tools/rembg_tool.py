"""
🖼️ rembg — Eliminación de fondo de imágenes
═══════════════════════════════════════════════════════════════
Elimina el fondo de imágenes usando el modelo U2Net (local, sin API).

Formatos entrada:   JPG · PNG · WEBP · BMP
Formato salida:     PNG (preserva transparencia)
Modelos:            u2net (default), u2net_human_seg, isnet-general-use

Ejemplos:
    knife rembg foto.jpg
    knife rembg foto.jpg --output sin_fondo.png
    knife rembg foto.jpg foto2.jpg foto3.jpg
    knife rembg foto.jpg --model u2net_human_seg
    knife rembg carpeta/ --batch
    knife rembg --list-models
═══════════════════════════════════════════════════════════════
"""

import sys
import argparse
from pathlib import Path

from swiss_knife.core.deps import require
from swiss_knife.core.salida import AYUDA_FORCE, verificar_salida


# ─── Dependencias ─────────────────────────────────────────────────────────────

DEPENDENCIAS = {
    "rembg": "rembg[cpu]",
    "PIL": "Pillow",
}


SUPPORTED_INPUT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

MODELS = {
    "u2net": "Modelo general (recomendado)",
    "u2net_human_seg": "Optimizado para personas",
    "isnet-general-use": "Alta precisión, más lento",
}


def remove_background(input_path: Path, output_path: Path, model_name: str) -> None:
    rembg = require("rembg", DEPENDENCIAS["rembg"])
    PIL = require("PIL", DEPENDENCIAS["PIL"])
    Image = PIL.Image

    session = rembg.new_session(model_name)
    img = Image.open(input_path)
    result = rembg.remove(img, session=session)
    result.save(output_path, format="PNG")


def process_file(input_path: Path, output_path: Path | None, model: str, forzar: bool = False) -> Path:
    if input_path.suffix.lower() not in SUPPORTED_INPUT:
        print(f"\033[31m✗ Formato no soportado: {input_path.suffix}\033[0m")
        print(f"  Formatos válidos: {', '.join(SUPPORTED_INPUT)}")
        sys.exit(1)

    if output_path is None:
        output_path = input_path.with_stem(input_path.stem + "_nobg").with_suffix(".png")
    verificar_salida(output_path, forzar, (input_path,))

    print(f"\033[33m⏳ Procesando:\033[0m {input_path.name}  [modelo: {model}]")
    remove_background(input_path, output_path, model)
    print(f"\033[32m✓ Guardado:\033[0m {output_path.resolve()}\n")
    return output_path


def collect_images_from_dir(directory: Path) -> list[Path]:
    """Devuelve todas las imágenes con extensión soportada dentro de un directorio."""
    found = []
    for ext in SUPPORTED_INPUT:
        found.extend(directory.glob(f"*{ext}"))
        found.extend(directory.glob(f"*{ext.upper()}"))
    # Eliminar duplicados manteniendo orden
    seen = set()
    result = []
    for p in sorted(found):
        if p not in seen:
            seen.add(p)
            result.append(p)
    return result


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife rembg",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "images",
        nargs="*",
        help="Imagen(es) de entrada o carpeta (con --batch)",
    )
    parser.add_argument(
        "--output", "-o",
        metavar="FILE",
        help="Archivo de salida (solo válido con una imagen)",
    )
    parser.add_argument(
        "--model", "-m",
        default="u2net",
        choices=list(MODELS.keys()),
        help="Modelo a usar (default: u2net)",
    )
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="Muestra los modelos disponibles",
    )
    parser.add_argument(
        "--batch",
        action="store_true",
        help=(
            "Modo batch: procesa todas las imágenes soportadas dentro de una carpeta. "
            "Útil en Windows donde PowerShell no expande globs (*.jpg)."
        ),
    )

    parser.add_argument("--force", action="store_true", help=AYUDA_FORCE)

    args = parser.parse_args()

    if args.list_models:
        print("\n\033[1mModelos disponibles:\033[0m\n")
        for m, desc in MODELS.items():
            mark = " \033[32m← default\033[0m" if m == "u2net" else ""
            print(f"  \033[36m{m:<28}\033[0m {desc}{mark}")
        print()
        return

    if not args.images:
        parser.error("Se requiere al menos una imagen o carpeta.")

    # Recopilar imágenes según el modo
    if args.batch:
        # Con --batch el argumento puede ser una o más carpetas (o la carpeta actual)
        all_images: list[Path] = []
        for entry in args.images:
            p = Path(entry)
            if p.is_dir():
                found = collect_images_from_dir(p)
                if not found:
                    print(f"\033[33m⚠ Sin imágenes soportadas en: {p}\033[0m")
                all_images.extend(found)
            elif p.is_file():
                # Archivo individual pasado junto con --batch: procesarlo igual
                all_images.append(p)
            else:
                print(f"\033[33m⚠ No encontrado, saltando: {p}\033[0m")

        if not all_images:
            print("\033[31m✗ No se encontraron imágenes para procesar.\033[0m")
            sys.exit(1)

        if args.output:
            print("\033[31m✗ --output no puede usarse en modo --batch.\033[0m")
            sys.exit(1)

        print(f"\033[36mℹ Modo batch: {len(all_images)} imagen(es) encontradas.\033[0m\n")
        for img_path in all_images:
            process_file(img_path, None, args.model, args.force)

    else:
        # Modo normal: lista de archivos individuales
        images = [Path(p) for p in args.images]

        # Si el único argumento es un directorio sin --batch, sugerir --batch
        if len(images) == 1 and images[0].is_dir():
            print(f"\033[31m✗ '{images[0]}' es un directorio. Usa --batch para procesar carpetas.\033[0m")
            sys.exit(1)

        if args.output and len(images) > 1:
            print("\033[31m✗ --output solo puede usarse con una imagen a la vez.\033[0m")
            sys.exit(1)

        for img_path in images:
            if not img_path.exists():
                print(f"\033[33m⚠ No encontrado, saltando: {img_path}\033[0m")
                continue
            out = Path(args.output) if args.output else None
            process_file(img_path, out, args.model, args.force)
