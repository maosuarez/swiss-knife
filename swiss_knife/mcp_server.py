#!/usr/bin/env python3
"""Swiss Knife MCP Server — exposes knife tools to AI agents via Model Context Protocol."""

import base64
import contextlib
import io
import os
import subprocess
import tempfile
from pathlib import Path

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[no-redef]
from mcp.types import ImageContent, TextContent

from swiss_knife.core.respuesta import errores_como_excepcion
from swiss_knife.core.salida import salida_protegida

try:  # SDK 2.x oculta el detalle de cualquier excepción que no sea ToolError
    from mcp.server.mcpserver.exceptions import ToolError
except ImportError:
    from mcp.server.fastmcp.exceptions import ToolError  # type: ignore[no-redef]

mcp = MCPServer("swiss-knife")


# ─── Límites de acceso ────────────────────────────────────────────────────────

VARIABLE_CARPETAS = "KNIFE_ALLOWED_DIRS"


def _carpetas_permitidas() -> list[Path]:
    """Carpetas configuradas por el usuario, separadas como PATH (';' en Windows)."""
    crudas = os.environ.get(VARIABLE_CARPETAS, "").split(os.pathsep)
    return [Path(c.strip()).expanduser().resolve() for c in crudas if c.strip()]


def _ruta_permitida(ruta: str | Path) -> Path:
    """Resuelve '..' y enlaces simbólicos, y exige que la ruta quede en una carpeta permitida."""
    carpetas = _carpetas_permitidas()
    if not carpetas:
        raise ToolError(
            f"File access is disabled: set {VARIABLE_CARPETAS} in the MCP client configuration "
            "to the folders this server may use, then restart the client."
        )
    if not Path(ruta).expanduser().is_absolute():
        raise ToolError(f"Use an absolute path: {ruta}")
    real = Path(ruta).expanduser().resolve()
    if not any(real.is_relative_to(c) for c in carpetas):
        raise ToolError(f"Path outside the allowed folders ({', '.join(map(str, carpetas))}): {ruta}")
    return real


def _entrada(ruta: str) -> Path:
    real = _ruta_permitida(ruta)
    if not real.is_file():
        raise ToolError(f"File not found: {ruta}")
    return real


def _salida(ruta: str | Path, overwrite: bool, *entradas: Path) -> Path:
    real = _ruta_permitida(ruta)
    if real in entradas:
        raise ToolError(f"Output is the same file as the input: {real}")
    if real.exists() and not overwrite:
        raise ToolError(
            f"Output already exists: {real}. Ask the user before retrying with overwrite=true, "
            "or choose another output path."
        )
    if not real.parent.is_dir():
        raise ToolError(f"Output folder does not exist: {real.parent}")
    return real


def _texto_o_archivo(valor: str) -> Path | None:
    """Devuelve la ruta validada si `valor` es un archivo existente; None si es texto."""
    try:
        existe = Path(valor).is_file()
    except (OSError, ValueError):
        return None
    return _entrada(valor) if existe else None


@contextlib.contextmanager
def _aislado():
    """Evita que una herramienta escriba en stdout (es el canal MCP) y traduce sus errores."""
    try:
        with errores_como_excepcion():
            yield
    except ToolError:
        raise
    except Exception as e:
        raise ToolError(str(e) or type(e).__name__) from e


def _paginas(ranges: str, total: int) -> list[int]:
    """Convierte '1,3,5-8' en índices y rechaza páginas inexistentes."""
    from swiss_knife.tools.merge_pdf import _parsear_rangos

    try:
        indices = _parsear_rangos(ranges)
    except ValueError as e:
        raise ToolError(f"Invalid page ranges '{ranges}'. Example: 1,3,5-8") from e
    if not indices or any(not 0 <= i < total for i in indices):
        raise ToolError(f"Pages out of range in '{ranges}': the PDF has {total} pages")
    return indices


def _ffmpeg(*argumentos: str) -> None:
    """Ejecuta ffmpeg sin tocar stdin, que pertenece al protocolo MCP."""
    try:
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *argumentos],
                       check=True, capture_output=True, stdin=subprocess.DEVNULL)
    except FileNotFoundError as e:
        raise ToolError("ffmpeg not found. Install with: conda install -c conda-forge ffmpeg") from e
    except subprocess.CalledProcessError as e:
        raise ToolError(f"ffmpeg failed: {e.stderr.decode(errors='replace').strip()}") from e


# ─── QR ───────────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_qr(
    content: str,
    fg_color: str = "black",
    bg_color: str = "white",
    ecc: str = "M",
) -> list:
    """Generate a QR code and return it as an inline image in the chat.

    Args:
        content: Text, URL, or data to encode in the QR code.
        fg_color: Foreground color name or hex (default: black).
        bg_color: Background color name or hex (default: white).
        ecc: Error correction level — L, M, Q, or H (default: M).
    """
    import qrcode  # type: ignore

    ecc_map = {"L": qrcode.constants.ERROR_CORRECT_L,
               "M": qrcode.constants.ERROR_CORRECT_M,
               "Q": qrcode.constants.ERROR_CORRECT_Q,
               "H": qrcode.constants.ERROR_CORRECT_H}
    error_correct = ecc_map.get(ecc.upper(), qrcode.constants.ERROR_CORRECT_M)

    qr = qrcode.QRCode(error_correction=error_correct, box_size=10, border=4)
    qr.add_data(content)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fg_color, back_color=bg_color)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()

    return [
        TextContent(type="text", text=f"QR code generated for: `{content}`\nECC: {ecc.upper()} | Colors: {fg_color}/{bg_color}"),
        ImageContent(type="image", data=b64, mimeType="image/png"),
    ]


# ─── IMG-INFO ─────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_img_info(file_path: str) -> str:
    """Read EXIF and image metadata from an image file. Returns a markdown table.

    Args:
        file_path: Absolute path to the image file (JPG, PNG, WEBP, TIFF).
    """
    path = _entrada(file_path)

    from PIL import Image
    from PIL.ExifTags import TAGS

    img = Image.open(path)
    lines = [
        f"| Field | Value |",
        f"|---|---|",
        f"| **Format** | {img.format} |",
        f"| **Mode** | {img.mode} |",
        f"| **Size** | {img.width} × {img.height} px |",
        f"| **File size** | {path.stat().st_size // 1024} KB |",
    ]

    exif_raw = dict(img.getexif())
    if exif_raw:
        for tag_id, value in exif_raw.items():
            tag = TAGS.get(tag_id, str(tag_id))
            if isinstance(value, bytes) or tag == "GPSInfo":
                continue
            if isinstance(value, tuple) and len(value) == 2:
                value = f"{value[0]}/{value[1]}"
            lines.append(f"| **{tag}** | {str(value)[:120]} |")
    else:
        lines.append("| **EXIF** | No EXIF data found |")

    return "\n".join(lines)


# ─── CRYPTO ───────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_crypto(text: str, option: str) -> str:
    """Encrypt, decrypt, encode, or decode text using classical ciphers and encodings.

    Args:
        text: The input text to process.
        option: Operation in format algorithm:mode[:params].
                Ciphers: caesar:enc:3 | caesar:dec:3 | caesar:brute
                         vigenere:enc:key | vigenere:dec:key
                         affine:enc:a:b | rail:enc:3 | columnar:enc:key
                Encoding: base64:enc | base64:dec
                          url:enc | url:dec
                          html:enc | html:dec
                          jwt:dec
    """
    from swiss_knife.tools.encryption import do_something

    if option.startswith("vigenere:dict:"):
        # El diccionario es un archivo: se somete al mismo límite de carpetas
        option = f"vigenere:dict:{_entrada(option.removeprefix('vigenere:dict:'))}"
    with _aislado():
        result = do_something(text, option)
    return f"```\n{result}\n```"


# ─── PDF MERGE ────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_pdf_merge(files: list[str], output_path: str, overwrite: bool = False) -> str:
    """Merge multiple PDF files into one.

    Args:
        files: List of absolute paths to PDF files, in merge order.
        output_path: Absolute path for the output merged PDF.
        overwrite: Replace an existing output. Ask the user first (default: False).
    """
    entradas = [_entrada(f) for f in files]
    if not entradas:
        raise ToolError("Provide at least one PDF")
    out = _salida(output_path, overwrite, *entradas)

    from pypdf import PdfReader, PdfWriter  # type: ignore

    with _aislado():
        writer = PdfWriter()
        for f in entradas:
            writer.append(f)
        writer.write(out)
        writer.close()
        reader = PdfReader(out)
    page_count = len(reader.pages)
    size_kb = out.stat().st_size // 1024

    return (
        f"**PDF merged successfully**\n\n"
        f"| | |\n|---|---|\n"
        f"| Output | `{out}` |\n"
        f"| Pages | {page_count} |\n"
        f"| Size | {size_kb} KB |\n"
        f"| Sources | {len(files)} files |"
    )


# ─── PDF SPLIT ────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_pdf_split(input_path: str, ranges: str, output_dir: str = "", overwrite: bool = False) -> str:
    """Split a PDF into separate files by page ranges.

    Args:
        input_path: Absolute path to the source PDF.
        ranges: Page ranges to extract, comma-separated (e.g. '1-3,5,7-10').
                Pages are 1-indexed.
        output_dir: Directory for output files. Defaults to same dir as input.
        overwrite: Replace an existing output. Ask the user first (default: False).
    """
    src = _entrada(input_path)
    out_dir = _ruta_permitida(output_dir) if output_dir else src.parent

    from pypdf import PdfReader, PdfWriter  # type: ignore

    with _aislado():
        reader = PdfReader(src)
        total = len(reader.pages)

    # Validar todos los tramos antes de escribir el primero
    tramos = []
    for chunk in (c.strip() for c in ranges.split(",")):
        pages = _paginas(chunk, total)
        tramos.append((pages, _salida(out_dir / f"{src.stem}_p{chunk.replace('-', '_')}.pdf", overwrite, src)))

    outputs = []
    for pages, out_path in tramos:
        with _aislado():
            writer = PdfWriter()
            for p in pages:
                writer.add_page(reader.pages[p])
            writer.write(out_path)
        outputs.append(f"`{out_path}` ({len(pages)} pages)")

    return f"**Split complete**\n\n" + "\n".join(f"- {o}" for o in outputs)


# ─── VIDEO FRAME ──────────────────────────────────────────────────────────────

@mcp.tool()
def knife_clip_frame(file_path: str, timestamp: str) -> list:
    """Extract a single frame from a video at a given timestamp.

    Use this when you need to visually analyze a specific moment in a video.
    Returns the frame as an inline image — the video is never sent to the model.

    Args:
        file_path: Absolute path to the video file.
        timestamp: Time position as HH:MM:SS, MM:SS, or seconds (e.g. '01:23', '83').
    """
    src = _entrada(file_path)

    with tempfile.TemporaryDirectory() as carpeta:
        cuadro = Path(carpeta) / "cuadro.jpg"
        _ffmpeg("-ss", timestamp, "-i", str(src), "-frames:v", "1", "-q:v", "3", str(cuadro))
        if not cuadro.exists():
            raise ToolError(f"No frame at {timestamp}: it may be past the end of the video")
        img_bytes = cuadro.read_bytes()

    b64 = base64.b64encode(img_bytes).decode()
    name = src.name

    return [
        TextContent(type="text", text=f"Frame from **{name}** at `{timestamp}`"),
        ImageContent(type="image", data=b64, mimeType="image/jpeg"),
    ]


# ─── CLIP TRIM ────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_clip_trim(
    file_path: str, start: str, end: str, output_path: str = "", overwrite: bool = False,
) -> str:
    """Trim a video or audio file by time range without re-encoding.

    Args:
        file_path: Absolute path to the video or audio file.
        start: Start time as HH:MM:SS, MM:SS, or seconds.
        end: End time as HH:MM:SS, MM:SS, or seconds.
        output_path: Output file path. Defaults to input_clip.ext in same directory.
        overwrite: Replace an existing output. Ask the user first (default: False).
    """
    src = _entrada(file_path)
    out = _salida(output_path or src.with_stem(src.stem + "_clip"), overwrite, src)
    with salida_protegida(out, overwrite):  # borra el resto si ffmpeg falla
        _ffmpeg("-i", str(src), "-ss", start, "-to", end, "-c", "copy", str(out))

    size_kb = out.stat().st_size // 1024
    return (
        f"**Clip saved**\n\n"
        f"| | |\n|---|---|\n"
        f"| Output | `{out}` |\n"
        f"| Range | `{start}` → `{end}` |\n"
        f"| Size | {size_kb} KB |"
    )


# ─── TRANSCRIBE ───────────────────────────────────────────────────────────────

@mcp.tool()
def knife_transcribe(file_path: str, language: str = "", model: str = "base") -> str:
    """Transcribe audio or video to timestamped text with Whisper, locally.

    Long files can take several minutes. The first use downloads the Whisper model.

    Args:
        file_path: Absolute path to audio/video file (MP3, WAV, MP4, M4A, etc.).
        language: Language code such as es or en. Empty detects it automatically.
        model: Whisper model — tiny, base (default), small, medium, or large.
    """
    from swiss_knife.tools.transcribe import (
        bcp47_to_iso639, format_segments_console, transcribe_whisper,
    )

    src = _entrada(file_path)
    if model not in {"tiny", "base", "small", "medium", "large"}:
        raise ToolError(f"Unknown Whisper model: {model}")
    with _aislado():
        segmentos = transcribe_whisper(src, bcp47_to_iso639(language or None), model, verbose=False)
    return f"**Transcript of `{src.name}`**\n\n{format_segments_console(segmentos, False)}"


# ─── REMBG ────────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_rembg(
    file_path: str,
    output_path: str = "",
    model: str = "u2net",
    overwrite: bool = False,
) -> list:
    """Remove the background from an image using local AI (U2Net).

    Args:
        file_path: Absolute path to the input image (JPG, PNG, WEBP, BMP).
        output_path: Optional output PNG path. Defaults to <name>_nobg.png.
        model: Model name — u2net (default), u2net_human_seg, or isnet-general-use.
        overwrite: Replace an existing output. Ask the user first (default: False).
    """
    src = _entrada(file_path)
    out = _salida(output_path or src.with_stem(src.stem + "_nobg").with_suffix(".png"), overwrite, src)

    from PIL import Image
    from swiss_knife.tools.rembg_tool import MODELS, remove_background

    if model not in MODELS:
        raise ToolError(f"Unknown model '{model}'. Choose from: {', '.join(MODELS)}")
    with _aislado():
        remove_background(src, out, model)
    with Image.open(out) as result:
        ancho, alto = result.size

    blocks: list = [
        TextContent(type="text", text=f"**Background removed** (`{model}`)\n\n- Output: `{out}`\n- Size: {ancho} × {alto} px"),
    ]
    raw = out.read_bytes()
    if len(raw) <= 3_500_000:
        blocks.append(ImageContent(type="image", data=base64.b64encode(raw).decode(), mimeType="image/png"))
    return blocks


# ─── TRANSFORM ────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_transform(
    input_path: str,
    to: str,
    quality: str = "medium",
    bitrate: str = "192k",
    overwrite: bool = False,
) -> str:
    """Convert a file between audio, video, document, or structured data formats.

    Supports: csv/json/yaml/toml, pdf->docx/txt, docx/pptx/xlsx->pdf/odt/txt,
    md<->html, and audio/video conversions.

    Args:
        input_path: Absolute path to the source file.
        to: Target format extension (e.g. mp3, mp4, docx, pdf, json, yaml, toml, csv).
        quality: Video conversion quality — high, medium (default), or low.
        bitrate: Audio bitrate (default: 192k).
        overwrite: Replace an existing output. Ask the user first (default: False).
    """
    src = _entrada(input_path)
    destino = "mp3" if to == "audio" else to.lower().lstrip(".")
    if not destino.isalnum():
        raise ToolError(f"Invalid target format: {to}")
    _salida(src.with_suffix(f".{destino}"), overwrite, src)

    from types import SimpleNamespace
    from swiss_knife.tools.transform import transform

    args = SimpleNamespace(quality=quality, bitrate=bitrate, verbose=False, force=overwrite)
    with _aislado():
        out = transform(src, destino, args)

    size_kb = out.stat().st_size // 1024
    return (
        f"**File converted successfully**\n\n"
        f"| | |\n|---|---|\n"
        f"| Input | `{src}` |\n"
        f"| Output | `{out}` |\n"
        f"| Size | {size_kb} KB |"
    )


# ─── PDF EXTRACT ──────────────────────────────────────────────────────────────

@mcp.tool()
def knife_pdf_extract(
    input_path: str, ranges: str, output_path: str = "", overwrite: bool = False,
) -> str:
    """Extract specific pages from a PDF into a single new PDF file.

    Args:
        input_path: Absolute path to the source PDF.
        ranges: 1-indexed pages/ranges, comma-separated (e.g. '1,3,5-8').
        output_path: Output PDF path. Defaults to <stem>_extracted.pdf in same directory.
        overwrite: Replace an existing output. Ask the user first (default: False).
    """
    src = _entrada(input_path)
    out = _salida(output_path or src.with_stem(src.stem + "_extracted"), overwrite, src)

    from pypdf import PdfReader, PdfWriter  # type: ignore

    with _aislado():
        reader = PdfReader(src)
        total = len(reader.pages)
    indices = _paginas(ranges, total)
    with _aislado():
        writer = PdfWriter()
        for idx in indices:
            writer.add_page(reader.pages[idx])
        writer.write(out)

    return (
        f"**Pages extracted**\n\n"
        f"| | |\n|---|---|\n"
        f"| Output | `{out}` |\n"
        f"| Pages | {len(indices)} |"
    )


# ─── COMPRESS ─────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_compress(
    file_path: str, quality: int = 85, output_path: str = "", overwrite: bool = False,
) -> str:
    """Compress a JPEG, PNG, MP4, MOV, or MKV file. Saves nothing if the result is not smaller.

    Args:
        file_path: Absolute path to the image or video.
        quality: 1-100 (default: 85). Lower is smaller. Ignored for PNG, which is lossless.
        output_path: Output path with the same extension. Defaults to <name>_compressed.<ext>.
        overwrite: Replace an existing output. Ask the user first (default: False).
    """
    from swiss_knife.tools.compress import comprimir_archivo

    src = _entrada(file_path)
    if not 1 <= quality <= 100:
        raise ToolError("quality must be between 1 and 100")
    out = _salida(output_path or src.with_stem(src.stem + "_compressed"), overwrite, src)
    if out.suffix.lower() != src.suffix.lower():
        raise ToolError(f"The output must keep the {src.suffix} extension")

    with _aislado():
        guardado = comprimir_archivo(src, out, quality)
    original = src.stat().st_size
    if not guardado:
        return f"Nothing saved: `{src}` ({original:,} bytes) did not get smaller. Try a lower quality."
    final = out.stat().st_size
    return (
        f"**File compressed**\n\n"
        f"| | |\n|---|---|\n"
        f"| Output | `{out}` |\n"
        f"| Original | {original:,} bytes |\n"
        f"| Final | {final:,} bytes |\n"
        f"| Reduction | {(1 - final / original) * 100:.1f}% |"
    )


# ─── HASH ─────────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_hash(
    text_or_path: str,
    algo: str = "sha256",
    check_hash: str = "",
) -> str:
    """Compute cryptographic hash of a string or file (md5, sha1, sha256, sha512, blake2b).

    Args:
        text_or_path: Direct text string or absolute file path (auto-detected).
        algo: Hash algorithm — md5, sha1, sha256 (default), sha512, or blake2b.
        check_hash: Optional expected hash to verify integrity.
    """
    from swiss_knife.tools.hash import ALGOS, hash_bytes_source

    if algo not in ALGOS:
        raise ToolError(f"unsupported algorithm '{algo}'. Choose from: {', '.join(ALGOS)}")

    archivo = _texto_o_archivo(text_or_path)
    digest = hash_bytes_source(None if archivo else text_or_path.encode("utf-8"), archivo, algo)
    lines = [f"**{algo.upper()}:** `{digest}`"]
    if check_hash:
        matches = digest.lower() == check_hash.strip().lower()
        lines.append(f"**Check:** {'✓ Match' if matches else '✗ Mismatch'}")
    return "\n".join(lines)


# ─── PASSWORD ─────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_password(
    secret_type: str = "password",
    length: int = 16,
    words: int = 4,
    count: int = 1,
    no_symbols: bool = False,
) -> str:
    """Generate cryptographically secure passwords, passphrases, or UUIDs.

    Args:
        secret_type: Type to generate — password (default), passphrase, or uuid.
        length: Password character length (default: 16).
        words: Number of words for passphrase (default: 4).
        count: Number of secrets to generate (default: 1).
        no_symbols: Exclude symbols in passwords (default: False).
    """
    import uuid
    from swiss_knife.tools.password import generar_passphrase, generar_password

    if length < 1 or words < 1 or count < 1:
        raise ToolError("length, words, and count must be >= 1.")

    results = []
    for _ in range(count):
        if secret_type == "uuid":
            results.append(str(uuid.uuid4()))
        elif secret_type == "passphrase":
            results.append(generar_passphrase(words))
        elif secret_type == "password":
            results.append(generar_password(length, not no_symbols))
        else:
            raise ToolError("secret_type must be 'password', 'passphrase', or 'uuid'.")

    return "```\n" + "\n".join(results) + "\n```"


# ─── TEXTS ────────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_texts(
    text_or_path: str,
    mode: str = "stats",
    lang: str = "es",
    replace_old: str = "",
    replace_new: str = "",
    use_regex: bool = False,
    wrap_width: int = 80,
    output_path: str = "",
    overwrite: bool = False,
) -> str:
    """Transform, clean, analyze, extract entities from, or spell-check text or files.

    Args:
        text_or_path: Direct text or absolute file path (auto-detected).
        mode: Operation — stats (default), count, up, low, title, slug, clean,
              no_accents, dedup_lines, sort_lines, wrap, replace, redact,
              extract_emails, extract_urls, extract_numbers, check.
        lang: Language for spell-check ('check') and stopwords ('stats') — es (default) or en.
        replace_old: Search pattern when mode is 'replace'.
        replace_new: Replacement text when mode is 'replace'.
        use_regex: Treat replace_old as regex when mode is 'replace'.
        wrap_width: Line width when mode is 'wrap' (default: 80).
        output_path: Optional file path to save transformed or extracted output.
        overwrite: Replace an existing output. Ask the user first (default: False).
    """
    from swiss_knife.tools import texts as texts_mod

    archivo = _texto_o_archivo(text_or_path)
    if archivo:
        contenido, fuente = archivo.read_text(encoding="utf-8", errors="replace"), archivo.name
    else:
        contenido, fuente = text_or_path, "texto directo"
    destino = _salida(output_path, overwrite, *([archivo] if archivo else [])) if output_path else None

    if mode == "count":
        m = texts_mod.calcular_metricas(contenido, lang)
        return (
            f"**Conteo ({fuente})**\n\n"
            f"| Métrica | Valor |\n|---|---:|\n"
            f"| Palabras | {m['palabras']} |\n"
            f"| Caracteres (con espacios) | {m['caracteres']} |\n"
            f"| Caracteres (sin espacios) | {m['caracteres_sin_espacios']} |\n"
            f"| Oraciones | {m['oraciones']} |\n"
            f"| Líneas | {m['lineas']} |"
        )

    if mode == "stats":
        m = texts_mod.calcular_metricas(contenido, lang)
        lines = [
            f"**Estadísticas ({fuente})**\n",
            "| Métrica | Valor |",
            "|---|---:|",
            f"| Palabras totales | {m['palabras']} |",
            f"| Palabras únicas | {m['palabras_unicas']} |",
            f"| Riqueza léxica | {m['riqueza_lexica']:.1f}% |",
            f"| Caracteres (con espacios) | {m['caracteres']} |",
            f"| Caracteres (sin espacios) | {m['caracteres_sin_espacios']} |",
            f"| Oraciones | {m['oraciones']} |",
            f"| Párrafos | {m['parrafos']} |",
            f"| Líneas | {m['lineas']} |",
            f"| Tiempo estimado de lectura | {texts_mod._formatear_lectura(m['minutos_lectura'])} |",
        ]
        if m["top_palabras"]:
            lines.extend(["", "**Top palabras frecuentes**", "", "| # | Palabra | Frecuencia |", "|---:|---|---:|"])
            for idx, (pal, freq) in enumerate(m["top_palabras"], start=1):
                lines.append(f"| {idx} | {pal} | {freq} |")
        return "\n".join(lines)

    if mode == "check":
        with _aislado():
            errores = texts_mod.revisar_ortografia(contenido, lang)
        if not errores:
            return f"✓ Sin errores ortográficos detectados en `{fuente}` ({lang})."
        lines = [f"**Revisión ortográfica ({lang}) — {fuente}**\n", "| Palabra | Líneas | Sugerencias |", "|---|---|---|"]
        for err in errores:
            lineas_str = ", ".join(str(n) for n in err["lineas"][:5])
            sugs = ", ".join(err["sugerencias"]) if err["sugerencias"] else "—"
            lines.append(f"| {err['palabra']} | {lineas_str} | {sugs} |")
        return "\n".join(lines)

    if mode.startswith("extract_"):
        tipo = mode.removeprefix("extract_")
        if tipo not in {"emails", "urls", "numbers"}:
            raise ToolError(f"unsupported extract type '{tipo}'. Use extract_emails, extract_urls, or extract_numbers.")
        items = texts_mod.extraer_entidades(contenido, tipo)
        out_text = "\n".join(items)
        if destino:
            destino.write_text(out_text + ("\n" if out_text else ""), encoding="utf-8")
            return f"✓ {len(items)} {tipo} saved to `{destino}`"
        return f"```\n{out_text}\n```" if out_text else f"No {tipo} found."

    transformaciones = {
        "up": str.upper,
        "low": str.lower,
        "title": str.title,
        "slug": texts_mod.generar_slug,
        "clean": texts_mod.limpiar_texto,
        "no_accents": texts_mod.quitar_acentos,
        "dedup_lines": texts_mod.deduplicar_lineas,
        "sort_lines": texts_mod.ordenar_lineas,
        "redact": texts_mod.redactar_sensibles,
    }

    try:
        if mode in transformaciones:
            resultado = transformaciones[mode](contenido)
        elif mode == "wrap":
            resultado = texts_mod.ajustar_ancho(contenido, wrap_width)
        elif mode == "replace":
            if not replace_old:
                raise ToolError("replace_old is required when mode is 'replace'.")
            resultado = texts_mod.reemplazar_texto(contenido, replace_old, replace_new, use_regex)
        else:
            raise ToolError(f"unsupported mode '{mode}'.")
    except ValueError as e:
        raise ToolError(f"{e}")

    if destino:
        destino.write_text(resultado, encoding="utf-8")
        return f"✓ Saved transformed text to `{destino}`"
    return f"```\n{resultado}\n```"


def main() -> None:
    """Punto de entrada del servidor MCP (expuesto como script `knife-mcp`)."""
    mcp.run()


if __name__ == "__main__":
    main()
