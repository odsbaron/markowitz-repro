# 复现实验

[返回首页](../README.md) · [报告与汇报](materials.md) · [九项差异与补充核验](replication-audit.md)

## 选择运行方式

在 macOS 或 Linux 上安装 Bash、curl 和 uv。先克隆仓库，再进入根目录运行脚本。项目使用 Python 3.12，缺少解释器时 uv 会先下载。

```bash
git clone https://github.com/odsbaron/markowitz-repro.git
cd markowitz-repro
bash run.sh check
bash run.sh smoke
uv run --frozen python -m unittest discover -s tests
```

只想核对发布结果，运行到 `bash run.sh check` 即可。它用标准库读取仓库内的汇总数据，不下载行情、不调用求解器，也不核对历史底稿中的 20 张附表。其余模式会按需下载依赖和输入，在 `runs/` 下创建独立目录并打印路径。

| 命令 | 计算范围 | 主要输出 |
| --- | --- | --- |
| `bash run.sh check` | 已发布的 12 张 CSV 和 3 组图表数据 | 核对论文逐格匹配、实验设计、跨表关系和图表数值 |
| `bash run.sh smoke` | 从末尾 1,800 行取样，四组各调仓 45 次 | 验证 180 次求解、信号、持仓与每日账本 |
| `bash run.sh ablation` | 四组各 4,436 日，独立复核资金账与风险上界 | `extension/summary.csv`、滚动波动、分年波动、回撤 |
| `JOBS=4 bash run.sh study` | 52 条优化路径逐日核账，并重放 20 条缩仓路径 | `evidence/` 下七份汇总表与 `paths/` 下优化路径持仓、日志 |
| `bash run.sh replay runs/study-XXXXXXXX/paths` | 从已有 52 条优化路径重新核账，重放 20 条缩仓路径 | 新的七张研究表，不调用求解器，原目录保持不变 |
| `JOBS=4 bash run.sh estimators` | 两种估计方法各五条路径，另做 16 次执行重放 | `evidence/estimators.csv`、`execution.csv` 和 `turnover.csv` |
| `bash run.sh full` | 论文表 1、图 1–4、独立调参、表 2 九个规模与核验 | `comparison/`、`results/`、`logs/` |

短测、消融、`study` 和 `estimators` 默认最多四组并行，内存有限时可设 `JOBS=1`。使用 `replay` 时，将示例路径替换为已有 `study` 输出的 `paths/`。逐日持仓需先由本地实验生成。

**运行完整论文实验前**，请安装 Poppler 的 `pdftotext`。大规模计时覆盖 5 万项资产，耗时较长，需数 GiB 内存。年度调参默认启动 11 个并发任务，可用 `JOBS=2 bash run.sh full` 降低并发数。四组消融另用 `bash run.sh ablation` 运行。

图 4 的运行时间受机器和求解器影响。请使用单独测量的 `wall_*` 列分解计时。原始求解器计时与其他分项重叠，存档中有 2,896 行 `native_other` 为负。

## 输入与版本

原始数据、论文、作者代码和完整逐日持仓不随本仓库分发。[下载脚本](../scripts/fetch.py) 从 [作者仓库固定版本](https://github.com/cvxgrp/markowitz-reference/tree/db09a5c9e36c5002e616517f1884a22756c2db20) 获取 19 个输入。完整实验额外获取 [2024 年 1 月 5 日作者公开稿](https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf)。脚本按 [SHA-256 清单](../reference/sources.json) 校验后写入 `inputs/`。若原文更新使校验失败，请使用相同版本的 PDF。使用上游代码、论文和数据须遵守各自授权及使用条款。

若已备好输入，将下面的 `/path/to/inputs` 换成含 `markowitz-reference/data/`、`markowitz-reference/experiments/` 和 `paper.pdf` 的目录。仅 `full` 需要论文，其他模式可省略 PDF 和 `--paper`。

```bash
uv sync --frozen --python 3.12
uv run --frozen python scripts/fetch.py --local /path/to/inputs --paper
```

## 实验设计

四组共用作者的优化模型、年化 10% 的风险预算以及相同的价差和融资假设。短样本仅用于验证流程。人工预测含未来五期收益和全样本方差，股票池存在幸存者偏差。模拟未计市场冲击。

| 组别 | 均值保护 | 协方差保护 |
| --- | --- | --- |
| `none` | 关闭 | 关闭 |
| `mean` | 当日预测绝对值的第 20 百分位 | 关闭 |
| `cov` | 关闭 | 扰动系数 0.02 |
| `both` | 当日预测绝对值的第 20 百分位 | 扰动系数 0.02 |

[稳健性实验](../src/robustness.py)在种子 1–10 中让同一种子下的各组共用预测矩阵。种子 1 另交叉测试第 10、20、30 百分位及 0.01、0.02、0.04 三种协方差系数。复用基准与相同对照后共增加 12 条路径。每条路径均计算 126、252、504 日窗口。[独立核算](../src/study_tables.py)检查信号哈希、逐日资金、六项绩效和风险上界。原论文调参和大规模计时沿用已存档结果。

### 等比例缩仓对照

[重放代码](../src/scaling.py) · [60 条路径明细](../evidence/scaling.csv) · [配对差值](../evidence/scaling_pairs.csv) · [杠杆与风险分解](../evidence/scaling_mechanism.csv)

每天按报告式（7）给整组股票权重乘同一个系数，剩余权重分给现金。压力波动率低于预算时维持原权重，高于预算时按预算与压力波动率之比缩仓。分别比较 `scaled_none` 与 `cov`、`scaled_mean` 与 `both`。每对共用信号、均值惩罚、压力风险上限与交易假设，各自独立重算现金、卖空融资、交易及半价差。两组都未固定总杠杆，差值反映整个配置规则的效果。

十个种子各有四条原始基准和两条缩仓路径。明细的 60 行复用了既有 40 条基准路径，加上单独的 12 条半径扩展，研究共 72 条不同路径。新增 20 条控制路径无需再次求解。两组配对在十个种子中都得到相同结论。重新优化降低了平均绝对偏差和最大回撤，也增加了超标频率。

`scaling_pairs.csv` 的差值为 reference 减 comparison。波动率、回撤和超标率以百分数列示，其差值及绝对偏差以百分点计。换手为净值倍数，杠杆为支付价差前的股票绝对权重之和。缩仓比较统一用 252 日窗口。汇报第 13 页式（9）和（10）区分总杠杆与波动率加权敞口。总杠杆在 44,360 次联合保护与协方差保护对照中均下降，名义风险在其中 44,359 次上升。

[首页回撤图](drawdown.svg)中的每个点代表该月最深的日回撤，基准是截至当天的历史最高净值。紫线的低点在 2012 年 5 月，蓝线的低点在 2008 年 1 月。查看[全部 205 个月的数据](../evidence/drawdown.csv)。

已有完整的 `study` 输出时，还可单独重放缩仓并导出回撤数据。将下方目录换成该次运行目录，保留逐日持仓和输入。

```bash
work=runs/study-XXXXXXXX
uv run --frozen python src/scaling.py "$work/paths" "$work/evidence"
uv run --frozen python src/drawdown_series.py "$work/paths" "$work/evidence/drawdown.csv" --scaling "$work/evidence/scaling.csv"
```

[回撤图导出脚本](../src/drawdown_series.py)读取种子 1 的基础与协方差保护持仓并复核账本，独立重放缩仓交易。图中损失采用正数，纵轴向下增加。导出之前，脚本会核对两条路径未经舍入的最大回撤、年化波动率和换手。

### 如何选择风险规则

![把 10% 作为上限或追踪目标，以及不同超标成本下十个种子的逐一比较](risk-choice.svg)

上方两条分支回答如何使用风险预算。下方圆点的编号对应预测噪声种子，紫色表示联合保护的损失较小，蓝色表示协方差单独保护的损失较小。

- 在基准配置和种子 1 下，协方差保护的实际年化波动率为 8.77%，联合保护为 9.03%。联合保护降低了低于目标的平均偏差，但增加了高于目标的平均偏差。
- 以 252 期为窗口，种子 1 的超标成本临界值为 1.834。十个种子的交点范围为 1.799–4.452。等权时联合保护在十次中均更接近目标，将超额风险成本加倍后仅在六次中胜出。
- 波动率交互效应在 16 个完整年份均为正，基准半径下的十个种子也均为正。所有路径使用同一段历史，滚动窗口重叠，未进行独立样本显著性推断。

[52 条优化路径](../evidence/paths.csv) · [滚动偏差](../evidence/windows.csv) · [配对差值](../evidence/contrasts.csv) · [年度分解](../evidence/annual.csv) · [原论文 48 项对照](../evidence/replication.csv)

表中波动率以百分数列示，偏差和交互效应以百分点列示。`under`、`over` 分别对负偏差的绝对值和正偏差取全窗口均值。`mae_saved` 为协方差单独保护相对联合保护的绝对偏差之差。`lambda_star` 是两条样本损失线的非负交点，空值表示没有唯一非负交点。

## 论文复现与补充核验

**论文表 1 的 48 项中有 39 项按印刷精度匹配。** 换手受限组合最大回撤为 24.45%，原文为 25.0%。收紧求解器容差后仍为 24.45%。[逐项对照](../evidence/replication.csv)和[九处差异](../report/Report.pdf#page=23)保留了所有未匹配项。

- [替换风险估计](../evidence/estimators.csv)　作者代码对收益去均值并作有限样本校正，论文 §5.1 采用未中心化二阶矩。种子 1 下只替换估计方法，四组波动率交互效应从 0.799 变为 0.793 个百分点。换手受限组合的最大回撤变为 23.41%，与论文的差距扩大。
- [重复行情下的执行](../evidence/execution.csv)　4,436 个调仓日期里有 157 行的全部股票价格和成交量与前一行相同。保留这些行、当天不下单，其余日期仍按原目标权重交易。联合保护的年化换手从 458.71 倍降到 442.50 倍，252 行滚动超标率从 22.63% 升至 23.54%。
- [换手分解](../evidence/turnover.csv)　模型日上限为 25/252，按实际观测频率年化的计划换手为 25.882 倍。现金计息和融券扣费后实际成交换手为 26.148 倍，改用价差后净值作分母后为 26.150 倍。

三张补充表使用种子 1，与主研究的 72 条路径分开统计。估计、执行与成本交点的关系见[汇报第 17 页](../presentation/Portfolio_Risk.pdf#page=17)与[报告附录 D](../report/Report.pdf#page=24)，推导和复跑方式见[中文复核说明](replication-audit.md)。

## 从代码核对结果

- [逐日独立核账](../src/ledger_audit.py)从初始本金累计还原现金，另复核当日现金、股数、净值、杠杆、换手、利率、收益和六项指标。每日现金按前一行利率与实际日数计息，原版夏普按当行利率计算超额收益。
- [公开汇总核验](../src/check_evidence.py)与[论文表 1 核验](../src/table1_audit.py)独立于求解器。合成小账本、错位、篡改与重放测试见 [tests](../tests/)。
- [四组组合构建](../src/ablation.py) 与 [持仓、风险、资金核验](../src/audit_extension.py)
- [八种基准策略及补充情景](../src/main_run.py) 与 [资金账复核](../src/verify.py)
- [二阶锥实现与年度调参](../src/refit.py)、[CVXPY 调参对照](../src/tune_exact.py) 和 [目标值核验](../src/testcone.py)
- [论文数据提取](../src/reference.py)、[逐项对照](../src/compare.py) 与 [完整性检测](../src/qa.py)

[返回首页](../README.md) · [查看 12 张发布表](../evidence/)
