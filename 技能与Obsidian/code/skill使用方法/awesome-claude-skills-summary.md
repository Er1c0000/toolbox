# Awesome Claude Skills 中文总结

## 项目概述

Awesome Claude Skills 是一个精选的 Claude 技能集合，旨在提升在 Claude.ai、Claude Code 和 Claude API 中的生产力。该仓库由 Composio 维护，包含了大量实用的技能，覆盖文档处理、开发工具、数据分析、商业营销、创意媒体、生产力工具等多个领域。

**项目特点：**
- 🚀 **跨平台兼容**：技能可在 Claude.ai、Claude Code 和 Claude API 中使用
- 🔌 **应用自动化**：通过 Composio 连接 500+ 应用，实现真正的动作执行
- 📚 **开源贡献**：欢迎社区贡献，遵循 Apache 2.0 许可证
- 🛠️ **即插即用**：简单的安装和使用流程

## 技能分类总览

### 1. 文档处理 (Document Processing)
- **docx** - Word 文档创建、编辑、分析（支持追踪更改、评论、格式化）
- **pdf** - PDF 文本提取、表格提取、元数据提取、合并与注释
- **pptx** - PowerPoint 幻灯片读取、生成、布局调整
- **xlsx** - Excel 电子表格操作：公式、图表、数据转换
- **Markdown to EPUB Converter** - 将 Markdown 文档转换为专业的 EPUB 电子书文件

### 2. 开发与代码工具 (Development & Code Tools)
- **artifacts-builder** - 使用现代前端技术（React、Tailwind CSS、shadcn/ui）创建复杂的多组件 HTML 工件
- **aws-skills** - AWS 开发最佳实践、成本优化 MCP 服务器、无服务器架构模式
- **Changelog Generator** - 从 git 提交自动生成用户友好的更新日志
- **MCP Builder** - 指导创建高质量的 MCP（模型上下文协议）服务器
- **Webapp Testing** - 使用 Playwright 测试本地 Web 应用程序
- **Skill Creator** - 创建、修改和优化 Claude 技能的指导工具
- **LangSmith Fetch** - 从 LangSmith Studio 获取和分析执行轨迹，用于调试 LangChain/LangGraph 代理

### 3. 数据分析 (Data & Analysis)
- **CSV Data Summarizer** - 自动分析 CSV 文件并生成全面的数据洞察和可视化
- **deep-research** - 使用 Gemini Deep Research Agent 执行自主多步骤研究
- **postgres** - 对 PostgreSQL 数据库执行安全的只读 SQL 查询
- **root-cause-tracing** - 追踪错误根源，找到原始触发点

### 4. 商业与营销 (Business & Marketing)
- **Brand Guidelines** - 应用 Anthropic 官方品牌颜色和排版到各类工件
- **Competitive Ads Extractor** - 从广告库提取和分析竞争对手的广告
- **Domain Name Brainstormer** - 生成创意域名并检查多个 TLD 的可用性
- **Internal Comms** - 帮助编写内部通信：公司新闻稿、FAQ、状态报告等
- **Lead Research Assistant** - 识别和筛选高质量潜在客户

### 5. 通信与写作 (Communication & Writing)
- **Content Research Writer** - 协助编写高质量内容，进行研究、添加引用、改进钩子
- **Meeting Insights Analyzer** - 分析会议记录，发现行为模式（冲突避免、发言比例、填充词等）
- **Twitter Algorithm Optimizer** - 使用 Twitter 开源算法洞察分析和优化推文

### 6. 创意与媒体 (Creative & Media)
- **Canvas Design** - 使用设计哲学在 PNG/PDF 中创建美丽的视觉艺术
- **Image Enhancer** - 提高图像和截图质量，增强分辨率、锐度和清晰度
- **Slack GIF Creator** - 创建适用于 Slack 的优化动画 GIF
- **Theme Factory** - 为工件应用专业的字体和颜色主题
- **Video Downloader** - 从 YouTube 等平台下载视频

### 7. 生产力与组织 (Productivity & Organization)
- **File Organizer** - 智能组织文件和文件夹，识别重复项，建议更好的组织结构
- **Invoice Organizer** - 自动组织发票和收据用于税务准备
- **Raffle Winner Picker** - 从列表、电子表格或 Google Sheets 中随机选择获奖者
- **Tailored Resume Generator** - 分析职位描述并生成定制简历

### 8. 协作与项目管理 (Collaboration & Project Management)
- **git-pushing** - 自动化 git 操作和仓库交互
- **google-workspace-skills** - Google Workspace 集成套件：Gmail、Calendar、Docs、Sheets 等
- **outline** - 在 Outline wiki 实例中搜索、阅读、创建和管理文档

### 9. 安全与系统 (Security & Systems)
- **computer-forensics** - 数字取证分析和调查技术
- **file-deletion** - 安全文件删除和数据清理方法
- **metadata-extraction** - 为取证目的提取和分析文件元数据
- **threat-hunting-with-sigma-rules** - 使用 Sigma 检测规则进行威胁搜寻

### 10. 应用自动化 (App Automation via Composio)
通过 Composio 预建的 78 个 SaaS 应用工作流技能，包括：

**CRM 与销售：**
- Close、HubSpot、Pipedrive、Salesforce、Zoho CRM

**项目管理：**
- Asana、Basecamp、ClickUp、Jira、Linear、Monday、Notion、Todoist、Trello、Wrike

**通信：**
- Discord、Intercom、Microsoft Teams、Slack、Telegram、WhatsApp

**电子邮件：**
- Gmail、Outlook、Postmark、SendGrid

**代码与 DevOps：**
- Bitbucket、CircleCI、Datadog、GitHub、GitLab、PagerDuty、Render、Sentry、Supabase、Vercel

**存储与文件：**
- Box、Dropbox、Google Drive、OneDrive

**电子表格与数据库：**
- Airtable、Coda、Google Sheets

**日历与日程安排：**
- Cal.com、Calendly、Google Calendar、Outlook Calendar

**社交媒体：**
- Instagram、LinkedIn、Reddit、TikTok、Twitter、YouTube

**营销与电子邮件营销：**
- ActiveCampaign、Brevo、ConvertKit、Klaviyo、Mailchimp

**支持与帮助台：**
- Freshdesk、Freshservice、Help Scout、Zendesk

**电子商务与支付：**
- Shopify、Square、Stripe

**设计与协作：**
- Canva、Confluence、DocuSign、Figma、Miro、Webflow

**分析与数据：**
- Amplitude、Google Analytics、Mixpanel、PostHog、Segment

**人力资源：**
- BambooHR

**自动化平台：**
- Make (Integromat)

**会议：**
- Zoom

## 核心技能详解

### 1. Artifacts Builder
**功能**：使用现代前端技术（React 18 + TypeScript + Vite + Tailwind CSS + shadcn/ui）创建复杂多组件的 HTML 工件。

**技术栈**：
- React 18 + TypeScript
- Vite + Parcel（打包）
- Tailwind CSS 3.4.1
- 40+ shadcn/ui 组件

**使用场景**：需要状态管理、路由或 shadcn/ui 组件的复杂工件，不适用于简单的单文件 HTML/JSX 工件。

### 2. Canvas Design
**功能**：通过设计哲学创建视觉艺术，输出 .md、.pdf 和 .png 文件。

**创作流程**：
1. **设计哲学创建**（.md 文件）：创建视觉哲学/美学运动
2. **视觉表达**（.pdf/.png 文件）：在画布上实现设计哲学

**设计原则**：
- 强调视觉表达和空间沟通
- 最小化文字，专注于视觉元素
- 创造原创设计，避免版权问题

### 3. Skill Creator
**功能**：创建新技能、修改和优化现有技能、运行评估测试。

**技能创建流程**：
1. 确定技能目标和大致实现方式
2. 编写技能草案
3. 创建测试提示并运行评估
4. 基于用户反馈和量化基准重写技能
5. 重复迭代直到满意
6. 扩展测试集并大规模测试

### 4. Connect Apps (应用连接)
**功能**：将 Claude 连接到 500+ 应用程序，执行真实操作（发送电子邮件、创建问题、发布到 Slack 等）。

**支持的平台**：Gmail、Slack、GitHub、Notion 等 1000+ 服务。

**安装步骤**：
1. 安装插件：`claude --plugin-dir ./connect-apps-plugin`
2. 运行设置：`/connect-apps:setup`
3. 重启 Claude 并尝试使用

## 使用方法

### 在 Claude.ai 中使用技能
1. 点击聊天界面中的技能图标（🧩）
2. 从市场添加技能或上传自定义技能
3. Claude 根据任务自动激活相关技能

### 在 Claude Code 中使用技能
1. 将技能放置在 `~/.config/claude-code/skills/` 目录
2. 验证技能元数据：`head ~/.config/claude-code/skills/skill-name/SKILL.md`
3. 启动 Claude Code：`claude`
4. 技能自动加载并在相关时激活

### 通过 API 使用技能
```python
import anthropic

client = anthropic.Anthropic(api_key="your-api-key")

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    skills=["skill-id-here"],
    messages=[{"role": "user", "content": "Your prompt"}]
)
```

## 技能创建指南

### 技能结构
每个技能是一个包含 `SKILL.md` 文件的文件夹：

```
skill-name/
├── SKILL.md          # 必需：技能说明和元数据
├── scripts/          # 可选：辅助脚本
├── templates/        # 可选：文档模板
└── resources/        # 可选：参考文件
```

### 技能模板
```markdown
---
name: my-skill-name
description: 清晰描述此技能的功能和使用时机
---

# 我的技能名称

详细描述技能的目的和功能。

## 何时使用此技能

- 使用场景 1
- 使用场景 2
- 使用场景 3

## 说明

[Claude 执行此技能的详细说明]

## 示例

[展示技能实际操作的现实示例]
```

### 最佳实践
- 专注于特定、可重复的任务
- 包含清晰的示例和边缘情况
- 为 Claude 编写说明，而非最终用户
- 在 Claude.ai、Claude Code 和 API 上测试
- 记录先决条件和依赖项
- 包含错误处理指导

## 贡献指南

### 贡献步骤
1. 确保技能基于真实用例
2. 检查现有技能中的重复项
3. 遵循技能结构模板
4. 跨平台测试技能
5. 提交带有清晰文档的拉取请求

### 质量要求
- 技能必须解决实际问题
- 说明必须清晰、完整
- 示例必须具有代表性
- 代码必须遵循最佳实践

## 资源链接

### 官方文档
- [Claude Skills 概述](https://www.anthropic.com/news/skills) - 官方公告和功能
- [技能用户指南](https://support.claude.com/en/articles/12512180-using-skills-in-claude) - 如何在 Claude 中使用技能
- [创建自定义技能](https://support.claude.com/en/articles/12512198-creating-custom-skills) - 技能开发指南
- [技能 API 文档](https://docs.claude.com/en/api/skills-guide) - API 集成指南

### 社区资源
- [Anthropic Skills 仓库](https://github.com/anthropics/skills) - 官方示例技能
- [Claude 社区](https://community.anthropic.com) - 与其他用户讨论技能
- [技能市场](https://claude.ai/marketplace) - 发现和分享技能

## 许可证

本仓库根据 Apache 2.0 许可证授权。

各个技能可能有不同的许可证 - 请检查每个技能文件夹以获取具体的许可证信息。

---

**注意**：Claude 技能可在 Claude.ai、Claude Code 和 Claude API 中工作。一旦创建技能，它就可以在所有平台上移植，使您的工作流程在使用 Claude 的任何地方都保持一致。