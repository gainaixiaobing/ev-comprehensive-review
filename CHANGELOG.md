# 更新日志（CHANGELOG）

## 2026-12-26 · 仓库结构整理（版本保持 V3.5 / PDF 流水线 V1.3）

- 删除 `skills/` 整套镜像，根目录成为唯一源头；新增 `scripts/package_skill.py` 组装可安装技能包（`dist/` 不入库）
- 新增 GitHub Actions 工作流（push / PR 自动跑 `regression.py --skip-pdf`）；含 PDF 的全量回归留在本地
- 两份 SKILL 合一：`references/SKILL.md` 为正本，890 行根 SKILL 并入 `references/` 规则文档（新增 `report-rules.md`）后精简为指针
- 政策参数抽到 `references/policy-2026.json` 共享；车型参数改用 `powertrain` + `policy` 引用，`lifecycle_cost.py` 读取时合并并新增 `validate()`
- `build_report.py` 拆出 `scripts/pages.py`（9 个页面函数），保留 `prepare()` 与占位符替换，不引入模板引擎
- 新增双车对比报告模式：`scripts/build_compare.py` + `references/specs/compare-template.json` + 对齐基线的 `tai7-vs-g7.json`；`report_pipeline.py` 自动识别并加 `query_date` / 优惠过期时效提醒（不阻断）
- 修复 `new_car.py --template phev` 的 KeyError（秦L spec 的 p2 无 `kpis`，`blank_claims` 改用 `get` 并补齐 section 缺省保护），新增 `--out-dir`；`regression.py` 加入 ev / phev 骨架生成断言（合计 51 项断言）

## 历史版本

| 版本 | 说明 |
|---|---|
| V2 | 9 维产品力评价体系初版（新能源车基础框架） |
| V3.0 | 证据驱动 + 场景决策 + 生命周期 + 购买价值的综合决策系统 |
| V3.1 | 证据体系升级：五重绑定、F/I/J、反证有效性门槛、TCO 三情景、Data Quality Audit、结论限制与购买决策拆分、横向对比模式 |
| V3.1 + PDF V1.0 | 融合 PDF 生成：P1 固定评价体系页、11 种 Layout 库、16 步 QA 管线、单车型/对比双模式、回归测试机制 |
| V3.3 + PDF V1.1 | 分析范围从纯电扩展到插混 / 增程 / 油混；新增购车 + 用车 10 年生命周期成本模型与计算器、优惠叠加规则、政策按年份切换；新增落地价与生命周期版式；回归用例加入秦L DM-i |
| V3.4 + PDF V1.1 | 补齐纯电成本口径：纯电只分有家充 / 无家充两档，电耗用车主众测；非现金权益（0 息、赠送礼包）不再计入落地价（计算器修正）；逐年表可去掉燃油费列；新增落地价构成条、逐年成本构成柱、分电价成本表；回归用例加入钛7 EV 最低配 |
| V3.5 + PDF V1.2 | 报告生成改为 spec 驱动：新增 `build_report.py` 通用生成器与 `references/specs/` 内容规格，新车型只填 JSON 不写排版代码；新增 `make_report.sh` 一条命令出 PDF + `qa_check.py` 机械质检 + `text_diff.py` 逐页回归比对；秦L DM-i 与钛7 EV 两份报告迁移到 spec，与已交付 PDF 文本零差异；技能包补齐 scripts/templates |
| V3.5 + PDF V1.3 | 流水线跨平台：新增 `report_pipeline.py`（spec → HTML → PDF → 质检 → 预览图）、`chrome_pdf.py`、`qa_render.py`、`qa_env.py`；Windows/macOS/Linux 一条命令一致，`make_report.sh`/`generate.sh`/`qa.sh` 改为兼容入口；新增 `regression.py` 与 `new_car.py`（骨架 + TODO + `_scaffold` 守卫）；Windows 实测 9 页 PDF 与基线文本零差异 |