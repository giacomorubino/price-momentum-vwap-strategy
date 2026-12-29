"""Blind second implementation of plan 005, written from the plan text only.
Usage: python qblind.py OUT.csv START END FILE1.parquet FILE2.parquet ..."""
import math, sys
from datetime import date

import pandas as pd

HALF_DAYS = set("""2018-07-03 2018-11-23 2018-12-24 2019-07-03 2019-11-29 2019-12-24 2020-11-27 2020-12-24
2021-11-26 2022-11-25 2023-07-03
2023-11-24 2024-07-03 2024-11-29 2024-12-24 2025-07-03 2025-11-28 2025-12-24 2026-11-27 2026-12-24""".split())
N = 390            # bar 0 = 9:30, bar 389 = 15:59 New York
MIN_BARS = 380
TIE = 1e-9         # absolute, in dollars


def load(files, start, end):
    """Return {date string: {bar number: (open, high, low, close, volume, vwap)}}, regular hours only."""
    days = {}
    for f in files:
        df = pd.read_parquet(f, columns=["open", "high", "low", "close", "volume", "vwap"])
        if df.index.tz is None:
            raise SystemExit("index has no time zone: " + f)
        df = df.dropna(subset=["open", "high", "low", "close", "volume"])
        local = df.index.tz_convert("America/New_York")
        for t, row in zip(local, df.itertuples(index=False, name=None)):
            bar = t.hour * 60 + t.minute - (9 * 60 + 30)
            if bar < 0 or bar >= N or not (start <= t.date() <= end):
                continue
            bars = days.setdefault(t.date().isoformat(), {})
            if bar in bars:
                raise SystemExit("duplicated bar: " + str(t))
            bars[bar] = tuple(float(x) for x in row)
    return days


def usable(day, bars):
    return day not in HALF_DAYS and len(bars) >= MIN_BARS and 0 in bars and N - 1 in bars


def run_day(bars):
    # Fill gaps: a missing bar is flat at the previous close with zero volume.
    full = []
    for k in range(N):
        if k in bars:
            o, h, l, c, v, avg = bars[k]
            if math.isnan(avg) or avg <= 0:   # no average price reported: use the bar's close
                avg = c
            avg = min(max(avg, l), h)         # plan revision: average kept inside the bar's own low and high
        else:
            o, h, l, c, v, avg = [full[k - 1][3]] * 4 + [0.0, full[k - 1][3]]
        full.append((o, h, l, c, v, avg))

    # Side decided when bar k finishes, k = 0..388.
    sides, side, sum_pv, sum_v = [], 0, 0.0, 0.0
    for k in range(N - 1):
        o, h, l, c, v, avg = full[k]
        sum_pv += (h + l + c) / 3 * v
        sum_v += v
        if sum_v > 0:
            diff = c - sum_pv / sum_v
            if diff > TIE:
                side = 1
            elif diff < -TIE:
                side = -1
        sides.append(side)

    # Side k is held from the fill in bar k+1 to the fill in bar k+2; the last ends at the final close.
    last_close, r, r_avg, changes, held = full[N - 1][3], 0.0, 0.0, 0, 0
    for k in range(N - 1):
        next_open, next_avg = (last_close,) * 2 if k == N - 2 else (full[k + 2][0], full[k + 2][5])
        r += sides[k] * math.log(next_open / full[k + 1][0]) * 10000
        r_avg += sides[k] * math.log(next_avg / full[k + 1][5]) * 10000
        changes += abs(sides[k] - held)
        held = sides[k]
    changes += abs(held)                       # final exit
    return r, changes / 2, r_avg


def main():
    out, start, end, files = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    days = load(files, date.fromisoformat(start), date.fromisoformat(end))
    rows = [(d, *run_day(days[d])) for d in sorted(days) if usable(d, days[d])]
    pd.DataFrame(rows, columns=["date", "r", "round_trips", "r_avg"]).to_csv(out, index=False)
    print(len(rows))


if __name__ == "__main__":
    main()
