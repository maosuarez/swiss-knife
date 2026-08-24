## Purpose

Generates QR codes from text, URLs, or data with configurable visual styling and output formats.

## ADDED Requirements

### Requirement: QR code generation
The system SHALL encode text, URLs, or arbitrary data as a QR code.

#### Scenario: Encode URL as QR
- **WHEN** user runs `knife qr "https://example.com"`
- **THEN** system generates QR code from the URL

#### Scenario: Encode plain text
- **WHEN** user runs `knife qr "secret message"`
- **THEN** system generates QR code containing the text

### Requirement: ASCII terminal output (default)
Without --output flag, the system SHALL render QR code as ASCII art directly in the terminal.

#### Scenario: ASCII QR code in terminal
- **WHEN** user runs `knife qr "hello"`
- **THEN** system displays a text-based QR code using box-drawing or block characters

### Requirement: PNG file output
The system SHALL generate PNG image files when --output/-o flag is provided.

#### Scenario: Generate PNG QR code
- **WHEN** user runs `knife qr "https://example.com" -o qr.png`
- **THEN** system creates PNG file with QR code image

### Requirement: Color customization
The system SHALL allow foreground and background colors as hex codes or CSS color names.

#### Scenario: Custom colors
- **WHEN** user runs `knife qr "text" --fg-color "#003366" --bg-color "#ffffcc" -o qr.png`
- **THEN** system generates QR with custom colors

### Requirement: Error correction levels
The system SHALL support error correction levels: L (7%), M (15%), Q (25%), H (30%), with M as default.

#### Scenario: High error correction
- **WHEN** user runs `knife qr "data" --ecc H -o qr.png`
- **THEN** system generates QR code tolerant to 30% damage

### Requirement: Size/scale control
The system SHOULD support controlling QR code size or pixel scale for output.

#### Scenario: Scaled QR code
- **WHEN** user runs `knife qr "data" --size 10 -o large_qr.png`
- **THEN** system generates larger QR code image

### Requirement: Data capacity and encoding
The system SHALL automatically select appropriate encoding (numeric, alphanumeric, byte, kanji) based on input data.

#### Scenario: Automatic encoding
- **WHEN** user encodes different data types (URL, numbers, text, emoji)
- **THEN** system selects optimal encoding for each
