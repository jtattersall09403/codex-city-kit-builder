"""What each people puts in its rooms: groups the next builder calls, so that a hundred rooms are furnished from them and no two are alike.

    sets.dress(h, 'guard', 'arms', share=.7)            # a named part of a Halls, along its free bays of wall, in the way of one of SETS

Each entry is one bay of wall: a made piece, what lies on it, and why. A bay with a lamp, a door, a niche or something standing before it is passed over. The seed is the room's name.
furnish.json beside this file says the same for a reader: rooms by kind, their pieces, loose things, colours, amounts and habits.
"""
import math
import json
from pathlib import Path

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
        from bloom_ay import bead, folio
        from stock import BRONZE
        # Extend the neck into a hollow, return the clay to a closed heel.
        p += [(.174,.831,"plain"),(.32,.608,"plain"),(.294,.431,"plain"),
              (.128,.143,"plain"),(.003,.143,"plain")]
        bays.spun(m, (0, 0, 0), p, 28)
        for j in range(12):
            a=j*math.tau/12
            v=np.array([math.cos(a),math.sin(a),0])
            folio(m,v*.156+(0,0,.111),v*.339+(0,0,.596),v,
                  .087,.078,.021,WHITE,.85,n=7)
            folio(m,v*.147+(0,0,.918),v*.313+(0,0,.67),v,
                  .062,.027,.032,BRONZE.mat,1.45,n=6)
        for r,z in [(.209,.05),(.35,.616),(.176,.88),(.196,.98)]:
            a=np.linspace(0,math.tau,33)
            bead(m,np.stack((r*np.cos(a),r*np.sin(a),0*a+z),1),
                 .013,BRONZE.mat,normal=(0,0,1),tone=1.41,n=5)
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
    n, rows = 26, []
    A = np.linspace(0, math.tau, n+1)
    for z, r, f, b in ((.34, .44, .05, 0.), (.8, .37, .05, 0.), (1.25, .31, .035, .0), (1.6, .34, .02, .0), (1.86, .36, .012, .02), (2.02, .24, .01, .05), (2.16, .155, .0, .09), (2.32, .165, .0, .12), (2.46, .13, .0, .12), (2.54, .02, .0, .11)):
        q = r*(1+f/r*np.sin(A*7+z*1.2))
        rows.append(np.stack([q*np.cos(A), q*np.sin(A)*.74+b, 0*A+z], -1))
    P = np.array(rows)
    m.grid(WHITE, P, np.stack(np.broadcast_arrays((A/math.tau*.55)[None], (P[:, 0, 2]/4)[:, None]), -1), np.interp(P[..., 2], [.3, 1.2], [.8, 1.05]).clip(0, 1), True)
    if (m.parts[WHITE][-1][3][..., :2]*m.parts[WHITE][-1][0][..., :2]).mean() < 0:
        r = m.parts[WHITE].pop()
        m._put(WHITE, *[u[:, ::-1] for u in r[:3]], -r[3][:, ::-1])
    m.poly(WHITE,P[-1,:-1])
    # Refit the witnesses' carved fingers and bound wrists to the smaller
    # stone. A flared sleeve falls from each shoulder to meet the elbow.
    from bloom_ay import witness_hands
    m.add(witness_hands(), (0,0,-1.59), scale=(.935,.835,1.))
    angle = np.arange(14)*math.tau/14
    ring = np.column_stack((np.cos(angle),np.sin(angle)))
    for q in (-1,1):
        path = np.array([(.211,.033,1.913),(.303,.044,1.83),(.336,.071,1.70),
                         (.346,.093,1.55),(.35,.131,1.31),(.342,.165,1.18),
                         (.329,.184,1.116),(.31,.205,1.106)])*[q,1,1]
        W.sweep(m, WHITE, path, ring*.1, up=(0,1,0), smooth=True,
                scale=[.83,1.21,1.19,1.07,1.03,1.16,1.07,.63],
                col=[.91,1.,.98,.96,.87,.96,.84,.62],caps=(False,True))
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

CATALOGUE = json.loads(Path(__file__).with_name("furnish.json").read_text())
SETS = {name: [(piece["piece"], piece["items"], piece["goods"], piece["why"]) for piece in group]
        for name, group in CATALOGUE["groups"].items()}


def furnish(h, zone, use, **options):
    """Pick the Barsaebic group and its default share by the intended use."""
    profile = CATALOGUE["people"]["barsaebic"]["rooms"][use]
    options.setdefault("share", profile["share"])
    return dress(h, zone, profile["group"], **options)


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


def reading(prefix="", zone="reading floor", light=(.80,.93,1.)):
    """One empty board among the press of ruined books, just above a hand's reach from the floor."""
    from halls import Place
    P = Place(zone)
    z = 0.
    P.zones.append(dict(zone=zone, lo=[-3.5, .3, z], hi=[3.5, 7.15, z+3.]))
    P.thing(prefix+"dry-board", "AyTomePress", lambda: W.bookcase(seed=9, clear=(2,)),
            0., 7., z, math.pi, role="store", top=(1.46, .4, 1.096), size=(1.9, .57, 2.7),
            why="the three volumes the damp cannot reach", tried="the held stone press lacks the carved crown")
    P.goods(prefix+"dry-board", ["Skyrim.esm:109112", "Skyrim.esm:02F839", "Skyrim.esm:0FF7D1"], "Transmute Mineral Ore, Twin Secrets and Clairvoyance", "papers", "some")
    for word, x, y, turn, why in (
        ("table", .65, 3.45, .18, "a dry surface in reach of the last crystal"),
        ("seat", .84, 2.35, math.pi+.18, "a reader can look down the hill for the boat"),
        ("lamp", -2.45, 3.9, 0., "one reading light survives")):
        key, make, _, role, top, size, tried = PIECES[word]
        P.thing(prefix+"reading-"+word, key, make, x, y, z, turn, role=role, top=top,
                size=size, why=why, tried=tried)
    P.light((-2.45, 3.9, z+1.76), colour=light, id=prefix+"reading-crystal", watts=145, radius=6, why="the crystal in the reading cup")
    P.goods(prefix+"reading-table", [BOOK, NOTE, "Skyrim.esm:04C3C6"],
            "a scholar of Stormhold left a copy in progress and a pot of ink", "papers", "some")
    return P


def _orma(piece):
    def build():
        import senses_ay
        return getattr(senses_ay, piece)()
    return build


# Unlike a straight wall bay, an acoustic recess fixes the position of the
# furnishing. Its origin is the centre of its footprint, +Y to the visitor.
for _part, _role, _top, _size, _tried in (
    ("bench", "seat", None, (2.35,.91,.70), "held wooden benches have a straight back"),
    ("bars", "dressing", None, (1.94,.68,2.12), "no held instrument has graded stone bars"),
    ("low_table", "table", (1.28,.59,.58), (1.64,.95,.58), "held stone tables stand too high for the sleeping shelves"),
    ("niche", "store", (.96,.47,.88), (1.18,.60,.88), "held cupboards hide the articles behind doors"),
    ("bed", "dressing", None, (2.06,.89,.32), "the held cots have legs and bedding"),
    ("feel", "dressing", None, (.58,.52,.78), "held pots lack the finger ridges"),
    ("chest", "container", None, (1.3,.81,.82), "held chests lack the Conclave iron ribs"),
):
    PIECES["orma_"+_part] = ("AyOrma"+_part.title().replace("_",""), _orma(_part),
                             _size[1]/2, _role, _top, _size, _tried)


def furnish_orma(h, name, purpose, x, y, z, yaw=0., *, empty=False, owner="free"):
    """Fit one station at a surveyed position. Leave a clear approach on +Y."""
    group = CATALOGUE["people"]["orma"]["rooms"][purpose]["group"]
    word, items, goods, why = SETS[group][0]
    key, make, _, role, top, size, tried = PIECES[word]
    h.thing(name, key, make, x, y, z, yaw, role=role, top=top if items and not empty else None,
            size=size, why=why, tried=tried, owner=owner)
    if items and not empty:
        h.goods(name, items, why, goods, "few", owner)
    return h


def warden(P, x, y, z, *, separation=2.35, prefix=""):
    """A bank at the ford. Face across the bars to the east and sit north of them."""
    import gemin_ay as G
    P.thing(prefix+"chimes","AyRingingStones",W.ringing_stones,x,y,z,-math.pi/2,
            role="dressing",size=(2.2,.98,.78),why="The warden can signal whoever went below.",
            tried="The Orma cut these bars to sound different notes.")
    P.thing(prefix+"rest","AyGeminRest",lambda: G.roundstone(7,.91,.53,.44,True),x+.03,y+separation,z,math.pi/2,
            role="seat",size=(1.82,1.06,.44),top=(1.06,.54,.44),
            why="A dry place beside the crossing for the warden to rest.",
            tried="The seat is the same stone as the path, above the high water mark.")
    P.goods(prefix+"rest",[CUP,NOTE],"Water and the names of those still below.","household","few")
    return P
