#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lifecycle_cost.py — 购车 + 用车全生命周期成本模型（10 年参考）
用法: python3 scripts/lifecycle_cost.py <profile.json> [--mode home|public|hev_only]
                                        [--buyer no_old_car|loan|tradein|scrappage]
                                        [--scenario base|optimistic|conservative] [--json]
仅依赖标准库。模型规则见 references/lifecycle-cost-model.md。

profile.json 结构:
  vehicle / powertrain / policy  车型、动力形式（bev|phev|erev|hev|ice）、政策文件引用
  purchase      购车：指导价 / 开票裸车价 / 上牌 / 其他一次性费用（购置税政策字段由 policy 合并）
  incentives    优惠叠加项：amount / requires（资格条件）/ stack_group（同组互斥）/ cash
  eligibility   购车人资格：如 old_car、scrappage、finance_loan
  buyers        购车人类型（全款无旧车 / 贷款 / 置换 / 报废），对 eligibility 的覆盖
  insurance     保险：交强险 + 商业险首年，及逐年折扣系数
  vessel_tax    车船税：年税额 + 免征截止年（政策在持有期内变化时使用）
  usage         用车：年里程 / 纯电占比 / 电耗 / 电价 / 油耗 / 油价
  modes         充电条件情景（home / public / hev_only），对 usage 的覆盖
  scenarios     乐观 / 基准 / 保守，对任意字段的覆盖（点路径）
  maintenance   保养：逐年常规项 + 一次性项目 + 出保维修预备金
  residual      残值：第 1–10 年残值率（占开票裸车价）
"""
import copy
import json
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
POWERTRAINS = ("bev", "phev", "erev", "hev", "ice")


def _load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def merge_policy(profile, base_dir=None):
    """把 profile['policy'] 指向的政策文件合并进车型参数（幂等），返回新 profile。"""
    if profile.get("_policy_applied"):
        return profile
    profile = copy.deepcopy(profile)
    raw = profile.get("policy", "references/policy-2026.json")
    path = Path(raw) if Path(raw).is_absolute() else Path(base_dir or REPO) / raw
    if not path.is_file():
        raise SystemExit(f"policy 文件不存在：{path}")
    policy = _load_json(path)
    powertrain = profile.get("powertrain")
    if powertrain not in POWERTRAINS:
        raise SystemExit(f"profile 字段 powertrain 必须是 {POWERTRAINS} 之一，当前：{powertrain!r}")
    pt = policy["purchase_tax"]
    pu = profile["purchase"]
    nev = powertrain in pt.get("applies_to_powertrains", ["bev", "phev", "erev"])
    pu["purchase_tax_rate"] = pt["rate"]
    pu["purchase_tax_factor"] = pt["factor"] if nev else 1.0
    pu["purchase_tax_reduction_cap"] = pt["reduction_cap"] if nev else 0
    vt = profile["vessel_tax"]
    if powertrain == "bev":
        vt["annual"] = 0  # 纯电乘用车不属于车船税征税范围
        vt["free_until_year"] = profile.get("years", 10)
    elif powertrain in ("phev", "erev"):
        switch_year = int(str(policy["vessel_tax"]["phev"]["taxable_from"])[:4])
        buy_year = int(str(profile.get("query_date") or f"{date.today().year}-01-01")[:4])
        vt["free_until_year"] = max(0, switch_year - buy_year)
    else:
        vt["free_until_year"] = 0
    profile["_policy_applied"] = str(path)
    return profile


def _num(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise SystemExit(f"profile 字段 {field} 必须是数字，当前为 {type(value).__name__}")
    return value


def validate(profile):
    """必填字段与类型检查（纯标准库），报错写明字段名。"""
    if not isinstance(profile, dict):
        raise SystemExit("profile 必须是 JSON 对象")
    years = profile.get("years", 10)
    if isinstance(years, bool) or not isinstance(years, int) or years <= 0:
        raise SystemExit("profile 字段 years 必须是正整数")
    if profile.get("powertrain") not in POWERTRAINS:
        raise SystemExit(f"profile 字段 powertrain 必须是 {POWERTRAINS} 之一")
    pu = profile.get("purchase")
    if not isinstance(pu, dict):
        raise SystemExit("profile 字段 purchase 必须是对象")
    for key in ("msrp", "invoice_price", "purchase_tax_rate", "purchase_tax_factor",
                "purchase_tax_reduction_cap"):
        _num(pu.get(key), f"purchase.{key}")
    for key in ("registration_fee", "other_onetime"):
        if key in pu:
            _num(pu[key], f"purchase.{key}")
    if pu["invoice_price"] <= 0:
        raise SystemExit("profile 字段 purchase.invoice_price 必须大于 0")
    ins = profile.get("insurance")
    if not isinstance(ins, dict):
        raise SystemExit("profile 字段 insurance 必须是对象")
    for key in ("compulsory_first_year", "commercial_first_year"):
        _num(ins.get(key), f"insurance.{key}")
    for key in ("compulsory_decay", "commercial_decay"):
        decay = ins.get(key)
        if decay is not None:
            if not isinstance(decay, list) or len(decay) < years:
                raise SystemExit(f"profile 字段 insurance.{key} 必须是长度 {years} 的数字数组")
            for i, value in enumerate(decay, 1):
                _num(value, f"insurance.{key}[{i}]")
    vt = profile.get("vessel_tax")
    if not isinstance(vt, dict):
        raise SystemExit("profile 字段 vessel_tax 必须是对象")
    for key in ("annual", "free_until_year"):
        _num(vt.get(key), f"vessel_tax.{key}")
    usage = profile.get("usage")
    if not isinstance(usage, dict):
        raise SystemExit("profile 字段 usage 必须是对象")
    for key in ("annual_km", "ev_share", "elec_consumption_kwh_per_100km", "elec_price",
                "fuel_consumption_l_per_100km", "fuel_price"):
        _num(usage.get(key), f"usage.{key}")
    if usage["annual_km"] <= 0:
        raise SystemExit("profile 字段 usage.annual_km 必须大于 0")
    if not 0 <= usage["ev_share"] <= 1:
        raise SystemExit("profile 字段 usage.ev_share 必须在 0–1 之间")
    maint = profile.get("maintenance")
    if not isinstance(maint, dict):
        raise SystemExit("profile 字段 maintenance 必须是对象")
    for key in ("warranty_years", "repair_reserve_per_year"):
        _num(maint.get(key), f"maintenance.{key}")
    for group in ("recurring", "one_off"):
        rules = maint.get(group)
        if not isinstance(rules, list):
            raise SystemExit(f"profile 字段 maintenance.{group} 必须是数组")
        for i, rule in enumerate(rules):
            if not isinstance(rule, dict):
                raise SystemExit(f"profile 字段 maintenance.{group}[{i}] 必须是对象")
            keys = ("start", "end", "amount") if group == "recurring" else ("year", "amount")
            for key in keys:
                _num(rule.get(key), f"maintenance.{group}[{i}].{key}")
    residual = profile.get("residual")
    rates = residual.get("rates_by_year") if isinstance(residual, dict) else None
    if not isinstance(rates, dict):
        raise SystemExit("profile 字段 residual.rates_by_year 必须是对象")
    for year in range(1, years + 1):
        _num(rates.get(str(year)), f"residual.rates_by_year.{year}")
    for key in ("buyers", "modes"):
        if not isinstance(profile.get(key), dict) or not profile[key]:
            raise SystemExit(f"profile 字段 {key} 必须是非空对象")
    if not isinstance(profile.get("scenarios"), dict):
        raise SystemExit("profile 字段 scenarios 必须是对象")
    if not isinstance(profile.get("incentives"), list):
        raise SystemExit("profile 字段 incentives 必须是数组")
    for i, inc in enumerate(profile["incentives"]):
        if not isinstance(inc, dict) or not isinstance(inc.get("name"), str):
            raise SystemExit(f"profile 字段 incentives[{i}].name 必须是字符串")
        _num(inc.get("amount"), f"incentives[{i}].amount")


def load_profile(path):
    profile = merge_policy(_load_json(path))
    validate(profile)
    return profile


def apply_overrides(profile, overrides):
    profile = copy.deepcopy(profile)
    for path, value in (overrides or {}).items():
        keys = path.split(".")
        obj = profile
        for key in keys[:-1]:
            obj = obj.setdefault(key, {})
        obj[keys[-1]] = value
    return profile


def purchase_tax(p):
    """车辆购置税 = 不含税价 × 税率 × 征收系数；减免额封顶。"""
    pu = p["purchase"]
    full = pu["invoice_price"] / 1.13 * pu.get("purchase_tax_rate", 0.10)
    reduction = min(full * (1 - pu.get("purchase_tax_factor", 1.0)),
                    pu.get("purchase_tax_reduction_cap", float("inf")))
    return round(full - reduction), round(reduction)


def select_incentives(profile):
    """按资格过滤 → 同组互斥取金额最大者。"""
    elig = profile.get("eligibility", {})
    candidates, skipped = [], []
    for inc in profile.get("incentives", []):
        if all(elig.get(key, False) for key in inc.get("requires", [])):
            candidates.append(inc)
        else:
            skipped.append(inc)
    chosen, groups = [], {}
    for inc in candidates:
        group = inc.get("stack_group")
        if group is None:
            chosen.append(inc)
            continue
        if group not in groups or inc["amount"] > groups[group]["amount"]:
            groups[group] = inc
    chosen.extend(groups.values())
    return chosen, skipped


def landed_cost(profile):
    pu = profile["purchase"]
    tax, tax_cut = purchase_tax(profile)
    applied, skipped = select_incentives(profile)
    cash = pu["invoice_price"] + tax + pu.get("registration_fee", 0) \
        + profile["_insurance_year1"] + pu.get("other_onetime", 0)
    non_cash = 0.0
    for inc in applied:
        cash -= inc["amount"]
        if not inc.get("cash", True):
            non_cash += inc["amount"]
    return {
        "msrp": pu.get("msrp"),
        "invoice_price": pu["invoice_price"],
        "purchase_tax": tax,
        "purchase_tax_cut": tax_cut,
        "insurance_year1": profile["_insurance_year1"],
        "registration_fee": pu.get("registration_fee", 0),
        "incentive_total": round(sum(i["amount"] for i in applied)),
        "incentives_applied": [i["name"] for i in applied],
        "incentives_skipped": [i["name"] for i in skipped],
        "non_cash_incentive": round(non_cash),
        "landed": round(cash),
        "landed_cash_only": round(cash + non_cash),
    }


def insurance_for_year(ins, year):
    idx = min(year, 10) - 1
    comp = ins["compulsory_first_year"] * ins.get("compulsory_decay", [1] * 10)[idx]
    comm = ins["commercial_first_year"] * ins.get("commercial_decay", [1] * 10)[idx]
    return round(comp + comm)


def maintenance_for_year(m, year):
    total, items = 0, []
    for rule in m.get("recurring", []):
        if rule["start"] <= year <= rule["end"]:
            total += rule["amount"]
            items.append(rule["note"])
    for rule in m.get("one_off", []):
        if rule["year"] == year:
            total += rule["amount"]
            items.append(rule["note"])
    if year >= m.get("warranty_years", 6) + 1:
        total += m.get("repair_reserve_per_year", 0)
        items.append("出保维修预备金")
    return total, items


def energy_for_year(u):
    ev_km = u["annual_km"] * u["ev_share"]
    hev_km = u["annual_km"] - ev_km
    kwh = ev_km / 100 * u["elec_consumption_kwh_per_100km"] * (1 + u.get("charging_loss", 0))
    fuel_l = hev_km / 100 * u["fuel_consumption_l_per_100km"]
    elec, fuel = kwh * u["elec_price"], fuel_l * u["fuel_price"]
    return {"ev_km": round(ev_km), "hev_km": round(hev_km), "kwh": round(kwh),
            "elec_cost": round(elec), "fuel_l": round(fuel_l), "fuel_cost": round(fuel),
            "total": round(elec + fuel), "per_km": round((elec + fuel) / u["annual_km"], 3)}


def run(profile):
    validate(profile)
    landed = landed_cost(profile)
    rows, cum_running = [], 0
    for year in range(1, profile.get("years", 10) + 1):
        ins = insurance_for_year(profile["insurance"], year)
        vt = profile["vessel_tax"]["annual"] if year > profile["vessel_tax"].get("free_until_year", 0) else 0
        energy = energy_for_year(profile["usage"])
        maint, maint_items = maintenance_for_year(profile["maintenance"], year)
        running = ins + vt + energy["total"] + maint
        cum_running += running
        rate = profile["residual"]["rates_by_year"][str(year)]
        residual = round(profile["purchase"]["invoice_price"] * rate)
        # 非现金优惠（0 息、赠送礼包等）不是少付的车款：净持有成本只按实付落地价计
        rows.append({"year": year, "insurance": ins, "vessel_tax": vt, "energy": energy,
                     "maintenance": maint, "maintenance_items": maint_items,
                     "running": running, "cum_running": cum_running,
                     "residual_rate": rate, "residual": residual,
                     "net_cost": round(landed["landed_cash_only"] + cum_running - residual)})
    return {"landed": landed, "rows": rows, "annual_km": profile["usage"]["annual_km"],
            "ev_share": profile["usage"]["ev_share"],
            "residual_note": profile["residual"].get("note", "")}


def fmt(n):
    return f"{n:,.0f}"


def print_markdown(result, title):
    landed, rows = result["landed"], result["rows"]
    print(f"## {title}")
    print("| 项目 | 金额（元） |")
    print("|---|---:|")
    print(f"| 指导价 / 开票裸车价 | {fmt(landed['msrp'])} / {fmt(landed['invoice_price'])} |")
    print(f"| 购置税（减免 {fmt(landed['purchase_tax_cut'])} 后） | + {fmt(landed['purchase_tax'])} |")
    print(f"| 上牌 | + {fmt(landed['registration_fee'])} |")
    print(f"| 首年保险 | + {fmt(landed['insurance_year1'])} |")
    print(f"| 现金优惠合计 | − {fmt(landed['incentive_total'] - landed['non_cash_incentive'])} |")
    print(f"| **落地价（实付）** | **{fmt(landed['landed_cash_only'])}**")
    if landed["non_cash_incentive"]:
        print(f"| 另：非现金权益（不计入落地价） | ≈ {fmt(landed['non_cash_incentive'])} |")
    print(f"\n优惠已叠加：{'、'.join(landed['incentives_applied']) or '无'}")
    if landed["incentives_skipped"]:
        print(f"未适用：{'、'.join(landed['incentives_skipped'])}")
    print("\n| 年 | 保险 | 车船税 | 燃油 | 充电 | 保养维修 | 年合计 | 累计用车 | 残值 | 净持有成本 |")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        print(f"| {r['year']} | {fmt(r['insurance'])} | {fmt(r['vessel_tax'])} | {fmt(r['energy']['fuel_cost'])} | "
              f"{fmt(r['energy']['elec_cost'])} | {fmt(r['maintenance'])} | {fmt(r['running'])} | "
              f"{fmt(r['cum_running'])} | {fmt(r['residual'])} | {fmt(r['net_cost'])} |")
    total = rows[-1]["cum_running"]
    energy = rows[0]["energy"]
    print(f"\n- 能源：{fmt(energy['total'])} 元/年 ≈ {energy['per_km']:.2f} 元/公里"
          f"（年里程 {fmt(result['annual_km'])} km，纯电占比 {result['ev_share']:.0%}）")
    print(f"- 用车合计：{fmt(total)} 元 / {len(rows)} 年（年均 {fmt(total / len(rows))} 元）")
    print(f"- 净持有成本（落地 + 用车 − 残值）：{fmt(rows[-1]['net_cost'])} 元")
    print(f"- 残值：{result['residual_note']}\n")


def arg_value(args, flag):
    if flag in args:
        idx = args.index(flag)
        if idx + 1 < len(args):
            return args[idx + 1]
    return None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    profile = load_profile(sys.argv[1])
    args = sys.argv[2:]
    modes = [arg_value(args, "--mode")] if arg_value(args, "--mode") else list(profile["modes"].keys())
    buyers = [arg_value(args, "--buyer")] if arg_value(args, "--buyer") else [next(iter(profile["buyers"]))]
    scenarios = [arg_value(args, "--scenario")] if arg_value(args, "--scenario") else list(profile["scenarios"].keys())
    out = {}
    for sc in scenarios:
        for buyer in buyers:
            for md in modes:
                p = apply_overrides(profile, profile["scenarios"].get(sc, {}))
                p = apply_overrides(p, profile["buyers"].get(buyer, {}))
                p = apply_overrides(p, profile["modes"].get(md, {}))
                p["_insurance_year1"] = insurance_for_year(p["insurance"], 1)
                key = f"{sc}/{buyer}/{md}"
                out[key] = run(p)
                if "--json" not in args:
                    print_markdown(out[key], f"{profile['vehicle']} · {sc} · {buyer} · {md}")
    if "--json" in args:
        print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
