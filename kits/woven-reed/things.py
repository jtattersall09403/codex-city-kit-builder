"""What people leave out on a table, over a fire, on a bed: fast to the house, so a room reads as used before any loose thing is set in it.

    import things as H
    m.add(H.laid(P, "scholar", .5, .4, seed), at, yaw)      # an open book, ink and quills, a rolled chart, a clay lamp
    m.add(H.cauldron(P), (0, 0, .50))                       # hangs from the hook of fittings.hearth
    H.moss_on(m, P, line, 40, seed)                         # what grows along the wet edge of a jetty or a raft

`laid` kinds: scholar, paint, meal, hunt, pearl, trade. Each lies inside w by d about 0, its foot on z = 0, 300 to 900 triangles. Give the rest of the
table to loose goods: `place.Room.laid` cuts the table's reserve for you. A book that can be read, a coin, a knife, food: those are held pieces, never these."""
import math

import numpy as np

from lite import cover, craft
from lite.mesh import Mesh

TAU, Z = math.tau, np.array([0, 0, 1.])


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


CLAY = ((1., .58, .40), (.62, .56, .46), (.34, .26, .22), (.86, .72, .52))


def bowl(m, P, at, r=.08, h=.05, col=None, fill=None, seed=0, n=11):
    """A clay bowl, and what is in it: a colour for something wet or ground, `pearls` for a heap of round things."""
    c = np.asarray(col if col is not None else CLAY[seed % 4], float)
    m.lathe(P.earth, at, [(r*.42, 0), (r*.80, h*.45), (r, h*.96), (r*.95, h), (r*.86, h*.86), (r*.55, h*.42), (0, h*.36)], n=n, col=c)
    if isinstance(fill, str):
        g = np.random.default_rng(seed)
        for i in range(13):
            q, k = spin(i*2.4)*r*.62*math.sqrt(i/13), r*g.uniform(.13, .20)
            m.lathe(P.skin.mat, V(*at)+q+Z*(h*.55+.35*k), [(.001, 0), (k*.8, k*.4), (k, k), (k*.7, k*1.7), (.001, k*2)], n=5, col=V(*((.95, .88, .84), (.72, .66, .62), (.98, .94, .80))[i % 3]))
    elif fill is not None:
        q = [V(*at)+spin(a)*r*.80+Z*h*.74 for a in np.linspace(0, TAU, n, endpoint=False)]
        m.poly(P.earth, q, [(p[0]*2, p[1]*2) for p in q], fill)


def half_shell(m, P, at, r=.05, seed=0, down=False):
    """Half a shell lying on its back, pearl inside."""
    g = np.random.default_rng(seed)
    a, k = g.uniform(0, TAU), 1 if not down else -1
    A = np.linspace(0, TAU, 10)
    for s in (1, -1):
        G = np.array([[V(*at)+Z*(.004+r*.34*(1-e*e if down else e*e)+.003*(s > 0))+spin(b+a)*r*e*(1+.22*math.cos(b)) for b in A] for e in (.02, .55, 1.)])
        m.grid(P.skin.mat, G, np.array([[(j*.1, P.skin.v("bone", .1+.4*e)) for j in range(10)] for e in (.02, .55, 1.)]), np.array([.95, .88, .70])[:, None, None]*V(*((.92, .84, .80) if (s > 0) != down else (.50, .42, .34)))*np.ones((1, 10, 1)), True, flip=s*k < 0 if not down else s < 0)


def fish_flat(m, P, at, yaw, l=.34, seed=0):
    """A fish laid on its side, slit and dark with smoke."""
    from lived import whole_fish
    from woven import tilt
    q = Mesh()
    whole_fish(q, P, V(0, 0, 0), l, 0., seed)
    tilt(m, q, V(*at)-spin(yaw)*l*.5+Z*.025, Z, spin(yaw+TAU/4))


def book(m, P, at, yaw, w=.34, d=.25, seed=0):
    """A book lying open and past reading: two leaves of pages that swell from the spine, brown at their edges, lines of ink, a board under each."""
    g = np.random.default_rng(seed)
    R = lambda x, y, z: V(*at)+spin(yaw)*x+spin(yaw+TAU/4)*y+Z*z
    X = np.linspace(0, 1, 6)
    for s in (-1, 1):
        lift = lambda q: .012+.034*math.sin(math.pi*min(1, q*1.25+.08))**.7*(1-.45*q)
        G = np.array([[R(s*w/2*q, y*d/2, lift(q)) for q in X] for y in (-1, -.8, .8, 1)])
        C = np.array([[V(.80, .68, .48)*(.55 if j in (0, 3) or i == 5 else .38 if i == 0 else .95) for i in range(6)] for j in range(4)])
        m.grid(P.skin.mat, G, np.array([[(q*w/3, P.skin.v("bone", .2+.15*j)) for q in X] for j in range(4)]), C, True, flip=s < 0)
        craft.member(m, R(s*w*.255, -d*.53, .005), R(s*w*.255, d*.53, .005), w*.52, .009, P.skin, "hide", end="hide", arris=0, up=(0, 0, 1), col=(.26, .13, .08))
        for i in range(6):
            y = d*(.32-.12*i)
            x0, x1 = .14, g.uniform(.62, .86)
            z = lift(.5)+.0035
            q = [R(s*w/2*x0, y, lift(x0)+.0025), R(s*w/2*x1, y, lift(x1)+.0025), R(s*w/2*x1, y+.007, lift(x1)+.0025), R(s*w/2*x0, y+.007, lift(x0)+.0025)]
            mid = [R(s*w/2*.42, y, z+.004), R(s*w/2*.42, y+.007, z+.004)]
            for e in ([q[0], mid[0], mid[1], q[3]], [mid[0], q[1], q[2], mid[1]]):
                e = e if np.cross(e[1]-e[0], e[2]-e[1])[2] > 0 else e[::-1]
                m.poly(P.skin.mat, e, [(.1, P.skin.v("horn", .5))]*4, (.10, .07, .05))


def scroll(m, P, at, yaw, l=.28, r=.018, seed=0):
    cover.bundle(m, [V(*at)-spin(yaw)*l/2+Z*r, V(*at)+spin(yaw)*l/2+Z*r], r, P.skin, tie=1, sides=7, row="bone", col=(.78, .64, .44), rope=0, pinch=1., seed=seed)
    craft.bind(m, V(*at)+Z*r, spin(yaw), r*1.05, 2, P.fibre, .004, sides=4)


def quills(m, P, at, n=3, seed=0):
    """An ink pot and what is dipped in it."""
    g = np.random.default_rng(seed)
    m.lathe(P.earth, at, [(.034, 0), (.042, .03), (.034, .058), (.020, .068), (.024, .078), (.014, .078), (.012, .05)], n=9, col=(.30, .26, .26))
    for i in range(n):
        a = g.uniform(0, TAU)
        p, q = V(*at)+Z*.05, V(*at)+spin(a)*g.uniform(.05, .09)+Z*g.uniform(.20, .27)
        craft.rope(m, [p, q], .0028, P.skin, "bone", sides=4, tail=False)
        s = np.cross(unit(q-p), spin(a))*.017
        k = p+(q-p)*.42
        for d in (1, -1):
            e = [k, k+(q-k)*.25+s, q, k+(q-k)*.25-s]
            e = e if d > 0 else e[::-1]
            m.poly(P.skin.mat, e, [(.1, P.skin.v("bone", .3))]*4, ((.72, .70, .64), (.32, .30, .30), (.60, .42, .28))[i % 3])


def unit(v): return np.asarray(v, float)/(np.linalg.norm(v)+1e-9)


def dish_lamp(m, P, at, yaw=0.):
    """A pinched clay dish of oil with a black wick, out."""
    bowl(m, P, at, .062, .034, (.70, .40, .26), (.10, .06, .03), n=9)
    craft.rope(m, [V(*at)+Z*.028, V(*at)+spin(yaw)*.058+Z*.036, V(*at)+spin(yaw)*.074+Z*.050], .005, P.fibre, sides=4, col=.10, tail=False)


def bones(m, P, at, n=4, spread=.12, seed=0, l=(.05, .12)):
    g = np.random.default_rng(seed)
    for i in range(n):
        p, d, k = V(*at)+V(*g.normal(0, spread*.5, 2), .012), spin(g.uniform(0, TAU))*g.uniform(*l), g.uniform(.006, .011)
        cover.bundle(m, [p-d, p-d*.7, p+d*.7, p+d], [k*1.7, k, k, k*1.6], P.skin, tie=2, sides=5, row="bone", col=V(.80, .70, .54)*g.uniform(.6, 1.05), rope=0, pinch=.97)


def leaf(m, P, at, yaw, l=.40, w=.17, col=(.24, .36, .12)):
    """A broad leaf for a dish, its rim curled, its rib pale."""
    t = np.linspace(0, 1, 7)
    G = np.array([[V(*at)+spin(yaw)*l*(q-.5)+spin(yaw+TAU/4)*s*w*math.sin(math.pi*min(1, .08+q*.92))**.8/1.+Z*(.004+.022*abs(s)**2+.012*(2*q-1)**2) for s in (-1, -.5, 0, .5, 1)] for q in t])
    m.grid(P.fibre.mat, G, np.array([[(q*l/2, P.fibre.v("thatch", .3+.1*s)) for s in range(5)] for q in t]), np.array([[np.asarray(col)*(1.7 if s == 2 else .8 if s in (0, 4) else 1.) for s in range(5)] for q in t]), True, flip=np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2] < 0)


def laid(P, kind, w=.5, d=.4, seed=0):
    """One table's worth of work or supper, inside w by d about 0."""
    m, g = Mesh(), np.random.default_rng(seed+3)
    if kind == "scholar":
        book(m, P, (-.02*w, -.06*d, 0), g.uniform(-.12, .12), min(.36, w*.62), min(.25, d*.62), seed)
        quills(m, P, (w*.40, d*.22, 0), 3, seed)
        scroll(m, P, (-.10*w, d*.38, 0), .10, min(.30, w*.6), .017, seed)
        dish_lamp(m, P, (w*.40, -d*.22, 0), 2.)
        scroll(m, P, (-w*.42, 0, 0), 1.45, min(.24, d*.6), .013, seed+1)
    elif kind == "paint":
        C = list(P.paints[:5]) if P.paints else [(.5, .1, .06), (.6, .35, .08), (.06, .2, .22), (.7, .6, .4), (.1, .08, .07)]
        for i in range(7):
            x, y = -w*.42+w*.84*(i % 4)/3+g.uniform(-.02, .02), (-.22 if i < 4 else .24)*d
            bowl(m, P, (x, y, 0), g.uniform(.042, .064), g.uniform(.04, .08), None, np.asarray(C[i % len(C)])*1.2, i+seed, 9)
        m.lathe(P.earth, (w*.40, d*.28, 0), [(.040, 0), (.052, .05), (.044, .11), (.048, .125), (.036, .125), (.034, .02)], n=9, col=(.72, .46, .32))
        for i in range(5):
            a = i*1.3
            p, q = V(w*.40, d*.28, .05), V(w*.40, d*.28, 0)+spin(a)*.055+Z*g.uniform(.22, .30)
            craft.rope(m, [p, q], .0045, P.wood, "beam1", sides=4, tail=False)
            cover.bundle(m, [q, q+(q-p)*.12, q+(q-p)*.24], [.006, .012, .002], P.fibre, tie=1, sides=5, rope=0, col=np.asarray(C[i % len(C)]), seed=i)
        G = np.array([[V(-w*.34+.24*u, -d*.05+.17*t, .010+.012*math.sin(u*9+t*4)*math.sin(t*6)) for u in np.linspace(0, 1, 6)] for t in np.linspace(0, 1, 5)])          # a rag wiped with every colour
        m.grid(P.fibre.mat, G, np.array([[(u*.12, P.fibre.v("cane", .1+.5*t)) for u in np.linspace(0, 1, 6)] for t in np.linspace(0, 1, 5)]), np.array([[(V(.60, .52, .42) if (i+2*j) % 3 else np.asarray(C[(i+j) % len(C)])) for i in range(6)] for j in range(5)]), True)
    elif kind == "meal":
        leaf(m, P, (-w*.12, -d*.10, 0), .25, min(.44, w*.8), .10)
        for i in range(2):
            fish_flat(m, P, (-w*.12+.02*i, -d*.10+(-.035 if i else .035), .008), .25+(.12 if i else -.05), min(.32, w*.6), seed+i*2)
        for i, (x, y, f) in enumerate(((.34, .20, (.86, .80, .66)), (.02, .36, (.42, .16, .06)), (.40, -.24, (.24, .30, .10)), (-.36, .30, (.80, .70, .46)))):
            bowl(m, P, (x*w, y*d, 0), g.uniform(.050, .068), g.uniform(.035, .050), None, f, i+seed, 10)
        bones(m, P, (w*.18, -d*.34, 0), 4, .06, seed, (.02, .05))
    elif kind == "hunt":
        bowl(m, P, (w*.28, d*.16, 0), .085, .055, (.30, .22, .18), (.22, .05, .03), seed)
        m.lathe(P.earth, (-w*.28, d*.22, 0), [(.050, 0), (.078, .045), (.070, .095), (.048, .115), (.060, .13), (.046, .13), (.040, .09)], n=11, col=(.42, .30, .24))
        bones(m, P, (0, -d*.18, 0), 7, .16, seed)
        for i in range(5):
            p = V(-w*.18+.05*i, -d*.02+.02*math.sin(i*2), .008)
            cover.bundle(m, [p, p+V(.012, .03, .004), p+V(.03, .052, .0)], [.008, .006, .001], P.skin, tie=1, sides=5, row="horn", col=(1.6, 1.4, 1.1), rope=0, pinch=1.)
        scroll(m, P, (-w*.05, d*.40, 0), .1, .26, .024, seed)
    elif kind == "pearl":
        for i in range(3):
            bowl(m, P, (-w*.36+w*.30*i, d*(.18, -.16, .22)[i], 0), .058+.012*(i % 2), .036, None, "pearls", seed+i, 10)
        for i in range(8):
            half_shell(m, P, (w*g.uniform(-.44, .44), d*g.uniform(-.42, .42), 0), g.uniform(.035, .055), seed+i, i % 4 == 0)
        craft.rope(m, [V(w*(.10+.32*math.cos(a)*.6+.2), d*(-.05+.28*math.sin(a)), .009) for a in np.linspace(0, TAU*.86, 12)], .007, P.skin, "bone", sides=5, col=1.1, tail=False)
        dish_lamp(m, P, (w*.42, d*.26, 0), 3.)
    elif kind == "trade":
        for i in range(5):
            bowl(m, P, (-w*.40+w*.20*i, d*(.20 if i % 2 else -.12), 0), g.uniform(.050, .070), g.uniform(.036, .056), None, ((.44, .24, .08), (.24, .30, .12), (.70, .60, .40), (.36, .10, .06), (.12, .10, .09))[i], i+seed, 9)
        scroll(m, P, (0, d*.42, 0), .05, .30, .016, seed)
        bones(m, P, (w*.2, -d*.36, 0), 3, .05, seed)
    else:
        raise ValueError(kind)
    return m


def cauldron(P, r=.20, seed=0):
    """A round pot black with soot, its lip chipped, hung by a bail: the bail's top at z = .40, the pot's foot at 0. 330 triangles."""
    m = Mesh()
    m.lathe(P.earth, (0, 0, 0), [(.01, 0), (r*.62, .018), (r*.95, .085), (r, .15), (r*.86, .215), (r*.78, .235), (r*.90, .255), (r*.86, .262), (r*.72, .235), (r*.70, .19)], n=14, col=(.17, .14, .13))
    q = [spin(a)*r*.76+Z*.20 for a in np.linspace(0, TAU, 14, endpoint=False)]
    m.poly(P.earth, q, [(p[0]*2, p[1]*2) for p in q], (.34, .20, .10))
    craft.rope(m, [V(r*.88*math.cos(a), 0, .235+.165*math.sin(a)) for a in np.linspace(0, math.pi, 9)], .009, P.metal, "strap" if "strap" in P.metal.rows else next(iter(P.metal.rows)), sides=5, tail=False)
    craft.rope(m, [V(.02, .03, .20), V(.10, .06, .34), V(.15, .08, .44)], .009, P.wood, "beam1", sides=5, tail=False)          # its ladle
    return m


def moss_on(m, P, line, n=30, seed=0, long=(.10, .34), wide=(.16, .34), col=.95):
    """Weed and moss that hang along a wet edge: line is the edge, n the locks on it, in drifts."""
    g = np.random.default_rng(seed)
    L = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    t = np.concatenate([np.clip(c+g.normal(0, .35, max(1, n//6)), 0, s[-1]) for c in g.uniform(0, s[-1], 6)])
    cover.moss(m, np.array([[np.interp(q, s, L[:, k]) for k in range(3)] for q in t])+g.normal(0, .02, (len(t), 3)), P.roots, seed=seed, long=long, wide=wide, col=col)
    return m


def gourds(P, l=1.8, seed=0, tiers=2, gap=.42):
    """A high shelf by the wall with gourds hung under it and jugs on it: what an inn or a kitchen keeps to hand. Along x, back to y = 0, its top board at z = 0."""
    m, g = Mesh(), np.random.default_rng(seed)
    from fittings import reed_top
    for k in range(tiers):
        z = -gap*k
        reed_top(m, P, -l/2, l/2, -.26, -.03, z, seed+k)
        for x in (-l/2+.08, l/2-.08):
            craft.rope(m, [V(x, -.03, z), V(x, -.26, z), V(x, -.03, z+.30)], .011, P.fibre, sides=4, tail=False)
        x = -l/2+.12
        while x < l/2-.10:
            r = g.uniform(.045, .085)
            h = r*g.uniform(1.6, 3.0)
            m.lathe(P.earth, (x+r, -.15, z), [(r*.55, 0), (r*.98, h*.30), (r, h*.52), (r*.62, h*.80), (r*.34, h*.90), (r*.42, h), (r*.28, h)], n=9, col=np.asarray(CLAY[int(g.integers(4))])*g.uniform(.6, 1.))
            x += 2*r+g.uniform(.01, .10)
    for i in range(round(l/.20)):
        x, r, d = -l/2+.12+i*.20, g.uniform(.045, .075), g.uniform(.10, .22)
        p = V(x, -.24, -gap*(tiers-1)-.03)
        craft.rope(m, [p, p-Z*d], .005, P.fibre, sides=3, tail=False)
        m.lathe(P.earth, p-Z*(d+r*2.7), [(.004, 0), (r*.8, r*.35), (r, r*.9), (r*.72, r*1.5), (r*.36, r*1.9), (r*.42, r*2.3), (r*.14, r*2.75)], n=8, col=((.86, .44, .14), (.62, .40, .18), (.50, .46, .20))[i % 3])
    return m
