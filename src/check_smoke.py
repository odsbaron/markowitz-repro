"""Validate the short backtests, including post-trade accounting."""

import json

from common import ROOT, b, pd
from ledger_audit import LedgerAudit, signal_digest

p, spreads, rf, _ = b.load_data()
sample = p.tail(1800).iloc[1250:]
audit = LedgerAudit(p, spreads, rf, sample.index[500:-5])
expected_signal = signal_digest(sample, 1)
for arm in ("none", "mean", "cov", "both"):
    folder = ROOT / "extension" / arm
    run = json.loads((folder / "m0.json").read_text())
    if run["status"] != {"optimal": 45}:
        raise ValueError(f"{arm}: expected 45 optimal solves")
    if (folder / "signal.sha256").read_text() != expected_signal:
        raise ValueError(f"{arm}: unexpected smoke signal")
    q = pd.read_csv(folder / "positions0.csv.gz", index_col=0, parse_dates=True)
    u = pd.read_csv(folder / "daily0.csv", index_col=0, parse_dates=True)
    if q.shape != (45, 74):
        raise ValueError(f"{arm}: incorrect smoke panel size")
    audit.check(q, u, run, arm)
print("Smoke test passed: four arms, 180 optimal solves, NAV reconciled.")
