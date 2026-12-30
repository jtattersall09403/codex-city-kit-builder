"""The pictures' own room: the kit's sheets in Cycles, by day outside or by a room's own lights. Working pictures."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/"kits"/"lilmothiit-den"), str(ROOT/"kits"/"core")]
import den_stock as D  # noqa: E402

MAPS = HERE/"draft"/"maps"


def skins():
    S = {k: (1, (.4, .35, .25), v["gloss"], v["spec"]) for k, v in D.LOOKS.items()}
    S.update(water=(1, (.010, .016, .010), 400, .5), land=(1, (.115, .105, .045), 12, .1), far=(1, (.07, .075, .035), 12, .1))
    return S


def glows(Base, dim=1.):
    class Glow(Base):
        def material(self, k):
            new = k not in self.mats
            m = super().material(k)
            g = self.maps/f"{k}_g.png"
            if new and g.exists():
                n, l = m.node_tree.nodes, m.node_tree.links
                t = n.new("ShaderNodeTexImage")
                t.image = self.b.data.images.load(str(g))
                l.new(t.outputs[0], n["Principled BSDF"].inputs["Emission Color"])
                n["Principled BSDF"].inputs["Emission Strength"].default_value = dim*(1.5 if k == D.PANE else .55)
            return m
    return Glow


def outside(sun=(42, 262), sky=1., power=None, colour=None):
    from lite.show import Stage
    S = glows(Stage, 1.2)(skins(), cutout=D.CUT, maps=MAPS, hard=(D.MURAL,), sun=sun, sky=sky, both=("water", "land"))
    if power is not None:
        S.b.data.lights["sun"].energy = power
    if colour:
        S.b.data.lights["sun"].color = colour
    return S


def inside(ambient=((.13, .13, .13), (.07, .07, .07), (.10, .10, .10))):
    from lite.inside import Inside
    S = glows(Inside)(skins(), MAPS, D.CUT, ambient=0., lit="-")
    S.hard = {D.MURAL}
    for c, turn in ((ambient[0], (0, 0, 0)), (ambient[1], (3.1416, 0, 0)), *[(ambient[2], t) for t in ((1.57, 0, 0), (-1.57, 0, 0), (0, 1.57, 0), (0, -1.57, 0))]):
        L = S.b.data.lights.new("ambient", "SUN")
        L.energy, L.color, L.use_shadow, L.angle, L.specular_factor = max(c)*3.14, [v/max(c) for v in c], False, 0., 0.
        o = S.b.data.objects.new("ambient", L)
        o.rotation_euler = turn
        o.visible_glossy = False
        S.s.collection.objects.link(o)
    return S


def point(S, at, watts, colour, soft=.12, shadow=True):
    L = S.b.data.lights.new("lamp", "POINT")
    L.energy, L.color, L.shadow_soft_size, L.use_shadow = watts, colour, soft, shadow
    o = S.b.data.objects.new("lamp", L)
    o.location = at
    o.visible_glossy = False
    S.s.collection.objects.link(o)


def beam(S, at, look, watts, colour, wide=.7, soft=.3):
    from mathutils import Vector
    L = S.b.data.lights.new("beam", "SPOT")
    L.energy, L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = watts, colour, wide, .4, soft
    o = S.b.data.objects.new("beam", L)
    o.location = at
    o.rotation_euler = (Vector(look)-Vector(at)).to_track_quat("-Z", "Y").to_euler()
    o.visible_glossy = False
    S.s.collection.objects.link(o)


def pool(S, ring, z, tint=(.05, .07, .06)):
    """Still water: what lies under it, and what stands over it."""
    b = S.b
    m = b.data.materials.new("pool")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    t, g, f, x, o, w, u = [n.new("ShaderNode"+k) for k in ("BsdfTransparent", "BsdfGlossy", "Fresnel", "MixShader", "OutputMaterial", "TexNoise", "Bump")]
    t.inputs[0].default_value = (*tint, 1)
    g.inputs["Roughness"].default_value = .02
    f.inputs["IOR"].default_value = 1.4
    w.inputs["Scale"].default_value = 1.7
    u.inputs[0].default_value, u.inputs[1].default_value = .12, .1
    for a, c in ((w.outputs[0], u.inputs["Height"]), (u.outputs[0], g.inputs["Normal"]), (f.outputs[0], x.inputs[0]), (t.outputs[0], x.inputs[1]), (g.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])):
        l.new(a, c)
    q = b.data.meshes.new("pool")
    q.from_pydata([(*p, z) for p in ring], [], [tuple(range(len(ring)))])
    q.materials.append(m)
    ob = b.data.objects.new("pool", q)
    ob.visible_shadow = False
    S.s.collection.objects.link(ob)
