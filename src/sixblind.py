"""Six VWAP rules, written from PLAN_006.md and PLAN_005.md only.
python sixblind.py OUT.csv START END DAILY.parquet VIX.csv FILE1.parquet FILE2.parquet ...
"""
import csv
import datetime as dt
import math
import sys

import numpy as np
import pandas as pd

BARS = 390                               # bar 0 = 9:30, bar 389 = 3:59
WARMUP = 14                              # previous usable days behind every average
TIE = 1e-9                               # dollars, plan 005
HALF_HOURS = set(range(29, 360, 30))     # 10:00 = close of bar 29 ... 15:30 = close of bar 359


def half_days():
    """Early closes 2007-2026: 3 July, 24 December, and the day after Thanksgiving."""
    days = {f"{y}-07-03" for y in (2007, 2008, 2012, 2013, 2014, 2017, 2018, 2019, 2023, 2024, 2025)}
    days |= {f"{y}-12-24" for y in (2007, 2008, 2009, 2012, 2013, 2014, 2015, 2018, 2019, 2020, 2024, 2025, 2026)}
    for y in range(2007, 2027):
        first = dt.date(y, 11, 1)
        thanksgiving = first + dt.timedelta(days=(3 - first.weekday()) % 7 + 21)
        days.add((thanksgiving + dt.timedelta(days=1)).isoformat())
    return days


def fill_day(rows):
    """rows: bar number -> (open, high, low, close, volume, vwap). Returns the plain lists of one day."""
    o, h, l, c, v, fill = [], [], [], [], [], []
    for k in range(BARS):
        if k in rows:
            op, hi, lo, cl, vol, avg = rows[k]
            if math.isnan(avg):          # no vendor average: use the bar's close
                avg = cl
        else:                            # missing bar: previous close everywhere, no volume
            op = hi = lo = cl = avg = c[k - 1]
            vol = 0.0
        o.append(op), h.append(hi), l.append(lo), c.append(cl), v.append(vol)
        fill.append(min(max(avg, lo), hi))
    vwap, move, away = [], [], []
    money = shares = 0.0
    for k in range(BARS):
        money += (h[k] + l[k] + c[k]) / 3 * v[k]
        shares += v[k]
        vwap.append(money / shares if shares > 0 else c[k])
        before = o[0] if k == 0 else c[k - 1]
        move.append(abs(math.log(c[k] / before)))
        away.append(abs(c[k] / o[0] - 1))
    return {"open": o[0], "close": c, "vwap": vwap, "fill": fill, "move": move, "away": away}


def load_days(files, start, end):
    """Usable days start..end inclusive, as a sorted list of (date, day)."""
    parts = [pd.read_parquet(f, columns=["open", "high", "low", "close", "volume", "vwap"]) for f in files]
    df = pd.concat(parts)
    ny = df.index.tz_convert("America/New_York")
    bar = np.asarray(ny.hour) * 60 + np.asarray(ny.minute) - 570
    df = df.assign(bar=bar, date=ny.tz_localize(None).normalize())
    df = df[(df["bar"] >= 0) & (df["bar"] < BARS)]
    df = df[(df["date"] >= pd.Timestamp(start)) & (df["date"] <= pd.Timestamp(end))]
    out, closed_early = [], half_days()
    for stamp, g in df.groupby("date", sort=True):
        date = stamp.strftime("%Y-%m-%d")
        if date in closed_early:
            continue
        values = g[["open", "high", "low", "close", "volume", "vwap"]].to_numpy(dtype=float).tolist()
        rows = dict(zip(g["bar"].tolist(), values))
        if len(rows) != len(values):
            raise SystemExit(f"duplicated bars on {date}")
        if len(rows) < 380 or 0 not in rows or BARS - 1 not in rows:
            continue
        out.append((date, fill_day(rows)))
    return out


def load_daily(path):
    """Sorted list of (date, official close)."""
    d = pd.read_parquet(path)
    index = pd.DatetimeIndex(pd.to_datetime(d.index))
    return sorted(zip(index.strftime("%Y-%m-%d"), d["close"].astype(float)))


def load_vix(path):
    """Sorted list of (date, close) from January 1990; rows without a number are skipped."""
    d = pd.read_csv(path, dtype={"date": str})
    d["vix"] = pd.to_numeric(d["vix"], errors="coerce")
    d = d.dropna(subset=["vix"])
    return sorted((a, float(b)) for a, b in zip(d["date"].str[:10], d["vix"]) if a >= "1990-01-01")


def previous_close(daily, date):
    return [c for d, c in daily if d < date][-1]


def volatile(vix, date):
    """Latest VIX close dated before today strictly above the median up to and including it."""
    past = [v for d, v in vix if d < date]
    return past[-1] > float(np.median(past))


def typical_minute(moves, k):
    """m(k): moves is 14 days x 390 bars; pooled over the bars k-2..k+2 that exist."""
    return float(moves[:, max(0, k - 2):k + 3].mean())


def side(close, vwap):
    if close > vwap + TIE:
        return 1
    if close < vwap - TIE:
        return -1
    return 0


def positions(version, day, m, s, prev_close, is_volatile):
    """Position decided at the close of each bar 0..388."""
    out, pos = [], 0
    for k in range(BARS - 1):
        close, vwap = day["close"][k], day["vwap"][k]
        now = side(close, vwap)
        if version == 1 or (version == 5 and k in HALF_HOURS):
            if now != 0:
                pos = now
        elif version in (2, 3) or (version == 4 and is_volatile):
            gap, buffer = math.log(close / vwap), 4 * m[k]
            if gap >= buffer:
                pos = 1
            elif gap <= -buffer:
                pos = -1
            elif version == 3 and now == -pos:   # strictly across VWAP: stop to flat
                pos = 0
        elif version == 6 and k in HALF_HOURS:
            upper = max(day["open"], prev_close) * (1 + s[k])
            lower = min(day["open"], prev_close) * (1 - s[k])
            if close > upper and now == 1:
                pos = 1
            elif close < lower and now == -1:
                pos = -1
            else:
                pos = 0
        out.append(pos)
    return out


def score(pos, day):
    """Gross bp and round trips. A decision at bar k is filled in bar k+1; exit at the last close."""
    price = day["fill"] + [day["close"][BARS - 1]]
    gross, changes, held = 0.0, 0, 0
    for k in range(BARS - 1):
        gross += pos[k] * math.log(price[k + 2] / price[k + 1])
        changes += abs(pos[k] - held)
        held = pos[k]
    changes += abs(held)
    return gross * 10000, changes / 2


def main(argv):
    out, start, end, daily_path, vix_path, files = argv[0], argv[1], argv[2], argv[3], argv[4], argv[5:]
    daily, vix, days = load_daily(daily_path), load_vix(vix_path), load_days(files, start, end)
    lines = []
    for i in range(WARMUP, len(days)):
        date, day = days[i]
        before = [d for _, d in days[i - WARMUP:i]]
        moves = np.array([d["move"] for d in before])
        m = [typical_minute(moves, k) for k in range(BARS)]
        s = np.array([d["away"] for d in before]).mean(axis=0).tolist()
        c, hot = previous_close(daily, date), volatile(vix, date)
        result = [score(positions(n, day, m, s, c, hot), day) for n in range(1, 7)]
        lines.append([date] + [repr(g) for g, _ in result] + [repr(t) for _, t in result])
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date"] + [f"g{n}" for n in range(1, 7)] + [f"t{n}" for n in range(1, 7)])
        w.writerows(lines)
    print(len(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
