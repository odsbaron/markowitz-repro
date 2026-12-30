"""Run ten paired full-sample simulations plus a seed-1 factorial radius grid."""

import argparse
import itertools
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEEDS = range(1, 11)
PCTS = (10, 20, 30)
ETAS = (1, 2, 4)  # hundredths
ARMS = ("none", "mean", "cov", "both")


def settings():
    for seed in SEEDS:
        for arm in ARMS:
            yield seed, arm, 20, 2
    for p, e in itertools.product(PCTS, ETAS):
        if (p, e) != (20, 2):
            yield 1, "both", p, e
    for p in (10, 30):
        yield 1, "mean", p, 2
    for e in (1, 4):
        yield 1, "cov", 20, e


def location(base, seed, arm, p, e):
    return (
        base
        / f"s{seed:02}_p{p if arm in ('mean', 'both') else 0}_e{e if arm in ('cov', 'both') else 0}"
        / arm
    )


def run(config):
    seed, arm, p, e = config
    dest = location(args.out, *config).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    env = dict(
        os.environ,
        STUDY_DIR=str(dest),
        STUDY_SEED=str(seed),
        STUDY_PERCENTILE=str(p),
        STUDY_ETA=str(e / 100),
    )
    with (dest / "solver.log").open("w") as log:
        result = subprocess.run(
            [sys.executable, "-u", str(ROOT / "src" / "ablation.py"), arm],
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=False,  # Collect all failures before reporting the batch.
        )
    print(config, result.returncode, flush=True)
    return result.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    with ThreadPoolExecutor(args.jobs) as pool:
        codes = list(pool.map(run, settings()))
    if any(codes):
        raise RuntimeError("Check solver.log files before summarizing")
