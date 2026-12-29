"""Independent recomputation of plan 002, day by day. Imports nothing from features.py or gap.py. All p-values are coin-flip (exact)."""
import json, hashlib, numpy as np, pandas as pd
from pathlib import Path
from datetime import time
R = Path(__file__).resolve().parent.parent; RAW = R.parent / "intraday-momentum" / "data" / "raw"; rows, prev = [], None
for y in range(2007, 2025):
    d = pd.read_parquet(RAW / "polygon" / f"SPY_1min_{y}.parquet"); d.index = d.index.tz_convert("America/New_York").tz_localize(None); d = d[(d.index.time >= time(9, 30)) & (d.index.time < time(16))]
    for day, s in d.groupby(d.index.normalize()):
        m = (s.index.hour * 60 + s.index.minute).values; c = s.close.values; last = c[-1]
        if len(s) >= 370 and prev:
            at = lambda t: c[m < t][-1]; b = m < 900; tp = (s.high + s.low + s.close).values / 3; v = s.volume.values
            if ((m >= 904) & (m < 955)).sum() >= 49: rows.append((day, at(900), np.log(at(900) / (tp[b] @ v[b] / v[b].sum())), np.log(at(900) / c[0]), np.log(at(900) / prev), np.log(at(955) / at(905)), np.log(at(930) / at(905))))
        prev = last
f = pd.DataFrame(rows, columns="day px gap opn pc mv mv30".split()).set_index("day"); f["s"] = f.mv.abs().rolling(20).mean().shift(1); f = f.dropna(); print("days", len(f)); g = np.random.default_rng(4)
z = lambda a: (lambda r: (r - r.mean(0)) / r.std(0, ddof=0))(pd.DataFrame(a).rank().values)
def test(x, y, k=10000):
    x = z(np.asarray(x))[:, 0]; y = np.asarray(y); n = len(x); r = x @ z(y)[:, 0] / n; h = sum(int((np.abs(x @ z(np.abs(y)[:, None] * g.choice([-1., 1.], (n, 1000))) / n) >= abs(r)).sum()) for _ in range(k // 1000)); return r, (1 + h) / (1 + k)
E = {"all": f, "before May 2022": f[f.index < "2022-05-01"], "since May 2022": f[f.index >= "2022-05-01"]}
for nm, q in E.items():
    r, p = test(q.gap / q.s, q.mv / q.s); y = q.mv / q.s; k = y.abs() <= y.abs().quantile(.99); r2, p2 = test((q.gap / q.s)[k], y[k]); fade = -np.sign(q.gap) * q.mv * 1e4; cost = .01 / q.px * 1e4 + .5; net = fade - cost
    print(f"{nm}: corr {r:+.4f} p {p:.4f} | without biggest 1% {r2:+.4f} p {p2:.4f} | FADE gross {fade.mean():+.2f} net {net.mean():+.2f}bp/day (t {net.mean()/net.std()*len(net)**.5:+.2f}), wins {100*(fade>0).mean():.1f}% | TREND net {(-fade-cost).mean():+.2f} | cost {cost.mean():.2f}")
    a, pa = test(q.opn / q.s, q.mv / q.s); b, pb = test(q.pc / q.s, q.mv / q.s); A = np.c_[np.ones(len(q)), z(q.opn / q.s)[:, 0]]; e = lambda v: v - A @ np.linalg.lstsq(A, v, rcond=None)[0]; h, ph = test(e(z(q.gap / q.s)[:, 0]), e(z(q.mv / q.s)[:, 0])); t, pt = test(q.gap / q.s, q.mv30 / q.s)
    print(f"   from open {a:+.3f} p {pa:.3f} | from yesterday {b:+.3f} p {pb:.3f} | VWAP gap holding move-since-open constant {h:+.3f} p {ph:.3f} | to 3:30 {t:+.3f} p {pt:.3f}")
m = json.loads((R / "MANIFEST_002.json").read_text())["sha256"]; print("lock intact:", all(hashlib.sha256((R / k).read_bytes()).hexdigest() == v for k, v in m.items()))