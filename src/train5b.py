"""Plan 004 groundwork, 2007-2024 only: reviewers' fixes. Decide at 3:54:00, enter 3:55 open, exit at the official close."""
import numpy as np, pandas as pd
from features import RAW
import engine as en
u, O, C, P, H, V = en.load("SPY", range(2007, 2025)); w = en.state(P, V)[0]; T = lambda x: x.mean() / x.std(ddof=1) * len(x) ** .5
day = pd.read_parquet(RAW / "polygon" / "SPY_daily_2007_2026.parquet"); day.index = pd.to_datetime(day.index); day = day[day.index <= "2024-12-31"]; off = day.close.reindex(u).values; pc = day.close.shift(1).reindex(u).values; print("official close missing", int(np.isnan(off).sum()))
new = u >= "2022-05-01"; E = {"all": np.ones(len(u), bool), "2007-Apr 2022": ~new, "2010-2024": u.year >= 2010, "since May 2022": new}; f = lambda x: f"{x.mean():+.2f} (t {T(x):+.1f})"; bp = lambda a, b: np.log(b / a) * 1e4
lag, now, yd = np.sign(C[:, 383] - w[:, 383]), np.sign(C[:, 384] - w[:, 384]), np.nan_to_num(np.sign(C[:, 383] / pc - 1)); RO, RC = bp(O[:, 385], off), bp(O[:, 385], C[:, 389])
for k, x in {"NEW: decide 3:54, 3:55 open to official close": lag * RO, "decide 3:54, exit 3:59 close": lag * RC, "decide 3:54, exit 3:59 open": lag * bp(O[:, 385], O[:, 389]), "old: decide 3:55, exit official": now * RO, "decide 3:54, enter 3:56, official": lag * bp(O[:, 386], off), "yesterday side, decide 3:54, official": yd * RO, "always long, official": RO}.items(): print(f"{k:46s}", " | ".join(f"{e} {f(x[m])}" for e, m in E.items()))
r = lag * RO; print("sd", {e: round(r[m].std(), 1) for e, m in E.items()}, "sides changed by the lag %.3f" % (lag != now).mean()); print("by year", pd.Series(r).groupby(u.year).mean().round(2).to_dict())
s = pd.Series(np.abs(RO), u).rolling(20).mean().shift(1).values; k = ~np.isnan(s) & ~np.isnan(pc); z = np.log(C[:, 383] / pc) * 1e4 / s; y = RO / s
for e, m in E.items(): q = k & m; print(f"scaled by recent size, {e}: rule t {T((r / s)[q]):+.1f}; slope on day's move corr {np.corrcoef(z[q], y[q])[0,1]:+.3f} (t {np.corrcoef(z[q], y[q])[0,1]*q.sum()**.5:+.1f}); when VWAP and yesterday disagree ({(lag*yd<0)[q].mean():.2f} of days) VWAP side earns {f((lag*RO)[q & (lag*yd<0)])}")
g = np.abs(bp(w[:, 383], C[:, 383])); c = pd.qcut(g, 5, labels=False); print("by gap fifth", [round(r[c == i].mean(), 2) for i in range(5)], "since May 2022", [round(r[(c == i) & new].mean(), 2) for i in range(5)])
W = {st: np.sign(C[:, st - 2] - w[:, st - 2]) * bp(O[:, st], O[:, st + 5] if st < 385 else off) for st in range(30, 390, 5)}
for e, m in E.items(): t = pd.Series({k: T(x[m]) for k, x in W.items()}).sort_values(ascending=False); print("window rank,", e, list(t.index).index(385) + 1, "top 4", t.head(4).round(1).to_dict())
miss = 0; import pyarrow