"""Independently recompute each strategy's cash flows and all Table 1 cells."""

import json
import sys

from common import R, b, names, np, pd
from ledger_audit import LedgerAudit

p, s, rf, v = b.load_data()
P = p.iloc[1750:-5]
audit = LedgerAudit(p, s, rf, P.index)
rows = []
for i in range(9):
    u = pd.read_csv(R / f"daily{i}.csv", index_col=0, parse_dates=True)
    q = pd.read_csv(R / f"positions{i}.csv.gz", index_col=0, parse_dates=True)
    meta = json.loads((R / f"m{i}.json").read_text())
    account = audit.check(q, u, meta, names[i])
    nav, lev = account.nav, account.leverage
    cost, borrow = account.cost, account.borrow
    annual = audit.annual
    assert len(nav) == 4436
    rows.append(
        [
            names[i],
            account.nav_error,
            account.metric_error,
            (cost / nav).mean() * annual * 100,
            (-borrow / nav).mean() * annual * 100,
            lev.mean(),
            max(lev),
            P.index[np.argmax(lev)],
            P.index[np.argmax(1 - nav / np.maximum.accumulate(nav))],
        ]
    )
A = pd.DataFrame(
    rows,
    columns=[
        "strategy",
        "max_nav_relative_error",
        "max_metric_error",
        "annualized_spread_pct",
        "annualized_short_pct",
        "mean_gross",
        "max_gross",
        "max_gross_date",
        "trough_date",
    ],
)
if "--check" in sys.argv:
    old = pd.read_csv(R / "ledger.csv", parse_dates=["max_gross_date", "trough_date"])
    pd.testing.assert_frame_equal(old, A, atol=1e-8, rtol=1e-8)
else:
    A.to_csv(R / "ledger.csv", index=False)
print(A.round(6).to_string(index=False))
