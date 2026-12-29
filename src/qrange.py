"""Open years only: which minute prices sit outside the official daily range, and do they drive the result?"""
import numpy as np, pandas as pd
from qday import *
u, a = grid("QQQ", range(2018, 2024), pd.Timestamp("2018-01-01"), OPEN_END); D = Days(u, a); k = np.isin(u, D.u); d = daily(DATA / "QQQ_daily_2018_2023.parquet").reindex(D.u); hi, lo = d.high.to_numpy()[:, None], d.low.to_numpy()[:, None]
B = {"open": D.O, "high": a[1][k], "low": a[2][k], "close": D.C, "typical": D.T, "bar average": D.P}
for n, z in B.items():
    for tol in (0, .001, .005): m = (z > hi * (1 + tol)) | (z < lo * (1 - tol)); print(f"{n:12s} beyond the official range by more than {tol*100:.1f}%: {m.sum():5d} bars on {m.any(1).sum():4d} days", end=" | ")
    print()
m = ((D.P > hi * 1.005) | (D.P < lo * .995)) | ((D.T > hi * 1.005) | (D.T < lo * .995)); i, j = np.where(m); print("examples:")
for x, y in list(zip(i, j))[:6]: print(D.u[x].date(), f"bar {y}", {n: round(float(z[x, y]), 2) for n, z in B.items()}, "official range", float(lo[x, 0]), float(hi[x, 0]))
Hb, Lb = np.maximum(D.O, D.C), np.minimum(D.O, D.C); out = np.maximum(B["high"] / Hb - 1, 1 - B["low"] / Lb); print("bars whose average price is outside their own high-low:", int(((D.P > B["high"] + 1e-6) | (D.P < B["low"] - 1e-6)).sum()))
def show(name, T, P): pos = D.pos(D.C, T); r = (pos * D.step[:, 1:]).sum(1) * 1e4; s = (pos * np.diff(np.c_[np.log(P[:, 1:]), np.log(D.C[:, -1:])], axis=1)).sum(1) * 1e4; print(f"{name:52s} next open {r.mean():+.2f} (t {t(r):.1f})  average fill {s.mean():+.2f} (t {t(s):.1f})")
show("as planned", D.T, D.P); show("typical price replaced by the bar's close", D.C, D.P); show("average price clipped to the open-close span +-0.1%", D.T, np.clip(D.P, Lb * .999, Hb * 1.001)); bad = m.any(1); r = (D.pos(D.C, D.T) * D.step[:, 1:]).sum(1) * 1e4; print(f"days without any such bar: {(~bad).sum()} days, {r[~bad].mean():+.2f} (t {t(r[~bad]):.1f}); days with: {bad.sum()}, {r[bad].mean():+.2f}")
# isolated one-bar spikes in the traded prices
x = np.log(np.c_[D.O[:, :, None], D.C[:, :, None]].reshape(len(D.u), -1)); g = np.diff(x, axis=1); sp = (np.abs(g[:, :-1]) > .004) & (np.abs(g[:, 1:]) > .004) & (g[:, :-1] * g[:, 1:] < 0) & (np.abs(g[:, :-1] + g[:, 1:]) < .001); print("spike-and-return prices in opens or closes (0.4% out and back):", int(sp.sum()), "on", int(sp.any(1).sum()), "days")