"""Cross-check released estimates and chart inputs, without data downloads or solves."""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import re
from datetime import date
from pathlib import Path
from statistics import mean

from src.table1_audit import check_replication

ROOT = Path(__file__).resolve().parents[1]
SEEDS = range(1, 11)
PCTS, ETAS = (10, 20, 30), (0.01, 0.02, 0.04)
LENGTHS = (126, 252, 504)
ARMS = ("none", "mean", "cov", "both")
N = 4436
TEXT = {
    "signal",
    "arm",
    "reference",
    "comparison",
    "metric",
    "exception_dates",
    "estimator",
    "policy",
    "month",
}


def load(directory, name, keys, expected, nullable=()):
    """Require the actual primary keys, not just the expected row count."""
    path = directory / f"{name}.csv"
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or len(reader.fieldnames) != len(
            set(reader.fieldnames)
        ):
            raise ValueError(f"{path}: invalid header")
        for row in reader:
            for column, raw in row.items():
                if column is None or raw is None:
                    raise ValueError(f"{path}:{reader.line_num}: malformed row")
                if not raw and column in nullable:
                    row[column] = None
                elif column not in TEXT:
                    row[column] = float(raw)
                    if not math.isfinite(row[column]):
                        raise ValueError(
                            f"{path}:{reader.line_num}: nonfinite {column}"
                        )
            key = tuple(row[k] for k in keys.split())
            if key in result:
                raise ValueError(f"{path}: duplicate key {key}")
            result[key] = row
    mismatch = result.keys() ^ set(expected)
    if mismatch:
        raise ValueError(f"{path}: missing or unexpected key {next(iter(mismatch))}")
    return result


def check(row, context, *, atol=1e-9, **expected):
    for key, value in expected.items():
        actual = row[key]
        if actual != value and (
            actual is None or value is None or abs(actual - value) > atol
        ):
            raise ValueError(f"{context}: {key} is {actual}, expected {value}")


def design(seed, pct=20, eta=0.02):
    return (
        (seed, "none", 0, 0),
        (seed, "mean", pct, 0),
        (seed, "cov", 0, eta),
        (seed, "both", pct, eta),
    )


def check_study(directory):
    configs = [(s, 20, 0.02) for s in SEEDS if s != 1]
    configs.extend(itertools.product([1], PCTS, ETAS))
    keys = {key for config in configs for key in design(*config)}
    fields = "seed arm percentile eta"
    paths = load(directory, "paths", fields, keys)
    windows = load(
        directory,
        "windows",
        fields + " length",
        ((*k, m) for k in keys for m in LENGTHS),
    )
    contrasts = load(
        directory,
        "contrasts",
        "seed percentile eta length",
        ((*c, m) for c in configs for m in LENGTHS),
        ["lambda_star"],
    )
    years = load(directory, "annual", "year", [(y,) for y in range(2007, 2023)])
    signals = {}
    for key, r in paths.items():
        check(r, key, optimal=N)
        if not re.fullmatch("[a-f0-9]{64}", r["signal"]) or r[
            "signal"
        ] != signals.setdefault(key[0], r["signal"]):
            raise ValueError(f"{key}: mismatched signal")
        if not (
            0 <= r["nav_error"] < 1e-10
            and 0 <= r["metric_error"] < 1e-8
            and 0 <= r["nominal"] <= r["budget"] + 1e-9
            and r["budget"] <= r["peak_budget"] + 1e-9 < 10.01
        ):
            raise ValueError(f"{key}: invalid audit residuals or risk budget")
    if len(set(signals.values())) != len(SEEDS):
        raise ValueError("Expected distinct forecasts across seeds")
    for key, r in windows.items():
        check(r, key, count=N - key[-1], mae=r["under"] + r["over"])
        if min(r["under"], r["over"]) < 0 or not 0 <= r["above_pct"] <= 100:
            raise ValueError(f"{key}: invalid gap")
        count = r["count"] * r["above_pct"] / 100
        if abs(count - round(count)) > 1e-8:
            raise ValueError(f"{key}: fractional number of windows above target")
    for key, r in contrasts.items():
        arms = design(*key[:3])
        v0, vm, vc, vb = [paths[k]["Volatility"] for k in arms]
        c, j = [windows[k + key[3:]] for k in arms[2:]]
        du, do = c["under"] - j["under"], j["over"] - c["over"]
        check(
            r,
            key,
            interaction=(vb - vm) - (vc - v0),
            vol_cov=vc,
            vol_both=vb,
            under_saved=du,
            over_added=do,
            mae_saved=c["mae"] - j["mae"],
            lambda_star=du / do if do and du / do >= 0 else None,
        )
    for key, r in years.items():
        check(r, key, interaction=(r["both"] - r["mean"]) - (r["cov"] - r["none"]))
    return paths, windows, contrasts, years


def check_scaling(directory, paths, windows, contrasts):
    arms = (*ARMS, "scaled_none", "scaled_mean")
    scaled = load(
        directory,
        "scaling",
        "seed arm",
        itertools.product(SEEDS, arms),
        ["mean_scale", "nav_relative_error"],
    )
    mechanism = load(
        directory, "scaling_mechanism", "seed", [(s,) for s in SEEDS], ["crossing"]
    )
    comparisons = [("scaled_none", "cov"), ("scaled_mean", "both"), ("cov", "both")]
    metrics = [
        "vol_pct",
        "dd_pct",
        "exceed_pct",
        "mae_pp",
        "turnover_x",
        "gross_abs_weight",
    ]
    pairs = load(
        directory,
        "scaling_pairs",
        "reference comparison metric",
        ((*pair, m) for pair in comparisons for m in metrics),
    )
    for key, r in scaled.items():
        check(
            r,
            key,
            mae_pp=r["under_pp"] + r["over_pp"],
            stress_addon_share_pct=100 - r["nominal_variance_share_pct"],
        )
        if key[1].startswith("scaled_"):
            if (
                r["nav_relative_error"] is not None
                or not 0 < (r["mean_scale"] or 0) <= 1
            ):
                raise ValueError(f"{key}: invalid scaling control")
            # Nominal risk binds only to solver precision (see scaling.evaluate).
            check(r, key, atol=1e-4, stress_pct=10, nominal_pct=10 * r["mean_scale"])
        else:
            if (
                r["mean_scale"] is not None
                or r["nav_relative_error"] is None
                or not 0 <= r["nav_relative_error"] < 1e-8
            ):
                raise ValueError(f"{key}: invalid baseline replay")
            k = design(key[0])[ARMS.index(key[1])]
            a, w = paths[k], windows[k + (252,)]
            check(
                r,
                key,
                nominal_pct=a["nominal"],
                vol_pct=a["Volatility"],
                dd_pct=a["Drawdown"],
                turnover_x=a["Turnover"],
                exceed_pct=w["above_pct"],
                under_pp=w["under"],
                over_pp=w["over"],
            )
    for (s,), r in mechanism.items():
        contrast = contrasts[s, 20, 0.02, 252]
        check(
            r,
            s,
            crossing=contrast["lambda_star"],
            net_saving_lambda1_pp=contrast["mae_saved"],
            net_saving_lambda2_pp=contrast["mae_saved"] - contrast["over_added"],
        )
        joint = r["lower_stress_addon_and_higher_nominal_days"]
        a, b = r["lower_stress_addon_days"], r["higher_nominal_days"]
        if not (
            max(0, a + b - N) <= joint <= min(a, b) <= N
            and 0 <= r["lower_gross_days"] <= N
            and 0 <= r["closer_windows"] <= N - 252
            and len(set(filter(None, r["exception_dates"].split("|")))) == N - joint
        ):
            raise ValueError(f"seed {s}: inconsistent mechanism counts")
    for (a, b, metric), row in pairs.items():
        delta = [scaled[s, a][metric] - scaled[s, b][metric] for s in SEEDS]
        check(
            row,
            (a, b, metric),
            seed1_reference_minus_comparison=delta[0],
            mean_delta=mean(delta),
            smallest_delta=min(delta),
            largest_delta=max(delta),
            comparison_lower_count=sum(d > 0 for d in delta),
        )

    return scaled


def check_drawdown(directory, scaled):
    # Both paths start after the first rebalance. A new month does not reset the peak.
    months = [
        (f"{year}-{month + 1:02}",)
        for year, month in (divmod(i, 12) for i in range(2006 * 12 + 8, 2023 * 12 + 9))
    ]
    monthly = load(directory, "drawdown", "month", months)
    if list(monthly) != months:
        raise ValueError("Expected chronological drawdown observations")
    for arm in ("scaled_none", "cov"):
        losses = [row[arm] for row in monthly.values()]
        if not 0 <= min(losses) <= max(losses) < 100:
            raise ValueError(f"{arm}: drawdown must be in [0, 100)")
        check({"maximum": max(losses)}, arm, maximum=round(scaled[1, arm]["dd_pct"], 4))


def check_charts(file, windows, contrasts, years):
    plots = json.loads(file.read_text())

    def compare(name, x, values):
        plot = plots[name]
        if (
            plot["categories"] != list(map(str, x))
            or plot["series"].keys() != values.keys()
        ):
            raise ValueError(f"{name}: chart categories or labels differ")
        for label, series in values.items():
            for actual, expected in zip(plot["series"][label], series, strict=True):
                if not math.isclose(actual, expected, rel_tol=0, abs_tol=1e-9):
                    raise ValueError(f"{name}: {label} differs from evidence")

    costs = [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4]
    loss = {}
    for key, label in zip(design(1)[2:], ["Covariance only", "Both"], strict=True):
        w = windows[key + (252,)]
        loss[label] = [w["under"] + x * w["over"] for x in costs]
    compare("asymmetric", costs, loss)
    compare(
        "annual",
        range(2007, 2023),
        {"Interaction (pp)": [years[y,]["interaction"] for y in range(2007, 2023)]},
    )
    compare(
        "radii",
        ETAS,
        {
            f"{p}th percentile": [contrasts[1, p, e, 252]["interaction"] for e in ETAS]
            for p in PCTS
        },
    )


def check_risk_summary(row, key, drawdown, *nonnegative):
    """Check rolling risks even for a hold path without an optimized counterpart."""
    for field in (*nonnegative, "under_pp", "over_pp"):
        if row[field] < 0:
            raise ValueError(f"{key}: negative {field}")
    if not 0 <= row[drawdown] <= 100:
        raise ValueError(f"{key}: invalid {drawdown}")
    check(row, key, mae_pp=row["under_pp"] + row["over_pp"])
    # A hold still records NAV and accrues financing on each skipped date.
    windows = N - 252
    above = windows * row["exceed_pct"] / 100
    if not 0 <= above <= windows or abs(above - round(above)) > 1e-8:
        raise ValueError(f"{key}: exceed_pct does not count whole windows")
    if (round(above) > 0) != (row["over_pp"] > 0):
        raise ValueError(f"{key}: exceed_pct conflicts with over_pp")
    if row["under_pp"] > 10 * (1 - round(above) / windows) + 1e-9:
        raise ValueError(f"{key}: under_pp exceeds the maximum shortfall")


def check_estimators(directory, paths, windows):
    models = ("centered", "second")
    estimates = load(
        directory,
        "estimators",
        "estimator arm",
        itertools.product(models, (*ARMS, "turnover")),
    )
    execution = load(
        directory,
        "execution",
        "estimator arm policy",
        itertools.product(models, ARMS, ["all", "hold"]),
    )
    with (directory / "replication.csv").open(encoding="utf-8-sig", newline="") as f:
        turnover = {
            row["metric"]: float(row["local"])
            for row in csv.DictReader(f)
            if row["strategy"] == "Turnover-limited"
        }
    stages = load(directory, "turnover", "estimator", [(model,) for model in models])
    for (model,), r in stages.items():
        check(
            r,
            model,
            daily_limit=25 / 252,
            annual_factor=N * 365.25 / (date(2023, 9, 19) - date(2006, 9, 19)).days,
            post_spread_x=estimates[model, "turnover"]["Turnover"],
        )
        if not (
            0 <= r["opening_turnover"] <= r["planned_peak"] <= r["daily_limit"] + 1e-6
            and 0
            <= r["planned_x"]
            <= r["planned_peak"] * (N - 1) * r["annual_factor"] / N
            and 0 <= r["after_financing_x"] <= r["post_spread_x"]
            and 0 <= r["executed_above_days"] <= N - 1
            and r["executed_above_days"].is_integer()
        ):
            raise ValueError(f"{model}: inconsistent turnover stages")
    baseline = {k[1]: k for k in design(1)}
    for key, row in estimates.items():
        model, arm = key
        check(row, key, optimal=N, repeated_rows=157)
        check_risk_summary(
            row,
            key,
            "Drawdown",
            "Volatility",
            "Turnover",
            "Leverage",
            "repeated_spread_pct",
            "repeated_turnover_x",
            "other_peak_pct",
        )
        if (row["other_peak_pct"] > 10.0001) != (row["other_above_days"] > 0):
            raise ValueError(f"{key}: other_above_days conflicts with other_peak_pct")
        if row["repeated_turnover_x"] > row["Turnover"] + 1e-9:
            raise ValueError(f"{key}: repeated_turnover_x exceeds total turnover")
        for field in ("other_above_days", "traded_repeated_rows"):
            if not row[field].is_integer():
                raise ValueError(f"{key}: fractional {field}")
        if (
            row["signal"] != paths[baseline["none"]]["signal"]
            or not 0 <= row["nav_error"] < 1e-10
            or not 0 <= row["metric_error"] < 1e-8
            or not 0 <= row["peak_budget_pct"] <= 10.0001
            or not 0 <= row["other_above_days"] <= N
            or not 0 <= row["traded_repeated_rows"] <= row["repeated_rows"]
        ):
            raise ValueError(f"{key}: invalid estimator diagnostics")
        if model == "centered":
            original = turnover if arm == "turnover" else paths[baseline[arm]]
            check(row, key, **{m: original[m] for m in turnover})
            if arm != "turnover":
                w = windows[baseline[arm] + (252,)]
                check(
                    row,
                    key,
                    under_pp=w["under"],
                    over_pp=w["over"],
                    exceed_pct=w["above_pct"],
                )
    for (model, arm, policy), row in execution.items():
        k = (model, arm)
        ref = estimates[k]
        key = (model, arm, policy)
        check(row, key, skipped=ref["repeated_rows"] if policy == "hold" else 0)
        check_risk_summary(
            row, key, "drawdown_pct", "volatility_pct", "turnover_x", "spread_pct"
        )
        if policy == "all":
            if ref["repeated_spread_pct"] > row["spread_pct"] + 1e-9:
                raise ValueError(f"{key}: repeated_spread_pct exceeds total spread")
            check(
                row,
                key,
                turnover_x=ref["Turnover"],
                return_pct=ref["Return"],
                volatility_pct=ref["Volatility"],
                drawdown_pct=ref["Drawdown"],
                under_pp=ref["under_pp"],
                over_pp=ref["over_pp"],
                exceed_pct=ref["exceed_pct"],
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, help="check seven new study tables only")
    args = parser.parse_args()
    directory = args.study or ROOT / "evidence"
    paths, windows, contrasts, years = check_study(directory)
    scaled = check_scaling(directory, paths, windows, contrasts)
    if not args.study:
        check_drawdown(directory, scaled)
        print("Checked 205 months of drawdown dates, ranges and peaks.")
        matches = check_replication(directory / "replication.csv")
        check_estimators(directory, paths, windows)
        print(
            "Checked 10 estimator runs, 2 turnover reconciliations and 16 execution replays."
        )
        check_charts(ROOT / "presentation/series.json", windows, contrasts, years)
        print(
            f"Table 1: {matches}/48 match at published precision. Checked 3 chart datasets."
        )
    print("Verified 52 optimized paths, 156 window summaries, 54 contrasts, 16 years,")
    print("40 baseline replays, 20 scaled controls, 18 paired statistics.")
    print("Summary checks only. No daily records loaded or new portfolios solved.")


if __name__ == "__main__":
    main()
