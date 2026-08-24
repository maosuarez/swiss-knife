# mcp-server Specification

## Purpose
Exposes a subset of Swiss Knife tools as callable functions for AI models via the Model Context Protocol, enabling integration with Claude Desktop, Claude Code, Cursor, and other MCP-compatible clients.

## Requirements

### Requirement: MCP server entry point
The system MUST provide a knife-mcp command (defined in pyproject.toml as knife-mcp = "swiss_knife.mcp_server:main") that starts an MCP server on a local socket.

#### Scenario: MCP server starts successfully
- **WHEN** user runs `knife-mcp` or the MCP client launches it via configuration
- **THEN** system starts listening on a local socket for MCP calls

#### Scenario: MCP server exposes tools
- **WHEN** an MCP client connects to the server
- **THEN** it can discover and call any of the exposed tools (see below list)

### Requirement: Exposed tools via MCP
Only 8 tools are exposed over MCP; 5 remain CLI-only. Exposed tools are: transcribe, rembg, crypto, transform, clip, merge-pdf, img-info, qr.

#### Scenario: Tool is available via MCP
- **WHEN** MCP client calls knife_qr with content "https://example.com"
- **THEN** system returns a QR code PNG as base64-encoded image data

#### Scenario: CLI-only tool is not exposed via MCP
- **WHEN** MCP client attempts to call knife_fetch, knife_find_dup, or knife_compress
- **THEN** these tools are not listed in available tools and cannot be called

### Requirement: MCP output format
Each MCP tool returns a list of content blocks. Each block has a type (text, image, etc.) and type-specific fields. Text blocks support Markdown; image blocks contain base64-encoded binary data and a MIME type.

#### Scenario: QR tool returns text and image
- **WHEN** MCP client calls knife_qr
- **THEN** system returns a list with two blocks: a text block describing the QR code and an image block with the PNG as base64

#### Scenario: Transcribe tool returns markdown text
- **WHEN** MCP client calls knife_transcribe
- **THEN** system returns a text block containing a markdown-formatted transcript with timestamps

### Requirement: Tools excluded from MCP and their rationale
fetch is CLI-only because it returns unpredictable volumes of scraped text better handled by native browser integration. find-dup is CLI-only because its terminal-oriented list output has no structured result the model needs to reason over. compress is CLI-only because it is a batch operation without a meaningful result for the model to reason about.

#### Scenario: Rationale for exclusion is documented
- **WHEN** developer reviews MCP.md or this spec
- **THEN** they understand why each tool is or is not exposed

### Requirement: File path handling
Tools that operate on files accept file_path parameters as strings representing absolute paths on the local machine where the MCP server is running.

#### Scenario: Tool accesses file by path
- **WHEN** MCP client passes a valid file path to knife_img_info
- **THEN** system reads the file and returns metadata
- **AND** system does not access files outside the specified path (no directory traversal)

### Requirement: No arbitrary command execution
The MCP server MUST NOT expose a general shell executor or allow running arbitrary commands. Tools only expose their specific, designed-in functionality.

#### Scenario: MCP client cannot execute arbitrary commands
- **WHEN** MCP client attempts to call a function not explicitly defined as a tool
- **THEN** system rejects the call
