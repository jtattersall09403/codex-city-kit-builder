"""Highwater's lived-in spaces, furnished by relation. Out of doors: the flower, the first leaf, the ramp's foot, the leaf with the boat, the net's leaf, the reed
leaf, the hole's mouth, the pool's end. Below: the cavern with the floating house. Writes draft/outdoors/<space>/, draft/rooms/Cavern/ (room, furnish, solids),
draft/spaces.json; the poses come from kits/core/furnish/check.py.

    python cities/highwater/spaces.py [space ...]        # after plan.py; seconds
"""
import contextlib
import hashlib
import importlib
import io
import json
import math
import sys

import numpy as np

import afloat
import below
import cave
import dress
import flower
import leaves
import models
import plan
import throat

from plan import ANCHOR, FLOWER, HERE, U
from stock import spin
check = importlib.import_module("furnish.check")      # the shared one: by name, since another city has a file called furnish

D = HERE/"draft"
I3 = np.eye(3)
H = math.pi/2
ZEE, NUR, DEE, SINKS, CUTTER, ALL, PLAYER = "Zee-nassa", "Nur-daro", "Dee-kai", "Sinks-Slowly", "Wades-in-Late", "the wardens", "the player"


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
        n = max(4, math.ceil(size[2]/.2))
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


def about(x, y, r, z0, ground=False, skip=()):
    """The solids of all that stands within r of a spot, from what is really there, over the floor z0; the ground too where it is the floor."""
    P, out = models.pieces(), []
    for k, px, py, a, pz, _ in plan.site():
        if k in skip:
            continue
        for c, s, R in boxed(P[k], (px, py, pz), a):
            if math.hypot(c[0]-x, c[1]-y) < r+max(s[:2]) and z0-1.5 < c[2] < z0+5:
                out.append(((c[0], c[1], c[2]-z0), s, R))
    if ground:
        for gx in np.arange(x-r, x+r+.1, .75):
            for gy in np.arange(y-r, y+r+.1, .75):
                out.append(((gx, gy, plan.ground(gx, gy)-z0-.05), (.75, .75, .1), I3))
    return out


def turn(p, a):
    return (spin(a) @ np.array([*p, 0.]))[:2]


class Space:
    """A space in its own metres: x across, -y towards whoever comes in."""
    def __init__(self, x, y, a, z, half, tall=3.6, **k):
        self.x, self.y, self.a, self.z = float(x), float(y), float(a), float(z)
        self.res, self.sol = [], about(x, y, max(half)+3.2, z, **k)
        rx, ry = np.abs(np.array([turn((i*half[0], half[1]), a) for i in (-1, 1)])).max(0)
        self.zone = dict(zone="A", lo=[round(self.x-rx, 3), round(self.y-ry, 3), 0.], hi=[round(self.x+rx, 3), round(self.y+ry, 3), tall], floor=round(4*half[0]*half[1], 1), headroom=min(tall, 3.))

    def p(self, u, v):
        return turn((u, v), self.a)+(self.x, self.y)

    def spot(self, i, role, u, v, b, size, z=0., built=False):
        self.res.append(dict(role=role, id=i, position=[*self.p(u, v).round(3).tolist(), round(z, 3), round(self.a+b, 4)], extent=list(size), built=built))

    def record(self, name, of, about, things, door, step, kind="works", free="the way through", people=(), fires=(), held=()):
        q, s = self.p(*door), self.p(*step)
        return dict(name=name, z0=self.z, zone=self.zone, reserves=self.res, solids=self.sol, arrival=[*q.round(3).tolist(), 0., round(self.a, 4)], of=of, about=about, things=things, step=[*s.tolist(), self.z],
                    kind=kind, free=free, people=list(people), fires=list(fires), held=list(held), mid=self.p(0, 0))


def it(i, piece, role, why, user, **put):
    return dict(id=i, piece=piece, role=role, put=put, user=user, why=why)


def goods(i, on, kind, why, owner, amount="few"):
    return dict(id=i, role="goods", put={"on": on}, goods=kind, owner=owner, amount=amount, why=why)


def pallet(i, who, why, spot):
    return dict(id=i, piece="sleeping pallet", role="bed", put={"fills": spot}, user=who, must=True, why=why)


def box(i, piece, contents, lock, why, owner, **put):
    return dict(id=i, piece=piece, role="container", put=put, owner=owner, contents=contents, lock=lock, why=why)


def fires(key, x, y, a, z):
    """The rows of a piece's fires, in the place's metres."""
    out = []
    for n, f in enumerate(dress.FIRES.get(key, ())):
        p = turn(f["at"][:2], a)
        out.append({**f, "id": f"{key.lower()}-{n}", "at": [round(x+p[0], 3), round(y+p[1], 3), round(z+f["at"][2], 3)]})
    return out


SITE = {k: (x, y, a, z) for k, x, y, a, z, _ in plan.site()}


# ---------------------------------------------------------------- out of doors
def in_flower():
    """The wardens' room. -y is the way in between the two petals."""
    x, y, z = FLOWER
    S = Space(x, y, math.radians(flower.DOOR+90), z+.10, (2.6, 2.6), 5.)
    S.spot("mat-1", "berth", -2.14, .15, -H, (2.02, .90, 1.))
    S.spot("mat-2", "berth", 0., 2.16, math.pi, (2.02, .90, 1.))
    S.spot("mat-3", "berth", 2.14, .15, H, (2.02, .90, 1.))
    S.spot("back", "chest", 1.72, -1.52, H-.60, (1.27, .68, .8))
    S.spot("heart", "table", 0., 0., 0., (.86, .86, .44), built=True)
    S.spot("jars", "store", -1.55, -1.72, -H+.6, (.56, .54, 1.2))
    S.spot("bags", "store", -2.12, -1.25, -H+.3, (.45, .50, .7))
    S.spot("oils", "store", -1.36, 1.55, math.pi, (.34, .34, .4))
    S.spot("hooks", "store", 1.40, 1.55, math.pi, (.45, .45, .5))
    S.spot("sill", "floor", 0., -1.45, 0., (2.0, 1.02, .1))
    S.spot("lamp", "over", 0., .25, 0., (.6, .6, 1.), z=2.45)
    things = [pallet("bed-1", ZEE, "she sleeps nearest the way in, and wakes first", "mat-1"), pallet("bed-2", NUR, "in the middle, by right of age", "mat-2"), pallet("bed-3", DEE, "the coolest side", "mat-3"),
              pallet("cutter-bed", CUTTER, "his mat, on the leaf, three nights now", "cutter-mat"), it("cutter-sack", "tied sack", "store", "all he brought down with him", CUTTER, fills="cutter-bundle"), box("chest", "saxhleel log chest", "household", 0, "nets' cord, dry clothes, and a bowl nobody uses", ALL, fills="back"),
              goods("supper", "heart", "kitchen", "three bowls and a dish of smoked fish on the flower's own heart, which is their table", ALL, "some"),
              it("water", "wide jar", "store", "rain, off the leaves", ALL, fills="jars"), it("bag", "lidded basket", "store", "hooks, floats and line", NUR, fills="bags"),
              it("oil", "murk jar", "store", "oil for the lamp, and for a dry skin", ALL, fills="oils"), it("hooks", "wide basket", "store", "what is still to be mended", DEE, fills="hooks"), it("rug", "rush rug", "dressing", "for wet feet: they do not all come up dry", ALL, fills="sill")]
    L = S.p(0., .25)
    pegs = models.pieces(["flower"])["Flower"]
    held = [dict(id="lamp", base="King of the Murkmire.esp:0CC2AD", kind="clutter", at=[*L.round(3).tolist(), round(z+2.55, 3)], turn=.4, scale=1., why="the lamp of the flower, hung on a cord between two stamens"),
            *[dict(id=f"clothes-{i+1}", want="hung clothing of the Saxhleel, or a wet cloak: any held piece with a loop", at=[round(x+p[0], 3), round(y+p[1], 3), round(z+p[2], 3)], hangs="from here down", turn=round(math.atan2(p[1], p[0])+H, 3), why="clothes on the stamens")
              for i, p in enumerate(q for q in PEGS if q[2] < 2.75)][:5]]
    del pegs
    return S.record("The flower", ZEE, "the wardens' home in the dried flower: three mats round its heart, clothes on the stamens, one lamp that shows through the petals", things, (0, -3.5), (0, -5.0), "hall",
                    free="the way in between the petals", people=[dict(who=DEE, at="heart", side="front", does="eats")],
                    fires=[dict(id="lamp", kind="lantern", at=[*L.round(3).tolist(), round(z+2.55+.30, 3)], light=True, shadow=True, fixture="held: the hanging lantern")], held=held)


PEGS = flower.shell().pegs


def first_leaf():
    """The first leaf by the fire: supper, smoke and the long line."""
    x, y, a, z = SITE["Fireside"]
    S = Space(x-.3, y-1.3, math.radians(90), z, (3.6, 3.4), 3.6)
    f = lambda px, py: turn((px-S.x, py-S.y), -S.a)
    q = f(x, y)
    S.spot("fire", "hearth", *q, 0., (1.6, 1.6, .2), built=True)
    rx, ry, ra, rz = SITE["SmokeRack"]
    r = f(rx, ry)
    S.spot("rack", "station", *r, ra-S.a, (2.4, 1.3, 2.), built=True)
    S.spot("board", "table", q[0]+2.4, q[1]-.1, H, (1.2, .95, .9))
    S.spot("heap", "store", r[0]+.2, r[1]+1.45, 0., (1.2, .8, .9))
    things = [it("seat-1", "stool", "seat", "Zee-nassa's: from it she sees the ramp", ZEE, at="fire", side="right", gap=.42, faces="it"),
              it("seat-2", "stool", "seat", "for whoever has come up", ALL, at="fire", side="back", gap=.42, faces="it"),
              it("board", "small table", "table", "the eels are split on it", DEE, fills="board"), goods("board-top", "board", "kitchen", "a knife, a dish and two fish to split", DEE, "some"),
              it("wood", "short firewood", "store", "carried up from the bank, so there is never much", ALL, at="board", side="right", gap=.15), it("water", "wide jar", "store", "water beside the fire, always", ALL, at="board", side="left", gap=.12),
              it("wet", "deep basket", "store", "wet leaves for the smoke", NUR, fills="heap"), it("catch", "fish basket", "store", "this morning's eels", NUR, at="wet", side="right", gap=.15)]
    bars = []
    for i, u in enumerate((-.86, -.52, -.17, .18, .52, .86)):
        s = -1 if i % 2 else 1
        p = turn((u, s*.165), ra)
        bars.append(dict(id=f"eel-{i+1}", base="Valenwood.esp:091DC9", kind="clutter", at=[round(rx+p[0], 3), round(ry+p[1], 3), round(rz+dress.BAR-.879, 3)], turn=round(ra+(.2 if i % 2 else -.15), 3), scale=1., why="fish smoking on the rack; an eel in its place if one is held"))
    pot = dict(id="pot", base="Skyrim.esm:1010B3", kind="furniture", at=[x, y, round(z+dress.POT, 3)], turn=round(a, 3), scale=1., why="the wardens' one pot, hung by its ears over its own fire")
    return S.record("The first leaf", ALL, "the wardens' fire, their smoke rack and the rim where Nur-daro fishes", things, (4.6, 1.5), (5.6, 1.5), free="the way from the planks to the flower", held=[pot, *bars],
                    people=[dict(who=DEE, at="board", side="front", does="splits eels"), dict(who=NUR, spot="line.nur-daro", does="sits on the torn rim with a line down to the pool"), dict(who=ZEE, spot="watch.zee-nassa", does="watches the road")], fires=fires("Fireside", x, y, a, z)+fires("SmokeRack", rx, ry, ra, rz))


def ramp_foot():
    x, y, a, z = SITE["Gutting"]
    S = Space(x, y, a, plan.ground(x, y), (2.6, 2.4), 3., ground=True)
    S.spot("stone", "top", 0, 0, 0., (1.4, .8, .53), built=True)
    things = [goods("stone-top", "stone", "kitchen", "a knife and two fish, one of them open", DEE), it("catch", "fish basket", "store", "what the night lines brought", DEE, at="stone", side="left", gap=.18),
              it("leavings", "deep basket", "store", "heads and guts: he carries them to the pool's far end, away from the house", DEE, at="stone", side="right", gap=.15),
              it("water", "wide jar", "store", "to wash the stone", DEE, at="catch", side="back", gap=.12), it("sack", "tied sack", "store", "salt", DEE, at="water", side="back", gap=.1), it("stool", "stool", "seat", "he does not hold his breath, and sits", DEE, at="stone", side="back", gap=.35)]
    return S.record("The foot of the ramp", DEE, "where the catch is gutted, on the ground, at the foot of the leaning leaf", things, (-1.9, -3.0), (-2.0, -4.2), people=[dict(who=DEE, spot="gut.dee-kai", does="guts the catch")])


def boat_leaf():
    x, y, z, a = plan.BOAT
    S = Space(x, y, a, z, (5.4, 3.6), 3.4)
    import home
    c = home.LONG
    # the held boat as boxes within its own bounds
    for u0, u1, w in ((-c, -c*.6, .62), (-c*.6, c*.5, 1.), (c*.5, c, .55)):
        p = S.p((u0+u1)/2, 0)
        S.sol.append(((*p, .60), (u1-u0, 2*home.BEAM*w, 1.2), spin(a)))
    S.spot("tilt", "store", -3.4, -2.75, H, (.6, .6, .7))
    S.spot("side", "store", .3, 2.25, 0., (1.0, .6, .8))
    things = [it("jar", "wide jar", "store", "it has filled itself with rain", PLAYER, fills="tilt"), it("crate", "crate", "store", "empty but for a cork float", PLAYER, fills="side"),
              it("coil", "rope coil", "store", "the rest of the mooring line, as if the water might come back", PLAYER, at="crate", side="right", gap=.15), it("reed", "deep basket", "store", "reed, for the tilt when it leaks", PLAYER, at="jar", side="left", gap=.12), it("stool", "stool", "seat", "somebody sat here to look at it", PLAYER, at="crate", side="front", gap=.9)]
    held = [dict(id="boat", base=home.BASE, kind="static", at=[x, y, round(z+home.KEEL*home.SIZE+.02, 3)], turn=round(a-H, 4), scale=home.SIZE, why="the held boat, dry on its bed of reeds, bow to the knot; its own +y is taken as its bow: turn it about if it is the stern"),
            dict(id="bunk", piece="sleeping pallet", spot="home.bed", why="on the boat's boards under the tilt: seat it on the hull's real triangles"),
            dict(id="chest", piece="small chest", spot="home.chest", why="the player's chest, empty; seated on the hull's real triangles"),
            dict(id="lantern", base="King of the Murkmire.esp:0CC2AD", kind="clutter", at=[*np.round(home.on(home.LANTERN), 3).tolist()], turn=round(a, 3), scale=1., spot="home.lantern", why="hung from the front end of the tilt's ridge")]
    L = home.on(home.LANTERN)
    return S.record("The boat", PLAYER, "a boat moored on a leaf, dry, with a tilt over its stern: nobody has asked for it back", things, (-5.2, 3.4), (-6.6, 4.0), "ring", held=held, free="the way round the boat, and in over its side",
                    fires=[dict(id="lantern", kind="lantern", at=[round(L[0], 3), round(L[1], 3), round(L[2]+.30, 3)], light=True, fixture="held: the hanging lantern")])


def net_leaf():
    x, y, a, z = SITE["NetStand"]
    S = Space(x, y, a, z, (2.9, 2.0), 3.)
    S.spot("net", "station", 0, 0, 0., (4.2, 1.2, 2.1), built=True)
    things = [it("basket", "net basket", "store", "floats and sinkers, taken off to dry", NUR, at="net", side="front", gap=.25), it("stool", "stool", "seat", "he mends it here, over the frogs", NUR, at="basket", side="right", gap=.45, faces="same"), it("cord", "rope coil", "store", "cord for the mending", NUR, at="basket", side="left", gap=.12), it("bag", "lidded basket", "store", "needles of bone, and his dinner", NUR, at="cord", side="left", gap=.1),
              it("wet", "wide jar", "store", "it stands full: rain", NUR, at="net", side="right", gap=.3), it("sack", "tied sack", "store", "net bark, for the dye", NUR, at="wet", side="front", gap=.1), it("floats", "deep basket", "store", "corks and gourds that still want a cord", NUR, at="wet", side="back", gap=.12)]
    n = dict(id="net", base="ccBGSSSE001-Fish.esm:000D6A", kind="static", at=[x, y, round(z+1.985-1.76, 3)], turn=round(a, 4), scale=1., why="the net, slung on the bar to dry")
    return S.record("The net's leaf", NUR, "a net drying over a leaf, beside the frogs' pond", things, (0, -3.0), (0, -4.0), held=[n], people=[dict(who=NUR, at="stool", side="front", does="mends the net, some mornings")])


def reed_leaf():
    x, y, a, z = SITE["Bundles"]
    S = Space(x, y, a, z, (2.4, 1.9), 3.)
    S.spot("heap", "seat", 0, 0, 0., (2., 1.5, .7), built=True)
    things = [it("cord", "rope coil", "store", "for tying", DEE, at="heap", side="right", gap=.2), it("reed", "deep basket", "store", "short ends, for the smoke", DEE, at="heap", side="left", gap=.2), it("bag", "wide basket", "store", "hooks for cutting, their handles bound with cord", DEE, at="reed", side="front", gap=.1), it("jar", "wide jar", "store", "water, to keep the reed soft", DEE, at="cord", side="front", gap=.12), it("mat", "rush rug", "dressing", "the one that is being made", DEE, at="heap", side="front", gap=.25)]
    return S.record("The reed leaf", DEE, "cut reed, tied and put by for mending the mats", things, (0, -2.2), (0, -3.4))


def hole_mouth():
    x, y = plan.HOLE[:2]
    sx, sy = np.add(plan.HOLE[:2], throat.STAKE)
    S = Space(sx+1.0, sy-1.2, 0., plan.ground(sx, sy-.6), (2.4, 1.6), 3., ground=True)
    S.spot("line", "station", -.7, 1.05, 0., (1.3, .5, 1.1), built=True)
    things = [it("basket", "lidded basket", "store", "tomorrow's: bread, a jar of oil and a clean shirt", ZEE, at="line", side="left", gap=.12), it("rope", "rope coil", "store", "what is left of forty metres", ZEE, at="line", side="front", gap=.25), it("jar", "murk jar", "store", "the oil that goes down in it", ZEE, at="basket", side="front", gap=.08)]
    return S.record("The mouth of the hole", ZEE, "the snail-wound mouth in the bank, and the stake that a basket's line is tied to", things, (1.2, -1.6), (1.4, -3.2), people=[dict(who=ZEE, spot="basket.line", does="lets the basket down, at dusk")])


OUT = dict(Flower=in_flower, FirstLeaf=first_leaf, RampFoot=ramp_foot, BoatLeaf=boat_leaf, NetLeaf=net_leaf, ReedLeaf=reed_leaf, HoleMouth=hole_mouth)


def write(f, room, furnish, solids, name):
    f.mkdir(parents=True, exist_ok=True)
    (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    check.write_solids(f/"solids.json", solids)
    (f/"furnish.json").write_text(json.dumps(furnish, indent=1)+"\n")
    say = io.StringIO()
    with contextlib.redirect_stdout(say):
        try:
            check.main([str(f), "--plan", str(D/"maps"/f"{name}.png")])
        except SystemExit as e:
            print(e)
    print("==", name)
    print(say.getvalue().rstrip())


def outdoors(want):
    spaces, F, held = [], [], []
    w = lambda p, z: plan.world(float(p[0]), float(p[1]), float(z))
    for n, make in OUT.items():
        q = make()
        z0, zn = q["z0"], q["zone"]
        ways = [w(q["step"], q["step"][2]), w(q["arrival"][:2], z0)]
        mid = w(q["mid"], z0)
        spaces.append(dict(id=n, name=q["name"], use="yard", **{"for": q["about"]}, holder=q["of"], ground=round(z0*U, 1), outline=[w(p, 0)[:2] for p in ((zn["lo"][0], zn["lo"][1]), (zn["hi"][0], zn["lo"][1]), (zn["hi"][0], zn["hi"][1]), (zn["lo"][0], zn["hi"][1]))],
                           ways_in=[dict(at=ways[1], **{"from": "the leaf"}, main=True)], ways=[dict(line=[ways[1], mid], wide=1.2, **{"for": "people"})], pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[],
                           views=[dict(eye=[*ways[0][:2], ways[0][2]+115], target=[*mid[:2], mid[2]+60])]))
        F += [{**r, "id": f"highwater/{n}/{r['id']}", "at": plan.world(*r["at"])} for r in q["fires"]]
        held += [dict(space=n, **h) for h in q["held"]]
        if want and n not in want:
            continue
        rel = [{**r, "at": [r["at"][0], r["at"][1], round(r["at"][2]-z0, 3)]} for r in q["fires"]]
        room = dict(shell=n, title=q["name"], outdoors=True, about=q["about"], world=[ANCHOR[0], ANCHOR[1], round(z0*U, 1)], turn=0, operator=q["of"], arrival=q["arrival"], doors=[dict(slot="the way in", kind="way in", position=q["arrival"], arrival=q["arrival"])],
                    checks={}, views={}, lights=[], fires=rel, reserves=q["reserves"], zones=[zn], uses=[], serves=[], walls=[], people=q["people"], built=dict(by="Saxhleel"))
        furnish = dict(room=n, kind=q["kind"], about=q["about"], things=q["things"], left_free=[dict(id="open", at="zone:A", why=q["free"])])
        write(D/"outdoors"/n, room, furnish, q["solids"], n)
    (D/"spaces.json").write_text(json.dumps(dict(spaces=spaces), indent=1)+"\n")
    return F, held


# ---------------------------------------------------------------- below
def ref(key, at, a, slot=None, sig="STAT"):
    name = hashlib.sha1(f"cavern {key} {np.round(at, 1).tolist()}".encode()).hexdigest()[:16]
    return dict(id="highwater/"+name, mesh="ARGHig"+key, type=sig, slot=slot, position=[round(v*U, 3) for v in at], yaw=round(-a, 5), scale=1., section="highwater/Cavern")


def cavern():
    P = models.pieces(["cave"])
    refs = cave.placed()
    door = "highwater/cavern/throat"
    X, Y, _ = afloat.RAFT
    S = [q for k, at, a in refs for q in boxed(P[k], at, a)]
    dz = afloat.DECK
    way = throat.winding(36)
    top, face, arr = throat.way_up()                  # the dark, the way it looks, where one comes out
    res = lambda i, role, p, a, e, built=False: dict(id=i, role=role, position=[round(v, 3) for v in p]+[round(a, 4)], extent=list(e), built=built)
    h = lambda x, y, z=0.: (X+x, Y+y, dz+z)
    bz = lambda x, y: round(float(cave.bed(x, y)), 3)
    R = [res("berth", "berth", h(2.28, -1.44), 0., (2.05, .92, 1.)), res("stove", "hearth", h(2.93, .55), H, (1.3, .8, 1.)), res("board", "table", h(1.02, 1.44), math.pi, (.95, .9, .9)), res("chest", "chest", h(-.75, -1.12), -H, (1.22, .64, .8)),
         res("under-shelf", "store", h(-.40, 1.60), math.pi, (.55, .52, .8)), res("mending", "seat", h(.33, -1.58), 0., (1.52, .60, 1.)), res("stores", "store", h(2.12, 1.62), math.pi, (.96, .56, 1.65)), res("wood", "store", h(3.05, 1.56), H, (.66, .40, .5)), res("shelf", "top", h(-.27, 1.82, 1.875), math.pi, (1.35, .24, .5), True), res("aisle", "floor", h(1.0, -.25), 0., (2.0, 1.02, .1)),
         res("rail", "station", h(-3.75, -1.7), -H, (2.2, .3, 1.), True), res("porch-n", "store", h(-1.72, 2.36), H, (.8, .9, 1.1)), res("porch-s", "store", h(-1.55, -2.4), H, (.5, .5, .7)), res("porch-c", "store", h(-2.5, -2.42), 0., (.5, .5, .3)),
         res("cutter-mat", "berth", (4.55, 11.55, .05), .9, (2.05, .92, 1.)), res("cutter-bundle", "store", (3.35, 10.75, .05), .9, (.6, .55, .7))]
    ok = lambda q: [round(float(v), 3) for v in q]
    spots = [dict(id="basket", kind="thing", at=[*cave.BASKET[:2], round(cave.BASKET[2]-.70, 3)], turn=0., **{"for": "the daughter's basket on its line, over the beach: the held hung basket, its rim a metre and a half over the stone"}),
             dict(id="strongbox", kind="container", at=[6.2, -1.6, bz(6.2, -1.6)], turn=.7, **{"for": "on the lake's bottom, 4 m down, behind the anchor"}),
             dict(id="fish.a", kind="beast", at=[2.5, -6.0, -2.2], turn=1.2, **{"for": "a small fish of prey, over the cradle"}), dict(id="fish.b", kind="beast", at=[9.5, 1.0, -2.4], turn=-2.0, **{"for": "a small fish of prey, by the strongbox"}),
             dict(id="porch.sinks-slowly", kind="work", at=[round(v, 3) for v in h(-3.05, -1.6)], turn=round(H, 4), **{"for": "Sinks-Slowly at her rail, looking to the beach"}), dict(id="bed.sinks-slowly", kind="bed", at=[round(v, 3) for v in h(2.28, -1.44)], turn=0., **{"for": "her bed"})]
    c_, b_, ft = cave.by_stalk(*cave.CUTTER, .05), cave.by_stalk(*cave.BASKET2, .05), throat.FOOT
    spots += [dict(id="npc.mn02.moss-cutter", kind="person", at=ok((*c_[:2], .05)), turn=round(math.radians(cave.CUTTER[0])-H, 4), **{"for": "main quest 2: the moss-cutter sits here on the broad leaf, looking out over the open water, his back to the stalk"}),
              dict(id="thing.mn02.moss-basket", kind="container", at=ok((*b_[:2], .05)), turn=round(math.radians(cave.BASKET2[0])-H, 4), **{"for": "main quest 2: his open basket with the cut moss in it, behind the stalk from where he sits; reached by the leaf's edge from the porch's side"}),
              dict(id="marker.mn02.cave-beach", kind="area", at=ok(ft), turn=0., wide=[1.6, 5.0, 3.0], **{"for": "main quest 2: across the whole way at the throat's foot, x by y by up"})]
    held = [dict(id="basket", base="ware:HungBasket", at=[*cave.BASKET[:2], round(cave.BASKET[2]-.722+.02, 3)], turn=0., scale=1., why="hung on the line that comes down out of the dark"),
            dict(id="window-lantern", base="King of the Murkmire.esp:0CC2AD", at=[round(v, 3) for v in h(afloat.LAMP[0]+.30, afloat.LAMP[1], 1.03)], turn=1.2, scale=1., why="the lamp in the window, hung inside from the wall's top pole"),
            dict(id="anchor", base="ArgoniaOwn.esp:00C000", at=[7.6, -2.2, round(bz(7.6, -2.2)+.40, 3)], turn=2.2, lean=1.35, scale=.7, why="an anchor on its side in the silt; bounds 2.4 by 1.8 by 2.7 m at full size: seat it on the bottom"),
            dict(id="moss-basket", base="ware:DeepBasket", at=ok((*b_[:2], .05)), turn=round(math.radians(cave.BASKET2[0])-H, 4), scale=1., why="the moss-cutter's basket, open, the cut moss in it"),
            dict(id="strongbox", base="Skyrim.esm:09424C", at=[6.2, -1.6, bz(6.2, -1.6)], turn=.7, scale=1., why="the find below")]
    fires_ = [dict(id="window", kind="lantern", at=ok(h(afloat.LAMP[0]+.30, afloat.LAMP[1], 1.30)), light=True, shadow=True, fixture="held: the hanging lantern"),
              dict(id="stove", kind="shut", at=ok(h(2.93, .55, .35)), width=.4, light=True, light_at=ok(h(2.30, .55, .7)), fixture="held: the wood burner")]
    glow = [dict(kind="glow", id=q["id"], at=ok(q["at"]), radius=q["radius"], strength=q["strength"], colour=list(q["colour"]), shadow=False, fixture=q["fixture"]) for q in below.LIGHTS if q["id"].startswith(("stalk", "weed")) or q["id"] == "day"]
    for n in cave.STALKS:           # the shaft of day and the drip are the game's own effects: where each hangs, how wide and how long
        x, y = cave.day(n)
        spots.append(dict(id=f"day.{n}", kind="effect", at=ok((x, y, 11.6)), turn=0., wide=2.6, down=11.6, **{"for": f"a pale shaft of daylight beside the stalk of leaf {n}, from the opening in the roof to the water, and slow drips in it"}))
    spots += [dict(id=q["id"], kind="effect", at=ok((*q["at"][:2], q["at"][2]-1.1)), turn=0., wide=1.6, down=0., **{"for": "a blue-green glow in the water round the weed; the weed is ours, ARGHigCaveWeed"}) for q in below.LIGHTS if q["id"].startswith("weed")]
    dq = [*ok(top), round(face, 4)]
    room = dict(
        shell="Cavern", slot="highwater/cavern", title="Under Highwater", turn=0, about="The water under the hollow. The throat winds down to a stone beach; black water, nine stalks that come down through the roof, young leaves, and far out one lit window: a house afloat.",
        turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", water=0., water_says="one level water at z 0, dark and quite calm, clear enough to see the bottom near the beach and round the weed, 4 m deep; the beach stands .5 over it",
        ambient={k: list(v) for k, v in below.AMBIENT.items()}, fog=dict(says="a thin pale steam, more of it far off: the back wall is a shade paler than the near rock", near=8., far=70., most=.45, colour=[.35, .45, .47]), built={"for": "nobody", "by": "water", "holder": SINKS, "sleeps": 1},
        gives=dict(who=SINKS, before="the hole in the bank", use="home on the water", open="always", lock="none", gives=[dict(kind="knowledge", what="Sinks-Slowly at her rail", new=False, at=["rail"]), dict(kind="treasure", what="the strongbox on the bottom", new=False, at=["strongbox"])], why="docs/briefs/highwater.md, where the lake went", made=""),
        lives=[dict(who=SINKS, use="berth", at="berth")], operator=SINKS, arrival=[*ok(arr), round(face, 4)],
        doors=[dict(slot=door, base="ARGHigCaveDark", kind="entry", leaves=0, partner="highwater/hole", position=dq, arrival=[*ok(arr), round(face, 4)], clear=[2.2, 2.3], says="out to Highwater")],
        bounds=dict(lo=[-45., -26., -4.5], hi=[39.5, 25.5, 13.5]),
        zones=[dict(zone="B", lo=[-31.5, -6., 0.], hi=[-26.5, 5., 4.], floor=40., headroom=4.), dict(zone="H", lo=ok(h(afloat.X0, -afloat.Y)), hi=ok(h(afloat.X1, afloat.Y, 2.3)), floor=17.5, headroom=2.3),
               dict(zone="P", lo=ok(h(-3.85, -2.75)), hi=ok(h(-1.25, 2.85, 2.4)), floor=14., headroom=2.4)],
        checks={"beach": [-28.5, 1., .5], "porch": ok(h(-2.6, 1.4)), "room": ok(h(1.0, .3))},
        routes=dict(leaves=[[-27.5, 2., .4], *[[q[0], q[1], .05] for q in cave.PADS[:7]], ok(h(-3.4, 1.4)), ok(h(-1.9, .5)), ok(h(.2, .4))], swim=[[-24.5, 0., 0.], [-6.2, 3.2, 0.]], broad=[ok(h(-3.4, 1.4)), ok(h(-2.95, 2.6)), *[[q[0], q[1], .05] for q in cave.PADS if q in cave.PADS[-2:]], ok((*b_[:2], .05))]),
        views={k: [list(v[0]), list(v[1]), v[2]] for k, v in below.VIEWS.items() if k != "plan"}, uses=[dict(use="sleep", at=ok(h(2.2, -.8)), size=[2., 1.]), dict(use="cook", at=ok(h(2.1, .55)), size=[1., 1.]), dict(use="fish", at=ok(h(-3.05, -1.6)), size=[1., 2.])],
        serves=[], reserves=R, spots=spots, held=held, walls=[], windows=[], plants=[], fires=fires_, lights=glow, mostLightsAtOneSpot=3, people=[dict(who=SINKS, spot="porch.sinks-slowly", does="fishes at her rail"), dict(who=CUTTER, spot="npc.mn02.moss-cutter", does="sits and looks out over the water")], faults=[])
    room["refs"] = [ref(k, at, a, door if k == "CaveDark" else None, "DOOR" if k == "CaveDark" else "STAT") for k, at, a in refs]
    room["cost"] = dict(triangles=sum(P[k].count for k, *_ in refs), draws=sum(len(P[k].merged()) for k, *_ in refs), placed=len(refs), models=len({k for k, *_ in refs}), solids=len(S))
    things = [pallet("bed", SINKS, "her feet to the stove", "berth"), it("stove", "wood burner", "station", "it dries the bed as much as it cooks", SINKS, fills="stove"), pallet("cutter-bed", CUTTER, "his mat, on the leaf, three nights now", "cutter-mat"), it("cutter-sack", "tied sack", "store", "all he brought down with him", CUTTER, fills="cutter-bundle"), box("chest", "saxhleel log chest", "household", 0, "folded shirts, all of them mended by somebody else", SINKS, fills="chest"),
              it("table", "small table", "table", "one bowl's worth of table", SINKS, fills="board"), goods("table-top", "table", "kitchen", "a bowl, a cup and half a loaf from above", SINKS, "some"), it("stool", "stool", "seat", "hers", SINKS, at="table", side="front", gap=.06),
              it("jar", "wide jar", "store", "lamp oil, let down in the basket", SINKS, fills="under-shelf"), it("wood", "short firewood", "store", "drift, dried by the stove", SINKS, fills="wood"), goods("shelf-top", "shelf", "household", "a cup, a doll, a shell and a wooden toy", SINKS, "some"),
              it("rug", "rush rug", "dressing", "the third one: the damp takes them", SINKS, fills="aisle"), it("catch", "fish basket", "store", "small pale fish", SINKS, fills="porch-n"), it("coil", "rope coil", "store", "the spare mooring line", SINKS, fills="porch-c"),
              it("seat", "stool", "seat", "at the rail, all day, if there are days", SINKS, at="rail", side="front", gap=.32, slide=0),
              it("mending", "back bench", "seat", "where she mends her net when the water is too cold to look at", SINKS, fills="mending"), it("stores", "open shelf", "store", "everything the basket brought down, in the order it came", SINKS, fills="stores"),
              goods("stores-goods", "stores", "kitchen", "jars, a pot, a basket of roots, a lamp", SINKS, "some"),
              it("net", "small hanging", "dressing", "a square of old net with floats, her daughter's first", SINKS, hung="s", height=1.55, along=.52, **{"in": "zone:H"}), it("dried", "hanging fish", "dressing", "drying by the stove", SINKS, hung="e", height=1.7, along=.88, **{"in": "zone:H"}),
              it("cloaks", "cloak pegs", "dressing", "two cloaks, and the smaller is not hers", SINKS, hung="e", height=1.75, along=.14, **{"in": "zone:H"}), it("bag", "lidded basket", "store", "every basket that came down and has not gone up again", SINKS, fills="porch-s"),
              it("bag-2", "deep basket", "store", "the same", SINKS, at="bag", side="left", gap=.08), it("oil", "murk jar", "store", "salve for the hands", SINKS, at="jar", side="right", gap=.06)]
    furnish = dict(room="Cavern", kind="ring", about="an old woman's one room on the water, and nothing else of anybody's", things=things,
                   left_free=[dict(id="beach", at="zone:B", why="bare stone: the first sight of the house is kept clean"), dict(id="porch", at="zone:P", why="the way in, and her rail"), *[dict(id="wall-"+q, at="zone:H", wall=q, why="the door and the window: nothing hangs there") for q in "w"], dict(id="wall-n", at="zone:H", wall="n", why="the shelf of the house itself and its window are there, and the stores beside them")])
    write(D/"rooms"/"Cavern", room, furnish, S, "Cavern")
    out, o = plan.HOLE, SITE["HoleDark"]
    _, a, stand = throat.way_down()
    s = stand+out[:3]
    e = [o[0], o[1], o[3]]
    up = [round(v*U, 1) for v in top]
    rows = [dict(id="highwater/hole", slot="highwater/hole", building="the hole", kind="entry", key="ARGHigHoleDark", pos=plan.world(*e), turn=round(-a, 4), middle=plan.world(e[0], e[1], e[2]+1.1), arrival=plan.world(*s), facing=round(-a, 4), what="the way down: a dark passage, no leaf", partner=door),
            dict(id=door, slot=door, building="the cavern", kind="entry", key="ARGHigCaveDark", room="rooms/Cavern", pos=up, turn=round(-face, 4), middle=[*up[:2], round(up[2]+1.1*U, 1)], arrival=[round(float(v)*U, 1) for v in arr], facing=round(-face, 4), what="the way up: a dark passage, no leaf", partner="highwater/hole")]
    f = D/"spots.json"       # the spots below, beside the ones above: in the room's own units
    rows_ = [r for r in json.loads(f.read_text()) if "room" not in r]
    rows_ += [dict(id=q["id"], need="outpost-m11-m63", room="rooms/Cavern", kind=q["kind"], at=[round(v*U, 1) for v in q["at"]], turn=q["turn"], metres=q["at"], **{"for": q["for"]}) for q in spots]
    f.write_text(json.dumps(rows_, indent=1)+"\n")
    (D/"interactions.json").write_text(json.dumps(rows, indent=1)+"\n")


def main(want=()):
    F, held = outdoors([w for w in want if w != "Cavern"] if want else ())
    if not want or "Cavern" in want:
        cavern()
    (D/"plants.json").write_text("[]\n")        # reed and grass from the ground are the game's side's: docs/plant-kit.md
    (D/"fires.json").write_text(json.dumps(F, indent=1)+"\n")
    out = []
    for h in held:
        r = {k: v for k, v in h.items() if k not in ("at", "turn")}
        if "at" in h:
            r.update(pos=plan.world(*h["at"]), rot=[0., 0., round(-h["turn"] % math.tau, 5)], metres=[round(float(v), 3) for v in h["at"]])
        out.append({**r, "id": f"highwater.{h['space']}.{h['id']}"})
    (D/"held.json").write_text(json.dumps(out, indent=1)+"\n")
    print(len(F), "fires,", len(held), "held pieces out of doors")


if __name__ == "__main__":
    main(sys.argv[1:])
