## MODIFIED Requirements

### Requirement: Windows and conda environment specifics
Swiss Knife MUST support Windows 11 native, the primary target, and Linux inside WSL 2. The reference setup is Python in a conda environment (tools-env). All system binaries (ffmpeg, pandoc, libreoffice) are installed in the conda environment, not globally.

#### Scenario: Tool references conda packages
- **WHEN** tool requires ffmpeg or pandoc
- **THEN** documentation and error messages reference conda installation (not global system paths)

#### Scenario: Python version
- **WHEN** developing or documenting Swiss Knife
- **THEN** all references are to Python 3.11 in the tools-env conda environment
