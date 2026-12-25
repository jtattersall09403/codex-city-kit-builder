"""python cities/highwater/below.py OUT [view ...]     The cavern by its own few lights: the lamp in the window, a red breath under the young leaves. SIZE, SPP, JOBS as look.py."""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core")]
import afloat  # noqa: E402
import cave  # noqa: E402

R = afloat.RAFT
VIEWS = dict(swim=((5.6, 9.2, -2.3), (1.6, 13.4, -.1), 18), block=((6.5, 9.5, -1.6), (3.5, 19.6, -2.0), 20),       # under the water, looking up
             foot=((-31.5, 0., 2.2), (-3., 3., 1.4), 24), far=((25.5, -4.6, 1.), (-3, 3.5, 3.), 22), house=((-9.6, .2, 1.5), (-1.6, 3.6, 1.7), 24), porch=((-4.7, 5.6, 2.05), (-1.2, 2.6, 1.5), 20),
             room=((-1.9, 4.3, 2.0), (2.3, 2.6, 1.3), 15), room2=((2.1, 2.2, 2.05), (-2.6, 4.4, 1.3), 15), leaves=((-26.5, 1.8, 1.9), (-12., 5.4, .1), 24), beach=((-19., -1., 1.4), (-31, 0., 1.8), 20),
             throat=((-31., -.1, 2.2), (-38, .4, 2.0), 16), moss=((-1.0, 9.6, 1.75), (2.4, 12.2, 1.9), 20), behind=((8.2, 15.4, 1.9), (0.6, 9.5, 1.2), 24), roof=((-20, -8., .8), (2., 4., 9.5), 16), plan=((-2, 0, 70), (-2, 0.01, 0), 26))
# x, y, z, power, colour, radius of the lamp: written to the room as its lights
LIGHTS = [dict(id="window", at=(R[0]+afloat.LAMP[0], R[1]+afloat.LAMP[1], afloat.LAMP[2]), watts=95., colour=(1., .60, .28), radius=11., strength=1.5, shadow=True, fixture="the lantern in the window"),
          dict(id="stove", at=(R[0]+2.7, R[1]-1.05, 1.05), watts=22., colour=(1., .45, .20), radius=4., strength=1.0, shadow=False, fixture="the stove's fire"),
          *[dict(id=f"weed-{i+1}", at=(x, y, round(float(cave.bed(x, y))+1.1, 2)), watts=15.*(n/8), colour=(.16, .85, .80), radius=4.5, strength=.9, shadow=False, fixture="weed that lights itself, on the bottom") for i, (x, y, n) in enumerate(cave.WEED)],
          *[dict(id=f"stalk-{n}", at=tuple(round(float(v), 2) for v in (*cave.day(n, 9.6), 9.6)), watts=420., colour=(.78, .92, .90), radius=11., strength=1.3, shadow=True, fixture=f"the day that comes in round the stalk of leaf {n}") for n in cave.STALKS],
          dict(id="day", at=(-38., 4.6, 6.6), watts=130., colour=(.72, .86, .80), radius=9., strength=1.0, shadow=False, fixture="what is left of the day, down the throat")]


AMBIENT = dict(up=(.070, .108, .118), down=(.028, .031, .034), sides=(.048, .067, .075))


def ambient(S, k):
    """The game's own ambient: light from every side that nothing shades. Written to the room as its ambient."""
    for name, turn in (("up", (0, 0, 0)), ("down", (3.1416, 0, 0)), ("sides", (1.57, 0, 0)), ("sides", (-1.57, 0, 0)), ("sides", (0, 1.57, 0)), ("sides", (0, -1.57, 0))):
        L = S.b.data.lights.new("ambient", "SUN")
        c = AMBIENT[name]
        L.energy, L.color, L.use_shadow, L.angle, L.specular_factor = max(c)*3.14*k, [v/max(c) for v in c], False, 0., 0.
        o = S.b.data.objects.new("ambient", L)
        o.rotation_euler = turn
        o.visible_glossy = False
        S.s.collection.objects.link(o)


def water(S):
    """The game's own water, for the pictures: clear and quite calm, a mirror at a low angle; deep it goes to a green dark."""
    b = S.b
    m = b.data.materials.new("water")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    t, g, f, x, o = [n.new("ShaderNode"+k) for k in ("BsdfTransparent", "BsdfGlossy", "Fresnel", "MixShader", "OutputMaterial")]
    t.inputs[0].default_value = (.11, .24, .23, 1)
    g.inputs["Roughness"].default_value = .03
    f.inputs["IOR"].default_value = 1.33
    bump, nz = n.new("ShaderNodeBump"), n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.1
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .10, .05
    l.new(nz.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs[0], g.inputs["Normal"])
    for a, c in ((f.outputs[0], x.inputs[0]), (t.outputs[0], x.inputs[1]), (g.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])):
        l.new(a, c)
    q = b.data.meshes.new("water")
    q.from_pydata([(-40, -30, 0), (40, -30, 0), (40, 30, 0), (-40, 30, 0)], [], [(0, 1, 2, 3)])
    q.materials.append(m)
    ob = b.data.objects.new("water", q)
    ob.visible_shadow = False
    S.s.collection.objects.link(ob)


def main(out, want):
    want = want or list(VIEWS)
    jobs = int(os.environ.get("JOBS", "1"))
    if jobs > 1 and len(want) > 1:
        P = [subprocess.Popen([sys.executable, __file__, out, *want[i::jobs]], env={**os.environ, "JOBS": "1"}, stdout=subprocess.DEVNULL) for i in range(min(jobs, len(want)))]
        if any(p.wait() for p in P):
            raise SystemExit("a view failed")
        return
    from lite.inside import Inside
    from stock import DARK, LOOKS, UNDER, mesh
    import models
    skins = {k: (1, (.4, .35, .25), v["gloss"], v["spec"]) for k, v in LOOKS.items()}
    skins["black"] = (1, (.004, .006, .006), 400, .6)
    S = Inside(skins, HERE/"draft"/"maps", ("HigMoss",), ambient=0., lit=UNDER, glow=DARK[UNDER]["glow"])
    ambient(S, float(os.environ.get("AMBIENT", "1")))
    P = models.pieces(["cave"])
    for k, at, a in cave.placed():
        S.piece(k, P[k].merged())
        S.place(k, at, a, 1.)
    if want != ["plan"]:
        water(S)
    for q in LIGHTS:
        S.lamp(q["at"], q["colour"], q["watts"], .1, q["shadow"])
    for o in S.b.data.objects:       # the water shows the lit window, never a bare point of light
        if o.type == "LIGHT":
            o.visible_glossy = False
    haze = float(os.environ.get("HAZE", ".0035"))        # the steam of a warm wet place, as the game fogs its caves
    if haze:
        w = S.s.world.node_tree
        v = w.nodes.new("ShaderNodeVolumeScatter")
        v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = haze, .3
        w.links.new(v.outputs[0], next(n for n in w.nodes if n.type == "OUTPUT_WORLD").inputs["Volume"])
    size = tuple(int(v) for v in os.environ.get("SIZE", "1200x750").split("x"))
    for w in want:
        eye, aim, lens = VIEWS[w]
        S.shoot(Path(out)/f"{w}.jpg", eye, aim, lens, size=size, spp=int(os.environ.get("SPP", "24")), exposure=float(os.environ.get("EXPOSURE", "1.9")))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
