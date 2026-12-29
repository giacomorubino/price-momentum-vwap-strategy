"""Speed study, SPY only, Oct-Dec 2026. A measurement, not a test: no pass or fail, no rule is changed by it, and no QQQ data is touched.
For every VWAP cross of the current rule: how fast do the live buy and sell prices move after the minute ends?  python speed.py bars | pull | report"""
import sys, time, json, importlib.util, os, warnings, logging; warnings.filterwarnings("ignore")
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
import qday as q
D = q.ROOT / "data" / "spy_q4"; LO, HI = "2026-10-01", "2026-12-28"; LAG = [0, .05, .1, .25, .5, 1, 2, 3, 5, 10, 20, 30, 45, 59.9]; DOLLARS = 50_000
def crosses():
    old, q.DATA = q.DATA, D; M = q.Days(*q.grid("SPY", [2026], pd.Timestamp(LO), pd.Timestamp(HI))); q.DATA = old; pos = M.pos(M.C, M.T); R = []
    for i, k in zip(*np.where(np.diff(pos, axis=1) != 0)): k += 1; R.append((M.u[i], k, pos[i, k], M.C[i, k], M.O[i, k + 1], M.P[i, k + 1], M.C[i, k + 1]))
    return pd.DataFrame(R, columns=["day", "bar", "way", "signal_close", "next_open", "next_avg", "next_close"]), M
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "bars":
        s = importlib.util.spec_from_file_location("f", q.ROOT.parent / "intraday-momentum/tools/fetch_polygon_minute.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); m.OUT = D; sys.argv = ["f", "SPY", LO, HI]; m.main(); X, M = crosses(); print("crosses", len(X), "on", X.day.nunique(), "days of", len(M.u))
    elif mode == "pull":
        logging.disable(logging.CRITICAL); sys.path.insert(0, str(q.ROOT.parent / "kalshi-fx-binaries" / "src")); import lseg_feed; lseg_feed.connect(); from lseg.data.content import historical_pricing as hp
        X, M = crosses(); done = {}; f = D / "quotes.json"; t1 = time.time()
        def one(j):
            z = X.iloc[j]; t0 = (pd.Timestamp(z.day) + pd.Timedelta(minutes=571 + int(z.bar))).tz_localize("America/New_York").tz_convert("UTC"); a, b = (t.strftime("%Y-%m-%dT%H:%M:%S.000Z") for t in (t0 - pd.Timedelta(seconds=5), t0 + pd.Timedelta(seconds=60)))
            for tr in range(3):
                try:
                    d = hp.events.Definition("SPY.P", eventTypes=["quote"], start=a, end=b, count=10000, fields=["BID", "ASK", "BIDSIZE", "ASKSIZE"]).get_data().data.df
                    if d is None or not len(d): return j, None
                    d = d.sort_index(); s = (pd.DatetimeIndex(d.index).tz_localize("UTC") - t0).total_seconds().to_numpy(); v = d[["BID", "ASK", "BIDSIZE", "ASKSIZE"]].astype(float).ffill().to_numpy(); k = np.isfinite(v).all(1) & (v[:, 0] > 0) & (v[:, 1] > v[:, 0]); return j, [np.round(s[k], 3).tolist(), v[k].tolist(), len(d)]
                except Exception as e: err = type(e).__name__; time.sleep(3)
            return j, err
        with ThreadPoolExecutor(2) as ex:
            for n, (j, r) in enumerate(ex.map(one, range(len(X)))):
                done[j] = r
                if n % 50 == 0: print(n, "of", len(X), f"{time.time()-t1:.0f}s", "empty", sum(v is None for v in done.values()), "errors", sum(isinstance(v, str) for v in done.values())); f.write_text(json.dumps(done))
        f.write_text(json.dumps(done)); print("done", len(done))