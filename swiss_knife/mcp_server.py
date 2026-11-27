#!/usr/bin/env python3
"""Swiss Knife MCP Server — exposes knife tools to AI agents via Model Context Protocol."""

import base64
import contextlib
import io
import json
import os
import subprocess
import tempfile
from pathlib import Path

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[no-redef]
from mcp.types import ImageContent, TextContent

mcp = MCPServer("swiss-knife")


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
    path = Path(file_path)
    if not path.exists():
        return f"Error: file not found — {file_path}"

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

    exif_raw = img._getexif()  # type: ignore[attr-defined]
    if exif_raw:
        for tag_id, value in exif_raw.items():
            tag = TAGS.get(tag_id, str(tag_id))
            if isinstance(value, bytes):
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

    try:
        result = do_something(text, option)
        return f"```\n{result}\n```"
    except Exception as e:
        return f"Error: {e}"


# ─── PDF MERGE ────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_pdf_merge(files: list[str], output_path: str) -> str:
    """Merge multiple PDF files into one.

    Args:
        files: List of absolute paths to PDF files, in merge order.
        output_path: Absolute path for the output merged PDF.
    """
    missing = [f for f in files if not Path(f).exists()]
    if missing:
        return f"Error: files not found — {', '.join(missing)}"

    from pypdf import PdfReader, PdfWriter  # type: ignore

    writer = PdfWriter()
    for f in files:
        writer.append(f)
    writer.write(output_path)
    writer.close()

    out = Path(output_path)
    reader = PdfReader(output_path)
    page_count = len(reader.pages)
    size_kb = out.stat().st_size // 1024

    return (
        f"**PDF merged successfully**\n\n"
        f"| | |\n|---|---|\n"
        f"| Output | `{output_path}` |\n"
        f"| Pages | {page_count} |\n"
        f"| Size | {size_kb} KB |\n"
        f"| Sources | {len(files)} files |"
    )


# ─── PDF SPLIT ────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_pdf_split(input_path: str, ranges: str, output_dir: str = "") -> str:
    """Split a PDF into separate files by page ranges.

    Args:
        input_path: Absolute path to the source PDF.
        ranges: Page ranges to extract, comma-separated (e.g. '1-3,5,7-10').
                Pages are 1-indexed.
        output_dir: Directory for output files. Defaults to same dir as input.
    """
    if not Path(input_path).exists():
        return f"Error: file not found — {input_path}"

    from pypdf import PdfReader, PdfWriter  # type: ignore

    reader = PdfReader(input_path)
    total = len(reader.pages)
    out_dir = Path(output_dir) if output_dir else Path(input_path).parent
    stem = Path(input_path).stem
    outputs = []

    def parse_range(r: str) -> list[int]:
        if "-" in r:
            a, b = r.split("-")
            return list(range(int(a) - 1, int(b)))
        return [int(r) - 1]

    for chunk in ranges.split(","):
        chunk = chunk.strip()
        pages = parse_range(chunk)
        writer = PdfWriter()
        for p in pages:
            if 0 <= p < total:
                writer.add_page(reader.pages[p])
        out_path = out_dir / f"{stem}_p{chunk.replace('-', '_')}.pdf"
        with open(out_path, "wb") as f:
            writer.write(f)
        outputs.append(f"`{out_path.name}` ({len(pages)} pages)")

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
    if not Path(file_path).exists():
        return [TextContent(type="text", text=f"Error: file not found — {file_path}")]

    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error",
             "-i", file_path, "-ss", timestamp,
             "-frames:v", "1", "-q:v", "3", tmp_path],
            check=True, capture_output=True,
        )
    except subprocess.CalledProcessError as e:
        os.unlink(tmp_path)
        return [TextContent(type="text", text=f"Error extracting frame: {e.stderr.decode()}")]
    except FileNotFoundError:
        return [TextContent(type="text", text="Error: ffmpeg not found. Install with: conda install -c conda-forge ffmpeg")]

    with open(tmp_path, "rb") as f:
        img_bytes = f.read()
    os.unlink(tmp_path)

    b64 = base64.b64encode(img_bytes).decode()
    name = Path(file_path).name

    return [
        TextContent(type="text", text=f"Frame from **{name}** at `{timestamp}`"),
        ImageContent(type="image", data=b64, mimeType="image/jpeg"),
    ]


# ─── CLIP TRIM ────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_clip_trim(file_path: str, start: str, end: str, output_path: str = "") -> str:
    """Trim a video or audio file by time range without re-encoding.

    Args:
        file_path: Absolute path to the video or audio file.
        start: Start time as HH:MM:SS, MM:SS, or seconds.
        end: End time as HH:MM:SS, MM:SS, or seconds.
        output_path: Output file path. Defaults to input_clip.ext in same directory.
    """
    if not Path(file_path).exists():
        return f"Error: file not found — {file_path}"

    src = Path(file_path)
    out = Path(output_path) if output_path else src.with_stem(src.stem + "_clip")

    try:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error",
             "-i", file_path, "-ss", start, "-to", end,
             "-c", "copy", str(out)],
            check=True, capture_output=True,
        )
    except subprocess.CalledProcessError as e:
        return f"Error: {e.stderr.decode()}"
    except FileNotFoundError:
        return "Error: ffmpeg not found. Install with: conda install -c conda-forge ffmpeg"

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
def knife_transcribe(file_path: str) -> str:
    """Transcribe audio or video to text. Returns transcript as markdown.

    The model receives the text transcript — never the raw audio.
    For long files, only the first segment is returned; use the CLI for full transcription.

    Args:
        file_path: Absolute path to audio/video file (MP3, WAV, MP4, M4A, etc.).
    """
    if not Path(file_path).exists():
        return f"Error: file not found — {file_path}"

    try:
        import speech_recognition as sr  # type: ignore
        from pydub import AudioSegment  # type: ignore
    except ImportError as e:
        return f"Error: missing dependency — {e}. Run: pip install SpeechRecognition pydub"

    path = Path(file_path)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = tmp.name

    try:
        audio = AudioSegment.from_file(str(path))
        # Only transcribe first 60s via MCP to avoid timeouts
        chunk = audio[:60_000]
        chunk.export(wav_path, format="wav")

        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data)
    except Exception as e:
        return (
            f"Transcription error: {e}\n\n"
            f"For full transcription run:\n```\nknife transcribe \"{file_path}\"\n```"
        )
    finally:
        if os.path.exists(wav_path):
            os.unlink(wav_path)

    return (
        f"**Transcript** (first 60s of `{path.name}`):\n\n"
        f"> {text}\n\n"
        f"*For full transcription with speaker separation, run:*\n"
        f"```\nknife transcribe \"{file_path}\"\n```"
    )


# ─── REMBG ────────────────────────────────────────────────────────────────────

@mcp.tool()
def knife_rembg(
    file_path: str,
    output_path: str = "",
    model: str = "u2net",
) -> list:
    """Remove the background from an image using local AI (U2Net).

    Args:
        file_path: Absolute path to the input image (JPG, PNG, WEBP, BMP).
        output_path: Optional output PNG path. Defaults to <name>_nobg.png.
        model: Model name — u2net (default), u2net_human_seg, or isnet-general-use.
    """
    src = Path(file_path)
    if not src.exists():
        return [TextContent(type="text", text=f"Error: file not found — {file_path}")]

    try:
        import rembg  # type: ignore
        from PIL import Image
    except ImportError as e:
        return [TextContent(type="text", text=f"Error: missing dependency — {e}. Run: pip install rembg[cpu] Pillow")]

    out = Path(output_path) if output_path else src.with_stem(src.stem + "_nobg").with_suffix(".png")
    session = rembg.new_session(model)
    img = Image.open(src)
    result = rembg.remove(img, session=session)
    result.save(out, format="PNG")

    blocks: list = [
        TextContent(type="text", text=f"**Background removed** (`{model}`)\n\n- Output: `{out}`\n- Size: {result.width} × {result.height} px"),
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
) -> str:
    """Convert a file between audio, video, document, or structured data formats.

    Supports: csv/json/yaml/toml, pdf->docx/txt, docx/pptx/xlsx->pdf/odt/txt,
    md<->html, and audio/video conversions.

    Args:
        input_path: Absolute path to the source file.
        to: Target format extension (e.g. mp3, mp4, docx, pdf, json, yaml, toml, csv).
        quality: Video conversion quality — high, medium (default), or low.
        bitrate: Audio bitrate (default: 192k).
    """
    src = Path(input_path)
    if not src.exists():
        return f"Error: file not found — {input_path}"

    from types import SimpleNamespace
    from swiss_knife.tools.transform import transform

    buf = io.StringIO()
    args = SimpleNamespace(quality=quality, bitrate=bitrate, verbose=False)
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            out = transform(src, to, args)
    except SystemExit:
        detalle = buf.getvalue().strip() or "conversion failed or missing dependency/binary"
        return f"Error: {detalle}"
    except Exception as e:
        return f"Error: {e}"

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
def knife_pdf_extract(input_path: str, ranges: str, output_path: str = "") -> str:
    """Extract specific pages from a PDF into a single new PDF file.

    Args:
        input_path: Absolute path to the source PDF.
        ranges: 1-indexed pages/ranges, comma-separated (e.g. '1,3,5-8').
        output_path: Output PDF path. Defaults to <stem>_extracted.pdf in same directory.
    """
    src = Path(input_path)
    if not src.exists():
        return f"Error: file not found — {input_path}"

    from pypdf import PdfReader, PdfWriter  # type: ignore
    from swiss_knife.tools.merge_pdf import _parsear_rangos

    reader = PdfReader(str(src))
    total = len(reader.pages)
    indices = _parsear_rangos(ranges)

    writer = PdfWriter()
    extracted = 0
    for idx in indices:
        if 0 <= idx < total:
            writer.add_page(reader.pages[idx])
            extracted += 1

    out = Path(output_path) if output_path else src.with_stem(src.stem + "_extracted")
    with open(out, "wb") as f:
        writer.write(f)

    return (
        f"**Pages extracted**\n\n"
        f"| | |\n|---|---|\n"
        f"| Output | `{out}` |\n"
        f"| Pages | {extracted} |"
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
        return f"Error: unsupported algorithm '{algo}'. Choose from: {', '.join(ALGOS)}"

    candidate = Path(text_or_path)
    try:
        is_file = candidate.exists() and candidate.is_file()
    except OSError:
        is_file = False

    digest = hash_bytes_source(
        None if is_file else text_or_path.encode("utf-8"),
        candidate if is_file else None,
        algo,
    )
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
        return "Error: length, words, and count must be >= 1."

    results = []
    for _ in range(count):
        if secret_type == "uuid":
            results.append(str(uuid.uuid4()))
        elif secret_type == "passphrase":
            results.append(generar_passphrase(words))
        elif secret_type == "password":
            results.append(generar_password(length, not no_symbols))
        else:
            return "Error: secret_type must be 'password', 'passphrase', or 'uuid'."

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
    """
    from swiss_knife.tools import texts as texts_mod

    try:
        contenido, fuente = texts_mod.leer_entrada(text_or_path)
    except ValueError as e:
        return f"Error: {e}"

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
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                errores = texts_mod.revisar_ortografia(contenido, lang)
        except SystemExit:
            return f"Error: {buf.getvalue().strip() or 'pyspellchecker not installed. Run: pip install pyspellchecker'}"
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
            return f"Error: unsupported extract type '{tipo}'. Use extract_emails, extract_urls, or extract_numbers."
        items = texts_mod.extraer_entidades(contenido, tipo)
        out_text = "\n".join(items)
        if output_path:
            Path(output_path).write_text(out_text + ("\n" if out_text else ""), encoding="utf-8")
            return f"✓ {len(items)} {tipo} saved to `{output_path}`"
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
                return "Error: replace_old is required when mode is 'replace'."
            resultado = texts_mod.reemplazar_texto(contenido, replace_old, replace_new, use_regex)
        else:
            return f"Error: unsupported mode '{mode}'."
    except ValueError as e:
        return f"Error: {e}"

    if output_path:
        Path(output_path).write_text(resultado, encoding="utf-8")
        return f"✓ Saved transformed text to `{output_path}`"
    return f"```\n{resultado}\n```"


def main() -> None:
    """Punto de entrada del servidor MCP (expuesto como script `knife-mcp`)."""
    mcp.run()


if __name__ == "__main__":
    main()
