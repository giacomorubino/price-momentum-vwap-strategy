"""Plan 007: the noise band alone, once, on unseen QQQ.  python nb.py open | lock | fetch | check | run | blind | relock
open = equality check on open years, prints no profit. fetch = optional download with the audited Polygon tool. check = counts and price checks only, then hashes the data."""
import sys, os, json, hashlib, datetime, importlib.util
from pathlib import Path
import numpy as np, pandas as pd
import qday as q, sixrule as s
ROOT, RES, OLD, NEWD = q.ROOT, q.RES, q.DATA, q.ROOT / "data" / "qqq_final"; MAN, DMAN, OPENED, OUT = ROOT / "MANIFEST_007.json", ROOT / "MANIFEST_007_data.json", RES / "nb_OPENED.txt", RES / "nb_final.json"
WARM0, FIRST, SPLIT, LAST, SPYEND = (pd.Timestamp(d) for d in ("2023-09-12", "2023-10-02", "2025-01-02", "2026-12-28", "2026-08-14")); CENTS, FEE, BETA, SEED, B = .03, .206, .80, 20261230, 10000
NEW = [NEWD / f"QQQ_1min_{y}.parquet" for y in (2024, 2025, 2026)] + [NEWD / "QQQ_daily_2024_2026.parquet"]; TOOL = ROOT.parent / "intraday-momentum" / "tools" / "fetch_polygon_minute.py"
now = lambda: datetime.datetime.now().isoformat(timespec="seconds"); h = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
CODE = [ROOT / "PLAN_007.md", ROOT / "PLAN_006.md", ROOT / "PLAN_005.md", Path(__file__).resolve(), ROOT / "src/sixrule.py", ROOT / "src/qday.py", ROOT / "src/sixblind.py", ROOT / "data/vix_full.csv", TOOL, OLD / "QQQ_1min_2023.parquet", OLD / "QQQ_daily_2018_2023.parquet", OLD / "SPY_daily_2007_2026.parquet"] + [OLD / f"SPY_1min_{y}.parquet" for y in range(2023, 2027)]
codelock = lambda: json.loads(MAN.read_text())["sha256"] == {f.name: h(f) for f in CODE}; datalock = lambda: json.loads(DMAN.read_text())["sha256"] == {f.name: h(f) for f in NEW}

class Band:
    """Prices as log distance from each day's first open. d = official daily bars, used for yesterday's close."""
    def __init__(b, D, d):
        b.u, b.V, b.note = D.u, D.V, D.note; lO = np.log(D.O); b.step = np.diff(np.c_[lO, np.log(D.C[:, -1])], axis=1); b.oc, b.ot, b.op = np.log(D.C) - lO, np.log(D.T) - lO, np.log(D.P) - lO; b.price = D.O[:, 0]
        i = np.searchsorted(s.f64(d.index), s.f64(D.u), side="left") - 1; b.prev = np.log(d.close.to_numpy(float)[np.maximum(i, 0)] / D.O[:, 0]); b.prev[i < 0] = np.nan; b.keep = np.arange(len(D.u)) >= 14
    def sides(b, f=None):
        g = 1. if f is None else f; o = np.c_[np.zeros(len(b.u)), np.cumsum(b.step * g, 1)[:, :-1]]; c, ty, p = o + b.oc * g, o + b.ot * g, o + b.op * g; k = s.SLOTS; cp = np.exp(c[:, k]); w = (np.cumsum(np.exp(ty) * b.V, 1) / np.maximum(np.cumsum(b.V, 1), 1e-9))[:, k]
        sg = s.before(np.abs(cp - 1)); up, dn = np.maximum(1., np.exp(b.prev))[:, None] * (1 + sg), np.minimum(1., np.exp(b.prev))[:, None] * (1 - sg); tie = np.abs(cp - w) * b.price[:, None] < 1e-9; z = np.where((cp > up) & (cp > w) & ~tie, 1., np.where((cp < dn) & (cp < w) & ~tie, -1., 0.)); z[~np.isfinite(sg)] = 0; j = np.searchsorted(k, np.arange(389), side="right") - 1; return np.where(j >= 0, z[:, np.maximum(j, 0)], 0.)[b.keep], np.diff(np.c_[p[:, 1:], c[:, -1]], axis=1)[b.keep] * 1e4, np.diff(np.c_[o[:, 1:], c[:, -1]], axis=1)[b.keep] * 1e4

def load(sym, final):
    """final=False: open years. final=True: the sealed window plus 14 warm-up days, from the 2023 file and the new files."""
    if not final: D = q.Days(*q.grid(sym, range(2018, 2024), pd.Timestamp("2018-01-01"), pd.Timestamp("2023-09-28"))); d = q.daily(OLD / "QQQ_daily_2018_2023.parquet"); return Band(D, d.sort_index()), D, d
    if sym == "SPY": D = q.Days(*q.grid("SPY", range(2023, 2027), WARM0, SPYEND)); d = q.daily(OLD / "SPY_daily_2007_2026.parquet").sort_index(); return Band(D, d), D, d
    q.DATA = OLD; u1, a1 = q.grid("QQQ", [2023], WARM0, pd.Timestamp("2023-12-31")); q.DATA = NEWD; u2, a2 = q.grid("QQQ", [2024, 2025, 2026], pd.Timestamp("2024-01-01"), LAST); q.DATA = OLD; D = q.Days(u1.append(u2), np.concatenate([a1, a2], 1)); d = pd.concat([q.daily(OLD / "QQQ_daily_2018_2023.parquet"), q.daily(NEW[3])]).sort_index(); return Band(D, d), D, d

def check():
    b, D, d = load("QQQ", True); x = d[(d.index >= FIRST) & (d.index <= LAST)].index; days = pd.DatetimeIndex(np.r_[D.u.values, q.HALF.values]).unique(); k = D.u >= FIRST; bad = q.bad_days(D, d) & k; raw = pd.concat([pd.read_parquet(f, columns=["high", "low", "vwap"]) for f in NEW[:3]]); out = float(((raw.vwap > raw.high * 1.0005) | (raw.vwap < raw.low * .9995)).mean()); n = int(k.sum())
    r = {"trading_days_in_daily_file": len(x), "usable_days": n, "warm_up_days": int((~k).sum()), "half_days_seen": D.note["half_days"], "unusable_other": D.note["too_few_bars"] + D.note["first_or_last_bar_missing"], "filled_bars": D.note["filled_bars"], "first": str(D.u[k][0].date()), "last": str(D.u[k][-1].date()), "days_failing_price_check": [str(z.date()) for z in D.u[bad]], "share_of_bar_averages_outside_the_bar": round(out, 4)}
    if len(x) != 813 or D.note["days"] != 813 + 14: q.stop(f"expected 813 trading days plus 14 warm-up days: {r}")
    if D.note["half_days"] != 9 or n < 796 or r["warm_up_days"] != 14 or bad.any() or out > .10: q.stop(str(r))
    why = files_ok(NEW[:3], q.daily(NEW[3]), pd.Timestamp("2024-01-01"), LAST, float(q.daily(OLD / "QQQ_daily_2018_2023.parquet").close.iloc[-1]))
    if why: q.stop(why)
    return b, r

def files_ok(files, new, lo, hi, before):
    """Faults that the grid cannot see: blank averages or volumes, adjusted prices, stray or missing days, wrong highs, lows or closes."""
    raw = pd.concat([pd.read_parquet(f, columns=["high", "low", "close", "volume", "vwap"]) for f in files]).sort_index(); n = raw.index.tz_convert("America/New_York"); m = np.asarray(n.hour * 60 + n.minute); day = n.tz_localize(None).normalize(); k = (day >= lo) & (day <= hi) & (m >= 570) & (m < np.where(day.isin(q.HALF), 780, 960)); raw, day = raw[k], day[k]; new = new.sort_index(); new = new[(new.index >= lo) & (new.index <= hi)]; last = raw.close.groupby(day).last()
    if not np.array_equal(s.f64(last.index), s.f64(new.index)): return "minute and daily files hold different days"
    blank = float((raw.vwap.isna() | ~(raw.volume > 0)).mean()); px = new[["open", "close"]].to_numpy(float) * 100; cents = float((np.abs(px - np.round(px)) < 1e-4).mean()); hi_, lo_ = raw.high.groupby(day).max().to_numpy() / new.high.to_numpy(float), raw.low.groupby(day).min().to_numpy() / new.low.to_numpy(float); gap = np.abs(np.log(last.to_numpy() / new.close.to_numpy(float)))
    if blank > .001: return f"blank averages or volumes in {blank:.2%} of bars"
    if cents < .98: return f"only {cents:.1%} of official prices are whole cents: prices look adjusted"
    if before and abs(np.log(new.open.iloc[0] / before)) > .10: return "first new open is over 10% from the last old close: prices look adjusted"
    if not (gap <= .02).all(): return f"last bar and official close differ by over 2% on {int((~(gap <= .02)).sum())} days"
    if not ((hi_ <= 1.005) & (lo_ >= .995)).all(): return "a bar high or low is outside the official range by over 0.5%"
    return ""

def verdict(whole, recent, coin, wrong, upper):
    core = whole <= .025 and coin <= .05 and wrong <= .05
    return "PASS" if core and recent <= .10 else "FADED" if core else "FAIL" if upper < 5 else "INCONCLUSIVE"

def report(b):
    P, m, mo = b.sides(); u = b.u[b.keep]; g = (P * m).sum(1); rt = q.trades(P); cost = rt * (CENTS / b.price[b.keep] * 1e4 + FEE); x = g - cost; n = len(x); se = q.sd1(x) / n**.5; rec = u >= SPLIT
    if not np.isfinite(x).all(): q.stop("non-finite result")
    r = np.random.default_rng(SEED); c = np.empty(B)
    for i in range(B): Pf, mf, _ = b.sides(r.integers(0, 2, b.step.shape) * 2. - 1); c[i] = (Pf * mf).sum(1).mean()
    w = np.array([(P * np.roll(m, k, 0)).sum() / n for k in range(1, n)]); mu = float(g.mean()); pc, pw = float((1 + (c >= mu - 1e-9).sum()) / (B + 1)), float((1 + (w >= mu - 1e-9).sum()) / n); p1, p2 = s.boot(x), s.boot(x[rec]); up = float(x.mean() + 1.645 * se)
    f = lambda z: [round(float(z.mean()), 2), round(q.t(z), 2), len(z)]; act = rt > 0; cum = np.r_[0, np.cumsum(x)]; best = np.sort(x)[::-1]
    return x, {"days": [n, str(u[0].date()), str(u[-1].date())], "VERDICT": verdict(p1, p2, pc, pw, up), "net_bp": f(x), "sd": round(q.sd1(x), 1), "p_whole": p1, "net_2025_26": f(x[rec]), "p_2025_26": p2, "p_coin": pc, "p_wrong_day": pw, "upper95": round(up, 2), "gross_bp": f(g),
        "reported_only": {"cost_bp": round(float(cost.mean()), 2), "net_at_1_cent": f(g - rt * (.01 / b.price[b.keep] * 1e4 + FEE)), "gross_first_price_fill": f((P * mo).sum(1)), "round_trips": round(float(rt.mean()), 2), "active_days": int(act.sum()), "net_per_active_day": f(x[act]), "win_rate_active": round(float((x[act] > 0).mean()), 3), "before_2025": f(x[~rec]), "by_half_year": {f"{y}H{hh}": f(z.to_numpy()) for (y, hh), z in pd.Series(x).groupby([u.year, (u.month > 6) + 1])}, "without_april_2025": f(x[~((u.year == 2025) & (u.month == 4))]), "without_best_1pct": f(best[max(1, n // 100):]), "longs_gross": round(float(np.where(P > 0, P * m, 0).sum(1).mean()), 2), "shorts_gross": round(float(np.where(P < 0, P * m, 0).sum(1).mean()), 2), "worst_day": round(float(x.min())), "worst_fall_from_peak": round(float((np.maximum.accumulate(cum) - cum).max()))}}

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "open":
        print("file check on the open years:", files_ok([OLD / f"QQQ_1min_{y}.parquet" for y in range(2018, 2024)], q.daily(OLD / "QQQ_daily_2018_2023.parquet"), pd.Timestamp("2018-01-01"), pd.Timestamp("2023-09-28"), None) or "passes"); b, D, d = load("QQQ", False); P, m, _ = b.sides(); g, t, _a = s.score(s.Market("QQQ")); print("open years, days", len(P), g.shape[1], "| largest difference from the plan 006 code: result %.1e bp, round trips %.1e" % (np.abs((P * m).sum(1) - g[5]).max(), np.abs(q.trades(P) - t[5]).max()))
    elif mode == "lock":
        if MAN.exists(): raise SystemExit("already locked")
        if NEWD.exists() or q.OOS.exists(): raise SystemExit("new QQQ data already present")
        MAN.write_text(json.dumps({"locked": now(), "sha256": {f.name: h(f) for f in CODE}}, indent=1)); print("locked", h(MAN))
    elif mode == "relock":
        a = ROOT / "AMENDMENTS.md"; k = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        if "plan 007" not in a.read_text(encoding="utf-8"): raise SystemExit("write the fix up in AMENDMENTS.md first")
        if DMAN.exists() and not datalock(): raise SystemExit("DATA CHANGED")
        for f in (MAN, OPENED, OUT, RES / "nb_final_days.csv"):
            if f.exists(): f.rename(f.with_name(f"{f.stem}_superseded_{k}{f.suffix}"))
        MAN.write_text(json.dumps({"relocked": now(), "sha256": {f.name: h(f) for f in CODE}}, indent=1)); print("relocked", h(MAN))
    else:
        if not MAN.exists() or not codelock(): raise SystemExit("LOCK MISSING OR BROKEN")
        if mode == "fetch":
            z = importlib.util.spec_from_file_location("fpm", TOOL); m = importlib.util.module_from_spec(z); z.loader.exec_module(m); m.OUT = NEWD; sys.argv = ["fetch", "QQQ", "2024-01-01", "2026-12-28"]; raise SystemExit(m.main())
        elif mode == "check":
            if DMAN.exists(): raise SystemExit("data already locked")
            print(json.dumps(check()[1], indent=1)); DMAN.write_text(json.dumps({"locked": now(), "sha256": {f.name: h(f) for f in NEW}}, indent=1)); print("data locked", h(DMAN))
        elif mode == "run":
            if not DMAN.exists() or not datalock(): raise SystemExit("DATA NOT LOCKED OR CHANGED")
            if "DATA" in os.environ: raise SystemExit("unset DATA")
            if OPENED.exists() or OUT.exists(): raise SystemExit("already opened once")
            b, r = check(); S, _D, _d = load("SPY", True); OPENED.write_text(now()); x, res = report(b); res["label_beyond_spy"] = "PENDING"; OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1)); u = b.u[b.keep]; P, m, _ = b.sides(); pd.DataFrame({"g": (P * m).sum(1), "t": q.trades(P), "net": x}, u.strftime("%Y-%m-%d")).to_csv(RES / "nb_final_days.csv", index_label="date", float_format="%.12g")
            Ps, ms, _ = S.sides(); y = pd.Series((Ps * ms).sum(1) - q.trades(Ps) * (CENTS / S.price[S.keep] * 1e4 + FEE), S.u[S.keep]); z = pd.concat([pd.Series(x, u), y], axis=1, join="inner").to_numpy(); v = z[:, 0] - BETA * z[:, 1]; res["label_beyond_spy"] = {"days": len(z), "correlation": round(float(np.corrcoef(z.T)[0, 1]), 2), "spy_net": [round(float(z[:, 1].mean()), 2), round(q.t(z[:, 1]), 2)], "qqq_minus_0.80_spy": [round(float(v.mean()), 2), round(q.t(v), 2)], "label": "HOLDS BEYOND SPY" if q.t(v) >= 1.645 else "MAY BE SHARED WITH SPY"}; OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res["label_beyond_spy"], indent=1))
        elif mode == "blind":
            if not OUT.exists(): raise SystemExit("run first")
            import subprocess; t = RES / "nb_daily_joined.parquet"; pd.concat([q.daily(OLD / "QQQ_daily_2018_2023.parquet"), q.daily(NEW[3])]).sort_index().to_parquet(t); f = RES / "nb_blind.csv"; subprocess.run([sys.executable.replace("pythonw", "python"), str(ROOT / "src/sixblind.py"), str(f), "2023-09-12", "2026-12-28", str(t), str(ROOT / "data/vix_full.csv"), str(OLD / "QQQ_1min_2023.parquet"), *map(str, NEW[:3])], check=True); a, c = pd.read_csv(RES / "nb_final_days.csv", index_col=0), pd.read_csv(f, index_col=0); ok = list(a.index) == list(c.index); print("same days", ok, len(a), "| largest difference: result %.1e bp, round trips %.1e" % (np.abs(a.g.to_numpy() - c.g6.to_numpy()).max(), np.abs(a.t.to_numpy() - c.t6.to_numpy()).max()) if ok else (len(a), len(c)))