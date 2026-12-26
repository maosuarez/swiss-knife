## Which integration to use

| Client | Integration | Reason |
|---|---|---|
| Claude Code | Skill + CLI | It can already run `knife`; loads little context until needed |
| Claude Desktop chat | Local MCP over stdio | A skill cannot reach the local `knife` from there |

## Decisions

- **Skill**: short instructions covering when to use each command, `--json`, exit codes, and asking before using `--force`. It points to `knife <tool> --help` instead of copying the documentation.
- **JSON contract**: one object on stdout, `{"ok": true, "data": {...}}` or `{"ok": false, "error": "..."}`, with a matching exit code.
- **MCP transport stays stdio**: Claude Desktop starts the process. The current spec mentions a local socket, which does not match the implementation and is corrected here.
- **Allowed folders**: `KNIFE_ALLOWED_DIRS` lists the folders MCP may read and write. Paths are resolved first, so `..` and symbolic links cannot escape. If the variable is unset, file tools refuse to run and explain how to set it.
- **`overwrite` parameter**: defaults to false in every MCP function that writes files.

## Risks

- Text returned by a tool becomes part of the conversation sent to Claude, even though processing is local. The documentation must say so.
- Files can contain instructions aimed at the model. Folder limits and overwrite protection reduce the damage.
