"""What makes a woven house somebody's: bedding thrown back, a rail of gear, a catch hung to dry, nets in swags, masks, a raft half painted, waste shell in a heap,
loose reed underfoot. All of it is fast to the house; what a player takes lies beside it as goods. Pieces that hang have their top at z = 0, the rest stand on it.

    m.add(L.blanket(P, 1.9, .84, .36, "teal"), at, yaw)        # over a berth of the same length, breadth and height
    m.add(L.pegs(P, 1.8, ("coil", "bag", "teeth")), at, yaw)   # along x, against a wall behind +y
    L.line(m, P, a, b, "fish")                                  # from a to b, sagging
    L.swag(m, P, a, b)                                          # a net with its floats, hung in two points
    L.litter(m, P, n, where, seed)                              # loose reed; where(g) gives a point
"""
import math

import numpy as np

from fittings import _pole, _tie, creel, split_fish
from lite import cover, craft, wares, works
from lite.mesh import Mesh

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])
from things import hang  # noqa: E402

CLOTHS = dict(teal=(.17, .34, 1.15), red=(.62, .20, .20), ochre=(.95, .60, .30), bark=(.52, .48, .56))      # dyes over one plain cloth: indigo, madder, bark, and undyed


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


WOOL = dict(red=("blanket-a", (1.15, 1.02, .92)), teal=("blanket-b", (.95, 1.05, 1.08)), ochre=("blanket-b", (1.25, .98, .62)), bark=("blanket-a", (.66, .60, .54)))


def _cell(name):
    """A cell of sheets/soft.py as a map (across 0..1, down 0..1) to the sheet's own u, v."""
    from sheets.soft import CELLS
    u0, v0, u1, v1 = CELLS[name]
    return lambda a, b: (u0+(u1-u0)*(.004+.992*a), 1-(v0+(v1-v0)*(.002+.996*b)))


def blanket(P, l=1.9, w=.84, h=.36, row="teal", seed=0, long=.58, over=.30, tone=None):
    """A wool blanket as its sleeper left it: over the foot of the berth and down its front to its fringe, its head end pushed into folds that lie on the mat."""
    m, g = Mesh(), np.random.default_rng(seed)
    f = g.uniform(0, TAU, 5)
    x1, x0 = l/2-.05, l/2-.05-l*long
    n, k = 20, 15
    run = w-.08+over
    cell, dye = WOOL[row]
    at_, dye = _cell(cell), V(*dye)*(1. if tone is None else .72)
    G, C, UV = [], [], []
    for j in range(k+1):
        b = j/k                                              # 0 at the fringe that hangs, 1 at the wall
        s = run*(1-b)
        r, cc, uv = [], [], []
        for i in range(n+1):
            t = i/n
            push = max(0., 1-t/.42)**1.4                     # the folds at its head
            x = x0+(x1-x0)*t+.16*math.sin(2.2*b+f[0])*(1-t)**2+.05*math.sin(5*b+f[4])*(1-t)-.03*t*math.sin(5*b+f[2])
            fold = max(0., math.sin(17*t+f[1]+1.4*math.sin(3*b+f[2])))**1.5*push*.085+max(0., math.sin(9*b+5*t+f[3]))**2*.018
            y, z = w/2-.05-s, h+.058+fold
            if y < -w/2-.01:
                d = -w/2-.01-y
                y, z = -w/2-.030-.035*(1+math.sin(15*t+f[0]))*min(1, d/.16), h+.058+fold*.4-d*(.96+.05*math.sin(6*t))
            r.append(V(x, y, z))
            cc.append(dye*(.78+.30*math.sin(17*t+f[1]+1.4*math.sin(3*b+f[2])+1.2)*max(push, .25)+(.10 if z > h else -.06)))
            uv.append(at_(t, b*.98))
        G.append(r), C.append(cc), UV.append(uv)
    G, C, UV = np.array(G), np.clip(np.array(C), .05, 1.6), np.array(UV)
    up = np.cross(G[-2, 9]-G[-2, 8], G[-1, 8]-G[-2, 8])[2] > 0
    m.grid(P.soft, G, UV, C, True, flip=not up)
    m.grid(P.soft, G+np.where(G[..., 2:] < h, V(0, .012, 0), V(0, 0, -.012)), UV, C*.45, True, flip=up)
    return m


def skin_outline(w, l, seed=0):
    """The outline of a beast's hide laid flat, neck at +y: four legs, a tail."""
    g = np.random.default_rng(seed)
    half = [(0, .50), (.10, .50), (.16, .40), (.34, .44), (.44, .38), (.40, .30), (.30, .24), (.31, .02), (.34, -.20), (.47, -.34), (.42, -.42), (.27, -.36), (.12, -.42), (.05, -.54)]
    q = [(x, y) for x, y in half]+[(-x, y) for x, y in half[::-1][:-1]]
    return [((x*w*1.05+g.uniform(-.012, .012)), y*l+g.uniform(-.015, .015)) for x, y in q]


def pelt(m, P, at, w=.8, l=1.1, tone=(.42, .28, .18), seed=0, way=None, fur=True):
    """A skin with its hair on, on any surface: at(x, y) the point under it, way(x, y) the way it looks. Neck at +y. Pegged out on a wall, thrown on a bed: its rim curls up
    a little and is never quite flat. 280 triangles. fur: False for one that is scraped and bare."""
    way = way or (lambda x, y: Z)
    at_ = _cell("skin")
    t = np.asarray(tone, float)
    t = t/t.max()*(.42+.55*t.max())*V(.80, 1.0, 1.24)       # a tone over a brown skin
    A, B = np.linspace(0, 1, 8), np.linspace(0, 1, 11)
    w, l = w*1.22, l*1.10                                    # the sheet's cell holds a margin round the skin
    curl = lambda a, b: .004+.030*max(0, abs(2*a-1)-.45)**1.5*(1+math.sin(b*19+seed))+.012*max(0, abs(2*b-1)-.7)
    P_ = np.array([[np.asarray(at((a-.5)*w, (.5-b)*l), float) for a in A] for b in B])
    N = np.array([[unit(np.asarray(way((a-.5)*w, (.5-b)*l), float)) for a in A] for b in B])
    H = np.array([[curl(a, b) for a in A] for b in B])[..., None]
    UV = np.array([[at_(a, b) for a in A] for b in B])
    C = np.array([[t*(.86+.16*math.sin(a*7+seed)*math.sin(b*9+2*seed))*(1. if fur else 1.25) for a in A] for b in B])
    G = P_+N*(H+.010)
    face = np.cross(G[5, 4]-G[5, 3], G[6, 3]-G[5, 3]) @ N[5, 3] > 0
    m.grid(P.soft, G, UV, C, True, flip=not face)
    m.grid(P.soft, P_+N*(H+.002), UV, C*.5+V(.10, .07, .05), True, flip=bool(face))
    return m


def on_wall(m, P, T, a, z, w=.8, l=1.1, tone=(.46, .32, .20), seed=0, off=-.10):
    """A hide pegged to the wall of a round house (woven.Turn) at the angle a, its middle z high."""
    at = lambda x, y: T.at(a-x/T.radius(z+y), T.height(z+y), off)
    way_ = lambda x, y: -T.out(a-x/T.radius(z), T.height(z+y))
    pelt(m, P, at, w, l, tone, seed, way_)
    for x, y in ((-w*.50, l*.28), (w*.50, l*.28), (-w*.50, -l*.40), (w*.50, -l*.40), (0, l*.50)):          # a peg of bone at each corner of it
        p, o = np.asarray(at(x, y), float), way_(x, y)
        works.pole(m, p-o*.10, p+o*.07, .013, P.wood, sides=5, seed=seed, col=.8)
    for x, y in ((0, l*.49), (w*.42, l*.38), (-w*.42, l*.38), (w*.42, -l*.38), (-w*.42, -l*.38)):
        p, n = at(x, y), -T.out(a, T.height(z))
        works.pole(m, p, p+n*.05, .011, P.wood, sides=5)
    return m


def wall(T, a, z, off=.13):
    """Where a piece with its back to +y stands or hangs on the inside of a round wall (woven.Turn): a point, and its turn."""
    return T.at(a, T.height(z), -off), a-TAU/4


def across(m, P, T, a0, a1, z, what, seed=0, off=.30, **k):
    """A line from the wall at the angle a0 to the wall at a1."""
    return line(m, P, T.at(a0, T.height(z), -off), T.at(a1, T.height(z), -off), what, seed, **dict(dict(on=off+.12), **k))


def drum(P, r=.20, h=.36, seed=0):
    """A seat for one: a stub of bound reed with a mat sewn on it."""
    m = Mesh()
    cover.bundle(m, [V(0, 0, 0), V(0, 0, h-.03)], r, P.fibre, tie=.15, sides=10, seed=seed, col=P.age(.2), rope=.012)
    q = [spin(a)*r*.98+Z*h for a in np.linspace(0, TAU, 13)[:-1]]
    m.poly(P.fibre.mat, q, [(.3+e[0]/2, P.fibre.v("mat", .5+e[1]*.9)) for e in q], P.age(.1)*.9)
    cover.bundle(m, [spin(a)*r*.98+Z*(h-.02) for a in np.linspace(0, TAU, 13)], .028, P.fibre, tie=.2, sides=5, rope=.006, col=P.age(.1))
    m.solid((0, 0, h/2), (r*1.8, r*1.8, h))
    return m


def pearled(m, P, T, z0=.98, z1=1.26, seed=0, off=-.05, n=150):
    """A band of clay round a room with pieces of pearl shell pressed into it."""
    g = np.random.default_rng(seed)
    A = np.linspace(0, TAU, 49)
    G = np.array([[T.at(a, T.height(z), off-d-.008*math.sin(9*a+3*z)) for a in A] for z, d in ((z0-.03, 0), (z0, .035), ((z0+z1)/2, .045), (z1, .035), (z1+.03, 0))])
    c = np.array([[V(.24, .175, .13)*k*(.85+.2*math.sin(5*a)) for a in A] for k in (.4, .9, 1.05, .95, .5)])
    m.grid(P.earth, G, np.array([[(a*T.r/3, i*.05) for a in A] for i in range(5)]), c, True, flip=True)
    st = P.skin
    for i in range(n):
        a, z, r = TAU*(i+g.uniform(0, .8))/n, g.uniform(z0+.05, z1-.05), g.uniform(.018, .044)
        p, o = T.at(a, T.height(z), off-.056), -T.out(a, T.height(z))
        x = V(-math.sin(a), math.cos(a), 0)
        y = np.cross(o, x)
        e = [p+(x*math.cos(q)*g.uniform(.6, 1.2)+y*math.sin(q)*g.uniform(.6, 1.2))*r for q in np.linspace(0, TAU, 6+i % 3)[:-1]]
        e = e if np.cross(e[1]-e[0], e[2]-e[1]) @ o > 0 else e[::-1]
        t = (V(.46, .66, .64), V(.70, .52, .56), V(.72, .66, .50), V(.50, .54, .68))[i % 4]*g.uniform(.6, 1.05)
        k = int(g.integers(5))
        m.poly(st.mat, e, [((k+.5+(q-p) @ x*2)/5, st.v("shell", .6+(q-p) @ y*2)) for q in e], t)
    return m


# ------------------------------------------------------------------------------------------------ on pegs and lines
def _coil(m, P, at, r=.17, seed=0, n=4):
    g = np.random.default_rng(seed)
    for i in range(n):
        k, d = r*g.uniform(.86, 1.10), g.uniform(-.02, .02)
        craft.rope(m, [at+V(k*math.sin(a)*.72+d, -.035-.016*i+.01*math.sin(3*a), -k*1.25+k*1.25*math.cos(a)) for a in np.linspace(0, TAU, 14)], .012, P.fibre, sides=4, col=g.uniform(.7, 1.), tail=False)
    craft.bind(m, at-Z*r*.55+V(0, -.05, 0), V(1, .1, 0), .045, 4, P.fibre, .011)


def _bag(m, P, at, seed=0, tone=(.40, .27, .17)):
    g = np.random.default_rng(seed)
    s = g.uniform(.9, 1.15)
    craft.rope(m, [at+V(0, -.02, 0), at+V(-.10*s, -.05, -.20*s), at+V(-.10*s, -.07, -.28*s)], .009, P.fibre, sides=3, tail=False)
    craft.rope(m, [at+V(0, -.02, 0), at+V(.10*s, -.05, -.20*s), at+V(.10*s, -.07, -.28*s)], .009, P.fibre, sides=3, tail=False)
    prof = [(.055, -.62), (.125, -.58), (.150, -.46), (.125, -.34), (.095, -.29), (.110, -.26)]
    A = np.linspace(0, TAU, 11)
    G = np.array([[at+V(math.cos(a)*r*1.15*s, -.085+math.sin(a)*r*.62*s, z*s+.012*math.sin(5*a+seed)*(z > -.35)) for a in A] for r, z in prof])
    m.grid(P.skin.mat, G, np.array([[(a/TAU*.6, P.skin.v("hide", .2+.5*i/5)) for a in A] for i in range(6)]), np.array([[np.asarray(tone)*.62*k*(.8+.2*math.sin(5*a+seed)) for a in A] for k in (.5, .8, 1., .85, .5, .9)]), True)
    q = [at+V(-.10*s, -.155*s, -.30*s), at+V(.10*s, -.155*s, -.30*s), at+V(.07*s, -.185*s, -.46*s), at+V(-.07*s, -.185*s, -.46*s)]       # its flap
    m.quad(P.skin.mat, q[3], q[2], q[1], q[0], [(0, P.skin.v("hide", .1)), (.1, P.skin.v("hide", .1)), (.1, P.skin.v("hide", .2)), (0, P.skin.v("hide", .2))], np.asarray(tone)*.5)


def _teeth(m, P, at, seed=0, n=7, w=.20):
    X = [at+V(w*(t-.5)*1.6*(1-.2*abs(2*t-1)), -.03, -.26*math.sin(math.pi*t)**.7) for t in np.linspace(0, 1, 9)]
    craft.rope(m, X, .006, P.fibre, sides=3, tail=False)
    for t in np.linspace(.14, .86, n):
        p = at+V(w*(t-.5)*1.6*(1-.2*abs(2*t-1)), -.035, -.26*math.sin(math.pi*t)**.7)
        k = .075*(1-.4*abs(2*t-1))
        cover.bundle(m, [p, p-Z*k*.6+V(0, -.01, 0), p-Z*k*1.5], [.013, .010, .001], P.skin, tie=2, sides=5, row="bone", col=(1., .95, .82), rope=0, pinch=1., seed=seed)


def _gourd(m, P, at, seed=0):
    craft.rope(m, [at, at+V(0, -.05, -.16)], .007, P.fibre, sides=3, tail=False)
    s = 1+.2*(seed % 3)
    m.lathe(P.earth, at+V(0, -.10, -.16-.34*s), [(.02, 0), (.085*s, .05*s), (.105*s, .12*s), (.07*s, .20*s), (.030*s, .26*s), (.034*s, .33*s), (.01, .34*s)], n=9, col=np.array((.62, .32, .14))*(1-.12*(seed % 3)))


def _strip(m, P, at, seed=0, row="red"):
    g = np.random.default_rng(seed)
    w, h = g.uniform(.30, .42), g.uniform(.55, .85)
    F = lambda s, y: np.array([[at+V((u-.5)*w*(.55+.45*t), y-.03-.03*math.sin(u*9+seed)*(1-.3*t), -h*t+.03*math.sin(u*5+seed)*t) for u in np.linspace(0, 1, 6)] for t in np.linspace(0, 1, 5)])
    UV = np.array([[(u*w/P.fibre.metres, P.fibre.v("cane", .06+.88*abs((t*h/P.fibre.tall("cane")) % 2-1))) for u in np.linspace(0, 1, 6)] for t in np.linspace(0, 1, 5)])
    c = np.asarray(CLOTHS[row])
    for y, k in ((0, .5), (-.008, 1.)):
        G = F(0, y)
        C = np.array([[c*k*(.75+.35*math.sin(u*9+seed+1)) for u in np.linspace(0, 1, 6)] for _ in range(5)])
        want = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[1] > 0
        m.grid(P.fibre.mat, G, UV, C, True, flip=bool(want) if y < 0 else not want)


def pegs(P, l=1.8, what=("coil", "bag", "teeth"), seed=0):
    """A rail of split pole with pegs in it, and what hangs there. Along x at z = 0, the wall behind it at +y."""
    m = Mesh()
    craft.member(m, (-l/2, .02, 0), (l/2, .02, 0), .035, .085, P.wood, "board1", arris=.008, seed=seed, col=.8)
    n = len(what)
    for i, k in enumerate(what):
        x = -l/2+l*(i+.5)/n
        works.pole(m, (x, .02, -.01), (x, -.11, .035), .013, P.wood, sides=5, seed=i)
        at = V(x, -.055, .012)
        if k == "coil": _coil(m, P, at, .15+.03*(i % 2), seed+i)
        elif k == "bag": _bag(m, P, at, seed+i)
        elif k == "teeth": _teeth(m, P, at, seed+i)
        elif k == "gourd": _gourd(m, P, at, seed+i)
        elif k == "net": m.add(_small_net(P, seed+i), at)
        elif k in CLOTHS: _strip(m, P, at, seed+i, k)
        elif k == "shell":
            from fittings import strings
            q = strings(P, 3, .55, .22, seed+i, "shell")
            m.add(q, at-Z*.02)
        elif k == "creel": m.add(creel(P, .5, .15, seed+i), at-Z*.62+V(0, -.10, 0))
    return m


def _small_net(P, seed=0):
    m = Mesh()
    g = np.random.default_rng(seed)
    for i in range(9):
        a = i/8-.5
        craft.rope(m, [V(0, -.02, 0), V(a*.16, -.05, -.25), V(a*.26, -.06-.03*math.cos(a*5), -.60), V(a*.22+g.uniform(-.02, .02), -.05, -.86)], .006, P.fibre, sides=3, col=g.uniform(.55, .9), tail=False)
    for z, w in ((-.25, .16), (-.42, .22), (-.60, .26), (-.76, .24)):
        craft.rope(m, [V((u-.5)*w, -.055-.03*math.cos((u-.5)*5), z-.03*math.sin(math.pi*u)) for u in np.linspace(0, 1, 7)], .005, P.fibre, sides=3, col=.7, tail=False)
    for u in (-.4, 0, .4):
        craft.turned(m, V(u*.24-.04, -.06, -.88), V(1, 0, 0), [(0, .02), (.02, .035), (.07, .035), (.09, .02)], P.wood, "beam1", sides=6, col=1.1)
    return m


HERBS = ((.34, .40, .17), (.46, .40, .20), (.30, .30, .15), (.42, .30, .20))


def herb(m, P, at, k=.5, seed=0):
    """A bunch of marsh herbs hung head down."""
    g = np.random.default_rng(seed)
    c = np.asarray(HERBS[seed % 4])*.75
    cover.bundle(m, [at, at-Z*.05, at-Z*k*.42], [.014, .022, .038], P.fibre, tie=9, sides=5, col=c*1.1, rope=0, seed=seed)
    craft.bind(m, at-Z*.07, Z, .022, 2, P.fibre, .007, sides=5)
    for i in range(17):
        a = i*2.4+g.uniform(-.3, .3)
        r = g.uniform(.03, .13)*k/.5
        z = k*g.uniform(.62, 1.)
        p, q = at-Z*k*.28+spin(a)*.022, at-Z*z+spin(a)*r
        s = np.cross(unit(q-p), spin(a+1.3))*.012*g.uniform(.7, 1.5)
        mid = (p+q)/2+spin(a)*.02
        t = c*g.uniform(.65, 1.25)
        v = P.fibre.v("thatch", .1), P.fibre.v("thatch", .3)
        for d in (1, -1):
            tri = [p, mid+s, mid-s], [mid+s, q, mid-s]
            for e in tri:
                e = e if d > 0 else e[::-1]
                m.tris(P.fibre.mat, e, [(0, v[0]), (.1, v[1]), (.1, v[0])], t*(1 if d > 0 else .7))


def whole_fish(m, P, at, l=.42, yaw=0., seed=0):
    """A fish hung by its gills, whole, silver going brown. 60 triangles."""
    g = np.random.default_rng(seed)
    c = np.array(((.24, .20, .155), (.27, .16, .09), (.16, .17, .16))[seed % 3])*g.uniform(.85, 1.1)
    x, y = spin(yaw), spin(yaw+TAU/4)
    prof = [(0, .10, .06), (.10, .30, .16), (.30, .46, .20), (.55, .36, .15), (.80, .12, .06), (.86, .10, .03)]
    A = np.linspace(0, TAU, 9)
    G = np.array([[at-Z*(t*l)+x*math.cos(a)*w*l*.42+y*math.sin(a)*d*l*.42 for a in A] for t, w, d in prof])
    C = np.array([[c*(1.15-.45*max(0, math.cos(a))) for a in A] for _ in prof])
    m.grid(P.skin.mat, G, np.array([[(a/TAU*.3, P.skin.v("bone", .1+.8*t)) for a in A] for t, _, _ in prof]), C, True, flip=True)
    t0, t1 = at-Z*l*.84, at-Z*l*1.02
    for s in (1, -1):
        for d in (1, -1):
            e = [t0, t1+x*s*l*.15, t1+Z*l*.07]
            e = e if (np.cross(e[1]-e[0], e[2]-e[0]) @ y)*d > 0 else e[::-1]
            m.tris(P.skin.mat, e, [(0, P.skin.v("bone", .2)), (.05, P.skin.v("bone", .5)), (.03, P.skin.v("bone", .3))], c*.8)
    craft.rope(m, [at+Z*.09, at-Z*.02], .006, P.fibre, sides=3, tail=False)


def line(m, P, a, b, what="fish", seed=0, gap=.17, drop=None, on=.0):
    """A cord from a to b with a catch, herbs or both on it; 'leaves' hangs written or painted sheets, 'cloth' washing, 'bell' little bells of clay.
    on: metres the cord runs on past each end, straight out, into the wall it is tied to; 0 ends it in a knot."""
    a, b, g = np.asarray(a, float), np.asarray(b, float), np.random.default_rng(seed)
    L = np.linalg.norm(b-a)
    X = craft.sag(a, b, drop if drop is not None else .05*L, 9)
    craft.rope(m, X, .009, P.fibre, sides=3, tail=False)
    for p, q in ((X[0], X[1]), (X[-1], X[-2])):
        o = unit((np.asarray(p, float)-q)*[1, 1, 0])
        if on:
            craft.rope(m, [p, np.asarray(p)+o*on+Z*.16*on], .010, P.fibre, sides=3, tail=False)
        else:
            craft.bind(m, p, o, .022, 3, P.fibre, .009)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    at = lambda t: V(*[np.interp(t*s[-1], s, np.asarray(X)[:, k]) for k in range(3)])
    yaw = math.atan2(b[1]-a[1], b[0]-a[0])
    d, t = .10, .08
    i = 0
    while t*L < L-d:
        p = at(t)
        k = what if what != "both" else ("fish", "herb")[(i//2) % 2]
        if g.random() < .9:
            if k == "fish":
                hang(m, ("HungFish0", "HungFish3", "HungFish1")[i % 3], p, yaw+(TAU/4 if i % 3 < 2 else 0)+g.uniform(-.4, .4))
            elif k == "herb": hang(m, f"HungHerb{(seed+i) % 4}", p, g.uniform(0, TAU))
            elif k == "leaves": _leaf(m, P, p, yaw, seed+i)
            elif k == "cloth":
                q = Mesh()
                _strip(q, P, V(0, 0, 0), seed+i, ("teal", "red", "bark", "ochre")[(seed+i) % 4])
                m.add(q, p, yaw)
            elif k == "bell":
                h = .15*g.uniform(.8, 1.2)
                craft.rope(m, [p, p-Z*.09], .005, P.fibre, sides=3, tail=False)
                q = p-Z*(.09+h)
                m.lathe(P.earth, q, [(h*.52, 0), (h*.46, h*.22), (h*.36, h*.62), (h*.20, h*.95), (.004, h)], n=8, col=(1., .84, .72))
                m.lathe(P.earth, q, [(.004, h*.8), (h*.40, h*.1), (h*.52, 0)], n=8, col=.25)
        t += dict(fish=gap, herb=gap*1.6, leaves=.42, cloth=.50, bell=.36)[k]*g.uniform(.85, 1.2)/L
        i += 1
    return m


def _leaf(m, P, p, yaw, seed):
    """A sheet drying: written on, or painted if the people paint."""
    g = np.random.default_rng(seed)
    x, y = spin(yaw), spin(yaw+TAU/4)
    w, h = g.uniform(.24, .32), g.uniform(.34, .46)
    f = g.uniform(0, TAU, 4)
    S = lambda u, t: p+x*((u-.5)*w*(1+.05*math.sin(9*t+f[0])*(1 if u > .5 else -1))+.012*math.sin(17*t+f[1])*abs(2*u-1))-Z*(h*t*(1+.06*math.sin(7*u+f[2])))+y*(.045*math.sin(t*3+seed)+.022*math.sin(u*6)+.05*max(0, t-.75)*math.sin(4*u+f[3]))
    n = 6
    G = np.array([[S(u, t) for u in np.linspace(0, 1, n+1)] for t in np.linspace(0, 1, 5)])
    v = P.skin.v
    UV = np.array([[(u*w+g.random()*0, v("hide", .1+.3*t)) for u in np.linspace(0, 1, n+1)] for t in np.linspace(0, 1, 5)])
    c = V(.72, .60, .42)*g.uniform(.8, 1.05)
    for d in (1, -1):
        m.grid(P.skin.mat, G+y*.003*d, UV, np.array([[c*(1 if d > 0 else .8)*(.62+.42*min(1, 5*min(u, 1-u, t, 1-t)))*(1-.35*max(0, math.sin(5*u+f[1])*math.sin(6*t+f[2]))) for u in np.linspace(0, 1, n+1)] for t in np.linspace(0, 1, 5)]), True, flip=d > 0)
    paint = P.paints and seed % 3 == 0
    for d in (1, -1):
        if paint:
            for i, (b_, s_, ox, oy) in enumerate((("fish", .60, .50, .30), ("boat", .52, .46, .66), ("reader", .34, .80, .72))[:2+seed % 2]):          # a study for a raft: beasts in the people's colours
                from skins import BEASTS
                for q in BEASTS[b_]:
                    e = [S(ox+a_*s_, oy-c_*s_*.72)+y*.008*d for a_, c_ in q]
                    e = e if (np.cross(e[1]-e[0], e[2]-e[1]) @ y)*d > 0 else e[::-1]
                    m.poly(P.skin.mat, e, [(.02*j_, v("hide", .2+.02*j_)) for j_ in range(len(e))], np.asarray(P.paints[(seed+i*2) % 5])*.6)
        else:
            for t in np.arange(.14, .88, .085):
                u, u1 = .12, g.uniform(.6, .9)               # words: runs of unlike length, some with a tall stroke or a tail
                while u < u1:
                    w_, r_ = g.uniform(.035, .11), g.random()
                    a_, b_ = (t-.022 if r_ < .35 else t-.004), (t+.026 if r_ > .75 else t+.009)
                    e = [S(u, t+g.uniform(-.004, .004)), S(u+w_*.45, a_), S(u+w_, t+.002), S(u+w_*.55, b_)]
                    e = [q+y*.007*d for q in e]
                    e = e if (np.cross(e[1]-e[0], e[2]-e[0]) @ y)*d > 0 else e[::-1]
                    m.quad(P.skin.mat, *e, [(0, v("horn", .3)), (.1, v("horn", .3)), (.1, v("horn", .4)), (0, v("horn", .4))], .9)
                    u += w_+g.uniform(.018, .045)
    for u in (.12, .88):                                      # split pegs
        works.pole(m, S(u, 0)+Z*.035, S(u, 0)-Z*.045, .010, P.wood, sides=4)


def swag(m, P, a, b, drop=.55, wide=.7, seed=0, floats=True, on=.0):
    """A net gathered over two pegs a and b: it hangs in a belly, its floats along its lip."""
    if on:                                                  # the cords it hangs by, run on into what is behind it
        a_, b_ = np.asarray(a, float), np.asarray(b, float)
        o = unit(((a_+b_)/2)*[1, 1, 0])
        for p in (a_, b_):
            craft.rope(m, [p, p+o*on+Z*.18*on], .012, P.fibre, sides=4, tail=False)
    a, b, g = np.asarray(a, float), np.asarray(b, float), np.random.default_rng(seed)
    f = unit(b-a)
    n_ = unit(np.cross(f, Z))
    L = np.linalg.norm(b-a)
    X = lambda u, t: a+(b-a)*u-Z*(drop*(.22+.78*t)*math.sin(math.pi*u)**.8)+n_*(wide*.25*math.sin(math.pi*u)*math.sin(math.pi*t))+f*.0
    k, n = 5, max(8, round(L/.16))
    for i in range(-k, n+1):
        for s in (1, -1):
            q = []
            for j in range(k+1):
                u = (i+j)/n if s > 0 else 1-(i+j)/n
                if -.001 <= u <= 1.001:
                    q.append(X(min(1, max(0, u)), j/k))
            if len(q) > 1:
                craft.rope(m, q, .0055, P.fibre, sides=3, col=.62, tail=False)
    for t, r in ((0, .013), (1, .010)):
        craft.rope(m, [X(u, t) for u in np.linspace(0, 1, 11)], r, P.fibre, sides=4, tail=False)
    if floats:
        for u in np.linspace(.12, .88, max(3, round(L/.34))):
            p = X(u, 0)
            craft.turned(m, p-f*.06, f, [(0, .025), (.03, .050), (.09, .050), (.12, .025)], P.wood, "beam1", sides=6, col=1.15)
    for p in (a, b):
        craft.bind(m, p, f, .03, 3, P.fibre, .011)
    return m


# ------------------------------------------------------------------------------------------------ makers' things
def mask(P, seed=0, h=.56):
    """A carved face for a dancer: long snout or round, brow and crest, painted in planes. It looks along -y, its back on y = 0, its middle on 0."""
    m, g = Mesh(), np.random.default_rng(seed)
    w = h*(.62+.10*(seed % 3))
    snout, brow = (.32, .14, .22)[seed % 3], .06
    n, k = 24, 30
    U, T = np.linspace(-1, 1, n+1), np.linspace(-1, 1, k+1)
    C = P.paints[:-1] if P.paints else ((.7, .3, .2), (.9, .8, .6), (.3, .4, .4), (.2, .2, .3), (.8, .6, .3))
    a, b, c = (np.asarray(C[(seed*2+i) % len(C)]) for i in (0, 1, 3))
    G, D = [], []
    for t in T:
        half = w/2*(1-abs(t)**2.6)**.45*(1-.22*max(0, -t)) if abs(t) < 1 else .004
        r, d = [], []
        for u in U:
            z = .085*(1-u*u)**.6
            z += brow*math.exp(-((t-.34)/.09)**2)*math.exp(-((abs(u)-.42)/.30)**2)
            z += snout*h*math.exp(-((t+.18)/.26)**2)*math.exp(-(u/.30)**2)
            eye = math.exp(-((t-.16)/.10)**4)*math.exp(-((abs(u)-.46)/.17)**4)
            jaws = math.exp(-((t+.57)/.09)**4)*math.exp(-(u/.52)**6)
            z += .030*math.exp(-((t+.57)/.17)**4)*math.exp(-(u/.66)**6)+.022*math.exp(-((t-.16)/.17)**4)*math.exp(-((abs(u)-.46)/.28)**4)          # lips and lids
            z -= .062*max(eye, jaws)
            r.append(V(u*half, -max(z, .004), t*h/2))
            q = a if abs(u) > .62 or t > .55 else b if t > -.25 else c
            q = b if abs(abs(u)-.75) < .10 and abs(t) < .4 else q
            d.append(np.asarray(q)*V(.44, .40, .35)*(1-.93*max(eye, jaws))*(.45+.62*min(1, z/.12))*g.uniform(.90, 1.06))
        G.append(r), D.append(d)
    G = np.array(G)
    if P.painted:                                             # its paint, its cuts and its teeth are on the sheet; the light in its hollows is ours
        from sheets import painted
        x0, y0, x1, y1 = painted.face(seed)
        uv = np.array([[(x0+(x1-x0)*(u+1)/2, y1-(y1-y0)*(t+1)/2) for u in U] for t in T])
        lit = np.array([[(.50+.55*min(1, -G[j, i, 1]/.09))*(1-.35*(-G[j, i, 1] < .03)) for i in range(n+1)] for j in range(k+1)])
        D = np.repeat(lit[..., None], 3, 2)
    else:
        uv = np.array([[(u*w/2, P.skin.v("hide", .5+.4*t)) for u in U] for t in T])
    m.grid(P.painted or P.skin.mat, G, uv, np.array(D), True, flip=np.cross(G[3, 4]-G[3, 3], G[4, 3]-G[3, 3])[1] > 0)
    for i in range(5):                                        # a crest of quills
        x = (i-2)*.17*w
        cover.bundle(m, [V(x, -.03, h*.42), V(x*1.5, -.04, h*.60), V(x*2.1, -.01, h*(.80-.05*abs(i-2)))], [.016, .013, .002], P.skin, tie=3, sides=5, row="horn" if seed % 2 else "bone", col=1., rope=0, pinch=1.)
    return m


def trestle(P, l=2.9, h=.66, seed=0):
    """A rider's raft on two trestles, half its paint on: pots and drips under it."""
    from paint import blade
    m = Mesh()
    b = blade(P, l, .82, seed)
    keep = Mesh()
    for mat, rows in b.parts.items():                         # the end nobody has painted yet
        for p, uv, c, n in rows:
            ok = np.ones(len(p), bool) if mat != P.skin.mat else p[:, :, 0].mean(1) > -l*.06
            if ok.any():
                keep._put(mat, p[ok], uv[ok], c[ok], n[ok])
    m.add(keep, (0, 0, h))
    for x in (-l*.30, l*.27):
        craft.member(m, (x, -.44, h-.055), (x, .44, h-.055), .09, .09, P.wood, "beam0", arris=.01, seed=seed, col=.8)
        for y in (-.34, .34):
            for s in (-1, 1):
                _pole(m, P, (x+s*.26, y*1.22, 0), (x+s*.02, y, h-.06), .030, seed+int(x*7))
    g = np.random.default_rng(seed)
    C = P.paints[:-1] or ((.6, .3, .2),)
    for i in range(6):                                        # pots with the skin of paint in them
        x, y = (-l*.12+.15*i, g.uniform(-.30, .30)) if i < 3 else (g.uniform(-l*.4, l*.3), g.uniform(-.7, -.5))
        z = h+.10 if i < 3 else 0
        r, k = g.uniform(.050, .075), g.uniform(.07, .10)
        pot(m, P, (x, y, z), r, k, C[i % len(C)])
    for i in range(16):                                       # drips
        p = V(g.uniform(-l*.45, l*.3), g.normal(0, .35), .022)
        r = g.uniform(.012, .06)
        e = [p+spin(a)*r*g.uniform(.6, 1.2) for a in np.linspace(0, TAU, 7)[:-1]]
        m.poly(P.skin.mat, e, [(.1+q[0]*.2, P.skin.v("hide", .5+.2*math.sin(q[1]))) for q in e], np.asarray(C[i % len(C)])*.9)
    m.solid((0, 0, h/2+.05), (l*.9, .78, h+.1))
    return m


def pot(m, P, at, r=.06, h=.09, paint=None, brush=True):
    """A small clay pot, fast where it stands, paint dried in it and down its side."""
    at = np.asarray(at, float)
    m.lathe(P.earth, at, [(r*.62, 0), (r*.98, h*.45), (r*.92, h*.88), (r*1.02, h), (r*.86, h*.98), (r*.84, h*.80)], n=9, col=(1.0, .72, .54))
    q = [at+spin(a)*r*.85+Z*h*.80 for a in np.linspace(0, TAU, 9)[:-1]]
    m.poly(P.skin.mat, q, [(.2+p[0]*.2, P.skin.v("hide", .5)) for p in q], np.asarray(paint) if paint is not None else (.2, .15, .1))
    if brush:
        _pole(m, P, at+V(0, 0, h*.5), at+V(r*1.3, r*.8, h+.13), .006, 1, sides=4)


def spatter(m, P, at, spread=.5, n=20, z=.022, seed=0):
    """Paint dropped on a floor and walked about."""
    g = np.random.default_rng(seed)
    C = P.paints[:-1] or ((.6, .3, .2),)
    for i in range(n):
        p, r = V(*(np.asarray(at, float)+g.normal(0, spread, 2)), z), g.uniform(.01, .048)
        e = [p+spin(a)*r*g.uniform(.6, 1.2) for a in np.linspace(0, TAU, 7)[:-1]]
        m.poly(P.skin.mat, e, [(.1+q[0]*.2, P.skin.v("hide", .5+.2*math.sin(q[1]))) for q in e], np.asarray(C[i % len(C)])*.85)


def scrolls(P, r=.17, h=.34, n=9, seed=0):
    """A basket of rolled sheets."""
    m, g = Mesh(), np.random.default_rng(seed)
    for s, k in ((1, .85), (-1, .3)):
        cover.skin(m, lambda u, t: spin(u*TAU)*(r*(.80+.20*t))*(1 if s > 0 else .95)+Z*h*t, P.fibre, "cane", lambda u, t: spin(u*TAU)*s, wide=.14, high=.18, col=P.age(.2)*k, seed=seed)
    cover.bundle(m, [spin(a)*r+Z*h for a in np.linspace(0, TAU, 13)], .020, P.fibre, tie=.3, sides=5, rope=.007, col=P.age(.1))
    for i in range(n):
        a, d = i*2.4, r*.62*math.sqrt((i+.5)/n)
        p, q = spin(a)*d+Z*.05, spin(a)*(d+.09)+Z*g.uniform(h+.14, h+.32)
        R = g.uniform(.017, .028)
        cover.bundle(m, [p, (p+q)/2, q], R, P.skin, tie=9, sides=7, row="bone", col=V(.80, .68, .48)*g.uniform(.7, 1.), rope=0, pinch=1., seed=i)
        if i % 3 == 0:
            craft.bind(m, (p+2*q)/3, unit(q-p), R*1.02, 2, P.cloth if False else P.fibre, .006, sides=5, col=.8)
    m.solid((0, 0, h/2), (2*r, 2*r, h))
    return m


def shell_heap(P, r=.55, h=.24, n=22, seed=0):
    """Waste shell, thrown in one place: whole valves and broken ones, pale side and pearl side."""
    m, g = Mesh(), np.random.default_rng(seed)
    st = P.skin
    m.lathe(P.earth, (0, 0, -.01), [(r*.9, 0), (r*.72, h*.40), (r*.36, h*.78), (.01, h*.9)], n=11, col=(.55, .50, .44))
    for i in range(n):
        q = math.sqrt(g.random())
        a, k = g.uniform(0, TAU), g.uniform(.085, .145)          # valves as large as plates, bedded in lime and clay
        p = spin(a)*r*q*1.12+Z*(h*max(0, 1-q*1.0)*.95+.018)
        n_ = unit(spin(a)*g.uniform(.1, .9)*q+Z+V(*g.uniform(-.35, .35, 3)))
        x = unit(np.cross(n_, spin(g.uniform(0, TAU))+Z*.1))
        y = np.cross(n_, x)
        from things import valve
        valve(m, P, p-y*k*.6, n_*(1 if i % 3 else -1), y, k*.62, seed*50+i, V(.70, .63, .54)*g.uniform(.5, 1.05) if i % 4 else V(.80, .92, .94))
    m.solid((0, 0, h*.4), (r*1.5, r*1.5, h*.8))
    return m


def rope_ladder(P, h=2.2, w=.36, seed=0):
    """Rungs on two ropes, from z = 0 down."""
    m = Mesh()
    for x in (-w/2, w/2):
        craft.rope(m, [V(x+.012*math.sin(z*5+x), .012*math.sin(z*4), -z) for z in np.linspace(-.12, h, 12)], .016, P.fibre, sides=5)
    for i, z in enumerate(np.arange(.22, h, .30)):
        _pole(m, P, (-w/2-.05, 0, -z), (w/2+.05, 0, -z+.012*(-1)**i), .021, seed+i)
        for x in (-w/2, w/2):
            craft.bind(m, V(x, 0, -z), Z, .024, 3, P.fibre, .009, sides=5)
    return m


def clams(P, depth=1.2, n=3, seed=0):
    """Baskets of clams on one rope, under water: its top at z = 0."""
    m = Mesh()
    craft.rope(m, [V(0, 0, .16), V(.03, .02, -depth*.5), V(0, 0, -depth)], .024, P.fibre, sides=5, col=1.1)
    craft.turns(m, V(0, 0, .16), V(0, 1, 0), .09, .09, 4, .016, P.fibre)
    for i in range(n):
        z = -depth*(i+1)/n
        q = wares.basket("shell", P.fibre, P.goods, r=.17, h=.17, ears=False, seed=seed+i)
        m.add(q, (0, 0, z), i*1.3, tint=.10)
        for a in np.arange(3)*TAU/3:
            craft.rope(m, [V(0, 0, z+.42), spin(a)*.16+Z*(z+.17)], .013, P.fibre, sides=3, col=1.0, tail=False)
    return m


def litter(m, P, n, where, seed=0, tone=.55, thick=(.005, .009), long=(.12, .36), size=.85, held=None):
    """Loose reed underfoot: cards of strewn straw and dust, with a few modelled stems among them. where(g): (x, y), or None to leave it out.
    held(x, y): is there floor there? A card is laid only where its whole square is borne."""
    g = np.random.default_rng(seed)
    if P.straw:
        from sheets import strewn
        q = [p for p in (where(g) for _ in range(round(n*.62))) if p is not None and (held is None or all(held(p[0]+a*size*.5, p[1]+b*size*.5) for a in (-1, 1) for b in (-1, 1)))]
        strewn.lay(m, P.straw, [(*p, .0) for p in q], size, .020, seed, col=np.clip(P.age(.25)*(tone*1.9), 0, 1.15))
        n = n//6
    v = P.fibre.v("thatch", .15), P.fibre.v("thatch", .5)
    for i in range(n):
        q = where(g)
        if q is None:
            continue
        p, d = V(*q, .020), spin(g.uniform(0, TAU))
        for k in range(1+(i % 4 == 0)*4):                     # a stem, or a wisp of five
            e = spin(math.atan2(d[1], d[0])+g.normal(0, .35 if k else 0))
            l, r, s = g.uniform(*long), g.uniform(*thick), np.cross(Z, e)
            c = p+V(*g.normal(0, .03, 2), 0)*(k > 0)
            a, b, t = c-e*l/2, c+e*l/2+Z*g.uniform(0, .012), P.age(g.uniform(.1, .8))*tone*g.uniform(.8, 1.7)
            for w0, w1 in ((-1, 0), (0, 1)):
                u = [a+s*r*w0+Z*(.010*(w0 == 0)), b+s*r*w0+Z*(.010*(w0 == 0)), b+s*r*w1+Z*(.010*(w1 == 0)), a+s*r*w1+Z*(.010*(w1 == 0))]
                m.quad(P.fibre.mat, *u, [(0, v[0]), (l/2, v[0]), (l/2, v[1]), (0, v[1])], t)
    return m


def scraped(P, w=.62, h=.86, seed=0, tone=(.60, .42, .28)):
    """A small hide half scraped, laced in a square of poles that leans on the wall behind +y."""
    m = Mesh()
    S = lambda x, z: V(x, -.20+.17*z/h, z)
    for x in (-w/2, w/2):
        _pole(m, P, S(x, 0), S(x, h+.08), .020, seed+int(x*9))
    for z in (.10, h):
        _pole(m, P, S(-w/2-.05, z), S(w/2+.05, z), .018, seed+int(z*9))
        for x in (-w/2, w/2):
            _tie(m, P, S(x, z), Z, .06, .06, 3, .007)
    at = lambda x, y: S(x*.98, h/2+.05+y*.92)+V(0, .012*math.sin(x*9), 0)
    out = [(-w*.40, 0), (w*.40, 0)]
    for d in (1, -1):
        pelt(m, P, lambda x, y, d=d: at(x, y)-V(0, .006*d, 0), w*.92, h*.86, np.asarray(tone)*(1 if d > 0 else .6), seed, lambda x, y, d=d: V(0, -d, .1*d), fur=False)
    for x, y in ((-w*.42, h*.33), (w*.42, h*.33), (-w*.42, -h*.31), (w*.42, -h*.31), (0, h*.40), (0, -h*.42)):
        p = at(x, y)
        e = S(math.copysign(w/2, x), p[2]) if abs(x) > .05 else S(x, h if y > 0 else .10)
        for k_ in (-.03, .03):                              # laced to the poles
            craft.rope(m, [p+V(0, -.02, k_), e+V(0, -.02, k_*1.6)], .009, P.fibre, sides=4, tail=False)
    for t_ in (-.18, .02, .20):
        for s_ in (-1, 1):
            p = at(s_*w*.36, h*t_)
            craft.rope(m, [p+V(0, -.02, 0), S(s_*w/2, p[2]+.03)+V(0, -.02, 0)], .009, P.fibre, sides=4, tail=False)
    del out
    m.solid((0, -.10, h/2), (w, .24, h))
    return m


def cluster(P, seed=0, n=4, what=("jar", "basket", "sack", "jar", "low jar", "bundle")):
    """Stores as people really leave them: big at the back, small before it, one lid askew, one tied down with rope. Fast to the house, back to +y, 0.5 m to a piece."""
    m, g = Mesh(), np.random.default_rng(seed)
    R = [(-.26, .05), (.25, .02), (-.02, -.27), (.50, -.20), (-.52, -.18), (.74, .06)]
    for i in range(n):
        k = what[(i+seed) % len(what)]
        x, y = R[i][0]+g.uniform(-.03, .03), R[i][1]+g.uniform(-.03, .03)
        big = i < 2
        h, r = (g.uniform(.56, .74), g.uniform(.19, .23)) if big else (g.uniform(.40, .52), g.uniform(.165, .20))
        if "jar" in k:
            q = wares.jar(P.goods, f"ware{(i+seed) % 2}", h*(.88 if "low" in k else 1), r*(1.15 if "low" in k else 1), lid=P.wood if g.random() < .6 else None, seed=seed+i)
            if big:
                for z in (.62, .68):
                    craft.rope(q, [spin(a)*r*.92+Z*h*z for a in np.linspace(0, TAU, 13)], .010, P.fibre, sides=4, tail=False)
        elif k == "basket":
            q = wares.basket(("shell", "rice", "roots")[(seed+i) % 3], P.fibre, P.goods, r=r*1.05, h=h*.66, ears=bool(i % 2), seed=seed+i)
        elif k == "sack":
            q = wares.sack(("rice", "roots")[(seed+i) % 2], P.goods, h=h*.85, r=r*1.02, seed=seed+i)
        else:
            q = Mesh()
            cover.bundle(q, [V(0, 0, 0), V(.02, .01, h*.6), V(.05, .06, h*1.25)], r*.55, P.fibre, tie=.3, sides=8, col=P.age(.3), brush=(False, True), seed=i)
        m.add(q, (x, y, 0), float(g.uniform(0, 6)), tint=float(g.uniform(.62, .90)))
        m.solid((x, y, h*.4), (r*1.7, r*1.7, h*.8))
    return m


def rolls(P, n=3, l=1.3, r=.10, seed=0, row="hide"):
    """Hides or mats rolled, tied twice and laid together on the floor, along x."""
    m, g = Mesh(), np.random.default_rng(seed)
    for i in range(n):
        y, z = ((-r*1.02, r), (r*1.02, r), (0, r*2.72), (r*3.1, r))[i % 4]
        k = l*g.uniform(.86, 1.05)
        st = P.skin if row == "hide" else P.fibre
        c = V(.44, .28, .16)*g.uniform(.6, 1.15) if row == "hide" else P.age(.15)*g.uniform(.7, 1.)
        cover.bundle(m, [V(-k/2, y, z), V(0, y, z), V(k/2, y, z)], r, st, tie=k/2.2, sides=9, row=row, col=c, rope=0, pinch=.94, seed=seed+i)
        for x in (-k*.28, k*.28):
            craft.bind(m, V(x, y, z), V(1, 0, 0), r*.98, 3, P.fibre, .010)
        for s in (-1, 1):                                    # the turns of it, at either end
            t = np.linspace(.3, 3*TAU, 30)
            q = [V(s*(k/2+r*.36), y+r*.92*a/(3*TAU)*math.cos(a), z+r*.92*a/(3*TAU)*math.sin(a)) for a in t]
            craft.rope(m, q, .007, P.fibre, "bark", sides=3, col=.35, tail=False)
    m.solid((0, 0, r*1.3), (l, r*4, r*2.6))
    return m


def smoker(P, seed=0):
    """Split fish on two sticks over a small clay pot of embers. The smoke is a row of kind smoke at z = .30."""
    m, g = Mesh(), np.random.default_rng(seed)
    m.lathe(P.earth, (0, 0, 0), [(.11, 0), (.17, .10), (.16, .20), (.18, .24), (.14, .23), (.12, .12), (.0, .12)], n=11, col=np.array([.9, .8, .7, .75, .4, .15, .10])[:, None]*V(1., .74, .58))
    for i in range(4):
        _pole(m, P, spin(i*1.6)*.10+Z*.12, spin(i*1.6+2)*.06+Z*.18, .018, i, sides=5, col=.12)
    for x in (-.42, .42):
        for s in (-1, 1):
            _pole(m, P, (x, s*.20, 0), (x, -s*.03, .86), .017, int(x*9)+s)
        _tie(m, P, V(x, 0, .76), V(1, 0, 0), .05, .05, 3, .007)
    for y in (-.05, .06):
        _pole(m, P, (-.50, y, .74), (.50, y, .74), .013, 5)
        for x in np.arange(-.34, .35, .135):
            hang(m, "HungFish1", V(x+y*.4, y, .735), g.uniform(-.3, .3))
    m.solid((0, 0, .4), (.95, .40, .8))
    return m
