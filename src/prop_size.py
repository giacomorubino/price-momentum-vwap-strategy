"""Noise band only, FTMO 2-Step 100K: how position size changes the outcome, and one-after-another attempts against identical copies. Exploratory."""
import numpy as np, prop_sim as p
h = p.history()["noise band, final test"]; F = p.FIRMS["FTMO 2-Step 100K"]; r = np.random.default_rng(11)
g, w, t = (v.copy() for v in h); i = int(np.argmax(g)); g[i] = w[i] = t[i] = 0
print("size | with 9 Apr 2025: half, full, none | without that day: half | EV (pass%, paid%, months)")
for z in (100, 150, 175, 200, 250, 300, 350, 400):
    c = {e: p.run(F, h, z, e) for e in ("half", "full", "none")}; d = p.run(F, (g, w, t), z, "half"); s = lambda v: f"{v['ev']:+.0f} ({100*v['p_pass']:.0f}%, {100*v['p_paid']:.0f}%, {v['months']:.0f})"
    print(f"${z}k | " + " | ".join(s(c[e]) for e in c) + " | " + s(d), flush=True)
print("four attempts, same money: one after another vs four identical copies. chance ahead, median, chance of losing all fees")
for z in (200, 300):
    for e in ("half", "full", "none"):
        p.run(F, h, z, e); L = p.run.last
        for name, T in (("in turn", r.choice(L, (20000, 4)).sum(1)), ("copies", 4 * L)): print(f"  ${z}k {e:5s}{name:8s} ahead {100*(T>0).mean():.0f}% median {np.median(T):+.0f} mean {T.mean():+.0f} lose all {100*(T<=-2540).mean():.0f}%", flush=True)