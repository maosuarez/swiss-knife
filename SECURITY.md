# Security Policy

**English** | [Español](SECURITY.es.md)

## Supported versions

Only the latest version on `main` receives security fixes. Update before reporting a problem.

## Report a vulnerability

**Don't open a public issue.** Use one of these channels:

- Email `maosuarezbarrer@gmail.com` with the subject `[SECURITY] Swiss Knife`.
- [GitHub's private report](https://github.com/maosuarez/swiss-knife/security), if it is available.

Include the affected tool and version, the steps to reproduce the problem, its impact, and a proposed fix if you have one.

We aim to:

- Acknowledge your report within 48 hours.
- Give you an initial assessment within 7 days.
- Fix confirmed critical vulnerabilities within 14 days.

Please keep the details private until a fix is published.

## What to report

**These are security issues:**

- Reading or writing files outside what the user requested, or outside `KNIFE_ALLOWED_DIRS` in the MCP server
- Running commands through a file name or argument
- Exposing passwords, keys, or personal data
- Sending data to the internet without saying so
- Unsafe handling of untrusted files
- A serious vulnerability in a dependency

**These belong in a [regular issue](https://github.com/maosuarez/swiss-knife/issues):** usability problems, slow performance, missing features, documentation errors, and the known weakness of classical ciphers.

## Known limitations

- **`crypto` doesn't protect secrets.** Classical ciphers are educational and Base64 is not encryption.
- **`crypto` doesn't verify JWT signatures.** It only shows their content.
- **`texts --redact` can miss data.** Review the result before sharing it.
- **`rembg` and `transcribe` download models** from third parties on first use.
- **`transcribe --engine google` sends audio to Google.** The default engine, Whisper, runs locally.
- **With Claude, whatever a tool returns leaves your computer.** See [MCP.md](MCP.md).

## Recommendations

- Keep Swiss Knife, ffmpeg, and the other components up to date.
- In the MCP server, allow only the folders you need.
- Be careful with files from unknown sources.
