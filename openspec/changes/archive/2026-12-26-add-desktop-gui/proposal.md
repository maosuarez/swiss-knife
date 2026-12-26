## Why

Remembering flags for 14 commands is the main barrier to daily use. An offline desktop window with large cards makes the frequent tools reachable without memorizing anything.

## What Changes

- Add `knife-gui`, a PySide6 application behind the optional `gui` extra
- Provide five main cards, in order: QR code, word count, text editing, Base64, and compress
- List the remaining tools as secondary cards that show their equivalent command
- Add a components page that shows what is installed, what is missing, and what each item is for
- Provide light and dark themes and a sidebar to switch tools
- Produce a Windows installer

## Non-goals

- Dedicated screens for the remaining tools and bundling Whisper or rembg

## Capabilities

### New Capabilities

- `desktop-gui`: Offline graphical interface over the existing tool logic

## Impact

- New package `swiss_knife/gui/`, `gui` extra, and `knife-gui` entry point
- The CLI and its core install are unaffected
- A Windows packaging job must be added to GitHub Actions, which the project conventions require the user to approve
