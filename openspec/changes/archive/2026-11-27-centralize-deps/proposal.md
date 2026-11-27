## Why

Each tool in `swiss_knife/tools/` currently duplicates `_require()` and `_require_binary()` boilerplate with slightly inconsistent formatting, and mixes dependency resolution logic with tool business logic. Centralizing dependency checks and declaring each tool's required packages and binaries as top-level constants makes tools cleaner, easier to audit, and guarantees uniform error guidance.

## What Changes

- Introduce `swiss_knife/core/deps.py` providing shared `require()` and `require_binary()` helpers with zero top-level third-party imports
- Update `project-conventions` and `cli-core` specs to distinguish shared core infrastructure (`swiss_knife/core/`) from tool-to-tool coupling (tools still MUST NOT import each other or create ad-hoc `utils/`)
- Refactor all tools in `swiss_knife/tools/` (and `_template.py`) to declare `DEPENDENCIAS` and/or `BINARIOS` constants at the top of the file and import `require` / `require_binary` from `swiss_knife.core.deps`

## Capabilities

### Modified Capabilities

- `project-conventions`: Replace the duplicated `_require()` requirement with centralized `swiss_knife.core.deps` helpers plus top-level `DEPENDENCIAS`/`BINARIOS` declarations; clarify core infrastructure vs. `swiss_knife/utils/` restriction
- `cli-core`: Clarify that tools remain isolated from each other while sharing core infrastructure helpers

## Impact

- **New package**: `swiss_knife/core/` (`__init__.py`, `deps.py`)
- **Tool modules**: All modules in `swiss_knife/tools/` cleaned of duplicated `_require`/`_require_binary` definitions and organized with top-level `DEPENDENCIAS`/`BINARIOS` constants
- **Docs & Specs**: Updated `openspec/specs/project-conventions/spec.md`, `openspec/specs/cli-core/spec.md`, `openspec/config.yaml`, and `AGENTS.md`
