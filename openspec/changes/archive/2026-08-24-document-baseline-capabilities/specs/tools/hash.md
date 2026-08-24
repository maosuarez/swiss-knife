## Purpose

Computes cryptographic hashes of strings or files using various algorithms for integrity verification and deduplication.

## ADDED Requirements

### Requirement: String hashing
The system SHALL compute hashes of text strings passed directly as arguments.

#### Scenario: Hash a string
- **WHEN** user runs `knife hash "hello world"`
- **THEN** system outputs SHA-256 hash of the string

#### Scenario: Hash with specific algorithm
- **WHEN** user runs `knife hash "hello world" --algo md5`
- **THEN** system outputs MD5 hash

### Requirement: File hashing
The system SHALL compute hashes of files by reading them (with auto-detection based on whether input is a valid file path).

#### Scenario: Hash a file
- **WHEN** user runs `knife hash document.pdf --algo sha256`
- **THEN** system computes and displays SHA-256 hash of the file

#### Scenario: Large file hashing
- **WHEN** user runs `knife hash large_video.mp4`
- **THEN** system reads file in chunks to avoid memory overload

### Requirement: Multiple algorithms
The system SHALL support: MD5, SHA-1, SHA-256, SHA-512, BLAKE2b (with SHA-256 as default).

#### Scenario: MD5 hash
- **WHEN** user runs `knife hash file.txt --algo md5`
- **THEN** system outputs MD5 hash

#### Scenario: BLAKE2b hash
- **WHEN** user runs `knife hash file.iso --algo blake2b`
- **THEN** system outputs BLAKE2b hash

### Requirement: Compute all algorithms
The system SHOULD compute all available algorithm hashes in a single pass when --all flag is provided.

#### Scenario: All algorithms
- **WHEN** user runs `knife hash file.txt --all`
- **THEN** system displays MD5, SHA-1, SHA-256, SHA-512, and BLAKE2b hashes

### Requirement: Hash verification
The system SHOULD support --check flag to compare against a known hash value.

#### Scenario: Verify file integrity
- **WHEN** user runs `knife hash file.iso --algo sha256 --check 3a7bd3e2c...`
- **THEN** system compares and displays "✓ Match" or "✗ Mismatch"

### Requirement: Chunk-based reading
For files, the system MUST read in 64KB chunks to handle large files efficiently without loading into memory.

#### Scenario: Efficient large file processing
- **WHEN** user hashes a multi-gigabyte file
- **THEN** system processes without excessive memory consumption
