"""Prop firm challenges with the six versions' real day-by-day and within-day results. Exploratory: no verdict, no rule of any strategy is changed.
Days are drawn in 10-day blocks from history. Versions 1-6 use QQQ Jan 2018 - Sep 2023 (already studied, so flattering); 'noise band, final test' uses 2 Oct 2023 - 28 Dec 2026.
Every account is followed for three years from the day it is bought. No phase has a time limit of its own, because none of these firms sets one.
Edge settings shift the average on active days: full = as measured, half = half of it, none = zero after costs, costs = no skill, costs still paid."""
import sys, json, numpy as np, pandas as pd, sixrule as s, qday as q
N, H, L, SEED = 20000, 756, 10, 7
def paths(M, P, H_, L_):
    """Per scored day in bp: close, worst point and round trips. Worst point uses each minute's high or low against the position held."""
    c, _t, p = M.paths(); k = M.keep; P = P[k]; p, c = p[k], c[k]; m = np.diff(np.c_[p[:, 1:], c[:, -1]], axis=1); run = np.c_[np.zeros(len(P)), np.cumsum(P * m, 1)][:, :-1]; bad = np.where(P > 0, L_[k][:, 1:] - p[:, 1:], np.where(P < 0, H_[k][:, 1:] - p[:, 1:], 0.)); return (P * m).sum(1) * 1e4, np.minimum(0, np.minimum(run + P * bad, run)).min(1) * 1e4, q.trades(P)
def highlow(sym_years, lo, hi, folders):
    old = q.DATA; U, A = [], []
    for f, ys, a, b in folders: q.DATA = f; u, x = q.grid("QQQ", ys, a, b); U.append(u); A.append(x)
    q.DATA = old; u, a = U[0].append(U[1:]) if len(U) > 1 else U[0], np.concatenate(A, 1); half = u.isin(q.HALF); have = ~np.isnan(a[3]); ok = ~half & (have.sum(1) >= 380) & have[:, 0] & have[:, 389]; D = q.Days(u, a); lO = np.log(D.O[:, :1]); F = D.C; return np.log(np.where(np.isnan(a[1][ok]), F, a[1][ok])) - lO, np.log(np.where(np.isnan(a[2][ok]), F, a[2][ok])) - lO
def history():
    T = pd.Timestamp; M = s.Market("QQQ"); Ps, _p, _e = s.positions(M); hi, lo = highlow("QQQ", None, None, [(q.DATA, range(2018, 2024), T("2018-01-01"), T("2023-09-28"))]); out = {n: paths(M, P, hi, lo) for n, P in zip(s.NAMES, Ps)}
    import nb; b, D, d = nb.load("QQQ", True); P, _m, _o = b.sides(); full = np.zeros((len(b.u), 389)); full[b.keep] = P
    b.paths = lambda f=None: (lambda o: (o + b.oc, o + b.ot, o + b.op))(np.c_[np.zeros(len(b.u)), np.cumsum(b.step, 1)[:, :-1]]); hi, lo = highlow("QQQ", None, None, [(nb.OLD, [2023], nb.WARM0, T("2023-12-31")), (nb.NEWD, [2024, 2025, 2026], T("2024-01-01"), nb.LAST)]); out["noise band, final test"] = paths(b, full, hi, lo); return out
# account rules; money in $ except where a share of the account. cost = bp of traded value per round trip.
FIRMS = {
 "Topstep 50K": dict(acct=50000, targets=[3000], dd=2000, trail=True, lock=0, daily=None, cons=("raise", .55), mind=2, monthly=49, once=149, fee=0, split=.90, pay=("days", 5, 150, .5, 2000, 125), after0=True, rel=.90, cost=.5, sizes=[10, 15, 25, 50, 75, 100, 150, 200, 250, 300, 400]),
 "Tradeify Select 50K": dict(acct=50000, targets=[3000], dd=2000, trail=True, lock=0, lockf=100, daily=None, cons=("share", .40), mind=3, monthly=0, once=0, fee=174, split=.90, pay=("days", 5, 150, .5, 2500, 250), after0=True, floor0=100, rel=.78, cost=.5, sizes=[10, 15, 25, 50, 75, 100, 150, 200, 250, 300, 400]),
 "FTMO 2-Step 100K": dict(acct=100000, targets=[10000, 5000], dd=10000, trail=False, lock=None, daily=5000, cons=None, mind=4, monthly=0, once=0, fee=635, refund=True, split=.80, pay=("clock", 10), rel=.95, cost=.8, sizes=[30, 40, 50, 60, 75, 100, 125, 150, 175, 200, 250, 300, 350, 400, 500, 600]),
 "FTMO 1-Step 100K": dict(acct=100000, targets=[10000], dd=10000, trail=True, lock=None, daily=3000, cons=("share", .50), mind=2, monthly=0, once=0, fee=585, split=.90, pay=("clock", 10), rel=.95, cost=.8, sizes=[30, 40, 50, 60, 75, 100, 125, 150, 175, 200, 250, 300, 350, 400, 500, 600]),
 "FundedNext 2-Step 100K": dict(acct=100000, targets=[8000, 5000], dd=10000, trail=False, lock=None, daily=5000, cons=None, mind=5, monthly=0, once=0, fee=550, refund=True, split=.80, pay=("clock", 10), first=15, rel=.88, cost=.8, sizes=[30, 40, 50, 60, 75, 100, 125, 150, 175, 200, 250, 300, 350, 400, 500, 600])}
def draw(n, days, rng): b = -(-days // L); return ((rng.integers(0, n, (N, b))[:, :, None] + np.arange(L)).reshape(N, -1)[:, :days]) % n
def stage(F, X, W, A, idx, target, funded, start):
    """One evaluation phase (target set) or the funded account, from each run's own start day to the end of the three years. X, W = $ close and worst per historical day; A = traded that day."""
    z = np.zeros(N); bal, peak, best, used, days = z.copy(), z.copy(), z.copy(), z.copy(), z.copy(); live = np.ones(N, bool); done = np.zeros(N, bool); tdays = np.full(N, H); paid, npay, wins, clock, base = z.copy(), z.copy(), z.copy(), z.copy(), z.copy(); hard = np.full(N, -np.inf); lock = F.get("lockf", F["lock"]) if funded else F["lock"]
    for t in range(H):
        on = live & (t >= start)
        if not on.any(): continue
        i = idx[:, t]; x, w, a = X[i], W[i], A[i]; floor = (peak - F["dd"]) if F["trail"] else np.full(N, -float(F["dd"]))
        if F["trail"] and lock is not None: floor = np.minimum(floor, lock)
        floor = np.maximum(floor, hard); low = bal + w; dead = on & ((low <= floor) | (w <= -(F["daily"] or np.inf))); live &= ~dead; on &= ~dead; bal = np.where(on, bal + x, bal); peak = np.where(on, np.maximum(peak, bal), peak); used += on & a; days += on
        if not funded:
            best = np.where(on, np.maximum(best, x), best); goal = np.full(N, float(target)); ok = np.ones(N, bool)
            if F["cons"]: ok = best <= F["cons"][1] * np.maximum(bal, 1e-9) if F["cons"][0] == "share" else ok; goal = np.maximum(goal, best / F["cons"][1]) if F["cons"][0] == "raise" else goal
            win = on & (bal >= goal) & ok & (used >= F["mind"]); done |= win; tdays = np.where(win, t + 1, tdays); live &= ~win; tdays = np.where(dead, t + 1, tdays)
        else:
            P = F["pay"]
            if P[0] == "days": wins += on & (x >= P[2]); ask = on & (wins >= P[1]) & (bal > base) & (bal * P[3] >= P[5]); out = np.where(ask, np.minimum(bal * P[3], P[4]), 0.); ask &= bal - out > F.get("floor0", 0); out = np.where(ask, out, 0.); wins = np.where(ask, 0, wins); hard = np.where(ask, float(F.get("floor0", 0)), hard)
            else: clock += on; best = np.where(on, np.maximum(best, x), best); fair = best <= F["cons"][1] * np.maximum(bal, 1e-9) if F["cons"] else True; ask = on & (clock >= (np.where(npay == 0, F.get("first", P[1]), P[1]))) & (bal > 100) & fair; out = np.where(ask, bal, 0.); clock = np.where(ask, 0, clock); best = np.where(ask, 0., best); peak = np.where(ask, 0., peak)
            bal = bal - out; base = np.where(ask, bal, base); paid += out * F["split"]; npay += ask
    return done, tdays, paid, npay
def run(F, h, size, edge, seed=SEED):
    """size = traded value in thousand $. Returns money in and out per attempt."""
    g, w, t = h; cost = t * F["cost"]; x = g - cost; act = t > 0; mu = x[act].mean(); shift = (x.mean() - edge * x.std() / 252**.5) / act.mean() if isinstance(edge, float) else {"full": 0., "half": mu / 2, "none": mu, "costs": g[act].mean()}[edge]; k = size * 1000 / 1e4; X = np.where(act, x - shift, 0) * k; W = np.where(act, np.minimum(w - cost - shift, x - shift), 0) * k; r = np.random.default_rng(seed); ok = np.ones(N, bool); T = np.zeros(N); idx = draw(len(x), H, r)
    for tg in F["targets"]: d, td, _a, _b = stage(F, X, W, act, idx, tg, False, np.where(ok, T, H)); T = np.where(ok, td, T); ok &= d
    _d, _t, paid, npay = stage(F, X, W, act, idx, None, True, np.where(ok, T, H)); got = np.where(ok, paid * F["rel"], 0); fee = F["fee"] + F["monthly"] * np.ceil(T / 21) + np.where(ok, F["once"], 0); back = np.where(ok & (npay > 0), F["fee"], 0) * F.get("refund", False) * F["rel"]; net = got + back - fee; run.last = net; run.book = (X, W, act, idx)
    return dict(size=size, p_pass=float(ok.mean()), p_paid=float((ok & (npay > 0)).mean()), cost=float(fee.mean()), ev=float(net.mean()), se=float(net.std() / N**.5), median=float(np.median(net)), p_profit=float((net > 0).mean()), p95=float(np.percentile(net, 95)), months=float(T.mean() / 21), paid_if_pass=float(paid[ok].mean()) if ok.any() else 0.)
def slow(F, X, W, A, idx):
    """The same account rules for one run as a plain loop, to check the fast version."""
    n, fee, back, paid, npay, end, D = len(F["targets"]), F["fee"], 0., 0., 0, 0, idx; ph = 0; bal = peak = best = base = 0.; used = wins = clock = 0; hard = -np.inf; passed = False
    for t, i in enumerate(D):
        x, w = X[i], W[i]; lock = F.get("lockf", F["lock"]) if ph == n else F["lock"]; floor = peak - F["dd"] if F["trail"] else -F["dd"]
        if F["trail"] and lock is not None: floor = min(floor, lock)
        floor = max(floor, hard)
        if ph < n: end = t + 1
        if bal + w <= floor or (F["daily"] and w <= -F["daily"]): break
        bal += x; peak = max(peak, bal); used += bool(A[i])
        if ph < n:
            best = max(best, x); goal = F["targets"][ph]; fair = True
            if F["cons"] and F["cons"][0] == "share": fair = best <= F["cons"][1] * max(bal, 1e-9)
            if F["cons"] and F["cons"][0] == "raise": goal = max(goal, best / F["cons"][1])
            if bal >= goal and fair and used >= F["mind"]: ph += 1; passed = ph == n; bal = peak = best = base = 0.; used = wins = clock = 0
        else:
            P, out = F["pay"], 0.
            if P[0] == "days":
                wins += x >= P[2]; want = min(bal * P[3], P[4])
                if wins >= P[1] and bal > base and bal * P[3] >= P[5] and bal - want > F.get("floor0", 0): out = want; wins = 0; hard = float(F.get("floor0", 0))
            else:
                clock += 1; best = max(best, x)
                if clock >= (F.get("first", P[1]) if npay == 0 else P[1]) and bal > 100 and (not F["cons"] or best <= F["cons"][1] * max(bal, 1e-9)): out = bal; clock = 0; best = peak = 0.
            if out: bal -= out; base = bal; paid += out * F["split"]; npay += 1
    return (paid * F["rel"] if passed else 0) + (F["fee"] * F["rel"] if npay and F.get("refund") else 0) - F["fee"] - F["monthly"] * np.ceil(end / 21) - (F["once"] if passed else 0)
def cell(a):
    """One firm and one strategy: size chosen at half edge, then every edge setting at that size, and the check against the plain loop."""
    fn, n, h = a; F = FIRMS[fn]; best = max((run(F, h, z, "half") for z in F["sizes"]), key=lambda r: r["ev"]); row = {"firm": fn, "strategy": n, "size": best["size"], "half": best}
    for e in ("full", "none", "costs"): row[e] = run(F, h, best["size"], e); X, W, A, I = run.book; row[e]["loop_gap"] = float(max(abs(run.last[k] - slow(F, X, W, A, I[k])) for k in range(200)))
    return row
if __name__ == "__main__":
    from multiprocessing import Pool
    hist = history(); print("history, bp a day:"); [print(f"  {n:26s} days {len(v[0])} gross {v[0].mean():+.2f} sd {v[0].std():.0f} worst point avg {v[1].mean():.0f} trips {v[2].mean():.2f} active {(v[2]>0).mean():.2f}") for n, v in hist.items()]
    with Pool(6) as P: R = P.map(cell, [(fn, n, h) for fn in FIRMS for n, h in hist.items()], chunksize=1)
    for r in R: print(f"{r['firm']:24s}{r['strategy']:26s} size ${r['size']}k | " + " | ".join(f"{e}: pass {100*r[e]['p_pass']:.0f}% paid {100*r[e]['p_paid']:.0f}% EV {r[e]['ev']:+.0f} cost {r[e]['cost']:.0f}" for e in ("full", "half", "none", "costs")))
    print("largest gap against the plain loop, 600 runs a cell: $%.9f" % max(r[e]["loop_gap"] for r in R for e in ("full", "none", "costs"))); (q.RES / "prop_sim.json").write_text(json.dumps(R, indent=1))
