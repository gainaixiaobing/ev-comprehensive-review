#!/bin/bash
# generate.sh — 兼容入口（macOS / Linux）：HTML → PDF。
# 跨平台直接调用: python scripts/chrome_pdf.py <input.html> <output.pdf>
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 "$ROOT/scripts/chrome_pdf.py" "$@"
