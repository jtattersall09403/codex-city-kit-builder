"""Smoke and flame in look.py's pictures, from the rows of draft/fires.json. The game brings its own; nothing here is exported."""
import json
import math
import os

import numpy as np

from furnishing import PLACE, U
from land import ANCHOR
from lite import fire


def rows():
    out = []
    for place, d in PLACE.items():
        for f in json.loads((d/"fires.json").read_text()):
            at = lambda p: [(p[0]-ANCHOR[0])/U, (p[1]-ANCHOR[1])/U, p[2]/U]
            out.append({**f, "at": at(f["at"]), **({"light_at": at(f["light_at"])} if f.get("light_at") else {})})
    return out


def puff(S, at, seed, tall=9., thick=2.2, share=1., thin=.42):
    """Smoke that leans with a slow wind: a thin body that light passes through."""
    b = S.b
    m = b.data.materials.get(f"smoke{thick}")
    if not m:
        m = b.data.materials.new(f"smoke{thick}")
        m.use_nodes = True
        n, l = m.node_tree.nodes, m.node_tree.links
        n.clear()
        o, v, z, r, g, x = [n.new("ShaderNode"+k) for k in ("OutputMaterial", "VolumePrincipled", "TexNoise", "MapRange", "TexCoord", "Mapping")]
        z.inputs["Scale"].default_value, z.inputs["Detail"].default_value = 1.1, 4.
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = thin, thin+.28
        r.inputs["To Max"].default_value = thick
        v.inputs["Color"].default_value = (.80, .79, .78, 1)
        for a, c in ((g.outputs["Object"], z.inputs["Vector"]), (z.outputs[0], r.inputs["Value"]), (r.outputs[0], v.inputs["Density"]), (v.outputs[0], o.inputs["Volume"])):
            l.new(a, c)
    P, F = [], []
    K = 40
    for i, t in enumerate(np.linspace(0, share, K)):          # it swells as it goes, and draws to a point where it is gone
        c = np.array(at)+[1.9*tall*.30*t**1.5+.18*math.sin(5*t+seed), .7*tall*.3*t**1.4+.15*math.sin(7*t+2*seed), tall*t]
        r = (.16+1.15*t**1.1)*max(.02, 1-(t/share)**4)**.5*(1+.08*math.sin(9*t+seed))
        P += [c+[r*math.cos(a), r*math.sin(a), 0] for a in np.arange(12)*math.tau/12]
    F = [(i*12+j, i*12+(j+1) % 12, (i+1)*12+(j+1) % 12, (i+1)*12+j) for i in range(K-1) for j in range(12)]
    F += [tuple(range(11, -1, -1)), tuple(range((K-1)*12, K*12))]
    q = b.data.meshes.new("smoke")
    q.from_pydata([tuple(p) for p in P], [], F)
    q.materials.append(m)
    ob = b.data.objects.new("smoke", q)
    S.s.collection.objects.link(ob)


def show(S, night):
    from look import point
    R = rows()
    S.s.cycles.volume_step_rate, S.s.cycles.volume_max_steps = 1., 96
    for i, f in enumerate(f for f in R if f["kind"] == "smoke" and os.environ.get("SMOKE", "1") != "0"):
        if "pipe" not in f["id"]:
            puff(S, f["at"], i+1)
            puff(S, np.array(f["at"])-[0, 0, .15], i+1, thick=5.5, share=.24, thin=.24)      # where it leaves the stone it is thick, and all of it is seen
    fire.draw(S.b, [f for f in R if f["kind"] not in ("smoke", "lantern", "shut") and (night or f["kind"] != "brazier")], bright=1.6 if night else 1.1)
    for q in fire.lights(R, outside=True):
        if q["kind"] == "brazier" and not night:
            continue
        point(S, *q["at"], (260 if q["kind"] != "lantern" else 150) if night else (60 if q["kind"] != "lantern" else 40), (1., .56, .24) if q["kind"] != "lantern" else (1., .66, .34))
