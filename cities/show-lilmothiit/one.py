"""python cities/show-lilmothiit/one.py OUT scene[:view,view] ...     The quick loop: each scene alone built, packed and drawn by the explorer, all at once, in work/lm/<scene>. Nothing of draft/ is touched but the sheets, which are packed when they are new.
WALK=1 opens its doors too. NODRAW=1 stops after the furnish check's lines."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IDS = dict(den="den-village", kites="kite-hall", shell="shell-pits", lake="lake-tavern", mould="mould-halls")


def run(cmd, env=None, log=None):
    return subprocess.Popen(cmd, env={**os.environ, **(env or {}), "OMP_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2"}, stdout=open(log, "w") if log else None, stderr=subprocess.STDOUT if log else None)


def main(out, *want):
    todo = {a.partition(":")[0]: [v for v in a.partition(":")[2].split(",") if v] for a in want}
    sys.path.insert(0, str(HERE))
    import export_all
    export_all.sheets()
    P = []
    for k in todo:
        d = ROOT/"work/lm"/k
        (d/"draft/Data/meshes").mkdir(parents=True, exist_ok=True)
        (d/"draft/maps").mkdir(exist_ok=True)
        t = d/"draft/Data/textures"
        if t.is_symlink():
            t.unlink()
        shutil.rmtree(t, ignore_errors=True)
        shutil.copytree(HERE/"draft/Data/textures", t, copy_function=os.link)
        P.append((k, d, run([sys.executable, str(HERE/"build.py"), "export", k, "--no-sheets"], {"LM_DRAFT": str(d/"draft")}, d/"build.log")))
    bad = [k for k, d, p in P if p.wait()]
    for k, d, _ in P:
        say = (d/"build.log").read_text().splitlines()
        print("\n".join(say[-14:] if k in bad else [x for x in say if not x.startswith("==") and "(no fault)" not in x]))
    if bad:
        print(f"NOT BUILT: {bad}")
        todo = {k: v for k, v in todo.items() if k not in bad}
    if os.environ.get("NODRAW"):
        return
    subprocess.run([sys.executable, str(HERE/"scenes_make.py")], check=True, stdout=subprocess.DEVNULL)
    S = {s["id"]: s for s in json.loads((HERE/"scenes.json").read_text())["scenes"]}
    P = []
    for k, d, _ in P_(todo):
        (d/"scenes.json").write_text(json.dumps(dict(kit="lilmothiit", scenes=[S[IDS[k]]])))
        P.append((k, run([sys.executable, str(ROOT/"tools/explore.py"), f"lm-{k}", "--folder", str(d), "--all", *(["--walk"] if os.environ.get("WALK") else [])], log=d/"pack.log")))
    for k, p in P:
        p.wait()
        print("\n".join(x for x in (ROOT/"work/lm"/k/"pack.log").read_text().splitlines() if "WRONG" in x or "Error" in x or "faults" in x)[:1500])
    import shots
    shots.draw(out, [(f"lm-{k}", IDS[k], v) for k, v in todo.items()])


def P_(todo):
    return [(k, ROOT/"work/lm"/k, None) for k in todo]


if __name__ == "__main__":
    shutil.rmtree(Path(sys.argv[1]), ignore_errors=True)
    main(*sys.argv[1:])
