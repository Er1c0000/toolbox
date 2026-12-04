#!/usr/bin/env python3
"""将本仓库的 AI 全局规则与通用 Skills 同步到本机 Codex / Gemini / Claude 用户目录。

用法：
  python sync.py                  # 同步规则与 skills（仅处理本机已存在的工具目录）
  python sync.py --dry-run        # 预览变更，不写入文件
  python sync.py --rules-only     # 只同步全局规则，不同步 skills
  python sync.py --create-missing # 工具目录不存在时也自动创建并写入
"""

from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent
TOOLBOX_ROOT = CONFIG_DIR.parent
RULES_TEMPLATE = CONFIG_DIR / "GLOBAL_RULES.md"
SKILLS_SRC = CONFIG_DIR / "skills"

IGNORE_NAMES = {".git", "__pycache__", ".DS_Store", "Thumbs.db"}


def get_targets(home: Path) -> list[dict[str, Path | str]]:
    return [
        {
            "name": "Codex",
            "base_dir": home / ".codex",
            "rule_file": home / ".codex" / "AGENTS.md",
            "skills_dir": home / ".codex" / "skills",
        },
        {
            "name": "Gemini",
            "base_dir": home / ".gemini",
            "rule_file": home / ".gemini" / "GEMINI.md",
            "skills_dir": home / ".gemini" / "config" / "skills",
        },
        {
            "name": "Claude",
            "base_dir": home / ".claude",
            "rule_file": home / ".claude" / "CLAUDE.md",
            "skills_dir": home / ".claude" / "skills",
        },
    ]


def render_rules() -> str:
    text = RULES_TEMPLATE.read_text(encoding="utf-8")
    # 替换为当前机器上 toolbox 的真实路径，并规范为当前系统分隔符
    exp_readme = str(TOOLBOX_ROOT / "AI工作流与经验" / "README.md")
    text = text.replace("{TOOLBOX_ROOT}/AI工作流与经验/README.md", exp_readme)
    text = text.replace("{TOOLBOX_ROOT}", str(TOOLBOX_ROOT))
    return text.rstrip() + "\n"


def sync_file(dst: Path, content: str, dry_run: bool) -> str:
    if dst.exists():
        old = dst.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        if old == content:
            return "未变化"
        status = "更新"
    else:
        status = "新建"

    if not dry_run:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(content, encoding="utf-8", newline="\n")
    return status


def copy_skill_tree(src: Path, dst: Path, dry_run: bool) -> tuple[int, int]:
    """增量同步单个 skill 目录：只新增或更新变动文件，不删除目标已有无关目录（如 .git）。"""
    updated = 0
    unchanged = 0
    for item in src.rglob("*"):
        if any(part in IGNORE_NAMES for part in item.parts):
            continue
        if item.is_dir():
            continue
        rel = item.relative_to(src)
        target_file = dst / rel
        src_bytes = item.read_bytes()
        if target_file.exists() and target_file.read_bytes() == src_bytes:
            unchanged += 1
            continue
        updated += 1
        if not dry_run:
            target_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target_file)
    return updated, unchanged


def main() -> int:
    parser = argparse.ArgumentParser(description="同步 AI 全局规则与通用 Skills")
    parser.add_argument("--dry-run", action="store_true", help="仅预览变更，不写入文件")
    parser.add_argument("--rules-only", action="store_true", help="只同步全局规则文件")
    parser.add_argument(
        "--create-missing",
        action="store_true",
        help="即使目标工具目录尚不存在，也创建并同步",
    )
    args = parser.parse_args()

    if not RULES_TEMPLATE.exists():
        print(f"[错误] 找不到规则模板：{RULES_TEMPLATE}")
        return 1

    rendered_rules = render_rules()
    home = Path.home()
    skill_dirs = (
        sorted(p for p in SKILLS_SRC.iterdir() if p.is_dir() and p.name not in IGNORE_NAMES)
        if SKILLS_SRC.exists()
        else []
    )

    mode = "预览模式 (--dry-run)" if args.dry_run else "执行同步"
    print(f"=== AI 全局配置同步（{mode}）===")
    print(f"仓库根目录：{TOOLBOX_ROOT}")
    print(f"用户目录：  {home}\n")

    for target in get_targets(home):
        name = str(target["name"])
        base_dir = Path(target["base_dir"])
        rule_file = Path(target["rule_file"])
        skills_dir = Path(target["skills_dir"])

        if not base_dir.exists() and not args.create_missing:
            print(f"[{name}] 跳过（未检测到目录 {base_dir}；如需强制创建请加 --create-missing）")
            continue

        rule_status = sync_file(rule_file, rendered_rules, args.dry_run)
        print(f"[{name}] 规则 -> {rule_file} ({rule_status})")

        if not args.rules_only and skill_dirs:
            for sdir in skill_dirs:
                dst_skill = skills_dir / sdir.name
                upd, unch = copy_skill_tree(sdir, dst_skill, args.dry_run)
                if upd > 0:
                    print(f"        Skill `{sdir.name}` -> {dst_skill} (更新 {upd} 个文件)")
                else:
                    print(f"        Skill `{sdir.name}` -> 已是最新 ({unch} 个文件)")

    print("\n=== 新电脑手动核对清单（不同步密钥与本机路径）===")
    print("1. 登录各工具账号（Codex / Gemini Antigravity / Claude），切勿把 auth/oauth 凭证放进 Git。")
    print("2. 检查 ~/.codex/config.toml 核心偏好：")
    print('     model_reasoning_effort = "medium"')
    print("     model_auto_compact_token_limit = 200000")
    print("3. 检查 Zed / Antigravity 默认思考挡位为 medium（不常驻 Extra），遇瓶颈再临时切 high。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
