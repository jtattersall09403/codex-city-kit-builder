"""blender -b --python-exit-code 1 -P cities/ysan/look.py -- OUT [view ...]     The whole place from a walker's eye, with ground and water."""
import json
import math
import os
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core")]
from lite.show import Stage  # noqa: E402

VIEWS = dict(foot=((-36.27, -36.63, 4.4), (-47.53, -27.61, 4.0), 26), lapstair=((-33.58, -28.83, 10.3), (-51.99, -21.2, 7.0), 26), armway=((-44.23, -12.84, 24.3), (-61.42, -14.25, 21.0), 24),
             idols=((-50.6, -3.0, 4.15), (-48.55, -.85, 3.25), 26), shop=((-41.5, -.8, 3.6), (-51, -5.6, 4.2), 26), under=((-46.2, -1.2, 4.1), (-52, -6.5, 3.6), 20), knees=((-31, -13, 2.8), (-52, -20, 11), 22), front=((-30, -34, 1.7), (-54, -20, 10), 22), top=((-66, -12, 26), (-59.5, -21, 21.5), 22), palm=((-37, .5, 3.3), (-51, -7, 6.2), 24), yard=((-48.5, 13.2, 4.1), (-60, 24, 3.6), 24), yard2=((-83.5, 14.5, 3.7), (-72, 24, 4.0), 22), way=((-96, 9, 3.7), (-69, -4, 7.5), 26), road=((-104, 13, 3.4), (-52, -11, 13.5), 30), sea=((44, -14, 1.8), (-32, 0, 9), 32), south=((-22, -56, 1.5), (-37, -8, 9.5), 24), end=((29.4, 3.2, 2.9), (-38, -8, 8), 24), afar=((-14, -58, 1.6), (-42, -10, 9), 26), snout=((9, 5.4, 2.9), (-10, 12, 4), 24), island=((150, 4, 6), (-30, 0, 8), 50),
             eye=((-12.28, 23.56, 7.15), (-10.34, 17.36, 6.25), 26), pier=((-14.5, 6.5, 3.35), (-3.2, 4.0, 1.5), 24), platform=((-41.6, 21.6, 3.9), (-48.8, 27.8, 2.3), 26),
             root=((-31, 6.5, 3.6), (-12, 12, 4.6), 28), mouth=((6.5, 21., 1.7), (-7.5, 14.2, 4.6), 26), jaw=((3.2, 7.2, 2.3), (-6.2, 12.6, 4.2), 30), socket=((-19.5, 27.5, 3.2), (-9.3, 16.2, 5.6), 24),
             arch=((35, 14, 1.0), (30, 6, .4), 28), arch2=((31, 11.5, .9), (28.9, 6.4, .2), 30), deck=((0, 3.6, 2.9), (30, 4.6, 2.6), 24), cords=((25.5, 5.6, 2.9), (31, 2.4, 2.0), 26),
             hand=((-31, -31.5, 3.6), (-45, -20.5, 3.6), 24), feet=((-47, -44, 3.4), (-60, -20, 8.4), 22), scaffold=((-93, -36, 3.3), (-70, -20, 10), 24), back=((-86, 3, 3.6), (-62, -21, 12.5), 24), necktop=((-64.5, -9.6, 25.7), (-60.4, -14.2, 23.4), 20), neck=((-56.5, -20.5, 24.5), (-34, 4, 5.5), 22), rim=((-54, -34, 27), (-61.5, -13, 23.6), 34),
             steps=((1.5, 21., .9), (-4.5, 13, .6), 30),
             middle=((-44, 6, 4.2), (-24, 9, 3.2), 22), kiln=((-37.5, 5.5, 4.0), (-24.5, 15.5, 4.3), 26), seat=((-50, 1, 3.9), (-58, -8, 2), 24), lintel=((-40.5, 2.6, 3.7), (-37.5, 6.4, 2.8), 30), lane=((-60, 12.5, 4.0), (-69, 28, 3.8), 22), piles=((-92, 14, 3.2), (-70, 24, 4.6), 24), air=((10, -80, 55), (-42, -2, 2), 30), north=((-38, 46, 3.2), (-52, 4, 7), 24))

INSIDE = dict(inl=((.8, -4.6, 2.7), (-2.6, .6, 2.6), 18), inr=((-.8, -4.6, 2.7), (2.6, .6, 2.6), 18), teethl=((.6, -.6, 2.75), (-2.2, 4.5, 2.6), 20), teethr=((-.6, -.6, 2.75), (2.2, 4.5, 2.6), 20), backl=((1.6, .4, 2.7), (-1.8, -5., 2.4), 18), backr=((-1.6, .4, 2.7), (1.8, -5., 2.4), 18), socketin=((1.2, -3.8, 2.8), (-2.4, -.4, 5.), 20))       # from the hall, in the head's own metres


def at(f, x, y, z):
    c, s = math.cos(f[2]), math.sin(f[2])
    return f[0]+c*x-s*y, f[1]+s*x+c*y, f[3]+z


def sand():
    """The preview's ground alone: grains, wind ripples, and wet where the sea reaches."""
    import bpy
    m = next(m for m in bpy.data.materials if "ground" in m.name.lower())
    t = m.node_tree
    N, L = t.nodes, t.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    g = N.new("ShaderNodeNewGeometry")

    def noise(k, stretch=(1, 1, 1), detail=4.):
        v, n = N.new("ShaderNodeVectorMath"), N.new("ShaderNodeTexNoise")
        v.operation, v.inputs[1].default_value = "MULTIPLY", [k*q for q in stretch]
        L.new(g.outputs["Position"], v.inputs[0])
        L.new(v.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 1., detail
        return n.outputs["Fac"]

    def ramp(fac, *stops):
        r = N.new("ShaderNodeValToRGB")
        L.new(fac, r.inputs[0])
        for e, (at_, c) in zip(r.color_ramp.elements, stops):
            e.position, e.color = at_, (*c, 1)
        return r.outputs[0]

    def times(a, c):
        x = N.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs[0].default_value = 1
        L.new(a, x.inputs[6])
        L.new(c, x.inputs[7])
        return x.outputs[2]
    z = N.new("ShaderNodeSeparateXYZ")
    L.new(g.outputs["Position"], z.inputs[0])
    c = times(ramp(noise(.55, detail=9.), (.38, (.21, .165, .10)), (.62, (.34, .28, .19))), ramp(noise(45., detail=2.), (.35, (.72, .70, .68)), (.62, (1, 1, 1))))
    c = times(c, ramp(z.outputs[2], (.12, (.42, .40, .40)), (.42, (1, 1, 1))))
    L.new(c, b.inputs["Base Color"])
    u, w = N.new("ShaderNodeBump"), N.new("ShaderNodeBump")
    u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = .55, .07
    w.inputs["Strength"].default_value, w.inputs["Distance"].default_value = .5, .012
    L.new(noise(2.6, (1., 1.7, 1.), 6.), u.inputs["Height"])
    L.new(noise(40.), w.inputs["Height"])
    L.new(u.outputs[0], w.inputs["Normal"])
    L.new(w.outputs[0], b.inputs["Normal"])


def main():
    out, *want = sys.argv[sys.argv.index("--")+1:]
    D = pickle.loads((HERE/"draft"/"maps"/"scene.pkl").read_bytes())
    S = Stage(D["skins"], cutout=("YsaCloth",), maps=D["maps"], haze=0., both=("water", "ground", "tent"))
    for k, m in D["pieces"].items():
        S.piece(k, {q: [np.frombuffer(a[0], 'f4').reshape(a[1]) for a in v] for q, v in m.items()})
    sand()
    for k, x, y, a, z, s in D["refs"]:
        if k == "Tent" and os.environ.get("NOTENTS"):       # pictures to show have no stand-in piece in them
            continue
        S.place(k, (x, y, z), a, s)
    import json
    import bpy
    from lite import plants
    q = json.loads((HERE/"draft"/"plants.json").read_text())
    for p in q:       # stand-ins for the game's own plants: where and how big
        p["at"] = [(p["at"][0]-224378.9)/70, (p["at"][1]-134717.4)/70, p["at"][2]/70]
    if not os.environ.get("NOTENTS"):
        plants.draw(bpy, q)
    if set(want) & {*INSIDE, "mouth", "steps", "jaw"}:       # the hall's lantern shows in the mouth
        import bpy
        L = bpy.data.lights.new("hall", "POINT")
        L.energy, L.color, L.shadow_soft_size = 160, (1, .78, .5), .3
        o = bpy.data.objects.new("hall", L)
        bpy.context.scene.collection.objects.link(o)
        o.location = at(D["head"], 0, -2.2, 3.4)
    for v in want or VIEWS:
        eye, aim, lens = VIEWS[v] if v in VIEWS else [w if k == 2 else at(D["head"], *w) for k, w in enumerate(INSIDE[v])]
        S.shoot(Path(out)/f"{v}.jpg", eye, aim, lens, size=(1100, 690) if not os.environ.get("QUICK") else (880, 552), spp=14 if not os.environ.get("QUICK") else 7)


main()
