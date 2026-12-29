"""Exploratory, open years only (2007-2024): minute-by-minute VWAP flips, 9:31-4:00, always in the market. No 2025-26 file is opened."""
import numpy as np, pandas as pd
import engine as en
T = lambda x: x.mean() / x.std() * len(x) ** .5; f = lambda x: f"{x.mean():+.2f} (t {T(x):+.1f})"
def go(sym, years, end=None):
    u, O, C, P, H, V = en.load(sym, years)
    if end: k = u <= end; u, O, C, P, V = u[k], O[k], C[k], P[k], V[k]
    w = en.state(P, V)[0]; pos = en.flips(C[:, :-1], w[:, :-1]); step = np.diff(np.log(np.c_[O[:, 1:], C[:, -1:]]), axis=1) * 1e4; x = pos * step; r = x.sum(1)
    n = np.abs(np.diff(np.c_[np.zeros(len(u)), pos, np.zeros(len(u))], axis=1)); cost = n.sum(1) / 2 * .01 / O[:, 0] * 1e4; new = u >= "2022-05-01"
    print(f"\n=== {sym} whole day, {u[0].date()} to {u[-1].date()}, {len(u)} days, round trips a day {n.sum(1).mean()/2:.1f}")
    for t, m in (("all", np.ones(len(u), bool)), ("2007-Apr 2022", ~new), ("since May 2022", new), ("ex 2008, 2020", ~np.isin(u.year, [2008, 2020]))): print(f"{t:16s} FOLLOW gross {f(r[m])} | after 1 cent {f((r-cost)[m])} | FADE after 1 cent {f((-r-cost)[m])} | days won {100*(r[m]>0).mean():.1f}% | cost {cost[m].mean():.2f}bp")
    e = [0, 29, 89, 149, 209, 269, 329, 384, 389]; lab = ["9:31-10", "10-11", "11-12", "12-1", "1-2", "2-3", "3-3:55", "3:55-4"]
    for t, m in (("all", np.ones(len(u), bool)), ("since May 2022", new)): print(f"gross by part of day, {t}:", {l: f(x[m][:, a:b].sum(1)) for l, a, b in zip(lab, e[:-1], e[1:])})
    print("gross by year", pd.Series(r).groupby(u.year).mean().round(1).to_dict()); c = np.sort(r)[::-1]; print("best 1%% of days give %.0f%% of gross profit" % (100 * c[:len(c) // 100].sum() / c.sum()))
go("SPY", range(2007, 2025)); go("QQQ", range(2018, 2024), "2023-09-28")