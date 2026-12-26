#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
new_car.py — 新车型评测骨架：复制最接近的模板，替换车名/价格，生成 TODO 清单并做结构校验。

用法:
    python scripts/new_car.py <slug> --name "品牌 车型 年款 版本" --template ev|phev [--msrp 199800] [--image 图片路径] [--out-dir 目录]

产物:
    references/<slug>-lifecycle.json   成本参数（复制模板，数字仍是模板假设，需逐项核对）
    references/specs/<slug>.json       九页内容规格（版式完整，文案标成【新车】，需改写）
    references/<slug>-todo.md          人工核对清单

安全阀：两个 JSON 都带 "_scaffold" 标记，未删除前 build_report/report_pipeline 拒绝出报告，
避免把模板车型的结论当成新车结论发出去。只想检查结构可加 --allow-scaffold。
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
PLACEHOLDER = "【新车】"

TEMPLATES = {
    "ev": {
        "label": "纯电（钛7 EV 模板）",
        "lifecycle": "references/tai7-ev-675-rwd-lifecycle.json",
        "spec": "references/specs/tai7-ev-675-rwd.json",
        "vehicle": "方程豹 钛7 EV 2026款 675KM后驱闪充版",
        "tokens": ["方程豹 钛7", "方程豹", "钛7"],
    },
    "phev": {
        "label": "插混（秦L DM-i 模板）",
        "lifecycle": "references/qinl-dm-i-lifecycle.json",
        "spec": "references/specs/qinl-dm-i.json",
        "vehicle": "比亚迪 秦L DM-i 2026款 128KM领先型",
        "tokens": ["比亚迪 秦L", "比亚迪", "秦L"],
    },
}


def walk_replace(value, tokens):
    if isinstance(value, str):
        for token in tokens:
            value = value.replace(token, PLACEHOLDER)
        return value
    if isinstance(value, list):
        return [walk_replace(item, tokens) for item in value]
    if isinstance(value, dict):
        return {key: walk_replace(item, tokens) for key, item in value.items()}
    return value


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def todo_markdown(slug: str, name: str, template: dict, msrp: int, image_note: str) -> str:
    return f"""# {name} · 评测骨架 TODO

> 由 `scripts/new_car.py` 基于「{template['label']}」生成（{date.today().isoformat()}）。
> 版式、九页结构、占位符已就绪；**所有文案与数字都还是模板值**，逐项核对后再出报告。

## 1. 先改身份与价格

- [ ] `references/{slug}-lifecycle.json` → `vehicle`：改成正式车型全称（当前：{name}）
- [ ] `purchase.msrp` / `purchase.invoice_price`：当前按 {msrp:,} 元，核对指导价与经销商实际裸车价
- [ ] `purchase.note`：写清现金优惠、权益有效期、是否有地区差异
- [ ] `incentives`：模板里的置换/金融/赠送权益是**模板车型**的，逐项替换或删除
- [ ] 外观图：{image_note}

## 2. 五重绑定（缺一不可）

- [ ] 车型 / 年款 / 版本 / 动力形式与电池 / 中国市场（山东口径）
- [ ] 同车名不同动力（EV / DM-i / 增程）的碰撞、能耗、配置**不得互套**
- [ ] 每个关键数据补 `[来源可信度][车型匹配度]`，如 C-NCAP 官方：[S][A1]

## 3. 九页内容（全部需要改写）

- [ ] P2 `p2.verdict`：一句话结论（当前是占位文案）
- [ ] P3–P4 `dims`：九维评分 + 区间 + 置信度 + 证据码 + 依据；分数不能机械平均
- [ ] P5 落地价：`p5.sub` / `inc_html` / `policy_html` 按本车权益重写
- [ ] P6 用车成本：保养、保险、残值口径按本车核对
- [ ] P7 充电条件：`modes` / `scenario_rows` / 敏感性按动力形式调整（纯电无「不充电」档）
- [ ] P8 场景与决策：`scenes_html` / `final` / `versions_html` 必须来自本车证据
- [ ] P9 证据页：`evidence_html` / `gaps_html` / `quality` / `sources` 全部替换
- [ ] 清理所有 `{PLACEHOLDER}` 占位（当前 {template['label']} 的文案已标成占位）

## 4. 结构校验（改的过程中随时跑）

```bash
python scripts/build_report.py references/specs/{slug}.json /tmp/{slug}.html --allow-scaffold
```

## 5. 出正式报告

1. 删除两个 JSON 顶部的 `"_scaffold"` 字段
2. 跑：

```bash
python scripts/report_pipeline.py references/specs/{slug}.json "reports/{name}购车评测报告.pdf"
```

3. 看 `contact_sheet.png`；机械质检报「需要处理」的页再逐页放大
4. 最后跑 `python scripts/regression.py`，确认没把既有两份报告改坏
"""


def blank_claims(spec: dict, name: str) -> dict:
    """把模板车型的具体结论/分数/证据清成占位符，只保留版式与维度名称。"""
    p2 = spec.setdefault("p2", {})
    p2["verdict"] = "【待改写】一句话结论：这辆车是谁、赢在哪、最大短板是什么（必须来自本车证据）。"
    p2["image_caption"] = "外观图：待补（官方图）"
    p2["note"] = "【待核对】同车名不同动力版本的差异，禁止把别的版本数据套到本车。"
    p2["kpis"] = [[label, "【待填】"] for label, _value in p2.get("kpis", [])]
    p2["specs"] = [[label, "【待填】"] for label, _value in p2.get("specs", [])]
    p2["vehicle"] = {
        "name": name,
        "ver": "【待填：年款 · 动力形式 · 电池 · 中国市场】",
        "price": "【待填】指导价 / 分析版本",
        "body": "<b>【待填】</b>动力 · 电池 · 补能 · 尺寸 · 质保（按官方配置表填充）",
    }

    spec["p4_box_html"] = "<div class='note-box'>【待改写】重大证据缺口与风险提示（安全 / 可靠性 / 质量缺陷）。</div>"

    for dim in spec.get("dims", []):
        dim["score"] = "—"
        dim["range"] = "—"
        dim["conf"] = "待评估"
        dim["conf_cls"] = "conf-mid"
        dim["note"] = "<b>【待改写】</b>本维度的依据、实测数据与证据码。"
        dim["unc"] = "【待填】最大不确定性"

    for row in spec.get("summary", []):
        if len(row) >= 3:
            row[1], row[2] = "—", "【待填】"

    spec["dim_title_1"] = "【待填】版本 · 01–04"
    spec["dim_title_2"] = "05–09 与综合"

    p5 = spec.setdefault("p5", {})
    p5["sub"] = "【待填】开票裸车价与优惠口径（指导价、现金优惠、权益有效期）。"
    p5["inc_html"] = (
        "<div class='inc-row'><div class='nm'>【待填】现金优惠 / 置换补贴 / 金融权益</div>"
        "<div class='cond'>资格 · 有效期 · 现金或非现金</div><div class='amt'>—</div></div>"
    )
    p5["policy_html"] = "<div class='p y1'>【待填】购置税 / 车船税 / 以旧换新政策（按年份与地区）。</div>"
    p5["note"] = "⚠️ 草稿：价格与权益尚未核对，禁止直接交付。"

    p6 = spec.setdefault("p6", {})
    p6["maintenance"] = "【待填】保养周期与费用口径（首保、年均保养、出保维修预备金）。"
    p6["policy_html"] = "<div class='p y1'>【待填】质保 / 车船税 / 政策时间线。</div>"

    p7 = spec.setdefault("p7", {})
    for mode in p7.get("modes", []):
        mode["sub"] = f"【待填】电价口径 · [[perkm_{mode.get('mode', 'main')}]] 元/公里"
    p7["scenario_note"] = "【待填】乐观 / 保守情景假设（年里程、能耗、残值）。"
    p7["note"] = "【待改写】最大不确定项（残值 / 政策 / 实测样本）。"
    if "gap" in p7:
        p7["gap"] = {"k": "【待填】与参照车型相比", "d": "【待改写】10 年净持有成本差异"}

    p8 = spec.setdefault("p8", {})
    p8["scenes_html"] = (
        "<div class='sc'><div><div class='n'>【待填】有家充 / 无家充</div>"
        "<div class='d'>【待改写】适合与注意的场景</div></div></div>"
    )
    p8["final"] = {
        "v": "【待改写】最终结论（推荐购买 / 有条件推荐 / 不推荐 / 建议等待）",
        "why": "【待改写】因为：……（每条都要有证据）",
        "alt": "【待改写】买之前先确认：……",
    }
    p8["versions_html"] = "<tr><td class='k'>【待填】预算 / 场景</td><td>—</td><td>【待改写】版本建议</td></tr>"
    p8["note"] = "【待改写】等待价值与权益时效。"

    p9 = spec.setdefault("p9", {})
    p9["evidence_html"] = "<tr><td><span class='ev-lvl ev-s'>[S]</span></td><td>【待填】关键数据</td><td>【待改写】来源与状态</td></tr>"
    p9["badges_html"] = "<span class='badge'>【待填】证据边界</span>"
    p9["gaps_html"] = "<tr><td class='k'>【待填】证据缺口</td><td>【待改写】影响与处理</td></tr>"
    p9["quality"] = "【待改写】数据质量：高 / 中 / 低，以及理由。"
    p9["sources"] = "【待填】主要来源：官方配置与权益页、实测媒体、车主口碑、政策文件。"
    return spec


def main() -> None:
    parser = argparse.ArgumentParser(description="生成新车型评测骨架")
    parser.add_argument("slug", help="文件名标识，小写字母/数字/连字符，如 haishi-06-dmi")
    parser.add_argument("--name", required=True, help='车型全称，如 "比亚迪 海狮06 DM-i 2026款 128KM领先型"')
    parser.add_argument("--template", choices=sorted(TEMPLATES), default="ev", help="复制哪套模板（默认 ev）")
    parser.add_argument("--msrp", type=int, help="指导价（元）；不填则沿用模板价，TODO 会提醒核对")
    parser.add_argument("--image", help="外观图路径；不填则用 templates/assets/placeholder.svg")
    parser.add_argument("--out-dir", help="输出根目录（默认仓库根；测试/试跑可指向临时目录）")
    parser.add_argument("--force", action="store_true", help="覆盖已存在的同名骨架")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.slug):
        raise SystemExit("slug 只能用小写字母、数字和连字符，例如 haishi-06-dmi。")

    template = TEMPLATES[args.template]
    base = Path(args.out_dir).expanduser().resolve() if args.out_dir else REPO
    spec_path = base / "references" / "specs" / f"{args.slug}.json"
    life_path = base / "references" / f"{args.slug}-lifecycle.json"
    todo_path = base / "references" / f"{args.slug}-todo.md"
    for path in (spec_path, life_path, todo_path):
        if path.exists() and not args.force:
            raise SystemExit(f"已存在：{path.relative_to(base)}（要覆盖加 --force）")

    life = walk_replace(load(REPO / template["lifecycle"]), template["tokens"])
    spec = walk_replace(load(REPO / template["spec"]), template["tokens"])
    old_msrp = int(load(REPO / template["lifecycle"])["purchase"]["msrp"])
    msrp = args.msrp or old_msrp

    life["vehicle"] = args.name
    life["purchase"]["msrp"] = msrp
    life["purchase"]["invoice_price"] = msrp
    life["purchase"]["note"] = "TODO：核对指导价、经销商挂牌价、现金优惠与权益有效期（骨架默认按指导价=开票裸车价）"
    if "note" in life.get("residual", {}):
        life["residual"]["note"] = "【待填】残值模型假设与锚点（上市时间、同价位样本、电池衰减）。"
    if "note" in life.get("insurance", {}):
        life["insurance"]["note"] = "【待填】首年保险与逐年折扣口径（交强险 + 商业险）。"

    spec["title"] = f"{args.name} 购车评测（草稿）"
    spec["profile"] = f"references/{args.slug}-lifecycle.json" if base == REPO else str(life_path)
    if args.image:
        source = Path(args.image).expanduser().resolve()
        if not source.is_file():
            raise SystemExit(f"图片不存在：{source}")
        target = base / "templates" / "assets" / f"{args.slug}{source.suffix.lower()}"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        spec["image"] = f"templates/assets/{target.name}"
        image_note = f"已复制到 `templates/assets/{target.name}`，确认裁切比例（建议 16:10，cover 不切车顶/车轮）"
    else:
        spec["image"] = "templates/assets/placeholder.svg"
        image_note = "当前是占位图；换成官方外观图后把 `spec.image` 指过去"

    spec = blank_claims(spec, args.name)

    marker = {
        "template": template["label"],
        "created": date.today().isoformat(),
        "note": "骨架：核对并改写后删除本字段，才能出正式报告",
    }
    life = {"_scaffold": marker, **life}
    spec = {"_scaffold": marker, **spec}

    if msrp != old_msrp:
        # 文案里出现的旧价格（逗号分隔 / 万元两位小数）同步替换，避免正文与计算器对不上
        old_comma, new_comma = f"{old_msrp:,}", f"{msrp:,}"
        old_wan, new_wan = f"{old_msrp / 10000:.2f}", f"{msrp / 10000:.2f}"
        for key, value in list(spec.items()):
            if isinstance(value, str):
                spec[key] = value.replace(old_comma, new_comma)
            elif isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    if isinstance(sub_value, str):
                        value[sub_key] = sub_value.replace(old_comma, new_comma).replace(old_wan, new_wan)

    save(life_path, life)
    save(spec_path, spec)
    todo_path.write_text(todo_markdown(args.slug, args.name, template, msrp, image_note), encoding="utf-8")

    print(f"已生成：{spec_path.relative_to(base)}")
    print(f"已生成：{life_path.relative_to(base)}")
    print(f"清单  ：{todo_path.relative_to(base)}")

    leftovers = json.dumps(spec, ensure_ascii=False).count(PLACEHOLDER) + json.dumps(life, ensure_ascii=False).count(PLACEHOLDER)
    print(f"待替换占位：{leftovers} 处 {PLACEHOLDER}")

    work = Path(tempfile.gettempdir()) / "ev-scaffold" / f"{args.slug}.html"
    work.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "build_report.py"), str(spec_path), str(work), "--allow-scaffold"],
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit("结构校验失败：按上面的报错修 spec 后再继续。")
    print("结构校验通过（版式能生成；内容仍需按 TODO 改写）。")


if __name__ == "__main__":
    main()
