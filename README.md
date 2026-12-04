# 个人小工具、随手问答与 AI 知识存档库

定位：日常轻工具箱、随手问答与实验草稿区、AI 工作流与方法论长期存档库。  
整理日期：2026-12-04（初版整理：2026-11-06）

> **隐私提示**：本仓库包含 `网络与代理/feiniaoyun-taiwan.yaml` 等个人代理配置，**仅可推送至私有远程仓库（Private）**，切勿公开。

## 目录结构

```
test/
├── AI全局配置/          # Codex / Gemini / Claude 通用全局规则源文、通用 Skills 与跨机一键同步脚本
├── AI工作流与经验/      # AI 使用方法讨论纪要、外部参考文章、各项目多模型协作方案
├── codex-quota-widget/  # Codex 额度桌面浮窗/托盘程序 + ESP32 硬件同步桥接
├── 网络与代理/          # FlClash 配置、Intel AX200 Wi-Fi 诊断与修复脚本
├── 技能与Obsidian/      # 技能指南、生成脚本、技能源码、Obsidian 模板与归档包
├── 生活记录/            # 买水等日常价格记录
├── skills_docs/         # 技能文档（Obsidian 双链直接引用，保持在根目录）
├── 技能索引.md          # 技能索引（链接到 skills_docs/，保持在根目录）
├── .gitignore           # 忽略本地大体积依赖/固件、Python 缓存与 Obsidian 临时窗口状态
├── .claude/             # Claude Code 本地配置
├── .claude-code/        # 已安装技能副本
└── .obsidian/           # Obsidian 仓库配置
```

## 各目录说明

### AI全局配置

详见 [AI全局配置/README.md](AI全局配置/README.md)：

- `GLOBAL_RULES.md`：Codex / Gemini / Claude 共享的唯一全局规则模板（自动适配当前机器的仓库路径）。
- `skills/`：跨工具通用自定义 Skills（`humanizer-zh`、`writing-style-skill`）。
- `sync.py`：跨平台一键同步脚本，换新电脑克隆仓库后执行 `python AI全局配置/sync.py` 即可同步全部全局规则与通用 Skills。

### AI工作流与经验

详见 [AI工作流与经验/README.md](AI工作流与经验/README.md)：

- `讨论复盘/2026-12-03_AI使用方法与工作流讨论纪要.md`：关于模型档位（Neon High vs Extra）、验证边界、流程投入平衡、外部方法提炼及大论文现有流程复盘与冻结建议的讨论结论。
- `讨论复盘/2026-12-04_AI思考强度档位实测与使用策略.md`：结合公开基准与本机 Codex/Gemini 双场景日志（`badminton_analyze` 与 `大论文`）的挡位实测对照，确定“默认全 `medium`、遇瓶颈临时切 `high`、打穿即回”的实操策略。
- `外部参考文章/`：多模型协同、AI 管理学、Agent 自动化系统 3 篇参考文章。
- `项目协作方案/`：大论文（Gemini + Codex 写审分离及防防御性写作方案）与羽毛球项目（Sol + Terra + Gemini 倒置协作方案）的设计稿。

### codex-quota-widget

- Windows 桌面浮窗与系统托盘程序（`widget.py`、`wintray.py`、`启动浮窗.vbs`）。
- `esp32/`：配套 ESP32 开发板同步程序（串口、Wi-Fi、蓝牙桥接与烧录脚本）。
- 注：`esp32/.tools/` 下的大体积第三方依赖与固件已写入 `.gitignore`，未纳入 Git 追踪。

### 网络与代理

- `feiniaoyun-taiwan.yaml`：FlClash 配置，仅保留台湾节点，并包含 BUPT 域名直连规则。
- `feiniaoyun-taiwan.yaml.bak`：整理前的原始配置备份。
- `wifi-fix.ps1`：优化 Intel AX200 网卡设置，减少丢包（需要管理员权限）。
- `run-fix-elevated.ps1`：以管理员方式调用 `wifi-fix.ps1`，日志写入 `日志/wifi-fix.log`。
- `wifi-monitor.ps1`：监测压测期间 Wi-Fi 是否掉线。
- `wifi-test.ps1`：网络丢包/抖动诊断，不需要管理员权限。
- `日志/wifi-fix.log`：修复执行日志。

常用命令：

```powershell
cd 网络与代理
powershell -ExecutionPolicy Bypass -File .\wifi-test.ps1
powershell -ExecutionPolicy Bypass -File .\wifi-monitor.ps1
```

修改 `feiniaoyun-taiwan.yaml` 后，需要在 FlClash 中重新导入/更新配置，并重启 TUN 或服务才会生效。

### 技能与Obsidian

- `OBSIDIAN_SKILLS_GUIDE.md`：Obsidian 相关技能说明。
- `项目技能使用指南.md`：项目内技能安装与使用方法。
- `generate_skill_index.sh`：从根目录的 `.claude-code/skills/` 生成技能索引。
- `code/`：技能源码和参考文档（其中 `awesome-claude-skills` 源自 `ComposioHQ/awesome-claude-skills`，`skills` 源自 `anthropics/skills`，建仓时已移除其内部嵌套 `.git` 以便统一归档）。
- `templates/`：Obsidian 模板。
- `安装包/.claude-code.zip`：技能归档压缩包。

`skills_docs/` 和 `技能索引.md` 仍保留在根目录，因为 `技能索引.md` 里有 45 处 `[[skills_docs/...]]` 双链，直接移动会断链。

### 生活记录

- `买水记录.md`：平时买水的品牌、规格、总价和单价，按行往下追加即可。

## 注意

- `.claude/`、`.claude-code/`、`.obsidian/` 是工具配置目录，不要随意移动。
- 移动过笔记后，Obsidian 里原来打开的标签页可能提示文件不存在，从新目录重新打开即可；双链本身仍然有效。
