## Decisions

- **Refuse instead of auto-numbering**: a predictable output path matters for scripts and agents. `--force` is explicit.
- **The input is never a valid output**, even with `--force`.
- **Compress through a temporary file** next to the target, renamed only when it is smaller than the original.
- **Words are whitespace/em-dash separated fragments** containing at least one letter or digit. Hyphenated compounds count as one.
- **Bare digit runs under 10 digits are not phones**. This stops dates and amounts from being masked, at the cost of missing short local numbers written without separators.
- **Classical ciphers only shift A-Z**; `ñ` and accented letters pass through unchanged so decryption is lossless.
