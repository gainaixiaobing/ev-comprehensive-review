#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qa_env.py — 准备报告质检用的隔离 Python 环境（pymupdf + pillow）。

默认位置：系统临时目录下的 evqa（Windows: %TEMP%\\evqa，macOS/Linux: /tmp/evqa）。
可用 EV_QA_VENV 覆盖，例如放到仓库外的固定目录避免重复安装。
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

DEPS = ("pymupdf", "pillow")


def venv_dir() -> Path:
    override = os.environ.get("EV_QA_VENV")
    return Path(override).expanduser() if override else Path(tempfile.gettempdir()) / "evqa"


def venv_python(root: Path | None = None) -> Path:
    root = root or venv_dir()
    return root / ("Scripts/python.exe" if os.name == "nt" else "bin/python3")


def has_deps(python: Path) -> bool:
    result = subprocess.run(
        [str(python), "-c", "import pymupdf, PIL"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0


def ensure() -> Path:
    """确保 venv 存在且装好依赖，返回 venv 的 python 路径。"""
    python = venv_python()
    if python.is_file() and has_deps(python):
        return python
    root = venv_dir()
    try:
        if not python.is_file():
            print(f"创建质检环境：{root}", file=sys.stderr)
            subprocess.run([sys.executable, "-m", "venv", str(root)], check=True)
        print("安装 pymupdf / pillow（首次运行，稍等）…", file=sys.stderr)
        subprocess.run([str(python), "-m", "pip", "install", "-q", *DEPS], check=True)
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            "准备质检环境失败。可手动执行：\n"
            f'  "{sys.executable}" -m venv "{root}"\n'
            f'  "{python}" -m pip install pymupdf pillow\n'
            "或用 EV_QA_VENV 指定一个已有环境。"
        ) from exc
    if not has_deps(python):
        raise SystemExit(f"质检环境仍缺少依赖：{python}")
    return python


def main() -> None:
    print(ensure())


if __name__ == "__main__":
    main()
