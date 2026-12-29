"""Follow-up checks on prop_sim: equal quality (Sharpe) for every version, best day removed, a plain random walk against theory, payout risk, dearer trading."""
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
print("C. plain random walk, no costs, no daily limit, $500 a day, ten years: pass rate against theory (first target 10 of 20, second 10 of 15 = 33%; discrete steps pull it off a little)")
r = np.random.default_rng(3); z = r.normal(0, 50, 5000); F = dict(p.FIRMS["FTMO 2-Step 100K"], daily=None, cost=0, sizes=[100]); h = (z, np.minimum(z, 0), np.ones(5000)); OLD = p.H; p.H = 2520; print("  ", {k: round(v, 3) for k, v in p.run(F, h, 100, "none").items()}); p.H = OLD
print("E. noise band final test, FTMO 2-Step: EV if only this share of owed payouts arrives")
for rel in (1., .75, .5, .25): F = dict(p.FIRMS["FTMO 2-Step 100K"], rel=rel); print("  ", rel, {e: round(p.run(F, hist["noise band, final test"], 175, e)["ev"]) for e in ("none", "half", "full")})
print("F. noise band final test, FTMO 2-Step: EV if only the first payout ever arrives, and with 0.8bp more cost a round trip")
F = p.FIRMS["FTMO 2-Step 100K"]; h = hist["noise band, final test"]; g, w, t = h; st = p.stage
def once(F_, X, W, A, idx, target, funded, start):
    """The funded stage cut off after the first payout: later days are blanked once a run has been paid."""
    if not funded: return st(F_, X, W, A, idx, target, funded, start)
    N = p.N; bal, clock, paid, npay = np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N); live = np.ones(N, bool)
    for d in range(p.H): on = live & (d >= start); x, v = X[idx[:, d]], W[idx[:, d]]; dead = on & ((bal + v <= -F_["dd"]) | (v <= -F_["daily"])); live &= ~dead; on &= ~dead; bal = np.where(on, bal + x, bal); clock += on; ask = on & (clock >= 10) & (bal > 100); paid += np.where(ask, bal * F_["split"], 0); npay += ask; live &= ~ask
    return None, None, paid, npay
p.stage = once; print("   first payout only", {e: round(p.run(F, h, 175, e)["ev"]) for e in ("none", "half", "full")}); p.stage = st
def dear(e): x = p.run(F, h, 175, e); act = t > 0; mu = (g - t * .8)[act].mean(); s_ = {"full": 0., "half": mu / 2, "none": mu}[e]; return p.run(F, (np.where(act, g - s_ - .8 * t, 0), np.where(act, w - s_ - .8 * t, 0), t), 175, "full")
print("   0.8bp more cost", {e: (round(v["ev"]), round(100 * v["p_pass"])) for e in ("none", "half", "full") for v in [dear(e)]})
(q.RES / "prop_extra.json").write_text(json.dumps(out, indent=1))