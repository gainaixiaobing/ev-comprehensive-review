#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_lifecycle.py — 把 lifecycle_cost.py 的结果渲染为报告 HTML 片段（配套 templates/ev-review-design.css）。
用法（命令行）:
  python3 scripts/render_lifecycle.py <profile.json> --part table|ladder|modes --buyer tradein --mode home --scenario base
用法（作为模块）:
  from render_lifecycle import build, frag_table, frag_ladder, frag_modes
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lifecycle_cost as lc  # noqa: E402


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def build(profile, buyer, mode, scenario="base"):
    profile = lc.merge_policy(profile)
    p = lc.apply_overrides(profile, profile["scenarios"].get(scenario, {}))
    p = lc.apply_overrides(p, profile["buyers"].get(buyer, {}))
    p = lc.apply_overrides(p, profile["modes"].get(mode, {}))
    p["_insurance_year1"] = lc.insurance_for_year(p["insurance"], 1)
    return lc.run(p)


def wan(n):
    return f"{n / 10000:.1f}"


def frag_table(result, marks=(3, 5, 10), fuel_col=True):
    """逐年表。纯电车型传 fuel_col=False 可去掉全为 0 的燃油费列。"""
    rows = []
    for r in result["rows"]:
        cls = ' class="mark"' if r["year"] in marks else ""
        fuel = f"<td>{r['energy']['fuel_cost']:,}</td>" if fuel_col else ""
        rows.append(
            f"<tr{cls}><td>第 {r['year']} 年</td><td>{r['insurance']:,}</td><td>{r['vessel_tax']:,}</td>"
            f"{fuel}<td>{r['energy']['elec_cost']:,}</td>"
            f"<td>{r['maintenance']:,}</td><td class=\"hl\">{r['running']:,}</td>"
            f"<td>{r['cum_running']:,}</td><td>{r['residual']:,}</td><td class=\"hl\">{r['net_cost']:,}</td></tr>")
    fuel_head = "<th>燃油费</th>" if fuel_col else ""
    return ("<table class=\"lc\"><tr><th>年份</th><th>保险</th><th>车船税</th>" + fuel_head + "<th>充电费</th>"
            "<th>保养·维修·轮胎</th><th>当年合计</th><th>累计用车</th><th>年末残值</th><th>净持有成本</th></tr>"
            + "".join(rows) + "</table>")


def frag_ladder(profile, buyers, scenario="base"):
    """四种购车人类型的落地价：优惠明细 + 落地价。"""
    out = []
    for key, label in buyers:
        res = build(profile, key, next(iter(profile["modes"])), scenario)
        ld = res["landed"]
        incs = []
        for i in profile["incentives"]:
            if not i.get("amount") or i["name"] not in ld["incentives_applied"]:
                continue
            amt = f"{i['amount']:,}"
            incs.append(f"{i['name'].split('（')[0]} −{amt}" if i.get("cash", True)
                        else f"{i['name'].split('（')[0]} ≈{amt}（非现金）")
        detail = "、".join(incs) if incs else "无（仅经销商现金优惠已含在开票价内）"
        cls = " total" if key == "tradein" else ""
        # 只展示实付落地价；0 息、赠送礼包等非现金权益写在明细里
        out.append(f"<div class=\"pf-row{cls}\"><div class=\"lbl\" style=\"width:47%;\">{label}<br><small style=\"font-weight:500;color:inherit;opacity:.82;font-size:7.2pt;line-height:1.5;\">{detail}</small></div>"
                   f"<div class=\"val\" style=\"width:auto;margin-left:auto;\">¥{ld['landed_cash_only']:,}</div></div>")
    return "<div class=\"price-flow\">" + "".join(out) + "</div>"


def frag_modes(items, label_net="净持有成本"):
    """items: [(标题, 副标, result, 颜色css)]；整条 = 落地 + 10 年用车，右端灰纹 = 残值回收。"""
    gross_max = max(r["landed"]["landed_cash_only"] + r["rows"][-1]["cum_running"] for _, _, r, _ in items)
    out = []
    for title, sub, r, color in items:
        gross = r["landed"]["landed_cash_only"] + r["rows"][-1]["cum_running"]
        width = gross / gross_max * 100
        res_share = r["rows"][-1]["residual"] / gross * 100
        out.append(
            f"<div class=\"mode-row\"><div class=\"lbl\">{title}<small>{sub}</small></div>"
            f"<div class=\"mode-bar\" style=\"width:{width:.1f}%;\">"
            f"<div class=\"seg\" style=\"width:{100 - res_share:.1f}%;background:{color};\">{label_net} {wan(r['rows'][-1]['net_cost'])} 万</div>"
            f"<div class=\"seg res\" style=\"width:{res_share:.1f}%;\">{('残值 ' if res_share >= 14 else '') + wan(r['rows'][-1]['residual']) + ' 万'}</div></div>"
            f"<div class=\"val\"><div class=\"n\">{wan(r['rows'][-1]['net_cost'])}</div><div class=\"u\">万元 / 10 年</div></div></div>")
    return "".join(out)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    profile = lc.load_profile(sys.argv[1])
    args = sys.argv[2:]

    def val(flag, default):
        return args[args.index(flag) + 1] if flag in args else default

    buyer, mode, scenario, part = val("--buyer", "no_old_car"), val("--mode", "home"), val("--scenario", "base"), val("--part", "table")
    res = build(profile, buyer, mode, scenario)
    if part == "table":
        print(frag_table(res))
    elif part == "ladder":
        print(frag_ladder(profile, [(k, k) for k in profile["buyers"]], scenario))
    elif part == "modes":
        print(frag_modes([(m, "", build(profile, buyer, m, scenario), "var(--carA)") for m in profile["modes"]]))


if __name__ == "__main__":
    main()
