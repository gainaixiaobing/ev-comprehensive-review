#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qa_render.py — PDF 逐页渲染 PNG + contact sheet（跨平台）。

用法:
    python scripts/qa_render.py <report.pdf> [输出目录]
默认输出目录：系统临时目录下的 ev-pdf-qa。
首次运行会自动准备 pymupdf/pillow（见 qa_env.py）。
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

SHEET_WIDTH = 420
COLS = 4
GAP = 12
LABEL_H = 26


def ensure_runtime() -> None:
    try:
        import PIL  # noqa: F401
        import pymupdf  # noqa: F401
        return
    except ImportError:
        pass
    if os.environ.get("EV_QA_REEXEC") == "1":
        raise SystemExit("缺少 pymupdf/pillow，自动环境不可用；请运行 python scripts/qa_env.py 排查。")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from qa_env import ensure

    python = ensure()
    env = dict(os.environ, EV_QA_REEXEC="1")
    os.execve(str(python), [str(python), str(Path(__file__).resolve()), *sys.argv[1:]], env)


def render_pdf(pdf: Path, out: Path) -> int:
    import pymupdf

    out.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(pdf) as doc:
        for index, page in enumerate(doc, 1):
            pix = page.get_pixmap(dpi=100)
            pix.save(str(out / f"p{index:02d}.png"))
        return doc.page_count


def make_contact_sheet(out: Path) -> Path:
    from PIL import Image, ImageDraw

    files = sorted(out.glob("p*.png"))
    if not files:
        raise SystemExit(f"没有渲染页：{out}")
    thumbs = []
    for file in files:
        image = Image.open(file)
        height = int(image.height * SHEET_WIDTH / image.width)
        thumbs.append(image.resize((SHEET_WIDTH, height)))
    rows = (len(thumbs) + COLS - 1) // COLS
    width = COLS * (SHEET_WIDTH + GAP) + GAP
    height = rows * (thumbs[0].height + LABEL_H + GAP) + GAP
    sheet = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(sheet)
    for index, thumb in enumerate(thumbs):
        row, col = divmod(index, COLS)
        x = GAP + col * (SHEET_WIDTH + GAP)
        y = GAP + row * (thumb.height + LABEL_H + GAP)
        sheet.paste(thumb, (x, y))
        draw.text((x + 2, y + thumb.height + 4), f"P{index + 1}", fill="black")
    target = out / "contact_sheet.png"
    sheet.save(target)
    return target


def main() -> None:
    ensure_runtime()
    parser = argparse.ArgumentParser(description="PDF → 逐页 PNG + contact sheet")
    parser.add_argument("pdf", help="报告 PDF")
    parser.add_argument("outdir", nargs="?", help="输出目录（默认临时目录/ev-pdf-qa）")
    args = parser.parse_args()

    pdf = Path(args.pdf).resolve()
    if not pdf.is_file():
        raise SystemExit(f"PDF 不存在：{pdf}")
    out = Path(args.outdir).resolve() if args.outdir else Path(tempfile.gettempdir()) / "ev-pdf-qa"

    pages = render_pdf(pdf, out)
    print(f"页数: {pages}")
    print(f"渲染完成: {out}")
    sheet = make_contact_sheet(out)
    print(f"OK: {sheet}")
    print("接下来：先看 contact_sheet 全局节奏，再放大有疑问的 p*.png；数据口径另做人工核对。")


if __name__ == "__main__":
    main()
