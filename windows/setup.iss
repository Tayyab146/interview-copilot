[Setup]
AppId=InterviewCopilotDesktop
AppName=Interview Copilot
AppVersion=0.2.0
DefaultDirName={localappdata}\Programs\Interview Copilot
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputBaseFilename=InterviewCopilotSetup
Compression=lzma2
WizardStyle=modern
DisableProgramGroupPage=yes
InfoBeforeFile=install.txt
[Files]
Source: "..\desktop\app.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\desktop\audio_inputs.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\desktop\engine.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\desktop\voices.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\desktop\responses.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "prepare.cmd"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{userprograms}\Interview Copilot"; Filename: "{app}\.venv\Scripts\pythonw.exe"; Parameters: """{app}\app.py"""; WorkingDir: "{app}"
[Run]
Filename: "{app}\.venv\Scripts\pythonw.exe"; Parameters: """{app}\app.py"""; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent; Description: "Launch Interview Copilot"
[UninstallDelete]
Type: filesandordirs; Name: "{app}\.venv"
Type: filesandordirs; Name: "{app}\__pycache__"
[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var ResultCode: Integer;
begin
  if CurStep = ssPostInstall then begin
    WizardForm.StatusLabel.Caption := 'Installing Python dependencies. Keep the setup window open.';
    if not Exec(ExpandConstant('{cmd}'), '/D /C prepare.cmd', ExpandConstant('{app}'), SW_SHOW, ewWaitUntilTerminated, ResultCode) or (ResultCode <> 0) then
      RaiseException('Setup failed. Check your connection and Windows App Installer, then run setup again.');
  end;
end;
