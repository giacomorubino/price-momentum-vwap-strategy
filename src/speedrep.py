"""Report for speed.py. Written before the quotes were read. Standard errors treat each day as one observation group."""
import json, numpy as np, pandas as pd
from speed import *
X, M = crosses(); Qd = json.loads((D / "quotes.json").read_text()); rows = []
for j, z in X.iterrows():
    r = Qd.get(str(j))
    if not isinstance(r, list): continue
    s, v = np.array(r[0]), np.array(r[1])
    if not len(s) or s[0] > 0 or s[-1] < 50: continue
    at = lambda L: v[np.searchsorted(s, L, side="right") - 1]; w = z.way; b0 = at(0.); m0 = (b0[0] + b0[1]) / 2; best0, size0 = (b0[1], b0[3]) if w > 0 else (b0[0], b0[2]); e = dict(day=z.day, bar=z.bar, spread=(b0[1] - b0[0]) * 100, price=m0, size=size0, last_quote_age=-s[np.searchsorted(s, 0., side="right") - 1])
    for L in LAG: b = at(L); mid = (b[0] + b[1]) / 2; px = b[1] if w > 0 else b[0]; e[f"mid{L}"] = w * np.log(mid / m0) * 1e4; e[f"fill{L}"] = w * np.log(px / m0) * 1e4; e[f"gone{L}"] = float(w * (px - best0) > .0001)
    k = s > 0; side = v[k, 1] if w > 0 else v[k, 0]; bad = np.where(w * (side - best0) > .0001)[0]; e["until_worse"] = s[k][bad[0]] if len(bad) else 60.; g = np.arange(0, 60, .25); i = np.searchsorted(s, g, side="right") - 1; e["mid_avg"] = w * (np.log((v[i, 0] + v[i, 1]) / 2 / m0)).mean() * 1e4
    e["bar_open"], e["bar_avg"], e["bar_close"] = (w * np.log(z[c] / m0) * 1e4 for c in ("next_open", "next_avg", "next_close")); rows.append(e)
R = pd.DataFrame(rows); print(f"crosses used {len(R)} of {len(X)}, {R.day.nunique()} days {R.day.min().date()} to {R.day.max().date()}, {len(X)/len(M.u):.1f} a day; average price {R.price.mean():.0f}")
def ms(c, d=R): y = d.groupby("day")[c].agg(["sum", "size"]); m = y["sum"].sum() / y["size"].sum(); return m, np.sqrt(((y["sum"] - m * y["size"]) ** 2).sum()) / y["size"].sum()
print(f"spread at the cross: average {R.spread.mean():.2f} cents, median {R.spread.median():.2f}; 1 cent = {.01/R.price.mean()*1e4:.3f}bp; shares for $50,000 about {50000/R.price.mean():.0f}; size on offer at the best price: raw units median {R['size'].median():.0f}, 10th percentile {R['size'].quantile(.1):.0f}, smallest {R['size'].min():.0f}")
print(f"age of the last quote at the minute end, median {R.last_quote_age.median():.3f}s"); print("seconds until the best price gets worse, percentiles 10/25/50/75/90:", R.until_worse.quantile([.1, .25, .5, .75, .9]).round(2).tolist())
print("delay s |  middle price moved our way (se) | our fill against the middle price at the minute end (se) | share where the first best price is gone")
for L in LAG: a, b = ms(f"mid{L}"), ms(f"fill{L}"); print(f"{L:6} | {a[0]:+.3f} ({a[1]:.3f}) | {b[0]:+.3f} ({b[1]:.3f}) | {100*R[f'gone{L}'].mean():.0f}%")
for c, n in (("bar_open", "Polygon first trade of the minute"), ("bar_avg", "Polygon average price of the minute"), ("mid_avg", "average middle price over the minute"), ("bar_close", "Polygon last trade of the minute")): a = ms(c); print(f"{n}: {a[0]:+.3f} ({a[1]:.3f})")
c = R[(R.bar >= 15)]; print("after 9:45 only:", {L: round(ms(f"mid{L}", c)[0], 3) for L in LAG}, len(c)); h = R.day < R.day.sort_values().iloc[len(R) // 2]; print("first half / second half of the crosses:", [{L: round(ms(f"mid{L}", d)[0], 3) for L in (1, 5, 30, 59.9)} for d in (R[h], R[~h])])