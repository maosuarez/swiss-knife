# Roadmap

**English** | [Español](ROADMAP.es.md)

Swiss Knife grows when a real need appears. This list collects ideas, not promises or dates.

## Available

- 14 terminal tools
- Desktop app with five main cards
- Claude Code skill and local MCP server

## Next

- Check the Windows installer on a clean computer
- Test the integration with Claude Desktop
- Fix video conversion to webm, ogg, and flac, and add CSV to YAML
- Fix `clip` with plain seconds from 60 on, such as `--end 90`
- Show GPS data in `img-info` and preserve PNG palettes when removing metadata
- Report invalid page ranges clearly in `merge-pdf`
- Add screens to the app for `transform`, `merge-pdf`, `password`, and `clip`

## Ideas for current tools

| Tool | Ideas |
|---|---|
| `transcribe` | SRT and JSON export, progress bar |
| `rembg` | Replace the background with a color, a blur, or another image |
| `crypto` | Frequency analysis, known-plaintext attack, and entropy |
| `transform` | More formats, choice of converter, and a size and time report |
| `clip` | Join videos, transitions, add audio, and extract a frame |
| `compress` | Whole folders, WEBP, and a target size |
| `merge-pdf` | Rotate pages |
| `fetch` | Markdown and JSON, link options, and pages that need JavaScript |
| `find-dup` | Delete copies with confirmation |
| `img-info` | Write metadata, whole folders, and support for video, PDF, and DOCX |
| `qr` | SVG, a logo in the center, other styles, and creation from a CSV |

## Possible new tools

| Tool | What it would do |
|---|---|
| `rename` | Rename many files with a preview |
| `ocr` | Extract text from images and scanned PDFs |
| `diff` | Compare two files |
| `csv` | Filter, sort, and join tables |
| `sort-files` | Organize files by date or type |
| `watch` | Run a command when a file changes |
| `http` | Make API requests |
| `fake` | Generate test data |
| `strip-meta` | Remove metadata from any file |
| `summarize` | Summarize documents |
| `translate` | Translate texts |

## Later

- App and commands in English as well as Spanish
- Full Linux and macOS support
- Distribution on PyPI
- User-defined tools and preferences

Do you have another idea? Open an [issue](https://github.com/maosuarez/swiss-knife/issues).
