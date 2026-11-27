## Purpose

Provides text transformation, cleaning, extraction, statistical analysis, and local spell-checking for strings, files, or standard input.

## ADDED Requirements

### Requirement: Dual text, file, and stdin input
The system SHALL accept input as a file path (auto-detected if the path exists as a file), a direct text string, or standard input (`stdin` / `-`).

#### Scenario: Transform direct string
- **WHEN** user runs `knife texts "hola mundo" --up`
- **THEN** system outputs `HOLA MUNDO`

#### Scenario: Analyze file
- **WHEN** user runs `knife texts notes.txt --count`
- **THEN** system reads `notes.txt` as UTF-8 and displays word, character, sentence, and line counts

### Requirement: Text transformations
The system SHALL support case/slug conversions (`--up`, `--low`, `--title`, `--slug`), cleaning (`--clean`, `--no-accents`), line operations (`--dedup-lines`, `--sort-lines`, `--wrap N`), search-and-replace (`--replace OLD NEW` with optional `--regex`), and PII redaction (`--redact`).

#### Scenario: Slug generation
- **WHEN** user runs `knife texts "Mi Título con Acentos!" --slug`
- **THEN** system outputs `mi-titulo-con-acentos`

#### Scenario: PII redaction to file
- **WHEN** user runs `knife texts log.txt --redact -o clean.txt`
- **THEN** system masks URLs, email addresses, and phone numbers with `[URL]`, `[EMAIL]`, and `[TEL]` and writes the result to `clean.txt`

### Requirement: Text counts, statistics, and entity extraction
The system SHALL provide `--count` for quick metrics, `--stats` for detailed metrics (unique words, lexical richness, reading time, and top frequent words), and `--extract {emails,urls,numbers}` for unique entity extraction.

#### Scenario: Extended statistics
- **WHEN** user runs `knife texts essay.txt --stats`
- **THEN** system displays metrics table including reading time and top frequent non-stopword terms

### Requirement: Local spell-checking
The system SHALL support `--check` with `--lang {es,en}` (default `es`) using `pyspellchecker` resolved via `swiss_knife.core.deps.require()`.

#### Scenario: Missing pyspellchecker dependency
- **WHEN** user runs `knife texts notes.txt --check` without `pyspellchecker` installed
- **THEN** system displays installation instructions (`pip install pyspellchecker`) and exits with code 1
