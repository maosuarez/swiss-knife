## Why

Swiss Knife's capabilities are currently documented in Spanish-language context files (context.md, MCP.md) and scattered across tool docstrings. This approach makes it difficult for external contributors to understand the system's contract, makes specifications ambiguous and informal, and creates a single point of failure if those files become out-of-sync with implementation. OpenSpec provides a formal, version-controlled specification framework that serves as the single source of truth for system behavior.

## What Changes

- Establish OpenSpec as the authoritative source for Swiss Knife's system behavior and capabilities
- Document every CLI tool and core subsystem (cli dispatcher, MCP server) with formal executable specs
- Migrate project-wide conventions (Windows/conda environment, Rich color standards, _require() pattern, tool registration sequence) into machine-readable format
- Reduce context.md to a historical pointer or delete it entirely to eliminate dual-source-of-truth maintenance burden

## Capabilities

### New Capabilities

- `cli-core`: CLI dispatcher pattern — TOOLS registry, command routing, dynamic module loading, --list/--version/--help behavior, unknown-tool error handling
- `mcp-server`: MCP (Model Context Protocol) server entry point; tools exposed over MCP vs. CLI-only; protocol contract and message format
- `transcribe`: Audio/video to text with timestamps and optional speaker diarization (supports local Whisper and Google Speech APIs)
- `rembg`: Background removal from images using local AI (U2Net) with batch operation support
- `crypto`: Encryption, decryption, and brute-force attacks using classical ciphers (Caesar, Vigenere, Affine, Rail Fence, Columnar) and modern codecs (Base64, URL-encoded, HTML-encoded, JWT)
- `transform`: Multi-format file conversion — audio, video, documents (PDF, DOCX, PPTX), and structured data (JSON, YAML, TOML, CSV) with batch support
- `clip`: Lossless audio/video trimming by time range using ffmpeg stream copy (HH:MM:SS, MM:SS, or seconds format)
- `compress`: Image and video compression with quality/codec options and before/after statistics
- `merge-pdf`: PDF manipulation — merge multiple PDFs, split by page ranges, extract specific pages
- `fetch`: URL content download as clean text using beautifulsoup4 or trafilatura for readable article extraction
- `find-dup`: Duplicate file detection using size pre-filter and SHA-256 hashing
- `img-info`: Image metadata reading and EXIF/XMP/IPTC stripping for privacy
- `qr`: QR code generation with configurable colors, error correction levels, and ASCII or PNG output
- `hash`: String and file hashing (MD5, SHA-1, SHA-256, BLAKE2) with optional integrity verification
- `password`: Secure password generation (configurable length), passphrase generation (random word sequences), and UUID generation

### Modified Capabilities

- `project-conventions`: New capability to formalize Windows/conda environment specifics, Rich color conventions, _require() optional-dependency pattern, tool registration sequence, and scope-control rules

## Impact

- **Specs**: 15 new capability specs covering every CLI tool and core subsystem
- **Documentation**: project-conventions spec will codify all existing conventions in machine-readable format
- **Migration**: context.md either reduced to a single-line pointer to openspec/specs or deleted; CLAUDE.md becomes a stub redirecting to AGENTS.md and openspec/specs
- **Agent Instructions**: AGENTS.md (new, English) becomes the canonical agent-facing instructions file
- **No code changes**: This documents existing behavior; no logic changes to cli.py or tool implementations
- **Open-source readiness**: Establishes formal spec-driven development as the project's methodology for future contributors
