# AI 全局配置（单源管理与跨电脑迁移）

更新日期：2026-12-04

本目录用于集中维护跨项目、跨电脑通用的 AI 全局规则与用户级 Skills，解决 Codex、Gemini、Claude 三处全局配置分散在用户目录、换电脑难迁移且易漂移的问题。

## 目录结构

```
AI全局配置/
├── README.md            # 本说明与迁移步骤
├── GLOBAL_RULES.md      # 唯一真源：Codex / Gemini / Claude 通用全局规则模板
├── sync.py              # 跨平台一键同步脚本（Windows / macOS / Linux，免管理员权限）
└── skills/              # 跨工具通用自定义 Skills（默认不含 .git 与敏感凭证）
    ├── humanizer-zh/
    └── writing-style-skill/
```

## 日常维护（在当前电脑更新配置）

1. **改全局规则**：只编辑本目录下的 `GLOBAL_RULES.md`（保留 `{TOOLBOX_ROOT}` 占位符，不要写死本机路径）。
2. **增补通用 Skill**：将不含 `.git` 的 Skill 目录放入 `AI全局配置/skills/`。
3. **同步到本机三个工具**：
   ```bash
   python AI全局配置/sync.py
   ```
4. 提交并推送 `toolbox` 仓库即可。

## 换新电脑迁移步骤（约 2 分钟）

1. 在新电脑安装并登录 Codex / Gemini (Antigravity) / Claude。
2. 克隆私有仓库 `toolbox` 到任意路径：
   ```bash
   git clone https://github.com/Er1c0000/toolbox.git
   ```
3. 运行同步脚本（可先加 `--dry-run` 预览）：
   ```bash
   python AI全局配置/sync.py
   ```
   脚本会自动：
   - 将 `GLOBAL_RULES.md` 中的 `{TOOLBOX_ROOT}` 替换为新电脑的实际路径，写入：
     - `~/.codex/AGENTS.md`
     - `~/.gemini/GEMINI.md`
     - `~/.claude/CLAUDE.md`
   - 将 `AI全局配置/skills/` 增量同步到三个工具的用户级 skills 目录（不会删除目标目录已有的内置或本地 Skill）。
4. 按终端末尾提示完成 3 项本机手动核对：
   - 账号登录（凭证不同步）；
   - `~/.codex/config.toml` 中确认 `model_reasoning_effort = "medium"` 与 `model_auto_compact_token_limit = 200000`；
   - Zed / Antigravity 默认思考挡位设为 `medium`（不常驻 `Extra`）。

## 常用参数

- `python AI全局配置/sync.py --dry-run`：只预览会更新哪些文件，不写入。
- `python AI全局配置/sync.py --rules-only`：只同步全局规则，不同步 Skills。
- `python AI全局配置/sync.py --create-missing`：即使某个工具尚未首次启动生成 `~/.xxx` 目录，也强制创建并同步。

## 安全与边界提醒

- **严禁放入本目录**：`auth.json`、`oauth_creds.json`、`.credentials.json`、`.env`、带本机绝对路径的完整 `config.toml`、历史会话日志（`sessions/`、`brain/`、`*.sqlite`）。
- 如需将本机 `~/.claude/skills/` 中其他旧 Skill 纳入跨机同步，挑选真正高频使用的目录（移除内部 `.git` 后）拷入 `AI全局配置/skills/` 即可。
