# Swiss Knife CLI

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Platform: Windows](https://img.shields.io/badge/platform-Windows%2011-0078d4.svg)](https://www.microsoft.com/en-us/windows/windows-11)
[![Terminal: PowerShell](https://img.shields.io/badge/terminal-PowerShell-5391FE.svg)](https://github.com/PowerShell/PowerShell)

> **Stop context-switching between browser tabs, online converters, and multi-step manual workflows.**
> 
> Swiss Knife is a no-frills CLI tool suite that brings essential productivity operations directly to your Windows Terminal—transcribe audio, remove image backgrounds, convert formats, compress media, extract metadata, and more. All 100% local, no cloud, no bloat.

---

## Quick Start

### Installation

Swiss Knife requires **Python 3.11+** and **conda** (for system dependencies like ffmpeg).

```powershell
# 1. Clone the repository
git clone https://github.com/maosuarez/swiss-knife.git
cd swiss-knife

# 2. Create a conda environment with system dependencies
conda create -n tools-env python=3.11
conda activate tools-env
conda install -c conda-forge ffmpeg pandoc

# 3. Install Swiss Knife in editable mode
#    Core only (qr, crypto, transform-data, merge-pdf, fetch, img-info, find-dup):
pip install -e .
#    Or with optional heavy features (pick what you need):
pip install -e ".[transcribe,rembg]"   # selective
pip install -e ".[all]"                # everything

# 4. Verify installation
knife --list
```

> **Optional extras** keep the core install light. Each tool tells you which extra to install if a dependency is missing. Available extras: `transcribe`, `diarize`, `rembg`, `pdf`, `web`, `crypto`, `texts`, `gui`, `all` (everything except `gui`).

The `knife` command is now available in your PowerShell terminal when the `tools-env` environment is active.

### Usage

```powershell
# List all tools
knife --list

# Get help for a specific tool
knife <tool> --help

# Run a tool
knife transcribe audio.mp3
knife convert document.docx --to pdf
knife clip video.mp4 --start 00:30 --end 01:45
```

Existing files are never overwritten unless you add `--force`. `qr`, `texts`, `crypto`, and `compress` accept `--json` for scripts and agents.

### Desktop app

Prefer windows to commands? The desktop app offers QR codes, word count, text editing, Base64, and compression, all offline:

```powershell
pip install -e ".[gui,crypto]"
knife-gui
```

The [Windows installer workflow](.github/workflows/windows-installer.yml) builds a version that does not need Python. Compressing video requires ffmpeg.

### Claude

Use the [skill](skills/swiss-knife/SKILL.md) with Claude Code or the local MCP server with Claude Desktop. See [MCP.md](MCP.md).

---

## Tools

| Tool | Purpose | Example |
|------|---------|---------|
| **transcribe** | Audio/video to text with timestamps and speaker diarization | `knife transcribe meeting.mp4 --output transcript.md` |
| **rembg** | Remove image backgrounds using local AI (batch supported) | `knife rembg ./fotos --batch` |
| **crypto** | Encrypt/decrypt/encode text (classic ciphers + base64/url/html/jwt) | `knife crypto "HELLO" --option caesar:enc:3` |
| **transform** | Convert documents, audio, video, and data formats (JSON·YAML·TOML·CSV) | `knife transform doc.docx --to pdf` |
| **clip** | Lossless audio/video trimming by timestamp | `knife clip video.mp4 --start 00:30 --end 01:45` |
| **compress** | Compress images and videos with before/after report | `knife compress video.mp4 --quality 80` |
| **merge-pdf** | Merge, split, extract, or delete PDF pages | `knife merge-pdf a.pdf b.pdf -o merged.pdf` |
| **fetch** | Download a URL as clean plain text or readable article | `knife fetch https://example.com -o page.txt` |
| **find-dup** | Detect duplicate files (size pre-filter + SHA-256) | `knife find-dup ./documents` |
| **img-info** | Read EXIF/GPS metadata or strip it for privacy | `knife img-info photo.jpg --strip` |
| **qr** | Generate QR codes (ASCII in terminal or PNG) | `knife qr "https://example.com" -o code.png` |
| **hash** | Hash strings or files (MD5/SHA/BLAKE2) with integrity check | `knife hash file.iso --algo sha256` |
| **password** | Generate secure passwords, passphrases, or UUIDs | `knife password --length 24` |
| **texts** | Transform, clean, analyze, redact, or spell-check text | `knife texts notes.txt --stats` |

---

## Features

- **100% Local Processing** — No cloud dependencies, no tracking, no rate limits. Everything runs on your machine.
- **Zero Context-Switching** — One unified CLI dispatches to all tools. No more hunting for browser converters.
- **Windows Native** — Built for PowerShell and Windows Terminal. Conda ensures system binaries (ffmpeg, pandoc) just work.
- **Rich Terminal Output** — Color-coded progress, success messages, and error feedback.
- **Batch Operations** — Many tools support processing multiple files in one command.
- **MIT Licensed** — Free to use, modify, and redistribute.

---

## Architecture

Swiss Knife follows a modular dispatcher pattern:

```
swiss_knife/ (installable package)
├── cli.py (CLI entry point — knife = "swiss_knife.cli:main")
├── mcp_server.py (MCP server — knife-mcp = "swiss_knife.mcp_server:main")
├── core/
│   ├── deps.py (centralized require() and require_binary() helpers)
│   ├── respuesta.py (--json output)
│   └── salida.py (overwrite protection)
├── gui/ (PySide6 app — knife-gui = "swiss_knife.gui.app:main")
└── tools/
    ├── transcribe.py
    ├── rembg_tool.py
    ├── encryption.py
    ├── transform.py
    ├── clip.py
    ├── compress.py
    ├── merge_pdf.py
    ├── fetch.py
    ├── find_dup.py
    ├── img_info.py
    ├── qr.py
    ├── hash.py
    ├── password.py
    └── texts.py
```

Each tool is a **standalone Python module** that:
- Exposes exactly one `run()` function as its CLI entry point
- Reads arguments via argparse from `sys.argv`
- Has no shared state with other tools
- Declares `DEPENDENCIAS` / `BINARIOS` constants at the top and uses `require()` / `require_binary()` from `swiss_knife.core.deps`

This design ensures tools are independent, testable, and easy to add or modify without affecting others.

---

## Development

### Setting Up a Development Environment

Follow the same steps as installation, but clone your fork instead:

```powershell
git clone https://github.com/maosuarez/swiss-knife.git
cd swiss-knife
conda create -n tools-env python=3.11
conda activate tools-env
conda install -c conda-forge ffmpeg pandoc
pip install -e .
```

### Adding a New Tool

See [CONTRIBUTING.md](CONTRIBUTING.md) for a detailed guide on adding new tools.

### Code Conventions

- **Visual Output**: Use Rich or ANSI escape codes for colored, styled terminal output (`yellow` for progress, `green` for success, `red` for error, `cyan` for info).
- **Optional Dependencies**: Declare `DEPENDENCIAS` / `BINARIOS` constants at the top and use `require()` / `require_binary()` from `swiss_knife.core.deps`.
- **Tool Isolation**: Tools should not depend on each other. Use only their own argparse and internal helpers.
- **No Shared State**: Avoid modifying global variables or creating ad-hoc shared `utils/` modules between tools.

For complete conventions, see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Roadmap

- **Cross-Platform Support** — Linux and macOS with fallbacks for system binaries (ffmpeg, pandoc).
- **Plugin System** — Allow users to register custom tools without modifying the core codebase.
- **Async/Parallel Processing** — Speed up batch operations by processing multiple files concurrently.
- **Configuration Files** — Support `.swissrc` or similar for tool defaults and presets.

---

## Contributing

We welcome contributions! Whether you want to:
- Add a new tool
- Improve an existing tool
- Fix a bug
- Improve documentation

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines, including setup instructions and the PR process.

---

## Security

If you discover a security vulnerability, please consult [SECURITY.md](SECURITY.md) for responsible disclosure.

---

## License

Swiss Knife is released under the [MIT License](LICENSE). You're free to use, modify, and distribute it, even commercially.

---

## Author

Created and maintained by [Mao Suárez](https://github.com/maosuarezbarrer).

---

## Acknowledgments

Swiss Knife builds on excellent open-source libraries:
- [Whisper](https://github.com/openai/whisper) for audio transcription
- [rembg](https://github.com/danielgatis/rembg) for background removal
- [Rich](https://github.com/Textualize/rich) for terminal styling
- [ffmpeg](https://ffmpeg.org/) for media processing
- And many others ([see requirements](pyproject.toml))

---

**Questions?** Open an [issue](https://github.com/maosuarez/swiss-knife/issues) or start a [discussion](https://github.com/maosuarez/swiss-knife/discussions).
