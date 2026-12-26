## ADDED Requirements

### Requirement: Results are always smaller
The system MUST NOT save a compressed file that is not smaller than the original.

#### Scenario: Already optimized file
- **WHEN** compression yields a file of equal or greater size
- **THEN** system reports it, saves nothing, and exits with code 0

### Requirement: Video quality mapping
The system SHALL map quality 85 to CRF 28 and quality 100 to CRF 18 for H.265.

#### Scenario: Default quality
- **WHEN** user runs `knife compress video.mp4`
- **THEN** system encodes with CRF 28
