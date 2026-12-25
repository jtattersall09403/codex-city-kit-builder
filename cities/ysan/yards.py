"""Ysan's lived-in spaces, furnished by relation: four tents, the hall in the giant's head, the cook fire, the loading shed, the mason's bench, the
jetty and the lane of piles. Writes draft/spaces.json, draft/spots.json, draft/LAND.npz and draft/outdoors/<space>/{room,furnish,solids}.json; the
poses come from kits/core/furnish/check.py. What stands round a space is read from the real triangles of what is there.

    python cities/ysan/yards.py [space ...]        # after plan.py
"""
import functools
import json
import math
import sys

import numpy as np

import stock  # noqa: F401  (puts kits/core on the path)
import giant
import head as skull
import models
import plan
from plan import ANCHOR, GIANT, HEAD, HERE, U, at
from works import DECK, HALF, HOLLOW
from furnish import check  # noqa: E402

D = HERE/"draft"
I3 = np.eye(3)
BACK = 1.                      # the held woven tent (ArgonianLakeHouse.esl:00001F) stands a metre back from its floor's middle
SEATED = plan.seated()
SEAT = {w: (x, y, a, z) for _k, x, y, a, z, w, _s in SEATED}
G = plan.heights()


def h(x, y):
    return plan.ground(G, x, y)


def pallet(i, who, why, spot):
    return dict(id=i, piece="sleeping pallet", role="bed", put={"fills": spot}, user=who, must=True, why=why)


def goods(i, on, kind, why, owner, amount="few"):
    return dict(id=i, role="goods", put={"on": on}, goods=kind, owner=owner, amount=amount, why=why)


def it(i, piece, role, why, user, **put):
    return dict(id=i, piece=piece, role=role, put=put, user=user, why=why)


def box(i, piece, contents, lock, why, owner, **put):
    return dict(id=i, piece=piece, role="container", put=put, owner=owner, contents=contents, lock=lock, why=why)


def turn(p, a):
    c, s = math.cos(a), math.sin(a)
    return np.array([c*p[0]-s*p[1], s*p[0]+c*p[1]])


@functools.lru_cache(None)
def cloud(i):
    """Points all over one placed piece, none further than 12 cm from the next."""
    k, x, y, a, z, *_ = SEATED[i]
    T = np.concatenate([np.asarray(v[0]).reshape(-1, 3, 3) for v in models.pieces()[k].merged().values()])
    e = np.max([np.linalg.norm(T[:, j]-T[:, j-1], axis=1) for j in range(3)], 0)
    n = np.clip(np.ceil(e/.12), 1, 40).astype(int)
    out = []
    for m in np.unique(n):
        u, v = np.meshgrid(np.arange(m+1)/m, np.arange(m+1)/m)
        k2 = u+v <= 1.0001
        w = np.stack([1-u[k2]-v[k2], u[k2], v[k2]], -1)
        out.append(np.einsum("wj,tjc->twc", w, T[n == m]).reshape(-1, 3))
    P = np.concatenate(out)
    c, s = math.cos(a), math.sin(a)
    return np.stack([c*P[:, 0]-s*P[:, 1]+x, s*P[:, 0]+c*P[:, 1]+y, P[:, 2]+z], -1)


def near(x, y, r, z0, skip=(), tall=2.6, cell=.2, low=.10):
    """What stands within r of x, y over the floor z0, as upright blocks."""
    Q = [np.zeros((0, 3))]
    for i, p in enumerate(SEATED):
        if p[5] in skip or math.hypot(p[1]-x, p[2]-y) > r+28:
            continue
        P = cloud(i)
        P = P[(abs(P[:, 0]-x) < r) & (abs(P[:, 1]-y) < r) & (P[:, 2] > z0+low) & (P[:, 2] < z0+tall)]
        if len(P):
            Q.append(P)
    C = np.unique(np.floor((np.concatenate(Q)-(0, 0, z0))/cell).astype(int), axis=0)
    out = []
    j = 0
    while j < len(C):
        k = j
        while k+1 < len(C) and (C[k+1, :2] == C[j, :2]).all() and C[k+1, 2] == C[k, 2]+1:
            k += 1
        lo, hi = max(C[j, 2]*cell, low), (C[k, 2]+1)*cell
        out.append((((C[j, 0]+.5)*cell, (C[j, 1]+.5)*cell, (lo+hi)/2), (cell, cell, hi-lo), I3))
        j = k+1
    return out


def sand(x, y, r, z0, flat=None):
    """The ground as blocks 0.75 across; within `flat` it is made level."""
    out = []
    for gx in np.arange(x-r, x+r+.1, .75):
        for gy in np.arange(y-r, y+r+.1, .75):
            z = z0 if flat and math.hypot(gx-x, gy-y) < flat else h(gx, gy)
            out.append(((gx, gy, z-z0-.05), (.75, .75, .1), I3))
    return out


class Space:
    """A space in its own metres: x across, -y towards whoever comes in."""
    def __init__(self, x, y, a, z, half, tall=3.6):
        self.x, self.y, self.a, self.z = float(x), float(y), float(a), float(z)
        self.res, self.sol, self.half = [], [], half
        rx, ry = np.abs(np.array([turn((i*half[0], half[1]), a) for i in (-1, 1)])).max(0)
        self.zone = dict(zone="A", lo=[self.x-rx, self.y-ry, 0.], hi=[self.x+rx, self.y+ry, tall], floor=round(4*half[0]*half[1], 1), headroom=min(tall, 3.))

    def p(self, u, v):
        return turn((u, v), self.a)+(self.x, self.y)

    def spot(self, i, role, u, v, b, size, z=0., built=False):
        self.res.append(dict(role=role, id=i, position=[*self.p(u, v).round(3).tolist(), z, round(self.a+b, 4)], extent=list(size), built=built))

    def slab(self, w, d, top=0.):
        self.sol.append(((self.x, self.y, top-.2), (w, d, .4), np.array([[math.cos(self.a), -math.sin(self.a), 0], [math.sin(self.a), math.cos(self.a), 0], [0, 0, 1.]])))

    def record(self, of, about, things, door, step, kind, look=(0, 0), serves=(), free="the way through", people=(), fires=()):
        q = self.p(*door)
        s = self.p(*step[:2])
        return dict(z0=self.z, zone=self.zone, reserves=self.res, solids=self.sol, arrival=[*q.round(3).tolist(), 0., round(self.a, 4)], of=of, about=about, things=things,
                    step=[*s.tolist(), step[2] if len(step) > 2 else h(*s)], look=self.p(*look), kind=kind, free=free, people=list(people), fires=list(fires), S=self.p)


TRADER, MASON, BUYER, BURNER, DIVER, BOATMAN, KEEPER = "the stone-seller", "the mason", "the Thorn buyer", "the lime-burner", "the diver", "the boatman", "the shed's keeper"
ALL = "everyone at Ysan"
ANG = dict(w=-math.pi/2, e=math.pi/2)
# id: whose, what it is; the things
TENTS = {
    "Trader": dict(of=TRADER, about="the stone-seller's shop under her awning in the palm of the giant's hand: her goods stand on the open side, she sleeps behind them", berths=("w",),
                   things=[
                       pallet("bed", TRADER, "she sleeps with the giant's thumb between her and the wind", "berth-w"),
                       box("chest", "household chest", "household", 1, "her clothes and the price of the last load, locked, the key on her", TRADER, fills="back"),
                       it("counter", "work table", "table", "she sells across it to whoever climbs into the palm", TRADER, fills="wares"),
                       goods("counter-top", "counter", "for sale", "a hammer, a chisel and three knives from the last boat", TRADER, "full"),
                       it("shelf", "small low shelf", "store", "what the river brings down", TRADER, fills="store"),
                       goods("shelf-top", "shelf", "for sale", "hides, herbs and jars", TRADER, "full"),
                       it("sap", "tall jar", "store", "tar for the boats, sealed", TRADER, fills="desk"),
                       it("sack", "tied sack", "store", "meal for the week", TRADER, at="sap", side="right", gap=.1),
                       it("basket-2", "lidded basket", "store", "feathers, sorted", TRADER, at="counter", side="left", gap=.1),
                       it("crate", "crate", "store", "the last of the iron tools", TRADER, at="sap", side="front", gap=.12),
                       it("roots", "murk jar", "store", "roots in brine", TRADER, at="shelf", side="left", gap=.06),
                       it("sack-2", "tied sack", "store", "salt", TRADER, at="sack", side="right", gap=.08),
                       it("basket", "deep basket", "store", "roots and bark from the jungle", TRADER, at="chest", side="right", gap=.1),
                       it("rug", "rush rug", "dressing", "keeps the lime out of the bed", TRADER, fills="aisle"),
                       it("rope", "rope coil", "store", "good rope, sold by the arm's length", TRADER, at="wide", side="front", gap=.1),
                       it("basket-3", "wide basket", "store", "shell and bone for beads, not yet bored", TRADER, at="counter", side="right", gap=.12),
                       it("nets", "net basket", "store", "floats and sinkers the divers trade her", TRADER, at="basket-2", side="left", gap=.1),
                       it("wide", "wide jar", "store", "water, and a cup of it for whoever climbs up", TRADER, at="basket", side="right", gap=.1),
                       it("seat", "stool", "seat", "a buyer sits to turn an idol over and over", TRADER, at="counter", side="front", gap=.25),
                       it("fish", "lidded basket", "store", "her supper, out of reach of the gulls", TRADER, at="crate", side="right", gap=.1),
                   ]),
    "Mason": dict(of=MASON, about="the mason's tent in the giant's lap, out of the wind, with the whole shore below it", berths=("e",),
                  things=[
                      pallet("bed", MASON, "the one with stone dust in it", "berth-e"),
                      box("chest", "saxhleel log chest", "household", 0, "work clothes, and a coat for the top of the neck", MASON, fills="back"),
                      it("table", "saxhleel small table", "table", "he eats up here when the wind is right", MASON, fills="foot"),
                      goods("table-top", "table", "kitchen", "bread, an apple and a cup", MASON),
                      it("tools", "crate", "store", "wedges and chisels, blunt ones", MASON, fills="store"),
                      it("jar", "wide jar", "store", "rain water", MASON, at="chest", side="left", gap=.1),
                      it("rope", "rope coil", "store", "for whoever works above", MASON, at="tools", side="back", gap=.1),
                      it("sack", "tied sack", "store", "meal", MASON, at="jar", side="left", gap=.08),
                      it("oil", "murk jar", "store", "oil for the lamp", MASON, at="jar", side="front", gap=.08),
                      it("rug", "rush rug", "dressing", "the stone is cold", MASON, fills="aisle"),
                      it("stool", "stool", "seat", "the lookout: from here both roads and the jetty are in sight", MASON, fills="watch"),
                  ]),
    "Buyer": dict(of=BUYER, about="the lodging of a buyer from Thorn who wants the giant's head and has been refused it", berths=("w",),
                  things=[
                      pallet("bed", BUYER, "a hired mattress, and not a good one", "berth-w"),
                      box("chest", "small chest", "stock", 2, "the money offered for the head, and the key never leaves the buyer", BUYER, fills="back"),
                      it("desk", "small table", "table", "letters home to Thorn, each with the same bad news", BUYER, fills="desk"),
                      it("seat", "stool", "seat", "to write at", BUYER, at="desk", side="front", gap=.05),
                      goods("desk-top", "desk", "papers", "a letter, a quill, an inkwell and a drawing of the head", BUYER, "some"),
                      it("salt", "tied sack", "store", "salt from Thorn, brought as a present and not accepted", BUYER, fills="store"),
                      it("rope", "rope coil", "store", "very good rope, for a very heavy thing", BUYER, at="salt", side="left", gap=.15),
                      it("table", "work table", "table", "the table before the tent, laid for guests who do not come", BUYER, fills="wares"),
                      goods("table-top", "table", "kitchen", "a bottle of wine, three cups and cheese", BUYER, "some"),
                      it("seat-2", "stool", "seat", "for the guest", BUYER, at="table", side="front", gap=.1),
                      it("jar", "murk jar", "store", "lamp oil", BUYER, at="chest", side="left", gap=.1),
                      it("bag", "deep basket", "store", "the buyer's own clothes, half unpacked", BUYER, at="chest", side="right", gap=.1),
                      it("cloth", "dunmer box", "store", "cloth from Thorn, another present", BUYER, at="salt", side="back", gap=.1),
                      it("rug", "rush rug", "dressing", "brought from a room in Thorn", BUYER, fills="aisle"),
                  ]),
    "Burner": dict(of=BURNER, about="the lime-burner's tent, with a second bed made up for any traveller who needs it", berths=("w", "e"),
                   things=[
                       pallet("bed-1", BURNER, "he sleeps when the kiln lets him", "berth-w"),
                       pallet("bed-2", "free", "a spare bed for whoever comes down the road", "berth-e"),
                       box("chest", "saxhleel log chest", "household", 0, "nothing in it worth a lock", BURNER, fills="back"),
                       it("table", "saxhleel small table", "table", "his supper is eaten here, standing up", BURNER, fills="foot"),
                       goods("table-top", "table", "kitchen", "bread, a bowl and a jug of water for his throat", BURNER),
                       it("wood", "firewood", "store", "split for the kiln", BURNER, fills="wares"),
                       it("wood-2", "short firewood", "store", "kindling", BURNER, at="wood", side="right", gap=.12),
                       it("jar", "wide jar", "store", "water, for burns", BURNER, fills="store"),
                       it("jar-2", "murk jar", "store", "oil for his hands", BURNER, at="jar", side="right", gap=.1),
                       it("basket", "wide basket", "store", "charcoal", BURNER, at="jar", side="left", gap=.12),
                       it("sack", "tied sack", "store", "meal", BURNER, at="basket", side="left", gap=.1),
                       it("tools", "deep basket", "store", "a rake and a shovel for the ash", BURNER, at="wood", side="left", gap=.12),
                       it("rug", "rush rug", "dressing", "white with lime", BURNER, fills="aisle"),
                   ]),
}


def tent(n):
    q = TENTS[n]
    x, y, a, z, k = plan.tents()[n]
    S = Space(x, y, a, z, (3.3, 3.3))
    k /= 1.25                    # the tent's size against the first one measured
    for b in q["berths"]:
        S.spot("berth-"+b, "berth", {"w": -1.38, "e": 1.38}[b]*k, BACK+.32, ANG[b], (2.1, .95, 1.))
    S.spot("back", "chest", 0, BACK+1.25*k, math.pi, (1.2, .65, .8))
    S.spot("wares", "table", {"Trader": -.6, "Buyer": 1.7}.get(n, 1.95), {"Trader": -2.5, "Buyer": -2.4}.get(n, -2.55), 0. if n == "Trader" else 0., (1.7, .9, .9))
    S.spot("store", "store", *dict(Mason=(-1.9, -1.5), Trader=(-2.45, -1.5)).get(n, (-2.35, -2.3)), -math.pi/2 if n == "Trader" else 0., (1.4, .85, 1.7) if n == "Trader" else (1.0, .6, 1.7))
    S.spot("aisle", "floor", 0, BACK-.25, math.pi/2, (2.0, 1.02, .1))
    f = -1 if "w" in q["berths"] else 1
    S.spot("foot", "table", f*1.45*k, -.38, ANG["w" if f < 0 else "e"], (.6, .6, .6))
    S.spot("desk", "table", -f*1.40*k, BACK+.25, math.pi/2 if f < 0 else -math.pi/2, (.95, .9, .9))
    if n == "Mason":
        S.spot("watch", "seat", 1.9, -2.6, 0., (.5, .5, .5))
    S.slab(*((6.7, 6.8) if n != "Mason" else (6.3, 8.0)))
    t = math.atan(1.3)
    L = 3.35*k/math.sin(t)
    R = S.sol[0][2]
    for s in (-1, 1) if n != "Trader" else ():       # the two leaning sides, and the back that leans in; the stone-seller's awning is a model of ours
        lean = np.array([[math.cos(t), 0, s*math.sin(t)], [0, 1, 0], [-s*math.sin(t), 0, math.cos(t)]])
        S.sol.append(((*S.p(s*1.36*k, BACK-.08), 1.75*k), (L, 3.3*k, .06), R @ lean))
    b = math.atan2(2.6, .95)
    lean = np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]])
    if n != "Trader":
        S.sol.append(((*S.p(0, BACK+1.98*k), 1.35*k), (3.2*k, 2.7*k, .06), R @ lean))
    S.sol += near(x, y, 4.6, z, ("the buyer's platform", "the lime-burner's platform"))
    if n in ("Buyer", "Burner"):
        S.sol += [g for g in sand(x, y, 6, z) if max(abs(turn((g[0][0]-x, g[0][1]-y), -a))) > 3.4]
    step = dict(Trader=(1.0, -5.6), Mason=(-1.0, -4.0, z)).get(n, (0, -4.7))
    return S.record(q["of"], q["about"], q["things"], (dict(Trader=1.95, Mason=-.6).get(n, 0.), -2.9), step, "home", (0, 1.), free="the tent's open front" if n != "Trader" else "the way in between thumb and fingers",
                    people=dict(Trader=[dict(who=TRADER, at="counter", side="back", does="sells")], Buyer=[dict(who=BUYER, at="table", side="back", does="waits for guests")], Mason=[dict(who=MASON, at="stool", side="front", does="sits and looks out")], Burner=[dict(who=BURNER, at="wood", side="front", does="fetches wood")])[n])


def hall():
    """The divers' home in the giant's head. Its own metres are the head's, turned so that -y is the mouth."""
    x, y, z = at(HEAD, 0, -2.7, skull.FLOOR)
    a = HEAD[2]+math.pi
    S = Space(x, y, a, z, (2.5, 3.5), 3.4)
    S.sol += near(x, y, 4.4, z, (), 3.4, .15, .06)
    S.slab(5.2, 9.)
    S.spot("berth-w", "berth", -1.78, 1.1, -math.pi/2, (2.1, .95, 1.))
    S.spot("berth-e", "berth", 1.78, 1.1, math.pi/2, (2.1, .95, 1.))
    S.spot("back", "chest", 0, 2.0, math.pi, (1.2, .65, .8))
    S.spot("table", "table", -1.95, -1.0, -math.pi/2, (1.0, .9, .9))
    S.spot("finds", "store", 1.95, -1.1, math.pi/2, (1.4, .85, 1.7))
    S.spot("nets", "store", 1.95, -2.05, math.pi/2, (.6, .6, .6))
    S.spot("fish", "store", -2.15, -2.2, -math.pi/2, (.6, .6, .6))
    S.spot("rug", "floor", 0, .5, math.pi/2, (2., 1.02, .1))
    things = [pallet("bed-1", DIVER, "under the eye that is gone: the side that hears the water", "berth-w"), pallet("bed-2", BOATMAN, "he sleeps through anything", "berth-e"),
              box("chest", "household chest", "household", 0, "dry clothes for two", DIVER, fills="back"),
              it("table", "small table", "table", "they eat at it, and she cleans what she brings up on it", DIVER, fills="table"),
              goods("table-top", "table", "household", "a silver cup, a plate and a shell from the bight", DIVER, "some"),
              it("seat-1", "stool", "seat", "hers", DIVER, at="table", side="front", gap=.06), it("seat-2", "stool", "seat", "his", BOATMAN, at="table", side="left", gap=.04),
              it("shelf", "small low shelf", "store", "the finds she will not sell", DIVER, fills="finds"),
              goods("shelf-top", "shelf", "household", "a bottle, a jug and a lantern, all from the sea", DIVER, "full"),
              it("nets", "net basket", "store", "the bag she brings things up in", DIVER, fills="nets"),
              it("rope", "rope coil", "store", "the line tied to a diver's waist", DIVER, at="chest", side="left", gap=.15),
              it("jar", "murk jar", "store", "oil, against the cold of the water", DIVER, at="chest", side="right", gap=.1),
              it("fish", "lidded basket", "store", "this morning's catch", BOATMAN, fills="fish"),
              it("floats", "tied sack", "store", "net floats", BOATMAN, at="jar", side="front", gap=.06),
              it("rug", "rush rug", "dressing", "always damp", DIVER, fills="rug")]
    lamp = S.p(0, -.5)
    return S.record(DIVER, "the divers' home in the giant's head: walked into through the mouth, with a lamp that shows through the empty eye", things, (0, -3.3), (0, -10.4), "home", (0, .6),
                    free="the way in over the tongue", people=[dict(who=BOATMAN, at="seat-2", side="front", does="eats")],
                    fires=[dict(id="lamp", kind="lantern", at=[*map(float, lamp.round(3)), 2.88], width=.12, light=True, fixture="built in")])


def fire():
    x, y, a, z = SEAT["the landing's cook fire"]
    z += .04       # its ground is made level
    S = Space(x, y, 0., z, (3.6, 4.2), 4.)
    S.spot("fire", "hearth", 0, 0, 0., (2.5, 1.6, .2), built=True)
    S.sol += [((x, y, -.02), (1.5, 1.5, .24), I3), ((x-1.02, y, .45), (.34, .34, 1.35), I3), ((x+1.02, y, .45), (.34, .34, 1.35), I3)]
    S.sol += near(x, y, 5.5, z, ("the landing's cook fire",)) + sand(x, y, 6, z, 4.6)
    things = [it("seat-1", "bench", "seat", "carried over from the shed: two sit here", ALL, at="fire", side="front", gap=.95, faces="it"),
              it("seat-2", "stool", "seat", "the mason's", MASON, at="seat-1", side="left", gap=.3, faces="same"),
              it("seat-3", "stool", "seat", "the stone-seller's, beside him", TRADER, at="seat-1", side="right", gap=.3, faces="same"),
              it("wood", "firewood", "store", "driftwood and offcuts of timber", ALL, at="fire", side="right", gap=.7),
              it("block", "chopping block", "station", "for the wood", ALL, at="wood", side="back", gap=.5, faces="away"),
              it("table", "small table", "table", "where the fish is cut up", ALL, at="fire", side="left", gap=.85, faces="it"),
              goods("table-top", "table", "kitchen", "fish, a knife, a bowl and salt", ALL, "some"),
              it("fish", "fish basket", "store", "the catch, before it is cut up", ALL, at="table", side="right", gap=.15),
              it("water", "wide jar", "store", "fresh water, from upriver", ALL, at="table", side="left", gap=.15),
              it("meal", "sack", "store", "meal from Tsonac", ALL, at="water", side="left", gap=.1)]
    return S.record(ALL, "the cook fire of the landing, in the open ground between the hand, the kiln and the head", things, (.2, -3.6), (0, -5.0), "works", (0, 0), people=[dict(who=ALL, at="seat-1", side="front", does="eat, four at a time")])


def shed():
    x, y, a, z = SEAT["the loading shed"]
    S = Space(x, y, 0., z+.08, (2.9, 2.1), 2.3)
    S.spot("mat", "berth", -1.35, 1.05, math.pi, (2.1, .95, 1.))
    S.spot("bench", "table", 1.75, 1.2, math.pi, (1.5, .9, .9))
    S.spot("load", "store", 1.95, -.40, math.pi/2, (1.4, .7, 1.))
    S.sol += [((x+px, y+py, 1.1), (.26, .26, 2.9), I3) for px in (-2.6, 0, 2.6) for py in (-1.75, 1.75)]
    t = math.atan((3.95-2.35-.28)/1.75)
    for s in (-1, 1):
        lean = np.array([[1, 0, 0], [0, math.cos(-s*t), -math.sin(-s*t)], [0, math.sin(-s*t), math.cos(-s*t)]])
        S.sol.append(((x, y+s*1.3, 3.1), (6.6, 3.2, .2), lean))
    S.sol += [((x+q, y, 2.45), (.18, 4., .2), I3) for q in (-2.6, 0, 2.6)]+near(x, y, 5, S.z, ("the loading shed",))+sand(x, y, 6, S.z, 4.6)
    things = [pallet("mat", KEEPER, "the keeper's mat, in sight of the fire and the jetty", "mat"),
              box("chest", "household chest", "household", 1, "what the keeper is given to look after", KEEPER, at="mat", side="left", gap=.12, faces="same"),
              it("bench", "work table", "table", "loads are roped and tied here", KEEPER, fills="bench"),
              goods("bench-top", "bench", "tools", "a hammer, a chisel and a lantern", KEEPER, "some"),
              it("stool", "stool", "seat", "the keeper sits here most of the day", KEEPER, at="bench", side="front", gap=.1, slide=0),
              it("crate-1", "crate", "store", "iron tools, off the last boat", KEEPER, fills="load"),
              it("crate-2", "crate", "store", "cloth, off the same boat", KEEPER, at="crate-1", side="right", gap=.1),
              dict(box("barrel", "store barrel", "food", 0, "food for the boats' crews", KEEPER, at="crate-2", side="right", gap=.12)),
              it("rope", "rope coil", "store", "slings for the hoist", KEEPER, at="bench", side="right", gap=.15)]
    return S.record(KEEPER, "the loading shed: goods wait in it for a boat, and its keeper sleeps in it", things, (-.9, -2.0), (-.9, -4.0), "store", people=[dict(who=KEEPER, at="bench", side="front", does="ropes and ties loads")])


def bench():
    """The mason's yard at the foot of the unfinished arm. Its bench is stone and stands."""
    x, y, a, z = SEAT["the mason's bench"]
    S = Space(x, y, a, z+.12, (3.0, 3.0), 3.)
    S.spot("stone", "top", 0, 0, 0., (2.2, 1.5, .9), built=True)
    S.sol += near(x, y, 5, S.z)+sand(x, y, 6, S.z, 4.2)
    things = [it("stool", "stool", "seat", "he works sitting when the face is small", MASON, at="stone", side="front", gap=.35),
              it("tools", "crate", "store", "chisels, sorted by width", MASON, at="stone", side="left", gap=.25),
              it("water", "wide jar", "store", "water for the wet stone, and for him", MASON, at="stone", side="right", gap=.25),
              it("wedges", "deep basket", "store", "wooden wedges, soaked to split a block", MASON, at="water", side="right", gap=.12),
              it("wheel", "grindstone", "station", "every edge goes back to it", MASON, at="stone", side="front", gap=.4, slide=.8),
              it("rope", "rope coil", "store", "slings for the ramp", MASON, at="tools", side="left", gap=.2),
              it("sand", "tied sack", "store", "sharp sand for the saw", MASON, at="tools", side="back", gap=.12)]
    return S.record(MASON, "the mason's bench at the foot of the arm that is not there yet", things, (0, -2.6), (0, -4.4), "works", people=[dict(who=MASON, at="stool", side="front", does="cuts the next stones")])


def jetty():
    """The unloading place by the water steps, and what lies along the deck as far as the cords. Both ends stay clear."""
    x0, y0 = plan.JX, plan.JY
    S = Space(x0+21, y0, 0., DECK, (8., 2.3), 3.)
    S.sol += [((x0+19, y0, -.2), (38., 5.1, .4), I3)]+near(x0+13, y0, 6, DECK)+near(x0+24, y0, 5.8, DECK)+near(x0+34, y0, 4.2, DECK)
    S.spot("load", "store", -7.2, 1.85, math.pi, (1.6, .7, 1.))
    S.spot("cargo", "store", -1.3, -1.8, 0., (1.6, .7, 1.))
    S.spot("nets", "store", 6.7, 1.95, math.pi, (1.6, .6, 1.))
    things = [it("crate-1", "crate", "store", "tools for the mason, just landed", BOATMAN, fills="load"), it("crate-2", "crate", "store", "from the same boat", BOATMAN, at="crate-1", side="right", gap=.1),
              it("sack", "tied sack", "store", "meal", BOATMAN, at="crate-1", side="left", gap=.1),
              it("rope", "rope coil", "store", "for the hoist", BOATMAN, fills="cargo"), it("basket", "fish basket", "store", "caught off the end this morning", BOATMAN, at="rope", side="right", gap=.25),
              it("nets", "net basket", "store", "the diver's bag, still wet", DIVER, fills="nets"), it("line", "rope coil", "store", "her line", DIVER, at="nets", side="right", gap=.15)]
    return S.record(BOATMAN, "the jetty: what the last boat left, and the diver's things by the rail of cords", things, (-7.9, -.6), (-15, 0, DECK), "ring", (3., 0),
                    free="the walk to the end of the jetty", people=[dict(who=BOATMAN, at="rope", side="back", does="loads and unloads"), dict(who=DIVER, at="nets", side="right", does="stands by the cords")])


def lane():
    """The lane between the north piles, where stone is sorted by size."""
    x, y = plan.LANE
    S = Space(x, y, 0., h(x, y), (2.6, 2.6), 3.)
    S.sol += near(x, y, 5, S.z)+sand(x, y, 6, S.z, 3.6)
    S.spot("sledge", "store", -1.3, 1.5, math.pi, (1.4, .7, 1.))
    things = [it("crate", "crate", "store", "rope pads, so that no edge is chipped", MASON, fills="sledge"), it("rope", "rope coil", "store", "drag ropes", MASON, at="crate", side="right", gap=.15),
              it("stool", "stool", "seat", "out of the sun at noon", MASON, at="crate", side="front", gap=.7, faces="away"), it("jar", "murk jar", "store", "grease for the sledge runners", MASON, at="rope", side="right", gap=.12)]
    return S.record(MASON, "the lane between the piles, where each new block from the sea is set with others of its size", things, (0, -2.2), (0, -3.6), "ring", people=[dict(who=MASON, at="crate", side="front", does="chooses the next block")])


NAMES = dict(Trader="The stone-seller's tent", Mason="The mason's tent", Buyer="The Thorn buyer's lodging", Burner="The lime-burner's tent", Fire="The cook fire",
             Shed="The loading shed", Bench="The mason's bench", Jetty="The jetty", Lane="The lane of piles")
MAKE = dict(**{n: functools.partial(tent, n) for n in TENTS}, Fire=fire, Shed=shed, Bench=bench, Jetty=jetty, Lane=lane)


def spots(made):
    """What the quests and the people need, each where somebody can stand: (id, kind, x, y, z, the way it faces with the clock from north, what for)."""
    X, Y = plan.JX, plan.JY
    S, N, E, W = math.pi, 0., math.pi/2, -math.pi/2
    g = lambda x, y: (x, y, h(x, y))
    sx, sy, _a, sz = SEAT["the loading shed"]
    kx, ky, _a, _z = SEAT["the lime kiln"]
    bx, by, ba, bz = SEAT["the mason's bench"]
    top = at(GIANT, *giant.VIEW)
    f = lambda n, i: next(t["pose"] for t in json.loads((D/"outdoors"/n/"furnish.json").read_text())["things"] if t["id"] == i)
    mat, chest = f("Shed", "mat"), f("Shed", "chest")
    fig = lambda u, v, z: at(GIANT, u, v, z)
    return [
        ("arrive.road", "stand", *g(-103., 14.), 1.80, "the road from the north-west, where the giant is first seen whole"),
        ("arrive.jetty", "stand", X+2.6, Y, DECK, E, "the jetty's shore end, clear for 2 metres round: main quest 7, the arrival on the jetty"),
        ("jetty.end", "marker", X+34.0, Y+.35, DECK, E, "the outer end of the jetty, clear for 2 metres round: main quest 7's marker"),
        ("diver.cords", "stand", X+31.5, Y-1.35, DECK, W, "Tsatva-Ru stands here by the cords, facing the shore, day and night while main quest 7 runs"),
        ("diver.cords.sit", "sit", X+31.85, Y+1.85, DECK+.44, S, "the bench across from the cords: a second place, to sit"),
        ("cords", "thing", X+34.3, Y-2.12, DECK+1.36, S, "the rail, 3.4 metres long, hung with knotted cords for sailors lost at sea"),
        ("buyer.jetty", "stand", X+18.4, Y-.9, DECK, W, "half way along the jetty, by the water steps: a buyer takes a cargo"),
        ("keeper.shed", "stand", sx-.5, sy-.9, sz+.08, S, "the keeper Oleeta stands here"),
        ("keeper.mat", "bed", *mat[:2], sz+.08, -mat[3], "the keeper's mat"),
        ("keeper.chest", "container", *chest[:2], sz+.08, -chest[3], "the keeper's chest"),
        ("berth.a", "berth", X+15, Y-HALF_BOAT, 0., E, "a boat lies here along the south side: 7 metres of clear water, two mooring posts"),
        ("berth.b", "berth", X+15, Y+HALF_BOAT, 0., E, "a boat lies here along the north side: 7 metres of clear water, two mooring posts"),
        ("steps.water", "swim", X+17.6, Y-3.2, -.4, W, "a swimmer climbs out here, up the water steps"),
        ("smugglers.chest", "container", X+(HOLLOW[0]+HOLLOW[1])/2, Y-HALF+.85, HOLLOW[2], S, "the locked chest in the hollow of the jetty's south side"),
        ("work.stone-seller", "stand", *made["Trader"]["S"](-.6, -1.6), made["Trader"]["z0"], S-plan.tents()["Trader"][2], "the stone-seller behind her counter"),
        ("work.mason", "stand", *made["Bench"]["S"](0, -1.35), made["Bench"]["z0"], -ba, "the mason at his bench"),
        ("work.lime-burner", "stand", *g(kx, ky-4.3), N, "the lime-burner before the kiln's mouth"),
        ("work.boatman", "stand", X+12.2, Y-1.5, DECK, E, "the boatman at the head of the water steps"),
        ("work.buyer", "stand", *made["Buyer"]["S"](1.7, -1.5), made["Buyer"]["z0"], S-plan.tents()["Buyer"][2], "the Thorn buyer behind the table"),
        ("lookout", "stand", *fig(-1.6, 8.6, giant.LAP), -GIANT[2], "the lookout at the edge of the giant's lap"),
        ("neck.view", "stand", *top, -GIANT[2], "the open neck: the view over the bight"),
        ("neck.find", "thing", *fig(*giant.SHELF), S-GIANT[2], "the hidden shelf in the neck: a small find"),
        ("seat.lid", "door", *fig(*giant.LID), -GIANT[2], "the lid of the shaft, the dry way out of the drowned hall"),
    ]


HALF_BOAT = 2.5+1.3


def one_way(n):
    """A space shut on every side but its front (a tent, the awning in the hand, the giant's mouth) is come into and left by that front:
    whoever places its furniture walks no way through it, or the counter and the shelf that stand across the back are left out."""
    return dict(one_way_in=True) if n in TENTS or n == "HeadHall" else {}


def mouth():
    """The room in the giant's head as a space beside the yards: it stands in the open air, so it is furnished with them, from its own room.json."""
    r = json.loads((D/"rooms"/"HeadHall"/"room.json").read_text())
    x0, y0, z0 = r["world"]
    w = lambda p, up=0.: [round(x0+p[0]*U, 1), round(y0+p[1]*U, 1), round(z0+(p[2]+up)*U, 1)]
    lo, hi = r["zones"][0]["lo"], r["zones"][0]["hi"]
    at, mid = w(r["arrival"]), w(r["checks"]["middle"])
    eye, aim = r["views"]["in"][:2]
    return dict(id="HeadHall", name=r["title"], use="home", **{"for": r["about"]}, holder=r["operator"], ground=round(z0, 1),
                outline=[w([*p, 0])[:2] for p in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))],
                ways_in=[dict(at=at, **{"from": "the giant's tongue"}, main=True)], ways=[dict(line=[at, mid], wide=1., **{"for": "people"})],
                pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[], views=[dict(eye=w(eye), target=w(aim))], **one_way("HeadHall"))


def main(want):
    made = {n: f() for n, f in MAKE.items() if not want or n in want}
    spaces, old = [], {s["id"]: s for s in json.loads((D/"spaces.json").read_text())["spaces"]}
    w = lambda p, z: plan.world(float(p[0]), float(p[1]), float(z))
    for n in MAKE:
        if n not in made:
            spaces.append(old[n])
            continue
        q = made[n]
        z0, zn = q["z0"], q["zone"]
        ways = [w(q["step"], q["step"][2]), w(q["arrival"][:2], z0)]
        mid = w(q["look"], z0)
        spaces.append(dict(id=n, name=NAMES[n], use="yard", **{"for": q["about"]}, holder=q["of"], ground=round(z0*U, 1),
                           outline=[w(p, 0)[:2] for p in ((zn["lo"][0], zn["lo"][1]), (zn["hi"][0], zn["lo"][1]), (zn["hi"][0], zn["hi"][1]), (zn["lo"][0], zn["hi"][1]))],
                           ways_in=[dict(at=ways[1], **{"from": "the shore"}, main=True)], ways=[dict(line=[ways[1], mid], wide=1.2, **{"for": "people"})],
                           pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[], views=[dict(eye=[*ways[0][:2], ways[0][2]+115], target=[*mid[:2], mid[2]+60])],
                           **one_way(n)))
        f = D/"outdoors"/n
        f.mkdir(parents=True, exist_ok=True)
        room = dict(shell=n, title=NAMES[n], outdoors=True, world=[ANCHOR[0], ANCHOR[1], round(z0*U, 1)], turn=0, operator=q["of"], arrival=q["arrival"],
                    doors=[dict(slot="the shore", kind="way in", position=q["arrival"], arrival=q["arrival"])], checks={}, views={}, lights=[], fires=q["fires"], reserves=q["reserves"], zones=[zn],
                    uses=[], serves=[], walls=[], people=q["people"], built=dict(by="Argonian"))
        (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
        check.write_solids(f/"solids.json", q["solids"])
        (f/"furnish.json").write_text(json.dumps(dict(room=n, kind=q["kind"], about=q["about"], things=q["things"], left_free=[dict(id="open", at="zone:A", why=q["free"])]), indent=1)+"\n")
        print("==", n)
        check.main([str(f), "--plan", str(D/"maps"/f"{n}.png")])
    if (D/"rooms"/"HeadHall"/"room.json").exists():
        spaces.append(mouth())
    (D/"spaces.json").write_text(json.dumps(dict(spaces=spaces), indent=1)+"\n")
    if want:
        return
    z = np.array(G["z"], float)
    gx, gy = G["x0"]+G["step"]*np.arange(z.shape[1]), G["y0"]+G["step"]*np.arange(z.shape[0])
    for n, wide in (("Fire", 5.6), ("Shed", 5.9), ("Bench", 5.0), ("Lane", 4.4)):       # the ground made level under them
        px, py = (SEAT["the landing's cook fire"] if n == "Fire" else SEAT["the loading shed"] if n == "Shed" else SEAT["the mason's bench"] if n == "Bench" else plan.LANE)[:2]
        k = np.clip((wide-np.hypot(gx[None]-px, gy[:, None]-py))/(.4*wide), 0, 1)
        k = .5-.5*np.cos(math.pi*k)
        z = z*(1-k)+(made[n]["z0"]-.02)*k
    np.savez_compressed(D/"LAND.npz", x=ANCHOR[0]+U*gx, y=ANCHOR[1]+U*gy, z=U*z)
    (D/"spots.json").write_text(json.dumps([dict(id=i, need="ysan", kind=k, at=w((x, y), z), turn=round(math.remainder(a, math.tau), 4), metres=[round(float(v), 3) for v in (x, y, z)], **{"for": t}) for i, k, x, y, z, a, t in spots(made)], indent=1)+"\n")


if __name__ == "__main__":
    main(sys.argv[1:])
