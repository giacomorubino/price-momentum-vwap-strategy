"""Full public VIX close history from FRED (series VIXCLS). The key is read by the script and never printed."""
import json, re, urllib.request, urllib.parse, pandas as pd
from pathlib import Path
R = Path(__file__).resolve().parent.parent; k = next(m.group(1).strip().strip("'\"") for m in re.finditer(r"^\s*\w*FRED\w*\s*=\s*(.+)$", (R.parent / "factor-lens" / ".env").read_text(encoding="utf-8", errors="ignore"), re.M))
try: j = json.load(urllib.request.urlopen("https://api.stlouisfed.org/fred/series/observations?" + urllib.parse.urlencode({"series_id": "VIXCLS", "file_type": "json", "observation_start": "1990-01-01", "api_key": k}), timeout=40))
except Exception as e: raise SystemExit("FRED request failed: " + type(e).__name__)
d = [(o["date"], float(o["value"])) for o in j["observations"] if o["value"] != "."]; s = pd.DataFrame(d, columns=["date", "vix"]); s.to_csv(R / "data" / "vix_full.csv", index=False); print("VIX closes", len(s), s.date.iloc[0], s.date.iloc[-1])
old = pd.read_parquet(R.parent / "intraday-momentum/data/raw/fred/VIXCLS.parquet"); m = pd.DataFrame({"date": pd.to_datetime(old.index).strftime("%Y-%m-%d"), "value": old["value"].to_numpy(float)}).merge(s, on="date"); print("overlap with the August file:", len(m), "days, largest difference", float((m.value - m.vix).abs().max()))