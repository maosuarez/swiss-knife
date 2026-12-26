# Agent Instructions for Swiss Knife

This document provides guidance for AI agents working on Swiss Knife. It covers operational patterns, development rules, and how to propose changes.

## Source of Truth

**OpenSpec** is the authoritative specification framework for this project. All system behavior specifications live in `openspec/specs/` as formal, executable requirements. Before working on the project:

1. Review relevant specs in `openspec/specs/<capability-name>/spec.md`
2. When proposing behavior changes, use the OpenSpec workflow (see below)
3. If specs and implementation diverge, the specs define the contract; implementation must be corrected

## Operational Rules

### Platforms and Conda Environment

Swiss Knife supports two environments: Windows 11 native, the primary target, and Linux inside WSL 2, where WSLg shows the GUI on the Windows desktop. The reference setup is Python 3.11 in conda environment `tools-env`. All system binaries (ffmpeg, pandoc, LibreOffice) are conda-installed, not global system binaries.

- When documenting or suggesting installations, use: `conda install -c conda-forge <package>`
- Never assume a single platform: use `pathlib`, and guard Windows-only or Linux-only code with `sys.platform`
- WSLg publishes to the Windows Start menu only the `.desktop` files in system folders such as `/usr/share/applications`, not those in `~/.local/share/applications`
- Reference the conda environment explicitly in error messages

### Rich Color Conventions

All terminal output follows these color standards:
- **Yellow** (`\033[33m` or Rich `yellow` style): Progress/processing messages
- **Green** (`\033[32m` or Rich `green` style): Success/completion messages
- **Red** (`\033[31m` or Rich `red` style): Errors/failures
- **Cyan** (`\033[36m` or Rich `cyan` style): Information/file paths

Each tool imports Rich locally: `from rich.console import Console; console = Console()` and uses these styles consistently.

### Optional Dependency Pattern (swiss_knife.core.deps)

Every tool that uses optional dependencies or external binaries must declare them at the top of the file in `DEPENDENCIAS` and/or `BINARIOS` constants and resolve them with `require()` / `require_binary()` from `swiss_knife.core.deps`:

```python
from swiss_knife.core.deps import require, require_binary

DEPENDENCIAS = {
    "qrcode": "qrcode",
}
BINARIOS = {
    "ffmpeg": "conda install -c conda-forge ffmpeg",
}
```

Error messages must reference the correct installation method (conda vs pip).

### Mandatory Tool Registration Sequence

To add a new tool:

1. Copy `swiss_knife/tools/_template.py` as your new `swiss_knife/tools/<name>.py`
2. Declare `DEPENDENCIAS` / `BINARIOS` constants at the top and implement `run()` with argparse (no heavy dependencies in top-level imports)
3. Implement core logic in separate named functions
4. Use `require()` / `require_binary()` from `swiss_knife.core.deps` for optional dependencies and external binaries
5. Add entry to `TOOLS` dict in `swiss_knife/cli.py`: `"name": ("swiss_knife.tools.module", "description")`
6. Add dependencies to `pyproject.toml` (core dependencies or `optional-dependencies` extras)

**Do NOT implement logic until user confirms the CLI interface (arguments, flags, output format).**

### Code and Comments Convention

All code, variable names, function names, and comments MUST be in Spanish (e.g., `def procesar_archivo()`, `# Procesa un archivo`). Exception: when documenting external libraries or APIs (Rich, ffmpeg, etc.), use the official English names.

### Bilingual Documentation

User documentation exists in English (`NAME.md`) and Spanish (`NAME.es.md`). Update both versions in the same change and keep the same sections, links, and commands. GitHub templates hold both languages in one file. Files for agents (`AGENTS.md`, `CLAUDE.md`, `skills/`, `openspec/`) stay in English only.

### Tool Isolation and No Shared State

Each tool is completely independent:
- Tools MUST NOT import from each other
- Tools MUST NOT share global variables or state
- No ad-hoc shared utility modules (`swiss_knife/utils/` is forbidden); cross-cutting CLI infrastructure lives exclusively in `swiss_knife/core/`
- Duplicate domain logic or use command-line tools (like `ffmpeg`) rather than cross-tool imports

### Output Safety, JSON, and GUI

- Tools that write files MUST offer `--force` and check the target with `verificar_salida()` or `salida_protegida()` from `swiss_knife.core.salida`
- `--json` output goes through `respuesta_json()` from `swiss_knife.core.respuesta`
- Subprocesses MUST NOT inherit stdin: in the MCP server it carries the protocol
- `swiss_knife/gui/` may import tools; tools MUST NOT import the GUI. Slow work runs in `Tarea`, outside the UI thread
- MCP functions MUST validate every path with `_entrada()`, `_salida()`, or `_ruta_permitida()`

### No Nested Subcommands

The CLI dispatcher does not support subcommands. All tool functionality is accessed via top-level flags, not nested commands. Example:

- ✓ `knife clip video.mp4 --start 0:30 --end 1:45 -o output.mp4`
- ✗ `knife clip trim video.mp4 0:30 1:45` (wrong: "trim" is not a subcommand)

### Output File Naming

When tools generate output files without explicit `--output` flag, use a descriptive suffix:
- `rembg photo.jpg` → `photo_nobg.png`
- `clip video.mp4 ...` → `video_clip.mp4`
- `compress image.jpg` → `image_compressed.jpg`

### Scope Control

Unless explicitly asked:
- **Do NOT** add logging frameworks (keep simple `print()` with colors)
- **Do NOT** add test suites or test frameworks
- **Do NOT** add CI/CD pipelines
- **Do NOT** modify `setup.sh` or `setup.ps1` unless the change affects installation

These are intentional minimalist choices. If you want to add any of these, ask first.

## Proposing Changes: The OpenSpec Workflow

When proposing new capabilities, behavior changes, or significant improvements:

1. **Create a change proposal:**
   ```bash
   openspec new change <kebab-case-name> --description "Brief description"
   ```

2. **Check the status and artifact order:**
   ```bash
   openspec status --change <name> --json
   ```

3. **Create required artifacts** (proposal, specs, design, tasks):
   ```bash
   openspec instructions <artifact-id> --change <name> --json
   ```
   Follow the instructions to create each artifact. See `.agent/skills/openspec-propose/SKILL.md` for detailed workflow.

4. **Validate and archive:**
   ```bash
   openspec validate --changes <name>
   openspec archive <name> --yes
   ```

5. **Implement:** Once archived, update code to match the specs. Update specs first if requirements clarify during implementation.

This ensures all behavior changes are formally specified and reviewable before code changes.

## Development Patterns

### Argument Parsing

Use `argparse` in each tool with this pattern:

```python
def run() -> None:
    parser = argparse.ArgumentParser(
        prog="knife <toolname>",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    # Add arguments...
    args = parser.parse_args()
    # Implement logic...
```

### Error Handling

- Validate input paths exist before processing: `if not input_path.exists(): sys.exit(1)`
- Display clear error messages with actionable guidance
- Exit with code 1 on errors
- Use Rich or ANSI codes for colored error output

### File Processing

- Process files in chunks (e.g., 64 KB) for large files: `while chunk := f.read(65536): ...`
- Preserve original file timestamps when appropriate
- Place generated files in the same directory as input (unless --output specifies otherwise)

## What NOT to Change

- The `TOOLS` registry pattern in `cli.py` — it's intentional
- `sys.argv` manipulation in the dispatcher — tools own their own argparse
- External API choices (ffmpeg, Pandoc, Word COM, etc.) — these are architectural decisions
- The module structure of `swiss_knife/tools/` — each file is a standalone tool

## Communication

Questions or need clarification? Refer to:
- Specs in `openspec/specs/` for system behavior
- `README.md` for user-facing overview
- `CONTRIBUTING.md` for detailed contribution guide
- Issue/discussion comments for specific decisions

---

**Core principle:** Keep it simple, local-first, and working on both Windows and WSL. When in doubt, ask.
