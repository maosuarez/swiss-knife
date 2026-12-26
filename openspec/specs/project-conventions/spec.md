## Purpose

Establishes project-wide conventions and standards for code style, tool development, dependency management, and operational patterns that all contributors must follow.

## Requirements

### Requirement: Code language and comments
All code and code comments SHALL be written in Spanish unless documenting open-source APIs or external services.

#### Scenario: Spanish code documentation
- **WHEN** developer writes a tool module
- **THEN** docstrings, comments, variable names, and function names are in Spanish (except for standard library names)

#### Scenario: English for open-source context
- **WHEN** documenting an external library like Rich or ffmpeg
- **THEN** may use English for clarity of the external reference

### Requirement: Visual output color conventions
Terminal output MUST use consistent color coding via Rich or ANSI escape codes:
- Yellow/\\033[33m = progress/processing
- Green/\\033[32m = success/completion
- Red/\\033[31m = error/failure
- Cyan/\\033[36m = information/file paths

#### Scenario: Progress indicator colors
- **WHEN** tool processes a file
- **THEN** progress messages use yellow (e.g., "⏳ Procesando: filename")

#### Scenario: Success indicator
- **WHEN** operation completes successfully
- **THEN** output uses green (e.g., "✓ Completado: result")

#### Scenario: Error messages
- **WHEN** an error occurs
- **THEN** output uses red (e.g., "✗ Error: description")

### Requirement: Optional dependency pattern
Tools with optional dependencies or external binaries MUST declare them in top-level constants (`DEPENDENCIAS` and/or `BINARIOS`) at the top of the module and use `require()` / `require_binary()` from `swiss_knife.core.deps` to catch import or binary errors and display user-friendly installation instructions.

#### Scenario: Missing optional dependency
- **WHEN** user runs a tool requiring an optional package that is not installed
- **THEN** system displays: "✗ Falta dependencia: 'package_name'" and "Instala con: pip install package_name" (or conda install -c conda-forge for conda packages)
- **AND** system exits with code 1

#### Scenario: Missing external binary
- **WHEN** user runs a tool requiring an external binary (e.g., ffmpeg, pandoc) that is not in PATH
- **THEN** system displays: "✗ Falta binario: 'binary_name'" and installation guidance
- **AND** system exits with code 1

#### Scenario: Message references correct installation method
- **WHEN** tool tries to import a conda-forge package like rembg
- **THEN** error message says "conda install -c conda-forge rembg", not "pip install"

### Requirement: Windows and conda environment specifics
Swiss Knife MUST support Windows 11 native, the primary target, and Linux inside WSL 2. The reference setup is Python in a conda environment (tools-env). All system binaries (ffmpeg, pandoc, libreoffice) are installed in the conda environment, not globally.

#### Scenario: Tool references conda packages
- **WHEN** tool requires ffmpeg or pandoc
- **THEN** documentation and error messages reference conda installation (not global system paths)

#### Scenario: Python version
- **WHEN** developing or documenting Swiss Knife
- **THEN** all references are to Python 3.11 in the tools-env conda environment

### Requirement: Tool registration sequence
New tools MUST follow this mandatory sequence: (1) Create swiss_knife/tools/<name>.py using _template.py as base. (2) Implement run() function. (3) Add entry to TOOLS dict in swiss_knife/cli.py. (4) Add dependencies to pyproject.toml (core or optional extras). (5) Do NOT implement until user confirms CLI interface.

#### Scenario: Tool registration checklist
- **WHEN** developer wants to add a new tool
- **THEN** they follow the sequence above step-by-step before writing logic

### Requirement: No shared state between tools
Each tool is completely independent. Tools MUST NOT import from each other, share global variables, or depend on execution order.

#### Scenario: Tool isolation
- **WHEN** two tools are run in sequence
- **THEN** the second tool has no knowledge of or access to the first tool's state or functions

### Requirement: No nested subcommands
The CLI dispatcher does not support nested subcommands (no `knife tool subcommand`). Each tool is a flat, standalone command.

#### Scenario: No subcommands
- **WHEN** designing a tool
- **THEN** all functionality is accessed via top-level flags (--option, --mode, etc.), not subcommands

### Requirement: Output file naming with suffixes
Generated files SHALL use a descriptive suffix appended before the file extension (e.g., `_nobg`, `_clip`, `_compressed`).

#### Scenario: Generated file suffix
- **WHEN** rembg processes `photo.jpg`
- **THEN** output is `photo_nobg.png`

#### Scenario: Clip tool output naming
- **WHEN** clip tool processes `video.mp4` without --output
- **THEN** output is `video_clip.mp4`

### Requirement: Scope control
Do NOT add logging frameworks, tests, or CI/CD without explicit user request. Keep projects focused and maintainable.

#### Scenario: Scope control principle
- **WHEN** developer considers adding pytest, logging, or GitHub Actions
- **THEN** they ask the user first, do not add unilaterally

### Requirement: No shared utility modules
Do NOT create ad-hoc shared utility modules between tools (no swiss_knife/utils/ or similar) and tools MUST NOT import from each other. Cross-cutting CLI infrastructure lives exclusively in `swiss_knife/core/` (such as `swiss_knife/core/deps.py` for dependency resolution).

#### Scenario: Shared code avoided
- **WHEN** two tools need similar domain logic
- **THEN** code is duplicated or the pattern is extracted into a command/lib call, not a `swiss_knife/utils/` module
