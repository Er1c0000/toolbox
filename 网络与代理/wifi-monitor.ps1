# wifi-monitor.ps1 - 监测高频压测期间 Wi-Fi 是否掉线
# 用途: 判断「一测试就断网」是真的因果关系还是巧合
#
# 用法: powershell -ExecutionPolicy Bypass -File .\wifi-monitor.ps1
#       powershell -ExecutionPolicy Bypass -File .\wifi-monitor.ps1 -LoadSec 30 -IntervalMs 20

param(
    [string]$Target      = '10.29.0.1',   # 默认网关
    [string]$Adapter     = 'WLAN 3',
    [int]$BaselineSec    = 20,            # 阶段1: 静默基线
    [int]$LoadSec        = 20,            # 阶段2: 高频压测
    [int]$RecoverSec     = 20,            # 阶段3: 静默恢复
    [int]$IntervalMs     = 20             # 压测间隔 (20ms ≈ 50包/秒)
)

$ping = New-Object System.Net.NetworkInformation.Ping

function Get-AdapterStatus {
    $a = Get-NetAdapter -Name $Adapter -ErrorAction SilentlyContinue
    if ($null -eq $a) { return 'DISCONNECTED(网卡消失)' }
    if ($a.Status -ne 'Up') { return "DISCONNECTED($($a.Status))" }
    return '正常'
}

function Write-Sample {
    param([string]$Phase)
    $st = Get-AdapterStatus
    $reach = '通'
    try {
        $r = $ping.Send($Target, 1000)
        if ($r.Status -ne 'Success') { $reach = '**不通**' }
    } catch { $reach = '**异常**' }

    $flag = ''
    if ($st -notlike '正常*') { $flag = '   <<<<< 网卡掉线' }
    elseif ($reach -ne '通')  { $flag = '   <<<<< 网关不通' }

    Write-Host ("{0:HH:mm:ss}  [{1,-6}]  网卡={2,-20} 网关={3}{4}" -f (Get-Date), $Phase, $st, $reach, $flag)
}

Write-Host "=== 阶段1: 静默基线 ${BaselineSec}s (不发压测流量) ===" -ForegroundColor Cyan
$end = (Get-Date).AddSeconds($BaselineSec)
while ((Get-Date) -lt $end) { Write-Sample '基线'; Start-Sleep -Seconds 1 }

Write-Host "`n=== 阶段2: 高频压测 ${LoadSec}s (~$([int](1000/$IntervalMs)) 包/秒) ===" -ForegroundColor Yellow
$sent = 0; $ok = 0; $lostRun = 0; $maxRun = 0; $maxRunAt = $null
$end = (Get-Date).AddSeconds($LoadSec)
$nextSample = Get-Date
while ((Get-Date) -lt $end) {
    try { $r = $ping.Send($Target, 1000) } catch { $r = $null }
    $sent++
    if ($null -ne $r -and $r.Status -eq 'Success') {
        $ok++
        if ($lostRun -gt $maxRun) { $maxRun = $lostRun; $maxRunAt = Get-Date }
        $lostRun = 0
    } else { $lostRun++ }
    if ((Get-Date) -ge $nextSample) { Write-Sample '压测'; $nextSample = (Get-Date).AddSeconds(1) }
    Start-Sleep -Milliseconds $IntervalMs
}
if ($lostRun -gt $maxRun) { $maxRun = $lostRun; $maxRunAt = Get-Date }
Write-Host ("压测结果: {0}/{1} 成功, 丢包 {2:N1}%, 最长连续丢 {3} 个 (约 {4:N1} 秒)" -f `
    $ok, $sent, (100.0*($sent-$ok)/$sent), $maxRun, ($maxRun*$IntervalMs/1000.0)) -ForegroundColor Yellow

Write-Host "`n=== 阶段3: 静默恢复 ${RecoverSec}s ===" -ForegroundColor Cyan
$end = (Get-Date).AddSeconds($RecoverSec)
while ((Get-Date) -lt $end) { Write-Sample '恢复'; Start-Sleep -Seconds 1 }

Write-Host "`n判读: 若「网卡掉线」只出现在阶段2 -> 压测确实是诱因; 三个阶段都有 -> 与压测无关" -ForegroundColor DarkGray
