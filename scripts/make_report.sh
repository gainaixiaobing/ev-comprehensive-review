#!/bin/bash
# make_report.sh — 兼容入口（macOS / Linux）。实际逻辑在 scripts/report_pipeline.py，
# Windows 直接在 PowerShell 里运行：python scripts/report_pipeline.py <spec.json> <输出.pdf>
# 用法: bash scripts/make_report.sh <spec.json> <output.pdf> [工作目录]
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 "$ROOT/scripts/report_pipeline.py" "$@"
