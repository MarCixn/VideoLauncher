# Setup Screen Stream as scheduled task with admin privileges
# This allows the script to enable/disable virtual display

$TaskName = "ScreenStreamServer"

# Remove existing task if any
Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue

# Create action - use full path to Python
$action = New-ScheduledTaskAction `
    -Execute "C:\Users\MarCixn\AppData\Local\Programs\Python\Python311\python.exe" `
    -Argument "`"C:\Users\MarCixn\VideoLauncher\pc_stats_sender\screen_stream.py`"" `
    -WorkingDirectory "C:\Users\MarCixn\VideoLauncher\pc_stats_sender"

# Trigger at logon
$trigger = New-ScheduledTaskTrigger -AtLogOn -User "MarCixn"

# Run with highest privileges (admin)
$principal = New-ScheduledTaskPrincipal -UserId "MarCixn" -RunLevel Highest

# Settings
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Hours 0)

# Register task
Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $action `
    -Trigger $trigger `
    -Principal $principal `
    -Settings $settings

Write-Host "Task '$TaskName' created successfully!"
Write-Host "The screen stream server will start at logon with admin privileges."
