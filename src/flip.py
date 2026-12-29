"""Plan 003. run.py flip.py log test|lock|run"""
import sys, json, hashlib, datetime, numpy as np, pandas as pd
from features import ROOT
from engine import *
M = ROOT / "MANIFEST_003.json"; FILES = ["PLAN_003.md", "src/flip.py", "src/engine.py"]; sha = lambda: {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in FILES}
coin = lambda g, h: g.choice([-1., 1.], h.O.shape); T = lambda x: x.mean() / x.std() * len(x) ** .5

def tests():
    c, w = np.array([[1, 3, 1, 2, 2.]]), np.full((1, 5), 2.); assert (flips(c, w) == [[-1, 1, -1, -1, -1]]).all() and (flips(c, w, True) == [[0, 1, -1, -1, -1]]).all()
    z = np.array([[0, 2.2, 1, -.1, 2.5, 3.1, 2.4, 1.5, 2.1]]); assert (bands(z, z * 0, z * 0 + 1) == [[0, -1, -1, 0, -1, 0, 0, 0, -1]]).all()
    r, n = pnl(np.array([[1., -1.]]), np.array([[100., 101.]]), np.array([[100.]])); assert abs(r[0] - 2e4 * np.log(1.01)) < 1e-9 and n[0] == 4
    u, O, C, P, H, V = load("SPY", range(2007, LAST_YEAR + 1)); assert u.max() < pd.Timestamp("2025-01-01"); h = Hour(O, C, P, V); one = np.ones(h.O.shape); print("days", len(u), u[0].date(), u[-1].date())
    for k in "FB": a, b = getattr(h, k)(one), getattr(h, k)(); print(k, "rebuilt unflipped path matches real: worst day gap %.4f bp, share identical %.4f" % (np.abs(a[0] - b[0]).max(), np.mean(np.abs(a[0] - b[0]) < 1e-6)))
    g = np.random.default_rng(2)
    for k in (5, 30, 55):
        C2, P2 = C.copy(), P.copy(); f = g.uniform(.98, 1.02, (len(C), 60 - k)); C2[:, 330 + k:] *= f; P2[:, 330 + k:] *= f; x, y = h.inputs(), Hour(O, C2, P2, V).inputs(); assert np.array_equal(flips(x[2], x[3])[:, :k + 1], flips(y[2], y[3])[:, :k + 1]) and np.array_equal(bands(*x[2:])[:, :k + 1], bands(*y[2:])[:, :k + 1])
    print("leakage test passed: changing later prices never changes earlier positions"); S = np.array([[h.F(f)[0].mean(), h.B(f)[0].mean()] for f in (coin(g, h) for _ in range(60))]); print("coin-flip markets, mean bp/day: F %.3f (sd %.3f), B %.3f (sd %.3f), should be near 0" % (S[:, 0].mean(), S[:, 0].std(), S[:, 1].mean(), S[:, 1].std())); paper(); print("ALL CHECKS PASSED")

def line(tag, r, n, px):
    x = r - n / 2 * .01 / px * 1e4; m = r != 0; print(f"{tag:30s} gross {r.mean():+.2f}bp/day (t {T(r):+.2f}) | after 1 cent {x.mean():+.2f} (t {T(x):+.2f}, Sharpe {x.mean()/x.std()*252**.5:+.2f}) | with +0.5bp {(x - n / 4).mean():+.2f} | round trips/day {n.mean()/2:.2f}, days won {100*(r[m]>0).mean():.1f}%, days traded {100*m.mean():.0f}%"); return x

def run():
    if json.loads(M.read_text())["sha256"] != sha(): raise SystemExit("LOCK BROKEN")
    e = paper(); assert 5.0 <= e <= 8.5, "paper gate failed"
    u, O, C, P, H, V = load("SPY", range(2007, LAST_YEAR + 1)); px = C[:, 329]; h = Hour(O, C, P, V); g = np.random.default_rng(20261229); S = np.array([[h.F(f)[0].mean(), h.B(f)[0].mean()] for f in (coin(g, h) for _ in range(1000))]); new = u >= "2022-05-01"; res = {}
    for j, (k, nm) in enumerate((("F", "FLIPS"), ("B", "BANDS, fade at 2 deviations"))):
        r, n = getattr(h, k)(); f = S[:, j]; p = (1 + np.sum(np.abs(f - f.mean()) >= abs(r.mean() - f.mean()))) / 1001; sg = np.sign(r.mean()) if k == "F" else 1.; x = sg * r; print(f"\n=== {nm}, {len(u)} days"); L = {}
        for s, w in ((1, "trend: long above, short below"), (-1, "fade: short above, long below")) if k == "F" else ((1, "as stated"),): L[s] = line(w, s * r, n, px); line("   since May 2022", s * r[new], n[new], px[new])
        cut = np.abs(x) <= np.quantile(np.abs(x), .99); by = pd.Series(r).groupby(u.year).mean().round(2).to_dict(); same = sum(np.sign(v) == sg for v in by.values()); G = {"1 coin-flip": p <= .025, "2 after 1 cent": L[sg].mean() > 0, "3 not a few big days": T(x[cut]) >= 1.65, "4 years": same >= 12, "5 since May 2022": x[new].mean() > 0}
        print(f"coin-flip p {p:.4f} (coin-flip 95% range {np.quantile(f,.025):+.2f} to {np.quantile(f,.975):+.2f}bp/day) | without biggest 1% t {T(x[cut]):+.2f} | by year {by}, same sign {same}/18\nGATES", {a: bool(b) for a, b in G.items()}, "=>", "PASS" if all(G.values()) else "FAIL"); res[k] = {"gross": r.mean(), "p": p, "net": L[sg].mean(), "pass": bool(all(G.values()))}
    json.dump(res, open(ROOT / "results" / "flip_verdict.json", "w"), indent=1, default=float); q = Hour(O, C, H, V); print("\n=== SECONDARY")
    for t, z in (("flips after first cross only", h.F(after_cross=True)), ("flips, one minute later", h.F(lag=1)), ("flips, hlc3 VWAP", q.F()), ("bands, one minute later", h.B(lag=1)), ("bands, hlc3 VWAP", q.B()), ("bands at 1", h.B(ent=1.)), ("bands at 1.5", h.B(ent=1.5)), ("bands at 2.5", h.B(ent=2.5))): line(t, *z, px)

if __name__ == "__main__":
    a = sys.argv[1]
    if a == "lock":
        if M.exists(): raise SystemExit("already locked")
        M.write_text(json.dumps({"locked": datetime.datetime.now().isoformat(timespec="seconds"), "sha256": sha()}, indent=1)); print("locked", hashlib.sha256(M.read_bytes()).hexdigest())
    else: {"test": tests, "run": run}[a]()