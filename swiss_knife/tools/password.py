"""
🔑 password — Generador seguro de contraseñas, frases y UUID
═══════════════════════════════════════════════════════════════
Genera secretos criptográficamente seguros usando el módulo `secrets`.

Tipos:    password (default) · passphrase · uuid
Entrada:  flags de configuración (no requiere argumentos posicionales)

Ejemplos:
    knife password
    knife password --length 24
    knife password --count 5 --no-symbols
    knife password --type passphrase --words 5
    knife password --type uuid
═══════════════════════════════════════════════════════════════
"""

import argparse
import secrets
import string
import uuid

from rich.console import Console

console = Console()


# ─── Dependencias ─────────────────────────────────────────────────────────────

DEPENDENCIAS: dict[str, str] = {
    "rich": "rich",
}

# Lista breve de palabras comunes para passphrases (estilo diceware reducido).
PALABRAS = [
    "ancla", "barco", "cielo", "dado", "eco", "fuego", "gato", "hoja",
    "isla", "jardin", "kilo", "luna", "monte", "nube", "ola", "piedra",
    "queso", "rio", "sol", "torre", "uva", "valle", "viento", "yunque",
    "zorro", "arbol", "brisa", "campo", "duna", "espiga", "faro", "grano",
    "hierro", "indigo", "joya", "lago", "miel", "norte", "oro", "pluma",
]


def generar_password(length: int, usar_simbolos: bool) -> str:
    alfabeto = string.ascii_letters + string.digits
    if usar_simbolos:
        alfabeto += "!@#$%^&*()-_=+[]{}"
    return "".join(secrets.choice(alfabeto) for _ in range(length))


def generar_passphrase(n_words: int) -> str:
    return "-".join(secrets.choice(PALABRAS) for _ in range(n_words))


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife password",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--type", "-t",
        default="password",
        choices=["password", "passphrase", "uuid"],
        help="Tipo de secreto a generar (default: password)",
    )
    parser.add_argument(
        "--length", "-l",
        type=int,
        default=16,
        help="Longitud de la contraseña (default: 16)",
    )
    parser.add_argument(
        "--words", "-w",
        type=int,
        default=4,
        help="Número de palabras para passphrase (default: 4)",
    )
    parser.add_argument(
        "--count", "-c",
        type=int,
        default=1,
        help="Cuántos secretos generar (default: 1)",
    )
    parser.add_argument(
        "--no-symbols",
        action="store_true",
        help="Excluir símbolos en las contraseñas",
    )

    args = parser.parse_args()

    if args.length < 1 or args.words < 1 or args.count < 1:
        console.print("[red]✗ Los valores de --length, --words y --count deben ser ≥ 1.[/red]")
        raise SystemExit(1)

    for _ in range(args.count):
        if args.type == "uuid":
            secreto = str(uuid.uuid4())
        elif args.type == "passphrase":
            secreto = generar_passphrase(args.words)
        else:
            secreto = generar_password(args.length, not args.no_symbols)
        console.print(f"[green]{secreto}[/green]")
