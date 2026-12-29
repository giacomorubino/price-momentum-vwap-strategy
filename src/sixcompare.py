"""Differences only: never prints a result."""
import numpy as np, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "results"
for s in ("QQQ", "SPY"):
    a, b = (pd.read_csv(R / f, index_col=0) for f in (f"six_{s}_days.csv", f"sixblind_{s}.csv")); same = list(a.index) == list(b.index); print(s, "same days:", same, len(a), len(b))
    if same:
        for c in a.columns: e = np.abs(a[c].to_numpy() - b[c].to_numpy()); print("  ", c, "largest difference %.1e, days off by more than 0.001: %d" % (e.max(), (e > .001).sum()))