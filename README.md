# 新能源与混动车购车评测

> **证据驱动评价 + 购车 + 用车 10 年生命周期成本 + 购车评测 PDF 生成（spec 驱动，一条命令出报告，Windows/macOS/Linux 通用）**
> 适用于：**中国市场新能源与混合动力乘用车**（纯电 / 插混 / 增程 / 油混，轿车 / SUV / MPV / 跨界）的购车评测、车型对比、落地价与养车成本测算、购买建议。
> 不适用于：燃油车单独评测（仅作成本参照）/ 摩托车 / 二手车 / 泛汽车行业研究 / 汽车新闻 / 单纯参数查询。

作者：**[钙奶小冰](https://github.com/gainaixiaobing)**（gainaixiaobing） ｜ License: [MIT](LICENSE)

---

## 这是什么？

一套面向 **新能源与混合动力汽车** 的 **评价方法 + 10 年生命周期成本模型 + 自动购车评测 PDF 生成**：

1. **评价体系**：不接受「参数搬运工」式评价，把一辆车拆成 **底层技术 → 硬件能力 → 工程实现 → 实际表现 → 市场验证 → 长期可靠性 → 当前价格** 的完整证据链，最终回答三个不同的问题：**车好不好？ ≠ 现在值不值得买？ ≠ 适不适合这个用户？**
2. **生命周期成本**：回答「落地多少钱、每年养车多少钱、10 年一共花多少」。落地价按优惠逐项叠加（厂家权益 / 国家补贴 / 购置税减免 / 金融方案），用车成本按燃油 + 充电 + 保险 + 车船税 + 保养维修逐年计算；插混必须分「有家充 / 无家充 / 不充电」三种情况，并与同级燃油车同口径对比。政策参数统一来自 [`references/policy-2026.json`](references/policy-2026.json)。
3. **PDF 生成**：将评价结果自动渲染为统一、专业、可阅读的购车评测报告，第一页固定为评价体系介绍（方法论品牌页），按「评价体系 → 产品力 → 落地价 → 生命周期成本 → 场景 → 决策 → 证据」输出；支持单车 9 页与双车 9 页横向对比。

## 核心特性

### 评价体系

| 特性 | 说明 |
|---|---|
| **9 维产品力体系** | 能源效率 15% / 动力系统与补能 20% / 底盘与驾驶 15% / 安全与车身 15% / 智能驾驶 10% / 智能座舱 7.5% / 设计与体验 7.5% / 整车工程 5% / 长期可靠性 5%（固定顺序，禁止机械平均） |
| **动力形式适配** | 同一九维框架覆盖纯电 / 插混 / 增程 / 油混；② 维按动力形式切换评价重点；插混成本必须分三种充电条件；详见 [`references/powertrain-rules.md`](references/powertrain-rules.md) |
| **证据双标法** | 每个数据标注 `[来源可信度][车型匹配度]`，如 C-NCAP 官方：[S][A1]；F/I/J 三级标记严禁混用；评分带置信度、合理区间与最大不确定性 |
| **底线与反证** | 安全 / 严重可靠性 / 重大质量缺陷 = 一票否决或硬性警告；每个关键结论后必须自我质疑「结论可能错在哪里？」 |
| **配置四级验证** | 硬件 → 能力 → 实际表现 → 用户价值（800V ≠ 补能优秀，激光雷达 ≠ 智驾优秀） |
| **三重独立指标** | 产品力 / 当前价格竞争力 / 场景匹配度不合并；价格不能反向修改产品力评分 |
| **10 年生命周期成本** | 落地价三档（无优惠 / 常规 / 最多叠加）+ 第 1–10 年逐年成本表 + 三充电条件 + 乐观/基准/保守区间 + 同级燃油车参照；政策按年份切换（购置税减半、插混车船税 2027 年起恢复征收、纯电不征） |
| **横向对比模式** | 两车/多车型对比：可比性声明、九维平行比较、购买价值对决、分别给出产品力/性价比/长期持有/场景胜者，禁止「总分高=胜」 |

### PDF 生成

| 特性 | 说明 |
|---|---|
| **spec 驱动，一条命令出报告** | 新车型只填 `references/specs/<车>.json`（九维文案/落地价/场景/证据）+ 成本参数 JSON，运行 `python scripts/report_pipeline.py <spec> <输出.pdf>`（macOS/Linux 也可 `bash scripts/make_report.sh`）即完成 HTML→PDF→机械质检→渲染图；金额数字用占位符由计算器自动替换，不写排版代码 |
| **P1 = 评价体系页面（硬性）** | 无论评测什么车型，第一页固定为「我们如何评价一辆新能源汽车？」——3×3 九宫格 + 四层决策横条 + FINAL DECISION；不出现任何车型名/参数/结论 |
| **固定报告结构** | 单车 9 页：P1 评价体系 → P2 车型概览 → P3/P4 九维产品力 → P5 购车落地价 → P6 10 年生命周期成本 → P7 充电条件与敏感性 → P8 场景适配与决策 → P9 证据与数据质量 |
| **双车对比报告** | `mode: "compare"` 的 spec 自动走 `scripts/build_compare.py`：双车 Hero + 可比性声明 → 九维双色 Score Bar 对比 → 价格/权益差 → 3 年 TCO → 溢价分析 → 场景 + 最终决策 → 人群建议 + 证据质量；模板见 [`references/specs/compare-template.json`](references/specs/compare-template.json) |
| **时效检查** | 生成前检查 `query_date` 距今是否超过 60 天、车型 `incentives` note 是否含已过日期，命中打印警告（不阻断），避免把过期价格/权益印进报告 |
| **设计系统** | 深蓝（理性/专业）+ 橙（决策/强调）双品牌色；A4 竖版；现代汽车研究机构 + 科技产品报告 + 高端编辑设计；CSS 组件库固化在 `templates/ev-review-design.css` |
| **机械质检 + 视觉抽检** | `qa_check.py` 自动检查页数、逐页填充率、溢出页、压页脚、残留占位符；`qa_render.py` 渲染全页 + contact sheet；`text_diff.py` 逐页比对新旧 PDF 文本 |
| **回归测试** | 51 项断言（49 项数值/对比断言：秦L DM-i 插混单车、钛7 EV 纯电单车、钛7 EV vs 小鹏 G7 双车对比 + 2 项 ev/phev 骨架模板检查）+ 3 份 PDF 生成与机械质检；GitHub Actions 在 push/PR 自动跑 `regression.py --skip-pdf` |

## 文件结构

```text
ev-comprehensive-review/
├── SKILL.md                              # 指向技能正本的短说明 + 规则文档索引
├── README.md
├── CHANGELOG.md                          # 版本历史
├── LICENSE                               # MIT
├── .github/workflows/regression.yml      # push/PR 自动跑 regression.py --skip-pdf
├── scripts/
│   ├── report_pipeline.py                # ★ 一条命令：spec → HTML → PDF → 质检 → 预览图（自动分派单车/对比）
│   ├── build_report.py                   # 单车生成器：prepare() 数据准备 + 占位符替换
│   ├── pages.py                          # 单车 9 页 HTML 拼装（9 个页面函数）
│   ├── build_compare.py                  # 双车对比生成器（9 页，复用占位符与设计系统组件）
│   ├── package_skill.py                  # ★ 组装可安装技能包 dist/ev-comprehensive-review（不入库）
│   ├── make_report.sh                    # 兼容入口（macOS/Linux），转调 report_pipeline.py
│   ├── chrome_pdf.py                     # 跨平台查找 Chrome/Edge 并打印 A4 PDF
│   ├── qa_check.py                       # 机械质检：页数/填充率/溢出页/压页脚/残留占位符
│   ├── qa_render.py                      # PDF 逐页 PNG + contact sheet（跨平台）
│   ├── qa_env.py                         # 自动准备 pymupdf/pillow 隔离环境（临时 venv）
│   ├── text_diff.py                      # 逐页比对两份 PDF 文本（改版回归用）
│   ├── regression.py                     # 回归：49 项金额/对比断言 + 2 项骨架模板断言 + 3 份 PDF 质检
│   ├── new_car.py                        # 新车型骨架：复制模板 + TODO 清单 + _scaffold 守卫
│   ├── lifecycle_cost.py                 # 10 年生命周期成本计算器（合并 policy、validate 校验，纯标准库）
│   ├── render_lifecycle.py               # 生命周期结果 → 报告 HTML 片段
│   └── generate.sh / qa.sh               # 兼容入口（macOS/Linux）
├── templates/
│   ├── ev-review-design.css              # 新能源与混动报告设计系统（组件库）
│   ├── ev-layouts.html                   # 版式骨架参考（P1 九宫格 / Hero / 九维 / 价格 / 生命周期 / 场景 / 决策 / 证据）
│   └── assets/                           # 报告用车辆图片与占位图
└── references/
    ├── SKILL.md                          # ★ 技能正本（轻量版 SKILL 正文；打包时成为技能包根 SKILL.md）
    ├── evaluation-rules.md               # 九维评价细则、评分规范、横向对比规则
    ├── evidence-rules.md                 # 证据体系、来源冲突、结论限制、数据质量审计
    ├── powertrain-rules.md               # 动力形式适配规则（纯电 / 插混·增程 / 油混）
    ├── lifecycle-cost-model.md           # 10 年生命周期成本与 TCO 模型
    ├── report-rules.md                   # PDF 报告版式、P1 规则、QA 管线、陷阱
    ├── policy-2026.json                  # ★ 共享税政参数（购置税/车船税，含文号与来源）
    ├── specs/                            # ★ 报告内容规格
    │   ├── qinl-dm-i.json                # 秦L DM-i 2026款 128KM领先型（插混单车）
    │   ├── tai7-ev-675-rwd.json          # 钛7 EV 2026款 675KM后驱闪充版（纯电单车）
    │   ├── tai7-vs-g7.json               # 钛7 EV vs 小鹏 G7（双车对比，对齐回归基线）
    │   └── compare-template.json         # 双车 spec 模板（带 _scaffold 守卫）
    ├── qinl-dm-i-lifecycle.json          # 秦L DM-i 成本参数（powertrain + policy 引用）
    ├── tai7-ev-675-rwd-lifecycle.json    # 钛7 EV 成本参数
    ├── ice-sedan-reference.json          # 同级燃油轿车参照参数（模型假设）
    ├── ice-suv-reference.json            # 同价位燃油 SUV 参照参数（模型假设）
    ├── regression-tai7-g7.json           # 回归基线（双车对比）
    ├── regression-qinl-dm-i.json         # 回归基线（插混单车 + 生命周期）
    └── regression-tai7-ev.json           # 回归基线（纯电单车 + 生命周期）
```

> 生成的正式报告（`reports/`）与技能包产物（`dist/`、`skills/`）均在 `.gitignore` 中，只留本地。

## 快速使用

### 打包并安装为 Agent Skill（Claude Code / Codex / Cursor / Gemini CLI / Hermes…）

根目录是唯一源头；安装前先运行 `python scripts/package_skill.py`，生成 `dist/ev-comprehensive-review/`（内含 `SKILL.md`、`scripts/`、`templates/`、`references/`），再复制或软链接到对应工具的技能目录：

```bash
python scripts/package_skill.py

# 以下按需选一个目标目录
mkdir -p ~/.claude/skills && cp -r dist/ev-comprehensive-review ~/.claude/skills/
mkdir -p ~/.agents/skills && cp -r dist/ev-comprehensive-review ~/.agents/skills/
mkdir -p ~/.hermes/skills/automotive && cp -r dist/ev-comprehensive-review ~/.hermes/skills/automotive/

# 或者软链接（重新打包后自动跟随）
ln -s "$(pwd)/dist/ev-comprehensive-review" ~/.agents/skills/ev-comprehensive-review
```

技能包遵循 [Agent Skills](https://agentskills.io) 标准（`SKILL.md` + `references/`），按 `description` 自动匹配触发；Codex 中也可输入 `/skills` 调用，其他工具把 `dist/ev-comprehensive-review/` 放进技能目录即可。之后对 Agent 说：

- 「测评钛7 EV 675KM 后驱闪充版」（单车型模式）
- 「钛7 和 G7 怎么选」（横向对比模式）
- 「秦L DM-i 值得买吗，落地多少、10 年养车多少钱」（插混单车 + 10 年生命周期成本）

### 一条命令出一份新车型 PDF（单车）

```bash
# 1. 生成骨架（推荐）：复制模板 + 清空模板结论 + 生成 TODO 清单
python scripts/new_car.py haishi-06-dmi --name "比亚迪 海狮06 DM-i 2026款 128KM领先型" --template phev --msrp 129800
#    纯电用 --template ev；可选 --image 图片路径（复制到 templates/assets/）
#    产出：references/specs/<slug>.json、references/<slug>-lifecycle.json、references/<slug>-todo.md
# 2. 按 TODO 填参数与文案；骨架 JSON 带 "_scaffold" 标记，未删除前流水线会拒绝出正式 PDF
# 3. 一条命令：HTML → PDF → 机械质检 → contact sheet
python scripts/report_pipeline.py references/specs/<car>.json reports/<车型>购车评测报告.pdf
#    macOS / Linux 也可用：bash scripts/make_report.sh ...
# 4. 看输出目录里的 contact_sheet.png 一眼；qa_check 报「需要处理」的页才放大看
# 5. 改完重跑同一命令；怀疑改版误改文字时：
python scripts/text_diff.py reports/<旧版>.pdf reports/<新版>.pdf
```

金额数字用 `[[landed_wan]]`、`[[net_best_wan]]`、`[[gap_hi_wan]]`、`[[perkm_home]]` 等占位符由计算器自动替换，不要手填。依赖：**Python 3.9+ 与 Chrome 或 Edge**（Windows / macOS / Linux 均可，自动查找浏览器，也可用 `CHROME_PATH` 指定）。首次跑质检会在系统临时目录建独立环境（自动安装 pymupdf/pillow）；可用 `EV_QA_VENV` 指定固定目录。若 `query_date` 超过 60 天或优惠 note 含已过日期，生成前会打印时效警告（不阻断）。

### 双车对比报告

```bash
# 1. 复制双车 spec 模板（mode: compare），按字段填写两台车与九维对比内容
cp references/specs/compare-template.json references/specs/<a>-vs-<b>.json
# 2. 同一条流水线自动识别 mode 并调用 build_compare.py
python scripts/report_pipeline.py references/specs/<a>-vs-<b>.json reports/<A>vs<B>对比报告.pdf
# 或单独生成 HTML：
python scripts/build_compare.py references/specs/<a>-vs-<b>.json /tmp/compare.html
```

双车 spec 复用占位符机制：`[[a_price_wan]]`、`[[b_price_wan]]`、`[[price_gap]]`（元）、`[[price_gap_wan]]`（万元）、`[[a_product]]`、`[[b_product]]`（按九维权重聚合的约分）。实例 [`references/specs/tai7-vs-g7.json`](references/specs/tai7-vs-g7.json) 与回归基线 [`references/regression-tai7-g7.json`](references/regression-tai7-g7.json) 逐项对齐。

### 改动后跑回归（生成器 / 模板 / 成本参数动过就要跑）

```bash
python scripts/regression.py              # 全量：51 项断言（49 数值/对比 + 2 骨架模板）+ 3 份 PDF 质检（约 30–40 秒）
python scripts/regression.py --skip-pdf   # 只跑数值（没有浏览器时）
```

GitHub Actions（`.github/workflows/regression.yml`）在 push / PR 时自动跑 `python scripts/regression.py --skip-pdf`（纯标准库，秒级）；含 PDF 生成与机械质检的全量回归需要本地 Chrome/Edge 环境，留在本地手动执行。回归失败会直接打印「字段 / 实际 / 基线」，不用自己翻 PDF 对数。

### 手动按体系分析

按 [`references/SKILL.md`](references/SKILL.md) 中的流程执行：确认车型（五重绑定）→ 参数表 → 9 维评分（每维：分数 + 区间 + 置信度 + 最大不确定性）→ 短板/隐藏优势 → 反证 → 购车落地价与优惠叠加 → 10 年生命周期成本 → TCO → 竞品锚点 → 最终结论（五档：推荐购买 / 有条件推荐 / 不推荐 / 建议等待 / 暂不建议）。各专项规则见 `references/` 下的评价细则、证据体系、动力形式、生命周期成本与报告规则文档。

## 报告结构（PDF 生成规范）

```text
P1  · 评价体系（固定页，无车型名：9 维九宫格 + 四层决策）
P2  · 车型概览（一句话结论 + 外观图 + 五重绑定 + 核心参数表）
P3  · 九维产品力 01–04（每维：分数 + 区间 + 置信度 + 证据码 + 依据）
P4  · 九维产品力 05–09 + 综合分 + 重大证据缺口提示框
P5  · 购车落地价（四种购车人阶梯价 + 优惠逐项 + 政策叠加）
P6  · 10 年逐年成本（KPI + 逐年表 + 保养口径 + 政策时间线 + 可选成本构成图）
P7  · 充电条件对比（成本条形 + 乐观/基准/保守 + 敏感性 + 可选分电价表）
P8  · 场景适配与决策（场景矩阵 + 最终结论 + 版本建议表 + 等待价值）
P9  · 证据与数据质量（证据等级表 + Data Quality Audit + 缺口 + 来源）
```

> 单车 9 页由 `scripts/build_report.py`（数据准备）+ `scripts/pages.py`（页面拼装）按 `references/specs/` 内容规格生成；双车对比 9 页由 `scripts/build_compare.py` 按 `mode: "compare"` 的规格生成。

## 版本

当前版本：**V3.5（PDF 报告流水线 V1.3）**，历史变更见 [CHANGELOG.md](CHANGELOG.md)。

## 许可

MIT License（详见 [LICENSE](LICENSE)），欢迎自由使用、修改、传播，请保留作者署名。

**主题标签**：新能源车评价 · 混动车评测 · 购车落地价 · 10 年生命周期成本 · 证据驱动决策 · 购车评测 PDF（GitHub Topics 已同步）。