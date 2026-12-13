#!/bin/bash
# qa.sh — 兼容入口（macOS / Linux）：PDF → 逐页 PNG + contact sheet。
# 跨平台直接调用: python scripts/qa_render.py <report.pdf> [输出目录]
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 "$ROOT/scripts/qa_render.py" "$@"
