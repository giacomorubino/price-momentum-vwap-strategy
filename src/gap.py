"""Plan 002. python run.py gap.py log [test|run]"""
import sys, json, hashlib, numpy as np, pandas as pd
from scipy.stats import rankdata, norm
import features as ft
K = 5000; M = ft.ROOT / "MANIFEST_002.json"; FILES = ["PLAN_002.md", "src/gap.py", "src/features.py"]
sha = lambda: {f: hashlib.sha256((ft.ROOT / f).read_bytes()).hexdigest() for f in FILES}

def table(days, g):
    o = ft.col(9, 30); full = (~np.isnan(g["close"][:, o:ft.col(16, 0)])).sum(1) >= 370; C, V = ft.ffill(g["close"]), np.nan_to_num(g["volume"])
    tp = (np.nan_to_num(g["high"]) + np.nan_to_num(g["low"]) + np.nan_to_num(g["close"])) / 3; cv = V[:, o:720].cumsum(1); vw = (tp[:, o:720] * V[:, o:720]).cumsum(1) / np.maximum(cv, 1)
    t = ft.px(15, 0); P = C[:, t]; d = pd.DataFrame(index=days); d["px"] = P; last = np.where(full, C[:, 719], C[:, ft.col(12, 59)]); d["prev"] = pd.Series(last, days).shift(1)
    d["vwap"] = np.log(P / vw[:, t - o]); d["twap"] = np.log(P / np.nanmean(C[:, o:t + 1], 1)); d["open"] = np.log(P / C[:, o]); d["pclose"] = np.log(P / d.prev)
    a, b = ft.px(15, 5), ft.px(15, 55); d["R"] = np.log(C[:, b] / C[:, a]); d["R30"] = np.log(C[:, ft.px(15, 30)] / C[:, a]); W = C[:, a:b + 1]; VW = vw[:, a - o:b - o + 1]
    ok = full & ((np.isnan(g["close"][:, a:b + 1])).sum(1) <= 2); d["s"] = d.R.abs().where(ok).dropna().rolling(20).mean().shift(1).reindex(days); k = (ok & d.s.notna() & d.pclose.notna()).values
    return d[k], W[k], VW[k]

rk = lambda a: (lambda r: (r - r.mean(0)) / r.std(0))(rankdata(a, axis=0).astype(float)); 
def nulls(x, y, g, k=K):
    n = len(x); X, Y = rk(x), rk(y); real = float(X @ Y / n); sh = np.array([X @ np.roll(Y, s) / n for s in g.integers(60, n - 60, k)]); cf = np.empty(k)
    for i in range(0, k, 500): m = min(500, k - i); cf[i:i + m] = X @ rk(np.abs(y)[:, None] * g.choice([-1., 1.], (n, m))) / n
    p = lambda f: (1 + np.sum(np.abs(f - f.mean()) >= abs(real - f.mean()))) / (1 + k); return real, p(sh), p(cf)

def money(d, sign):
    side = sign * np.sign(d.vwap.values); gr = side * d.R.values * 1e4; net = gr - (.01 / d.px.values * 1e4 + .5); se = net.std() / len(net) ** .5; return gr.mean(), net.mean(), net.mean() / se, net.mean() / net.std() * 252**.5, (gr > 0).mean()

def primary(nm, d, g):
    x, y = (d.vwap / d.s).values, (d.R / d.s).values; r, ps, pc = nulls(x, y, g); sg = np.sign(r); gr, net, t, sh, win = money(d, sg); cut = np.abs(y) <= np.quantile(np.abs(y), .99); r2, ps2, _ = nulls(x[cut], y[cut], g)
    by = {int(k): round(float(np.corrcoef(rk(v.vwap / v.s), rk(v.R / v.s))[0, 1]), 3) for k, v in d.groupby(d.index.year)}; same = sum(np.sign(v) == sg for v in by.values()); need = 12 if len(by) > 5 else len(by)
    G = {"1 time-shift": ps <= .025, "2 coin-flip": pc <= .025, "3 pays costs": net > 0, "4 not a few big days": np.sign(r2) == sg and ps2 <= .05, "5 consistent": same >= need}
    print(f"\n=== {nm}: {len(d)} days\nrank corr {r:+.4f} ({'FADE' if r < 0 else 'TREND'})  time-shift p {ps:.4f}  coin-flip p {pc:.4f} | without biggest 1%: {r2:+.4f} p {ps2:.4f}\nbest-side trade: gross {gr:+.2f}bp/day, net {net:+.2f}bp/day (t {t:+.2f}, Sharpe {sh:+.2f}), right side {win*100:.1f}% of days\nby year {by} same sign {same}/{len(by)}\nGATES", {k: bool(v) for k, v in G.items()}, "=>", "PASS" if all(G.values()) else "FAIL")
    return {"corr": r, "p_shift": ps, "p_coin": pc, "net_bp": net, "t": t, "pass": bool(all(G.values()))}

def tests():
    days, g = ft.grids(); d, W, VW = table(days, g); assert days.max() < pd.Timestamp("2025-01-01"); print("days", len(d), d.index.min().date(), d.index.max().date()); r = np.random.default_rng(5)
    for j in r.choice(np.where(days.isin(d.index))[0][50:-5], 6, replace=False):
        h = {k: a.copy() for k, a in g.items()}; f = r.uniform(.5, 2, h["close"].shape)
        for k in h: h[k][j, ft.col(15, 0):] *= f[j, ft.col(15, 0):]; h[k][j + 1:] *= f[j + 1:]
        z, _, _ = table(days, h); c = ["vwap", "twap", "open", "pclose", "s"]; m = d.index <= days[j]; assert np.allclose(z.loc[d.index[m], c], d.loc[m, c]), j
    print("leakage test passed: wrecking all prices from 3:00pm on never changes the gap or its scaling")
    n = len(d); y0 = (d.R / d.s).values; x0 = (d.vwap / d.s).values; false = np.mean([nulls(x0, y0 * r.choice([-1., 1.], n), r, 400)[1] <= .025 for _ in range(200)]); print("false alarms with random directions %.3f (want .025)" % false)
    for c in (-.046, .08): e = [nulls(x0, c * rk(x0) + np.sqrt(1 - c * c) * r.normal(size=n), r, 400) for _ in range(60)]; print(f"planted {c:+.3f}: found with right sign {np.mean([np.sign(a) == np.sign(c) and p <= .025 for a, p, _ in e]):.2f}")
    k = pd.Series(d.index); print("chunk check: gap sizes bp median %.1f, move median %.1f, scale median %.1f" % tuple(np.median(np.abs(v)) * 1e4 for v in (d.vwap, d.R, d.s))); print("ALL CHECKS PASSED")

def run():
    if json.loads(M.read_text())["sha256"] != sha(): raise SystemExit("LOCK BROKEN")
    g = np.random.default_rng(20261229); days, gr = ft.grids(); d, W, VW = table(days, gr); res = {"A": primary("A. ALL DAYS 2007-2024", d, g), "B": primary("B. MAY 2022-DEC 2024", d[d.index >= "2022-05-01"], g)}; json.dump(res, open(ft.ROOT / "results" / "gap_verdict.json", "w"), indent=1)
    print("\n=== MAGNET TEST: does price touch VWAP between 3:05 and 3:55?")
    r = np.diff(np.log(W), axis=1); side = np.sign(W[:, 0] - VW[:, 0]); hit = lambda Q: ((Q - VW) * side[:, None] <= 0).any(1)
    fake = np.array([hit(W[:, :1] * np.exp(np.c_[np.zeros(len(r)), (r * g.choice([-1., 1.], r.shape)).cumsum(1)])) for _ in range(400)])
    for nm, m in (("all", np.ones(len(d), bool)), ("2007-Apr 2022", d.index < "2022-05-01"), ("May 2022-2024", d.index >= "2022-05-01")): f = fake[:, m].mean(1); print(f"{nm}: real {hit(W)[m].mean()*100:.1f}%  coin-flip {f.mean()*100:.1f}% (95% range {np.quantile(f,.025)*100:.1f}-{np.quantile(f,.975)*100:.1f}%)")
    print("\n=== SECONDARY (rank corr, time-shift p)"); x = lambda c, q: (q[c] / q.s).values; eras = {"all": d, "pre May 2022": d[d.index < "2022-05-01"], "since May 2022": d[d.index >= "2022-05-01"]}
    for c in ("vwap", "twap", "open", "pclose"): print(f"{c:7s}", {k: (round(a, 3), round(b, 3)) for k, q in eras.items() for a, b, _ in [nulls(x(c, q), x("R", q), g, 2000)]})
    for k, q in eras.items():
        A = np.c_[np.ones(len(q)), rk(x("open", q))]; res_ = lambda v: v - A @ np.linalg.lstsq(A, v, rcond=None)[0]; a, b, _ = nulls(res_(rk(x("vwap", q))), res_(rk(x("R", q))), g, 2000); print(f"VWAP gap holding today's move constant, {k}: {a:+.3f} (p {b:.3f})")
    q = d[(d.index >= "2016-08-22") & (d.index < "2022-05-01")]; e = q.index.dayofweek.isin([0, 2, 4]); u, v = (nulls(x("vwap", z), x("R", z), g, 2000) for z in (q[e], q[~e])); print(f"same-day options days {u[0]:+.3f} (n {e.sum()}, p {u[1]:.3f}) vs none {v[0]:+.3f} (n {(~e).sum()}, p {v[1]:.3f}); difference z {(np.arctanh(u[0])-np.arctanh(v[0]))/np.sqrt(1/(e.sum()-3)+1/((~e).sum()-3)):+.2f}")
    for k, q in eras.items():
        ab = q.vwap > 0; sz = pd.qcut((q.vwap / q.s).abs(), 3, labels=["small", "medium", "large"]); f = -np.sign(q.vwap) * q.R * 1e4; print(f"fade earns, gross bp/day, {k}: above VWAP {f[ab].mean():+.2f}, below {f[~ab].mean():+.2f} |", {str(a): round(float(b), 2) for a, b in f.groupby(sz, observed=True).mean().items()}, "| to 3:30 rank corr %+.3f" % nulls(x("vwap", q), x("R30", q), g, 200)[0])

if __name__ == "__main__":
    a = sys.argv[1]
    if a == "test": tests()
    elif a == "lock":
        if M.exists(): raise SystemExit("already locked")
        import datetime; M.write_text(json.dumps({"locked": datetime.datetime.now().isoformat(timespec="seconds"), "sha256": sha()}, indent=1)); print("locked", hashlib.sha256(M.read_bytes()).hexdigest())
    else: run()