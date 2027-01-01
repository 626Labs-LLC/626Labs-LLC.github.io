<#
Installs (or updates, or removes) the scheduled task that runs
start-rotation.ps1 at 12:00 UTC on the 1st of each month: 6:00 AM Central in
winter, 7:00 AM in summer.

The script is COPIED to %LOCALAPPDATA%\626labs\rotation-start, because this
checkout is often on a branch that doesn't have it. Re-run after changing it.

  install.ps1              install or update
  install.ps1 -Validate    ask Windows to check the task, install nothing
  install.ps1 -Uninstall   remove the task (the log and the copy stay)
#>
param([switch]$Validate, [switch]$Uninstall)

$ErrorActionPreference = 'Stop'
$taskName = '626Labs Theme Rotation Start'

if ($Uninstall) {
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
    Write-Output "Removed the task '$taskName'."
    exit 0
}

$dir = Join-Path $env:LOCALAPPDATA '626labs\rotation-start'
$target = Join-Path $dir 'start-rotation.ps1'
$pwsh = (Get-Command pwsh).Source
Get-Command gh | Out-Null
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$esc = { param($s) [Security.SecurityElement]::Escape($s) }

# StartBoundary ends in Z on purpose: the task follows UTC, so it moves with
# daylight saving instead of firing an hour early all summer.
# InteractiveToken: gh keeps its sign-in in the user's keyring, so the task
# runs only while Este is signed in (a locked or sleeping PC is fine).
$xml = @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Starts the 626labs.dev theme rotation on time. Source: 626labs-hub tools/rotation-start.</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>2027-02-01T12:00:00Z</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByMonth>
        <DaysOfMonth><Day>1</Day></DaysOfMonth>
        <Months><January/><February/><March/><April/><May/><June/><July/><August/><September/><October/><November/><December/></Months>
      </ScheduleByMonth>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <UserId>$(& $esc $user)</UserId>
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <WakeToRun>true</WakeToRun>
    <ExecutionTimeLimit>PT15M</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>$(& $esc $pwsh)</Command>
      <Arguments>$(& $esc "-NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$target`"")</Arguments>
    </Exec>
  </Actions>
</Task>
"@

if ($Validate) {
    $service = New-Object -ComObject Schedule.Service
    $service.Connect()
    # 1 = TASK_VALIDATE_ONLY, 3 = TASK_LOGON_INTERACTIVE_TOKEN
    $service.GetFolder('\').RegisterTask($taskName, $xml, 1, $null, $null, 3) | Out-Null
    Write-Output 'Windows accepts the task. Nothing was installed.'
    exit 0
}

New-Item -ItemType Directory -Force $dir | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'start-rotation.ps1') $target -Force
Register-ScheduledTask -TaskName $taskName -Xml $xml -Force | Out-Null
$next = (Get-ScheduledTaskInfo -TaskName $taskName).NextRunTime
Write-Output "Installed '$taskName'. Next run: $next (this PC's time)."
