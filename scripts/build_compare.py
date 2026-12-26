#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_compare.py — 双车横向对比报告生成器（固定 9 页）：双车 spec.json → 对比报告 HTML
用法: python3 scripts/build_compare.py <compare-spec.json> <输出.html>
      带 _scaffold 的模板骨架需加 --allow-scaffold 才能出草稿。

复用 build_report.py 的占位符替换（tokenize）与 pages.py / ev-review-design.css 的组件与设计系统。
可用占位符：
  [[a_price_wan]] [[b_price_wan]] [[price_gap]]（元）[[price_gap_wan]]（万元）
  [[a_product]] [[b_product]]（按九维权重从 scores 聚合的产品力约分）
各页内容全部来自 spec（模板见 references/specs/compare-template.json，实例见 tai7-vs-g7.json）。
"""
import sys

import build_report as br
import pages as pg

REPO = br.REPO
SCORE_WEIGHTS = {"efficiency": 0.15, "powertrain": 0.20, "chassis": 0.15, "safety": 0.15,
                 "adss": 0.10, "cockpit": 0.075, "design": 0.075, "engineering": 0.05, "reliability": 0.05}


def _product_score(scores):
    return round(sum(scores[key] * weight for key, weight in SCORE_WEIGHTS.items()) * 10)


def prepare(spec):
    """校验双车 spec 必填数值，并生成占位符上下文。"""
    if spec.get("mode") != "compare":
        raise SystemExit("对比 spec 需要 \"mode\": \"compare\"")
    dims = spec.get("dimensions", [])
    if len(dims) != 9:
        raise SystemExit(f"dimensions 应为 9 项，当前 {len(dims)} 项")
    for side in ("a", "b"):
        veh = spec.get(side) or {}
        if not isinstance(veh.get("price_wan"), (int, float)):
            raise SystemExit(f"spec.{side}.price_wan 必须是数字")
        scores = veh.get("scores") or {}
        missing = [key for key in SCORE_WEIGHTS if key not in scores]
        if missing:
            raise SystemExit(f"spec.{side}.scores 缺少字段：{', '.join(missing)}")
    a, b = spec["a"], spec["b"]
    gap_wan = round(a["price_wan"] - b["price_wan"], 2)
    return {
        "a_price_wan": f"{a['price_wan']:.2f}",
        "b_price_wan": f"{b['price_wan']:.2f}",
        "price_gap": f"{round(gap_wan * 10000):,}",
        "price_gap_wan": f"{gap_wan:.1f}",
        "a_product": str(_product_score(a["scores"])),
        "b_product": str(_product_score(b["scores"])),
    }


def _vehicle_card(side, v):
    cls = "head headA" if side == "a" else "head headB"
    return (f'<div class="vehicle"><div class="{cls}"><div class="ck">{side.upper()} · {v["name"]}</div>'
            f'<div class="nm">{v["version"]}</div><div class="ver">{v["year"]} · 中国市场</div>'
            f'<div class="pr">{v["price_text"]}</div></div><div class="body">{v["body"]}</div></div>')


def _dim_block(d, grow=False):
    a, b = d["a"], d["b"]
    if a > b:
        win, cls = "A 领先", "winA"
    elif b > a:
        win, cls = "B 领先", "winB"
    else:
        win, cls = "接近", "winT"
    style = ' style="flex:1;display:flex;flex-direction:column;justify-content:center;margin-bottom:0;"' if grow else ""
    return (f'<div class="dim"{style}><div class="dim-head"><div class="dim-no">{d["no"]}</div>'
            f'<div class="dim-name">{d["name"]}</div><div class="dim-tags">{d["tags"]}</div>'
            f'<div class="dim-score"><span class="sc scA">A {a:.1f}</span><span class="sc scB">B {b:.1f}</span>'
            f'<span class="win-tag {cls}">{win}</span></div></div>'
            f'<div class="sb-row"><div class="sb-label">A</div><div class="sb-track"><div class="sb-fill left" style="width:{a * 10:.1f}%;"></div></div><div class="sb-val">{a:.1f}</div></div>'
            f'<div class="sb-row"><div class="sb-label">B</div><div class="sb-track"><div class="sb-fill right" style="width:{b * 10:.1f}%;"></div></div><div class="sb-val">{b:.1f}</div></div>'
            f'<div class="dim-note">{d["note"]}</div>'
            f'<div class="dim-unc">置信度 <span class="conf-tag {d["conf_cls"]}">{d["conf"]}</span> ｜ 区间 {d["range"]} ｜ 最大不确定性：{d["unc"]}</div></div>')


def page2_overview(S):
    return pg.page("02 / 车型概览", f'''
<div class="verdict"><div class="tag">一句话结论</div><div class="txt">{S["verdict"]}</div></div>
<div class="duo">{_vehicle_card("a", S["a"])}{_vehicle_card("b", S["b"])}</div>
<div class="note-box" style="margin-top:4mm;">⚠️ <b>可比性声明：</b>{S["comparability_note"]}<br>
价格与权益按 <b>{S["query_date"]}</b> 口径查询（{S["scope"]}）；A、B 两车分别建立证据链，不互相套用。</div>''', "车型概览", "02")


def page3_dims(S):
    dims = S["dimensions"]
    return pg.page("03 / 九维产品力", f'''
<div class="h1">九维产品力对比 <small>（A {S["a"]["name"]} ｜ B {S["b"]["name"]}）</small></div>
<div style="height:2mm;"></div>
<div style="display:flex;flex-direction:column;gap:2.2mm;height:214mm;">
{''.join(_dim_block(d, grow=True) for d in dims[:4])}</div>''', "九维产品力", "03")


def page4_dims(S):
    dims = S["dimensions"]
    items = "".join(f'<div class="item"><div class="k">{k}</div><div class="v" style="{c}">{v}</div><div class="s">{s}</div></div>'
                    for k, v, s, c in S["summary"])
    return pg.page("03 / 九维产品力", f'''
<div class="h1">九维产品力对比 <small>（05–09 与综合）</small></div>
{''.join(_dim_block(d) for d in dims[4:])}
<div class="summary-strip">{items}</div>''', "九维产品力", "04")


def page5_price(S):
    price = S["price"]
    rows = price["rows"]

    def flow(side):
        parts = []
        for i, row in enumerate(rows):
            total = " total" if i == len(rows) - 1 else ""
            parts.append(f'<div class="pf-row{total}"><div class="lbl">{row["lbl_" + side]}</div><div class="val">{row["val_" + side]}</div></div>')
        return '<div class="price-flow lg">' + "".join(parts) + "</div>"

    return pg.page("05 / 当前购买价值", f'''
<div class="h1">当前购买价值 <small>（{price["sub"]}）</small></div>
<div class="split" style="margin-top:3mm;">
<div><div class="h3" style="color:var(--carA);">A · {S["a"]["name"]}</div>{flow("a")}</div>
<div><div class="h3" style="color:var(--carB);">B · {S["b"]["name"]}</div>{flow("b")}</div>
</div>
<div class="gap-banner">
<div><div class="k">{price["gap_k"]}</div><div class="d">{price["gap_d"]}</div></div>
<div class="num">{price["gap_num"]}</div>
</div>
<div class="split">
<div class="note-box" style="margin-top:0;"><b>A 权益口径：</b>{S["a"]["promo"]}</div>
<div class="note-box" style="margin-top:0;"><b>B 权益口径：</b>{S["b"]["promo"]}</div>
</div>
<div class="note-box">⚠️ {price["note"]}</div>''', "当前购买价值", "05")


def page6_tco(S):
    tco = S["tco"]
    rows = "".join(f'<tr><td class="k">{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td></tr>' for r in tco["rows"])
    return pg.page("06 / 长期持有价值", f'''
<div class="h1">长期持有 · TCO <small>（{tco["sub_title"]}）</small></div>
<div class="tco-block spread" style="margin-top:3mm;">
<div class="tco-title">3 年总拥有成本（估算）</div>
<div class="tco-cols">
<div class="tco-col"><div class="h">{tco["a_label"]}</div><div class="kpi"><div class="num">{tco["a_value"]}</div><div class="label">3 年 TCO</div></div></div>
<div class="tco-col"><div class="h">{tco["b_label"]}</div><div class="kpi"><div class="num o">{tco["b_value"]}</div><div class="label">3 年 TCO</div></div></div>
</div>
<div class="tco-total">{tco["gap"]}</div>
</div>
<table class="t" style="margin-top:4mm;">
<tr><th>对比项</th><th>{S["a"]["name"]}</th><th>{S["b"]["name"]}</th></tr>{rows}</table>
<div class="note-box">⚠️ {tco["note"]}</div>''', "长期持有价值", "06")


def page7_premium(S):
    p = S["premium"]
    rows = "".join(f'<div class="prem-row lg"><div class="prem-nm">{r["name"]}</div>'
                   f'<div class="prem-verdict"><span class="vd-value vd-{r["tone"]}">{r["verdict"]}</span></div>'
                   f'<div class="prem-note">{r["note"]}</div></div>' for r in p["rows"])
    return pg.page("07 / 溢价分析", f'''
<div class="h1">多花的钱，到底买到了什么？</div>
<div class="gap-banner">
<div><div class="k">{p["k"]}</div><div class="d">{p["d"]}</div></div>
<div class="num">{p["num"]}</div>
</div>
<div style="border-radius:3mm;overflow:hidden;">{rows}</div>
<div class="pull-quote">{p["conclusion"]}</div>''', "溢价分析", "07")


def page8_scenario(S):
    cards = ""
    for sc in S["scenarios"]:
        win = sc["winner"]
        color = "var(--carA)" if win.startswith("A") else ("var(--carB)" if win.startswith("B") else "var(--grey)")
        cards += (f'<div class="sc"><div><div class="n">{sc["name"]}</div><div class="d">{sc["note"]}</div></div>'
                  f'<span class="pill" style="background:{color};">{win}</span></div>')
    winners = "".join(f'<div class="w"><div class="k">{w["k"]}</div><div class="v {w["side"]}">{w["v"]}</div></div>'
                      for w in S["winners"])
    final = S["final"]
    return pg.page("08 / 场景适配与最终决策", f'''
<div class="h1">不同使用场景，谁更合适？</div>
<p class="sub">以下为通用场景评价；用户画像未知时只给场景矩阵，不代表对具体个人的购买建议。</p>
<div class="scene">{cards}</div>
<div class="winners" style="margin-top:3mm;">{winners}</div>
<div class="final" style="margin-top:3mm;">
<div class="k">FINAL VERDICT</div><div class="v">{final["v"]}</div>
<div class="why">因为：<b>{final["why"]}</b></div>
<div class="alt"><b>什么时候选 A？</b> {final["alt"]}</div>
</div>
<div class="note-box" style="margin-top:2mm;">{S["wait_note"]}</div>''', "场景适配与最终决策", "08")


def page9_evidence(S):
    ev = S["evidence"]
    rows = []
    for a in S["audience"]:
        color = {"a": "var(--carA)", "b": "var(--carB)"}.get(a["side"], "var(--grey)")
        rows.append(f'<tr><td class="k">{a["who"]}</td><td><b style="color:{color};">{a["pick"]}</b></td>'
                    f'<td>{a["why"]}</td></tr>')
    audience = "".join(rows)
    gaps = "".join(f'<tr><td class="k">{g[0]}</td><td>{g[1]}</td></tr>' for g in ev["gaps"])
    badges = "".join(f'<span class="badge">{b}</span>' for b in ev["badges"])
    return pg.page("09 / 证据与数据质量", f'''
<div class="h1">证据与数据质量</div>
<p class="sub">证据等级：<b>[S] 官方</b>｜<b>[A] 独立测试</b>｜<b>[B] 专业媒体/大规模用户</b>｜<b>[C] 单用户/社交</b>。关键数据绑定车型/年款/版本/动力形式/中国市场。</p>
<div class="h2"><span class="no">1</span>什么情况选谁</div>
<table class="t"><tr><th>如果你是这样的人</th><th>建议</th><th>为什么</th></tr>{audience}</table>
<div class="h2"><span class="no">2</span>主要证据缺口</div>
<table class="t"><tr><th style="width:32%;">主要缺口</th><th>影响与处理</th></tr>{gaps}</table>
<div class="h2"><span class="no">✓</span>Data Quality Audit</div>
<div class="badge-line">{badges}</div>
<div class="note-box"><b>数据质量：{ev["quality"]}。</b>{ev["caveat"]}</div>
<p class="sub" style="margin-top:2mm;font-size:7.5pt;">{ev["sources"]}</p>''', "证据与数据质量 · 报告结束", "09")


def build(spec):
    ctx = prepare(spec)
    S = br.tokenize(spec, ctx)
    css = open(REPO + "/templates/ev-review-design.css", encoding="utf-8").read()
    pages = [pg.page1_evaluation(S), page2_overview(S), page3_dims(S), page4_dims(S), page5_price(S),
             page6_tco(S), page7_premium(S), page8_scenario(S), page9_evidence(S)]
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
    spec = br.load(values[0])
    if "_scaffold" in spec and "--allow-scaffold" not in flags:
        raise SystemExit("这是双车 spec 骨架模板，请按 TODO 填写后再出报告（结构检查可加 --allow-scaffold）。")
    html, ctx = build(spec)
    with open(values[1], "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"OK: {values[1]} | 价差 {ctx['price_gap']} 元（{ctx['price_gap_wan']} 万）| 产品力 A≈{ctx['a_product']} / B≈{ctx['b_product']}")


if __name__ == "__main__":
    main()