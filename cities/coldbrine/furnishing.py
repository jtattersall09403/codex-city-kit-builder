"""What every space of both places needs to be furnished by the shared check: the blocks that stand round it, its reserved spots, its rows, and the three files written.

An outdoor space is written in its own metres: z 0 on its floor; its record is written about the world's axes, with `world` for its middle and each thing's own turn."""
import contextlib
import importlib
import io
import json
import math

import numpy as np

import land
import models
from land import ANCHOR, HERE, U, world

check = importlib.import_module("furnish.check")
H = math.pi/2
PLACE = dict(coldbrine=HERE/"draft", marshgate=HERE.parent/"marshgate"/"draft")


r3_ = lambda q: [round(float(v), 3) for v in q]


def spin(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def turn(p, a):
    return (spin(a) @ np.array([*p, 0.]))[:2]


def boxed(m, at=(0, 0, 0), a=0.):
    """A mesh's collision as boxes: a slanted hull becomes a row of upright slices."""
    R, at, out = spin(a), np.asarray(at, float), []
    for b in m.boxes:
        out.append((tuple(R @ np.array(b[:3])+at), tuple(b[3:6]), spin(b[6]+a)))
    for h in m.hulls:
        h = np.asarray(h, float)
        size = np.ptp(h, 0)
        climb = [abs(np.dot(h[:, i]-h[:, i].mean(), h[:, 2]-h[:, 2].mean()))/max(size[i], 1e-6) for i in (0, 1)]
        k = int(climb[1] > climb[0] if max(climb) > .01 else size[1] > size[0])
        n = max(4, math.ceil(size[2]/.2)) if size[2] > .62 or max(climb) > .5 else 1
        E = np.linspace(h[:, k].min(), h[:, k].max(), n+1)
        for lo, hi in zip(E, E[1:]):
            c = (lo+hi)/2
            q = [p+(r-p)*(c-p[k])/(r[k]-p[k]) for i, p in enumerate(h) for r in h[i+1:] if (p[k]-c)*(r[k]-c) < 0]
            if not q:
                continue
            q0, q1 = np.min(q, 0), np.max(q, 0)
            q0[k], q1[k] = lo, hi
            if min(q1-q0) > .005:
                out.append((tuple(R @ ((q0+q1)/2)+at), tuple(q1-q0), R))
    return out


def rows(place):
    return models.refs(place)


def site(place, key):
    k = next(r for r in rows(place) if r[0] == key)
    return np.array(k[1:3], float), float(k[3]), float(k[4])


class Space:
    """A space in its own metres round (x, y) of the ground plan, its axes turned by a, its floor at z0."""
    def __init__(self, place, name, x, y, a=0., z=None, zone=None, tall=3.6, ground=True, reach=1.6, step=.25):
        self.place, self.name = place, name
        self.o, self.a = np.array([x, y], float), float(a)
        self.z = float(land.ground(x, y) if z is None else z)
        self.zone = zone                                    # (x0, y0, x1, y1)
        self.res, self.held, self.fires, self.people, self.spots = [], [], [], [], {}
        x0, y0, x1, y1 = zone
        R = spin(-self.a)
        self.solids = []
        for pl in ("coldbrine", "marshgate"):
            P = models.pieces(pl)
            for k, px, py, t, pz, _ in rows(pl):
                if math.hypot(px-x, py-y) > 45:
                    continue
                for c, s, Q in boxed(P[k], (px, py, pz), t):
                    p = R @ (np.array(c)-[x, y, self.z])
                    m = max(s[:2])/2+reach
                    if x0-m < p[0] < x1+m and y0-m < p[1] < y1+m and p[2]-s[2]/2 < tall and p[2]+s[2]/2 > -1.5:
                        self.solids.append((tuple(p), s, R @ Q))
        if ground:
            for u in np.arange(x0-reach, x1+reach+.1, step):
                for v in np.arange(y0-reach, y1+reach+.1, step):
                    self.solids.append(((u, v, land.ground(*self.out(u, v))-self.z-.10), (step, step, .2), np.eye(3)))
        self.tall = tall

    def out(self, u, v):
        return turn((u, v), self.a)+self.o

    def inn(self, x, y):
        return turn(np.array([x, y], float)-self.o, -self.a)

    def under(self, u, v, most=.8):
        """The floor there, in the space's metres: the ground, or what is built on it."""
        t = [c[2]+s[2]/2 for c, s, Q in self.solids if (abs(Q.T @ (np.array([u, v, 0])-[c[0], c[1], 0]))[:2] <= np.array(s[:2])/2+1e-6).all() and c[2]+s[2]/2 < most]
        return float(max(t)) if t else float(land.ground(*self.out(u, v))-self.z)

    def level(self, i, role, u, v, b, size, reach=1.):
        """A spot on the most level ground within reach of (u, v)."""
        def rough(p):
            h = [self.under(p[0]+x, p[1]+y) for x in (-.4, -.2, 0, .2, .4) for y in (-.4, -.2, 0, .2, .4)]
            return max(h)-min(h)+.03*math.hypot(p[0]-u, p[1]-v)
        u, v = min(((u+x, v+y) for x in np.arange(-reach, reach+.01, .2) for y in np.arange(-reach, reach+.01, .2)), key=rough)
        self.spot(i, role, u, v, b, size, self.under(u, v))

    def spot(self, i, role, u, v, b, size, z=0., built=False):
        self.res.append(dict(role=role, id=i, position=[round(float(u), 3), round(float(v), 3), round(float(z), 3), round(float(b), 4)], extent=list(size), built=built))

    def hold(self, i, want, u, v, b, why, z=None, **k):
        self.held.append(dict(id=i, **({"piece": want[1:]} if want.startswith("=") else {"want": want}), at=[round(float(u), 3), round(float(v), 3), round(float(self.under(u, v) if z is None else z), 3)], turn=round(float(b), 4), why=why, **k))

    def write(self, title, whose, about, things, way, kind="works", free="the way through", by="Dunmer", serves=(), left=()):
        x0, y0, x1, y1 = self.zone
        a = [*way[0], round(self.under(*way[0]) if way[0][2:] == () else way[0][2], 3)] if len(way[0]) == 2 else list(way[0])
        arr = [round(float(v), 3) for v in a]+[round(float(way[1]), 4)]
        # written about the world's own axes: the game's side places no turned space, so each thing carries its own turn
        w = lambda p: [round(float(v), 3) for v in (*turn(p[:2], self.a), p[2])]
        q = lambda b: round(float((b+self.a+math.pi) % math.tau-math.pi), 4)
        res = [{**r, "position": [*w(r["position"]), q(r["position"][3])]} for r in self.res]
        held = [{**h, "at": w(h["at"]), "turn": q(h["turn"])} for h in self.held]
        fires = [{**f, "at": w(f["at"])} for f in self.fires]
        solids = [(tuple(spin(self.a) @ np.array(c)), s, spin(self.a) @ Q) for c, s, Q in self.solids]
        C = np.array([turn(p, self.a) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
        lo, hi = C.min(0), C.max(0)
        way_in = [*w(arr), q(arr[3])]
        room = dict(shell=self.name, title=title, outdoors=True, about=about, world=world(*self.o, self.z), turn=0, operator=whose, arrival=way_in, doors=[dict(slot="the way in", kind="way in", position=way_in, arrival=way_in)],
                    checks={}, views={}, lights=[], fires=fires, reserves=res, zones=[dict(zone="A", lo=[*r3_(lo), 0.], hi=[*r3_(hi), self.tall], floor=round((x1-x0)*(y1-y0), 1), headroom=min(self.tall, 3.))],
                    uses=[], serves=list(serves), walls=[], people=self.people, held=held, built=dict(by=by))
        furnish = dict(room=self.name, kind=kind, about=about, things=things, left_free=[dict(id="open", at="zone:A", why=free), *left])
        write(PLACE[self.place]/"outdoors"/self.name, room, furnish, solids, self.name)
        self.record = dict(title=title, whose=whose, about=about, arr=arr)
        return self


def it(i, piece, role, why, user, **put):
    return dict(id=i, piece=piece, role=role, put=put, user=user, why=why)


def goods(i, on, kind, why, owner, items, amount="few", **put):
    """Loose things that a player can take: on a top, or (on None) along a wall: against or hung, in, along, wide. items: their names in kits/core/furnish/held.json, the game's own first."""
    wide = {"wide": put.pop("wide")} if "wide" in put else {}
    return dict(id=i, role="goods", put={"on": on} if on else put, **wide, goods=kind, owner=owner, amount=amount, items=[held_id(n) for n in items.split("|")], why=why)


HELD = json.loads((HERE.parents[1]/"kits"/"core"/"furnish"/"held.json").read_text(encoding="utf-8"))["things"]


def held_id(name):
    return min((k for k, v in HELD.items() if v["name"] == name), key=lambda k: (not k.startswith("Skyrim.esm"), k))


def pallet(i, who, why, spot):
    return dict(id=i, piece="sleeping pallet", role="bed", put={"fills": spot}, user=who, must=True, why=why)


def box(i, piece, contents, lock, why, owner, **put):
    return dict(id=i, piece=piece, role="container", put=put, owner=owner, contents=contents, lock=lock, why=why)


def write(f, room, furnish, solids, name):
    f.mkdir(parents=True, exist_ok=True)
    (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    check.write_solids(f/"solids.json", solids)
    (f/"furnish.json").write_text(json.dumps(furnish, indent=1)+"\n")
    say = io.StringIO()
    with contextlib.redirect_stdout(say):
        try:
            check.main([str(f), "--plan", str(HERE/"draft"/"maps"/f"plan-{name}.png")])
        except SystemExit as e:
            print(e)
    print("==", name)
    print(say.getvalue().rstrip())
