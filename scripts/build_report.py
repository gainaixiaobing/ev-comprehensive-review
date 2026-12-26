#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_report.py — 单车购车评测报告的通用生成器：一份 spec.json + 生命周期参数 → 报告 HTML
用法: python3 scripts/build_report.py <spec.json> <输出.html>
      一条命令出 PDF: bash scripts/make_report.sh <spec.json> <输出.pdf>
版式固定为 9 页（P1 评价体系 → P2 概览 → P3/P4 九维 → P5 落地价 → P6 逐年成本 → P7 对比与敏感性
→ P8 场景与决策 → P9 证据）。新车型只需填写 spec（references/specs/*.json），不用再写排版代码。
本文件只负责数据准备与占位符替换；9 页 HTML 拼装在 scripts/pages.py。
spec 里的所有文本都支持占位符（由计算结果替换），常用：
  [[landed]] [[landed_wan]] [[tradein_wan]] [[scrappage_wan]] [[save_tradein_wan]] [[save_scrappage_wan]]
  [[net_best_wan]] [[net_worst_wan]] [[best_mode]] [[worst_mode]] [[ref_wan]] [[gap_lo_wan]] [[gap_hi_wan]]
  [[pay_best]] [[pay_worst]] [[price_gap_wan]] [[tax]] [[tax_cut]]
  [[sum_fuel]] [[sum_elec]] [[sum_ins]] [[sum_tax]] [[sum_maint]] [[avg_main]] [[perkm_main]]
"""
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, REPO + "/scripts")
import lifecycle_cost as lc  # noqa: E402
import pages as pg  # noqa: E402
import render_lifecycle as rl  # noqa: E402


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def resolve(path):
    return path if os.path.isabs(path) else os.path.join(REPO, path)


def wan(n):
    return f"{n / 10000:.1f}"


def tokenize(obj, ctx):
    """递归替换 spec 文本中的 [[key]] 占位符；未知占位符直接报错，避免把占位符印进报告。"""
    if isinstance(obj, str):
        def rep(m):
            key = m.group(1)
            if key not in ctx:
                raise KeyError(f"spec 用了未定义的占位符 [[{key}]]")
            return str(ctx[key])
        return re.sub(r"\[\[(\w+)\]\]", rep, obj)
    if isinstance(obj, list):
        return [tokenize(x, ctx) for x in obj]
    if isinstance(obj, dict):
        return {k: tokenize(v, ctx) for k, v in obj.items()}
    return obj


def prepare(spec):
    """跑成本模型，并生成占位符上下文。"""
    P = lc.load_profile(resolve(spec["profile"]))
    modes = list(P["modes"])
    main = spec.get("main_mode", modes[0])
    R = {m: rl.build(P, "no_old_car", m) for m in modes}
    OPT = {m: rl.build(P, "no_old_car", m, "optimistic") for m in modes}
    CON = {m: rl.build(P, "no_old_car", m, "conservative") for m in modes}
    L = {b: rl.build(P, b, main)["landed"]["landed_cash_only"]
         for b in ("no_old_car", "tradein", "scrappage") if b in P["buyers"]}
    landed = L.get("no_old_car", R[main]["landed"]["landed_cash_only"])
    nets = {m: R[m]["rows"][-1]["net_cost"] for m in modes}
    best, worst = min(modes, key=lambda m: nets[m]), max(modes, key=lambda m: nets[m])
    refs = {}
    for r in spec.get("references", []):
        rp = lc.load_profile(resolve(r["profile"]))
        rm = r.get("mode", next(iter(rp["modes"])))
        refs[r["key"]] = {"prof": rp, "mode": rm, "res": rl.build(rp, r.get("buyer", "no_old_car"), rm),
                          "opt": rl.build(rp, r.get("buyer", "no_old_car"), rm, "optimistic"),
                          "con": rl.build(rp, r.get("buyer", "no_old_car"), rm, "conservative")}
    ctx = {"landed": f"{landed:,}", "landed_wan": wan(landed),
           "tradein_wan": wan(L.get("tradein", landed)), "scrappage_wan": wan(L.get("scrappage", landed)),
           "save_tradein_wan": wan(landed - L.get("tradein", landed)),
           "save_scrappage_wan": wan(landed - L.get("scrappage", landed)),
           "net_best_wan": wan(nets[best]), "net_worst_wan": wan(nets[worst]),
           "best_mode": spec["mode_labels"].get(best, best), "worst_mode": spec["mode_labels"].get(worst, worst),
           "tax": f"{R[main]['landed']['purchase_tax']:,}", "tax_cut": f"{R[main]['landed']['purchase_tax_cut']:,}"}
    for m in modes:
        ctx[f"net_{m}_wan"] = wan(nets[m])
        ctx[f"perkm_{m}"] = f"{R[m]['rows'][0]['energy']['per_km']:.2f}"
    for k, r in refs.items():
        rn = r["res"]["rows"][-1]["net_cost"]
        ctx[f"net_{k}_wan"], ctx[f"perkm_{k}"] = wan(rn), f"{r['res']['rows'][0]['energy']['per_km']:.2f}"
    ctx["ref_wan"] = ctx[f"net_{spec['gap_ref']}_wan"]
    ctx["gap_hi_wan"] = wan(refs[spec["gap_ref"]]["res"]["rows"][-1]["net_cost"] - nets[best])
    ctx["gap_lo_wan"] = wan(refs[spec["gap_ref"]]["res"]["rows"][-1]["net_cost"] - nets[worst])
    ref_landed = refs[spec["gap_ref"]]["res"]["landed"]["landed_cash_only"]
    ref_rows = refs[spec["gap_ref"]]["res"]["rows"]
    ref_avg = ref_rows[-1]["cum_running"] / len(ref_rows)
    ctx["ref_landed"], ctx["ref_avg"] = ref_landed, ref_avg
    price_gap = landed - ref_landed
    ctx["price_gap_wan"] = wan(price_gap)
    for tag, m in (("best", best), ("worst", worst)):
        model_rows = R[m]["rows"]
        avg = model_rows[-1]["cum_running"] / len(model_rows)
        ctx[f"pay_{tag}"] = f"{price_gap / (ref_avg - avg):.1f}" if ref_avg > avg else "—"
    rows = R[main]["rows"]
    if len(rows) != 10:
        raise SystemExit(
            f"当前报告版式按 10 年编制，但 profile 给的是 {len(rows)} 年；"
            "请先把模板与 spec 里的「10 年」文案改成对应年限。"
        )
    ctx.update({"sum_fuel": f"{sum(r['energy']['fuel_cost'] for r in rows):,}",
                "sum_elec": f"{sum(r['energy']['elec_cost'] for r in rows):,}",
                "sum_ins": f"{sum(r['insurance'] for r in rows):,}",
                "sum_tax": f"{sum(r['vessel_tax'] for r in rows):,}",
                "sum_maint": f"{sum(r['maintenance'] for r in rows):,}",
                "avg_main": f"{int(rows[-1]['cum_running'] / len(rows)):,}",
                "energy_main": f"{rows[0]['energy']['total']:,}",
                "perkm_main_raw": str(rows[0]["energy"]["per_km"]),
                "run10_main_wan": wan(rows[-1]["cum_running"]),
                "perkm_main": f"{rows[0]['energy']['per_km']:.2f}"})
    return P, R, OPT, CON, refs, main, landed, ctx


def build(spec):
    P, R, OPT, CON, refs, main, landed, ctx = prepare(spec)
    S = tokenize(spec, ctx)
    css = open(REPO + "/templates/ev-review-design.css", encoding="utf-8").read()
    pages = [
        pg.page1_evaluation(S),
        pg.page2_overview(S),
        pg.page3_dims_1(S),
        pg.page4_dims_2(S),
        pg.page5_landed(S, P, R, main, landed),
        pg.page6_lifecycle(S, ctx, R, main),
        pg.page7_modes(S, ctx, P, R, OPT, CON, refs, main, landed),
        pg.page8_scenario(S),
        pg.page9_evidence(S),
    ]
    html = ("<!doctype html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\"><title>" + S["title"] + "</title>"
            "<style>.page.p1{display:flex;flex-direction:column}.page.p1 .m-grid{flex:1}.page.p1 .m-card{display:flex;flex-direction:column;justify-content:center}</style><style>"
            + css + "</style></head><body>" + "".join(pages) + "</body></html>")
    return html, ctx


def main():
    values = [arg for arg in sys.argv[1:] if not arg.startswith("--")]
    flags = {arg for arg in sys.argv[1:] if arg.startswith("--")}
    if len(values) < 2:
        print(__doc__)
        sys.exit(1)
    spec = load(values[0])
    if "_scaffold" in spec and "--allow-scaffold" not in flags:
        raise SystemExit(
            "这是 new_car.py 生成的骨架文件，内容还是模板占位符。\n"
            "写完并核对后，删除 spec 里的 \"_scaffold\" 字段再出报告；"
            "只想检查结构可加 --allow-scaffold。"
        )
    html, ctx = build(spec)
    with open(values[1], "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"OK: {values[1]} | 落地价 {ctx['landed']} | 10 年净持有 {ctx['net_best_wan']}–{ctx['net_worst_wan']} 万 | 参照 {ctx['ref_wan']} 万")


if __name__ == "__main__":
    main()