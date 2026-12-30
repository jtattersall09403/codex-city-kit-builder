"""What every space of a place needs to be furnished by the shared check: what stands round it as blocks, read from the real triangles."""
import functools
import json
import math

import numpy as np

import models
import plan
from plan import ANCHOR, HERE, U
import furnish.check as check

D = HERE/"draft"
I3 = np.eye(3)
SEATED = plan.seated()
SEAT = {k: (x, y, a, z) for k, x, y, a, z, _w in SEATED}


def turn(p, a):
    c, s = math.cos(a), math.sin(a)
    return np.array([c*p[0]-s*p[1], s*p[0]+c*p[1]])


def at(k, x, y, z=0.):
    """A point given in a piece's own metres, on the ground plan."""
    X, Y, a, Z = SEAT[k]
    p = turn((x, y), a)
    return X+p[0], Y+p[1], Z+z


@functools.lru_cache(None)
def triangles(i):
    k, x, y, a, z, _w = SEATED[i]
    T = np.concatenate([np.asarray(r[0]).reshape(-1, 3, 3) for rows in models.pieces()[k].parts.values() for r in rows])
    c, s = math.cos(a), math.sin(a)
    return T @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]).T+(x, y, z)


@functools.lru_cache(None)
def cloud(i, gap=.10):
    """Points all over one placed piece, none further than `gap` from the next."""
    T = triangles(i)
    e = np.max([np.linalg.norm(T[:, j]-T[:, j-1], axis=1) for j in range(3)], 0)
    n = np.clip(np.ceil(e/gap), 1, 60).astype(int)
    out = []
    for m in np.unique(n):
        u, v = np.meshgrid(np.arange(m+1)/m, np.arange(m+1)/m)
        on = u+v <= 1.0001
        w = np.stack([1-u[on]-v[on], u[on], v[on]], -1)
        out.append(np.einsum("wj,tjc->twc", w, T[n == m]).reshape(-1, 3))
    return np.concatenate(out)


def near(x, y, r, z0, skip=(), tall=2.6, cell=.15, low=.12):
    """What stands within r of x, y over the floor z0, as upright blocks."""
    Q = [np.zeros((0, 3))]
    for i, p in enumerate(SEATED):
        if p[0] in skip or math.hypot(p[1]-x, p[2]-y) > r+14:
            continue
        P = cloud(i)
        P = P[(abs(P[:, 0]-x) < r) & (abs(P[:, 1]-y) < r) & (P[:, 2] > z0+low) & (P[:, 2] < z0+tall)]
        if len(P):
            Q.append(P)
    C = np.unique(np.floor((np.concatenate(Q)-(0, 0, z0))/cell).astype(int), axis=0)
    out, j = [], 0
    while j < len(C):
        k = j
        while k+1 < len(C) and (C[k+1, :2] == C[j, :2]).all() and C[k+1, 2] == C[k, 2]+1:
            k += 1
        lo, hi = max(C[j, 2]*cell, low), (C[k, 2]+1)*cell
        out.append((((C[j, 0]+.5)*cell, (C[j, 1]+.5)*cell, (lo+hi)/2), (cell, cell, hi-lo), I3))
        j = k+1
    return out


class Space:
    """A space in its own metres: x across, -y towards whoever comes in. half: how far it goes from its middle."""
    def __init__(self, x, y, a, z, half, tall=3.6):
        self.x, self.y, self.a, self.z = float(x), float(y), float(a), float(z)
        self.res, self.sol, self.half = [], [], half
        rx, ry = np.abs(np.array([turn((i*half[0], half[1]), a) for i in (-1, 1)])).max(0)
        self.zone = dict(zone="A", lo=[self.x-rx, self.y-ry, 0.], hi=[self.x+rx, self.y+ry, tall], floor=round(4*half[0]*half[1], 1), headroom=min(tall, 3.))

    def p(self, u, v):
        return turn((u, v), self.a)+(self.x, self.y)

    def spot(self, i, role, u, v, b, size, z=0., built=False):
        self.res.append(dict(role=role, id=i, position=[*self.p(u, v).round(3).tolist(), z, round(self.a+b, 4)], extent=list(size), built=built))

    def floor(self, w, d, top=0., u=0., v=0.):
        R = np.array([[math.cos(self.a), -math.sin(self.a), 0], [math.sin(self.a), math.cos(self.a), 0], [0, 0, 1.]])
        self.sol.append(((*self.p(u, v), top-.2), (w, d, .4), R))

    def record(self, of, about, things, door, step, kind, look=(0, 0), free="the way through", people=(), fires=(), where="the marsh"):
        q, s = self.p(*door), self.p(*step[:2])
        return dict(z0=self.z, zone=self.zone, reserves=self.res, solids=self.sol, arrival=[*q.round(3).tolist(), 0., round(self.a, 4)], of=of, about=about, things=things, where=where,
                    step=[*s.tolist(), step[2] if len(step) > 2 else plan.ground(*s)], look=self.p(*look), kind=kind, free=free, people=list(people), fires=list(fires), S=self.p)


def seat(f, z0):
    """Open ground is never level, and the shared check takes one floor for all of a space: each thing on the ground is set at the lowest ground under its own
    feet, and what is on it or against it goes with it. So a foot may go into the ground and none is over it."""
    import dressing
    r = json.loads(f.read_text())
    put = {}
    for t in r["things"]:
        if not t.get("pose") or t.get("piece") not in dressing.TABLE:
            continue
        x, y, _z, a = t["pose"]
        on = put.get(t["put"].get("on"))
        if on is None:
            feet = np.concatenate([np.array(o) for o in dressing.TABLE[t["piece"]]["layers"][0]["outlines"]])
            P = np.array([turn(p, a) for p in feet])+(x, y)
            on = float(np.min(plan.ground(P[:, 0], P[:, 1])))-z0 if t["put"].get("on") is None else _z
        put[t["id"]] = on
        t["pose"][2] = round(on, 3)
    f.write_text(json.dumps(r, indent=1)+"\n")


def write(n, name, q):
    """One space's folder, checked; and its row for spaces.json."""
    w = lambda p, z: plan.world(float(p[0]), float(p[1]), float(z))
    z0, zn = q["z0"], q["zone"]
    ways = [w(q["step"], q["step"][2]), w(q["arrival"][:2], z0)]
    mid = w(q["look"], z0)
    lo, hi = zn["lo"], zn["hi"]
    f = D/"outdoors"/n
    f.mkdir(parents=True, exist_ok=True)
    room = dict(shell=n, title=name, outdoors=True, world=[ANCHOR[0], ANCHOR[1], round(z0*U, 1)], turn=0, operator=q["of"], arrival=q["arrival"],
                doors=[dict(slot=q["where"], kind="way in", position=q["arrival"], arrival=q["arrival"])], checks={}, views={}, lights=[], fires=q["fires"], reserves=q["reserves"], zones=[zn],
                uses=[], serves=[], walls=[], people=q["people"], built=dict(by="Argonian"))
    (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    check.write_solids(f/"solids.json", q["solids"])
    (f/"furnish.json").write_text(json.dumps(dict(room=n, kind=q["kind"], about=q["about"], things=q["things"], left_free=[dict(id="open", at="zone:A", why=q["free"])]), indent=1)+"\n")
    print("==", n)
    check.main([str(f), "--plan", str(D/"maps"/f"{n}.png")])
    if n != "Egg":
        seat(f/"furnish.json", z0)
    return dict(id=n, name=name, use="yard", **{"for": q["about"]}, holder=q["of"], ground=round(z0*U, 1), outline=[w(p, 0)[:2] for p in (q["round"] if "round" in q else ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])))],
                ways_in=[dict(at=ways[1], **{"from": q["where"]}, main=True)], ways=[dict(line=[ways[0], ways[1], mid], wide=1.2, **{"for": "people"})], pitches=[], walls=[], edges=[], cover=[], seams=[],
                outside=True, serves=[], views=[dict(eye=[*ways[0][:2], ways[0][2]+115], target=[*mid[:2], mid[2]+60])])
