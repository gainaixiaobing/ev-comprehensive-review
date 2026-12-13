#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
qa_check.py — 报告 PDF 的机械质检：页数、逐页填充率、溢出页、压页脚、残留占位符。
用法: python scripts/qa_check.py <report.pdf> <spec.json>
（首次运行建议走 scripts/report_pipeline.py，会自动准备 pymupdf 环境。）
只做机器能判断的事；视觉与数据口径仍需看 contact_sheet 与逐页图（qa_render.py 负责）。
退出码：有硬性告警（页数不符 / 溢出页 / 压页脚 / 残留占位符）时为 1。
"""
import json
import os
import re
import sys

try:  # pymupdf 1.24+ 推荐包名；旧环境仍可能只有 fitz
    import pymupdf as fitz
except ImportError:  # pragma: no cover
    try:
        import fitz
    except ImportError:
        print("缺少 pymupdf：请运行 python scripts/report_pipeline.py，或 python scripts/qa_env.py 准备环境。")
        sys.exit(2)

MM = 72 / 25.4
TOP = 14 * MM            # 页面上边距
FOOT_TOP = None          # 页脚文字上沿（运行时按最后一页页脚实测）


def footer_top(doc):
    """页脚是每页最底部的一行小字：取各页最下方文字块上沿的中位数。"""
    tops = []
    for page in doc:
        blocks = [b for b in page.get_text("blocks") if b[4].strip()]
        if blocks:
            tops.append(max(blocks, key=lambda b: b[3])[1])
    tops.sort()
    return tops[len(tops) // 2] - 2 if tops else doc[0].rect.height - 40


def main():
    pdf, spec_path = sys.argv[1], sys.argv[2]
    expect = json.load(open(spec_path, encoding="utf-8")).get("pages_expected", 9)
    doc = fitz.open(pdf)
    foot = footer_top(doc)
    hard, print_rows = [], []
    full_text = ""
    for i, page in enumerate(doc, 1):
        blocks = [b for b in page.get_text("blocks") if b[4].strip()]
        full_text += page.get_text()
        body = [b for b in blocks if b[1] < foot]
        bottom = max((b[3] for b in body), default=TOP)
        fill = (bottom - TOP) / (foot - TOP)
        tags = []
        if fill < 0.80 and i < len(doc):
            tags.append(f"下方留白 {1 - fill:.0%}")
        if fill < 0.15:
            tags.append("疑似溢出页")
        if any(b[3] > foot + 1 for b in body):
            tags.append("压到页脚")
        hard.extend(f"P{i} {t}" for t in tags if t in ("疑似溢出页", "压到页脚"))
        print_rows.append((i, fill, ", ".join(tags) or "—"))
    if doc.page_count != expect:
        hard.append(f"页数 {doc.page_count} ≠ 预期 {expect}")
    for bad in ("[[", "]]", "None", "nan"):
        if bad in full_text:
            hard.append(f"正文出现残留字符 {bad!r}")

    print(f"页数 {doc.page_count}（预期 {expect}）")
    for i, fill, tag in print_rows:
        print(f"  P{i}: 内容填充 {fill:.0%}  {tag}")
    if hard:
        print("需要处理：")
        for h in dict.fromkeys(hard):
            print("  - " + h)
        sys.exit(1)
    print("机械质检通过：无溢出页、未压页脚、无残留占位符。接下来只需看 contact_sheet 确认视觉效果。")


if __name__ == "__main__":
    main()
