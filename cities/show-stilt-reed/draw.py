"""python cities/show-stilt-reed/draw.py [scene ...] [--pack] [--room R ...] [--only 1,3] [--to DIR]     Packs scenes (--pack) and draws their views, four scenes at once: DIR/<scene>-<n>.jpg, n as in scenes.json."""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CITY = "show-stilt-reed"


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("scenes", nargs="*")
    a.add_argument("--pack", action="store_true")
    a.add_argument("--room", action="append", default=[])
    a.add_argument("--only", default="")
    a.add_argument("--to", default=str(ROOT/"work/draw"))
    a = a.parse_args()
    S = json.loads((ROOT/"cities"/CITY/"scenes.json").read_text())["scenes"]
    S = [s for s in S if not a.scenes or s["id"] in a.scenes]
    if a.pack:
        run = lambda s: subprocess.run([sys.executable, str(ROOT/"tools/explore.py"), CITY, "--scenes", s["id"]], stdout=subprocess.PIPE, text=True, check=True).stdout
        for o in ThreadPoolExecutor(3).map(run, S):
            print("\n".join(q for q in o.splitlines() if "WRONG" in q or "MB" in q))
    only = {int(i) for i in a.only.split(",") if i}
    R = [dict(v, scene=s["id"], to=str(Path(a.to)/f"{s['id']}-{i}.jpg")) for s in S for i, v in enumerate(s["views"], 1) if (not only or i in only) and (not a.room or v.get("room") in a.room)]
    if not R:
        return
    sys.exit(subprocess.run(["node", str(Path(__file__).with_name("shots.js")), str(ROOT/"work/explore"/CITY), json.dumps(R)]).returncode)


main()
