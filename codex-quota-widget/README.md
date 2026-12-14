# Codex 与 Gemini 额度监控

双击 `启动浮窗.vbs`，额度图标会出现在 Windows 任务栏右下角的通知区域。如果图标收在「^」里，可以把它拖到通知区域常显。

- 分别显示 Codex 和 Antigravity 的 Gemini 模型组的 5 小时与周额度，包括**剩余百分比**和本地时区的重置时间。Gemini 4 Neon 使用这个模型组的共享额度。
- 图标上两条绿线为 Codex，下两条蓝线为 Gemini。悬停可看两组剩余百分比，左键打开详情，右键可刷新全部或退出。
- 两个来源各自每 60 秒查询一次。点击详情中对应的状态可立即刷新该来源。
- 点详情窗口的「×」或按 Esc 可收回到托盘，点「—」可最小化。隐藏或最小化期间仍会自动刷新。
- 拖动标题栏移动，拖动窗口边缘或右下角手柄调整大小。详情默认置顶，在窗口内右键可切换。
- 一方连接失败时保留该来源上次的读数并显示错误，之后自动重试。
- 不自动设置开机启动。运行中再次双击启动脚本会打开已有的详情窗口。

## 2026-12-15 双机启动与 Zed 支持

两台电脑共用同一个启动脚本。脚本按 Windows 电脑名选择 Python。找不到文件时，弹窗会显示缺失的完整路径。

| 电脑 | 选择条件 | Python 路径 | 验证情况 |
| --- | --- | --- | --- |
| EricHonor | 电脑名为 `ER1CHONOR`（第三个字符是数字 1） | `D:\code\env\Miniconda\pythonw.exe` | 启动、Codex 和 Gemini 查询均已通过 |
| EricHome | 其他电脑名均沿用原路径 | `%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe` | 待实机测试 |

**在 EricHome 上测试**时，先从托盘右键退出旧浮窗，再拉取最新代码，双击仓库里的 `启动浮窗.vbs`。点击托盘图标，检查两组额度和重置时间。等约一分钟，确认两组更新时间都向前推进。旧浮窗仍在运行时，双击脚本只会打开旧窗口。

## 额度来源与查询验证

Codex 沿用桌面应用的登录状态。Gemini 优先使用独立安装的 `agy.exe`。找不到时，浮窗会调用 Zed 安装的 Google Antigravity（`cli_windows_x64.exe`）。如果 Zed 保留了多个版本，浮窗会选择文件修改时间最近的一个。两种安装方式并存时，请确认独立版登录的是你想查看的 Google 账号。

浮窗通过 Codex `app-server` 的 `account/rateLimits/read` 与 Antigravity 的 `usage --json` 查询额度。无需额外配置令牌，也无需发起模型对话。额度由服务端提供，可能存在更新延迟。

- Codex 查询验证 `python widget.py --probe`
- Gemini 查询验证 `python widget.py --probe-gemini`
- 界面短暂试运行 `python widget.py --smoke`
