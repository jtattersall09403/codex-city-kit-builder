"""Show each sample separately, counting small glows as well as flames."""
import json
import math

from place import DRAFT, HERE, U
from lite import cost

P, R, fires, _, big = cost.export(DRAFT)
lights = [*fires, *(x["at"] for x in json.loads((DRAFT/"lights.json").read_text()))]
for scene in json.loads((HERE/"scenes.json").read_text())["scenes"]:
    def near(point):
        return math.dist(point[:2], [x*U for x in scene["centre"][:2]]) <= U*scene["radius"]

    eyes = [[v*U for v in q["eye"]] for q in scene["views"] if not q.get("room")]
    total = cost.scene(P, [q for q in R if near(q[1])], [p for p in lights if near(p)], eyes)
    print(scene["title"], cost.report(total), sep="\n")

# Fire positions are in world units outdoors and in metres inside.
# Sample the rooms at quarter-metre intervals including the loft and vents.
import numpy as np
from lite import fire

out = fire.lights(json.loads((DRAFT/"fires.json").read_text()), U, True)
if any(q["shadow"] for q in out):
    raise ValueError("outdoor flame has a shadow")
if len(out) > 1:
    gap = min(math.dist(a["at"],b["at"]) for i,a in enumerate(out) for b in out[:i])
    print(f"Nearest pair of outdoor lights {gap:.2f} m apart")
    if gap < 8.4:
        raise ValueError("too close")
for path in sorted((DRAFT/"rooms").glob("*/room.json")):
    r = json.loads(path.read_text())
    sources = [(x["at"], x["reach"]) for x in r["lights"]]
    sources.extend((x["at"], x["radius"]) for x in fire.lights(r["fires"]))
    if not sources:
        raise ValueError(f"{r['shell']} has no light")
    xyz = np.mgrid[tuple(slice(x,y,.25) for x,y in zip(r["bounds"]["lo"],r["bounds"]["hi"]))].reshape(3,-1)
    count = sum(np.sum((xyz-np.array(v)[:,None])**2,0)<reach**2 for v,reach in sources)
    print(r["shell"], len(sources), "sources,", count.max(), "at a point")
    if count.max() > 6:
        raise ValueError(f"too many lights at {xyz[:,np.argmax(count)]}")

# A light can touch one end of a long wall and miss every sample at
# the other. Count independent sphere contacts as well. Use the boxes
# of the drawn triangles and count the whole model as a single shape,
# a conservative upper bound for any of its separate material shapes.
from lite import walked, readback


def contacts(rows, sources):
    peak = 0
    for row in rows:
        tri = row["drawn"].reshape(-1, 3, 3)
        if not len(tri):
            raise ValueError(f"no light contact geometry for {row['name']}")
        lo, hi = tri.min(1), tri.max(1)
        near = [p for p,r in sources if np.linalg.norm(p-np.clip(p,lo.min(0),hi.max(0))) <= r
                and (np.sum((p-np.clip(p,lo,hi))**2,axis=1) <= r*r).any()]
        if len(near) > 4:
            raise ValueError((row["name"], near))
        peak = max(peak,len(near))
    return peak


# Walking omits triangles too small to stand on. A grit model can
# consist entirely of these. Read all its faces for the light count.
files = {p.stem:p for p in (DRAFT/"Data"/"meshes").rglob("*.nif")}
made = {}


def placed(key, xyz, turn, size):
    if key not in made:
        raw = readback.model(files[key])
        made[key] = np.concatenate(list(raw["drawn"].values()))
    scale = [size]*3 if np.isscalar(size) else size
    return walked.stand(key, made[key], np.empty((0,3,3)), (key, *xyz, turn, None, *scale))


for path in sorted((DRAFT/"rooms").glob("*/room.json")):
    name = path.parent.name
    r = json.loads(path.read_text())
    local = r.get("ref_frame") == "metres-ccw"
    rows = []
    for ref in r["refs"]:
        pos = np.array(ref.get("position") or ref["pos"])
        yaw = ref["yaw"] if "yaw" in ref else ref["turn"]
        rows.append(placed(ref.get("mesh") or ref["key"], pos if local else pos/U,
                           yaw if local else -yaw, ref.get("scale", 1)))
    sources = [(x["at"], x["reach"]) for x in r["lights"]]
    sources.extend((x["at"], x["radius"]) for x in fire.lights(r["fires"]))
    print(name, contacts(rows, sources), "lights per model at most")

rows = [placed(key, np.array(xyz)/U, -turn, size) for key, xyz, turn, size in R]
sources = [(x["at"],x["radius"]) for x in out]
sources.extend((np.array(x["at"])/U,x["reach"]) for x in json.loads((DRAFT/"lights.json").read_text()))
print("Outside", contacts(rows, sources), "lights per model at most")
