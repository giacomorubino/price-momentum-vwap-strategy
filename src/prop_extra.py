"""Follow-up checks on prop_sim: equal quality (Sharpe) for every version, best day removed, a plain random walk against theory, several attempts, payout risk."""
import json, numpy as np, prop_sim as p, qday as q
hist = p.history(); out = {}
print("A. same quality for all: Sharpe 0 / 0.5 / 1, size chosen at 0.5. EV $ (pass %)")
for fn in ("Topstep 50K", "Tradeify Select 50K", "FTMO 2-Step 100K"):
    F = p.FIRMS[fn]
    for n, h in hist.items():
        b = max((p.run(F, h, z, .5) for z in F["sizes"]), key=lambda r: r["ev"]); r = {S: p.run(F, h, b["size"], S) for S in (0., .5, 1.)}; out[f"A|{fn}|{n}"] = {str(k): v for k, v in r.items()}; print(f"  {fn:22s}{n:26s} ${b['size']}k " + " | ".join(f"{S}: {v['ev']:+.0f} ({100*v['p_pass']:.0f}%) {v['months']:.0f}mo" for S, v in r.items()), flush=True)
print("B. noise band final test with 9 Apr 2025 set to a flat day")
g, w, t = (v.copy() for v in hist["noise band, final test"]); i = int(np.argmax(g)); print("  removed gross bp", round(g[i])); g[i] = w[i] = t[i] = 0
for fn, F in p.FIRMS.items():
    b = max((p.run(F, (g, w, t), z, "half") for z in F["sizes"]), key=lambda r: r["ev"]); r = p.run(F, (g, w, t), b["size"], "full"); out["B|" + fn] = r; print(f"  {fn:24s} ${b['size']}k full: pass {100*r['p_pass']:.0f}% EV {r['ev']:+.0f} | half EV {b['ev']:+.0f}")
print("C. plain random walk, no costs, no daily limit, $500 a day: pass rate against theory (first target 10 of 20, second 10 of 15 = 33%; discrete steps and one-year limit pull it off)")
r = np.random.default_rng(3); z = r.normal(0, 50, 5000); F = dict(p.FIRMS["FTMO 2-Step 100K"], daily=None, cost=0, sizes=[100]); h = (z, np.minimum(z, 0), np.ones(5000)); p.H = 2520; print("  ", {k: round(v, 3) for k, v in p.run(F, h, 100, "none").items()}); p.H = 252
print("D. FTMO 2-Step, 1 to 10 attempts one after another: chance of being ahead overall, and median")
r = np.random.default_rng(5)
for n in ("5 half-hour checks", "6 noise band", "noise band, final test"):
    F = p.FIRMS["FTMO 2-Step 100K"]; b = max((p.run(F, hist[n], z, "half") for z in F["sizes"]), key=lambda x: x["ev"])
    for e in ("none", "half", "full"): p.run(F, hist[n], b["size"], e); L = p.run.last; print(f"  {n:24s}{e:5s}" + " | ".join(f"{k}: ahead {100*(T>0).mean():.0f}% median {np.median(T):+.0f}" for k in (1, 3, 5, 10) for T in [r.choice(L, (20000, k)).sum(1)]))
print("E. noise band final test, FTMO 2-Step: EV if only this share of owed payouts arrives")
for rel in (1., .75, .5, .25): F = dict(p.FIRMS["FTMO 2-Step 100K"], rel=rel); print("  ", rel, {e: round(p.run(F, hist["noise band, final test"], 300, e)["ev"]) for e in ("none", "half", "full")})
(q.RES / "prop_extra.json").write_text(json.dumps(out, indent=1))