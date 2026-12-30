"""python cities/coldbrine/inside_look.py OUT ROOM [view ...]     A room by its own lights. ROOM: Mine, PanHouse, Hut, Shed, WardensHouse. SIZE, SPP, JOBS as look.py."""
import importlib
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core"), str(HERE.parent/"marshgate")]
ROOMS = dict(Mine="mine_room", PanHouse="rooms", Hut="rooms", Shed="rooms", WardensHouse="rooms")


def ambient(S, up, down, sides):
    """The room's own even light: from every side, shaded by nothing, as the game has it."""
    for c, turn in ((up, (0, 0, 0)), (down, (3.1416, 0, 0)), *[(sides, t) for t in ((1.57, 0, 0), (-1.57, 0, 0), (0, 1.57, 0), (0, -1.57, 0))]):
        L = S.b.data.lights.new("ambient", "SUN")
        L.energy, L.color, L.use_shadow, L.angle, L.specular_factor = max(c)*3.14, [v/max(c) for v in c], False, 0., 0.
        o = S.b.data.objects.new("ambient", L)
        o.rotation_euler = turn
        o.visible_glossy = False
        S.s.collection.objects.link(o)


def water(S, x0, y0, x1, y1, z):
    b = S.b
    m = b.data.materials.new("water")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    t, g, f, x, o = [n.new("ShaderNode"+k) for k in ("BsdfTransparent", "BsdfGlossy", "Fresnel", "MixShader", "OutputMaterial")]
    t.inputs[0].default_value = (.05, .07, .07, 1)
    g.inputs["Roughness"].default_value = .015
    f.inputs["IOR"].default_value = 1.45
    for a, c in ((f.outputs[0], x.inputs[0]), (t.outputs[0], x.inputs[1]), (g.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])):
        l.new(a, c)
    q = b.data.meshes.new("water")
    q.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    q.materials.append(m)
    ob = b.data.objects.new("water", q)
    ob.visible_shadow = False
    S.s.collection.objects.link(ob)


def main(out, room, want):
    D = importlib.import_module(ROOMS[room]).scene(room)
    want = want or [v for v in D["views"] if v != "plan"]
    jobs = int(os.environ.get("JOBS", "1"))
    if jobs > 1 and len(want) > 1:
        P = [subprocess.Popen([sys.executable, __file__, out, room, *want[i::jobs]], env={**os.environ, "JOBS": "1"}, stdout=subprocess.DEVNULL) for i in range(min(jobs, len(want)))]
        if any(p.wait() for p in P):
            raise SystemExit("a view failed")
        return
    from lite import fire
    import joinery
    from lite.inside import Inside
    from look import skins
    S = Inside(skins(), HERE/"draft"/"maps", (), ambient=0., lit="CbPane", glow=.9)
    ambient(S, *D["ambient"])
    for k, m in D["pieces"].items():
        S.piece(k, m)
    for k, x, y, a, z in D["placed"]:
        S.place(k, (x, y, z), a, 1.)
    S.furnish(HERE/"draft"/"rooms"/room, {w: joinery.model(w) for w in joinery.MADE}, blocks=not os.environ.get("MADE"))      # what stands in it, before anybody sees it
    for w in D.get("water", ()):
        S.water = water(S, *w)
    fire.draw(S.b, D["fires"], bright=1.1)
    for q in D["lights"]:
        if q.get("beam"):
            L = S.b.data.lights.new("beam", "SPOT")
            L.energy, L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = q["watts"], q["colour"], q["beam"], .35, .25
            o = S.b.data.objects.new("beam", L)
            o.location = q["at"]
            S.s.collection.objects.link(o)
        else:
            S.lamp(q["at"], q["colour"], q["watts"], q.get("soft", .10), q.get("shadow", True))
    for o in S.b.data.objects:
        if o.type == "LIGHT":
            o.visible_glossy = False
    haze = D.get("haze", 0.)*float(os.environ.get("HAZE", "0"))
    if haze:
        w = S.s.world.node_tree
        v = w.nodes.new("ShaderNodeVolumeScatter")
        v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value = haze, .35
        w.links.new(v.outputs[0], next(n for n in w.nodes if n.type == "OUTPUT_WORLD").inputs["Volume"])
    Path(out).mkdir(parents=True, exist_ok=True)
    size = tuple(int(v) for v in os.environ.get("SIZE", "1200x750").split("x"))
    for w in want:
        eye, aim, lens = D["views"][w][:3]
        S.shoot(Path(out)/f"{w}.jpg", eye, aim, lens, size=size, spp=int(os.environ.get("SPP", "24")), exposure=D.get("exposure", 1.)+sum(D["views"][w][3:]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
