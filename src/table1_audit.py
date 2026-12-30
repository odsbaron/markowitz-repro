"""Check the published Table 1 comparison without importing the backtest or fetching data."""

import csv
import json
import math
from pathlib import Path

# Boyd et al., Markowitz Portfolio Construction at Seventy, Jan 5, 2024,
# p. 33, Table 1. See paper.pdf in reference/sources.json for the pinned digest.
# Keep the typeset values independent of reference.py and the comparison CSV.
_METRICS = ("Return", "Volatility", "Sharpe", "Turnover", "Leverage", "Drawdown")
_PAPER = {
    "Equal weight": (14.1, 20.1, 0.66, 1.2, 1.0, 50.5),
    "Basic Markowitz": (3.7, 14.5, 0.19, 1145.2, 9.3, 78.9),
    "Weight-limited": (20.2, 11.5, 1.69, 638.4, 5.1, 30.0),
    "Leverage-limited": (22.9, 11.9, 1.86, 383.6, 1.6, 14.9),
    "Turnover-limited": (19.0, 11.8, 1.54, 26.1, 6.5, 25.0),
    "Robust": (15.7, 9.0, 1.64, 458.8, 3.2, 24.7),
    "Markowitz++": (38.6, 8.7, 4.32, 28.0, 1.8, 7.0),
    "Tuned Markowitz++": (41.8, 8.8, 4.65, 38.6, 1.6, 6.4),
}
_FIELDS = {
    "strategy",
    "metric",
    "unit",
    "paper",
    "local",
    "delta",
    "display_match",
    "tight",
    "tight_delta",
    "refit",
    "refit_delta",
    "refit_match",
}


def check_replication(path: Path, *, results: Path | None = None) -> int:
    """Validate all eight strategies and return the recomputed rounded-match count.

    With full-run results available, also tie every estimate to its strategy JSON.
    The offline check alone cannot establish how the local estimates were obtained.
    """
    expected = {
        (name, metric): (i, value)
        for i, (name, values) in enumerate(_PAPER.items())
        for metric, value in zip(_METRICS, values, strict=True)
    }
    sources = {}
    matches = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if sorted(rows.fieldnames or []) != sorted(_FIELDS):
            raise ValueError(f"{path}: unexpected Table 1 header {rows.fieldnames}")
        for row in rows:
            key = row["strategy"], row["metric"]
            where = f"{path}:{rows.line_num} {key}"
            if None in row or None in row.values():
                raise ValueError(f"{where}: wrong number of fields")
            if key not in expected:
                raise ValueError(f"{where}: duplicate or unknown Table 1 entry")
            i, paper = expected.pop(key)
            metric = row["metric"]
            unit = "%" if metric in ("Return", "Volatility", "Drawdown") else "ratio"
            if row["unit"] != unit:
                raise ValueError(f"{where}: expected unit {unit}")
            if _number(row, "paper", where) != paper:
                raise ValueError(f"{where}: expected paper value {paper}")
            digits = 2 if metric == "Sharpe" else 1
            # Sensitivity runs cover rows 5–8. Independent refitting applies only
            # to the annual replay in row 8.
            for field, delta, flag, source in (
                ("local", "delta", "display_match", f"m{i}.json"),
                ("tight", "tight_delta", None, f"tight{i}.json" if i >= 4 else None),
                ("refit", "refit_delta", "refit_match", "m8.json" if i == 7 else None),
            ):
                if source is None:
                    for column in (field, delta, flag):
                        if column and row[column]:
                            raise ValueError(f"{where}: unexpected {column} data")
                    continue
                value = _number(row, field, where)
                if abs(_number(row, delta, where) - (value - paper)) > 1e-12:
                    raise ValueError(f"{where}: inconsistent {delta}")
                if results is not None:
                    if source not in sources:
                        sources[source] = json.loads((results / source).read_text())
                    if sources[source][metric] != value:
                        raise ValueError(f"{where}: {field} differs from {source}")
                if flag:
                    same = f"{value:.{digits}f}" == f"{paper:.{digits}f}"
                    if row[flag] != str(same):
                        raise ValueError(f"{where}: inconsistent {flag}")
                    if field == "local":
                        matches += same
    if expected:
        raise ValueError(f"{path}: missing Table 1 entries {list(expected)}")
    return matches


def _number(row, field, where):
    try:
        value = float(row[field])
    except ValueError:
        raise ValueError(f"{where}: invalid {field} {row[field]!r}") from None
    if not math.isfinite(value):
        raise ValueError(f"{where}: nonfinite {field}")
    return value
