"""What each people puts in its rooms: groups the next builder calls, so that a hundred rooms are furnished from them and no two are alike.

    sets.dress(h, 'guard', 'arms', share=.7)            # a named part of a Halls, along its free bays of wall, in the way of one of SETS

Each entry is one bay of wall: a made piece, what lies on it, and why. A bay with a lamp, a door, a niche or something standing before it is passed over. The seed is the room's name.
furnish.json beside this file says the same for a reader: rooms by kind, their pieces, loose things, colours, amounts and habits.
"""
import math

import numpy as np

import bays
import works_ay as W
from stock import TRIM, WHITE

BONES, SILVER, GOLD, GARNET, AMETHYST, SAPPHIRE, MOON = "Skyrim.esm:034CDD", "Skyrim.esm:05ACE3", "Skyrim.esm:05AD9E", "Skyrim.esm:063B45", "Skyrim.esm:063B46", "Skyrim.esm:063B44", "Skyrim.esm:05AD9F"
LINEN, CUP, TORCH, DAGGER, STRAPS, BOOK, NOTE, CANDLE = "Skyrim.esm:034CD6", "Skyrim.esm:0319E3", "Skyrim.esm:01D4EC", "Skyrim.esm:01397E", "Skyrim.esm:0800E4", "Skyrim.esm:01ACB9", "Skyrim.esm:033761", "Skyrim.esm:0B9BE0"
BOWL, DISH, BEAKER, RESIN, CLAY, CHISEL, BONE = "ArgonianLakeHouse.esl:00000C", "ArgonianLakeHouse.esl:000009", "ArgonianLakeHouse.esl:00000B", "King of the Murkmire.esp:080CB0", "HearthFires.esm:003043", "Journey to Baan Malur.esp:04EF1F", "Skyrim.esm:03ADA4"


def urn(seed=0, broken=False):
    """A white jar as high as a hip, its belly cut with wells; it stands on the floor, whole or with its shoulder gone."""
    from lite.mesh import Mesh
    m = Mesh()
    p = [(.17, 0, "plain"), (.21, .05, "plain"), (.16, .12, "mould"), (.33, .42, "wells"), (.35, .62, "wells")]
    if not broken:
        p += [(.20, .84, "mould"), (.15, .92, "mould"), (.21, 1.0, "plain"), (.17, 1.0, "plain"), (.11, .9, "plain")]
        bays.spun(m, (0, 0, 0), p, 12)
    else:
        g = bays.rng(f"urn{seed}")
        bays.spun(m, (0, 0, 0), p, 12)
        A = np.linspace(0, math.tau, 13)
        lo = np.stack([.35*np.cos(A), .35*np.sin(A), 0*A+.62], -1)
        hi = lo*(.93, .93, 1)+np.column_stack((0*A, 0*A, np.r_[(q := g.uniform(.0, .22, 12)), q[:1]]))
        for a, b, s in ((lo, hi, 1), (lo, hi, -1)):
            for i in range(12):
                bays.toward(m, TRIM, [a[i], a[i+1], b[i+1], b[i]], a[i]*(3*s if s > 0 else 0)+(0, 0, .7 if s < 0 else 0), .9 if s > 0 else .5)
        for i in range(4):
            bays.block(m, (g.uniform(-.5, .5), g.uniform(.35, .6), 0), g, .15)
    m.solid((0, 0, .5 if not broken else .33), (.6, .6, 1. if not broken else .66))
    return m


def bearer():
    """A veiled figure of white stone, taller than a man, that holds a crystal in its lap: every hall had its bearers, and none was given a face."""
    from lite.mesh import Mesh
    m = Mesh()
    W.slab(m, TRIM, -.52, -.45, .52, .5, 0, .34, .03, row=bays.band("wells"))
    n, rows = 18, []
    A = np.linspace(0, math.tau, n+1)
    for z, r, f, b in ((.34, .44, .05, 0.), (.8, .37, .05, 0.), (1.25, .31, .035, .0), (1.6, .34, .02, .0), (1.86, .36, .012, .02), (2.02, .24, .01, .05), (2.16, .155, .0, .09), (2.32, .165, .0, .12), (2.46, .13, .0, .12), (2.54, .02, .0, .11)):
        q = r*(1+f/r*np.sin(A*7+z*1.2))
        rows.append(np.stack([q*np.cos(A), q*np.sin(A)*.74+b, 0*A+z], -1))
    P = np.array(rows)
    m.grid(WHITE, P, np.stack(np.broadcast_arrays((A/math.tau*.55)[None], (P[:, 0, 2]/4)[:, None]), -1), np.interp(P[..., 2], [.3, 1.2], [.8, 1.05]).clip(0, 1), True)
    if (m.parts[WHITE][-1][3][..., :2]*m.parts[WHITE][-1][0][..., :2]).mean() < 0:
        r = m.parts[WHITE].pop()
        m._put(WHITE, *[u[:, ::-1] for u in r[:3]], -r[3][:, ::-1])
    for q in (-1, 1):                                        # the arms, under the same cloth
        W.sweep(m, WHITE, [(q*.33, .02, 1.78), (q*.40, .16, 1.42), (q*.20, .34, 1.22), (q*.03, .37, 1.20)], np.array([(.085*math.cos(a), .085*math.sin(a)) for a in np.linspace(0, math.tau, 8)[:-1]]), up=(0, 1, .2), smooth=True)
    W.crystal(m, (0, .40, 1.18), .36, .07, seed=4)
    m.solid((0, 0, .17), (1.04, .95, .34)), m.solid((0, .04, 1.4), (.72, .56, 2.2))
    return m


def bowl_stand():
    """A shallow white dish on a stem, for oil or for hands: waist high."""
    from lite.mesh import Mesh
    m = Mesh()
    bays.spun(m, (0, 0, 0), [(.22, 0, "plain"), (.20, .07, "mould"), (.08, .16, "mould"), (.07, .62, "flutes"), (.13, .70, "mould"), (.40, .86, "wells"), (.42, .90, "plain"), (.37, .90, "plain"), (.33, .81, "plain"), (0., .81, "plain")], 14)
    m.solid((0, 0, .43), (.42, .42, .86))
    return m


def fallen_press():
    """A press that has come down on its face: its back, two boards and what is left of a side."""
    from lite.mesh import Mesh
    m, g = Mesh(), bays.rng("press")
    W.slab(m, WHITE, -.9, .25, .9, 1.35, 0, .16, .03, .95)
    W.slab(m, TRIM, -.95, 1.2, .55, 1.5, .02, .30, .03, row=bays.band("script"))
    for i in range(6):
        bays.block(m, (g.uniform(-1., 1.), g.uniform(.2, 1.7), 0), g, g.uniform(.18, .4))
    m.solid((0, .8, .09), (1.8, 1.1, .18))
    return m


# word: (key, maker, how far its middle stands from the wall, role, top (wide, deep, height) or None, size, what was tried)
PIECES = dict(
    press=("AyCabinet", W.cabinet, .14, "store", (1.5, .4, .62), (1.8, .55, 2.1), "held shelves are timber"),
    bench=("AyBench", W.bench, .42, "seat", (1.3, .36, .44), (1.6, .46, .44), "held benches are timber"),
    seat=("AyBench", W.bench, .42, "seat", None, (1.6, .46, .44), "held benches are timber"),
    table=("AyTable2", W.table, .66, "table", (1.8, .74, .86), (2., .9, .86), "stone tables of the game are Nordic"),
    urn=("AyUrn", urn, .52, "store", None, (.7, .7, 1.), "held ayleid jar: a record only, brown and rough"),
    shard=("AyUrnBroken", lambda: urn(1, True), .52, "store", None, (.7, .7, .8), "held ayleid jar: a record only, brown and rough"),
    bearer=("AyBearer", bearer, .66, "dressing", None, (1.04, .95, 2.54), "held statues are of the Nine or of Nords"),
    bowl=("AyBowlStand", bowl_stand, .56, "dressing", (.44, .44, .81), (.84, .84, .9), "held braziers are Nordic iron"),
    plinth=("AyPlinthPlain", lambda: W.plinth(.7, .95), .56, "table", (.6, .6, .95), (.86, .86, .95), "held pedestals are Nordic"),
    lamp=("AyWelkStand", W.lamp_stand, .50, "light", None, (.5, .5, 1.85), "held chandeliers hang from 6 m"),
    chest=("AyCoffer", W.coffer, .50, "container", None, (1.2, .7, .75), "held ayleid reliquary: a record only"),
    wreck=("AyPressFallen", fallen_press, .5, "dressing", None, (2., 1.6, .4), "nothing held is broken white stone"))

# set: [(piece, [what may lie on it], the goods' kind, why)]
SETS = dict(
    arms=[("press", [MOON, STRAPS, DAGGER, CUP], "tools", "a rack of the lord's guard, half emptied by whoever came first"), ("seat", [], "", "a guard's seat, worn hollow"), ("urn", [], "", "lamp oil once"), ("bearer", [], "", "one of the hall's bearers"), ("bench", [CUP, STRAPS], "household", "somebody rested here and left in a hurry"), ("wreck", [], "", "a press thrown down for what was in it")],
    shrine=[("bearer", [], "", "one of the hall's bearers: it has no face, as none of them has"), ("bowl", [GARNET, SILVER, BONES], "offerings", "what was given, and nobody has dared to take"), ("plinth", [AMETHYST, CANDLE, BOWL], "offerings", "an offering for the Ten Ancestors"), ("urn", [], "", "water for the hands"), ("lamp", [], "", "a crystal kept for this wall")],
    tomb=[("urn", [], "", "his household's ashes"), ("shard", [], "", "broken for its ring"), ("chest", [], "", "grave goods"), ("bowl", [GOLD, GARNET, BONES], "offerings", "gold for the road down"), ("bearer", [], "", "it was set to watch him"), ("plinth", [SILVER, BONE], "offerings", "what he was proudest of")],
    bath=[("bench", [LINEN, RESIN], "household", "a bather's place"), ("bowl", [RESIN, BOWL], "household", "scented resin for the water"), ("urn", [], "", "oil"), ("shard", [], "", "the flood knocked it over"), ("press", [LINEN, BEAKER, RESIN, BOWL], "household", "towels, oils and combs"), ("seat", [], "", "to lie down hot from the water")],
    work=[("press", [CHISEL, SILVER, GARNET, BEAKER], "tools", "tools and what they were used on"), ("table", [CHISEL, BONES, BEAKER, NOTE], "tools", "a second bench, for the fine work"), ("urn", [], "", "ground bone"), ("plinth", [BONE, CHISEL], "tools", "a piece begun and left"), ("shard", [], "", "plaster gone hard in it")],
    books=[("press", [BOOK, NOTE, CANDLE], "papers", "the few that were shelved by hand"), ("bench", [BOOK, NOTE], "papers", "a reader's place, the book still open"), ("table", [BOOK, NOTE, CANDLE, CUP], "papers", "a copyist's table"), ("lamp", [], "", "a reading crystal"), ("wreck", [], "", "a press that its own books pushed over")],
    camp=[("bench", [CUP, TORCH, DISH], "household", "looters eat here"), ("shard", [], "", "used as a bucket, then not"), ("plinth", [CANDLE, SILVER, GARNET], "household", "what they mean to sell"), ("wreck", [], "", "searched")])


def dress(h, zone, what, share=.6, owner="free", lock=0, most=99):
    """Furnishes the free wall bays of a named part of a Halls. Returns how many it used."""
    z = next(q for q in h.zones if q["zone"] == zone)
    g = bays.rng(f"{h.name}{zone}{what}")
    bag, used = list(SETS[what]), 0
    order = list(g.permutation(len(bag)))
    for x, y, zz, turn, kind in h.bays:
        if not (z["lo"][0]-.2 < x < z["hi"][0]+.2 and z["lo"][1]-.2 < y < z["hi"][1]+.2 and abs(zz-z["lo"][2]) < .1) or kind not in ("plain", "arch", "raw", "begun"):
            continue
        nx, ny = -math.sin(turn), math.cos(turn)
        if any(math.hypot(x+nx*.5-t["at"][0], y+ny*.5-t["at"][1]) < .9+max(t["size"][:2])/2 for t in h.things) or any(math.hypot(x+nx*.4-q["at"][0], y+ny*.4-q["at"][1]) < .8 and q["at"][2]-zz < 2.4 for q in h.lights if "lamp" in q["fixture"]) or any(math.hypot(x+nx-a, y+ny-b) < 1.3 for k, a, b, *_ in h.refs if "Rubble" in k or "Drums" in k or "Leaf" in k):
            continue
        if any(math.hypot(x-e[0], y-e[1]) < 2.2 for e in h.ways):
            continue
        if used >= most or g.random() > share:
            continue
        word, items, goods, why = bag[order[used % len(bag)]]
        key, make, out, role, top, size, tried = PIECES[word]
        if word == "press" and kind == "arch":
            out += .02
        side = g.uniform(-.25, .25)
        # Leave the pier and the approach to a neighbouring bay clear.
        if word in ("seat", "bench"):
            out = max(out, .56)
        along = [(a["at"][0]-x)*ny-(a["at"][1]-y)*nx for a in h.things
                 if math.dist(a["at"], [x, y, zz]) < 2.1]
        if along:
            side = -.63 if min(along, key=abs) > 0 else .63
        px, py = x+nx*out+ny*side, y+ny*out-nx*side
        id = f"{zone.replace(' ', '-')}-{word}-{used}"
        h.thing(id, key, make, px, py, zz, turn, role=role, top=top, size=size, why=why, tried=tried, owner=owner, lock=lock)
        if items:
            k = max(1, len(items)-int(g.integers(0, 2)))
            h.goods(id, [items[i] for i in g.permutation(len(items))[:k]], why, goods, ("few", "some")[int(g.integers(2))], owner)
        if word == "lamp":
            h.light((px+nx*.1, py+ny*.1, zz+1.75), watts=130, radius=7, why="a crystal in its cup")
        used += 1
    return used
