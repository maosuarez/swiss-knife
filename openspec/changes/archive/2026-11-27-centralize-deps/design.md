## Context

Previously, 11 files in `swiss_knife/tools/` duplicated `_require()` or `_require_binary()`. Removing that boilerplate keeps each tool focused solely on its CLI interface and core logic.

## Decisions

- **Package location**: `swiss_knife/core/deps.py` (`swiss_knife.core.deps`) rather than `swiss_knife/utils/` or `swiss_knife/module/`, keeping a clear boundary for core CLI infrastructure.
- **Public API**: `require(package, pip_name=None, *, install_cmd=None, extra_note=None, stderr=False)` and `require_binary(name, install_hint=None, *, stderr=False)`.
- **Lazy Rich import**: `deps.py` imports only Python stdlib at module load time (`importlib`, `shutil`, `sys`) and imports `rich.console.Console` only when formatting an error, with an ANSI fallback if `rich` is unavailable.
- **Top-level dependency declarations**: Each tool declares `DEPENDENCIAS: dict[str, str]` and/or `BINARIOS: dict[str, str]` immediately after its imports so all external dependencies are visible at a glance and referenced directly in `require()` / `require_binary()` calls.
