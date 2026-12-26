# Contribuir a Swiss Knife

[English](CONTRIBUTING.md) | **Español**

¡Gracias por ayudar! Al participar, aceptas seguir el [Código de conducta](CODE_OF_CONDUCT.es.md).

## Principios

- **Primero local.** Las tareas se ejecutan en el computador del usuario. Si una herramienta necesita internet, debe decirlo.
- **Sencillo.** Cada herramienta resuelve una necesidad sin que el usuario tenga que escribir código.
- **Independiente.** Las herramientas no se importan entre sí ni comparten estado.
- **Windows 11 es la plataforma principal.** La CI también comprueba la instalación en Linux.

Si no sabes si una idea encaja, abre primero un [issue](https://github.com/maosuarez/swiss-knife/issues).

## Preparar el entorno

Necesitas Git y [Miniconda](https://docs.conda.io/projects/miniconda/en/latest/).

```bash
git clone https://github.com/maosuarez/swiss-knife.git
cd swiss-knife
conda create -n tools-env python=3.11
conda activate tools-env
conda install -c conda-forge ffmpeg pandoc
pip install -e ".[gui,crypto]"
knife --list
```

La instalación es editable: los cambios en el código se aplican de inmediato.

## Agregar una herramienta

1. **Acuerda la interfaz.** Describe los argumentos, las opciones y la salida en un issue antes de implementarlos.
2. **Escribe la especificación.** Los cambios de comportamiento pasan por OpenSpec. [AGENTS.md](AGENTS.md) (en inglés) explica el proceso y las specs vigentes están en `openspec/specs/`.
3. **Copia la plantilla** `swiss_knife/tools/_template.py` a `swiss_knife/tools/<nombre>.py`.
4. **Implementa la lógica** en funciones con nombre y deja en `run()` solo los argumentos y la salida.
5. **Registra la herramienta** en el diccionario `TOOLS` de `swiss_knife/cli.py`.
6. **Declara sus dependencias** en `pyproject.toml`. Las pesadas van en un extra opcional.
7. **Agrega su tarjeta** en `swiss_knife/gui/catalogo.py` para que aparezca en la aplicación.

### Ejemplo mínimo

```python
"""
wordcount — Cuenta las palabras de un archivo

Ejemplos:
    knife wordcount notas.txt
"""

import argparse
import sys
from pathlib import Path

from rich.console import Console

console = Console()

DEPENDENCIAS = {"rich": "rich"}


def contar(ruta: Path) -> int:
    """Cuenta las palabras separadas por espacios."""
    return len(ruta.read_text(encoding="utf-8").split())


def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife wordcount",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", help="Archivo de texto")
    args = parser.parse_args()

    ruta = Path(args.input)
    if not ruta.is_file():
        console.print(f"[red]✗ Archivo no encontrado: {ruta}[/red]")
        sys.exit(1)
    console.print(f"[green]✓ Palabras:[/green] {contar(ruta)}")
```

Su entrada en `TOOLS`:

```python
"wordcount": ("swiss_knife.tools.wordcount", "Cuenta las palabras de un archivo"),
```

Pruébala:

```bash
knife --list
knife wordcount --help
knife wordcount notas.txt
python -m compileall -q swiss_knife
```

## Convenciones

- **Idioma:** el código, los comentarios y los mensajes de los comandos están en español. La documentación para usuarios está en inglés y español.
- **Colores:** amarillo para el progreso, verde para el éxito, rojo para los errores y cian para la información y las rutas.
- **Dependencias:** decláralas en `DEPENDENCIAS` o `BINARIOS` y cárgalas con `require()` o `require_binary()` de `swiss_knife.core.deps`.
- **Archivos de salida:** usa un sufijo claro, como `_compressed`. Ofrece `--force` y protege los archivos existentes con `swiss_knife.core.salida`.
- **Errores:** explica qué pasó y cómo resolverlo, y termina con código 1.
- **Nombres:** `find-dup` en la terminal, `find_dup.py` en el código.
- **Sin subcomandos:** usa opciones, como en `knife clip video.mp4 --start 0:10 --end 0:20`.
- **Pregunta antes** de agregar pruebas, logging o trabajos de CI.

## Traducir la documentación

Cada guía tiene una versión en inglés (`NOMBRE.md`) y otra en español (`NOMBRE.es.md`). Si cambias una, actualiza la otra en el mismo pull request. Si solo hablas uno de los idiomas, dilo y te ayudamos.

## Enviar un pull request

1. Haz un fork del repositorio y crea una rama desde `main`.
2. Limítate a una función o corrección por pull request.
3. Prueba el cambio a mano e indica qué comandos ejecutaste.
4. Explica por qué hace falta el cambio, no solo qué cambia.

Si buscas ideas, mira la [hoja de ruta](ROADMAP.es.md). Para reportar una vulnerabilidad, sigue la [política de seguridad](SECURITY.es.md).

## Licencia

Tus contribuciones se publicarán bajo la [licencia MIT](LICENSE).
