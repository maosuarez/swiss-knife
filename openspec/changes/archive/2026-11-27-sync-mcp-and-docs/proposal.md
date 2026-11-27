## Why

Several tools (`rembg`, `transform`, `texts`, `hash`, `password`, and `pdf_extract`) were missing from `swiss_knife/mcp_server.py`, and `README.md` / `MCP.md` / `openspec/specs/mcp-server/spec.md` were out of sync with the implemented CLI tools and centralized `swiss_knife.core.deps` architecture.

## What Changes

- Add `knife_rembg`, `knife_transform`, `knife_pdf_extract`, `knife_hash`, `knife_password`, and `knife_texts` to `swiss_knife/mcp_server.py`
- Update `openspec/specs/mcp-server/spec.md`, `MCP.md`, and `README.md` to reflect all 14 CLI tools, the updated MCP tool catalog, and `swiss_knife/core/deps.py`
- Ensure `knife` and `knife-mcp` are globally accessible from any terminal via `~/.local/bin/`

## Capabilities

### Modified Capabilities

- `mcp-server`: Add `knife_texts`, `knife_hash`, `knife_password`, `knife_pdf_extract`, and complete previously specced `knife_rembg` and `knife_transform`

## Impact

- `swiss_knife/mcp_server.py`
- `openspec/specs/mcp-server/spec.md`
- `README.md`, `MCP.md`
