"""python cities/show-kothringi/look.py OUT SCENE [view ...]     (with a Python that has bpy) Pictures of a scene, outside or in a room: every view of scenes, or those named.
A room's view is ROOM:view. SIZE, SPP and SHARD=i/n from the environment. Held furniture is drawn as plain blocks of its own size: the real pieces are the game's."""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

import scenes
import site_
from ko_base import LOOKS, Mesh, wave
from lite import fire, plants, shade
from lite.inside import Inside
from lite.show import Stage

MAPS = site_.DRAFT/"maps"
HOURS = {"morning": ((24, 110), 1.0, (1., .84, .64), 4.6, 0.), "noon": ((58, 190), 1., (1., .93, .82), 5.4, -.1), "late afternoon": ((27, 236), .9, (1., .82, .58), 5.2, 0.), "dusk": ((9, 235), .8, (1., .60, .34), 3.4, .55), "overcast": ((50, 200), 1.5, (.9, .95, 1.), 1.2, .1), "dawn": ((8, 80), .5, (1., .66, .48), 2.4, .5)}


def skins():
    S = {k: (1, (.5, .5, .5), v.get("gloss", 30), v.get("spec", .3), *([v["env"]] if v.get("env") else [])) for k, v in LOOKS.items()}
    S.update(ground=(1, (.2, .2, .1), 10, .1), water=(1, (.018, .034, .026), 400, .6), _held=(1, (.26, .17, .10), 18, .1), _loose=(1, (.46, .32, .18), 40, .3))
    return S


def shaded(P, refs):
    n = {k: (lambda m: (setattr(m, "parts", {q: list(v) for q, v in site_.PIECES[k].parts.items()}), m)[1])(Mesh()) for k in P}
    shade.place(n, refs, low=.42, skip=("KoBead", "KoMetal"), store=MAPS/f"shade-{len(refs)}-{sum(m.count for m in n.values())}.pkl", reach=3.5)
    return {k: m.merged() for k, m in n.items()}


def earth(S):
    """The preview's ground: leaf litter, moss and trodden mud, from the points alone."""
    import bpy
    m = next(m for m in bpy.data.materials if m.name.startswith("ground"))
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    g = N.new("ShaderNodeNewGeometry")
    def noise(k, d=4.):
        n = N.new("ShaderNodeTexNoise")
        L.new(g.outputs["Position"], n.inputs["Vector"])
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = k, d
        return n.outputs["Fac"]
    def ramp(f, *s):
        r = N.new("ShaderNodeValToRGB")
        L.new(f, r.inputs[0])
        while len(r.color_ramp.elements) < len(s):
            r.color_ramp.elements.new(.5)
        for e, (p, c) in zip(r.color_ramp.elements, s):
            e.position, e.color = p, (*c, 1)
        return r.outputs[0]
    def mul(a, c):
        x = N.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs[0].default_value = 1
        L.new(a, x.inputs[6])
        L.new(c, x.inputs[7])
        return x.outputs[2]
    vc = N.new("ShaderNodeVertexColor")
    vc.layer_name = "C"
    c = mul(ramp(noise(.45, 8.), (.36, (.085, .062, .036)), (.50, (.060, .075, .022)), (.64, (.085, .115, .030))), ramp(noise(14., 6.), (.3, (.45, .45, .45)), (.65, (1.35, 1.3, 1.2))))
    L.new(mul(c, vc.outputs[0]), b.inputs["Base Color"])
    u = N.new("ShaderNodeBump")
    u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = .8, .06
    L.new(noise(9., 8.), u.inputs["Height"])
    L.new(u.outputs[0], b.inputs["Normal"])


def loose(R):
    """The loose things of a room as small lumps of their own size on their tops, so that a shelf does not look bare."""
    from furnish.put import table
    m, f = Mesh(), site_.DRAFT/("rooms" if R.out is None else "outdoors")/R.name/"furnish.json"
    things = json.loads(f.read_text())["things"]
    tops = {r["id"]: r for r in R.res}
    H = {**{r["id"]: [b-a for a, b in zip(r["lo"], r["hi"])] for r in site_.MEASURES}, **{k: v["size"] for k, v in site_.HELD.items()}}
    pose = {t["id"]: t for t in things if t.get("pose")}
    T = table()["pieces"]
    for t in things:
        on = t.get("put", {}).get("on")
        if t.get("role") != "goods" or not on:
            continue
        if on in tops and tops[on]["role"] == "top":
            (x, y, z, a), (w, d) = tops[on]["position"], tops[on]["extent"][:2]
        elif on in pose:
            x, y, z, a = pose[on]["pose"]
            w, d, h = site_.SIZES[pose[on]["piece"]]
            z, w, d = z+h*(.82 if "table" in pose[on]["piece"] else 1.), w*.7, d*.7
        else:
            continue
        g, n = np.random.default_rng(len(on)+len(t["items"])), len(t["items"])*(2 if t.get("amount") == "some" else 3 if t.get("amount") == "full" else 1)
        for i in range(n):
            s = np.minimum(H.get(t["items"][i % len(t["items"])], (.14, .14, .10)), .6)
            u, v = -w/2+w*(i+.5)/n, g.uniform(-.2, .2)*d
            c, k = math.cos(a), math.sin(a)
            r = max(.02, min(s[0], s[1])/2)
            m.lathe("_loose", (x+c*u-k*v, y+k*u+c*v, z), [(r*.7, 0), (r, s[2]*.35), (r*.8, s[2]*.8), (r*.35, s[2])] if s[2] > .08 else [(r, 0), (r*.9, max(.02, s[2]))], 8, g.uniform(.6, 1.2))
    return m


def outside(s, want, out, size, spp):
    keys = {r["key"] for r in s.refs}
    refs = [(r["key"], r["at"], r["yaw"], r["scale"], s.name) for r in s.refs]
    hour = os.environ.get("HOUR") or s.said.get("hour", "noon")
    sun, sky, tint, power, ex = HOURS[hour]
    S = Stage(skins(), ("KoCloth", "KoFibre", "KoReed", "KoWeave", "KoHung", "KoUnder", "KoMoss", "KoLeaf"), MAPS, sun=sun, sky=sky, both=("water", "ground", "_held", "_loose"))
    import bpy
    L = next(o for o in bpy.data.objects if o.type == "LIGHT").data
    L.color, L.energy, L.angle = tint, power, .03
    X, Y = np.meshgrid(np.linspace(-90, 90, 241), np.linspace(-90, 90, 241))
    m, Z = Mesh(), s._g(X, Y)
    m.grid("ground", np.stack([X, Y, Z], -1), np.stack([X/4, Y/4], -1), np.clip(.85+.25*wave(np.stack([X, Y, Z], -1), 7., 4), .4, 1.1)*np.where(Z < .15, .5, 1.) if s.water is not None else 1.)
    X, Y = np.meshgrid(np.linspace(-700, 700, 57), np.linspace(-700, 700, 57))
    q = np.hypot(X, Y)
    F = np.where(np.maximum(np.abs(X), np.abs(Y)) < 88, -3., s._g(np.clip(X, -88, 88), np.clip(Y, -88, 88))+np.clip((q-150)/550, 0, 1)*26*(.6+.4*wave(np.stack([X, Y, 0*X], -1), 160., 2)))
    m.grid("ground", np.stack([X, Y, F], -1), np.stack([X/4, Y/4], -1), .7)
    if s.water is not None:
        m.quad("water", (-700, -700, s.water), (700, -700, s.water), (700, 700, s.water), (-700, 700, s.water))
    for k, v in shaded(keys, refs).items():
        S.piece(k, v)
    S.piece("_ground", m.merged())
    S.place("_ground")
    earth(S)
    for k, at, yaw, sc, _ in refs:
        S.place(k, at, yaw, sc)
    for R in s.spaces.values():
        blocks(S, R)
    plants.draw(bpy, [p for p in s.plants if p["kind"] in ("fern", "leafy", "shrub", "palm", "flowering")])
    fire.draw(bpy, [{**f, "id": str(i)} for i, f in enumerate(s.fires) if f["kind"] != "smoke"], lit=True)
    for v in want:
        eye, aim, lens = s.views[v]
        S.shoot(out/f"{s.name}-{v.replace(' ', '-')}.jpg", eye, aim, lens, size, spp, ex)


def blocks(S, R):
    from furnish import check
    f = site_.DRAFT/("rooms" if R.out is None else "outdoors")/R.name
    room = check.check(json.loads((f/"room.json").read_text()), json.loads((f/"furnish.json").read_text()), check.read_solids(f/"solids.json"))[1]
    m = loose(R)
    for i, kind, o, a, b in check.shapes(room):
        o = np.asarray(o, float)
        o = o[:-1] if np.allclose(o[0], o[-1]) else o
        o = o if np.sum(o[:, 0]*np.roll(o[:, 1], -1)-np.roll(o[:, 0], -1)*o[:, 1]) > 0 else o[::-1]
        lo, hi = np.column_stack((o, np.full(len(o), a))), np.column_stack((o, np.full(len(o), b)))
        m.poly("_held", hi, None, .9)
        [m.quad("_held", lo[k], lo[(k+1) % len(o)], hi[(k+1) % len(o)], hi[k], None, .9) for k in range(len(o))]
    if m.count:
        S.piece("_f"+R.name, m.merged())
        S.place("_f"+R.name, R.out if R.out is not None else (0, 0, 0))


def inside(R, want, out, size, spp):
    refs = [(r["key"], r["at"], r["yaw"], 1., R.name) for r in R.refs]
    S = Inside(skins(), MAPS, ("KoCloth", "KoFibre", "KoReed", "KoWeave", "KoHung", "KoUnder", "KoMoss", "KoLeaf"), ambient=R.ambient, tone=R.tone, lit="KoBead", glow=1.6)
    S.both |= {"_held", "_loose", "water"}
    S.furnished = True
    for k, v in shaded({r[0] for r in refs}, refs).items():
        S.piece(k, v)
    for k, at, yaw, sc, _ in refs:
        S.place(k, at, yaw, sc)
    blocks(S, R)
    if R.water is not None:
        m = Mesh()
        x0, y0, x1, y1, z = R.water
        m.quad("water", (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
        S.piece("_water", m.merged())
        S.place("_water")
    F = [{**f, "id": str(i)} for i, f in enumerate(R.burning())]
    fire.draw(S.b, [f for f in F if f["kind"] not in ("smoke", "shut")], lit=False)
    for q in fire.lights([f for f in F if f["kind"] != "smoke"]):
        S.lamp(q["at"], q["colour"], 14*q.get("radius", 4)**1.25*q.get("strength", 1.), .10, True)
    for q in R.lights:
        S.lamp(q["at"], q["colour"], 26*q["radius"]*q["strength"], .25, q.get("shadow", False))
    if any(q["kind"] == "daylight" for q in R.lights):              # the day outside a window, seen and lighting nothing
        b = S.b
        b.ops.mesh.primitive_uv_sphere_add(radius=60)
        o, mt = b.context.object, b.data.materials.new("day")
        mt.use_nodes = True
        e = mt.node_tree.nodes.new("ShaderNodeEmission")
        e.inputs[0].default_value, e.inputs[1].default_value = (.55, .66, .60, 1), .55
        mt.node_tree.links.new(e.outputs[0], next(n for n in mt.node_tree.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
        o.data.materials.append(mt)
        o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    for v in want:
        eye, aim, lens = R.views[v]
        S.shoot(out/f"{R.name}-{v.replace(' ', '-')}.jpg", eye, aim, lens, size, spp, R.exposure)


def main():
    out, name, *want = sys.argv[1:]
    s, = scenes.build([name])
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    size, spp = tuple(int(v) for v in os.environ.get("SIZE", "960x600").split("x")), int(os.environ.get("SPP", "10"))
    todo = want or [*s.views, *(f"{r}:{v}" for r, R in s.rooms.items() for v in R.views)]
    i, n = (int(v) for v in os.environ.get("SHARD", "0/1").split("/"))
    todo = todo[i::n]
    for R in [*s.rooms.values(), *s.spaces.values()]:
        if not (site_.DRAFT/("rooms" if R.out is None else "outdoors")/R.name/"furnish.json").exists():
            R.write(True)
    if o := [v for v in todo if ":" not in v]:
        outside(s, o, out, size, spp)
    for r in dict.fromkeys(v.split(":")[0] for v in todo if ":" in v):
        inside(s.rooms[r], [v.split(":")[1] for v in todo if v.startswith(r+":")], out, size, spp)


if __name__ == "__main__":
    main()
