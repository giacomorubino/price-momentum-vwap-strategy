"""Plan 007 data, part 1: QQQ 2025-01-01 to 2026-12-28, which the free Polygon plan still covers. Same audited fetcher and settings as 'nb.py fetch', only slower.
Prints counts, never prices. 2024 is still missing, so nb.py check and run cannot start. Existing year files are kept by the later full fetch."""
import sys, time, nb, importlib.util
if not nb.codelock(): raise SystemExit("LOCK BROKEN")
z = importlib.util.spec_from_file_location("fpm", nb.TOOL); m = importlib.util.module_from_spec(z); z.loader.exec_module(m); m.OUT = nb.NEWD; get = m.get
def slow(url, key, tries=5):
    time.sleep(13); return get(url, key, tries)
m.get = slow; y25 = nb.NEWD / "QQQ_1min_2025.parquet"
if hasattr(__import__("pandas").Series, "first"): raise SystemExit("wrong pandas version for the fetcher")
if y25.exists() and not y25.with_suffix(".json").exists(): m.reaudit(y25)
sys.argv = ["fetch", "QQQ", "2025-01-01", "2026-12-28"]; raise SystemExit(m.main())