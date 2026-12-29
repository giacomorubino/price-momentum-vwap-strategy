"""Open years only: is the drift from the next open to that minute's average price real, or a print quirk? Plus the official-price check."""
import numpy as np, pandas as pd
from qday import *
lo = pd.Timestamp("2018-01-01"); Q, S = (Days(*grid(s, range(2018, 2024), lo, OPEN_END)) for s in ("QQQ", "SPY")); both = Q.u.intersection(S.u)
def get(D): k = D.u.isin(both); return D.pos(D.C, D.T)[k], D.O[k], D.C[k], D.P[k]
q, O, C, P = get(Q); s, O2, C2, P2 = get(S); cr = lambda z: np.c_[np.zeros(len(z), bool), np.diff(z, axis=1) != 0]; cq, cs = cr(q), cr(s); d = lambda O, P: np.log(P[:, 1:] / O[:, 1:]) * 1e4
def say(name, x, m): n = m.sum(1); y = np.where(m, x, 0).sum(1); k = y.sum() / n.sum(); e = np.sqrt(((y - k * n) ** 2).sum()) / n.sum(); print(f"{name:58s} {k:+.3f}bp (t {k/e:+.1f}), {n.sum()} cases")
dq, ds = d(O, P), d(O2, P2); say("QQQ drift at QQQ crosses", q * dq, cq); say("SPY drift at QQQ-only crosses, QQQ's direction", q * ds, cq & ~cs); say("QQQ drift at SPY-only crosses, SPY's direction", s * dq, cs & ~cq)
mv = np.log(C[:, :-1] / O[:, :-1]) * 1e4; tod = np.arange(389) // 30; big = np.zeros(mv.shape, int); a = np.abs(mv)
for y in np.unique(both.year):
    for b in np.unique(tod): j = np.ix_(both.year == y, tod == b); big[j] = np.searchsorted(np.quantile(a[j], np.arange(.1, 1, .1)), a[j])
cell = (both.year.to_numpy()[:, None] - 2018) * 10000 + tod[None, :] * 100 + big; way = np.sign(mv) * dq; base = np.full(cell.max() + 1, np.nan); non = ~cq
sm = np.bincount(cell[non], way[non], len(base)); ct = np.bincount(cell[non], minlength=len(base)); base = np.where(ct > 0, sm / np.maximum(ct, 1), 0); say("Placebo: matched minutes with no cross, bar's direction", base[cell], cq); say("QQQ drift at crosses beyond the placebo", q * dq - base[cell], cq)
cents = q * (P[:, 1:] - O[:, 1:]) * 100
for y in np.unique(both.year): k = both.year == y; print(y, f"cents {cents[k][cq[k]].mean():+.2f}  bp {(q*dq)[k][cq[k]].mean():+.3f}")
for sym, D in (("QQQ", Q),):
    f = pd.read_parquet(DATA / "QQQ_daily_2018_2023.parquet"); f.index = pd.to_datetime(f.index); f = f.reindex(D.u); x, y = np.abs(np.log(D.O[:, 0] / f.open)) * 1e4, np.abs(np.log(D.C[:, -1] / f.close)) * 1e4; print("official-price check, open years: first open worst", np.sort(x)[-5:].round(2), "bp; last close worst", np.sort(y)[-5:].round(2), "bp; missing", int(f.close.isna().sum()))