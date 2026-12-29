"""Scheduled news dates known in advance: CPI, jobs report (FRED release dates), scheduled Fed decisions (federalreserve.gov)."""
import json, re, urllib.request, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; END = "2024-12-31"
key = re.search(r"^FRED_API_KEY=[\"']?([^\s\"']+)", (ROOT.parent / "factor-lens" / ".env").read_text(encoding="utf-8"), re.M).group(1)   # used, never printed
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read().decode("utf-8", "ignore")
rows = []
for rid, n in ((10, "CPI"), (50, "JOBS")):
    try: js = json.loads(get(f"https://api.stlouisfed.org/fred/release/dates?release_id={rid}&api_key={key}&file_type=json&limit=1000&sort_order=asc&realtime_start=2007-01-01&realtime_end={END}"))
    except Exception as e: raise SystemExit(f"FRED request failed for {n}: {type(e).__name__}")
    rows += [(x["date"], n) for x in js["release_dates"] if "2007-01-01" <= x["date"] <= END]
M = {m[:3]: i for i, m in enumerate("January February March April May June July August September October November December".split(), 1)}
for y in range(2007, 2021):
    for h in re.findall(r"<h5[^>]*>([^<]+)</h5>", get(f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm")):
        h = " ".join(h.split())
        if "Meeting" not in h or "unscheduled" in h or "cancel" in h: continue
        m = re.match(r"([A-Za-z]+)(?:/([A-Za-z]+))?\s+(\d+)(?:-(?:([A-Za-z]+)\s+)?(\d+))?", h); mon = m.group(4) or m.group(2) or m.group(1); rows.append((f"{y}-{M[mon[:3]]:02d}-{int(m.group(5) or m.group(3)):02d}", "FOMC"))
c = get("https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm")
rows += [(f"{s[:4]}-{s[4:6]}-{s[6:]}", "FOMC") for s in sorted(set(re.findall(r"monetary(20\d{6})a1?\.htm", c))) if "20210101" <= s <= "20241231"]
d = pd.DataFrame(sorted(set(rows)), columns=["date", "event"]); mo = d.date.str[:7]
keep = pd.concat([d[d.event == "CPI"].assign(m=mo).drop_duplicates("m", keep="last"), d[d.event == "JOBS"].assign(m=mo).drop_duplicates("m", keep="first"), d[d.event == "FOMC"]])   # extra FRED dates are data revisions
d = keep[["date", "event"]].sort_values(["date", "event"]).reset_index(drop=True); d.to_csv(ROOT / "data" / "news.csv", index=False)
t = pd.to_datetime(d.date); print(d.groupby([t.dt.year, "event"]).size().unstack().to_string()); print("weekend dates:", d[t.dt.dayofweek > 4].values.tolist())
b = d[d.event == "JOBS"].assign(day=t.dt.day, dow=t.dt.dayofweek); print("jobs dates not on a Friday or after the 10th:", b[(b.dow != 4) | (b.day > 10)].date.tolist())