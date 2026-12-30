"""Look at a Place of the kit by its own lights: inside, or outside at dusk, day or night. Working pictures; the furniture that is the game's stands as plain shapes."""
import math
import sys

import numpy as np

import stock
from halls import Place
from lite import fire
from lite.show import Stage

SKINS = {k: (1, (.5, .5, .5), v["gloss"], v["spec"]) for k, v in stock.LOOKS.items()}
SKINS[stock.METAL] += (stock.LOOKS[stock.METAL]["env"],)
SKINS.update(land=(1, (.1, .1, .05), 12, .1), water=(1, (.01, .015, .012), 400, .5), _wood=(1, (.10, .062, .036), 20, .15), _cloth=(1, (.22, .16, .10), 8, .05))
HOURS = dict(morning=dict(sun=(35, 42), sky=1.55), day=dict(sun=(48, 215), sky=1.), dusk=dict(sun=(13, 262), sky=.8), night=dict(sun=(35, 200), sky=.06), dawn=dict(sun=(18, 132), sky=.83))


class Look(Stage):
    def __init__(self, hour="day", inside=False, ambient=(.030, .034, .038)):
        h = HOURS[hour]
        super().__init__(SKINS, cutout=(stock.LEAF, stock.COVER, stock.FIBRE, stock.SHED, stock.LOCKS, stock.WASH), maps=stock.HERE/"draft"/"maps", sun=h["sun"], sky=h["sky"], both=("water", "land", stock.CLOTH))
        self.hour, self.inside = hour, inside
        sun = self.b.data.lights["sun"]
        if hour == "night":
            sun.energy, sun.color = .35, (.55, .68, 1.)
        elif hour == "dawn":
            sun.energy, sun.color = 4.8, (1., .72, .47)
            ramp = next(n for n in self.s.world.node_tree.nodes if n.type == 'VALTORGB')
            stops = ramp.color_ramp.elements
            stops[0].color = (1., .69, .47, 1.)
            stops[1].color = (.14, .27, .48, 1.)
            stops.new(.17).color = (.64, .53, .62, 1.)
        elif hour == "dusk":
            sun.energy, sun.color = 2.6, (1., .62, .38)
            # Warm low horizon against the remaining blue overhead.
            ramp = next(n for n in self.s.world.node_tree.nodes if n.type == 'VALTORGB')
            stops = ramp.color_ramp.elements
            stops[0].color = (1., .52, .23, 1.)
            stops[1].color = (.09, .17, .38, 1.)
            stops.new(.21).color = (.44, .27, .30, 1.)
        if inside:
            for o in [o for o in self.b.data.objects if o.type == "LIGHT"]:
                self.b.data.objects.remove(o)
            n = self.s.world.node_tree
            bg = n.nodes["Background"]
            for q in list(bg.inputs[0].links):
                n.links.remove(q)
            bg.inputs[0].default_value, bg.inputs[1].default_value = (.02, .03, .04, 1), 1.
            for turn in ((0, 0, 0), (math.pi, 0, 0), (1.57, 0, 0), (-1.57, 0, 0), (0, 1.57, 0), (0, -1.57, 0)):      # the room's own even light, as the game has it
                L = self.b.data.lights.new("ambient", "SUN")
                L.energy, L.color, L.use_shadow = max(ambient)*3.14, [v/max(ambient) for v in ambient], False
                o = self.b.data.objects.new("ambient", L)
                o.rotation_euler = turn
                self.s.collection.objects.link(o)
            self.s.cycles.sample_clamp_indirect = 4

    def material(self, k):
        new = k not in self.mats
        m = super().material(k)
        n, l = m.node_tree.nodes, m.node_tree.links
        g = self.maps/f"{k}_g.png"
        if new and g.exists():
            p = n["Principled BSDF"]
            t = n.new("ShaderNodeTexImage")
            t.image = self.b.data.images.load(str(g))
            l.new(t.outputs[0], p.inputs["Emission Color"])
            p.inputs["Emission Strength"].default_value = 2.6 if self.inside or self.hour == "night" else 1.4
            if k == stock.PANE and not self.inside:
                p.inputs["Emission Strength"].default_value = 4.6
        if new and k == stock.PANE and self.inside:
            # Lamp panes are drawn opaque in the working view. They must
            # transmit the light of the wick, while cage bars cast shadows.
            path = n.new("ShaderNodeLightPath")
            glass = n.new("ShaderNodeBsdfTransparent")
            glass.inputs[0].default_value = (.87, .77, .64, 1.)
            blend = n.new("ShaderNodeMixShader")
            output = next(node for node in n if node.type == "OUTPUT_MATERIAL")
            l.new(path.outputs["Is Shadow Ray"], blend.inputs[0])
            l.new(output.inputs[0].links[0].from_socket, blend.inputs[1])
            l.new(glass.outputs[0], blend.inputs[2])
            l.new(blend.outputs[0], output.inputs[0])
        if new and k == "water":
            n.clear()
            t, q, f, x, o = [n.new("ShaderNode"+v) for v in ("BsdfTransparent", "BsdfGlossy", "Fresnel", "MixShader", "OutputMaterial")]
            t.inputs[0].default_value = (.30, .42, .40, 1) if self.inside else (.10, .15, .12, 1)
            q.inputs["Roughness"].default_value = .03
            w, bp = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
            # Ripples stay the same size on a small bath and the open marsh.
            coords = n.new("ShaderNodeNewGeometry")
            wind = n.new("ShaderNodeVectorMath")
            wind.operation = 'MULTIPLY'
            wind.inputs[1].default_value = (.82, 2.4, 1.)
            l.new(coords.outputs["Position"], wind.inputs[0])
            l.new(wind.outputs[0], w.inputs[0])
            w.inputs["Detail"].default_value = 2.1
            w.inputs["Scale"].default_value = 1.55
            bp.inputs["Strength"].default_value = .14 if self.inside else .21
            bp.inputs["Distance"].default_value = .051
            l.new(bp.outputs[0], f.inputs["Normal"])
            l.new(w.outputs[0], bp.inputs["Height"])
            l.new(bp.outputs[0], q.inputs["Normal"])
            f.inputs["IOR"].default_value = 1.33
            for a, c in ((f.outputs[0], x.inputs[0]), (t.outputs[0], x.inputs[1]), (q.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])):
                l.new(a, c)
        return m

    def show(self, P, extra=None):
        """Every piece, light, fire and water of a Place."""
        used = {r[0] for r in P.refs}
        for k in sorted(used):
            if k not in self.data:
                self.piece(k, Place.PIECES[k].merged())
        for k, x, y, z, a in P.refs:
            self.place(k, (x, y, z), a)
        for k, m in (extra or {}).items():
            self.piece(k, m.merged())
            self.place(k)
        for i, w in enumerate(P.water):
            from lite.mesh import Mesh
            m = Mesh()
            m.poly("water", [(*p, 0.) for p in w["outline"]], [(0, 0)]*len(w["outline"]))
            self.piece(f"water{i}", m.merged())
            self.place(f"water{i}", w["at"])
        for q in P.lights:
            if q.get("beam"):
                L = self.b.data.lights.new("beam", "SPOT")
                L.spot_size, L.spot_blend, L.shadow_soft_size = q["beam"], .5, .4
            else:
                L = self.b.data.lights.new("lamp", "POINT")
                L.shadow_soft_size = .12
                L.use_shadow = q.get("shadow", False) if not self.inside else True
            L.energy, L.color = q["watts"], q["colour"]
            o = self.b.data.objects.new("lamp", L)
            o.location = q["at"]
            o.visible_glossy = False
            self.s.collection.objects.link(o)
        if P.plants:
            from lite import plants
            plants.draw(self.b, P.plants, scene=self.s)
        if P.fires:
            fire.draw(self.b, P.fires, bright=1.2)
            for q in fire.lights(P.fires):
                L = self.b.data.lights.new("fire", "POINT")
                L.energy, L.color, L.shadow_soft_size = 45.*(q.get("radius", 4.)/3.7), (1., .60, .28), .12
                L.use_shadow = self.inside
                o = self.b.data.objects.new("fire", L)
                o.location = q["at"]
                self.s.collection.objects.link(o)

    def haze(self, d=.012, colour=(.75, .85, .9)):
        w = self.s.world.node_tree
        v = w.nodes.new("ShaderNodeVolumeScatter")
        v.inputs["Density"].default_value, v.inputs["Anisotropy"].default_value, v.inputs[0].default_value = d, .3, (*colour, 1)
        w.links.new(v.outputs[0], next(n for n in w.nodes if n.type == "OUTPUT_WORLD").inputs["Volume"])


def grass(land, clear=(), seed=3, n=5200, half=42., water=.06):
    """For the pictures only: the marsh's own grass and fern, which the game lays itself, kept off whatever stands on it. land: the drawn ground; clear: the drawn pieces' triangles."""
    from lite.mesh import Mesh
    from scipy.interpolate import RegularGridInterpolator
    from sheets import leaf
    P = land.parts["land"][0][0].reshape(-1, 3)
    X, Y = np.unique(P[:, 0].round(3)), np.unique(P[:, 1].round(3))
    Z = np.zeros((len(X), len(Y)))
    Z[np.searchsorted(X, P[:, 0].round(3)), np.searchsorted(Y, P[:, 1].round(3))] = P[:, 2]
    f = RegularGridInterpolator((X, Y), Z, bounds_error=False, fill_value=-9)
    taken = set()
    for T in clear:
        T = T.reshape(-1, 3, 3)
        for w in np.random.default_rng(1).dirichlet((1, 1, 1), 40):
            taken |= set(map(tuple, np.floor((T*w[None, :, None]).sum(1)[:, :2]/.7).astype(int).tolist()))
    g, m = np.random.default_rng(seed), Mesh()
    C = leaf.CELLS
    for _ in range(n):
        x, y = g.uniform(-half, half, 2)
        z = float(f((x, y)))
        k = (int(np.floor(x/.7)), int(np.floor(y/.7)))
        if z < water or k in taken:
            continue
        c = "fern" if g.random() < .16 else "grass"
        r = C[c]
        s, a = g.uniform(.45, 1.05)*(1. if c == "grass" else .9), g.uniform(0, math.pi)
        for q in (0, 1.57):
            d = np.array((math.cos(a+q), math.sin(a+q), 0))*s*.55
            o = np.array((x, y, z-.04))
            t = np.array((g.uniform(-.12, .12), g.uniform(-.12, .12), s))
            v = g.uniform(.6, 1.05)
            m.quad(stock.LEAF, o-d, o+d, o+d+t, o-d+t, [(r[0], 1-r[3]), (r[2], 1-r[3]), (r[2], 1-r[1]), (r[0], 1-r[1])], [v*.6, v*.6, v, v], [(0, 0, 1)]*4)
    return m


def shots(P, views, out, hour="day", inside=False, size=(1100, 690), spp=20, exposure=0., extra=None, ambient=(.030, .034, .038)):
    carried = inside and not (P.lights or P.fires)
    S = Look(hour, inside, (.018,.021,.024) if carried else ambient)
    S.show(P, extra)
    if carried:
        light = S.b.data.lights.new("visitor", "POINT")
        light.energy, light.color, light.shadow_soft_size = 248., (1., .54, .27), .30
        light.use_custom_distance, light.cutoff_distance = True, 12.
        hand = S.b.data.objects.new("visitor", light)
        S.s.collection.objects.link(hand)
    for n, (eye, aim, lens, *e) in views.items():
        if carried:
            forward = np.subtract(aim, eye, dtype=float)
            forward /= np.linalg.norm(forward)
            right = np.cross(forward, [0., 0., 1.])
            right /= max(np.linalg.norm(right), 1e-6)
            hand.location = eye - .19*right + .23*forward - .22*np.cross(right, forward)
        S.shoot(f"{out}/{n}.jpg", eye, aim, lens, size=size, spp=spp, exposure=exposure+sum(e))


def sheet(paths, to, wide=2, w=760):
    from PIL import Image
    I = [Image.open(p).convert("RGB") for p in paths]
    h = round(w*I[0].height/I[0].width)
    S = Image.new("RGB", (w*wide, h*math.ceil(len(I)/wide)))
    for i, a in enumerate(I):
        S.paste(a.resize((w-4, h-4)), (i % wide*w, i//wide*h))
    S.save(to, quality=86)


if __name__ == "__main__":
    print(np.__version__, sys.argv)
