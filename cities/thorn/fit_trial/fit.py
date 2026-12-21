"""Exercise layout.check with synthetic geometry and the real staged Ulvarys room."""
import argparse
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import types
from unittest.mock import patch

import numpy as np


ROOM = "HomeThorn_Ulvarys"
FIXTURES = {
    "letters": ("letter chest", [1.20, 0.64, 0.76], "Three readings of the letter"),
    "gold": ("factor strongbox", [0.66, 0.46, 0.44], "Separate 400-gold box"),
}


def measure(base):
    """Bevelled lid, rectangular base, intentionally off-centre native origin."""
    item = base.split("/")[1]
    x, y, h = FIXTURES[item][1]
    d = h * .12
    section = [(-y/2, 0), (y/2, 0), (y/2, h-d), (y/2-d, h), (-y/2+d, h), (-y/2, h-d)]
    v = np.array([(i, j, k) for i in (-x/2, x/2) for j, k in section])
    faces = []
    for i in range(6):
        j = (i+1) % 6
        faces += [(i, j, j+6), (i, j+6, i+6)]
    for i in range(1,5):
        faces += [(0, i+1, i), (6, 6+i, 7+i)]
    v = v * 70 + [7, -4, 2]
    return dict(tris=v[faces], lo=v.min(0), hi=v.max(0), kind="container", model=base, edid=item)


def run(game, work, output):
    path = game / "tools/places/layout.py"
    sys.path.insert(0,str(game))
    spec = importlib.util.spec_from_file_location("layout", path)
    layout = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(layout)
    shell = work / "atlas/rooms" / ROOM
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]/"tools"))
    import finish_items as finish
    manifest = Path(__file__).resolve().parents[1]/"items.json"
    doc = json.loads(manifest.read_text())
    finish.validate(doc, "thorn", layout)
    candidates = {"PROXY/"+k: dict(type="CONT", edid=role.replace(" ",""), model="proxy-"+k)
                  for k, (role, _, why) in FIXTURES.items()}
    bindings = {k: rows[0] for k, rows in finish.discover(doc, candidates, {}).items()}
    session = types.SimpleNamespace(catalogue=lambda: candidates, markers=lambda _: [])
    actions = finish.bind(doc, bindings, candidates, session.markers)[ROOM]["things"]
    empty = (np.empty((0, 3, 3)), [], [], [0,0,0], None, (None, [], None, [], []), [])
    # No look session, external items, old references or maker arrangements.
    # Keep the native conversion, subprocess, solver, verdict and edit writer.
    verbs = types.ModuleType("tools.places.look.verbs")
    verbs._filed = lambda row: (_ for _ in ()).throw(AssertionError("unexpected removal"))
    with tempfile.TemporaryDirectory() as td, patch.dict(sys.modules, {verbs.__name__: verbs}), \
            patch.multiple(layout, measure=measure, kit_work=lambda *_: (work, Path(sys.executable)),
                           session_ops=lambda *_: [], standing=lambda *_: empty, expand=lambda t: (t, [])):
        finish.stage(doc, bindings, layout, Path(td), session, lambda *_: shell)
        result = json.loads((Path(td)/ROOM/"solved.json").read_text())
        ops = json.loads((Path(td)/"review.json").read_text())["spaces"][0]["ops"]
        print(result["verdict"], result["walking"]["status"], result["walking"].get("stations"), "stations")
        if result["verdict"] != "clear" or len(ops) != 2 or result["walking"]["status"] != "every station reached":
            raise RuntimeError("proxy placement failed")
        refs = {op["ref"]["base"]:op["ref"] for op in ops if op["op"]=="ref.add"}
        if len({r["id"] for r in refs.values()}) != 2:
            raise RuntimeError("letter and gold must stay separate")
        room = json.loads((shell/"room.json").read_text())
        reserves = {r["role"]:r for r in room["reserves"]}
        trial = []
        for item in actions:
            ref = refs[item["base"]]
            reserve = reserves[item["fills"]]
            pose = next(r for r in result["things"] if r["id"]==item["id"])
            p = layout.world_tris(ref, measure(item["base"])).reshape(-1, 3)
            low, high = p.min(0), p.max(0)
            origin = np.r_[(low[:2]+high[:2])/2, low[2]]
            err = float(np.max(abs(origin-pose["position"][:3]))*1000)
            if err > 0.2 or ref["kind"] != "container" or pose["result"] != "PLACED":
                raise RuntimeError("reference did not round-trip")
            if not np.allclose(origin[:2], reserve["position"][:2], atol=.0002):
                raise RuntimeError("missed assigned reserve")
            trial.append(dict(role=item["fills"],id=ref["id"],kind=ref["kind"],size_m=FIXTURES[item["id"]][1],
                              seated_m_rad=pose["position"],roundtrip_max_mm=round(err,4)))
        files = [manifest,Path(finish.__file__),path,layout.KIT_SIDE,*(work/"src"/name for name in ("clearance.py","roomcheck.py","headroom.py")),
                 shell/"room.json",*(shell/"atlas"/name for name in ("city.json","city0.bin","city1.bin"))]
        report = dict(scope="Proxy containers only. No assets, contents, lid animation, locks or game writes.",
                      shell=ROOM, placements=trial, verdict=result["verdict"], walking=result["walking"],
                      overlaps=result["overlaps"], users_blocked=result["users_blocked"],
                      sha256={f.name:sha256(f.read_bytes()).hexdigest() for f in files})
        output.mkdir(parents=True,exist_ok=True)
        (output/"result.json").write_text(json.dumps(report,indent=1)+"\n")
        (output/"plan.png").write_bytes((Path(td)/ROOM/"plan.png").read_bytes())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("game",type=Path)
    p.add_argument("work",type=Path)
    p.add_argument("output",type=Path)
    a = p.parse_args()
    os.environ["PYTHONDONTWRITEBYTECODE"]="1"
    run(a.game.resolve(),a.work.resolve(),a.output)
