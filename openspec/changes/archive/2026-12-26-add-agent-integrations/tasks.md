## 1. CLI contract

- [x] 1.1 Add `--json` to `texts`, `crypto`, `compress`, and `qr`

## 2. Claude Code skill

- [x] 2.1 Write `skills/swiss-knife/SKILL.md`
- [x] 2.2 Document installation in `~/.claude/skills/`
- [x] 2.3 Verify the commands and JSON contract the skill describes
- [ ] 2.4 Try the installed skill from Claude Code

## 3. Local MCP for Claude Desktop

- [x] 3.1 Add allowed-folder validation to every function that takes a path
- [x] 3.2 Add overwrite protection to the functions that write files
- [x] 3.3 Add `knife_compress`
- [x] 3.4 Replace `mcp-config.json` with a working `knife-mcp` example
- [x] 3.5 Update `MCP.md`, including what is sent to Claude
- [x] 3.6 Test every function except rembg with an MCP client over stdio
- [x] 3.7 Transcribe locally with Whisper instead of Google
- [ ] 3.8 Test from Claude Desktop on Windows
