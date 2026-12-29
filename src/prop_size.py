"""Noise band only, FTMO 2-Step: how the amount per trade and the account size change the outcome. Exploratory.
Three years, one account at a time, at most four accounts, each run with its own true edge around the setting (ftmo_mc.py).
Later days = the 804 out-of-sample days. Earlier days = 2018-2023 with the average day moved to the later, lower edge, so that only the pattern of days differs.
The first version of this file gave each phase a one-year limit that FTMO does not have, which marked down small sizes."""
import json, numpy as np, prop_sim as p, ftmo_mc as m, qday as q
H = p.history(); D = {"later": m.prep(H["noise band, final test"]), "earlier": m.prep(H["6 noise band"])}; mu, se = D["later"][3:]; S = (100, 125, 150, 175, 200, 225, 250, 300, 350, 400); out = {"size": {}, "limit_days": {}, "account": {}}
def line(C, paid): c, y = C[:, -1], C[:, 252]; return {"ahead": float((c > 0).mean()), "median": float(np.median(c)), "mean": float(c.mean()), "lose_all": float((c <= c.min() + 1).mean()), "paid": float((paid > 0).mean()), "ahead_1y": float((y > 0).mean()), "p95": float(np.percentile(c, 95))}
show = lambda n, r: print(f"  {n:22s} ahead {100*r['ahead']:3.0f}% median {r['median']:+7.0f} mean {r['mean']:+7.0f} paid {100*r['paid']:3.0f}% lose every fee {100*r['lose_all']:3.0f}% ahead after 1 year {100*r['ahead_1y']:3.0f}%", flush=True)
for k, d in D.items(): out["limit_days"][k] = {z: int((d[1] * z / 100 <= -500).sum()) for z in S}; print(k, "days", len(d[0]), "that break the 5% daily limit, by $k per trade", out["limit_days"][k], "worst points bp", np.sort(d[1])[:4].round(0))
for k, d in D.items():
    for e, share in (("full", 1.), ("half", .5), ("none", 0.)):
        r = np.random.default_rng(11); a = m.draw(d, share * mu + (se * r.standard_normal(m.N) if share else 0.), r); print(k, "days, edge", e)
        for z in S: C, _b, _f, paid = m.run(d, *a, size=z, most=4); out["size"][f"{k}|{e}|{z}"] = line(C, paid); show(f"${z}k", out["size"][f"{k}|{e}|{z}"])
        if e == "half": print("  plain loop, largest gap", m.gap(d, a, size=175, most=4))
        for n, scale, most in (("$100k x4", 1, 4), ("$200k x2, same money", 2, 2), ("$200k x4, double", 2, 4)): C, _b, _f, paid = m.run(d, *a, size=175, most=most, scale=scale); out["account"][f"{k}|{e}|{n}"] = line(C, paid); show(n, out["account"][f"{k}|{e}|{n}"])
# The same four fees spent in different ways, $175k a trade on $100k accounts. All accounts take the same trades, so they differ only in when they start.
def account(d, i, shift, ok, start, size=175):
    """One account per run from its own start day, never replaced. Returns cash at the end (0 if never bought), and the days it passed phase 1, was first paid and was closed."""
    x, low, act = d[:3]; F, K, n = m.F, size * 1000 / 1e4, len(i); fee = float(F["fee"]); bal, days, clock = np.zeros(n), np.zeros(n), np.zeros(n); ph, first = np.ones(n, int), np.ones(n, bool); goal = np.array([np.inf, *F["targets"], np.inf]); far = np.full(n, 10**6); p1, pd1, end = far.copy(), far.copy(), far.copy(); cash = np.where(start < m.T, -fee, 0.)
    for t in range(m.T):
        j = i[:, t]; a = act[j]; on = (ph > 0) & (t >= start); X, W = np.where(a, x[j] - shift, 0) * K, np.where(a, low[j] - shift, 0) * K; W = np.minimum(W, X); dead = on & ((bal + W <= -F["dd"]) | (W <= -F["daily"])); live = on & ~dead; end = np.where(dead, t, end); ph = np.where(dead, 0, ph)
        bal = np.where(live, bal + X, bal); days += live & a; clock += live; up = live & (ph < 3) & (bal >= goal[ph]) & (days >= F["mind"]); pay = live & (ph == 3) & (clock >= 10) & (bal > 100); got = pay & ok[:, t]; cash += np.where(got, bal * F["split"] + np.where(first, fee, 0), 0); first &= ~pay
        p1 = np.where(up & (ph == 1), t, p1); pd1 = np.where(got & (pd1 > m.T), t, pd1); ph = ph + up; z = up | pay; bal, days, clock = np.where(z, 0, bal), np.where(z, 0, days), np.where(z, 0, clock)
    return cash, p1, pd1, end
def one_then_rest(d, a, when, total=4):
    """One account at a time until one of them reaches the event, then all the remaining fees at once."""
    n = len(a[0]); start, left, cash, go = np.zeros(n, int), np.full(n, total), np.zeros(n), np.ones(n, bool)
    for _ in range(total):
        c, p1, pd1, end = account(d, *a, np.where(go, start, 10**6)); cash += c; left -= go & (start < m.T); ev = {"phase 1": p1, "payout": pd1}[when]; hit = go & (ev < m.T); c2 = account(d, *a, np.where(hit, ev + 1, 10**6))[0]; cash += c2 * left * hit; go = go & ~hit & (end < m.T); start = np.where(go, end + 1, start)
    return cash
out["ways"] = {}
for k, d in D.items():
    for e, share in (("full", 1.), ("half", .5), ("none", 0.)):
        r = np.random.default_rng(23); a = m.draw(d, share * mu + (se * r.standard_normal(m.N) if share else 0.), r); z = np.zeros(m.N, int); C = m.run(d, *a, most=1)[0][:, -1]; one = account(d, *a, z)[0]; print(k, "days, edge", e, "| four fees, $2,540 | check against ftmo_mc, largest gap", float(np.abs(C - one).max()))
        W = {"one at a time": m.run(d, *a, most=4)[0][:, -1], "four at once": 4 * one, "one a quarter": sum(account(d, *a, z + 63 * b)[0] for b in range(4)), "rest after phase 1": one_then_rest(d, a, "phase 1"), "rest after payout": one_then_rest(d, a, "payout")}
        for n, c in W.items(): v = {"mean": float(c.mean()), "median": float(np.median(c)), "ahead": float((c > 0).mean()), "lose_all": float((c <= -2539).mean()), "p95": float(np.percentile(c, 95)), "se": float(c.std() / m.N**.5)}; out["ways"][f"{k}|{e}|{n}"] = v; print(f"  {n:20s} mean {v['mean']:+7.0f} (se {v['se']:.0f}) median {v['median']:+7.0f} ahead {100*v['ahead']:3.0f}% lose all four {100*v['lose_all']:3.0f}% best 5% above {v['p95']:+7.0f}", flush=True)
(q.RES / "prop_size.json").write_text(json.dumps(out, indent=1))
