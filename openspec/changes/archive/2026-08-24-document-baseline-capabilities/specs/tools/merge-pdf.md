## Purpose

Combines, splits, and extracts pages from PDF files without losing quality or metadata integrity.

## ADDED Requirements

### Requirement: Merge multiple PDFs
The system SHALL combine multiple PDF files in specified order into a single output PDF.

#### Scenario: Merge two PDFs
- **WHEN** user runs `knife merge-pdf file1.pdf file2.pdf -o merged.pdf`
- **THEN** system combines both PDFs with file1 pages first, then file2 pages

#### Scenario: Merge many PDFs
- **WHEN** user runs `knife merge-pdf *.pdf -o combined.pdf`
- **THEN** system merges all PDFs in glob order

### Requirement: PDF splitting
The system SHALL split a PDF into multiple output files based on page ranges.

#### Scenario: Split PDF by page ranges
- **WHEN** user runs `knife merge-pdf input.pdf --split 1-5,7,10-15 -o output`
- **THEN** system creates separate PDFs for each range (output_1_5.pdf, output_7.pdf, output_10_15.pdf)

### Requirement: Page extraction
The system SHALL extract specified pages from a PDF and save as a new file.

#### Scenario: Extract specific pages
- **WHEN** user runs `knife merge-pdf input.pdf --extract 3,5,7-10 -o extracted.pdf`
- **THEN** system creates PDF containing only the specified pages

### Requirement: Page range syntax
Page ranges MUST support single pages (3), ranges (1-5), and combinations (1-3,5,7-10).

#### Scenario: Complex page range
- **WHEN** user runs `knife merge-pdf input.pdf --extract 1-2,4,6-10 -o output.pdf`
- **THEN** system correctly interprets and extracts each component

### Requirement: Result statistics
The system SHALL report page count and file sizes after operation completes.

#### Scenario: Statistics displayed
- **WHEN** user merges or splits PDFs
- **THEN** system displays output page count and file size

### Requirement: Metadata preservation
The system SHALL preserve PDF metadata (title, author, creation date) where applicable during merge/split operations.

#### Scenario: Metadata preserved after merge
- **WHEN** user merges two PDFs
- **THEN** metadata from the first PDF is retained in output
