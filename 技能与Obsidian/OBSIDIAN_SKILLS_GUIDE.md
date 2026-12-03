# Obsidian 技能使用指南

本文档详细介绍了在 Claude Code 中可用的 Obsidian 相关技能，帮助您高效管理和创作 Obsidian 笔记、数据库、画布，并与 Obsidian 进行命令行交互。

## 📦 技能概览

本项目中安装了 5 个 Obsidian 相关技能，均位于 `.claude-code/skills/` 目录中：

| 技能                    | 描述                                                 | 主要文件格式    |
| --------------------- | -------------------------------------------------- | --------- |
| **obsidian-markdown** | 创建和编辑 Obsidian 风味 Markdown，支持 wikilinks、嵌入、标注框、属性等 | `.md`     |
| **obsidian-bases**    | 创建和编辑 Obsidian Bases（数据库），支持视图、过滤器、公式、摘要           | `.base`   |
| **json-canvas**       | 创建和编辑 JSON Canvas 文件，支持节点、边、组和连接                   | `.canvas` |
| **obsidian-cli**      | 通过 Obsidian CLI 与库交互，包括插件和主题开发                     | -         |
| **defuddle**          | 从网页提取干净的 Markdown 内容，去除杂乱元素以节省 token               | -         |

## 🚀 快速开始

### 技能自动触发
这些技能已安装并配置为自动触发。当您在对话中提到相关概念时，Claude 会自动使用对应的技能：

- **提到 "wikilinks"、"标注框"、"属性"** → 使用 `obsidian-markdown`
- **提到 "Bases"、"数据库"、"过滤器"、"公式"** → 使用 `obsidian-bases`
- **提到 "Canvas"、"画布"、"节点"、"连线"** → 使用 `json-canvas`
- **提到 "CLI"、"命令行"、"插件开发"** → 使用 `obsidian-cli`
- **提到 "提取网页内容"、"清理网页"** → 使用 `defuddle`

### 手动指定技能
您也可以明确要求使用特定技能：
- "使用 obsidian-markdown 创建一个新笔记"
- "用 obsidian-bases 帮我建一个任务追踪数据库"
- "用 json-canvas 创建一个思维导图"

---

## 📝 obsidian-markdown 技能

### 功能概述
创建和编辑 Obsidian 风味 Markdown（`.md` 文件），扩展了 CommonMark 和 GFM 标准，包含 Obsidian 特有语法。

### 核心特性

#### 1. 内部链接（Wikilinks）
```markdown
[[笔记名称]]                          # 链接到笔记
[[笔记名称|显示文本]]                 # 自定义显示文本
[[笔记名称#标题]]                     # 链接到特定标题
[[笔记名称#^区块ID]]                  # 链接到特定区块
[[#当前笔记的标题]]                    # 同笔记内标题链接
```

#### 2. 嵌入内容
```markdown
![[笔记名称]]                         # 嵌入整个笔记
![[笔记名称#标题]]                     # 嵌入特定章节
![[图片.png]]                         # 嵌入图片
![[图片.png|300]]                     # 嵌入图片并指定宽度
![[文档.pdf#page=3]]                  # 嵌入 PDF 第3页
```

#### 3. 标注框（Callouts）
```markdown
> [!note]
> 基本标注框

> [!warning] 自定义标题
> 带有自定义标题的标注框

> [!faq]- 默认折叠
> 可折叠的标注框（- 折叠，+ 展开）
```

**常用标注框类型**：`note`、`tip`、`warning`、`info`、`example`、`quote`、`bug`、`danger`、`success`、`failure`、`question`、`abstract`、`todo`

#### 4. 属性（Frontmatter）
```yaml
---
title: 我的笔记
date: 2024-01-15
tags:
  - 项目
  - 重要
aliases:
  - 别名1
  - 别名2
cssclasses:
  - 自定义样式
status: 进行中
---
```

#### 5. 标签
```markdown
#标签                     # 行内标签
#嵌套/标签                # 嵌套标签
```

#### 6. 其他 Obsidian 特有语法
```markdown
==高亮文本==              # 高亮语法
%%注释内容%%              # 注释（阅读视图中隐藏）

$e^{i\pi} + 1 = 0$       # 行内 LaTeX

```mermaid
graph TD
    A[开始] --> B{决策}
    B -->|是| C[执行]
    B -->|否| D[跳过]
```                      # Mermaid 图表
```

### 使用示例
````markdown
---
title: 项目计划
date: 2024-03-15
tags:
  - 项目
  - 计划
status: 草稿
---

# 项目计划

这个项目旨在 [[改进工作流程]]。

> [!important] 关键截止日期
> 第一个里程碑在 ==3月30日== 前完成。

## 任务列表

- [x] 初步规划
- [ ] 开发阶段
  - [ ] 后端实现
  - [ ] 前端设计

## 技术细节

算法使用 $O(n \log n)$ 排序。详见 [[算法笔记#排序]]。

![[架构图.png|600]]

在 [[2024-03-10 会议记录#决策]] 中讨论过。
````

---

## 🗃️ obsidian-bases 技能

### 功能概述
创建和编辑 Obsidian Bases（`.base` 文件），用于创建数据库视图，支持过滤器、计算公式、多种视图类型。

### 核心概念

#### 1. 文件结构
```yaml
# 全局过滤器（应用于所有视图）
filters:
  and:
    - 'status == "进行中"'
    - 'file.hasTag("项目")'

# 定义公式属性
formulas:
  剩余天数: 'if(截止日期, (date(截止日期) - today()).days, "")'
  优先级标签: 'if(优先级 == 1, "🔴 高", if(优先级 == 2, "🟡 中", "🟢 低"))'

# 配置属性显示名称
properties:
  状态:
    displayName: "任务状态"
  formula.优先级标签:
    displayName: "优先级"

# 定义视图
views:
  - type: table
    name: "进行中的任务"
    order:
      - file.name
      - 状态
      - formula.优先级标签
      - 截止日期
      - formula.剩余天数
    summaries:
      formula.剩余天数: Average
```

#### 2. 过滤器语法
```yaml
# 单个过滤器
filters: '状态 == "完成"'

# AND 条件
filters:
  and:
    - '状态 == "完成"'
    - '优先级 > 3'

# OR 条件
filters:
  or:
    - 'file.hasTag("书籍")'
    - 'file.hasTag("文章")'

# NOT 条件
filters:
  not:
    - 'file.hasTag("已归档")'

# 嵌套过滤器
filters:
  or:
    - file.hasTag("标签")
    - and:
        - file.hasTag("书籍")
        - file.hasLink("教科书")
```

#### 3. 属性类型
- **笔记属性**：来自 frontmatter，如 `作者` 或 `note.作者`
- **文件属性**：文件元数据，如 `file.name`、`file.mtime`、`file.tags`
- **公式属性**：计算值，如 `formula.我的公式`

**常用文件属性**：
- `file.name` - 文件名
- `file.basename` - 无扩展名的文件名
- `file.path` - 完整路径
- `file.folder` - 父文件夹路径
- `file.ext` - 文件扩展名
- `file.size` - 文件大小（字节）
- `file.ctime` - 创建时间
- `file.mtime` - 修改时间
- `file.tags` - 文件中的所有标签
- `file.links` - 内部链接
- `file.backlinks` - 反向链接

#### 4. 公式语法
```yaml
formulas:
  # 简单算术
  总计: "价格 * 数量"

  # 条件逻辑
  状态图标: 'if(完成, "✅", "⏳")'

  # 字符串格式化
  格式化价格: 'if(价格, price.toFixed(2) + " 元")'

  # 日期格式化
  创建日期: 'file.ctime.format("YYYY-MM-DD")'

  # 计算天数（注意使用 .days）
  创建天数: '(now() - file.ctime).days'

  # 计算剩余天数
  剩余天数: 'if(截止日期, (date(截止日期) - today()).days, "")'
```

**重要提示**：日期相减返回 Duration 类型，需要访问 `.days`、`.hours` 等字段：
```yaml
# 正确
"(date(截止日期) - today()).days.round(0)"

# 错误（会报错）
"((date(截止) - today()) / 86400000).round(0)"
```

#### 5. 视图类型
- **表格视图** (`type: table`) - 传统表格布局
- **卡片视图** (`type: cards`) - 画廊式卡片布局
- **列表视图** (`type: list`) - 简单列表布局
- **地图视图** (`type: map`) - 需要经纬度属性和 Maps 社区插件

### 完整示例：任务追踪数据库
```yaml
filters:
  and:
    - file.hasTag("任务")
    - 'file.ext == "md"'

formulas:
  剩余天数: 'if(截止日期, (date(截止日期) - today()).days, "")'
  是否逾期: 'if(截止日期, date(截止日期) < today() && 状态 != "完成", false)'
  优先级标签: 'if(优先级 == 1, "🔴 高", if(优先级 == 2, "🟡 中", "🟢 低"))'

properties:
  状态:
    displayName: 状态
  formula.优先级标签:
    displayName: 优先级

views:
  - type: table
    name: "进行中的任务"
    filters:
      and:
        - '状态 != "完成"'
    order:
      - file.name
      - 状态
      - formula.优先级标签
      - 截止日期
      - formula.剩余天数
    groupBy:
      property: 状态
      direction: ASC
    summaries:
      formula.剩余天数: Average

  - type: table
    name: "已完成"
    filters:
      and:
        - '状态 == "完成"'
    order:
      - file.name
      - 完成日期
```

---

## 🎨 json-canvas 技能

### 功能概述
创建和编辑 JSON Canvas 文件（`.canvas`），用于创建可视化画布、思维导图、流程图等。

### 文件结构
```json
{
  "nodes": [],
  "edges": []
}
```

### 节点类型

#### 1. 文本节点
```json
{
  "id": "6f0ad84f44ce9c17",
  "type": "text",
  "x": 0,
  "y": 0,
  "width": 400,
  "height": 200,
  "text": "# 主标题\n\n这是 **Markdown** 内容。",
  "color": "4"
}
```

#### 2. 文件节点
```json
{
  "id": "a1b2c3d4e5f67890",
  "type": "file",
  "x": 500,
  "y": 0,
  "width": 400,
  "height": 300,
  "file": "附件/图表.png",
  "subpath": "#关键部分"
}
```

#### 3. 链接节点
```json
{
  "id": "c3d4e5f678901234",
  "type": "link",
  "x": 1000,
  "y": 0,
  "width": 400,
  "height": 200,
  "url": "https://obsidian.md"
}
```

#### 4. 组节点
```json
{
  "id": "d4e5f6789012345a",
  "type": "group",
  "x": -50,
  "y": -50,
  "width": 1000,
  "height": 600,
  "label": "项目概览",
  "color": "4"
}
```

### 边（连接）
```json
{
  "id": "0123456789abcdef",
  "fromNode": "6f0ad84f44ce9c17",
  "fromSide": "right",
  "fromEnd": "none",
  "toNode": "a1b2c3d4e5f67890",
  "toSide": "left",
  "toEnd": "arrow",
  "label": "指向",
  "color": "2"
}
```

**边属性**：
- `fromNode` / `toNode` - 源/目标节点 ID
- `fromSide` / `toSide` - 连接边：`top`、`right`、`bottom`、`left`
- `fromEnd` / `toEnd` - 端点样式：`none`、`arrow`
- `label` - 边上的文本标签
- `color` - 边颜色

### 颜色预设
| 预设值 | 颜色 |
|--------|------|
| `"1"` | 红色 |
| `"2"` | 橙色 |
| `"3"` | 黄色 |
| `"4"` | 绿色 |
| `"5"` | 青色 |
| `"6"` | 紫色 |

也支持十六进制颜色：`"#FF0000"`

### 布局指南
- 坐标可为负数（画布无限延伸）
- `x` 向右增加，`y` 向下增加
- 节点间距建议 50-100px
- 组内边距建议 20-50px
- 对齐到网格（10或20的倍数）以获得更整洁的布局

### 验证清单
创建或编辑画布文件后，请验证：
1. 所有 `id` 在节点和边中都是唯一的
2. 每个 `fromNode` 和 `toNode` 都引用现有的节点 ID
3. 每个节点类型都有必需的字段（文本节点的 `text`、文件节点的 `file` 等）
4. `type` 是有效的：`text`、`file`、`link`、`group`
5. `fromSide`/`toSide` 值是有效的：`top`、`right`、`bottom`、`left`
6. `fromEnd`/`toEnd` 值是有效的：`none`、`arrow`
7. 颜色是预设值 `"1"`-`"6"` 或有效的十六进制
8. JSON 可解析且有效

### 示例：思维导图
```json
{
  "nodes": [
    {
      "id": "8a9b0c1d2e3f4a5b",
      "type": "text",
      "x": 0,
      "y": 0,
      "width": 300,
      "height": 150,
      "text": "# 核心想法\n\n这是中心概念。"
    },
    {
      "id": "1a2b3c4d5e6f7a8b",
      "type": "text",
      "x": 400,
      "y": -100,
      "width": 250,
      "height": 100,
      "text": "## 支持点 A\n\n详细信息。"
    },
    {
      "id": "2b3c4d5e6f7a8b9c",
      "type": "text",
      "x": 400,
      "y": 100,
      "width": 250,
      "height": 100,
      "text": "## 支持点 B\n\n更多详细信息。"
    }
  ],
  "edges": [
    {
      "id": "3c4d5e6f7a8b9c0d",
      "fromNode": "8a9b0c1d2e3f4a5b",
      "fromSide": "right",
      "toNode": "1a2b3c4d5e6f7a8b",
      "toSide": "left"
    },
    {
      "id": "4d5e6f7a8b9c0d1e",
      "fromNode": "8a9b0c1d2e3f4a5b",
      "fromSide": "right",
      "toNode": "2b3c4d5e6f7a8b9c",
      "toSide": "left"
    }
  ]
}
```

---

## 💻 obsidian-cli 技能

### 功能概述
通过 Obsidian CLI 与正在运行的 Obsidian 实例交互，管理笔记、搜索内容、执行插件开发操作等。

### 基本用法

#### 1. 命令语法
```bash
# 参数使用 = 赋值，有空格的值用引号包裹
obsidian create name="我的笔记" content="你好世界"

# 标志是布尔开关，无需值
obsidian create name="我的笔记" silent overwrite
```

#### 2. 文件定位
- `file=<名称>` - 像 wikilink 一样解析（只需名称，无需路径或扩展名）
- `path=<路径>` - 从库根目录的精确路径，如 `文件夹/笔记.md`

#### 3. 库定位
命令默认目标最近聚焦的库。使用 `vault=<名称>` 作为第一个参数来指定特定库：
```bash
obsidian vault="我的库" search query="测试"
```

### 常用命令

#### 笔记操作
```bash
# 读取笔记
obsidian read file="我的笔记"

# 创建新笔记
obsidian create name="新笔记" content="# 标题" template="模板" silent

# 追加内容
obsidian append file="我的笔记" content="新行"

# 搜索
obsidian search query="搜索词" limit=10
```

#### 每日笔记
```bash
# 读取今日每日笔记
obsidian daily:read

# 向每日笔记追加任务
obsidian daily:append content="- [ ] 新任务"
```

#### 属性管理
```bash
# 设置属性
obsidian property:set name="状态" value="完成" file="我的笔记"

# 获取属性
obsidian property:get name="标签" file="我的笔记"
```

#### 其他实用命令
```bash
# 任务列表
obsidian tasks daily todo

# 标签统计
obsidian tags sort=count counts

# 反向链接
obsidian backlinks file="我的笔记"
```

### 通用选项
- `--copy` - 将输出复制到剪贴板
- `silent` - 防止文件打开
- `total` - 在列表命令中获取计数

### 插件开发工作流

#### 1. 开发/测试循环
```bash
# 1. 重新加载插件以获取更改
obsidian plugin:reload id=我的插件

# 2. 检查错误
obsidian dev:errors

# 3. 视觉验证
obsidian dev:screenshot path=截图.png
obsidian dev:dom selector=".workspace-leaf" text

# 4. 检查控制台输出
obsidian dev:console level=error
```

#### 2. 其他开发者命令
```bash
# 在应用上下文中运行 JavaScript
obsidian eval code="app.vault.getFiles().length"

# 检查 CSS 值
obsidian dev:css selector=".workspace-leaf" prop=background-color

# 切换移动端模拟
obsidian dev:mobile on
```

---

## 🌐 defuddle 技能

### 功能概述
使用 Defuddle CLI 从网页提取干净的 Markdown 内容，移除导航、广告等杂乱元素，显著减少 token 使用量。

### 安装
```bash
npm install -g defuddle
```

### 基本用法
```bash
# 提取为 Markdown（推荐）
defuddle parse <url> --md

# 保存到文件
defuddle parse <url> --md -o 内容.md

# 提取特定元数据
defuddle parse <url> -p title
defuddle parse <url> -p description
defuddle parse <url> -p domain
```

### 输出格式
| 标志 | 格式 |
|------|------|
| `--md` | Markdown（默认选择） |
| `--json` | 包含 HTML 和 Markdown 的 JSON |
| （无） | HTML |
| `-p <名称>` | 特定元数据属性 |

### 使用建议
- 替代 WebFetch 用于标准网页（文章、博客、文档）
- 提取的内容更干净，token 使用更高效
- 特别适合需要分析或保存网页内容到 Obsidian 的场景

---

## 🔄 综合工作流程

### 场景 1：从网页创建 Obsidian 笔记
1. 使用 `defuddle` 提取网页内容
2. 使用 `obsidian-markdown` 格式化为 Obsidian 笔记
3. 添加适当的标签、属性
4. 使用 `obsidian create` 创建笔记

### 场景 2：创建项目管理系统
1. 使用 `obsidian-markdown` 创建项目相关笔记
2. 使用 `obsidian-bases` 创建任务追踪数据库
3. 使用 `json-canvas` 创建项目关系图
4. 使用 `obsidian-cli` 自动化日常更新

### 场景 3：研究笔记整理
1. 使用 `defuddle` 收集研究资料
2. 使用 `obsidian-markdown` 创建文献笔记
3. 使用 `json-canvas` 构建概念关系图
4. 使用 `obsidian-bases` 创建文献数据库视图

---

## 💡 最佳实践

### 1. 文件组织
- 使用一致的命名约定
- 合理组织文件夹结构
- 利用属性进行跨文件分类

### 2. 链接策略
- 内部链接使用 `[[wikilinks]]`
- 外部链接使用标准 Markdown 链接
- 利用反向链接发现关联

### 3. 数据库设计
- 从简单开始，逐步复杂化
- 使用公式减少手动维护
- 创建多个视图满足不同需求

### 4. 画布布局
- 规划布局再开始创建
- 保持一致的间距和对齐
- 使用组来组织相关内容

### 5. 自动化
- 利用 `obsidian-cli` 脚本化重复任务
- 创建模板减少手动工作
- 定期使用搜索和过滤器保持内容更新

---

## 🛠️ 故障排除

### 常见问题

#### Bases 公式错误
**问题**：`"(date(截止日期) - today()).round(0)"` 报错
**解决**：日期相减返回 Duration，需要先访问字段：
```yaml
"(date(截止日期) - today()).days.round(0)"
```

#### Canvas JSON 解析错误
**问题**：JSON 无效，节点 ID 重复
**解决**：确保所有 ID 唯一，所有边引用有效的节点 ID

#### CLI 连接失败
**问题**：`obsidian` 命令无法连接到 Obsidian
**解决**：确保 Obsidian 正在运行，且 CLI 已正确安装

#### Markdown 渲染异常
**问题**：标注框或嵌入在 Obsidian 中不显示
**解决**：检查语法是否正确，特别是缩进和符号

### 调试技巧
1. **验证 YAML 语法**：使用在线 YAML 验证器检查 `.base` 文件
2. **验证 JSON 语法**：使用 JSON 验证器检查 `.canvas` 文件
3. **逐步构建**：先创建简单版本，再逐步添加功能
4. **检查 Obsidian 日志**：使用 `obsidian dev:console` 查看错误信息

---

## 📚 参考资料

### 官方文档
- [Obsidian 帮助中心](https://help.obsidian.md/)
- [Obsidian Flavored Markdown](https://help.obsidian.md/obsidian-flavored-markdown)
- [Obsidian Bases 语法](https://help.obsidian.md/bases/syntax)
- [Obsidian CLI 文档](https://help.obsidian.md/cli)
- [JSON Canvas 规范](https://jsoncanvas.org/spec/1.0/)

### 技能源码
- [obsidian-skills GitHub 仓库](https://github.com/kepano/obsidian-skills)
- [技能文档](code/obsidian-skills-main/)

### 社区资源
- [Obsidian 论坛](https://forum.obsidian.md/)
- [Obsidian Discord](https://discord.gg/obsidianmd)
- [Obsidian 第三方插件](https://obsidian.md/plugins)

---

## 🔍 技能位置
所有技能都安装在项目本地：
```
.claude-code/skills/
├── obsidian-markdown/     # Obsidian Markdown 技能
├── obsidian-bases/        # Obsidian Bases 技能
├── json-canvas/           # JSON Canvas 技能
├── obsidian-cli/          # Obsidian CLI 技能
└── defuddle/              # Defuddle 网页提取技能
```

技能在 Claude Code 启动时自动加载，无需额外配置。

---

**最后更新**：2026-03-15
**技能版本**：1.0.1
**维护者**：Steph Ango ([GitHub](https://github.com/kepano))

*使用这些技能，让您的 Obsidian 工作流更加高效！*