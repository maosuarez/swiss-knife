## Why

The tools used most often return wrong or unsafe results: word counts split `don’t` in two and skip numbers, Base64 output is mixed with status messages and failures exit with code 0, the default video quality can produce a larger file, and most tools silently overwrite existing files. These must be reliable before a GUI or an AI agent builds on them.

## What Changes

- Count words the way a word processor does (whitespace-separated, including numbers and contractions)
- Print only the result of `crypto` to stdout, send messages to stderr, and exit with code 1 on failure
- Recalibrate `compress` so quality 85 maps to CRF 28, and never save a result that is not smaller
- **BREAKING**: refuse to overwrite an existing output unless `--force` is given
- Keep dates, amounts, and year ranges intact in `texts --redact`

## Capabilities

### New Capabilities

- `output-safety`: Shared protection of output files

### Modified Capabilities

- `texts`: Word counting and phone redaction rules
- `crypto`: Output streams, exit codes, and Base64 tolerance
- `compress`: Quality mapping and larger-result handling

## Impact

- New module `swiss_knife/core/salida.py`; every tool that writes files gains `--force`
- Scripts that relied on silent overwriting or on the `✓ Resultado:` prefix must be updated
- MCP functions that call the tool logic inherit the fixes; those that write files directly are covered by `add-agent-integrations`
