"""Plan 004, final code. python last5.py train | lock | run     (data folder can be overridden with the DATA variable)"""
import sys, os, json, hashlib, datetime
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parent.parent; RES = ROOT / "results"
DATA = Path(os.environ.get("DATA", ROOT.parent / "intraday-momentum" / "data" / "raw" / "polygon"))
MAN, OPENED, OUT = ROOT / "MANIFEST_004.json", RES / "last5_OPENED.txt", RES / "last5_oos.json"
FIRST, LAST = pd.Timestamp("2025-01-02"), pd.Timestamp("2026-08-14"); HALF = pd.to_datetime(["2025-07-03", "2025-11-28", "2025-12-24"]); TRAIN_EDGE = 1.13; B = 100_000
bp = lambda a, b: np.log(b / a) * 1e4
t = lambda v: float(np.mean(v) / np.std(v, ddof=1) * len(v) ** .5)

def stop(why): print("INVALID:", why); (RES / "last5_invalid.txt").write_text(why); raise SystemExit("INVALID")

def grid(years):
    """Column 0 = the 9:30 bar ... 389 = the 3:59 bar. Bars are stamped at their start; times are New York."""
    U, G = [], []
    for y in years:
        d = pd.read_parquet(DATA / f"SPY_1min_{y}.parquet").sort_index()
        if d.index.duplicated().any(): stop(f"duplicated bars in {y}")
        n = d.index.tz_convert("America/New_York"); c = np.asarray(n.hour * 60 + n.minute - 570); k = (c >= 0) & (c < 390); d, n, c = d[k], n[k], c[k]
        dy = pd.DatetimeIndex(n.tz_localize(None).normalize()); u = dy.unique(); r = u.get_indexer(dy); a = np.full((4, len(u), 390), np.nan)
        for j, f in enumerate(("open", "close", "vwap", "volume")): a[j][r, c] = d[f].to_numpy(float)
        U.append(u); G.append(a)
    return pd.DatetimeIndex(np.concatenate(U)), np.concatenate(G, 1)

def table(u, a, daily, div):
    if not u.isin(daily.index).all(): stop(f"minute-file days missing from the daily file or outside the plan: {[str(z.date()) for z in u[~u.isin(daily.index)]][:5]}")
    have = ~np.isnan(a[:2]).any(0); off = daily.reindex(u).to_numpy(float); full = (have.sum(1) >= 370) & ~u.isin(HALF); late = have[:, 383:390].all(1); ok = full & late & ~np.isnan(off)
    note = {"days_in_minute_files": len(u), "short_days": int((~full).sum()), "missing_late_bars": int((full & ~late).sum()), "missing_official_close": int((full & np.isnan(off)).sum()), "usable": int(ok.sum())}
    C = pd.DataFrame(a[1]).ffill(axis=1).to_numpy(); O = np.where(np.isnan(a[0]), np.c_[C[:, :1], C[:, :-1]], a[0]); P = np.where(np.isnan(a[2]), C, a[2]); V = np.nan_to_num(a[3]); P0 = np.nan_to_num(P)
    w = np.cumsum(P0 * V, 1) / np.maximum(np.cumsum(V, 1), 1e-9); pc = daily.shift(1).reindex(u).to_numpy(float); dv = div.reindex(u).fillna(0).to_numpy(float)
    x = pd.DataFrame(index=u); x["price"], x["vwap"], x["entry"], x["exit"] = C[:, 383], w[:, 383], O[:, 385], off
    x["side"] = np.where((x.price - x.vwap).abs() < 1e-9, 0., np.sign(x.price - x.vwap)); x["R"] = bp(x.entry, x.exit); x["r"] = x.side * x.R; x["cost"] = np.where(x.side != 0, .01 / x.entry * 1e4 + .21, 0.); x["gap"] = np.abs(bp(x.vwap, x.price)); x["day"] = bp(pc, C[:, 383] + dv)
    x["f_original"] = np.sign(C[:, 384] - w[:, 384]) * bp(O[:, 385], C[:, 389]); x["f_exit359"] = x.side * bp(O[:, 385], O[:, 389]); x["f_enter356"] = x.side * bp(O[:, 386], off)
    W = pd.DataFrame({s: np.sign(C[:, s - 2] - w[:, s - 2]) * bp(O[:, s], O[:, s + 5] if s < 385 else off) for s in range(30, 390, 5)}, index=u); x, W = x[ok], W[ok]
    s = x.R.abs().rolling(20).mean().shift(1); x["z_day"], x["z_R"] = x.day / s, x.R / s; return x, W, note

def coin(stat_abs, m, g, block=1):
    n = len(stat_abs); hits = 0
    for _ in range(B // 1000): f = np.repeat(g.integers(0, 2, (1000, -(-n // block))) * 2 - 1, block, axis=1)[:, :n]; hits += int((f @ stat_abs / n >= m - 1e-12).sum())
    return (1 + hits) / (B + 1)
def wrong_day(a, b):
    """Every circular slide of a against b; statistic = mean(a x b)."""
    n = len(a); m = float(a @ b / n); return m, (1 + sum(float(np.roll(a, k) @ b / n) >= m - 1e-12 for k in range(1, n))) / n

def report(x, W, tag):
    r, R, side = x.r.to_numpy(), x.R.to_numpy(), x.side.to_numpy(); assert np.isfinite(r).all() and np.isfinite(R).all(); g = np.random.default_rng(20261229); n = len(r); m = float(r.mean()); se = float(r.std(ddof=1) / n**.5)
    pc, (_, pw) = coin(np.abs(r), m, g), wrong_day(side, R); up = m + 1.645 * se; net = float((x.r - x.cost).mean()); v = "PASS" if pc <= .05 and pw <= .05 else "FAIL" if up < TRAIN_EDGE else "INCONCLUSIVE"
    if v == "PASS": v += ", tradable as specified" if net > 0 else ", not tradable"
    res = {"sample": f"{tag} {x.index[0].date()} to {x.index[-1].date()}", "days": n, "mean_bp": m, "se": se, "t": t(r), "p_coin": pc, "p_wrong_day": pw, "upper95": up, "net_bp": net, "VERDICT_Q1": v}
    q = x.dropna(subset=["z_day", "z_R"]); a, b = ((z - z.mean()) / z.std(ddof=0) for z in (q.z_day.to_numpy(), q.z_R.to_numpy())); c, pw2 = wrong_day(a, b)
    ab, hits, y = np.abs(q.z_R.to_numpy()), 0, q.z_day.to_numpy()
    for _ in range(B // 1000): z = ab * (g.integers(0, 2, (1000, len(q))) * 2 - 1); z = (z - z.mean(1, keepdims=True)) / z.std(1, keepdims=True); hits += int((z @ a / len(q) >= c - 1e-12).sum())
    res |= {"q2_days": len(q), "q2_corr": c, "q2_p_coin": (1 + hits) / (B + 1), "q2_p_wrong_day": pw2, "ANSWER_Q2": "YES" if (1 + hits) / (B + 1) <= .05 and pw2 <= .05 else "NOT SHOWN"}
    tw = W.apply(lambda z: t(z.to_numpy())); s = np.sort(r); f5 = pd.qcut(x.gap.rank(method="first"), 5, labels=False); ap = (x.index.year == 2025) & (x.index.month == 4)
    res["reported_only"] = {"rank_of_72": int((tw > tw[385]).sum()) + 1, "p_block10_coin": coin_block(r, m, g), "mean_without_5_best_5_worst": float(s[5:-5].mean()), "by_year": {str(k): [float(z.mean()), t(z)] for k, z in x.r.groupby(x.index.year)}, "without_april_2025": [float(r[~ap].mean()), t(r[~ap])],
        "longs": [float(r[side > 0].mean()), int((side > 0).sum())], "shorts": [float(r[side < 0].mean()), int((side < 0).sum())], "gap_fifths": [float(z) for z in x.r.groupby(f5).mean()], "win_rate": float((r > 0).mean()), "median": float(np.median(r)), "drift_part": float(side.mean() * R.mean()), **{k: [float(x[k].mean()), t(x[k])] for k in ("f_original", "f_exit359", "f_enter356")}}
    return res
def coin_block(r, m, g, L=10):
    """Flip whole 10-day blocks of actual results."""
    n = len(r); hits = 0
    for _ in range(B // 1000): f = np.repeat(g.integers(0, 2, (1000, -(-n // L))) * 2 - 1, L, axis=1)[:, :n]; hits += int((f @ r / n >= m - 1e-12).sum())
    return (1 + hits) / (B + 1)

def inputs(end):
    d = pd.read_parquet(DATA / "SPY_daily_2007_2026.parquet")["close"].astype(float); d.index = pd.to_datetime(d.index); v = pd.read_parquet(DATA / "SPY_dividends.parquet")["cash_amount"].astype(float); v.index = pd.to_datetime(v.index)
    return d[d.index <= end].sort_index(), v.groupby(level=0).sum()
FILES = lambda: {f.name: f for f in [ROOT / "PLAN_004.md", Path(__file__).resolve()] + [DATA / f for f in ("SPY_1min_2025.parquet", "SPY_1min_2026.parquet", "SPY_daily_2007_2026.parquet", "SPY_dividends.parquet")]}
sha = lambda: {k: hashlib.sha256(f.read_bytes()).hexdigest() for k, f in FILES().items()}

if __name__ == "__main__":
    mode = sys.argv[1]; now = lambda: datetime.datetime.now().isoformat(timespec="seconds")
    if mode == "train":
        x, W, note = table(*grid(range(2007, 2025)), *inputs("2024-12-31")); print(note); x.to_csv(RES / "last5_train_days.csv", float_format="%.10g")
        for tag, k in (("all", x.index >= "2007"), ("since May 2022", x.index >= "2022-05-01")): print(json.dumps(report(x[k], W[k], tag), indent=1))
    elif mode == "lock":
        if MAN.exists(): raise SystemExit("already locked")
        MAN.write_text(json.dumps({"locked": now(), "sha256": sha()}, indent=1)); print("locked", hashlib.sha256(MAN.read_bytes()).hexdigest())
    elif mode == "run":
        if json.loads(MAN.read_text())["sha256"] != sha(): raise SystemExit("LOCK BROKEN")
        if OPENED.exists() or OUT.exists(): raise SystemExit("already opened once")
        OPENED.write_text(now()); x, W, note = table(*grid((2025, 2026)), *inputs("2026-08-14")); print("data check", note)
        if not 395 <= len(x) <= 409: stop(f"{len(x)} usable days")
        if x.index[0] < FIRST or x.index[-1] > LAST: stop("dates outside the plan")
        if not np.isfinite(x[["side", "R", "r", "cost", "day"]].to_numpy()).all(): stop("non-finite values")
        x.to_csv(RES / "last5_oos_days.csv", float_format="%.10g"); res = report(x, W, "OUT OF SAMPLE"); OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
