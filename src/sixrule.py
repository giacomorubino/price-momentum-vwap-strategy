"""Plan 006: six versions of the VWAP trend rule.  python sixrule.py daily | lock | stage0 | stage1 | lock2 | stage2
'daily' writes day-by-day results for the blind comparison and prints no result. Stages refuse to run without the lock."""
import sys, json, hashlib, datetime
from pathlib import Path
import numpy as np, pandas as pd
import qday as q
ROOT = q.ROOT; RES = ROOT / "results"; DATA = q.DATA; MAN = ROOT / "MANIFEST_006.json"; N, WARM, WIDTH, SEED = 14, 14, 4., 20261229; TRIP = .5
q.HALF = q.HALF.union(pd.to_datetime("2007-07-03 2007-11-23 2007-12-24 2008-07-03 2008-11-28 2008-12-24 2009-11-27 2009-12-24 2010-11-26 2011-11-25 2012-07-03 2012-11-23 2012-12-24 2013-07-03 2013-11-29 2013-12-24 2014-07-03 2014-11-28 2014-12-24 2015-11-27 2015-12-24 2016-11-25 2017-07-03 2017-11-24".split()))
SLOTS = np.arange(29, 360, 30); NAMES = ["1 current rule", "2 buffer", "3 buffer + stop", "4 buffer + volatile days", "5 half-hour checks", "6 noise band"]
SETS = {"QQQ": (range(2018, 2024), "2018-01-01", "2023-09-28", "QQQ_daily_2018_2023.parquet"), "SPY": (range(2007, 2018), "2007-01-01", "2017-12-31", "SPY_daily_2007_2026.parquet")}
f64 = lambda i: np.asarray(i).astype("datetime64[D]")

def vix_on(days):
    """True where the latest VIX close dated before the day is above the median of all closes from 1990 to that date."""
    v = pd.read_csv(ROOT / "data" / "vix_full.csv", parse_dates=["date"]).sort_values("date"); med = v.vix.expanding().median().to_numpy(); i = np.searchsorted(f64(v.date), f64(days), side="left") - 1; return v.vix.to_numpy()[i] > med[i]

class Market:
    """Every price is a log distance from that day's first open, so coin-flip days need no price level."""
    def __init__(s, sym):
        ys, lo, hi, dly = SETS[sym]; D = q.Days(*q.grid(sym, ys, pd.Timestamp(lo), pd.Timestamp(hi))); d = q.daily(DATA / dly).sort_index(); s.u, s.note, s.V = D.u, D.note, D.V
        x = d.reindex(D.u); px = np.c_[D.O, D.C, D.T, D.P]; tol = (.01, .03) if sym == "SPY" else (.001, .02)
        ok = (np.abs(np.log(D.O[:, 0] / x.open.to_numpy())) <= tol[0]) & (np.abs(np.log(D.C[:, -1] / x.close.to_numpy())) <= tol[1]) & (px > 0).all(1) & (px.max(1) <= x.high.to_numpy() * 1.005) & (px.min(1) >= x.low.to_numpy() * .995)
        if not ok.all(): q.stop(f"price check failed on {[str(z.date()) for z in D.u[~ok]][:5]}")
        lO = np.log(D.O); s.step = np.diff(np.c_[lO, np.log(D.C[:, -1])], axis=1); s.oc, s.ot, s.op = np.log(D.C) - lO, np.log(D.T) - lO, np.log(D.P) - lO; s.price = D.O[:, 0]
        i = np.searchsorted(f64(d.index), f64(D.u), side="left") - 1; s.prev = np.where(i >= 0, np.log(d.close.to_numpy()[np.maximum(i, 0)] / D.O[:, 0]), np.nan); s.on = vix_on(D.u); s.keep = np.arange(len(D.u)) >= WARM
    def paths(s, f=None):
        g = 1. if f is None else f; o = np.c_[np.zeros(len(s.u)), np.cumsum(s.step * g, 1)[:, :-1]]; return o + s.oc * g, o + s.ot * g, o + s.op * g

def before(x):
    """Mean over the previous 14 usable days, today excluded; blank for the first 14."""
    c = np.cumsum(np.vstack([np.zeros(x.shape[1]), x]), 0); r = np.full(x.shape, np.nan); r[N:] = (c[N:-1] - c[:-N - 1]) / N; return r
def hold(z):
    """Carry the last non-zero signal forward; zero until the first."""
    i = np.where(z == 0, 0, np.arange(z.shape[1])); np.maximum.accumulate(i, 1, out=i); return np.take_along_axis(z, i, 1)

def positions(M, f=None):
    """Side after each finished bar 0..388 for the six versions, plus fill prices."""
    c, ty, p = M.paths(f); eT = np.exp(ty); w = np.cumsum(eT * M.V, 1) / np.maximum(np.cumsum(M.V, 1), 1e-9); cp = np.exp(c); dist = c - np.log(w); side = np.sign(cp - w); side[np.abs(cp - w) * M.price[:, None] < 1e-9] = 0
    a = np.abs(np.diff(np.c_[np.zeros(len(c)), c], axis=1)); k = np.cumsum(np.c_[np.zeros(len(c)), a], 1); j0, j1 = np.maximum(np.arange(390) - 2, 0), np.minimum(np.arange(390) + 3, 390); m = before((k[:, j1] - k[:, j0]) / (j1 - j0)); out = np.where(dist >= WIDTH * m, 1., np.where(dist <= -WIDTH * m, -1., 0.)); out[:M_WARM(M)] = 0
    v1 = hold(side)[:, :-1]; v2 = hold(out)[:, :-1]; v3 = np.zeros_like(v1); cur = np.zeros(len(c))
    for b in range(389): e, sd = out[:, b], side[:, b]; cur = np.where(e != 0, e, np.where(cur * sd < 0, 0., cur)); v3[:, b] = cur
    v4 = v2 * M.on[:, None]; v5 = np.zeros_like(v1); h = np.zeros_like(side); h[:, SLOTS] = side[:, SLOTS]; v5[:] = hold(h)[:, :-1]
    s = before(np.abs(cp - 1)); up, dn = np.maximum(1., np.exp(M.prev))[:, None] * (1 + s), np.minimum(1., np.exp(M.prev))[:, None] * (1 - s); z = np.where((cp > up) & (side > 0), 1., np.where((cp < dn) & (side < 0), -1., 0.)); z[~np.isfinite(z)] = 0; idx = np.searchsorted(SLOTS, np.arange(389), side="right") - 1; v6 = np.where(idx >= 0, z[:, SLOTS[np.maximum(idx, 0)]], 0.)
    return [v1, v2, v3, v4, v5, v6], p, c[:, -1:]
M_WARM = lambda M: N

def score(M, f=None):
    """Gross bp and round trips per scored day, arrays (6, days)."""
    P, p, end = positions(M, f); m = np.diff(np.c_[p[:, 1:], end], axis=1) * 1e4; g = np.array([(x * m).sum(1) for x in P]); t = np.array([q.trades(x) for x in P]); act = np.array([(x != 0).mean(1) for x in P]); return g[:, M.keep], t[:, M.keep], act[:, M.keep]
sharpe = lambda x: x.mean(-1) / x.std(-1, ddof=1) * 252 ** .5
def boot(x, L=10, B=10000):
    g = np.random.default_rng(SEED); n = len(x); k = -(-n // L); w = np.r_[x, x[:L]]; c = np.r_[0, np.cumsum(w)]; last = n - (k - 1) * L; i = g.integers(0, n, (B, k)); tot = (c[i[:, :-1] + L] - c[i[:, :-1]]).sum(1) + c[i[:, -1] + last] - c[i[:, -1]]; return float((tot / n <= 0).mean())

h = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
FILES = [ROOT / "PLAN_006.md", ROOT / "PLAN_005.md", Path(__file__).resolve(), ROOT / "src/qday.py", ROOT / "src/sixblind.py", ROOT / "data/vix_full.csv"] + [DATA / f"{s}_1min_{y}.parquet" for s in SETS for y in SETS[s][0]] + [DATA / SETS[s][3] for s in SETS]
def locked():
    if json.loads(MAN.read_text())["sha256"] != {f.name: h(f) for f in FILES}: raise SystemExit("LOCK BROKEN")
now = lambda: datetime.datetime.now().isoformat(timespec="seconds")
def line(n, g, t, a, M):
    x = g - t * TRIP; act = t > 0; cent = g - t * (.01 / M.price[M.keep] * 1e4 + .206); return {"version": n, "net_bp": round(float(x.mean()), 2), "t": round(q.t(x), 2), "net_sharpe": round(float(sharpe(x)), 2), "sd": round(float(x.std(ddof=1)), 1), "gross_bp": round(float(g.mean()), 2), "round_trips": round(float(t.mean()), 2), "time_in_market": round(float(a.mean()), 2), "active_days": int(act.sum()), "net_per_active_day": round(float(x[act].mean()), 2), "days_won": round(float((x[act] > 0).mean()), 3), "net_actual_cent_plus_fee": round(float(cent.mean()), 2), "by_year": {int(y): round(float(z.mean()), 1) for y, z in pd.Series(x).groupby(M.u.year[M.keep])}}
def save(name, res):
    f = RES / f"six_{name}.json"
    if f.exists(): raise SystemExit(f"{name} already run")
    f.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "daily":
        for s in SETS: M = Market(s); g, t, a = score(M); pd.DataFrame(np.r_[g, t].T, M.u[M.keep].strftime("%Y-%m-%d"), [f"g{i}" for i in range(1, 7)] + [f"t{i}" for i in range(1, 7)]).to_csv(RES / f"six_{s}_days.csv", index_label="date", float_format="%.12g"); print(s, M.note, "scored", g.shape[1], "blanks", int((~np.isfinite(g)).sum()))
    elif mode == "lock":
        if MAN.exists(): raise SystemExit("already locked")
        if q.OOS.exists(): raise SystemExit("new QQQ data present")
        MAN.write_text(json.dumps({"locked": now(), "sha256": {f.name: h(f) for f in FILES}}, indent=1)); print("locked", h(MAN))
    else:
        locked(); MAN2 = ROOT / "MANIFEST_006_stage2.json"; pick = lambda: {f.name: h(f) for f in (MAN, RES / "six_stage0.json", RES / "six_stage1.json")}
        if (RES / f"six_{mode}.json").exists(): raise SystemExit(f"{mode} already run")
        if mode == "stage2" and json.loads(MAN2.read_text())["sha256"] != pick(): raise SystemExit("WINNER LOCK BROKEN")
        if mode == "lock2":
            if MAN2.exists(): raise SystemExit("winner already locked")
            MAN2.write_text(json.dumps({"locked": now(), "winner": json.loads((RES / "six_stage1.json").read_text())["winner"], "sha256": pick()}, indent=1)); print("winner locked", h(MAN2))
        elif mode == "stage0":
            d = q.daily(DATA / "SPY_daily_2007_2026.parquet").index; M = Market("SPY"); v = pd.read_csv(ROOT / "data/vix_full.csv"); e = pd.DatetimeIndex([z for z in d if z >= pd.Timestamp("2023-10-02") and z not in q.HALF]); save("stage0", {"stage2_active": int(M.on[M.keep].sum()), "stage2_days": int(M.keep.sum()), "stage3_active_to_date": int(vix_on(e).sum()), "stage3_days_counted": len(e), "counted_to": str(e[-1].date()), "last_vix": v.date.iloc[-1]})
        elif mode == "stage1":
            z = json.loads((RES / "six_stage0.json").read_text()); use = [i for i in range(6) if i != 3 or min(z["stage2_active"], z["stage3_active_to_date"]) >= 250]; M = Market("QQQ"); g, t, a = score(M); S = sharpe(g - t * TRIP); best = max(use, key=lambda i: S[i]); ok = best != 0 and (g - t * TRIP)[best].mean() > 0
            r = np.random.default_rng(SEED); B = 1000; top, each = [], []
            for _ in range(B): gg, tt, _a = score(M, r.integers(0, 2, M.step.shape) * 2. - 1); x = sharpe(gg - tt * TRIP); each.append(x); top.append(max(x[i] for i in use))
            each = np.array(each); C = np.corrcoef(g - t * TRIP); save("stage1", {"days": int(g.shape[1]), "from_to": [str(M.u[M.keep][0].date()), str(M.u[-1].date())], "versions": [line(NAMES[i], g[i], t[i], a[i], M) for i in use], "winner": NAMES[best] if ok else "NONE", "best_by_sharpe": NAMES[best], "p_best_of_all_vs_coin": float((1 + (np.array(top) >= S[best]).sum()) / (B + 1)), "coin_best_sharpe_mean": float(np.mean(top)), "p_each_vs_coin": {NAMES[i]: float((1 + (each[:, i] >= S[i]).sum()) / (B + 1)) for i in use}, "correlation_with_current_rule": {NAMES[i]: round(float(C[0, i]), 2) for i in use}})
        elif mode == "stage2":
            w = json.loads((RES / "six_stage1.json").read_text())["winner"]
            if w == "NONE": raise SystemExit("no winner: stage 2 is not run")
            i = NAMES.index(w); M = Market("SPY"); g, t, a = score(M); x = g - t * TRIP; y = M.u.year[M.keep]; p = boot(x[i]); c = {"net_above_zero_p<=0.10": bool(x[i].mean() > 0 and p <= .10), "sharpe_above_current": bool(sharpe(x[i]) > sharpe(x[0])), "positive_without_2008": bool(x[i][y != 2008].mean() > 0)}
            save("stage2", {"winner": w, "days": int(g.shape[1]), "result": line(w, g[i], t[i], a[i], M), "current_rule": line(NAMES[0], g[0], t[0], a[0], M), "p_bootstrap": p, "net_without_2008": [float(x[i][y != 2008].mean()), q.t(x[i][y != 2008])], "checks": c, "VERDICT": "CONFIRMED" if all(c.values()) else "NOT CONFIRMED"})