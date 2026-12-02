; ScreenPusher 安装脚本
; 编译方式：ISCC.exe setup.iss
; 前置条件：main.py 已用 PyInstaller 打包为 dist/ScreenPusher.exe

#define MyAppName "ScreenPusher"
#define MyAppVersion "1.0.0.2"
#define MyAppPublisher "LiangMingJian"
#define MyAppExeName "ScreenPusher.exe"

[Setup]
; 应用标识（GUID，卸载/升级识别用）
AppId={{A1B2C3D4-E5F6-4A7B-8C9D-0E1F2A3B4C5D}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL=https://github.com/
; 安装模式可选：所有用户(admin) / 当前用户(lowest)，路径自动映射
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
UsePreviousPrivileges=no
; 输出配置
OutputDir=installer
OutputBaseFilename=ScreenPusher_Setup_{#MyAppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
SetupIconFile=resource\live.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
; 允许安装后不立即重启（驱动生效可能需要重启，由完成页提示）
AlwaysRestart=no

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Tasks]
Name: "startup"; Description: "开机自启动"; GroupDescription: "附加选项:"
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "附加选项:"

[Files]
; 主程序（PyInstaller 单文件产物）
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
; 内置依赖（ffmpeg / mediamtx / 驱动安装包）
Source: "library\*"; DestDir: "{app}\library"; Flags: ignoreversion recursesubdirs createallsubdirs
; 图标资源（程序运行时从 BASE_DIR/resource 加载）
Source: "resource\live.ico"; DestDir: "{app}\resource"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
; 自启动：HKA 自动跟随安装模式——所有用户模式写 HKLM，当前用户模式写 HKCU；卸载时自动清理
Root: HKA; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "{#MyAppName}"; ValueData: """{app}\{#MyAppExeName}"""; Flags: uninsdeletevalue; Tasks: startup

[Run]
; 静默安装虚拟设备驱动（Inno Setup 封装，支持 /VERYSILENT）
Filename: "{app}\library\screen-capture\Setup.Screen.Capturer.Recorder.v0.13.3.exe"; Parameters: "/VERYSILENT /NORESTART"; Flags: waituntilterminated; StatusMsg: "正在安装虚拟设备驱动，请稍候..."

[Messages]
FinishedHeadingLabel=安装完成
FinishedLabel=请重启计算机以使虚拟设备驱动生效，然后运行 ScreenPusher。
