#!/bin/bash

# 生成技能索引文档脚本
# 作者: Claude Code

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VAULT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OUTPUT_FILE="$VAULT_ROOT/skill_index_temp.md"
SKILLS_DIR="$VAULT_ROOT/.claude-code/skills"

# 初始化输出文件
cat > "$OUTPUT_FILE" << EOF
# 📦 项目技能完整索引

本文档列出了当前项目中安装的所有 Claude Code 技能。每个技能都链接到其详细文档（SKILL.md 文件）。

**最后更新**: $(date +"%Y-%m-%d %H:%M:%S")
**技能总数**:

## 技能分类索引

EOF

# 首先统计技能总数
SKILL_COUNT=$(find "$SKILLS_DIR" -maxdepth 2 -name "SKILL.md" -type f | wc -l)
sed -i "s/技能总数\*\*:.*/技能总数**: ${SKILL_COUNT}/" "$OUTPUT_FILE"

# 定义分类函数
categorize_skill() {
    local skill_name="$1"
    local skill_path="$2"

    case "$skill_name" in
        obsidian-*)
            echo "Obsidian 相关"
            ;;
        docx|pdf|pptx|xlsx|document-*)
            echo "文档处理"
            ;;
        algorithmic-art|canvas-design|image-enhancer|slack-gif-creator|theme-factory|video-downloader)
            echo "创意与媒体"
            ;;
        artifacts-builder|skill-creator|mcp-builder|webapp-testing|changelog-generator|developer-growth-analysis|claude-api|web-artifacts-builder|frontend-design)
            echo "开发工具"
            ;;
        competitive-ads-extractor|content-research-writer|twitter-algorithm-optimizer|domain-name-brainstormer|internal-comms|lead-research-assistant|meeting-insights-analyzer)
            echo "营销与写作"
            ;;
        file-organizer|invoice-organizer|raffle-winner-picker|tailored-resume-generator|defuddle|langsmith-fetch)
            echo "生产力工具"
            ;;
        connect*|composio-*)
            echo "自动化集成"
            ;;
        *)
            echo "其他技能"
            ;;
    esac
}

# 创建分类目录
declare -A categories
categories["Obsidian 相关"]=""
categories["文档处理"]=""
categories["创意与媒体"]=""
categories["开发工具"]=""
categories["营销与写作"]=""
categories["生产力工具"]=""
categories["自动化集成"]=""
categories["其他技能"]=""

# 处理每个技能文件
while IFS= read -r skill_file; do
    # 提取技能目录名
    skill_dir=$(dirname "$skill_file")
    skill_base=$(basename "$skill_dir")

    # 提取技能名称和描述
    name=$(awk '/^---$/ {if (++count == 2) exit} count == 1 && /^name:/ {print $2}' "$skill_file" | head -1)
    description=$(awk '/^---$/ {if (++count == 2) exit} count == 1 && /^description:/ {$1=""; print substr($0,2)}' "$skill_file" | head -1)

    # 如果没有提取到名称，使用目录名
    if [ -z "$name" ]; then
        name="$skill_base"
    fi

    # 如果没有提取到描述，使用默认
    if [ -z "$description" ]; then
        description="暂无详细描述"
    fi

    # 分类
    category=$(categorize_skill "$skill_base" "$skill_file")

    # 创建 wikilink 路径（相对 vault 根目录）
    wikilink_path="${skill_file#"$VAULT_ROOT"/}"

    # 构建技能条目
    skill_entry="- **[[${wikilink_path}|${name}]]** - ${description}"

    # 添加到对应分类
    categories["$category"]="${categories["$category"]}${skill_entry}"$'\n'

done < <(find "$SKILLS_DIR" -maxdepth 2 -name "SKILL.md" -type f | sort)

# 将分类内容写入文件
for category in "${!categories[@]}"; do
    content="${categories[$category]}"
    if [ -n "$content" ]; then
        echo "" >> "$OUTPUT_FILE"
        echo "### ${category}" >> "$OUTPUT_FILE"
        echo "" >> "$OUTPUT_FILE"
        echo "$content" >> "$OUTPUT_FILE"
    fi
done

# 添加使用说明
cat >> "$OUTPUT_FILE" << 'EOF'

## 使用说明

### 如何查看技能详情
1. 点击上面的技能链接即可跳转到对应的 SKILL.md 文件
2. SKILL.md 文件包含了技能的完整文档，包括使用方法、示例和注意事项
3. 使用 Obsidian 的反向链接功能可以查看哪些文档引用了该技能

### 技能调用方式
- **自动触发**: 在对话中提到相关关键词时，Claude 会自动使用对应技能
- **手动调用**: 在对话中明确指定技能名称，如"使用 artifacts-builder 创建..."
- **全局技能**: `simplify`、`loop`、`claude-api` 等技能在所有会话中都可用

### 添加新技能
要将新技能添加到项目中，可以将技能文件夹复制到 `.claude-code/skills/` 目录中，或使用技能市场安装。

## 技能位置
所有技能都安装在项目本地的 `.claude-code/skills/` 目录中：

```
.claude-code/skills/
├── obsidian-markdown/     # Obsidian Markdown 技能
├── obsidian-bases/        # Obsidian Bases 技能
├── json-canvas/           # JSON Canvas 技能
├── artifacts-builder/     # 前端工件构建器
├── skill-creator/         # 技能创建工具
└── ... (更多技能)
```

## 注意事项
1. 这些技能仅在当前项目中有效
2. 启动 Claude Code 时需要在本目录中运行
3. 技能会自动加载，无需额外配置
4. 可以在对话中明确指定使用哪个技能

## 更新日志
- 2026-03-15: 创建技能索引文档

> 提示：使用 Obsidian 的图谱视图可以可视化技能之间的关联。
EOF

echo "技能索引文档已生成到: $OUTPUT_FILE"
echo "现在可以使用 obsidian cli 创建笔记"