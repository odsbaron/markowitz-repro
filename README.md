# Markowitz replication and robust portfolio ablation

用 CVXPY 与 Clarabel 复现 Boyd 等人的 *Markowitz Portfolio Construction at Seventy*，并在同一份数据上分开检验均值保护和协方差保护。

预测信号由未来五日收益加噪声构造，股票池存在幸存者偏差。实验用于比较配置规则，不能据此推断可交易收益。

## 研究报告

[Mean and Covariance Uncertainty in Robust Portfolio Optimization](report/Report.pdf) · [LaTeX 源文件](report/Report.tex) · [绘图脚本](report/figures.py)

报告采用 APA 学生论文格式。四种硬风险预算策略共用合成预测。第 5 页推导等比例缩仓，第 7 页说明总杠杆与名义风险的关系。第 14–15 页给出缩仓配对结果、风险预算分解和例外，第 16–17 页考察损失交点与稳健性。附录给出计算审计、KKT 条件和原论文表 1 中的九项未匹配结果。报告和汇报封面列出三位组员的姓名与学号。任课教师已批准本项目使用 AI，具体辅助范围见附录 A。小组复核待完成。

## 主要发现

- 同样使用年化 10% 压力风险上限，种子 1 下将基础组合等比例缩仓，实际波动率为 5.95%，最大回撤为 49.70%。重新优化协方差保护组合后，两项分别为 8.77% 和 26.68%。252 日滚动波动率与目标的平均绝对偏差从 4.205 个百分点降至 2.041 个百分点，超标率从 0% 升至 20.75%。
- 在基准配置和种子 1 下，协方差保护的实际年化波动率为 8.77%，联合保护为 9.03%。联合保护降低了低于目标的平均偏差，但增加了高于目标的平均偏差。
- 以 252 日为窗口，种子 1 的超额风险成本交点为 1.834。十个种子的交点范围为 1.799–4.452。等权时联合保护在十次中均更接近目标，将超额风险成本加倍后仅在六次中胜出。
- 波动率交互效应在 16 个完整年份均为正，基准半径下的十个种子也均为正。所有路径使用同一段历史，滚动窗口重叠，未进行独立样本显著性推断。

[52 条优化路径](evidence/paths.csv) · [滚动偏差](evidence/windows.csv) · [配对差值](evidence/contrasts.csv) · [年度分解](evidence/annual.csv) · [原论文 48 项对照](evidence/replication.csv)

表中波动率以百分数列示，偏差和交互效应以百分点列示。under、over 分别对负偏差的绝对值和正偏差取全窗口均值。mae_saved 为协方差单独保护相对联合保护的绝对偏差之差。lambda_star 是两条样本损失线的非负交点，空值表示没有唯一非负交点。

六幅矢量图已随文提供。基础三图使用消融结果，新增三图和 PowerPoint 图表数据使用公开的汇总表。

```bash
(cd report && latexmk -xelatex Report.tex)
# Optional after a fresh ablation run
uv run --frozen python report/figures.py runs/ablation-XXXXXXXX
uv run --frozen python report/study_figures.py evidence
cp report/{annual,asymmetric,radii}.pdf presentation/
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
```

## 课堂汇报

[Beamer 投影版](presentation/Portfolio_Risk.pdf) · [可编辑 PowerPoint](presentation/Portfolio_Risk.pptx) · [LaTeX 源文件](presentation/Portfolio_Risk.tex) · [Madrid 主题配置](presentation/beamerthemeIris.sty) · [讲稿与建议用时](presentation/notes.json)

英文汇报采用 4:3 Madrid 课件版式。A 讲第 1–7 页的模型和缩仓推导，B 讲第 8–12 页的复现、四组实验及缩仓对照，C 讲第 13–17 页的风险分解、超标成本与结论。第 18 页为文献，第 19–30 页供答辩使用。第 21 页展示名义风险的例外，第 30 页列出两对比较的均值与极值。[逐页英文讲稿与 24 题答辩](presentation/Speaker_Notes.md)包含中文提示。17 页主讲备注与 PowerPoint 同步，按每人 5 分钟试排。

在仓库根目录运行以下命令。PDF 需要 TeX Live 中的 Beamer、TikZ、booktabs、Latin Modern 和 latexmk。PowerPoint 需要 Pandoc 转换公式，图表与表格可直接编辑。

```bash
(cd presentation && latexmk -pdf Portfolio_Risk.tex)
uv run --no-project --python 3.12 --with python-pptx==1.0.2 python presentation/build_pptx.py
```

两版共用 TeX 中的公式和图表数据，式（1）至（15）与报告同号。式（11）给出 Markowitz++ 软约束模型，式（12）至（14）讨论损失、交点与交互效应，式（15）给出 KKT 条件。三张稳健性图使用[公共绘图程序](report/study_figures.py)同时导出矢量图与 [PowerPoint 数据](presentation/series.json)。

## 运行

需要 macOS 或 Linux、Bash、curl 和 uv。项目锁定 Python 3.12。首次运行需要联网下载依赖和输入。每次运行都在 runs 下新建独立目录，并打印绝对路径。

```bash
git clone https://github.com/odsbaron/markowitz-repro.git
cd markowitz-repro
bash run.sh smoke
```

| 命令 | 计算范围 | 主要输出 |
| --- | --- | --- |
| `bash run.sh smoke` | 最后 1,800 行预热及回测，四组各 45 个交易日 | 验证 180 次求解、日期、持仓与净值 |
| `bash run.sh ablation` | 四组各 4,436 日，独立复核资金账与风险上界 | `extension/summary.csv`、滚动波动、分年波动、回撤 |
| `JOBS=4 bash run.sh study` | 52 条优化路径逐日核账，并重放 20 条缩仓路径 | `evidence/` 下七份汇总表与 `paths/` 下优化路径持仓、日志 |
| `bash run.sh full` | 论文表 1、图 1–4、独立调参、表 2 九个规模与核验 | `comparison/`、`results/`、`logs/` |

完整论文实验还需 Poppler 的 pdftotext。该命令包含 5 万资产的计时实验，耗时长且需要数 GiB 内存。年度调参默认 11 个并发任务，可用 `JOBS=2 bash run.sh full` 下调该阶段并发数。计时结果受机器与求解器影响。四组消融走单独的 ablation 命令。

## 实验设计

四组都调用作者的同一个优化模型，风险预算年化 10%。none 关闭两项保护，mean 按当日预测绝对值的第 20 百分位设定均值误差半径，cov 将协方差扰动系数设为 0.02，both 同时启用两项。回测保留价差和融资费用。短样本只供验证流程。

[稳健性实验](src/robustness.py)在种子 1–10 中按种子复用相同的预测矩阵。种子 1 另交叉测试第 10、20、30 百分位及 0.01、0.02、0.04 三种协方差系数。复用基准与相同对照后共增加 12 条路径。每条路径均计算 126、252、504 日窗口。[独立核算](src/study_tables.py)检查信号哈希、逐日资金、六项绩效和风险上界。原论文调参和大规模计时沿用已存档结果。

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
