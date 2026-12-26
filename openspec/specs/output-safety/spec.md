# output-safety Specification

## Purpose
Protects user files from being overwritten or replaced by tools that write output.

## Requirements

### Requirement: Existing files are preserved
Tools that write files MUST NOT overwrite an existing output unless the user passes `--force`.

#### Scenario: Output already exists
- **WHEN** user runs `knife qr "hola" -o qr.png` and `qr.png` exists
- **THEN** system prints an error mentioning `--force`, leaves the file unchanged, and exits with code 1

### Requirement: Input is never overwritten
Tools MUST reject an output path equal to an input path, even with `--force`.

#### Scenario: Output equals input
- **WHEN** user runs `knife compress foto.jpg -o foto.jpg --force`
- **THEN** system prints an error and leaves `foto.jpg` unchanged
