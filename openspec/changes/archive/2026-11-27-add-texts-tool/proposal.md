## Why

Users frequently need quick CLI text transformations, cleaning, statistics, redaction, entity extraction, and offline spell-checking without writing ad-hoc Python one-liners.

## What Changes

- Add new tool `swiss_knife/tools/texts.py` implementing text transformations, metrics/statistics, entity extraction, and optional local spell-checking
- Register `texts` in `swiss_knife/cli.py`
- Add `texts` optional dependency extra (`pyspellchecker>=0.8.0`) to `pyproject.toml`
- Add `openspec/specs/texts/spec.md`

## Capabilities

### New Capabilities

- `texts`: Text transformation, cleaning, redaction, statistical analysis, entity extraction, and local spell-checking

## Impact

- **New tool**: `swiss_knife/tools/texts.py`
- **CLI Registry**: `swiss_knife/cli.py`
- **Dependencies**: Optional `texts` extra in `pyproject.toml`
- **Specs**: New `openspec/specs/texts/spec.md`
