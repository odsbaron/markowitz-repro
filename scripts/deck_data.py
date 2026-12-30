"""Read the published CSVs into JSON-ready chart data for the slide deck."""

import csv
import math
from itertools import product
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"
PORTFOLIOS = {
    "Equal weight": "Equal weight",
    "Basic Markowitz": "Basic",
    "Weight-limited": "Weight limit",
    "Leverage-limited": "Leverage limit",
    "Turnover-limited": "Turnover limit",
    "Robust": "Joint protection",
    "Markowitz++": "Markowitz++",
    "Tuned Markowitz++": "Annual replay",
}
METRICS = ("Return", "Volatility", "Sharpe", "Turnover", "Leverage", "Drawdown")
ARMS = ("none", "mean", "cov", "both")
PAIRS = ("scaled_none", "cov", "scaled_mean", "both")
SEEDS = tuple(map(str, range(1, 11)))


def _rows(name, keys, expected, *, select=None):
    """Check row identity so duplicates cannot silently replace a missing series."""
    rows = {}
    with (EVIDENCE / f"{name}.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{name}.csv:{reader.line_num}: malformed row")
            if select is not None and not select(row):
                continue
            key = tuple(row[k] for k in keys)
            if key in rows:
                raise ValueError(f"{name}.csv: duplicate {key}")
            rows[key] = row
    mismatch = rows.keys() ^ set(expected)
    if mismatch:
        raise ValueError(f"{name}.csv: missing or unexpected {next(iter(mismatch))}")
    return rows


def _values(row, *fields):
    values = [float(row[k]) for k in fields]
    if not all(math.isfinite(v) and v >= 0 for v in values):
        raise ValueError(f"Invalid chart values for {fields}: {values}")
    return values


def _matrix():
    rows = _rows("replication", ("strategy", "metric"), product(PORTFOLIOS, METRICS))
    result = []
    for strategy, label in PORTFOLIOS.items():
        flags = []
        for metric in METRICS:
            row = rows[strategy, metric]
            digits = 2 if metric == "Sharpe" else 1
            local, paper = float(row["local"]), float(row["paper"])
            if not math.isfinite(local) or not math.isfinite(paper):
                raise ValueError(f"Nonfinite estimate for {strategy} {metric}")
            match = round(local, digits) == paper
            if str(match) != row["display_match"]:
                raise ValueError(f"Invalid display_match for {strategy} {metric}")
            flags.append(match)
        result.append([label, flags])
    return result


def _months():
    dates = [
        f"{year}-{month + 1:02}"
        for year, month in (divmod(i, 12) for i in range(2006 * 12 + 8, 2023 * 12 + 9))
    ]
    rows = _rows("drawdown", ("month",), product(dates))
    return [[d, *_values(rows[d,], "scaled_none", "cov")] for d in dates]


def _windows():
    lengths = ("126", "252", "504")
    arms = {"cov": 0, "both": 20}
    rows = _rows(
        "windows",
        ("length", "seed", "arm"),
        product(lengths, SEEDS, arms),
        select=lambda r: (
            float(r["eta"]) == 0.02 and float(r["percentile"]) == arms.get(r["arm"])
        ),
    )
    return {
        f"{length}-{seed}": {
            arm: _values(rows[length, seed, arm], "under", "over") for arm in arms
        }
        for length, seed in product(lengths, SEEDS)
    }


def _execution():
    """Crossings in slide order: baseline, hold, second moment, both changes."""
    cases = list(product(("centered", "second"), ("all", "hold")))
    rows = _rows(
        "execution",
        ("estimator", "policy", "arm"),
        ((*case, arm) for case in cases for arm in ARMS),
    )
    result = []
    for case in cases:
        uc, oc = _values(rows[*case, "cov"], "under_pp", "over_pp")
        uj, oj = _values(rows[*case, "both"], "under_pp", "over_pp")
        if oj <= oc or uc <= uj:
            raise ValueError(f"Expected a positive loss crossing for {case}")
        result.append((uc - uj) / (oj - oc))
    return result


def data():
    """Keep percentages and percentage-point gaps at source precision."""
    rows = _rows(
        "scaling",
        ("seed", "arm"),
        product(SEEDS, (*ARMS, "scaled_none", "scaled_mean")),
    )
    baseline = {arm: row for (seed, arm), row in rows.items() if seed == "1"}
    return {
        "vol": {arm: _values(baseline[arm], "vol_pct")[0] for arm in ARMS},
        "months": _months(),
        "matrix": _matrix(),
        "windows": _windows(),
        "execution": _execution(),
        "scaling": {
            arm: _values(baseline[arm], "vol_pct", "dd_pct", "exceed_pct")
            for arm in PAIRS
        },
        "mechanism": {
            arm: _values(baseline[arm], "nominal_pct", "stress_addon_share_pct")
            for arm in ("cov", "both")
        },
    }
