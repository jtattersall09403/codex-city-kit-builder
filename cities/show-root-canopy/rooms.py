"""The insides of the show scenes: each built, furnished, lit and written down in one function, which `order.json` names."""
import json
import math

import numpy as np

import place
from place import D, HELD, PRE, Place, check, held, rid, rk  # noqa: F401
import cell
import cords
import decks
import dress
import fungus
import gills
import grown_furniture as gf
import hang
import hung
import lamp as lamp_
import lodge
import road
import roots
import sap
import trade
import trunk
from lite import cover, drape, mesh
import village
import caps as caps_

S, E8 = math.pi/2, rk.EIGHTH
I3 = np.eye(3)


def side(k, a):
    """A wall of an eight-sided room: the middle of its foot, the way it looks."""
    t = k*E8
    n = np.array([math.cos(t), math.sin(t)])
    return np.array([*(n*a), 0.]), -n


class Room:
    def __init__(s, name, title, kind, whose, line, scene):
        s.name, s.title, s.kind, s.whose, s.line, s.scene = name, title, kind, whose, line, scene
        s.P, s.big, s.refs, s.sol, s.res, s.fires, s.lights, s.held, s.zones, s.checks, s.views, s.routes, s.uses, s.things, s.free, s.doors, s.serves, s.people = {}, {}, [], [], [], [], [], [], [], {}, {}, {}, [], [], [], [], [], []
        s.gives, s.deco, s.fixed = [], {}, {}

    def add(s, key, m, at=(0, 0, 0), yaw=0., what="", big=True):
        s.P[key] = m
        s.big[key] = big
        s.refs.append((key, *map(float, at), float(yaw), what or key))
        return s

    def put(s, key, at, yaw=0., what=""):
        s.refs.append((key, *map(float, at), float(yaw), what or key))

    def zone(s, z, x0, y0, x1, y1, h=2.9, area=None):
        s.zones.append(dict(zone=chr(65+len(s.zones)), lo=[x0, y0, z], hi=[x1, y1, z+h], floor=round(area or (x1-x0)*(y1-y0), 1), headroom=min(h, 2.6)))
        return f"zone:{s.zones[-1]['zone']}"

    def spot(s, i, x, y, z, look, w=.7, d=.6, h=1.2, role="store"):
        """A place on the floor kept for one thing. look: the angle it faces."""
        s.res.append(dict(id=i, role=role, position=[round(float(x), 3), round(float(y), 3), round(float(z), 3), round(look-S, 4)], extent=[w, d, h], built=False))
        return i

    def by(s, i, k, a, u, z=0., w=.7, d=.6, h=1.2, off=.06):
        """A spot at side k of an eight-sided room, u metres along it from its middle (to the left of who looks at it when u > 0)."""
        n = np.array([math.cos(k*E8), math.sin(k*E8)])
        p = n*(a-off-d/2)+np.array([-n[1], n[0]])*u
        return s.spot(i, *p, z, k*E8+math.pi, w, d, h)

    def lamp(s, i, at, light=True, why=None):
        """One of the lane's lamps on its hook at `at`."""
        s.put("Lamp", at, 0, "a lamp of hide")
        s.fires.append(dict(id=i, kind="lantern", at=[round(float(at[0]), 3), round(float(at[1]), 3), round(float(at[2])-.62, 3)], light_at=[round(float(at[0]), 3), round(float(at[1]), 3), round(float(at[2])-1.04, 3)], width=.1, light=light, shadow=False, fixture=PRE+"Lamp", **({"why": why} if why else {})))

    def glow(s, i, at, radius, colour, strength, why, kind="glow"):
        s.lights.append(dict(id=i, kind=kind, at=[round(float(v), 3) for v in at], radius=radius, colour=colour, strength=strength, shadow=False, why=why))

    def door(s, slot, at, turn, arrival, leaf, what, w=1.3, h=2.2):
        s.doors.append(dict(id=f"show-root-canopy/{s.name}/door", slot=s.name, kind="entry", leaves=int(leaf), key=PRE+"Leaf" if leaf else None, leaf=leaf, partner=f"show-root-canopy/{s.name}", position=[round(float(v), 3) for v in (*at, turn)], arrival=[round(float(v), 3) for v in arrival], clear=[w, h], what=what))
        s.arrival = s.doors[-1]["arrival"]

    def dress(s, *rows):
        for r in rows:
            s.things += r
        return s

    def stand(s, i, form, want, at, yaw=0., why=""):
        s.held.append(dict(id=i, form=form, want=want, at=[round(float(v), 3) for v in at], turn=round(yaw, 4), why=why))

    def write(s, solid_=True):
        f = D/"rooms"/s.name
        f.mkdir(parents=True, exist_ok=True)
        s.refs += [(k, 0., 0., 0., 0., "what stands and hangs there, built with the room") for k in s.deco if k not in s.P]          # fittings are a model of their own: the shell can be taken without them
        T = []
        for k, x, y, z, a, _ in s.refs:
            m = s.P.get(k)
            if m is not None:
                c, q = math.cos(a), math.sin(a)
                T += [p[0].reshape(-1, 3) @ np.array([[c, -q, 0], [q, c, 0], [0, 0, 1.]]).T+(x, y, z) for k_, rows in m.parts.items() if k_ not in (rk.MOSS, rk.LEAF) for p in rows]
        T = np.concatenate(T).reshape(-1, 3, 3)
        lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
        if getattr(s, "caps", None) is not None:          # beds of caps are a model of their own: a kit's next hall takes the hall without them
            s.add("HallCaps", s.caps, s.refs[1][1:4], 0, "the lamp caps that have spread")
        s.refs += place.hung(s.P, s.refs, s.deco.values())
        room = dict(shell=s.name, slot=f"show-root-canopy/{s.name}", title=s.title, about=s.line, scene=s.scene, turn=0, operator=s.whose, built={"by": "Saxhleel", "for": s.line, "holder": s.whose, "sleeps": sum(t["role"] == "bed" for t in s.things)}, gives=s.gives,
                    arrival=s.arrival, doors=s.doors, bounds=dict(lo=lo.round(3).tolist(), hi=hi.round(3).tolist()), headroom=min(z["headroom"] for z in s.zones), zones=s.zones, checks=s.checks, routes=s.routes, views=s.views, uses=s.uses, serves=s.serves, reserves=s.res,
                    fires=s.fires, lights=s.lights, plants=[], people=s.people, walls=[], held=s.held, ambient=dict(up=[.12, .10, .07], down=[.07, .06, .04], sides=[.10, .08, .055]),
                    refs=[dict(id=rid(s.name, i, k), key=PRE+k, mesh=PRE+k, type="STAT", slot=None, position=[round(v, 4) for v in (x, y, z)], yaw=round(a, 5), section=f"show-root-canopy/{s.name}", pos=[round(v, 4) for v in (x, y, z)], turn=round(a, 5), scale=1, what=w) for i, (k, x, y, z, a, w) in enumerate(s.refs)])
        (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
        check.write_solids(f/"solids.json", s.sol)
        np.save(f/"shell.npy", T.astype("f4"))
        for k, m in s.deco.items():          # hung dressing joins its shell once the check has the bare wall
            if k in s.P:
                s.P[k].add(m)
            else:
                s.add(k, m), s.refs.pop()
        (f/"furnish.json").write_text(json.dumps(dict(room=s.name, kind=s.kind, whose=s.whose, about=s.line, things=s.things, left_free=s.free, **({"fixed": s.fixed} if s.fixed else {})), indent=1)+"\n")
        return s


def axis_box(c, size, yaw=0.):
    q, w = math.cos(yaw), math.sin(yaw)
    return (list(map(float, c)), list(map(float, size)), np.array([[q, -w, 0], [w, q, 0], [0, 0, 1.]]))


def on_wall(b, a, z, out=.09):
    """A place on the inside of a woven ball: the angle, the height over its floor. Gives the point and the way in."""
    p = b.at(a, z+b.fz, -out)
    return p, np.array([-math.cos(a), -math.sin(a), 0.])


GUEST, FAMILY, MINDER = (.66, .67, .54), (.84, .70, .60), (.76, .70, .60)          # the withies of three households: the same outside and in


def fur(r, M, berth, along=.3, seed=1, col=(.62, .46, .32), top=.325):
    """A fur over the foot of a built berth's pallet; `along` metres from its middle."""
    x, y, z, q = berth["position"]
    hang.pelt(M, (x+along*math.cos(q), y+along*math.sin(q), z+top), q, berth["extent"][1]*.90, .98, .16, seed, col)


def throw(r, M, berth, seed=1, col=(.50, .30, .20), band=(.80, .68, .44), part=.70, top=.265):
    """A woven blanket over a built berth's pallet, turned back at its head as it was left, two bands of another dye in it."""
    x, y, z, q = berth["position"]
    long, wide = berth["extent"][0]*.94, berth["extent"][1]*.90
    c_, s_ = math.cos(q), math.sin(q)
    put = lambda u_, v_, h_: (x+long*u_*c_-v_*s_, y+long*u_*s_+v_*c_, z+top+h_)
    drape.cushion(M, put(0, 0, -.15), long*1.02, wide*1.02, .25, rk.WEAVE, q, (.74, .62, .44), seed+5, "sacking", .06, 20)          # a tick of coarse stuff stuffed with moss, closed all round
    for k_, (u_, v_, w_, h_) in enumerate(((.385, .02, .42, .20), (.27, -.05, .30, .15))[:1 if seed % 2 else 2]):          # and a bolster
        drape.cushion(M, put(u_, v_, .055), w_, wide*(.74-.12*k_), h_, rk.WEAVE, q+.06*(k_*2-1), ((.72, .58, .38), (.52, .36, .24))[k_], seed+k_, "sacking", .25, 14)
    drape.blanket(M, put(0, 0, .045), long*.97, wide*1.03, rk.WEAVE, col, .58, .20, q, seed, False, "wool", [(.16, .24, band), (.30, .33, band), (.62, .70, band)], band)


def leaf_in(r, a, w=1.26):
    r.put("Leaf", (w/2, -a-.30, 0), math.pi, "the door")


# ---- scene 1
def piece_(i, p, spot, why, user, role="store"):
    return dict(id=i, piece=p, role=role, put={"fills": spot}, user=user, why=why)


def foot(q, i):
    """The floor round a built table, for the seats at it."""
    return dict(q, id=i, role="foot", extent=[round(q["extent"][0]/.703, 3), round(q["extent"][1]/.703, 3), .78])


def trunk_house():
    a = 3.8
    r = Room("TrunkHouse", "The hunters' house in the hollow cypress", "home", "the trapper", "An old trapper, his daughter-in-law and two young hunters live on three round floors, one over another, and trade in skins and bows.", "crown-village")
    c = cell.Cell(a, 3, windows=village.WIN, stair=(7, 3), seed=2, tint=.64).build()
    M, X = c.M, c.deco
    r.deco['TrunkHouseIn'] = X
    up = np.array([0, 0, 1.])
    TS = r.deco['TrunkStrings'] = mesh.Mesh()          # what hangs from its beams
    on = lambda k, l, u, z: (lambda q: q[0]-0*up)(c.face(k, l)(u, z/3.1))
    hang.charms(TS, on(3, 0, .06, 2.45)*(.96, .96, 1), on(3, 0, .94, 2.4)*(.96, .96, 1), 9, .30, 3)
    hang.netbag(TS, (-1.55, 2.35, 2.90), .15, 3, 4, .55, .35)
    hang.netbag(TS, (1.25, 2.55, 2.90), .12, 3, 9, .45, .35)
    hang.hanks(TS, (.55, 3.05, 2.55), (2.35, 2.35, 2.55), 6, .42, 5, ("brown", "straw", "green", "red"))
    rk.wand(X, [(.4, 3.10, 2.56), (2.5, 2.28, 2.56)], .016, row="bark", sides=5, col=.7)
    n1 = np.array([*c.dirs(1)[0][:2], 0])
    t1 = np.array([-n1[1], n1[0], 0])
    F = r.deco["TrunkHouseFit"] = mesh.Mesh()
    for u, w_, h_, sd in ((.62, .82, 1.22, 2), (-.40, .70, 1.05, 3)):
        trade.stretched(r.deco.setdefault("TrunkHides", mesh.Mesh()), n1*3.60+t1*u+(0, 0, .32), -n1, w_, h_, sd, lean=-.05, col=((.74, .56, .40), (.60, .50, .42))[sd % 2], fur=3200, pegs=.5)
    trade.mat(F, (.55, -1.45, .002), .1, 1.05, 1.9, "straw", 3)
    trade.mat(F, (-1.75, -1.35, .002), .75, .95, 1.6, "brown", 5, "red")
    trade.mat(F, (0, .1, 3.202), .0, 1.1, 2.0, "straw", 8)
    FU = r.deco["TrunkFurs"] = mesh.Mesh()          # the furs: a model of their own
    hang.pelt(FU, (1.75, .55, .012), .5, 1.25, 1.7, .0, 51, (.56, .40, .27))
    hang.pelt(FU, (-.15, -.75, .012), 1.7, .95, 1.3, .0, 52, (.40, .32, .25))
    trade.mat(F, (0, .2, 6.402), .4, 1.6, 2.3, "straw", 9, "green")
    def rail(f, k, l, u0, u1, z, *a_, **kw):
        q_ = c.face(k, l)
        p0, p1 = (q_(u, (z-3.2*l*0)/3.1)[0]+q_(u, z/3.1)[1]*.03 for u in (u0, u1))
        if np.cross((0, 0, 1.), p1-p0) @ q_(.5, .5)[1] < 0:
            p0, p1 = p1, p0
        f(F, p0, p1, *a_, **kw)
    rail(trade.tools, 4, 0, .30, .78, 1.95, 5, ("knife", "knife", "adze", "chisel", "drawknife", "mallet", "knife"))
    rail(hang.pegs, 3, 0, .10, .42, 1.62, 4, 61, .40)
    rail(trade.tools, 4, 1, .12, .88, 1.70, 8)
    rail(trade.tools, 2, 1, .15, .85, 1.75, 15)
    rail(hang.pegs, 1, 2, .15, .8, 1.8, 6, 62, .42)
    for k_, u_, z_, r_, d_ in ((2, .30, 1.80, .23, "straw"), (2, .52, 2.05, .17, "brown"), (0, .62, 1.75, .22, "straw")):
        hang.tray(F, on(k_, 0, u_, z_), c.face(k_, 0)(u_, .5)[1], r_, d_)
    r.sol_more = []
    for x_, y_, r_, h_, fill in ((-2.55, 2.05, .22, .46, "none"), (3.05, -.15, .24, .60, "staves"), (2.95, .95, .20, .36, "moss")):
        trade.creel(F, (x_, y_, 0), r_, h_, fill, int(x_*10)+80)
        r.sol_more.append(axis_box((x_, y_, h_/2), (2*r_, 2*r_, h_)))
    for i_, (k_, u_, z_) in enumerate(((3, .62, 2.35), (3, .82, 2.4), (2, .75, 2.35), (2, .9, 2.3), (1, .2, 2.4))):
        p_, o_ = c.face(k_, 0)(u_, z_/3.1)
        hang.bunch(F, p_+o_*.12, kind=("HungHackle", "HungRoots", "HungBloom", "HungFrond", "HungMoss")[i_])
    hang.litter(F, (1.4, .2, .004), 1.7, 190, 66)
    hang.litter(F, (-.9, .9, .004), 2.3, 230, 67)
    n4 = np.array([*c.dirs(4)[0][:2], 0])
    trade.bow(F, [on(4, 0, .90, z_)*1.-n4*(.07+.10*math.sin((z_-.75)/1.5*math.pi)) for z_ in np.linspace(.75, 2.25, 13)], -n4, string=True)          # the old man's own bow, strung, and his arrows by it
    hang.quiver(F, on(4, 0, .99, 1.95)-n4*.10, (.05, 0, -1.), -n4)
    for i_, k_ in enumerate((2, 3, 1)):          # creepers that came in with the posts and were let live
        w_ = (k_+.5)*rk.EIGHTH
        P_ = np.array([(3.86*math.cos(w_+.03*math.sin(z_*3)), 3.86*math.sin(w_+.03*math.sin(z_*3)), z_) for z_ in np.linspace(.3, 2.95, 9)])
        rk.wand(F, P_*(.975, .975, 1), [.020, .014, .010], row="bark", sides=5, col=.7)
        hang.green(F, P_, np.full(9, .11), 46, 70+i_, .42, ("trails", "ivy", "trails"), 1.0, (.62, .78, .42), k0=0)
    hang.rolled(X, (-3.02, -1.95, .01), (-3.10, -2.02, 1.25), .10, "straw")
    hang.rolled(X, (-2.82, -2.20, .01), (-2.88, -2.28, 1.05), .09, "brown")
    hang.litter(X, (-.6, .2, .004), 1.9, 60, 6)
    hang.shavings(X, (-2.35, -.35, 3.205), .62, 60, 7)
    hang.shavings(X, (-1.3, .8, 3.205), .8, 26, 8, .02)
    hang.charms(TS, on(2, 1, .1, 2.3)*(.96, .96, 1), on(2, 1, .9, 2.35)*(.96, .96, 1), 7, .4, 10)
    hang.mobile(X, (.9, 1.3, 9.75), 5, .7, .15, 11, .6)
    hang.charms(TS, on(1, 2, .1, 2.3)*(.96, .96, 1), on(1, 2, .9, 2.35)*(.96, .96, 1), 8, .5, 12)
    hang.hat(X, on(4, 2, .3, 1.75), -np.array([*c.dirs(4)[0][:2], 0]), .24, "straw")
    hang.hat(X, on(4, 2, .62, 1.62), -np.array([*c.dirs(4)[0][:2], 0]), .20, "green")
    d = dress.Dress("root-folk", 5)
    Z = [0, 3.2, 6.4]
    A, B, C = (r.zone(z, -a, -a, a, a, 2.9, 46) for z in Z)
    # the lowest floor: where they cook, eat and trade
    p, n = side(3, a)
    r.res.append(gf.shelf(M, "ledge", p, n, 1.5, 1.22, .36, 3))
    p, n = side(5, a)
    r.res.append(gf.bench(M, "settle", p, n, 1.7, .44, .48, 4))
    r.res.append(gf.stump(M, "stump", (-.55, .25, 0), .60, .78, 3))
    r.res.append(foot(r.res[-1], "stump-foot"))
    r.dress(d.group("cook", wall="w", zone=A, along=.28, fuel=.97, over=[.20, .62], who="the trapper"),
            d.group("trade shelf", wall="n", zone=A, along=.35, who="the trapper"),
            d.group("eat", table="stump", foot="stump-foot", who="the trapper"),
            d.group("stores", beside="left", wall="n", zone=A, along=.98, who="the trapper"),
            d.group("clothes", wall="n", zone=A, along=.66, worn=.10, who="the trapper", without=("worn",)),
            [dict(id="ledge-goods", role="goods", put={"on": "ledge"}, goods="kitchen", items=d.items(["@kitchen:2", "@food:2", "@drink:2"]), owner="the trapper", amount="some", why="bowls, a gourd and the week's brew")])
    # the middle floor: the bow-maker's
    p, n = side(3, a)
    r.res.append(gf.bunk(M, "berth-1", p, n, floor=Z[1], seed=1))
    p, n = side(5, a)
    r.res.append(gf.shelf(M, "stave-ledge", p, n, 1.5, Z[1]+1.22, .34, 6, Z[1]))
    r.dress(d.group("bow bench", wall="w", zone=B, along=.5, side="right", who="the bow-maker"),
            d.group("hunter wall", wall="n", zone=B, along=.55, gear=.02, who="the bow-maker"),
            d.group("sleep", berth="berth-1", who="the bow-maker"), d.group("sleeper", spot=r.by("box-1", 5, a, .75, Z[1], .75, .5), who="the bow-maker"),
            d.group("stores", beside="left", wall="s", zone=B, along=.36, who="the bow-maker", without=("jar-b",)),
            [dict(id=f"over-{i}", piece=q, role="dressing", put={"over": z, "where": w, "foot": h}, why=y) for i, (q, z, w, h, y) in enumerate((("resin strings", B, [.50, .36], 1.97, "resin to wax a string with"), ("hanging basket", B, [.44, .18], 1.97, "feathers sorted by length"), ("resin strings", A, [.72, .80], 1.97, "drawn this morning"), ("broad-leaved herb bunch", A, [.55, .84], 2.0, "to keep flies off the skins"), ("hanging basket", C, [.30, .34], 1.97, "eggshells and tails, for a cloak he will not finish"), ("long-stemmed herb bunch", B, [.42, .22], 1.97, "against moth"), ("seed-head bunch", A, [.36, .80], 2.0, "for the brew")))],
            [dict(id="staves", role="goods", put={"on": "stave-ledge"}, goods="tools", items=d.items(["@bow:3"]), owner="the bow-maker", amount="some", why="resin, feathers and a chisel over the shavings")])
    # the top floor: where the trapper teaches, under the roots of the crown
    for i, k in enumerate((3, 5)):
        p, n = side(k, a)
        r.res.append(gf.bunk(M, f"berth-{i+2}", p, n, floor=Z[2], seed=i+4))
        r.dress(d.group("sleep", berth=f"berth-{i+2}", who=("the trapper", "the young hunters")[i]))
    r.dress(d.group("sleeper", spot=r.by("box-2", 6, a, 1.0, Z[2], .75, .5), who="the trapper"), [dict(id="chest", piece="household chest", role="container", put={"against": "w", "in": C, "along": .5}, owner="the trapper", contents="household", lock=2, must=True, why="the skins he will not sell; the key is on his belt")],
            [dict(id="armour", piece="armour stand", role="dressing", put={"against": "w", "in": C, "along": .1}, user="the trapper", why="a snakeskin cuirass is laced on it, scale by scale"), dict(id="book-table", piece="saxhleel small table", role="table", put={"fills": r.by("lesson-spot", 2, a, -.9, Z[2], .56, .56)}, user="the trapper", why="where he shows how a scale is laid"), dict(id="lesson", role="goods", put={"on": "book-table"}, goods="papers", items=d.items(["Ice and Chitin", "The Posting of the Hunt", "@small"]), owner="the trapper", amount="few", why="the two books he teaches from, one on scale and one on the hunt, and a flute")],
            [dict(id="jar-top", piece="murk jar", role="store", put={"fills": r.by("jar-top-spot", 6, a, -.2, Z[2], .4, .4)}, user="the young hunters", why="whose turn it is to fill it is argued each night")], d.group("clothes", wall="s", zone=C, along=.85, worn=.55, who="the young hunters", without=("worn",)), [dict(id="settle-basket", piece="wide basket", role="store", put={"fills": r.by("basket-spot", 5, a, -1.2, 0, .5, .5)}, user="the trapper", why="tails and claws, by the seat where they are cleaned"), dict(id="pelts-low", role="goods", put={"hung": "w", "in": A, "along": .60, "height": 1.7}, goods="for sale", items=d.items(["crocodile pelt", "jaguar pelt", "swamp rat hide"]), owner="the trapper", amount="full", wide=1.0, why="this moon's skins, the best in the middle"), dict(id="butt", piece="straw post", role="dressing", put={"against": "s", "in": B, "along": .92}, user="the bow-maker", why="a new bow is tried across the room")])
    p, n = side(3, a)
    r.res.append(gf.shelf(M, "high-ledge", p, n, 1.6, 1.95, .30, 7))
    p, n = side(2, a)
    r.res.append(gf.shelf(M, "top-ledge", p, n, 1.7, Z[2]+1.55, .30, 8, Z[2]))
    r.dress([dict(id="high-goods", role="goods", put={"on": "high-ledge"}, goods="stores", items=d.items(["honey", "crock", "@sap:2"]), owner="the trapper", amount="full", why="a crock and a pot of honey, out of a child's reach"), dict(id="top-goods", role="goods", put={"on": "top-ledge"}, goods="household", items=d.items(["@small:3", "tusk", "skull"]), owner="the trapper", amount="full", why="a skull, a tusk and a drum: what he has to show for it"),
             piece_("tails", "wicker basket", r.by("tails-spot", 5, a, -1.15, Z[1], .9, .85), "tails, sold by the dozen", "the bow-maker"), piece_("wood-up", "small firewood stack", r.by("wood-spot", 3, a, -1.35, Z[1], .5, .4), "offcuts for the burner below", "the bow-maker"), piece_("brew-jar", "wide jar", r.by("brew-spot", 3, a, 1.15, 0, .55, .55), "beer, on its fourth day", "the daughter-in-law"), piece_("brew-jug", "murk jar", r.by("jug-spot", 3, a, .65, 0, .4, .4), "and the last of the third", "the daughter-in-law"), piece_("sack-top", "tied sack", r.by("sack-spot", 3, a, 1.35, Z[2], .5, .5), "feathers for beds", "the young hunters")])
    r.gives = [dict(kind="trade", what="skins, bows, amber", at=["shelf"]), dict(kind="teacher", what="Light Armor, taught on the top floor", at=["book-table"]), dict(kind="bed", what="a pallet on the middle floor", at=["berth-1"])]
    r.serves = ["bows"]
    for i, (x, y, z) in enumerate(((-.5, .3, 2.72), (-1.2, -.2, 5.92), (-.4, 0., 9.55))):
        r.lamp(f"lamp-{i}", (x, y, z))
    for q in c.panes[:5]:
        r.glow(f"day-{q['side']}-{q['level']}", q["at"], 3.2, [1., .70, .38], .8, "the evening through scraped hide")
    r.door("TrunkHouse", (0, -a, 0), 0., (0, -a+1.0, 0, 0.), True, "out to the deck")
    r.routes = getattr(c, "routes", {})
    r.checks = {"hearth": [-1.6, .2, 0], "bench": [-1.6, -.3, 3.2], "teacher": [-.6, 1.4, 6.4]}
    r.uses = [dict(use="cook", at=[-2.6, 0, 0], size=[1.6, 2.4]), dict(use="sell", at=[-.4, 2.6, 0], size=[2.6, 1.6]), dict(use="bow", at=[-2.4, 0, 3.2], size=[1.8, 2.6]), dict(use="sleep", at=[-1.5, 1.5, 6.4], size=[3., 3.])]
    r.views = {"from the door": [[.2, -3.0, 1.62], [-.9, 2.2, 1.25], 17], "the bow-maker's floor": [[1.9, -1.5, 4.85], [-2.4, .6, 4.1], 17], "under the crown": [[1.6, -2.1, 8.05], [-1.6, 1.6, 7.3], 17]}
    r.free = [dict(id="landing", at="zone:A", why="the way from the door to the stair"), dict(id="lesson-floor", at=C, why="where two people try a stance")]
    r.sol = c.sol+[axis_box((-.55, .25, .39), (.95, .95, .78))]+r.sol_more
    r.add("TrunkHouseIn", M, what="the inside of the hollow cypress")
    leaf_in(r, a)
    r.fixed = {"ARGRcnTrunkHides": "raw skins laced wet, tongue by tongue, into frames that are pegged to the wall: they come off when they are cured"}
    return r


def basket_room(name, title, whose, line, seed, berths, gives):
    r = Room(name, title, "home", whose, line, "crown-village")
    b = hung.Basket(seed=seed, hides=(1, 3, 6, 9, 12, 14) if seed == 1 else (2, 5, 7, 10, 13), wick=GUEST if seed == 1 else FAMILY)
    M = b.inside()
    r.deco[name+"Weave"] = b.weave
    r.deco[name+"Seams"] = b.seams
    a = b.apothem
    d = dress.Dress("root-folk", 20+seed)
    A = r.zone(0, -a, -a, a, a, 2.7, 3.31*a*a)
    for i, k in enumerate(berths):
        p, n = side(k, a-max(.0, 1.12-.414*a)-.05)
        r.res.append(gf.bunk(M, f"berth-{i+1}", p, n, 2.12, .95, .40, seed+i))
        r.dress(d.group("sleep", berth=f"berth-{i+1}", who=whose))
    if seed == 1:
        r.dress([dict(id="box", piece="small chest", role="container", put={"fills": r.by("box-spot", 4, a, -.1, 0, .75, .5, off=.10)}, owner=whose, contents="household", lock=0, why="for what a guest will not leave below")])
    else:
        r.dress([dict(id="cradle", piece="cradle", role="dressing", put={"fills": r.by("cradle-spot", 0, a, .50, 0, .9, .56, off=.12)}, user=whose, why="the last to be hatched sleeps here, and swings with the house")])
    return r, b, M, d, A, a


def hung_guest():
    r, b, M, d, A, a = basket_room("HungGuest", "The guest's room that hangs", "the trapper", "A room woven like a ball, let to whoever comes: a pallet, a chest and a view of the water through scraped hide.", 1, (2,), None)
    p, n = side(0, a)
    r.res.append(gf.shelf(M, "ledge", p, n, 1.1, 1.05, .30, 2))
    r.dress([dict(id="jar", piece="murk jar", role="store", put={"fills": r.by("jar-spot", 5, a, .35, 0, .4, .4, off=.14)}, user="the trapper", why="clean water, filled at dusk"), dict(id="basket", piece="lidded basket", role="store", put={"fills": r.by("basket-spot", 7, a, -.35, 0, .5, .5, off=.14)}, user="the trapper", why="a spare hide for a cold night"),
            dict(id="gift", role="goods", put={"on": "ledge"}, goods="household", items=d.items(["Improved Emperor's Guide to Black Marsh I", "Tribes of Murkmire", "@small:2", "@drink", "candle"]), owner="free", amount="some", why="a candle, a flute, a bottle and two books about the country, for a guest who does not know it"), dict(id="stool", piece="stool", role="seat", put={"fills": r.by("stool-spot", 0, a, 0., 0, .5, .5, off=.55)}, user="the guest", why="to sit and look out"), dict(id="supper", role="goods", put={"on": "ledge"}, goods="kitchen", items=held("swamp leaf soup", "beaker", "tomato"), owner="free", amount="full", why="a supper left for whoever has the room")])
    r.lamp("lamp-0", (0, 0, 2.92))
    W = lambda q, z, o=.09: on_wall(b, q, z, o)[0]
    hang.hammock(M, W(2.55, 2.05), W(3.95, 2.0), .8, .55, 3, "straw", "green")
    hang.mobile(M, W(.95, 2.45, .35), 5, .75, .13, 4, .7)
    hang.charms(M, W(1.95, 2.25, -.12), W(2.55, 2.2, -.12), 5, .4, 5)
    for i, (q, z, dye) in enumerate(((.05, 2.15, "green"), (.22, 2.2, "straw"), (.40, 2.15, "red"), (2.35, 2.5, "brown"))):
        hang.hank(M, W(q, z, .14), .38, .045, hang.DYE[dye], rk.rng(i))
    hang.hat(M, W(-.62, 1.78, .06), on_wall(b, -.62, 1.7)[1], .22, "straw")
    hang.pegs(M, W(.72, 1.85), W(.12, 1.85), 5, 6, .42)
    hang.charms(M, W(1.35, 2.3, -.12), W(.80, 2.3, -.12), 6, .6, 7, size=1.7)
    F = r.deco["HungGuestFit"] = mesh.Mesh()
    fur(r, F, next(q for q in r.res if q["role"] == "berth"), -.38, 21, (.44, .38, .30))
    throw(r, r.deco.setdefault(r.name+"Cloth", mesh.Mesh()), next(q for q in r.res if q["role"] == "berth"), 21, (.34, .36, .22), (.72, .62, .40))
    trade.mat(F, (0, -.12, .002), 0., 1.25, 2.0, "green", 4, "brown", figure="straw")
    for i, (q, z) in enumerate(((2.62, 2.62), (2.86, 2.58), (1.68, 2.35), (1.46, 2.38), (.16, 2.62), (-.06, 2.55), (.34, 2.55), (3.62, 2.3), (3.80, 2.25))):
        rk.wand(F, [W(q, z, -.22), W(q, z, .05)+(0, 0, .03), W(q, z, .13)+(0, 0, .015), W(q, z, .17)+(0, 0, .04)], [.013, .012, .010, .007], row="bark", sides=5, col=.7)
        hang.bunch(F, W(q, z, .13), kind=("HungBloom", "HungHackle", "HungFrond", "HungMoss")[i % 4])
    for q, z, rad, dye in ((2.98, 1.62, .20, "straw"), (3.17, 1.86, .15, "brown")):
        hang.tray(F, W(q, z, .05), on_wall(b, q, z)[1], rad, dye)
    finish_basket(r, b, M, a)
    r.gives = [dict(kind="bed", what="a room to hire for a night", at=["berth-1"])]
    return r


def hung_family():
    r, b, M, d, A, a = basket_room("HungFamily", "The young family's room that hangs", "the archer", "The trapper's younger son, his mate and their hatchling sleep here, out over the water where snakes do not climb.", 2, (2, 4), None)
    p, n = side(1, a)
    r.res.append(gf.shelf(M, "ledge", p, n, 1.2, 1.05, .32, 5))
    r.dress([dict(id="chest", piece="small chest", role="container", put={"fills": r.by("chest-spot", 0, a, -.38, 0, .75, .52, off=.12)}, owner="the archer", contents="household", lock=1, must=True, why="under the ledge: the hatching gifts are in it"), dict(id="toys", role="goods", put={"on": "ledge"}, goods="household", items=d.items(["doll turtle", "@small:2", "Children of the Root"]), owner="the archer", amount="some", why="a turtle doll, a flute and the book the little ones are read from"),
            dict(id="jar", piece="small wide basket", role="store", put={"fills": r.by("moss-spot", 5, a, .3, 0, .4, .4, off=.14)}, user="the archer", why="moss for the cradle"),
            dict(id="mirriam", piece="broad-leaved herb bunch", role="dressing", put={"over": A, "where": [.86, .40], "foot": 1.95}, why="to keep midges from the cradle")])
    r.lamp("lamp-0", (0, 0, 2.92))
    W = lambda q, z, o=.09: on_wall(b, q, z, o)[0]
    hang.charms(M, W(2.35, 2.25, -.12), W(2.95, 2.15, -.12), 7, .48, 3)
    hang.netbag(M, W(1.62, 2.45, .28), .14, 3, 4, .28, .5)
    hang.netbag(M, W(-.35, 2.35, .22), .12, 3, 5, .22, .5)
    for i, (q, z, dye) in enumerate(((.62, 2.3, "green"), (.30, 2.35, "brown"), (.12, 2.25, "green"), (-.12, 2.3, "straw"))):
        hang.hank(M, W(q, z, .14), .42, .05, hang.DYE[dye], rk.rng(i+9))
    hang.mobile(M, W(.45, 2.5, .75), 6, .5, .12, 6, .9)
    hang.pegs(M, W(2.32, 1.72), W(1.78, 1.72), 5, 16, .36)
    hang.pegs(M, W(.72, 1.95), W(.10, 1.95), 5, 17, .42)
    hang.charms(M, W(3.15, 2.1, -.12), W(2.42, 2.0, -.12), 8, .55, 18)
    hang.tray(M, W(3.35, 1.8, .06), on_wall(b, 3.35, 1.7)[1], .23, "brown")
    F = r.deco["HungFamilyFit"] = mesh.Mesh()
    trade.mat(F, (.05, -.15, .002), .06, 1.25, 1.9, "straw", 7, "red", figure="brown")
    for i, q_ in enumerate([q for q in r.res if q["role"] == "berth"]):
        throw(r, r.deco.setdefault(r.name+"Cloth", mesh.Mesh()), q_, 31+i, ((.46, .24, .17), (.30, .34, .24))[i % 2], ((.82, .66, .40), (.74, .64, .42))[i % 2])
        fur(r, F, q_, -.38, 31+i, ((.66, .48, .33), (.74, .60, .46))[i % 2])
    p_, n_ = on_wall(b, 2.42, 1.55, .10)
    e_ = np.cross((0, 0, 1.), n_)
    trade.bow(F, [p_+(0, 0, .62)+n_*.02, p_+(0, 0, .3)+e_*.09, p_+e_*.13, p_-(0, 0, .3)+e_*.09, p_-(0, 0, .62)+n_*.02], n_, string=True)
    p_, n_ = on_wall(b, 2.14, 1.72, .15)
    hang.quiver(F, p_, np.cross((0, 0, 1.), n_)*-.5+(0, 0, 1.), n_, seed=3)
    p, n = on_wall(b, 1.98, 1.22, .10)
    trade.stretched(F, p, n, .46, .74, 4, pegs=.4)
    for i, (q, z) in enumerate(((2.62, 2.22), (.30, 2.42), (-.10, 2.45), (.88, 2.45), (3.55, 2.3))):
        rk.wand(F, [W(q, z, -.22), W(q, z, .05)+(0, 0, .03), W(q, z, .13)+(0, 0, .015), W(q, z, .17)+(0, 0, .04)], [.013, .012, .010, .007], row="bark", sides=5, col=.7)
        hang.bunch(F, W(q, z, .13), kind=("HungHackle", "HungBloom", "HungFrond", "HungRoots")[i % 4])
    p, _ = side(7, a)
    trade.creel(F, (p[0]*.80, p[1]*.80, 0), .19, .40, "moss", 4)
    r.sol_more = [axis_box((p[0]*.80, p[1]*.80, .2), (.38, .38, .4))]
    finish_basket(r, b, M, a)
    r.gives = [dict(kind="container", what="a chest with an easy lock", at=["chest"])]
    return r


def finish_basket(r, b, M, a):
    r.door(r.name, (0, -a, 0), 0., (0, -a+.95, 0, 0.), False, "out on to the deck", 1.15, 1.95)
    r.sol = b.sol+[axis_box((*q["position"][:2], q["position"][2]/2), (q["extent"][0], q["extent"][1], q["position"][2]), q["position"][3]) for q in r.res if q["role"] == "berth"]+getattr(r, "sol_more", [])
    r.glow("hide", (0, .6, 1.5), 3.4, [1., .72, .40], .9, "the evening through scraped hide")
    r.checks = {"middle": [0, 0, 0]}
    r.views = {"from the mouth": [[.55, -a+.35, 1.6], [-.3, 1.4, .95], 15]}
    r.uses = [dict(use="sleep", at=[0, 1., 0], size=[2.6, 1.6])]
    r.free = [dict(id="step", at="zone:A", why="the room is as wide as a bed and a step")]
    r.add(r.name+"In", M, what="the inside of the hanging room")


def clear_of(ways, half):
    """u of 0 to 1 as an angle round a chamber's wall that leaves out `half` a radian on each side of every way."""
    a = np.linspace(-math.pi, math.pi, 721)
    w = [q[0] if isinstance(q, tuple) else q for q in ways]
    ok = np.array([all(abs((x-q+math.pi) % (2*math.pi)-math.pi) > half for q in w) for x in a])
    k = a[ok]
    return lambda u: k[np.clip((np.asarray(u, float)*(len(k)-1)).round().astype(int), 0, len(k)-1)]


# ---- scene 2
def root_road():
    r = Room("RootRoad", "The road inside the root", "ring", "nobody", "A round road the rootworms once used runs down inside the root, past a hollow where the gatherers kept their sap, to a hall where three roots braid.", "tapped-root")
    d = dress.Dress("root-folk", 9)
    # one: living road, a fork, the gatherers' hollow
    Q = []
    q = road.road([(0, 0, 0), (0, 4, 0), (1.1, 8, -.5), (1.6, 11.2, -1.2)], 2, rk.LIVE)
    Q.append(("RoadIn", q.M, (0, 0, 0)))
    f = road.chamber(3.0, 3.9, (-S, .35, math.pi/2+.55), 4, rk.LIVE*np.array([.52, .46, .38]), z=0., out=3.7, roots=14)
    fc = np.array([1.6, 14.9, -1.2])
    Q.append(("RoadFork", f.M, fc))
    e1 = fc+f.ends[1][0]
    ang = .35
    s1 = e1+np.array([math.cos(ang), math.sin(ang), 0])*3.4
    q = road.road([e1, e1+(s1-e1)*.5, s1], 5, rk.LIVE, n=6, hair=3)
    Q.append(("RoadShort", q.M, (0, 0, 0)))
    cell_ = road.chamber(3.3, 3.8, (ang+math.pi,), 8, rk.LIVE*np.array([.56, .50, .42]), z=0., out=4.0, roots=16, clear=[(2.35*math.cos(ang+t_), 2.35*math.sin(ang+t_), .6) for t_ in (-1., -.45, .36, .62)])
    cc = s1+np.array([math.cos(ang), math.sin(ang), 0])*4.0
    Q.append(("SapHollow", cell_.M, cc))
    # two: the climb down to the knot
    b = math.pi/2+.55
    e2 = fc+f.ends[2][0]
    db = np.array([math.cos(b), math.sin(b), 0])
    k0 = e2+db*3.4+np.array([.4, 2.2, 0])*0+np.array([0, 0, -1.7])
    kn = np.array([-6.2, 32.2, -3.6])
    ka = [-1.15, 2.6, (.75, 1.7)]
    H = road.chamber(6.6, 5.3, ka, 3, rk.LIVE*np.array([.84, .72, .58]), floor='RooEarth',  out=7.6, roots=16, hair=3, mouths=12, throat=(-1.15,), bare=[(1.5, 2.3)], clear=[(4.7*math.cos(t_), 4.7*math.sin(t_), .6) for t_ in (-1.95, -2.22, -2.58, 1.56, 1.75, 1.35)])
    hk = kn+H.ends[0][0]
    LN_ = [e2, e2+db*2.2+(0, 0, -.5), (e2+hk)/2+(-.4, .3, .15), hk-np.array([math.cos(-1.15), math.sin(-1.15), 0])*-2.0+(0, 0, .35), hk]
    QL = road.Way(LN_).L          # where the hall's own mouth begins the road draws back behind it
    q = road.road(LN_, 7, rk.LIVE, half=lambda q_: tuple(e_+0*q_+1.75*np.clip((q_-(QL-4.1))/.7, 0, 1)*np.clip((QL+.35-q_)/.35, 0, 1) for e_ in road.END), n=16, upto=QL-3.9)
    TA = -1.15+math.pi
    TD = np.array([math.cos(TA), math.sin(TA), 0])
    TO = (hk-TD*4.0)*(1, 1, 0)
    th_ = road.Throat(TO, TA, 5.75, 7, rk.LIVE*np.array([.34, .28, .22]), 14, fine=.14, floor=lambda x: np.interp(x, [0, 1, 2, 3, 3.8, 4.0], [q.at(q.L-4.0+e_)[2] for e_ in (0, 1, 2, 3, 3.8, 4.)]))
    TM = r.deco["KnotThroat"] = mesh.Mesh()          # the dark behind: no more than what shows between the roots
    th_.build(TM, .8, False)
    fl_ = lambda x_: float(th_.at0[2]+th_.floor(np.array(x_)))
    g_c = rk.rng(2027)
    CD = [r.deco.setdefault(f"KnotCords{k}", mesh.Mesh()) for k in range(4)]          # the mouth itself: roots that come down one wall, or go over and down the other, side by side, and run out over the floor
    CB = [r.deco.setdefault(f"KnotBundle{k}", mesh.Mesh()) for k in range(3)]
    FEET = []
    VN = r.deco["KnotVines"] = mesh.Mesh()          # thinner roots that grow over them
    n_c, n_b = 8, 15          # eight great ones, then the mouth itself: a bundle of lesser roots side by side, whose feet spread as a fan
    for i in range(n_c+n_b):
        ply_ = i >= n_c
        x0 = 4.55+1.20*(i-n_c)/(n_b-1)+g_c.uniform(-.03, .03) if ply_ else 2.45+1.95*i/(n_c-1)+g_c.uniform(-.06, .06)
        rr_ = g_c.uniform(.065, .135) if ply_ else g_c.uniform(.17, .25)*(1.35 if i % 3 == 1 else 1.)
        lean_ = ((.95-.07*i)*g_c.uniform(.8, 1.15), (.95-.07*i)*g_c.uniform(.8, 1.15)) if not ply_ else ((i-n_c-7)*.07+g_c.uniform(-.1, .1), (i-n_c-7)*.07+g_c.uniform(-.1, .1))
        w0, w1 = g_c.uniform(0, 6), g_c.uniform(0, 6)
        up_ = []
        for h_ in np.linspace(.30, math.pi-.30, 17):
            e_ = abs(h_-math.pi/2)/(math.pi/2-.3)          # 0 overhead, 1 at the floor
            sd = 0 if h_ < math.pi/2 else 1
            a_ = np.array(x0+lean_[sd]*(e_**1.6-.45)+.09*math.sin(h_*3+w0))
            b_ = th_._wall(a_[None], np.array([h_]), np.array([0.]))[0]
            up_.append(b_+th_.inward(a_, np.array(h_))*((.10+.16*(i*7 % 3)/2+.04*math.sin(h_*4+w1)) if ply_ else rr_*.42+.05*math.sin(h_*4+w1)))
        ends_ = []
        for sd, p_ in ((1, up_[0]), (-1, up_[-1])):
            o_ = -th_.s_*sd
            out_, run_ = (g_c.uniform(.25, .9), g_c.uniform(.3, 1.9)) if ply_ else (g_c.uniform(.30, .62), g_c.uniform(1.0, 2.0))
            a_ = x0+lean_[0 if sd > 0 else 1]*.55
            pt = lambda u_, v_, k_, da: np.array([*(p_+o_*out_*u_+TD*run_*v_)[:2], fl_(min(5.7, a_+da))+rr_*k_])
            ends_.append([pt(.16, .10, 1.5, .1), pt(.45, .30, .72, .4), pt(.75, .58, .34, .8), pt(.95, .84, .10, 1.2), pt(1.05, 1.0, -.7, 1.4)])
        L_ = np.array(ends_[0][::-1]+up_+ends_[1])
        R_ = np.interp(np.linspace(0, 1, len(L_)), [0, .07, .16, .24, .5, .76, .84, .93, 1.], [rr_*.3, rr_*.8, rr_*1.25, rr_*1.1, rr_*.92, rr_*1.1, rr_*1.25, rr_*.8, rr_*.3])
        O_ = np.array([th_.at0+TD*(float((v-th_.at0) @ TD)-1.1)+(0, 0, 1.35+fl_(x0)-th_.at0[2])-v for v in rk.spline(L_, 400)])          # seen from the way, by one who comes along it
        n_ = max(8, round(np.linalg.norm(np.diff(L_, axis=0), axis=1).sum()/.065))
        Q_c, *_ = cords.cord(CD[i % 4] if not ply_ else CB[i % 3], L_, R_, 300+i, rk.unit(O_[np.linspace(0, 399, n_).astype(int)]), 1.0 if ply_ else 1.3, 18 if ply_ else 30, .065, low=fl_(x0), moss=1., ridges=5 if ply_ else 6+i % 3, calm=1. if ply_ else .5)
        cords.vines(VN, Q_c, 1 if ply_ else 4, 40+i)
        cords.coat(r.deco.setdefault(f'KnotCoat{i % 3}', mesh.Mesh()), Q_c, 70+i, -.12 if ply_ else -.30, .028 if ply_ else .045, low=fl_(x0), foot=.35)
        FEET.append(L_)
        for sd in (0, 1):          # each foot gives off roots of its own
            Y_ = rk.spline(L_ if sd == 0 else L_[::-1], 60)
            for k_ in range(1 if ply_ else 2):
                j_ = int(g_c.integers(3, 11))
                e_ = rk.unit((Y_[max(0, j_-3)]-Y_[j_+2])*(1, 1, 0)+(-th_.s_ if sd == 0 else th_.s_)*g_c.uniform(-.7, .9))
                w_, l_ = rr_*g_c.uniform(.26, .42), g_c.uniform(.5, 1.1)
                z_ = fl_(min(5.7, x0+1.))
                v_ = Y_[j_]
                cords.cord(CD[i % 4], [v_, np.array([*(v_+e_*l_*.3)[:2], z_+max(w_, .6*(v_[2]-z_))]), np.array([*(v_+e_*l_*.65)[:2], z_+w_*.5]), np.array([*(v_+e_*l_)[:2], z_-w_*.7])], [w_*1.2, w_, w_*.75, w_*.3], 400+i*10+sd*5+k_, None, 1.2, 11, .08, low=z_, moss=.9)
    HB = r.deco["KnotHairs"] = mesh.Mesh()          # hair roots in quantity: from every arch, and out of the clefts
    for i in range(46):
        Y_ = rk.spline(FEET[i % len(FEET)], 200)
        j_ = int(g_c.uniform(.30, .70)*200)
        v_ = Y_[j_]
        cords.hair(HB, v_-(0, 0, .10), g_c.uniform(.35, 1.1)*(1. if abs(j_-100) > 22 else .55), 900+i, th_.inward(np.array(float((v_-th_.at0) @ TD)), np.array(math.pi*.5))*(.6, .6, 0), g_c.uniform(.004, .012), depth=3 if i % 2 else 2)
    BM = r.deco['KnotMossButtress'] = mesh.Mesh()
    POOLS = ((2.3, -3.6, .42), (1.4, -4.6, .30), (4.9, -.9, .36), (-.6, -3.9, .34), (-3.9, -1.6, .38), (.2, 4.9, .34), (3.3, 3.6, .30))
    gx, gy = np.meshgrid(np.linspace(1.6, 7.0, 64), np.linspace(-2.0, 2.0, 48), indexing="ij")          # the carpet of the floor, worn through down the middle where one walks
    fz = np.vectorize(lambda x_: fl_(min(5.7, x_)))(gx)
    FQ = np.stack([th_.at0[0]+TD[0]*gx+th_.s_[0]*gy, th_.at0[1]+TD[1]*gx+th_.s_[1]*gy, fz-.004], -1)
    LIE = ((3.6, -2.2, 2.0), (-2.6, 3.7, 1.2))+tuple((x_, y_, w_*1.6) for x_, y_, w_ in POOLS)          # where the sap lies
    def kept(X_, Y_, soft=.25):          # 0 on dry floor, 1 in a pool
        return np.max([np.clip(1-(np.hypot(X_-a_, Y_-b_)-c_)/soft, 0, 1) for a_, b_, c_ in LIE], 0)
    cords.coat(BM, FQ-np.array([0, 0, 1.])*(.05*np.exp(-(gy/.55)**2)+.2*kept(FQ[..., 0]-kn[0], FQ[..., 1]-kn[1]))[..., None], 33, -.15, .055, N=np.array([0, 0, 1.]))
    MP = r.deco['KnotMossPads'] = mesh.Mesh()
    SC = r.deco["KnotSapCurtain"] = mesh.Mesh()          # one wound across the last arch, and what has poured from it
    ar_ = rk.spline(FEET[n_c+3], 200)
    sap.curtain(SC, [ar_[q_]+TD*-.10-(0, 0, .09) for q_ in range(76, 104, 4)], -TD, .62, 5, 5, .042)
    sap.curtain(SC, [ar_[q_]+TD*-.10-(0, 0, .09) for q_ in range(118, 134, 3)], -TD, .40, 3, 8, .034)
    Q.append(("RoadDown", q.M, (0, 0, 0)))
    M = H.M
    COL = [(1.46, -1.43, .44, 1), (-1.63, -.50, .40, 2), (.37, 2.35, .38, 3)]          # the three that braid, each wound of its own roots
    hall_floor = lambda x, y: .018*math.sin(x*2.7)*math.sin(y*2.2)
    BR, OV = mesh.Mesh(), mesh.Mesh()
    for x, y, w_, i in COL:
        cm = mesh.Mesh()
        cords.braid(cm, (x, y, 0), (x*.8, y*.8, 5.15), w_*.66, 1.55, 3, 60+i, (1.5, 2.3), hall_floor, (.70, .68, .62), low=0., moss=.9, over=OV)
        T_ = np.arange(8)*math.pi/4
        cm.hull(np.array([(x+w_*1.5*math.cos(t_), y+w_*1.5*math.sin(t_), z_) for t_ in T_ for z_ in (-.1, 3.2)]))
        r.deco[f"KnotBraid{i}"] = mesh.Mesh().add(cm, tuple(kn), 0.)
        BR.add(cm, tuple(kn), 0.)
    r.deco['KnotBraidMoss'] = mesh.Mesh().add(OV, tuple(kn), 0.)
    CR = r.deco["KnotFloorRoots"] = mesh.Mesh()          # and what runs through the floor between them
    g_f = rk.rng(515)
    for i in range(26):
        b_, r0_ = g_f.uniform(-3.1, 3.1), g_f.uniform(1.6, 5.6)
        h_, l_, w_ = g_f.uniform(0, 6.28), g_f.uniform(1.2, 3.0), g_f.uniform(.022, .075)
        t_ = np.linspace(0, 1, 9)
        hh = h_+g_f.uniform(-.8, .8)*t_+.4*np.sin(t_*5+i)
        xy = np.array([r0_*math.cos(b_), r0_*math.sin(b_)])+np.cumsum(np.stack([np.cos(hh), np.sin(hh)], 1)*l_/9, 0)
        if np.hypot(*xy.T).max() > 6.1 or min(math.hypot(x_-3.6, y_+2.2) for x_, y_ in xy) < 1.5:
            continue
        z_ = np.array([hall_floor(*q_) for q_ in xy])+w_*(.25+.45*np.sin(t_*8+i))
        z_[[0, -1]] -= w_*1.6
        cords.cord(CR, np.column_stack([xy, z_])+kn, [w_*.6, w_, w_*.9, w_*.6, w_*.3], 800+i, None, 1., 10, .09, low=float(kn[2]), moss=1.)
    hx, hy = np.meshgrid(np.linspace(-6.4, 6.4, 84), np.linspace(-6.4, 6.4, 84), indexing="ij")
    hr_ = np.hypot(hx, hy)
    ft_ = np.min([np.hypot(hx-q_[0], hy-q_[1]) for q_ in COL], 0)
    hz = .018*np.sin(hx*2.7)*np.sin(hy*2.2)+.004-.2*kept(hx, hy)-.3*(hr_ > 6.3)-.055*np.clip(1-np.maximum(np.exp(-((ft_-.9)/.9)**2), np.exp(-((6.2-hr_)/1.1)**2))*1.25, 0, 1)
    CH = r.deco['KnotCarpet'] = mesh.Mesh()          # and the hall's own: thick at the feet of the braid and along the wall
    cords.coat(CH, np.stack([hx, hy, hz], -1)+kn, 37, .15, .065, N=np.array([0, 0, 1.]), fringe=.3)
    r.sol += solids_of(BR)
    MB = r.deco['KnotMossFeet'] = mesh.Mesh()
    for i in range(0):          # a carpet of it along both walls where the road opens, and out between the roots
        x_ = g_f.uniform(2.6, 6.6)
        sd = 1 if i % 2 else -1
        v_ = th_.at0+TD*x_+th_.s_*sd*(g_f.uniform(.75, 1.55))
        hang.pad_(MB, (v_[0], v_[1], fl_(min(5.7, x_))-.01), g_f.uniform(.06, .22), g_f, (1.0, 1.0, .85), .2)
    hang.cushions(BR, 190, (.04, .17), (cords.WET,), up=.30, low=float(kn[2]), foot=.6, seed=4, into=MB, col=(1.2, 1.15, 1.))
    SM = mesh.Mesh()          # the sap, and what creeps over the wall: a model of their own
    sap.pool(SM, sap.blob(3.6, -2.2, 1.5, 3, 1.3, .4), .018, earth='RooEarth')
    sap.pool(SM, sap.blob(-2.6, 3.7, .9, 5), .018, earth='RooEarth')
    sap.drips(M, [(2.2, 2.0, 4.0), (3.4, -1.6, 4.5), (3.9, -2.6, 4.5), (-2.6, 3.6, 4.0), (-1.9, 2.6, 4.2)], 2, 1.9, .085)
    sap.drips(M, [(.1, -3.4, 3.2), (-.9, -2.2, 3.4), (2.6, -3.0, 3.2), (.5, .6, 3.6), (-3.2, -1.4, 3.0), (-.3, 1.6, 3.8)], 5, 2.6, .075)
    stuck = sap.glaze(SM, H.skin, 1.55, 2.25, .03, .42, H.inward, .55, 3)
    W_ = clear_of(ka, .40)          # what creeps over the wall goes round the ways, never over them
    hang.creepers(SM, lambda u, v: (H.skin(W_(u), .10+v*.8), H.inward(W_(u), .10+v*.8)), 30, 21, (.02, .08), rk.LIVE*np.array([.62, .54, .44]), 1., .9, .2)
    Q.append(("Knot", M, kn))
    r.deco["KnotSap"] = mesh.Mesh().add(SM, tuple(kn), 0.)
    F = r.deco["KnotFit"] = mesh.Mesh()
    gb = rk.rng(61)
    G_ = mesh.Mesh()          # moss where the sap's warmth keeps the wood wet, on the roots of the braid and over the floor
    hang.undergrowth(G_, lambda x, y: .07, [(2.6*math.cos(t), 2.6*math.sin(t), 1.3, 34) for t in np.arange(7)*.9]+[(5.2*math.cos(t), 5.2*math.sin(t), .8, 10) for t in np.arange(9)*.7], 12, (.44, .47, .26), .55, keep=lambda x, y: all(math.hypot(x-a_, y-b_) > c_*1.5+.45 for a_, b_, c_ in POOLS) and math.hypot(x-3.6, y+2.2) > 2.3 and math.hypot(x+2.6, y-3.7) > 1.3)
    HR = r.deco["KnotHair"] = mesh.Mesh()
    hr = mesh.Mesh()
    g7 = rk.rng(77)
    hang.rootlets(hr, lambda u, v: (H.skin(W_(u), .03+v*.7), H.inward(W_(u), .03+v*.7)), 30, 24, (.014, .040), .5, rk.LIVE*np.array([1., .8, .58]), .9, top=.9, across=.35)
    rk.gripping.hang(hr, [H.skin(a_, v_)+H.inward(a_, v_)*.05 for a_, v_ in zip(np.linspace(-3.1, 3.1, 70), .45+.5*abs(np.sin(np.arange(70)*2.4)))], rk.ROOT_, .9, .011, 3, col=(.7, .58, .44), each=2, sway=.16)
    J = H.ends[0][0]*.93+road.ring((0, 0, 0), ka[0])          # and round the arch one comes in by
    hang.green(hr, J, np.full(len(J), .24), 70, 25, .5, ("mat", "trails", "trails", "fern"), 1.3, (.46, .50, .27))
    g8 = rk.rng(88)
    for i in range(150):
        u_, v_ = g8.random(), g8.uniform(.02, .62)**1.3
        if 1.35 < (W_(u_)+math.pi) % (2*math.pi)-math.pi < 2.45 or i % 2:          # never over the sap
            continue
        p_, o_ = H.skin(W_(u_), v_), H.inward(W_(u_), v_)
        s_ = rk.unit(np.cross((0, 0, 1.), o_))
        t_ = g8.uniform(.4, .95)
        rk.card(hr, p_+o_*.05-(0, 0, t_*.4), s_*t_*.9, (0, 0, t_*.8), "mat", np.array((.50, .54, .28))*g8.uniform(.6, 1.05), bend=.05, out=o_)
    MS = mesh.Mesh()          # moss over the floor, thick at the feet of the roots and in the lee of the wall, worn through where one walks
    for i in range(400):
        q_, b_ = 6.0*math.sqrt(g8.random()), g8.uniform(0, 6.28)
        x_, y_ = q_*math.cos(b_), q_*math.sin(b_)
        foot = min(math.hypot(x_-q[0], y_-q[1]) for q in COL)
        if math.hypot(x_-3.6, y_+2.2) < 2.0 or math.hypot(x_+2.6, y_-3.7) < 1.2 or g8.random() > math.exp(-((foot-1.)/1.1)**2)+math.exp(-((6.2-q_)/1.3)**2)+.12:
            continue
        for k in range(2):
            hang.tuft(MS, (x_+g8.normal(0, .12), y_+g8.normal(0, .12), .012), g8.uniform(.035, .075), 6, g8, (.27, .31, .13), spread=1.9, w=.026)
    FM = mesh.Mesh()
    for i in range(150):          # cushions between the feet of the braid and along the wall
        q_, b_ = (g8.uniform(.9, 2.3), g8.uniform(0, 6.28)) if i % 3 else (g8.uniform(4.9, 5.9), g8.uniform(0, 6.28))
        o_ = COL[i % 3] if i % 3 else (0, 0)
        x_, y_ = o_[0]+q_*math.cos(b_), o_[1]+q_*math.sin(b_)
        if math.hypot(x_, y_) > 6. or any(math.hypot(x_-u_, y_-v_) < w_*1.5+.25 for u_, v_, w_ in POOLS+((3.6, -2.2, 1.6), (-2.6, 3.7, .9))):
            continue
        for k in range(3):
            hang.pad_(FM, (x_+g8.normal(0, .16), y_+g8.normal(0, .16), .0), g8.uniform(.08, .24), g8, (1.2, 1.15, 1.))
    MP.add(FM, tuple(kn), 0.)
    r.deco["KnotMoss"] = mesh.Mesh().add(MS, tuple(kn), 0.)
    HR.add(hr, tuple(kn), 0.)
    hang.creepers(G_, lambda u, v: (H.skin(W_(u), .06+v*.86), H.inward(W_(u), .06+v*.86)), 44, 23, (.006, .022), rk.LIVE*np.array([.80, .66, .50]), 1., .8, .2)
    for i, (t, w_, side_) in enumerate(((3.42, 1.35, 1), (-.02, 1.35, -1))):          # the gatherers' bays still stand against the wall: a hurdle, a hide drawn aside, a bed of moss behind
        q_, e_ = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])*side_
        bm = mesh.Mesh()
        c_ = q_*4.45
        A_, B_, C_ = c_-e_*(w_+.15), c_, c_+e_*1.25
        for p_ in (A_, B_, C_):
            decks.pole(bm, p_-(0, 0, .3), p_+(0, 0, 2.28), .045, .7, 7)
            decks.lash(bm, p_+(0, 0, 2.12), (0, 0, 1.), .050, 5)
        decks.pole(bm, A_-e_*.25+(0, 0, 2.14)-q_*.05, C_+e_*.25+(0, 0, 2.10)-q_*.05, .040, .7, 7)
        decks.pole(bm, A_+(0, 0, .26)-q_*.04, B_+(0, 0, .24)-q_*.04, .024, .7, 6)
        hurdle(bm, A_+e_*.06, B_-e_*.06, .05, 1.92, 5+i)
        drape.curtain(bm, B_+e_*.05+(0, 0, 2.06)-q_*.05, C_-e_*.05+(0, 0, 2.06)-q_*.05, 1.96, rk.WEAVE, (.86, .66, .46), 4.5, .07, .12, 3+i, "linen", rk.FIBRE, gather=.62)
        for k_ in range(26):          # the bed: rushes and moss heaped on poles
            u_, v_ = gb.uniform(-.55, .55), gb.uniform(-.28, .28)
            rk.card(bm, c_+e_*(.60+u_)+q_*(.95+v_)+(0, 0, .22+.10*(1-abs(u_)*1.4)), e_*.42, q_*.34+(0, 0, .03), "mat", np.array((.70, .76, .40))*gb.uniform(.6, 1.05), bend=.12, out=(0, 0, 1.))
        for k_ in (-.30, -.1, .1, .30):
            decks.pole(bm, c_+e_*-.05+q_*(.95+k_)+(0, 0, .16), c_+e_*1.25+q_*(.95+k_)+(0, 0, .16), .045, .6, 6)
        G_.add(bm)
        m_ = (A_+B_)/2
        r.sol.append(axis_box((*(kn[:2]+m_[:2]), kn[2]+1.), (w_, .14, 2.0), t+S))
    for i, (x, y) in enumerate(((1.75, -2.35), (-.35, -2.85), (2.85, 1.0), (4.9, -3.7))):          # cups set where it falls
        r.stand(f"cup-{i}", held("bowl")[0], "a bowl set where the sap falls", np.array([x, y, .04])+kn, i*1.3, "the gatherers' own, to be taken")
    for i, (x, y, r_) in enumerate(POOLS):          # where it has dripped and gathered, a pool in every hollow of the floor
        sap.pool(G_, sap.blob(x, y, r_, 20+i, 1.5, i*.9), .012, earth='RooEarth')
    F.add(G_, tuple(kn), 0.)
    hang.mossy(M, 1., low=0., seed=6, foot=3.2, sides=.35)
    # three: the dead road round, and back over the ledge into the hall
    g1 = kn+H.ends[1][0]
    g2 = kn+H.ends[2][0]
    d1, d2 = (np.array([math.cos(t), math.sin(t), 0]) for t in (2.6, .75))
    den = road.chamber(3.2, 4.0, (-.55, .85, 2.2), 12, rk.DEAD, out=3.9, roots=16)
    dc = np.array([-13.4, 41.6, -2.6])
    Q.append(("DeadDen", den.M, dc))
    h0 = dc+den.ends[0][0]
    q = road.road([g1, g1+d1*1.6+(0, 0, .1), (g1+h0)/2+np.array([-1.5, .5, .1]), h0-np.array([math.cos(-.55), math.sin(-.55), 0])*-1.4, h0], 9, rk.DEAD, n=10)
    Q.append(("DeadRoad", q.M, (0, 0, 0)))
    h1 = dc+den.ends[1][0]
    q = road.road([h1, h1+np.array([math.cos(.85), math.sin(.85), 0])*2.0+(0, 0, .15), np.array([-3.4, 48.0, -2.2]), np.array([2.6, 45.6, -2.0]), g2+d2*1.7, g2], 10, rk.DEAD, n=22)
    Q.append(("DeadLoop", q.M, (0, 0, 0)))
    h2, t2 = dc+den.ends[2][0], 2.2
    fl = road.fallen(4)
    Q.append(("FallenEnd", fl.M, h2, t2))
    # the step down from the ledge: broken roots
    Mx = mesh.Mesh()
    P0 = kn+np.array([6.0*math.cos(.75), 6.0*math.sin(.75), 1.7])
    roots.treads(Mx, [P0+(0, 0, 0), P0-d2*1.4-(0, 0, .75), P0-d2*2.7-(0, 0, 1.55)], 1.9, 4, rise=.25)
    roots.great(Mx, [P0+d2*.6-(0, 0, .7), P0-d2*1.0-(0, 0, 1.25), P0-d2*2.8-(0, 0, 2.2)], [.62, .55, .4], rk.LIVE, seed=5, strands=2)
    Q.append(("LedgeSteps", Mx, (0, 0, 0)))
    for k, m, at, *t in Q:
        r.add(k, m, at, t[0] if t else 0., "a length of the root's inside")
        t = t[0] if t else 0.
        c, w = math.cos(t), math.sin(t)
        Rz = np.array([[c, -w, 0], [w, c, 0], [0, 0, 1.]])
        r.sol += solids_of(m, Rz, np.asarray(at, float))
    # what is in it
    H1 = cell_.M
    hang.netbag(H1, (sap.above(H1, (-1.1, .9, 1.), 4) is not None) and (-1.1, .9, sap.above(H1, (-1.1, .9, 1.), 4)+.03), .15, 3, 3, 1.1)
    for i, (x, y) in enumerate(((.4, 1.5), (.75, 1.35), (1.1, 1.15))):          # sap-skins hung to thicken
        z = sap.above(H1, (x, y, 1.), 4)
        rk.wand(H1, [(x, y, z+.03), (x, y, 2.40)], .010, row="rope", sides=4)
        hang.leave(H1, "HungSapSkin", (x, y, 2.40), i*1.)
    A = r.zone(-1.2, cc[0]-3.2, cc[1]-3.2, cc[0]+3.2, cc[1]+3.2, 3.2, 30)
    B = r.zone(-3.6, kn[0]-6.4, kn[1]-6.4, kn[0]+6.4, kn[1]+6.4, 6., 120)
    C = r.zone(-2.6, dc[0]-3.1, dc[1]-3.1, dc[0]+3.1, dc[1]+3.1, 3.4, 28)
    n = -np.array([math.cos(ang), math.sin(ang)])
    H1 = cell_.M
    r.res.append(gf.shelf(H1, "ledge-1", np.array([2.75*math.cos(ang), 2.75*math.sin(ang), 0]), n, 1.7, 1.05, .42, 3))
    shift(r.res[-1], cc)
    r.res.append(shift(gf.bunk(H1, "berth-1", np.array([2.55*math.cos(ang+1.5), 2.55*math.sin(ang+1.5), 0]), -np.array([math.cos(ang+1.5), math.sin(ang+1.5)]), seed=6), cc))
    who = "the gatherers"
    r.dress([dict(id="sapjars", role="goods", put={"on": "ledge-1"}, goods="stores", items=d.items(["@sap:5"]), owner=who, amount="full", why="amber, resin and beakers of sap, the last that were ever filled"),
             dict(id="chest", piece="household chest", role="container", put={"fills": r.spot("chest-spot", *(cc[:2]+2.35*np.array([math.cos(ang-1.0), math.sin(ang-1.0)])), cc[2], ang-1.0+math.pi, 1.15, .65)}, owner=who, contents="household", lock=3, must=True, why="the gatherers' own; the key went down with their leader"),
             dict(id="jar-1", piece="tall jar", role="store", put={"fills": r.spot("jar-spot", *(cc[:2]+2.35*np.array([math.cos(ang+.62), math.sin(ang+.62)])), cc[2], ang+.62+math.pi, .55, .55)}, user=who, why="sap for the boats"), dict(id="jar-2", piece="wide jar", role="store", put={"fills": r.spot("jar-spot-2", *(cc[:2]+2.35*np.array([math.cos(ang+.36), math.sin(ang+.36)])), cc[2], ang+.36+math.pi, .52, .52)}, user=who, why="and this one never filled"), dict(id="hall-basket", piece="wicker basket", role="store", put={"fills": r.spot("hall-spot", *(kn[:2]+3.9*np.array([math.cos(1.35), math.sin(1.35)])), kn[2], 1.75+math.pi, .95, .85)}, user=who, why="dropped here when they ran"),
             *[piece_(f"knot-{i}", p_, r.spot(f"knot-spot-{i}", *(kn[:2]+4.75*np.array([math.cos(a_), math.sin(a_)])), kn[2], a_+math.pi, w_, w_), y_, who) for i, (p_, a_, w_, y_) in enumerate((("wide jar", -1.95, .52, "half full, with a skin on it"), ("lidded basket", -2.22, .5, "taps, wrapped in moss"), ("murk jar", -2.58, .4, "water, for sticky hands"), ("small wide basket", 1.56, .5, "rags to catch what drips past")))],
             piece_("coil", "rope coil", r.spot("coil-spot", *(cc[:2]+2.3*np.array([math.cos(ang-.45), math.sin(ang-.45)])), cc[2], ang-.45+math.pi, .5, .5), "for letting a man down over the head", who), piece_("hall-jar", "tall jar", r.spot("hall-jar-spot", *(kn[:2]+4.6*np.array([math.cos(1.75), math.sin(1.75)])), kn[2], 1.75+math.pi, .55, .55), "set under the glaze to catch what still runs", who), piece_("hall-crate", "crate", r.spot("hall-crate-spot", *(kn[:2]+4.7*np.array([math.cos(-2.4), math.sin(-2.4)])), kn[2], -2.4+math.pi, .7, .5), "taps of bone, never driven", who),
             dict(id="den-basket", piece="fish basket", role="store", put={"middle": C, "faces": "s"}, user=who, why="somebody dragged it this far and no further"),
             dict(id="den-lost", role="goods", put={"on": "den-basket"} if False else {"at": "den-basket", "side": "front"}, goods="stores", items=d.items(["@lost:3"]), owner="free", amount="few", why="a dagger, a skull and some coins") if False else dict(id="den-jar", piece="murk jar", role="store", put={"at": "den-basket", "side": "left", "gap": .3}, user=who, why="broken at the lip")],
            d.group("sleep", berth="berth-1", who=who, without=()))
    for i, (u, v, name, want) in enumerate(((.30, .42, "iron dagger", "a dagger set fast in the sap"), (.55, .60, "basket", "a gatherer's basket set fast in the sap"), (.72, .38, "skull", "a skull behind the sap"), (.45, .25, "lantern", "a lantern that went under"))):
        r.stand(f"stuck-{i}", held(name)[0], want, stuck(u, v, -.05)+kn, i*1.2, "things set fast in the wall of sap")
    r.stand("first-tap", held("iron dagger")[0], "the first tap, a bronze spike driven into the braid", np.array([1.46-.52, -1.43-.10, 1.35])+kn, .8, "what the leader came for")
    for i, (p, rad, st) in enumerate((((2.9, -1.4, 3.2), 8.0, .95), ((-2.4, 3.2, 3.0), 6.5, .75), ((-2.0, 3.0, 2.6), 5.0, .45), ((3.6, 1.2, 2.4), 5.5, .4), ((.2, -.2, 4.4), 6.0, .7), ((-.3, -3.9, 2.9), 6.5, .9), ((-3.9, -1.0, 2.0), 4.5, .5), ((4.0, .6, 2.4), 4.5, .5))):
        r.glow(f"sap-{i}", np.array(p)+kn, rad, [1., .72, .36], st*.85, "light in the sap itself")
    sap.pool(f.M, sap.blob(.9, -1.0, .55, 8), .03)
    r.glow("fork", fc+(.9, -1., 1.9), 6.0, [1., .64, .28], .6, "a pool at the fork")
    sap.run(q.M if False else den.M, [(1.2, -2.4, .02), (.4, -1.2, .02), (-.3, -.6, .02)], .12)
    r.glow("den", dc+(.2, -1.2, .8), 5.0, [1., .66, .34], .45, "the last sap in the dead road")
    for i, p in enumerate(((0.9, 7.0, 2.2), (-3.15, 25.3, -2.2), (2.6, 45.4, .6), (-13.6, 34.9, -.6))):
        r.glow(f"seep-{i}", p, 5.5, [1., .74, .44], .42 if i == 1 else .45, "sap that weeps through the wall")
    for w, qs in ((Q[0][1], [(1.0, 6.2, 1.6), (.2, 7.4, 1.5)]), (Q[4][1], [(-3.0, 24.6, .0), (-3.7, 24.2, .0)]), (Q[7][1], [(2.2, 45.5, .0), (3.0, 45.3, .0)]), (Q[6 if False else 7][1], [])):
        if qs:
            sap.drips(w, qs, 4, .5, .06)
    r.lamp("lamp-hollow", cc+(0, 0, 2.62))
    r.door("RootRoad", (0, 0, 0), 0., (0, 1.2, 0, 0.), False, "out to the gatherers' yard", 2.6, 2.6)
    r.gives = [dict(kind="container", what="the gatherers' chest, locked", at=["chest"]), dict(kind="loot", what="a dagger, a basket and a lantern to be cut out of the sap", at=["stuck-0"]), dict(kind="boss", what="a hall six metres high round three braided roots", at=["zone:B"])]
    r.checks = {"fork": (fc).round(2).tolist(), "hollow": (cc-(np.array([math.cos(ang), math.sin(ang), 0])*1.0)).round(2).tolist(), "knot": (kn+(2.6, -4.2, 0)).round(2).tolist(), "den": (dc+(0, -1.6, 0)).round(2).tolist()}
    r.views = {"down the living road": [[.1, 1.2, 1.62], [1.3, 9.0, .6], 19], "where the road forks": [[1.5, 12.0, .45], [2.6, 17.4, -.2], 17], "the gatherers' hollow": [(cc-np.array([math.cos(ang)*2.6, math.sin(ang)*2.6, -1.6])).tolist(), (cc+(1.2, .9, .8)).tolist(), 17], "the hall of the braid": [(kn-TD*9.9+(0, 0, 2.02)).tolist(), (kn+(0, .6, 1.72)).tolist(), 17], "things in the wall of sap": [(kn+(-.4, 2.6, 1.6)).tolist(), (kn+(-2.6, 6.0, 1.6)).tolist(), 24] if False else [(kn+(3.4, 2.6, 1.7)).tolist(), (kn+(-2.2, 5.6, 1.5)).tolist(), 22], "the dead road": [[-2.2, 47.4, -.6], [2.8, 45.4, -.7], 19]}
    r.free = [dict(id="hall", at="zone:B", why="a fight wants its floor"), dict(id="den", at="zone:C", why="something large slept here")]
    r.uses = [dict(use="store", at=cc.round(2).tolist(), size=[4., 4.])]
    return r


def shift(q, c):
    p = q["position"]
    q["position"] = [round(p[0]+float(c[0]), 3), round(p[1]+float(c[1]), 3), round(p[2]+float(c[2]), 3), p[3]]
    return q


def solids_of(m, R=I3, at=(0, 0, 0)):
    """A model's solids as the check reads them: a box for each hull, along its own longest level edge."""
    out = [((np.array(b[:3]) @ R.T+at).tolist(), list(b[3:6]), R @ np.array([[math.cos(b[6]), -math.sin(b[6]), 0], [math.sin(b[6]), math.cos(b[6]), 0], [0, 0, 1.]])) for b in m.boxes]
    for h in m.hulls:
        P = np.asarray(h) @ R.T+at
        best = None
        for t in np.linspace(0, S, 13)[:-1]:
            c, s = math.cos(t), math.sin(t)
            Q = P[:, :2] @ np.array([[c, -s], [s, c]])
            a, b = Q.min(0), Q.max(0)
            v = np.prod(b-a)
            if best is None or v < best[0]:
                best = (v, t, a, b)
        _, t, a, b = best
        c, s = math.cos(t), math.sin(t)
        m2 = np.array([[c, -s], [s, c]]) @ ((a+b)/2)
        z0, z1 = P[:, 2].min(), P[:, 2].max()
        out.append(([float(m2[0]), float(m2[1]), float((z0+z1)/2)], [float(b[0]-a[0]), float(b[1]-a[1]), float(z1-z0)], np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])))
    return out


def hurdle(M, a, b, z0, z1, seed=1, rise=.046):
    """Split rods woven round upright stakes, each course the other way about, their ends left long and ragged."""
    g = rk.rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    o = np.array([-u[1], u[0], 0])
    n = max(3, round(L/.26))
    for i in range(n+1):
        p = a+u*L*i/n
        decks.pole(M, p+(0, 0, z0-.25), p+(0, 0, z1+g.uniform(.02, .16)), .019, .62, 6)
    for k in range(int((z1-z0)/rise)):
        t = np.linspace(-.25, n+.25, 2*n+2)
        d = np.cos(t*math.pi)*(1 if k % 2 else -1)*.026
        z = z0+(k+.5)*rise+.008*np.sin(t*2+k)+g.normal(0, .004)
        r_ = g.uniform(.011, .019)
        tube_ = a+u*(t*L/n)[:, None]+o*d[:, None]+np.array([0, 0, 1.])*z[:, None]
        rk.tube(M, tube_, [r_*.7, r_, r_*.8], 5, rk.STRAND, np.array([.90, .80, .62])*g.uniform(.6, 1.1), tip=True)


# ---- scene 3
def egg_gallery():
    r = Room("EggGallery", "The eggs against the root", "temple", "the egg-minder", "A passage walled with rootlets follows the great root into the bank. The clutch lies at its end in rings of moss, warm against the wood.", "egg-bank")
    d = dress.Dress("root-folk", 31)
    half = lambda q: (0*q+1.75-.25*np.sin(np.clip(q/9, 0, 1)*math.pi), 0*q+3.05-.35*np.sin(np.clip(q/9, 0, 1)*math.pi))
    q = road.road([(0, 0, 0), (0, 3.5, 0), (-1.6, 7.2, -.35), (-2.4, 10.0, -.6)], 21, rk.LIVE, half=half, n=25, hair=16)
    GR = r.deco['GalleryRoot'] = mesh.Mesh()          # the great root itself, near enough to lay a hand on
    roots.great(GR, [(1.9, -.5, .5), (1.55, 3.4, .55), (.05, 7.4, .2), (-.95, 10.2, -.1), (-.72, 12.3, -.32), (-.5, 13.4, -1.5)], [.62, .6, .58, .56, .42, .2], rk.LIVE, seed=22, strands=3, sides=48, n=52, moss=.1)
    r.add("Gallery", q.M, what="the passage between the rootlets")
    r.sol += solids_of(q.M)
    c = np.array([-2.75, 14.55, -.6])
    old_ = road.STRAND
    road.STRAND = rk.MUD          # the bank itself: wet earth, held by what grows through it
    try:
        n = road.chamber(3.9, 4.0, (-S+.08,), 24, np.array([.62, .52, .42]), out=4.6, roots=0, hair=46, mouths=7)
    finally:
        road.STRAND = old_
    M = n.M
    NG = mesh.Mesh()
    roots.great(NG, [(1.4, -5.2, .1), (2.1, -2.2, .35), (2.7, .6, .45), (1.7, 2.9, .6), (-.6, 3.9, 1.4), (-2.6, 3.4, 2.8)], [.6, .62, .66, .62, .55, .5], rk.LIVE*np.array([.72, .58, .44]), seed=26, strands=4, sides=52, n=56, moss=.1)
    NR = mesh.Mesh()          # the nests, a model of their own
    eggs = ("King of the Murkmire.esp:1655ED", "King of the Murkmire.esp:1655EE", "King of the Murkmire.esp:1655EF", "King of the Murkmire.esp:1655EC")
    for i, (x, y, rr, k) in enumerate(((.75, 1.35, .74, 4), (-.75, 2.25, .60, 3), (-1.55, 1.05, .50, 2))):
        gf.nest(NR, (x, y, 0), rr, 30+i)
        for j in range(k):
            t = j*2*math.pi/k+i
            r.stand(f"egg-{i}-{j}", eggs[(i+j) % 4], "an unhatched egg", np.array([x+rr*.36*math.cos(t), y+rr*.36*math.sin(t), .10+.13])+c, t, "it lies on its broad end in the moss")
        g_ = rk.rng(60+i)
        for j in range(24):          # stones and shells laid round each nest by its minder
            t = j*2*math.pi/24
            trade.stone(M, (x+rr*(1.42+.1*math.sin(j*5))*math.cos(t), y+rr*(1.42+.1*math.sin(j*5))*math.sin(t), .02), g_.uniform(.045, .085), g_, np.array([[1.7, 1.6, 1.45], [1.1, 1.05, 1.], [1.5, 1.2, .95]])[int(g_.integers(3))])
    sap.pool(M, sap.blob(.15, -.95, .45, 6), .03)
    sap.drips(M, [(.9, 2.2, 2.4), (-1.5, 2.6, 2.4), (1.9, -.6, 2.4), (-2.2, -.6, 2.4), (.1, -.9, 2.4), (-.4, 1.2, 2.4)], 5, .9, .055)
    hang.creepers(M, lambda u, v: (n.skin((u*2-1)*math.pi, .05+v*.80), n.inward((u*2-1)*math.pi, .05+v*.80)), 40, 3, (.014, .050), rk.LIVE*np.array([.80, .70, .58]), 1., .9, .10)
    g3, ROOTS = rk.rng(303), mesh.Mesh()
    for i in range(24):          # roots that came through the clay: each stands off it, bends of its own, forks, and goes on into the floor
        b_, w_ = g3.uniform(-3.1, 3.1), g3.uniform(-.34, .34)
        if abs((b_+S-.08+math.pi) % (2*math.pi)-math.pi) < .62 and i % 3:
            continue
        t_ = np.linspace(0, 1, 24)
        R_ = g3.uniform(.035, .13)*(1.5 if i % 7 == 0 else 1.)
        aa = b_+w_*t_+.07*np.sin(t_*g3.uniform(6, 11)+i)
        vv = np.clip(1-t_*1.02, .0, .98)*g3.uniform(.80, .97)
        off = R_*(.75+.9*np.sin(t_*g3.uniform(4, 8)+i)**2)
        P_ = n.skin(aa, vv)+n.inward(aa, vv)*off[:, None]
        P_[-1, 2] -= .12
        c_ = rk.LIVE*np.array([.86, .68, .50])*g3.uniform(.62, 1.1)
        rk.tube(ROOTS, P_, [R_*.8, R_, R_*.85, R_*1.15, R_*1.7], 9, rk.STRAND, c_, tip=False)
        for j in range(2):
            k_ = int(g3.integers(4, 15))
            s_ = g3.choice([-1, 1])
            m_ = 23-k_
            a2 = aa[k_]+s_*np.linspace(0, g3.uniform(.14, .38), m_)
            v2 = vv[k_:k_+m_]
            Q_ = n.skin(a2, v2)+n.inward(a2, v2)*(R_*.5+.03*np.sin(np.arange(m_)))[:, None]
            Q_[0] = P_[k_]
            rk.tube(ROOTS, Q_, [R_*.6, R_*.42, R_*.3, R_*.12], 7, rk.STRAND, c_*.9, tip=True)
    face_ = lambda a_, h_: (n.skin(a_/3.9, np.clip(h_/3.4, .01, .97)), n.inward(a_/3.9, np.clip(h_/3.4, .01, .97)))
    GM = mesh.Mesh()          # the mat of living roots over the earth, forked and forked again
    for i in range(57):
        a_ = (g3.uniform(-3.05, 3.05) if i % 3 else g3.uniform(.6, 2.9))*3.9
        if abs((a_/3.9+S-.08+math.pi) % (2*math.pi)-math.pi) < .66:
            continue
        rk.gripping.grip(GM, face_, (a_, g3.uniform(1.5, 3.1)), rk.ROOT_, g3.uniform(.012, .042), g3.uniform(1.2, 2.6), (g3.normal(0, .5), -1), (0, -.6), 900+i, 4, 2 if i % 3 == 0 else 1, .36, .3, col=rk.LIVE*np.array([.80, .66, .50])*g3.uniform(.6, 1.15), moss=.35, near=i % 2 == 0)
    r.deco["NestMat"] = mesh.Mesh().add(GM, tuple(c), 0.)
    WM = mesh.Mesh()
    hang.cushions(M, 150, (.06, .24), (rk.MUD,), up=-.55, seed=15, into=WM, drift_=.5, keep=lambda p: p[2] > .15 and p[2] < 2.9 and math.hypot(p[0], p[1]) > 2.6)
    r.deco["NestWallMoss"] = mesh.Mesh().add(WM, tuple(c), 0.)
    hang.charms(NR, n.skin(2.75, .62)+n.inward(2.75, .62)*.12, n.skin(2.05, .60)+n.inward(2.05, .60)*.12, 10, .75, 4, size=1.8)
    hang.charms(NR, n.skin(1.95, .56)+n.inward(1.95, .56)*.2, n.skin(1.25, .56)+n.inward(1.25, .56)*.2, 9, .7, 14, size=1.8)
    hang.charms(NR, n.skin(1.15, .60)+n.inward(1.15, .60)*.12, n.skin(.55, .62)+n.inward(.55, .62)*.12, 6, .45, 5, size=1.8)
    hang.litter(M, (0, 0, .01), 3.0, 70, 6, (.8, .9, .5))
    r.add("NestRoom", M, c, 0, "the nest room")
    a = 3.75
    A = r.zone(c[2], c[0]-a, c[1]-a, c[0]+a, c[1]+a, 3.2, 40)
    p, w = np.array([-2.98, -1.55, 0]), np.array([.89, .46])
    r.res.append(shift(gf.shelf(M, "ledge", p, w/np.linalg.norm(w), 1.25, 1.0, .36, 8), c))
    p, w = np.array([1.75, -2.75, 0]), np.array([-.54, .84])
    r.res.append(shift(gf.bench(M, "seat", p, w/np.linalg.norm(w), 1.3, .44, .44, 9), c))
    r.sol += solids_of(M, I3, c)
    who = "the egg-minder"
    r.dress([dict(id="care", role="goods", put={"on": "ledge"}, goods="offerings", items=d.items(["@egg:5"]), owner=who, amount="some", why="a bowl, a bone flute and a turtle doll for the unhatched"),
             dict(id="moss-1", piece="fish basket", role="store", put={"fills": r.spot("moss-spot", *(c[:2]+3.0*np.array([math.cos(2.72), math.sin(2.72)])), c[2], 2.72+math.pi, .9, .8)}, user=who, why="fresh moss, changed at each new moon"), dict(id="water", piece="wide jar", role="store", put={"fills": r.spot("water-spot", *(c[:2]+3.0*np.array([math.cos(4.12), math.sin(4.12)])), c[2], 4.12+math.pi, .55, .55)}, user=who, why="warm water from the pool below"),
             dict(id="gifts", piece="small chest", role="container", put={"fills": r.spot("gift-spot", *(c[:2]+2.95*np.array([math.cos(3.15), math.sin(3.15)])), c[2], 3.15+math.pi, .78, .52)}, owner=who, contents="household", lock=1, must=True, why="hatching gifts, a bead for each egg")])
    for i, (x, y, z, rad, st) in enumerate(((.15, -.95, 1.6, 3.8, .5), (1.9, .4, 1.9, 3.0, .32), (-1.6, 2.2, 1.9, 3.0, .34))):
        r.glow(f"sap-{i}", np.array([x, y, z])+c, rad, [1., .64, .28], st, "drops of sap that light the moss")
    for i, p in enumerate(((-.2, 3.2, 2.1), (-1.8, 7.8, 1.6))):
        r.glow(f"seep-{i}", p, 4.6, [1., .62, .28], .45, "sap between the rootlets")
    sap.drips(q.M, [(-.3, 3.2, 2.0), (-1.9, 7.8, 1.6), (-.6, 5.4, 1.9)], 7, .5, .05)
    hang.creepers(q.M, lambda u, v: (q.skin(u*q.L, .12+v*1.3), q.inward(u*q.L, .12+v*1.3)), 34, 8, (.010, .035), rk.LIVE*.95, 1., .8, .35)
    hang.creepers(q.M, lambda u, v: (q.skin(u*q.L, math.pi-.12-v*1.3), q.inward(u*q.L, math.pi-.12-v*1.3)), 34, 9, (.010, .035), rk.LIVE*.95, 1., .8, .35)
    FR_ = r.deco["NestFloor"] = mesh.Mesh()          # the floor as the sap and the damp have made it: roots that run through it, wet hollows, moss
    gf_ = rk.rng(811)
    for i in range(46):
        b_, r0_ = gf_.uniform(-3.1, 3.1), gf_.uniform(1.3, 3.6)
        l_, w_, k_ = gf_.uniform(.7, 2.2), gf_.uniform(-.9, .9), gf_.uniform(.010, .042)
        t_ = np.linspace(0, 1, 13)
        h_ = b_+math.pi+gf_.uniform(-.9, .9)+w_*t_+.35*np.sin(t_*7+i)
        xy = np.array([r0_*math.cos(b_), r0_*math.sin(b_)])+np.cumsum(np.stack([np.cos(h_), np.sin(h_)], 1)*l_/13, 0)
        if min(math.hypot(x_-u_, y_-v_)-q_ for x_, y_ in xy for u_, v_, q_ in ((.75, 1.35, 1.1), (-.75, 2.25, .95), (-1.55, 1.05, .85), (.15, -.95, .62))) < 0 or np.hypot(*xy.T).max() > 3.7:
            continue
        L_ = np.column_stack([xy, k_*(.35+.55*np.sin(t_*9+i))])
        L_[[0, -1], 2] = -k_*1.3
        rk.tube(FR_, L_+c, [k_*.7, k_, k_*.8, k_*.5, k_*.2], 7, rk.STRAND, rk.LIVE*np.array([.84, .70, .54])*gf_.uniform(.7, 1.1), tip=True)
    for i in range(60):
        x_, y_ = gf_.normal(0, 1.9), gf_.normal(.2, 1.8)
        if 1.0 < math.hypot(x_, y_) < 3.5 and math.hypot(x_-.15, y_+.95) > .75:
            hang.pad_(FR_, np.array([x_, y_, -.005])+c, gf_.uniform(.05, .17), gf_, (1.1, 1.05, .9), .22)
    for i, (x_, y_, r_) in enumerate(((1.0, -1.9, .20), (-.9, -.5, .16), (1.25, -.5, .13), (-.5, -2.0, .15))):
        sap.pool(FR_, sap.blob(x_+c[0], y_+c[1], r_, 30+i, 1.7, i*1.1), c[2]+.016)
    F = r.deco["NestFit"] = mesh.Mesh()          # (what hangs in the air of it is taken out below)
    F2 = lambda x, y, z=0.: np.array([x, y, z])+c
    trade.creel(F, F2(-2.15, 1.75), .27, .46, "fern", 3)
    trade.creel(F, F2(-2.75, .55), .20, .30, "moss", 5)
    r.sol += [axis_box(F2(-2.15, 1.75, .23), (.5, .5, .46)), axis_box(F2(-2.75, .55, .15), (.4, .4, .3))]
    g_ = rk.rng(77)
    for i in range(150):          # river stones and pale shell that the bank holds between its roots
        u, v = g_.uniform(-3.1, 3.1), g_.uniform(.03, .62)
        if abs((u+S-.08+math.pi) % (2*math.pi)-math.pi) < .62:          # not where the way comes in
            continue
        trade.stone(F, n.skin(u, v)+n.inward(u, v)*.02+c, g_.uniform(.03, .11), g_, np.array([(1.25, 1.12, .95), (.80, .74, .66), (1.05, .78, .58), (.62, .62, .60)])[i % 4])
    for i in range(26):
        t = g_.uniform(0, 6.28)
        q_ = g_.uniform(2.6, 3.5)
        trade.stone(F, F2(q_*math.cos(t), q_*math.sin(t), .02), g_.uniform(.03, .07), g_, (1.1, 1., .85))
    for i in range(5):          # what has run from the pool and set
        a_ = i*1.3+.4
        sap.run(M, [(.15+.40*math.cos(a_), -.95+.40*math.sin(a_), .045), (.15+.6*math.cos(a_+.2), -.95+.6*math.sin(a_+.2), .02), (.15+.8*math.cos(a_+.1), -.95+.8*math.sin(a_+.1), .012)], .014, i)
    HAIR = mesh.Mesh()
    wall_ = lambda a_, h_: (n.skin(a_/3.9, np.clip(h_/5.2, .0, .99)), n.inward(a_/3.9, np.clip(h_/5.2, .0, .99)))          # the clay as a face: along it, up it
    g5 = rk.rng(515)
    for i in range(26):          # finer ones between the great, that grip the clay, fork and thin to hair
        a_ = -12.2+24.4*(i+g5.uniform(.2, .8))/26
        if abs((a_/3.9+S-.08+math.pi) % (2*math.pi)-math.pi) < .60:
            continue
        rk.gripping.grip(HAIR, wall_, (a_, g5.uniform(2.6, 4.2)), rk.ROOT_, g5.uniform(.016, .046), g5.uniform(1.6, 3.4), seed=300+i, forks=3, depth=1, wander=.34, grip=.25, col=rk.LIVE*np.array([.92, .72, .52])*g5.uniform(.7, 1.1), hair=i % 2 == 0)
    earth_ = lambda x_, y_: (np.array([x_, y_, .018*math.sin(x_*2.7)*math.sin(y_*2.2)]), np.array([0, 0, 1.]))
    for i in range(22):          # and over the floor, trodden into it
        b_ = i*2.4
        rk.gripping.grip(HAIR, earth_, (3.3*math.cos(b_), 3.3*math.sin(b_)), rk.ROOT_, g5.uniform(.008, .020), g5.uniform(1.2, 2.8), (-math.cos(b_+.6), -math.sin(b_+.6)), (-.3*math.cos(b_), -.3*math.sin(b_)), 400+i, 2, 1, .30, .9, col=rk.LIVE*np.array([.86, .68, .48])*g5.uniform(.6, 1.), hair=False)
    g9, NM = rk.rng(909), mesh.Mesh()
    for i in range(70):          # moss that has taken the clay between the roots, and leaves that blew in
        u_, v_ = g9.uniform(-3.1, 3.1), g9.uniform(.02, .70)
        p_, o_ = n.skin(u_, v_), n.inward(u_, v_)
        s_ = rk.unit(np.cross((0, 0, 1.), o_))
        t_ = g9.uniform(.18, .55)
        rk.card(NM, p_+o_*.03-(0, 0, t_*.4), s_*t_*.9, (0, 0, t_*.8), "mat", np.array((.30, .33, .17))*g9.uniform(.55, 1.05), bend=.05, out=o_)
    for i in range(420):
        q_, b_ = 3.6*math.sqrt(g9.random()), g9.uniform(0, 6.28)
        x_, y_, h_ = q_*math.cos(b_), q_*math.sin(b_), g9.uniform(0, 6.28)
        if math.hypot(x_-.15, y_+.95) < .62:
            continue
        d_ = np.array([math.cos(h_), math.sin(h_), 0])*g9.uniform(.03, .075)
        hang.straw(NM, [np.array([x_, y_, .008])-d_, np.array([x_, y_, .020]), np.array([x_, y_, .010])+d_], [.008, .034, .004], np.array([(1.0, .66, .36), (.80, .58, .34), (.58, .62, .30)][i % 3])*g9.uniform(.5, 1.), row="bark")
    GR.add(NG, tuple(c), 0.)
    r.sol += solids_of(GR)
    r.deco["NestRings"] = mesh.Mesh().add(NR, tuple(c), 0.)
    r.sol += solids_of(r.deco["NestRings"])
    r.deco["NestMoss"] = mesh.Mesh().add(NM, tuple(c), 0.)
    r.deco["NestHair"] = mesh.Mesh().add(HAIR, tuple(c), 0.)
    r.deco["NestRoots"] = mesh.Mesh().add(ROOTS, tuple(c), 0.)
    r.door("EggGallery", (0, 0, 0), 0., (0, 1.2, 0, 0.), False, "out to the bank", 2.6, 2.6)
    r.gives = [dict(kind="gift", what="the Egg-Minder's thanks for clearing the passage", at=["seat"]), dict(kind="container", what="a small box of hatching gifts", at=["gifts"])]
    r.checks = {"nests": (c+(-.2, -.2, 0)).round(2).tolist(), "passage": [-1.6, 7.2, -.35]}
    r.views = {"between the rootlets": [[-.35, 1.0, 1.62], [-1.4, 8.0, .8], 19], "the clutch": [(c+(-.5, -3.3, 1.6)).tolist(), (c+(.2, 1.8, .55)).tolist(), 17]}
    r.free = [dict(id="hush", at=A, why="nobody sets a thing down near the clutch"), *[dict(id=f"root-{w}", at=A, wall=w, why="the wall is the living root, and nothing is hung on it") for w in "nesw"]]
    r.uses = [dict(use="pray", at=c.round(2).tolist(), size=[5., 5.])]
    r.people = [dict(who=who, at="seat", side="front", does="sits with the eggs")]
    return r


def minder_ball():
    """The egg-minders' room is the Root-Folk's own woven ball, let into the ground: the same form as those that hang in the trees."""
    return hung.Basket(3.0, 4.7, ribs=18, hides=(2, 5, 7, 10, 13, 15), floor=.80, seed=7, wick=MINDER)


def minder_lodge():
    r = Room("MinderLodge", "The egg-minders' woven room", "home", "the egg-minder", "A woman who minds the eggs and the hunter who feeds her share one round woven room, held to the bank by living roots.", "egg-bank")
    b = minder_ball()
    b.step = .046          # the widest of the woven rooms: its withies a little stouter
    M = b.inside()
    r.deco["MinderWeave"] = b.weave
    r.deco["MinderSeams"] = b.seams
    a = b.apothem
    d = dress.Dress("root-folk", 41)
    A = r.zone(0, -a, -a, a, a, 2.8, 3.31*a*a)
    who = "the egg-minder"
    for i, k in enumerate((2, 4)):
        p, n = side(k, a-max(.0, 1.12-.414*a)-.05)
        r.res.append(gf.bunk(M, f"berth-{i+1}", p, n, 2.12, .95, .40, 11+i))
        r.dress(d.group("sleep", berth=f"berth-{i+1}", who=(who, "the hunter")[i]))
    p, n = side(0, a)
    r.res.append(gf.shelf(M, "ledge", p, n, 1.4, 1.10, .34, 5))
    r.dress([dict(id="cures", role="goods", put={"on": "ledge"}, goods="for sale", items=d.items(["@herb:3", "@egg:2", "Keshu: From Egg to Adolescence"]), owner=who, amount="full", why="herbs and a bowl: she sells cures for fever and bite; the book is the one she was taught from"),
             dict(id="chest", piece="small chest", role="container", put={"fills": r.by("chest-spot", 0, a, -.35, 0, .75, .52, off=.12)}, owner=who, contents="household", lock=0, must=True, why="what the two of them own"), dict(id="jar", piece="tall jar", role="store", put={"fills": r.by("jar-spot", 7, a, .45, 0, .55, .55, off=.16)}, user=who, why="water from the pool of sap, for the moss"),
             dict(id="moss", piece="lidded basket", role="store", put={"fills": r.by("moss-spot", 5, a, .0, 0, .5, .55, off=.16)}, user=who, why="dry moss"), dict(id="stool", piece="stool", role="seat", put={"fills": r.by("stool-spot", 0, a, .55, 0, .45, .5, off=.35)}, user=who, why="the one good stool"),
             dict(id="over-0", piece="long-stemmed herb bunch", role="dressing", put={"over": A, "where": [.74, .72], "foot": 1.98}, why="tied to dry"), dict(id="over-1", piece="resin strings", role="dressing", put={"over": A, "where": [.70, .30], "foot": 1.98}, why="for sealing a cracked shell")])
    r.lamp("lamp-0", (0, 0, 3.0))
    MS = r.deco['MinderStrings'] = mesh.Mesh()
    W = lambda q, z, o=.09: on_wall(b, q, z, o)[0]
    hang.mobile(MS, W(2.52, 2.55, .30), 6, .8, .14, 4, .4)
    hang.mobile(MS, W(1.18, 2.6, .35), 4, .6, .10, 5)
    hang.pegs(M, W(.92, 1.85), W(.42, 1.85), 4, 26, .42)
    hang.charms(MS, W(2.95, 2.2, -.12), W(2.25, 2.25, -.12), 9, .75, 27, size=1.9)
    for i, (q, w) in enumerate(((3.05, .25), (2.0, -.30), (1.45, .22), (-.42, .25), (3.75, -.2))):          # the roots that clasp the room from outside have come through its weave
        z = np.linspace(2.75, .02, 26)
        P = np.array([W(q+w*(1-v/2.75)+.05*math.sin(v*3.1+i)+.022*math.sin(v*8.3+2*i), v, .05+.05*math.sin(v*3+i)**2) for v in z])
        P[0] = W(q, 2.85, -.15)
        hang.creepers(F_ if False else M, lambda u, v, q=q, w=w: (W(q+w*(1-v)+(u-.5)*.5, .05+v*2.6, .02), on_wall(b, q, 1.5)[1]), 5, 90+i, (.006, .016), rk.LIVE*np.array([.8, .7, .54]), 1., .8, .5)
        rk.tube(M, P, np.array([.07, .085, .075, .06, .08])*.9, 9, rk.STRAND, rk.LIVE*np.array([.9, .86, .74]), tip=False)
        for j in (8, 12, 17):
            k = -1 if (i+j) % 2 else 1
            rk.tube(M, [P[j], W(q+w*(1-z[j]/2.75)+k*.16, z[j]-.35, .05), W(q+w*(1-z[j]/2.75)+k*.24, z[j]-.8, .03)], [.04, .03, .010], 5, rk.STRAND, rk.LIVE*.8)
    F = r.deco["MinderLodgeFit"] = mesh.Mesh()
    trade.mat(F, (-.05, -.25, .002), .0, 1.3, 2.1, "straw", 5, "red", figure="brown")
    for i, q_ in enumerate(q for q in r.res if q["role"] == "berth"):
        throw(r, r.deco.setdefault(r.name+"Cloth", mesh.Mesh()), q_, 41+i, ((.52, .34, .22), (.40, .34, .24))[i], ((.84, .70, .46), (.78, .62, .36))[i])
    fur(r, F, next(q for q in r.res if q["role"] == "berth"), -.3, 41, (.52, .40, .30))
    p, _ = side(1, a)
    trade.creel(F, (p[0]*.84, p[1]*.84, 0), .24, .36, "moss", 5)
    q_ = side(7, a)[0]
    trade.creel(F, (q_[0]*.62, q_[1]*.92, 0), .17, .30, "fern", 6)
    r.sol_more = [axis_box((p[0]*.84, p[1]*.84, .18), (.48, .48, .36)), axis_box((q_[0]*.62, q_[1]*.92, .15), (.34, .34, .3))]
    r.stand("egg-sick", "King of the Murkmire.esp:1655ED", "egg", (p[0]*.84, p[1]*.84, .36), .4, "a cold egg, kept by her bed till it is warm")
    for i, (q, z) in enumerate(((.95, 2.52), (.80, 2.40), (.64, 2.5), (.48, 2.42), (.30, 2.5), (.12, 2.42), (3.4, 2.4), (3.6, 2.35))):
        rk.wand(F, [W(q, z, -.22), W(q, z, .05)+(0, 0, .03), W(q, z, .13)+(0, 0, .015), W(q, z, .17)+(0, 0, .04)], [.013, .012, .010, .007], row="bark", sides=5, col=.7)
        hang.bunch(F, W(q, z, .13), kind=("HungHackle", "HungFrond", "HungBloom", "HungSwampLeaf", "HungMoss")[i % 5])
    hang.tray(F, W(3.05, 1.75, .06), on_wall(b, 3.05, 1.75)[1], .20, "straw")
    hang.litter(F, (0, .2, .004), 1.9, 240, 12)
    gm = rk.rng(13)
    for i in range(70):          # moss that fell from the nests she carries
        x_, y_ = gm.normal(.6, .7), gm.normal(.7, .7)
        if math.hypot(x_, y_) < a-.3:
            hang.tuft(F, (x_, y_, .006), gm.uniform(.018, .035), 6, gm, (.34, .40, .16), spread=1.8, w=.014)
    finish_basket(r, b, M, a)
    r.doors[-1]["what"] = "out to the bank"
    r.gives = [dict(kind="trade", what="cures for fever and snakebite", at=["ledge"])]
    r.views = {"from the mouth": [[.55, -a+.35, 1.6], [-.3, 1.4, .95], 15]}
    return r


def sedge_lodge():
    r = Room("SedgeLodge", "The Sedge-Wardens' long lodge", "home", "the weaver", "Four Wardens guard the young Hist from here and weave while they wait. The light falls through the canes in stripes.", "egg-bank")
    l = lodge.Lodge(5.6, 8.2, 3.8, seed=2)
    M = l.inside()
    r.deco["SedgeCanes"] = l.weave
    d = dress.Dress("sedge-wardens", 43)
    A = r.zone(0, -4.1, -2.8, 4.1, 2.8, 2.7, 46)
    r.sol = list(l.sol)
    who = "the weaver"
    r.dress(d.group("weaver", wall="n", zone=A, along=.38, side="right", dyes=.70, who=who, without=("loom", "half")),
            [dict(id=f"bed-{i+1}", piece="sleeping pallet", role="bed", put={"against": "e", "in": A, "along": q}, user=("the captain of the Wardens", "the archer")[i], must=True, why=("nearest the door: she sleeps light", "his bow hangs over it")[i]) for i, q in enumerate((.0, 1.0))],
            [dict(id="bed-3", piece="sleeping pallet", role="bed", put={"against": "w", "in": A, "along": .97}, user=who, must=True, why="the weaver's, out of the draught")],
            d.group("chest", wall="e", zone=A, along=.5, who=who), d.group("wall weave", wall="w", zone=A, along=.66), d.group("nets", wall="w", zone=A, along=.25),
            d.group("buyer", wall="w", zone=A, along=.12, who="the archer"),
            [dict(id="shields", piece="shield stand", role="dressing", put={"against": "s", "in": A, "along": .74}, user="the captain of the Wardens", why="woven shields faced with hide, ready by the door"),
             dict(id="baskets", role="goods", put={"against": "s", "in": A, "along": .28}, goods="for sale", items=d.items(["@weave:3", "basket", "The Making of Wading Nests"]), owner=who, amount="some", wide=1.0, why="baskets for sale, nested by size, and the book the weaver argues with")])
    hang.hanks(M, (-3.1, 1.15, 2.92), (2.2, 1.15, 2.92), 15, .55, 3)
    rk.wand(M, [(-3.3, 1.15, 2.93), (2.4, 1.15, 2.93)], .018, row="bark", sides=5, col=.75)
    for i, (y, z, rad, dye) in enumerate(((-.9, 1.95, .27, "straw"), (-.25, 2.25, .22, "green"), (.45, 1.9, .30, "brown"), (.2, 1.45, .18, "straw"))):
        hang.hat(M, (4.02, y, z), (-1, 0, 0), rad, dye)
    for i, (x, z, r_, l_) in enumerate(((1.35, 2.15, .15, .74), (1.74, 2.2, .095, .42), (2.10, 2.12, .125, .58))):
        hang.trap(l.weave, (x, 2.46, z), (x+.02, 2.50, z-l_), r_)
        rk.wand(M, [(x, 2.50, z), (x, 2.42, z+.3)], .006, row="rope", sides=3)
    hang.hammock(M, (3.98, -2.35, 1.75), (2.35, -2.62, 1.75), .8, .55, 5, "straw", "green")
    hang.zigzag(M, (1.95, -.62), (3.0, -.62), .12, 1.45, ("green", "straw", "black", "straw"), seed=6)
    for i, (x, y, h, dye) in enumerate(((-3.95, 2.55, 1.6, "straw"), (-3.72, 2.62, 1.35, "green"), (-3.98, 2.25, 1.45, "brown"))):
        hang.rolled(M, (x, y, .01), (x-.04, y+.03, h), .10, dye)
    hang.litter(M, (-.8, 1.9, .004), .85, 70, 7)
    hang.litter(M, (.6, .2, .004), 2.4, 90, 8)
    hang.hanks(M, (-3.3, -.62, 3.10), (3.3, -.62, 3.10), 13, .42, 23, ("straw", "straw", "brown", "green"))
    rk.wand(M, [(-3.5, -.62, 3.11), (3.5, -.62, 3.11)], .018, row="bark", sides=5, col=.75)
    SB = r.deco["SedgeBeds"] = mesh.Mesh()          # two beds of reeds, one over the other, slung out of the way of the day's work
    hang.slung(SB, (3.96, -.35, 2.20), (2.95, 2.48, 2.24), .78, .30, 25, "straw")
    hang.slung(SB, (3.90, -.20, 2.72), (2.98, 2.40, 2.72), .72, .24, 26, "brown")
    r.deco['SedgeLodgeIn'] = mesh.Mesh()
    hang.pegs(r.deco['SedgeLodgeIn'], (1.0, 2.60, 1.95), (-.35, 2.60, 1.95), 7, 26, .36)
    sp = lambda i, x, y, look, w, d: r.spot(i, x, y, 0, look, w, d)
    r.dress([piece_("urn", "woven urn", sp("urn-spot", -2.35, 2.2, -S, .95, .8), "sedge seed, for the banks that are bare", who),
             ])
    for i, (x, y) in enumerate(((-3.42, 2.5), (-1.98, 2.55))):          # bundles waiting for the loom
        hang.sheaf(M, (x, y, .0), 1.0+.1*i, .15, ("green", "straw", "brown")[i], 30+i)
    F = r.deco["SedgeLodgeFit"] = mesh.Mesh()
    r.res.append(trade.loom(F, "loom", (-.95, 2.12, 0), -S, 1.5, 1.78, .60, seed=3))
    r.sol.append(axis_box((-.95, 2.12, .9), (1.7, .62, 1.8)))
    for i, (x, y, rr, hh, fill) in enumerate(((3.12, 2.42, .16, .26, "none"), (2.72, 2.44, .19, .32, "withies"))):          # nested under the traps
        trade.creel(F, (x, y, 0), rr, hh, fill, 90+i)
        r.sol.append(axis_box((x, y, hh/2), (2*rr, 2*rr, hh)))
    for i, (x, y, yaw, w_, l_, dye, hem) in enumerate(((-.2, -1.05, .05, 1.25, 2.1, "straw", "brown"), (2.85, -.85, -.03, 1.0, 1.7, "straw", "green"), (-2.75, .55, .04, 1.0, 1.7, "brown", "red"), (-2.75, -1.35, .0, 1.0, 1.7, "straw", "brown"), (-.95, 1.12, .02, .9, 1.7, "straw", "dark"))):
        trade.mat(F, (x, y, .002), yaw, w_, l_, dye, 20+i, hem)
    fire = trade.firebowl(F, (1.35, .32, 0), .33, 4)
    r.sol.append(axis_box((1.35, .32, .13), (.8, .8, .26)))
    r.fires.append(dict(id="bowl", kind="brazier", at=[round(float(v), 3) for v in fire], width=.56, light=True, shadow=False, own_logs=True, fixture=PRE+"SedgeLodgeFit"))
    for i, (x, y, rr, h, fill) in enumerate(((1.42, 2.46, .18, .52, "withies"), (-2.95, 2.45, .20, .60, "mats"))):
        trade.creel(F, (x, y, 0), rr, h, fill, 40+i)
        r.sol.append(axis_box((x, y, h/2), (2*rr, 2*rr, h)))
    hang.litter(F, (1.0, 1.2, .004), 1.6, 190, 28)
    hang.litter(F, (-.4, -.5, .004), 2.6, 300, 31)
    TU = mesh.Mesh()
    for i in range(3):          # rushes soaking in a dug-out trough by the loom, and a bundle beside it
        rk.tube(TU, [(.62+.0*i, 1.02+.17*i, .17), (1.0, 1.04+.17*i, .145), (1.42, 1.02+.17*i, .17)], [.085, .10, .085], 9, rk.HEART, .62+.1*i, tip=True)
    for e_ in (.60, 1.44):
        rk.tube(TU, [(e_, .96, .20), (e_, 1.20, .17), (e_, 1.44, .20)], [.07, .09, .07], 8, rk.HEART, .7, tip=True)
    gs = rk.rng(97)
    for i in range(70):
        y_ = gs.uniform(1.04, 1.36)
        hang.straw(TU, [(.66+gs.uniform(0, .2), y_, .24), (1.0, y_+gs.normal(0, .03), .26+gs.uniform(0, .05)), (1.38+gs.uniform(-.1, .2), y_+gs.normal(0, .04), .25)], [.006, .010, .004], np.array(hang.DYE[("green", "straw")[i % 3 == 0]])*gs.uniform(.6, 1.))
    F.add(TU, (-2.92, .15, 0), 0.)
    r.sol.append(axis_box((-1.9, 1.35, .15), (1.0, .6, .3)))
    hang.shavings(F, (.35, 1.75, .004), .4, 30, 29, .01, (1.4, 1.3, .9))
    for i, (x_, y_, q_) in enumerate(((3.504, 1.726, 0.), (3.502, -1.724, 0.), (-3.59, 1.244, math.pi))):          # each bed as its warden left it
        throw(r, r.deco.setdefault("SedgeCloth", mesh.Mesh()), dict(position=(x_, y_, -.06, q_), extent=(1.86, .86)), 81+i, ((.30, .36, .22), (.50, .32, .20), (.36, .32, .24))[i], ((.78, .66, .40), (.80, .66, .42), (.74, .62, .40))[i])
    lodge_end(r, l, M, 2.8)
    r.gives = [dict(kind="trade", what="pelts bought, woven baskets sold", at=["table", "baskets"]), dict(kind="teacher", what="Archery from the archer", at=["bed-2"])]
    r.views = {"from the door": [[-.4, -2.3, 1.62], [.9, 2.2, 1.1], 15], "at the loom": [[3.0, -1.5, 1.6], [-2.6, 1.6, 1.0], 17]}
    return r


def lodge_end(r, l, M, w):
    r.add(r.name+"In", M, what="the inside of the woven lodge")
    r.door(r.name, (0, -w, 0), 0., (0, -w+1.0, 0, 0.), False, "out under the lifted thatch")
    for i, x in enumerate((-l.l*.24, l.l*.24)):
        r.lamp(f"lamp-{i}", (x, .2, l.h-.42))
    for i, (x, y) in enumerate(((-l.l/2+.4, 0), (l.l/2-.4, 0), (0, w-.4))):
        r.glow(f"stripes-{i}", (x, y, 1.4), 4.0, [1., .93, .74], .5, "daylight between the canes", "daylight")
    r.checks = {"middle": [0, 0, 0]}
    r.uses = [dict(use="sit", at=[0, 0, 0], size=[2.4, 1.4]), dict(use="sleep", at=[l.l/2-1.2, 0, 0], size=[2., 3.])]
    r.free = [dict(id="mat-floor", at="zone:A", why="people sit on the mat, in the stripes of light")]


# ---- scene 4
def stem_lodging():
    a = 3.0
    r = Room("StemLodging", "The boatmen's lodging in the stem", "inn", "the lodging-keeper", "River crews sleep in two rooms sawn one over the other in the living stem. The walls grow back, so the saws are never put away.", "three-caps")
    c = cell.Cell(a, 2, windows=caps_.WIN, stair=(7, 3), seed=6, flesh=True).build()
    M, X = c.M, c.deco
    r.deco['StemHung'] = X
    d = dress.Dress("chime-keeper boatmen", 51)
    A, B = r.zone(0, -a, -a, a, a, 2.9, 29), r.zone(3.2, -a, -a, a, a, 2.9, 29)
    p, n = side(3, a)
    r.res.append(gf.shelf(M, "ledge", p, n, 1.3, 1.2, .34, 3))
    keep = "the lodging-keeper"
    r.dress(d.group("gatherer", wall="w", zone=A, along=.98, rack=.02, who="the herb-gatherer"), d.group("saws", wall="n", zone=A, along=.62, dust=.78, who=keep, without=("dust",)),
            [dict(id="counter", piece="narrow workbench", role="table", put={"against": "n", "in": A, "along": .30}, user=keep, must=True, why="where a crew pays and is fed"), dict(id="brew", role="goods", put={"on": "counter"}, goods="kitchen", items=d.items(["bog brew", "tee lel", "bowl", "saltrice flatbread", "crab dumpling"]), owner=keep, amount="full", why="brew, flatbread and a bowl for whoever comes up the stair"),
             dict(id="seat", piece="stool", role="seat", put={"at": "counter", "side": "front", "slide": .5}, user="a boatman", why="for one at a time"), dict(id="shelf-goods", role="goods", put={"on": "ledge"}, goods="for sale", items=d.items(["@cap:3", "@herb:2", "Harvesting Frostbite Spider Venom"]), owner="the herb-gatherer", amount="some", why="caps for sale, the poisonous ones tied with red, and a book on poisons that a crew left in payment")],
            [dict(id="keep-jar", piece="tall jar", role="store", put={"against": "s", "in": A, "along": .98}, user=keep, why="river water, stood till it clears")])
    for i, k in enumerate((3, 5)):
        p, n = side(k, a)
        r.res.append(gf.bunk(M, f"berth-{i+1}", p, n, 2.1, .95, .42, i+3, 3.2))
        r.dress(d.group("sleep", berth=f"berth-{i+1}", who="a boatman"))
    r.dress([dict(id="chest", piece="small chest", role="container", put={"against": "w", "in": B, "along": .5}, owner=keep, contents="stock", lock=1, why="what crews left and never came back for"),
             dict(id="basket", piece="lidded basket", role="store", put={"against": "n", "in": B, "along": .5}, user="a boatman", why="wet gear"), dict(id="jar-up", piece="murk jar", role="store", put={"at": "basket", "side": "right", "gap": .1}, user="a boatman", why="water for the night")],
            [dict(id="lines", role="goods", put={"hung": "n", "in": B, "along": .42, "height": 1.65}, goods="tools", items=d.items(["@river:3"]), owner="a boatman", amount="some", wide=1.0, why="an eel line, a shell and a float"), dict(id="cloak", role="goods", put={"hung": "s", "in": B, "along": .5, "height": 1.6}, goods="clothes", items=dress.Dress("root-folk", 3).items(["cloak", "hat"]), owner="a boatman", amount="few", wide=.9, why="a cloak and a hat, still wet"), dict(id="pack", role="goods", put={"against": "s", "in": B, "along": .5}, goods="stores", items=d.items(["@river:2"]), owner="a boatman", amount="few", wide=1.2, why="a bucket and a lantern")])
    sp = lambda i, k, u, w, dd, z=0.: r.by(i, k, a, u, z, w, dd, off=.10)
    r.dress([piece_("crate-b", "small crate", sp("crate-b-spot", 1, -.55, .46, .36), "candles and hooks", "a boatman"), piece_("cask", "store barrel", sp("cask-spot", 1, .45, .7, .7), "ale for the crews", keep),
             piece_("sack-a", "tied sack", sp("sack-a-spot", 5, .42, .5, .5), "rice", keep)])
    hang.rolled(X, (2.32, 1.30, .01), (2.42, 1.34, 1.15), .09, "straw")
    r.serves = []
    on = lambda k, l, u, z: c.face(k, l)(u, z/3.1)[0]
    F = r.deco["StemFit"] = mesh.Mesh()

    def rail(f, k, l, u0, u1, z, *a, **kw):
        q_ = c.face(k, l)
        p0, p1 = (q_(u, z/3.1)[0]+q_(u, z/3.1)[1]*.03 for u in (u0, u1))
        if np.cross((0, 0, 1.), p1-p0) @ q_(.5, .5)[1] < 0:
            p0, p1 = p1, p0
        f(F, p0, p1, *a, **kw)
    rail(trade.tools, 3, 0, .12, .88, 1.86, 5)
    rail(trade.tools, 5, 0, .15, .60, 1.80, 9, ("saw", "adze", "knife", "drawknife"))
    rail(trade.tools, 2, 1, .2, .8, 1.75, 14)
    rail(hang.pegs, 1, 0, .85, .45, 1.95, 5, 44, .40)
    for i, (k, u, rr, h, fill) in enumerate(((3, -.75, .20, .52, "withies"), (3, .85, .19, .42, "none"))):
        n_ = np.array([math.cos(k*E8), math.sin(k*E8)])
        p_ = n_*(a-.10-rr)+np.array([-n_[1], n_[0]])*u
        trade.creel(F, (*p_, 0), rr, h, fill, 60+i)
        r.sol_more = getattr(r, "sol_more", [])+[axis_box((*p_, h/2), (2*rr, 2*rr, h))]
    n_, e_ = np.array([math.cos(2*E8), math.sin(2*E8), 0]), np.array([-1., 0, 0])
    for i, (o_, z_) in enumerate(((.12, .10), (.33, .10), (.22, .27))):          # rolled mats for a crew that finds no berth
        q_ = n_*(a-.05-o_)+e_*.0+(0, 0, z_)
        hang.rolled(F, q_+(-.10, 0, 0), q_+(1.05, 0, 0), .095, ("straw", "brown", "straw")[i])
    r.sol_more.append(axis_box((.47, a-.28, .18), (1.15, .42, .36)))
    g_ = rk.rng(71)
    for x_, y_, r_, n_ in ((1.55, .55, .55, 520), (1.25, -.95, .45, 380), (-1.75, .95, .5, 380), (.55, 1.95, .40, 260)):          # bedding straw shaken out of the mats, in heaps
        for i in range(n_):
            q_, b_, h_ = r_*abs(g_.normal(0, .5)), g_.uniform(0, 6.28), g_.uniform(0, 6.28)
            z_ = .010+.11*max(0, 1-(q_/r_)*1.5)*g_.random()
            d_ = np.array([math.cos(h_), math.sin(h_), g_.uniform(-.12, .12)])*g_.uniform(.05, .13)
            p_ = np.array([x_+q_*math.cos(b_), y_+q_*math.sin(b_), z_])
            hang.straw(F, [p_-d_, p_+(0, 0, .012), p_+d_], [.006, .009, .004], np.array([1., .80, .50])*g_.uniform(.55, 1.05))
    trade.mat(F, (-.35, .35, .006), .5, 1.2, 2.0, "straw", 12, "green")
    trade.mat(F, (.75, -1.05, 3.206), S, 1.0, 1.9, "brown", 13)
    hang.litter(F, (1.0, 1.0, .006), 1.5, 90, 61, (1.2, 1.05, .75))
    hang.shavings(F, (-.9, 2.15, .006), .7, 90, 62, .01, (1.5, 1.35, 1.05))
    for i, (z_, l_) in enumerate(((.10, .9), (.10, .8), (.26, .85))):          # split cane tied in bundles for the walls' lathing
        q_ = np.array([-1.35-.0*i, -2.35+.21*(i % 2)+.1*(i == 2), z_])
        hang.sheaf(F, q_, .9, .10, ("straw", "brown", "straw")[i], 80+i) if False else hang.rolled(F, q_, q_+(l_, .05, 0), .085, ("brown", "straw", "brown")[i])
    for i, (k_, l_, u_, z_) in enumerate(((3, 0, .06, 2.5), (3, 0, .95, 2.45), (1, 0, .10, 2.5), (5, 0, .96, 2.45), (2, 0, .06, 2.5))):          # herbs where the lamp's heat rises
        hang.bunch(F, on(k_, l_, u_, z_)*(.93, .93, 1), kind=("HungHackle", "HungBloom", "HungSwampLeaf", "HungFrond", "HungHackle")[i])
    hang.hammock(X, on(1, 0, .15, 1.75), on(2, 0, .25, 1.8), .8, .45, 3, "brown", "amber")
    CL = r.deco["StemCloth"] = mesh.Mesh()          # patched sail cloth hung up to dry, and what climbs the corners
    for i_, (k_, u_, w_, l_, col_) in enumerate(((2, .47, .30, .95, (.44, .36, .27)), (2, .33, .26, .80, (.56, .46, .30)), (3, .07, .30, 1.05, (.36, .33, .26)))):
        q_ = c.face(k_, 0)
        p_, o_ = q_(u_, 1.92/3.1)
        e_ = np.cross((0, 0, 1.), o_)
        A_, B_ = p_+o_*.09-e_*w_/2, p_+o_*.09+e_*w_/2
        rk.wand(CL, [A_-e_*.07, B_+e_*.07], .013, row="bark", sides=5, col=.7)
        for v_ in (A_, B_):
            rk.wand(CL, [v_-o_*.12, v_+o_*.03+(0, 0, .02)], .012, row="bark", sides=5, col=.6)
        drape.curtain(CL, A_, B_, l_, rk.WEAVE, col_, 10., .055, .0, 20+i_, "sacking", rk.FIBRE, out=o_)
    for i_, k_ in enumerate((3, 2, 4)):
        w_ = (k_+.5)*rk.EIGHTH
        P_ = np.array([((a+.10)*math.cos(w_+.03*math.sin(z_*3)), (a+.10)*math.sin(w_+.03*math.sin(z_*3)), z_) for z_ in np.linspace(.5, 2.9, 9)])
        rk.wand(CL, P_*(.965, .965, 1), [.020, .014, .010], row="bark", sides=5, col=.7)
        hang.green(CL, P_, np.full(9, .10), 50, 170+i_, .40, ("trails", "ivy", "trails"), 1.0, (.62, .78, .46), k0=0)
    hang.netbag(X, (-1.5, 1.35, 2.9), .14, 3, 4, .6)
    hang.hammock(X, (-2.1, 1.9, 2.72), (.9, 2.3, 2.70), .9, .34, 33, "straw")          # the boats' net, slung under the beams out of the way
    for i_, (y_, r_, h_, f_) in enumerate(((.42, .21, .34, "moss"), (-.02, .17, .28, "none"))):          # what is pushed under the still
        trade.creel(F, (-2.52, y_, 0), r_, h_, f_, 64+i_, (.95, .84, .62))
    for i_, (x_, z_) in enumerate(((-2.70, .08), (-2.50, .08), (-2.60, .235))):
        hang.rolled(F, (x_, -.95, z_), (x_, -.30, z_), .078, ("brown", "straw", "straw")[i_])
    hang.sheaf(F, (-2.25, 1.12, 0), .95, .12, "straw", 88)
    for k, l, a_, b_, z, sd in ((2, 0, .70, .22, 1.85, 31), (0, 1, .75, .3, 1.8, 35)):
        q_ = c.face(k, l)
        p0, p1 = (q_(u, z/3.1)[0]+q_(u, z/3.1)[1]*.04 for u in (a_, b_))
        if np.cross(p1-p0, (0, 0, 1.)) @ q_(.5, .5)[1] > 0:
            p0, p1 = p1, p0
        hang.pegs(X, p0, p1, 6, sd, .42)
    for k, l, u in ((0, 0, .06), (2, 0, .96), (5, 0, .9), (2, 1, .15), (1, 1, .9), (4, 1, .92), (7, 1, .2)):          # the flesh grows back: small brackets in the corners, one over another
        for j in range(4):
            p, o_ = c.face(k, l)(min(.97, max(.03, u+.05*math.sin(j*2.4))), .16+.12*j+.03*math.sin(j*5+k))
            fungus.shelf(X, p, math.atan2(o_[1], o_[0]), .10+.05*((j*3+k) % 3), .24+.08*((j+k) % 3), 200+k*10+l*50+j, thick=.05, lit=(j+k) % 4 == 0, back=.03)
    hang.chimes(X, (1.05, 1.62, 2.90), 6, .42, .13, 5)          # green copper tubes, tuned by nobody
    hang.charms(X, on(2, 1, .1, 2.2)*(1.0, 1.0, 1)+(0, 0, .16), on(2, 1, .9, 2.25)*(1.0, 1.0, 1)+(0, 0, .16), 6, .4, 14)
    hang.netbag(X, (1.2, 1.2, 6.2), .15, 3, 15, .5, .6)
    hang.netbag(X, (-.3, 2.0, 6.2), .12, 3, 16, .4, .6)
    for i_, (k, u, z) in enumerate(((4, .35, 1.75), (4, .68, 1.6), (6, .5, 1.8))):
        p, o_ = c.face(k, 1)(u, z/3.1)
        hang.hat(X, p, o_, (.24, .20, .22)[i_], ("straw", "brown", "green")[i_])
    hang.mobile(X, (.8, -.9, 6.25), 5, .6, .13, 17)
    hang.hammock(X, on(7, 1, .3, 1.8), on(1, 1, .3, 1.85), .85, .6, 18, "straw", "brown")
    hang.litter(X, (.2, .4, .006), 2.2, 40, 6, (1.2, 1.1, .85))
    hang.shavings(X, (.9, 2.1, .004), .5, 34, 7, .05, (1.5, 1.42, 1.2))
    for i, z in enumerate((2.74, 6.30)):
        r.lamp(f"lamp-{i}", (-.3, .1, z))
    fungus.bed(M, [(-2.55, .95, 0, .18), (-.2, 2.72, 0, .15), (-1.2, -2.6, 3.2, .18), (2.45, 1.1, 0, .14)], 6, .75, 5)
    for i, p in enumerate(((-2.4, .9, .5), (.8, 2.4, .5), (-1.2, -2.4, 3.7))):
        r.glow(f"caps-{i}", p, 2.4, [.66, .92, .84], .22, "glowing caps at the foot of the wall")
    r.door("StemLodging", (0, -a, 0), 0., (0, -a+.95, 0, 0.), True, "out to the landing on the stem")
    r.routes = getattr(c, "routes", {})
    r.gives = [dict(kind="bed", what="a berth among the crews", at=["berth-1"]), dict(kind="station", what="an alchemy set, free to use", at=["set"]), dict(kind="trade", what="caps, herbs and brew", at=["counter"])]
    r.checks = {"counter": [-.6, 1.0, 0], "berths": [-.9, 0, 3.2]}
    r.uses = [dict(use="sell", at=[-.8, 1.8, 0], size=[2.4, 1.6]), dict(use="sleep", at=[-1.4, 0, 3.2], size=[2., 4.])]
    r.views = {"from the door": [[.3, -2.3, 1.6], [-.7, 1.8, 1.1], 15], "the berths": [[1.35, -1.0, 4.8], [-1.8, .5, 4.0], 15]}
    r.free = [dict(id="way", at=A, why="the way from the door to the stair"), dict(id="up", at=B, why="room for wet boots")]
    r.sol = c.sol+[axis_box((*q["position"][:2], q["position"][2]-.21), (q["extent"][0], q["extent"][1], .42), q["position"][3]) for q in r.res if q["role"] == "berth"]+r.sol_more
    r.add("StemIn", M, what="the inside of the stem")
    leaf_in(r, a)
    return r


def gill_hall():
    r = Room("GillHall", "The white hall in the foot of the fungus", "ring", "nobody", "It was a lodging once. Gills have grown down from its roof, the lamp caps have spread over the floor, and a door has healed shut.", "three-caps")
    d = dress.Dress("chime-keeper boatmen", 53)
    old = road.STRAND
    road.STRAND = rk.FLESH          # the same operator, cut in flesh
    try:
        q = road.road([(0, 0, 0), (0, 2.2, 0), (0, 4.4, -.5)], 61, rk.LIVE*np.array([1., 1., .98]), n=3, hair=0, floor=rk.EARTH)
        h = road.chamber(5.2, 5.6, (-S, 1.2), 64, fungus.PALE*.80, out=6.0, roots=0, hair=0, floor=rk.EARTH, vault=.5, mouths=3)
        c = np.array([0, 10.4, -.5])
        e = c+h.ends[1][0]
        de = np.array([math.cos(1.2), math.sin(1.2), 0])
        n = road.chamber(2.7, 3.4, (1.2+math.pi,), 67, fungus.PALE*.66, out=3.4, roots=0, hair=0, floor=rk.EARTH, vault=.5, mouths=4, clear=[(-.4*de[0]-1.75*de[1], -.4*de[1]+1.75*de[0], .6)])
        nc = e+de*3.4
    finally:
        road.STRAND = old
    M = h.M
    FU, FV = mesh.Mesh(), mesh.Mesh()
    for i in range(4):          # pillars the saws left
        a = i*S+.35
        x, y = 2.9*math.cos(a), 2.9*math.sin(a)
        z = np.linspace(-.1, 5.0, 9)
        PL = r.deco.setdefault(f'HallPillars{i % 2}', mesh.Mesh())
        cords.cord(PL, np.stack([x+.12*np.sin(z+i), y+.10*np.cos(z*1.3+i), z], 1)+c, [1.10, .62, .43, .36, .34, .36, .46, .78], 640+i, None, .30, 64, .085, rk.FLESH, fungus.PALE*np.array([.86, .90, .92]), .0, low=float(c[2]), ridges=13, tip=False, calm=1.)          # drawn up in cords and pits, as the flesh of a stem is
        M.hull(np.array([(x+.4*math.cos(t), y+.4*math.sin(t), v) for t in np.arange(8)*E8 for v in (0, 4.)]))
        for j in range(1, 6):
            b = a+math.pi+(j*2.1-4.2)*.55+.3*math.sin(i*3+j)
            r_ = float(np.interp(.85+j*.52, [0, .6, 1.25, 1.9, 2.5, 3.2], [.95, .60, .43, .36, .34, .36]))
            gills.funnel(FU if i % 2 else FV, (x+r_*math.cos(b), y+r_*math.sin(b), .95+j*.55+.12*(i % 2)), b, (.58-.04*j)*(1+.15*math.sin(i*5+j)), .50-.03*j, 80+i*5+j, lit=False, fine=i > 1, tone=((1.2, 1.8, 1.8), (1.3, 1.5, 1.45))[(i+j) % 2])
    for i, (u, v) in enumerate(((-.98, .34), (-2.6, .40), (2.5, .36), (.2, .42), (-.6, .30), (3.0, .5), (-2.1, .52), (.75, .30), (2.1, .54), (-3.0, .26))):          # brackets on the hall's own wall
        gills.funnel(FU, h.skin(u, v), u+math.pi, .55+.10*(i % 3), .50, 95+i, fine=False, tone=((1.2, 1.8, 1.8), (1.3, 1.5, 1.45))[i % 2])
    X, Y = mesh.Mesh(), r.deco.setdefault('ClosedRoom', mesh.Mesh())
    RF = mesh.Mesh()          # the gills of its roof, a model of their own
    RU = mesh.Mesh()
    p_q = np.linspace(0, math.pi/2, 80)
    roof_ = lambda x_, y_: float(np.interp(math.hypot(x_, y_), (5.2*np.cos(p_q)**.5)[::-1], (5.6*np.sin(p_q)**.92)[::-1]))-.05
    for k_, (rr_, l_, w_, gp_) in enumerate(((1.2, (.9, 1.3), 1.25, .40), (2.15, (1.3, 1.8), 1.45, .44), (3.25, (1.3, 1.9), 1.50, .42), (4.25, (.9, 1.4), 1.25, .46))):          # rank behind rank, each leaf lapping the next
        t_r = np.linspace(0, 2*math.pi, 90)
        gills.rank((RF, RU)[k_ % 2], np.stack([(rr_+.16*np.sin(t_r*5+k_))*np.cos(t_r), (rr_+.16*np.sin(t_r*5+k_))*np.sin(t_r)], 1), roof_, l_, w_, gp_, 1.05*(1 if k_ % 2 else -1), 21+k_, 2.45)
    RP = mesh.Mesh()
    for i in range(4):          # and close about the head of each pillar, tier over tier
        a = i*S+.35
        for t_k, (rr_, l_) in enumerate(((.52, (1.0, 1.4)), (.84, (.7, 1.0)))):
            t_r = np.linspace(0, 2*math.pi, 40)
            gills.rank(RP, np.stack([2.9*math.cos(a)+rr_*np.cos(t_r), 2.9*math.sin(a)+rr_*np.sin(t_r)], 1), lambda x_, y_: min(roof_(x_, y_), 4.35+.25*t_k), l_, .90, .36, .62, 70+i*2+t_k, 2.5)
    t_ = 2.75          # a lodger's bunk that the caps have taken
    gf.bunk(M, 'old-bunk', np.array([4.35*math.cos(t_), 4.35*math.sin(t_), 0]), -np.array([math.cos(t_), math.sin(t_)]), 2.0, .9, .40, 9)
    fungus.bed(X, [(3.9*math.cos(t_+.12), 3.9*math.sin(t_+.12), .42, .26), (3.9*math.cos(t_-.14), 3.9*math.sin(t_-.14), .42, .22), (3.2*math.cos(t_+.2), 3.2*math.sin(t_+.2), .02, .3)], 15, .8, 7)
    beds = [(-3.4, -.8, .02, .8), (1.0, -3.6, .02, .8), (3.8, 1.2, .02, .7), (-1.6, 3.6, .02, .9), (.3, .5, .02, .45), (-2.0, -3.4, .02, .6), (3.4, -2.2, .02, .6), (-3.9, 1.0, .02, .7), (-3.6, 2.2, .02, .6), (.4, 4.1, .02, .7), (4.0, -.5, .02, .6)]
    beds += [(2.9*math.cos(i*S+.35)+1.12*math.cos(q), 2.9*math.sin(i*S+.35)+1.12*math.sin(q), .02, .62) for i in range(4) for q in (i*S+.35+math.pi, i*S+.35+math.pi+1.25)]          # and round the foot of each pillar
    beds = beds[11:]+beds[:11]          # those one walks past first
    def crowd(into, which, seed):          # shoulder to shoulder, tier over tier
        m_ = mesh.Mesh()
        gills.drift(m_, [(x, y, z, w*1.15, round(24+105*w)) for x, y, z, w in which], seed, .80, near=.115)
        r.deco[into] = mesh.Mesh().add(m_, tuple(c), 0.)
    for k_ in range(5):
        crowd(f'HallCaps{k_}', beds[k_*3:k_*3+3], 5+k_)
    r.deco["HallGills"] = mesh.Mesh().add(RF, tuple(c), 0.)
    r.deco["HallPillarGills"] = mesh.Mesh().add(RP, tuple(c), 0.)
    r.deco["HallRuffs"] = mesh.Mesh().add(RU, tuple(c), 0.)
    V = r.deco['HallThreads'] = mesh.Mesh()
    r.add("HallWay", q.M, what="the way in, sawn open")
    hang.stained(M, (rk.FLESH,), .55, 6, low=0., foot=1.2)
    r.add("GillHall", M, c, 0, "the white hall")
    r.caps = X
    r.glow("beyond", nc+(0, 0, 1.9), 5.5, [1., .70, .38], .95, "a lamp that still burns in the closed room")
    for i, (x, y) in enumerate(((-2.7, -1.2), (.6, -3.0), (3.1, 1.6), (-1.0, 3.1), (-3.2, 1.5), (2.7, -1.9))):          # the ones that can be picked stand among those that are part of the floor
        r.stand(f"pick-{i}", held("jungle bog beacon ing")[0], "a glowing cap ripe for picking", np.array([x, y, .02])+c, i*1.1, "an ingredient, free to whoever dares the hall")
    U_ = mesh.Mesh()
    fungus.threads(U_, [(x, y, .02) for x, y, *_ in beds]+[(2.7, 2.6, .02), (-2.6, 1.4, .02)], 3, 11, 1.5)
    fungus.twigs(U_, [(x+.5*math.cos(i*1.9), y+.5*math.sin(i*1.9), .02) for i, (x, y, *_) in enumerate(beds)], 9, 11, .85)
    TW = mesh.Mesh()
    gt_ = rk.rng(431)
    for i in range(26):          # white thread that stood up where nothing trod on it: at the foot of the walls, of the pillars, by the beds
        if i % 2:
            q_ = gt_.uniform(-3.1, 3.1)
            p_ = (4.75*math.cos(q_), 4.75*math.sin(q_), .0)
        else:
            x_, y_, _, w_ = beds[i//2 % len(beds)]
            q_ = gt_.uniform(0, 6.28)
            p_ = (x_+w_*1.1*math.cos(q_), y_+w_*1.1*math.sin(q_), .0)
        if math.hypot(p_[0]-.2, p_[1]+5.) > 1.3:
            gills.bush(TW, p_, gt_.uniform(.35, .75), 500+i, stems=5)
    r.deco["HallTwigs"] = mesh.Mesh().add(TW, tuple(c), 0.)
    V.add(U_, tuple(c), 0.)
    r.deco['HallFunnels2'] = mesh.Mesh().add(FV, tuple(c), 0.)
    r.deco['HallFunnels'] = mesh.Mesh().add(FU, tuple(c), 0.)
    s_ = fungus.shut(2.7, 2.7, True, 5)
    r.add("ShutDoor", s_, e-de*.2, 1.2-S, "a doorway that had healed, sawn through")
    r.add("ClosedRoom", n.M, nc, 0, "the bedroom behind it")
    FD = r.deco["HallFrame"] = mesh.Mesh()          # the way on, framed as its lodgers left it: two posts and a lintel of root, bound
    w_ = np.array([-de[1], de[0], 0])
    o_ = c+de*4.72
    for k in (-1, 1):
        rk.tube(FD, rk.spline([o_+w_*k*1.50-(0, 0, .2), o_+w_*k*1.44+(0, 0, 1.2), o_+w_*k*1.28+(0, 0, 2.25), o_+w_*k*.70+(0, 0, 2.78), o_-w_*k*.25+(0, 0, 2.95)], 19), [.20, .15, .13, .12, .07], 10, rk.STRAND, rk.LIVE*np.array([.80, .68, .54]), tip=True)
        for z_ in (.7, 1.5, 2.1):
            hang.bound(FD, o_+w_*k*float(np.interp(z_, [0, 1.2, 2.25], [1.5, 1.44, 1.28]))+(0, 0, z_), (0, 0, 1.), .155, 4, .014, .8, 10)
    for m, at in ((q.M, (0, 0, 0)), (M, c), (n.M, nc), (r.deco['HallPillars0'], (0, 0, 0)), (r.deco['HallPillars1'], (0, 0, 0))):
        r.sol += solids_of(m, I3, np.asarray(at, float))
    A = r.zone(-.5, c[0]-5, c[1]-5, c[0]+5, c[1]+5, 4.6, 80)
    B = r.zone(-.5, nc[0]-2.6, nc[1]-2.6, nc[0]+2.6, nc[1]+2.6, 2.9, 20)
    p = de[:2]*2.05
    r.res.append(shift(gf.bunk(n.M, "berth-1", np.array([*p, 0]), -de[:2], 2.12, .95, .42, 5), nc))
    r.dress([dict(id="bed", piece="sleeping pallet", role="bed", put={"fills": "berth-1"}, user="the dead trader", must=True, why="he lay down one night and the door healed behind him"), dict(id="strongbox", piece="small chest", role="container", put={"fills": r.spot("box-spot", *(nc[:2]+de[:2]*.35+np.array([-de[1], de[0]])*-1.85), nc[2], 1.2+S, .78, .52)}, owner="the dead trader", contents="household", lock=3, must=True, why="his takings; the key is round his neck"),
             dict(id="his-table", piece="saxhleel small table", role="table", put={"fills": r.spot("table-spot", *(nc[:2]+de[:2]*-.4+np.array([-de[1], de[0]])*1.75), nc[2], 1.2-S, .56, .56)}, user="the dead trader", why="his hood lies on it"), dict(id="his-things", role="goods", put={"on": "his-table"}, goods="papers", items=held("hat", "Argonians of Western Solstice", "The Lusty Argonian Maid, v1", "bottle"), owner="the dead trader", amount="few", why="a hood of fungus skin, a bottle and the two books he carried, one of them well thumbed"),
             piece_("pack", "lidded basket", r.spot("pack-spot", *(nc[:2]+de[:2]*-1.1+np.array([-de[1], de[0]])*-1.5), nc[2], .4, .5, .55), "his pack, never unpacked", "the dead trader"), piece_("wares", "crate", r.spot("ware-spot", *(nc[:2]+de[:2]*.9+np.array([-de[1], de[0]])*1.75), nc[2], 1.2-S, .7, .5), "wine he meant to sell", "the dead trader"), dict(id="on-crate", role="goods", put={"against": "w", "in": B, "along": .5}, goods="stores", items=held("boot", "lantern", "bottle"), owner="the dead trader", amount="few", wide=1.0, why="a boot, a lantern and two bottles") if False else piece_("wine", "murk jar", r.spot("wine-spot", *(nc[:2]+de[:2]*.35+np.array([-de[1], de[0]])*1.9), nc[2], 1.2-S, .4, .4), "the one he opened", "the dead trader"),
             dict(id="hall-jar", piece="wide jar", role="store", put={"middle": A, "faces": "s"}, user="nobody", why="left by the last who lodged here, and grown round"), dict(id="hall-crate", piece="crate", role="store", put={"at": "hall-jar", "side": "left", "gap": .25}, user="nobody", why="empty lamp jars")])
    for i, (x, y, rad, st) in enumerate(((-3.2, -.6, 3.8, .6), (-.3, -4.0, 3.6, .4), (3.6, 1.2, 3.8, .5), (-1.4, 3.2, 3.8, .5))):
        r.glow(f"caps-{i}", np.array([x, y, .9])+c, rad, [.66, .92, .84], st, "beds of glowing caps")
    fungus.ceiling(n.M, 2.62, 3.4, 18, .62, 8, under=2.3, r0=.45, r1=.86)
    for i, (x, y) in enumerate(((2.2, 1.6), (-2.4, .6), (.6, -2.6))):
        r.glow(f"gills-{i}", np.array([x, y, 3.5])+c, 3.6, [.66, .86, .88], .38, "light that comes down the gills")
    fungus.bed(Y, [(-1.55*de[1]-.75*de[0], 1.55*de[0]-.75*de[1], .02, .32), (1.7*de[1]-.9*de[0], -1.7*de[0]-.9*de[1], .02, .30)], 7, 1., 9)
    fungus.threads(Y, [(-1.5*de[1]-.7*de[0], 1.5*de[0]-.7*de[1], .02), (1.6*de[1], -1.6*de[0], .02)], 8, 7, .9)
    r.glow("closed", nc+np.array([-1.2*de[1], 1.2*de[0], .8]), 4.2, [.66, .92, .84], .6, "caps that came through the floor")
    r.glow("way", (0, 2.2, 1.9), 4.0, [.62, .80, .86], .5, "the day at the way in", "daylight")
    r.door("GillHall", (0, 0, 0), 0., (0, 1.2, 0, 0.), False, "out to the shore", 2.6, 2.6)
    r.gives = [dict(kind="container", what="a dead trader's strongbox", at=["strongbox"]), dict(kind="ingredients", what="glowing caps by the armful", at=["zone:A"])]
    r.checks = {"hall": (c+(0, -2.0, 0)).round(2).tolist(), "closed": (nc-de*.4).round(2).tolist()}
    r.views = {"into the white hall": [[.2, 4.7, 1.2], (c+(-.6, 1.2, 1.9)).tolist(), 17], "the healed door": [(c+(-1.0, .4, 1.6)).tolist(), (e+(0, 0, 1.3)).tolist(), 24], "the closed bedroom": [(nc-de*2.5+(0, 0, 1.6)).tolist(), (nc+de*1.4+(0, 0, .7)).tolist(), 16]}
    r.free = [dict(id="hall", at=A, why="the caps have the floor now"), dict(id="room", at=B, why="nobody has been in since"), *[dict(id=f"{z}{w}", at=z_, wall=w, why="the wall is living flesh and closes over what is hung on it") for z, z_ in (("a", A), ("b", B)) for w in "nesw"]]
    r.uses = [dict(use="sleep", at=nc.round(2).tolist(), size=[3., 3.])]
    return r


# ---- scene 5
PORTS = ((-5.9, -1), (-3.4, -1), (3.3, -1), (5.6, -1), (-4.8, 1), (1.9, 1))          # the knot-holes of the long trunk: how far along, which side; the outside reads the same list


def trunk_hall():
    r = Room("TrunkHall", "The hall in the fallen trunk", "works", "the bow-shaper", "A family of carvers works and sleeps from end to end of one hollow cypress, with the way up to its roots at the thick end.", "fallen-tree")
    W, L, Hh = 2.35, 15.0, 3.7
    M = mesh.Mesh()
    # a lying hollow: the wall upright to a man's shoulder, then over in one curve
    x = np.linspace(-L/2, L/2, 25)
    f = np.r_[0, np.linspace(.10, math.pi-.10, 17), math.pi]
    X_, F_ = np.meshgrid(x, f, indexing="ij")
    c, s = np.cos(F_), np.sin(F_)
    y = np.sign(c)*np.clip(abs(c)**.42, 0, 1)*W
    z = np.clip(s, 0, 1)**.80*Hh-.05
    bump = (.07*np.sin(X_*1.3+F_*3)+.05*np.sin(X_*2.9-F_*5))*np.clip(np.sin(F_), 0, 1)**.7*np.clip((z-1.6)/.8, 0, 1)
    P = np.stack([X_, y*(1-bump/W), z-bump*np.clip(s, 0, 1)], -1)
    N = rk.unit(np.array([0, 0, 1.4])-P*(0, 1, 1))
    rk.sheet(M, rk.HEART, P[:, :], np.stack([np.r_[0, np.cumsum(np.hypot(np.diff(y[0]), np.diff(z[0])))][None]*np.ones((25, 1))/2.4, X_/2.4], -1), N, (np.clip(.50-.20*np.clip((z-2)/1.7, 0, 1)-.3*np.exp(-z/.35), .22, 1)*(.84+.16*np.sin(X_*2.1+F_*4)*np.sin(F_*7-X_)))[..., None]*np.array([1.05, .98, .86]))
    from shapely import box
    decks.deckboards(M, box(-L/2, -W-.02, L/2, W+.02), (0, 1), 0.)
    for e in (-1, 1):
        Q = P[0 if e < 0 else -1]
        M.poly(rk.HEART, Q if (np.cross(Q[4]-Q[0], Q[-1]-Q[0])[0]*-e) > 0 else Q[::-1], np.column_stack([Q[:, 1], Q[:, 2]])/2.4, .55)
        for i in range(5):
            yy = (i-2)*.85
            decks.pole(M, (e*(L/2-.06), yy, 0), (e*(L/2-.06), yy, float(np.interp(abs(yy), [0, 1.4, W], [Hh-.1, Hh-.55, 1.8]))), .10, .7, 7)
        for zz in (.8, 1.7, 2.5):
            decks.pole(M, (e*(L/2-.16), -W+.1, zz), (e*(L/2-.16), W-.1, zz), .07, .75, 6)
    for i, xx in enumerate(np.arange(-L/2+1.5, L/2, 2.4)):          # ribs left standing where the slugs were led round
        q = rk.spline([(xx, W-.02, -.1), (xx, W-.06, 1.4), (xx+.1, W*.80, 2.7), (xx, 0, Hh-.10), (xx-.1, -W*.80, 2.7), (xx, -W+.06, 1.4), (xx, -W+.02, -.1)], 23)
        if abs(xx) < .8:
            q = q[:15]
        n_ = 27
        q = rk.spread(q, n_)          # left as the tree made it: the inner bark still on it, checked across, swelling at its knots
        w_ = np.linspace(0, 1, n_)
        rk.tube(M, q, np.interp(w_, [0, .25, .5, .75, 1], [.16, .125, .11, .125, .16] if abs(xx) >= .8 else [.16, .125, .115, .11, .10])*(1+.07*np.sin(w_*31+i)+.05*np.sin(w_*73+2*i)), 9, rk.STRAND, np.array([.70, .54, .39])*(.92+.1*np.sin(w_*17+i))[:, None], tip=False)
        for k_ in (6, 20) if abs(xx) >= .8 else (6,):          # cord round it, where things are hung
            hang.bound(M, q[k_], q[k_+1]-q[k_], .132, 4)
    w, h = 1.32, 2.2
    A_ = rk.arch(w, h, 17)
    Fr = np.column_stack([A_[:, 0], np.full(17, -W+.09), A_[:, 1]])
    B_ = Fr-(0, .30, 0)
    M.poly(rk.HEART, (Fr-(0, .02, 0)) if np.cross(Fr[4]-Fr[0], Fr[-1]-Fr[0])[1] > 0 else (Fr-(0, .02, 0))[::-1], None, .05)
    for k in (-1, 1):
        half = Fr[:10] if Fr[0, 0]*k > 0 else Fr[::-1][:10]
        rk.tube(M, rk.spline([half[0]+(k*.06, .02, -.1)]+[p+(k*.05, .02, .04) for p in half[1::2]]+[half[-1]+(-k*.4, .03, .1), half[-1]+(-k*.7, -.1, 0)], 13), [.14, .11, .08], 6, rk.STRAND, rk.LIVE*.85, tip=False)
    # the solids
    r.sol = [axis_box((0, 0, -.2), (L+1, 2*W+1, .4)), axis_box((0, W+.18, 1.5), (L+1, .4, 3.)), axis_box((-(L/2+w/2)/2, -W-.18, 1.5), (L/2-w/2, .4, 3.)), axis_box(((L/2+w/2)/2, -W-.18, 1.5), (L/2-w/2, .4, 3.)), axis_box((0, -W-.18, 2.65), (w, .4, .9)), axis_box((0, -W-.5, 1.4), (w+.4, .2, 2.8)), axis_box((-L/2-.05, 0, 1.6), (.4, 2*W, 3.2)), axis_box((L/2+.05, 0, 1.6), (.4, 2*W, 3.2)), axis_box((0, 0, Hh+.05), (L, 2.4, .2))]
    for c_, z_, q_ in r.sol:
        M.solid(c_, z_)
    X = r.deco['TrunkHallIn'] = mesh.Mesh()
    for x_, k in PORTS:
        q_ = np.linspace(.3, .9, 60)          # where the curved wall is at that height, and the way it looks
        y_, z_ = np.cos(q_)**.42*W, np.sin(q_)**.80*Hh-.05
        i_ = int(np.argmin(abs(z_-2.12)))
        n_ = rk.unit(np.array([0, -k*(z_[i_+1]-z_[i_-1]), (y_[i_+1]-y_[i_-1])]))
        trunk.porthole(M, np.array([x_, k*y_[i_], z_[i_]])+n_*.02, n_, .30, seed=int(abs(x_)*10), tint=np.array([.74, .66, .54]), mat=rk.HEART, lip=.35)
        r.glow(f"day-{x_}-{k}", (x_, k*(W-.7), 2.0), 2.6, [.96, .97, .88], .55, "the morning through a knot-hole", "daylight")
    # the two benches, the case of tools, the staves on their frame
    who = "the bow-shaper"
    F = r.deco["TrunkHallFit"] = mesh.Mesh()
    r.res += [trade.bench(F, "bench-1", (2.0, W-.10, 0), (0, -1.), 1.9, .66, .80, 3, 1), trade.bench(F, "bench-2", (4.65, W-.10, 0), (0, -1.), 1.9, .66, .82, 8, -1), *trade.cased(F, "case", (4.75, -W+.05, 0), (0, 1.), 1.75, 1.32, .44, seed=5)]
    trade.tools(F, (4.10, -W+.09, 1.22), (5.50, -W+.09, 1.22), 33, ("knife", "chisel", "gouge", "awl"), .05)          # the best of them, inside the case
    for i_ in range(5):          # withies tied in a bundle on the second bench, against the wall
        hang.rolled(F, (4.05, W-.19+.03*math.sin(i_*2), .875+.02*(i_ % 2)+.045*(i_ > 2)), (5.05, W-.20+.03*math.cos(i_*2), .875+.02*(i_ % 2)+.045*(i_ > 2)), .030, ("straw", "brown")[i_ % 2])
    hang.bound(F, (4.5, W-.19, .895), (1., 0, 0), .078, 4, .012, .8, 10)
    for x_, n_, l_ in ((4.35, (4, 3), .36), (5.05, (3, 2), .44)):
        trade.blanks(F, (x_, -W+.27, .10), (1, 0, 0), n_, l_, .075, int(x_*9))
    for x_, z_, n_ in ((5.42, .48, (2, 1)), (4.12, .86, (2, 1)), (4.10, .48, (3, 2)), (5.40, .86, (3, 2)), (4.72, .48, (2, 1))):          # offcuts kept because the grain was good
        trade.blanks(F, (x_, -W+.25, z_), (1, 0, 0), n_, .22, .065, int(x_*7))
    trade.staves(F, (2.45, -W+.52, 0), 0., 1.35, 1.72, 7, 4)
    for q in ((2.0, W-.43, .41), (4.65, W-.43, .41)):
        r.sol.append(axis_box(q, (1.9, .66, .82)))
    r.sol += [axis_box((4.75, -W+.27, .66), (1.75, .44, 1.32)), axis_box((2.45, -W+.50, .86), (1.45, .50, 1.72))]
    trade.creel(F, (3.33, W-.42, 0), .20, .60, "staves", 3)
    trade.creel(F, (6.05, W-.45, 0), .22, .66, "withies", 5)
    trade.creel(F, (3.55, -W+.36, 0), .21, .56, "staves", 7)
    trade.creel(F, (5.40, W-.62, 0), .17, .40, "none", 9, (.8, .72, .55))
    r.sol += [axis_box((3.33, W-.42, .3), (.40, .40, .6)), axis_box((6.05, W-.45, .33), (.44, .44, .66)), axis_box((3.55, -W+.36, .28), (.42, .42, .56)), axis_box((5.40, W-.62, .2), (.34, .34, .4))]
    trade.mat(F, (4.7, -1.05, .002), 0., .95, 1.7, "straw", 3)
    trade.mat(F, (-.1, .75, .002), .04, .86, 1.5, "straw", 6)
    trade.mat(F, (-3.2, .70, .002), -.03, .9, 1.7, "brown", 8, "red")
    hang.shavings(F, (1.55, .98, .004), .46, 230, 3, .11)
    hang.shavings(F, (4.05, .98, .004), .52, 330, 4, .13)
    hang.shavings(F, (3.0, .45, .004), 1.6, 110, 5, .01)
    hang.shavings(F, (2.4, -.95, .004), .7, 60, 15, .01)
    face = lambda z: float(W*(1-(np.clip((z+.05)/Hh, 0, 1)**1.25)**2)**.21)          # how far out the wall is at that height
    trade.tools(F, (2.95, face(1.58)-.02, 1.58), (1.05, face(1.58)-.02, 1.58), 5)
    trade.tools(F, (5.55, face(1.60)-.02, 1.60), (3.75, face(1.60)-.02, 1.60), 12)
    trade.tools(F, (3.95, -face(1.72)+.02, 1.72), (5.55, -face(1.72)+.02, 1.72), 21, ("knife", "chisel", "drawknife", "gouge", "adze", "awl"))
    hang.pegs(F, (6.5, face(2.0)-.03, 2.0), (5.65, face(2.0)-.03, 2.0), 5, 41, .42)
    for i_, x_ in enumerate((5.95, 5.72, 4.9, 3.75, 3.5)):
        hang.bunch(F, (x_, face(2.22)-.13, 2.22), kind=("HungHackle", "HungRoots", "HungBloom", "HungSwampLeaf", "HungHackle")[i_])
    hang.pegs(F, (1.0, face(2.0)-.03, 2.0), (-.2, face(2.0)-.03, 2.0), 5, 42, .42)
    hang.pegs(F, (.95, -face(2.0)+.03, 2.0), (1.7, -face(2.0)+.03, 2.0), 4, 43, .42)
    hang.billets(F, (6.5, -1.95, 0), (1, 0, 0), (4, 3, 2), .8, .07, 44)
    for i in range(12):          # staves leaning to season
        x_ = 7.05-.085*i
        rk.tube(F, [(x_, W-.50-.03*(i % 3), .0), (x_-.05, W-.27, 1.0), (x_-.02+.05*math.sin(i), face(1.95)-.05, 1.90+.09*(i % 4))], [.020, .024, .016], 6, rk.HEART, trade.PALE*(.50+.09*(i % 5)), tip=True)
    hang.netbag(X, (6.0, .9, 3.2), .15, 3, 33, .6, .5)
    hang.netbag(X, (.3, -1.1, 3.2), .13, 3, 34, .55, .5)
    hang.netbag(X, (-2.1, -1.2, 3.2), .15, 3, 8, .75, .5)
    hang.charms(X, (-6.9, W-.12, 2.35), (-5.2, W-.12, 2.35), 9, .45, 6)
    hang.charms(X, (.6, -W+.12, 2.4), (1.9, -W+.12, 2.4), 7, .4, 7)
    hang.hanks(X, (-4.6, -1.35, 2.85), (-3.0, -1.35, 2.85), 6, .42, 9, ("green", "brown", "red", "straw"))
    rk.wand(X, [(-4.8, -1.35, 2.86), (-2.8, -1.35, 2.86)], .016, row="bark", sides=5, col=.7)
    hang.mobile(X, (-6.3, -.9, 3.2), 5, .7, .13, 10, .5)
    r.fixed = {**getattr(r, "fixed", {}), "ARGRcnTrunkHallHides": "raw skins laced wet into frames that are pegged to the far wall, and the frame of the way up through the roof"}
    HL = r.deco["TrunkHallLine"] = mesh.Mesh()          # the washing: cloth and a skin thrown over a line along the far bed
    yl_ = W-.52
    rk.wand(HL, rk.spline([(-1.15, yl_, 2.28), (-3.6, yl_, 2.16), (-6.0, yl_, 2.28)], 11), .010, row="rope", sides=5, col=.85)
    for i, (x_, w_, l_, c_) in enumerate(((-1.9, .50, .62, (.58, .30, .20)), (-2.75, .42, .48, (.74, .62, .42)), (-3.55, .56, .66, (.34, .38, .26)), (-4.5, .46, .54, (.64, .46, .30)))):
        z_ = 2.16+.10*((x_+3.6)/2.4)**2
        drape.over(HL, (x_-w_/2, yl_, z_+.01), (x_+w_/2, yl_, z_+.01), l_, rk.WEAVE, c_, 61+i, "wool", r=.012, fringe=.04)
    HD = r.deco["TrunkHallHides"] = mesh.Mesh()          # skins stretched against the far end, and the way up through the roof
    for y_, w_, h_, sd in ((-1.25, .82, 1.25, 21), (-.15, .74, 1.10, 22), (1.0, .84, 1.20, 23)):
        trade.stretched(HD, np.array([-L/2+.30, y_, .30]), (1., 0, 0), w_, h_, sd, lean=-.05, col=((.74, .56, .40), (.60, .50, .36), (.80, .66, .48))[sd % 3])
    qh = np.linspace(0, math.pi, 200)
    vault = lambda y_: np.interp(y_, (np.sign(np.cos(qh))*abs(np.cos(qh))**.42*W)[::-1], (np.sin(qh)**.80*Hh-.05)[::-1])
    t_ = np.linspace(0, 2*math.pi, 41)
    for xh in (2.35,):
        for k_, (rx, ry, dz, rr) in enumerate(((.78, .62, -.055, .060), (.70, .55, -.085, .036), (.86, .69, -.03, .042))):
            rk.tube(HD, np.stack([xh+rx*np.cos(t_), ry*np.sin(t_), vault(ry*np.sin(t_))+dz+.012*np.sin(t_*5)], 1), [rr*(1+.1*math.sin(i*1.7)) for i in range(12)]+[rr], 8, rk.STRAND, np.array([.62, .48, .35])*(1-.12*k_), tip=False)
        for i in range(20):          # the rim bound with cord
            a_ = i*2*math.pi/20
            hang.bound(HD, (xh+.77*math.cos(a_), .61*math.sin(a_), float(vault(.61*math.sin(a_)))-.055), (-math.sin(a_), math.cos(a_), 0), .074, 2, .011, .75, 8)
        R_ = np.array([[xh+.70*math.cos(a_), .55*math.sin(a_), float(vault(.55*math.sin(a_)))-.03] for a_ in t_[:-1]])
        HD.poly(rk.HEART, R_ if np.cross(R_[1]-R_[0], R_[2]-R_[1])[2] < 0 else R_[::-1], None, .05)
        for a_ in (.5, 1.6, 2.7):          # poles across it that carry the cover
            d_ = np.array([math.cos(a_), math.sin(a_), 0])
            decks.pole(HD, np.array([xh, 0, Hh-.13])-d_*.80, np.array([xh, 0, Hh-.13])+d_*.80, .030, .6, 6)
        for a_ in (.2, 3.4, 4.6):
            p_ = np.array([xh+.6*math.cos(a_), .45*math.sin(a_), Hh-.16])
            rk.wand(HD, [p_, p_+(.05, 0, -.35), p_+(.02, .05, -.62)], .012, row="rope", sides=4, col=.8)
    hang.litter(X, (-3.2, 0, .004), 2.2, 60, 11)
    d = dress.Dress("root-folk", 61)
    A, B = r.zone(0, -L/2+.15, -W, 0, W, 2.8, L*W), r.zone(0, 0, -W, L/2-.15, W, 2.8, L*W)
    r.res += [gf.bunk(M, "berth-1", np.array([-6.0, W-.02, 0]), np.array([0, -1.]), seed=2), gf.bunk(M, "berth-2", np.array([-3.6, W-.02, 0]), np.array([0, -1.]), seed=3), gf.shelf(M, "ledge", np.array([6.45, -W+.02, 0]), np.array([0, 1.]), 1.4, 1.2, .36, 4), gf.stump(M, "stump", (-3.2, -.55, 0), .58, .78, 5)]
    r.res.append(foot(r.res[-1], "stump-foot"))
    r.sol += [axis_box((*q["position"][:2], .21), (q["extent"][0], q["extent"][1], .42), q["position"][3]) for q in r.res if q["role"] == "berth"]+[axis_box((-3.2, -.55, .39), (.92, .92, .78))]
    r.dress(d.group("sleep", berth="berth-1", who=who), d.group("sleep", berth="berth-2", who="her son"), d.group("eat", table="stump", foot="stump-foot", who=who),
            [dict(id="chest", piece="household chest", role="container", put={"against": "w", "in": A, "along": .3}, owner=who, contents="household", lock=1, must=True, why="the family's, at the foot of her bed")],
            d.group("cook", wall="s", zone=A, along=.80, over=[.20, .30], fuel=.47, who=who),
            d.group("clothes", wall="s", zone=A, along=.28, worn=.36, who=who), d.group("stores", beside="left", wall="n", zone=A, along=.80, who=who, without=("jar-b",)),
            d.group("carver bench", bench="bench-1", who=who), d.group("carver bench", bench="bench-2", who="her son", tag="-son"), d.group("carver case", case="case", who=who),
            [dict(id="half-carved", piece="half-carved block", role="dressing", put={"against": "e", "in": B, "along": .45}, user="her son", why="it will be a door-post when he has learnt to do faces"),
             dict(id="ledge-goods", role="goods", put={"on": "ledge"}, goods="tools", items=d.items(["@fletch:5", "@carve:3"]), owner=who, amount="full", why="chisel, blade, charcoal and resin"), dict(id="shavings", role="goods", put={"against": "e", "in": B, "along": .85}, goods="fuel", items=held("firewood"), owner=who, amount="some", wide=1.0, why="what will not make a stave")])
    for i, q_ in enumerate(q for q in r.res if q["role"] == "berth"):
        throw(r, r.deco.setdefault("TrunkHallCloth", mesh.Mesh()), q_, 51+i, ((.44, .30, .20), (.34, .36, .24))[i], ((.80, .66, .42), (.74, .62, .40))[i])
        fur(r, r.deco["TrunkHallCloth"], q_, -.45, 53+i, ((.62, .46, .32), (.50, .38, .28))[i])
    r.serves = ["bows"]
    for i, xx in enumerate((-5.0, -1.2, 2.2, 5.6)):
        r.lamp(f"lamp-{i}", (xx, 0, Hh-.16))
    r.door("TrunkHall", (0, -W, 0), 0., (0, -W+1.0, 0, 0.), True, "out to the shaping yard")
    r.gives = [dict(kind="trade", what="bows and staves", at=["case-3"]), dict(kind="station", what="two benches to work at", at=["bench-1", "bench-2"])]
    r.checks = {"benches": [2.6, .5, 0], "beds": [-4.8, .5, 0]}
    r.uses = [dict(use="bow", at=[3.6, 1.2, 0], size=[6., 2.]), dict(use="sleep", at=[-4.8, 1.2, 0], size=[4.6, 2.])]
    r.views = {"from the door": [[-.5, -1.9, 1.62], [3.4, 1.6, 1.2], 15], "along the trunk": [[6.9, -.3, 1.7], [-5, .2, 1.3], 17], "by the beds": [[-1.0, .2, 1.62], [-6.6, -.1, 1.0], 17]}
    r.free = [dict(id="way", at=A, why="the way runs the whole length"), dict(id="work", at=B, why="a stave is two metres long and must be turned")]
    r.add("TrunkHallIn", M, what="the inside of the fallen trunk")
    leaf_in(r, W-.12)
    return r


ALL = [trunk_house, hung_guest, hung_family, root_road, egg_gallery, minder_lodge, sedge_lodge, stem_lodging, gill_hall, trunk_hall]


if __name__ == "__main__":
    import sys
    want = sys.argv[1:]
    for f in ALL:
        if want and f.__name__ not in want:
            continue
        r = f().write()
        print("==", r.name, sum(m.count for m in r.P.values()), "triangles", {k: m.count for k, m in r.P.items()} if len(r.P) > 2 else "")
        check.main([str(D/"rooms"/r.name)])
