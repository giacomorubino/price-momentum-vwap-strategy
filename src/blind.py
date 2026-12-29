"""Blind second implementation of PLAN_004. Usage: python blind.py train|oos OUTDIR   (env DATA = data folder)"""
import datetime as dt, json, math, os, sys
import numpy as np, pandas as pd

DRAWS, SEED, TOL = 100_000, 4, 1e-12
OPEN, DECIDE, ENTRY, CLOSE = 570, 954, 955, 960      # minutes after midnight New York: 9:30, 3:54, 3:55, 4:00


def half_day(d):
    """Exchange 1pm closes since 2007: trading days on 3 July and 24 December, and the day after Thanksgiving."""
    return (d.month, d.day) in ((7, 3), (12, 24)) or (d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29)


def load_daily(data, last_year):
    c = pd.read_parquet(f"{data}/SPY_daily_2007_2026.parquet", columns=["close"])["close"].sort_index()
    c = c[c.index.year <= last_year].dropna()
    dates = [t.date() for t in c.index]
    close = dict(zip(dates, c.to_numpy(float)))
    prev = dict(zip(dates[1:], c.to_numpy(float)[:-1]))         # previous trading day, half days included
    dv = pd.read_parquet(f"{data}/SPY_dividends.parquet")["cash_amount"]
    div = {}
    for t, x in dv.items():
        k = pd.Timestamp(t).date()
        div[k] = div.get(k, 0.0) + float(x)
    return close, prev, div


def read_days(data, years):
    close, prev, div = load_daily(data, years[-1])
    rows, info = [], {"duplicated_bars": 0, "half_days_that_pass_the_bar_rules": 0}
    for y in years:
        f = pd.read_parquet(f"{data}/SPY_1min_{y}.parquet", columns=["open", "close", "volume", "vwap"]).sort_index()
        info["duplicated_bars"] += int(f.index.duplicated().sum())
        ny = f.index.tz_convert("America/New_York")
        minute = np.asarray(ny.hour * 60 + ny.minute)
        keep = (minute >= OPEN) & (minute < CLOSE)
        minute, date = minute[keep], np.asarray(ny.date)[keep]
        o, c, v, w = (f[k].to_numpy(float)[keep] for k in ("open", "close", "volume", "vwap"))
        cuts = np.r_[0, np.flatnonzero(date[1:] != date[:-1]) + 1, len(date)]
        for i, j in zip(cuts[:-1], cuts[1:]):
            d, m = date[i], minute[i:j]
            late = set(m[m >= DECIDE - 1].tolist())
            if len(set(m.tolist())) < 370 or len(late) < 7 or d not in close:
                continue
            if half_day(d):
                info["half_days_that_pass_the_bar_rules"] += 1
                continue
            b = m < DECIDE
            vwap = (w[i:j][b] * v[i:j][b]).sum() / v[i:j][b].sum()
            price = c[i:j][m == DECIDE - 1][0]
            entry = o[i:j][m == ENTRY][0]
            day_move = float(np.log((price + div.get(d, 0.0)) / prev[d])) if d in prev else math.nan
            rows.append((d, np.sign(price - vwap), entry, close[d], day_move))
    return pd.DataFrame(rows, columns=["date", "side", "entry", "exit", "day_move"]), info


def coin_flips(n):
    """Yield blocks of random +1/-1 rows, DRAWS rows in all."""
    rng = np.random.default_rng(SEED)
    for k in range(0, DRAWS, 2000):
        yield rng.integers(0, 2, (min(2000, DRAWS - k), n), dtype=np.int8).astype(np.float32) * 2 - 1


def question1(d):
    side, move, r = d.side.to_numpy(), d.move.to_numpy(), d.r.to_numpy()
    n, mean = len(r), r.mean()
    se = r.std(ddof=1) / math.sqrt(n)
    size = np.abs(r).astype(np.float32)
    # float32 is used only for the draws, so allow a tiny tolerance on ties
    hits = sum(int((s @ size / n >= mean - 1e-6).sum()) for s in coin_flips(n))
    p_flip = hits / DRAWS
    slides = [np.roll(side, k) @ move / n for k in range(1, n)]
    p_shift = (1 + sum(x >= mean - TOL for x in slides)) / n
    cost = np.where(side != 0, 0.01 / d.entry.to_numpy() * 1e4 + 0.21, 0.0)
    net, upper = (r - cost).mean(), mean + 1.645 * se
    if p_flip <= 0.05 and p_shift <= 0.05:
        verdict = "PASS, tradable as specified" if net > 0 else "PASS, not tradable"
    else:
        verdict = "FAIL" if upper < 1.13 else "INCONCLUSIVE"
    return {"usable_days": n, "mean_r": mean, "standard_error": se, "p_coin_flip": p_flip, "p_wrong_day": p_shift,
            "upper_bound_1.645": upper, "mean_after_costs": net, "verdict": verdict}


def question2(d):
    d = d[np.isfinite(d.x) & np.isfinite(d.y)]
    n = len(d)
    if n < 3:
        return {"q2_days": n}
    y = d.y.to_numpy()
    x = d.x.to_numpy() - d.x.mean()
    sx, yc = math.sqrt(x @ x), y - y.mean()
    sy = math.sqrt(yc @ yc)
    corr = x @ yc / (sx * sy)
    hits = 0
    both = np.c_[x * y, y].astype(np.float32)
    for s in coin_flips(n):                           # flip the sign of the closing move, recompute the correlation
        t = (s @ both).astype(float)
        hits += int((t[:, 0] / (sx * np.sqrt(y @ y - t[:, 1] ** 2 / n)) >= corr - 1e-7).sum())
    slides = [np.roll(x, k) @ yc / (sx * sy) for k in range(1, n)]
    return {"q2_days": n, "q2_correlation": corr, "q2_p_coin_flip": hits / DRAWS,
            "q2_p_wrong_day": (1 + sum(c >= corr - TOL for c in slides)) / n}


def invalid(reason, info):
    print(json.dumps({"verdict": "INVALID", "reason": reason, **info}, indent=1))
    sys.exit(1)


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("train", "oos"):
        sys.exit(__doc__)
    mode, out = sys.argv[1:]
    d, info = read_days(os.environ["DATA"], list(range(2007, 2025)) if mode == "train" else [2025, 2026])
    if info["duplicated_bars"]:
        invalid("duplicated bars", info)
    if mode == "oos":                                 # these two limits only make sense for the test period
        if not 395 <= len(d) <= 409:
            invalid(f"{len(d)} usable days", info)
        if d.date.min() < dt.date(2025, 1, 2) or d.date.max() > dt.date(2026, 8, 14):
            invalid("day outside the period", info)
    d["move"] = np.log(d.exit / d.entry) * 1e4
    d["r"] = d.side * d.move
    if not np.isfinite(d.r).all():
        invalid("return not finite", info)
    scale = d.move.abs().rolling(20).mean().shift(1)  # previous 20 usable days, today excluded
    d["x"], d["y"] = d.day_move * 1e4 / scale, d.move / scale
    os.makedirs(out, exist_ok=True)
    c = d[["date", "side", "entry", "exit", "r"]].copy()
    c["side"] = c.side.astype(int)
    c.to_csv(f"{out}/blind_{mode}_days.csv", index=False, float_format="%.10g")
    parts = {"all_days": d}
    if mode == "train":
        parts["from_2022_05_01"] = d[d.date >= dt.date(2022, 5, 1)]
    res = {k: {**question1(p), **question2(p)} for k, p in parts.items()}
    print(json.dumps({"mode": mode, **info, **res}, indent=1, default=float))


if __name__ == "__main__":
    main()
