"""Plan 004 groundwork on 2007-2024 ONLY. One rule: at 3:55 take the side of VWAP, out at 4:00."""
import numpy as np, pandas as pd
from features import RAW
import engine as en
u, O, C, P, H, V = en.load("SPY", range(2007, 2025)); w = en.state(P, V)[0]; px = O[:, 385]; T = lambda x: np.nanmean(x) / np.nanstd(x) * np.sum(~np.isnan(x)) ** .5
day = pd.read_parquet(RAW / "polygon" / "SPY_daily_2007_2026.parquet"); day.index = pd.to_datetime(day.index); day = day[day.index <= "2024-12-31"]; off = day.close.reindex(u).values; pc = day.close.shift(1).reindex(u).values
side = np.sign(C[:, 384] - w[:, 384]); R = np.log(C[:, 389] / O[:, 385]) * 1e4; r = side * R; new = u >= "2022-05-01"; f = lambda x: f"{np.nanmean(x):+.2f} (t {T(x):+.1f})"
print("days", len(u), "long share %.3f" % (side > 0).mean(), "always-long", f(R), "sd of rule %.1f, since May 2022 %.1f" % (r.std(), r[new].std()))
E = {"all": np.ones(len(u), bool), "2007-Apr 2022": ~new, "since May 2022": new, "ex 2008,2020": ~np.isin(u.year, [2008, 2020])}
alt = {"rule: 3:55 open to 3:59 close": r, "enter 1 min later (3:56 open)": side * np.log(C[:, 389] / O[:, 386]) * 1e4, "exit 1 min earlier (3:59 open)": side * np.log(O[:, 389] / O[:, 385]) * 1e4, "exit at official close": side * np.log(off / O[:, 385]) * 1e4,
       "side = day's move from yesterday": np.sign(C[:, 384] / pc - 1) * R, "side = move since open": np.sign(C[:, 384] - O[:, 0]) * R, "side of 3:50-3:55 move": np.sign(C[:, 384] - C[:, 379]) * R, "side of 3:00-3:55 move": np.sign(C[:, 384] - C[:, 329]) * R}
for k, x in alt.items(): print(f"{k:34s}", " | ".join(f"{e} {f(x[m])}" for e, m in E.items()))
cost = .01 / px * 1e4; print("rule net of 1 cent:", {e: f((r - cost)[m]) for e, m in E.items()}); a, b = side > 0, side < 0; print("longs", f(r[a]), "shorts", f(r[b]), "| since May 2022 longs", f(r[a & new]), "shorts", f(r[b & new]))
print("by year", pd.Series(r).groupby(u.year).mean().round(2).to_dict()); print("win rate %.3f, median %.2f, since May 2022 %.3f, %.2f" % ((r > 0).mean(), np.median(r), (r[new] > 0).mean(), np.median(r[new])))
q = pd.qcut(np.abs(np.log(C[:, 384] / w[:, 384])), 5, labels=False); print("by size of gap to VWAP, small to large:", [round(r[q == i].mean(), 2) for i in range(5)], "since May 2022", [round(r[(q == i) & new].mean(), 2) for i in range(5)])
W = {}
for s in range(30, 390, 5):
    sd = np.sign(C[:, s - 1] - w[:, s - 1]); e = O[:, s + 5] if s < 385 else C[:, 389]; W[f"{9+(30+s)//60}:{(30+s)%60:02d}"] = sd * np.log(e / O[:, s]) * 1e4
for e, m in E.items(): t = pd.Series({k: T(x[m]) for k, x in W.items()}).sort_values(ascending=False); print(f"same rule in all 72 five-minute windows, {e}: 3:55 ranks {list(t.index).index('15:55')+1}; top 5 {t.head(5).round(1).to_dict()}, bottom 3 {t.tail(3).round(1).to_dict()}, sd of the other 71 t's {t.drop('15:55').std():.2f}")
d = pd.read_parquet(RAW / "polygon" / "SPY_1min_2024.parquet"); i = d.index.tz_convert("America/New_York"); x = d[(i.hour == 16) & (i.minute == 0)]; k = pd.DatetimeIndex(x.index.tz_convert("America/New_York").tz_localize(None).normalize()); z = pd.DataFrame({"open": x.open.values, "vol": x.volume.values, "off": day.close.reindex(k).values}, k).dropna()
print("2024: 4:00 bar open vs official close, share equal %.2f, median abs gap %.2fbp" % ((np.abs(z.open / z.off - 1) < 1e-6).mean(), np.median(np.abs(z.open / z.off - 1)) * 1e4)); g = np.abs(np.log(C[:, 389] / off)) * 1e4; print("3:59 close vs official close bp, median by year", pd.Series(g).groupby(u.year).median().round(2).to_dict())