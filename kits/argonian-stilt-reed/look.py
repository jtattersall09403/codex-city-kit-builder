"""blender -b --python-exit-code 1 -P kits/argonian-stilt-reed/look.py -- SCENE.pkl OUT [view ...]     Working pictures of a place or a room.

SCENE.pkl is written by assemble.py: pieces, refs, skins, maps, lamps [(at, colour, watts)], fires, plants, blocks, views {name: (eye, look, lens)}, hour, room."""
import math
import os
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]/"kits"/"core")]
from lite.show import Stage  # noqa: E402

HOURS = dict(day=((42, 205), 5.2, (1., .90, .76), (.62, .66, .64), (.20, .33, .50), 1.25), dusk=((9, 262), 3.6, (1., .56, .28), (.80, .50, .34), (.16, .20, .36), .62),
             night=((35, 150), .22, (.55, .68, 1.), (.030, .045, .070), (.006, .010, .024), 1.), storm=((50, 160), .7, (.80, .88, 1.), (.40, .44, .46), (.24, .27, .30), .85), dawn=((8, 95), 3.0, (1., .70, .48), (.74, .62, .54), (.24, .32, .46), .7))


def earth(kind="ground"):
    import bpy
    m = next((m for m in bpy.data.materials if m.name.lower().startswith(kind)), None)
    if m is None:
        return
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    g, t, r = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeTexNoise"), N.new("ShaderNodeValToRGB")
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = .8, 9.
    L.new(g.outputs["Position"], t.inputs["Vector"])
    L.new(t.outputs["Fac"], r.inputs[0])
    for e, (at, c) in zip(r.color_ramp.elements, ((.38, (.062, .046, .028)), (.62, (.120, .112, .045)))):
        e.position, e.color = at, (*c, 1)
    x = N.new("ShaderNodeMix")
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs[0].default_value = 1
    v = next(n for n in N if n.type == "VERTEX_COLOR")
    L.new(r.outputs[0], x.inputs[6])
    L.new(v.outputs[0], x.inputs[7])
    L.new(x.outputs[2], b.inputs["Base Color"])
    u = N.new("ShaderNodeBump")
    u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = .8, .10
    L.new(t.outputs["Fac"], u.inputs["Height"])
    L.new(u.outputs[0], b.inputs["Normal"])


def main():
    pkl, out, *want = sys.argv[sys.argv.index("--")+1:]
    D = pickle.loads(Path(pkl).read_bytes())
    import bpy
    room, hour = D.get("room"), D.get("hour", "day")
    S = Stage(D["skins"], cutout=("SrReed", "SrCloth", "SrWattle", "SrYarn", "SrHung", "SrNet", "SrSeine", "SrTide", "SrFlake"), maps=D["maps"], both=("water", "ground", "_block"))
    el, (energy, colour, low, high, sky) = HOURS[hour][0], HOURS[hour][1:]
    sun = next(o for o in bpy.data.objects if o.type == "LIGHT")
    bg = S.s.world.node_tree.nodes["Background"]
    if room:
        bpy.data.objects.remove(sun)
        for q in list(bg.inputs[0].links):
            S.s.world.node_tree.links.remove(q)
        bg.inputs[0].default_value, bg.inputs[1].default_value = (*D.get("air", (.50, .46, .40)), 1), D.get("ambient", .42)
    else:
        a, z = map(math.radians, el)
        sun.rotation_euler, sun.data.energy, sun.data.color = (math.pi/2-a, 0, math.pi-z), energy, colour
        e = next(n for n in S.s.world.node_tree.nodes if n.type == "VALTORGB").color_ramp.elements
        e[0].color, e[1].color, bg.inputs[1].default_value = (*low, 1), (*high, 1), sky*1.2
    for k, m in D["pieces"].items():
        S.piece(k, {q: [np.frombuffer(a[0], "f4").reshape(a[1]) for a in v] for q, v in m.items()})
    earth()
    g = bpy.data.materials.get("SrGlass")
    if g:          # a blind with light behind it: day indoors, lamps out of doors after dark
        N, L = g.node_tree.nodes, g.node_tree.links
        t = N.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(Path(D["maps"])/"SrGlass_g.png"))
        p = N["Principled BSDF"]
        L.new(t.outputs[0], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 2.4 if room else dict(day=.15, storm=.8).get(hour, 1.6)
    if room:          # the game's own ambient light has no shadow: every surface gives back a little of its own colour
        for m in bpy.data.materials:
            p = m.node_tree and m.node_tree.nodes.get("Principled BSDF")
            if p and m.name != "SrGlass":
                if p.inputs["Base Color"].links:
                    m.node_tree.links.new(p.inputs["Base Color"].links[0].from_socket, p.inputs["Emission Color"])
                else:
                    p.inputs["Emission Color"].default_value = p.inputs["Base Color"].default_value
                p.inputs["Emission Strength"].default_value = D.get("ambient", .42)
    for k, x, y, a, z, s in D["refs"]:
        S.place(k, (x, y, z), a, s)
    for at, c, w in D["lamps"]:
        q = bpy.data.lights.new("lamp", "POINT")
        q.energy, q.color, q.shadow_soft_size = w, c, .12
        o = bpy.data.objects.new("lamp", q)
        o.location = at
        S.s.collection.objects.link(o)
    from lite import fire, plants
    if D.get("fires"):
        fire.draw(bpy, D["fires"])
    if D.get("plants"):
        plants.draw(bpy, D["plants"])
    Path(out).mkdir(parents=True, exist_ok=True)
    big = bool(os.environ.get("BIG"))
    for v in want or D["views"]:
        eye, aim, lens = D["views"][v][:3]
        S.shoot(Path(out)/f"{v}.jpg", eye, aim, lens, size=(1200, 750) if big else (800, 500), spp=20 if big else 8, exposure=D.get("exposure", 0.))


main()
