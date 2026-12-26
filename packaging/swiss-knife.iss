; Inno Setup: instala para el usuario actual, sin permisos de administrador.
; Uso: iscc /DVersion=1.2.0 packaging\swiss-knife.iss

#ifndef Version
  #define Version "0.0.0"
#endif

[Setup]
AppId={{6E0B7B1C-2D55-4C1E-9B0E-5A1B7C3F4D21}
AppName=Swiss Knife
AppVersion={#Version}
AppPublisher=Mao Suárez
DefaultDirName={autopf}\Swiss Knife
DefaultGroupName=Swiss Knife
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=SwissKnife-{#Version}-setup
UninstallDisplayIcon={app}\knife-gui.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "escritorio"; Description: "Crear un acceso directo en el escritorio"

[Files]
Source: "..\dist\SwissKnife\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\Swiss Knife"; Filename: "{app}\knife-gui.exe"
Name: "{autodesktop}\Swiss Knife"; Filename: "{app}\knife-gui.exe"; Tasks: escritorio

[Run]
Filename: "{app}\knife-gui.exe"; Description: "Abrir Swiss Knife"; Flags: nowait postinstall skipifsilent
