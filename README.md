# Markowitz 复现与鲁棒投资组合实验

[**50 页报告合订本**](report/Markowitz-Collection.pdf) · [4 页中文导读](report/Guide-zh.pdf) · [下载仓库 ZIP，离线阅读与排练](https://github.com/odsbaron/markowitz-repro/archive/refs/heads/main.zip)

[20 页课堂汇报](presentation/Portfolio_Risk.pdf) · [可编辑 PowerPoint](presentation/Portfolio_Risk.pptx) · [三人讲稿与 26 道答辩题](presentation/Speaker_Notes.md) · [26 页研究报告](report/Report.pdf) · [中文复核说明](docs/replication-audit.md)

**如果风险预算是 10%，把每只股票等比例减仓，能否替代重新优化？** 我们用 CVXPY 和 Clarabel 复现 Boyd 等人的 [*Markowitz Portfolio Construction at Seventy*](https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf)，分别考察均值与协方差估计误差，再让缩仓组合和重新优化的组合遵守相同的压力风险上限。

## 先看结果

种子 1 的两条路径都用足 10% 的事前压力风险预算。等比例缩仓的实际波动率更低，最大回撤却接近一半。重新优化让波动率更接近目标，也带来更多超标窗口。

![种子 1 的两条回撤曲线，紫线为等比例缩仓，蓝线为协方差保护](docs/drawdown.svg)

图中每个点代表该月最深的日回撤，基准是截至当天的历史最高净值。紫线的低点在 2012 年 5 月，蓝线的低点在 2008 年 1 月。查看[全部 205 个月的数据](evidence/drawdown.csv)。

| 配置方法 | 实现年化波动率 | 最大回撤 | 距目标平均绝对偏差 | 超标窗口占比 |
| --- | ---: | ---: | ---: | ---: |
| 基础组合等比例缩仓 | 5.95% | 49.70% | 4.205 个百分点 | 0.00% |
| 协方差保护，重新优化 | 8.77% | 26.68% | 2.041 个百分点 | 20.75% |

偏差和超标率来自 4,184 个相互重叠的 252 期窗口。[逐路径数据](evidence/scaling.csv)记录两组配对和十个种子。信号使用未来五期收益和全样本方差，股票池存在幸存者偏差，模拟忽略市场冲击。结果仅用于比较配置规则。

**论文表 1 的 48 项中有 39 项按印刷精度匹配。** 换手受限组合最大回撤为 24.45%，原文为 25.0%。收紧求解器容差后仍为 24.45%。[逐项对照](evidence/replication.csv)和[九处差异](report/Report.pdf#page=23)保留了所有未匹配项。

在仓库根目录执行 `bash run.sh check` 即可核对 12 张发布表和三组图表数据。此命令只用 uv 与 Python 3.12 标准库，无须下载行情、论文或求解器。本机若没有 Python 3.12，uv 会获取解释器。要实际运行优化器，执行 `bash run.sh smoke`。

### 在同一份数据上改变估计和执行方式

- [替换风险估计](evidence/estimators.csv)　作者代码对收益去均值并作有限样本校正，论文 §5.1 采用未中心化二阶矩。种子 1 下只替换估计方法，四组波动率交互效应从 0.799 变为 0.793 个百分点。换手受限组合的最大回撤变为 23.41%，与论文的差距扩大。
- [重复行情下的执行](evidence/execution.csv)　4,436 个调仓日期里有 157 行的全部股票价格和成交量与前一行相同。保留这些行、当天不下单，其余日期仍按原目标权重交易。联合保护的年化换手从 458.71 倍降到 442.50 倍，252 行滚动超标率从 22.63% 升至 23.54%。
- [换手分解](evidence/turnover.csv)　模型日上限为 25/252，按实际观测频率年化的计划换手为 25.882 倍。现金计息和融券扣费后实际成交换手为 26.148 倍，改用价差后净值作分母后为 26.150 倍。

三张补充表使用种子 1，与主研究的 72 条路径分开统计。估计、执行与成本交点的关系见[汇报第 17 页](presentation/Portfolio_Risk.pdf#page=17)与[报告附录 D](report/Report.pdf#page=24)，推导和复跑方式见[中文复核说明](docs/replication-audit.md)。

## 研究报告

合订本第 1–4 页为中文导读，第 5–30 页为英文报告，第 31–50 页为课堂汇报。下载 PDF 后，可从第 4 页的索引跳到对应的公式、图表和附录。导读的 [A4 排版稿](docs/guide-zh.html)引用仓库中的三张矢量图。

解压仓库后，用浏览器打开 [`docs/index.html`](docs/index.html)，即可按研究问题查找报告、汇报和 12 张结果表。[排练页](presentation/Rehearsal.html)也可单独下载，内含 20 页投影片、三人计时、逐页讲稿和 26 道答辩题。

[论文精读](docs/history/reading.html)、[逐项对照](docs/history/compare.html)和[缩仓与超标成本](docs/history/scaling.html)保留了早期实验记录。其 [20 张附表](docs/history/tables/)单列在历史资料中，未计入 `bash run.sh check` 的 12 张结果表。原论文和上游代码通过外链查阅。[报告资料清单](docs/collection.csv)列出文件来源、大小及 SHA-256。

[Mean and Covariance Uncertainty in Robust Portfolio Optimization](report/Report.pdf) · [LaTeX 源文件](report/Report.tex) · [绘图脚本](report/figures.py)

报告采用 APA 学生论文格式。第 5 页推导等比例缩仓，第 7 页讨论总杠杆与名义风险。第 14–17 页给出两组配对、风险预算分解、唯一例外与损失交点。附录 A–C 记录计算核验、KKT 条件和九项差异。附录 D 在第 24–26 页核对风险估计、重复行情、交点和换手。报告与汇报封面保留三位组员的姓名及学号。任课教师已批准使用 AI，具体辅助范围见附录 A。小组复核待完成。

## 如何选择风险规则

![把 10% 作为上限或追踪目标，以及不同超标成本下十个种子的逐一比较](docs/risk-choice.svg)

上方两条分支回答如何使用风险预算。下方圆点的编号对应预测噪声种子，紫色表示联合保护的损失较小，蓝色表示协方差单独保护的损失较小。

- 在基准配置和种子 1 下，协方差保护的实际年化波动率为 8.77%，联合保护为 9.03%。联合保护降低了低于目标的平均偏差，但增加了高于目标的平均偏差。
- 以 252 日为窗口，种子 1 的超额风险成本交点为 1.834。十个种子的交点范围为 1.799–4.452。等权时联合保护在十次中均更接近目标，将超额风险成本加倍后仅在六次中胜出。
- 波动率交互效应在 16 个完整年份均为正，基准半径下的十个种子也均为正。所有路径使用同一段历史，滚动窗口重叠，未进行独立样本显著性推断。

[52 条优化路径](evidence/paths.csv) · [滚动偏差](evidence/windows.csv) · [配对差值](evidence/contrasts.csv) · [年度分解](evidence/annual.csv) · [原论文 48 项对照](evidence/replication.csv)

表中波动率以百分数列示，偏差和交互效应以百分点列示。under、over 分别对负偏差的绝对值和正偏差取全窗口均值。mae_saved 为协方差单独保护相对联合保护的绝对偏差之差。lambda_star 是两条样本损失线的非负交点，空值表示没有唯一非负交点。

正文图 1–3 使用消融结果，图 4–6 和 `series.json` 使用公开汇总表。[新增三图](report/illustrations.tex)分别位于摘要、第 22 页和第 23 页，展示缩仓对照、风险边界及论文复现矩阵。报告编译需要 XeLaTeX、TikZ 和 TeX Gyre Heros。图形数据变化后，还需同步检查正文数值、重建汇报和报告并运行测试。

```bash
(cd report && latexmk -xelatex Report.tex)
# Optional after a fresh ablation run
uv run --frozen python report/figures.py runs/ablation-XXXXXXXX
uv run --frozen python report/study_figures.py evidence
cp report/asymmetric.pdf presentation/
```

## 等比例缩仓对照

[重放代码](src/scaling.py) · [60 条路径明细](evidence/scaling.csv) · [配对差值](evidence/scaling_pairs.csv) · [杠杆与风险分解](evidence/scaling_mechanism.csv)

每天按报告式（7）给整组股票权重乘同一个系数，剩余权重分给现金。压力波动率低于预算时维持原权重，高于预算时按预算与压力波动率之比缩仓。分别比较 `scaled_none` 与 `cov`、`scaled_mean` 与 `both`。每对共用信号、均值惩罚、压力风险上限与交易假设，各自独立重算现金、卖空融资、交易及半价差。两组都未固定总杠杆，差值反映整个配置规则的效果。

十个种子各有四条原始基准和两条缩仓路径。明细的 60 行复用了既有 40 条基准路径，加上单独的 12 条半径扩展，研究共 72 条不同路径。新增 20 条控制路径无需再次求解。两对比较在十个种子上都得到更低的平均绝对偏差与最大回撤，同时超标更频繁。

`scaling_pairs.csv` 的差值为 reference 减 comparison。波动率、回撤和超标率以百分数列示，其差值及绝对偏差以百分点计。换手为净值倍数，杠杆为支付价差前的股票绝对权重之和。缩仓比较统一用 252 日窗口。汇报第 13 页式（9）和（10）区分总杠杆与波动率加权敞口。总杠杆在 44,360 次联合保护与协方差保护对照中均下降，名义风险在其中 44,359 次上升。

已有完整 study 运行目录时，可在仓库根目录单独重放。将下方目录换成该次运行目录。需要本机保留的逐日持仓和输入。

```bash
work=runs/study-XXXXXXXX
uv run --frozen python src/scaling.py "$work/paths" "$work/evidence"
uv run --frozen python src/drawdown_series.py "$work/paths" "$work/evidence/drawdown.csv" --scaling "$work/evidence/scaling.csv"
```

[回撤图导出脚本](src/drawdown_series.py)读取种子 1 的基础与协方差保护持仓并复核账本，独立重放缩仓交易。图中损失采用正数，纵轴向下增加。导出之前，脚本会核对两条路径未经舍入的最大回撤、年化波动率和换手。

## 课堂汇报

[Beamer 投影版](presentation/Portfolio_Risk.pdf) · [可编辑 PowerPoint](presentation/Portfolio_Risk.pptx) · [LaTeX 源文件](presentation/Portfolio_Risk.tex) · [Madrid 主题配置](presentation/beamerthemeIris.sty) · [讲稿与建议用时](presentation/notes.json)

英文汇报采用 4:3 Madrid 版式。[逐页英文讲稿与 26 道答辩题](presentation/Speaker_Notes.md)含中文提示。前 18 页的英文讲稿、中文提示和用时已写入 PowerPoint 演讲者备注。三位讲者各预留 5 分钟。

| 页码 | 讲者 | 内容 |
| --- | --- | --- |
| 1–7 | A | 从 10% 风险上限出发，推导最坏收益、最坏方差、二阶锥模型与缩仓系数 |
| 8–12 | B | 识别预测中的未来信息，核对 39/48 项复现结果，比较四种模型与两条缩仓对照 |
| 13–18 | C | 解释名义风险为何上升，比较十个种子和四种执行设定，回答上限与目标的区别 |
| 19–20 | 答辩 | KKT 证明与参考文献，不计入 15 分钟 |

[第 3–5 页](presentation/concepts.tex)用二资产示例解释切点、盒约束和秩一扰动。第 7 页演示 60% 和 40% 的持仓分别减半后怎样留出现金。第 9 页列出全部 48 项对照，第 12 页绘制回撤，第 13–14 页分别拆开压力方差和实际波动率偏差。第 18 页给出选择规则。

在仓库根目录运行以下命令。PDF 需要 TeX Live 中的 Beamer、TikZ、booktabs、Latin Modern 和 latexmk。PowerPoint 需要 Pandoc 转换公式，图表与表格可直接编辑。

```bash
uv run --frozen python presentation/visuals.py
(cd presentation && latexmk -pdf Portfolio_Risk.tex)
uv run --no-project --python 3.12 --with python-pptx==1.0.2 python presentation/build_pptx.py
```

两版共用 TeX 中的公式和表格。[配图脚本](presentation/visuals.py)读取仓库内的 CSV，生成投影用的矢量图与文档插图。PowerPoint 包含 5 张原生图表、2 张表格和可编辑的组合图形。13 个编号公式沿用报告式（1）至（10）、（12）、（13）和（15）。式（11）的软约束模型与式（14）的交互项定义见报告。第 15 页的损失曲线由[绘图程序](report/study_figures.py)同步导出为矢量图和 [PowerPoint 数据](presentation/series.json)。[发布测试](tests/test_presentation.py)核对页码、讲稿、可编辑对象及复现矩阵、205 个月回撤、十个交点和四组执行对照与证据表的一致性。

## 运行

计算实验需要 macOS 或 Linux、Bash、curl 和 uv。项目锁定 Python 3.12。除 `check` 外，首次运行会按需下载依赖和输入，并在 `runs/` 下新建独立目录，打印绝对路径。

```bash
git clone https://github.com/odsbaron/markowitz-repro.git
cd markowitz-repro
bash run.sh check
bash run.sh smoke
uv run --frozen python -m unittest discover -s tests
```

| 命令 | 计算范围 | 主要输出 |
| --- | --- | --- |
| `bash run.sh check` | 已发布的 12 张 CSV 和图表输入 | 核对论文逐格匹配、实验设计、跨表关系和图表数值 |
| `bash run.sh smoke` | 最后 1,800 行预热及回测，四组各 45 个调仓日期 | 验证 180 次求解、信号、持仓与每日账本 |
| `bash run.sh ablation` | 四组各 4,436 日，独立复核资金账与风险上界 | `extension/summary.csv`、滚动波动、分年波动、回撤 |
| `JOBS=4 bash run.sh study` | 52 条优化路径逐日核账，并重放 20 条缩仓路径 | `evidence/` 下七份汇总表与 `paths/` 下优化路径持仓、日志 |
| `bash run.sh replay runs/study-XXXXXXXX/paths` | 从已有 52 条优化路径重新核账，重放 20 条缩仓路径 | 新的七张研究表，不调用求解器，原目录保持不变 |
| `JOBS=4 bash run.sh estimators` | 两种估计方法各五条路径，另做 16 次执行重放 | `evidence/estimators.csv`、`execution.csv` 和 `turnover.csv` |
| `bash run.sh full` | 论文表 1、图 1–4、独立调参、表 2 九个规模与核验 | `comparison/`、`results/`、`logs/` |

短测、消融、study 和 estimators 默认最多四组并行，内存有限时可设 `JOBS=1`。运行 replay 时请将示例目录换成已有 study 的 `paths/`。仓库不包含这些逐日持仓。check 只复核汇总关系，独立重建现金与净值需要逐日数据。

完整论文实验还需 Poppler 的 pdftotext。该命令包含 5 万资产的计时实验，耗时长且需要数 GiB 内存。年度调参默认 11 个并发任务，可用 `JOBS=2 bash run.sh full` 下调该阶段并发数。计时结果受机器与求解器影响。四组消融走单独的 ablation 命令。图 4 的运行时间分解请使用单独测量的 `wall_*` 列。原始求解器计时与其他分项有重叠，存档中有 2,896 行 `native_other` 为负。

## 实验设计

四组都调用作者的同一个优化模型，风险预算年化 10%。none 关闭两项保护，mean 按当日预测绝对值的第 20 百分位设定均值误差半径，cov 将协方差扰动系数设为 0.02，both 同时启用两项。回测保留价差和融资费用。短样本只供验证流程。

[稳健性实验](src/robustness.py)在种子 1–10 中按种子复用相同的预测矩阵。种子 1 另交叉测试第 10、20、30 百分位及 0.01、0.02、0.04 三种协方差系数。复用基准与相同对照后共增加 12 条路径。每条路径均计算 126、252、504 日窗口。[独立核算](src/study_tables.py)检查信号哈希、逐日资金、六项绩效和风险上界。原论文调参和大规模计时沿用已存档结果。

- [逐日独立核账](src/ledger_audit.py)从初始本金累计还原现金，另复核当日现金、股数、净值、杠杆、换手、利率、收益和六项指标。每日现金按前一行利率与实际日数计息，原版夏普按当行利率计算超额收益。
- [公开汇总核验](src/check_evidence.py)与[论文表 1 核验](src/table1_audit.py)独立于求解器。合成小账本、错位、篡改与重放测试见 [tests](tests/)。
- [四组组合构建](src/ablation.py) 与 [持仓、风险、资金核验](src/audit_extension.py)
- [八种基准策略及补充情景](src/main_run.py) 与 [资金账复核](src/verify.py)
- [二阶锥实现与年度调参](src/refit.py)、[CVXPY 调参对照](src/tune_exact.py) 和 [目标值核验](src/testcone.py)
- [论文数据提取](src/reference.py)、[逐项对照](src/compare.py) 与 [完整性检测](src/qa.py)

## 输入与版本

原始数据、论文、作者代码和完整逐日持仓不随本仓库分发。[下载脚本](scripts/fetch.py) 从 [作者仓库固定版本](https://github.com/cvxgrp/markowitz-reference/tree/db09a5c9e36c5002e616517f1884a22756c2db20) 获取 19 个输入。完整实验额外获取 [2024 年 1 月 5 日作者公开稿](https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf)。脚本按 [SHA-256 清单](reference/sources.json) 校验后写入 inputs。若原文更新使校验失败，请使用相同版本的 PDF。使用上游代码、论文和数据须遵守各自授权及使用条款。

也可以用已有文件初始化。下列目录须含 markowitz-reference/data、markowitz-reference/experiments 和 paper.pdf。只跑短样本或消融时可省略 PDF 及 --paper。

```bash
uv sync --frozen --python 3.12
uv run --frozen python scripts/fetch.py --local /path/to/inputs --paper
```
