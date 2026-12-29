"""python run.py script.py log [args]: run a script with output sent to a log file."""
import sys, os, runpy, traceback
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
s, log = sys.argv[1], sys.argv[2]; sys.argv = [s] + sys.argv[3:]
sys.stdout = sys.stderr = open(os.path.join(os.path.dirname(here), log), "w", buffering=1, encoding="utf-8")
try: runpy.run_path(os.path.join(here, s), run_name="__main__")
except SystemExit as e: print("EXIT", e)
except BaseException: traceback.print_exc()
print("[finished]")