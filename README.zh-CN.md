# Markowitz 复现与鲁棒投资组合优化

[**中文交互导读**](https://odsbaron.github.io/markowitz-repro/zh.html) · [英文网页演示](https://odsbaron.github.io/markowitz-repro/) · [英文全文](https://odsbaron.github.io/markowitz-repro/article.html) · [4 页中文导读](report/Guide-zh.pdf) · [26 页报告](report/Report.pdf) · [20 页汇报](presentation/Portfolio_Risk.pdf) · [可编辑 PPTX](presentation/Portfolio_Risk.pptx) · [50 页合订本](report/Markowitz-Collection.pdf)

用 CVXPY 和 Clarabel 复现 Boyd 等人的 [Markowitz Portfolio Construction at Seventy](https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf)。按原文显示精度核对[表 1 的 48 项结果](evidence/replication.csv)，**39 项一致**，[9 项有差异](report/Guide-zh.pdf#page=2)。

## 同样的 10% 风险上限，缩仓能替代重新优化吗？

[基准模拟](evidence/scaling.csv)中，两组的事前年化压力波动率上限均为 10%。与等比例缩仓相比，加入协方差保护后重新优化，最大回撤减少了 **23.02 个百分点**，但实际波动率更常超标。

![基准模拟中每月最深的日回撤，紫线为等比例缩仓，蓝线为协方差保护](docs/drawdown.svg)

| 指标 | 等比例缩仓 | 重新优化 |
| --- | ---: | ---: |
| 年化波动率 | 5.95% | 8.77% |
| 最大回撤 | 49.70% | 26.68% |
| 超标窗口占比 | 0.00% | 20.75% |

图表均使用种子 1。曲线显示[每月最深的日回撤](evidence/drawdown.csv)。超标率按 4,184 个重叠窗口计算，每个窗口含 252 期收益，年化波动率超过 10% 即为超标。

> 人工预测使用未来五期收益和全样本方差，股票池存在幸存者偏差，模拟未计市场冲击。结果仅用于比较配置规则。

## 快速复现

在 macOS 或 Linux 上安装 uv 后运行以下命令。项目使用 Python 3.12。

```bash
git clone https://github.com/odsbaron/markowitz-repro.git
cd markowitz-repro
bash run.sh check
```

`check` 核对 12 张结果表和 3 组图表数据，无需下载行情。要实际运行优化器，执行 `bash run.sh smoke`，完成四组共 180 次求解。详见[复现指南](docs/reproduction.md)和[差异分析](docs/replication-audit.md)。

## 课堂汇报

[三人讲稿与 26 道答辩题](presentation/Speaker_Notes.md) · [报告与汇报说明](docs/materials.md) · [下载仓库 ZIP](https://github.com/odsbaron/markowitz-repro/archive/refs/heads/main.zip)

[英文讲解视频](https://odsbaron.github.io/markowitz-repro/video.html) · [带时间戳的讲稿](presentation/Walkthrough.md) · [英文字幕](presentation/Walkthrough.srt)

20 页演示分成 60 步。按**空格**逐步展示，按 **Shift + 空格**退回一步。可从[第 6 页风险三角形](https://odsbaron.github.io/markowitz-repro/#slide-6)或[第 12 页回撤对比](https://odsbaron.github.io/markowitz-repro/#slide-12)开始。点击 **Video** 可从当前步骤听讲解。

用 `←`、`→` 整页翻页，`A` 显示本页全部内容，`R` 从本页第一步开始，`N` 查看本步讲稿，`S` 打开目录，`F` 全屏，`Z` 放大图表。

解压后用浏览器打开 `index.html` 演示，打开 `zh.html` 阅读中文导读，或打开 `presentation/Rehearsal-zh.html` 计时排练。
