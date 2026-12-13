#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_sync.py — 仓库根目录与技能包副本的一致性检查（scripts / templates / references）。

用法:
    python scripts/check_sync.py          # 只检查，不一致时退出码 1
    python scripts/check_sync.py --fix    # 以根目录为准，覆盖技能包副本

背景：同一套脚本/模板/数据在根目录和 skills/ev-comprehensive-review/ 各存一份，
历史上已经出现过回归基线漂移（8841 vs 8840）。改完根目录后跑一次本脚本。
"""
from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "ev-comprehensive-review"
DIRS = ("scripts", "templates", "references")
IGNORE_PARTS = {"__pycache__", ".DS_Store"}
IGNORE_SUFFIXES = {".pyc"}


def list_files(root: Path) -> set[Path]:
    return {
        path.relative_to(root)
        for path in root.rglob("*")
        if path.is_file()
        and not any(part in IGNORE_PARTS for part in path.parts)
        and path.suffix not in IGNORE_SUFFIXES
    }


def extra_files() -> list[str]:
    """技能包独有、根目录没有的文件（例如技能专用的规则拆分页），不算不一致。"""
    extras: list[str] = []
    for name in DIRS:
        root, mirror = REPO / name, SKILL / name
        if not mirror.is_dir():
            continue
        for rel in sorted(list_files(mirror) - list_files(root)):
            extras.append(f"{name}/{rel.as_posix()}")
    return extras


def compare() -> list[str]:
    problems: list[str] = []
    for name in DIRS:
        root, mirror = REPO / name, SKILL / name
        if not mirror.is_dir():
            problems.append(f"技能包缺少目录 {name}/")
            continue
        root_files, mirror_files = list_files(root), list_files(mirror)
        for rel in sorted(root_files - mirror_files):
            problems.append(f"技能包缺少 {name}/{rel.as_posix()}")
        for rel in sorted(root_files & mirror_files):
            if not filecmp.cmp(root / rel, mirror / rel, shallow=False):
                problems.append(f"内容不一致 {name}/{rel.as_posix()}")
    return problems


def sync() -> int:
    copied = 0
    for name in DIRS:
        for rel in sorted(list_files(REPO / name)):
            source, target = REPO / name / rel, SKILL / name / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.is_file() or not filecmp.cmp(source, target, shallow=False):
                shutil.copy2(source, target)
                copied += 1
    print(f"已从根目录同步 {copied} 个文件到技能包。")
    return copied


def main() -> None:
    parser = argparse.ArgumentParser(description="检查根目录与技能包副本是否一致")
    parser.add_argument("--fix", action="store_true", help="以根目录为准覆盖技能包副本")
    args = parser.parse_args()

    if args.fix:
        sync()
    problems = compare()
    extras = extra_files()
    if extras:
        print("技能包独有（不参与同步）：")
        for extra in extras:
            print("  - " + extra)
    if problems:
        print("发现不一致：")
        for problem in problems:
            print("  - " + problem)
        print("处理：python scripts/check_sync.py --fix")
        sys.exit(1)
    print("一致性检查通过：scripts / templates / references 与技能包完全一致。")


if __name__ == "__main__":
    main()
