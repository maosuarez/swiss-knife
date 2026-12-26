"""
Protección de archivos de salida: evita sobrescribir sin permiso y limpia restos.
"""

import sys
from contextlib import contextmanager
from pathlib import Path

AYUDA_FORCE = "Sobrescribir el archivo de salida si ya existe"


def _abortar(mensaje: str, pista: str) -> None:
    """Muestra el error en stderr y termina con código 1."""
    print(f"\033[31m✗ {mensaje}\033[0m", file=sys.stderr)
    print(f"  {pista}", file=sys.stderr)
    sys.exit(1)


def verificar_salida(
    ruta: Path | str,
    forzar: bool = False,
    entradas: tuple[Path, ...] = (),
) -> Path:
    """Termina si la salida ya existe (sin --force) o si coincide con una entrada."""
    ruta = Path(ruta)
    for entrada in entradas:
        # Ni siquiera --force permite destruir el original
        if ruta.resolve() == Path(entrada).resolve():
            _abortar(f"La salida es el mismo archivo de entrada: {ruta}", "Elige otro nombre.")
    if ruta.exists() and not forzar:
        _abortar(f"Ya existe: {ruta}", "Usa --force para sobrescribirlo.")
    return ruta


@contextmanager
def salida_protegida(
    ruta: Path | str,
    forzar: bool = False,
    entradas: tuple[Path, ...] = (),
):
    """Verifica la salida y, si la operación falla, borra el archivo a medias creado."""
    ruta = verificar_salida(ruta, forzar, entradas)
    existia = ruta.exists()
    try:
        yield ruta
    except BaseException:
        if not existia:
            ruta.unlink(missing_ok=True)
        raise
