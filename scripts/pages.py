#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pages.py — 单车评测报告的 9 页 HTML 拼装（不含数据准备，由 build_report.py 调用）。
每个 pageX_* 函数返回一整页 <div class="page">…</div>；模板/样式与组件来自 templates/ev-review-design.css。
"""
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, REPO + "/scripts")
import lifecycle_cost as lc  # noqa: E402
import render_lifecycle as rl  # noqa: E402

BUYER_LABELS = {"no_old_car": "无旧车 · 全款", "loan": "无旧车 · 贷款",
                "tradein": "有旧车 · 置换", "scrappage": "有旧车 · 报废"}
TOP = '<div class="topbar"><div class="brand">DAIYUE <b>·</b> 汽车决策研究室</div><div class="section-tag">{tag}</div></div><div class="rule"></div>'


def wan(n):
    return f"{n / 10000:.1f}"


def page(tag, body, foot, num):
    cls = "page p1" if num == "01" else "page"
    return f'<div class="{cls}">{TOP.format(tag=tag)}<div class="page-body">{body}</div><div class="footer"><span>{foot}</span><span class="pageno">{num}</span></div></div>'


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


def page1_evaluation(S):
    """P1 评价体系（固定页，不含车型信息）。"""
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
    return page("EVALUATION FRAMEWORK", f'''
<div class="m-header"><div class="m-kicker">HOW WE JUDGE</div>
<div class="m-title">我们如何评价一辆新能源汽车？</div>
<div class="m-sub">不只看参数，而是从 9 个维度判断真实产品力，再结合落地价、10 年用车成本与使用场景，回答唯一的问题：<br>这辆车，值不值得选？</div></div>
<div class="m-grid">{grid}</div>
<div class="m-flow">{steps}</div>
<div class="m-final"><div class="k">FINAL DECISION</div><div class="v">买 <em>/</em> 等 <em>/</em> 不建议买</div></div>
<div class="m-evline">所有关键数据绑定：车型 / 年款 / 版本 / 动力形式 / 中国市场</div>''', "评价体系", "01")


def page2_overview(S):
    """P2 车型概览。"""
    p2 = S["p2"]
    img = S.get("image", "")
    if p2.get("image_layout", "panel") == "panel":
        kpis = "".join(f'<div class="spec-row"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in p2.get("kpis", []))
        cap = f'<div class="media-caption">{p2.get("image_caption", "")}</div>' if p2.get("image_caption") else ""
        media = (f'<div class="media-row"><div class="img-band"><img src="{img}"></div>'
                 f'<div class="media-side">{kpis}{cap}</div></div>')
    else:
        media = f'<div class="img-band solo"><img src="{img}"></div>'
    specs = "".join(f'<div class="spec-row"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in p2["specs"])
    v = p2["vehicle"]
    return page("02 / 车型概览", f'''
<div class="verdict"><div class="tag">一句话结论</div><div class="txt">{p2["verdict"]}</div></div>
{media}
<div class="split">
<div class="vehicle"><div class="head headA"><div class="ck">分析对象 · 五重绑定</div><div class="nm">{v["name"]}</div><div class="ver">{v["ver"]}</div><div class="pr">{v["price"]}</div></div>
<div class="body">{v["body"]}</div></div>
<div>{specs}</div>
</div>
<div class="note-box" style="margin-top:3mm;">{p2["note"]}</div>''', "车型概览", "02")


def page3_dims_1(S):
    """P3 九维产品力 01–04。"""
    dims = S["dims"]
    if len(dims) != 9:
        raise ValueError(f"dims 应为 9 项，当前 {len(dims)} 项")
    return page("03 / 九维产品力", f'''
<div class="h1">九维产品力 <small>（{S["dim_title_1"]}）</small></div>
<div style="height:3mm;"></div>
<div style="display:flex;flex-direction:column;gap:2.2mm;height:214mm;">
{''.join(dim(d, grow=True) for d in dims[:4])}</div>''', "九维产品力", "03")


def page4_dims_2(S):
    """P4 九维产品力 05–09 + 汇总。"""
    dims = S["dims"]
    items = "".join(f'<div class="item"><div class="k">{k}</div><div class="v" style="{c}">{v}</div><div class="s">{s}</div></div>'
                    for k, v, s, c in S["summary"])
    return page("03 / 九维产品力", f'''
<div class="h1">九维产品力 <small>（{S["dim_title_2"]}）</small></div>
{S["p4_box_html"]}
{''.join(dim(d) for d in dims[4:])}
<div class="summary-strip">{items}</div>''', "九维产品力", "04")


def page5_landed(S, P, R, main, landed):
    """P5 购车落地价。"""
    p5 = S["p5"]
    ladder = rl.frag_ladder(P, [(k, BUYER_LABELS.get(k, k)) for k in P["buyers"]])
    comp = ""
    if p5.get("composition_bar"):
        ld = R[main]["landed"]
        parts = [("裸车价", ld["invoice_price"], "var(--navy-2)"), ("购置税", ld["purchase_tax"], "var(--orange)"),
                 ("首年保险", ld["insurance_year1"], "var(--carA)"), ("上牌", ld["registration_fee"], "var(--grey)")]
        bar = "".join(f'<div style="width:{a / landed * 100:.2f}%;min-width:0.9mm;background:{c};"></div>' for _, a, c in parts)
        leg = "".join(f'<span><i class="swatch" style="background:{c};"></i>{n} ¥{a:,}（{a / landed * 100:.1f}%）</span>' for n, a, c in parts)
        comp = (f'<div class="h3" style="margin-top:4mm;">落地价的构成（无旧车全款）</div>'
                f'<div style="display:flex;height:6.5mm;border-radius:1.5mm;overflow:hidden;">{bar}</div>'
                f'<div class="legend wrap">{leg}</div>')
    return page("05 / 购车落地价", f'''
<div class="h1">{S["p5_title"]} <small>（{S["p5_sub_title"]}）</small></div>
<p class="sub">{p5["sub"]}</p>
<div class="split" style="margin-top:2mm;">
<div><div class="h3">四种购车人的落地价</div>{ladder}</div>
<div><div class="h3">优惠逐项（金额 · 资格 · 有效期）</div>{p5["inc_html"]}</div></div>
{comp}
<div class="policy-line"{(' style="margin-top:4mm;"' if comp else "")}>{p5["policy_html"]}</div>
<div class="note-box" style="margin-top:3mm;">{p5["note"]}</div>''', "购车落地价", "05")


def page6_lifecycle(S, ctx, R, main):
    """P6 10 年逐年成本。"""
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
                f'<div class="legend"><span><i class="swatch" style="background:var(--navy-3);"></i>保险</span><span><i class="swatch" style="background:var(--orange);"></i>充电</span><span><i class="swatch" style="background:var(--gold);"></i>保养 · 维修 · 轮胎</span></div></div>'
                f'<div style="display:flex;gap:1.6mm;align-items:flex-end;height:31mm;margin-top:1mm;">{cols}</div>'
                f'<div style="display:flex;gap:1.6mm;font-size:7pt;color:var(--text3);">{labels}</div>')
    return page("06 / 10 年生命周期成本", f'''
<div class="h1">{S["p6_title"]} <small>（{S["p6_sub_title"]}）</small></div>
<div class="kpi-grid" style="margin:3mm 0;grid-template-columns:repeat(4,1fr);">{kpis}</div>
{rl.frag_table(R[main], fuel_col=p6.get("fuel_col", False))}
<p class="sub" style="margin-top:2mm;">{p6["unit_note"]}</p>
<div class="h3" style="margin-top:3mm;">保养与维修是怎么算的</div>
<p class="sub" style="margin-top:0;">{p6["maintenance"]}</p>
<div class="policy-line">{p6["policy_html"]}</div>
{bars}''', "10 年生命周期成本", "06")


def page7_modes(S, ctx, P, R, OPT, CON, refs, main, landed):
    """P7 充电条件对比与敏感性。"""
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
    return page("07 / 用车成本与敏感性", f'''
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
<div class="note-box" style="margin-top:3mm;">{p7["note"]}</div>''', "用车成本与敏感性", "07")


def page8_scenario(S):
    """P8 场景适配与决策。"""
    p8 = S["p8"]
    return page("08 / 场景适配与决策", f'''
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
<div class="note-box" style="margin-top:3mm;">{p8["note"]}</div>''', "场景适配与决策", "08")


def page9_evidence(S):
    """P9 证据与数据质量。"""
    p9 = S["p9"]
    return page("09 / 证据与数据质量", f'''
<div class="h1">证据与数据质量</div>
<p class="sub">证据等级：<b>[S] 官方</b>｜<b>[A] 独立测试</b>｜<b>[B] 专业媒体/大规模用户</b>｜<b>[C] 单用户/社交</b>。关键数据绑定车型/年款/版本/动力形式/中国市场。</p>
<table class="ev-table">
<tr><th style="width:11%;">等级</th><th>关键数据</th><th style="width:48%;">说明与状态</th></tr>{p9["evidence_html"]}</table>
<div class="h2"><span class="no">✓</span>Data Quality Audit</div>
<div class="badge-line">{p9["badges_html"]}</div>
<table class="t" style="margin-top:3mm;">
<tr><th style="width:26%;">主要缺口</th><th>影响</th></tr>{p9["gaps_html"]}</table>
<div class="note-box" style="margin-top:3mm;">{p9["quality"]}</div>
<p class="sub" style="margin-top:2mm;font-size:7.5pt;">{p9["sources"]}</p>''', "证据与数据质量 · 报告结束", "09")