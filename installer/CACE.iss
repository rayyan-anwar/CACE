; Copyright (c) 2026 Rayyan Anwar
; Unsigned Windows source installer. Requires Python 3.11 or 3.12 and the Python Launcher.
#define AppName "CACE"
#ifndef AppVersion
#define AppVersion "0.2.0-beta"
#endif
#ifndef AppOutputBaseFilename
#define AppOutputBaseFilename "CACE-Setup-0.2.0-beta-unsigned"
#endif

[Setup]
AppId={{8E5A7E2A-6D3B-4F35-9F72-0E2A7A6D6C31}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Rayyan Anwar
AppPublisherURL=https://rayyan-anwar.github.io/Portfolio/
AppSupportURL=https://github.com/rayyan-anwar/CACE/issues
AppUpdatesURL=https://github.com/rayyan-anwar/CACE/releases
DefaultDirName={localappdata}\Programs\CACE
DefaultGroupName=CACE
OutputDir=..\dist
OutputBaseFilename={#AppOutputBaseFilename}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64
SetupLogging=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\app.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\AUTHORSHIP.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\requirements-cpu.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\requirements-ai.txt"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "..\requirements-directml.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\docs\*"; DestDir: "{app}\docs"; Flags: ignoreversion recursesubdirs
Source: "..\setup_cace.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\run_cace.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\start_cace.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\start_cace_directml.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\ai_engine\*"; DestDir: "{app}\ai_engine"; Flags: ignoreversion recursesubdirs
Source: "..\benchmark\*"; DestDir: "{app}\benchmark"; Flags: ignoreversion recursesubdirs
Source: "..\core\*"; DestDir: "{app}\core"; Flags: ignoreversion recursesubdirs
Source: "..\cpu_engine\*"; DestDir: "{app}\cpu_engine"; Flags: ignoreversion recursesubdirs
Source: "..\cuda_engine\*"; DestDir: "{app}\cuda_engine"; Flags: ignoreversion recursesubdirs
Source: "..\dashboard\*"; DestDir: "{app}\dashboard"; Flags: ignoreversion recursesubdirs
Source: "..\directml_engine\*"; DestDir: "{app}\directml_engine"; Flags: ignoreversion recursesubdirs
Source: "..\monitoring\*"; DestDir: "{app}\monitoring"; Flags: ignoreversion recursesubdirs
Source: "..\reports\*"; DestDir: "{app}\reports"; Flags: ignoreversion recursesubdirs
Source: "..\web\*"; DestDir: "{app}\web"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{group}\CACE Setup"; Filename: "{app}\setup_cace.bat"; WorkingDir: "{app}"
Name: "{group}\CACE Dashboard"; Filename: "{app}\start_cace.bat"; WorkingDir: "{app}"
Name: "{group}\CACE DirectML GPU Dashboard"; Filename: "{app}\start_cace_directml.bat"; WorkingDir: "{app}"
Name: "{autodesktop}\CACE Dashboard"; Filename: "{app}\start_cace.bat"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\setup_cace.bat"; Description: "Install CACE Python dependencies"; WorkingDir: "{app}"; Flags: postinstall skipifsilent shellexec
