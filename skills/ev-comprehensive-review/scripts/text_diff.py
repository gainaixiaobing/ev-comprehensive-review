#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
text_diff.py — 逐页比较两份 PDF 的正文（忽略空白），只输出有差异的句子。
用途：改版式或迁移生成脚本后，确认报告内容没有被意外改动。
用法: /tmp/evqa/bin/python3 scripts/text_diff.py <旧.pdf> <新.pdf>
"""
import difflib
import re
import sys

import pymupdf


def sentences(pdf):
    out = []
    with pymupdf.open(pdf) as doc:
        for i, page in enumerate(doc, 1):
            text = re.sub(r"\s+", "", page.get_text())
            out.append([s for s in re.split(r"(?<=[。；：])", text) if s])
    return out


def main():
    old, new = sentences(sys.argv[1]), sentences(sys.argv[2])
    if len(old) != len(new):
        print(f"页数不同：旧 {len(old)} 页，新 {len(new)} 页")
    for i, (a, b) in enumerate(zip(old, new), 1):
        diff = [d for d in difflib.unified_diff(a, b, lineterm="", n=0) if d[:1] in "+-" and d[:3] not in ("+++", "---")]
        if diff:
            print(f"— P{i}")
            for d in diff:
                print("  " + d)
    print("比较完成")


if __name__ == "__main__":
    main()
