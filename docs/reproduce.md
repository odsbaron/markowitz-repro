# Reproducing the portfolio experiments

[Web presentation](../index.html) · [Overview](../overview.html) · [Full article](../article.html) · [Report PDF](../report/Report.pdf) · [Published results](../evidence/)

Run `check` to verify the published summaries, `smoke` to test the optimizer or `study` to reproduce the scaling comparison. Use `full` for the separate replication of Boyd et al. (2024).

## Quick start

On macOS or Linux, install Git, Bash, curl and uv. After cloning, run commands from the repository root. uv downloads Python 3.12 if needed.

```bash
git clone https://github.com/odsbaron/markowitz-repro.git
cd markowitz-repro
bash run.sh check
```

The check compares 12 published CSVs and three chart datasets using only the Python standard library. It skips market data, optimization and the 20 historical working tables. Expect **39 of 48** [Table 1 entries](../evidence/replication.csv) to match at printed precision. [Appendix C](../article.html#mismatches) lists the nine discrepancies.

The following commands test CVXPY with Clarabel and run the unit tests.

```bash
bash run.sh smoke
uv run --frozen python -m unittest discover -s tests
```

The smoke test checks 180 optimal solves, matching forecasts and daily accounts across four portfolios with 45 rebalances each.

## Choose a run

Every mode except `check` installs locked dependencies, fetches missing inputs and prints a fresh directory under `runs/`. Outputs below are relative to that directory. Published CSVs stay unchanged.

| Command | Scope | Main outputs |
| --- | --- | --- |
| `bash run.sh ablation` | Four baseline portfolios at seed 1 | `extension/summary.csv`, rolling and annual volatility, drawdowns |
| `JOBS=4 bash run.sh study` | 52 optimized paths and 20 scaling controls | Daily positions and logs in `paths/`, seven CSVs in `evidence/` |
| `JOBS=4 bash run.sh estimators` | Two risk estimators, five portfolios each, 16 execution replays | `estimators.csv`, `execution.csv` and `turnover.csv` in `evidence/` |
| `bash run.sh full` | Paper Tables 1–2, Figures 1–4, parameter search and timing | `comparison/`, `results/`, `logs/` |

Replace the placeholder with the directory printed by `study` to reuse its positions without solving again.

```bash
work=runs/study-XXXXXXXX
bash run.sh replay "$work/paths"
uv run --frozen python src/drawdown_series.py "$work/paths" "$work/evidence/drawdown.csv" --scaling "$work/evidence/scaling.csv"
```

`replay` rebuilds seven tables in a fresh run directory. The drawdown command exports 205 monthly observations to the original study directory.

Set `JOBS=1` to reduce memory use for `smoke`, `ablation`, `study` or `estimators`. The default is four workers. **`full` requires Poppler's `pdftotext`** and several GiB of memory for the 50,000-asset benchmark. In this mode `JOBS` controls only annual tuning, which defaults to 11 workers. Timing depends on hardware and load. Use the `wall_*` columns for Figure 4 because 2,896 archived `native_other` values are negative.

## Inputs and provenance

The [fetch script](../scripts/fetch.py) verifies 19 files from the [authors' pinned commit](https://github.com/cvxgrp/markowitz-reference/tree/db09a5c9e36c5002e616517f1884a22756c2db20) against the [SHA-256 manifest](../reference/sources.json). Only `full` also needs the [January 5, 2024 manuscript](https://web.stanford.edu/~boyd/papers/pdf/markowitz.pdf). These inputs and daily positions are excluded from the repository. Upstream terms apply.

If you already have the pinned files, point `--local` to a directory containing `markowitz-reference/data/`, `markowitz-reference/experiments/` and `paper.pdf`. For runs other than `full`, omit the PDF and `--paper`.

```bash
uv sync --frozen --python 3.12
uv run --frozen python scripts/fetch.py --local /path/to/inputs --paper
```

## Read the results

The study covers 74 stocks from September 19, 2006 to September 19, 2023. All four portfolios share forecasts within a seed. The 10% annualized limit applies to nominal volatility for `none` and `mean`, and stressed volatility for `cov` and `both`. Baseline covariance uncertainty is 0.02. The mean penalty in `mean` and `both` uses the 20th percentile of absolute forecasts across stocks.

- **Paths.** Ten seeds give 40 baseline paths. The seed 1 parameter grid adds 12, totaling 230,672 solves. The [scaling table](../evidence/scaling.csv) reuses the 40 baselines and adds 20 controls that scale positions proportionally and keep the balance in cash. The study has 72 distinct paths. [Appendix D](../article.html#sensitivity) covers separate estimator and execution checks.
- **Accounting.** Trades incur half the quoted spread, including at inception. Cash accrues at the previous row's rate over elapsed calendar days. Shorts cost that rate plus five percentage points per year. Reported turnover starts at zero, then equals half the absolute traded value divided by posttrade net asset value. Annual turnover uses the mean over all 4,436 dates times the observed annualization factor (about 260.95).
- **Risk.** The 4,436 posttrade values yield 4,435 returns. Annualized volatility is the sample standard deviation times the square root of the annualization factor. [Optimized portfolios](../evidence/windows.csv) use 126, 252 and 504 returns per window. Scaling comparisons use 4,184 overlapping windows of 252 returns. The gap averages absolute deviations from 10% in percentage points. The exceedance rate counts the share of windows strictly above 10%.
- **Loss.** The [break-even cost](../evidence/contrasts.csv) compares covariance-only and joint protection. Loss equals the average shortfall plus `λ` times the average overshoot. Both averages include zeros. Adjusting `λ` leaves holdings unchanged.
- **Drawdown.** Each [monthly value](../evidence/drawdown.csv) is the deepest daily loss from the running peak since inception. At seed 1, maximum drawdown was 49.70% for the scaled basic portfolio and 26.68% for covariance protection alone.

All seeds share one market history. Forecasts use the next five returns and full-sample variance. The stock universe has survivorship bias, prices and volumes repeat on 157 rows, and the simulation omits market impact. The study cannot establish live performance.

## Rebuild the website

The published pages open locally. Rebuilding them requires Pandoc and XeLaTeX with the `standalone` class, TikZ, `fontspec`, `amsmath`, `unicode-math` and the report fonts TeX Gyre Heros and TeX Gyre Termes Math.

```bash
uv run --frozen python scripts/build_site.py
```

The build updates the full article (`article.html`), the English and Chinese interactive overviews (`overview.html` and `zh.html`) and `docs/site/figures/`. It then calls [build_deck.py](../scripts/build_deck.py) to generate the 20-slide presentation at `index.html`.

To update the slides and lecture alone, run `uv run --frozen python scripts/build_deck.py`. The [timeline](../presentation/walkthrough.json) provides the incremental explanations, speaker notes, caption boundaries in milliseconds and links between the slides and the [video player](../video.html). The same command exports the [timed script](../presentation/Walkthrough.md) and both caption formats.

To re-record the animations after a layout change, install Google Chrome and FFmpeg with ffprobe. Use a fresh output path.

```bash
mkdir -p runs
uv run --frozen --with playwright python scripts/render_walkthrough.py runs/lecture.mp4
```

The renderer drives the presentation one step at a time and reuses the English Sound narration in the published MP4. If the spoken words change, update the timeline, rebuild the deck and supply a matching full recording with `--audio /path/to/narration.wav`. Review the new video before replacing the release.

For a release, run `uv run --frozen python presentation/build_rehearsal.py` after rebuilding the slides. It exports vector previews to both rehearsal pages. To print the Chinese guide and bind it to the report and slides, use `uv run --frozen --with playwright python scripts/build_collection.py` with Google Chrome and Kaiti SC installed. The two standalone English PDFs and the website can be read without those tools.
