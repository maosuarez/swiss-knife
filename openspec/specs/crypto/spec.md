## Purpose

Implements classical cipher encryption, decryption, and cryptanalysis attacks, plus modern codec operations for educational and text processing purposes.

## Requirements

### Requirement: Classical cipher support
The system SHALL support the following classical ciphers: Caesar, Vigenere, Affine, Rail Fence, and Columnar.

#### Scenario: Caesar cipher encryption
- **WHEN** user runs `knife crypto "HELLO" --cipher caesar --mode encrypt --key 3`
- **THEN** system outputs the encrypted text `KHOOR`

#### Scenario: Vigenere cipher decryption
- **WHEN** user runs `knife crypto "KHVVS OXMTD" --cipher vigenere --mode decrypt --key "KEY"`
- **THEN** system outputs the decrypted plaintext

### Requirement: Cipher attack mode
The system SHOULD support brute-force or frequency analysis attacks on classical ciphers when mode is "attack".

#### Scenario: Caesar cipher attack
- **WHEN** user runs `knife crypto "KHOOR" --cipher caesar --mode attack`
- **THEN** system tries all 25 Caesar shifts and displays potential plaintexts

#### Scenario: Vigenere frequency analysis
- **WHEN** user runs `knife crypto "encrypted_text" --cipher vigenere --mode attack`
- **THEN** system attempts to identify the key length and recover the plaintext

### Requirement: Modern codec operations
The system SHALL support encoding and decoding with Base64, URL-encoding, HTML-encoding, and JWT operations.

#### Scenario: Base64 encoding
- **WHEN** user runs `knife crypto "hello" --cipher base64 --mode encrypt`
- **THEN** system outputs the base64-encoded text `aGVsbG8=`

#### Scenario: URL encoding
- **WHEN** user runs `knife crypto "hello world" --cipher url --mode encrypt`
- **THEN** system outputs `hello%20world`

#### Scenario: JWT operations
- **WHEN** user runs `knife crypto "{...}" --cipher jwt --mode decrypt --key "secret"`
- **THEN** system decodes and verifies the JWT token

### Requirement: Symmetric key requirement
For most ciphers (except attack mode), user MUST provide a key. For attack mode, key is optional.

#### Scenario: Missing key error
- **WHEN** user runs `knife crypto "text" --cipher vigenere --mode encrypt` without providing a key
- **THEN** system displays an error message requiring the --key parameter

### Requirement: Output format
The system SHALL output the result as plain text, suitable for piping or terminal display.

#### Scenario: Output suitable for piping
- **WHEN** user runs `knife crypto "hello" --cipher base64 --mode encrypt`
- **THEN** the output is clean text without extra formatting or colors in plain mode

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
