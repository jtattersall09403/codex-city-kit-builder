"""python cities/show-woven-floating/look.py OUT SCENE [--big] [view ...]     A scene from eye height, outside and in its rooms, by the views of scenes.json, at its own hour.

Rooms are drawn with stand-ins of the held things at their true sizes; the pictures people are shown are drawn on the game's side."""
import json
import math
import sys
from pathlib import Path

import numpy as np

import place
import standins
from bench import stage
from stock import CUT, HERE, LIT, LOOKS, PANE, ROOTS, mesh  # noqa: F401
from lite import fire, plants

HOURS = dict(morning=dict(sun=(18, 95), sky=.95), day=dict(sun=(48, 200), sky=1.05), dusk=dict(sun=(15, 262), sky=1.15), night=dict(sun=(34, 210), sky=.16))
BRIGHT = dict(morning=.35, day=0., dusk=.9, night=1.3)


def floor(sc):
    e = np.r_[-400, -200, -110, np.linspace(-66, 66, 67), 110, 200, 400]
    X, Y = np.meshgrid(e, e)
    Z = sc.ground(X, Y)
    M = mesh.Mesh()
    k = np.clip((Z+.4)/1.2, 0, 1)[..., None]
    M.grid("ground", np.stack([X, Y, Z], -1), np.stack([X/3, Y/3], -1), np.array([.62, .62, .52])*(1-k)+np.array([1.05, 1.1, .95])*k)
    return M


def lights(S, F, unit=1., power=1., most=99):
    for q in fire.lights(F, unit):
        L = S.b.data.lights.new("l", "POINT")
        L.use_shadow = q["kind"] != "lantern"               # the game's lamps throw no shadow of their own cage
        L.energy, L.color, L.shadow_soft_size = 70*power*(1.6 if q["kind"] in ("hearth", "cook") else 1.), q["colour"], .10
        o = S.b.data.objects.new("l", L)
        o.location = q["at"]
        S.s.collection.objects.link(o)


def outside(sc, views, out, hour, size, spp):
    P = dict(sc.models)
    loose = mesh.Mesh()                                     # what lies in the yards
    for y in sc.yards if hasattr(sc, "yards") else ():
        if hasattr(y, "things"):
            f = place.record_yard(sc, y)
            place.checked(f)
            loose.add(standins.lots(y, json.loads((f/"furnish.json").read_text())), y.at)
    S = stage(P, glow=dict(morning=.5, day=.35, dusk=2.2, night=2.6)[hour], **HOURS[hour])
    if hour in ("dusk", "night"):
        sun = S.b.data.lights["sun"]
        sun.energy, sun.color = (4.6, (1., .66, .40)) if hour == "dusk" else (.35, (.55, .70, 1.))
    for n, m in P.items():
        S.piece(n, m.merged())
    for n, p, a in sc.refs:
        S.place(n, p, a)
    SOLID[:] = [np.concatenate([q[0] for k, rows in P[n].parts.items() if k != ROOTS for q in rows]) @ place.spin(a).T+p for n, p, a in sc.refs]+[np.concatenate([q[0] for rows in floor(sc).parts.values() for q in rows]),
                np.array([[(-900, 900, 0), (900, 900, 0), (900, -900, 0)], [(-900, 900, 0), (900, -900, 0), (-900, -900, 0)]], float)]
    if loose.count:
        S.piece("Loose", loose.merged())
        S.place("Loose")
    S.piece("Ground", floor(sc).merged())
    S.place("Ground")
    W = mesh.Mesh()
    W.quad("water", (-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0))
    S.piece("Water", W.merged())
    w = S.place("Water")
    S.skins["surface"] = (1, (.5, .8, .7), 6, .0)
    R = mesh.Mesh()
    R.quad("surface", (-900, 900, 0), (900, 900, 0), (900, -900, 0), (-900, -900, 0))
    S.piece("Surface", R.merged())
    roof = S.place("Surface")
    roof.visible_shadow = roof.visible_diffuse = False
    pb = S.material("surface").node_tree.nodes["Principled BSDF"]
    pb.inputs["Emission Color"].default_value, pb.inputs["Emission Strength"].default_value = (.42, .80, .66, 1), .9
    lights(S, sc.fires, power=1. if hour in ("dusk", "night") else .4)
    fire.draw(S.b, sc.fires)
    plants.draw(S.b, sc.plants)
    for n, v in views.items():
        low = v["eye"][2] < -.05
        w.hide_render = low
        roof.hide_render = not low
        if low:
            deep(S, v, out/f"{sc.id}-{n}.jpg", size, spp)
        else:
            S.shoot(out/f"{sc.id}-{n}.jpg", v["eye"], v["look"], v["lens"], size, spp, exposure=BRIGHT[hour])


SOLID = []                                                  # every triangle that stands in the lake, for the haze


def distance(v, size):
    """How far each point of the picture is, by one ray a pixel."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    E = EmbreeScene()
    TriangleMesh(E, np.concatenate(SOLID).astype("f4"))
    e, f = np.array(v["eye"], float), np.array(v["look"], float)
    f = (f-e)/np.linalg.norm(f-e)
    x = np.cross(f, (0, 0, 1.))
    x /= np.linalg.norm(x)
    y = np.cross(x, f)
    k = 18/v["lens"]
    a, c = np.meshgrid((np.arange(size[0])+.5)/size[0]*2-1, (1-(np.arange(size[1])+.5)/size[1]*2)*size[1]/size[0])
    d = f+a[..., None]*k*x+c[..., None]*k*y
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    d = d.reshape(-1, 3).astype("f4")
    h = E.run(np.tile(e.astype("f4"), (len(d), 1)), d, query="DISTANCE")
    return np.minimum(h, 60).reshape(size[1], size[0], 1)


def deep(S, v, path, size, spp):
    """Under the lake: green light from above, and everything going out into it with distance (a second pass that draws distance alone)."""
    from PIL import Image
    b, s = S.b, S.s
    bg = s.world.node_tree.nodes["Background"]
    had = [q.from_socket for q in bg.inputs[0].links], bg.inputs[1].default_value
    for q in list(bg.inputs[0].links):
        s.world.node_tree.links.remove(q)
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.36, .72, .60, 1), 1.1
    S.shoot(path, v["eye"], v["look"], v["lens"], size, spp, exposure=.5)
    bg.inputs[1].default_value = had[1]
    for q_ in had[0]:
        s.world.node_tree.links.new(q_, bg.inputs[0])
    F = distance(v, size)
    A = np.asarray(Image.open(path).convert("RGB"), "f4")/255
    y = np.linspace(0, 1, A.shape[0])[:, None, None]
    fog = np.array((.10, .25, .22))*(1.6-1.15*y)
    T = np.exp(-F*np.array((.13, .060, .068)))
    Image.fromarray((np.clip(A*T*np.array((.82, 1.05, .95))+fog*(1-T), 0, 1)*255).astype("u1")).save(path, quality=88)


def inside(sc, r, views, out, size, spp):
    from lite.inside import Inside
    f = place.D/"rooms"/r.id
    J = json.loads((f/"furnish.json").read_text())
    P = {r.id: r.mesh, "Loose": standins.lots(r, J), **{q["leaf"]: sc.models[q["leaf"]] for q in r.doors if q["leaf"] in sc.models}}
    from bench import skins
    used = {q for m in P.values() for q in m.parts}
    S = Inside(skins(used), place.MAPS, cutout=CUT, ambient=.9, tone=(1., .93, .82), lit=PANE, glow=2.6)
    if LIT in used:
        S.lit = LIT
        S.material(LIT)
        S.lit = PANE
    for n, m in P.items():
        if m.count:
            S.piece(n, m.merged())
    S.place(r.id)
    if P["Loose"].count:
        S.place("Loose")
    for q in r.doors:
        if q["leaf"] in P:
            S.place(q["leaf"], q["at"], q["looks"]-math.pi/2)
    for q in r.waters:
        W = mesh.Mesh()
        n = 20
        W.poly("water", [(q["at"][0]+q["radius"]*math.cos(a), q["at"][1]+q["radius"]*math.sin(a), q["at"][2]) for a in np.arange(n)*math.tau/n])
        S.skins["water"] = (1, (.016, .034, .026), 300, .6)
        S.piece("w"+q["id"], W.merged())
        S.place("w"+q["id"])
    lights(S, r.fires, power=3.2)
    for q in r.lights:
        S.lamp(q["at"], tuple(q["colour"]), 210*q["strength"], .5, True)
    fire.draw(S.b, r.fires)
    S.furnished = f
    for n, v in views.items():
        S.shoot(out/f"{sc.id}-{n}.jpg", v["eye"], v["look"], v["lens"], size, spp)


if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if not q.startswith("--")]
    out, id, want = Path(a[0]), a[1], a[2:]
    out.mkdir(parents=True, exist_ok=True)
    sc = place.made(id)
    J = next(s for s in json.loads((HERE/"scenes.json").read_text())["scenes"] if s["id"] == id)
    big = "--big" in sys.argv
    size, spp = ((1280, 800), 24) if big else ((840, 520), 10)
    V = {}
    for v in J["views"]:
        n = v["name"].replace(" ", "-")
        if not want or n in want:
            V.setdefault(v.get("room"), {})[n] = {**v, "eye": [p-(q if not v.get("room") else 0) for p, q in zip(v["eye"], (*sc.o[:2], 0))], "look": [p-(q if not v.get("room") else 0) for p, q in zip(v["look"], (*sc.o[:2], 0))]}
    if None in V and "--rooms" not in sys.argv:
        outside(sc, V[None], out, J["hour"], size, spp)
    for r in sc.rooms:
        if r.id in V and "--out" not in sys.argv:
            place.record(sc, r)
            print(place.checked(place.D/"rooms"/r.id))
            inside(sc, r, V[r.id], out, size, spp)
