# 记忆文件

## 项目结构
- 这是位于 `C:\Users\Er1c\Desktop\test\code\skills` 的 Anthropic Claude Skills 官方仓库
- 包含展示Claude技能系统能力的示例技能
- 在 `.claude-plugin/marketplace.json` 中组织为三个插件集合

## 插件集合
1. **document-skills** - 文档处理套件
   - xlsx (Excel)
   - docx (Word)
   - pptx (PowerPoint)
   - pdf (PDF)

2. **example-skills** - 各种能力演示
   - algorithmic-art - 使用p5.js创建带种子随机数的生成艺术
   - brand-guidelines - 品牌指南创建
   - canvas-design - 在PNG/PDF中创建视觉艺术
   - doc-coauthoring - 文档协作
   - frontend-design - 前端设计
   - internal-comms - 内部通信
   - mcp-builder - MCP服务器构建
   - skill-creator - 技能创建和优化
   - slack-gif-creator - Slack GIF创建
   - theme-factory - 主题样式
   - web-artifacts-builder - Web工件构建
   - webapp-testing - Web应用程序测试

3. **claude-api** - Claude API和SDK文档技能
   - claude-api - 使用Claude API构建LLM应用程序

## 关键技能
- **claude-api**: 当代码导入 `anthropic`、`@anthropic-ai/sdk` 或 `claude_agent_sdk`，或用户要求使用Claude API/Agent SDK时触发
- **skill-creator**: 用于创建、修改和改进技能，运行评估测试
- **algorithmic-art**: 使用p5.js创建带种子随机数的算法艺术
- **canvas-design**: 使用设计哲学在PNG/PDF中创建视觉艺术

## 使用方法
- 可以注册为Claude Code插件市场：`/plugin marketplace add anthropics/skills`
- 付费计划可在Claude.ai中使用这些技能
- 可以通过Claude API使用这些技能