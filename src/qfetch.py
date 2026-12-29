"""Plan 005: fetch QQQ 2024-01-01 to 2026-12-28 into this project's own folder, with the August project's audited fetcher. Prints counts only, never prices."""
import sys, json, hashlib, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; MAN = ROOT / "MANIFEST_005.json"; TOOL = ROOT.parent / "intraday-momentum" / "tools" / "fetch_polygon_minute.py"
if not MAN.exists(): raise SystemExit("plan is not locked yet: nothing fetched")
from qday import CODE, h
if json.loads(MAN.read_text())["sha256"] != {k: h(f) for k, f in CODE.items()}: raise SystemExit("LOCK BROKEN")
s = importlib.util.spec_from_file_location("fpm", TOOL); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); m.OUT = ROOT / "data" / "qqq_oos"
sys.argv = ["fetch", "QQQ", "2024-01-01", "2026-12-28"]; raise SystemExit(m.main())