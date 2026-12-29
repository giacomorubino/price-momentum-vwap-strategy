"""Open years only: how much of the profit depends on the fill price. Every fill below is at or after the decision."""
import numpy as np, pandas as pd
from qday import *
lo = pd.Timestamp("2018-01-01")
for sym in ("QQQ", "SPY"):
    u, a = grid(sym, range(2018, 2024), lo, OPEN_END); D = Days(u, a); pos = D.pos(D.C, D.T); n = len(pos); k22 = D.u >= "2022-05-01"
    def pnl(px, end=D.C[:, -1:]):
        """px[:, j] = fill price for a decision after bar j (j = 0..388); final exit at the last close."""
        return (pos * np.diff(np.log(np.c_[px, end]), axis=1) * 1e4).sum(1)
    H, L = (np.where(np.isnan(z), D.C, z) for z in (a[1][np.isin(u, D.u)], a[2][np.isin(u, D.u)])); chg = np.c_[np.ones(n, bool), np.diff(pos, axis=1) != 0]
    F = {"next open (paper)": D.O[:, 1:], "next bar average price": D.P[:, 1:], "next bar mid of high-low": ((H + L) / 2)[:, 1:], "next bar close": D.C[:, 1:], "signal close (impossible)": D.C[:, :-1]}
    print(f"\n{sym} {D.u[0].date()} to {D.u[-1].date()}, {n} days")
    for name, px in F.items(): r = pnl(px); print(f"  fill at {name:26s} all {r.mean():+6.2f} (t {t(r):+.1f})   since May 2022 {r[k22].mean():+6.2f} (t {t(r[k22]):+.1f})")
    m = D.step[:, 1:] * 1e4; since = np.arange(389) - np.maximum.accumulate(np.where(chg, np.arange(389), 0), 1); x = pos * m
    for lab, q in (("minute 1 after a cross", since == 0), ("minute 2", since == 1), ("minutes 3-5", (since > 1) & (since < 5)), ("minutes 6-30", (since >= 5) & (since < 30)), ("later", since >= 30)): z = np.where(q, x, 0).sum(1); print(f"  profit from {lab:24s} {z.mean():+6.2f} (t {t(z):+.1f}), {q.sum(1).mean():.0f} minutes a day")
    gap = np.log(D.O[:, 1:] / D.C[:, :-1]) * 1e4; j = chg & (np.arange(389) > 0); print(f"  at a cross: signal close to next open moves {(pos*gap)[j].mean():+.3f}bp our way, next open to that bar's average price {(pos*np.log(D.P[:,1:]/D.O[:,1:])*1e4)[j].mean():+.3f}bp our way (1 cent = {.01/D.O[:,0].mean()*1e4:.2f}bp)")
    old = ~k22; print("  by year at next bar average:", pd.Series(pnl(D.P[:, 1:])).groupby(D.u.year).mean().round(1).to_dict())