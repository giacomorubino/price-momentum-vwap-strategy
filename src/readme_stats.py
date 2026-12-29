"""Numbers for the README: noise band only, backtest (QQQ, Jan 2018 - Sep 2023) and out-of-sample (Oct 2023 - Dec 2026).
Recomputes nothing about the rule: same positions as nb.py. Both periods use the cost model of plan 007 (3 cents a share per round trip plus the US sale fee).
python readme_stats.py stats | coinpart | coin | ftmo"""
import sys, json, numpy as np, pandas as pd, nb, qday as q, sixrule as s
CUT = {"backtest": False, "oos": True}
def series(final):
    b, D, d = nb.load("QQQ", final); P, m, _ = b.sides(); g = (P * m).sum(1); t = q.trades(P); x = g - t * (nb.CENTS / b.price[b.keep] * 1e4 + nb.FEE); return b, d, P, b.u[b.keep], g, t, x
def stats(u, d, P, g, t, x):
    r = x / 1e4; eq = np.cumprod(1 + r); pk = np.maximum.accumulate(np.r_[1, eq])[1:]; dd = 1 - eq / pk; n = len(r); yrs = n / 252; sr = r.mean() / r.std(ddof=1) * 252**.5; se = ((1 + .5 * (sr / 252**.5)**2) / n)**.5 * 252**.5; act = t > 0; z = x[act]; run = best = 0
    for v in dd: run = run + 1 if v > 0 else 0; best = max(best, run)
    c = d.close.sort_index(); bh = c.pct_change().reindex(u).to_numpy(); ok = np.isfinite(bh); oc = (d.close / d.open - 1).reindex(u).to_numpy(); H = c.pct_change()[u[0]:u[-1]].to_numpy(); be = np.cumprod(1 + H);  # holding QQQ counts every trading day, including days the strategy skips
    B = bh[ok]; up, dn = z[z > 0].sum(), -z[z < 0].sum()
    return {"from": str(u[0].date()), "to": str(u[-1].date()), "days": n, "total_return": eq[-1] - 1, "cagr": eq[-1]**(1 / yrs) - 1, "vol": r.std(ddof=1) * 252**.5, "sharpe": sr, "sharpe_ci": [sr - 1.96 * se, sr + 1.96 * se], "sortino": r.mean() / np.mean(np.minimum(r, 0)**2)**.5 * 252**.5, "max_dd": dd.max(), "dd_days": best, "calmar": (eq[-1]**(1 / yrs) - 1) / dd.max(), "mean_net_bp": x.mean(), "mean_gross_bp": g.mean(), "cost_bp": (g - x).mean(), "t": q.t(x), "p_boot": s.boot(x), "win_rate": (z > 0).mean(), "profit_factor": up / dn, "avg_win": z[z > 0].mean(), "avg_loss": z[z < 0].mean(), "active": act.mean(), "in_market": (P != 0).mean(), "trips": t.mean(), "best": x.max(), "worst": x.min(), "skew": float(pd.Series(x).skew()), "corr_qqq_open_to_close": float(np.corrcoef(x, oc)[0, 1]), "corr_qqq_close_to_close": float(np.corrcoef(x[ok], B)[0, 1]), "net_at_half_bp_a_trip": (g - .5 * t).mean(), "sharpe_at_half_bp_a_trip": float(s.sharpe(g - .5 * t)), "qqq_hold_sharpe_price_only": H.mean() / H.std(ddof=1) * 252**.5, "qqq_hold_max_dd": float((1 - be / np.maximum.accumulate(np.r_[1, be])[1:]).max()), "without_best_1pct_bp": np.sort(x)[:-max(1, n // 100)].mean()}
mode = sys.argv[1]
if mode == "stats":
    out, rows = {}, []
    for k, f in CUT.items(): b, d, P, u, g, t, x = series(f); out[k] = {a: (float(v) if np.isscalar(v) and not isinstance(v, str) else v) for a, v in stats(u, d, P, g, t, x).items()}; rows.append(pd.DataFrame({"date": u.strftime("%Y-%m-%d"), "period": k, "gross_bp": g, "round_trips": t, "net_bp": x}))
    pd.concat(rows).to_csv(q.RES / "readme_days.csv", index=False, float_format="%.6g"); (q.RES / "readme_stats.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
elif mode == "coinpart":
    # coinpart oos 0 10000 repeats the plan 007 test seed for seed; the backtest is split over seeds 1-10 of 1,000 markets each
    k, part, n = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); b, d, P, u, g, t, x = series(CUT[k]); r = np.random.default_rng(nb.SEED + part); c = np.empty(n)
    for i in range(n): Pf, mf, _ = b.sides(r.integers(0, 2, b.step.shape) * 2. - 1); c[i] = (Pf * mf).sum(1).mean()
    np.savetxt(q.RES / f"_coin_{k}_{part}.txt", c); print("done", k, part)
elif mode == "coin":
    J = json.loads((q.RES / "readme_stats.json").read_text()); out = {}
    for k in CUT:
        c = np.concatenate([np.loadtxt(f) for f in sorted(q.RES.glob(f"_coin_{k}_*.txt"))]); g = J[k]["mean_gross_bp"]
        if len(c) != 10000: q.stop(f"{k}: {len(c)} markets")
        out[k] = {"markets": len(c), "strategy_gross_bp": g, "coin_mean": float(c.mean()), "coin_sd": float(c.std()), "coin_p95": float(np.percentile(c, 95)), "coin_max": float(c.max()), "beaten": float((c < g).mean()), "p": float((1 + (c >= g - 1e-9).sum()) / (len(c) + 1))}; pd.Series(c).round(4).to_csv(q.RES / f"readme_coin_{k}.csv", index=False, header=["gross_bp"])
    (q.RES / "readme_coin.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
elif mode == "ftmo":
    import prop_sim as p, ftmo_mc as mc
    h = p.history()["noise band, final test"]; F = p.FIRMS["FTMO 2-Step 100K"]; Z = mc.SIZE; out = {}; D = mc.prep(h)
    for e, share in (("full", 1.), ("half", .5), ("none", 0.)):
        # 100,000 accounts: five batches of 20,000 from prop_sim. at_most: up to k accounts, one after another, inside the same three years (ftmo_mc)
        B = [(p.run(F, h, Z, e, seed), p.run.last) for seed in range(7, 12)]; L = np.concatenate([b[1] for b in B]); a = {k: float(np.mean([b[0][k] for b in B])) for k in ("size", "p_pass", "p_paid", "cost", "ev", "months", "paid_if_pass")}; a |= {"accounts": len(L), "se": float(L.std() / len(L)**.5), "median": float(np.median(L)), "p95": float(np.percentile(L, 95)), "p_profit": float((L > 0).mean()), "p_lose_fee": float((L <= -F["fee"] + 1).mean()), "avg_win": float(L[L > 0].mean())}
        S = {k: [] for k in (1, 2, 4, 6)}; n = {k: [] for k in S}
        for seed in range(17, 22):
            dr = mc.draw(D, share * D[3], np.random.default_rng(seed), 20000)
            for k in S: C, bought, _f, _p = mc.run(D, *dr, most=k); S[k].append(C[:, -1]); n[k].append(bought.mean())
        a["at_most"] = {k: {"ahead": float((c > 0).mean()), "median": float(np.median(c)), "mean": float(c.mean()), "se": float(c.std() / len(c)**.5), "lose_every_fee": float((c <= -k * F["fee"] + 1).mean()), "bought": float(np.mean(n[k]))} for k in S for c in [np.concatenate(S[k])]}; out[e] = a; np.savetxt(q.RES / f"readme_ftmo_{e}.csv", L[:20000], fmt="%.0f"); print(e, json.dumps(a, indent=1), flush=True)
    g, w, t = h; X = (g - t * F["cost"]) * Z / 10; W = np.minimum(w - t * F["cost"], g - t * F["cost"]) * Z / 10; W = np.where(t > 0, W, 0); u = pd.read_csv(q.RES / "nb_final_days.csv").date; bal, ph, days, npay, clock, cash, att = 0., 1, 0, 0, 0, -F["fee"], 1; rows, ev = [], [[u[0], "start", 1]]
    for i in range(len(X)):
        shown = (att, ph)
        dead = bal + W[i] <= -F["dd"] or W[i] <= -F["daily"]; note = ""
        if dead: note = f"account {att} closed in phase {ph}"; end = bal; bal, ph, days, npay, clock, att = 0., 1, 0, 0, 0, att + 1; cash -= F["fee"]
        else:
            bal += X[i]; end = bal; days += t[i] > 0; clock += 1
            if ph < 3 and bal >= F["targets"][ph - 1] and days >= F["mind"]: note = f"account {att} passed phase {ph}"; ph += 1; bal, days, clock = 0., 0, 0
            elif ph == 3 and clock >= 10 and bal > 100: pay = bal * F["split"] + (F["fee"] if npay == 0 else 0); cash += pay; note = f"payout {pay:.0f}"; npay += 1; bal, clock = 0., 0
        rows.append([u[i], *shown, round(end), round(cash)])
        if note: ev.append([u[i], note, round(cash)])
    pd.DataFrame(rows, columns=["date", "account", "phase", "balance", "cash"]).to_csv(q.RES / "readme_ftmo_replay.csv", index=False); out["replay"] = {"cash": cash, "accounts": att, "events": ev}; (q.RES / "readme_ftmo.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))