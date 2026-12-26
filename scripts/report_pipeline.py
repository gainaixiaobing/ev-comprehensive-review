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
单车型 spec 由 build_report.py 生成；mode="compare" 的双车 spec 由 build_compare.py 生成。
生成前会检查 query_date 距今是否超过 60 天、incentives note 是否含已过日期，有则打印警告但不阻断。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))

from chrome_pdf import print_pdf  # noqa: E402
import qa_env  # noqa: E402

DATE_RE = re.compile(r"(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})日?")


def resolve_spec(value: str) -> Path:
    path = Path(value)
    return (path if path.is_absolute() else REPO / path).resolve()


def parse_date(value) -> date | None:
    match = DATE_RE.search(str(value))
    if not match:
        return None
    try:
        return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
    except ValueError:
        return None


def incentive_warnings(incentives, source: str, today: date) -> list[str]:
    warnings = []
    for i, inc in enumerate(incentives or []):
        if not isinstance(inc, dict):
            continue
        for match in DATE_RE.finditer(str(inc.get("note", ""))):
            expired = parse_date(match.group(0))
            if expired and expired < today:
                name = inc.get("name", f"#{i + 1}")
                warnings.append(f"{source} incentives[{i}]「{name}」note 含已过日期 {expired.isoformat()}，权益可能已失效")
    return warnings


def freshness_warnings(spec_path: Path, spec: dict) -> list[str]:
    """检查 query_date 是否超 60 天、incentives note 是否含已过日期；只返回警告，不阻断。"""
    today = date.today()
    warnings: list[str] = []
    queries: list[tuple[str, str]] = []
    if spec.get("query_date"):
        queries.append((f"spec {spec_path.name}", str(spec["query_date"])))
    profile_paths = [spec["profile"]] if spec.get("profile") else []
    for side in ("a", "b"):
        vehicle = spec.get(side)
        if isinstance(vehicle, dict) and vehicle.get("profile"):
            profile_paths.append(vehicle["profile"])
    for rel in profile_paths:
        path = Path(rel) if Path(rel).is_absolute() else REPO / rel
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("query_date"):
            queries.append((f"profile {path.name}", str(data["query_date"])))
        warnings.extend(incentive_warnings(data.get("incentives"), f"profile {path.name}", today))
    if isinstance(spec.get("incentives"), list):
        warnings.extend(incentive_warnings(spec["incentives"], f"spec {spec_path.name}", today))
    for source, raw_date in queries:
        parsed = parse_date(raw_date)
        if parsed and (today - parsed).days > 60:
            warnings.append(f"{source} 的 query_date={raw_date} 距今 {(today - parsed).days} 天（>60 天），价格/权益可能过期，建议复核")
    return warnings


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
    spec_data = json.loads(spec.read_text(encoding="utf-8"))
    warnings = freshness_warnings(spec, spec_data)
    if warnings:
        print("⚠️ 时效提醒（不阻断生成）：")
        for warning in warnings:
            print("  - " + warning)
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
    builder = "build_compare.py" if spec_data.get("mode") == "compare" else "build_report.py"
    print(f"[1/4] 生成 HTML：{html}（{builder}）")
    subprocess.run([sys.executable, str(SCRIPTS / builder), str(spec), str(html)], check=True)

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