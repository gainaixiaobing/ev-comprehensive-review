#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_report.py — 单车购车评测报告的通用生成器：一份 spec.json + 生命周期参数 → 报告 HTML
用法: python3 scripts/build_report.py <spec.json> <输出.html>
      一条命令出 PDF: bash scripts/make_report.sh <spec.json> <输出.pdf>
版式固定为 9 页（P1 评价体系 → P2 概览 → P3/P4 九维 → P5 落地价 → P6 逐年成本 → P7 对比与敏感性
→ P8 场景与决策 → P9 证据）。新车型只需填写 spec（references/specs/*.json），不用再写排版代码。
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
import render_lifecycle as rl  # noqa: E402

BUYER_LABELS = {"no_old_car": "无旧车 · 全款", "loan": "无旧车 · 贷款",
                "tradein": "有旧车 · 置换", "scrappage": "有旧车 · 报废"}
TOP = '<div class="topbar"><div class="brand">DAIYUE <b>·</b> 汽车决策研究室</div><div class="section-tag">{tag}</div></div><div class="rule"></div>'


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


def page(tag, body, foot, num):
    cls = "page p1" if num == "01" else "page"
    return f'<div class="{cls}">{TOP.format(tag=tag)}{body}<div class="footer"><span>{foot}</span><span>{num}</span></div></div>'


def dim(d, grow=False):
    style = ' style="flex:1;display:flex;flex-direction:column;justify-content:center;margin-bottom:0;"' if grow else ""
    return (f'<div class="dim"{style}><div class="dim-head"><div class="dim-no">{d["no"]}</div><div class="dim-name">{d["name"]}</div>'
            f'<div class="dim-tags">{d["tags"]}</div><div class="dim-score"><span class="sc scA">{d["score"]}</span></div></div>'
            f'<div class="dim-note">{d["note"]}</div>'
            f'<div class="dim-unc">置信度 <span class="conf-tag {d["conf_cls"]}">{d["conf"]}</span> ｜ 区间 {d["range"]} ｜ 最大不确定性：{d["unc"]}</div></div>')


def run_with(P, over):
    p = lc.apply_overrides(P, over)
    p["_insurance_year1"] = lc.insurance_for_year(p["insurance"], 1)
    return lc.run(p)


def build(spec):
    P, R, OPT, CON, refs, main, landed, ctx = prepare(spec)
    S = tokenize(spec, ctx)
    css = open(REPO + "/templates/ev-review-design.css", encoding="utf-8").read()
    pages = []

    # ---------- P1 评价体系（固定页，不含车型信息） ----------
    default_cards = [("⚡", "能源效率", "电耗 · 亏电油耗 · 低温 · 每公里成本"), ("🔋", "动力 &amp; 补能", "电机 · 电池 · 混动架构 · 充电/加油"),
             ("🛞", "底盘 &amp; 驾驶", "悬架 · 转向 · 制动 · 操控"), ("🛡️", "安全 &amp; 车身", "主被动安全 · 结构 · 碰撞"),
             ("🤖", "智能驾驶", "硬件 · 感知 · 功能 · 稳定"), ("🖥️", "智能座舱", "芯片 · 车机 · 语音 · 交互"),
             ("🎨", "设计 &amp; 体验", "空间 · 座椅 · 舒适 · 细节"), ("⚙️", "整车工程", "NVH · 做工 · 完整度"),
             ("🕐", "长期可靠性", "故障率 · 衰减 · 耐久 · 风险")]
    cards = [tuple(c) for c in S["p1_cards"]] if S.get("p1_cards") else default_cards
    grid = "".join(f'<div class="m-card"><div class="ico">{i}</div><div class="num">{n + 1:02d}</div><div class="nm">{nm}</div><div class="kw">{kw}</div></div>'
                   for n, (i, nm, kw) in enumerate(cards))
    flow = [("01 · 产品力", "车本身怎么样", "9 个维度"), ("02 · 购买价值", "价格值不值", "落地价 · 10 年成本"),
            ("03 · 场景适配", "适不适合你", "城市 · 长途 · 家庭 · 冰雪"), ("04 · 最终决策", "到底买不买", "推荐 · 观望 · 不推荐")]
    steps = '<div class="m-arrow">→</div>'.join(f'<div class="m-step"><div class="n">{a}</div><div class="t">{b}</div><div class="d">{c}</div></div>' for a, b, c in flow)
    pages.append(page("EVALUATION FRAMEWORK", f'''
<div class="m-header"><div class="m-kicker">HOW WE JUDGE</div>
<div class="m-title">我们如何评价一辆新能源汽车？</div>
<div class="m-sub">不只看参数，而是从 9 个维度判断真实产品力，再结合落地价、10 年用车成本与使用场景，回答唯一的问题：<br>这辆车，值不值得选？</div></div>
<div class="m-grid">{grid}</div>
<div class="m-flow">{steps}</div>
<div class="m-final"><div class="k">FINAL DECISION</div><div class="v">买 <em>/</em> 等 <em>/</em> 不建议买</div></div>
<div class="m-evline">所有关键数据绑定：车型 / 年款 / 版本 / 动力形式 / 中国市场</div>''', "评价体系", "01"))

    # ---------- P2 车型概览 ----------
    p2 = S["p2"]
    img = S.get("image", "")
    if p2.get("image_layout", "panel") == "panel":
        kpis = "".join(f'<div class="spec-row"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in p2.get("kpis", []))
        cap = f'<div style="font-size:6.8pt;color:var(--text3);margin-top:1mm;">{p2.get("image_caption", "")}</div>' if p2.get("image_caption") else ""
        media = (f'<div style="display:flex;gap:3mm;height:52mm;margin-bottom:3mm;">'
                 f'<div class="img-band" style="flex:1.5;height:52mm;"><img src="{img}" style="width:100%;height:100%;object-fit:cover;"></div>'
                 f'<div style="flex:1;background:var(--white);border:1px solid var(--border);border-radius:3mm;padding:0.5mm 3.5mm;display:flex;flex-direction:column;justify-content:center;">'
                 f'{kpis}{cap}</div></div>')
    else:
        media = f'<div class="img-band" style="height:52mm;margin-bottom:3mm;"><img src="{img}" style="width:100%;height:100%;object-fit:cover;"></div>'
    specs = "".join(f'<div class="spec-row"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in p2["specs"])
    v = p2["vehicle"]
    pages.append(page("02 / 车型概览", f'''
<div class="verdict"><div class="tag">一句话结论</div><div class="txt">{p2["verdict"]}</div></div>
{media}
<div class="split">
<div class="vehicle"><div class="head headA"><div class="ck">分析对象 · 五重绑定</div><div class="nm">{v["name"]}</div><div class="ver">{v["ver"]}</div><div class="pr">{v["price"]}</div></div>
<div class="body">{v["body"]}</div></div>
<div>{specs}</div>
</div>
<div class="note-box" style="margin-top:3mm;">{p2["note"]}</div>''', "车型概览", "02"))

    # ---------- P3 / P4 九维产品力 ----------
    dims = S["dims"]
    if len(dims) != 9:
        raise ValueError(f"dims 应为 9 项，当前 {len(dims)} 项")
    pages.append(page("03 / 九维产品力", f'''
<div class="h1">九维产品力 <small>（{S["dim_title_1"]}）</small></div>
<div style="height:3mm;"></div>
<div style="display:flex;flex-direction:column;gap:2.2mm;height:214mm;">
{''.join(dim(d, grow=True) for d in dims[:4])}</div>''', "九维产品力", "03"))
    items = "".join(f'<div class="item"><div class="k">{k}</div><div class="v" style="{c}">{v}</div><div class="s">{s}</div></div>'
                    for k, v, s, c in S["summary"])
    pages.append(page("03 / 九维产品力", f'''
<div class="h1">九维产品力 <small>（{S["dim_title_2"]}）</small></div>
{S["p4_box_html"]}
{''.join(dim(d) for d in dims[4:])}
<div class="summary-strip">{items}</div>''', "九维产品力", "04"))

    # ---------- P5 购车落地价 ----------
    p5 = S["p5"]
    ladder = rl.frag_ladder(P, [(k, BUYER_LABELS.get(k, k)) for k in P["buyers"]])
    comp = ""
    if p5.get("composition_bar"):
        ld = R[main]["landed"]
        parts = [("裸车价", ld["invoice_price"], "var(--navy-2)"), ("购置税", ld["purchase_tax"], "var(--orange)"),
                 ("首年保险", ld["insurance_year1"], "var(--carA)"), ("上牌", ld["registration_fee"], "var(--grey)")]
        bar = "".join(f'<div style="width:{a / landed * 100:.2f}%;min-width:0.9mm;background:{c};"></div>' for _, a, c in parts)
        leg = "".join(f'<span><i style="display:inline-block;width:2.6mm;height:2.6mm;border-radius:.6mm;background:{c};margin-right:1.2mm;vertical-align:middle;"></i>{n} ¥{a:,}（{a / landed * 100:.1f}%）</span>' for n, a, c in parts)
        comp = (f'<div class="h3" style="margin-top:4mm;">落地价的构成（无旧车全款）</div>'
                f'<div style="display:flex;height:6.5mm;border-radius:1.5mm;overflow:hidden;">{bar}</div>'
                f'<div style="display:flex;gap:5mm;margin-top:1.6mm;font-size:7.8pt;color:var(--text2);flex-wrap:wrap;">{leg}</div>')
    pages.append(page("05 / 购车落地价", f'''
<div class="h1">{S["p5_title"]} <small>（{S["p5_sub_title"]}）</small></div>
<p class="sub">{p5["sub"]}</p>
<div class="split" style="margin-top:2mm;">
<div><div class="h3">四种购车人的落地价</div>{ladder}</div>
<div><div class="h3">优惠逐项（金额 · 资格 · 有效期）</div>{p5["inc_html"]}</div></div>
{comp}
<div class="policy-line"{(' style="margin-top:4mm;"' if comp else "")}>{p5["policy_html"]}</div>
<div class="note-box" style="margin-top:3mm;">{p5["note"]}</div>''', "购车落地价", "05"))

    # ---------- P6 10 年逐年 ----------
    p6 = S["p6"]
    rows = R[main]["rows"]
    kpis = (f'<div class="kpi"><div class="num">{ctx["landed_wan"]} 万</div><div class="label">落地价</div></div>'
            f'<div class="kpi"><div class="num o">≈ {ctx["energy_main"]}</div><div class="label">能源费 元/年（约 {ctx["perkm_main_raw"]} 元/公里）</div></div>'
            f'<div class="kpi"><div class="num">≈ {ctx["run10_main_wan"]} 万</div><div class="label">10 年用车成本（年均 {ctx["avg_main"]} 元）</div></div>'
            f'<div class="kpi"><div class="num">{ctx["net_" + main + "_wan"]} 万</div><div class="label">10 年净持有成本（扣除残值）</div></div>')
    bars = ""
    if p6.get("year_bars"):
        mx = max(r["running"] for r in rows)
        H = 25.0
        cols = "".join(
            f'<div style="flex:1;display:flex;flex-direction:column;justify-content:flex-end;height:100%;">'
            f'<div style="font-size:6.5pt;color:var(--text3);text-align:center;margin-bottom:.6mm;">{r["running"] / 1000:.1f}k</div>'
            f'<div style="height:{r["running"] / mx * H:.2f}mm;display:flex;flex-direction:column;border-radius:1mm;overflow:hidden;">'
            f'<div style="height:{r["insurance"] / mx * H:.2f}mm;background:var(--navy-3);"></div>'
            f'<div style="height:{r["energy"]["elec_cost"] / mx * H:.2f}mm;background:var(--orange);"></div>'
            f'<div style="height:{r["maintenance"] / mx * H:.2f}mm;background:var(--gold);"></div></div></div>' for r in rows)
        labels = "".join(f'<div style="flex:1;text-align:center;">{r["year"]}</div>' for r in rows)
        bars = (f'<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:4mm;"><div class="h3" style="margin:0;">每一年的用车成本花在哪 <small style="font-weight:500;">（柱高 = 当年合计，下方为第几年）</small></div>'
                f'<div style="display:flex;gap:4mm;font-size:7.6pt;color:var(--text2);"><span><i style="display:inline-block;width:2.6mm;height:2.6mm;border-radius:.6mm;background:var(--navy-3);margin-right:1.2mm;vertical-align:middle;"></i>保险</span><span><i style="display:inline-block;width:2.6mm;height:2.6mm;border-radius:.6mm;background:var(--orange);margin-right:1.2mm;vertical-align:middle;"></i>充电</span><span><i style="display:inline-block;width:2.6mm;height:2.6mm;border-radius:.6mm;background:var(--gold);margin-right:1.2mm;vertical-align:middle;"></i>保养 · 维修 · 轮胎</span></div></div>'
                f'<div style="display:flex;gap:1.6mm;align-items:flex-end;height:31mm;margin-top:1mm;">{cols}</div>'
                f'<div style="display:flex;gap:1.6mm;font-size:7pt;color:var(--text3);">{labels}</div>')
    pages.append(page("06 / 10 年生命周期成本", f'''
<div class="h1">{S["p6_title"]} <small>（{S["p6_sub_title"]}）</small></div>
<div class="kpi-grid" style="margin:3mm 0;grid-template-columns:repeat(4,1fr);">{kpis}</div>
{rl.frag_table(R[main], fuel_col=p6.get("fuel_col", False))}
<p class="sub" style="margin-top:2mm;">{p6["unit_note"]}</p>
<div class="h3" style="margin-top:3mm;">保养与维修是怎么算的</div>
<p class="sub" style="margin-top:0;">{p6["maintenance"]}</p>
<div class="policy-line">{p6["policy_html"]}</div>
{bars}''', "10 年生命周期成本", "06"))

    # ---------- P7 对比与敏感性 ----------
    p7 = S["p7"]
    items = [(m["label"], m["sub"], R[m["mode"]], m["color"]) for m in p7["modes"]]
    for r in p7.get("reference_rows", []):
        rr = refs[r["ref"]]
        items.append((r["label"], r["sub"], rr["res"], r["color"]))
    scen = "".join(
        f'<tr><td>{label}</td><td>{wan(OPT[m]["rows"][-1]["net_cost"])} 万</td><td class="hl">{wan(R[m]["rows"][-1]["net_cost"])} 万</td><td>{wan(CON[m]["rows"][-1]["net_cost"])} 万</td></tr>'
        for label, m in p7["scenario_rows"])
    for r in p7.get("reference_rows", []):
        if not p7.get("scenario_ref_rows", True):
            continue
        rr = refs[r["ref"]]
        scen += (f'<tr><td>{r.get("scen_label", r["label"])}</td><td>{wan(rr["opt"]["rows"][-1]["net_cost"])} 万</td><td class="hl">{wan(rr["res"]["rows"][-1]["net_cost"])} 万</td><td>{wan(rr["con"]["rows"][-1]["net_cost"])} 万</td></tr>')
    base_net = R[main]["rows"][-1]["net_cost"]
    sens = ""
    for s in p7["sens"]:
        if "residual_pp" in s:
            delta = round(P["purchase"]["invoice_price"] * s["residual_pp"] / 100)
        elif "mode" in s:
            delta = R[s["mode"]]["rows"][-1]["net_cost"] - base_net
        else:
            delta = int(run_with(P, s["set"])["rows"][-1]["net_cost"] - base_net)
        sens += f'<tr><td class="k">{s["label"]}</td><td>{s["change"]}</td><td class="num"><b>{delta:+,}</b></td></tr>'
    price = ""
    if p7.get("price_table"):
        body = ""
        for p, scene in p7["price_table"]["rows"]:
            rr = run_with(P, {"usage.elec_price": p})
            rr_rows = rr["rows"]
            avg = rr_rows[-1]["cum_running"] / len(rr_rows)
            mark = ' class="mark"' if abs(p - P["modes"][main].get("usage.elec_price", P["usage"]["elec_price"])) < 1e-9 else ""
            body += (f'<tr{mark}><td class="k">{scene}</td><td class="num">{p:.2f}</td><td class="num">{rr["rows"][0]["energy"]["per_km"]:.3f}</td>'
                     f'<td class="num"><b>{wan(rr["rows"][-1]["net_cost"])} 万</b></td><td class="num">{(landed - ctx["ref_landed"]) / (ctx["ref_avg"] - avg):.1f} 年</td></tr>')
        price = (f'<div class="h3" style="margin-top:4mm;">{p7["price_table"]["title"]} <small>（无旧车 · 基准情景）</small></div>'
                 f'<table class="lc"><tr><th>充电场景</th><th>电价 元/度</th><th>每公里能源成本</th><th>10 年净持有成本</th><th>购车差价回本年限</th></tr>{body}</table>')
    pages.append(page("07 / 用车成本与敏感性", f'''
<div class="h1">{S["p7_title"]} <small>（{S["p7_sub_title"]}）</small></div>
<p class="sub">条形总长 = 落地价 + 10 年用车成本；右端灰色为卖出时回收的残值，彩色部分才是真正花掉的钱。</p>
{rl.frag_modes(items)}
<div class="gap-banner">
<div><div class="k">{p7["gap"]["k"]}</div><div class="d">{p7["gap"]["d"]}</div></div>
<div class="num">{p7["gap"].get("num", f"≈ {ctx['gap_lo_wan']} – {ctx['gap_hi_wan']} 万元")}</div>
</div>
<div class="split">
<div><div class="h3">乐观 / 基准 / 保守（无旧车）</div>
<table class="lc"><tr><th>充电条件</th><th>乐观</th><th>基准</th><th>保守</th></tr>{scen}</table>
<p class="sub" style="margin-top:1.5mm;">{p7["scenario_note"]}</p></div>
<div><div class="h3">{p7["sens_title"]}</div>
<table class="lc"><tr><th>变量</th><th>变化</th><th>10 年成本变化</th></tr>{sens}</table></div></div>
{price}
<div class="note-box" style="margin-top:3mm;">{p7["note"]}</div>''', "用车成本与敏感性", "07"))

    # ---------- P8 场景适配与决策 ----------
    p8 = S["p8"]
    pages.append(page("08 / 场景适配与决策", f'''
<div class="h1">什么人适合，什么人要三思</div>
<p class="sub">以下为通用场景评价；用户画像未知时只给场景矩阵，不代表对具体个人的购买建议。</p>
<div class="scene">{p8["scenes_html"]}</div>
<div class="final" style="margin-top:3mm;">
<div class="k">FINAL VERDICT</div><div class="v">{p8["final"]["v"]}</div>
<div class="why">{p8["final"]["why"]}</div>
<div class="alt">{p8["final"]["alt"]}</div>
</div>
<table class="t" style="margin-top:4mm;">
<tr><th>如果你是这样的人</th><th>建议</th><th>为什么</th></tr>{p8["versions_html"]}</table>
<div class="note-box" style="margin-top:3mm;">{p8["note"]}</div>''', "场景适配与决策", "08"))

    # ---------- P9 证据与数据质量 ----------
    p9 = S["p9"]
    pages.append(page("09 / 证据与数据质量", f'''
<div class="h1">证据与数据质量</div>
<p class="sub">证据等级：<b>[S] 官方</b>｜<b>[A] 独立测试</b>｜<b>[B] 专业媒体/大规模用户</b>｜<b>[C] 单用户/社交</b>。关键数据绑定车型/年款/版本/动力形式/中国市场。</p>
<table class="ev-table">
<tr><th style="width:11%;">等级</th><th>关键数据</th><th style="width:48%;">说明与状态</th></tr>{p9["evidence_html"]}</table>
<div class="h2"><span class="no">✓</span>Data Quality Audit</div>
<div class="badge-line">{p9["badges_html"]}</div>
<table class="t" style="margin-top:3mm;">
<tr><th style="width:26%;">主要缺口</th><th>影响</th></tr>{p9["gaps_html"]}</table>
<div class="note-box" style="margin-top:3mm;">{p9["quality"]}</div>
<p class="sub" style="margin-top:2mm;font-size:7.5pt;">{p9["sources"]}</p>''', "证据与数据质量 · 报告结束", "09"))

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
