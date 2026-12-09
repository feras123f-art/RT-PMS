[Setup]
AppId={{B1A91D18-55E2-4A68-8D9A-2C9F0A202026}
AppName=RT-PMS
AppVersion=1.0.0
AppPublisher=RT-PMS Academic Project
DefaultDirName={autopf}\RT-PMS
DefaultGroupName=RT-PMS
OutputDir=..\\installer-output
OutputBaseFilename=RT-PMS-Setup-1.0.0
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
UninstallDisplayIcon={app}\RT-PMS.exe

[Files]
Source: "..\dist\RT-PMS.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\RT-PMS"; Filename: "{app}\RT-PMS.exe"
Name: "{autodesktop}\RT-PMS"; Filename: "{app}\RT-PMS.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "إنشاء اختصار على سطح المكتب"; GroupDescription: "اختصارات إضافية:"

[Run]
Filename: "{app}\RT-PMS.exe"; Description: "تشغيل RT-PMS الآن"; Flags: nowait postinstall skipifsilent
