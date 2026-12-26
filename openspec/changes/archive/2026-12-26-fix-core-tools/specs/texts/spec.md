## ADDED Requirements

### Requirement: Word counting rules
The system SHALL count whitespace-separated fragments that contain a letter or digit, treating contractions with straight or curly apostrophes, hyphenated compounds, and numbers as one word each.

#### Scenario: Curly apostrophe
- **WHEN** user counts `I don’t like it`
- **THEN** system reports 4 words

#### Scenario: Numbers count
- **WHEN** user counts `I bought 3 red apples`
- **THEN** system reports 5 words

### Requirement: Phone redaction precision
The system SHALL mask phone-shaped numbers and MUST leave dates, amounts, and year ranges unchanged.

#### Scenario: Amount is kept
- **WHEN** user redacts `300 123 4567 vale 1500000`
- **THEN** system outputs `[TEL] vale 1500000`
