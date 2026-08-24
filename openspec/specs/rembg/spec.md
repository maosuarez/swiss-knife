## Purpose

Removes or replaces backgrounds in images using local AI-powered background detection, without requiring external services.

## ADDED Requirements

### Requirement: Background removal
The system SHALL accept an image file path and remove its background, producing a PNG with alpha channel transparency.

#### Scenario: Remove background from single image
- **WHEN** user runs `knife rembg photo.jpg -o photo_nobg.png`
- **THEN** system removes the background and saves a PNG with transparent areas

#### Scenario: Batch background removal
- **WHEN** user runs `knife rembg ./photos --batch`
- **THEN** system processes all images in the directory and saves each with suffix `_nobg.png`

### Requirement: Background application
The system SHOULD support replacing removed backgrounds with solid colors or custom background images.

#### Scenario: Apply solid color background
- **WHEN** user runs `knife rembg photo.jpg --bg-color "#ffffff" -o result.png`
- **THEN** system replaces transparency with the specified white background

### Requirement: Local AI model
The system SHALL use U2Net or similar local AI model for background detection. The model is downloaded on first use (~170 MB).

#### Scenario: Model downloaded on first use
- **WHEN** user runs rembg for the first time
- **THEN** system downloads the U2Net model automatically
- **AND** subsequent runs use the cached model

### Requirement: Supported image formats
The system SHALL support JPG, PNG, WEBP, and other common image formats as input. Output is always PNG to preserve alpha channel.

#### Scenario: Multiple input formats
- **WHEN** user processes WEBP, JPG, PNG files with rembg
- **THEN** all are accepted and processed correctly

### Requirement: No cloud services
The system SHALL NOT require internet connectivity or external cloud services for background removal. All processing is local.

#### Scenario: Processing without internet
- **WHEN** user runs rembg while offline
- **THEN** system processes the image locally without network requests
