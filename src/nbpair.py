"""Noise band on QQQ and SPY over the same open days, 2018 to 28 Sep 2023. Description only."""
import numpy as np, pandas as pd, sixrule as s, qday as q
s.SETS["SPY"] = (range(2018, 2024), "2018-01-01", "2023-09-28", "SPY_daily_2007_2026.parquet"); r = {}
for k in ("QQQ", "SPY"):
    M = s.Market(k); g, t, a = s.score(M); r[k] = pd.Series(g[5] - t[5] * s.TRIP, M.u[M.keep]); r[k + "side"] = pd.Series(a[5], M.u[M.keep])
z = pd.concat([r["QQQ"], r["SPY"]], axis=1, join="inner").set_axis(["Q", "S"], axis=1); b = z.cov().iloc[0, 1] / z.S.var(); v = z.Q - b * z.S
for n, y in (("all", z), ("since May 2022", z[z.index >= "2022-05-01"])): print(f"{n}: {len(y)} days | QQQ {y.Q.mean():+.2f} (t {q.t(y.Q):.1f}, sd {y.Q.std():.0f}) | SPY {y.S.mean():+.2f} (t {q.t(y.S):.1f}, sd {y.S.std():.0f}) | correlation of daily results {y.corr().iloc[0,1]:.2f}")
print(f"QQQ beyond {b:.2f} x SPY: {v.mean():+.2f} (t {q.t(v):.1f})"); print("by year", z.groupby(z.index.year).mean().round(1).T.to_dict()); print("correlation of yearly averages", round(z.groupby(z.index.year).mean().corr().iloc[0, 1], 2)); both = (z.Q != 0) & (z.S != 0); print("days both traded", int(both.sum()), "only QQQ", int(((z.Q != 0) & (z.S == 0)).sum()), "only SPY", int(((z.Q == 0) & (z.S != 0)).sum()))