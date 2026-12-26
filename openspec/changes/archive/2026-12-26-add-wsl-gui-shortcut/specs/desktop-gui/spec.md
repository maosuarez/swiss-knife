## ADDED Requirements

### Requirement: Launch from the CLI
The `knife gui` command SHALL open the same window as `knife-gui`.

#### Scenario: Open the window
- **WHEN** user runs `knife gui`
- **THEN** system opens the desktop application

### Requirement: Application menu shortcut
On Linux and WSL, `knife gui --install` (or `knife gui install`) SHALL install a `.desktop` file and its icon in system folders, so that WSLg publishes the application in the Windows Start menu. The shortcut MUST run the Python environment and PATH that installed it.

#### Scenario: Install from WSL
- **WHEN** user runs `knife gui --install` inside WSL and authorizes sudo
- **THEN** system installs the shortcut and tells the user its name in the Start menu

#### Scenario: Unsupported platform
- **WHEN** user runs `knife gui --install` on native Windows
- **THEN** system points to the Windows installer and exits with code 1
