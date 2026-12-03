# wifi-fix.ps1 — 优化 Intel AX200 网卡设置，减少可避免的丢包
# 需要管理员权限运行。修改会短暂断开 Wi-Fi（几秒），属正常现象。
#
# 用法：右键「以管理员身份运行 PowerShell」，然后执行
#   cd C:\Users\Er1c\Desktop\test\网络与代理
#   powershell -ExecutionPolicy Bypass -File .\wifi-fix.ps1

$ErrorActionPreference = 'Stop'
$adapter = 'WLAN 3'

# --- 权限检查 ---
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
           ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[X] 需要管理员权限。请右键 PowerShell -> 以管理员身份运行，再执行本脚本。" -ForegroundColor Red
    exit 1
}

Write-Host "=== 修改前 ===" -ForegroundColor Cyan
Get-NetAdapterAdvancedProperty -Name $adapter |
    Where-Object { $_.RegistryKeyword -in @('MIMOPowerSaveMode','*PacketCoalescing','RoamAggressiveness','RoamingPreferredBandType','uAPSDSupport') } |
    Select-Object DisplayName, DisplayValue | Format-Table -AutoSize

# --- 逐项设置（不支持的项跳过，不中断）---
# 值映射来自 Get-NetAdapterAdvancedProperty 的 ValidRegistryValues，非猜测值
$settings = @(
    @{ k = '*PacketCoalescing';         v = 0; desc = '数据包合并 -> 已禁用（缓冲溢出会直接丢包）' },
    @{ k = 'MIMOPowerSaveMode';         v = 3; desc = 'MIMO 节能 -> 无 SMPS（禁止关闭射频链路）' },
    @{ k = 'RoamAggressiveness';        v = 0; desc = '漫游主动性 -> 最低（校园网同名 AP 多，减少切换丢包）' },
    @{ k = 'RoamingPreferredBandType';  v = 2; desc = '首选频带 -> 5GHz' }
)

foreach ($s in $settings) {
    try {
        Set-NetAdapterAdvancedProperty -Name $adapter -RegistryKeyword $s.k -RegistryValue $s.v -ErrorAction Stop
        Write-Host ("[OK]   " + $s.desc) -ForegroundColor Green
    } catch {
        Write-Host ("[跳过] " + $s.k + " : " + $_.Exception.Message) -ForegroundColor Yellow
    }
}

Start-Sleep -Seconds 6   # 等网卡重新关联

Write-Host "`n=== 修改后 ===" -ForegroundColor Cyan
Get-NetAdapterAdvancedProperty -Name $adapter |
    Where-Object { $_.RegistryKeyword -in @('MIMOPowerSaveMode','*PacketCoalescing','RoamAggressiveness','RoamingPreferredBandType','uAPSDSupport') } |
    Select-Object DisplayName, DisplayValue | Format-Table -AutoSize

# --- 电源计划：电池模式下网卡会降级省电（当前 DC=中等节能）---
Write-Host "提示：当前用电池时无线网卡为「中等节能」。笔记本请插电游戏，或执行：" -ForegroundColor Yellow
Write-Host "  powercfg /setdcvalueindex SCHEME_CURRENT 19cbb8fa-5279-450e-9fac-8a3d5fedd0c1 12bbebe6-58d6-4636-95bb-3217ef867c1a 0" -ForegroundColor Gray

Write-Host "`n改完请运行 .\wifi-test.ps1 对比丢包率。" -ForegroundColor Cyan
