"""Plan 001. Run once after locking."""
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr, norm
import features as ft, core
from freeze import check
check(); K = 1000; g0 = np.random.default_rng(20261229)
days, g = ft.grids(); f, W, keep = ft.build(days, g, *ft.inputs()); f, W = f[keep], W[keep]; yr = np.asarray(f.index.year); o = yr >= 2012; Y = {k: f[k].values for k in ("ER1", "ER5")}; res = {}
print("days", len(f), "unseen test days", int(o.sum()))
print("=== DO CHOPPY AND TRENDING HOURS EXIST BEYOND LUCK?")
for k, st in (("ER1", 1), ("ER5", 5)):
    c = np.column_stack([core.flip_er(W, g0, st) for _ in range(300)]); q = [.05, .25, .5, .75, .95]
    print(k, "real mean %.4f sd %.4f" % (Y[k].mean(), Y[k].std()), "| coin-flip mean %.4f sd %.4f (95%% range of sd %.4f-%.4f)" % (c.mean(), c.std(0).mean(), *np.quantile(c.std(0), [.025, .975])), "| quantiles real", np.quantile(Y[k], q).round(3), "coin", np.quantile(c, q).round(3))
r = np.diff(np.log(W), axis=1); vr = lambda k: (r.reshape(len(r), -1, k).sum(2) ** 2).sum() / (r**2).sum()
print("variance ratio, 1-min moves summed over 5 / 10 / 50 minutes:", [round(vr(k), 3) for k in (5, 10, 50)], "(1 = random)"); print("same by day, median:", [round(float(np.median((r.reshape(len(r), -1, k).sum(2) ** 2).sum(1) / (r**2).sum(1))), 3) for k in (5, 10)])
coin = {k: np.column_stack([core.flip_er(W, g0, st) for _ in range(K)]) for k, st in (("ER1", 1), ("ER5", 5))}
for nm, cols in (("ROUND 1 (before the open)", ft.R1), ("ROUND 2 (by 2:55pm)", ft.R2)):
    X = f[cols].values; s = {k: core.score(X, Y[k][:, None], yr) for k in Y}; sh = {k: core.score(X, core.shifts(Y[k], K, g0), yr) for k in Y}; cf = core.score(X, coin["ER1"], yr); cf5 = core.score(X, coin["ER5"], yr); a = s["ER1"]; F = a["F"][:, 0]
    era = f.index < "2022-05-01"; e1, e2 = spearmanr(F[o & era], Y["ER1"][o & era])[0], spearmanr(F[o & ~era], Y["ER1"][o & ~era])[0]; by = a["rho_by_year"][:, 0]
    p = {k: core.pval(s[k]["skill"][0], sh[k]["skill"]) for k in Y}; pb = core.pval(a["bacc"][0], sh["ER1"]["bacc"]); pc, pr = core.pval(a["skill"][0], cf["skill"]), core.pval(a["rho"][0], cf["rho"])
    G = {"1 beats simple guesses": a["skill"][0] > 0 and p["ER1"] <= .0125, "2 beats coin-flip market": pc <= .0125 and pr <= .0125, "3 choppy or not": a["bacc"][0] >= .52 and pb <= .0125, "4 not price bounce (ER5)": s["ER5"]["skill"][0] > 0 and p["ER5"] <= .05, "5 not one lucky spell": (by > 0).sum() >= 9 and e1 > 0 and e2 > 0}
    print(f"\n=== {nm}")
    for k in Y: z = s[k]; print(f"{k}: skill {z['skill'][0]*100:+.2f}% (vs long-run avg {z['vs_longrun'][0]*100:+.2f}%, vs 60-day avg {z['vs_60day'][0]*100:+.2f}%), shift p {p[k]:.4f}; within-year rank corr {z['rho'][0]:+.3f} (shift p {core.pval(z['rho'][0], sh[k]['rho']):.4f}); balanced accuracy {z['bacc'][0]*100:.1f}%")
    print(f"balanced accuracy p {pb:.4f} | coin-flip market: skill p {pc:.4f} (coin 97.5th pct {np.quantile(cf['skill'], .975)*100:+.2f}%), rank corr p {pr:.4f} (coin mean {cf['rho'].mean():+.3f}, 97.5th {np.quantile(cf['rho'], .975):+.3f}); ER5 vs coin skill p {core.pval(s['ER5']['skill'][0], cf5['skill']):.4f} rank p {core.pval(s['ER5']['rho'][0], cf5['rho']):.4f}")
    print("rank corr by year", dict(zip(core.OOS, by.round(3))), "| eras %+.3f, %+.3f" % (e1, e2))
    t = pd.DataFrame({"F": F[o], **{k: Y[k][o] for k in Y}}); b = t.groupby(pd.qcut(t.F, 5, labels=False))[["ER1", "ER5"]].mean().round(4); print("actual ER by fifth of forecast (0 = predicted choppiest):", b.to_dict("list"))
    nf = f.fomc.values == 0; print("without Fed days: rank corr %+.3f" % spearmanr(F[o & nf], Y["ER1"][o & nf])[0]); print("GATES", {k: bool(v) for k, v in G.items()}, "=>", "PASS" if all(G.values()) else "FAIL"); res[nm] = {"gates": {k: bool(v) for k, v in G.items()}, "skill": a["skill"][0], "rho": a["rho"][0], "bacc": a["bacc"][0], "skill5": s["ER5"]["skill"][0]}
print("\n=== EACH PREDICTOR ALONE, all years, rank correlation"); P = []
for c in ft.R2:
    r1, r5 = spearmanr(f[c], Y["ER1"]), spearmanr(f[c], Y["ER5"]); P.append((c, r1[0], r1[1], r5[0], r5[1]))
d = pd.DataFrame(P, columns=["predictor", "ER1", "p1", "ER5", "p5"]).set_index("predictor")
for a in ("1", "5"): s = d["p" + a].sort_values(); d["holm" + a] = np.minimum(1, np.maximum.accumulate(s.values * np.arange(9, 0, -1))) if False else pd.Series(np.minimum(1, np.maximum.accumulate(s.values * np.arange(9, 0, -1))), s.index)
print(d.round(4).to_string()); json.dump(res, open(ft.ROOT / "results" / "verdict.json", "w"), indent=1, default=float)