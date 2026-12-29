import sys, json, hashlib, datetime
from pathlib import Path
R = Path(__file__).resolve().parent.parent; M = R / "MANIFEST.json"; F = ["PLAN.md", "data/news.csv"] + [f"src/{n}.py" for n in ("news", "features", "core", "test_all", "run_chop", "freeze")]
now = lambda: {f: hashlib.sha256((R / f).read_bytes()).hexdigest() for f in F}
def check():
    if json.loads(M.read_text())["sha256"] != now(): raise SystemExit("LOCK BROKEN")
if __name__ == "__main__":
    if M.exists(): raise SystemExit("already locked: log an amendment first")
    M.write_text(json.dumps({"locked": datetime.datetime.now().isoformat(timespec="seconds"), "sha256": now()}, indent=1)); print("locked", hashlib.sha256(M.read_bytes()).hexdigest())