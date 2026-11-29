; Build with Inno Setup 6.2+ on Windows: ISCC.exe installers\windows\conteo-saraguro.iss
#define ProductName "Conteo Saraguro"
#define PayloadDir "conteo-saraguro-payload"

[Setup]
AppId={{9D5CFCDC-8036-41D9-8D40-137572BB7D1F}
AppName={#ProductName}
AppVersion=0.1.0
AppPublisher=Conteo
DefaultDirName={tmp}\{#PayloadDir}
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\..\dist
OutputBaseFilename=Conteo-Saraguro-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
Uninstallable=no

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Messages]
spanish.WelcomeLabel1=Instalador local de Conteo Saraguro
spanish.WelcomeLabel2=Requiere Docker Desktop en ejecución. Solo usa HTTP en 127.0.0.1.

[Files]
; Explicit runtime allowlist: never package arbitrary local or untracked files.
Source: "..\..\Dockerfile"; DestDir: "{tmp}\{#PayloadDir}"; Flags: ignoreversion
Source: "..\..\compose.yaml"; DestDir: "{tmp}\{#PayloadDir}"; Flags: ignoreversion
Source: "..\..\requirements.txt"; DestDir: "{tmp}\{#PayloadDir}"; Flags: ignoreversion
Source: "..\..\app.py"; DestDir: "{tmp}\{#PayloadDir}"; Flags: ignoreversion
Source: "..\..\catalog_page.py"; DestDir: "{tmp}\{#PayloadDir}"; Flags: ignoreversion
Source: "..\..\pilot-registration.html"; DestDir: "{tmp}\{#PayloadDir}"; Flags: ignoreversion
Source: "..\..\pilot-panel.html"; DestDir: "{tmp}\{#PayloadDir}"; Flags: ignoreversion
Source: "..\..\catalogs\*"; DestDir: "{tmp}\{#PayloadDir}\catalogs"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\..\fixtures\*"; DestDir: "{tmp}\{#PayloadDir}\fixtures"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\..\design\saraguro-actas\01-captura.html"; DestDir: "{tmp}\{#PayloadDir}\design\saraguro-actas"; Flags: ignoreversion
Source: "install.ps1"; DestDir: "{tmp}\{#PayloadDir}\installers\windows"; Flags: ignoreversion

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var
  ResultCode: Integer;
begin
  if CurStep = ssPostInstall then begin
    WizardForm.StatusLabel.Caption := 'Instalando Conteo Saraguro con Docker Desktop...';
    if not Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
      '-NoProfile -ExecutionPolicy Bypass -File "' + ExpandConstant('{tmp}\{#PayloadDir}\installers\windows\install.ps1') + '"',
      '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
      RaiseException('No se pudo iniciar el instalador de Conteo Saraguro.')
    else if ResultCode <> 0 then
      RaiseException(Format('La instalación de Conteo Saraguro falló (código %d).', [ResultCode]));
  end;
end;
