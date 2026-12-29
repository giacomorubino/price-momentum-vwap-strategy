"""Plan 007 data repair: date labels of the official daily file only, no price is changed or shown.
From 6 Dec 2026 US exchanges trade overnight from 9pm, and the vendor stamps each daily bar with the evening on which its session starts. Those rows are moved to the next day that has regular-hours bars.
python nbrepair.py DAILY_FILE_NAME      (keeps the original beside it as *_as_downloaded.parquet)"""
import sys, numpy as np, pandas as pd, nb, qday as q
f = nb.NEWD / sys.argv[1]; keep = f.with_name(f.stem + "_as_downloaded.parquet"); START = pd.Timestamp("2026-12-06")
if nb.DMAN.exists(): raise SystemExit("data already locked")
if keep.exists(): raise SystemExit("already repaired")
n = pd.read_parquet(nb.NEWD / "QQQ_1min_2026.parquet", columns=["n"]).index.tz_convert("America/New_York"); c = n.hour * 60 + n.minute; reg = pd.DatetimeIndex(np.unique(n[(c >= 570) & (c < 960)].tz_localize(None).normalize().values))
d = q.daily(f).sort_index(); old = pd.DatetimeIndex(d.index); new = [x if x < START else reg[np.searchsorted(reg.values, np.datetime64(x), side="right")] for x in old]; ix = pd.DatetimeIndex(new).astype("datetime64[ns]")
want = reg[reg >= START]; got = ix[old >= START]
if not ix.is_unique or list(got) != list(want.astype("datetime64[ns]")): raise SystemExit("the moved dates do not match the trading days")
f.rename(keep); r = d.copy(); r.index = ix; r.index.name = "date"; r.to_parquet(f); print("rows", len(r), "| labels moved", int((old != ix).sum()), "| from", old[old >= START][0].date(), "to", ix[old >= START][0].date(), "...", old[-1].date(), "to", ix[-1].date())