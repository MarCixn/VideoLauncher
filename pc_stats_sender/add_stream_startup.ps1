$ws = New-Object -ComObject WScript.Shell
$startup = $ws.SpecialFolders('Startup')
$shortcut = $ws.CreateShortcut("$startup\Screen_Stream.lnk")
$shortcut.TargetPath = 'wscript.exe'
$shortcut.Arguments = '"C:\Users\MarCixn\VideoLauncher\pc_stats_sender\run_stream_hidden.vbs"'
$shortcut.WorkingDirectory = 'C:\Users\MarCixn\VideoLauncher\pc_stats_sender'
$shortcut.Description = 'Screen Stream for VideoLauncher'
$shortcut.Save()
Write-Host "Screen Stream dodany do autostartu!"
Write-Host "Lokalizacja: $startup\Screen_Stream.lnk"
