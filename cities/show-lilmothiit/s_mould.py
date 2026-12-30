"""Scene five: a flooded meeting place lit by its own mould, under a clump of giant bamboo, and the passage below a dead crocodile's backbone that joins it."""
import math

import numpy as np

import den_fit as K
import den_form as F
import den_green as E_
import den_rich as R_
import den_room as M_
import den_turf as T
import den_wild as N
import land
from den_stock import W, craft
from lite.mesh import Mesh
from rec import H, Room, Space, box, goods, it

CX, CY = land.AT["mould"]
WHO, FREE = "a mould-gatherer who did not come home", "free"
gz = lambda x, y: float(land.ground(CX+x, CY+y))
SLID = ((.40, 1, 5.0), (.68, 1, 4.2), (.52, -1, 4.6))     # where the hill's flank has slid: how far along, which side, how long
SPINE = [(8.5, -11.), (12.5, -5.), (14.8, 2.), (14.5, 9.), (12., 15.5)]


def SCENE(v):
    k = "mould"
    return dict(id="mould-halls", key=k, title="The halls that light themselves", peoples=["lilmothiit"], review=False, line="Glowing mould lights the flooded halls where the fox-folk's clans met. A passage from them runs under the backbone of a giant crocodile.", radius=34, rooms=["MouldHalls"], start=(-9., -19., 25.), hour="dusk",
                views=[v(k, "from the paddies", (-11.5, -19.), (3., 0., 5.2), 24), v(k, "the bone hill", (4.6, -13.6), (12.6, 0., 2.9), 20), v(k, "among the plates", (6.2, -4.4, 4.6), (13.4, 2.6, 3.9), 18), v(k, "down in the hollow", (-2.4, -2.9), (.6, 3.3, 1.8), 20), v(k, "from the lip", (-6.8, 2.8), (2., -.5, 2.2), 24)],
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
    s.put("MouthTwoD", m, q+p+K.out(a)*1.22)
    s.put("DenDoor", K.door(w, hh, 1), q+p, a)
    s.slot("mould/halls", "DomeHollow", "DenDoor", q+p, a, hh, "the door in the hollow")
    # the bone hill, split along its top, plates standing in the split
    m = Mesh()
    b = T.Bank([(x, y, gz(x, y)-.2) for x, y in SPINE], (4., 8.5, 11., 9.5, 4.5), 3.1, 73, split=.75, ends=(3., 3.), dry=.3, steep=1.25)
    b.build(m, plants=0)
    s.put("BoneHill", m, o, 0., "building")
    m = Mesh()
    lift = lambda x, y: land.ground(CX+np.asarray(x), CY+np.asarray(y))
    g = np.random.default_rng(4)
    up_ = lambda x, y: float(b.top(x, y)) if hasattr(b, "top") else 0.
    P = []
    x_ = np.linspace(-1, 1, 11)
    for q in range(3600):                                    # grass and fern over the whole hill, thick on its flanks
        i = int(g.integers(1, b.r.n)); u = float(g.uniform(-.97, .97))
        if abs(u) < .10 or any(abs(i-t*b.r.n)*b.r.length/b.r.n < l*.52 and u*sd > .12 for t, sd, l in SLID):
            continue
        k = b.section(i)
        w = np.interp(i/b.r.n, np.linspace(0, 1, 5), (4., 8.5, 11., 9.5, 4.5))/2
        h_ = math.cos(u*math.pi/2)**1.25*(1-.85*math.exp(-(u*float(np.mean((4., 8.5, 11., 9.5, 4.5)))/2/.75)**2))*3.1*k
        P.append(b.r.P[i]+b.r.S[i]*u*w*(.55+.45*k)+np.array([0, 0, h_-.02]))
    P = np.array(P)
    E_.sward(m, P[::3], 5, "fern")
    E_.sward(m, np.delete(P, slice(0, None, 3), 0), 6, "grass", (.22, .58))
    s.put("BoneSward", m, o, 0., "building")
    m = Mesh()                                              # its flank has slid twice: the backbone shows, and the ends of ribs
    for i, (t, sd, l) in enumerate(SLID):
        j = int(t*b.r.n)
        q = b.r.P[j]+b.r.S[j]*sd*4.25
        n_ = math.atan2(*(b.r.S[j]*sd)[[1, 0]])
        N.scar(m, (q[0], q[1], float(lift(q[0], q[1]))+.15), n_, l*1.25, 2.3, .95, i+3, 4+i % 2, i != 1, 1.75)
        for k in range(9):
            r_ = q+K.side(n_)*(k-2)*.9+K.out(n_)*g.uniform(.7, 1.6)
            E_.boulder(m, (r_[0], r_[1], float(lift(r_[0], r_[1]))+.05), g.uniform(.12, .30), i*9+k)
        s.put(f"BoneScar{i}", m, o)
        m = Mesh()
    r, n = b.r, 15
    for i in range(n):
        t = .10+.80*i/(n-1)
        j = int(t*r.n)
        p, d = r.P[j], r.T[j]
        k = math.sin(math.pi*(i+.8)/(n+.6))
        size = "high" if k > .86 else "mid" if k > .5 else "low"
        m = Mesh()
        N.plate(m, (0, 0, 0), 0., size, i, .9)
        h_ = N.PLATES[size]
        for j in range(9):                                  # the earth it broke, heaped about its root and grown over
            t_ = j*math.tau/9+i
            E_.boulder(m, (.30*h_*math.cos(t_)*.62, .14*h_*math.sin(t_), .34+.05*math.sin(j*2)), .10+.035*h_*(1+.4*math.sin(j*3+i)), i*11+j, .7, (.58, .50, .36), .85)
        E_.sward(m, [(.27*h_*math.cos(t_)*.75, .17*h_*math.sin(t_), .36) for t_ in np.arange(8)*math.tau/8+i], i+50, "grass", (.25, .6))
        s.put(f"BackPlate{i}", m, p-o*[1, 1, 0]*0+o+[0, 0, 3.1*k*.42+.15], math.atan2(d[1], d[0])+(.12 if i % 2 else -.1))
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
    wet = lambda x, y: any(math.hypot((x-a_)/1.25, y-b_) < r_-.3 for a_, b_, r_ in land.PADDIES)
    hill = lambda x, y: min(math.hypot(x-u, y-v) for u, v in SPINE)
    grow = lambda x, y: not wet(x, y) and hill(x, y) > 3.4 and math.hypot(x, y) > 2.5 and math.hypot(x+9.4, y+1.5) > 2.2 and math.hypot(x-.2, y-6.4) > 3.6
    for i, (x0, y0, x1, y1) in enumerate(((-24, -21, 0, 0), (0, -21, 25, 0), (-24, 0, 0, 21), (0, 0, 25, 21))):
        m = Mesh()
        E_.sod(m, lift, (x0-.5, y0-.5, x1+.5, y1+.5), lambda x, y: x0-.1 <= x <= x1+.1 and y0-.1 <= y <= y1+.1 and not wet(x, y), 1., .03, i)
        P = E_.strew(lift, (x0, y0, x1, y1), 1150, i+3, grow, 2.8, .35)
        E_.sward(m, P[::4], i, "fern")
        E_.sward(m, np.delete(P, slice(0, None, 4), 0), i+9, "grass", (.2, .60))
        for a_, b_, r_ in land.PADDIES:                     # rushes round each field's edge
            if x0 <= a_ < x1 and y0 <= b_ < y1:
                T_ = np.linspace(0, math.tau, 46)
                q = np.column_stack([a_+1.25*(r_-.35)*np.cos(T_), b_+(r_-.35)*np.sin(T_)])
                E_.sward(m, np.column_stack([q, lift(q[:, 0], q[:, 1])]), i+30, "dune", (.4, 1.0))
        s.put(f"MarshSward{i}", m, o, 0., "building")
    for i, (a_, b_, r_) in enumerate(land.PADDIES):
        s.water.append(dict(id=f"show-lilmothiit/paddy-{i}", what="a flooded field: brown, still, a hand deep", level=round(1.72*land.U, 1), at=land.world(CX+a_, CY+b_, 1.72), outline=[land.world(CX+a_+1.25*(r_+.2)*math.cos(t), CY+b_+(r_+.2)*math.sin(t))[:2] for t in np.linspace(0, math.tau, 28, endpoint=False)], flow=0))
    g = np.random.default_rng(8)
    c = 0
    while c < 60:
        x, y = g.uniform(-31, 31), g.uniform(-31, 31)
        if math.hypot(x, y) < 6.8 or hill(x, y) < 5.5 or (abs(x+9) < 3 and y < -12) or wet(x, y):
            continue
        k = ("fern", "leafy", "fern", "shrub")[c % 4]
        s.plant(k, CX+x, CY+y, g.uniform(.7, 1.3) if k != "shrub" else g.uniform(1.1, 2.), c)
        c += 1
    ring = [(27, "tree", 12.6), (30, "tallpalm", 13.), (31, "tree", 11.), (28, "banana", 5.5), (29, "tree", 12.9), (33, "tree", 12.), (28, "palm", 2.5), (32, "tallpalm", 15.)]
    for i in range(34):
        t = -1.75+i*(math.tau-.95)/34+.05*math.sin(i*5)
        r, k, h_ = ring[i*3 % 8]
        if -.35 < t < 1.25 and h_ > 6:                      # behind the plates the sky stays open
            k, h_ = (("shrub", 2.1), ("banana", 5.4), ("palm", 2.5))[i % 3]
        q = r+1.5*math.sin(i*2.7)
        s.plant(k, CX+q*math.cos(t), CY+q*math.sin(t), h_*(.86+.14*math.sin(i*1.9)**2), t)


def lip(s):
    S_ = Space(s, "HollowLip", "The lip of the hollow", "a mould-gatherer's baskets on the turf above the bamboo", CX-9.4, CY-1.5, (2.6, 2.0), whose=WHO)
    S_.reserve("basket", "store", -.9, .8, 0., (.5, .5, .6))
    S_.reserve("basket-2", "store", -.2, 1.0, 0., (.45, .45, .3))
    S_.reserve("crate", "store", 1.2, .7, .4, (.65, .5, .4))
    S_.no_loose = "what he carried is beside his body, below"
    S_.things += [it("basket", "deep basket", "store", "mould, gone dark", WHO, fills="basket"), it("basket-2", "wide basket", "store", "empty", WHO, fills="basket-2"), it("crate", "crate", "store", "jars packed for the road", WHO, fills="crate"), it("stool", "stool", "seat", "he sat here", WHO, at="crate", side="front", gap=.3)]
    S_.write((1.6, -1.2, .8), "where he sat to sort it")


def halls():
    R = Room("MouldHalls", "The halls that light themselves", "four round halls, flooded to the shin and lit by mould, and a passage under a giant's backbone that leads up out of them", "ring", FREE, ((.075, .110, .102), (.045, .066, .062), (.060, .088, .082)), "open water, and what swims in it")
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
    bone = F.Run([D_.gate(1.15, "broad"), (14.2, 11.6, .65), (16.2, 17.2, .9), (*db, -H-.05)], "broad", "one", skin="bone", seed=95)
    A = [K.shelf(A_, 2.35, .95, 1.5), K.shelf(B_, 3.3, .95, 1.5), K.shelf(C_, 2.35, 1.0, 2.3), K.shelf(C_, .35, 1.0, 2.3), K.shelf(D_, -.9, .95, 1.5)]
    for k, c in zip("ABCD", (A_, B_, C_, D_)):
        m = Mesh()
        c.build(m)
        K.roots(m, c, 15, ord(k), (.5, 1.7))
        soft = Mesh()
        M_.lips(m, c, .055, "LmEarth", .9)
        if k != "D":
            st_ = dict(A=.62, B=.2, C=.42)[k]
            M_.ribs(m, c, dict(A=7, B=6, C=8)[k], st_, dict(A=.13, B=.12, C=.16)[k], None, (.62,), .62, seed=ord(k))
            M_.hoop(m, c, .11, None, .62, ord(k))
            for i in range(dict(A=9, B=7, C=13)[k]):        # mould stands out of the wall in shelves
                t = st_+.45+i*math.tau/dict(A=9, B=7, C=13)[k]
                if k == "C" and abs(math.remainder(t-1.72, math.tau)) < .46:
                    continue
                M_.brackets(m, c, t, 1.2+.75*(i*7 % 3), .20+.06*(i % 3), 4+i % 3, i)
            M_.pool_bank(m, c, dict(A=(3.02, 1.78, 5.3), B=(2.3, 4.6), C=(-1.7, 4.15, .95, 1.72))[k], .70, dict(A=.72, B=.62, C=1.0)[k], ord(k))      # a kerb of earth over the water's level, to set things down on
            crown = R_.more(m, "Crown")
            for i in range(dict(A=7, B=5, C=10)[k]):        # mould with body, and its threads
                t = st_+.2+i*math.tau/dict(A=7, B=5, C=10)[k]
                if k == "C" and abs(math.remainder(t-1.66, math.tau)) < .52:
                    continue
                M_.fur(crown, c, t, (1.35, 2.35, 1.9, 2.9)[i % 4], (.62, .85, .5)[i % 3], i+ord(k))
            R_.fringe(crown, c, max(.4, c.R*.17), c.H-.12, 22, (.3, 1.1), ord(k))
            K.peg_rail(m, c, dict(A=5.45, B=4.6, C=2.55)[k], 1.75, 1.8, 7, 2, toys=False)
            K.peg_rail(m, c, dict(A=3.9, B=2.7, C=.35)[k], 1.75, 1.8, 7, 3, toys=False)
            for i, t in enumerate(dict(A=(2.2, 2.62, 3.7), B=(2.3, 3.2, 4.5), C=(2.2, 2.7, .2, .6))[k]):
                K.jar(m, c.at+c.dir(t)*(c.rz(.5)-.36)+[0, 0, .66], .62+.06*(i % 3), .22+.02*(i % 2), i % 2, i+ord(k), i == 1, state="smashed" if i == 2 else "whole")
        if k == "C":                                        # the clans' coast, cut in the clay of the last hall, and the mould has grown in the cuts
            M_.coast(m, c, 1.66, .95, 4.4, 2.2)
        if k == "D":                                        # what the beast's neck left: two ribs of a side cage round the room
            for t in np.arange(8)*math.tau/8+.45:
                if any(abs(math.remainder(t-g[0], math.tau)) < .42 for g in c.gates) or abs(math.remainder(t+.9, math.tau)) < .4:
                    continue
                P = [c.f(np.array(t*c.R), np.array(v))-c.dir(t)*.05 for v in np.linspace(-.05, c.v_[-1]*.93, 9)]
                F.limb(m, P, np.linspace(.10, .05, 9), N.B, "all", 7, np.array(N.OLD)*.95)
            M_.mats(soft, [(c.at[0]+.6, c.at[1]+.4, .5, 1.8, 1.1), (c.at[0]-.8, c.at[1]-.6, 1.9, 1.7, 1.0), (c.at[0]+.9, c.at[1]-1.0, .2, 1.5, .9)], 3, c.at[2]+.018)
            M_.log_seat(m, c.at+[-.15, -1.25, -.02], .20, .34, 3)
            M_.log_seat(m, c.at+[-1.15, .35, -.02], .17, .30, 8)
            for i in range(3):                              # bales of cut reed that he slept against
                q = c.at+c.dir(1.15+.28*i)*(c.rz(.3)-.40)+[0, 0, .17]
                F.limb(m, [q-c.side(1.15+.28*i)*.42, q, q+c.side(1.15+.28*i)*.42], [.15, .17, .15], K.S, "reed", 8, (1.1, .95, .62))
                for x in (-.22, .22):
                    craft.bind(m, q+c.side(1.15+.28*i)*x, c.side(1.15+.28*i), .172, 3, K.S, rope=.012, sides=8)
            M_.litter(soft, c.at, 2.6, 30, 5, (.06, .14))
            M_.pegs(m, c, -1.15, 1.6, 1.3, "bnb-h", 5)
            M_.drift(soft, c.at+c.dir(-2.2)*2.5, 1.1, .34, "LmEarth", 4, 4., .9)
            import den_lake
            den_lake.hoop_skin(m, c.at+c.dir(.12)*(c.rz(1.6)-.12)+[0, 0, 1.75], .12+math.pi, .42, "eel", 3)
            den_lake.hoop_skin(m, c.at+c.dir(-2.05)*(c.rz(1.6)-.12)+[0, 0, 1.70], -2.05+math.pi, .38, "hide", 4)
            K.nest(m, c.at+c.dir(2.55)*1.75, 2.55+H, 1.7, 1.4, 3)
            R.top("nest-eggs", c.at+c.dir(2.55)*1.75+[0, 0, .22], 2.55, (.7, .6, .4))
        R.here("Mould"+k, m, c.at, "room")
        R.here("SoftMould"+k, soft, c.at) if soft.count else None
    hollows = [bone.hole(t, k, .95, .42, .5, .36) for t, k in ((.115, 1), (.20, -1), (.31, 1), (.45, -1), (.58, 1), (.72, -1))]
    eggs = bone.hole(.165, 1, .35, .85, 1.3, .62)
    for k, r in runs+[("Bone", bone)]:
        m = Mesh()
        r.build(m)
        if k == "Bone":
            bones = R_.more(m, "Spine")
            N.backbone(bones, r, .05, .95, .84, 4)
            K.run_roots(m, r, 40, 3)
            N.banks(m, r, .48, .52, 7)
            for i, t in enumerate((.09, .145, .27, .33, .46, .60, .74, .86)):
                R_.run_claws(m, r, t, 1 if i % 2 else -1, 1.45+.12*(i % 3), .26, .5, i)
            g = np.random.default_rng(6)
            for i, t in enumerate((.10, .22, .37, .52, .66, .83)):      # charms and teeth from rib to rib, a lamp's niche, bones and boughs on the floor
                p, a, w, h = r.at(t)
                p2, a2, w2, h2 = r.at(t+.07)
                e = 1 if i % 2 else -1
                K.charms(m, p+K.side(a)*e*w*.80+[0, 0, h*.72], p2+K.side(a2)*e*w2*.80+[0, 0, h2*.72], .16, 5, i, .13)
                q = p-K.side(a)*e*w*.62
                for j in range(4):                          # stones, bones, twigs and a mat that nobody took up
                    E_.boulder(m, q+[g.normal(0, .16), g.normal(0, .4), .02], g.uniform(.05, .20), i*9+j, .6, np.array((.7, .62, .5))*g.uniform(.7, 1.1), .1)
                N.loose_bone(m, p+K.side(a)*e*w*.50+[0, 0, .01], a+g.uniform(-1, 1), g.uniform(.28, .5), .028, i)
                N.loose_bone(m, p-K.side(a)*e*w*.36+K.out(a)*.5+[0, 0, .01], a+g.uniform(-1, 1), g.uniform(.18, .3), .020, i+30)
                R_.scatter(m, p+K.out(a)*.3, .7, 10, i, "twig")
                if i in (1, 3):
                    M_.mats(m, [(p[0]+.1, p[1], a+.3, 1.3, .8)], i, p[2]+.02)
                E_.boulder(m, q+[0, 0, .03], g.uniform(.10, .2), i, .6, (.7, .62, .5), .1)
        elif k == "AD":
            N.backbone(m, r, .12, .88, .84, 5)
        R.here("MouldRun"+k, m, r.P[r.n//2], "room" if k == "Bone" else None)
    for i, (p, t, size) in enumerate(hollows):              # a lamp, a jar, whatever each hollow was dug for
        R.top(f"hollow-{i}", p, t, size)
        if i in (1, 4):
            m = Mesh()
            K.jar(m, p-K.out(t)*0, .30, .10, i % 2, i)
            R.here(f"HollowJar{i}", m, p)
    m = Mesh()
    p, t, size = eggs
    R_.scatter(m, p, .34, 60, 4, "straw")
    R_.scatter(m, p, .40, 30, 5, "twig")
    R.here("EggHollow", m, p)
    R.top("egg-hollow", p, t, size)
    R.put("DenDoor", K.door(*F.WIDTHS["two"], 1), da, H+.05)
    R.door("mould/halls", "DenDoor", "", da, H+.05, *F.WIDTHS["two"], "out among the bamboo")
    R.put("DenDoorOne", K.door(*F.WIDTHS["one"], 3), db, -H-.05)
    R.door("mould/bone", "DenDoorOne", "", db, -H-.05, *F.WIDTHS["one"], "out behind the last plate")
    for i, (p, a, size) in enumerate(A):
        R.top(f"shelf-{i}", p, a, size)
    GLOW = (.42, .95, .76)
    for k, c, w in (("a", A_, 330), ("b", B_, 240), ("c", C_, 520)):
        R.glow(f"mould-{k}", c.at+[0, 0, c.H*.62], w, GLOW, 8., 1.6, "the mould's own light, off every wall")
        R.glow(f"water-{k}", c.at+[.4, -.3, .7], w*.35, GLOW, 5., 1.0, "the same, thrown back by the water")
    for k, r in runs[:4]:
        p, a, w, h = r.at(.5)
        R.glow(f"run-{k}", p+[0, 0, 1.4], 90, GLOW, 3.6, .6, "the mould's own light")
    p, a, w, h = bone.at(.30)
    m, L = Mesh(), []
    L.append(K.lantern(m, p+[0, 0, h-.42], .36, .14))
    p, a, w, h = bone.at(.80)
    L.append(K.lantern(m, p+[0, 0, h-.42], .34, .13))
    L.append(K.lantern(m, D_.at+[.2, .3, 2.75], .4, .15))
    p, a, w, h = bone.at(.52)
    R.day("split", p+[0, 0, h-.15], p+[.3, .4, 0], 1500, (.72, .84, 1.), 6., .9, .3, "a split in the hill between two plates")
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
    st(A_, (3.02, "tall jar", "water that somebody meant to come back for"), (1.78, "wide basket", "mould, still shining", "mould"), who=WHO)
    R.by(B_, 2.3, 2.55, .4, "tall jar", "dry once", FREE)
    R.by(B_, 4.6, 2.5, .8, "wide jar", "dry once", FREE)
    st(C_, (-1.7, "tall jar", "the clans' water"), (4.15, "wide jar", "the clans' cups"), (.95, "tall jar", "the clans' water"))
    R.by(C_, 1.72, 2.4, 1.72-H, "bench", "clan mothers sat to look at the coast", FREE)
    X += [goods("eggs", "nest-eggs", "stores", "eggs, still warm: something lives here", FREE, "hackwing egg|hackwing egg|bantam guar egg", "some")]
    X += [goods("eggs-2", "egg-hollow", "stores", "a clutch of eggs in straw, warm on top", FREE, "hackwing egg|bantam guar egg|hackwing egg", "full")]
    R.fill("bone-hollow", [q for i, q in enumerate(hollows) if i not in (1, 4)], [("a candle, burnt to a stump", "candle"), ("teeth and a stone", "gem garnet|candle"), ("a candle and a bowl", "candle|bowl"), ("mushrooms", "mushroom|candle")], FREE)
    X += [goods("s0", "shelf-0", "stores", "a gatherer's bottle, a candle and mushrooms", WHO, "bottle|candle|mushroom", "some"), goods("s1", "shelf-1", "offerings", "beakers set down by people who stood up to go", FREE, "beaker|dish", "some"), goods("s2", "shelf-2", "offerings", "a garnet at the place of a den that is not there", FREE, "gem garnet|bowl|beaker", "some"),
          goods("s3", "shelf-3", "offerings", "a drum and a flute", FREE, "drum|flute|bowl", "some"), goods("s4", "shelf-4", "stores", "a crocodile's hide and an iron dagger", FREE, "crocodile pelt|iron dagger", "some")]
    R.gives = dict(who=FREE, before="a hole full of bamboo", use="dungeon", open="by day", lock="none", gives=[dict(kind="goods", what="a basket of mould that still shines", new=False, at=["mould"]), dict(kind="treasure", what="the hunter's chest", new=False, at=["chest"]), dict(kind="knowledge", what="where three other dens lie", new=False, at=["shelf-2"])], why="no lamp burns, and he can see")
    R.view("the first hall", (.9, -3.5, 1.7), (-1.0, 2.2, 1.35), 17, .2)
    R.view("the second hall", tuple(B_.at+[2.6, -.9, 1.7]), tuple(B_.at+[-2.0, 1.2, 1.2]), 17, .2)
    R.view("the coast on the wall", tuple(C_.at+[3.1, -2.5, 1.7]), tuple(C_.at+[-1.1, 3.6, 1.75]), 15, .2)
    p, a, w, h = bone.at(.08)
    q = bone.at(.55)[0]
    R.view("under the backbone", tuple(p+[0, 0, 1.55]), tuple(q+[0, 0, 1.75]), 15, .2)
    R.view("the dry room", tuple(D_.at+[-2.0, -1.2, 1.62]), tuple(D_.at+[1.4, .3, 1.0]), 17, .2)
    return R
