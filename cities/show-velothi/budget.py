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
