"""What a painted study has and a plain build lacks: root masses with their hair, plaster broken off its lath, heavy lashings, herbs tied by the stalk, soft cushions, masks with a face, pleated wheels, foxes in relief, claw marks one can feel, kerbs of river stone.
Every part follows the wall as it stands (`Chamber.f`), and both ends of every thin thing go into something.
"""
import math

import numpy as np

import den_fit as K
import den_form as F
from den_stock import CARVE, CLOTH, EARTH, LIME, PAPER, S, STONE, W, craft
from lite import cliff

TAU = math.tau
UP = np.array([0, 0, 1.])
ROOT = np.array([.80, .66, .50])


def clay(mat):
    from den_room import CLAY
    return CLAY[mat]


def skin_at(c, a, z):
    """(a place on a chamber's wall as it is, the way into the room there, along the wall to the left)."""
    v = float(np.interp(z, c.z_, c.v_))
    f = lambda u, w: c.f(np.array(u), np.array(w))
    u = (a % TAU)*c.R
    p = f(u, v)
    n = np.cross(f(u+.12, v)-f(u-.12, v), f(u, v+.12)-f(u, v-.12))
    mid = c.at+[0, 0, c.H*.4]
    n = F.unit(n if n @ (mid-p) > 0 else -n)
    return p, n, c.side(a)


# ---------------------------------------------------------------- roots
def strand(m, p, d, long, r, g, wall=None, sag=.5, sides=4, col=1., n=6):
    """One root from p on the way d: it wanders, sinks with its own weight and thins to a hair. wall: the way out of the wall, which it never goes back into."""
    P, d, q = [np.asarray(p, float)], F.unit(np.asarray(d, float)), np.asarray(p, float)
    for i in range(n):
        d = F.unit(d+g.normal(0, .30, 3)-UP*sag*.55)
        if wall is not None and d @ wall < -.05:
            d = F.unit(d-wall*(d @ wall)*1.3)
        q = q+d*long/n
        P.append(q)
    F.limb(m, P, r*np.linspace(1, .12, n+1)**.8, W, "beam0", sides, ROOT*col, tip=False)
    return np.array(P)


def root_mass(m, p, o, size=1., seed=0, many=5, hair=14):
    """A knot of roots breaking out of earth or plaster at p, looking out by o: a few as thick as a wrist, forks off them, and hair that hangs from the forks."""
    g = np.random.default_rng(seed)
    p, o = np.asarray(p, float), F.unit(np.asarray(o, float))
    s = F.unit(np.cross(UP, o)) if abs(o[2]) < .95 else np.array([1., 0, 0])
    tips = []
    for i in range(many):
        x = (i-(many-1)/2)/max(1, many-1)
        q = p+s*x*.34*size-o*.10+UP*g.normal(0, .06)*size
        d = o*.55+s*x*1.4-UP*g.uniform(.1, .8)
        P = strand(m, q, d, g.uniform(.55, 1.25)*size, g.uniform(.028, .055)*size, g, o, .5, 6, g.uniform(.75, 1.05), 7)
        for j in (2, 3, 4, 5):
            if g.random() < .75:
                Q = strand(m, P[j], (P[j+1]-P[j])*2+s*g.normal(0, .25)+o*.05, g.uniform(.3, .75)*size, .017*size*g.uniform(.6, 1.1), g, o, .8, 4, g.uniform(.7, 1.05), 5)
                tips += [Q[2], Q[3], Q[4]]
    for i in range(min(hair, len(tips)*2)):
        q = tips[int(g.integers(len(tips)))]
        l = g.uniform(.14, .55)*size
        F.limb(m, [q, q-UP*l*.5+s*g.normal(0, .03), q-UP*l+s*g.normal(0, .05)+o*g.normal(0, .02)], [.0050*size, .0035*size, .0015], W, "beam0", 3, ROOT*g.uniform(.8, 1.2), tip=False)


def spread(m, c, a, z, size=1., seed=0, many=5, stock=None, col=None, thin=1.):
    """Roots that broke in at one place and felt their way over the wall: they lie on it, fork and fork again, thin to threads, and let go of it only at their ends."""
    g = np.random.default_rng(seed)
    v0, u0 = float(np.interp(z, c.z_, c.v_)), (a % TAU)*c.R
    mid = c.at+[0, 0, c.H*.4]
    busy = [(q[0], q[1]-.12, np.ptp(q[2][:, 0])/2+.12, q[1]+np.ptp(q[2][:, 1])+.12) for q in c.niches]
    def crawl(u, v, d, long, r, deep):
        n = max(3, round(long/(.15*size)))
        P, D, t = [], [], long/n
        for i in range(n+1):
            zz = float(np.interp(v, c.v_, c.z_))
            b = u/c.R
            if i and (v > c.v_[-1]-.15 or zz < .7 or any(abs(math.remainder(b-k, TAU))*c.rz(zz) < w and lo < zz < hi for k, lo, w, hi in busy) or zz < 2.7 and any(abs(math.remainder(b-q[0], TAU))*c.R < q[5]/2+.2 for q in c.gates)):
                break
            p = c.f(np.array(u), np.array(v))
            o = F.unit(mid-p)
            P.append(p+o*(r*(.35 if deep else .55)+(.10*(i/n)**5 if deep > 1 else 0)-(.09 if i == 0 and not deep else 0)))
            D.append((u, v, d))
            d += g.normal(0, .26)-(.10*d if deep < 2 else 0)
            q = max(.35, float(np.interp(v, c.v_, c.r_)))
            u, v = u+t*math.sin(d)*c.R/q, v-t*math.cos(d)
        if len(P) < 3:
            return
        P = np.array(P)
        if i < n:                                           # stopped by a hole: its end goes back into the earth
            P[-1] -= F.unit(mid-P[-1])*(r+.02)
        F.limb(m, P, r*np.linspace(1., .16 if deep else .30, len(P)), *(stock or (W, "beam0")), 6 if r > .025 else (4 if r > .009 else 3), (ROOT if col is None else np.asarray(col))*g.uniform(.72, 1.12), tip=False)
        if deep < 3 and r > .004*thin:
            for j in range(1, len(P)-1):
                if g.random() < (.62, .42, .22)[deep]:
                    uu, vv, dd = D[j]
                    crawl(uu, vv, dd+g.choice((-1, 1))*g.uniform(.35, 1.0), long*(1-j/len(P)*.6)*g.uniform(.35, .62), r*(1-.6*j/len(P))*g.uniform(.42, .60), deep+1)
    for i in range(many):
        x = (i-(many-1)/2)/max(1, many-1)
        crawl(u0+x*.22*size, v0+g.normal(0, .04), x*2.1+g.normal(0, .15), g.uniform(.65, 1.35)*size, g.uniform(.020, .042)*size**.5*thin, 0)


def more(m, part="Roots"):
    """A second model that stands with m (rec.py puts it): what grows in a room is not one mesh with its walls."""
    from lite.mesh import Mesh
    return m.__dict__.setdefault("more", {}).setdefault(part, Mesh())


def roots_of(m, c, n=8, seed=0, size=1., low=.52, high=.86):
    """Root masses round a chamber's shoulder and roof, clear of its ways and its niches."""
    from den_room import clear
    g = np.random.default_rng(seed+21)
    for i in range(n):
        for _ in range(12):
            a, z = (i+g.uniform(-.2, 1.2))/n*TAU, c.H*g.uniform(low, high)
            if (clear(c, a, .3) or z > 2.8) and not any(abs(math.remainder(a-q[0], TAU))*c.rz(z) < np.ptp(q[2][:, 0])/2+.2 and q[1]-.2 < z < q[1]+np.ptp(q[2][:, 1])+.45 for q in c.niches):
                break
        else:
            continue
        p, o, _ = skin_at(c, a, z)
        k = size*g.uniform(.7, 1.2)
        spread(m, c, a, z, k*1.35, seed*31+i, int(g.integers(4, 7)))
        root_mass(m, p, o, k*.62, seed*31+i, 3, 12)


def fringe(m, c, r, z, n=26, long=(.25, .9), seed=0):
    """Roots and grass that hang round an open crown: r, z: the ring they hang from."""
    g = np.random.default_rng(seed)
    for i in range(n):
        a = (i+g.uniform(0, 1))*TAU/n
        q = np.array([*(c.at+c.dir(a)*r*g.uniform(.92, 1.06))[:2], c.at[2]+z])
        strand(m, q, -UP-c.dir(a)*g.uniform(-.1, .4), g.uniform(*long), g.uniform(.006, .020), g, None, 1.2, 4 if i % 3 else 5, g.uniform(.7, 1.1), 5)


def run_masses(m, r, n=8, seed=0, size=.8):
    """The same down a passage, out of the shoulders of its roof."""
    g = np.random.default_rng(seed+3)
    for i in range(n):
        p, a, w, h = r.at((i+g.uniform(.2, .8))/n)
        k = 1 if i % 2 else -1
        q = p+K.side(a)*k*w*.72+UP*h*.80
        root_mass(m, q, -K.side(a)*k*.8-UP*.5, size*g.uniform(.6, 1.1), seed*17+i, 3, 10)


# ---------------------------------------------------------------- plaster
def broken(m, c, a, z, r=.34, seed=0, lath=True, lip=LIME):
    """Where plaster has come off: the clay behind lies back, the woven lath shows across it, the plaster's broken edge stands up all round as thick as a thumb, cracks run out of it and a flake or two hangs."""
    g = np.random.default_rng(seed)
    p, o, s = skin_at(c, a, z)
    u0, v0 = (a % TAU)*c.R, float(np.interp(z, c.z_, c.v_))
    k = c.R/max(.6, c.rz(z))
    n = 22
    T = np.linspace(0, TAU, n+1)
    R = r*(1+.22*np.sin(T*2+seed)+.13*np.sin(T*5+seed*2)+.08*np.sin(T*9+seed))
    R[-1] = R[0]
    mid = c.at+[0, 0, c.H*.4]
    def at(x, y, off):
        q = c.f(np.asarray(u0-x*k), np.asarray(v0+y))
        d = np.asarray(mid-q)
        return q+d/np.linalg.norm(d, axis=-1, keepdims=True)*np.asarray(off)[..., None]
    ring = lambda q, off: at(R*q*np.cos(T), R*q*np.sin(T)*.85, np.full(n+1, off)+(.006*np.sin(T*7+seed) if q > .8 else 0))
    def grid(mat, rows, col, tile):
        G = np.array([ring(q, off) for q, off, _ in rows])
        t = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ o
        m.grid(mat, G, np.stack(np.broadcast_arrays(T[None]*r/tile, np.array([q*r/tile for q, _, _ in rows])[:, None]), -1), np.array([x for _, _, x in rows])[:, None, None]*np.ones(G.shape)*col, True, back=bool(t < 0))
    grid(EARTH, ((.02, .008, .62), (.5, .008, .58), (1.0, .010, .34)), np.array([.95, .82, .66]), 1.5)
    grid(lip, ((1.0, .008, .60), (1.02, .042, 1.28), (1.12, .046, 1.08), (1.38, .020, 1.0), (1.60, .002, .95)), np.array([1., .92, .84]), 2.)
    if lath:
        inside = lambda x, y: math.hypot(x, y/.85) < .93*float(np.interp(math.atan2(y/.85, x) % TAU, T, R))
        for i, x in enumerate(np.arange(-r*1.2, r*1.2, .085)):
            Y = [y for y in np.linspace(-r*1.2, r*1.2, 25) if inside(x, y)]
            if len(Y) > 2:
                P = at(np.full(len(Y), x)+.008*np.sin(np.array(Y)*20+i), np.array(Y), np.full(len(Y), .022))
                F.limb(m, P, .0105, W, "beam1", 5, np.array([.86, .72, .55])*g.uniform(.7, 1.), tip=False)
        for j, y in enumerate(np.arange(-r, r, .055)):
            X = [x for x in np.arange(-r*1.2, r*1.2, .0425) if inside(x, y)]
            if len(X) > 2 and g.random() < .85:
                if g.random() < .3:
                    X = X[:max(3, len(X)-int(g.integers(2, 6)))]
                P = at(np.array(X), np.full(len(X), y), .022+.012*np.cos(np.arange(len(X))*math.pi/2+j*math.pi))
                F.limb(m, P, .0080, W, "beam1", 4, np.array([.80, .64, .46])*g.uniform(.65, 1.05), tip=False)
    for i in range(3):                                      # cracks, as edges that have lifted
        t = g.uniform(0, TAU)
        X, Y, d = [r*1.2*math.cos(t)], [r*1.0*math.sin(t)], t
        for _ in range(6):
            d += g.normal(0, .45)
            X.append(X[-1]+.11*math.cos(d))
            Y.append(Y[-1]+.11*math.sin(d))
        if all(.4 < v0+y < c.v_[-1]-.4 for y in Y):
            F.limb(m, at(np.array(X), np.array(Y), np.full(7, .002)), np.linspace(.012, .003, 7), clay(lip), "all", 4, (.62, .54, .46), tip=False)


def plaster(m, c, n=6, seed=0, r=(.20, .46), low=.7, high=None, lip=LIME, spare=()):
    """Broken places over a plastered room, clear of ways and niches, most of them high where the wet comes in. spare: (turn, foot, wide, high) of what must stay whole, a painting."""
    from den_room import clear
    g = np.random.default_rng(seed+41)
    done = []
    for i in range(n*6):
        a, z, q = g.uniform(0, TAU), g.uniform(low, high or c.H*.72), g.uniform(*r)
        if len(done) >= n:
            break
        if not clear(c, a, q+.25) and z < 2.9 or any(abs(math.remainder(a-k[0], TAU))*c.R < np.ptp(k[2][:, 0])/2+q+.2 and k[1]-q-.2 < z < k[1]+.9+q for k in c.niches):
            continue
        if any(abs(math.remainder(a-k, TAU))*c.rz(z) < w/2+q*1.7 and y-q*1.5 < z < y+h+q*1.5 for k, y, w, h in spare):
            continue
        if any(math.hypot(math.remainder(a-b, TAU)*c.R, z-y) < (q+w)*1.7 for b, y, w in done):
            continue
        broken(m, c, a, z, q, seed*13+i, q > .26, lip)
        done.append((a, z, q))
    return done


def run_at(r, t, k, z):
    """(a place on a passage's wall z metres up, the way into it, along it): k 1 for the left of the way it runs."""
    i = int(np.clip(round(t*r.n), 0, r.n))
    G = r.ring(i)
    n = len(G)//2
    H = G[n:] if k > 0 else G[:n+1][::-1]
    H = H[::-1]
    p = np.array([np.interp(z+r.P[i][2], H[:, 2], H[:, j]) for j in range(3)])
    return p, F.unit(-r.S[i]*k-UP*max(0, z-1.2)*.4), r.T[i]


def run_claws(m, r, t, k, z=1.4, w=.28, long=.5, seed=0, tilt=.3):
    """The same as claws, on a passage's wall."""
    i = np.clip(t*r.n, 1, r.n-1)
    def at(x, y):
        p, o, s = run_at(r, float(np.clip(t+x/r.length, 0, 1)), k, z+y)
        a, *_ = run_at(r, math.floor(np.clip(t*r.n+x/r.length*r.n, 0, r.n))/r.n, k, z+y)
        b, *_ = run_at(r, math.ceil(np.clip(t*r.n+x/r.length*r.n, 0, r.n))/r.n, k, z+y)
        q = (t*r.n+x/r.length*r.n) % 1
        return a+(b-a)*q, o, s
    for i in range(4):
        x = (i-1.5)*w/3
        Q = [at(x+tilt*-y, y) for y in np.linspace(0, -long*(1-.12*abs(i-1.5)), 7)]
        P, o, s = np.array([q[0] for q in Q]), Q[3][1], Q[3][2]
        for e in (-1, 1):
            F.limb(m, P+s*e*.021+o*.004, np.array([.004, .012, .015, .015, .014, .011, .004]), clay(EARTH), "all", 4, 1.02, tip=False)
        F.limb(m, P+o*.002, np.array([.004, .014, .016, .016, .015, .012, .004])*.62, clay(EARTH), "all", 4, .30, tip=False)


def claws(m, c, a, z, w=.30, long=.5, seed=0, tilt=.25):
    """Four claws drawn down soft clay: each a groove between two lips that it threw up."""
    g = np.random.default_rng(seed)
    p, o, s = skin_at(c, a, z)
    for i in range(4):
        x = (i-1.5)*w/3
        Y = np.linspace(0, -long*(1-.12*abs(i-1.5)), 7)
        P = np.array([skin_at(c, a+(x+tilt*-y+.02*math.sin(y*9+seed))/c.R, z+y)[0] for y in Y])
        for k in (-1, 1):
            F.limb(m, P+s*k*.021+o*.003, np.array([.004, .012, .015, .015, .014, .011, .004]), clay(c.look.back), "all", 4, 1.02, tip=False)
        F.limb(m, P+o*.001, np.array([.004, .014, .016, .016, .015, .012, .004])*.62, clay(c.look.back), "all", 4, .34, tip=False)


# ---------------------------------------------------------------- timber
def lashing(m, at, axis, r, n=8, rope=.020, cross=None, col=(1.0, .76, .50)):
    """Rope as thick as a finger, many times round and pulled across itself. cross: the way a second pole lies here, and the lashing goes round that too."""
    at, f = np.asarray(at, float), F.unit(np.asarray(axis, float))
    craft.bind(m, at, f, r*1.02, n, S, rope=rope, sides=9, col=col)
    if cross is not None:
        q = F.unit(np.asarray(cross, float))
        for k in (-1, 1):
            craft.bind(m, at+q*k*r*1.15, q, r*.62, max(3, n//2), S, rope=rope*.85, sides=8, col=np.array(col)*.92)
    g = np.random.default_rng(int(abs(at @ [13, 7, 3])*100))
    x = F.unit(np.cross(f, UP+[.1, 0, 0]))
    for k in (-1, 1):
        craft.rope(m, [at+x*r*1.05+f*k*.02, at+x*r*1.25+f*k*.05-UP*.06, at+x*r*1.2+f*k*.06-UP*g.uniform(.12, .22)], rope*.36, S, sides=4, tail=False)


def log(m, P, r, stock=W, row="beam0", seed=0, col=.9, sides=9, knots=3):
    """A tree used as it grew: it swells and pinches, the stubs of its branches stand on it, its bark is gone in places."""
    g = np.random.default_rng(seed)
    P = np.asarray(P, float)
    n = len(P)
    q = np.asarray(r)*(1+.07*np.sin(np.arange(n)*1.7+seed)+.05*np.sin(np.arange(n)*3.1+seed*2))
    if np.shape(col) == (3,) and n != 3:                    # one colour for the whole of it
        col = np.asarray(col, float)[None]*(1+.04*np.sin(np.arange(n)*2.3+seed))[:, None]
    C = np.broadcast_to(np.asarray(col, float), (n,)) if np.ndim(col) < 2 else np.asarray(col)
    F.limb(m, P, q, stock, row, sides, C*(1+.04*np.sin(np.arange(n)*2.3+seed)) if np.ndim(col) < 2 else C, tip=False)
    for _ in range(knots):
        i = int(g.integers(1, max(2, n-1)))
        d = g.normal(0, 1, 3)
        f = F.unit(P[min(i+1, n-1)]-P[i-1])
        d = F.unit(d-f*(d @ f))
        t = float(np.broadcast_to(q, (n,))[i])
        F.limb(m, [P[i]+d*t*.6, P[i]+d*t*1.12, P[i]+d*t*g.uniform(1.25, 1.7)+f*.03], [t*.55, t*.36, t*.24], stock, row, 6, float(np.mean(C))*.85)


# ---------------------------------------------------------------- what people hung and laid
def bunch(m, h=.44, seed=0, cells=("fern", "weed"), col=(1.0, .95, .55)):
    """Herbs tied by the stalk, heads down, round as a bunch is: stalks in a sheaf above the string, leaves all round below it. Its hook is at nought."""
    g = np.random.default_rng(seed)
    craft.rope(m, [(0, 0, .06), (0, 0, -.05)], .006, S, sides=4, tail=False)
    craft.bind(m, (0, 0, -.075), UP, .020, 4, S, rope=.008, sides=7, col=(1.1, .8, .5))
    for i in range(9):
        a, k = g.uniform(0, TAU), g.uniform(.2, 1.)
        o = K.out(a)
        F.limb(m, [o*.020*k+UP*g.uniform(-.02, .035), o*.012*k-UP*.075, o*.035*k-UP*.17, o*.075*k-UP*g.uniform(.26, h*.8)], [.0045, .005, .004, .002], S, "bark", 4, np.array([.70, .66, .34])*g.uniform(.7, 1.2), tip=False)
    for i in range(13):
        a = i*2.4+g.uniform(-.3, .3)
        o, s = K.out(a), K.side(a)
        r, l, w = g.uniform(.01, .07), g.uniform(.55, 1.)*h, g.uniform(.055, .095)
        q = o*r-UP*g.uniform(.09, .20)
        d = -UP*l*.80+o*g.uniform(.02, .10)
        c = np.array(col)*g.uniform(1.0, 1.75)*np.array([1, g.uniform(.9, 1.05), g.uniform(.7, 1.1)])
        for k in (1, -1):                                   # seen from both sides, each side with its own light
            cliff.card(m, q+d-s*w*k, q+d+s*w*k, -d, cells[i % len(cells)], bow=.03*k, col=c, N=o*k*.6+UP*.5)


def soft(m, at, a=0., w=.42, d=.38, h=.15, row="orange", seed=0):
    """A cushion that has been sat on for years: full in the middle, pinched along its seam, buttoned, its corners drawn out into tufts."""
    g = np.random.default_rng(seed)
    D = K.dyes()
    plain = row in ("hide", "plain")
    at = np.asarray(at, float)
    u, v = K.side(a), K.out(a)
    n = 11
    X = np.linspace(-1, 1, n)
    f = lambda x: np.sign(x)*np.abs(x)**.72
    edge = lambda x, y: (max(0, 1-abs(x)**3.2)*max(0, 1-abs(y)**3.2))**.50
    pull = lambda x, y: .10*math.sin(x*9+seed)*(1-abs(y))**2*abs(y)*4*.3+.05*math.sin(y*11+seed*2)*abs(x)**3
    for k in (1, -1):
        G = np.array([[at+UP*h/2+u*f(x)*w/2*(1-.10*(1-y*y))+v*f(y)*d/2*(1-.10*(1-x*x))+UP*k*h/2*(.05+edge(x, y)*(1-(.30 if k > 0 else 0)*math.exp(-(x*x+y*y)*9))+pull(x, y)*(k > 0)) for x in X] for y in X])
        UV = np.stack(np.broadcast_arrays((.10+.13*(X+1)/2+.13*seed % .7)[None], (.320+.130*(X+1)/2 if plain else D.v(row, .50+.44*(X+1)/2))[:, None]), -1)
        C = np.array([[.62+.38*edge(x, y)**.6 for x in X] for y in X])[..., None]*np.array((1.5, 1.42, 1.28) if plain else (.92, .80, .70))
        m.grid("LmGoods" if plain else CLOTH, G, UV, C*g.uniform(.8, 1.02), True, back=k < 0)
    E = [(x, y) for x, y in [*[(t, -1) for t in X[:-1]], *[(1, t) for t in X[:-1]], *[(-t, 1) for t in X[:-1]], *[(-1, -t) for t in X]]]
    F.limb(m, [at+UP*h/2+u*f(x)*w/2*(1-.10*(1-y*y))*1.01+v*f(y)*d/2*(1-.10*(1-x*x))*1.01 for x, y in E], .0085, S, "rope", 5, (.95, .72, .46), tip=False)
    for x in (-1, 1):
        for y in (-1, 1):
            q = at+UP*h/2+u*x*w/2+v*y*d/2
            for i in range(5):
                e = F.unit(u*x+v*y+g.normal(0, .35, 3)-UP*.5)
                F.limb(m, [q, q+e*.025, q+e*.05-UP*.012], [.006, .004, .002], S, "rope", 3, (1.1, .85, .55), tip=False)


def face(m, which=0, size=.26):
    """A fox's mask of stiff paper, moulded: brow, cheeks, a snout that stands out, two ears, eyes cut through, a string over the hook. Hook at nought; it looks along +x."""
    b = K.PAPERS[f"mask{which % 2}"]
    n = 13
    X, Y = np.linspace(-1, 1, n), np.linspace(0, 1, n)
    half = lambda y: .50*(1-.10*(y < .1))*math.sin(math.pi*min(1, .30+.62*(1-y)))**.8*(1 if y < .62 else 1-.55*((y-.62)/.38)**1.2)
    def out(x, y):
        snout = .115*math.exp(-(x/.30)**2)*np.interp(y, [0, .38, .60, .80, .93, 1.], [0, .10, .55, 1., .85, .2])
        brow = .028*math.exp(-((y-.36)/.10)**2)*(1-math.exp(-(x/.16)**2))
        eye = -.030*math.exp(-((abs(x)-.46)/.16)**2-((y-.46)/.07)**2)
        return .055*(1-x*x)+snout+brow+eye
    G = np.array([[(out(x, y)*size/.26, x*half(y)*size, -(.16+y*.92)*size) for x in X] for y in Y])
    UV = np.array([[(b[0]+(b[2]-b[0])*(.5+.47*x*half(y)/.5), b[3]-(b[3]-b[1])*(.14+.84*y)) for x in X] for y in Y])
    C = np.array([[.70+.30*min(1, out(x, y)/.10+.35) for x in X] for y in Y])[..., None]*np.ones(3)
    m.grid(PAPER, G, UV, C, True)
    for k in (-1, 1):
        q = np.array([.030, k*.30*size, -.22*size])
        t = q+np.array([.012, k*.10*size, .36*size])
        w = np.array([0, .13*size, 0])
        E = np.array([[q-w, q+[.040, 0, .02], q+w], [(q-w)*.5+t*.5, (q+t)/2+[.026, 0, 0], (q+w)*.5+t*.5], [t, t+[.002, 0, 0], t]])
        m.grid(PAPER, E, [[(b[0]+(b[2]-b[0])*(.5+k*(.30+.10*x)), b[3]-(b[3]-b[1])*y) for x in (-1, 0, 1)] for y in (.22, .12, .03)], .95, True)
        craft.rope(m, [(0, k*.44*size, -.42*size), (-.005, k*.2*size, -.05*size), (0, 0, .02)], .0035, S, sides=3, tail=False)


def wheel(m, at, a, size=.44, seed=0):
    """A wheel of oiled paper folded in deep pleats, full round, a disc of dark paper at its heart, hung by a cord from a peg."""
    s, o = K.side(a), K.out(a)
    at = np.asarray(at, float)
    n = 20
    b = K.PAPERS["wheel"]
    u, v = (b[0]+b[2])/2, (b[1]+b[3])/2
    A = np.linspace(0, TAU, 2*n+1)+seed*.3
    r = size/2
    rows = [(.06, .020, .7), (.40, .030, .9), (1., .042, 1.)]
    G = np.array([[at+o*(.016+h*(i % 2))+(s*math.cos(q)+UP*math.sin(q))*r*k*(1-.03*(i % 2 == 0)) for i, q in enumerate(A)] for k, h, _ in rows])
    UV = [[(u+(b[2]-b[0])/2*.96*k*math.cos(q), v+(b[3]-b[1])/2*.96*k*math.sin(q)) for q in A] for k, _, _ in rows]
    C = np.array([[c*(.66 if i % 2 == 0 else 1.05) for i in range(len(A))] for _, _, c in rows])[..., None]*np.ones(3)
    m.grid(PAPER, G, UV, C, False)
    F.limb(m, [at+o*.012, at+o*.050], [size*.085, size*.060], W, "beam1", 10, (.62, .34, .20))
    craft.rope(m, [at+UP*r*.9+o*.02, at+UP*(r+.10)-o*.01], .005, S, sides=4, tail=False)
    F.limb(m, [at+UP*(r+.09)-o*.06, at+UP*(r+.11)+o*.045], [.014, .010], W, "beam1", 5, K.PALE)


# ---------------------------------------------------------------- stone
def relief(m, c, z=1.75, h=.42, a0=0., a1=TAU, deep=.045, outside=False, seed=0, off=.05):
    """Running foxes that stand out of a carved course, each a body with a back, a belly and legs, no two alike in height, some with a leg or a tail lost. Laid on den_room.carved_band."""
    from den_paint import FOX, bez
    from den_room import clear
    import mapbox_earcut as earcut
    g = np.random.default_rng(seed+5)
    Q = bez(FOX, 2)-(.5, .6)
    w = h*1.42
    n = max(1, int((a1-a0)*c.R/(w*1.12)))
    body = np.array([(-.40, -.14), (-.33, -.17), (-.22, -.10), (-.08, -.09), (.10, -.09), (.20, -.13), (.34, -.19), (.48, -.20)])
    I = earcut.triangulate_float64(Q, np.array([len(Q)], "uint32")).reshape(-1, 3)
    # rings toward the body's middle line give it a back
    def near(q):
        best = min(((np.linalg.norm(q-(p+(r_-p)*t)), p+(r_-p)*t) for p, r_ in zip(body, body[1:]) for t in (0, .5, 1.)), key=lambda e: e[0])
        return best[1]
    M = np.array([near(q) for q in Q])
    for i in range(n):
        a = a0+(i+.5)*(a1-a0)/n
        if not (clear(c, a, w*.6) or z > 2.7):
            continue
        k, tip = deep*g.uniform(.7, 1.1), g.normal(0, .05)
        def at(q, d):
            x, y = q[:, 0]*w, -(q[:, 1]*math.cos(tip)+q[:, 0]*math.sin(tip)*.3)*w*.94+h*.44
            b = a+(x if outside else -x)/c.R
            r = np.array([c.rz(z+t) for t in y])+(off+d if outside else -off-d)
            return np.stack([c.at[0]+np.cos(b)*r, c.at[1]+np.sin(b)*r, c.at[2]+z+y], -1)
        S1, S2 = Q*.97+M*.03, Q*.80+M*.20                   # a cut edge, a round shoulder, and a face that swells toward the back
        rings = [at(Q, -.012), at(Q, k*.62), at(S1, k*.90), at(S2, k*1.08)]
        G = np.array([np.r_[r_, r_[:1]] for r_ in rings])
        t = np.r_[Q, Q[:1]]
        uv = np.array([[(p[0]*.12+.3+.02*j, .02+.06*(p[1]+.6)) for p in t] for j in range(4)])
        face_ = (c.dir(a) if outside else -c.dir(a))
        flip = np.cross(G[1, 6]-G[1, 5], G[2, 5]-G[1, 5]) @ face_ < 0
        m.grid(CARVE, G, uv, np.array([.34, .70, 1.10, 1.18])[:, None, None]*np.ones(G.shape)*g.uniform(.85, 1.08), True, back=bool(flip))
        F_ = rings[3][I]
        F_ = np.where((np.sum(np.cross(F_[:, 1]-F_[:, 0], F_[:, 2]-F_[:, 0])*face_, -1) < 0)[:, None, None], F_[:, ::-1], F_)
        loc = lambda X: np.stack([(X-c.at) @ c.side(a)*.45+.3, X[..., 2]*.45], -1)
        m.tris(STONE, F_, loc(F_), .98*g.uniform(.9, 1.05))


def vault_ribs(m, c, turns, z0, r1, w=.30, t=.17, seed=0, stock=STONE):
    """Ribs of cut stone up a dome's inside, from its band to its crown ring: a wedge to a course, no two quite flush."""
    g = np.random.default_rng(seed)
    v0, v1 = float(np.interp(z0, c.z_, c.v_)), float(np.interp(-r1, -c.r_, c.v_))
    n = max(4, round((v1-v0)/.36))
    for a in turns:
        for i in range(n):
            V = v0+(v1-v0)*(np.array([i, i+1])+[.012, -.012])/n
            P = [c.f(np.array((a % TAU)*c.R), np.array(v)) for v in V]
            f = F.unit(P[1]-P[0])
            s = c.side(a)
            o = F.unit(np.cross(s, f))
            o = o if o @ (c.at+[0, 0, c.H*.4]-P[0]) > 0 else -o
            k, d = w*g.uniform(.92, 1.06)/2, t*g.uniform(.85, 1.12)
            E = []
            for p in (P[0], P[1]):
                E.append([p-s*k-o*.12, p-s*k+o*(d-.03), p-s*(k-.03)+o*d, p+s*(k-.03)+o*d, p+s*k+o*(d-.03), p+s*k-o*.12])
            E = np.array(E)
            b = np.cross(E[0, 3]-E[0, 2], E[1, 2]-E[0, 2]) @ o < 0
            tone = g.uniform(.72, 1.05)
            u = np.array([0, .10, .14, .14+w, .18+w, .28+w])/2.
            m.grid(stock, E, np.stack(np.broadcast_arrays((u+g.random())[None], (V/2.+g.random())[:, None]), -1), np.array([.55, .85, 1.05, 1.05, .85, .55])[None, :, None]*tone*np.ones(E.shape), False, back=bool(b))
            for q, y in ((0, -1), (1, 1)):                  # its two beds
                X = E[q]
                m.poly(stock, X if np.cross(X[1]-X[0], X[3]-X[0]) @ f*y > 0 else X[::-1], None, tone*.45)


def arch_ring(m, line, o, wide=.42, deep=.34, seed=0, stock=STONE, col=1.):
    """A ring of voussoirs along a line that stands, foot to foot: line: points of its inner edge; o: the way it looks. Each stone a wedge with its own face."""
    g = np.random.default_rng(seed)
    L, o = np.asarray(line, float), F.unit(np.asarray(o, float))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    n = max(5, round(s[-1]/.40))
    at = lambda q: np.array([np.interp(q, s, L[:, i]) for i in range(3)])
    mid = L.mean(0)
    for i in range(n):
        a, b = at(s[-1]*(i+.012)/n), at(s[-1]*(i+.988)/n)
        f = F.unit(b-a)
        u = F.unit(np.cross(f, o))
        u = u if u @ (mid-a) > 0 else -u                    # into the opening
        d, k = deep*g.uniform(.90, 1.08), wide/2*g.uniform(.95, 1.04)
        E = np.array([[p-o*k-u*.10, p-o*k+u*(d-.035), p-o*(k-.035)+u*d, p+o*(k-.035)+u*d, p+o*k+u*(d-.035), p+o*k-u*.10] for p in (a, b)])
        t = g.uniform(.72, 1.06)*col
        w = np.cross(E[0, 3]-E[0, 2], E[1, 2]-E[0, 2]) @ u < 0
        q = np.array([0, deep, deep+.04, deep+wide, deep+wide+.04, 2*deep+wide])/2.
        m.grid(stock, E, np.stack(np.broadcast_arrays((q+g.random())[None], (np.array([0, s[-1]/n])/2.+g.random())[:, None]), -1), np.array([.62, .95, 1.06, 1.06, .95, .62])[None, :, None]*t*np.ones(E.shape), False, back=bool(w))
        for X, y in ((E[0], -1), (E[1], 1)):
            m.poly(stock, X if np.cross(X[1]-X[0], X[3]-X[0]) @ f*y > 0 else X[::-1], None, t*.42)


def kerb(m, line, r=(.11, .22), seed=0, col=(.74, .74, .68), moss=.4, rows=2):
    """River stones set shoulder to shoulder along a line, a smaller course on the first, mud pressed between."""
    from den_green import boulder
    g = np.random.default_rng(seed)
    P = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for j in range(rows):
        t = g.uniform(0, .1)
        while t < s[-1]:
            q = g.uniform(*r)*(1-.28*j)
            p = np.array([np.interp(t, s, P[:, k]) for k in range(3)])
            boulder(m, p+UP*(q*.35+j*r[1]*.85)+[g.normal(0, .02), g.normal(0, .02), 0], q, int(g.integers(9999)), .72, np.array(col)*g.uniform(.8, 1.15), moss)
            t += q*1.42


def frame_rows(m, c, r, z, t=.14, seed=0, spokes=9, reach=1.6):
    """The crown of a great roof: a ring of bent logs lashed where they meet, a second ring under it, struts from it to the ribs, cords wound round and round."""
    for k, (q, y, w) in enumerate(((r, z, t), (r*1.06, z-.24, t*.62))):
        n = 5
        for i in range(n):
            A = np.linspace(i*TAU/n-.10, (i+1)*TAU/n+.10, 7)
            log(m, [c.at+c.dir(b)*q+UP*(y+.02*((i+j) % 2)) for j, b in enumerate(A)], np.linspace(w*1.05, w*.82, 7), W, "beam0" if k else "beam1", seed+i+k*7, .92, 9, 1)
            lashing(m, c.at+c.dir(i*TAU/n)*q+UP*y, c.side(i*TAU/n), w*1.12, 7, .022)
    for i in range(spokes):
        a = i*TAU/spokes+.12
        p = c.at+c.dir(a)*r*1.02+UP*(z-.05)
        lashing(m, p, c.side(a), t*1.15, 5, .02)


def scatter(m, at, r, n=20, seed=0, kind="shard"):
    """Small broken things on a floor: straw, plaster crumbs, twigs. kind: crumb, straw or twig."""
    from den_green import boulder
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    for i in range(n):
        q = at+K.out(g.uniform(0, TAU))*r*math.sqrt(g.random())
        if kind == "crumb":
            k = g.uniform(.012, .055)
            m.box(LIME, q+UP*k*.25, (k*2.2, k*g.uniform(1, 1.8), k*.6), g.uniform(0, 3), g.uniform(.75, 1.15))
        elif kind == "straw":
            d = K.out(g.uniform(0, TAU))*g.uniform(.05, .16)
            F.limb(m, [q-d+UP*.006, q+UP*g.uniform(.008, .028), q+d+UP*.006], .0035, S, "reed", 3, np.array([1.3, 1.1, .62])*g.uniform(.7, 1.1), tip=False)
        else:
            d = K.out(g.uniform(0, TAU))*g.uniform(.06, .22)
            F.limb(m, [q-d+UP*.012, q+UP*.02+K.side(1.)*.01, q+d+UP*.012], [.010, .008, .004], W, "beam0", 4, np.array([.9, .8, .65])*g.uniform(.6, 1.), tip=False)
