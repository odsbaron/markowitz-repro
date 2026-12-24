# Markowitz replication and robust portfolio ablation

用 CVXPY 与 Clarabel 复现 Boyd 等人的 *Markowitz Portfolio Construction at Seventy*，并在同一份数据上分开检验均值保护和协方差保护。

预测信号由未来五日收益加噪声构造，股票池存在幸存者偏差。实验用于比较配置规则，不能据此推断可交易收益。

## 研究报告

[Mean and Covariance Uncertainty in Robust Portfolio Optimization](report/Report.pdf) · [LaTeX 源文件](report/Report.tex) · [绘图脚本](report/figures.py)

报告采用 APA 学生论文格式。四种硬风险预算策略共用合成预测。第 13–15 页分析损失交点、年度交互效应、参数半径和十个配对种子。附录给出计算审计、KKT 条件和原论文表 1 中的九项未匹配结果。公开材料保留三人署名，未列学号。AI 辅助范围见附录 A，课程使用授权与小组复核尚待确认。

## 主要发现

- 在基准配置和种子 1 下，协方差保护的实际年化波动率为 8.77%，联合保护为 9.03%。联合保护降低了低于目标的平均偏差，但增加了高于目标的平均偏差。
- 以 252 日为窗口，种子 1 的超额风险成本交点为 1.834。十个种子的交点范围为 1.799–4.452。等权时联合保护在十次中均更接近目标，将超额风险成本加倍后仅在六次中胜出。
- 波动率交互效应在 16 个完整年份均为正，基准半径下的十个种子也均为正。所有路径使用同一段历史，滚动窗口重叠，未进行独立样本显著性推断。

[52 条路径](evidence/paths.csv) · [滚动偏差](evidence/windows.csv) · [配对差值](evidence/contrasts.csv) · [年度分解](evidence/annual.csv) · [原论文 48 项对照](evidence/replication.csv)

表中波动率以百分数列示，偏差和交互效应以百分点列示。under、over 分别对负偏差的绝对值和正偏差取全窗口均值。mae_saved 为协方差单独保护相对联合保护的绝对偏差之差。lambda_star 是两条样本损失线的非负交点，空值表示没有唯一非负交点。

六幅矢量图已随文提供。基础三图使用消融结果，新增三图和 PowerPoint 图表数据使用公开的汇总表。

```bash
(cd report && latexmk -xelatex Report.tex)
# Optional after a fresh ablation run
uv run --frozen python report/figures.py runs/ablation-XXXXXXXX
uv run --frozen python report/study_figures.py evidence
cp report/{annual,asymmetric,radii}.pdf presentation/
```

## 课堂汇报

[Beamer 投影版](presentation/Portfolio_Risk.pdf) · [可编辑 PowerPoint](presentation/Portfolio_Risk.pptx) · [LaTeX 源文件](presentation/Portfolio_Risk.tex) · [Madrid 主题配置](presentation/beamerthemeIris.sty) · [讲稿与建议用时](presentation/notes.json)

英文汇报采用 4:3 Madrid 课件版式，沿用报告的研究问题、数据和文献。第 1–6 页介绍风险约束和稳健优化，第 7–11 页呈现复现与四组实验，第 12–17 页讨论目标偏差、损失交点与稳健性。第 18 页为参考文献，第 19–26 页供答辩使用。[三人逐页讲稿和 18 个答辩问题](presentation/Speaker_Notes.md)与 PowerPoint 讲者备注同步。PowerPoint 备注按三人各 5 分钟安排，供小组排练。

在仓库根目录运行以下命令。PDF 需要 TeX Live 中的 Beamer、TikZ、booktabs、Latin Modern 和 latexmk。PowerPoint 需要 Pandoc 转换公式，图表与表格可直接编辑。

```bash
(cd presentation && latexmk -pdf Portfolio_Risk.tex)
uv run --no-project --python 3.12 --with python-pptx==1.0.2 python presentation/build_pptx.py
```

两版共用 TeX 中的公式和图表数据。式（1）至（12）与报告同号。式（8）属于独立的 Markowitz++ 软约束模型，移至第 23 页。式（9）至（11）讨论损失、交点与交互效应，式（12）给出 KKT 条件。三张新增图使用 [公共绘图程序](report/study_figures.py) 同时导出矢量图与 [PowerPoint 数据](presentation/series.json)。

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
| `JOBS=4 bash run.sh study` | 十个配对种子、种子 1 的九组半径、三种窗口，全部 52 条路径逐日核账 | `evidence/` 下四份汇总表与 `paths/` 下各路径持仓、日志 |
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
