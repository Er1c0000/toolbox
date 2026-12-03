# run-fix-elevated.ps1 - run wifi-fix.ps1 elevated and capture output to a log
# (ASCII-only on purpose: avoids any PowerShell 5.1 ANSI/UTF-8 decoding issues)
$log = Join-Path $PSScriptRoot '日志\wifi-fix.log'
Start-Transcript -Path $log -Force | Out-Null
try {
    & (Join-Path $PSScriptRoot 'wifi-fix.ps1')
} catch {
    Write-Host ("EXCEPTION: " + $_)
} finally {
    Stop-Transcript | Out-Null
}
