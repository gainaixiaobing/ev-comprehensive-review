# 新能源与混动车购车评测

> **证据驱动评价 V3.5 + 购车 + 用车 10 年生命周期成本 + 购车评测 PDF 生成 V1.3（spec 驱动，一条命令出报告，Windows/macOS/Linux 通用）**
> 适用于：**中国市场新能源与混合动力乘用车**（纯电 / 插混 / 增程 / 油混，轿车 / SUV / MPV / 跨界）的购车评测、车型对比、落地价与养车成本测算、购买建议。
> 不适用于：燃油车单独评测（仅作成本参照）/ 摩托车 / 二手车 / 泛汽车行业研究 / 汽车新闻 / 单纯参数查询。

作者：**[钙奶小冰](https://github.com/gainaixiaobing)**（gainaixiaobing） ｜ License: [MIT](LICENSE)

---

## 这是什么？

一套面向 **新能源与混合动力汽车（纯电 / 插混 / 增程 / 油混）** 的**评价方法 + 10 年生命周期成本模型 + 自动购车评测 PDF 生成**：

1. **评价体系**：不接受"参数搬运工"式评价，把一辆车拆成 **底层技术 → 硬件能力 → 工程实现 → 实际表现 → 市场验证 → 长期可靠性 → 当前价格** 的完整证据链，最终回答三个完全不同的问题：

   > **车好不好？ ≠ 现在值不值得买？ ≠ 适不适合这个用户？**

2. **生命周期成本**：回答「落地多少钱、每年养车多少钱、10 年一共花多少」。落地价按优惠逐项叠加（厂家权益 / 国家补贴 / 购置税减免 / 金融方案），用车成本按 燃油 + 充电 + 保险 + 车船税 + 保养维修 逐年计算；插混必须分「有家充 / 无家充 / 不充电」三种情况，并与同级燃油车同口径对比。

3. **PDF 生成**：将评价结果自动渲染为一份**统一、专业、可阅读的购车评测报告**，第一页固定为评价体系介绍（方法论品牌页），严格按照「评价体系 → 产品力 → 落地价 → 生命周期成本 → 场景 → 决策 → 证据」的结构输出。

## 核心特性

### 评价体系（V3.5）

| 特性 | 说明 |
|---|---|
| **9 维产品力体系** | 能源效率 15% / 动力系统与补能 20% / 底盘与驾驶 15% / 安全与车身 15% / 智能驾驶 10% / 智能座舱 7.5% / 设计与体验 7.5% / 整车工程 5% / 长期可靠性 5%（固定顺序，禁止机械平均） |
| **动力形式适配** | 同一九维框架覆盖纯电 / 插混 / 增程 / 油混；② 维按动力形式切换评价重点（发动机、混动架构、电池、充/加油）；插混成本必须分三种充电条件；详见 `references/powertrain-rules.md` |
| **证据双标法** | 每个数据标注 `[来源可信度][车型匹配度]`，如 C-NCAP 官方：[S][A1] |
| **来源可信度** | S 官方/C-NCAP/工信部 ｜ A 权威媒体实测 ｜ B 汽车之家/论坛 ｜ C 单博主 ｜ D 传闻（禁作关键结论） |
| **车型匹配度** | A1 同车型同版本 ｜ A2 同车型不同版 ｜ B 同平台 ｜ C 旧年款 ｜ D 间接推测 |
| **F/I/J 三级标记** | 事实 Fact / 推论 Inference / 判断 Judgment，严禁混用 |
| **评分置信度** | 分数必带置信度（高/中/低）+ 合理区间；反精度原则：宁可"7~8 分"不假装"7.4 分" |
| **反证机制** | 每个关键结论后必须自我质疑："结论可能错在哪里？" |
| **底线机制** | 安全 / 严重可靠性 / 重大质量缺陷 = 一票否决或硬性警告；重大安全证据缺口必须触发风险提示 |
| **配置四级验证** | 硬件 → 能力 → 实际表现 → 用户价值（800V≠补能优秀，激光雷达≠智驾优秀） |
| **三重独立指标** | 产品力 / 当前价格竞争力 / 场景匹配度，三个分数不合并；价格不能反向修改产品力评分 |
| **五重绑定** | 车型 → 年款/生产时间 → 版本 → 动力/电池 → 中国市场；跨版本/同平台数据必须标"参考数据" |
| **TCO 总拥有成本** | 3/5 年：购车+保险+电费+保养+维修-残值；数据不足给估算区间+假设；±5% 残值敏感度 |
| **10 年生命周期成本** | 落地价三档（无优惠 / 常规 / 最多叠加）+ 第 1–10 年逐年成本表 + 三充电条件 + 乐观/基准/保守区间 + 同级燃油车参照；政策按年份切换（购置税减半、插混车船税 2027 年起恢复征收等） |
| **横向对比模式** | 支持两车/多车型对比（可比性声明、9 维平行比较、购买价值对决、禁止"总分高=胜"） |
| **单车型模式** | 支持单车评测（场景矩阵"适合/注意"两列、竞品锚点参照） |
| **分析原则** | 参数不是能力；硬件不是体验；降价提升购买价值而非技术水平；禁止无证据绝对排名…… |

### PDF 生成（V1.3）

| 特性 | 说明 |
|---|---|
| **spec 驱动，一条命令出报告** | 新车型只填 `references/specs/<车>.json`（九维文案/落地价/场景/证据）+ 成本参数 JSON，运行 `python scripts/report_pipeline.py <spec> <输出.pdf>`（macOS/Linux 也可 `bash scripts/make_report.sh`）即完成 HTML→PDF→机械质检→渲染图；金额数字用占位符由计算器自动替换，不写排版代码 |
| **P1 = 评价体系页面（硬性）** | 无论评测什么车型，第一页固定为「我们如何评价一辆新能源汽车？」（标题只随动力形式替换一个词）——3×3 九宫格（图标+编号+名称+关键词）+ 四层决策横条 + FINAL DECISION；不出现任何车型名/参数/结论 |
| **固定报告结构** | P1 评价体系 → P2 车型概览 → P3+ 9 维产品力 → 购车落地价 → 10 年生命周期成本 → 场景适配 → 最终决策 → 证据与数据质量（固定 9 页） |
| **四层决策逻辑** | 产品力（9 维）→ 当前购买价值（价格·权益·TCO）→ 场景适配（城市·冰雪·家庭…）→ 最终决策（买/等/不买） |
| **证据呈现** | 正文只用 [S]/[A]/[B]/[C] 简码；三状态标记：已确认 / 模型估算 / 证据不足；置信度+区间+最大不确定性 |
| **设计系统** | 深蓝(理性/专业)+橙(决策/强调)双品牌色；A4 竖版；现代汽车研究机构 + 科技产品报告 + 高端编辑设计；避免 AI 模板感/emoji 滥用/彩虹色 |
| **机械质检 + 视觉抽检** | `qa_check.py` 自动检查页数、逐页填充率、溢出页、压页脚、残留占位符；`qa.sh` 渲染全页 + contact sheet，日常只看 contact sheet 一次；`text_diff.py` 逐页比对新旧 PDF 文本，防止改版误改内容 |
| **回归测试** | 固定用例一：方程豹钛7 EV vs 小鹏G7（纯电对比）；固定用例二：比亚迪秦L DM-i 2026款 128KM领先型（插混单车 + 10 年生命周期成本）；固定用例三：方程豹钛7 EV 675KM 后驱闪充版（纯电单车 + 10 年生命周期成本）；两份单车报告已迁移到 spec 驱动，基线数据均入库 |

## 文件结构

```
ev-comprehensive-review/
├── SKILL.md                              # 评价体系 V3.5 + 10 年生命周期成本 + PDF 生成 V1.3（融合）
├── README.md
├── reports/                              # 生成的评测报告（PDF）
├── LICENSE                               # MIT
├── templates/
│   ├── ev-review-design.css              # 新能源与混动报告设计系统（组件库，含生命周期组件）
│   └── ev-layouts.html                   # 13 种 Layout 骨架（P1 九宫格 / Hero / 九维 / 价格 / 落地价 / 生命周期 / TCO / 溢价 / 场景 / 决策 / 证据）
│   └── assets/                          # 报告用车辆图片
├── scripts/
│   ├── report_pipeline.py                # ★ 一条命令（Windows/macOS/Linux）：spec → HTML → PDF → 质检 → 预览图
│   ├── make_report.sh                    # 兼容入口（macOS/Linux），转调 report_pipeline.py
│   ├── build_report.py                   # 通用报告生成器（固定 9 页版式 + 占位符替换，新车型不写排版代码）
│   ├── chrome_pdf.py                     # 跨平台查找 Chrome/Edge 并打印 A4 PDF
│   ├── qa_check.py                       # 机械质检：页数/填充率/溢出页/压页脚/残留占位符
│   ├── qa_render.py                      # PDF 逐页 PNG + contact sheet（跨平台）
│   ├── qa_env.py                         # 自动准备 pymupdf/pillow 隔离环境（临时 venv）
│   ├── text_diff.py                      # 逐页比对两份 PDF 文本（改版回归用）
│   ├── regression.py                     # 回归：副本一致性 + 24 项金额/成本断言 + 两份 PDF 质检
│   ├── check_sync.py                     # 根目录 ↔ 技能包副本一致性检查（--fix 同步）
│   ├── new_car.py                        # 新车型骨架：复制模板 + 占位文案 + TODO 清单 + 结构校验
│   ├── generate.sh / qa.sh               # 兼容入口（macOS/Linux），转调 chrome_pdf.py / qa_render.py
│   ├── lifecycle_cost.py                 # 购车 + 用车 10 年生命周期成本计算器（仅标准库）
│   └── render_lifecycle.py               # 把生命周期结果渲染为报告 HTML 片段
└── references/
    ├── specs/                            # ★ 报告内容规格（新车型复制一份改文案即可）
    │   ├── qinl-dm-i.json                # 秦L DM-i 2026款 128KM领先型（插混单车）
    │   └── tai7-ev-675-rwd.json          # 钛7 EV 2026款 675KM后驱闪充版（纯电单车）
    ├── lifecycle-cost-model.md           # 生命周期成本模型规则
    ├── powertrain-rules.md               # 动力形式适配规则（纯电 / 插混 / 增程 / 油混）
    ├── qinl-dm-i-lifecycle.json          # 示例参数：比亚迪秦L DM-i 2026款 128KM领先型（插混）
    ├── tai7-ev-675-rwd-lifecycle.json    # 示例参数：方程豹钛7 EV 2026款 675KM后驱闪充版（纯电最低配）
    ├── ice-sedan-reference.json          # 参照参数：同级燃油轿车（模型假设）
    ├── ice-suv-reference.json            # 参照参数：同价位燃油 SUV（模型假设）
    ├── regression-tai7-g7.json           # 回归测试基线（纯电对比：钛7 vs G7）
    ├── regression-qinl-dm-i.json         # 回归测试基线（插混单车 + 生命周期：秦L DM-i）
    └── regression-tai7-ev.json           # 回归测试基线（纯电单车 + 生命周期：钛7 EV 最低配）
```

## 快速使用

### 作为 Hermes Agent Skill 安装

```bash
# 先在仓库里打包（根目录是唯一源头，skills/ 镜像已移除）
python scripts/package_skill.py
mkdir -p ~/.hermes/skills/automotive/ev-comprehensive-review
cp -r dist/ev-comprehensive-review/. ~/.hermes/skills/automotive/ev-comprehensive-review/
```

之后对 Agent 说：

- "测评钛7 EV 675KM 后驱闪充版"（单车型模式）
- "钛7 和 G7 怎么选"（横向对比模式）
- "20 万纯电 SUV 推荐"（自动寻找可比竞品）
- "秦L DM-i 值得买吗，落地多少、10 年养车多少钱"（插混单车 + 10 年生命周期成本）
- "方程豹钛7纯电最低配值不值得买"（纯电单车 + 落地价 + 10 年养车成本）

将按统一规范生成购车评测 PDF：**P1 评价体系 → 车型概览 → 9 维产品力 → 落地价 → 10 年生命周期成本 → 场景 → 最终决策 → 证据**。

### 一条命令出一份新车型 PDF（V1.3 起，跨平台）

```bash
# 1. 生成骨架（推荐）：复制模板 + 清空模板结论 + 生成 TODO 清单
python scripts/new_car.py haishi-06-dmi --name "比亚迪 海狮06 DM-i 2026款 128KM领先型" --template phev --msrp 129800
#    纯电用 --template ev；可选 --image 图片路径（复制到 templates/assets/）
#    产出：references/specs/<slug>.json、references/<slug>-lifecycle.json、references/<slug>-todo.md
#    也可以手动复制：cp references/tai7-ev-675-rwd-lifecycle.json ...（Windows 用 Copy-Item）
# 2. 按 TODO 填参数与文案；骨架 JSON 带 "_scaffold" 标记，未删除前流水线会拒绝出正式 PDF
# 3. 一条命令：HTML → PDF → 机械质检 → contact sheet
python scripts/report_pipeline.py references/specs/<car>.json reports/<车型>购车评测报告.pdf
#    macOS / Linux 也可以继续用：bash scripts/make_report.sh ...
# 4. 看输出目录里的 contact_sheet.png 一眼；qa_check 报「需要处理」的页才放大看
# 5. 改完重跑同一命令；怀疑改版误改文字时：
python scripts/text_diff.py reports/<旧版>.pdf reports/<新版>.pdf
```

金额数字（落地价、10 年净持有、差价、回本年限等）在 spec 里用 `[[landed_wan]]`、`[[net_best_wan]]`、`[[gap_hi_wan]]`、`[[perkm_home]]` 等占位符，由计算器自动替换，不要手填。依赖：**Python 3.9+ 与 Chrome 或 Edge**（Windows / macOS / Linux 均可，自动查找浏览器，也可用 `CHROME_PATH` 指定）。首次跑质检会在系统临时目录建独立环境（Windows `%TEMP%\evqa`，macOS/Linux `/tmp/evqa`），自动安装 pymupdf/pillow；可用 `EV_QA_VENV` 指定固定目录。

### 改动后跑回归（生成器 / 模板 / 成本参数动过就要跑）

```bash
python scripts/regression.py              # 全量：24 项金额断言 + 两份 PDF 质检（约 20–30 秒）
python scripts/regression.py --skip-pdf   # 只跑数值（没有浏览器 / CI 用）
```

回归失败会直接打印「字段 / 实际 / 基线」，不用自己翻 PDF 对数。

GitHub Actions（`.github/workflows/regression.yml`）在 push / PR 时自动跑 `python scripts/regression.py --skip-pdf`（纯标准库，秒级）；含 PDF 生成与机械质检的全量回归需要本地 Chrome/Edge 环境，留在本地手动执行。

### 通用 Agent 安装（Claude Code / Codex / Cursor / Gemini CLI…）

本仓库同时遵循开放的 [Agent Skills](https://agentskills.io) 标准（`SKILL.md` 格式）：同一份技能文件可直接用于 **Claude Code、Codex、Cursor、Gemini CLI、VS Code Copilot** 等主流工具。根目录是唯一源头，安装前先打包（生成 `dist/ev-comprehensive-review/`，已被 `.gitignore` 忽略）：

```bash
python scripts/package_skill.py

# Claude Code（个人技能目录）
mkdir -p ~/.claude/skills
cp -r dist/ev-comprehensive-review ~/.claude/skills/

# Codex（CLI / IDE / App；用户级目录）
mkdir -p ~/.agents/skills
cp -r dist/ev-comprehensive-review ~/.agents/skills/

# Hermes
mkdir -p ~/.hermes/skills/automotive
cp -r dist/ev-comprehensive-review ~/.hermes/skills/automotive/

# 或使用软链接（重新打包后自动跟随；Codex 官方支持符号链接）
ln -s "$(pwd)/dist/ev-comprehensive-review" ~/.agents/skills/ev-comprehensive-review
```

- 技能包内容 = 根目录 `scripts/`、`templates/`、`references/` + 技能正本 `references/SKILL.md`（打包为包根的 `SKILL.md`）。
- 触发方式：各工具均按技能 `description` 自动匹配触发；Codex 中也可输入 `/skills` 选择调用。安装后 Codex 会自动发现，如未出现请重启 Codex。
- 其他支持 `SKILL.md` 标准的工具：把 `dist/ev-comprehensive-review/` 整个文件夹放进该工具的技能目录即可（项目级使用可放入仓库的 `.agents/skills/` 或 `.claude/skills/`）。

> 说明：技能正本为 [`references/SKILL.md`](references/SKILL.md)，根目录 [`SKILL.md`](SKILL.md) 仅保留指向正本的短说明与规则文档索引；`skills/` 目录已移出版本库，安装前用 `python scripts/package_skill.py` 打包。

### 手动按体系分析

按 [`references/SKILL.md`](references/SKILL.md) 中的流程执行：确认车型（五重绑定）→ 参数表 → 9 维评分（每维：分数+区间+置信度+最大不确定性）→ 短板/隐藏优势 → 反证 → 购车落地价与优惠叠加 → 10 年生命周期成本 → TCO → 竞品锚点 → 最终结论（五档：推荐购买/有条件推荐/不推荐/建议等待/暂不建议）。

## 报告结构（PDF 生成规范）

```text
P1  · 评价体系（固定页，无车型名：9 维九宫格 + 四层决策）
P2  · 车型概览（一句话结论 + 外观图 + 五重绑定 + 核心参数表）
P3  · 九维产品力 01–04（每维：分数 + 区间 + 置信度 + 证据码 + 依据）
P4  · 九维产品力 05–09 + 综合分 + 重大证据缺口提示框
P5  · 购车落地价（四种购车人阶梯价 + 优惠逐项：金额/资格/有效期/现金或非现金 + 政策叠加）
P6  · 10 年逐年成本（KPI + 逐年表 + 保养口径 + 政策时间线 + 成本构成图）
P7  · 充电条件对比（成本条形 + 乐观/基准/保守 + 敏感性 + 分电价表）
P8  · 场景适配与决策（场景矩阵 + 最终结论 + 版本建议表 + 等待价值）
P9  · 证据与数据质量（证据等级表 + Data Quality Audit + 缺口 + 来源）
```

> 单车报告固定 9 页，由 `scripts/build_report.py` 按 `references/specs/` 内容规格生成；横向对比报告（如钛7 vs G7）沿用同一评价体系，版式另行组装。

## 版本历史

| 版本 | 说明 |
|---|---|
| V2 | 9 维产品力评价体系初版（新能源车基础框架） |
| V3.0 | 证据驱动 + 场景决策 + 生命周期 + 购买价值的综合决策系统 |
| **V3.1** | 证据体系升级：五重绑定、F/I/J、反证有效性门槛、TCO 三情景、Data Quality Audit、结论限制与购买决策拆分、横向对比模式 |
| V3.1 + PDF V1.0 | 融合 PDF 生成：P1 固定评价体系页、11 种 Layout 库、16 步 QA 管线、单车型/对比双模式、回归测试机制 |
| V3.3 + PDF V1.1 | 分析范围从纯电扩展到插混 / 增程 / 油混；新增购车 + 用车 10 年生命周期成本模型与计算器、优惠叠加规则、政策按年份切换；新增落地价与生命周期版式；回归用例加入秦L DM-i |
| **V3.4 + PDF V1.1** | 补齐纯电成本口径：纯电只分有家充 / 无家充两档，电耗用车主众测；非现金权益（0 息、赠送礼包）不再计入落地价（计算器修正）；逐年表可去掉燃油费列；新增落地价构成条、逐年成本构成柱、分电价成本表；回归用例加入钛7 EV 最低配 |
| **V3.5 + PDF V1.2** | 报告生成改为 spec 驱动：新增 `build_report.py` 通用生成器与 `references/specs/` 内容规格，新车型只填 JSON 不写排版代码；新增 `make_report.sh` 一条命令出 PDF + `qa_check.py` 机械质检（页数/填充率/溢出/压页脚/占位符）+ `text_diff.py` 逐页回归比对；秦L DM-i 与钛7 EV 两份报告迁移到 spec，与已交付 PDF 文本零差异；技能包补齐 scripts/templates |
| **V3.5 + PDF V1.3（当前）** | 流水线跨平台：新增 `report_pipeline.py`（spec → HTML → PDF → 质检 → 预览图）、`chrome_pdf.py`（自动查找 Chrome/Edge）、`qa_render.py`（逐页 PNG + contact sheet）、`qa_env.py`（自动准备 pymupdf/pillow 临时环境）；Windows/macOS/Linux 一条命令一致，`make_report.sh`/`generate.sh`/`qa.sh` 改为兼容入口；新增 `regression.py`（副本一致性 + 24 项金额/成本断言 + PDF 质检）与 `check_sync.py`（根目录 ↔ 技能包同步检查）与 `new_car.py`（新车型骨架：清空模板结论、生成 TODO、`_scaffold` 守卫）；Windows 实测 9 页 PDF 与基线文本零差异；README/SKILL 命令与依赖说明同步更新 |

## 许可

MIT License（详见 [LICENSE](LICENSE)），欢迎自由使用、修改、传播，请保留作者署名。

## 关键词

新能源车评价 / 混动车评测 / 插混购车成本 / 养车成本 / 落地价计算 / 10 年生命周期成本 / 电动车评测 / 电动汽车对比 / 新能源汽车 / 买车决策 / 购车指南 / 车型对比 / 性价比分析 / 9维评价体系 / 证据驱动评价 / 纯电SUV测评 / 纯电轿车评测 / 购车决策PDF / EV review / electric vehicle evaluation / car buying decision framework / TCO analysis / 保值率 / 三电系统 / 智驾评价 / 智能座舱评测 / 评价体系方法论页
