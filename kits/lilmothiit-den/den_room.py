"""What makes a dug room worked and lived in: great ribs to a crown ring, clay benches, round niches with lips, painted bands and hands, herbs, coats and nets on pegs, mats, cushions, paper wheels and garlands, a withy smoke hood,
an open crown with the day in it, litter, drifts, mould that stands out of the wall. Metres; each call adds to a Mesh.

The order for one room, before c.build(m):  N = niches(c, ...)          holes must be cut first
after it:  ribs(m, c, 7); lips(m, c); bench(m, c, a0, a1); K.painting(m, c, ..., "run"); hangings, mats, cushions; litter last.
"""
import math

import numpy as np

import den_fit as K
import den_form as F
from den_paint import MURALS, PAPERS
from den_stock import CARVE, CLOTH, EARTH, FIBRE, LEAF, LIME, MOULD, PAPER, S, SCREE, SHINE, SHELL, STONE, W, craft
from lite import cliff, cover
from lite.mesh import Mesh

TAU = math.tau
CLAY = {EARTH: craft.Stock(EARTH, dict(all=(0., 1.)), 4., "all"), LIME: craft.Stock(LIME, dict(all=(0., 1.)), 4., "all"), STONE: craft.Stock(STONE, dict(all=(0., 1.)), 4., "all"), SHELL: craft.Stock(SHELL, dict(all=(0., 1.)), 3., "all")}
HERB = np.array(((1.15, .95, .55), (.75, .85, .45), (1.25, .75, .42)))


def clear(c, a, w=0.):
    """Whether the wall at the turn a has no way through it within w metres."""
    return all(abs(math.remainder(a-g[0], TAU))*c.R > g[5]/2+w for g in c.gates)


# ---------------------------------------------------------------- the frame
def ribs(m, c, n=7, start=.2, t=.13, crown=None, rails=(.62,), col=.9, foot=0., stock=None, row="beam0", ring=True, seed=0):
    """Great bent logs up a chamber's wall to a ring at its crown, moved aside where a way goes through; rails: rings of thinner poles tied across them, as shares of the height. crown: the ring's radius."""
    import den_rich as R_
    T = stock or W
    rc = crown or max(.32, c.R*.16)
    k = int(np.argmax(c.r_ < rc*1.02)) if c.r_.min() < rc*1.02 else len(c.r_)-1
    v1, zc = float(c.v_[k]), float(c.z_[k])-t*.8
    A = []
    for i in range(n):
        a = start+i*TAU/n
        for k in (0, 1, -1, 2, -2, 3, -3, 4, -4):          # the nearest turn that is free
            b = a+k*.09
            if foot > 2.6 or clear(c, b, t+.10):
                A.append(b)
                break
    for i, a in enumerate(A):
        v0 = float(np.interp(foot, c.z_, c.v_))
        P = np.array([c.f(np.array(a*c.R), np.array(v)) for v in np.linspace(v0, v1, 11)])
        q = P[:, :2]-c.at[:2]
        r = np.maximum(np.hypot(*q.T), .01)
        P[:, :2] = c.at[:2]+q/r[:, None]*np.maximum(r-t*.95, rc*.9)[:, None]
        if foot < .1:
            P[0, 2] = c.at[2]-.12
        R_.log(m, smooth(P, 2), np.linspace(t*1.42, t*.98, 21), T, row if i % 2 else "beam1", seed*7+i, np.linspace(col*.8, col, 21), 8, 3)
        R_.lashing(m, P[-1]+(P[-2]-P[-1])*.45, P[-1]-P[-2], t*1.10, 6, .018)
        for h in rails:
            z = foot+(zc-foot)*h
            j = int(np.argmin(abs(P[:, 2]-c.at[2]-z)))
            R_.lashing(m, P[j], P[min(j+1, 10)]-P[j-1], t*1.38, 5, .018)
        if foot > 2.6:                                      # it springs from a clay corbel, on a wall-plate that runs round
            K.cliff_stone(m, P[0]-[0, 0, .10], t*2.4, i+seed, EARTH, (.95, .9, .82))
        if foot < .1 and not c.outer:
            K.cliff_stone(m, P[0]+[0, 0, .05], t*1.9, i+seed)
    if ring:
        K.cover_ring(m, c.at+[0, 0, zc], rc, t*.95, T, col, "beam1")
        K.cover_ring(m, c.at+[0, 0, zc-.13], rc*1.06, t*.45, T, col*1.1, "beam0")
    for h in rails:
        z = foot+(zc-foot)*h
        B = np.linspace(0, TAU, 33)
        ok = [z > 2.55 or clear(c, b, .1) for b in B]
        run = []
        for b, k in zip([*B, 0], [*ok, False]):
            if k:
                run.append(c.at+c.dir(b)*(c.rz(z)-t*2.35)+[0, 0, z+.03*math.sin(b*5+seed)])
            else:
                if len(run) > 2:
                    R_.log(m, run, np.full(len(run), t*.52), T, "beam1", seed+len(run), col*1.05, 7, 3)
                run = []
    return A


def smooth(P, k=2):
    """A line of points with k-1 more between each pair, on the curve through them."""
    P = np.asarray(P, float)
    n = len(P)
    out = []
    for i in range(n-1):
        a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(n-1, i+2)]
        for t in np.arange(k)/k:
            out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array([*out, P[-1]])


def bench(m, c, a0, a1, h=.40, d=.62, col=1., top=1.12, seed=0):
    """A clay bench left standing along the wall from the turn a0 to a1, its lip rounded and rubbed pale; it dies into the wall at both ends. Solid, and sat on. Returns [(middle of its top, turn)] a metre apart."""
    L = c.look
    n = max(4, round((a1-a0)*c.R/.42))
    A = np.linspace(a0, a1, n+1)
    G, out = [], []
    for i, a in enumerate(A):
        k = min(1., .16+1.5*min(i, n-i)/max(1, .30/((a1-a0)*c.R/n)*1.6)) if i in (0, n) else 1.
        dd = d*k*(1+.05*math.sin(a*7+seed))
        hh = h*(1. if 0 < i < n else .55)
        R = c.rz(.2)+.10
        o = c.dir(a)
        sec = ((R-dd-.05, -.05), (R-dd-.03, hh*.45), (R-dd-.015, hh*.80), (R-dd+.035, hh*.97), (R-dd+.11, hh), (R-.12, hh+.015), (R+.04, hh+.03))
        row = np.array([c.at+o*r+[0, 0, z] for r, z in sec])
        G.append(row+F.noise3(row, seed+3, .8)[:, None]*.018)
    G = np.array(G)
    run = (A-a0)*c.R
    up = np.array([0, .18, .32, .39, .46, .46+d*.8, .46+d])
    C = np.array([.5, .82, .98, 1.18, top, .92, .55])[None, :, None]*np.ones(G.shape)*col*L.tint*c.tint
    k = np.cross(G[1, 4]-G[0, 4], G[0, 5]-G[0, 4])
    m.grid(L.back, G, np.stack(np.broadcast_arrays(run[:, None]/L.tile, up[None]/L.tile), -1), np.clip(C, 0, 1.2), True, back=bool(k[2] < 0))
    s = max(1, round((a1-a0)*c.R/.9))
    for i in range(s):
        a = a0+(i+.5)*(a1-a0)/s
        r = c.rz(.2)-d/2+.05
        w = 2*r*math.tan((a1-a0)/s/2)
        m.solid(c.at+c.dir(a)*r+[0, 0, h/2], (d, w, h), a)
        out.append((c.at+c.dir(a)*(c.rz(.2)-d*.5)+[0, 0, h+.012], a))
    return out


# ---------------------------------------------------------------- holes
def round_hole(w, h=None, n=16):
    """A round niche, its foot a little flat so that things stand in it."""
    t = np.linspace(0, TAU, n, endpoint=False)
    z = np.sin(t)
    h = h or w
    return np.stack([w/2*np.cos(t), h/2+h/2*np.where(z < 0, -np.abs(z)**.72, z)], -1)


def niches(c, rows, w=.56, deep=.40):
    """Round niches: rows of (turn, height). Cut them before c.build. Returns what Room.top takes for each: (its floor's middle, turn, (wide, deep, high))."""
    out = []
    for a, z in rows:
        c.niche(a, z, shape=round_hole(w, n=20), deep=deep, back=.86, tint=1.05)
        out.append((c.at+c.dir(a)*(c.rz(z+w/2)+deep*.45)+[0, 0, z+.03], a, (w*.55, deep*.72, w*.8)))
    return out


def lips(m, c, t=.055, mat=None, col=1.15, sill=.07, only=None):
    """A raised lip of clay round every niche of a chamber, thicker at its foot, where hands and elbows have rubbed it."""
    E = CLAY[mat or c.look.back]
    for i, (a, z, s, q, deep, back, tint, _, solid) in enumerate(c.niches):
        if only and not only(i):
            continue
        P = c.f(q[:, 0], q[:, 1])
        n = F.unit(np.stack([c.at[0]-P[:, 0], c.at[1]-P[:, 1], .35*(c.at[2]+c.H*.4-P[:, 2])], -1))
        low = np.clip((s[:, 1].mean()-s[:, 1])/np.ptp(s[:, 1])*2, 0, 1)
        P = P+n*(t*.30+sill*.35*low)[:, None]
        P = smooth(np.r_[P[-1:], P, P[:2]], 2)[2:-2]
        low = np.interp(np.arange(len(P))/2, np.arange(len(low)+1), np.r_[low, low[:1]])
        j = np.arange(len(P))
        r = (t+sill*.45*low)*(1+.10*np.sin(j*1.05+i)+.05*np.sin(j*2.3+i*2))
        r[-1] = r[0]
        F.limb(m, P, r, E, "all", 7, col*(.80+.26*low), tip=False, up=(0, 0, 1))


# ---------------------------------------------------------------- on the wall
def runners(m, c, a0, a1, z=1.45, h=.42, shift=0., climb=0.):
    """The painted band of running foxes round a chamber's wall from the turn a0 to a1; at 3.5 m it begins again."""
    b = MURALS["run"]
    n = max(1, math.ceil((a1-a0)*c.R/3.4))
    for i in range(n):
        p, q = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n
        w = (q-p)*c.R
        K.painting(m, c, (p+q)/2, z+climb*c.R*((p+q)/2-(a0+a1)/2), w*c.rz(z+h/2)/c.R, h, (shift+i*.37, b[1], shift+i*.37+w/(h*8.3), b[3]), climb=climb)


def signs(m, c, rows, size=.34, which="hand"):
    """A painted hand, or another of MURALS, over each (turn, height)."""
    for i, (a, z) in enumerate(rows):
        K.painting(m, c, a, z, size, size*1.03, f"hand{i*7 % 3}" if which == "hand" else which, off=.022)


def wheel(m, at, a, size=.30, seed=0):
    """A wheel of folded paper hung on a wall."""
    from den_rich import wheel as w
    return w(m, at, a, size*1.35, seed)
    s, o = K.side(a), K.out(a)
    n = 12
    b = PAPERS["wheel"]
    u, v = (b[0]+b[2])/2, (b[1]+b[3])/2
    A = np.linspace(0, TAU, 2*n+1)+seed*.3
    r = size/2
    G = np.array([[np.asarray(at, float)+o*(.03 if k == 0 else .012+.028*(i % 2)) + (s*math.cos(q)+np.array([0, 0, 1.])*math.sin(q))*r*k for i, q in enumerate(A)] for k in (0., 1.)])
    m.grid(PAPER, G, [[(u+(b[2]-b[0])/2*.96*k*math.cos(q), v+(b[3]-b[1])/2*.96*k*math.sin(q)) for q in A] for k in (0., 1.)], 1., False)


def garland(m, a, b, sag=.3, n=7, size=.30, seed=0):
    """Paper foxes cut out and hung nose to tail along a cord."""
    P = np.array(craft.sag(a, b, sag, 14))
    craft.rope(m, P, .007, S, sides=4, tail=False)
    g = np.random.default_rng(seed)
    for i in range(n):
        t = (i+.5)/n*14
        p, q = (np.array([np.interp(min(t+k, 14), range(len(P)), P[:, j]) for j in range(3)]) for k in (-.45, .45))
        d = F.unit(q-p)
        c = (p+q)/2
        w = F.unit(np.cross(d, [0, 0, 1.]))*g.normal(0, .05)
        K.card(m, [[c+d*x*size*1.4-np.array([0, 0, (y-.16)*size])+w*y for x in (-.5, 0, .5)] for y in (0., .5, 1.)], PAPERS["fox"], col=g.uniform(.85, 1.05))


def weed(m, p, o, seed=0):
    """Weed hanging wet off stone from one joint: a clot of leaf in the crack, and out of it strands of every length that lie on the stone, part and thin to nothing."""
    from den_green import sward
    g = np.random.default_rng(seed)
    p, o = np.asarray(p, float), F.unit(np.asarray(o, float))
    s = np.array([o[1], -o[0], 0.])
    k = g.uniform(.6, 1.25)
    for i in range(int(17*k)):
        x = g.normal(0, .11)*k
        l = g.uniform(.10, .75)*g.uniform(.4, 1)*k*(1-min(.6, abs(x)*2))
        q = p+s*x+[0, 0, .05*math.cos(x*9)+g.normal(0, .03)]-o*.02
        dr, P = g.normal(0, .10), []
        for t in np.linspace(0, 1, 6):
            P.append(q+s*(dr*t+.018*math.sin(t*8+i))+o*(.014+.012*(i % 3)*math.sin(t*3))-[0, 0, l*t])
        F.limb(m, P, np.linspace(g.uniform(.007, .014), .002, 6), S, "bark", 3, np.array((.40, .56, .22))*g.uniform(.5, 1.45), tip=False)
    for i in range(5):                                      # leaf in the joint, small and dark
        q = p+s*g.normal(0, .10)*k+[0, 0, g.normal(.02, .03)]
        l, w = g.uniform(.10, .22)*k, g.uniform(.06, .10)
        cliff.card(m, q-s*w, q+s*w, np.array([0, 0, -l])+o*.05, ("moss", "weed", "fern2")[i % 3], bow=.03, col=np.array([.9, 1.15, .6])*g.uniform(.7, 1.2), N=o+[0, 0, .5])


def ash(m, at, r=.45, seed=0):
    """What an old fire leaves in its pit: a grey heap, clinker, and the ends of burnt wood."""
    from den_green import boulder
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    boulder(m, at+[0, 0, .03], r, seed, .20, (.62, .60, .58), 0.)
    for i in range(16):
        p = at+K.out(g.uniform(0, TAU))*r*g.uniform(.2, 1.05)+[0, 0, .06]
        boulder(m, p, g.uniform(.025, .07), seed+i, .8, (.20, .18, .17) if i % 2 else (.55, .52, .50), 0.)
    for i in range(6):
        p, d = at+K.out(g.uniform(0, TAU))*r*g.uniform(.1, .7)+[0, 0, .10], K.out(g.uniform(0, TAU))*g.uniform(.08, .20)
        F.limb(m, [p-d, p+d*.2+[0, 0, .015], p+d+[0, 0, .03]], [.030, .026, .012], W, "beam0", 6, np.linspace(.16, .55, 3), tip=False)


def seams(m, c, step=1.02, r=.090):
    """The dark beds of a shell wall in relief: at each a ledge of charred shell and earth stands out, broken, so that the wall is built up of courses and not drawn."""
    g = np.random.default_rng(c.seed)
    E = CLAY[SHELL]
    for v in np.arange(step, c.v_[-1]-.5, step):
        z = float(np.interp(v, c.v_, c.z_))
        run = []
        for a in np.linspace(0, TAU, max(20, round(TAU*c.rz(z)/.34)))[:].tolist()+[None]:
            ok = a is not None and g.random() > .07 and (z > 2.7 or clear(c, a, .1)) and not any(abs(math.remainder(a-q[0], TAU))*c.R < np.ptp(q[2][:, 0])/2+.1 and q[1]-.15 < z < q[1]+.8 for q in c.niches)
            if ok:
                run.append(c.f(np.array((a % TAU)*c.R), np.array(v+.03*math.sin(a*7)))+c.dir(a)*r*(.35+.5*math.sin(a*5+v*7)))
            else:
                if len(run) > 2:
                    j = np.arange(len(run))
                    F.limb(m, run, r*(1+.35*np.sin(j*2.3+v*5)+.2*np.sin(j*.7+v))*np.minimum(1, .15+.4*np.minimum(j, j[::-1])), CLAY[EARTH], "all", 6, (.23, .29, .37), tip=False)
                    F.limb(m, np.array(run)-[0, 0, r*1.15], r*.62*(1+.4*np.sin(j*1.7+v*3))*np.minimum(1, .15+.4*np.minimum(j, j[::-1])), CLAY[EARTH], "all", 5, (.14, .18, .23), tip=False)
                run = []


def hang(m, kind, at, a=0.):
    """What a player can take down where it hangs is a small model of its own (items.json): the mesh keeps the place of its hook, and rec.py stands the piece there."""
    m.__dict__.setdefault("hang", []).append((kind, tuple(map(float, at)), float(a)))


BUNCHES = ("BunchA", "BunchB", "BunchC")


def bunch(m, at, h=.42, seed=0, cell=None):
    """Herbs tied by the stalk and hung to dry, heads down: harvested where they hang."""
    g = np.random.default_rng(seed)
    hang(m, "Hung"+BUNCHES[int(g.integers(3))], at, g.uniform(0, TAU))


def taken(kind):
    """One of the kit's own things that a player takes, on its own zero: a hook's point for what hangs."""
    from lite.mesh import Mesh
    import den_lake
    import den_rich as R_
    m = Mesh()
    if kind[4:] in BUNCHES:
        n = BUNCHES.index(kind[4:])
        h, cells = (.46, .40, .42)[n], (("fern", "fern", "tuft"), ("weed", "weed2", "weed"), ("tuft", "weed2", "fern"))[n]
        R_.bunch(m, h, n, cells, HERB[n])
    elif kind == "HungEel":
        den_lake.eel(m, (0, 0, 0), .78, 3)
    elif kind == "HungGourd":
        den_lake.gourd(m, (0, 0, -.03), .33, 2)
    elif kind.startswith("SoftCushion"):
        n = kind[11:].lower()
        R_.soft(m, (0, 0, 0), 0., .44, .38, .15, n, len(n))
    elif kind.startswith("MouldShelf"):
        shelves(m, (.27, .34)[int(kind[-1])], (5, 4)[int(kind[-1])], 7+int(kind[-1]))
    elif kind.startswith("FoxMask"):
        R_.face(m, int(kind[-1]), .27)
    return m


def herbs(m, a, b, n=5, sag=.06, seed=0, h=.42):
    """A cord with bunches of herbs along it."""
    P = np.array(craft.sag(a, b, sag, 8))
    craft.rope(m, P, .010, S, sides=4, tail=False)
    g = np.random.default_rng(seed)
    for i in range(n):
        t = (i+.5+g.uniform(-.25, .25))/n*8
        bunch(m, [np.interp(t, range(len(P)), P[:, k]) for k in range(3)], h*g.uniform(.8, 1.2), seed*13+i)


def wall_herbs(m, c, a0, a1, z, n=6, seed=0, off=.24):
    """The same round a chamber's wall."""
    k = max(1, round((a1-a0)*c.R/1.3))
    A = np.linspace(a0, a1, k+1)
    for i in range(k):
        p, q = (c.at+c.dir(a)*(c.rz(z)-off)+[0, 0, z] for a in A[i:i+2])
        herbs(m, p, q, max(1, round(n*.62/k)), .07, seed+i)


def strip(m, at, a, h=.70, w=.20, row="orange", seed=0):
    """A length of dyed cloth knotted on a peg, its two ends hanging: a sign, not a garment."""
    s, o = K.side(a), K.out(a)
    at = np.asarray(at, float)
    D = K.dyes()
    v0, v1 = D.rows[row]
    for k in (-1, 1):
        t, x = np.linspace(0, 1, 7), np.linspace(-1, 1, 5)
        l = h*(1. if k < 0 else .72)
        G = np.array([[at+s*(k*(.02+.07*q)+y*w*.5*min(1, .3+q*1.6)*.9)+o*(.035+.03*k*.5+.03*math.cos(y*5+seed+q*3)*q)-[0, 0, l*q+.03*y*k*q] for y in x] for q in t])
        m.grid(CLOTH, G, np.stack(np.broadcast_arrays(.1*seed % 1+.05+.05*(x[None]+1), D.v(row, np.linspace(.95, .2, 7))[:, None]), -1), np.interp(t, [0, .3, 1.], [.7, .95, 1.])[:, None, None]*np.ones(G.shape), True)
    m.lathe("LmFibre", at+o*.04-[0, 0, .05], [(.01, 0), (.035, .02), (.04, .05), (.01, .075)], 7, .8)


def coil(m, at, a, r=.17, seed=0):
    """A coil of rope over a peg."""
    s, o = K.side(a), K.out(a)
    at = np.asarray(at, float)
    g = np.random.default_rng(seed)
    P = []
    for t in np.linspace(0, 3*TAU, 31):
        k = r*(1+.05*math.sin(t*.37+seed))
        P.append(at+s*k*.78*math.sin(t)+[0, 0, -k*1.25*(1-math.cos(t))]+o*(.02+.018*t/TAU+g.uniform(-.004, .004)))
    craft.rope(m, P, .013, S, sides=5, tail=False)
    craft.bind(m, at-[0, 0, r*1.9]+o*.045, (0, 0, 1.), .045, 3, S, rope=.010, sides=7, col=K.RUST)


def curtain(m, at, s, o, w, h, row, seed=0):
    """A small curtain drawn along its pole: it hangs in folds from loops, its hem uneven. at: its top corner; s: along the pole; o: into the room."""
    X, Y = np.linspace(0, 1, 17), np.linspace(0, 1, 7)
    G = np.array([[at+s*w*x*(1-.10*y*math.sin(x*3+seed))+o*(.030+(.020+.030*y)*math.cos(x*26+seed)+.03*y)-[0, 0, .01+h*y*(1+.05*math.sin(x*9+seed))+.012*(1-y)*(1+math.cos(x*26+seed))] for x in X] for y in Y])
    D = K.dyes()
    m.grid("LmCloth", G, np.stack(np.broadcast_arrays(X[None]*w*.6+.1, D.v(row, np.linspace(.96, .05, 7))[:, None]), -1), (.72+.28*np.cos(X*26+seed))[None, :, None]*np.linspace(.85, 1., 7)[:, None, None]*np.ones(G.shape), True)
    for x in np.arange(.02, 1., math.tau/26):
        craft.bind(m, at+s*w*x, s, .024, 2, S, rope=.006, sides=6)


def bag(m, at, h=.42, r=.15, seed=0, net=False):
    """A bag, or a net of floats and gourds, on a peg by its neck."""
    at = np.asarray(at, float)
    g = np.random.default_rng(seed)
    craft.rope(m, [at+[0, 0, .04], at-[0, 0, .10]], .010, S, sides=4, tail=False)
    P = [at-[0, 0, z*h] for z in (.10, .20, .30, .55, .82, 1.)]
    q = np.array([.16, .30, .20, .80, 1., .30])*r
    F.limb(m, P, q, S, "mat" if net else "cane", 9, np.array((1.05, .95, .8) if net else (.95, .72, .5))*g.uniform(.8, 1.1), up=(1, 0, 0))
    craft.bind(m, P[2], (0, 0, 1.), q[2]+.004, 3, S, rope=.010, sides=7, col=K.RUST)


def pegs(m, c, a, z=1.62, w=1.6, what="hbcn", seed=0):
    """A rail of pegs with things on them, one letter each: h herbs, b a coil of rope, n a net with its floats, c a knotted cloth, - an empty peg."""
    A = np.linspace(a-w/2/c.R, a+w/2/c.R, 7)
    r = c.rz(z)
    for y, t in ((-.055, .034), (0, .046), (.055, .034)):    # a split log, flat to the wall, held by a pin at each end
        F.limb(m, [c.at+c.dir(q)*(r-.03)+[0, 0, z+y+.008*math.sin(i*2.+seed)] for i, q in enumerate(A)], t, W, "beam1" if y else "beam0", 6, .95-abs(y)*3)
    for q in (A[0]+.05/c.R, A[-1]-.05/c.R):
        F.limb(m, [c.at+c.dir(q)*(r-.03)+[0, 0, z], c.at+c.dir(q)*(r-.115)+[0, 0, z]], [.026, .020], W, "beam0", 6, .7)
    n = len(what)
    for i, k in enumerate(what):
        q = a+(i-(n-1)/2)*w/n/c.R
        p = c.at+c.dir(q)*(r-.05)+[0, 0, z]
        e = p-c.dir(q)*.15+[0, 0, .05]
        F.limb(m, [p, (p+e)/2+[0, 0, -.006], e, e+[0, 0, .012]-c.dir(q)*.012], [.022, .018, .018, .012], W, "beam1", 6, K.PALE)
        e = e+c.dir(q)*.035-[0, 0, .03]
        if k == "h":
            bunch(m, e, .46, seed*7+i)
        elif k == "n":
            bag(m, e, .44, .13, seed*5+i, True)
        elif k == "b":
            coil(m, e, q+math.pi, .16, seed*5+i)
        elif k == "c":
            strip(m, e+c.dir(q)*.02, q+math.pi, .74, .22, "brown" if (seed+i) % 3 == 1 else "orange", seed+i)


def sheet(m, q, col=(1.5, 1.42, 1.25), sag=.05, seed=0, rows=9, cols=14, rag=.12):
    """Undyed cloth over four corners (top left, top right, bottom right, bottom left), in soft folds, its last edge torn: a curtain between beds, a blanket, a shroud."""
    g = np.random.default_rng(seed)
    a, b, c, d = (np.asarray(v, float) for v in q)
    n = F.unit(np.cross(b-a, d-a))
    X, Y = np.linspace(0, 1, cols+1), np.linspace(0, 1, rows+1)
    e = 1-rag*g.random(cols+1)
    G = np.array([[(a*(1-x)+b*x)*(1-y*k)+(d*(1-x)+c*x)*y*k+n*(sag*math.sin(x*19+seed)*(.35+.65*y)+sag*.5*math.sin(x*31+seed*2)*y+sag*.6*math.sin(y*5+x*3)) for x, k in zip(X, e)] for y in Y])
    L = np.linalg.norm(b-a)
    H_ = np.linalg.norm(d-a)
    UV = np.stack(np.broadcast_arrays((X*L*.55+.3*seed % 1)[None], (.312+.150*np.abs((Y*max(1, round(H_/.9))+1) % 2-1))[:, None]), -1)      # the sacking of the pots' sheet
    C = np.array(col)*(.78+.22*np.sin(X*19+seed))[None, :, None]*(1-.30*Y[:, None, None]**2)
    for back in (False, True):
        m.grid("LmGoods", G+n*(.006 if back else 0), UV, C, True, back=back)


# ---------------------------------------------------------------- on the floor
def mats(m, rows, seed=0, z=.018, row=None):
    """Rush mats: rows of (x, y, turn, long, wide), each laid over the last. Their edges are frayed."""
    g = np.random.default_rng(seed)
    for i, (x, y, a, l, w) in enumerate(rows):
        d, s = K.out(a), K.side(a)
        p = np.array([x, y, 0.]) if len(np.shape(z)) else np.array([x, y, z+.012*i])
        plain_mat(m, p, d*l/2, s*w/2, g, (.95, .86, .66) if i % 2 else (1.02, .92, .74), "cane" if (row or "cane") == "cane" else row)


def plain_mat(m, p, u, v, g, col, row="cane"):
    """One mat, light enough for a floor: a bent sheet with a bound edge and a fringe at its two ends."""
    X, Y = np.linspace(-1, 1, 5), np.linspace(-1, 1, 4)
    L, wd = 2*np.linalg.norm(u), 2*np.linalg.norm(v)
    G = np.array([[p+u*x*(1+.02*math.sin(y*3))+v*y*(1+.03*math.sin(x*4))+[0, 0, .012+.010*g.random()+(.035*g.random() if abs(x*y) == 1 else 0)] for x in X] for y in Y])
    o = g.random()
    t = min(.96, wd/S.tall(row)) if row != "cane" else .96
    UV = np.stack(np.broadcast_arrays((o+(X+1)/2*L/S.metres)[None], S.v(row, .02+t*np.abs(((Y+1)/2*max(1, round(wd/S.tall(row)))+1) % 2-1))[:, None]), -1)
    C = np.array([.62, 1., 1., .62])[:, None, None]*np.array(col)
    m.grid(S.mat, G, UV, np.broadcast_to(C, G.shape), True, back=np.cross(u, v)[2] < 0)
    craft.rope(m, [*G[0], *G[1:, -1], *G[-1, ::-1][1:], *G[::-1, 0][1:]], .013, S, sides=3, col=.8, tail=False)
    for e, k in ((0, -1), (-1, 1)):
        q = F.unit(u)*k
        a, b = (G[0, e], G[-1, e]) if np.cross(q, G[-1, e]-G[0, e])[2] > 0 else (G[-1, e], G[0, e])
        cover.fringe(m, a, b, q-[0, 0, .08], .13, [0, 0, 1.], S, np.array(col)*.9, g, lift=.004)


def pillow(m, at, a=0., w=.46, d=.40, h=.15, row="orange", seed=0, tilt=0.):
    """The cushion itself. A stuffed cushion, dented where somebody sat; tilt: leant back against a wall."""
    g = np.random.default_rng(seed)
    X = np.linspace(-1, 1, 7)
    u, v = K.side(a), K.out(a)
    n = np.array([0, 0, 1.])
    if tilt:
        v, n = v*math.cos(tilt)+n*math.sin(tilt), n*math.cos(tilt)-v*math.sin(tilt)
    D = K.dyes()
    row = "brown" if row == "hide" else row
    plain = row == "plain"                                  # undyed reed-cloth
    f = lambda x: np.sign(x)*np.abs(x)**.8
    for k in (1, -1):
        G = np.array([[np.asarray(at, float)+n*h/2+u*f(x)*w/2*(1-.07*(1-abs(y)))+v*f(y)*d/2*(1-.07*(1-abs(x)))+n*k*h/2*(.16+((1-x**4)*(1-y**4))**.55*(1-(.22 if k > 0 else 0)*math.exp(-(x*x+y*y)*3))+.02*g.normal()*(abs(x) < 1 and abs(y) < 1)) for x in X] for y in X])
        v_ = S.v("cane", .08+.8*(X+1)/2) if plain else D.v(row, .52+.42*(X+1)/2)
        UV = np.stack(np.broadcast_arrays((.10+.11*(X+1)/2+.13*seed % .7)[None], v_[:, None]), -1)
        m.grid(S.mat if plain else CLOTH, G, UV, np.array((1.4, 1.3, 1.1) if plain else (.80, .70, .62))*g.uniform(.72, 1.), True, back=k < 0)


def cushion(m, at, a=0., w=.46, d=.40, h=.15, row="orange", seed=0, tilt=0.):
    """A cushion laid on a bench or a mat: a player can take it, so it is a piece of its own (items.json), of one size to a colour."""
    hang(m, "SoftCushion"+{"orange": "Orange", "brown": "Brown"}.get(row, "Plain"), at, a)


def stool(m, at, a=0., w=.44, d=.28, h=.34, seed=0):
    """A small low stool of one plank on two boards let into it."""
    at = np.asarray(at, float)
    s, o = K.side(a), K.out(a)
    craft.member(m, at-s*w/2+[0, 0, h-.03], at+s*w/2+[0, 0, h-.03], d, .06, W, "board1", col=1.1, seed=seed)
    for k in (-1, 1):
        craft.member(m, at+s*k*w*.36+s*k*.03, at+s*k*w*.32+[0, 0, h-.05], d*.9, .05, W, "board2", up=s, col=.9, seed=seed+k)
    craft.member(m, at-s*w*.32+[0, 0, h*.42], at+s*w*.32+[0, 0, h*.42], .06, .04, W, "beam1", col=.9)
    m.solid(at+[0, 0, h/2], (d, w, h), a)


def log_seat(m, at, r=.19, h=.32, seed=0):
    """A round of a trunk stood on end, its bark on, its top worn."""
    at = np.asarray(at, float)
    g = np.random.default_rng(seed)
    A = np.linspace(0, TAU, 12)
    q = r*(1+.06*np.sin(A*3+seed)+.04*np.sin(A*5))
    G = np.array([[at+K.out(a)*x*k+[0, 0, z] for a, x in zip(A, q)] for k, z in ((1.06, 0), (1., h*.3), (.98, h*.96), (.93, h))])
    m.grid(W.mat, G, np.stack(np.broadcast_arrays(np.array([0, .3, .96, 1.])[:, None]*h/W.metres+g.random(), W.v("beam0", np.abs(np.linspace(-1, 1, 12)))[None]), -1), np.array([.55, .8, .9, 1.1])[:, None, None]*np.broadcast_to((.92, .84, .74), G.shape), True)
    T = np.array([[at+K.out(a)*x*k*.93+[0, 0, h-.008*(1-k)] for a, x in zip(A, q)] for k in (1., .02)])
    c = W.rows["end"]
    m.grid(W.mat, T, [[((c[1]-c[0])*(.5+.46*k*math.cos(a)), float(W.v("end", .5+.46*k*math.sin(a)))) for a in A] for k in (1., .02)], (1.15, 1.05, .92), False)
    m.solid(at+[0, 0, h/2], (1.7*r, 1.7*r, h))


def litter(m, at, r, n=30, seed=0, size=(.09, .19), floor=None, free=None):
    """Dead leaves blown in and trodden: flat, curled a little, thicker toward the edge. floor(x, y): the height they lie at."""
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    for i in range(n):
        q, d = g.uniform(0, TAU), r*g.uniform(.05, 1.)**.6
        p = at+K.out(q)*d
        if free and not free(p):
            continue
        z = (floor(p[0], p[1]) if floor else at[2])+.028+.012*g.random()
        s = g.uniform(*size)
        a = g.uniform(0, TAU)
        u, v = K.out(a)*s, K.side(a)*s*.32
        k = int(g.integers(4))
        G = np.array([[[p[0], p[1], z]+u*x+v*y+[0, 0, .16*s*(y*y*(x+1)*.5+x*x*.3)*g.uniform(.4, 1.6)] for y in (-1, 0, 1)] for x in (.5, -.5)])
        m.grid(LEAF, G, [[((k+.5+y*.48)/4, t) for y in (-1, 0, 1)] for t in (.98, .02)], np.array((.95, .82, .68))*g.uniform(.55, 1.05), True, back=True)


def drift(m, at, r=1.2, h=.30, mat=SCREE, seed=0, tile=2., col=1., squash=1., yaw=0., bed=None):
    """A heap that has slid: shell under a broken wall, earth under a fallen roof, sand by a door. Runs out to nothing."""
    A, K_ = np.linspace(0, TAU, 19), np.linspace(0, 1, 6)
    at = np.asarray(at, float)
    g = np.random.default_rng(seed)
    e = 1+.20*np.sin(A*2+seed)+.12*np.sin(A*5+2*seed)
    c, s = math.cos(yaw), math.sin(yaw)
    G = []
    for k in K_:
        row = []
        for a, q in zip(A, e):
            x, y = r*k*q*math.cos(a), r*k*q*math.sin(a)*squash
            p = at+[x*c-y*s, x*s+y*c, 0]
            base = bed(p[0], p[1]) if bed else at[2]
            row.append([p[0], p[1], base+h*(1-k*k)**1.4+.03*math.sin(a*4+k*9+seed)*(k*(1-k)*4)-.03*k**4])
        G.append(row)
    G = np.array(G)
    G[:, -1] = G[:, 0]
    UV = G[..., :2]/tile
    m.grid(mat, G, UV, np.interp(K_, [0, .7, 1.], [1.05, .95, .6])[:, None, None]*np.ones(G.shape)*col, True, back=bool(np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2] < 0))


def sherds(m, at, r=.6, n=14, seed=0, col=(.95, .8, .72)):
    """What is left of a jar or two: curved pieces as thick as a finger, some on their backs, half trodden in."""
    g = np.random.default_rng(seed)
    v = lambda t: 1-(.01+.24*t)
    for i in range(n):
        p = np.asarray(at, float)+K.out(g.uniform(0, TAU))*r*g.uniform(.05, 1.)**.7+[0, 0, .012]
        k, b, flip = g.uniform(.06, .15), g.uniform(0, TAU), 1 if g.random() < .7 else -1
        x, y = K.out(b), K.side(b)
        s = int(g.integers(5, 8))
        R = [k*g.uniform(.65, 1.1) for _ in range(s)]
        bend = lambda q: np.array([0, 0, flip*(k*.16-1.1*float(q @ y)**2/max(k, .05))+(k*.12 if flip < 0 else 0)])
        E = [x*c*math.cos(j*TAU/s)+y*c*math.sin(j*TAU/s) for j, c in enumerate(R)]
        U = [p+q+bend(q)+[0, 0, .014] for q in E]
        D = [p+q*.97+bend(q) for q in E]
        c = p+bend(np.zeros(3))+[0, 0, .014]
        C = np.array(col)*g.uniform(.6, 1.)
        a_ = g.uniform(.05, .8)
        for j in range(s):
            q = (j+1) % s
            w = lambda e: (a_+float(e @ x)*.4, v(.55+float(e @ y)*.8))
            m.tris("LmGoods", [[c, U[j], U[q]]], [[w(0*E[0]), w(E[j]), w(E[q])]], C)
            m.tris("LmGoods", [[U[j], D[j], D[q]], [U[j], D[q], U[q]]], [[(.02, v(.9)), (.02, v(.93)), (.05, v(.93))], [(.02, v(.9)), (.05, v(.93)), (.05, v(.9))]], C*.8)


# ---------------------------------------------------------------- the crown
def withy_hood(m, at, r=.95, z=2.0, top=3.4, seed=0):
    """A smoke hood plaited of withies and hung on four cords over a hearth, ragged at its rim and black inside."""
    at = np.asarray(at, float)
    n = 21
    A = np.linspace(0, TAU, n)
    prof = [(r, z), (r*.86, z+.20), (r*.66, z+.46), (r*.47, z+.70), (r*.40, z+.86)]
    for off, c, back in ((0, (.80, .62, .45), False), (-.03, (.22, .19, .17), True)):
        G = np.array([[at+K.out(a)*(q+off)+[0, 0, h] for a in A] for q, h in prof])
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]
        UV = np.stack(np.broadcast_arrays(np.linspace(0, 1.8, n)[None], S.v("cane", .03+.94*np.abs((s/S.tall("cane")+1) % 2-1))[:, None]), -1)
        m.grid(S.mat, G, UV, c, True, back=back)
    for q, h in prof[:-1:1]:
        K.cover_ring(m, at+[0, 0, h], q+.012, .026, None, (.85, .7, .55), "beam0")
    K.cover_ring(m, at+[0, 0, prof[-1][1]], prof[-1][0], .04, None, .9)
    g = np.random.default_rng(seed)
    K.cover_ring(m, at+[0, 0, z-.02], r+.015, .036, None, (.8, .62, .46), "beam1")      # its rim is bound over, thick as a wrist
    for i in range(4):
        a = i*TAU/4+.5
        craft.rope(m, [at+K.out(a)*r*.98+[0, 0, z+.04], at+K.out(a)*r*.55+[0, 0, top]], .014, S, sides=4, tail=False)


def crown_day(m, c, r=.7):
    """What closes an open crown above: the pale day, seen as a disc. A daylight row just under it lights it."""
    at = c.at+[0, 0, c.z_[-1]-.02]
    A = np.linspace(0, TAU, 17)
    m.poly(LIME, [at+K.out(-a)*r*1.3 for a in A[:-1]], [(math.cos(a)*.1, math.sin(a)*.1) for a in A[:-1]], (.95, 1.05, 1.2))


def collar(m, c, r, z, seed=0, h=.55, grass=False):
    """A plaited withy collar in the mouth of a pit, and the grass that hangs over it."""
    n = 25
    A = np.linspace(0, TAU, n)
    for off, back in ((-.05, True), (-.02, False)):
        G = np.array([[c.at+K.out(a)*(r+off)+[0, 0, z+q*h+.02*math.sin(a*6)] for a in A] for q in (0, .5, 1.)])
        m.grid(S.mat, G, np.stack(np.broadcast_arrays(np.linspace(0, TAU*r/2, n)[None], S.v("cane", np.array([.03, .5, .97]))[:, None]), -1), (1.05, .92, .72), True, back=back)
    g = np.random.default_rng(seed)
    y = 0.
    while y < h:                                            # withies woven round it, in and out of the stakes
        r_ = g.uniform(.013, .020)
        B = np.linspace(0, TAU, 37)+g.uniform(0, 1)
        j0 = int(y/.03) % 2
        F.limb(m, [c.at+K.out(b)*(r-.052-.022*math.cos(k*math.pi/2+j0*math.pi))+[0, 0, z+y+.01*math.sin(b*5+y*30)] for k, b in enumerate(B)], r_, W, "beam1", 4, np.array([1.5, 1.25, .92])*g.uniform(.65, 1.1), tip=False)
        y += r_*2.1
    for i in range(18):
        a = i*TAU/18
        F.limb(m, [c.at+K.out(a)*(r-.06)+[0, 0, z-.10], c.at+K.out(a+.04)*(r-.05)+[0, 0, z+h+.05]], .018, W, "beam1", 4, (1., .85, .7))
    for q in (0, 1.):
        K.cover_ring(m, c.at+[0, 0, z+q*h], r-.06, .028, None, 1.)
    if grass:
        for i in range(16):
            a = i*TAU/16+g.normal(0, .1)
            p = c.at+K.out(a)*(r-.09)+[0, 0, z+h]
            s = K.side(a)*.24
            L = g.uniform(.30, .75)
            cliff.card(m, p+s, p-s, np.array([0, 0, -L])-K.out(a)*.12, row="fringe", slide=i*.61, bow=.05, col=(1.35, 1.2, .75), N=-K.out(a)+[0, 0, .7])


def throat(m, c, r, z, seed=0, wide=1.0):
    """The soil a pit was dug through: a dark collar of earth round its mouth, seen from under, uneven, with stones and shells in it, and all the roots of the turf above hanging out."""
    import den_rich as R_
    from den_green import boulder
    g = np.random.default_rng(seed)
    A = np.linspace(0, TAU, 37)
    V = np.linspace(0, 1, 7)
    zt = lambda q: float(np.interp(-(r+wide*q), -c.r_[::1], c.z_)) if False else float(np.interp(r+wide*q, c.r_[::-1][np.r_[True, np.diff(c.r_[::-1]) > 0]], c.z_[::-1][np.r_[True, np.diff(c.r_[::-1]) > 0]]))
    G = np.array([[c.at+c.dir(a)*(r+wide*q*(1+.16*math.sin(a*3+seed)))+[0, 0, zt(q)-.05-.10*math.sin(math.pi*min(1, q*1.1))-(.05 if q < 1 else -.12)] for a in A] for q in V])
    G += F.noise3(G, seed+4, .45, 3)[..., None]*np.array([.03, .03, .075])
    G[:, -1] = G[:, 0]
    k = np.cross(G[2, 1]-G[2, 0], G[3, 0]-G[2, 0])[2] > 0
    m.grid(EARTH, G, np.stack(np.broadcast_arrays((A*r/2.2)[None], (V*wide/2.2)[:, None]), -1), np.array([.95, .82, .72, .66, .58, .48, .34])[:, None, None]*np.array([.34, .41, .50])*(1+.2*F.noise3(G, seed+8, .5, 2))[..., None], True, back=bool(k))
    for i in range(18):
        a, q = g.uniform(0, TAU), g.uniform(.1, .9)
        boulder(m, c.at+c.dir(a)*(r+wide*q)+[0, 0, zt(q)-.10], g.uniform(.04, .11), i+seed*5, .7, np.array([.62, .55, .46])*g.uniform(.6, 1.2), 0.)
    R_.fringe(m, c, r+.10, c.z_[-1]-.02, 34, (.3, 1.15), seed)
    for i in range(5):
        a = (i+g.uniform(.2, .8))*TAU/5
        R_.root_mass(m, c.at+c.dir(a)*(r+wide*.5)+[0, 0, zt(.5)-.06], [0, 0, -1.], .55, seed*9+i, 3, 12)


def bent_door(m, c, i, seed=0, n=4):
    """Driftwood bent round a way through a wall, seen from the room: pale crooked poles that cross over its head, lashed where they meet, wedged at the foot with stones."""
    import den_rich as R_
    g = np.random.default_rng(seed+i)
    a, z, w = c.gates[i][0], c.gates[i][2], c.gates[i][5]
    s = c.gates[i][1]
    h = float(np.max(np.asarray(s)[:, 1]))
    o = -c.dir(a)
    for j in range(n):
        k = 1 if j % 2 else -1
        B = F.arch(w+.12+.09*(j//2)+.06*j, h+.06+.05*j, 21)
        q = B[:15+j % 3] if k > 0 else B[::-1][:15+(j+1) % 3]
        lean = (j-(n-1)/2)*.05
        P = []
        for l, (x, y) in enumerate(q):
            b = a+x/c.R
            r = c.rz(y)-.05-.055*(j % 3)
            P.append(c.at+c.dir(b)*r+[0, 0, z+max(-.10, y)]+c.side(a)*lean*(y/h)+[0, 0, .03*math.sin(l*1.3+j)])
        e = F.unit(np.asarray(P[-1])-P[-2])
        P.append(P[-1]+e*.22+[0, 0, .05])
        R_.log(m, P, np.linspace(.075, .038, len(P)), W, "beam0", seed*3+j+i*9, np.array([1.62, 1.54, 1.40])*g.uniform(.8, 1.05), 7, 3)
    for x in (-.32, .02, .34):
        b = a+x*w/c.R
        R_.lashing(m, c.at+c.dir(b)*(c.rz(h)-.12)+[0, 0, z+h*(1.04-.35*abs(x)**1.6)+.06], c.side(a), .13, 5, .016)
    for k in (-1, 1):
        for j in range(4):
            K.cliff_stone(m, c.at+c.dir(a+k*(w/2+.10+.09*(j % 2))/c.R)*(c.rz(.1)-.10-.11*j)+[0, 0, z-.03], g.uniform(.10, .20), int(g.integers(900)))


def ring_of(c, step, gap=.12, start=0., z=1.):
    """Turns round a chamber's wall every `step` metres that no way through cuts."""
    n = max(3, round(TAU*c.R/step))
    return [a for a in (start+i*TAU/n for i in range(n)) if z > 2.6 or clear(c, a, gap)]


def jar_mouths(m, c, turns, z=.6, r=.17, seed=0, out=.20):
    """Store jars bedded in a wall, seen from the shoulder: open, stopped with clay, or broken. Light enough for whole rings of them."""
    g = np.random.default_rng(seed)
    n = 16
    A = np.linspace(0, TAU, n)
    for i, a in enumerate(turns):
        k = r*g.uniform(.86, 1.14)
        zz = z+g.normal(0, .025)
        o, s = -c.dir(a), c.side(a)
        u = F.unit(np.array([0, 0, 1.])*math.cos(.16)+o*math.sin(.16)*0)
        p = c.at+c.dir(a)*c.rz(zz)+[0, 0, zz]
        o = F.unit(o+[0, 0, g.uniform(.0, .22)])
        kind = int(g.choice(3, p=(.55, .27, .18)))
        ware = .25*0
        v = lambda t: 1-(.01+.24*t)
        prof = [(-.12, .98, .50), (.02, 1.02, .80), (.24*out, 1.10, .95), (.46*out, 1.07, 1.), (.64*out, .90, 1.02), (.77*out, .66, .96), (.84*out, .52, .72), (.92*out, .53, .95), (.97*out, .70, 1.12), (1.02*out, .73, 1.15), (1.03*out, .60, .9), (.86*out, .44, .32), (.45*out, .42, .12), (.40*out, .01, .08)]
        if kind == 2:                                       # its neck is gone
            prof = [(-.12, .98, .50), (.02, 1.02, .80), (.24*out, 1.10, .95), (.46*out, 1.06, 1.), (.58*out, .95, 1.02), (.56*out, .87, .55), (.40*out, .92, .26), (.20*out, .88, .14), (.10*out, .01, .10)]
        j = g.uniform(-.06, .06, n)*(kind == 2)
        j[-1] = j[0]
        G = np.array([[p+o*(d+(j[b]*1.6 if 2 < q < 6 else 0))+(s*math.cos(t)+u*math.sin(t))*k*f for b, t in enumerate(A)] for q, (d, f, _) in enumerate(prof)])
        w = .5*(i % 2)
        UV = np.stack(np.broadcast_arrays(np.linspace(0, .6, n)[None]+.3*i % 1, np.array([v(.12+.80*q/len(prof)) for q in range(len(prof))])[:, None]-.25*(i % 2)), -1)
        back = np.cross(G[2, 1]-G[2, 0], G[3, 0]-G[2, 0]) @ (G[2, 0]-p) < 0
        m.grid("LmGoods", G, UV, np.array([q[2] for q in prof])[:, None, None]*np.ones(G.shape)*g.uniform(.8, 1.05), True, back=bool(back))
        T_ = np.linspace(0, TAU, 10)                        # shell and clay packed up round its shoulder
        F.limb(m, [p+o*(.015+.02*math.sin(t*4+i))+(s*math.cos(t)+u*math.sin(t))*k*(1.06+.05*math.sin(t*5+i*2)) for t in T_], np.full(10, .046)*(1+.3*np.sin(T_*3+i)), CLAY[c.look.back] if c.look.back in CLAY else CLAY[EARTH], "all", 4, .92, tip=False, up=(0, 0, 1))
        if kind == 1:
            e = p+o*out*1.0
            m.poly(EARTH, [e+(s*math.cos(t)+u*math.sin(t))*k*.60 for t in (A[:-1] if np.cross(s, u) @ o > 0 else A[:-1][::-1])], None, (1.05, .95, .82))


def boughs(m, run, t, seed=0, n=3, r=.06):
    """Driftwood set round the mouth of a cut: crooked boughs that follow its arch, lapped and wedged."""
    g = np.random.default_rng(seed)
    p, a, w, h = run.at(t)
    s, o = K.side(a), K.out(a)
    for i in range(n):
        B = F.arch(2*w-.10+.05*i, h-.06+.03*i, 13)
        q = B[:9] if i % 2 == 0 else B[4:]
        P = [p+s*x+o*((i-1)*.09+g.normal(0, .025))+[0, 0, max(-.1, z)]+s*g.normal(0, .02) for x, z in q]
        F.limb(m, P, np.linspace(r*1.2, r*.7, len(P)) if i % 2 == 0 else np.linspace(r*.7, r*1.2, len(P)), W, "beam0", 6, (1.55, 1.5, 1.38), tip=True)


# ---------------------------------------------------------------- mould, stone
def hoop(m, c, t=.10, stock=None, col=.8, seed=0):
    """A withy hoop bedded in the wall where a chamber closes to its crown: it carries the roots, and hides where the wall's picture turns."""
    v = c.turn_v()
    P = [c.f(np.array(a*c.R), np.array(v))-c.dir(a)*t*.35+[0, 0, .03*math.sin(a*3+seed)] for a in np.linspace(0, TAU, 37)]
    P[-1] = P[0]
    F.limb(m, P, np.full(37, t), stock or W, "beam1", 7, col, tip=False)


def mould_line(m, c, P, wide=.028, off=.022):
    """A line cut in a chamber's wall where the mould has taken: P, points (metres along the wall from the turn 0, height)."""
    P = np.asarray(P, float)
    d = np.gradient(P, axis=0)
    d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    q = np.stack([-d[:, 1], d[:, 0]], -1)
    G = []
    for e in (-1, -.5, 0, .5, 1):
        u = P+q*wide*e*(1+.35*np.sin(np.arange(len(P))*1.7+wide*90))[:, None]
        X = c.f(u[:, 0], np.interp(u[:, 1], c.z_, c.v_))
        n = F.unit(np.stack([c.at[0]-X[:, 0], c.at[1]-X[:, 1], .3*(c.at[2]+c.H*.4-X[:, 2])], -1))
        G.append(X+n*off*(1-.95*e*e))
    G = np.array(G)
    s = np.arange(len(P))
    UV = np.stack(np.broadcast_arrays((.5+.02*np.sin(s*.9))[None], np.array([.485, .492, .5, .508, .515])[:, None]), -1)
    back = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (c.at+[0, 0, 1.5]-G[0, 0]) < 0
    m.grid(SHINE, G, UV, 1., True, back=bool(back))


COAST = [(0, 640), (60, 560), (40, 470), (120, 420), (170, 330), (140, 250), (230, 190), (330, 210), (370, 130), (470, 90), (560, 120), (640, 60)]
RIVERS = [[(330, 210), (350, 300), (320, 390), (380, 470), (360, 560)], [(170, 330), (250, 360), (300, 340)], [(470, 90), (480, 200), (540, 280), (530, 400), (600, 480)], [(120, 420), (190, 470), (200, 560), (260, 610)]]
DENS = [(120, 330), (210, 480), (320, 340), (430, 240), (470, 430), (330, 590), (580, 330), (540, 560)]


def wall_line(m, c, P, r, stock, row, col, off=.004, sides=4):
    """A thin round line that lies on a chamber's wall. P as in mould_line."""
    P = np.asarray(P, float)
    X = c.f(P[:, 0], np.interp(P[:, 1], c.z_, c.v_))
    n = F.unit(np.stack([c.at[0]-X[:, 0], c.at[1]-X[:, 1], .3*(c.at[2]+c.H*.4-X[:, 2])], -1))
    F.limb(m, X+n*off, r, stock, row, sides, col, tip=False)


def coast(m, c, a, z=.85, w=4.2, h=2.0):
    """The clans' map on a wall: a field of clay smoothed for it with a rubbed rim, hills, marsh and waves scratched in, and the coast, its rivers and a ring for each den, where the mould has taken in the cuts and shines."""
    from den_paint import bez
    g = np.random.default_rng(11)
    put = lambda P: np.stack([c.R*a-w/2+w*(1-np.asarray(P, float)[:, 0]/660), z+h*(1-np.asarray(P, float)[:, 1]/680)], -1)
    line = lambda P, k=0: put(bez(P, 7)[:(len(P)-1)*7+1])
    E = CLAY[EARTH]
    # the smoothed field, proud of the wall, its edge a hand's rubbing
    A = np.linspace(0, TAU, 41)
    q = lambda k: np.stack([c.R*a+np.sign(np.cos(A))*np.abs(np.cos(A))**.6*w*.56*k*(1+.03*np.sin(A*5)), z+h*.5+np.sign(np.sin(A))*np.abs(np.sin(A))**.6*h*.58*k*(1+.03*np.sin(A*4+1))], -1)
    rows = []
    for k, off in ((1.05, -.02), (1.0, .030), (.95, .022), (.70, .012), (.40, .012), (.01, .012)):
        P = q(k)
        X = c.f(P[:, 0], np.interp(P[:, 1], c.z_, c.v_))
        n = F.unit(np.stack([c.at[0]-X[:, 0], c.at[1]-X[:, 1], .3*(c.at[2]+c.H*.4-X[:, 2])], -1))
        rows.append(X+n*off)
    G = np.array(rows)
    mid = c.at+[0, 0, 1.5]
    b_ = np.cross(G[2, 6]-G[2, 5], G[3, 5]-G[2, 5]) @ (mid-G[2, 5]) < 0
    m.grid(EARTH, G, np.stack([np.array([q(k)[:, 0] for k in (1.05, 1., .95, .7, .4, .01)])/3., np.array([q(k)[:, 1] for k in (1.05, 1., .95, .7, .4, .01)])/3.], -1), np.array([.6, 1.35, 1.12, 1.05, 1.05, 1.05])[:, None, None]*np.array([.82, .80, .72])*np.ones(G.shape), True, back=bool(b_))
    dark, pale = np.array([.16, .15, .13]), np.array([1.5, 1.4, 1.2])
    def scratch(P, r=.016):                                  # a furrow and the crumb it threw up
        P = np.asarray(P, float)
        wall_line(m, c, P, r, E, "all", dark, .012)
        wall_line(m, c, P+[.0, -.024], r*.8, E, "all", pale, .014)
    land = [(210, 300), (260, 250), (300, 270), (390, 200), (420, 180), (440, 330), (370, 360), (250, 430), (290, 510), (400, 520), (420, 580), (520, 470), (560, 420), (580, 240), (600, 160), (520, 150), (160, 520), (160, 600), (470, 640), (620, 560), (480, 540), (230, 330), (350, 240), (610, 380)]
    for i, (x, y) in enumerate(land):                       # hills of two strokes with a shadow stroke, and between them reeds in threes
        s = g.uniform(12, 20)
        if i % 3 != 2:
            scratch(put([(x-s, y+s*.6), (x-s*.4, y-s*.3), (x, y-s*.8), (x+s*.5, y-s*.2), (x+s, y+s*.6)]))
            scratch(put([(x+s*.05, y-s*.6), (x+s*.35, y+s*.1), (x+s*.45, y+s*.6)]), .006)
        else:
            for d in (-9, 0, 9):
                scratch(put([(x+d*.4, y+12), (x+d*.8, y), (x+d*1.5, y-12)]), .006)
    for i in range(9):                                      # the sea, in waves
        x, y = 20+i*62, 60+22*(i % 3)+(150 if i < 2 else 0)
        if i < 7:
            scratch(put([(x+k*9, y+5*math.sin(k*1.6)) for k in range(6)]), .006)
    C_ = bez(COAST, 7)[:(len(COAST)-1)*7+1]
    C_ = C_+np.stack([7*np.sin(np.arange(len(C_))*1.9), 7*np.cos(np.arange(len(C_))*2.3)], -1)
    mould_line(m, c, put(C_), .030, .034)
    mould_line(m, c, put(C_+[16, 18]), .010, .024)
    for R in RIVERS:
        q_ = bez(R, 7)[:(len(R)-1)*7+1]
        q_ = q_+np.stack([5*np.sin(np.arange(len(q_))*1.3), 4*np.cos(np.arange(len(q_))*1.7)], -1)
        mould_line(m, c, put(q_), .017, .028)
        for i in range(5, len(q_)-3, 5):                    # brooks into it
            e = (-1)**i
            d = q_[i+1]-q_[i]
            n = np.array([-d[1], d[0]])/max(1, np.hypot(*d))*e
            mould_line(m, c, put([q_[i], q_[i]+n*14-d*.4, q_[i]+n*30-d*1.3, q_[i]+n*40-d*2.4]), .008, .024)
    for i, (x, y) in enumerate(DENS):
        for r, t in ((22, .013), (7, .016)):
            mould_line(m, c, put([(x+r*math.cos(b), y+r*math.sin(b)) for b in np.linspace(0, TAU, 15)]), t, .030)
        for k in range(5):
            b = -.9-k*.35
            scratch(put([(x+27*math.cos(b), y+27*math.sin(b)), (x+36*math.cos(b), y+36*math.sin(b))]), .006)


def fur(m, c, a, z, size=.5, seed=0):
    """Mould that has body: soft cushions of it one on another, brightest on their crowns, and threads that feel their way out over the clay from under them."""
    import den_rich as R_
    g = np.random.default_rng(seed+71)
    mid = c.at+[0, 0, c.H*.4]
    for i in range(int(9*size/.5)):
        r = size*g.uniform(.14, .36)*(1 if i else 1.4)
        q, d = g.uniform(0, TAU), size*.62*math.sqrt(g.random())*(i > 0)
        u, zz = (a % TAU)*c.R+d*math.cos(q), z+d*math.sin(q)
        if zz < .6 or zz > c.H*1.1 or not (clear(c, u/c.R, r) or zz > 2.9) or any(abs(math.remainder(u/c.R-k[0], TAU))*c.R < np.ptp(k[2][:, 0])/2+r and k[1]-r < zz < k[1]+.7+r for k in c.niches):
            continue
        p = c.f(np.array(u), np.array(float(np.interp(zz, c.z_, c.v_))))
        n = F.unit(mid-p)
        s = F.unit(np.cross([0, 0, 1.], n))
        t = np.cross(n, s)
        B, K_ = np.linspace(0, TAU, 15), np.array([1., .86, .60, .30, .02])
        G = np.array([[p+(s*math.cos(b)+t*math.sin(b))*r*k*(1+.16*math.sin(b*3+i)+.10*math.sin(b*7+i*2))+n*(r*.22*math.sqrt(max(0, 1-k*k))-.012+(.010*math.sin(b*9+i*3)*(k > .3)*(k < 1))) for b in B] for k in K_])
        G[:, -1] = G[:, 0]
        back = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0]) @ n < 0
        x_, y_ = ((.584, .955), (.148, .141), (.707, .016), (.561, .82), (.236, .01))[(i+seed) % 5]      # where the sheet's own mould is thickest
        m.grid(MOULD, G, np.stack([x_+min(.10, r/3)*np.outer(K_, np.cos(B+i)), y_+min(.10, r/3)*np.outer(K_, np.sin(B+i))], -1), np.array([.45, .75, 1., 1.15, 1.2])[:, None, None]*np.array([.80, 1., .94])*(1+.25*np.sin(np.arange(15)*2.4+i))[None, :, None]*np.ones(G.shape), True, back=bool(back))
    R_.spread(m, c, a, z+size*.2, size*1.15, seed*7+1, 7, (GLOW_, "all"), (.62, .95, .82), .42)
    R_.spread(m, c, a+.10, z-size*.1, size*.9, seed*7+2, 5, (GLOW_, "all"), (.55, .9, .78), .34)


def pool_bank(m, c, gaps=(), high=.60, wide=.55, seed=0, col=(.52, .47, .41)):
    """The earth left as a kerb round a flooded hall, a pace wide where it has not slumped: things were set down on it. gaps: turns that stay open besides the ways through. Solid, and stood on."""
    A, run, runs = np.linspace(0, TAU, 73), [], []
    ok = lambda b: clear(c, b, .20) and all(abs(math.remainder(b-q, TAU))*c.R > .56 for q in gaps)
    first = next((i for i, b in enumerate(A) if not ok(b)), 0)
    for i in range(first, first+73):
        b = A[0]+i*TAU/72
        if ok(b):
            run.append(b)
        elif len(run) > 2:
            runs.append(run)
            run = []
        else:
            run = []
    len(run) > 2 and runs.append(run)
    for n_, B in enumerate(runs):
        G = []
        for i, b in enumerate(B):
            e = min(1., .30+.40*min(i, len(B)-1-i))
            o, r = c.dir(b), c.rz(.3)
            t = float(F.noise3((c.at+o*r)[None], seed+3, 1.0, 2)[0])
            w_, h_ = wide*(1+.45*t)*(.6+.4*e), high*(1+.10*t)*e
            G.append([c.at+o*q+[0, 0, y] for q, y in ((r+.10, h_+.04), (r-w_*.5, h_+.01), (r-w_*.86, h_-.02), (r-w_, h_-.10), (r-w_-.05, h_*.45), (r-w_-.16, .02), (r-w_-.30, -.06))])
        G = np.array(G)
        G[:, 1:] += F.noise3(G[:, 1:], seed+9, .34, 3)[..., None]*np.array([.045, .045, .035])
        f = np.cross(G[1, 2]-G[1, 1], G[2, 1]-G[1, 1])[2] < 0
        run_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 2], axis=0), axis=1))]
        m.grid(EARTH, G, np.stack(np.broadcast_arrays((run_/2.2+.3*n_)[:, None], np.array([0, .16, .28, .33, .5, .7, .78])[None]), -1), np.array([.62, .92, 1.10, 1.02, .66, .5, .4])[None, :, None]*np.array(col)*np.ones(G.shape), True, back=bool(f))
        for i in range(0, len(B)-1, 3):
            j = min(i+3, len(B)-1)
            b, w_ = (B[i]+B[j])/2, (B[j]-B[i])*c.R
            m.solid(c.at+c.dir(b)*(c.rz(.3)-wide*.45)+[0, 0, high*.5-.03], (wide*.95, w_, high-.04), b)
        import den_rich as R_
        g = np.random.default_rng(seed+n_)
        for i in range(1, len(B)-1, 2):                     # what lies along it: stones pressed in its foot, twigs, crumbs
            from den_green import boulder
            b = B[i]+g.uniform(-.05, .05)
            boulder(m, c.at+c.dir(b)*(c.rz(.3)-wide*1.12)+[0, 0, g.uniform(.05, .30)], g.uniform(.07, .17), i+seed*7, .75, np.array([.66, .60, .50])*g.uniform(.7, 1.1), .25)
            R_.scatter(m, c.at+c.dir(b)*(c.rz(.3)-wide*.5)+[0, 0, high*1.02], .24, 4, i+seed, "twig")
    return runs


GLOW_ = craft.Stock(SHINE, dict(all=(.47, .53)), 30., "dirt")


def brackets(m, c, a, z, size=.20, n=4, seed=0, grow=None):
    """A stair of glowing shelves grown out of a chamber's wall at the turn a: harvested, so each stair is a piece of its own (items.json)."""
    if (clear(c, a, .3) or z > 2.9) and not any(abs(math.remainder(a-q[0], TAU))*c.R < np.ptp(q[2][:, 0])/2+.45 and q[1]-.5 < z < q[1]+1.2 for q in c.niches):
        p = c.f(np.array((a % TAU)*c.R), np.array(float(np.interp(z, c.z_, c.v_))))      # on the wall as it really is
        hang(m, f"MouldShelf{seed % 2}", p-c.dir(a)*.05, a+math.pi)


def shelves(m, size=.22, n=5, seed=0):
    """The shelves themselves, one over another, thick, round-lipped, brightest at the growing edge. The wall is at x 0; they look along +x."""
    g = np.random.default_rng(seed)
    o, t = np.array([1., 0, 0]), np.array([0, 1., 0])
    for i in range(n):
        s = size*g.uniform(.55, 1.25)
        p = np.array([-.03, g.normal(0, .09), (i-(n-1)/2)*size*.66+g.normal(0, .02)])
        B = np.linspace(-math.pi/2, math.pi/2, 10)
        f = lambda k, h: [p+(o*math.cos(b)*.85+t*math.sin(b))*s*k*(1+.07*math.sin(b*5+i))+[0, 0, h] for b in B]
        G = np.array([f(.02, .30*s), f(.45, .24*s), f(.82, .10*s), f(1., -.03*s), f(.93, -.13*s), f(.62, -.24*s), f(.05, -.46*s)])
        body = lambda q, e: [((q*.5*math.cos(b)+e)*s, (q*.5*math.sin(b)+i*.37)*s) for b in B]
        k = np.cross(G[1, 3]-G[0, 3], G[1, 4]-G[1, 3])[2]
        flesh = np.array([.60, .86, .74])
        m.grid("LmBone", G[:4], [body(q, .1) for q in (.1, .45, .8, 1.)], np.array([.45, .75, 1., 1.])[:, None, None]*np.ones(G[:4].shape)*flesh, True, back=k > 0)
        m.grid(SHINE, G[3:5], [[(.5+.028*q*math.cos(b), .5+.028*q*math.sin(b)) for b in B] for q in (1., .9)], 1., True, back=k > 0)      # only the growing lip is light
        m.grid("LmBone", G[4:], [body(q, .6) for q in (.95, .7, .3)], np.array([.9, .55, .25])[:, None, None]*np.ones(G[4:].shape)*flesh, True, back=k > 0)


def carved_band(m, c, z=1.75, h=.52, a0=None, a1=None, half=0, proud=.05, col=1., outside=False, plain=False):
    """plain: uncut stone, for a course that takes foxes in relief. A course of carved stone round a stone chamber at the height z, standing a little proud, stopped at each way through. outside: on a dome's outer face. half 0: the foxes; 1: the ring of tails."""
    n = max(24, round(TAU*c.R/.45))
    A = np.linspace(0, TAU, n+1) if a0 is None else np.linspace(a0, a1, max(3, round((a1-a0)*c.R/.45))+1)
    k = max(1, round((A[-1]-A[0])*c.R/2.))/(A[-1]-A[0])
    v0, v1 = (.5, 1.) if half == 0 else (0., .5)
    run = []
    for a in [*A, None]:
        if a is not None and not (clear(c, a, .32) or z > 2.7):
            a = None
        if a is None:
            if len(run) > 1:
                sec = ((-.02, 0, v0+.004), (proud, .02, v0+.01), (proud, h-.02, v1-.01), (-.02, h, v1-.004))
                G = np.array([[c.at+c.dir(b)*(c.rz(z+q)-(-o if outside else o))+[0, 0, z+q] for q in [q]][0] for b in run for o, q, _ in sec]).reshape(len(run), 4, 3)
                UV = np.array([[((b if outside else -b)*k, v) for _, _, v in sec] for b in run])
                m.grid(STONE if plain else CARVE, G, UV*[1., .28] if plain else UV, np.array([.7, .74, .74, .8] if plain else [.7, 1., 1., .8])[None, :, None]*np.ones(G.shape)*col, True, back=bool(np.cross(G[1, 1]-G[0, 1], G[0, 2]-G[0, 1]) @ (c.at-G[0, 1]+[0, 0, z])*(-1 if outside else 1) > 0))
            run = []
        else:
            run.append(a)


def cornice(m, c, z, t=.07, a0=0., a1=TAU, outside=False, col=.95):
    """A roll of cut stone round a dome, over or under a carved band: joints every pace."""
    n = max(8, round((a1-a0)*c.R/.55))
    for i in range(n):
        A = np.linspace(a0+(a1-a0)*(i+.02)/n, a0+(a1-a0)*(i+.98)/n, 4)
        if not all(clear(c, a, .12) or z > 2.9 for a in A):
            continue
        F.limb(m, [c.at+c.dir(a)*(c.rz(z)+(t*.2 if outside else -t*.2))+[0, 0, z] for a in A], t*(1+.07*math.sin(i*7.3)), CLAY[STONE], "all", 7, col*(.86+.16*math.sin(i*3.7)), up=(0, 0, 1))


def notched_log(m, a, b, r=.13, seed=0):
    """A ladder that is one trunk with steps cut in it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b-a
    n = round(np.linalg.norm(d)/.30)
    P, R = [a], [r*1.15]
    for i in range(1, n):
        t = i/n
        P += [a+d*(t-.10/n), a+d*(t+.02/n)]
        R += [r*.80, r*(1.06-.2*t)]
    P.append(b)
    R.append(r*.85)
    F.limb(m, P, R, W, "beam0", 8, np.tile((1.05, .95, .82), (len(P), 1))*np.resize([1.05, .85], len(P))[:, None])
