#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
regression.py — 购车评测报告回归：关键金额/成本 + PDF 页数与机械质检 + 新车型骨架模板。

用法:
    python scripts/regression.py              # 全量（含生成 PDF，约 20–30 秒）
    python scripts/regression.py --skip-pdf   # 只跑数值与骨架检查（CI 无浏览器时用）

覆盖：
  1. 秦L DM-i（插混单车 + 10 年生命周期成本）—— 落地价三档 / 三充电条件净持有 / 每公里能源成本 / 购置税
  2. 钛7 EV 675KM 后驱（纯电单车 + 生命周期）—— 落地价三档 / 两充电条件净持有与用车成本 / 乐观保守区间
  3. 钛7 EV vs 小鹏 G7（双车对比）—— 价差 / 九维分数 / 加权产品力 / 胜者 / 场景胜者 / 最终结论，对齐基线
  4. new_car.py 的 ev / phev 模板骨架生成 + 结构校验
每个用例还会用 report_pipeline.py --strict 生成一次 PDF，校验页数与机械质检。

基线文件：references/regression-*.json（对比失败会打印「字段 / 实际 / 基线」）。
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))

import build_compare as bc  # noqa: E402
import build_report as br  # noqa: E402
import render_lifecycle as rl  # noqa: E402

DIM_KEYS = ("efficiency", "powertrain", "chassis", "safety", "adss", "cockpit", "design", "engineering", "reliability")
SCENARIO_KEYS = ("city", "highway", "family", "winter_ice", "camping", "charging_weak",
                 "adass_demand", "comfort", "driving_joy", "hold_5y_plus")


def money(value: int | float) -> int:
    return int(round(value))


def qinl_checks(spec: dict, P: dict, R: dict, baseline: dict) -> list[tuple[str, object, object]]:
    life = baseline["lifecycle_baseline"]
    checks = [
        ("购置税", R["home"]["landed"]["purchase_tax"], baseline["price_2026_12"]["purchase_tax_rmb"]),
        ("落地价·无旧车全款", rl.build(P, "no_old_car", "home")["landed"]["landed_cash_only"],
         life["landed_no_old_car_full_cash_rmb"]),
        ("落地价·置换", rl.build(P, "tradein", "home")["landed"]["landed_cash_only"], life["landed_tradein_rmb"]),
        ("落地价·报废", rl.build(P, "scrappage", "home")["landed"]["landed_cash_only"], life["landed_scrappage_rmb"]),
    ]
    for mode, expected in life["net_cost_10y_rmb_no_old_car"].items():
        if mode in R:
            checks.append((f"10 年净持有·{mode}", R[mode]["rows"][-1]["net_cost"], expected))
    for mode, expected in life["energy_cost_per_km_rmb"].items():
        if mode in R:
            checks.append((f"每公里能源成本·{mode}", round(R[mode]["rows"][0]["energy"]["per_km"], 3), expected))
    return checks


def tai7_checks(spec: dict, P: dict, R: dict, baseline: dict) -> list[tuple[str, object, object]]:
    checks = [
        ("购置税", R["home"]["landed"]["purchase_tax"], baseline["purchase"]["purchase_tax_paid"]),
        ("落地价·无旧车全款", rl.build(P, "no_old_car", "home")["landed"]["landed_cash_only"],
         baseline["landed_cash"]["no_old_car"]),
        ("落地价·置换", rl.build(P, "tradein", "home")["landed"]["landed_cash_only"], baseline["landed_cash"]["tradein"]),
        ("落地价·报废", rl.build(P, "scrappage", "home")["landed"]["landed_cash_only"], baseline["landed_cash"]["scrappage"]),
    ]
    for mode, expected in baseline["net_cost_10y"].items():
        if mode in R:
            checks.append((f"10 年净持有·{mode}", R[mode]["rows"][-1]["net_cost"], expected))
            checks.append((f"10 年用车成本·{mode}", R[mode]["rows"][-1]["cum_running"],
                           baseline["running_cost_10y"][mode]))
    for mode, expected in baseline["energy_per_km"].items():
        if mode in R:
            checks.append((f"每公里能源成本·{mode}", round(R[mode]["rows"][0]["energy"]["per_km"], 3), expected))
    for scenario, values in baseline["net_cost_10y_scenarios"].items():
        for mode, expected in values.items():
            if mode in R:
                result = rl.build(P, "no_old_car", mode, scenario)
                checks.append((f"{scenario}·{mode}", result["rows"][-1]["net_cost"], expected))
    return checks


def compare_checks(spec: dict, ctx: dict, baseline: dict) -> list[tuple[str, object, object]]:
    checks = [
        ("价差（元）", ctx["price_gap"], f"{baseline['price_gap']['raw']:,}"),
        ("价差（万元）", ctx["price_gap_wan"], f"{baseline['price_gap']['raw'] / 10000:.1f}"),
        ("A 产品力加权分", ctx["a_product"], str(bc._product_score(baseline["vehicles"]["A"]["scores"]))),
        ("B 产品力加权分", ctx["b_product"], str(bc._product_score(baseline["vehicles"]["B"]["scores"]))),
        ("最终结论", spec["final"]["v"], baseline["final_verdict"]["type"]),
    ]
    for side, dim_key in (("A", "a"), ("B", "b")):
        for i, key in enumerate(DIM_KEYS):
            checks.append((f"{side} 维度{i + 1}·{key}", spec["dimensions"][i][dim_key],
                           baseline["vehicles"][side]["scores"][key]))
    winner_keys = ("product", "price", "longterm", "city", "tough", "smart")
    checks.append(("胜者列表", "|".join(w["v"] for w in spec["winners"]),
                   "|".join(baseline["winners"][key] for key in winner_keys)))
    checks.append(("场景胜者列表", "|".join(s["winner"] for s in spec["scenarios"]),
                   "|".join(baseline["scenario"][key] for key in SCENARIO_KEYS)))
    return checks


CASES = [
    {
        "name": "秦L DM-i 2026款 128KM领先型",
        "spec": "references/specs/qinl-dm-i.json",
        "baseline": "references/regression-qinl-dm-i.json",
        "checks": qinl_checks,
    },
    {
        "name": "钛7 EV 675KM 后驱闪充版",
        "spec": "references/specs/tai7-ev-675-rwd.json",
        "baseline": "references/regression-tai7-ev.json",
        "checks": tai7_checks,
    },
    {
        "name": "方程豹钛7 EV vs 小鹏 G7（双车对比）",
        "kind": "compare",
        "spec": "references/specs/tai7-vs-g7.json",
        "baseline": "references/regression-tai7-g7.json",
        "checks": compare_checks,
    },
]


def run_pdf(spec_path: Path, work: Path) -> tuple[bool, str]:
    pdf = work / "report.pdf"
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / "report_pipeline.py"), str(spec_path), str(pdf), str(work), "--strict"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0 or not pdf.is_file():
        tail = "\n".join(proc.stdout.strip().splitlines()[-6:])
        return False, tail
    return True, f"{pdf.stat().st_size:,} bytes"


SCAFFOLD_CASES = [
    ("ev", "reg-ev-scaffold", "回归测试 纯电车型 2026款 675KM"),
    ("phev", "reg-phev-scaffold", "回归测试 插混车型 2026款 128KM领先型"),
]


def scaffold_checks() -> tuple[int, list[str]]:
    """校验 new_car.py 的 ev / phev 模板都能生成骨架并通过结构校验（防止模板字段缺失回归）。"""
    passed, failures = 0, []
    with tempfile.TemporaryDirectory(prefix="ev-scaffold-reg-") as out:
        for template, slug, name in SCAFFOLD_CASES:
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "new_car.py"), slug, "--name", name,
                 "--template", template, "--out-dir", out, "--force"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            ref_dir = Path(out) / "references"
            ok = (proc.returncode == 0 and (ref_dir / "specs" / f"{slug}.json").is_file()
                  and (ref_dir / f"{slug}-lifecycle.json").is_file())
            if ok:
                passed += 1
                print(f"  ✓ new_car.py --template {template}：骨架生成 + 结构校验通过")
            else:
                failures.append(f"new_car.py --template {template} 骨架生成失败")
                print(f"  ✗ new_car.py --template {template}")
                print("    " + "\n    ".join(proc.stdout.strip().splitlines()[-8:]))
    return passed, failures


def main() -> None:
    parser = argparse.ArgumentParser(description="报告回归测试")
    parser.add_argument("--skip-pdf", action="store_true", help="只跑数值检查，不生成 PDF")
    args = parser.parse_args()

    failures: list[str] = []
    extracted = 0
    for case in CASES:
        print(f"\n== {case['name']} ==")
        spec_path = REPO / case["spec"]
        baseline = json.loads((REPO / case["baseline"]).read_text(encoding="utf-8"))
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        case_failed = 0
        if case.get("kind") == "compare":
            ctx = bc.prepare(spec)
            checks = case["checks"](spec, ctx, baseline)
        else:
            P, R, _OPT, _CON, _refs, _main, _landed, _ctx = br.prepare(spec)
            checks = case["checks"](spec, P, R, baseline)
        for label, actual, expected in checks:
            if isinstance(actual, str) or isinstance(expected, str):
                passed = str(actual) == str(expected)
            elif isinstance(expected, float) and abs(expected) < 100:
                passed = abs(float(actual) - expected) <= 0.0005
            else:
                passed = money(actual) == money(expected)
            if not passed:
                case_failed += 1
                print(f"  ✗ {label}: 实际 {actual} ≠ 基线 {expected}")
            else:
                extracted += 1
        print(f"  数值检查：{len(checks) - case_failed} 通过 / {case_failed} 失败")

        if not args.skip_pdf:
            work = Path(tempfile.gettempdir()) / "ev-regression" / spec_path.stem
            ok, detail = run_pdf(spec_path, work)
            print(f"  PDF 回归：{'✓ ' + detail if ok else '✗ 失败'}")
            if not ok:
                case_failed += 1
                print("    " + detail.replace("\n", "\n    "))

        if case_failed:
            failures.append(f"{case['name']}：{case_failed} 项失败")

    print("\n== 新车型骨架模板 ==")
    scaffold_passed, scaffold_failures = scaffold_checks()
    failures.extend(scaffold_failures)

    print("\n--- 汇总 ---")
    print(f"数值断言：{extracted} 项通过")
    print(f"骨架模板断言：{scaffold_passed} 项通过")
    print(f"合计：{extracted + scaffold_passed} 项断言通过")
    if failures:
        print("失败：")
        for failure in failures:
            print("  - " + failure)
        sys.exit(1)
    print("全部回归通过。")


if __name__ == "__main__":
    main()
