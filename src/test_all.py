"""Checks before locking. Prints no predictor-outcome relationship from real data."""
import numpy as np, pandas as pd
import features as ft, core
assert abs(ft.er(np.array([[0, 10, 2, 8.]]))[0] - 8 / 24) < 1e-12 and ft.er(np.array([[0, 1, 2, 3.]]))[0] == 1
days, g = ft.grids(); inp = ft.inputs(); f, W, keep = ft.build(days, g, *inp)
assert days.max() < pd.Timestamp("2025-01-01") and days.is_monotonic_increasing and days.is_unique
print("days", len(days), "usable", int(keep.sum()), "first", days[keep][0].date(), "last", days[keep][-1].date(), "| usable per year", pd.Series(keep, days).groupby(days.year).sum().to_dict())
v = np.nanmean(g["volume"], 0); print("bar stamps: mean volume 9:29 %.0f, 9:30 %.0f, 15:59 %.0f, 16:00 (closing auction) col excluded" % (v[ft.col(9, 29)], v[ft.col(9, 30)], v[ft.col(15, 59)]))
dl = pd.read_parquet(ft.RAW / "polygon" / "SPY_daily_2007_2026.parquet")["close"].reindex(days); q = (ft.ffill(g["close"])[:, 719] / dl.values - 1)[keep]; print("15:59 bar vs official close: median gap %.2f bp, 99th pct %.1f bp" % (np.median(np.abs(q)) * 1e4, np.quantile(np.abs(q), .99) * 1e4))
print(f.loc[keep, ft.R2 + ["ER1", "ER5"]].describe().loc[["mean", "std", "min", "max"]].round(3).to_string())
# leakage: wreck everything after the cut-off on day j and all later days; predictors up to day j must not move
rng = np.random.default_rng(3)
for j in rng.choice(np.where(keep)[0][100:-5], 6, replace=False):
    for cut, names in ((ft.col(9, 25), ft.R1), (ft.col(14, 55), ft.R2)):
        h = {k: a.copy() for k, a in g.items()}; bad = rng.uniform(.5, 2, h["close"].shape)
        for k in h: h[k][j, cut:] *= bad[j, cut:]; h[k][j + 1:] *= bad[j + 1:]
        vx = inp[0].copy(); vx[vx.index >= days[j]] *= 3
        z, _, _ = ft.build(days, h, vx, *inp[1:]); assert np.allclose(z[names].values[:j + 1], f[names].values[:j + 1], equal_nan=True), (j, names)
print("leakage tests passed: 6 random days x 2 cut-offs")
# synthetic: no link -> p uniform and few false passes; planted link -> found
yr = np.asarray(days.year)[keep]; n = len(yr); ps, hit = [], 0
for s in range(120):
    r = np.random.default_rng(s); X = r.normal(size=(n, 9)); slow = np.cumsum(r.normal(size=n)) * .002; y = .15 + slow + r.gamma(2, .05, n)
    real = core.score(X, y[:, None], yr); fake = core.score(X, core.shifts(y, 200, r), yr); ps.append(core.pval(real["skill"][0], fake["skill"]))
ps = np.array(ps); print("no link: share of p<=.05 %.3f, p<=.10 %.3f (want about .05, .10)" % (np.mean(ps <= .05), np.mean(ps <= .10)))
for rho in (.05, .10):
    ok = 0
    for s in range(40):
        r = np.random.default_rng(500 + s); X = r.normal(size=(n, 9)); y = .15 + .1 * (rho * X[:, 0] + np.sqrt(1 - rho**2) * r.normal(size=n)); a = core.score(X, y[:, None], yr); b = core.score(X, core.shifts(y, 200, r), yr); ok += core.pval(a["skill"][0], b["skill"]) <= .0125 and a["skill"][0] > 0
    print(f"planted correlation {rho}: rule 1 finds it {ok}/40 times")
print("ALL CHECKS PASSED")