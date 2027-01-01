"""A place or a room put together from pieces: what stands where, once, for the export, the checks and the pictures alike.

    s = Site('show')
    s.put('Deck48', lambda: frame.deck(), (0, 0, 2.4), 0., 'the first deck')      # one model for each key, any number of places
    s.lamp((x, y, z), kind='lantern'); s.plant('fern', (x, y, z), tall=.8)
    s.shot('front.pkl', views)                                                     # for look.py
"""
import math
import pickle
from pathlib import Path

import numpy as np

from stock import CUT, LOOKS, mesh

FLAME = dict(lantern=((1., .66, .34), 75.), torch=((1., .55, .24), 60.), hearth=((1., .50, .22), 90.), coals=((1., .40, .16), 22.), candle=((1., .70, .40), 28.), cook=((1., .50, .22), 70.), brazier=((1., .50, .22), 80.), shut=((1., .5, .22), 20.), forge=((1., .45, .18), 90.))


class Site:
    def __init__(self, name):
        self.name, self.made, self.refs, self.fires, self.lights, self.plants, self.doors, self.spaces, self.meta = name, {}, [], [], [], [], [], [], {}

    def put(self, key, make, at=(0, 0, 0), yaw=0., what="", scale=1., kind=None, **more):
        if key not in self.made:
            if make is None:
                raise ValueError(f'{key} is not made yet')
            self.made[key] = make() if callable(make) else make
            self.meta[key] = dict(kind=kind)
        at = tuple(float(v) for v in at)
        self.refs.append(dict(key=key, at=at, yaw=float(yaw), scale=scale, what=what or key, **more))
        m = self.made[key]
        for f in getattr(m, "fires", ()):
            self.fires.append({**f, "at": self.to(at, yaw, f["at"], scale), "of": what or key})
        row = self.refs[-1]
        for kind, p, a, i in getattr(m, "hung", ()):          # each hung fish, herb and gourd is an item by itself
            import hang
            k = i % hang.HARVEST[kind]
            self.put(f"Hung{kind.title()}{k}", lambda: hang.bunch(kind, k), self.to(at, yaw, p, scale), yaw+a, f"{what or key}: {kind} {i}", item=f"argonian-stilt-reed:hung-{hang.AS.get(kind, kind)}", **({"dressing": "hangs"} if more.get("dressing") else {}))
        return row

    def door(self, slot, room, key, make, at, yaw, what, partner=None, out=1.4):
        """A door's leaf and where it leads: at is the foot of its middle, and a walker who comes out of it stands `out` before it, looking away."""
        self.put(key, make, at, yaw, what, slot=slot)
        d = (math.sin(yaw), -math.cos(yaw))
        self.doors.append(dict(slot=slot, room=room, key=key, at=list(map(float, at)), yaw=float(yaw), arrival=[at[0]+d[0]*out, at[1]+d[1]*out, at[2]], what=what, partner=partner or f"{room}/door"))

    @staticmethod
    def to(at, yaw, p, scale=1.):
        c, s = math.cos(yaw), math.sin(yaw)
        return [at[0]+scale*(c*p[0]-s*p[1]), at[1]+scale*(s*p[0]+c*p[1]), at[2]+scale*p[2]]

    def fire(self, kind, at, **more):
        self.fires.append(dict(kind=kind, at=list(map(float, at)), light=True, **more))

    def light(self, id, at, colour, radius, strength, fixture, kind="glow"):
        self.lights.append(dict(kind=kind, id=id, at=list(map(float, at)), colour=list(colour), radius=radius, strength=strength, shadow=False, fixture=fixture))

    def plant(self, kind, at, tall, why, turn=0.):
        self.plants.append(dict(kind=kind, at=list(map(float, at)), tall=tall, turn=turn, why=why))

    def triangles(self):
        return sum(self.made[r["key"]].count for r in self.refs)

    def shot(self, path, views, maps, hour="day", ground=None, water=None, room=None, blocks=None, **more):
        raw = lambda a: (np.asarray(a, "f4").tobytes(), tuple(int(v) for v in np.shape(a)))
        P = {k: m.merged() for k, m in self.made.items()}
        R = [(r["key"], *r["at"][:2], r["yaw"], r["at"][2], r["scale"]) for r in self.refs]
        E = mesh.Mesh()
        if ground is not None:
            X, Y, H = ground
            E.grid("ground", np.stack([X, Y, H], -1), np.stack([X/4, Y/4], -1), np.clip(.42+(H-(-.3))*.5, .30, 1.)[..., None]*np.ones(3))
            P["_ground"] = E.merged()
            R.append(("_ground", 0, 0, 0, 0, 1.))
        if water is not None:
            W = mesh.Mesh()
            (x0, y0, x1, y1), z = water
            W.quad("water", (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
            P["_water"] = W.merged()
            R.append(("_water", 0, 0, 0, 0, 1.))
        if blocks is not None and blocks.count:
            P["_blocks"] = blocks.merged()
            R.append(("_blocks", 0, 0, 0, 0, 1.))
        used = {k for m in P.values() for k in m}
        skins = {k: (1, (.5, .45, .38), LOOKS.get(k, {}).get("gloss", 30), LOOKS.get(k, {}).get("spec", .3)) for k in used}
        skins.update(ground=(1, (.10, .08, .04), 10, .1), water=(1, (.045, .042, .022), 400, .6), _block=(1, (.30, .20, .12), 20, .15))
        L = []
        for f in self.fires:
            c, w = FLAME.get(f["kind"], FLAME["lantern"])
            L.append((tuple(f.get("light_at", [f["at"][0], f["at"][1], f["at"][2]+.30])), c, w))
        for q in self.lights:
            L.append((tuple(q["at"]), tuple(q["colour"]), 14.*q["strength"]*(q["radius"]/4)**2))
        flames = [f for f in self.fires if f["kind"] not in ("lantern",)]
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_bytes(pickle.dumps(dict(pieces={k: {q: [raw(a) for a in v] for q, v in m.items()} for k, m in P.items()}, refs=[(r[0], *map(float, r[1:5]), float(r[5])) for r in R], skins=skins, maps=str(maps), lamps=L, fires=flames, plants=self.plants, views=views, hour=hour, room=room, **more)))


def grid(x0, y0, x1, y1, step=1.):
    return np.meshgrid(np.arange(x0, x1+step/2, step), np.arange(y0, y1+step/2, step))


__all__ = ["Site", "grid", "CUT"]
