## ADDED Requirements

### Requirement: JSON output
The `texts`, `crypto`, `compress`, and `qr` tools SHALL accept `--json` and print a single JSON object to stdout.

#### Scenario: Successful operation
- **WHEN** user runs `knife texts essay.txt --count --json`
- **THEN** stdout is a JSON object with `ok` set to true and the metrics under `data`

#### Scenario: Failed operation
- **WHEN** the operation fails
- **THEN** stdout is a JSON object with `ok` set to false and `error`, and the exit code is 1
