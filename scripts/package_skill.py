#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
package_skill.py — 把根目录的 scripts / templates / references 组装成可安装的 Agent Skill 包。

用法:
    python scripts/package_skill.py [--out dist]

产物:
    dist/ev-comprehensive-review/
      ├── SKILL.md        # 来自 references/SKILL.md（技能正本）
      ├── scripts/        # 报告流水线 + 成本计算器
      ├── templates/      # 设计系统 CSS + 版式 + 车辆图片
      └── references/     # 规则文档 + 参数 + 内容规格（不含重复的 SKILL.md）

根目录是唯一源头；发布/安装前跑一次本脚本，再把 dist/ev-comprehensive-review 复制到各工具的技能目录。
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NAME = "ev-comprehensive-review"
COPY_DIRS = ("scripts", "templates", "references")
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def package(out_dir: str | None = None) -> Path:
    target = Path(out_dir).resolve() / NAME if out_dir else REPO / "dist" / NAME
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    skill_md = REPO / "references" / "SKILL.md"
    shutil.copy2(skill_md if skill_md.is_file() else REPO / "SKILL.md", target / "SKILL.md")
    for name in COPY_DIRS:
        shutil.copytree(REPO / name, target / name, ignore=IGNORE)
    duplicate = target / "references" / "SKILL.md"
    if duplicate.exists():
        duplicate.unlink()
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="组装可安装的 ev-comprehensive-review 技能包")
    parser.add_argument("--out", help="输出根目录（默认仓库下 dist/）")
    args = parser.parse_args()
    target = package(args.out)
    files = sum(1 for path in target.rglob("*") if path.is_file())
    print(f"技能包已生成：{target}（{files} 个文件）")
    print("安装：cp -r dist/ev-comprehensive-review ~/.claude/skills/（或 ~/.agents/skills/）")


if __name__ == "__main__":
    main()