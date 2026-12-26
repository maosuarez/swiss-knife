# Contributing to Swiss Knife

**English** | [Español](CONTRIBUTING.es.md)

Thank you for helping! By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Principles

- **Local first.** Tasks run on the user's computer. A tool that needs the internet must say so.
- **Simple.** Each tool solves one need without requiring the user to write code.
- **Independent.** Tools don't import each other or share state.
- **Windows 11 is the main platform.** CI also checks installation on Linux.

If you're not sure an idea fits, open an [issue](https://github.com/maosuarez/swiss-knife/issues) first.

## Set up the environment

You need Git and [Miniconda](https://docs.conda.io/projects/miniconda/en/latest/).

```bash
git clone https://github.com/maosuarez/swiss-knife.git
cd swiss-knife
conda create -n tools-env python=3.11
conda activate tools-env
conda install -c conda-forge ffmpeg pandoc
pip install -e ".[gui,crypto]"
knife --list
```

The installation is editable: your code changes apply immediately.

## Add a tool

1. **Agree on the interface.** Describe the arguments, options, and output in an issue before implementing them.
2. **Write the specification.** Behavior changes go through OpenSpec. [AGENTS.md](AGENTS.md) explains the process, and the current specs are in `openspec/specs/`.
3. **Copy the template** `swiss_knife/tools/_template.py` to `swiss_knife/tools/<name>.py`.
4. **Implement the logic** in named functions and leave only the arguments and output in `run()`.
5. **Register the tool** in the `TOOLS` dictionary in `swiss_knife/cli.py`.
6. **Declare its dependencies** in `pyproject.toml`. Heavy ones go in an optional extra.
7. **Add its card** to `swiss_knife/gui/catalogo.py` so it appears in the app.

### Minimal example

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

Its entry in `TOOLS`:

```python
"wordcount": ("swiss_knife.tools.wordcount", "Cuenta las palabras de un archivo"),
```

Try it:

```bash
knife --list
knife wordcount --help
knife wordcount notas.txt
python -m compileall -q swiss_knife
```

## Conventions

- **Language:** code, comments, and command messages are in Spanish. User documentation is in English and Spanish.
- **Colors:** yellow for progress, green for success, red for errors, and cyan for information and paths.
- **Dependencies:** declare them in `DEPENDENCIAS` or `BINARIOS` and load them with `require()` or `require_binary()` from `swiss_knife.core.deps`.
- **Output files:** use a clear suffix, such as `_compressed`. Offer `--force` and protect existing files with `swiss_knife.core.salida`.
- **Errors:** explain what happened and how to fix it, and exit with code 1.
- **Names:** `find-dup` in the terminal, `find_dup.py` in the code.
- **No subcommands:** use options, as in `knife clip video.mp4 --start 0:10 --end 0:20`.
- **Ask first** before adding tests, logging, or CI jobs.

## Translate the documentation

Each guide has an English version (`NAME.md`) and a Spanish version (`NAME.es.md`). If you change one, update the other in the same pull request. If you only speak one of the languages, say so and we'll help.

## Submit a pull request

1. Fork the repository and create a branch from `main`.
2. Keep to one feature or fix per pull request.
3. Test the change by hand and note which commands you ran.
4. Explain why the change is needed, not just what changes.

For ideas, see the [roadmap](ROADMAP.md). To report a vulnerability, follow the [security policy](SECURITY.md).

## License

Your contributions will be published under the [MIT License](LICENSE).
