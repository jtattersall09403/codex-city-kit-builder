"""python cities/highwater/look.py OUT [view ...]     The place from a walker's eye, with ground and water. A view's name ending in ! is taken at night.

Needs bpy (pip install bpy). Several views are drawn by several processes at once when JOBS is set.
"""
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core")]
import views  # noqa: E402

VIEWS = views.VIEWS


def stage(night=False, mats=None):
    from lite.show import Stage
    from stock import LOOKS
    skins = {k: (1, (.4, .35, .25), v["gloss"], v["spec"]) for k, v in LOOKS.items()}
    skins.update(ground=(1, (.115, .105, .045), 8, .08), mud=(1, (.10, .075, .045), 40, .3), water=(1, (.018, .030, .022), 400, .5), rain=(1, (.05, .06, .035), 400, .5))

    class Lit(Stage):
        def material(self, k):
            new = k not in self.mats
            m = super().material(k)
            g = self.maps/f"{k}_g.png"
            if new and g.exists() and LOOKS.get(k, {}).get("glow"):       # as the game's glow: the picture times the colour, added to what the light gives
                n, l = m.node_tree.nodes, m.node_tree.links
                p = n["Principled BSDF"]
                t = n.new("ShaderNodeTexImage")
                t.image = self.b.data.images.load(str(g))
                x = n.new("ShaderNodeMix")
                x.data_type, x.blend_type = "RGBA", "MULTIPLY"
                x.inputs[0].default_value = 1.
                l.new(p.inputs["Base Color"].links[0].from_socket, x.inputs[6])
                l.new(t.outputs[0], x.inputs[7])
                l.new(x.outputs[2], p.inputs["Emission Color"])
                p.inputs["Emission Strength"].default_value = LOOKS[k]["glow"]*(1. if not self.night else .5)
            return m
    Lit.night = night
    S = Lit(skins, cutout=("HigMoss",), maps=HERE/"draft"/"maps", sun=(3, 205) if night else (44, 215), sky=.035 if night else 1., both=("water", "ground", "rain", "mud"))
    if night:
        S.b.data.lights["sun"].energy = .25
        S.b.data.lights["sun"].color = (.5, .65, 1.)
    return S


def main(out, want):
    want = want or [k for k in VIEWS]
    jobs = int(os.environ.get("JOBS", "1"))
    if jobs > 1 and len(want) > 1:
        P = [subprocess.Popen([sys.executable, __file__, out, *want[i::jobs]], env={**os.environ, "JOBS": "1"}, stdout=subprocess.DEVNULL) for i in range(min(jobs, len(want)))]
        if any(p.wait() for p in P):
            raise SystemExit("a view failed")
        return
    import scene
    for night in (False, True):
        W = [w for w in want if w.endswith("!") == night]
        if not W:
            continue
        S = stage(night)
        D = scene.make()
        for k, m in D["pieces"].items():
            S.piece(k, m)
        for k, x, y, a, z, s in D["refs"]:
            S.place(k, (x, y, z), a, s)
        scene.lamps(S, night)
        for w in W:
            eye, aim, lens, *more = VIEWS[w.rstrip("!")]
            S.shoot(Path(out)/f"{w.rstrip('!')}{'-night' if night else ''}.jpg", eye, aim, lens, size=tuple(int(v) for v in os.environ.get("SIZE", "1200x750").split("x")), spp=int(os.environ.get("SPP", "20")), exposure=(1.2 if night else .1)+sum(more))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
