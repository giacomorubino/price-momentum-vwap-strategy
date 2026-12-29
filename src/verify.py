"""Independent recomputation, day by day with plain loops. Imports nothing from features.py or core.py. Written after the verdict was locked in."""
import os, math, json, hashlib, numpy as np, pandas as pd
from pathlib import Path
from datetime import time
R = Path(__file__).resolve().parent.parent; RAW = R.parent / "intraday-momentum" / "data" / "raw"
vix = pd.read_parquet(RAW / "fred" / "VIXCLS.parquet")["value"].astype(float).dropna(); dv = pd.read_parquet(RAW / "polygon" / "SPY_dividends.parquet")["cash_amount"].groupby(level=0).sum(); vix.index = pd.to_datetime(vix.index); dv.index = pd.to_datetime(dv.index); news = pd.read_csv(R / "data" / "news.csv")
E = set(news[news.event != "FOMC"].date); Fd = set(news[news.event == "FOMC"].date); rows, prev = [], None
for y in range(2007, 2025):
    d = pd.read_parquet(RAW / "polygon" / f"SPY_1min_{y}.parquet"); d.index = d.index.tz_convert("America/New_York").tz_localize(None)
    for day, g in d.groupby(d.index.normalize()):
        g = g[(g.index.time >= time(4)) & (g.index.time < time(16))]; m = g.index.hour * 60 + g.index.minute; rth = m >= 570; n = int(rth.sum()); full = n >= 370
        at = lambda hh, mm: g.close.values[m < hh * 60 + mm][-1]
        key = day.strftime("%Y-%m-%d"); q = {"day": day, "full": full}
        if full:
            v = vix[vix.index < day]; q["vix"] = math.log(v.iloc[-1]); q["econ"], q["fomc"] = float(key in E), float(key in Fd)
            q["g"] = abs((at(9, 25) + dv.get(day, 0.0)) / prev - 1) if prev else np.nan; q["pv"] = g.volume.values[m < 565].sum()
            s = g[rth]; mm = m[rth]; tp = (s.high + s.low + s.close).values / 3; cv = np.cumsum(s.volume.values); vw = np.cumsum(tp * s.volume.values) / cv; c = s.close.values
            side = [np.sign(c[mm < t][-1] - vw[mm < t][-1]) for t in range(600, 896, 5)]; q["cross"] = math.log1p(sum(a * b < 0 for a, b in zip(side, side[1:])))
            P = [c[mm < t][-1] for t in range(575, 896, 5)]; q["er_sofar"] = abs(P[-1] - P[0]) / sum(abs(b - a) for a, b in zip(P, P[1:])); q["vv"] = s.volume.values[mm < 895].sum(); q["dd"] = abs(c[mm < 895][-1] / vw[mm < 895][-1] - 1)
            for st, nm in ((1, "ER1"), (5, "ER5")):
                P = [c[mm < t][-1] for t in range(905, 956, st)]; z = sum(abs(b - a) for a, b in zip(P, P[1:])); q[nm] = abs(P[-1] - P[0]) / max(z, 1e-12)
            q["okw"] = ((mm >= 904) & (mm < 955)).sum() >= 49
        prev = at(16, 0) if full else at(13, 0); rows.append(q)
f = pd.DataFrame(rows).set_index("day"); f = f[f.full].copy(); tr = lambda s: s.rolling(20).mean().shift(1)
f["gap"], f["dist"] = np.log1p(f.g / tr(f.g)), np.log1p(f.dd / tr(f.dd)); f["pmvol"], f["vol_sofar"] = np.log(f.pv / tr(f.pv)), np.log(f.vv / tr(f.vv))
A, B = ["vix", "econ", "fomc", "gap", "pmvol"], ["cross", "er_sofar", "vol_sofar", "dist"]; f = f[f.okw.astype(bool)].replace([np.inf, -np.inf], np.nan).dropna(subset=A + B); print("days", len(f))
rk = lambda s: s.rank().values
for nm, cols in (("round 1", A), ("round 2", A + B)):
    for t in ("ER1", "ER5"):
        pr = pd.Series(dtype=float); mu = pd.Series(dtype=float)
        for y in range(2012, 2025):
            a, b = f[f.index.year < y], f[f.index.year == y]; w = np.linalg.lstsq(np.c_[np.ones(len(a)), a[cols]].astype(float), a[t].astype(float), rcond=None)[0]; pr = pd.concat([pr, pd.Series(np.c_[np.ones(len(b)), b[cols]].astype(float) @ w, b.index)]); mu = pd.concat([mu, pd.Series(a[t].mean(), b.index)])
        o = f.loc[pr.index, t].astype(float); m60 = f[t].astype(float).rolling(60).mean().shift(1).loc[pr.index]; sse = lambda q: ((o - q) ** 2).sum(); r = [np.corrcoef(rk(pr[pr.index.year == y]), rk(o[o.index.year == y]))[0, 1] for y in range(2012, 2025)]
        print(f"{nm} {t}: skill vs long-run {100*(1-sse(pr)/sse(mu)):+.2f}%, vs 60-day {100*(1-sse(pr)/sse(m60)):+.2f}%, within-year rank corr {np.mean(r):+.3f}, years positive {sum(x > 0 for x in r)}/13")
mf = json.loads((R / "MANIFEST.json").read_text())["sha256"]; print("lock intact:", all(hashlib.sha256((R / k).read_bytes()).hexdigest() == v for k, v in mf.items()))