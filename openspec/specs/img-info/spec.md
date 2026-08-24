## Purpose

Reads and displays image metadata (EXIF, XMP, IPTC) or removes it for privacy protection.

## ADDED Requirements

### Requirement: Metadata reading
The system SHALL read and display all available metadata from image files including EXIF, XMP, and IPTC data.

#### Scenario: Read EXIF data
- **WHEN** user runs `knife img-info photo.jpg`
- **THEN** system displays all EXIF fields in a readable format (table or list)

#### Scenario: Camera details extracted
- **WHEN** user runs `knife img-info photo.jpg`
- **THEN** system displays camera model, ISO, aperture, shutter speed, GPS coordinates (if present)

### Requirement: Metadata stripping
The system SHALL remove all metadata from an image file when --strip flag is provided.

#### Scenario: Metadata stripped
- **WHEN** user runs `knife img-info photo.jpg --strip -o clean.jpg`
- **THEN** system outputs image without any EXIF/XMP/IPTC data

#### Scenario: In-place strip
- **WHEN** user runs `knife img-info photo.jpg --strip` without -o
- **THEN** system overwrites original file with stripped version

### Requirement: Supported formats
The system SHALL support common image formats: JPG, PNG, WEBP, TIFF, GIF, etc.

#### Scenario: Multiple formats supported
- **WHEN** user runs img-info on JPG, PNG, WEBP, TIFF files
- **THEN** all are processed correctly

### Requirement: GPS coordinate extraction
If GPS data is present in EXIF, the system SHALL extract and display it in readable format.

#### Scenario: GPS coordinates displayed
- **WHEN** user runs `knife img-info geotagged_photo.jpg`
- **THEN** system displays GPS latitude/longitude (e.g., "40.7128° N, 74.0060° W")

### Requirement: Batch metadata operations
The system SHOULD support processing multiple images in a directory.

#### Scenario: Batch strip metadata
- **WHEN** user runs `knife img-info ./photos --strip --batch`
- **THEN** system removes metadata from all images in directory

### Requirement: Privacy protection
The system SHALL provide clear warnings about metadata that may reveal sensitive information (location, device ID, etc.).

#### Scenario: Sensitive data warning
- **WHEN** image contains GPS coordinates or unique device ID
- **THEN** system displays warning about privacy implications
