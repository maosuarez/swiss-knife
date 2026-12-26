# cli-core Specification

## Purpose
Provides a unified CLI entry point that discovers and dispatches to independent tool modules, enabling a modular architecture where tools are registered dynamically without modifying the dispatcher logic.

## Requirements

### Requirement: CLI entry point and tool registry
The Swiss Knife CLI MUST read a static registry of available tools (TOOLS dict in cli.py) where each entry maps a tool name to its module path and short description.

#### Scenario: List all registered tools
- **WHEN** user runs `knife --list` or `knife` with no arguments
- **THEN** system displays a formatted list of all registered tools with their descriptions

#### Scenario: Display version
- **WHEN** user runs `knife --version` or `knife -v`
- **THEN** system displays the current version derived from package __version__

### Requirement: Dynamic module loading
The CLI dispatcher MUST dynamically load tool modules by path at invocation time and call their run() function without pre-importing them.

#### Scenario: Tool module not found
- **WHEN** user requests a tool that is not registered in TOOLS
- **THEN** system displays an error message and directs user to run `knife --list`
- **AND** system exits with code 1

#### Scenario: Tool module lacks run() function
- **WHEN** a loaded tool module does not expose a run() function
- **THEN** system displays an error message and exits with code 1

### Requirement: Arguments delegation contract
Each tool owns its own argparse instance. The dispatcher MUST replace sys.argv[0] with a tool-specific string (e.g., "knife toolname") and pass control to the tool's run() function, which then parses sys.argv[1:] independently.

#### Scenario: Tool receives its arguments
- **WHEN** user runs `knife mytool --option value arg1`
- **THEN** tool's run() function receives sys.argv as `["knife mytool", "--option", "value", "arg1"]`

#### Scenario: Tool receives help request
- **WHEN** user runs `knife mytool --help`
- **THEN** tool's argparse displays its docstring and argument definitions
- **AND** system does not intercept the help output

### Requirement: No shared state between tools
Tools MUST NOT import or depend on each other. Each tool is independently executable and does not share mutable global state. Shared stateless core infrastructure (such as `swiss_knife.core.deps`) MAY be imported by tools for cross-cutting dependency checks.

#### Scenario: Tool isolation
- **WHEN** two different tools are invoked in sequence
- **THEN** each tool runs with no persistent global state from the previous invocation

### Requirement: Character encoding for Windows compatibility
The system MUST ensure stdout and stderr use UTF-8 encoding on Windows to support box-drawing characters and emoji in visual output.

#### Scenario: UTF-8 output on Windows
- **WHEN** a tool prints box-drawing or emoji characters (e.g., in a banner)
- **THEN** the output is correctly rendered instead of garbled or replaced with replacement characters

### Requirement: JSON output
The `texts`, `crypto`, `compress`, and `qr` tools SHALL accept `--json` and print a single JSON object to stdout.

#### Scenario: Successful operation
- **WHEN** user runs `knife texts essay.txt --count --json`
- **THEN** stdout is a JSON object with `ok` set to true and the metrics under `data`

#### Scenario: Failed operation
- **WHEN** the operation fails
- **THEN** stdout is a JSON object with `ok` set to false and `error`, and the exit code is 1
