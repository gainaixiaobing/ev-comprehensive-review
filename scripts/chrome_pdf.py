#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
chrome_pdf.py — 跨平台把 HTML 打印成 A4 竖版 PDF（Chrome / Edge headless）。

用法:
    python scripts/chrome_pdf.py <input.html> <output.pdf>
    python scripts/chrome_pdf.py <input.html> <output.pdf> --browser "C:/.../chrome.exe"

浏览器查找顺序：--browser → 环境变量 CHROME_PATH → Chrome → Edge → Linux 常见命令。
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

WINDOWS_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
MAC_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]
LINUX_NAMES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"]


def find_browser(explicit: str | None = None) -> str:
    """返回可用的 Chrome/Edge 可执行文件路径。"""
    for candidate in (explicit, os.environ.get("CHROME_PATH")):
        if candidate and Path(candidate).is_file():
            return str(candidate)
    for candidate in WINDOWS_CANDIDATES + MAC_CANDIDATES:
        if Path(candidate).is_file():
            return candidate
    for name in LINUX_NAMES:
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("找不到 Chrome/Edge：请先安装，或用 CHROME_PATH 指定浏览器路径。")


def print_pdf(html: str | Path, pdf: str | Path, browser: str | None = None) -> Path:
    """把本地 HTML 打印为 PDF；PDF 未生成时抛 SystemExit。"""
    html_path = Path(html).resolve()
    pdf_path = Path(pdf).resolve()
    if not html_path.is_file():
        raise SystemExit(f"HTML 不存在：{html_path}")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    if pdf_path.exists():
        pdf_path.unlink()

    exe = find_browser(browser)
    # 独立 profile，避免和用户正在运行的 Chrome 抢默认配置（也避免 headless 复用挂起）。
    profile = Path(tempfile.mkdtemp(prefix="ev-chrome-"))
    cmd = [
        exe,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--print-to-pdf-no-header",
        f"--user-data-dir={profile}",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    try:
        subprocess.run(cmd, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.time() + 20
        while time.time() < deadline:
            if pdf_path.is_file() and pdf_path.stat().st_size > 0:
                return pdf_path
            time.sleep(0.2)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    raise SystemExit(f"PDF 未生成：{pdf_path}\n浏览器：{exe}")


def main() -> None:
    parser = argparse.ArgumentParser(description="HTML → PDF（Chrome/Edge headless）")
    parser.add_argument("html", help="输入 HTML")
    parser.add_argument("pdf", help="输出 PDF")
    parser.add_argument("--browser", help="浏览器可执行文件路径（默认自动查找）")
    args = parser.parse_args()
    out = print_pdf(args.html, args.pdf, args.browser)
    print(f"OK: {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
