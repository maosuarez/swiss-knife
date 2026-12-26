## ADDED Requirements

### Requirement: Clean result stream
The system SHALL write only the result to stdout and all messages to stderr.

#### Scenario: Piped Base64
- **WHEN** user runs `knife crypto "hola" --option base64:enc` with stdout piped
- **THEN** stdout contains only `aG9sYQ==`

### Requirement: Failures are detectable
The system MUST exit with code 1 when the option or input is invalid.

#### Scenario: Invalid Base64
- **WHEN** user runs `knife crypto "%%%" --option base64:dec`
- **THEN** system prints an error to stderr and exits with code 1
