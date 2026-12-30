"""python cities/coldbrine/look.py OUT [view ...]     Both places from a walker's eye. A view's name ending in ! is taken at night.

Needs bpy (pip install bpy). JOBS draws several views at once by several processes; SIZE and SPP set the picture; ONLY names the modules to draw.
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core")]
import views  # noqa: E402

VIEWS = views.VIEWS


def skins():
    from stock import LOOKS
    S = {k: (1, (.4, .35, .25), v["gloss"], v["spec"]) for k, v in LOOKS.items()}
    S.update(pool=(1, (.6, .6, .6), 400, .5), land=(1, (.115, .105, .045), 12, .1), water=(1, (.010, .014, .010), 400, .5), brine=(1, (.6, .6, .6), 400, .5), smoke=(1, (.5, .5, .5), 2, 0.))
    return S


def lit(Base):
    from stock import LOOKS

    class Lit(Base):
        night = False

        def material(self, k):
            new = k not in self.mats
            m = super().material(k)
            n, l = m.node_tree.nodes, m.node_tree.links
            if new and k in ("brine", "pool"):                        # a finger of clear water: what lies under it, and the sky in it
                g, t, x, f = n.new("ShaderNodeBsdfGlossy"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeFresnel")
                g.inputs["Roughness"].default_value = .02
                t.inputs[0].default_value = (.92, .92, .92, 1) if k == "brine" else (.42, .66, .62, 1)
                f.inputs[0].default_value = 1.28
                l.new(f.outputs[0], x.inputs[0])
                l.new(t.outputs[0], x.inputs[1])
                l.new(g.outputs[0], x.inputs[2])
                l.new(x.outputs[0], n["Material Output"].inputs[0])
            if new and k == "land":                         # grass, bare earth and rock by the ground's own three numbers
                p, c = n["Principled BSDF"], n.new("ShaderNodeVertexColor")
                c.layer_name = "C"
                sep = n.new("ShaderNodeSeparateColor")
                l.new(c.outputs[0], sep.inputs[0])

                def pic(name):
                    t = n.new("ShaderNodeTexImage")
                    t.image = self.b.data.images.load(str(self.maps/f"{name}.png"))
                    return t.outputs[0]

                def mixed(a, b, f, how="MIX"):
                    x = n.new("ShaderNodeMix")
                    x.data_type, x.blend_type = "RGBA", how
                    if f is None:
                        x.inputs[0].default_value = 1.
                    else:
                        l.new(f, x.inputs[0])
                    l.new(a, x.inputs[6])
                    l.new(b, x.inputs[7])
                    return x.outputs[2]
                q = mixed(mixed(mixed(pic("grass"), pic("mud"), sep.outputs[1]), pic("CbRock"), sep.outputs[2]), sep.outputs[0], None, "MULTIPLY")
                l.new(q, p.inputs["Base Color"])
            g = self.maps/f"{k}_g.png"
            if new and g.exists() and LOOKS.get(k, {}).get("glow"):
                p = n["Principled BSDF"]
                t = n.new("ShaderNodeTexImage")
                t.image = self.b.data.images.load(str(g))
                l.new(t.outputs[0], p.inputs["Emission Color"])
                p.inputs["Emission Strength"].default_value = LOOKS[k]["glow"]*(.25 if not self.night else 1.6)
            return m
    return Lit


def stage(night=False, sun=(42, 262)):
    from lite.show import Stage
    Lit = lit(Stage)
    Lit.night = night
    S = Lit(skins(), cutout=("MgLeaf",), maps=HERE/"draft"/"maps", sun=(3, 205) if night else sun, sky=.035 if night else 1., both=("water", "land", "brine", "pool"))
    if night:
        S.b.data.lights["sun"].energy, S.b.data.lights["sun"].color = .25, (.5, .65, 1.)
    return S


def point(S, x, y, z, power, colour, size=.12):
    L = S.b.data.lights.new("lamp", "POINT")
    L.energy, L.color, L.shadow_soft_size = power, colour, size
    o = S.b.data.objects.new("lamp", L)
    o.location = (x, y, z)
    o.visible_glossy = False
    S.s.collection.objects.link(o)


def main(out, want):
    want = want or list(VIEWS)
    jobs = int(os.environ.get("JOBS", "1"))
    if jobs > 1 and len(want) > 1:
        P = [subprocess.Popen([sys.executable, __file__, out, *want[i::jobs]], env={**os.environ, "JOBS": "1"}, stdout=subprocess.DEVNULL) for i in range(min(jobs, len(want)))]
        if any(p.wait() for p in P):
            raise SystemExit("a view failed")
        return
    import scene
    Path(out).mkdir(parents=True, exist_ok=True)
    only = os.environ.get("ONLY")
    for night, sun in ((False, (42, 262)), (False, (38, 120)), (False, views.LOW), (True, None)):        # a view that looks at the side away from the evening sun is taken in the morning
        when = lambda w: (38, 120) if w in views.MORNING else views.LOW if w in views.LATE else (42, 262)
        W = [w for w in want if w.endswith("!") == night and (night or when(w) == sun)]
        if not W:
            continue
        S = stage(night, sun)
        D = scene.make(only.split(",") if only else None)
        for k, m in D["pieces"].items():
            S.piece(k, m)
        for k, x, y, a, z, s in D["refs"]:
            S.place(k, (x, y, z), a, s)
        if not only and not os.environ.get("FAR"):
            import fires
            fires.show(S, night)
        for w in W:
            eye, aim, lens, *more = VIEWS[w.rstrip("!")]
            S.shoot(Path(out)/f"{w.rstrip('!')}{'-night' if night else ''}.jpg", eye, aim, lens, size=tuple(int(v) for v in os.environ.get("SIZE", "1200x750").split("x")), spp=int(os.environ.get("SPP", "20")), exposure=(2.2 if night else .1)+sum(more))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
