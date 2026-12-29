"""Independent trade-by-trade recomputation of plan 003 flips and bands, plus a post-verdict breakdown. Imports nothing from engine.py."""
import json, hashlib, numpy as np, pandas as pd
from pathlib import Path
from datetime import time
R = Path(__file__).resolve().parent.parent; RAW = R.parent / "intraday-momentum" / "data" / "raw"; rows, trades, prev = [], [], None
for y in range(2007, 2025):
    d = pd.read_parquet(RAW / "polygon" / f"SPY_1min_{y}.parquet"); d.index = d.index.tz_convert("America/New_York").tz_localize(None); d = d[(d.index.time >= time(9, 30)) & (d.index.time < time(16))]
    for day, s in d.groupby(d.index.normalize()):
        m = (s.index.hour * 60 + s.index.minute).values - 570
        if len(s) < 370: prev = s.close.values[-1]; continue
        bar = {int(a): (o, c, p, v) for a, o, c, p, v in zip(m, s.open.values, s.close.values, s.vwap.values, s.volume.values)}; pv = vv = pp = 0.; last = None; side = 0; bs = 0; blk = False; seg = np.zeros(60); band = 0.; n = 0; openpx = None; hold0 = None; sided = None; nb = 0
        for k in range(390):
            o, c, p, v = bar.get(k, (last, last, last, 0.)); p = c if p != p else p
            if k >= 330:                      # decide on information up to minute k-1, trade at this open
                w = pv / vv; sd = max(pp / vv - w * w, 0) ** .5; want = 1 if last > w else -1 if last < w else side
                if k == 330: hold0 = want; sided = 1 if prev is None or last > prev else -1; px = last
                else: seg[k - 331] = side * np.log(o / po) * 1e4; band += bs * np.log(o / po) * 1e4
                if want != side:
                    if side: trades.append((y, side * np.log(o / openpx) * 1e4))
                    n += 1 if side == 0 else 2; side, openpx = want, o
                z = (last - w) / sd; old = bs
                if bs and bs * z >= 0: bs = 0
                elif bs and abs(z) >= 3: bs, blk = 0, True
                if blk and abs(z) < 2: blk = False
                if bs == 0 and not blk and k - 330 <= 50 and 2 <= abs(z) < 3: bs = -1 if z > 0 else 1
                nb += abs(bs - old); po = o
                if k == 330: o3 = o
            pv += p * v; vv += v; pp += p * p * v; last = c
        seg[59] = side * np.log(last / po) * 1e4; band += bs * np.log(last / po) * 1e4; trades.append((y, side * np.log(last / openpx) * 1e4)); rows.append((day, seg.sum(), n + 1, band, nb + abs(bs), hold0 * np.log(last / o3) * 1e4, sided * np.log(last / o3) * 1e4 if prev else np.nan, seg[:5].sum(), seg[5:30].sum(), seg[30:55].sum(), seg[55:].sum(), px)); prev = last
f = pd.DataFrame(rows, columns="day flips n band nb hold pday a b c e px".split()).set_index("day"); t = lambda x: x.mean() / x.std() * len(x) ** .5; q = lambda x: f"{x.mean():+.2f} (t {t(x):+.1f})"
print("days", len(f), "| flips", q(f.flips), "round trips", round(f.n.mean() / 2, 2), "| bands", q(f.band), round(f.nb.mean() / 2, 2)); E = {"2007-Apr 2022": f[f.index < "2022-05-01"], "May 2022-2024": f[f.index >= "2022-05-01"], "without 2008": f[f.index.year != 2008], "without 2008 and 2020": f[~f.index.year.isin([2008, 2020])], "2023-2024": f[f.index.year >= 2023]}
print("\nWHERE IN THE HOUR (gross bp/day): 3:00-3:05, 3:05-3:30, 3:30-3:55, 3:55-4:00")
for k, z in {"all": f, **E}.items(): net = z.flips - z.n / 2 * .01 / z.px * 1e4; print(f"{k:22s} total {q(z.flips)}, net of 1c {q(net)} |", " ".join(q(z[c]) for c in "abce"), "| hold 3pm side to 4pm, no flips", q(z.hold), "| side of yesterday's close, no flips", q(z.pday))
tr = pd.DataFrame(trades, columns=["y", "bp"]); win, los = tr.bp[tr.bp > 0], tr.bp[tr.bp < 0]; print(f"\ntrades {len(tr)}: won {100*len(win)/len(tr):.1f}%, average win {win.mean():+.1f}bp, average loss {los.mean():+.1f}bp, average trade {tr.bp.mean():+.2f}bp")
c = np.sort(f.flips.values)[::-1]; print("best 45 days (1 pct) give %.0f%% of all gross profit" % (100 * c[:45].sum() / c.sum())); mf = json.loads((R / "MANIFEST_003.json").read_text())["sha256"]; print("lock intact:", all(hashlib.sha256((R / k).read_bytes()).hexdigest() == v for k, v in mf.items()))