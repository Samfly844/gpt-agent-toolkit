# Telepítő (Windows): klónozás után egy parancs.
#   1) Python venv + függőségek (requirements.txt)
#   2) Agentek telepítése user-szintre ($env:USERPROFILE\.gpt-agent-toolkit\agents) — csak a
#      változott fájlok, backup-pal — és opcionálisan projekt-szintre
#   3) Szinkron-jelentés
# Használat: powershell -ExecutionPolicy Bypass -File scripts\install.ps1 [-Project <projekt-gyökér>] [-DryRun]
# Semmit nem töröl véglegesen: minden a .gpt-agent-toolkit\backup-<időbélyeg>\ alá kerül.
param([string]$Project = "", [switch]$DryRun)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$ToolkitHome = if ($env:GPT_AGENT_TOOLKIT_HOME) { $env:GPT_AGENT_TOOLKIT_HOME } else { Join-Path $env:USERPROFILE ".gpt-agent-toolkit" }
$Src = Join-Path $Root "agents"
$Dst = Join-Path $ToolkitHome "agents"
$Backup = Join-Path $ToolkitHome ("backup-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
$Drift = 0

Write-Host "== 1/3 Python venv + fuggosegek"
if ($DryRun) {
  Write-Host "[DRY] python -m venv $Root\.venv && pip install -r requirements.txt"
} else {
  python -m venv (Join-Path $Root ".venv")
  & (Join-Path $Root ".venv\Scripts\pip.exe") install --quiet -r (Join-Path $Root "requirements.txt")
  Write-Host "  venv kesz: $Root\.venv"
}

function Install-To([string]$TargetDir) {
  $new = 0; $upd = 0; $same = 0
  if (-not $DryRun) { New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null }
  Get-ChildItem "$Src\*.md" | ForEach-Object {
    $t = Join-Path $TargetDir $_.Name
    if (-not (Test-Path $t)) {
      if ($DryRun) { Write-Host "[DRY] másolás: $($_.Name)" } else { Copy-Item $_.FullName $t }
      $new++
    } elseif ((Get-FileHash $_.FullName).Hash -ne (Get-FileHash $t).Hash) {
      if ($DryRun) { Write-Host "[DRY] frissítés (backup-pal): $($_.Name)" }
      else {
        New-Item -ItemType Directory -Force -Path (Join-Path $Backup "agents") | Out-Null
        Copy-Item $t (Join-Path $Backup "agents\$($_.Name)")
        Copy-Item $_.FullName $t
      }
      $upd++
    } else { $same++ }
  }
  Write-Host "  $TargetDir — új: $new, frissítve: $upd (régi backupban), változatlan: $same"
}

Write-Host "== 2/3 Agentek telepítése user-szintre"
Install-To $Dst
if ($Project) {
  Write-Host "== 2b/3 Telepítés projekt-szintre: $Project\.gpt-agent-toolkit\agents"
  Install-To (Join-Path $Project ".gpt-agent-toolkit\agents")
}

Write-Host "== 3/3 Szinkron-ellenőrzés"
Get-ChildItem "$Src\*.md" | ForEach-Object {
  $t = Join-Path $Dst $_.Name
  if (-not (Test-Path $t)) { Write-Host "  HIÁNYZIK: $($_.Name)"; $Drift = 1 }
  elseif ((Get-FileHash $_.FullName).Hash -ne (Get-FileHash $t).Hash) { Write-Host "  DRIFT: $($_.Name)"; $Drift = 1 }
}
if ($Drift -eq 0) { Write-Host "OK: 0 drift" } else { Write-Host "DRIFT — átvezetés szükséges." }
Write-Host "Kész. Backup (ha keletkezett): $Backup"
Write-Host "Következő lépés: cp .env.example .env, töltsd ki az OPENAI_API_KEY-t és a MODEL_* értékeket (l. MODELS.md)."
exit $Drift
