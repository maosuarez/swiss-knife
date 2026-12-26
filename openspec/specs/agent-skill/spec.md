# agent-skill Specification

## Purpose
Lets Claude Code run Swiss Knife through its command line.

## Requirements

### Requirement: Claude Code skill
The project SHALL provide a skill that lets Claude Code select and run the appropriate `knife` command.

#### Scenario: Generate a QR code
- **WHEN** user asks Claude Code for a QR code of a link
- **THEN** Claude runs `knife qr` with an output path and reports the saved file

#### Scenario: Output exists
- **WHEN** the command fails because the output exists
- **THEN** the skill instructs Claude to ask before using `--force`
