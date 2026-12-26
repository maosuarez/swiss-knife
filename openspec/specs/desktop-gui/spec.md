# desktop-gui Specification

## Purpose
Provides an offline desktop application over the existing tool logic, so frequent tasks do not require remembering commands.

## Requirements

### Requirement: Main cards
The home page SHALL show QR code, word count, text editing, Base64, and compress as main cards, with QR code first and largest.

#### Scenario: Open the QR tool
- **WHEN** user activates the QR card with mouse or keyboard
- **THEN** system opens the QR page with the text field focused

### Requirement: Offline operation
The main cards MUST work without an internet connection.

#### Scenario: No network
- **WHEN** the computer is offline and the user generates a QR code
- **THEN** system shows the code and can save it

### Requirement: Live QR preview
The QR page SHALL refresh the preview while the user types and warn about color combinations that readers may not recognize.

#### Scenario: Low contrast
- **WHEN** the selected colors have insufficient contrast
- **THEN** system shows a warning next to the preview

### Requirement: Component status
The system SHALL list each dependency with its purpose, whether it is installed, and how to install it.

#### Scenario: Missing component
- **WHEN** ffmpeg is not in PATH
- **THEN** the components page marks it as missing and offers its install command

### Requirement: Light and dark themes
The system SHALL start with the operating system theme and let the user switch between light and dark.

#### Scenario: Switch theme
- **WHEN** user activates the theme button in the sidebar
- **THEN** every page changes theme without losing the text already entered

### Requirement: Responsive compression
The compress page SHALL accept dropped files, keep the window responsive, allow cancelling, and never overwrite an existing file.

#### Scenario: Cancel a video
- **WHEN** user cancels while a video is being compressed
- **THEN** system stops ffmpeg, leaves no partial file, and confirms that nothing was saved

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
