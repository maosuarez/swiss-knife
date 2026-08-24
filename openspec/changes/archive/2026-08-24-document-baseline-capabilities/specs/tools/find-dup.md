## Purpose

Identifies duplicate files within a directory tree by comparing file sizes and SHA-256 hashes.

## ADDED Requirements

### Requirement: Duplicate detection
The system SHALL scan a directory tree and identify files with identical content (same SHA-256 hash).

#### Scenario: Duplicates found
- **WHEN** user runs `knife find-dup ./documents`
- **THEN** system displays grouped lists of duplicate files with their paths and hash

#### Scenario: No duplicates
- **WHEN** user runs `knife find-dup ./unique_files`
- **THEN** system displays "No duplicates found"

### Requirement: Size pre-filtering
The system MUST use file size as a pre-filter before computing hashes to improve performance.

#### Scenario: Performance optimization
- **WHEN** scanning a large directory tree
- **THEN** system groups files by size first, then computes hashes only for same-size files

### Requirement: Recursive scanning
The system SHALL recursively scan all subdirectories in the specified path.

#### Scenario: Subdirectories scanned
- **WHEN** user runs `knife find-dup ./projects`
- **THEN** system finds duplicates in all nested subdirectories

### Requirement: Chunk-based hashing
The system SHOULD compute SHA-256 in chunks (e.g., 64KB at a time) to handle large files efficiently.

#### Scenario: Large file handling
- **WHEN** scanning directory containing gigabyte-size files
- **THEN** system computes hashes without loading entire file into memory

### Requirement: Output format
The system SHALL display duplicate groups as a list with file paths and their shared hash.

#### Scenario: Duplicate group output
- **WHEN** duplicates exist
- **THEN** system displays groups like: "Hash abc123...: [/path/file1, /path/file2]"

### Requirement: Terminal-oriented listing
The output is optimized for terminal display and is not structured for programmatic parsing.

#### Scenario: Terminal output is human-readable
- **WHEN** user views duplicate results
- **THEN** output is formatted for easy reading in terminal
