<#
Starts the monthly theme rotation on GitHub, once, from Este's PC.

GitHub starts this repo's scheduled jobs hours late (7 to 11 hours in late
December 2026), and sometimes not at all. A run started by hand or by this
script begins within seconds. rotate-theme.yml keeps its own schedule as the
backup.

Safe to run at any time. It starts a rotation only when BOTH are true:
  - it is 12:00 UTC on the 1st or later, so a countdown theme has reached zero
    in every time zone (the same rule as the cron in rotate-theme.yml)
  - rotate-theme.yml has no run of any kind since 00:00 UTC on the 1st (the
    same question theme-watchdog.yml asks)

Uses the gh CLI's own sign-in. Holds no token.
Log: %LOCALAPPDATA%\626labs\rotation-start\rotation-start.log

  start-rotation.ps1 -Check    say what it would do, and start nothing
#>
param(
    [switch]$Check,
    [string]$Repo = '626Labs-LLC/626Labs-LLC.github.io',
    [int]$Attempts = 10,
    [int]$WaitSeconds = 30
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$workflow = 'rotate-theme.yml'
$logDir = Join-Path $env:LOCALAPPDATA '626labs\rotation-start'
New-Item -ItemType Directory -Force $logDir | Out-Null

function Write-Log([string]$Message) {
    $line = '{0:yyyy-MM-dd HH:mm:ss}Z  {1}' -f [DateTime]::UtcNow, $Message
    Add-Content -Path (Join-Path $logDir 'rotation-start.log') -Value $line
    Write-Host $line  # never Write-Output: it would join Get-RunCount's return value
}

# Runs since the 1st, or $null when GitHub could not be asked.
function Get-RunCount([string]$Since) {
    $out = gh api -X GET "repos/$Repo/actions/workflows/$workflow/runs" `
        -f per_page=1 -f "created=>=$Since" --jq '.total_count' 2>&1
    if ($LASTEXITCODE -eq 0 -and "$out" -match '^\d+$') { return [int]"$out" }
    Write-Log "Could not read the runs: $out"
    return $null
}

$now = [DateTime]::UtcNow
$first = [DateTime]::new($now.Year, $now.Month, 1, 0, 0, 0, [DateTimeKind]::Utc)
if ($now -lt $first.AddHours(12)) {
    Write-Log 'Too early: the rotation is not due until 12:00 UTC on the 1st. Nothing started.'
    exit 0
}
$since = $first.ToString("yyyy-MM-dd'T'HH:mm:ss'Z'")

# The PC may have just woken up, so the network can take a moment. Each attempt
# asks again before it starts anything, so a start that GitHub accepted but
# reported badly is not sent twice.
$started = $false
for ($i = 1; $i -le $Attempts; $i++) {
    $count = Get-RunCount $since
    if ($null -ne $count) {
        if ($count -gt 0) {
            if ($started) { Write-Log 'Rotation started.' }
            else { Write-Log "Already has $count run(s) since $since. Nothing started." }
            exit 0
        }
        if ($Check) {
            Write-Log "Check only: no run since $since, so this would start the rotation."
            exit 0
        }
        if (-not $started) {
            $out = gh workflow run $workflow --repo $Repo --ref main 2>&1
            if ($LASTEXITCODE -eq 0) { $started = $true; Write-Log 'GitHub accepted the start.' }
            else { Write-Log "Start failed: $out" }
        }
    }
    if ($i -lt $Attempts) { Start-Sleep -Seconds $WaitSeconds }
}
Write-Log 'Gave up. GitHub''s own schedule and the watchdog are the backup.'
exit 1
