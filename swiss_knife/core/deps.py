"""
Gestión centralizada de dependencias Python opcionales y binarios externos.
"""

import importlib
import shutil
import sys


def _imprimir_error_instalacion(
    mensaje: str,
    comando: str,
    nota_extra: str | None = None,
    stderr: bool = False,
) -> None:
    """Muestra un error de dependencia faltante con instrucciones de instalación."""
    try:
        from rich.console import Console
        from rich.markup import escape

        consola = Console(stderr=stderr)
        consola.print(f"[red]{mensaje}[/red]")
        consola.print(f"  Instala con:  [cyan]{escape(comando)}[/cyan]")  # conserva corchetes: .[gui]
        if nota_extra:
            consola.print(f"  {nota_extra}")
    except ImportError:
        destino = sys.stderr if stderr else sys.stdout
        print(f"\033[31m{mensaje}\033[0m", file=destino)
        print(f"  Instala con:  \033[36m{comando}\033[0m", file=destino)
        if nota_extra:
            print(f"  {nota_extra}", file=destino)


def require(
    package: str,
    pip_name: str | None = None,
    *,
    install_cmd: str | None = None,
    extra_note: str | None = None,
    stderr: bool = False,
):
    """Importa un módulo opcional o termina con un mensaje accionable."""
    try:
        return importlib.import_module(package)
    except ImportError:
        nombre_paquete = pip_name or package
        comando = install_cmd or f"pip install {nombre_paquete}"
        _imprimir_error_instalacion(
            f"✗ Falta dependencia: '{package}'",
            comando,
            nota_extra=extra_note,
            stderr=stderr,
        )
        sys.exit(1)


def require_binary(
    name: str,
    install_hint: str | None = None,
    *,
    stderr: bool = False,
) -> None:
    """Verifica que un binario externo esté en PATH o termina con guía de instalación."""
    if not shutil.which(name):
        sugerencia = install_hint or f"conda install -c conda-forge {name}"
        _imprimir_error_instalacion(
            f"✗ Falta binario: '{name}'",
            sugerencia,
            stderr=stderr,
        )
        sys.exit(1)
