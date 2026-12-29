"""Plan 005: published VWAP flip rule, whole day, QQQ.  python qday.py train | lock | run   (DATA overrides the data folder)
Open years end 28 Sep 2023: train mode cuts every file there before anything is computed."""
import sys, os, json, hashlib, datetime
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parent.parent; RES = ROOT / "results"
DATA = Path(os.environ.get("DATA", ROOT.parent / "intraday-momentum" / "data" / "raw" / "polygon"))
OPEN_END = pd.Timestamp("2023-09-28"); FIRST, LAST = pd.Timestamp("2023-10-02"), pd.Timestamp("2026-12-28")
HALF = pd.to_datetime(["2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"])
SEED, NCOIN = 20261230, int(os.environ.get("NCOIN", 10000))
t = lambda v: float(np.mean(v) / np.std(v, ddof=1) * len(v) ** .5)

def stop(why): print("INVALID:", why); raise SystemExit("INVALID")

def grid(sym, years, lo, hi):
    """Columns 0..389 = bars stamped 9:30..3:59 New York. Rows outside lo..hi are dropped before anything else."""
    U, G = [], []
    for y in years:
        d = pd.read_parquet(DATA / f"{sym}_1min_{y}.parquet").sort_index(); n = d.index.tz_convert("America/New_York"); day = pd.DatetimeIndex(n.tz_localize(None).normalize()); k = (day >= lo) & (day <= hi); d, n, day = d[k], n[k], day[k]
        if d.index.duplicated().any(): stop(f"duplicated bars in {y}")
        c = np.asarray(n.hour * 60 + n.minute - 570); k = (c >= 0) & (c < 390); d, c, day = d[k], c[k], day[k]
        u = day.unique(); r = u.get_indexer(day); a = np.full((6, len(u), 390), np.nan)
        for j, f in enumerate(("open", "high", "low", "close", "volume", "vwap")): a[j][r, c] = d[f].to_numpy(float)
        U.append(u); G.append(a)
    return pd.DatetimeIndex(np.concatenate(U)), np.concatenate(G, 1)

class Days:
    def __init__(s, u, a):
        have = ~np.isnan(a[3]); half = u.isin(HALF); full = have.sum(1) >= 380; ends = have[:, 0] & have[:, 389]; ok = ~half & full & ends
        s.note = {"days": len(u), "half_days": int(half.sum()), "too_few_bars": int((~half & ~full).sum()), "first_or_last_bar_missing": int((~half & full & ~ends).sum()), "usable": int(ok.sum()), "filled_bars": int((~have[ok]).sum())}
        s.u = u[ok]; O, H, L, C, V, W = (z[ok] for z in a); F = pd.DataFrame(C).ffill(axis=1).to_numpy(); prev = np.c_[F[:, :1], F[:, :-1]]; g = np.isnan(C)
        s.O = np.where(g, prev, O); s.C = F; s.T = np.where(g, F, (H + L + C) / 3); s.V = np.nan_to_num(V); s.P = np.where(np.isnan(W), F, np.clip(W, np.where(g, F, L), np.where(g, F, H))); x = np.log(np.c_[s.O, s.C[:, -1:]]); s.x0 = x[:, :1]; s.step = np.diff(x, axis=1); s.oc, s.ot = np.log(s.C / s.O), np.log(s.T / s.O)
    def pos(s, C, T):
        """Side after each finished bar 0..388. Price exactly at VWAP keeps the previous side."""
        w = np.cumsum(T * s.V, 1) / np.maximum(np.cumsum(s.V, 1), 1e-9); q = np.sign(C - w)[:, :-1]; q[np.abs(C - w)[:, :-1] < 1e-9] = 0; i = np.where(q == 0, 0, np.arange(389)); np.maximum.accumulate(i, 1, out=i); return np.take_along_axis(q, i, 1)
    def coin(s, g):
        """Same minutes, sizes and volume; every minute's direction random; VWAP and trades rebuilt."""
        f = g.integers(0, 2, s.step.shape, dtype=np.int8) * 2. - 1; lo = s.x0 + np.c_[np.zeros(len(f)), np.cumsum(s.step * f, 1)[:, :-1]]; return float((s.pos(np.exp(lo + s.oc * f), np.exp(lo + s.ot * f)) * (s.step * f)[:, 1:]).sum(1).mean() * 1e4)

def trades(pos): return np.abs(np.diff(np.c_[np.zeros(len(pos)), pos, np.zeros(len(pos))], axis=1)).sum(1) / 2
def fee_then(u):
    """US sale fee (SEC Section 31) in bp of the amount sold, as charged on each day."""
    u = np.asarray(u, "datetime64[D]"); return np.select([u < np.datetime64("2024-05-22"), u < np.datetime64("2025-05-14"), u < np.datetime64("2026-04-04")], [.08, .278, 0.], .206)
FEE_NOW, BENCH, ALPHA, BETA = .206, 9.4, .025, .95
sd1 = lambda v: float(np.std(v, ddof=1))

def results(D, tag, coins=NCOIN):
    pos = D.pos(D.C, D.T); m = D.step[:, 1:] * 1e4; x = pos * m; r = x.sum(1); n = len(r); mu, se = float(r.mean()), sd1(r) / n**.5; rt = trades(pos); cent = rt * .01 / D.O[:, 0] * 1e4; end = np.log(D.C[:, -1:])
    fill = lambda q, px: (q * np.diff(np.c_[np.log(px), end], axis=1) * 1e4).sum(1); slow = fill(pos, D.P[:, 1:])
    if not (np.isfinite(r).all() and np.isfinite(slow).all() and np.isfinite(cent).all()): stop("non-finite return")
    g = np.random.default_rng(SEED); c = np.array([D.coin(g) for _ in range(coins)]); w = np.array([float((pos * np.roll(m, k, 0)).sum() / n) for k in range(1, n)]); pc, pw = float((1 + (c >= mu - 1e-9).sum()) / (coins + 1)), float((1 + (w >= mu - 1e-9).sum()) / n)
    up = mu + 1.645 * se; v1 = "PASS" if pc <= ALPHA and pw <= ALPHA else "FAIL" if up < BENCH else "INCONCLUSIVE"
    net, nslow = r - cent - rt * FEE_NOW, slow - cent - rt * FEE_NOW; v2 = "not asked, question 1 did not pass" if v1 != "PASS" else "YES" if t(net) >= 1.645 and t(nslow) >= 1.645 else "NOT SHOWN"
    s = np.sort(r); e = [0, 29, 89, 149, 209, 269, 329, 384, 389]; lab = ["9:31-10", "10-11", "11-12", "12-1", "1-2", "2-3", "3-3:55", "3:55-4"]; ap = (D.u.year == 2025) & (D.u.month == 4); f2 = lambda z: [round(float(np.mean(z)), 2), round(t(z), 2)]
    pt = D.pos(D.C, D.P); lag = np.c_[np.zeros(n), pos[:, :-1]]; b10 = np.add.reduceat(r, np.arange(0, n, 10))
    return r, {"sample": f"{tag} {D.u[0].date()} to {D.u[-1].date()}", "data": D.note, "Q1": {"gross_bp": mu, "sd": sd1(r), "se": se, "t": t(r), "p_coin": pc, "coin_mean_sd": [float(c.mean()), float(c.std())], "p_wrong_day": pw, "wrong_day_mean_sd": [float(w.mean()), float(w.std())], "upper95": up, "VERDICT": v1},
        "Q2": {"round_trips": float(rt.mean()), "cost_1_cent": float(cent.mean()), "sale_fee_today": float(rt.mean() * FEE_NOW), "net_next_open": f2(net), "gross_average_fill": f2(slow), "net_average_fill": f2(nslow), "ANSWER": v2},
        "reported_only": {"net_1_cent_only": f2(r - cent), "net_fees_as_charged_then": f2(r - cent - rt * fee_then(D.u)), "by_year": {str(k): f2(z) for k, z in pd.Series(r).groupby(D.u.year)}, "by_time": {l: f2(x[:, a:b].sum(1)) for l, a, b in zip(lab, e[:-1], e[1:])}, "without_april_2025": f2(r[~ap]), "t_from_10_day_blocks": t(b10[:-1] if n % 10 else b10), "long_part": f2(np.where(pos > 0, x, 0).sum(1)), "short_part": f2(np.where(pos < 0, x, 0).sum(1)), "share_long": float((pos > 0).mean()), "always_long": f2(m.sum(1)), "days_won": float((r > 0).mean()), "without_best_1pct": float(s[:-max(1, n // 100)].mean()), "trade_level_vwap": f2((pt * m).sum(1)), "one_minute_late": f2((lag * m).sum(1))}}

def beyond_spy(Q, r, S):
    z = pd.concat([pd.Series(r, Q.u), pd.Series((S.pos(S.C, S.T) * S.step[:, 1:] * 1e4).sum(1), S.u)], axis=1, join="inner").to_numpy(); v = z[:, 0] - BETA * z[:, 1]; return {"days": len(z), "correlation": float(np.corrcoef(z.T)[0, 1]), "qqq_minus_0.95_spy": [float(v.mean()), t(v)]}

OOS = ROOT / "data" / "qqq_oos"; MAN, DMAN, OPENED, OUT = ROOT / "MANIFEST_005.json", ROOT / "MANIFEST_005_data.json", RES / "qday_OPENED.txt", RES / "qday_oos.json"
h = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest(); CODE = {f.name: f for f in (ROOT / "PLAN_005.md", Path(__file__).resolve(), ROOT / "src" / "qfetch.py", ROOT / "src" / "qblind.py", ROOT.parent / "intraday-momentum" / "tools" / "fetch_polygon_minute.py", DATA / "QQQ_1min_2023.parquet", DATA / "QQQ_daily_2018_2023.parquet", *(DATA / f"SPY_1min_{y}.parquet" for y in range(2023, 2027)))}
NEW = [OOS / f"QQQ_1min_{y}.parquet" for y in (2024, 2025, 2026)] + [OOS / "QQQ_daily_2024_2026.parquet"]

def bad_days(D, d):
    """Minute bars must agree with the official daily bar: first open 0.1%, last close 2%, and every price inside the day's official high and low, give or take 0.5%."""
    q = d.reindex(D.u); px = np.c_[D.O, D.C, D.T, D.P]; hi, lo = q.high.to_numpy(float), q.low.to_numpy(float)
    return ~((np.abs(np.log(D.O[:, 0] / q.open.to_numpy(float))) <= .001) & (np.abs(np.log(D.C[:, -1] / q.close.to_numpy(float))) <= .02) & (px > 0).all(1) & (px.max(1) <= hi * 1.005) & (px.min(1) >= lo * .995))
def daily(f): d = pd.read_parquet(f); d.index = pd.to_datetime(d.index); return d

def oos():
    global DATA
    u1, a1 = grid("QQQ", [2023], FIRST, pd.Timestamp("2023-12-31")); old, DATA = DATA, OOS; u2, a2 = grid("QQQ", [2024, 2025, 2026], pd.Timestamp("2024-01-01"), LAST); DATA = old; u, a = u1.append(u2), np.concatenate([a1, a2], 1); D = Days(u, a)
    d = pd.concat([daily(DATA / "QQQ_daily_2018_2023.parquet"), daily(NEW[3])]).sort_index(); d = d[(d.index >= FIRST) & (d.index <= LAST)]
    if len(u) != 813 or not np.array_equal(u.values.astype("datetime64[D]"), d.index.values.astype("datetime64[D]")): stop(f"{len(u)} days in the minute files, {len(d)} in the daily files, 813 expected")
    if D.note["half_days"] != 9 or D.note["usable"] < 796: stop(f"day counts {D.note}")
    bad = bad_days(D, d)
    if bad.any(): stop(f"minute and daily files disagree on {int(bad.sum())} days: {[str(z.date()) for z in D.u[bad][:8]]}")
    return D

if __name__ == "__main__":
    mode = sys.argv[1]; now = lambda: datetime.datetime.now().isoformat(timespec="seconds"); lo = pd.Timestamp("2018-01-01")
    if mode == "train":
        Q = Days(*grid("QQQ", range(2018, 2024), lo, OPEN_END)); S = Days(*grid("SPY", range(2018, 2024), lo, OPEN_END)); q, res = results(Q, "QQQ open years"); pd.Series(q, Q.u, name="r").to_csv(RES / "qday_train_days.csv", float_format="%.10g"); print(json.dumps(res, indent=1)); print("beyond SPY", beyond_spy(Q, q, S))
        k = Q.u >= "2022-05-01"; R = Days.__new__(Days); R.__dict__ = {a: (b[k] if isinstance(b, (np.ndarray, pd.DatetimeIndex)) else b) for a, b in Q.__dict__.items()}; print(json.dumps(results(R, "QQQ since May 2022")[1], indent=1))
    elif mode == "lock":
        if MAN.exists(): raise SystemExit("already locked")
        if OOS.exists(): raise SystemExit("new data already present")
        MAN.write_text(json.dumps({"locked": now(), "sha256": {k: h(f) for k, f in CODE.items()}}, indent=1)); print("locked", h(MAN))
    elif mode in ("datalock", "run"):
        if json.loads(MAN.read_text())["sha256"] != {k: h(f) for k, f in CODE.items()}: raise SystemExit("LOCK BROKEN")
        if mode == "datalock":
            if DMAN.exists(): raise SystemExit("data already locked")
            DMAN.write_text(json.dumps({"locked": now(), "sha256": {f.name: h(f) for f in NEW}}, indent=1)); print("data locked", h(DMAN)); raise SystemExit
        if json.loads(DMAN.read_text())["sha256"] != {f.name: h(f) for f in NEW}: raise SystemExit("DATA CHANGED")
        if NCOIN != 10000 or "DATA" in os.environ: raise SystemExit("unset NCOIN and DATA")
        if OPENED.exists() or OUT.exists(): raise SystemExit("already opened once")
        D = oos(); S = Days(*grid("SPY", range(2023, 2027), FIRST, pd.Timestamp("2026-08-14"))); print("data check passed", D.note); OPENED.write_text(now())
        r, res = results(D, "OUT OF SAMPLE"); OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1)); pd.Series(r, D.u, name="r").to_csv(RES / "qday_oos_days.csv", float_format="%.10g"); b = beyond_spy(D, r, S); apr = res["reported_only"]["without_april_2025"]
        res["reported_only"]["beyond_spy_to_14_aug_2026"] = b; res["LABELS_if_pass"] = {"beyond_spy": "HOLDS BEYOND SPY" if b["qqq_minus_0.95_spy"][1] >= 1.645 else "MAY BE SHARED WITH SPY", "april_2025": "DOES NOT DEPEND ON APRIL 2025" if apr[1] >= 1.96 else "DEPENDS ON APRIL 2025"}; OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({"beyond_spy": b, "labels": res["LABELS_if_pass"]}, indent=1))
    elif mode == "relock":
        """Only after a fix that is already written up in AMENDMENTS.md; keeps every old record."""
        if "plan 005" not in (ROOT / "AMENDMENTS.md").read_text(encoding="utf-8"): raise SystemExit("log the fix in AMENDMENTS.md first")
        k = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        for f in (MAN, DMAN, OPENED, OUT):
            if f.exists(): f.rename(f.with_name(f"{f.stem}_superseded_{k}{f.suffix}"))
        MAN.write_text(json.dumps({"locked": now(), "sha256": {k: h(f) for k, f in CODE.items()}}, indent=1)); print("relocked", h(MAN))