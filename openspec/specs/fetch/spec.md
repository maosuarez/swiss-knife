## Purpose

Downloads and extracts clean, readable text from web pages, stripping HTML markup and navigation elements.

## ADDED Requirements

### Requirement: URL download as plain text
The system SHALL fetch a URL and output its content as clean, readable plain text.

#### Scenario: Fetch simple web page
- **WHEN** user runs `knife fetch https://example.com -o page.txt`
- **THEN** system downloads the page and saves readable text (no HTML tags)

#### Scenario: Display to stdout
- **WHEN** user runs `knife fetch https://example.com`
- **THEN** system prints extracted text to terminal

### Requirement: Article extraction
The system SHALL use trafilatura or beautifulsoup4 to extract main article content, removing navigation, sidebars, and advertisements.

#### Scenario: Article content extracted
- **WHEN** user fetches a blog post or news article
- **THEN** system extracts the main content, excluding headers, sidebars, and ads

### Requirement: Charset handling
The system MUST correctly detect and decode page character encoding (UTF-8, Latin-1, etc.).

#### Scenario: Non-UTF-8 encoding handled
- **WHEN** user fetches a page with ISO-8859-1 encoding
- **THEN** system correctly decodes and outputs readable text

### Requirement: HTTP error handling
The system SHALL handle HTTP errors gracefully (404, 403, 500, etc.) with clear error messages.

#### Scenario: 404 error
- **WHEN** user fetches a non-existent URL
- **THEN** system displays "URL not found (404)" or similar message

#### Scenario: Network timeout
- **WHEN** user fetches a URL that times out
- **THEN** system displays timeout error with retry suggestion

### Requirement: Timeout protection
The system MUST timeout if page takes too long to load (typical: 10-30 seconds).

#### Scenario: Timeout occurs
- **WHEN** user fetches a very slow page
- **THEN** system times out and exits with error message

### Requirement: Output filtering
The system SHOULD allow filtering by keyword or line length to reduce noise (optional flags).

#### Scenario: Keyword filter
- **WHEN** user runs `knife fetch url --keyword "python"`
- **THEN** system outputs only lines containing the keyword
