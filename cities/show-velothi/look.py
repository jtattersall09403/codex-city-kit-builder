"""python cities/show-velothi/look.py OUT SCENE [out|ROOM ...] [--review GROUP] [--views a,b]     The scene's own views, by its own hour and lamps. SIZE=960x540 SPP=16.

A view is written in the scene (site.views and room.views): name: (eye, aim, lens)."""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

import land
import place
from place import DRAFT, HERE, PRE, S, T, Mesh, spin

HOURS = {  # sun height and side, sun strength and colour, sky strength, horizon and zenith colour, haze a metre, exposure
    "day": ((38, 205), 4.2, (1., .90, .76), .95, (.62, .66, .64), (.20, .32, .46), .0016, .15),
    "dusk": ((7, 255), 1.7, (1., .52, .30), .42, (.66, .42, .34), (.13, .17, .30), .0030, .85),
    "morning": ((14, 100), 2.6, (1., .76, .56), .62, (.68, .60, .52), (.22, .33, .42), .0045, .45),
    "night": ((40, 160), .22, (.55, .68, 1.), .10, (.10, .13, .20), (.02, .03, .07), .0020, 1.6),
}


def skins():
    from try_ import skins as f
    return f()


def ground_mesh(c, reach=95.):
    m = Mesh()
    for step, r0, r1 in ((.75, 0, 42), (3., 41., reach)):
        A = np.arange(-r1, r1+step, step)
        X, Y = np.meshgrid(A, A, indexing="ij")
        Z = land.ground(X+c[0], Y+c[1])-(0. if r0 == 0 else .06)
        P = np.stack([X, Y, Z], -1)
        gx, gy = np.gradient(Z, step, axis=0), np.gradient(Z, step, axis=1)
        N = np.stack([-gx, -gy, np.ones_like(Z)], -1)
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
        n1, n2 = land.noise(X+c[0], Y+c[1], 21, .8), land.noise(X+c[0], Y+c[1], 22, 3.)
        wet = np.clip((.55-Z)/.5, 0, 1)[..., None]
        steep = np.clip((.86-N[..., 2:])/.12, 0, 1)
        grass, mud, sand = np.array((.085, .092, .042)), np.array((.075, .062, .045)), np.array((.20, .17, .125))
        k = np.clip(.5+.5*n1+.35*n2, 0, 1)[..., None]
        C = grass*(k)+mud*(1-k)
        C = C*(1-steep)+np.array((.07, .06, .05))*steep
        C = C*(1-wet)+np.array((.045, .042, .034))*wet
        if getattr(land, "SANDY", None) and tuple(c) in land.SANDY:
            C = C*.25+sand*.75*(1-.5*wet)
        q = lambda B: np.stack([B[:-1, :-1], B[1:, :-1], B[1:, 1:], B[:-1, 1:]], 2)
        keep = np.maximum(np.abs(q(X[..., None])[..., 0]).max(-1), np.abs(q(Y[..., None])[..., 0]).max(-1)) >= r0
        idx = [0, 1, 2, 0, 2, 3]
        f = lambda B: q(B)[keep][:, idx].reshape(-1, B.shape[-1])
        m.tris("ground", f(P), f(P)[:, :2]/3., f(C)*4., f(N))
    return m


def tufts(c, bare, n=9000, reach=60.):
    """Grass and reed for the picture alone: the game has its own."""
    m = Mesh()
    g = np.random.default_rng(5)
    P = g.uniform(-reach, reach, (n, 2))
    Z = land.ground(P[:, 0]+c[0], P[:, 1]+c[1])
    k = (land.noise(P[:, 0]+c[0], P[:, 1]+c[1], 21, .8) > -.35) & (Z > .12) & ~bare(P[:, 0], P[:, 1])
    T3, C, N = [], [], []
    for (x, y), z in zip(P[k], Z[k]):
        tall = g.uniform(.25, .75)*(1.5 if z < .7 else 1.)
        col = np.array((.10, .115, .045))*g.uniform(.6, 1.3)*np.array((g.uniform(.9, 1.35), 1., g.uniform(.7, 1.1)))
        for _ in range(9):
            a, r = g.uniform(0, 6.28), g.uniform(0, .22)
            p = np.array([x+r*math.cos(a), y+r*math.sin(a), z-.03])
            e = np.array([math.cos(a+1.6), math.sin(a+1.6), 0])*g.uniform(.008, .020)
            tip = p+np.array([math.cos(a)*tall*.35, math.sin(a)*tall*.35, tall*g.uniform(.7, 1.1)])
            mid = p*.45+tip*.55+[0, 0, tall*.10]
            T3 += [[p-e, p+e, mid], [mid-e*.6, mid+e*.6, tip]]
            C += [[col*.5, col*.5, col], [col, col, col*1.5]]
    T3 = np.array(T3)
    m.tris("blades", T3.reshape(-1, 3), np.zeros((len(T3)*3, 2)), np.array(C).reshape(-1, 3)*4, np.tile([0, 0, 1.], (len(T3)*3, 1)))
    return m


def glowing(st):
    """Glass and hide give out their own light, by their light sheets."""
    for k, e in S.GLOW.items():
        m = st.material(k)
        n, l = m.node_tree.nodes, m.node_tree.links
        t = n.new("ShaderNodeTexImage")
        t.image = st.b.data.images.load(str(st.maps/f"{k}_g.png"))
        p = n["Principled BSDF"]
        l.new(t.outputs[0], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = e*getattr(st, "lit", 1.)


def point(st, at, colour, watts, r=.10, shadow=True):
    L = st.b.data.lights.new("p", "POINT")
    L.energy, L.color, L.shadow_soft_size, L.use_shadow = watts, colour, r, shadow
    o = st.b.data.objects.new("p", L)
    o.location = [float(v) for v in at]
    o.visible_glossy = False
    st.s.collection.objects.link(o)


RED = (1., .30, .14)


def stand_ins(st, folder, at=np.zeros(3)):
    """The held furniture and loose things as our own plain models of their kind at their true size (props.py)."""
    from types import SimpleNamespace
    explorer = str(place.ROOT/"viewer"/"explorer")
    if explorer not in sys.path:
        sys.path.insert(0, explorer)
    import pack

    space = pack.Space(folder.name)
    city = SimpleNamespace(refs=[], files=[], wrong=[])
    shop = pack.props.Shop("dun")
    pack.furnish(city, shop, space, folder, pack.load(folder/"room.json"), pack.turn(0, at), True)
    if city.wrong:
        raise ValueError(city.wrong)
    paint = pack.props.paint
    sheets = {name.lower(): name for name in paint.MAKES.values()}
    # These props only belong in the drawing. Resolve their sheets from
    # the dressing kit's own work folder and leave our export intact.
    if not isinstance(st.maps, PreviewMaps):
        st.maps = PreviewMaps(st.maps, paint.OUT)
    if not (paint.OUT/(paint.MAKES["dun"]+".png")).exists():
        paint.OUT.mkdir(parents=True, exist_ok=True)
        paint.one("dun")
    for i, (_, shapes, transform) in enumerate(space.parts):
        for j, g in enumerate(shapes):
            name = f"preview-{folder.name}-{i}-{j}"
            sheet = g["sheet"].split("\\")[-1]
            mat = sheets.get(sheet.lower(), sheet)
            st.skins[mat] = (2., (.43, .31, .21), 35, .3)
            pos = pack.move(transform, g["P"])
            normals = g["N"] @ np.linalg.inv(transform[:3, :3])
            normals /= np.maximum(1e-8, np.linalg.norm(normals, axis=1)[:, None])
            uv = g["UV"]*[1, -1]+[0, 1]
            idx = g["I"]
            st.piece(name, {mat: (pos[idx], uv[idx], g["C"][idx], normals[idx])})
            st.place(name)


class PreviewMaps:
    """Both renderers resolve the same sheets, even after the scene is built."""
    def __init__(self, stone, dressing):
        self.stone = stone
        self.dressing = dressing

    def __truediv__(self, filename):
        path = self.stone/filename
        return path if path.exists() else self.dressing/filename


def outside(site, out, want, size, spp):
    from lite.show import Stage
    from lite import fire
    h = HOURS[site.hour]
    st = Stage({**skins(), "ground": (3., (.25, .25, .25), 8, .08), "blades": (3., (.25, .25, .25), 10, .1)}, (*S.CUTOUT, "blades"), DRAFT/"maps", sun=h[0], sky=h[3])
    st.lit = 1. if site.hour in ("dusk", "night") else .5
    sun = st.b.data.lights["sun"]
    sun.energy, sun.color = h[1], h[2]
    for n in st.s.world.node_tree.nodes:
        if n.type == "VALTORGB":
            n.color_ramp.elements[0].color, n.color_ramp.elements[1].color = (*h[4], 1), (*h[5], 1)
    glowing(st)
    P = place.models(sorted({r[0] for r in site.refs}))
    from lite import shade
    shade.place(P, [(k, np.array([x, y, z]), a, 1.) for k, x, y, a, z in site.refs], low=.42, store=DRAFT/"work"/f"shade-{site.id}.pkl")
    for k, m in P.items():
        st.piece(k, m.merged())
    for k, x, y, a, z in site.refs:
        st.place(k, (x, y, z), a)
    st.piece("ground", ground_mesh(site.c).merged())
    st.place("ground")
    st.piece("tufts", tufts(site.c, getattr(site, "bare", lambda x, y: np.zeros_like(x, bool))).merged())
    st.place("tufts")
    w = Mesh()
    w.quad("water", (-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0))
    st.piece("sea", w.merged())
    st.place("sea")
    for sp in site.spaces:
        f = DRAFT/"outdoors"/sp["id"]
        if (f/"furnish.json").exists():
            x0, y0, x1, y1 = sp["zone"]
            cx, cy = (x0+x1)/2, (y0+y1)/2
            stand_ins(st, f, np.array([cx, cy, sp.get("z", site.g(cx, cy))]))
    dim = {"day": .25, "morning": .5}.get(site.hour, 1.)
    for f in site.fires:
        lamp = f["kind"] == "lantern"
        if f["light"]:
            point(st, np.array(f["at"])+[0, 0, 0 if lamp else .6], RED if lamp else (1., .50, .20), (190 if lamp else 420)*dim, .16)
    fire.draw(st.b, [f for f in site.fires if f["kind"] not in ("lantern", "smoke")], bright=1.3)
    for at, c, e in getattr(site, "extra", ()):
        point(st, at, c, e, .4)
    if h[6]:                                                # haze: a thin scatter in the air round the scene
        haze(st, h[6]*getattr(site, "mist", 1.))
    for n, (eye, aim, lens) in site.views.items():
        if want and n not in want:
            continue
        st.shoot(Path(out)/f"{site.id}-{n.replace(' ', '_')}.jpg", eye, aim, lens, size, spp, h[7]+getattr(site, "lift", 0.))


def haze(st, density, colour=(.80, .84, .86)):
    b = st.b
    b.ops.mesh.primitive_cube_add(size=1., location=(0, 0, 28)) if False else None
    me = b.data.meshes.new("air")
    q = [(x*160, y*160, z) for z in (-6, 60) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me.from_pydata(q, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    m = b.data.materials.new("air")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    v, o = n.new("ShaderNodeVolumeScatter"), n.new("ShaderNodeOutputMaterial")
    v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value, v.inputs["Color"].default_value = density, .3, (*colour, 1)
    l.new(v.outputs[0], o.inputs["Volume"])
    me.materials.append(m)
    ob = b.data.objects.new("air", me)
    st.s.collection.objects.link(ob)
    st.s.cycles.volume_step_rate, st.s.cycles.volume_max_steps = 6., 32


def inside(room, out, want, size, spp):
    from lite.show import Stage
    from lite import fire, shade
    st = Stage(skins(), S.CUTOUT, DRAFT/"maps", sun=(40, 200), sky=0.)
    st.b.data.lights["sun"].energy = 0.
    st.lit = 1.
    glowing(st)
    a = np.array(room.ambient)
    for c, t in ((a*1.1, (0, 0, 0)), (a*.8, (math.pi, 0, 0)), *[(a, t) for t in ((1.57, 0, 0), (-1.57, 0, 0), (0, 1.57, 0), (0, -1.57, 0))]):
        L = st.b.data.lights.new("ambient", "SUN")
        L.energy, L.color, L.use_shadow, L.specular_factor = max(c)*1.9, [v/max(c) for v in c], False, 0.
        o = st.b.data.objects.new("ambient", L)
        o.rotation_euler = t
        o.visible_glossy = False
        st.s.collection.objects.link(o)
    P = place.models(sorted({r[0] for r in room.refs}))
    shade.place(P, [(k, np.array([x, y, z]), t, 1.) for k, x, y, t, z in room.refs], low=.40, store=DRAFT/"work"/f"shade-{room.name}.pkl")
    for k, m in P.items():
        st.piece(k, m.merged())
    for k, x, y, t, z in room.refs:
        st.place(k, (x, y, z), t)
    if room.water is not None:
        m = Mesh()
        x0, y0 = np.min([q["lo"][:2] for q in room.zones], axis=0)
        x1, y1 = np.max([q["hi"][:2] for q in room.zones], axis=0)
        z = room.water
        m.quad("water", (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
        st.piece("w", m.merged())
        st.place("w")
    stand_ins(st, DRAFT/"rooms"/room.name)
    for f in room.fires:
        lamp = f["kind"] == "lantern"
        if f["light"]:
            c = f.get("colour") or (RED if lamp and "candle" not in f["id"] else (1., .52, .24))
            point(st, np.array(f.get("light_at", f["at"]))+[0, 0, 0 if lamp or "light_at" in f else .5], c, f.get("watts", 95 if lamp else 170), .14)
    for q in room.lights:
        point(st, q["at"], q["colour"], q.get("watts", 120), q.get("soft", .5))
    fire.draw(st.b, [f for f in room.fires if f["kind"] not in ("lantern", "smoke")], bright=1.2)
    if room.haze:
        haze(st, room.haze*.35, (.85, .80, .76))
    for n, (eye, aim, lens) in room.views.items():
        if want and n not in want:
            continue
        st.shoot(Path(out)/f"{room.name}-{n.replace(' ', '_')}.jpg", eye, aim, lens, size, spp, 1.0+getattr(room, "lift", 0.))


def main(argv):
    out, scene, *rest = argv
    def option(flag):
        if flag in rest:
            i = rest.index(flag)
            value = rest[i+1]
            del rest[i:i+2]
            return value

    names = option("--views")
    want = names.split(",") if names else None
    group = option("--review")
    place.load(scene)
    if group:
        # Review eyes and targets are local to the building or site.
        rooms = {r.name: r for r in place.ROOMS}
        for name, room, eye, aim, lens in json.loads((HERE/"review.json").read_text())[group]:
            target = rooms.get(room) if room else place.SITES[0]
            if target is None:
                raise ValueError(f"{room} in {group} does not belong to {scene}")
            target.views[name] = (eye, aim, lens)
    Path(out).mkdir(parents=True, exist_ok=True)
    size, spp = tuple(int(v) for v in os.environ.get("SIZE", "960x540").split("x")), int(os.environ.get("SPP", "16"))
    for k in rest or ["out"]:
        if k == "out":
            outside(place.SITES[0], out, want, size, spp)
        else:
            inside(next(r for r in place.ROOMS if r.name == k), out, want, size, spp)


if __name__ == "__main__":
    main(sys.argv[1:])
