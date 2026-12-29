"""Monte Carlo of the cash a trader ends up with on FTMO $100k 2-Step accounts, one account at a time for three years.
Each run draws 10-day blocks of out-of-sample days (profit, worst point inside the day, trades) and its own true edge from the uncertainty of the measured one.
A closed account is replaced the next day for a new fee. Every payout owed arrives with probability 95%. Results: results/ftmo_mc.json and ftmo_mc_*.csv"""
import json, numpy as np, pandas as pd, prop_sim as p, qday as q
F, SIZE, N, T, L, ARRIVE, SEED = p.FIRMS["FTMO 2-Step 100K"], 250, 10000, 756, 10, .95, 20261229
g, w, t = p.history()["noise band, final test"]; act = t > 0; x = g - t * F["cost"]; low = np.where(act, np.minimum(w - t * F["cost"], x), 0); n, mu, se = len(x), x.mean(), x.std(ddof=1) / len(x)**.5; K = SIZE * 1000 / 1e4
def draw(share, r):
    b = -(-T // L); i = ((r.integers(0, n, (N, b))[:, :, None] + np.arange(L)).reshape(N, -1)[:, :T]) % n; edge = share * mu + se * r.standard_normal(N); return i, (mu - edge) / act.mean(), r.random((N, T)) < ARRIVE, edge
def run(i, shift, ok):
    """All runs side by side. phase 1, 2 = challenge, 3 = funded."""
    m = len(i); bal, cash, days, clock = np.zeros(m), np.full(m, -float(F["fee"])), np.zeros(m), np.zeros(m); ph, first = np.ones(m, int), np.ones(m, bool); bought, funded, paid = np.ones(m, int), np.zeros(m, int), np.zeros(m, int); C = np.empty((m, T + 1)); C[:, 0] = cash; goal = np.array([0, *F["targets"], np.inf])
    for d in range(T):
        j = i[:, d]; a = act[j]; X, W = np.where(a, x[j] - shift, 0) * K, np.where(a, low[j] - shift, 0) * K; W = np.minimum(W, X); dead = (bal + W <= -F["dd"]) | (W <= -F["daily"]); live = ~dead
        bal = np.where(live, bal + X, 0); days = np.where(live, days + a, 0); clock = np.where(live, clock + 1, 0); up = live & (ph < 3) & (bal >= goal[ph]) & (days >= F["mind"]); pay = live & (ph == 3) & (clock >= 10) & (bal > 100); got = pay & ok[:, d]
        cash = cash + np.where(got, bal * F["split"] + np.where(first, F["fee"], 0), 0) - np.where(dead, F["fee"], 0); paid += got; first = np.where(dead, True, first & ~pay); funded += up & (ph == 2); bought += dead; ph = np.where(dead, 1, ph + up); reset = up | pay; bal, days, clock = np.where(reset, 0, bal), np.where(reset, 0, days), np.where(reset, 0, clock); C[:, d + 1] = cash
    return C, bought, funded, paid
def slow(i, shift, ok):
    """The same rules for one run, written as a plain loop, to check the fast version."""
    cash, bal, days, clock, ph, first, out = -F["fee"], 0., 0, 0, 1, True, []; out.append(cash)
    for d, j in enumerate(i):
        X = (x[j] - shift) * K if t[j] > 0 else 0.; W = min((low[j] - shift) * K, X) if t[j] > 0 else 0.
        if bal + W <= -10000 or W <= -5000: cash -= F["fee"]; bal, days, clock, ph, first = 0., 0, 0, 1, True
        else:
            bal += X; days += t[j] > 0; clock += 1
            if ph < 3:
                if bal >= (10000 if ph == 1 else 5000) and days >= 4: ph += 1; bal, days, clock = 0., 0, 0
            elif clock >= 10 and bal > 100:
                if ok[d]: cash += .8 * bal + (F["fee"] if first else 0)
                first = False; bal, days, clock = 0., 0, 0
        out.append(cash)
    return out
r = np.random.default_rng(SEED); out = {"runs": N, "days": T, "per_trade": SIZE * 1000, "measured_edge_bp_a_day": mu, "standard_error_bp": se, "arrive": ARRIVE}; P = [5, 25, 50, 75, 95]
for name, share in (("full", 1.), ("half", .5)):
    i, s, ok, edge = draw(share, r); C, bought, funded, paid = run(i, s, ok); gap = max(np.abs(C[k] - slow(i[k], s[k], ok[k])).max() for k in range(300)); D = (np.maximum.accumulate(np.c_[np.zeros(N), C], 1)[:, 1:] - C).max(1); Q = np.percentile(C, P, axis=0); y = [252, 504, 756]
    pd.DataFrame(np.c_[np.arange(T + 1), Q.T, C.mean(0), C[:60].T].round(0).astype(int), columns=["day", *[f"p{k}" for k in P], "mean", *[f"run{k}" for k in range(1, 61)]]).to_csv(q.RES / f"ftmo_mc_{name}.csv", index=False)
    out[name] = {"loop_check_largest_gap": float(gap), "edge_below_zero": float((edge < 0).mean()), "ahead_after_1_2_3_years": [float((C[:, k] > 0).mean()) for k in y], "median_after_1_2_3_years": [float(np.median(C[:, k])) for k in y], "mean_after_1_2_3_years": [float(C[:, k].mean()) for k in y], "p5_p25_p75_p95_after_3_years": [float(Q[k, -1]) for k in (0, 1, 3, 4)], "accounts_bought_mean_p95": [float(bought.mean()), float(np.percentile(bought, 95))], "funded_mean": float(funded.mean()), "never_paid": float((paid == 0).mean()), "worst_cash": float(C.min()), "worst_cash_p5": float(np.percentile(C.min(1), 5)), "deepest_fall_median_p95": [float(np.median(D)), float(np.percentile(D, 95))], "mean_standard_error": float(C[:, -1].std() / N**.5)}
(q.RES / "ftmo_mc.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))