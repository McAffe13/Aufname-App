[Setup]
AppId={{8F3C1B7E-52A4-4E0B-9C1D-3A6E90D4B215}
AppName=Aufnahmeprogramm
AppVersion={#Version}
AppPublisher=McAffe13
DefaultDirName={localappdata}\Programs\Aufname-App
DefaultGroupName=Aufnahmeprogramm
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile={#Source}\LIZENZ-GPL.txt
OutputDir={#Output}
OutputBaseFilename=Aufname-App-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "de"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "Verknüpfung auf dem Desktop"

[Files]
Source: "{#Source}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{#Redist}"; DestDir: "{tmp}"; Flags: deleteafterinstall

[InstallDelete]
Type: filesandordirs; Name: "{userprograms}\Aufname-App"
Type: files; Name: "{userdesktop}\Aufname-App.lnk"

[Icons]
Name: "{group}\Aufnahmeprogramm"; Filename: "{app}\bin\64bit\obs64.exe"; WorkingDir: "{app}\bin\64bit"
Name: "{userdesktop}\Aufnahmeprogramm"; Filename: "{app}\bin\64bit\obs64.exe"; WorkingDir: "{app}\bin\64bit"; Tasks: desktopicon

[Run]
; Microsoft-Laufzeit, nur wenn sie fehlt oder zu alt ist (fragt nach Admin-Rechten)
Filename: "{tmp}\vc_redist.x64.exe"; Parameters: "/install /quiet /norestart"; Verb: runas; Flags: shellexec waituntilterminated; Check: NeedsRuntime; StatusMsg: "Microsoft-Laufzeit wird installiert ..."
Filename: "{app}\bin\64bit\obs64.exe"; WorkingDir: "{app}\bin\64bit"; Description: "Aufnahmeprogramm starten"; Flags: nowait postinstall skipifsilent

[Code]
function NeedsRuntime: Boolean;
var
  Minor: Cardinal;
begin
  Result := not RegQueryDWordValue(HKLM64, 'SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64', 'Minor', Minor) or (Minor < 44);
end;
