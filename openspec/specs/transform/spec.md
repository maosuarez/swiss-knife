## Purpose

Converts files between multiple formats across media, documents, and structured data types in a single unified tool.

## ADDED Requirements

### Requirement: Audio and video format conversion
The system SHALL convert between common audio formats (MP3, WAV, FLAC, etc.) and video formats (MP4, MKV, AVI, etc.) using ffmpeg.

#### Scenario: Convert MP3 to WAV
- **WHEN** user runs `knife transform audio.mp3 --to wav -o output.wav`
- **THEN** system converts and outputs a WAV file

#### Scenario: Convert MP4 to MKV
- **WHEN** user runs `knife transform video.mp4 --to mkv -o output.mkv`
- **THEN** system converts video format

### Requirement: Document format conversion
The system SHALL convert between document formats: DOCX, PDF, PPTX, markdown, etc. using appropriate backends (Word COM, LibreOffice, Pandoc).

#### Scenario: DOCX to PDF conversion
- **WHEN** user runs `knife transform document.docx --to pdf -o output.pdf`
- **THEN** system converts using Word COM or LibreOffice

#### Scenario: Markdown to DOCX
- **WHEN** user runs `knife transform document.md --to docx -o output.docx`
- **THEN** system converts using Pandoc

### Requirement: Structured data format conversion
The system SHALL convert between JSON, YAML, TOML, and CSV formats, with proper parsing and formatting for each.

#### Scenario: JSON to YAML conversion
- **WHEN** user runs `knife transform data.json --to yaml -o data.yaml`
- **THEN** system outputs properly formatted YAML

#### Scenario: CSV to JSON conversion
- **WHEN** user runs `knife transform data.csv --to json -o data.json`
- **THEN** system outputs JSON with rows as objects

### Requirement: Batch conversion
The system SHOULD support converting all files of one type in a directory to another format.

#### Scenario: Batch audio conversion
- **WHEN** user runs `knife transform ./music/*.wav --to mp3 --batch`
- **THEN** system converts all WAV files to MP3 in the same directory

### Requirement: Backend selection
The system SHOULD allow users to explicitly choose a backend when multiple are available (e.g., --backend word vs --backend libreoffice for DOCX).

#### Scenario: Explicit backend selection
- **WHEN** user runs `knife transform document.docx --to pdf --backend libreoffice`
- **THEN** system uses LibreOffice instead of Word COM

### Requirement: Graceful fallback
When required dependencies or backends are unavailable, system SHALL display a clear error with installation instructions.

#### Scenario: Missing backend error
- **WHEN** user converts PPTX without LibreOffice installed
- **THEN** system displays error suggesting installation method
