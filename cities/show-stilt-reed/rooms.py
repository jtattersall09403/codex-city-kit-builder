"""python cities/show-stilt-reed/rooms.py [Room ...] [--look]     Every inside: shell, built things, held furniture, goods, light. Writes draft/rooms and says each fault of the furnishing check."""
import sys

import base  # noqa: F401
from base import *  # noqa: F403
from room import Room

import dress
import hang
import gallery
import harbour
import spike
import steps
import weir

HERE = base.HERE
Z_ = lambda n, **k: {**k, "in": f"zone:{n}"}


def W(side, along=None, zone="A", **k):
    return {"against": side, "in": f"zone:{zone}", **({} if along is None else {"along": along}), **k}


def H(side, along, height, zone="A"):
    return {"hung": side, "in": f"zone:{zone}", "along": along, "height": height}


def O(x, y, zone="A", foot=1.95):
    return {"over": f"zone:{zone}", "where": [x, y], "foot": foot}


def A(at, side="front", gap=.1, **k):
    return dict(at=at, side=side, gap=gap, **k)


def N(side, beside, to, zone="A", gap=.1):
    """Against the same wall, next to something."""
    return {"against": side, "in": f"zone:{zone}", "beside": beside, "to": to, "gap": gap}


def leaves(r, h, i, slot, key, make, dz=0., **k):
    o, (x, y, z, a) = h.doors()[i]
    r.door(slot, (x, y, z+dz), a, key, make, **k)


def WeirHouse():
    h = weir.WEIR
    r = Room("WeirHouse", "weir/house", "The weir-keepers' house", "the weir-keepers", ambient=.60, about="One long round-backed room over its own pool. A grandmother, her son and his wife rear gars here; the hatch goes down to the fish.", water=-2.2,
             people=[dict(who="the grandmother", at="table", side="front", does="mends a bridle"), dict(who="the gar-keeper", at="pool-ledge", side="front", does="feeds the gars")],
             gives=[dict(kind="trade", what="gar-toothed clubs and smoked fish from the shelf by the door"), dict(kind="treasure", what="the family chest at the head of the grandmother's bed, locked"), dict(kind="way", what="the hatch: a swimmer can come and go by the pool")])
    r.shell("InWeir", lambda: inside(h))
    r.shell("InPool", lambda: water.pool(h.plan, 1.1, 1.7, RIVER, gap=2, high=2.2, seed=3), (0, 0, -2.2))
    r.shell("StairPool", lambda: frame.stair(1.9, 1.95, .92, RIVER, "n", seed=6), (-2.22, 1.72, -1.9), -math.pi/2)
    leaves(r, h, 0, "weir/house", "LeafRiver", lambda: leaf(RIVER))
    r.zone("A", (-2.95, -4.7, 0), (2.95, 4.7, 2.6))
    r.zone("P", (-2.95, -4.7, -1.9), (-1.95, 4.7, -.2))
    r.windows(h)
    r.reserve("ledge-spot", "store", (-2.45, -2.4, -1.9), -1.57, (.6, .6, 1.))
    r.built("hearth", "hearth", "HearthIn", lambda: riverside.firering(1.15, 1), (.25, 1.5, 0), math.pi/2, (1.15, 1.15, 1.2), use="cook")
    r.built("berth-n", "berth", "BunkR", lambda: gear.bunk(2.1, .95, 1, RIVER, 2), (0., 4.22, 0), 0, (2.1, .95, .28), lie=.28)
    r.built("berth-w", "berth", "BunkR", None, (2.38, 1.75, 0), -math.pi/2, (2.1, .95, .28), lie=.28)
    r.built("table", "top", "TableSplit", lambda: gear.table(1.7, .8, .72, RIVER, "split"), (.9, -1.1, 0), math.pi/2, (1.7, .8, .72), use="eat")
    r.built("bench-w", "seat", "SeatRiver", lambda: gear.seat(1.6, .34, .43, RIVER, "plank"), (.05, -1.1, 0), math.pi/2, (1.6, .34, .43))
    r.built("bench-e", "seat", "SeatRiver", None, (1.75, -1.1, 0), math.pi/2, (1.6, .34, .43))
    r.built("bridles", "wall", "Bridles", lambda: gear.pegs(2.2, RIVER, 8), (-2.86, -2.0, 0), math.pi/2, (2.2, .2, 2.0))
    r.built("net", "wall", "NetIn", lambda: gear.netwall(1.5, 1.3, 2), (2.86, .05, 0), -math.pi/2, (1.5, .2, 2.0))
    r.held("chest", "household chest", "container", W("w", .30), "the family's clothes and silver, by the grandmother's head", contents="household", lock=2, must=True)
    r.held("barrel", "store barrel", "container", W("e", .86), "salt for the catch", contents="stores")
    r.held("jar", "wide jar", "store", dict(at="barrel", side="left", gap=.1), "fish oil for the lamp")
    r.held("wood", "short firewood", "store", A("hearth", "left", .2), "driftwood, dry")
    r.held("lamp", "hanging lantern", "light", dict(over="table", where=[.5, .5], foot=1.95), "over the table, where the mending is done")
    r.held("star", "woven star", "dressing", H("w", .80, 1.55), "she wove it the year her son was hatched")
    r.held("basket", "fish basket", "store", W("w", .06), "the morning's catch goes in it")
    r.held("rope", "rope coil", "store", A("basket", "front", .12), "a line for the trap")
    r.goods("supper", dict(on="table"), "kitchen", ["bowl", "saltrice porridge", "eelfin meat cooked", "beaker"], "rice, eel and a beaker for each")
    r.goods("bed-n", W("e", .64), "household", ["saxhleel bone flute", "basket"], "her flute and her basket", wide=.7)
    r.goods("tools", dict(on="bench-e"), "tools", ["chisel", "resin", "iron dagger"], "resin for the seams, a knife")
    r.held("pallet-1", "sleeping pallet", "bed", dict(fills="berth-n"), "her place, warmest by the wall", user="the grandmother")
    r.held("pallet-2", "sleeping pallet", "bed", dict(fills="berth-w"), "his and his wife's", user="the gar-keeper")
    r.free("weir-s", "zone:A", "the door and the light through it", wall="s")
    r.held("lamp-pool", "murk jar", "store", dict(fills="ledge-spot"), "feed for the gars")
    r.lamp("pool-lamp", (1.6, -1.2, -.75), fixture="built in")
    r.site.put("LampPool", lambda: gear.lamp(RIVER, "rope", drop=.35), (1.6, -1.2, -.22), 0, "the pool's lamp")
    r.glow("lane", (2.4, .2, -1.7), (.62, .80, .66), 2.0, 1.8, "daylight that comes in along the lane, green off the water")
    r.free("pool-ledge", "zone:P", "the ledge is walked wet: nothing stands on it but what is wanted now", wall="e")
    r.free("pool-wall", "zone:P", "a wall of wattle over the water", wall="w")
    r.view("door", (-1.2, -4.2, 1.7), (.6, 1.6, .9), 16)
    r.view("back", (2.2, 3.3, 1.75), (-1.2, -2.6, .7), 16)
    r.view("pool", (-1.7, 3.3, -.45), (.9, -1.6, -2.1), 14)
    return r


def PostHouse():
    h = weir.POST
    r = Room("PostHouse", "weir/post", "The house on one post", "the gar-hunters", water=-.42, about="One small room over the heart of the maze. Two brothers sleep here in turn and watch the lane: when a fish has gone in, one of them drops the gate.",
             people=[dict(who="the elder brother", at="stool", side="front", does="watches the lane through the floor")], gives=[dict(kind="treasure", what="the brothers' box, with coin and rings that the river gave up"), dict(kind="bed", what="a net bed, free by day")])
    r.shell("InPost", lambda: inside(h))
    leaves(r, h, 0, "weir/post", "LeafRiver", lambda: leaf(RIVER))
    r.zone("A", (-1.75, -2.05, 0), (1.75, 2.05, 2.7))
    r.windows(h)
    r.built("net-bed", "berth", "HamPost", lambda: gear.hammock(2.6, .8, RIVER, seed=5), (.1, 1.45, 0), 0, (2.7, .9, 1.7))
    r.built("rail", "wall", "RailRiver", lambda: riverside.harpoons(5, 1.15, 2.05, 2, sill=True), (1.74, -1.16, 0), -math.pi/2, (1.2, .3, 1.7))
    r.built("traps", "store", "TrapsIn", lambda: base.many([lambda m, k=k: m.add(water.trap(1.1, .22, k, 0), (0, 0, .40*k), .12*k) for k in range(2)]), (-1.42, -1.45, 0), math.pi/2, (1.2, .5, .9))
    r.held("box", "small chest", "container", W("w", .52), "their own box", contents="household", lock=3, owner="the gar-hunters")
    r.held("stool", "stool", "seat", A("box", "front", .45), "where the watch is kept", user="the elder brother")
    r.held("lamp", "hanging lantern", "light", O(.40, .20), "covered when the lane is watched")
    r.held("jar", "murk jar", "store", W("w", .86), "water")
    r.held("basket", "small wide basket", "store", A("net-bed", "front", .12, slide=.6), "bait")
    r.goods("floor", W("e", .72), "household", ["bucket", "kettle"], "a bucket and a kettle", wide=.6)
    r.free("post-s", "zone:A", "the door", wall="s")
    r.free("post-n", "zone:A", "the net bed hangs across it", wall="n")
    r.view("door", (-.2, -1.85, 1.7), (.3, 1.4, .9), 14)
    r.view("bed", (-1.4, 1.0, 1.7), (1.4, -1.0, .8), 14)
    return r


def hut(id, h, slot, key, title, about, high):
    who = base.stockof(h)
    r = Room(id, slot, title, "the Hutan-Tzel", kind="guard" if high else "home", about=about,
             people=[dict(who="a guard" if high else "the naheesh", at="table" if not high else "watch-seat", side="front", does="listens for thunder")],
             gives=[dict(kind="teacher", what="the border scout, who teaches how to go unseen")] if high else [dict(kind="bed", what="the guests' bed, for whoever leaves his iron at the foot of the stair"), dict(kind="trade", what="rubber gloves, boots and coats that lightning does not go through")])
    n = "High" if high else "Low"
    r.shell("In"+n, lambda: inside(h))
    leaves(r, h, 0, slot, "LeafHide"+n, lambda: leaf(who, 1.0, kind="hide"))
    r.zone("A", (-2.05, -2.05, 0), (2.05, 2.05, 2.9))
    r.windows(h, light=(.80, .90, 1.), strength=.8)
    r.built("fire", "hearth", "CoalsHut", lambda: gear.hearth(.9, .8, SPIKE, seed=3, spit=False, kind="coals"), (0, .25, 0), 0, (.95, .85, .5), use="warm")
    r.built("bed-1", "berth", "Sling"+n, lambda: gear.slingbed(2.05, .85, who, "sack" if high else "scale", col=(.80, .74, .66) if high else (.95, .90, .84)), (1.75, .35, 0), -math.pi/2, (2.1, .9, .5))
    if high:
        r.built("bed-2", "berth", "Sling"+n, None, (-1.75, .35, 0), math.pi/2, (2.1, .9, .5))
        r.built("watch-seat", "seat", "SeatBlack", lambda: gear.seat(kind="vertebra", who=SPIKE), (-1.0, -1.1, 0), 0, (.5, .5, .44))
    else:
        r.built("table", "top", "TableHut", lambda: gear.table(1.2, .65, .70, SPIKE, "bone"), (-1.45, .55, 0), math.pi/2, (1.2, .65, .70))
        r.built("seat-1", "seat", "StoolBone", lambda: bone.stool(.215, .42, 2), (-.92, -.42, 0), 0, (.5, .5, .44))
        r.built("seat-2", "seat", "StoolBone", None, (.86, 1.28, 0), 1.1, (.5, .5, .44))
    r.built("rail", "wall", "RailBlack", lambda: gear.spearrail(1.3, SPIKE, 5), (.0, 2.42, 0), 0, (1.3, .3, 1.7))
    r.reserve("nook-1", "store", (1.15, 1.75, 0), 2.4, (.5, .5, 1.))
    r.reserve("nook-2", "store", (-1.15, 1.70, 0), -2.4, (.8, .62, 1.))
    r.reserve("nook-3", "store", (-1.35, -1.55, 0), -.7, (1.2, .65, 1.))
    r.held("basket", "lidded basket", "store", dict(fills="nook-3" if high else "nook-1"), "smoked meat")
    r.reserve("nook-4", "store", (1.75, -1.25, 0), 1.1, (.5, .5, 1.))
    r.held("offcuts", "small wide basket", "store", dict(fills="nook-4"), "feathers, one for each storm they have lived through")
    if not high:
        r.held("sorter", "deep basket", "store", dict(fills="nook-3"), "gloves, sorted by the hand")
    else:
        r.held("box", "small chest", "container", dict(fills="nook-2"), "what the guards share", contents="stores", owner="the Hutan-Tzel")
    r.goods("food", W("s", .10) if high else dict(on="table"), "household", ["bowl", "snail meat cooked", "claw"], "a bowl of snails and a claw with a hole in it", wide=.5)
    for k in "nsew":
        r.free("hut-"+k, "zone:A", "a round wall of hide: spears and beds stand along it and nothing is pierced through it", wall=k)
    r.view("door", (.0, -1.9, 1.7), (.2, 1.4, .9), 13)
    r.view("back", (-1.2, 1.7, 1.75), (.8, -1.4, .8), 13)
    return r


def HutLow():
    return hut("HutLow", spike.LOW, "spike/low", "Low", "The naheesh's hut", "A round room of black hide on a bone post. The naheesh lives here, sells rubber, and keeps a bed for strangers.", False)


def HutHigh():
    return hut("HutHigh", spike.HIGH, "spike/high", "High", "The guards' hut", "The higher hut. Two guards sleep here and look over the hedge.", True)


def cellar(r=2.7, high=2.3):
    """The clay cellar where the bone posts end: rings of baked clay, three posts coming down through the roof, a wet floor on one side."""
    m = Mesh()
    top = lambda q: bone.clayroof(q, r)
    prof = [(r*.98, 0), (r*1.03, .35), (r, .7), (r*1.03, 1.05), (r*.97, 1.4), (r*.88, 1.75), (r*.66, 2.08), (r*.3, high), (0., high+.04)]
    A0 = np.linspace(0, 2*math.pi, 21)
    P = np.array([[V(q*math.cos(a), q*math.sin(a), z) for a in A0] for q, z in prof])
    gone = lambda a, w: abs(((a+math.pi/2+math.pi) % (2*math.pi))-math.pi) < w
    for i in range(len(prof)-1):          # what stops a walker: broad plates behind the clay
        for j in range(20):
            if not (i < 6 and gone((A0[j]+A0[j+1])/2, .22)):
                q = [P[i, j+1], P[i, j], P[i+1, j], P[i+1, j+1]]
                m.hull(q+[p*(1.12, 1.12, 1)+V(0, 0, .02*(i > 5)) for p in q])
    n = 60          # the wall: pressed on by hand, so it swells and dips between its coils
    Al = np.linspace(0, 2*math.pi, n+1)
    zs = [0, .10, .22, .35, .47, .59, .71, .83, .95, 1.06, 1.18, 1.30, 1.41, 1.53, 1.65, 1.76]
    swell = lambda a, z: .030*math.sin(5*a+2.1*z)*math.sin(4.3*z+3*a)+.016*math.sin(13*a-5*z)*math.sin(9*z+a)
    wall = lambda a, z: np.interp(z, [p[1] for p in prof[:6]], [p[0] for p in prof[:6]])+swell(a, z)
    G = np.array([[V(wall(a, z)*math.cos(a), wall(a, z)*math.sin(a), z) for a in Al] for z in zs])
    damp = lambda a, z: 1-.42*max(0, math.sin(a*1.+.6))**2*max(0, 1-z/1.3)-.30*max(0, math.sin(9*a+1.7*math.sin(3*a)))**8*min(1, z)
    C = np.array([[np.clip((.62-.10*math.cos(2*math.pi*z/.355)+3.0*swell(a, z))*damp(a, z), .12, .9)*np.array([1., .90, .82]) for a in Al] for z in zs])
    UV = np.array([[(a*r/4, z/4) for a in Al] for z in zs])
    N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))
    N *= -np.sign((N*G*(1, 1, 0)).sum())/np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]
    N[:, 0] = N[:, -1] = N[:, 0]
    for i in range(len(zs)-1):
        for j in range(n):
            if gone((Al[j]+Al[j+1])/2, .30):
                continue
            q = [(i, j+1), (i, j), (i+1, j), (i+1, j+1)]
            m.quad("SrClay", *(G[e] for e in q), [UV[e] for e in q], np.array([C[e] for e in q]), [N[e] for e in q])
    G_wall = G
    Q = bone.DOME_Q*r          # the roof: dragged by hand towards its middle, damp in long streaks, smoked over the bench
    drag = lambda a, q: (.012*math.sin(17*a+2*math.sin(5*a))+.007*math.sin(29*a+q))*min(1, q/.9)+.030*math.sin(3*a+q*2.2)*math.sin(q*3+a)*min(1, q/.8)
    G = np.array([[V(q*math.cos(a), q*math.sin(a), bone.claydome(q*math.cos(a), q*math.sin(a), r)) for a in Al] for q in Q])
    G[0] = [V(wall(a, 1.76)*math.cos(a), wall(a, 1.76)*math.sin(a), 1.76) for a in Al]

    def streak(a, q):          # wet that has drawn along the strokes: each starts and ends where it likes
        w = 0.
        for k, (n2, p2) in enumerate(((7, .4), (11, 2.1), (19, 4.4), (30, 1.))):
            w += max(0, math.sin(n2*a+p2+.7*math.sin(3*a+k)))**3*max(0, math.sin(q*(2.1+k*.6)+4*math.sin(2*a+k)+k))
        return min(1, w)
    C = np.array([[np.clip((.52+5.*drag(a, q))*(1-.45*math.exp(-(math.hypot(q*math.cos(a)+1.5, q*math.sin(a)-.6)/.65)**2)), .10, .8)*(1-.62*streak(a, q)*min(1, q/.35+.25))*np.array([1., .88, .79]) for a in Al] for q in Q])
    CUT = 3          # how many of its rings stop at the way in
    uv_ = np.array([[(q*math.cos(a)/4+.31, q*math.sin(a)/4+.17) for a in Al] for q in Q])          # flat over the dome: drawn round, its grain ran to a point
    whole = mesh.Mesh()
    whole.grid("SrClay", G, uv_, C, True, flip=True)
    P_, U_, C_, N_ = [np.concatenate([q[i] for q in whole.parts["SrClay"]]) for i in range(4)]
    c_ = P_.mean(1)
    on = ~((np.abs(np.arctan2(c_[:, 0], -c_[:, 1])) < .31) & (np.hypot(c_[:, 0], c_[:, 1]) > Q[CUT]))
    m.tris("SrClay", P_[on], U_[on], C_[on], N_[on])
    W_, D_ = G_wall, G          # the way in, high enough to stand in: cheeks of clay from the cut in the wall to a straight passage, its roof and its floor
    for j, x, f in ((42, -.52, 1), (48, .52, -1)):
        E = [W_[i, j] for i in range(len(zs))]+[D_[i, j] for i in range(1, CUT+1)]
        I = [V(x, min(p[1]+.06, -1.80), p[2]) for p in E]
        g_ = np.array([E, I])
        c_ = np.clip(.62-.10*np.cos(2*math.pi*g_[..., 2]/.355), .2, .9)[..., None]*np.array([1., .90, .82])*np.array([1., .8])[:, None, None]
        m.grid("SrClay", g_, np.stack([g_[..., 0]/4+.3, g_[..., 2]/4], -1), c_, True, flip=f < 0)
        m.poly("SrClay", [V(x, p[1], p[2]) for p in I][::f]+[V(x, -r-.9, 2.02), V(x, -r-.9, 0)][::f] if f > 0 else [V(x, -r-.9, 0), V(x, -r-.9, 2.02)]+[V(x, p[1], p[2]) for p in I][::-1], None, np.array([.46, .41, .37]))
        m.solid((x*1.2, -r-.35, 1.), (.2, 1.3, 2.))
    m.solid((0, -r+.0, 2.13), (1.3, 1.9, .2))
    m.quad("SrClay", V(-.55, -1.80, 2.06), V(.55, -1.80, 2.06), V(.55, -r-.9, 2.02), V(-.55, -r-.9, 2.02), None, np.array([.42, .38, .34]))
    m.quad("SrClay", V(-.55, -r-.9, .002), V(.55, -r-.9, .002), V(.55, -2.3, .002), V(-.55, -2.3, .002), None, np.array([.40, .36, .31]))
    coil = craft.Stock("SrClay", dict(all=(0, .06)), 4., "stone")
    for z, q in ((.02, .98), (.36, 1.0), (.72, .985), (1.07, 1.0), (1.42, .955), (1.76, .87), (2.09, .65)):          # the coils it was built of, thumbed together
        for a0, a1 in (((-math.pi/2+.24, 1.5*math.pi-.24),) if z < 1.8 else ((0, 2*math.pi),)):
            A2 = np.linspace(a0, a1, 49)
            craft.rope(m, [V((r*q*.985+.012*math.sin(11*a+z*5))*math.cos(a), (r*q*.985+.012*math.sin(11*a+z*5))*math.sin(a), z+.012*math.sin(7*a)) for a in A2], .058, coil, "all", sides=7, tail=False, col=np.array([1., .88, .78])*(.34 if z < .3 else .52))
    Qf = np.array([0, .08, .16, .24, .32, .40, .48, .55, .62, .69, .76, .83, .90, 1.02])*r          # the floor, trodden into lumps: wet and dark towards one side, and in patches
    wet = lambda x, y: math.exp(-(((x-.55)/.95)**2+((y+.75)/.55)**2)**1.6)*(1+.35*math.sin(5*x+3*y))
    lump = lambda x, y: math.sin(7.3*x+2*math.sin(3.1*y))*math.sin(8.1*y+1.7*math.sin(4.3*x)+1)
    pool = lambda x, y: sum(math.exp(-(math.hypot(x-px+.05*math.sin(14*y), (y-py)*1.3+.05*math.sin(11*x))/w2)**4) for px, py, w2 in ((-.75, -.15, .26), (.25, .45, .22), (-.25, -1.25, .30), (.75, 1.3, .24), (1.65, .1, .20)))
    G = np.array([[V(q*math.cos(a), q*math.sin(a), min(.004, .013*lump(q*math.cos(a), q*math.sin(a))-.006)) for a in Al] for q in Qf])
    C = np.array([[np.array([.52, .48, .42])*np.clip((1-.72*wet(p[0], p[1])-.38*min(1, math.hypot(p[0], p[1])/r)**5)*(1+.20*lump(p[0], p[1]))*(1-.68*min(1, pool(p[0], p[1]))), .12, 1.1) for p in g] for g in G])
    m.grid("SrClay", G, G[..., :2]/4+.5, C, True, flip=True)
    m.solid((0, 0, -.1), (2*r, 2*r, .2))
    for x in (-.5, .5):          # its posts of black bone, and the one across their heads
        beasts.bone(m, [V(x*1.24, -2.43, -.1), V(x*1.20, -2.37, .9), V(x*1.20, -2.24, 1.42), V(x*1.20, -1.98, 2.0)], [.115, .095, .095, .105], BEAST, "black", 10, knob=(None, 1.3))
    beasts.bone(m, [V(-.84, -1.90, 1.98), V(0, -1.90, 2.01), V(.84, -1.90, 1.99)], [.10, .085, .10], BEAST, "black", 10, knob=(1.35, 1.35))
    for a, q in ((.5, 1.7), (2.5, 1.6), (1.5, 1.9)):          # where the posts end, the clay burnt black about each
        x, y = q*math.cos(a), q*math.sin(a)
        for k2 in range(3):
            t = a+k2*2.1
            d = V(math.cos(t), math.sin(t), 0)*.10
            beasts.bone(m, [V(x*.88, y*.88, high+.1)+d*.6, V(x*.95, y*.95, 1.15)+d*1.3, V(x, y, -.1)+d*1.1], [.10, .075, .11], BEAST, "black", 7, knob=(1.3, 1.5), seed=k2)
        for z in (.45, 1.0, 1.6):
            bone.wound(m, (x*(1-.05*z), y*(1-.05*z), z), Z, .195, 5, .021, .66, seed=int(z*20)+int(a*9), loose=.05, sides=6)
        for k2 in range(3):          # where each comes through the roof the clay is burnt, and rootlets have found the way
            t = a+k2*2.1
            bone.rootmat(m, (x*.90+.07*math.cos(t), y*.90+.07*math.sin(t)), bone.claydome, .30, 7, int(a*10)+k2, .17, (.42, .33, .26))
        bone.collar(m, (x*.895, y*.895), .20, bone.claydome, int(a*10), .40)
        craft.rope(m, [V(x*(1-.05*z)+.185*math.cos(z*5+a), y*(1-.05*z)+.185*math.sin(z*5+a), z) for z in np.linspace(.15, 1.9, 30)], .0035, hang.SPARK, "all", sides=4, tail=False, col=np.array([.26, .56, 1.]))
        craft.turned(m, (x, y, 0), Z, [(0, .42), (.05, .36), (.09, .20)], craft.Stock("SrClay", dict(all=(0, .06)), 4., "stone"), "all", sides=20, col=.16)
        m.solid((x, y, 1.), (.4, .4, 2.))
    return m


def ClayCellar():
    r = Room("ClayCellar", "spike/cellar", "The clay cellar", "the Hutan-Tzel", kind="store", about="A round room of baked clay where the bone posts end. The tribe cured rubber in its warmth. Nobody stays long.", air=(.46, .50, .56), ambient=.36,
             gives=[dict(kind="treasure", what="a box of silver rings and river coins behind the post"), dict(kind="ingredient", what="resin on the trays, and what grows in the wet")])
    r.shell("InCellar", lambda: cellar())
    r.door("spike/cellar", (0, -3.5, 0), 0., "LeafCellar", lambda: leaf(SPIKE, 1.0, 1.92, "plank", 3))
    r.zone("A", (-2.3, -2.3, 0), (2.3, 2.3, 2.3))
    for i, (x, y, a, w, d) in enumerate(((2.15, -.35, math.pi/2, .55, .55), (2.05, -1.0, 1.2, .55, .55), (1.75, -1.55, .8, .55, .55), (.92, 1.72, math.pi-.45, .8, .6), (-1.75, 1.2, -2.0, .9, .7))):
        r.reserve(f"c-{i+1}", "store", (x, y, 0), a, (w, d, 1.2))
    r.built("trays", "top", "TraysIn", lambda: gear.bench_(1.7, .6, .80, SPIKE, "rubber"), (-1.75, -.45, 0), math.pi/2, (1.7, .6, .8))
    r.held("jar-1", "tall jar", "store", dict(fills="c-1"), "sap, sealed with clay")
    r.held("jar-2", "wide jar", "store", dict(fills="c-2"), "sap, half used")
    r.held("jar-3", "tall jar", "store", dict(fills="c-3"), "empty")
    r.held("box", "small chest", "container", dict(fills="c-4"), "what was hidden and not fetched", contents="valuables", lock=2, owner="the Hutan-Tzel")
    r.held("sack", "tied sack", "store", dict(fills="c-5"), "clay dust for the rollers")
    r.goods("tray", dict(on="trays"), "tools", ["resin", "resin#2", "resin#3", "bone meal"], "sap rolled thin, and bone meal")
    r.goods("lost", W("n", .5), "stores", ["skull", "bucket", "snail slime ingredient"], "a skull, a bucket and snail slime", wide=.8)
    r.glow("arc", (.95, .45, 1.15), (.45, .66, 1.), 3.6, .75, "blue sparks that creep down the bone")
    r.glow("arc-2", (-.75, .55, 1.0), (.45, .66, 1.), 3.2, .55, "blue sparks that creep down the bone")
    r.free("cellar-walls", "zone:A", "a wall of clay that sweats: nothing would hang on it", wall="n")
    r.free("cellar-w", "zone:A", "the same", wall="w")
    r.free("cellar-e", "zone:A", "the same", wall="e")
    r.free("cellar-s", "zone:A", "the way in", wall="s")
    r.view("door", (.3, -2.2, 1.65), (.0, 1.6, .8), 13)
    r.view("back", (-.4, 1.7, 1.7), (.6, -1.8, .7), 13)
    return r


def SkullRoom():
    L, WI, HI = 8.4, 5.2, 3.5
    r = Room("SkullRoom", "spike/skull", "In the leviathan's head", "the band's leader", kind="home", about="The brain-case of a leviathan, floored with planks. The leader of the band sleeps where the beast thought.", air=(.52, .44, .36),
             people=[dict(who="the band's leader", at="seat", side="front", does="counts what was taken")], gives=[dict(kind="treasure", what="the leader's chest: what the boats on this channel no longer need"), dict(kind="fight", what="the leader, and her spear")])

    def floor():
        import shapely
        m = Mesh()
        S = np.linspace(0, .62, 12)
        w = [bone._skull(s, L, WI, HI)[0]*.97 for s in S]
        x = [L*(s-.42) for s in S]
        g = shapely.Polygon([*zip(x, w), *[(a, -b) for a, b in zip(x[::-1], w[::-1])]])
        cover.boards_over(m, g, (0, 1), .0, DARK, .24, .05, 1.1, (0, 0), seed=3)
        m.solid((np.mean(x), 0, -.1), (x[-1]-x[0], 2*max(w), .2))
        return m
    r.shell("InSkull", lambda: bone.skull(inside=True, teeth=False))
    r.shell("InSkullFloor", floor)
    r.door("spike/skull", (-L*.42+.04, 0, 0), -math.pi/2, "LeafSkull", lambda: leaf(NAGA, 1.08, 1.90, "hide", 5))
    r.zone("A", (-3.35, -1.75, 0), (1.2, 1.75, 2.6))
    for s in (-1, 1):
        r.rec["lights"].append(dict(kind="daylight", id=f"eye-{s}", at=[-.7, s*1.55, 1.75], radius=4., strength=.42, colour=[1., .42, .22], shadow=False, fixture="the skin over the socket"))
    for i, (x, y, a, w, d) in enumerate(((.62, -1.22, 0, .75, .55), (.75, -1.15, .3, .8, .5), (.78, -.05, math.pi/2, .1, .1), (-2.45, .75, 0, .9, .9))):
        r.reserve(f"s-{i+1}", "store", (x, y, 0), a, (w, d, 1.2))
    r.built("bed", "berth", "SlingNaga", lambda: gear.slingbed(2.05, .9, NAGA), (-.75, 1.62, 0), 0, (2.1, .95, .5))
    r.built("table", "top", "TableNaga", lambda: gear.table(1.3, .7, .72, NAGA, "bone"), (-.6, -1.45, 0), math.pi, (1.3, .7, .72))
    r.built("seat", "seat", "SeatBone", lambda: bone.stool(), (-.55, -.62, 0), 1.25, (.5, .5, .44))
    r.built("fire", "hearth", "CoalsHut", lambda: gear.hearth(.9, .8, SPIKE, seed=3, spit=False, kind="coals"), (.30, .38, 0), 0, (.95, .85, .5))
    r.built("trophy", "wall", "TrophyIn", lambda: bone.trophies(1.7, 2.0, 7, NAGA), (1.0, 0, 0), -math.pi/2, (1.7, .3, 2.2))
    r.held("chest", "small chest", "container", dict(fills="s-1"), "what was taken this season", contents="valuables", lock=3, owner="the band's leader", must=True)
    r.held("lamp", "table candle", "light", dict(on="table", where=[.12, .5]), "from a chapel")
    r.held("basket", "small wide basket", "store", A("table", "right", .12), "teeth, sorted")
    r.goods("spoils", dict(on="table"), "household", ["coin", "gem garnet", "iron dagger", "wedl cyrodilic brandy", "swamp leviathan claws"], "coins, a garnet, a dagger with another man's mark and brandy", amount="full")
    r.goods("armour", dict(on="table"), "stores", ["boot", "chitin plate", "cloak"], "boots, a plate and a cloak that did not fit anyone")
    for k in "nsew":
        r.free("skull-"+k, "zone:A", "bare bone, and it leans in: nothing will hang on it", wall=k)
    r.view("door", (-3.1, .15, 1.65), (.6, -.1, .9), 13)
    r.view("front", (.9, .9, 1.6), (-2.8, -.7, .9), 13)
    return r


def wet():
    """The villa's own room under the hall: rose walls, a tide line, wading water over old boards, one dry ledge."""
    m = Mesh()
    lo, hi = -4.22, -.16
    w, l = 7.2-.42, 9.6-.42
    Pn = [(-w/2-.21, -l/2-.21), (w/2+.21, -l/2-.21), (w/2+.21, l/2+.21), (-w/2-.21, l/2+.21)]
    win = {1: [(2.0, 1.0), (7.0, 1.0)], 3: [(2.6, 1.0)], 0: [(1.5, 1.0)], 2: []}
    for i in range(4):
        a, b = Pn[i], Pn[(i+1) % 4]
        holes = [(s-ww/2, s+ww/2, 3.6-1.0-lo-7.2+3.6+.0, 0) for s, ww in ()]
        holes = [(s-ww/2, s+ww/2, .62-.40+.0+(-4.6-lo)+.4, .62-.40+(-4.6-lo)+.4+1.7) for s, ww in win[i]]
        holes = [(p, q, max(.05, y0), y1) for p, q, y0, y1 in holes]
        L = math.dist(a, b)
        old.thick(m, a, b, lo, [(0, hi-lo), (1, hi-lo)], holes, tide=-3.6, seed=i+2, out=False)
        for p, q, y0, y1 in holes:          # shut from outside with old boards, green light between them
            A0, u = V(*a, lo), V(*(np.subtract(b, a)/L), 0)
            n = V(u[1], -u[0], 0)
            for k in range(4):
                s0 = p+(q-p)*k/4+.02
                craft.member(m, A0+u*(s0+.11)+n*.16+Z*y0, A0+u*(s0+.11)+n*.16+Z*y1, .20, .04, WOOD, works.BOARDS[k], arris=0, up=n, col=np.array([.42, .52, .42]), seed=k)
            for f in (1, -1):
                Q = [A0+u*p+n*.20+Z*y0, A0+u*q+n*.20+Z*y0, A0+u*q+n*.20+Z*y1, A0+u*p+n*.20+Z*y1][::f]
                m.quad("SrGlass", *Q, [(.0, .20), (.1, .20), (.1, .24), (.0, .24)], np.array([.35, .75, .62]))
    import shapely
    g = shapely.box(-w/2, -l/2, w/2, l/2)
    cover.boards_over(m, g, (1, 0), lo, WOOD, .28, .05, .42, (0, 0), seed=5)
    m.solid((0, 0, lo-.1), (w, l, .2))
    led = shapely.box(-w/2, -l/2, w/2, -l/2+1.5)
    cover.boards_over(m, led, (1, 0), -3.30, WOOD, .24, .05, .8, (0, 0), seed=6)
    m.solid((0, -l/2+.75, -3.4), (w, 1.5, .2))
    for x in np.linspace(-w/2+.3, w/2-.3, 5):
        works.pole(m, (x, -l/2+1.4, lo), (x, -l/2+1.4, -3.36), .08, WOOD, tide=-3.5, sides=7)
    m.add(frame.stair(.9, .9, 1.1, COAST, "", seed=7), (.0, -l/2+2.4, lo), -math.pi/2)
    for y in np.linspace(-l/2+.4, l/2-.4, 6):
        craft.member(m, (-w/2-.1, y, -.36), (w/2+.1, y, -.36), .20, .26, WOOD, "beam0", col=.75, seed=int(y*3))
    m.add(old.column(2.6, .24, False, foot=0, tide=.7, seed=4), (1.7, 1.4, lo), 2.4)
    m.add(old.column(1.5, .24, True, foot=0, tide=.7, seed=5), (-.6, 3.0, lo))
    return m


def StiltHall():
    h = steps.HALL
    r = Room("StiltHall", "steps/hall", "The stilt-hall tavern", "the tavern-keeper", kind="inn", water=-3.6, about="A tavern laid on the walls of a drowned villa. A stair behind the counter goes down into the villa's own room, where the water comes to the waist and thieves keep their goods on the dry ledge.",
             people=[dict(who="the tavern-keeper", at="counter", side="back", does="sells"), dict(who="a diver", at="table-1", side="front", does="drinks"), dict(who="the cook", at="hearth", side="back", does="cooks")],
             gives=[dict(kind="trade", what="fish, rice, ale and swamp spirits"), dict(kind="bed", what="a bunk for the night"), dict(kind="trade", what="a fence on the ledge below, who buys what was stolen"), dict(kind="treasure", what="an heirloom chest under the water, at the foot of the broken column")])
    r.shell("InHall", lambda: inside(h))
    r.shell("InWet", wet)
    r.shell("StairWet", lambda: frame.stair(4.22, 4.0, 1.05, COAST, "n", seed=8), (-2.8, 4.25, -4.22), -math.pi/2)
    leaves(r, h, 0, "steps/hall", "LeafHall", lambda: leaf(COAST, 1.2, 2.05, "plank", 1))
    r.zone("A", (-3.5, -4.7, 0), (3.5, 4.7, 3.4))
    r.zone("L", (-3.35, -4.55, -3.3), (3.35, -3.15, -.5))
    r.windows(h)
    r.rec["lights"] = [l for l in r.rec["lights"] if l["id"] in ("window-1", "window-3")]
    r.built("hearth", "hearth", "HearthHall", lambda: gear.hearth(1.6, 1.3, COAST, hood=5.4, seed=6), (.2, .7, 0), 0, (1.6, 1.3, 1.2), use="cook")
    r.built("counter", "top", "CounterHall", lambda: gear.counter(3.0, .7, COAST, 1, "shell"), (1.5, 2.7, 0), 0, (3.0, .7, .95))
    r.built("berth-1", "berth", "BunkHall", lambda: gear.bunk(2.1, .95, 2, COAST, 4), (-3.0, -.95, 0), math.pi/2, (2.1, .95, .28), lie=.28)
    r.built("berth-2", "berth", "BunkHall", None, (-3.0, -3.25, 0), math.pi/2, (2.1, .95, .28), lie=.28)
    r.built("ledge", "top", "FenceBox", lambda: gear.counter(1.5, .6, OUTLAW, 7, "plank", .85), (-1.9, -4.0, -3.3), math.pi, (1.5, .6, .85))
    r.reserve("t-2", "table", (2.2, -2.75, 0), math.pi/2, (1.4, 1.4, .9))
    r.held("table-1", "round table", "table", dict(at="hearth", side="front", gap=1.25, slide=.3), "the divers' own table")
    r.held("table-2", "square table", "table", dict(fills="t-2"), "for whoever has goods to show")
    for i, (t, side) in enumerate((("table-1", "left"), ("table-1", "right"), ("table-1", "front"), ("table-2", "front"))):
        r.held(f"chair-{i+1}", "stool", "seat", A(t, side, .06), "a seat for whoever has just come in", user="a guest")
    r.held("shelves", "wide shop shelves", "store", W("n", .62), "bottles and dishes, behind the counter")
    r.held("cask", "narrow barrel stand", "store", W("n", .84), "the ale that is on")
    r.held("cask-2", "wide barrel stand", "store", W("n", .30), "ale for tomorrow")
    r.held("cupboard", "saxhleel low cupboard", "container", W("e", .60), "food and dishes", contents="food", owner="the tavern-keeper")
    r.held("jar", "tall jar", "store", A("counter", "left", .12), "water, let down for by night")
    r.held("basket-1", "wide basket", "store", W("e", .30), "roots for the pot")
    r.held("wood", "firewood", "store", A("hearth", "left", .3), "from a wreck: it burns green")
    r.held("lamp-1", "hanging lantern", "light", dict(over="table-1", where=[.5, .5], foot=2.05), "over the divers")
    r.held("lamp-2", "hanging lantern", "light", dict(over="counter", where=[.5, .5], foot=2.05), "over the counter")
    r.held("lamp-3", "hanging lantern", "light", O(.26, .30, foot=2.0), "by the bunks")
    r.held("net", "rope coils on a rail", "dressing", H("e", .46, 1.5), "a diver's lines, left for a debt")
    r.held("map", "small wall map", "dressing", H("s", .22, 1.6), "the streets below, as somebody remembers them")
    r.held("hang", "small hanging", "dressing", H("n", .20, 1.7), "the weaver of Karketa paid with it")
    r.held("fish", "drying elves ear", "dressing", O(.60, .78, foot=2.0), "for the stew")
    r.held("lid", "strongbox", "store", dict(on="ledge", where=[.75, .5]), "the fence's own box")
    r.held("sacks", "tied sack", "store", W("s", .47, "L"), "what came in last night")
    r.held("crates", "stack of crates", "store", W("s", .92, "L"), "jars with a merchant's seal on them")
    r.held("lamp-4", "hanging lantern", "light", O(.30, .6, "L", foot=1.95), "it is lit only when there is business")
    r.goods("on-1", dict(on="table-1"), "kitchen", ["ale", "bowl", "murkmire stew", "bread", "candle", "crab"], "ale, stew, a crab and the end of a loaf", amount="full")
    r.goods("on-2", dict(on="table-2"), "household", ["coin", "food wine bottle", "chart", "candle", "cheese", "bread"], "a chart, a candle and a coin that was cut from one of the old ones")
    r.goods("bar", dict(on="counter"), "for sale", ["ale", "bog brew", "fat sleeper stew", "food wine alto", "beaker"], "bog brew, wine and beakers", amount="full")
    r.goods("shelf", dict(on="shelves"), "kitchen", ["bottle", "bottle#2", "crock", "dish", "ewer", "honey"], "bottles, crocks and honey", amount="full")
    r.goods("chest-top", dict(on="cupboard"), "kitchen", ["dough", "ladle", "food leek", "mortar", "candle", "bread", "food gourd", "potato", "cheese"], "dough, a leek, bread and a ladle", amount="full")
    r.goods("fenced", dict(on="ledge"), "for sale", ["ingot silver", "gem amethyst", "lockpick", "moon sugar"], "silver, an amethyst, picks and moon sugar", owner="the fence", amount="some")
    r.glow("green", (-.6, .6, -2.4), (.35, .85, .70), 6., 1., "the lamps of the old street through the boards")
    r.rec["spots"].append(dict(id="heirloom", kind="container", at=[1.1, 2.2, -4.2], turn=.4, **{"for": "the villa's own chest, under water by the column"}))
    r.held("pallet-1", "sleeping pallet", "bed", dict(fills="berth-1"), "threepence, and the net over it is free", user="a guest")
    r.held("pallet-2", "sleeping pallet", "bed", dict(fills="berth-2"), "the same", user="a guest")
    r.free("hall-e", "zone:A", "windows, and the light off the water", wall="e")
    r.free("hall-s", "zone:A", "the door, and people waiting by it", wall="s")
    r.free("wet-s", "zone:L", "wet plaster behind the fence's goods", wall="s")
    r.free("wet-n", "zone:L", "it opens on the wading room", wall="n")
    r.free("wet-w", "zone:L", "rose plaster with the flood's line on it: it is the thing to look at", wall="w")
    r.free("wet-e", "zone:L", "the same", wall="e")
    r.view("door", (-.6, -4.4, 1.7), (.6, 1.6, 1.1), 15)
    r.view("counter", (2.9, 3.9, 1.75), (-1.8, -2.6, .9), 15)
    r.view("bunks", (2.6, -3.9, 1.75), (-2.6, .8, .9), 15)
    r.view("wet", (2.7, 3.9, -2.3), (-1.4, -3.6, -3.2), 15)
    return r


def RoseHouse():
    h = steps.ROSE
    r = Room("RoseHouse", "steps/rose", "The antiquary's house", "the antiquary", kind="home", about="A shop below and a bedroom above, in rose plaster. The antiquary buys what divers bring up out of the villas and sells it back to people who say that they are the families.",
             people=[dict(who="the antiquary", at="counter", side="back", does="sells")], gives=[dict(kind="trade", what="heirlooms and old Imperial armour from the drowned villas, and picks and rope to go and find more"), dict(kind="treasure", what="the best piece, in the locked chest at the foot of the bed")])
    r.shell("InRose", lambda: inside(h))
    r.shell("StairRose", lambda: frame.stair(2.6, 2.3, .90, COAST, "", seed=9), (1.42, .22, 0), math.pi/2)
    leaves(r, h, 0, "steps/rose", "LeafPlank", lambda: leaf(COAST, 1.1, 2.05, "plank", 2))
    r.zone("A", (-2.0, -2.6, 0), (2.0, 2.6, 2.4))
    r.zone("B", (-2.0, -2.6, 2.6), (2.0, 2.6, 5.3))
    r.windows(h)
    r.built("counter", "top", "CounterRose", lambda: gear.counter(1.7, .62, COAST, 9, "mat"), (-.75, .55, 0), 0, (1.7, .62, .95))
    r.held("shelves", "wide shop shelves", "store", W("n", .30), "what the water gave back")
    r.held("case", "narrow tall book shelves", "store", W("w", .60), "ledgers: who lost what, and where it lay")
    r.held("armour", "armour stand", "dressing", W("n", .25, "B"), "a centurion's, less one plate")
    r.held("stool", "stool", "seat", A("counter", "back", .12, slide=-.5), "hers", user="the antiquary")
    r.held("lamp", "hanging lantern", "light", dict(over="counter", where=[.4, .5], foot=1.78), "to look at a stone by")
    r.held("paint", "painting", "dressing", H("w", .30, 1.75, "B"), "somebody's grandmother: nobody has asked for her")
    r.held("jar", "painted urn", "store", W("n", .72), "from the third villa on the left")
    r.held("bed", "saxhleel bed", "bed", W("w", .68, "B"), "she sleeps over her stock", user="the antiquary", must=True)
    r.held("strong", "small chest", "container", W("s", .97, "B"), "the pieces that are not shown", contents="valuables", lock=4, owner="the antiquary")
    r.held("drawers", "chest of drawers", "container", W("n", .60, "B"), "clothes", contents="clothes", owner="the antiquary")
    r.held("mirror", "mirror", "dressing", H("n", .60, 1.75, "B"), "silvered in Gideon")
    r.held("desk", "narrow table", "table", W("s", .36, "B"), "where she cleans the finds")
    r.held("chair", "saxhleel chair", "seat", A("desk", "front", .06), "for the cleaning", user="the antiquary")
    r.held("lamp-b", "hanging lantern", "light", O(.45, .35, "B"), "over the desk and the bed")
    r.held("cloth", "small hanging", "dressing", H("n", .20, 1.75, "B"), "indigo, from the coast")
    r.goods("shown", dict(on="shelves"), "for sale", ["glazed bowl", "ewer", "old velothi scrap", "skull", "shell", "candle", "napkin", "bottle#3", "book", "beaker", "dish", "bottle", "crock"], "a glazed bowl, an ewer, dishes and bottles off the sea floor, a skull with a gold tooth", amount="full")
    r.goods("ledger", dict(on="case"), "papers", ["King of the Murkmire.esp:332E47", "King of the Murkmire.esp:332E48", "King of the Murkmire.esp:9849C1", "King of the Murkmire.esp:A75073", "chart", "ink", "pen"], "ledgers, a chart and ink")
    r.goods("counter-top", dict(on="counter"), "for sale", ["coin", "gem sapphire", "lockpick", "book", "candle", "gem sapphire"], "sapphires, a coin, picks and the book where she writes down what each of them was", amount="full")
    r.goods("find", dict(on="desk"), "tools", ["blade", "ingot silver", "soap", "old velothi ingot"], "a blade half cleaned, and soap")
    r.goods("book", dict(on="drawers"), "household", ["King of the Murkmire.esp:9849C2", "candle"], "Sighs of Blackwood, and a candle to read it by")
    r.free("stair-n", "zone:A", "the stair goes up along it", wall="e")
    r.free("rose-e", "zone:B", "the stair comes up here", wall="e")
    r.view("door", (.95, -2.38, 1.7), (-.45, 1.4, .92), 14)
    r.view("counter", (-1.6, 2.2, 1.7), (1.0, -1.8, .9), 14)
    r.view("above", (1.5, -2.2, 4.3), (-1.4, 1.4, 3.3), 14)
    return r


def Vault():
    HX = (-2.0, .2, -.85, 3.95)
    r = Room("Vault", "harbour/vault", "A warehouse of the arcade", "the factor", kind="store", water=-1.2, ambient=.95, air=(.60, .50, .42), about="Dry goods above, wet goods below. Dockers come in by the quay door; swimmers come in under it, and meet them on the stair.",
             people=[dict(who="the factor", at="desk", side="front", does="writes down what comes up")], gives=[dict(kind="trade", what="prizes from captured ships, one of each"), dict(kind="treasure", what="a sealed crate at the back of the flooded store"), dict(kind="way", what="a door under the harbour, open at all hours")])
    r.shell("InVault", lambda: old.vault(4.2, 8.4, 0., -4.2, 1.7, 1.3, HX, -1.2))
    r.shell("StairVault", lambda: frame.stair(4.2, 3.72, 1.05, ARCHON, "s", seed=3), (-1.42, .22, -4.2), math.pi/2)
    r.door("harbour/vault", (0, -4.17, 0), 0., "LeafVault", lambda: leaf(ARCHON, 1.3, 2.12, "plank", 3))
    r.door("harbour/vault-under", (0, -4.17, -4.2), 0., "LeafUnder", harbour.under, kind="entry", out=1.6, says="out to the harbour floor", partner="harbour/vault-under")
    r.zone("A", (-2.05, -4.1, 0), (2.05, 4.1, 2.6))
    r.zone("U", (-2.05, -4.1, -4.2), (2.05, 4.1, -.6))
    r.built("rack", "top", "RackVault", lambda: gear.counter(2.2, .6, ARCHON, 6, "plank", .8), (1.70, 2.6, 0), -math.pi/2, (2.2, .6, .8))
    r.built("rack-u", "top", "RackUnder", lambda: gear.table(2.0, .6, .7, ARCHON, "hatch"), (1.65, .6, -4.2), -math.pi/2, (2.0, .6, .7))
    r.held("desk", "desk", "table", W("e", .36), "where it is all written down")
    r.held("seat", "high stool", "seat", A("desk", "front", .06), "the factor's", user="the factor")
    r.held("crates", "stack of crates", "store", W("w", .14), "blades, in straw")
    r.held("crates-2", "stack of crates", "store", W("w", .30), "sealed for Stormhold")
    r.held("jars", "stack of jars", "store", W("w", .44), "oil")
    r.held("casks", "stack of small casks", "store", W("n", .88), "rum with the pirate's mark burnt off")
    r.held("barrel", "store barrel", "container", W("n", .46), "nails and hooks", contents="stores", owner="the factor")
    r.held("rope", "rope coils on a rail", "dressing", H("e", .55, 1.45), "for the hoist")
    r.held("jar-u", "tall jar", "store", W("w", .10, "U"), "sealed with wax: water does it no harm")
    r.held("jar-u2", "tall jar", "store", A("jar-u", "left", .08), "the same")
    r.held("jar-u3", "wide jar", "store", W("w", .32, "U"), "live clams, with a stone on the lid")
    r.held("basket-u", "net basket", "store", W("n", .55, "U"), "crabs, not for long")
    r.held("basket-u2", "fish basket", "store", W("e", .86, "U"), "clams by the hundred")
    r.goods("papers", dict(on="desk"), "papers", ["King of the Murkmire.esp:332E49", "King of the Murkmire.esp:2E5CCD", "lantern", "ink", "pen"], "a ledger, a lamp, ink and a letter of marque")
    r.goods("prizes", dict(on="rack"), "for sale", ["iron dagger", "blade", "claw", "potent shein", "greef", "horn"], "a dagger, a horn, shein and greef from a Dunmer hold", amount="full")
    r.goods("wet", dict(on="rack-u"), "stores", ["shell", "oyster meat", "ingot iron", "ingot steel", "turtle shell"], "oysters, shell and iron that waits for the smith", amount="full")
    r.rec["lights"].append(dict(kind="daylight", id="fanlight", at=[0, -3.6, 2.35], radius=6., strength=1.1, colour=[1., .86, .66], shadow=False, fixture="the gap over the quay door"))
    r.glow("arch", (0, -3.4, -2.6), (.42, .88, .82), 7., 1.3, "the lamp stones outside, through the slats")
    r.glow("arch-2", (.4, 1.8, -2.0), (.40, .80, .76), 6., .9, "light that has come in along the water")
    for z in "AU":
        for k in "nwes":
            r.free(f"vault-{z}{k}", f"zone:{z}", "brick that bends in overhead: goods are stacked at its foot and it is left to be seen", wall=k)
    r.view("door", (.9, -3.8, 1.7), (-.6, 2.6, .9), 14)
    r.view("stair", (.4, 3.7, 1.7), (-.6, -3.2, .4), 14)
    r.view("flooded", (.9, 3.4, -2.3), (-.4, -3.6, -2.9), 14)
    return r


def RoofHouse():
    h = harbour.ROOF
    r = Room("RoofHouse", "harbour/roof", "A pilot's house on the roof", "the pilot", kind="home", about="A mat-walled room on short legs over the Company's arcade. A pilot lives here with her hatchling and knows every keel by its sound.",
             people=[dict(who="the pilot", at="table", side="front", does="reads the harbour from her window")], gives=[dict(kind="passage", what="a place in her boat"), dict(kind="treasure", what="a pearl in the votive bowl, which nobody should take")])
    r.shell("InRoof", lambda: inside(h))
    leaves(r, h, 0, "harbour/roof", "LeafMat", lambda: leaf(ARCHON, 1.1))
    r.zone("A", (-2.3, -2.3, 0), (2.3, 2.3, 2.9))
    r.windows(h)
    r.held("bed", "saxhleel bed", "bed", W("n", .58), "her own bed", user="the pilot", must=True)
    r.held("table", "round table", "table", W("e", .55), "by the window that looks on the harbour")
    r.held("stool-1", "stool", "seat", A("table", "front", .06), "hers", user="the pilot")
    r.held("chest", "household chest", "container", W("w", .52), "clothes, a brass glass and a pilot's licence", contents="household", owner="the pilot", lock=1)
    r.built("burner", "hearth", "StoveRoof", lambda: hang.stove(.85, .58, .70, 3.1, (0, -.15), 3), (1.86, -1.86, 0), -math.pi/2, (.85, .58, .75), use="cook")
    r.held("jar", "tall jar", "store", W("w", .06), "sweet water, carried up")
    r.held("lamp", "hanging lantern", "light", O(.42, .45), "it is seen from the bar")
    r.goods("breakfast", dict(on="table"), "kitchen", ["dish", "red snapper meat cooked", "beaker", "food gourd", "bowl", "fork", "hammer"], "snapper, a gourd, one beaker, and what she was mending with", amount="full")
    r.goods("votive", W("w", .27), "household", ["bowl", "shell", "doll turtle"], "a votive bowl with a shell in it, and a doll", wide=.5)
    r.free("roof-s", "zone:A", "the door and her other window", wall="s")
    r.free("roof-w", "zone:A", "two windows' worth of harbour", wall="w")
    r.view("door", (-1.75, -2.0, 1.7), (.7, 1.2, .8), 13)
    r.view("back", (1.9, 1.9, 1.7), (-1.6, -1.5, .9), 14)
    return r


def HullHouse():
    K = {**harbour.HULL}
    r = Room("HullHouse", "harbour/hull", "Half a ship", "the haulers' family", kind="home", ambient=.95, air=(.62, .50, .38), about="The after half of a trader, keel to the sky. A family of haulers lives between her ribs; the bow end is dark and holds what they salvage.",
             people=[dict(who="the hauler", at="table", side="front", does="splices a cable"), dict(who="her mother", at="h-3", side="front", does="stirs")], gives=[dict(kind="trade", what="draughts for carrying more and tiring less"), dict(kind="treasure", what="the ship's own strongbox, in the bow, never opened")])
    l = K["l"]
    x0 = l*(K["cut"]-.5)

    def floor():
        import shapely
        m = Mesh()
        at = ship.lines(l, K["b"], K["d"])
        S = np.linspace(K["cut"], .985, 16)
        pts = [at(s, 1.)[:2] for s in S]
        g = shapely.Polygon([*[(x, y*1.0) for x, y in pts], *[(x, -y*1.0) for x, y in pts[::-1]]])
        cover.boards_over(m, g, (1, 0), 0., DARK, .24, .05, 1.25, (0, 0), seed=4)
        for c in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
            m.hull([(*q, z) for q in np.array(c.exterior.coords)[:-1] for z in (-.16, 0)])
        return m
    r.shell("InHull", lambda: ship.hull(inside=True, **K))
    r.shell("InHullFloor", floor)
    r.door("harbour/hull", (x0, 0, 0), -math.pi/2, "LeafShip", lambda: leaf(SOUL, 1.12, 2.05, "plank", 8))
    r.zone("A", (x0+.1, -2.2, 0), (2.4, 2.2, 2.9))
    r.zone("B", (2.4, -1.5, 0), (4.9, 1.5, 2.6))
    for i, (x, y, a, w, d) in enumerate(((1.25, -1.28, math.pi/2, .9, 2.05), (-1.10, 1.70, math.pi, 1.35, .85), (-2.2, 1.8, math.pi, .7, .5), (-.75, -1.80, 0, 1.2, .65), (-1.95, 0.0, 0, .01, .01), (0, 0, 0, .1, .1), (4.05, .70, math.pi, .65, .5), (4.4, .05, math.pi, .4, .4))):
        if i != 5:
            r.reserve(f"h-{i+1}", "store", (x, y, 0), a, (w, d, 1.2))
    r.built("h-6", "top", "ShelfBow", lambda: gear.table(1.2, .55, .62, SOUL, "hatch"), (2.95, .95, 0), 0, (1.2, .55, .62))
    r.built("berth-1", "berth", "BunkShip", lambda: gear.bunk(2.05, .92, 1, SOUL, 3), (.6, 1.72, 0), 0, (2.05, .92, .28), lie=.28)
    r.built("table", "top", "TableShip", lambda: gear.table(1.6, .8, who=SOUL, kind="hatch"), (-.6, -.05, 0), 0, (1.6, .8, .76), use="eat")
    r.built("net-bed", "berth", "HamShip", lambda: gear.hammock(2.5, .8, SOUL, seed=4), (3.3, -.65, 0), .05, (2.6, .9, 1.7))
    r.held("pallet", "sleeping pallet", "bed", dict(fills="h-1"), "the grandmother's, by the warm end", user="her mother")
    r.held("wood", "short firewood", "store", dict(fills="h-3"), "her upper works, a plank at a time")
    r.held("chest", "household chest", "container", dict(fills="h-4"), "a mate's sea-chest", contents="household", owner="the haulers' family", lock=1, must=True)
    r.held("stool", "stool", "seat", A("table", "back", .1), "for the guest", user="a guest")
    r.held("lamp", "hanging lantern", "light", dict(over="table", where=[.5, .5], foot=1.95), "it swung over the same table at sea")
    r.held("lamp-b", "hanging lantern", "light", O(.30, .5, "B", foot=1.95), "in the bow")
    r.held("rope", "rope coil", "store", A("net-bed", "right" , .1), "hauling line")
    r.held("rib", "strongbox", "store", dict(on="h-6"), "the ship's own: nobody has the key")
    r.held("crates", "crate", "store", dict(fills="h-7"), "sheaves and pins")
    r.held("jars", "murk jar", "store", dict(fills="h-8"), "tar")
    r.goods("meal", dict(on="table"), "kitchen", ["bread", "food salmon cooked", "bowl", "ale"], "bread, salmon and ale")
    r.goods("draught", dict(on="h-6"), "for sale", ["bottle", "bottle#3", "root"], "bottles of the haulers' draught and the root it is made from")
    r.goods("salvage", dict(on="h-6"), "stores", ["nail", "hinge", "hammer", "saw"], "nails, hinges and a hammer")
    r.held("pallet-1", "sleeping pallet", "bed", dict(fills="berth-1"), "the hauler's", user="the hauler")
    for z in "AB":
        for k in "nsew":
            r.free(f"hull-{z}{k}", f"zone:{z}", "her ribs and her planks lean in: they are the room's own dressing", wall=k)
    for s in (-1, 1):
        r.rec["lights"].append(dict(kind="daylight", id=f"seam-{s}", at=[-1.2, s*1.5, 2.0], radius=5., strength=1.2, colour=[1., .84, .62], shadow=False, fixture="a seam that has opened"))
    r.view("door", (x0+.5, .35, 1.7), (1.4, -.2, 1.), 14)
    r.view("bow", (4.2, .5, 1.6), (-1.6, -.2, 1.), 14)
    return r


def BurntRoom():
    h = gallery.BURNT
    r = Room("BurntRoom", "gallery/room", "A room off the gallery", "the smith's family", kind="home", about="One charred room off the covered street, its own coals in the middle of the wall. A smith who splits black glass lives here.",
             people=[dict(who="the glass-splitter", at="bench", side="front", does="splits black glass")], gives=[dict(kind="trade", what="arrowheads and knives of black glass"), dict(kind="treasure", what="an Imperial pay-box under the bunk, still sealed")])
    r.shell("InBurnt", lambda: inside(h))
    leaves(r, h, 0, "gallery/room", "LeafBurnt", lambda: leaf(BURNER, 1.1))
    r.zone("A", (-2.3, -1.7, 0), (2.3, 1.7, 2.7))
    r.windows(h, light=(.52, .64, .92))
    r.built("berth", "berth", "BunkBurnt", lambda: gear.bunk(2.05, .92, 1, BURNER, 5), (1.15, -1.25, 0), math.pi, (2.05, .92, .28), lie=.28)
    r.built("hearth", "hearth", "HearthBurnt", lambda: riverside.firebasin(1.1, .85, 8, BURNER), (-1.55, -1.15, 0), math.pi, (1.1, .85, 1.2), use="cook")
    r.built("bench", "top", "BenchGlass", lambda: gear.bench_(1.5, .6, .84, BURNER, "shell"), (1.95, .75, 0), -math.pi/2, (1.5, .6, .84))
    r.held("chest", "small chest", "container", W("s", .50), "the family's", contents="household", owner="the smith's family", lock=1)
    r.held("table", "small table", "table", W("w", .62), "one bowl each")
    r.held("stool", "stool", "seat", A("table", "front", .06), "his", user="the glass-splitter")
    r.held("jar", "wide jar", "store", W("n", .90), "water: a hot flake goes in it")
    r.held("lamp", "hanging lantern", "light", O(.62, .5), "over the table")
    r.held("board", "smith's tool board", "dressing", H("e", .28, 1.55), "tongs and wedges")
    r.held("wood", "short firewood", "store", W("w", .92), "mine props, the last of them")
    r.held("token", "narrow rail for tokens and cords", "dressing", H("s", .52, 1.6), "a cord for each who went down")
    r.goods("glass", dict(on="bench"), "for sale", ["obsidian", "hammer", "blade", "charcoal", "chisel", "leather strips"], "black glass, a hammer to split it, a blade and leather to bind it", amount="full")
    r.goods("bowls", dict(on="table"), "kitchen", ["bowl", "mud chowder", "beaker", "tong"], "chowder and a beaker, and the tongs he forgot")
    r.held("pallet-1", "sleeping pallet", "bed", dict(fills="berth"), "the family sleeps in turns", user="the glass-splitter")
    r.free("burnt-w", "zone:A", "the table and the smoke", wall="w")
    r.free("burnt-n", "zone:A", "the door, and the gallery beyond it", wall="n")
    r.view("door", (-.3, 1.5, 1.7), (.3, -1.4, .8), 13)
    r.view("corner", (2.0, 1.45, 1.7), (-1.6, -1.2, .7), 13)
    return r


ALL = dict(WeirHouse=WeirHouse, PostHouse=PostHouse, HutLow=HutLow, HutHigh=HutHigh, ClayCellar=ClayCellar, SkullRoom=SkullRoom, StiltHall=StiltHall, RoseHouse=RoseHouse, Vault=Vault, RoofHouse=RoofHouse, HullHouse=HullHouse, BurntRoom=BurntRoom)


def made(k):
    r = ALL[k]()
    dress.ROOMS[k](r)
    return r


def main(argv):
    look = "--look" in argv
    want = [a for a in argv if not a.startswith("--")] or list(ALL)
    bad = 0
    for k in want:
        r = made(k)
        faults, (n, lo, hi) = r.write(HERE/"draft"/"rooms", "ARGSrd")
        print(f"{k}: {n} pieces ({lo:.0f} to {hi:.0f}), {len(faults)} faults, {r.site.triangles()} triangles")
        for f in faults:
            print("   ", f)
        bad += len(faults)
        if look:
            r.shot(HERE/"draft"/"out"/f"room_{k}.pkl", HERE/"draft"/"maps")
            import see
            see.draw(HERE/"draft"/"out"/f"room_{k}.pkl", HERE/"draft"/"out"/k, list(r.rec["views"]))
    return bad


if __name__ == "__main__":
    main(sys.argv[1:])
