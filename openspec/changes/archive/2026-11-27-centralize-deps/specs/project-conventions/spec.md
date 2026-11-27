## MODIFIED Requirements

### Requirement: Optional dependency pattern
Tools with optional dependencies or external binaries MUST declare them in top-level constants (`DEPENDENCIAS` and/or `BINARIOS`) at the top of the module and use `require()` / `require_binary()` from `swiss_knife.core.deps` to catch missing dependencies and display user-friendly installation instructions.

#### Scenario: Missing optional dependency
- **WHEN** user runs a tool requiring an optional package that is not installed
- **THEN** system displays: "✗ Falta dependencia: 'package_name'" and "Instala con: pip install package_name" (or conda install -c conda-forge for conda packages)
- **AND** system exits with code 1

#### Scenario: Missing external binary
- **WHEN** user runs a tool requiring an external binary (e.g., ffmpeg, pandoc) that is not in PATH
- **THEN** system displays: "✗ Falta binario: 'binary_name'" and installation guidance
- **AND** system exits with code 1

### Requirement: No shared utility modules
Do NOT create ad-hoc shared utility modules between tools (no swiss_knife/utils/ or similar) and tools MUST NOT import from each other. Cross-cutting CLI infrastructure lives exclusively in `swiss_knife/core/` (such as `swiss_knife/core/deps.py` for dependency resolution).

#### Scenario: Shared code avoided
- **WHEN** two tools need similar domain logic
- **THEN** code is duplicated or the pattern is extracted into a command/lib call, not a `swiss_knife/utils/` module
