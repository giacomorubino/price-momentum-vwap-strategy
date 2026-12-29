"""Minute grids -> predictors and outcomes. Column c of a grid = the bar starting c minutes after 4:00am New York; its close is the price at minute c+1."""
import numpy as np, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; RAW = ROOT.parent / "intraday-momentum" / "data" / "raw"
LAST_YEAR = 2024
col = lambda h, m: h * 60 + m - 240            # bar starting at h:m
px = lambda h, m: col(h, m) - 1                # column whose close is the price AT h:m
R1 = ["vix", "econ", "fomc", "gap", "pmvol"]; R2 = R1 + ["cross", "er_sofar", "vol_sofar", "dist"]

def grids():
    out = []
    for y in range(2007, LAST_YEAR + 1):
        d = pd.read_parquet(RAW / "polygon" / f"SPY_1min_{y}.parquet", columns=["high", "low", "close", "volume"]); i = d.index.tz_convert("America/New_York")
        c = i.hour * 60 + i.minute - 240; ok = (c >= 0) & (c < 720); d, i, c = d[ok], i[ok], c[ok]; days = pd.DatetimeIndex(i.tz_localize(None).normalize()); u = days.unique(); r = u.get_indexer(days)
        g = {k: np.full((len(u), 720), np.nan) for k in ("high", "low", "close", "volume")}
        for k in g: g[k][r, c] = d[k].values
        out.append((u, g))
    days = pd.DatetimeIndex(np.concatenate([u for u, _ in out])); return days, {k: np.concatenate([g[k] for _, g in out]) for k in out[0][1]}

def ffill(a):
    i = np.where(np.isnan(a), 0, np.arange(a.shape[1])); np.maximum.accumulate(i, axis=1, out=i); return np.take_along_axis(a, i, 1)

def er(P): return np.abs(P[:, -1] - P[:, 0]) / np.maximum(np.abs(np.diff(P, axis=1)).sum(1), 1e-12)

def build(days, g, vix, div, news):
    o, e = col(9, 30), col(16, 0); rth = ~np.isnan(g["close"][:, o:e]); n = rth.sum(1); full = n >= 370; half = ~full
    C, V = ffill(g["close"]), np.nan_to_num(g["volume"]); f = pd.DataFrame(index=days)
    lastrth = np.where(full, C[:, e - 1], C[:, col(12, 59)]); prev = pd.Series(lastrth, days).shift(1)
    D = pd.Series(0.0, days); D.loc[days.intersection(div.index)] = div.reindex(days.intersection(div.index)).values
    trail = lambda s: s.where(full).dropna().rolling(20).mean().shift(1).reindex(days)
    f["vix"] = np.log(vix.reindex(vix.index.union(days)).ffill().shift(1).reindex(days).values)
    f["econ"] = days.isin(news[news.event.isin(["CPI", "JOBS"])].date).astype(float); f["fomc"] = days.isin(news[news.event == "FOMC"].date).astype(float)
    a = ((pd.Series(C[:, px(9, 25)], days) + D) / prev - 1).abs(); f["gap"] = np.log1p(a / trail(a))
    v = pd.Series(V[:, :col(9, 25)].sum(1), days); f["pmvol"] = np.log(v / trail(v))
    tp = (np.nan_to_num(g["high"]) + np.nan_to_num(g["low"]) + np.nan_to_num(g["close"])) / 3; cv = V[:, o:e].cumsum(1); vw = (tp[:, o:e] * V[:, o:e]).cumsum(1) / np.maximum(cv, 1)
    t = np.arange(px(10, 0), px(14, 55) + 1, 5); s = np.sign(C[:, t] - vw[:, t - o]); f["cross"] = np.log1p((s[:, 1:] * s[:, :-1] < 0).sum(1))
    f["er_sofar"] = er(C[:, np.arange(px(9, 35), px(14, 55) + 1, 5)])
    v = pd.Series(V[:, o:col(14, 55)].sum(1), days); f["vol_sofar"] = np.log(v / trail(v))
    a = pd.Series(np.abs(C[:, px(14, 55)] / vw[:, px(14, 55) - o] - 1), days); f["dist"] = np.log1p(a / trail(a))
    W = C[:, px(15, 5):px(15, 55) + 1]; f["ER1"], f["ER5"] = er(W), er(W[:, ::5]); f["ok"] = full & (np.isnan(g["close"][:, px(15, 5):px(15, 55) + 1]).sum(1) <= 2)
    keep = f.ok & f[R2].notna().all(axis=1) & np.isfinite(f[R2]).all(axis=1); return f, W, keep.values

def inputs():
    vix = pd.read_parquet(RAW / "fred" / "VIXCLS.parquet")["value"].astype(float).dropna(); vix.index = pd.to_datetime(vix.index)
    dv = pd.read_parquet(RAW / "polygon" / "SPY_dividends.parquet")["cash_amount"].astype(float); dv.index = pd.to_datetime(dv.index)
    return vix[vix.index <= f"{LAST_YEAR}-12-31"], dv.groupby(level=0).sum(), pd.read_csv(ROOT / "data" / "news.csv", parse_dates=["date"])