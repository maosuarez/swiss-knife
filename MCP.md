# Using Swiss Knife with Claude

**English** | [Español](MCP.es.md)

| Client | Use | Why |
|---|---|---|
| Claude Code | [Skill](skills/swiss-knife/SKILL.md) + CLI | It can already run `knife`, and the skill loads only when needed |
| Claude Desktop chat | Local MCP server (`knife-mcp`) | The chat cannot run local commands from a skill |

## Claude Code skill

Copy the folder to your personal skills:

```powershell
Copy-Item -Recurse skills\swiss-knife "$HOME\.claude\skills\swiss-knife"
```

```bash
mkdir -p ~/.claude/skills && cp -r skills/swiss-knife ~/.claude/skills/
```

`knife` must be available in the terminal where Claude Code runs.

## Claude Desktop

1. Find the full path of the server. The Windows installer places it in `%LOCALAPPDATA%\Programs\Swiss Knife\knife-mcp.exe`. In a Python environment, run `where.exe knife-mcp` (Windows) or `which knife-mcp`.
2. In Claude Desktop, open **Settings → Developer → Edit Config**.
3. Add the `swiss-knife` entry from [`mcp-config.json`](mcp-config.json), with your own paths. Keep any servers already listed.
4. Quit Claude Desktop completely and open it again.

`KNIFE_ALLOWED_DIRS` lists the folders the server may read and write, separated by `;` on Windows and `:` on Linux and macOS. Prefer one working folder over your whole user folder. **Without this variable, file tools refuse to run**; text tools and QR codes still work.

Then ask, for example: *Compress `C:\Users\YOUR_USER\Pictures\photo.jpg`*.

## Tools

| Tool | What it does | Returns |
|---|---|---|
| `knife_qr` | Generate a QR code | Text and image |
| `knife_texts` | Count, analyze, edit, or spell-check text | Text |
| `knife_crypto` | Base64, URL, HTML, JWT, and classical ciphers | Text |
| `knife_compress` | Compress an image or video | Path and sizes |
| `knife_transform` | Convert a file | Path and size |
| `knife_pdf_merge`, `knife_pdf_split`, `knife_pdf_extract` | Edit PDF pages | Paths and page counts |
| `knife_clip_trim` | Trim audio or video | Path and size |
| `knife_clip_frame` | Extract one video frame | Text and image |
| `knife_img_info` | Read image metadata | Table |
| `knife_rembg` | Remove an image background | Text and image |
| `knife_transcribe` | Transcribe with Whisper | Timestamped text |
| `knife_hash` | Hash text or a file | Text |
| `knife_password` | Generate passwords, passphrases, or UUIDs | Text |

`fetch` and `find-dup` are available only in the CLI.

`knife_rembg` and `knife_transcribe` need the `rembg` and `transcribe` extras in a Python installation; the Windows installer does not include them. Their first use downloads a model.

## Security and privacy

- **Files are processed on your computer, but whatever a tool returns is sent to Claude** as part of the conversation: text, transcripts, metadata, passwords, QR codes, and extracted frames.
- Paths must be absolute and stay inside `KNIFE_ALLOWED_DIRS` after resolving `..` and symbolic links.
- Existing files are kept unless `overwrite` is true. The input can never be the output.
- The server communicates over stdin/stdout, opens no network port, and does not offer a shell.
- A document may contain text meant to manipulate the model. Review each action before you allow it, especially overwriting.
