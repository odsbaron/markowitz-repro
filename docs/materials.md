# 研究报告与课堂汇报

[返回首页](../README.md) · [50 页合订本](../report/Markowitz-Collection.pdf) · [复现实验](reproduction.md)

## 阅读与排练

[英文网页演示](https://odsbaron.github.io/markowitz-repro/) · [中文交互导读](https://odsbaron.github.io/markowitz-repro/zh.html) · [英文交互导读](https://odsbaron.github.io/markowitz-repro/overview.html) · [英文全文与矢量图](https://odsbaron.github.io/markowitz-repro/article.html)

| 资料 | 合订本页码 | 主要内容 |
| --- | --- | --- |
| [中文导读](../report/Guide-zh.pdf) | 1–4 | 缩仓与回撤、九项复现差异、超标成本、页码索引 |
| [英文报告](../report/Report.pdf) | 5–30 | 模型推导、实验、结果和附录 |
| [课堂汇报](../presentation/Portfolio_Risk.pdf) | 31–50 | 18 页主讲、2 页备查 |

下载合订本后，点击第 4 页的页码可跳到对应的公式、图表和附录。以下页码均按各自原稿标示。

[下载仓库 ZIP](https://github.com/odsbaron/markowitz-repro/archive/refs/heads/main.zip) 并解压。打开根目录的 [`index.html`](../index.html) 演示 20 页英文幻灯片，打开 [`zh.html`](../zh.html) 或 [`overview.html`](../overview.html) 阅读中英文导读，打开 [`article.html`](../article.html) 阅读英文全文。原[资料索引](index.html)仍可按问题查找报告、汇报和结果表。[排练页](../presentation/Rehearsal-zh.html)支持三人计时，包含全部投影片、逐页讲稿和 26 道答辩题，也可单独下载使用。

[论文精读](history/reading.html)、[逐项对照](history/compare.html)和[缩仓与超标成本](history/scaling.html)保留了早期实验记录。其 [20 张附表](history/tables/)单列在历史资料中，未计入 `bash run.sh check` 的 12 张结果表。原论文和上游代码通过外链查阅。[报告资料清单](collection.csv)列出文件来源、大小及 SHA-256。

## 研究报告

[Mean and Covariance Uncertainty in Robust Portfolio Optimization](../report/Report.pdf) · [LaTeX 源文件](../report/Report.tex) · [绘图脚本](../report/figures.py)

报告采用 APA 学生论文格式。第 5 页推导等比例缩仓，第 7 页讨论总杠杆与名义风险。第 14–17 页给出两组配对、风险预算分解、唯一例外与损失交点。附录 A–C 记录计算核验、KKT 条件和九项差异。附录 D 在第 24–26 页核对风险估计、重复行情、交点和换手。报告与汇报封面保留三位组员的姓名及学号。任课教师已批准使用 AI，具体辅助范围见附录 A。小组复核待完成。

### 更新报告与图表

用浏览器打开[中文导读排版稿](guide-zh.html)，按 A4 纸张、100% 缩放打印，启用背景图形并关闭浏览器页眉页脚。三张矢量图使用相对路径，请保留 `docs/` 目录结构。

英文报告图 1–3 使用消融结果，图 4–6 和 `series.json` 使用公开汇总表。[三张示意图](../report/illustrations.tex)分别位于摘要、第 22 页和第 23 页，展示缩仓对照、风险边界及论文复现矩阵。报告编译需要 XeLaTeX、TikZ 和 TeX Gyre Heros。仅重新编译报告时，在仓库根目录执行 `(cd report && latexmk -xelatex Report.tex)`。

若刚完成消融实验，先把下方路径替换为相应的输出目录，再更新图表和报告。

```bash
uv run --frozen python report/figures.py runs/ablation-XXXXXXXX
uv run --frozen python report/study_figures.py evidence
cp report/asymmetric.pdf presentation/
(cd report && latexmk -xelatex Report.tex)
```

## 课堂汇报

[Beamer 投影版](../presentation/Portfolio_Risk.pdf) · [可编辑 PowerPoint](../presentation/Portfolio_Risk.pptx) · [LaTeX 源文件](../presentation/Portfolio_Risk.tex) · [Madrid 主题配置](../presentation/beamerthemeIris.sty) · [讲稿与建议用时](../presentation/notes.json)

英文汇报采用 4:3 Madrid 版式。[逐页英文讲稿与 26 道答辩题](../presentation/Speaker_Notes.md)含中文提示。前 18 页的英文讲稿、中文提示和用时已写入 PowerPoint 演讲者备注。三位讲者各预留 5 分钟。

| 页码 | 讲者 | 内容 |
| --- | --- | --- |
| 1–7 | A | 从 10% 风险上限出发，推导最坏收益、最坏方差、二阶锥模型与缩仓系数 |
| 8–12 | B | 识别预测中的未来信息，核对 39/48 项复现结果，比较四种模型与两条缩仓对照 |
| 13–18 | C | 解释名义风险为何上升，比较十个种子和四种执行设定，回答上限与目标的区别 |
| 19–20 | 答辩 | KKT 证明与参考文献，不计入 15 分钟 |

[第 3–5 页](../presentation/concepts.tex)用二资产示例解释切点、盒约束和秩一扰动。第 7 页演示 60% 和 40% 的持仓分别减半后怎样留出现金。第 9 页列出全部 48 项对照，第 12 页绘制回撤，第 13–14 页分别拆开压力方差和实际波动率偏差。第 18 页给出选择规则。

### 更新投影版与 PowerPoint

在仓库根目录运行以下命令。PDF 需要 TeX Live 中的 Beamer、TikZ、booktabs、Latin Modern 和 latexmk。PowerPoint 需要 Pandoc 转换公式，图表与表格可直接编辑。

```bash
uv run --frozen python presentation/visuals.py
(cd presentation && latexmk -pdf Portfolio_Risk.tex)
uv run --no-project --python 3.12 --with python-pptx==1.0.2 python presentation/build_pptx.py
uv run --frozen python presentation/build_rehearsal.py
```

两版共用 TeX 中的公式和表格。[配图脚本](../presentation/visuals.py)读取仓库内的 CSV，生成投影用的矢量图与文档插图。PowerPoint 包含 5 张原生图表、2 张表格和可编辑的组合图形。

13 个编号公式沿用报告式（1）至（10）、（12）、（13）和（15）。式（11）的软约束模型与式（14）的交互项定义见报告。第 15 页的损失曲线由[绘图程序](../report/study_figures.py)同步导出为矢量图和 [PowerPoint 数据](../presentation/series.json)。

[发布测试](../tests/test_presentation.py)核对页码、讲稿、可编辑对象及复现矩阵、205 个月回撤、十个交点和四组执行对照与证据表的一致性。

### 更新网页与合订本

网页由 GitHub Pages 从 `main` 根目录发布。请保留 `.nojekyll`。英文全文从报告的 LaTeX 源文件生成，公式使用浏览器原生 MathML。交互导读使用[中文模板](site/overview-zh.inc)、[英文模板](site/overview.inc)和[实验数据](../evidence/)。最后由[演示构建脚本](../scripts/build_deck.py)生成首页 `index.html`。

在仓库根目录运行 `uv run --frozen python scripts/build_site.py`。除项目锁定的依赖外，还需要 Pandoc、XeLaTeX、TikZ、standalone 和报告字体。先更新报告的六幅独立 PDF 图，网页构建会把它们与三幅行内插图导出为 SVG。使用 `uv run --frozen python -m http.server 8000 --bind 127.0.0.1` 在本地预览。

在已安装 Chrome 和楷体简的 macOS 上，用 `uv run --frozen --with playwright python scripts/build_collection.py` 可更新中文导读和合订本。数据发生变化时，同步核对正文、中文导读、合订本、排练页和文件清单。使用 `uv run --frozen python -m unittest discover -s tests` 运行仓库测试。

[返回首页](../README.md) · [复现实验](reproduction.md)
