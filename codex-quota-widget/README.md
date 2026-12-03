# Codex 与 Gemini 额度监控

双击 `启动浮窗.vbs`，额度图标会出现在 Windows 任务栏右下角的通知区域。如果图标收在「^」里，可以把它拖到通知区域常显。需要本机 Python 3.12。Codex 使用桌面应用的登录状态，Gemini 使用 Antigravity CLI（`agy`）的登录状态。通过 Zed 使用 Antigravity 时，确保 `agy` 登录的是同一个 Google 账号。

- 分别显示 Codex 和 Antigravity 的 Gemini 模型组的 5 小时与周额度，包括**剩余百分比**和本地时区的重置时间。Gemini 4 Neon 使用这个模型组的共享额度。
- 图标上两条绿线为 Codex，下两条蓝线为 Gemini。悬停可看两组剩余百分比，左键打开详情，右键可刷新全部或退出。
- 两个来源各自每 60 秒查询一次。点击详情中对应的状态可立即刷新该来源。
- 点详情窗口的「×」或按 Esc 可收回到托盘，点「—」可最小化。隐藏或最小化期间仍会自动刷新。
- 拖动标题栏移动，拖动窗口边缘或右下角手柄调整大小。详情默认置顶，在窗口内右键可切换。
- 一方连接失败时保留该来源上次的读数并显示错误，之后自动重试。
- 不自动设置开机启动。运行中再次双击启动脚本会打开已有的详情窗口。

浮窗通过 Codex `app-server` 的 `account/rateLimits/read` 与 `agy usage --json` 查询额度。两项查询均沿用各自工具的登录状态，无需额外配置令牌，也无需发起模型对话。额度由服务端提供，可能存在更新延迟。

- Codex 查询验证 `python widget.py --probe`
- Gemini 查询验证 `python widget.py --probe-gemini`
- 界面短暂试运行 `python widget.py --smoke`
