import sys, numpy as np, pandas as pd
from qday import *
if __name__ == "__main__" and sys.argv[1] == "train":
    D = Days(*grid("QQQ", range(2018, 2024), pd.Timestamp("2018-01-01"), OPEN_END)); b = pd.read_csv(RES / "qblind_train.csv", index_col=0, parse_dates=True)
    print("same list of days:", [str(x.date()) for x in D.u] == [str(x.date()) for x in b.index], len(D.u), len(b)); pos = D.pos(D.C, D.T); r = (pos * D.step[:, 1:]).sum(1) * 1e4; s = (pos * np.diff(np.c_[np.log(D.P[:, 1:]), np.log(D.C[:, -1:])], axis=1)).sum(1) * 1e4; rt = trades(pos)
    print("largest difference in any day: result %.1e bp, average-fill result %.1e bp, round trips %.1e" % (np.abs(r - b.r.to_numpy()).max(), np.abs(s - b.r_avg.to_numpy()).max(), np.abs(rt - b.round_trips.to_numpy()).max()))
    d = daily(DATA / "QQQ_daily_2018_2023.parquet"); print("open-year days failing the price check:", [str(x.date()) for x in D.u[bad_days(D, d)]]); q = d.reindex(D.u); px = np.c_[D.O, D.C, D.T, D.P]
    print("worst overshoot above official high / below official low, %:", np.sort((px.max(1) / q.high.to_numpy() - 1) * 100)[-3:].round(3), np.sort((1 - px.min(1) / q.low.to_numpy()) * 100)[-3:].round(3))