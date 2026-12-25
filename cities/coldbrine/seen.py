"""python cities/coldbrine/seen.py draw [name ...]    The hand-over's pictures of both places, by an ordinary walker's eye.
python cities/coldbrine/seen.py add                 Enters every picture that is not in the hand-over's list yet.

Pictures go to cities/<city>/progress/gallery, their titles to captions.jsonl beside them. Held pieces are blocks at their own measures; what the kit makes itself is drawn as it is (WORKLOG.md)."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import views  # noqa: E402

# file: (view, title); a room's: (room, view, title, kind). Night views end in !
OUT = dict(
    coldbrine=dict(c01="afar The pans, the yard and the hedge from the hill road", c02="pans_down Down the pans from the well", c03="pans_low The red pan and its wall", c04="white The white pan", c05="track The crab's track over the salt", c06="well The brine well",
                   c07="yard The yard", c08="panhouse The pan-house", c09="headframe The headframe over the shaft", c10="pit The stair down to the mine", c11="hut The overseer's hut", c12="shed The bunk shed, barred", c13="cookfire The diggers' cook fire",
                   c14="hollow The hollow under the wall", c15="hollow_in The brine in the hollow, and the hole", c16="adit The older shaft's mouth", c17="yard! The yard by night"),
    marshgate=dict(m01="hedge_north The hedge and the wardens' house from the mine", m02="hedge_south The hedge from the marsh side", m03="hedge_lake The hedge's end on the lake", m04="hedge_roots The barred roots", m05="hedge_far The hedge across the land",
                   m06="tunnel The channel under the hedge", m07="tunnel_gap The bridge from the water", m08="rope The knotted rope", m09="house The wardens' house", m10="house_in In the wardens' house", m11="stair The stair and the gap", m12="bridge The gap and its bridge", m13="bar The bar on the road", m14="hedge_north! The lamp in the house by night"))
IN = dict(c20=("PanHouse", "pans", "The boiling pans", "store or works"), c21=("PanHouse", "overpans", "The pans from the loft's rail", "store or works"), c22=("PanHouse", "loft", "The hired hands' loft", "store or works"), c23=("Hut", "stove", "The overseer's room", "home"), c24=("Shed", "shed_in", "Where the diggers sleep", "bunkhouse"),
          c25=("Mine", "pool", "The black pool under the shaft", "cave"), c26=("Mine", "window", "The pool through the old opening", "cave"), c27=("Mine", "stair2", "The stair down", "cave"), c28=("Mine", "gallery", "The propped gallery", "cave"), c29=("Mine", "face", "The working face", "cave"), c30=("Mine", "older2", "The older works", "cave"),
          c31=("Mine", "lair", "The crab's lair", "cave"), c32=("Mine", "wall", "The walled gallery's door", "cave"), c33=("Mine", "nine", "Behind the wall", "cave"),
          c34=("PanHouse", "rack", "The draining rack and the packing bench", "store or works"), c35=("PanHouse", "stores", "The salt bin and the settling vat", "store or works"), c36=("PanHouse", "shelf", "Tubs and fuel under the drying shelf", "store or works"),
          c37=("Mine", "bin", "The bin at the landing", "cave"), c38=("Mine", "bench", "The bench at the face", "cave"), c39=("Mine", "props", "Timber for the bend", "cave"))
SLOW = dict(pool=1, window=1)          # drawn with the dust in the shaft's light


MADE = {"c20", "c22", "c26", "c28", "c29", "c33", "c34", "c35", "c36", "c37", "c38", "c39"}      # a close look at the kit's own work: the game's pieces are left out and not drawn as blocks


def path(city, k):
    v = OUT[city][k].split()[0] if k in OUT[city] else IN[k][1]
    return ROOT/"cities"/city/"progress"/"gallery"/f"{k}-{v.strip('!').replace('_', '-')}{'-night' if v.endswith('!') else ''}.jpg"


def every():
    for city, q in OUT.items():
        for k, s in q.items():
            yield city, k, *s.split(" ", 1), None, None
    for k, (room, v, t, kind) in IN.items():
        yield "coldbrine", k, v, t, room, kind


def draw(want):
    env = {"SIZE": "1440x900", "SPP": "40", "HAZE": "0", **os.environ}
    R = [r for r in every() if not want or r[1] in want]
    with tempfile.TemporaryDirectory() as d:
        out = [r for r in R if not r[4]]
        if out:
            subprocess.run([sys.executable, str(HERE/"look.py"), d, *[r[2] for r in out]], env=env, check=True, stdout=subprocess.DEVNULL)
        for room, made in {(r[4], r[1] in MADE) for r in R if r[4]}:
            subprocess.run([sys.executable, str(HERE/"inside_look.py"), d, room, *[r[2] for r in R if r[4] == room and (r[1] in MADE) == made]], env={**env, "MADE": "1" if made else ""}, check=True, stdout=subprocess.DEVNULL)
        for city, k, v, *_ in R:
            to = path(city, k)
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes((Path(d)/f"{v.strip('!')}{'-night' if v.endswith('!') else ''}.jpg").read_bytes())


def add():
    for city in OUT:
        f = ROOT/"cities"/city/"draft"/"seen.json"
        have = {Path(r["picture"]).name for r in json.loads(f.read_text(encoding="utf-8"))} if f.exists() else set()
        rows = [r for r in every() if r[0] == city]
        (path(city, rows[0][1]).parent/"captions.jsonl").write_text("".join(json.dumps(dict(file=path(city, k).name, title=t), ensure_ascii=False)+"\n" for _, k, _, t, *_ in rows), encoding="utf-8")
        for _, k, v, t, room, kind in rows:
            p = path(city, k)
            if p.name in have:
                continue
            a = [sys.executable, str(ROOT/"tools"/"handover.py"), "add", city, "--picture", str(p.relative_to(ROOT)), "--what", t]
            if room:
                a += ["--room", room, "--kind", kind]
            else:
                eye, aim, *_ = views.VIEWS[v.strip("!")]
                a += ["--origin=202752,149094.4", "--eye="+",".join(f"{c:.3f}" for c in eye), "--look="+",".join(f"{c:.3f}" for c in aim)]
            subprocess.run(a, check=True, cwd=ROOT, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    draw(sys.argv[2:]) if sys.argv[1] == "draw" else add()
