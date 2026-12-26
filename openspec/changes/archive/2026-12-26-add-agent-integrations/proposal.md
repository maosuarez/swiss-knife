## Why

Claude should be able to run Swiss Knife on local files. Claude Code can execute the CLI, so a skill is enough. A Claude Desktop chat cannot run local commands from a skill, so it needs the local MCP server that already exists.

## What Changes

- Add a `swiss-knife` skill that teaches Claude Code to use the CLI
- Add `--json` to `texts`, `crypto`, `compress`, and `qr`
- Expose `compress` through MCP and apply the overwrite protection to every MCP function that writes files
- Make `knife_transcribe` use Whisper locally; it previously sent audio to Google
- Document the Claude Desktop setup and replace the obsolete `mcp-config.json`

## Non-goals

- Uploading files, a custom bridge to Claude, a remote server, or a network port. MCP receives paths and processes files in place.

## Capabilities

### New Capabilities

- `agent-skill`: Claude Code skill over the CLI

### Modified Capabilities

- `mcp-server`: Adds compress, folder limits, and overwrite protection
- `cli-core`: Adds the JSON output contract

## Impact

- `skills/swiss-knife/SKILL.md`, `swiss_knife/mcp_server.py`, `mcp-config.json`, `MCP.md`, and the four tools listed above
