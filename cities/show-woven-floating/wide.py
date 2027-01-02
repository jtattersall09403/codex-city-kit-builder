"""Draw the named rooms and outdoor scenes at 2560 px after tools/explore.py packs them.

Use --all to refresh every handover view, or give room names, scene names or individual view stems.
Only the comparisons requested get the extra views with a longer lens.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

from pairs import HERE, ROOT, OF


def views(names, all_views=False):
    targets = {v for v in OF.values()}
    for scene in json.loads((HERE / "scenes.json").read_text())["scenes"]:
        for number, view in enumerate(scene["views"], 1):
            name = view.get("room", scene["id"])
            stem = f"{scene['id']}-{number}"
            if not all_views and name not in names and stem not in names:
                continue
            yield dict(view, scene=scene["id"], to=str(OUT / f"{stem}.jpg"))
            if name in names and stem in targets:
                for suffix, angle in (("left", 21), ("right", -21)):
                    if not all_views and name not in names and stem not in names:
                continue
            yield dict(view, scene=scene["id"], to=str(OUT / f"{stem}-{suffix}.jpg"),
                               zoom=1.9, aim=angle)


if __name__ == "__main__":
    packed = ROOT / "work/explore" / HERE.name
    OUT = packed / "pictures"
    args = sys.argv[1:]
    shots = list(views(args, "--all" in args))
    if not shots:
        sys.exit("Give a scene or room name, or --all")
    subprocess.run(["node", str(HERE / "shots.js"), str(packed), json.dumps(shots)],
                   env={**os.environ, "WIDE": "2560"}, check=True)
