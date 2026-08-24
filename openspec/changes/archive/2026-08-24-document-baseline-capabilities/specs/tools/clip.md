## Purpose

Performs lossless trimming of audio and video files by timestamp without re-encoding, preserving original quality.

## ADDED Requirements

### Requirement: Timestamp format support
The system SHALL accept start and end times in multiple formats: HH:MM:SS, MM:SS, or integer seconds.

#### Scenario: Trim using HH:MM:SS format
- **WHEN** user runs `knife clip video.mp4 --start 00:30:00 --end 01:45:30 -o output.mp4`
- **THEN** system extracts the specified time range

#### Scenario: Trim using MM:SS format
- **WHEN** user runs `knife clip audio.mp3 --start 1:30 --end 3:45 -o output.mp3`
- **THEN** system correctly interprets times as minutes:seconds

#### Scenario: Trim using seconds
- **WHEN** user runs `knife clip video.mp4 --start 90 --end 150 -o output.mp4`
- **THEN** system interprets times as integer seconds

### Requirement: Lossless stream copy
The system MUST use ffmpeg stream copy (-c copy) to avoid re-encoding and preserve original quality.

#### Scenario: Output preserves original quality
- **WHEN** user clips a high-quality video file
- **THEN** output file has identical video/audio quality as input (only segment is copied)

### Requirement: Output file naming
When output path is not specified, system SHALL create output filename with _clip suffix in same directory as input.

#### Scenario: Auto-generated output filename
- **WHEN** user runs `knife clip video.mp4 --start 0:30 --end 1:45` without -o flag
- **THEN** system creates `video_clip.mp4` in the same directory

### Requirement: Audio and video support
The system SHALL work with both audio-only files (MP3, FLAC, etc.) and video files (MP4, MKV, etc.).

#### Scenario: Trim audio file
- **WHEN** user runs `knife clip podcast.mp3 --start 5:00 --end 10:30 -o segment.mp3`
- **THEN** system outputs audio segment

### Requirement: Duration information
The system SHALL report the duration of the resulting clip after trimming completes.

#### Scenario: Duration reported
- **WHEN** user clips a video file
- **THEN** system displays the output clip duration (e.g., "✓ Clipped: 1:15 (1 min 15 sec)")
