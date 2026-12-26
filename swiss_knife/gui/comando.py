"""
knife gui — Abre la interfaz de escritorio de Swiss Knife
═══════════════════════════════════════════════════════════════
Ejemplos:
  knife gui             Abre la ventana (igual que knife-gui)
  knife gui --install   Crea el acceso en el menú de aplicaciones.
                        En WSL aparece en el menú Inicio de Windows.
═══════════════════════════════════════════════════════════════
"""

import argparse
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

from swiss_knife.core.deps import require

ICONO = Path(__file__).parent / "recursos" / "swiss-knife.png"
# WSLg solo publica en Windows lo que está en carpetas del sistema, no en ~/.local
DESTINO_ACCESO = Path("/usr/share/applications/swiss-knife.desktop")
DESTINO_ICONO = Path("/usr/share/pixmaps/swiss-knife.png")


def crear_lanzador() -> Path:
    """Guarda un script que abre la GUI con el entorno de Python y el PATH actuales."""
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    lanzador = base / "swiss-knife" / "abrir-gui"
    # Desde el menú no hay entorno activado: sin este PATH no se encontraría ffmpeg
    ruta = os.pathsep.join([str(Path(sys.executable).parent), os.environ.get("PATH", os.defpath)])
    lanzador.parent.mkdir(parents=True, exist_ok=True)
    lanzador.write_text(
        "#!/bin/sh\n"
        "# Generado por: knife gui --install\n"
        f"export PATH={shlex.quote(ruta)}\n"
        f"exec {shlex.quote(sys.executable)} -m swiss_knife.gui.app\n",
        encoding="utf-8",
    )
    lanzador.chmod(0o755)
    return lanzador


def contenido_acceso(lanzador: Path) -> str:
    """Devuelve el texto del archivo .desktop."""
    ejecutable = f'"{lanzador}"' if " " in str(lanzador) else str(lanzador)
    return (
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=Swiss Knife\n"
        "Comment=Herramientas locales: QR, textos, Base64 y compresión\n"
        f"Exec={ejecutable}\n"
        "Icon=swiss-knife\n"
        "Terminal=false\n"
        "Categories=Utility;\n"
        "StartupWMClass=swiss-knife\n"
    )


def instalar_acceso() -> None:
    """Instala el acceso y su icono en las carpetas del sistema (pide sudo)."""
    from rich.console import Console

    consola = Console()
    if sys.platform != "linux":
        consola.print("[red]✗ --install solo funciona en Linux o WSL.[/red]")
        consola.print("  En Windows usa el instalador de Swiss Knife.")
        sys.exit(1)
    require("PySide6", "PySide6-Essentials", install_cmd='pip install -e ".[gui]"')

    lanzador = crear_lanzador()
    permisos = [] if os.geteuid() == 0 else ["sudo"]
    if permisos:
        consola.print(f"[yellow]Se usará sudo para escribir en {DESTINO_ACCESO.parent}[/yellow]")
    with tempfile.TemporaryDirectory() as carpeta:
        acceso = Path(carpeta) / DESTINO_ACCESO.name
        acceso.write_text(contenido_acceso(lanzador), encoding="utf-8")
        try:
            # El icono va primero: WSLg lo busca en cuanto aparece el .desktop
            for origen, destino in ((ICONO, DESTINO_ICONO), (acceso, DESTINO_ACCESO)):
                subprocess.run(
                    [*permisos, "install", "-D", "-m", "644", str(origen), str(destino)],
                    check=True, stdin=subprocess.DEVNULL,  # sudo pide la clave por /dev/tty
                )
        except (OSError, subprocess.CalledProcessError) as error:
            consola.print(f"[red]✗ No se pudo instalar el acceso: {error}[/red]")
            sys.exit(1)

    consola.print(f"[green]✓ Acceso instalado:[/green] [cyan]{DESTINO_ACCESO}[/cyan]")
    distro = os.environ.get("WSL_DISTRO_NAME")
    if distro:
        consola.print(f"  Búscalo en el menú Inicio de Windows como «Swiss Knife ({distro})».", markup=False)
        consola.print("  Si no aparece, ejecuta en Windows: [cyan]wsl --shutdown[/cyan] y vuelve a abrir WSL.")


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife gui",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--install", action="store_true",
                        help="Crea el acceso en el menú de aplicaciones (Linux y WSL)")
    parser.add_argument("accion", nargs="?", choices=["install"], help="Equivale a --install")
    args = parser.parse_args()

    if args.install or args.accion == "install":
        instalar_acceso()
        return

    from swiss_knife.gui.app import main

    main()
