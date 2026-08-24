## Purpose

Converts audio and video files into text transcripts with optional timestamps and speaker identification using local or cloud-based speech recognition.

## ADDED Requirements

### Requirement: Audio and video transcription
The system SHALL accept audio and video file paths and convert them to timestamped text transcripts.

#### Scenario: Transcribe audio file
- **WHEN** user runs `knife transcribe meeting.mp3`
- **THEN** system outputs a transcript with timestamps (e.g., `[00:00:05] Speaker A: Welcome`)

#### Scenario: Transcribe video file
- **WHEN** user runs `knife transcribe presentation.mp4`
- **THEN** system extracts audio and outputs a timestamped transcript

### Requirement: Speaker diarization (optional)
The system SHOULD attempt to identify and label different speakers when the --speaker-separation flag is provided or enabled by default.

#### Scenario: Speaker diarization enabled
- **WHEN** user runs `knife transcribe meeting.mp3 --speaker-separation`
- **THEN** system labels each speaker change (e.g., `[00:00:15] Speaker B:`)

### Requirement: Output format options
The system SHALL support multiple output formats: markdown (default), SRT (subtitle format), and JSON.

#### Scenario: Output as markdown
- **WHEN** user runs `knife transcribe audio.mp3`
- **THEN** system displays transcript in markdown format with timestamps and optional speaker labels

#### Scenario: Output as SRT
- **WHEN** user runs `knife transcribe audio.mp3 --format srt -o transcript.srt`
- **THEN** system saves transcript in SubRip subtitle format

### Requirement: Large file chunking
The system MUST split large audio files into chunks before transcription due to API or processing limits (e.g., Google Speech API ~60s per chunk).

#### Scenario: Large file is automatically chunked
- **WHEN** user transcribes a 30-minute audio file
- **THEN** system automatically splits it into manageable chunks and reassembles the transcript

### Requirement: Language detection and selection
The system SHALL auto-detect language by default and allow explicit language specification via --language flag.

#### Scenario: Language auto-detection
- **WHEN** user runs `knife transcribe speech.mp3` without specifying language
- **THEN** system auto-detects the spoken language and transcribes accordingly

#### Scenario: Explicit language selection
- **WHEN** user runs `knife transcribe discurso.mp3 --language es`
- **THEN** system transcribes assuming Spanish language

### Requirement: Internet requirement (Google Speech backend)
When using Google Speech API, the system requires internet connectivity. Local Whisper backend requires no internet.

#### Scenario: Transcription without internet (Whisper backend)
- **WHEN** Whisper backend is available and user runs transcribe
- **THEN** system processes locally without requiring internet
