# Robust Portfolio Optimization

[**Web presentation**](https://odsbaron.github.io/markowitz-repro/) · [Interactive study](https://odsbaron.github.io/markowitz-repro/overview.html) · [Full article](https://odsbaron.github.io/markowitz-repro/article.html) · [Report PDF](report/Report.pdf) · [Slides PDF](presentation/Portfolio_Risk.pdf) · [PowerPoint](presentation/Portfolio_Risk.pptx) · [Chinese edition](README.zh-CN.md)

We replicated eight portfolio rules from [Boyd et al. (2024)](https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf) using CVXPY and Clarabel. **39 of 48** estimates matched Table 1 at the published precision. We report [all nine discrepancies](https://odsbaron.github.io/markowitz-repro/article.html#mismatches).

## Can scaling replace reoptimization?

Both strategies faced the same 10% annualized stressed volatility limit. In the [baseline simulation](evidence/scaling.csv), reoptimizing under covariance uncertainty reduced maximum drawdown by **23.02 percentage points**, but realized volatility exceeded 10% more often.

![Worst daily drawdown each month. The scaled portfolio lost 49.70% from its peak, compared with 26.68% for the reoptimized portfolio.](docs/site/figures/monthly.svg)

| Seed 1 | Scaled basic | Covariance only |
| --- | ---: | ---: |
| Annualized volatility | 5.95% | 8.77% |
| Maximum drawdown | 49.70% | 26.68% |
| Windows above 10% | 0.00% | 20.75% |

The [chart](evidence/drawdown.csv) shows each month’s deepest loss from the running peak. The last row uses 4,184 overlapping windows of 252 returns.

> Synthetic forecasts use future returns and full-sample variance. The stock universe has survivorship bias and the simulation omits market impact. These results compare allocation rules under controlled inputs.

## Reproduce the results

On macOS or Linux, install uv and run the following commands. The project uses Python 3.12.

```bash
git clone https://github.com/odsbaron/markowitz-repro.git
cd markowitz-repro
bash run.sh check
```

The check verifies 12 published tables and three chart datasets without downloading market data. Run `bash run.sh smoke` for 180 optimization solves. See the [reproduction guide](docs/reproduce.md) for the full experiments and pinned inputs.

## Present or read offline

[Watch the English lecture](https://odsbaron.github.io/markowitz-repro/video.html) · [Read the timed script](presentation/Walkthrough.md) · [Download subtitles](presentation/Walkthrough.srt)

The [20-slide presentation](https://odsbaron.github.io/markowitz-repro/) has 60 steps. Press **Space** to reveal the next step and **Shift + Space** to go back. Try the [risk triangle](https://odsbaron.github.io/markowitz-repro/#slide-6) or the [drawdown comparison](https://odsbaron.github.io/markowitz-repro/#slide-12). Select **Video** to hear the current step.

Use `←` and `→` to change slides, `A` to reveal the full slide and `R` to restart it. Press `N` for the current notes, `S` for the slide list, `F` for full screen or `Z` to enlarge a chart.

[Download the repository](https://github.com/odsbaron/markowitz-repro/archive/refs/heads/main.zip) and unzip it. Open [index.html](index.html) to present, [overview.html](overview.html) to explore the study or [Rehearsal.html](presentation/Rehearsal.html) for timed speaker notes and 26 questions. The [50-page collection](report/Markowitz-Collection.pdf) includes a four-page Chinese guide, the English report and the slides.
