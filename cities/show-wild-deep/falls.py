"""The Spray-Folk's village: two ragged stacks of shells and ships' ends on props against a sea cliff, either side of a waterfall, and the quiet cave behind the water."""
import math

import numpy as np

import deep
import growth as g
import peoples as p
from base import Space, carved, pads
from jungle import dark
from stock import BLEACHED, DRIFT, NET, REED, SEA, SHINGLE, ease, mesh, rand
from lite import craft, wares, works
from stock import RUST
from lite.hollow import Hollow, noise

TOP = 19.5


def front(x):
    x = np.asarray(x, float)
    return .6*np.sin(x*.21+.4)+.35*np.sin(x*.53)-5.5*ease(np.abs(x), 23., 31.)+2.2*np.exp(-(x/3.2)**2)


def brow(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return TOP+1.1*np.sin(x*.13+2)+.5*np.sin(x*.37)+.3*np.sin(y*.4)-2.6*np.exp(-(x/2.6)**2)-(TOP+2.)*ease(np.abs(x+.8*np.sin(y*.3)), 21.5, 33.)


def foot(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = -y+.8*np.sin(x*.4)
    bank = 1.5-5.2*ease(d, 7.5+2.*np.cos(x*.12), 15.5)
    pool = np.hypot(x/4.4, (y+3.6)/3.4)
    return bank-(bank+2.2)*(1-ease(pool, .62, 1.05))


def around(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return np.where((np.abs(x) < 29) & (y > -24) & (y < 13), -7., np.where((y > 8) & (np.abs(x) < 60), np.maximum(brow(x, y)-.2-.12*np.clip(y-14, 0, 60), -4.), -4.))


def cliffside():
    H = Hollow((-30.5, -25.5, -5.2), (30.5, 14, 23.4), deep.SEA.rock(seed=71, out=1.5), h=.31).level((-10.6, -6.2, .8), (-17.4, -6.6, 2.), (-14.4, -4.8, 1.2), (13.4, -4.4, .8), (15.2, -4.6, .9))
    H.port((.3, 10.2, 1.5), (0, 1), "walk")
    H.cliff(front, brow, foot, lean=.05)
    H.way([(0, 13.5, TOP-2.7), (0, 8, TOP-2.8), (0, 3.4, TOP-3.0), (0, -1., TOP-3.2)], [(3.8, 5), (3.8, 5), (3.4, 5), (3.2, 5)])
    H.way([(.3, 10.2, 1.5), (.3, 7.2, 1.5), (.1, 4.4, 1.5), (0, 1.5, 1.5)], ["walk", (3.0, 3.1), (3.6, 3.4), (5.5, 4.2)])
    H.shelf([(-4.8, -3.8, 1.45), (-3.6, -.2, 1.5), (-1.4, 1.7, 1.5), (.3, 3.0, 1.5)], 1.9, thick=1.8, under=.2)
    for i, (x, y, z, h) in enumerate(((-5.2, -9.4, -.6, (1.8, 1.4, 1.2)), (5., -8.6, -.9, (2., 1.5, 1.3)), (-22, -9, -.8, (2.6, 1.9, 1.8)), (22.6, -10.4, -1.0, (2.4, 2., 1.8)), (16., -15.5, -2.0, (1.8, 1.4, 1.6)), (-12.4, -16.4, -2.4, (2.0, 1.5, 1.8)), (2.6, -.4, 1.5, (1.0, .8, .9)))):
        H.block((x, y, z), h, i*1.3, .2, i)
    pads(H, "FallStacks")
    return H, H.cut(30000)


def yaw_out(o):
    return math.atan2(o[0], -o[1])


# ---- spaces
def fall_stacks():
    s = Space("FallStacks", "The stacks by the fall", "Two ragged stacks of shells and ships' ends stand on props either side of a waterfall. The water is so loud that the people talk with their hands.", "falls", inside=False, kind="street", people="spray-folk", hour="dusk")
    C, R = deep.SEA, rand("fall stacks")
    H, V = carved("cliffside", cliffside)
    v = V.V
    c = C.colour(V, wet=.15, low=.36)
    z = v[:, 2]
    weed = ease(1.6-z, 0, 1.2)[:, None]*(ease(noise(v[None], 5, 1.6, 2)[0], -.3, .5)[:, None])
    c = c*(1+weed*(np.array([.66, .74, .40])-1))
    spray = np.exp(-(v[:, 0]/5.)**2)[:, None]*(v[:, 1:2] < 5)
    c = c*(1-spray*np.array([.42, .30, .38]))
    s.shell("SeaCliff", V, *C.sheets, colour=c, cell=21.)
    m = mesh.Mesh()
    g.talus(m, V, R, 130, (.15, .9), SEA, (.95, .98, .95), lambda q: (q[:, 2] < 4) & (q[:, 2] > -.15))
    s.piece("ShoreStones", m, kind="building")
    m = mesh.Mesh()                                                    # what the spray waters
    for i in range(150):
        x = R.choice((R.uniform(-7, 7), R.uniform(-24, 24)))
        q = H.hit((x, -14., R.uniform(3, 18)), (0, 1, 0), 30.)
        if q is None or abs(x) < 2.2:
            continue
        o = H.out_(q)*(1, 1, 0)
        g.creeper(m, q+(0, 0, .3), R, R.choice(("curtain", "ivy", "trails", "beard")), R.uniform(.7, 1.6), R.uniform(.8, 2.8), o/max(np.linalg.norm(o), .3))
    s.piece("CliffGreen", m, kind="building")
    # what stands where: name, model, x, how far its back is let into the cliff, height of its floor
    P1, P2, P3 = 3.7, 8.3, 12.6
    Q1, Q2, Q3 = 3.5, 8.6, 13.6
    houses = [("ClamA", p.clam(6., seed="clam a", door=.4), -12.6, 2.2, P1), ("SternA", p.hull(6.2, 4.2, 2.9, seed="stern a"), -8.8, -1.7, P2), ("ClamB", p.clam(4., seed="clam b", door=0., head=1.6), -18.2, 1.4, P3),
              ("SternB", p.hull(7., 5., 3.1, seed="stern b", windows=4), 8.6, -1.7, Q1), ("ClamC", p.clam(8., seed="clam c", door=-.6, head=2.0), 13., 3.0, Q2), ("BowC", p.hull(5., 3.4, 2.6, "bow", "bow c"), 6.6, -1.7, Q3)]
    at = {}
    for k, m, x, back, zf in houses:
        y = float(front(x))+.05*(zf-1)+back
        at[k] = (x, y, zf, m)
        s.piece(k, m, kind="building", at=(x, y, zf))
    # the way up: planks, stairs and ladders along the rock
    F = lambda x, z, off=-1.0: (x, float(front(x))+.05*(z-1)+off, z)
    ya = at["ClamA"][1]-6.4
    yc = at["ClamC"][1]-8.5
    walks = [("WalkLow", [(-5.2, ya+.2, 1.55), (-8.4, ya, P1), (-17.4, ya, P1), (-21.2, ya+1.2, P1), F(-22.4, P1, -1.2)], "l", "l"), ("WalkMid", [F(-22.2, P1), F(-16.4, P2-.02), F(-4.6, P2)], "l", "r"),
             ("WalkHigh", [(-15.2, at["ClamB"][1]-4.6, P3), (-21., at["ClamB"][1]-4.6, P3)], "l", "l"), ("WalkRight", [F(20.8, 1.5), F(17.6, Q1), F(5.0, Q1)], "l", "r"), ("WalkFront", [F(20.4, Q1-.6), (21., yc+2., Q2-1.4), (20.2, yc, Q2), (8.6, yc, Q2)], "l", "r"),
             ("WalkTop", [F(18.4, Q3), F(3.6, Q3)], "l", "r")]
    s.walks = {}
    for k, path, cliffward, rail in walks:
        P = np.array(path)
        d = P[-1]-P[0]
        side = "l" if d[0] < 0 else "l"
        left = "r" if d[0] < 0 else "l"                               # the cliff is north: on the right of who walks west
        s.piece(k, p.plankwalk(path, 1.35, k, rail="l" if left == "r" else "r", props=left), kind="building")
        s.walks[k] = path
    m = mesh.Mesh()
    for x, z0, z1, off in ((-15.6, P2, P3, -1.0), (17.8, Q2, Q3, -1.2)):
        q = F(x, z0, off)
        n = mesh.Mesh()
        n.add(works.ladder(z1-z0, BLEACHED, REED, w=.5, seed=3))
        m.add(n, at=(q[0], q[1]+.55, z0))
    p.deck(m, 16.9, F(17.8, Q2)[1]-1.5, 18.6, F(17.8, Q2)[1]+.2, Q2, BLEACHED, R)
    p.deck(m, -16.6, F(-15.6, P3)[1]-3.6, -14.8, F(-15.6, P3)[1]+.2-1.0, P3, BLEACHED, R)
    s.piece("StackLadders", m, kind="building")
    s.piece("SprayBridge", p.ropebridge(F(-4.4, P2, -1.05), (5.2, yc+.3, Q2-.1), 1.1, .9, "spray"), kind="building")
    # what holds them up: masts from the shore and the rock
    m = mesh.Mesh()
    for k, xs, ys in (("ClamA", (-2.1, .2, 2.2), (-4.4, -2.0)), ("SternA", (-1.5, 1.5), (-1.2, -5.2)), ("ClamC", (-3.0, 0., 3.0), (-6.2, -3.0)), ("SternB", (-1.8, 1.8), (-1.4, -6.)), ("ClamB", (-1.2, 1.3), (-2.9,)), ("BowC", (-1.0, 1.0), (-1.2, -3.8))):
        x, y, zf, _ = at[k]
        for u in xs:
            for w in ys:
                top = np.array([x+u, y+w, zf-(.35 if "Clam" not in k else .55)-(.35 if k[0] == "S" else 0)])
                q = H.hit(top-(0, 0, .3), (u*.10, .55 if w > -3.5 or zf > 6 else .12, -1.), 14.)
                if q is not None:
                    if any(abs(q[0]-a[0]) < 2.6 and q[2] > a[2] and abs(q[1]-a[1]) < .1 for a in ()):
                        continue
                    p.prop(m, q+(0, .1, -.3), top, R, R.uniform(.10, .16))
    s.piece("StackProps", m, kind="building")
    # masts, sailcloth, nets, kelp, the hands that tell
    m = mesh.Mesh()
    for k, u, w, h in (("SternA", 0, -3.6, 4.6), ("BowC", .2, -2.6, 5.2), ("SternB", 1.2, -4.4, 3.4)):
        x, y, zf, _ = at[k]
        d = 2.9 if k != "BowC" else 2.6
        works.pole(m, (x+u, y+w, zf+d-.2), (x+u+.1, y+w, zf+d+h), .11, BLEACHED, sides=8, seed=2)
        works.pole(m, (x+u-1.5, y+w, zf+d+h*.72), (x+u+1.6, y+w, zf+d+h*.76), .06, BLEACHED, sides=6, seed=4)
        for q in (-1.3, -.5, .4, 1.3):
            L = R.uniform(.8, 1.9)
            craft.rope(m, [(x+u+q, y+w, zf+d+h*.73), (x+u+q*1.03, y+w, zf+d+h*.73-L)], .012, REED, sides=3)
            p.earshells(m, (x+u+q, y+w, zf+d+h*.73-.2), (x+u+q+.02, y+w, zf+d+h*.73-.2), R, None, 1, (L, L+.1), 3)
        for q in ((-2.1, -1.), (2.1, -1.), (0, 2.2)):
            craft.rope(m, [(x+u+.1, y+w, zf+d+h-.2), (x+u+q[0], y+w+q[1], zf+d)], .016, REED, sides=3)
    s.piece("StackMasts", m, kind="building")
    m = mesh.Mesh()                                                    # the landing: nets on a line, a capstan for the hull that is wound up
    s.piece("Capstan", p.capstan(), kind="furniture", at=(-7.4, -7.4, float(foot(-7.4, -7.4))-.02), yaw=.4)
    s.piece("Anchor", p.anchor(), kind="furniture", at=(-9.6, -8.6, float(foot(-9.6, -8.6))-.1), yaw=1.1)
    s.piece("HalfHull", works.boat(5.4, 1.6, .62, BLEACHED, "lapped", REED, seed=5), kind="furniture", at=(8.4, -9.4, float(foot(8.4, -9.4))+.35), yaw=1.9)
    m = mesh.Mesh()
    for x, y in ((11.2, -14.6), (12.2, -12.2), (11.3, -9.4)):            # rope thrown down in coils on the jetty
        for q in range(9):
            a_, r_, u, v = np.linspace(0, math.tau, 15), R.uniform(.17, .34), R.uniform(-.05, .05), R.uniform(-.05, .05)
            craft.rope(m, [(x+u+r_*math.cos(b), y+v+r_*R.uniform(.88, 1.)*math.sin(b), 1.275+.021*q+.012*math.sin(3*b+q)) for b in a_], .020, REED, sides=5)
        craft.rope(m, g.smooth([(x+.25, y, 1.29), (x+.5, y-.3, 1.275), (x+.35, y-.8, 1.275), (x+.6, y-1.2, 1.275)], 9), .020, REED, sides=5)
    s.piece("JettyRope", m, kind="furniture")
    s.piece("LandingJetty", p.shade(works.jetty([(11.6, -6.6), (11.8, -16.5)], 2., BLEACHED, REED, z=1.25, water=0., foot=-3.6, start=True), (.46, .40, .34), (DRIFT,)), kind="building")
    m = mesh.Mesh()                                                    # nets and washed sailcloth on lines from house to house
    from stock import MOSS
    for a, b, k in (((-16.6, ya+.4, P1+2.6), (-9.8, ya+.2, P1+2.7), 0), ((9.4, yc+.3, Q2+2.5), (18.6, yc+.3, Q2+2.4), 1), ((-20., -4.6, 4.4), (-16.6, -9.2, 4.2), 2)):
        a, b = np.array(a), np.array(b)
        L = craft.sag(a, b, .25, 8)
        craft.rope(m, L, .014, REED, sides=3)
        for e in (a, b):
            z = H.drop(e+(0, 0, 0)) if k == 2 else e[2]-2.6
            works.pole(m, (e[0], e[1], z-.2), (e[0], e[1], e[2]+.15), .06, BLEACHED, sides=6, seed=2)
        for i in range(6):
            t = (i+.5)/6
            q = a+(b-a)*t-(0, 0, .25*math.sin(math.pi*t))
            w = (b-a)/np.linalg.norm(b-a)*R.uniform(.3, .5)
            if R.random() < (.75 if k != 1 else .5):
                p.hidedrop(m, q-w, q+w, R.uniform(.7, 1.5), 1, R, (np.array([.95, 1., 1.]), np.array([.40, .52, .56]), np.array([.70, .60, .48]))[R.randrange(3)], 2)
    s.piece("DryingLines", m, kind="building")
    m = mesh.Mesh()                                                    # nets, kelp and strings of shell on whatever will hold a rope
    kelp = dict(mat=NET, half=(.52, .985), floats=0)
    x, y, zf, _ = at["SternB"]
    for a, b, d, k in (((x-2.55, y-1.2, zf+2.5), (x-2.35, y-5.8, zf+2.7), 1.7, {}), ((x+2.6, y-.8, zf+2.4), (x+2.4, y-4.6, zf+2.6), 1.2, kelp), ((x-1.5, y-7.25, zf-.15), (x+1.4, y-7.25, zf-.1), 1.3, {})):
        p.netswag(m, a, b, d, R, **k)
    x, y, zf, _ = at["SternA"]
    for a, b, d, k in (((x+2.2, y-1., zf+2.3), (x+2., y-5., zf+2.5), 1.5, {}), ((x-2.15, y-.8, zf+2.2), (x-1.95, y-4.4, zf+2.4), 1.3, kelp), ((x-1.2, y-6.4, zf-.1), (x+1.3, y-6.4, zf-.1), 1.1, {})):
        p.netswag(m, a, b, d, R, **k)
    for k in ("ClamA", "ClamC", "ClamB"):
        x, y, zf, q = at[k]
        T = q.top[0][-1]
        L = [np.array(T[j])+(x, y, zf-.06) for j in range(6, 43, 4)]
        for j, v in enumerate(L):
            if j % 3 != 1:
                p.shellstring(m, v, R, R.randrange(3, 7), .17)
        p.netswag(m, L[1], L[4], 1.0, R, .5, 2)
    for k in ("WalkLow", "WalkRight", "WalkFront", "WalkMid"):         # from the open rail of each walk
        W = [np.array(q) for q in s.walks[k]]
        i = int(np.argmax([np.linalg.norm(b-a) for a, b in zip(W[:-1], W[1:])]))
        a, b = W[i], W[i+1]
        for t0, t1, kk in ((.12, .30, {}), (.48, .64, kelp), (.74, .90, {})):
            u, v = a+(b-a)*t0+(0, -.72, -.12), a+(b-a)*t1+(0, -.72, -.12)
            p.netswag(m, u, v, R.uniform(.8, 1.4), R, .2, 1 if not kk else 0, **{q: w for q, w in kk.items() if q != "floats"})
    s.piece("StackNets", m, kind="building")
    m = mesh.Mesh()                                                    # her sterns: slack ropes from rail to rail, strings of shell, weed that has dried on them
    for k, L_, half in (("SternB", 7., 2.5), ("SternA", 6.2, 2.1), ("BowC", 5., 1.5)):
        x, y, zf, _ = at[k]
        for z0 in (2.75, 1.9):
            for a, b in zip(np.linspace(-half, half, 4)[:-1], np.linspace(-half, half, 4)[1:]):
                craft.rope(m, craft.sag(np.array((x+a, y-L_-.42, zf+z0+.3)), np.array((x+b, y-L_-.42, zf+z0+.3)), .34, 8), .02, REED, sides=4)
        for u in np.linspace(-half*.9, half*.9, 7):
            p.shellstring(m, (x+u, y-L_-.45, zf+3.0), R, R.randrange(3, 7), .16)
        for sg in (-1, 1):
            craft.rope(m, craft.sag(np.array((x+sg*(half+.12), y-.6, zf+2.7)), np.array((x+sg*(half-.05), y-L_*.92, zf+3.1)), .7, 10), .022, REED, sides=4)
            p.netswag(m, (x+sg*(half+.10), y-L_*.30, zf+2.5), (x+sg*(half+.02), y-L_*.72, zf+2.7), 1.5, R, .2, 1)
    s.piece("SternRigging", m, kind="building")
    m = mesh.Mesh()                                                    # what the tide and the wind leave under a cliff
    W_ = [(x, y, H.drop((x, y, 4.))) for x, y in ((R.uniform(-24, 24), R.uniform(-9, -3.2)) for _ in range(420)) if abs(x) > 5 and math.sin(x*.9)*math.sin(y*1.1+2) > .05]
    from furnishing import SPOTS
    g.grass(m, [q for q in W_ if q[2] is not None and .7 < q[2] < 2.6 and all(np.hypot(q[0]-k[2], q[1]-k[3]) > 1.5 for k in SPOTS["FallStacks"])][:110], R, (.35, .95), (.62, .66, .38), 22)
    for x, y, a, L_, r_ in ((14.6, -9.6, .3, 2.6, .16), (17.8, -7.0, 1.2, 1.9, .12), (-12.2, -10.6, 2.6, 2.4, .15), (6.4, -7.0, .8, 1.7, .11), (-18.8, -9.4, .2, 2.2, .13), (20.4, -10.8, 2.2, 1.6, .10)):
        u = np.array([math.cos(a), math.sin(a)])*L_/2
        P = [(x+u[0]*k, y+u[1]*k+.10*math.sin(k*4), (H.drop((x+u[0]*k, y+u[1]*k, 4.)) or 0.)+r_*.6) for k in (-1, -.4, .3, 1)]
        g.tube(m, DRIFT, g.smooth(P, 8), r_*np.array([.5, 1., .9, 1.1, .85, .7, .5, .12]), 7, col=R.uniform(.8, 1.1))
        g.tube(m, DRIFT, [P[1], np.array(P[1])+(.3, .2, .35), np.array(P[1])+(.5, .25, .75)], [r_*.5, r_*.35, .01], 5, col=.95)
    s.piece("Wrack", m, kind="building")
    m = mesh.Mesh()                                                    # long weed from every walk, and what grows on a shell that has stood in the spray for a lifetime
    for k in ("WalkLow", "WalkRight", "WalkFront", "WalkMid", "WalkTop"):
        W2 = [np.array(q) for q in s.walks[k]]
        for a, b in zip(W2[:-1], W2[1:]):
            n = int(np.linalg.norm(b-a)/1.7)
            for q in range(n):
                u = a+(b-a)*(q+R.random())/max(n, 1)+(0, -.70, -.10)
                e = (b-a)/np.linalg.norm(b-a)*R.uniform(.25, .5)
                p.netswag(m, u-e, u+e, R.uniform(.9, 2.3), R, .04, 0, mat=NET, half=(.52, .985))
    for k in ("ClamA", "ClamC", "ClamB"):
        x, y, zf, q = at[k]
        T = np.array(q.top[0][-1])+(x, y, zf)
        S = [(*(T[j]+(R.uniform(-.12, .12), R.uniform(-.10, .16), R.uniform(-.06, .05))), R.uniform(.05, .17)) for j in range(2, len(T)-2) for _ in range(3)]
        g.stones(m, S, R, SEA, (1.25, 1.2, 1.05), .05)
    s.piece("SprayWeed", m, kind="building")
    # doors
    x, y, zf, m = at["ClamC"]
    dx, dy, _, a = m.door
    s.piece("ClamDoor", plank_door("clam door"), kind="furniture", at=(x+dx, y+dy, zf), yaw=a, door=True, what="the pilot-elder's")
    s.door("falls/clam", "ClamDoor", (x+dx, y+dy, zf), a, (x+dx+.1, y+dy-1.05, zf, a+math.pi), "clam/in", "into the pilot-elder's house", clear=(1.2, 2.1), leaves=1)
    x, y, zf, m = at["SternB"]
    s.piece("SternDoor", plank_door("stern door"), kind="furniture", at=(x, y+.07, zf), yaw=math.pi, door=True, what="the lodging in a stern")
    s.door("falls/stern", "SternDoor", (x, y, zf), math.pi, (x, y+.8, zf, 0.), "stern/in", "into the stern", clear=(1.2, 2.1), leaves=1)
    s.piece("DarkEar", dark("walk"), at=(.3, 10.1, 1.5), yaw=0., door=True, what="the cave behind the water")
    s.door("falls/ear", "DarkEar", (.3, 10.1, 1.5), 0., (.3, 7.6, 1.5, math.pi), "ear/in", "behind the fall", clear=(2.6, 2.9))
    s.water += [dict(id="sea", level=0., outline=[(-110, -130), (110, -130), (110, -3), (26, -3), (22, -1), (-22, -1), (-26, -3), (-110, -3)], what="the sea, grey-green, a swell on it", tint=(.12, .24, .22, 1), colour=[.035, .062, .062])]
    s.falls.append(dict(id="stream", kind="channel", deep=.4, wide=3., top=(0., 13.4, TOP-2.35), foot=(0., 1.2, TOP-2.35), what="the stream over the cliff, in the notch it has cut"))
    s.falls.append(dict(id="fall", deep=.35, top=(0., .6, TOP-2.4), foot=(0., -2.8, 0.), wide=3.0, turn=0., what="the fall: the game's own falling water, its foot in the pool, spray round it"))
    for i, (k, dz) in enumerate((("SternA", 1.45), ("SternB", 1.45))):
        x, y, zf, _ = at[k]
        s.light(f"stern-{i+1}", (x, y-(8.0 if k == "SternB" else 7.2), zf+dz), 6.5, (1., .66, .34), 1.0, fixture="lamplight through the stern's windows")
    for i, (x, y, z) in enumerate(((-9.2, ya+.75, P1+1.0), (19.2, yc+.75, Q2+1.0), (11.8, -16., 2.3), (-4.9, F(-4.9, P2)[1]-.6, P2+1.0), (-4.9, -2.6, 2.7))):
        s.fire(f"lamp-{i+1}", "lantern", (x, y, z), light=i not in (0, 3), **({"why": "the lamps beside it reach it"} if i in (0, 3) else {}), fixture="held: a lantern hung from the rail or a peg")
    s.fire("shore-fire", "hearth", (-14.6, -6.4, float(foot(-14.6, -6.4))+.06), 1.1, shadow=False, fixture="held: a ring of stones")
    from stock import ASH
    s.ground = (-110, -110, 110, 110, around, SHINGLE)
    s.extra.update(sun=(9, 215), exposure=.35)
    s.view("from the sea", (-1.5, -40., 5.), (0, 0, 8.6), 20)
    s.view("on the landing", (-3.2, -13.6, 3.0), (-11., -1., 7.2), 18)
    s.view("on the bridge", (3.8, yc-.4, Q2+1.7), (-10, -2.6, P2+1.0), 18)
    s.view("the right stack from the jetty", (15.5, -22., 2.6), (11., -2, 8.), 20)
    return s


def plank_door(seed):
    """A leaf of wreck boards on rope hinges, with a cleat for a handle; 1.22 by 2.1."""
    m, R = mesh.Mesh(), rand(seed)
    x = -.61
    while x < .60:
        t = min(R.uniform(.18, .26), .61-x)
        p.bar(m, (x+t/2, 0, .02), (x+t/2, 0, 2.1), t-.008, .045, R, BLEACHED, up=(0, 1, 0))
        x += t
    for z in (.4, 1.7):
        p.bar(m, (-.58, -.04, z), (.58, -.04, z), .15, .04, R, BLEACHED)
        craft.bind(m, (-.60, 0, z), (0, 0, 1), .045, 4, REED, sides=6)
    p.bar(m, (.40, -.075, .98), (.40, -.075, 1.22), .05, .05, R, BLEACHED, up=(0, 1, 0))
    m.solid((0, 0, 1.05), (1.22, .08, 2.1))
    return m


def behind_clam():
    H = Hollow((-5.4, -2.6, -1.2), (5.4, 7.6, 4.8), deep.SEA.rock(seed=81, out=.5, rough=.12), h=.13).level((0, 2, 9))
    H.room((0, 1.4, 0), (3.4, 4.6), 2.9, seed=3, bays=.05, shape=Hollow.LOW)
    H.shelf([(-2.9, 2.6, .52), (-1.9, 4.9, .52), (.4, 5.7, .52)], 1.5, thick=1., under=.1, head=0)
    return H, H.cut(7000, keep=lambda q: q[:, 1] > .10)


def clam_house():
    s = Space("ClamHouse", "The pilot-elder's house in a clam", "The front half is a giant clam, the back is cut in the rock. She draws the shoals from memory inside shells and teaches the way through them.", "falls", kind="home", people="spray-folk")
    R = rand("clam house")
    c = p.clam(8., seed="clam c", door=-.6, head=2.2, inside=True)
    s.piece("ClamHouseShell", p.shade(c, (.62, .54, .46), (DRIFT, p.PAINTED.mat, REED.mat)), kind="room")
    H, V = carved("behindclam", behind_clam)
    col = deep.SEA.colour(V, low=.5)*np.array([1.35, 1.30, 1.18])
    for q in V.meshes(*deep.SEA.sheets, colour=col, cell=None, solid=True).values():
        s.piece("ClamHouseRock", q, kind="room")
    m = mesh.Mesh()                                                    # where rock meets shell: a frame of ship's timber packed with weed and rope
    for x in (-3.0, 3.0):
        p.bar(m, (x, .05, -.05), (x*1.0, .05, 2.05), .26, .30, R, BLEACHED, up=(0, 1, 0))
    p.bar(m, (-3.3, .05, 2.15), (3.3, .05, 2.15), .30, .30, R, BLEACHED)
    p.bar(m, (-2.9, .02, .0), (2.9, .02, .0), .24, .12, R, BLEACHED)
    works.pole(m, (-2.7, -2.4, 2.62), (2.7, -2.5, 2.58), .06, BLEACHED, sides=6, seed=3)
    p.netswag(m, (-2.4, -2.4, 2.60), (-.7, -2.45, 2.60), .55, R, .30, 5)
    n_ = mesh.Mesh()
    p.netswag(n_, (-.28, 0, 0), (.28, 0, 0), .8, rand("kelp"), .03, 0, mat=NET, half=(.52, .985))
    s.store("KelpBunch", n_, kind="furniture")
    for x in (1.7, 2.35):
        s.use("KelpBunch", (x, -2.47, 2.56), .04)
    for x, n in ((-.3, 4), (.15, 6), (1.15, 5), (-2.6, 5)):
        p.shellstring(m, (x, -2.44, 2.56), R, n)
    for i, (at, yaw, L) in enumerate((((-2.62, -3.05, 1.52), -math.pi/2-.12, 1.3), ((-2.72, -3.0, 1.98), -math.pi/2-.12, 1.0), ((2.72, -1.55, 1.50), math.pi/2, 1.2))):
        p.wallshelf(m, at, yaw, L, R, stock=BLEACHED)
        s.reserve(f"plank-{i+1}", "top", (at[0], at[1], at[2]+.005), yaw, (L-.08, .24, .36), True)
    g.coil(m, (2.72, -3.55, 2.0), (-1, .2, 0), R, .26)
    p.netswag(m, (1.0, -2.45, 2.60), (2.6, -2.5, 2.58), .7, R, .30, 4)
    X_, Z_ = np.linspace(-5.2, 5.2, 14), np.linspace(2.05, 5.4, 6)     # the cliff over the shell's hinge, where the two meet
    G = np.array([[(x, .42+.22*math.sin(x*1.9+z)+.14*math.sin(x*4.1-z*2.3)+.25*(z-2.05), z) for x in X_] for z in Z_])
    m.grid(SEA, G, G[..., [0, 2]]/4.5, np.array([.62, .60, .56]), True, flip=np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[1] > 0)
    s.piece("ClamHouseFrame", p.shade(m, (.66, .58, .50), (DRIFT,)), kind="furniture")
    m = mesh.Mesh()
    p.chartshell(m, (2.42, -2.55, .0), -1.15, R, 1.65)
    s.piece("ChartShell", m, kind="furniture")
    m = mesh.Mesh()
    p.earshells(m, (-2.2, 1.5, 2.4), (-.4, 3.6, 2.4), R, H, 7, (.5, 1.0), 3)
    s.piece("KinShells", m, kind="furniture")
    s.piece("StoneHearth", hearth(), kind="furniture", at=(-2.62, -.95, .0), yaw=math.pi/2)
    s.fire("hearth", "cook", (-2.42, -.95, .30), .50, light_at=[-1.6, -.95, 1.0], shadow=True, fixture="built in")
    s.fire("lamp", "lantern", (.6, -2.45, 2.05), fixture="held: a lantern on the pole")
    dx, dy, _, a = c.door
    s.piece("ClamDoorIn", plank_door("clam door"), kind="furniture", at=(dx, dy, 0), yaw=a+math.pi, door=True, what="out to the planks")
    t = np.array([math.cos(a), math.sin(a)])
    s.door("clam/in", "ClamDoorIn", (dx, dy, 0), a+math.pi, (dx-.1, dy+1.05, 0, a), "falls/clam", "out to the planks", clear=(1.2, 2.1), leaves=1)
    s.zone("A", (-2.9, -4.6, 0), (2.9, -.1, 2.4), 2.3)
    s.zone("B", (-2.3, .3, 0), (2.3, 4.2, 2.3), 2.2)
    s.reserve("ledge", "top", (-.9, 5.2, .55), math.pi, (2.2, .8, .8), True)
    s.fire("bed-lamp", "lantern", (1.7, 2.2, 1.95), light_at=[.9, 2.6, 1.7], fixture="held: a lantern on a peg by the bed")
    s.light("lights", (.9, -5.0, 1.6), 5.5, (.62, .76, .92), 1.5, True, "daylight", "the sea's light through the panes in the front")
    s.ambient = (.044, .048, .054), (.024, .025, .026), (.034, .037, .041)
    s.extra.update(exposure=1.0, haze=.003)
    s.lives = [dict(who="the pilot-elder", use="sleep", at="bed")]
    s.view("from the door", (-1.3, -4.95, 1.6), (.75, 1.2, 1.55), 14)
    s.view("from the bed", (1.2, 3.4, 1.6), (-1., -4, 1.2), 15)
    s.view("the chart shell", (-1.2, -2.4, 1.6), (2.4, -3.1, .9), 17)
    return s


def hearth():
    """A chimney of shore stones with an arched fireplace, a wreck's timber for its mantel."""
    m = mesh.Mesh()
    g.made(m, "chimney", (0, 0, 0), 0., 3.0, .95)
    return m


def stern_cabin():
    s = Space("SternCabin", "A lodging in half a ship's stern", "A captain's cabin, cut off with the stern it was in and hung on a cliff. Four windows look down the fall to the sea.", "falls", kind="inn", people="spray-folk")
    R = rand("stern cabin")
    L, b = 8.6, 5.6
    s.piece("SternCabinShell", p.shade(p.hull(L, b, 3.1, seed="stern inside", inside=True, windows=4), (.66, .56, .46), (DRIFT, p.PAINTED.mat)), kind="room")
    s.piece("SternDoorIn", plank_door("stern door"), kind="furniture", at=(0, -.05, 0), yaw=0., door=True, what="out to the planks")
    s.door("stern/in", "SternDoorIn", (0, 0, 0), 0., (0, -1.15, 0, math.pi), "falls/stern", "out to the planks", clear=(1.2, 2.1), leaves=1)
    m = mesh.Mesh()                                                    # the window seat across the stern, two built bunks in the ship's side
    W = 2.05
    p.deck(m, -W, -L+.12, W, -L+.72, .44, BLEACHED, R, "x", .2, .05)
    for x in np.arange(-W+.12, W, .42):
        p.bar(m, (x, -L+.72, 0.), (x, -L+.72, .42), .40, .04, R, BLEACHED, up=(0, 1, 0))
    p.bar(m, (-W, -L+.70, .44), (W, -L+.70, .44), .09, .07, R, BLEACHED)
    s.piece("WindowSeat", m, kind="furniture")
    s.piece("ShipBunk", built_bunk(), kind="furniture", at=(-1.64, -2.5, 0), yaw=math.pi/2)
    m = mesh.Mesh()                                                    # what hangs from her beams and her ribs
    kelp = dict(mat=NET, half=(.52, .985))
    p.netswag(m, (2.28, -4.15, 2.45), (2.05, -6.1, 2.45), 1.15, R, .15, 4)
    p.netswag(m, (-2.10, -4.1, 2.35), (-2.02, -5.2, 2.35), .9, R, .15, 2)
    n_ = mesh.Mesh()
    p.netswag(n_, (-.28, 0, 0), (.28, 0, 0), .8, rand("kelp"), .03, 0, mat=NET, half=(.52, .985))
    s.store("KelpBunch", n_, kind="furniture")
    for x, y in ((.75, -4.36), (1.2, -4.36), (-1.2, -4.36), (-1.9, -5.6)):
        s.use("KelpBunch", (x, y, 2.84), .05*x)
    for x, y, n in ((-.75, -1.76, 5), (.85, -1.76, 4), (-.5, -4.36, 6), (1.75, -4.36, 5), (-1.75, -4.36, 4)):
        p.shellstring(m, (x, y, 2.86), R, n)
    for x, y in ((-.3, -1.76), (.4, -1.76), (.25, -4.36), (0., -6.94)):  # hooks in the beams
        craft.chain(m, [(x, y, 2.86), (x, y, 2.70)], RUST, "bar", link=.05, bar=.006)
        g.tube(m, RUST.mat, [(x, y, 2.70), (x+.03, y, 2.63), (x, y, 2.57), (x-.05, y, 2.60), (x-.055, y, 2.65)], .009, 5, tile=1.)
    for k in (0, 1):                                                  # a pair of oars across the ribs
        a, b = np.array([2.18-.02*k, -6.3+.25*k, .7]), np.array([2.45-.05*k, -3.4+.2*k, 1.9])
        works.pole(m, a, b, .032, BLEACHED, sides=6, seed=k)
        craft.member(m, a, a-(b-a)*.20, .17, .025, BLEACHED, "board1", seed=k, up=(1, 0, 0))
    for at, n in (((1.98, -3.55, 2.2), (-1, 0, 0)), ((-2.0, -4.55, 2.15), (1, 0, 0)), ((1.95, -6.4, 2.1), (-1, 0, 0))):
        g.coil(m, at, n, R, .24)
    p.netswag(m, (2.12, -4.7, 2.3), (1.98, -6.2, 2.3), .9, R, .2, 3)
    s.piece("CabinHangings", m, kind="room")
    s.piece("ShipStove", stove(), kind="furniture", at=(1.95, -2.4, 0.), yaw=-math.pi/2)
    s.fire("stove", "shut", (1.95, -2.4, .5), light=False, why="only a red slit is seen", fixture="built in")
    s.fire("cabin-lamp", "lantern", (0., -4.4, 2.15), fixture="held: a ship's lantern on the middle beam")
    s.fire("bunk-lamp", "lantern", (-1.9, -2.0, 1.9), light=False, why="the middle lamp reaches it", fixture="held: a lantern on a peg")
    s.light("stove-glow", (1.4, -2.4, .8), 3.4, (1., .46, .18), .8, True, fixture="the stove's slit")
    for i, x in enumerate((-1.1, 1.1)):
        s.light(f"windows-{i+1}", (x, -L+.6, 1.6), 5., (.62, .74, .86), 1.0, i == 0, "daylight", "the evening over the sea, in the stern windows")
    for i in range(4):
        s.windows.append(dict(id=f"pane-{i+1}", at=[-1.65+1.1*i, -L, 1.45], size=[.7, 1.1], yaw=0.))
    s.zone("A", (-2.15, -L+.8, 0), (2.15, -.2, 2.7), 2.6)
    s.reserve("seat", "top", (0, -L+.42, .47), math.pi, (3.9, .56, 1.), True)
    s.ambient = (.062, .060, .056), (.036, .032, .028), (.050, .046, .042)
    s.extra.update(exposure=1.1, haze=.003)
    s.view("from the door", (.55, -.75, 1.65), (-.45, -8, 1.2), 15)
    s.view("from the window seat", (-1.3, -7.5, 1.6), (.8, -.6, 1.1), 16)
    s.view("the stove", (-1.5, -4.6, 1.6), (2., -2.2, .8), 17)
    return s


def built_bunk():
    """A bunk over a bed: posts, a board cut with waves, a mattress and a blanket, a sacking curtain tied back. Along x, its open side to -y."""
    m = mesh.Mesh()
    g.made(m, "bunk", tall=2.55, wide=.96, deep=.80, col=(.82, .76, .70), solid=False)
    for x in (-1.1, 1.1):
        for y in (-.48, .48):
            m.solid((x, y, 1.27), (.14, .14, 2.5))
    m.solid((0, 0, 1.53), (2.3, 1.02, .22))
    return m


def stove():
    """A ship's stove: an iron box on a slab of slate with a door and a grate, a rail round its top so that nothing slides, its pipe up through the deck."""
    m = mesh.Mesh()
    g.made(m, "stove", tall=3.0, wide=.98, solid=False)
    m.solid((0, 0, .55), (.95, .72, 1.1))
    return m


def ear():
    H = Hollow((-14, -7.6, -6), (27.5, 12, 9.5), deep.SEA.rock(seed=91, out=1.0), h=.21)
    H.port((0, -6.2, 1.2), (0, -1), "walk")
    bed = lambda x, y: .9+.4*ease(np.hypot(x/7.6, (y-3)/5.6), .5, 1.)-3.6*(1-ease(np.hypot((np.asarray(x)-3.6)/2.7, (np.asarray(y)-4.4)/2.2), .55, 1.))
    H.way([(0, -6.2, 1.2), (0, -4, 1.1), (0, -1.6, 1.)], ["walk", (3., 3.), (4.4, 4)]).room((0, 3, .9), (8.6, 6.4), 6.6, bed=bed, seed=2)
    H.way([(3.8, 4.4, -2.6), (7., 4.8, -3.6), (10.6, 4.4, -3.9), (14., 3.4, -3.0)], [(3.2, 3.), (2.8, 2.5), (2.9, 2.5), (4, 3.6)])
    chart = lambda x, y: -2.4+3.3*ease((np.asarray(x)-15.4+.3*np.sin(np.asarray(y)*.8)), 0, 4.6)
    H.room((18, 3, -.6), (6.6, 5.4), 5.4, bed=chart, seed=6, bays=.09)
    H.shaft((19.6, 4.2), .5, 4., 9.5, seed=1)
    pads(H, "EarCave")
    return H, H.cut(17000)


def ear_cave():
    s = Space("EarCave", "The cave behind the water", "Hundreds of ear-shells hang here on cords, one for each of the village's dead. A pool in the floor goes down and comes up in the cave where the pilots scratch their charts.", "falls", kind="temple", people="spray-folk")
    C, R = deep.SEA, rand("ear cave")
    H, V = carved("ear", ear)
    s.shell("EarRock", V, *C.sheets, colour=C.colour(V, wet=.45, low=.36)*np.array([1.12, 1.14, 1.12]), cell=None)
    m = mesh.Mesh()
    g.talus(m, V, R, 80, (.1, .6), SEA, (1.1, 1.12, 1.1))
    s.piece("EarStones", m, kind="rock")
    n = 0
    for i, (a, b, k) in enumerate((((-5.6, 1., 4.), (-1.4, 6.6, 4.), 19), ((-4.4, -.4, 4.), (.6, 5.6, 4.), 20), ((-2.6, 7.4, 4.), (5.6, 7.2, 4.), 18), ((2.4, -.2, 4.), (6.4, 3., 4.), 15), ((-7., 3., 4.), (-3., 8., 4.), 12))):
        m = mesh.Mesh()
        p.earshells(m, a, b, rand(f"ears {i}"), H, k, (.5, 2.0), 7)
        s.piece(f"EarShells{i+1}", m, kind="room")
        n += k*7
    s.shells = n
    for i, (x, y, a) in enumerate(((21.4, 5.4, -.9), (22.6, 2.6, -1.5), (20.6, .1, -2.3), (18.6, 6.6, -.2))):
        z = H.drop((x, y, 2.6))
        m = mesh.Mesh()
        p.chartshell(m, (0, 0, 0), a, rand(f"chart {i}"), 1.4+.25*(i % 3))
        s.piece(f"PilotChart{i+1}", m, kind="furniture", at=(x, y, (z or .8)-.06))
    m = mesh.Mesh()
    works.pole(m, (-6.1, 2.2, 3.0), (-3.2, 7.4, 3.1), .07, BLEACHED, sides=6, seed=3)
    m = mesh.Mesh()                                                    # cairns, one stone laid each time somebody comes
    for x, y, n in ((-5.4, 3.0, 6), (-2.3, 5.6, 5), (-4.0, 5.2, 7), (.6, -1.6, 5), (-1.9, 1.4, 4), (5.9, 6.2, 6), (-3.0, 2.3, 6), (-2.7, 2.75, 4), (-3.7, 2.2, 3)):
        z = H.drop((x, y, 3.))
        r_ = .17
        for j in range(n):
            g.stones(m, [(x+R.uniform(-.02, .02), y+R.uniform(-.02, .02), z+r_*.18, r_*2)], R, SEA, 1.25, .1)
            z, r_ = z+r_*.62, r_*.80
    s.piece("EarCairns", m, kind="room")
    m = mesh.Mesh()
    g.made(m, "altar", tall=1.12, wide=1.25)
    z = H.drop((-4.75, 3.35, 3.))
    s.piece("WaxAltar", m, kind="furniture", at=(-4.75, 3.35, z-.06), yaw=math.pi/4-.1)
    s.piece("DarkEarIn", dark("walk"), at=(0, -6.1, 1.2), yaw=math.pi, door=True, what="out behind the fall")
    m = mesh.Mesh()
    g.skylight(m, (19.6, 4.2, 9.3), 1.2)
    s.piece("SkyChart", m)
    s.piece("ShellBowl", bowl(), kind="furniture", at=(-3.4, 3.0, H.drop((-3.4, 3., 3.))-.02))
    s.fire("bowl", "candle", (-3.4, 3.0, H.drop((-3.4, 3., 3.))+.86), light=False, why="the lamps on the floor light it", fixture="built in")
    for i, (x, y) in enumerate(((-6.0, 4.6), (1.4, 7.6), (6.4, 1.4))):
        z = H.drop((x, y, 3.))
        s.fire(f"candle-{i+1}", "candle", (x, y, z+.10), light=i < 2, **({} if i < 2 else {"why": "the pool's own light reaches it"}), fixture="held: candles in a shell")
    s.light("pool", (3.8, 4.5, -.6), 7.5, (.16, .86, .78), 2.8, True, fixture="light that comes through the water from the chart cave")
    s.light("chart-sky", (19.6, 4.2, 4.2), 8., (.74, .90, .92), 2.0, True, "daylight", "a hole to the sky, a hand wide")
    s.light("under", (9., 4.6, -2.4), 5., (.24, .74, .72), 1.0, fixture="the light of the far cave, in the water")
    s.light("mouth", (0, -4.4, 3.0), 5.5, (.70, .84, .88), 1.3, False, "daylight", "the day through the fall")
    s.water.append(dict(id="pool", level=.45, outline=[(1, 1.6), (17.2, -2.6), (17.2, 8.8), (1, 8.8)], what="salt water, clear: a short dive through to the chart cave", tint=(.16, .42, .42, 1)))
    s.door("ear/in", "DarkEarIn", (0, -6.1, 1.2), math.pi, (0, -4.0, 1.15, 0.), "falls/ear", "out behind the fall", clear=(2.6, 2.9))
    s.zone("A", (-6.2, -1., .9), (1.4, 7., 4.), 3.4)
    s.zone("C", (18.6, -.6, .8), (22.8, 6.2, 4.), 3.)
    s.ambient = (.052, .070, .074), (.030, .040, .042), (.040, .054, .058)
    s.extra.update(exposure=1.05, haze=.006)
    m = mesh.Mesh()                                                    # planks for what is laid down here
    for x, y, z, yaw, L_, d in ((21.6, 3.8, 2.8, -1.2, 1.2, .8), (20.2, 6.4, 2.8, .2, .9, .6)):
        z = H.drop((x, y, z))
        p.slab(m, (x, y, z+.52), yaw, L_, d, R)
    s.piece("CavePlanks", m, kind="furniture")
    s.view("under the shells", (-.4, -3., 2.7), (-2., 5.4, 2.6), 16)
    s.view("at the pool", (-6.0, .7, 2.5), (4., 4.6, 1.0), 17)
    s.view("the chart cave", (17.4, .6, 1.7), (21.4, 4.2, 1.3), 16)
    return s


def bowl():
    """A clam's half on a post of driftwood: oil in it and a wick for each of the newly dead."""
    m, R = mesh.Mesh(), rand("bowl")
    works.pole(m, (0, 0, -.1), (.02, 0, .74), .11, BLEACHED, sides=8, seed=2)
    P, ribs = p._valve(.86, .80, .20, 25, 5)
    from stock import SHELL
    for off, v, up in ((0, (.02, .3), -1), (.035, (.55, .8), 1)):
        G = P*(1, 1, -1)+np.array([0, .42, .92+off])
        f = np.cross(G[2, 13]-G[2, 12], G[3, 12]-G[2, 12])[2]*up < 0
        m.grid(SHELL, G, np.array([[(j/24, 1-(v[0]+(v[1]-v[0])*i/4)) for j in range(25)] for i in range(5)]), 1., True, flip=f)
    m.solid((0, 0, .45), (.7, .7, .9))
    return m
