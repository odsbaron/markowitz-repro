# Markowitz replication and robust portfolio ablation

用 CVXPY 与 Clarabel 复现 Boyd 等人的 *Markowitz Portfolio Construction at Seventy*，并在同一份数据上分开检验均值保护和协方差保护。

预测信号由未来五日收益加噪声构造，股票池存在幸存者偏差。实验用于比较配置规则，不能据此推断可交易收益。

## 研究报告

[Mean and Covariance Uncertainty in Robust Portfolio Optimization](report/Report.pdf) · [LaTeX 源文件](report/Report.tex) · [绘图脚本](report/figures.py)

英文报告采用 APA 第 7 版学生论文格式，共 16 页。第 9 页对照八种配置规则和四组实验，第 10–12 页分析风险与回撤，第 13 页讨论参数敏感性。此版本为小组审阅稿，署名和日期尚未填写。

三幅矢量图已随文提供，安装 XeLaTeX 和 latexmk 后可直接在仓库根目录编译。

```bash
(cd report && latexmk -xelatex Report.tex)
```

如需重绘，请先运行 `bash run.sh ablation`，将命令输出的实验目录作为参数传给 `uv run --frozen python report/figures.py`，再重新编译。报告附录中的 `verify.sh`、`rerun_extension.sh` 和 `reproduce.sh` 属于独立的课程复现包。本仓库的运行入口见下文。

## 课堂汇报

[Beamer 投影版](presentation/Portfolio_Risk.pdf) · [可编辑 PowerPoint](presentation/Portfolio_Risk.pptx) · [LaTeX 源文件](presentation/Portfolio_Risk.tex) · [Madrid 主题配置](presentation/beamerthemeIris.sty) · [讲稿与建议用时](presentation/notes.json)

英文汇报采用 4:3 Madrid 课件版式，沿用报告的研究问题、数据和文献。第 1–6 页介绍风险约束和稳健优化，第 7–11 页呈现复现与四组实验，第 12–17 页讨论目标偏差、回撤与参数选择。第 18 页为参考文献。PowerPoint 备注按三人各 5 分钟安排，供小组排练。

在仓库根目录运行以下命令。PDF 需要 TeX Live 中的 Beamer、TikZ、booktabs、Latin Modern 和 latexmk。PowerPoint 需要 Pandoc 转换公式，图表与表格可直接编辑。

```bash
(cd presentation && latexmk -pdf Portfolio_Risk.tex)
uv run --no-project --python 3.12 --with python-pptx==1.0.2 python presentation/build_pptx.py
```

两版共用 TeX 中的公式与图表数据。式（1）至（8）与报告同号，依次对应基本模型、最优权重、最坏期望收益、方差上界、最坏波动率、联合锥规划、模拟预测和软约束目标。Beamer 使用 equation 环境自动编号，PowerPoint 将同一组 LaTeX 公式转为可编辑的 Office 数学对象。

第 12 页图中每个坐标依次为距 2007 年的年数和年度波动率百分数，取自实验的 extension/years.csv。两版的推导步骤不另占报告的公式编号。生成脚本按本稿的页序和宏读取内容。调整章节或增删页面时，请同步检查脚本、讲稿和排版。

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
| `bash run.sh full` | 论文表 1、图 1–4、独立调参、表 2 九个规模与核验 | `comparison/`、`results/`、`logs/` |

完整论文实验还需 Poppler 的 pdftotext。该命令包含 5 万资产的计时实验，耗时长且需要数 GiB 内存。年度调参默认 11 个并发任务，可用 `JOBS=2 bash run.sh full` 下调该阶段并发数。计时结果受机器与求解器影响。四组消融走单独的 ablation 命令。

## 实验设计

四组都调用作者的同一个优化模型，风险预算年化 10%。none 关闭两项保护，mean 按当日预测绝对值的第 20 百分位设定均值误差半径，cov 将协方差扰动系数设为 0.02，both 同时启用两项。回测保留价差和融资费用。短样本只供验证流程。

- [四组组合构建](src/ablation.py) 与 [持仓、风险、资金核验](src/audit_extension.py)
- [八种基准策略及补充情景](src/main_run.py) 与 [资金账复核](src/verify.py)
- [二阶锥实现与年度调参](src/refit.py)、[CVXPY 调参对照](src/tune_exact.py) 和 [目标值核验](src/testcone.py)
- [论文数据提取](src/reference.py)、[逐项对照](src/compare.py) 与 [完整性检测](src/qa.py)

## 输入与版本

原始数据、论文、作者代码和运行产物不随本仓库分发。[下载脚本](scripts/fetch.py) 从 [作者仓库固定版本](https://github.com/cvxgrp/markowitz-reference/tree/db09a5c9e36c5002e616517f1884a22756c2db20) 获取 19 个输入。完整实验额外获取 [2024 年 1 月 5 日作者公开稿](https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf)。脚本按 [SHA-256 清单](reference/sources.json) 校验后写入 inputs。若原文更新使校验失败，请使用相同版本的 PDF。使用上游代码、论文和数据须遵守各自授权及使用条款。

也可以用已有文件初始化。下列目录须含 markowitz-reference/data、markowitz-reference/experiments 和 paper.pdf。只跑短样本或消融时可省略 PDF 及 --paper。

```bash
uv sync --frozen --python 3.12
uv run --frozen python scripts/fetch.py --local /path/to/inputs --paper
```
