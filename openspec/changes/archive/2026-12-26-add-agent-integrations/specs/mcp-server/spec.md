## ADDED Requirements

### Requirement: Compress through MCP
The MCP server SHALL expose `knife_compress` and return the original size, final size, and output path.

#### Scenario: Compress an image
- **WHEN** client calls `knife_compress` with an image inside an allowed folder
- **THEN** system saves the compressed copy and returns both sizes

### Requirement: Allowed folders
File tools MUST only access paths inside the folders configured in `KNIFE_ALLOWED_DIRS`.

#### Scenario: Path outside allowed folders
- **WHEN** client passes a path that resolves outside the allowed folders
- **THEN** system returns an error without reading or writing the file

#### Scenario: Folders not configured
- **WHEN** `KNIFE_ALLOWED_DIRS` is not set and client calls a file tool
- **THEN** system returns an error that explains how to configure it

### Requirement: MCP overwrite protection
MCP functions that write files MUST refuse to overwrite an existing file unless `overwrite` is true.

#### Scenario: Output exists
- **WHEN** client requests an output path that already exists
- **THEN** system returns an error and leaves the file unchanged

### Requirement: Local transcription
`knife_transcribe` MUST process audio on the local machine with Whisper.

#### Scenario: Whisper is missing
- **WHEN** Whisper is not installed
- **THEN** system returns the install instructions and does not send audio to any service

## MODIFIED Requirements

### Requirement: MCP server entry point
The system MUST provide a knife-mcp command (defined in pyproject.toml as knife-mcp = "swiss_knife.mcp_server:main") that starts an MCP server over standard input and output, without opening a network port.

#### Scenario: MCP server starts successfully
- **WHEN** the MCP client launches `knife-mcp` via configuration
- **THEN** system exchanges MCP messages over stdin and stdout

#### Scenario: MCP server exposes tools
- **WHEN** an MCP client connects to the server
- **THEN** it can discover and call any of the exposed tools (see below list)

### Requirement: Exposed tools via MCP
The MCP server MUST expose the interactive and AI-useful tools: `transcribe` (`knife_transcribe`), `rembg` (`knife_rembg`), `crypto` (`knife_crypto`), `transform` (`knife_transform`), `clip` (`knife_clip_frame`, `knife_clip_trim`), `merge-pdf` (`knife_pdf_merge`, `knife_pdf_split`, `knife_pdf_extract`), `img-info` (`knife_img_info`), `qr` (`knife_qr`), `hash` (`knife_hash`), `password` (`knife_password`), `texts` (`knife_texts`), and `compress` (`knife_compress`). Tools `fetch` and `find-dup` remain CLI-only.

#### Scenario: Tool is available via MCP
- **WHEN** MCP client calls knife_qr with content "https://example.com"
- **THEN** system returns a QR code PNG as base64-encoded image data

#### Scenario: CLI-only tool is not exposed via MCP
- **WHEN** MCP client attempts to call knife_fetch or knife_find_dup
- **THEN** these tools are not listed in available tools and cannot be called

### Requirement: Tools excluded from MCP and their rationale
The server MUST NOT expose `fetch` or `find-dup`. fetch is CLI-only because it returns unpredictable volumes of scraped text better handled by native browser integration. find-dup is CLI-only because its terminal-oriented list output has no structured result the model needs to reason over.

#### Scenario: Rationale for exclusion is documented
- **WHEN** developer reviews this spec
- **THEN** they understand why each tool is or is not exposed
