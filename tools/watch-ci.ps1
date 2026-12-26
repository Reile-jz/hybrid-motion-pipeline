# watch-ci.ps1 - zero-token CI watcher for Motion Design renders.
# Ported from STICKNIMATION/watch-ci.ps1.
# Usage: powershell -ExecutionPolicy Bypass -File "tools\watch-ci.ps1" -RunId <id> -Project planova-launch
param(
    [Parameter(Mandatory = $true)]
    [string]$RunId,

    [Parameter(Mandatory = $true)]
    [string]$Project
)

$ErrorActionPreference = 'Continue'
$repoRoot = Split-Path -Parent $PSScriptRoot
if ($repoRoot) { Set-Location -LiteralPath $repoRoot }

New-Item -ItemType Directory -Force -Path "renders" | Out-Null
$outDir = "renders\$Project\run-$RunId"
$failFile = "renders\$Project-ci-fail.txt"
$failFileFull = Join-Path (Get-Location).Path $failFile
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Save-FailReport {
    param([string[]]$ReportLines)
    [System.IO.File]::WriteAllText($failFileFull, (($ReportLines -join [Environment]::NewLine) + [Environment]::NewLine), $utf8NoBom)
}

function Invoke-CiFail {
    param([string]$Reason)
    $failLines = @()
    try {
        $failLines = @(& gh run view $RunId --log-failed 2>&1 | ForEach-Object { $_.ToString() } | Select-Object -Last 80)
        if ($LASTEXITCODE -ne 0 -or $failLines.Count -eq 0) {
            $failLines = @(& gh run view $RunId 2>&1 | ForEach-Object { $_.ToString() } | Select-Object -Last 80)
        }
    } catch {
        $failLines = @("log capture error: " + $_.Exception.Message)
    }
    $text = @("CI_FAIL project=$Project run=$RunId", "reason: $Reason", "time: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')", "", "--- last 80 log lines ---") + $failLines
    Save-FailReport $text
    Write-Output ("CI_FAIL -> see " + $failFile)
    try { [Console]::Beep(300, 400) } catch { }
    exit 1
}

& gh run watch $RunId --exit-status
$watchExit = $LASTEXITCODE
if ($watchExit -ne 0) {
    Invoke-CiFail "gh run watch exited $watchExit"
}

$retryDelays = @(8, 15)
$dlOk = $false
$lastReason = ""
$mp4s = @()
$strips = @()

for ($attempt = 1; $attempt -le 3; $attempt++) {
    if ($attempt -gt 1) {
        Start-Sleep -Seconds $retryDelays[$attempt - 2]
        if (Test-Path -LiteralPath $outDir) {
            Get-ChildItem -LiteralPath $outDir -Recurse -File -Force -ErrorAction SilentlyContinue | Where-Object {
                $_.Length -eq 0 -or $_.Name -like '*.tmp' -or $_.Name -like '*.part' -or $_.Name -like '*.download'
            } | Remove-Item -Force -ErrorAction SilentlyContinue
        }
    }

    New-Item -ItemType Directory -Force -Path $outDir | Out-Null
    & gh run download $RunId -D $outDir
    $dlExit = $LASTEXITCODE

    $files = @(Get-ChildItem -LiteralPath $outDir -Recurse -File -ErrorAction SilentlyContinue)
    $mp4s = @($files | Where-Object { $_.Extension -eq '.mp4' -and $_.Length -gt 0 } | Sort-Object FullName)
    $strips = @($files | Where-Object { $_.Name -like '*qa-strip*.png' -and $_.Length -gt 0 } | Sort-Object FullName)

    if ($dlExit -eq 0 -and $mp4s.Count -ge 1 -and $strips.Count -ge 1) {
        $dlOk = $true
        break
    }
    $lastReason = "attempt $attempt/3: exit=$dlExit mp4=$($mp4s.Count) qa-strip=$($strips.Count)"
}

if (-not $dlOk) {
    Save-FailReport @("DOWNLOAD_FAIL (CI passed) project=$Project run=$RunId", "reason: $lastReason", "time: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')")
    Write-Output ("DOWNLOAD_FAIL (CI passed) -> see " + $failFile)
    try { [Console]::Beep(520, 250) } catch { }
    exit 1
}

Write-Output ("CI_OK -> " + $outDir)
foreach ($f in ($mp4s + $strips)) {
    $hash = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash
    Write-Output ("$($f.FullName) | $($f.Length) bytes | SHA256 $hash")
}
try { [Console]::Beep(880, 200) } catch { }
exit 0
