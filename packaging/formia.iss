[Setup]
AppId={{C1BC71C9-07BE-4DB9-9B29-48471A96A7BF}
AppName=Formia
AppVerName=Formia
AppVersion=1.4.0
AppPublisher=Formia
DefaultDirName={localappdata}\Programs\Formia
DefaultGroupName=Formia
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=FormiaSetup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableWelcomePage=no
SetupIconFile=assets\formia.ico
WizardImageFile=assets\wizard.bmp
WizardSmallImageFile=assets\header.bmp
UninstallDisplayIcon={app}\Formia.exe
DisableProgramGroupPage=yes

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; Flags: unchecked

[Files]
Source: "..\dist\Formia\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Formia"; Filename: "{app}\Formia.exe"
Name: "{autodesktop}\Formia"; Filename: "{app}\Formia.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Formia.exe"; Description: "Abrir Formia"; Flags: nowait postinstall skipifsilent
