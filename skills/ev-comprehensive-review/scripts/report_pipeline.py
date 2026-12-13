#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
report_pipeline.py — 一条命令出报告（Windows / macOS / Linux）：
spec.json → HTML → PDF → 机械质检 → 逐页渲染图 + contact sheet。

用法:
    python scripts/report_pipeline.py <spec.json> <输出.pdf> [工作目录]
    python scripts/report_pipeline.py references/specs/qinl-dm-i.json reports/秦L.pdf

依赖：Python 3.9+、Chrome 或 Edge；pymupdf/pillow 首次运行自动装进临时 venv。
--strict：机械质检有硬性告警时返回非零退出码（适合 CI）。
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))

from chrome_pdf import print_pdf  # noqa: E402
import qa_env  # noqa: E402


def resolve_spec(value: str) -> Path:
    path = Path(value)
    return (path if path.is_absolute() else REPO / path).resolve()


def main() -> None:
    parser = argparse.ArgumentParser(description="spec → PDF 全流程")
    parser.add_argument("spec", help="内容规格 JSON（相对仓库根或绝对路径）")
    parser.add_argument("output", help="输出 PDF 路径")
    parser.add_argument("work", nargs="?", help="工作目录（默认系统临时目录/ev-report-work）")
    parser.add_argument("--strict", action="store_true", help="机械质检失败时返回非零退出码")
    args = parser.parse_args()

    spec = resolve_spec(args.spec)
    if not spec.is_file():
        raise SystemExit(f"spec 不存在：{spec}")
    output = Path(args.output).resolve()
    work = Path(args.work).resolve() if args.work else Path(tempfile.gettempdir()) / "ev-report-work"
    work.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)

    # HTML 里的图片按 templates/assets/ 相对引用，工作目录要有一份模板。
    templates = work / "templates"
    if templates.exists():
        shutil.rmtree(templates)
    shutil.copytree(REPO / "templates", templates)

    html = work / "report.html"
    print(f"[1/4] 生成 HTML：{html}")
    subprocess.run([sys.executable, str(SCRIPTS / "build_report.py"), str(spec), str(html)], check=True)

    print("[2/4] 打印 PDF…")
    pdf = print_pdf(html, output)
    print(f"      OK: {pdf} ({pdf.stat().st_size:,} bytes)")

    print("[3/4] 机械质检…")
    python = qa_env.ensure()
    check = subprocess.run([str(python), str(SCRIPTS / "qa_check.py"), str(pdf), str(spec)], check=False)

    print("[4/4] 渲染逐页图 + contact sheet…")
    render = subprocess.run(
        [str(python), str(SCRIPTS / "qa_render.py"), str(pdf), str(work / "qa")],
        check=False,
    )

    print("\n--- 结果 ---")
    print(f"PDF      : {pdf}")
    print(f"预览图   : {work / 'qa' / 'contact_sheet.png'}")
    print(f"工作目录 : {work}")
    if render.returncode != 0:
        raise SystemExit("渲染预览失败，请查看上方输出。")
    if check.returncode != 0:
        print("机械质检有告警：需要处理的页已列在上方；确认无碍可忽略，CI 可加 --strict。")
        if args.strict:
            raise SystemExit(1)
    else:
        print("机械质检通过。")


if __name__ == "__main__":
    main()
