; Archivo de configuracion para Inno Setup Compiler
; Este script creara el programa "Setup_RestoAdmin.exe"

[Setup]
AppName=RestoAdmin
AppVersion=1.0
AppPublisher=Restaurante Josu
DefaultDirName={autopf}\RestoAdmin
DefaultGroupName=RestoAdmin
OutputDir=.\InstaladorFinal
OutputBaseFilename=Setup_RestoAdmin
Compression=lzma
SolidCompression=yes
SetupIconFile=compiler:SetupClassicIcon.ico
UninstallDisplayIcon={app}\RestoAdmin.exe

[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el Escritorio"; GroupDescription: "Accesos directos:"

[Files]
; IMPORTANT: Asegurate de correr 1_compilar_exe.bat ANTES de compilar esto, para que exista la carpeta "dist\RestoAdmin"
Source: "..\dist\RestoAdmin\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\RestoAdmin"; Filename: "{app}\RestoAdmin.exe"
Name: "{group}\Desinstalar RestoAdmin"; Filename: "{uninstallexe}"
Name: "{autodesktop}\RestoAdmin"; Filename: "{app}\RestoAdmin.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\RestoAdmin.exe"; Description: "Lanzar RestoAdmin ahora"; Flags: nowait postinstall skipifsilent
