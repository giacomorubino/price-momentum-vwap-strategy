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
(q.RES / "prop_size.json").write_text(json.dumps(out, indent=1))
