# gpt-agent-toolkit watchdog telepitese Windows Task Scheduler-be.
# Hasznalat: powershell -ExecutionPolicy Bypass -File continuity\install_watchdog.ps1

$ErrorActionPreference = "Stop"
$toolkitRoot = Split-Path -Parent $PSScriptRoot
$python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $python) {
    Write-Error "Nem talalhato 'python' a PATH-on. Telepitsd a fuggosegeket eloszor (pip install -r requirements.txt)."
    exit 1
}

$watchdogScript = Join-Path $toolkitRoot "continuity\watchdog.py"
$taskName = "GptAgentToolkitWatchdog"
$action = "$python `"$watchdogScript`""

schtasks /Create /TN $taskName /SC MINUTE /MO 15 /F /TR $action

Write-Host "Telepitve: '$taskName' Task Scheduler feladat, 15 percenkent futtatja a watchdog.py-t."
Write-Host "Ellenorzes: schtasks /Query /TN $taskName"
Write-Host "Eltavolitas: schtasks /Delete /TN $taskName /F"
