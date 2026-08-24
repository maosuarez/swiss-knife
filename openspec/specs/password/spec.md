## Purpose

Generates cryptographically secure secrets including passwords, passphrases, and UUIDs for use in applications and security contexts.

## ADDED Requirements

### Requirement: Secure password generation
The system SHALL generate random passwords using the `secrets` module with configurable length and character sets.

#### Scenario: Generate default password
- **WHEN** user runs `knife password`
- **THEN** system outputs a random password (default: 16 characters with letters, digits, and symbols)

#### Scenario: Custom password length
- **WHEN** user runs `knife password --length 24`
- **THEN** system outputs a 24-character password

### Requirement: Character set options
The system SHOULD allow excluding or including specific character types (symbols, uppercase, lowercase, digits).

#### Scenario: Password without symbols
- **WHEN** user runs `knife password --no-symbols`
- **THEN** system generates password with only letters and digits

#### Scenario: Multiple passwords
- **WHEN** user runs `knife password --count 5`
- **THEN** system outputs 5 different passwords

### Requirement: Passphrase generation
The system SHALL support generating passphrases as sequences of random words separated by hyphens (diceware-style).

#### Scenario: Generate passphrase
- **WHEN** user runs `knife password --type passphrase`
- **THEN** system outputs something like "anchor-river-coffee-sunset" (4 words by default)

#### Scenario: Custom word count
- **WHEN** user runs `knife password --type passphrase --words 6`
- **THEN** system generates 6-word passphrase

### Requirement: UUID generation
The system SHALL generate UUIDs (Universally Unique Identifiers) when --type uuid is specified.

#### Scenario: Generate UUID
- **WHEN** user runs `knife password --type uuid`
- **THEN** system outputs a valid UUID v4

#### Scenario: Multiple UUIDs
- **WHEN** user runs `knife password --type uuid --count 3`
- **THEN** system outputs 3 unique UUIDs

### Requirement: Cryptographic security
All generated secrets MUST use cryptographically secure random sources (not predictable pseudorandom).

#### Scenario: Security guarantee
- **WHEN** user runs password generation tools
- **THEN** output uses `secrets` module or equivalent cryptographic RNG

### Requirement: No user input for randomness
The system MUST NOT require user interaction or mouse movements for entropy; it SHALL use system entropy sources.

#### Scenario: No interactive entropy gathering
- **WHEN** user runs password generation
- **THEN** no prompts for mouse movements or clicks; generation is immediate and automatic
