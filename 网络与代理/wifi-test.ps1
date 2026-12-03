# wifi-test.ps1 — 网络丢包/抖动诊断（不需要管理员权限）
#
# 用法：
#   powershell -ExecutionPolicy Bypass -File .\wifi-test.ps1
#   powershell -ExecutionPolicy Bypass -File .\wifi-test.ps1 -Targets 10.29.0.1,223.5.5.5 -Count 1000
#
# 判读方法：
#   第1跳(网关)丢包 ≈ 公网目标丢包  -> 问题在本地链路(网卡/AP)，与加速器和游戏服务器无关
#   只有公网目标丢包               -> 问题在运营商/国际出口
#   maxConsecLoss 大(连续丢很多)   -> 拥塞/漫游切换
#   maxConsecLoss 小但丢包率高     -> 空口重传耗尽或链路质量差

param(
    # 逗号/空格分隔。注意: 用 -File 调用脚本时数组实参会变成单个字符串,
    # 所以这里按字符串接收再拆分, 这样 -File 和交互式调用都能工作。
    # 留空 = 自动探测当前默认网关 + 阿里DNS, 切换网络后无需改参数。
    [string]$Targets = '',
    [int]$Count = 1000,
    [int]$IntervalMs = 20,
    [int]$PayloadBytes = 32
)

if (-not $Targets) {
    $gw = (Get-NetIPConfiguration -ErrorAction SilentlyContinue |
           Where-Object { $_.IPv4DefaultGateway -ne $null } |
           Select-Object -First 1).IPv4DefaultGateway.NextHop
    $Targets = if ($gw) { "$gw,223.5.5.5" } else { '223.5.5.5' }
    Write-Host "自动探测到网关: $(if ($gw) { $gw } else { '无' })" -ForegroundColor DarkGray
}

$targetList = @($Targets -split '[,;\s]+' | Where-Object { $_ })
$ping = New-Object System.Net.NetworkInformation.Ping

foreach ($target in $targetList) {
    $ok = 0; $fail = 0; $run = 0; $maxrun = 0; $runs = 0
    $rtts = New-Object System.Collections.Generic.List[double]

    for ($i = 0; $i -lt $Count; $i++) {
        try { $r = $ping.Send($target, 1000, ([byte[]]::new($PayloadBytes))) } catch { $r = $null }
        if ($null -ne $r -and $r.Status -eq [System.Net.NetworkInformation.IPStatus]::Success) {
            $ok++; $rtts.Add($r.RoundtripTime)
            if ($run -gt 0) { $runs++; if ($run -gt $maxrun) { $maxrun = $run } }
            $run = 0
        } else { $fail++; $run++ }
        Start-Sleep -Milliseconds $IntervalMs
    }
    if ($run -gt 0) { $runs++; if ($run -gt $maxrun) { $maxrun = $run } }

    Write-Host ("`n[{0}]  载荷={1}B  {2}包 @ {3}ms间隔" -f $target, $PayloadBytes, $Count, $IntervalMs) -ForegroundColor Cyan
    $lossPct = 100.0 * $fail / $Count
    $color = if ($lossPct -lt 1) { 'Green' } elseif ($lossPct -lt 3) { 'Yellow' } else { 'Red' }
    Write-Host ("  丢包: {0}/{1} = {2:N1}%   丢包段数={3}  最长连续丢包={4}" -f $fail, $Count, $lossPct, $runs, $maxrun) -ForegroundColor $color

    $sorted = @($rtts | Sort-Object); $n = $sorted.Count
    if ($n -gt 0) {
        $avg = ($rtts | Measure-Object -Average).Average
        # 注意: [int] 是四舍五入而非截断, 必须钳制上界否则小样本会越界
        $i50 = [Math]::Min([int]($n*0.50), $n-1)
        $i95 = [Math]::Min([int]($n*0.95), $n-1)
        $i99 = [Math]::Min([int]($n*0.99), $n-1)
        Write-Host ("  RTT:  最低={0}ms  平均={1:N1}ms  中位={2}ms  p95={3}ms  p99={4}ms  最高={5}ms" -f `
            $sorted[0], $avg, $sorted[$i50], $sorted[$i95], $sorted[$i99], $sorted[$n-1])
        $b = @{'<=5'=0;'6-10'=0;'11-20'=0;'21-40'=0;'41-80'=0;'>80'=0}
        foreach ($v in $rtts) {
            if ($v -le 5) { $b['<=5']++ } elseif ($v -le 10) { $b['6-10']++ } elseif ($v -le 20) { $b['11-20']++ }
            elseif ($v -le 40) { $b['21-40']++ } elseif ($v -le 80) { $b['41-80']++ } else { $b['>80']++ }
        }
        $line = foreach ($k in @('<=5','6-10','11-20','21-40','41-80','>80')) { "$k ms: $($b[$k])" }
        Write-Host ("  分布: " + ($line -join ' | '))
    }
}
Write-Host ""
