#!/bin/bash
# make_report.sh — 一条命令出报告：spec.json → HTML → PDF → 机械质检 → 逐页渲染图
# 用法: bash scripts/make_report.sh <spec.json> <output.pdf> [工作目录]
# 之后只需打开 <工作目录>/qa/contact_sheet.png 看一眼版式（机械质检会直接列出需要处理的页）。
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SPEC="${1:?用法: make_report.sh <spec.json> <output.pdf> [工作目录]}"
OUT="${2:?缺少输出 PDF 路径}"
WORK="${3:-/tmp/ev-report-work}"

mkdir -p "$WORK" "$(dirname "$OUT")"
rm -rf "$WORK/templates" "$WORK/qa"
cp -R "$ROOT/templates" "$WORK/templates"          # HTML 里的图片按相对路径 templates/assets/ 引用

python3 "$ROOT/scripts/build_report.py" "$SPEC" "$WORK/report.html"
bash "$ROOT/scripts/generate.sh" "$WORK/report.html" "$OUT"
bash "$ROOT/scripts/qa.sh" "$OUT" "$WORK/qa" > "$WORK/qa.log" 2>&1 || { tail -20 "$WORK/qa.log"; exit 1; }

echo "--- 机械质检 ---"
/tmp/evqa/bin/python3 "$ROOT/scripts/qa_check.py" "$OUT" "$SPEC" || true
echo "预览图: $WORK/qa/contact_sheet.png"
