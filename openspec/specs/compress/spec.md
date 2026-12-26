## Purpose

Reduces file size for images and videos with configurable quality settings and reporting of compression results.

## Requirements

### Requirement: Image compression
The system SHALL compress images using Pillow or oxipng, supporting common formats (JPEG, PNG, WEBP).

#### Scenario: Compress JPEG with quality setting
- **WHEN** user runs `knife compress photo.jpg --quality 80 -o compressed.jpg`
- **THEN** system reduces file size while maintaining specified quality level

#### Scenario: Lossless PNG compression
- **WHEN** user runs `knife compress image.png -o compressed.png`
- **THEN** system applies lossless compression (oxipng)

### Requirement: Video compression
The system SHALL re-encode videos using libx265 codec to reduce bitrate while maintaining reasonable quality.

#### Scenario: Compress video with quality setting
- **WHEN** user runs `knife compress video.mp4 --quality 85 -o compressed.mp4`
- **THEN** system re-encodes using H.265/HEVC codec

### Requirement: Before/after statistics
The system SHALL display file size comparison and compression ratio after operation completes.

#### Scenario: Statistics reported
- **WHEN** user compresses an image
- **THEN** system displays: original size, compressed size, and percentage reduction

### Requirement: Output file naming
When output path is not specified, system SHALL create output filename with _compressed suffix in same directory.

#### Scenario: Auto-generated output filename
- **WHEN** user runs `knife compress video.mp4` without -o flag
- **THEN** system creates `video_compressed.mp4` in same directory

### Requirement: Batch compression
The system SHOULD support compressing all files of a type in a directory.

#### Scenario: Batch image compression
- **WHEN** user runs `knife compress ./images --quality 75 --batch`
- **THEN** system compresses all images and saves each with _compressed suffix

### Requirement: Quality parameter bounds
Quality values MUST be within valid range (typically 1-100 for images, 1-51 for H.265 CRF).

#### Scenario: Invalid quality value error
- **WHEN** user runs `knife compress image.jpg --quality 150`
- **THEN** system displays an error indicating valid range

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
