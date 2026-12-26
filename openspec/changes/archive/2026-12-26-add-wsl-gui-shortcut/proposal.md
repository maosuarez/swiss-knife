## Why

Users who keep their tools inside WSL need to open the GUI from there and from the Windows Start menu.

## What Changes

- Add `knife gui`, equivalent to `knife-gui`
- Add `knife gui --install`, which creates the application menu shortcut on Linux and WSL
- Support WSL 2 in addition to native Windows

## Capabilities

### Modified Capabilities

- `desktop-gui`: launch from the CLI and application menu shortcut
- `project-conventions`: WSL 2 as a supported environment

## Impact

- New module `swiss_knife/gui/comando.py`, an application icon, and a `gui` entry in `TOOLS`
- `--install` needs sudo: WSLg ignores `~/.local/share/applications`
