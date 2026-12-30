import hashlib, json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
files = sys.argv[2:]
lock = {"name": sys.argv[1], "time_local": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "sha256": {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in files}}
(ROOT / f"results/{sys.argv[1]}_lock.json").write_text(json.dumps(lock, indent=1)); print(lock["time_local"])
