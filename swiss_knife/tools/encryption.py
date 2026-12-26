"""
🔐 crypto — Cifrado, análisis y codificación de textos
═══════════════════════════════════════════════════════════════
Cifra, descifra, ataca y codifica textos.

Cifrados:     caesar · vigenere · base64 · affine · rail · columnar
Codificación: url · html · jwt

Entrada:      archivo de texto o cadena directa
Salida:       texto en pantalla o --output FILE

Ejemplos:
    knife crypto mensaje.txt --option caesar:brute
    knife crypto "HELLO" --option caesar:enc:3
    knife crypto cifrado.txt --option vigenere:dec:clave
    knife crypto datos.txt --option base64:enc
    knife crypto "hello world" --option url:enc
    knife crypto "eyJhbGciOiJ..." --option jwt:dec
═══════════════════════════════════════════════════════════════
"""

import sys
import argparse
from pathlib import Path
import base64
import binascii
import string
import math
import urllib.parse
import html as html_module
from itertools import permutations

from swiss_knife.core.deps import require
from swiss_knife.core.respuesta import AYUDA_JSON, respuesta_json
from swiss_knife.core.salida import AYUDA_FORCE, verificar_salida


# ─── Dependencias ─────────────────────────────────────────────────────────────
DEPENDENCIAS = {
    "jwt": "PyJWT",
}


# ─── CIFRADOS ────────────────────────────────────────────────────────────────

def _es_letra(c: str) -> bool:
    """Solo A-Z/a-z se cifran; ñ y vocales con tilde se conservan intactas."""
    return c.isascii() and c.isalpha()


# --- César ---
def caesar(text, shift, decrypt=False):
    if decrypt:
        shift = -shift
    result = ""
    for c in text:
        if _es_letra(c):
            base = ord('A') if c.isupper() else ord('a')
            result += chr((ord(c) - base + shift) % 26 + base)
        else:
            result += c
    return result


def caesar_bruteforce(text):
    return "\n".join([f"{i}: {caesar(text, i, True)}" for i in range(26)])


# --- Vigenère ---
def vigenere(text, key, decrypt=False):
    if not (key.isascii() and key.isalpha()):
        raise ValueError("la clave de Vigenère solo admite letras A-Z")
    key = key.lower()
    result = ""
    j = 0
    for c in text:
        if _es_letra(c):
            shift = ord(key[j % len(key)]) - ord('a')
            if decrypt:
                shift = -shift
            base = ord('A') if c.isupper() else ord('a')
            result += chr((ord(c) - base + shift) % 26 + base)
            j += 1
        else:
            result += c
    return result


def vigenere_dict_attack(text, dict_path):
    words = Path(dict_path).read_text(encoding="utf-8", errors="ignore").splitlines()
    results = []
    for word in words:
        if word.isascii() and word.isalpha():
            dec = vigenere(text, word, decrypt=True)
            if " " in dec:  # heurística simple
                results.append(f"{word}: {dec}")
    return "\n".join(results[:50])


# --- Base64 ---
def b64(text, decrypt=False):
    """Codifica texto o bytes; al decodificar tolera espacios, base64url y falta de '='."""
    if not decrypt:
        datos = text if isinstance(text, bytes) else text.encode()
        return base64.b64encode(datos).decode()

    limpio = "".join(text.split()).replace("-", "+").replace("_", "/").rstrip("=")
    try:
        datos = base64.b64decode(limpio + "=" * (-len(limpio) % 4), validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("la entrada no es Base64 válido") from exc
    try:
        return datos.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("el contenido decodificado es binario, no texto UTF-8") from exc


# --- Afín ---
def modinv(a, m):
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None


def affine(text, a, b, decrypt=False):
    # 'a' debe ser coprimo con 26 para que el cifrado sea invertible
    if math.gcd(a, 26) != 1:
        raise ValueError(f"'a'={a} no es coprimo con 26. Valores válidos: 1,3,5,7,9,11,15,17,19,21,23,25")
    result = ""
    if decrypt:
        inv = modinv(a, 26)
        # inv nunca será None aquí porque ya validamos gcd(a,26)==1 arriba
    for c in text:
        if _es_letra(c):
            x = ord(c.lower()) - ord('a')
            if decrypt:
                val = (inv * (x - b)) % 26
            else:
                val = (a * x + b) % 26
            letra = chr(val + ord('a'))
            result += letra.upper() if c.isupper() else letra
        else:
            result += c
    return result


# --- Rail Fence ---
def rail_fence(text, rails, decrypt=False):
    if decrypt:
        fence = [[] for _ in range(rails)]
        pattern = list(range(rails)) + list(range(rails - 2, 0, -1))
        pattern_len = len(pattern)

        idx = 0
        for i in range(len(text)):
            fence[pattern[i % pattern_len]].append(None)

        for r in range(rails):
            for i in range(len(fence[r])):
                fence[r][i] = text[idx]
                idx += 1

        result = ""
        pointers = [0] * rails
        for i in range(len(text)):
            r = pattern[i % pattern_len]
            result += fence[r][pointers[r]]
            pointers[r] += 1
        return result

    rail = [''] * rails
    pattern = list(range(rails)) + list(range(rails - 2, 0, -1))
    for i, c in enumerate(text):
        rail[pattern[i % len(pattern)]] += c
    return ''.join(rail)


# --- Columnar ---
def columnar(text, key, decrypt=False):
    key_order = sorted(range(len(key)), key=lambda k: key[k])
    n_cols = len(key)

    if decrypt:
        n_rows = math.ceil(len(text) / n_cols)
        # Algunas columnas tienen una fila menos si len(text) no es múltiplo de n_cols
        n_long_cols = len(text) % n_cols  # columnas con n_rows filas
        # Si n_long_cols == 0, todas las columnas tienen n_rows filas
        grid = [''] * n_cols
        idx = 0
        for i in key_order:
            # Columnas cuyo índice original (posición en key_order) es menor
            # que n_long_cols tienen una fila extra
            col_pos = key_order.index(i)  # posición ordenada de esta columna
            if n_long_cols == 0 or col_pos < n_long_cols:
                col_len = n_rows
            else:
                col_len = n_rows - 1
            grid[i] = text[idx:idx + col_len]
            idx += col_len

        result = ""
        for r in range(n_rows):
            for c in range(n_cols):
                if r < len(grid[c]):
                    result += grid[c][r]
        return result

    n_rows = math.ceil(len(text) / n_cols)
    padded = text.ljust(n_rows * n_cols, 'X')

    grid = [padded[i:i+n_cols] for i in range(0, len(padded), n_cols)]

    result = ""
    for i in key_order:
        for row in grid:
            result += row[i]
    return result


# ─── Lógica principal ─────────────────────────────────────────────────────────

def do_something(input_data, option: str) -> str:
    """Aplica la operación pedida. Lanza ValueError si la opción o los datos no sirven."""
    algo, _, resto = option.partition(":")
    mode, *params = resto.split(":")

    if isinstance(input_data, Path):
        if (algo, mode) == ("base64", "enc"):
            return b64(input_data.read_bytes())  # admite binarios sin corromperlos
        text = input_data.read_text(encoding="utf-8", errors="ignore")
    else:
        text = input_data

    if algo in {"base64", "affine", "rail", "columnar"} and mode not in {"enc", "dec"}:
        raise ValueError(f"modo no soportado para {algo}: '{mode}' (usa enc o dec)")

    try:
        if algo == "caesar":
            if mode == "enc":
                return caesar(text, int(params[0]))
            elif mode == "dec":
                return caesar(text, int(params[0]), True)
            elif mode == "brute":
                return caesar_bruteforce(text)

        elif algo == "vigenere":
            if mode == "enc":
                return vigenere(text, params[0])
            elif mode == "dec":
                return vigenere(text, params[0], True)
            elif mode == "dict":
                return vigenere_dict_attack(text, params[0])

        elif algo == "base64":
            return b64(text, decrypt=(mode == "dec"))

        elif algo == "affine":
            if len(params) < 2:
                raise ValueError("Affine requiere dos parámetros: --option affine:enc:<a>:<b>")
            a, b = int(params[0]), int(params[1])
            return affine(text, a, b, decrypt=(mode == "dec"))

        elif algo == "rail":
            if not params:
                raise ValueError("Rail Fence requiere el número de rieles: --option rail:enc:<rieles>")
            rails = int(params[0])
            return rail_fence(text, rails, decrypt=(mode == "dec"))

        elif algo == "columnar":
            if not params:
                raise ValueError("Columnar requiere una clave: --option columnar:enc:<clave>")
            key = params[0]
            return columnar(text, key, decrypt=(mode == "dec"))

        elif algo == "url":
            if mode == "enc":
                return urllib.parse.quote(text, safe="")
            elif mode == "dec":
                return urllib.parse.unquote(text)

        elif algo == "html":
            if mode == "enc":
                return html_module.escape(text)
            elif mode == "dec":
                return html_module.unescape(text)

        elif algo == "jwt":
            jwt = require("jwt", DEPENDENCIAS["jwt"])
            try:
                header = jwt.get_unverified_header(text)
                payload = jwt.decode(text, options={"verify_signature": False})
                return (
                    f"Header:\n{__import__('json').dumps(header, indent=2)}\n\n"
                    f"Payload:\n{__import__('json').dumps(payload, indent=2, default=str)}"
                )
            except Exception as e:
                raise ValueError(f"JWT inválido: {e}") from e

    except IndexError as e:
        raise ValueError(f"faltan parámetros en --option {option}") from e

    raise ValueError(f"algoritmo o modo no soportado: '{option}'")


# ─── CLI ─────────────────────────────────────────────────────────────────────

def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife crypto",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument("input", help="Texto directo, ruta de archivo o '-' para leer desde stdin")

    parser.add_argument(
        "--output", "-o",
        metavar="FILE",
        help="Archivo de salida (opcional)",
    )

    parser.add_argument(
        "--option",
        default="caesar:brute",
        help="""Formato: algoritmo:modo:parametros

Algoritmos soportados:

  caesar:
    enc:<shift>        → cifrar
    dec:<shift>        → descifrar
    brute              → fuerza bruta

  vigenere:
    enc:<key>
    dec:<key>
    dict:<diccionario.txt>

  base64:
    enc
    dec

  affine:
    enc:<a>:<b>
    dec:<a>:<b>

  rail:
    enc:<rails>
    dec:<rails>

  columnar:
    enc:<key>
    dec:<key>

  url:
    enc              → percent-encoding (RFC 3986)
    dec              → decodificar URL

  html:
    enc              → escapar entidades HTML (&amp; &lt; &gt;)
    dec              → desescapar entidades HTML

  jwt:
    dec              → decodificar JWT sin verificar firma (inspección)

Ejemplos:
  --option caesar:enc:3
  --option caesar:brute
  --option vigenere:dec:clave
  --option vigenere:dict:rockyou.txt
  --option base64:dec
  --option url:enc
  --option html:enc
  --option jwt:dec
"""
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Mostrar información detallada del proceso",
    )

    parser.add_argument("--force", action="store_true", help=AYUDA_FORCE)
    parser.add_argument("--json", action="store_true", help=AYUDA_JSON)

    args = parser.parse_args()

    with respuesta_json(args.json) as datos:
        _ejecutar(args, datos)


def _ejecutar(args: argparse.Namespace, datos: dict) -> None:
    """Ejecuta la operación y anota en `datos` el resultado para --json."""
    if args.output:
        verificar_salida(args.output, args.force, (Path(args.input),))

    if args.input == "-":
        text_source, fuente = sys.stdin.read(), "stdin"
    else:
        text_source, fuente = args.input, "texto directo"
        try:
            if Path(args.input).is_file():
                text_source, fuente = Path(args.input), Path(args.input).name
        except OSError:
            pass  # texto demasiado largo para ser una ruta

    # Los mensajes van a stderr: stdout contiene solo el resultado (pipeable)
    print(f"\033[33m⏳ Procesando:\033[0m {fuente}", file=sys.stderr)

    try:
        result = do_something(text_source, args.option)
    except ValueError as e:
        print(f"\033[31m✗ Error: {e}\033[0m", file=sys.stderr)
        sys.exit(1)

    datos["result"] = result
    print(result)

    if args.output:
        out = Path(args.output)
        out.write_text(result, encoding="utf-8")
        datos["output"] = str(out.resolve())
        print(f"\033[36m💾 Guardado en: {out.resolve()}\033[0m", file=sys.stderr)
