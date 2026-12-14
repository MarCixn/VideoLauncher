# Add Audio EQ to Windows startup
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$vbsPath = Join-Path $scriptPath "run_eq_hidden.vbs"
$shortcutPath = "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\VideoLauncher_EQ.lnk"

# Create shortcut
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($shortcutPath)
$Shortcut.TargetPath = "wscript.exe"
$Shortcut.Arguments = "`"$vbsPath`""
$Shortcut.WorkingDirectory = $scriptPath
$Shortcut.Description = "VideoLauncher Audio Equalizer"
$Shortcut.Save()

Write-Host "EQ added to startup: $shortcutPath"
Write-Host "EQ will start automatically on next login."
