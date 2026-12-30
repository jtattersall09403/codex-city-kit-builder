"""python cities/show-wild-deep/look.py OUT SPACE [view ...]     Draws a space by its own lights, with its furniture as blocks. SIZE=900x560 SPP=16 JOBS=2 EXP=0; view all: every one."""
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

from base import HERE, ROOT
from stock import CUT, LOOKS, skins
import scenes

MAPS = ROOT/"work"/"wild-deep"/"maps"


def stage(s):
    from lite.show import Stage
    import bpy

    class S(Stage):
        def material(self, k):
            new = k not in self.mats
            m = super().material(k)
            g = MAPS/f"{k}_g.png"
            if new and g.exists():
                n, l = m.node_tree.nodes, m.node_tree.links
                p = n["Principled BSDF"]
                t, v, x = n.new("ShaderNodeTexImage"), n.new("ShaderNodeVertexColor"), n.new("ShaderNodeMix")
                t.image = bpy.data.images.load(str(g))
                v.layer_name = "C"
                x.data_type, x.blend_type = "RGBA", "MULTIPLY"
                x.inputs[0].default_value = 1.
                l.new(t.outputs[0], x.inputs[6])
                l.new(v.outputs[0], x.inputs[7])
                l.new(x.outputs[2], p.inputs["Emission Color"])
                p.inputs["Emission Strength"].default_value = LOOKS[k].get("glow", 1.)*(1. if s.inside else 1.4)
            return m
    dusk = s.hour in ("dusk", "night")
    st = S(skins(), CUT, MAPS, sun=s.extra.get("sun", (38, 205) if not dusk else (9, 240)), sky=1. if not dusk else .35, both=("WilHide", "WilGrow"))
    w = st.s.world.node_tree
    if s.inside:
        for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
            bpy.data.objects.remove(o)
        bg = next(n for n in w.nodes if n.type == "BACKGROUND")
        [w.links.remove(q) for q in list(bg.inputs[0].links)]
        bg.inputs[0].default_value, bg.inputs[1].default_value = (*s.extra.get("sky", (.35, .45, .5)), 1), s.extra.get("skylight", .0)
        for c, turns in zip(s.ambient, (((0, 0, 0),), ((3.1416, 0, 0),), ((1.57, 0, 0), (-1.57, 0, 0), (0, 1.57, 0), (0, -1.57, 0)))):
            for t in turns:
                L = bpy.data.lights.new("ambient", "SUN")
                L.energy, L.color, L.use_shadow, L.specular_factor = max(c)*math.pi, [v/max(c) for v in c], False, 0.
                o = bpy.data.objects.new("ambient", L)
                o.rotation_euler, o.visible_glossy = t, False
                st.s.collection.objects.link(o)
    elif dusk:
        for o in bpy.data.objects:
            if o.type == "LIGHT":
                o.data.energy, o.data.color = 2.6, (1., .58, .34)
    haze = s.extra.get("haze", .010 if s.inside else 0.)
    if haze:
        v = w.nodes.new("ShaderNodeVolumeScatter")
        v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = haze, .3
        w.links.new(v.outputs[0], next(n for n in w.nodes if n.type == "OUTPUT_WORLD").inputs["Volume"])
    for k, at, yaw, scale, _ in s.refs:
        if k not in st.data:
            st.piece(k, s.P[k]["mesh"].merged())
        st.place(k, at, yaw, scale)
    lamps(st, s)
    water(st, s)
    if s.ground is not None:
        ground(st, s)
    from lite import fire, plants
    if s.fires:
        fire.draw(bpy, [f for f in s.fires if f["kind"] not in ("shut", "smoke", "lantern")])
    if s.plants:
        plants.draw(bpy, s.plants)
    blocks(st, s)
    return st


def lamps(st, s):
    import bpy
    from lite import fire
    rows = [(f["at"], f["colour"], 26.*f["strength"]*(f["radius"]/4)**1.5*f.get("power", 1.), f["shadow"]) for f in s.lights]
    for f in fire.lights(s.fires, outside=not s.inside):
        rows.append((f["at"], f.get("colour", (1., .6, .3)), 55.*(f.get("radius", 4.)/4)**1.5, True))
    for at, c, e, shadow in rows:
        L = bpy.data.lights.new("lamp", "POINT")
        L.energy, L.color, L.shadow_soft_size, L.use_shadow = e, c, .18, shadow
        o = bpy.data.objects.new("lamp", L)
        o.location, o.visible_glossy = at, False
        st.s.collection.objects.link(o)


def _flat(name, make):
    import bpy
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    make(n, l, n.new("ShaderNodeOutputMaterial"))
    return m


def water(st, s):
    import bpy

    def make(n, l, o, tint=(.12, .24, .22, 1), rough=.03, wave=1.1):
        t, g, f, x, b, z = [n.new("ShaderNode"+k) for k in ("BsdfTransparent", "BsdfGlossy", "Fresnel", "MixShader", "Bump", "TexNoise")]
        t.inputs[0].default_value = tint
        g.inputs["Roughness"].default_value, f.inputs["IOR"].default_value = rough, 1.33
        z.inputs["Scale"].default_value, b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = wave, .25, .05
        for a, c in ((z.outputs[0], b.inputs["Height"]), (b.outputs[0], g.inputs["Normal"]), (f.outputs[0], x.inputs[0]), (t.outputs[0], x.inputs[1]), (g.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])):
            l.new(a, c)

    def foam(n, l, o):
        t, d, x, z, m, c = [n.new("ShaderNode"+k) for k in ("BsdfTransparent", "Emission", "MixShader", "TexNoise", "Mapping", "TexCoord")]
        d.inputs[0].default_value = (1., 1., 1., 1)
        d.inputs[1].default_value = .55 if not s.inside else .16
        m.inputs["Scale"].default_value = (5., 5., .35)
        z.inputs["Detail"].default_value = 6.
        r = n.new("ShaderNodeMapRange")
        r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[4].default_value = .38, .68, .85
        for a, e in ((c.outputs["Object"], m.inputs[0]), (m.outputs[0], z.inputs[0]), (z.outputs[0], r.inputs[0]), (r.outputs[0], x.inputs[0]), (t.outputs[0], x.inputs[1]), (d.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])):
            l.new(a, e)

    def put(name, V, F, mat):
        q = bpy.data.meshes.new(name)
        q.from_pydata([tuple(map(float, v)) for v in V], [], F)
        q.materials.append(mat)
        o = bpy.data.objects.new(name, q)
        o.visible_shadow = False
        st.s.collection.objects.link(o)
    for i, w in enumerate(s.water):
        put(f"water{i}", [(*p, w["level"]) for p in w["outline"]], [tuple(range(len(w["outline"])))], _flat("water"+w.get("kind", ""), lambda n, l, o: make(n, l, o, w.get("tint", (.12, .24, .22, 1)))))
    for i, f in enumerate(s.falls):
        a, b = np.array(f["top"]), np.array(f["foot"])
        d = np.array([math.cos(f["turn"]), math.sin(f["turn"]), 0])*f["wide"]/2
        for j, (k, y) in enumerate(((1., 0.), (.7, .25), (1.25, -.2))):
            n = np.array([-math.sin(f["turn"]), math.cos(f["turn"]), 0])*y
            V = [p for t in np.linspace(0, 1, 9) for p in (a+(b-a)*np.array([t**.6, t**.6, t])-d*k*(.8+.4*t)+n, a+(b-a)*np.array([t**.6, t**.6, t])+d*k*(.8+.4*t)+n)]
            put(f"fall{i}{j}", V, [(2*q, 2*q+1, 2*q+3, 2*q+2) for q in range(8)], _flat("foam", foam))


def ground(st, s):
    """The land about the scene, as the game's own ground: a plain picture of it."""
    from stock import mesh
    x0, y0, x1, y1, f, sheet = s.ground
    n = 90
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n))
    P = np.stack([X, Y, f(X, Y)], -1)
    m = mesh.Mesh()
    m.grid(sheet, P, np.stack([X, Y], -1)/4., .85, True)
    st.piece("_ground", m.merged())
    st.place("_ground")


def blocks(st, s):
    d = HERE/"draft"/("rooms" if s.inside else "outdoors")/s.name
    if not (d/"furnish.json").exists():
        return
    import json
    from furnish import check
    from stock import mesh
    room = check.check(json.loads((d/"room.json").read_text()), json.loads((d/"furnish.json").read_text()), check.read_solids(d/"solids.json"))[1]
    m = mesh.Mesh()
    for i, kind, o, a, b in check.shapes(room):
        o = np.asarray(o, float)
        o = o[:-1] if np.allclose(o[0], o[-1]) else o
        o = o if np.sum(o[:, 0]*np.roll(o[:, 1], -1)-np.roll(o[:, 0], -1)*o[:, 1]) > 0 else o[::-1]
        lo, hi = np.column_stack((o, np.full(len(o), a))), np.column_stack((o, np.full(len(o), b)))
        m.poly("_block", hi)
        [m.quad("_block", lo[k], lo[(k+1) % len(o)], hi[(k+1) % len(o)], hi[k]) for k in range(len(o))]
    if m.count:
        st.skins["_block"] = (1., (.30, .22, .14), 20, .1)
        st.piece("_furniture", m.merged())
        st.place("_furniture")


def main(out, name, want):
    s = scenes.space(name)
    want = list(s.views) if not want or want == ["all"] else want
    jobs = int(os.environ.get("JOBS", "2"))
    if jobs > 1 and len(want) > 1:
        P = [subprocess.Popen([sys.executable, __file__, out, name, *want[i::jobs]], env={**os.environ, "JOBS": "1"}, stdout=subprocess.DEVNULL) for i in range(min(jobs, len(want)))]
        if any([p.wait() for p in P]):
            raise SystemExit("a view failed")
    else:
        st = stage(s)
        size = tuple(int(v) for v in os.environ.get("SIZE", "900x560").split("x"))
        for w in want:
            e, a, lens = s.views[w]
            st.shoot(Path(out)/f"{name}-{w.replace(' ', '_')}.jpg", e, a, lens, size=size, spp=int(os.environ.get("SPP", "16")), exposure=float(os.environ.get("EXP", s.extra.get("exposure", 0.))))
    if jobs > 1:
        from PIL import Image
        I = [Image.open(Path(out)/f"{name}-{w.replace(' ', '_')}.jpg") for w in want]
        k = 2 if len(I) > 1 else 1
        W, H = I[0].size
        q = Image.new("RGB", (W*k, H*((len(I)+k-1)//k)))
        [q.paste(im, ((i % k)*W, (i//k)*H)) for i, im in enumerate(I)]
        q.thumbnail((1700, 1700))
        q.save(Path(out)/f"{name}.jpg", quality=82)


if __name__ == "__main__":
    Path(sys.argv[1]).mkdir(parents=True, exist_ok=True)
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
