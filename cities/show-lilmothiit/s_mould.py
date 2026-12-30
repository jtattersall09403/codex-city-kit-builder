"""Scene five: a flooded meeting place lit by its own mould, under a clump of giant bamboo, and the passage below a dead crocodile's backbone that joins it."""
import math

import numpy as np

import den_fit as K
import den_form as F
import den_turf as T
import den_wild as N
import land
from den_stock import W, craft
from lite.mesh import Mesh
from rec import H, Room, Space, box, goods, it

CX, CY = land.AT["mould"]
WHO, FREE = "a mould-gatherer who did not come home", "free"
gz = lambda x, y: float(land.ground(CX+x, CY+y))
SPINE = [(8.5, -11.), (12.5, -5.), (14.8, 2.), (14.5, 9.), (12., 15.5)]


def SCENE(v):
    k = "mould"
    return dict(id="mould-halls", key=k, title="The halls that light themselves", peoples=["lilmothiit"], review=False, line="Glowing mould lights the flooded halls where the fox-folk's clans met. A passage from them runs under the backbone of a giant crocodile.", radius=34, rooms=["MouldHalls"], start=(-9., -19., 25.), hour="dusk",
                views=[v(k, "from the paddies", (-11.5, -19.), (3., 0., 5.2), 24), v(k, "the bone hill", (2.8, -13.5), (13., 1.5, 3.8), 24), v(k, "among the plates", (19.5, 13.5), (13.8, 3., 4.), 24), v(k, "down in the hollow", (-2.4, -2.9), (.6, 3.3, 1.8), 20), v(k, "from the lip", (-6.8, 2.8), (2., -.5, 2.2), 24)],
                inside=("MouldHalls", "s_mould", "halls"), stands_for=["lilmothiit-ruin-19-m110", "lilmothiit-ruin-20-m105", "lilmothiit-ruin-1-m107", "lilmothiit-ruin-m6-m97"],
                covers=["mould", "flood", "map-wall", "bamboo", "bone-roof", "plates", "ridge", "mouth", "den-door", "chamber", "run", "clay-shelf", "store-jars"])


def outside(s):
    s.section = "mould"
    o = np.array([CX, CY, 0.])
    m = Mesh()
    N.bamboo(m, (0, 0, 0), "old", 15, 1.0, 3, (.05, -.06))
    s.put("BambooOld", m, o+[1.3, -.9, gz(1.3, -.9)-.2], 0., "building")
    m = Mesh()
    N.bamboo(m, (0, 0, 0), "grown", 12, .8, 5, (-.08, -.03))
    s.put("BambooGrown", m, o+[-2.4, .7, gz(-2.4, .7)-.2], 0., "building")
    m = Mesh()
    N.bamboo(m, (0, 0, 0), "young", 9, .6, 7, (.08, .1))
    s.put("BambooYoung", m, o+[3.4, 1.7, gz(3.4, 1.7)-.2], 0., "building")
    # the way in, low in the hollow's side
    h = T.Hump((0, 0, 0), 3.2, 3.3, seed=71, mouths=[(-H-.1, "two")], dry=.25)
    m = Mesh()
    h.build(m, plants=70)
    q = o+[.2, 6.4, gz(.1, 2.6)-.02]
    s.put("DomeHollow", m, q, 0., "building")
    p, a, w, hh, _ = h.face(0)
    m = Mesh()
    K.mouth(m, (0, 0, 0), a, w, hh, 12, cloth=False, charms_=False)
    s.put("MouthTwoD", m, q+p+K.out(a)*1.0)
    s.put("DenDoor", K.door(w, hh, 1), q+p, a)
    s.slot("mould/halls", "DomeHollow", "DenDoor", q+p, a, hh, "the door in the hollow")
    # the bone hill, split along its top, plates standing in the split
    m = Mesh()
    b = T.Bank([(x, y, gz(x, y)-.2) for x, y in SPINE], (3., 6.5, 8.5, 7.5, 3.5), 3.1, 73, split=.75, ends=(3., 3.), dry=.3)
    b.build(m, plants=6.)
    s.put("BoneHill", m, o, 0., "building")
    r, n = b.r, 15
    for i in range(n):
        t = .10+.80*i/(n-1)
        j = int(t*r.n)
        p, d = r.P[j], r.T[j]
        k = math.sin(math.pi*(i+.8)/(n+.6))
        size = "high" if k > .86 else "mid" if k > .5 else "low"
        m = Mesh()
        N.plate(m, (0, 0, 0), 0., size, i, .9)
        s.put(f"BackPlate{i}", m, p-o*[1, 1, 0]*0+o+[0, 0, 3.1*k*.42+.25], math.atan2(d[1], d[0])+(.12 if i % 2 else -.1))
    e = r.P[int(r.n*.985)]
    a = math.atan2(*(r.T[-1][[1, 0]]))
    q = o+[e[0]+.2, e[1]+.3, gz(e[0], e[1]+1.5)]
    h = T.Hump((0, 0, 0), 2.7, 2.75, seed=74, mouths=[(a, "one")], snout=.8)
    m = Mesh()
    h.build(m, plants=40)
    s.put("DomeBone", m, q, 0., "building")
    p, a, w, hh, _ = h.face(0)
    m = Mesh()
    for k in (-1, 1):                                       # two ribs of the beast for its doorposts
        x = p+K.out(a)*1.0+K.side(a)*k*(w/2+.16)
        F.limb(m, [x-[0, 0, .3], x+[0, 0, .9]+K.side(a)*k*.10, x+[0, 0, 1.75], x+[0, 0, 2.45]-K.side(a)*k*.45, x+[0, 0, 2.7]-K.side(a)*k*.85], [.14, .13, .115, .08, .03], N.B, "all", 8, N.OLD)
    s.put("BoneMouth", m, q)
    s.put("DenDoorOne", K.door(w, hh, 3), q+p, a)
    s.slot("mould/bone", "DomeBone", "DenDoorOne", q+p, a, hh, "the hole behind the last plate")
    g = np.random.default_rng(8)
    c = 0
    while c < 60:
        x, y = g.uniform(-31, 31), g.uniform(-31, 31)
        if math.hypot(x, y) < 6.8 or min(math.hypot(x-u, y-v) for u, v in SPINE) < 5.5 or (abs(x+9) < 3 and y < -12):
            continue
        s.plant("fern" if c % 3 else "leafy", CX+x, CY+y, g.uniform(.6, 1.3), c)
        c += 1
    for x, y, k, t in ((-21, 14, "tree", 11.), (25, 22, "banana", 7.), (-17, -23, "palm", 2.4), (27, -12, "tree", 12.), (-3, 28, "tallpalm", 13.)):
        s.plant(k, CX+x, CY+y, t, x)


def lip(s):
    S_ = Space(s, "HollowLip", "The lip of the hollow", "a mould-gatherer's baskets on the turf above the bamboo", CX-9.4, CY-1.5, (2.6, 2.0), whose=WHO)
    S_.reserve("basket", "store", -.9, .8, 0., (.5, .5, .6))
    S_.reserve("basket-2", "store", -.2, 1.0, 0., (.45, .45, .3))
    S_.reserve("crate", "store", 1.2, .7, .4, (.65, .5, .4))
    S_.no_loose = "what he carried is beside his body, below"
    S_.things += [it("basket", "deep basket", "store", "mould, gone dark", WHO, fills="basket"), it("basket-2", "wide basket", "store", "empty", WHO, fills="basket-2"), it("crate", "crate", "store", "jars packed for the road", WHO, fills="crate"), it("stool", "stool", "seat", "he sat here", WHO, at="crate", side="front", gap=.3)]
    S_.write((1.6, -1.2, .8), "where he sat to sort it")


def halls():
    R = Room("MouldHalls", "The halls that light themselves", "four round halls, flooded to the shin and lit by mould, and a passage under a giant's backbone that leads up out of them", "ring", FREE, ((.030, .050, .045), (.018, .030, .028), (.024, .040, .036)), "open water, and what swims in it")
    A_ = F.Chamber((0, 0, 0), 4.4, 3.9, "mould", 81)
    B_ = F.Chamber((-11.2, 3.0, 0), 3.6, 3.3, "mould", 82)
    C_ = F.Chamber((-6.0, 14.4, 0), 5.6, 5.0, "mould", 83)
    D_ = F.Chamber((11.6, 5.4, .46), 3.1, 3.0, "bone", 84)
    ang = lambda a, b: math.atan2(b.at[1]-a.at[1], b.at[0]-a.at[0])
    da = np.array([1.2, -10.8, 1.0])
    runs = [("In", F.Run([A_.gate(-H+.1, "two"), (.9, -7.6, .55), (*da, H+.05)], "two", skin="mould", seed=90)), ("AB", F.Run([A_.gate(ang(A_, B_), "way"), B_.gate(ang(B_, A_), "way")], "way", skin="mould", seed=91)),
            ("BC", F.Run([B_.gate(1.35, "two"), (-10.6, 9.0, 0), C_.gate(-2.45, "two")], "two", skin="mould", seed=92)), ("CA", F.Run([C_.gate(-.95, "two"), (.2, 8.2, 0), A_.gate(1.45, "two")], "two", skin="mould", seed=93)),
            ("AD", F.Run([A_.gate(.40, "way"), D_.gate(ang(D_, A_), "way")], "way", skin="bone", seed=94))]
    db = np.array([15.8, 25.4, 1.7])
    bone = F.Run([D_.gate(1.15, "way"), (14.2, 11.6, .65), (16.2, 17.2, .9), (*db, -H-.05)], "way", "one", skin="bone", seed=95)
    A = [K.shelf(A_, 2.35, .95, 1.5), K.shelf(B_, 3.3, .95, 1.5), K.shelf(C_, 2.35, 1.0, 2.3), K.shelf(C_, .35, 1.0, 2.3), K.shelf(D_, -.9, .95, 1.5)]
    for k, c in zip("ABCD", (A_, B_, C_, D_)):
        m = Mesh()
        c.build(m)
        K.roots(m, c, 7, ord(k), (.5, 1.5))
        if k == "C":                                        # the clans' coast, cut in the clay of the last hall, on a wall that they rubbed clean
            T_ = F.tiles(__import__("shapely").geometry.box(c.R*1.12, .75, c.R*1.98, 2.95), np.linspace(c.R*1.12, c.R*1.98, 12), np.linspace(.75, 2.95, 6))
            ax = lambda P: F.unit(np.stack([c.at[0]-P[..., 0], c.at[1]-P[..., 1], .3*(c.at[2]+1.5-P[..., 2])], -1))
            F.skin(m, "LmEarth", T_, lambda u, v: (lambda P: P+ax(P)*(.05-.06*np.clip(np.maximum(abs(u/c.R-1.55)/.43, abs(v-1.85)/1.1), 0, 1.1)**8)[..., None])(c.f(u, v)), lambda P, u, v: np.stack([u/4, v/4], -1), ax, lambda P, n: np.full(P.shape, 1.0))
            K.painting(m, c, 1.55, .85, 4.3, 2.0, "coast", off=.075)
        if k == "D":                                        # what the beast's neck left: two ribs of a side cage round the room
            for t in np.arange(8)*math.tau/8+.45:
                if any(abs(math.remainder(t-g[0], math.tau)) < .42 for g in c.gates) or abs(math.remainder(t+.9, math.tau)) < .4:
                    continue
                P = [c.f(np.array(t*c.R), np.array(v))-c.dir(t)*.05 for v in np.linspace(-.05, c.v_[-1]*.93, 9)]
                F.limb(m, P, np.linspace(.10, .05, 9), N.B, "all", 7, np.array(N.OLD)*.95)
        R.here("Mould"+k, m, c.at, "room")
    for k, r in runs+[("Bone", bone)]:
        m = Mesh()
        r.build(m)
        if k == "Bone":
            N.backbone(m, r, .05, .95, .84, 4)
        elif k == "AD":
            N.backbone(m, r, .12, .88, .84, 5)
        R.here("MouldRun"+k, m, r.P[r.n//2], "room" if k == "Bone" else None)
    R.put("DenDoor", K.door(*F.WIDTHS["two"], 1), da, H+.05)
    R.door("mould/halls", "DenDoor", "", da, H+.05, *F.WIDTHS["two"], "out among the bamboo")
    R.put("DenDoorOne", K.door(*F.WIDTHS["one"], 3), db, -H-.05)
    R.door("mould/bone", "DenDoorOne", "", db, -H-.05, *F.WIDTHS["one"], "out behind the last plate")
    for i, (p, a, size) in enumerate(A):
        R.top(f"shelf-{i}", p, a, size)
    M_ = (.42, .95, .76)
    for k, c, w in (("a", A_, 150), ("b", B_, 105), ("c", C_, 230)):
        R.glow(f"mould-{k}", c.at+[0, 0, c.H*.62], w, M_, 8., 1.6, "the mould's own light, off every wall")
        R.glow(f"water-{k}", c.at+[.4, -.3, .7], w*.35, M_, 5., 1.0, "the same, thrown back by the water")
    for k, r in runs[:4]:
        p, a, w, h = r.at(.5)
        R.glow(f"run-{k}", p+[0, 0, 1.4], 24, M_, 3.6, .6, "the mould's own light")
    p, a, w, h = bone.at(.30)
    m, L = Mesh(), []
    L.append(K.lantern(m, p+[0, 0, h-.42], .36, .14))
    p, a, w, h = bone.at(.80)
    L.append(K.lantern(m, p+[0, 0, h-.42], .34, .13))
    L.append(K.lantern(m, D_.at+[.2, .3, 2.75], .4, .15))
    R.here("BoneLamps", m, D_.at)
    for i, p in enumerate(L):
        R.lamp(f"lamp-{i+1}", p)
    W_ = .34
    ring = lambda c: [(c.at[0]+(c.R+.12)*math.cos(t), c.at[1]+(c.R+.12)*math.sin(t)) for t in np.linspace(0, math.tau, 28, endpoint=False)]
    R.pools = [([(-18., -6.5), (6.0, -6.5), (6.0, 21.), (-18., 21.)], W_, (.42, .62, .55))]
    R.water = [dict(id=f"mould-water-{k}", level=W_, depth=W_, what="still water to the shin, warm, with the light of the walls in it", outline=[[round(x, 2), round(y, 2)] for x, y in ring(c)]) for k, c in zip("abc", (A_, B_, C_))]
    for n, c in zip("ABCD", (A_, B_, C_, D_)):
        R.zone(n, c)
    X = R.things
    st = lambda c, *q, who=FREE: [R.stand(c, t, p, w, who, i[0] if i else None) for t, p, w, *i in q]
    st(D_, (-1.75, "small chest", "a snake-hunter's: his bow, his arrows and gold", "chest"), (-.45, "deep basket", "crocodile eggs in reed"), (-2.35, "wide basket", "shed hide"), (2.0, "small wide basket", "teeth"), (.35, "crate", "a hunter's, chewed"))
    k = next(i for i, q in enumerate(X) if q["id"] == "chest")
    X[k] = box("chest", "small chest", "treasure", 1, "a snake-hunter's: his bow, his arrows and gold, on the one dry floor", FREE, fills="chest")
    st(A_, (3.6, "tall jar", "water that somebody meant to come back for"), (1.95, "wide basket", "mould, still shining", "mould"), who=WHO)
    st(B_, (2.3, "tall jar", "dry once"), (-1.6, "wide jar", "dry once"))
    st(C_, (-1.7, "tall jar", "the clans' water"), (3.4, "wide jar", "the clans' cups"), (.95, "tall jar", "the clans' water"), (3.75, "bench", "clan mothers sat to look at the coast"))
    X += [goods("s0", "shelf-0", "stores", "a gatherer's bottle, a candle and mushrooms", WHO, "bottle|candle|mushroom", "some"), goods("s1", "shelf-1", "offerings", "beakers set down by people who stood up to go", FREE, "beaker|dish", "some"), goods("s2", "shelf-2", "offerings", "a garnet at the place of a den that is not there", FREE, "gem garnet|bowl|beaker", "some"),
          goods("s3", "shelf-3", "offerings", "a drum and a flute", FREE, "drum|flute|bowl", "some"), goods("s4", "shelf-4", "stores", "a crocodile's hide and an iron dagger", FREE, "crocodile pelt|iron dagger", "some")]
    R.gives = dict(who=FREE, before="a hole full of bamboo", use="dungeon", open="by day", lock="none", gives=[dict(kind="goods", what="a basket of mould that still shines", new=False, at=["mould"]), dict(kind="treasure", what="the hunter's chest", new=False, at=["chest"]), dict(kind="knowledge", what="where three other dens lie", new=False, at=["shelf-2"])], why="no lamp burns, and he can see")
    R.view("the first hall", (.9, -3.5, 1.7), (-1.0, 2.2, 1.35), 17, .2)
    R.view("the second hall", tuple(B_.at+[2.6, -.9, 1.7]), tuple(B_.at+[-2.0, 1.2, 1.2]), 17, .2)
    R.view("the coast on the wall", tuple(C_.at+[1.2, -4.1, 1.7]), tuple(C_.at+[-.1, 4.0, 1.75]), 17, .2)
    p, a, w, h = bone.at(.08)
    q = bone.at(.55)[0]
    R.view("under the backbone", tuple(p+[0, 0, 1.55]), tuple(q+[0, 0, 1.55]), 19, .2)
    R.view("the dry room", tuple(D_.at+[-2.0, -1.2, 1.62]), tuple(D_.at+[1.4, .3, 1.0]), 17, .2)
    return R
