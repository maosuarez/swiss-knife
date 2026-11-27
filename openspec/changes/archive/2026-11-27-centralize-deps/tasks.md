## Tasks

- [x] Create `swiss_knife/core/__init__.py` and `swiss_knife/core/deps.py` with `require()` and `require_binary()`
- [x] Update OpenSpec specs (`project-conventions`, `cli-core`), `openspec/config.yaml`, and `AGENTS.md`
- [x] Update `swiss_knife/tools/_template.py` with the new `DEPENDENCIAS` / `BINARIOS` and `swiss_knife.core.deps` pattern
- [x] Refactor all tool modules in `swiss_knife/tools/` to declare `DEPENDENCIAS` / `BINARIOS` at the top and remove local `_require` / `_require_binary` definitions
- [x] Verify CLI dispatcher and tool `--help` execution across all tools
