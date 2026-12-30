"""What grows on and round a den, and what holds its banks: swards of grass and fern where feet do not go, lily pads, plaited fences, dry stone banks with moss, fallen boughs. Metres; each call adds to a Mesh.

The game grows its own grass on open land. These are for where it does not: at the foot of what is built, along a path's edge, on a bank, on a dome.
"""
import math

import numpy as np

import den_fit as K
import den_form as F
from den_stock import LEAF, ROCK, S, W, craft
from lite import cliff, cover

TAU = math.tau
SHADE, SUN = np.array((.82, .92, .62)), np.array((1.35, 1.25, .78))
BED = dict(grass=(("tuft",)*5, (.18, .46)), dune=(("tuft",)*3, (.45, 1.0)), fern=(("fern", "fern", "tuft", "fern2", "fern"), (.26, .58)), low=(("moss", "weed", "tuft", "moss"), (.12, .26)), mixed=(("tuft", "tuft", "fern", "tuft", "fern2", "moss"), (.16, .46)))


def leaf(m, a, b, down, cell, N, col):
    """A cell of the turf's sheet as a card with a face to each side, both of one outline: a single sheet is lit from below where its back is seen."""
    from sheets.cliff import CELL, ROWS
    p, q = ROWS["cells"]
    i = CELL.index(cell)
    u0, u1, v0, v1 = (i+.02)/8, (i+.98)/8, 1-(p+(q-p)*.01), 1-(p+(q-p)*.99)
    n = np.broadcast_to(np.asarray(N, float), (4, 3))
    o = np.cross(b-a, down)
    o = o/max(np.linalg.norm(o), 1e-9)*.003
    m.quad("cover", a-o, a+down-o, b+down-o, b-o, [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], col, n)
    m.quad("cover", a+o, b+o, b+down+o, a+down+o, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], col, n)


def sward(m, P, seed=0, kind="mixed", tall=None, N=None, wind=.10):
    """A tuft at each of the points P, crossed cards of the turf's own sheet, sunk a finger. kind: a word of BED."""
    cells, size = BED[kind]
    lo, hi = tall or size
    g = np.random.default_rng(seed)
    for i, p in enumerate(np.asarray(P, float)):
        h = lo+(hi-lo)*g.random()**1.6
        up = np.array([wind*g.normal(1, .5), wind*g.normal(0, .5), 1.])
        up = F.unit(up if N is None else up+.6*np.asarray(N[i]))
        c = cells[int(g.integers(len(cells)))]
        wide = h*(1.05 if c == "tuft" else .80 if c != "moss" else 1.5)
        col = SHADE+(SUN-SHADE)*g.random()
        a = g.uniform(0, math.pi)
        for q in (a, a+1.05, a+2.1)[:3 if h > .55 else 2]:
            d = K.out(q)*wide*.62
            t = np.asarray(p)-[0, 0, .04]
            k = np.clip(col*g.uniform(.8, 1.12), 0, 1.35)
            leaf(m, t+up*h-d, t+up*h+d, -up*h*1.05, c, up, k)


def sod(m, lift, box, keep, step=.8, up=.03, seed=0, mat=None, col=1.):
    """A skin of turf over the ground wherever keep(x, y) says that grass grows, so that a sward never stands on bare soil. mat: another sheet than turf, for a beach or a trodden yard."""
    x0, y0, x1, y1 = box
    X, Y = np.arange(x0, x1+1e-6, step), np.arange(y0, y1+1e-6, step)
    gx, gy = np.meshgrid(X, Y)
    Z = lift(gx, gy)+up
    e = .4
    N = np.stack([-(lift(gx+e, gy)-lift(gx-e, gy))/(2*e), -(lift(gx, gy+e)-lift(gx, gy-e))/(2*e), np.ones(Z.shape)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    P = np.stack([gx, gy, Z], -1)
    ok = np.array([[bool(keep(a, b)) for a in X] for b in Y])
    pad = np.pad(ok, 1, mode="edge")
    near = sum(pad[1+a:pad.shape[0]-1+a, 1+b:pad.shape[1]-1+b] for a in (-1, 0, 1) for b in (-1, 0, 1))/9.      # how much of the round is grass: at its edge the skin sinks through the ground, so that the ground's own lumps draw the line
    P[..., :2] += np.where((near < .99)[..., None], np.random.default_rng(seed+77).uniform(-.30, .30, P[..., :2].shape)*step, 0)
    P[..., 2] = lift(P[..., 0], P[..., 1])+up*np.clip(near*2.2-1.2, -1.6, 1)+np.where(near < .99, .05*F.noise3(P, seed+5, .9, 2), 0)-np.where(ok, 0, .10)
    q = np.arange(Z.size).reshape(Z.shape)
    t = np.concatenate([np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:]], -1).reshape(-1, 3), np.stack([q[:-1, :-1], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 3)])
    t = t[ok.reshape(-1)[t].any(1)]
    p, n = P.reshape(-1, 3)[t], N.reshape(-1, 3)[t]
    if mat:
        m.tris(mat, p, p[..., :2]/4, np.clip(np.asarray(col, float)*(1+.10*F.noise3(p, seed+8, 1.4, 2))[..., None], 0, 1.3), n)
        return
    k = np.clip(.5+.5*F.noise3(p, seed+4, 3.1, 3), 0, 1)[..., None]*.7
    cliff.lay(m, "turf", p, p[..., 0]*.9, p[..., 1]*.9, np.clip(((1., 1., .92)*(1-k)+np.array((1.25, 1.05, .72))*k)*1.35*(1+.14*F.noise3(p, seed+8, .9, 2))[..., None], 0, 1.6), n)


def strew(lift, box, n, seed=0, keep=None, clump=2.2, floor=.15):
    """n points in (x0, y0, x1, y1) that stand together as plants do. lift(x, y): the ground. keep(x, y): true where it may grow."""
    g = np.random.default_rng(seed)
    x0, y0, x1, y1 = box
    x, y = g.uniform(x0, x1, n*6), g.uniform(y0, y1, n*6)
    q = F.noise3(np.stack([x, y, 0*x], -1), seed+3, clump, 2)
    ok = g.random(n*6) < np.clip(floor+.75*q+.25, .04, 1)
    if keep is not None:
        ok &= np.array([bool(keep(a, b)) for a, b in zip(x, y)])
    x, y = x[ok][:n], y[ok][:n]
    return np.column_stack([x, y, lift(x, y)])


def along(line, n, wide, lift, seed=0, both=True, inner=.0):
    """n points beside a line, thick at its edge and thinning out over `wide` metres; inner: how far from the line they begin."""
    g = np.random.default_rng(seed)
    L = np.asarray(line, float)[:, :2]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    t = g.uniform(0, s[-1], n)
    p = np.column_stack([np.interp(t, s, L[:, 0]), np.interp(t, s, L[:, 1])])
    e = np.column_stack([np.interp(t+.05, s, L[:, 0]), np.interp(t+.05, s, L[:, 1])])-np.column_stack([np.interp(t-.05, s, L[:, 0]), np.interp(t-.05, s, L[:, 1])])
    e /= np.maximum(np.hypot(*e.T), 1e-6)[:, None]
    k = (inner+wide*g.random(n)**1.8)*(np.where(g.random(n) < .5, 1, -1) if both else 1)
    p = p+np.column_stack([-e[:, 1], e[:, 0]])*k[:, None]
    return np.column_stack([p, lift(p[:, 0], p[:, 1])])


def pads(m, at, r, n=16, z=0., seed=0, size=(.14, .34)):
    """Lily pads on still water, each with its notch, one here and there tipped up."""
    g = np.random.default_rng(seed)
    done = []
    for i in range(n*8):
        if len(done) >= n:
            break
        p = np.asarray(at, float)[:2]+K.out(g.uniform(0, TAU))[:2]*r*g.random()**.7
        q = g.uniform(*size)
        if any(math.dist(p, o) < (q+k)*.86 for o, k in done):
            continue
        done.append((p, q))
        a = g.uniform(0, TAU)
        A = a+np.linspace(.16, TAU-.16, 11)
        k = int(g.integers(4))
        G = np.array([[[p[0]+q*u*math.cos(b), p[1]+q*u*math.sin(b), z+.012+.02*u*max(0, math.sin(b*2+i))*(i % 3 == 0)+.004*(i % 4)] for b in A] for u in (.05, 1.)])
        m.grid(LEAF, G, [[((k+.5+.36*u*math.cos(b))/4, .5+.34*u*math.sin(b)) for b in A] for u in (.05, 1.)], np.array((.42, .92, .44))*g.uniform(.8, 1.2), True, back=bool(np.cross(G[1, 1]-G[0, 1], G[0, 2]-G[0, 1])[2] < 0))


def fence(m, line, h=.85, lift=None, seed=0, stakes=1.1, lean=0.):
    """A low plaited fence on stakes along a line, that follows the ground and sags where it is old."""
    P = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
    n = max(1, round(s[-1]/stakes))
    g = np.random.default_rng(seed)
    X = [np.array([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]) for t in np.linspace(0, s[-1], n+1)]
    Z = [float(lift(*x)) if lift else 0. for x in X]
    for i, (x, z) in enumerate(zip(X, Z)):
        F.limb(m, [(*x, z-.3), (x[0]+g.normal(0, .03), x[1]+g.normal(0, .03), z+h*g.uniform(1.05, 1.28))], [.052, .040], W, "beam0", 6, .95)
    for i, (a, b) in enumerate(zip(X, X[1:])):
        z = min(Z[i], Z[i+1])
        k = 3                                               # withies as thick as a thumb, each behind one stake and before the next, some of them broken off, brushwood packed low
        L = np.array([a+(b-a)*t for t in np.linspace(0, 1, 2*k+1)])
        G = np.interp(np.linspace(0, 1, 2*k+1), [0, 1], [Z[i], Z[i+1]])
        w = np.array([-(b-a)[1], (b-a)[0]])/max(.01, np.hypot(*(b-a)))
        for j in range(1, k):
            q = L[2*j]
            F.limb(m, [(*q, G[2*j]-.15), (*(q+w*g.normal(0, .02)), G[2*j]+h*g.uniform(.95, 1.22))], [.024, .015], W, "beam1", 5, np.array([1., .88, .72])*g.uniform(.7, 1.))
        y, top = .02, h*g.uniform(.84, .98)
        while y < top:
            r = g.uniform(.016, .026)
            e = slice(0, None) if g.random() > .22 else (slice(0, int(g.integers(3, 6))) if g.random() < .5 else slice(int(g.integers(1, 4)), None))
            P = np.array([[*(q+w*.030*math.cos(math.pi*n/2+(int(y/.034) % 2)*math.pi)), z_+y+.012*math.sin(n*1.3+y*40)] for n, (q, z_) in enumerate(zip(L, G))])[e]
            F.limb(m, P, r*np.linspace(1.1, .75, len(P)), W, "beam1", 3, np.array([.98, .82, .64])*g.uniform(.55, 1.1), tip=False)
            y += r*1.95
        c = (a+b)/2
        d = b-a
        m.solid((*c, z+h/2), (float(np.hypot(*d))+.05, .10, h), math.atan2(d[1], d[0]))


def boulder(m, at, r, seed=0, squash=.68, col=(.74, .74, .68), moss=.5):
    """A rounded river stone of a hand's breadth to a man's: a lumpy ball, mossed on its top."""
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    n, k = (9, 6) if r < .35 else (12, 7)
    A, B = np.linspace(0, TAU, n+1), np.linspace(-math.pi/2, math.pi/2, k)
    ax = g.uniform(.78, 1.2, 3)*[1, 1, squash]
    D = np.array([[(math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)) for a in A] for b in B])
    q = 1+.16*F.noise3(D*2.+seed*1.7, seed % 50, 1.6, 2)
    q[:, -1] = q[:, 0]
    D = np.sign(D)*np.abs(D)**.82
    G = at+D*q[..., None]*ax*r
    top = np.clip(D[..., 2:]*1.2-.15, 0, 1)*moss
    C = np.array(col)*(.62+.38*np.clip(D[..., 2:]+.7, 0, 1))*(1-top)+np.array((.55, .78, .34))*top*.9
    m.grid(ROCK, G, np.stack(np.broadcast_arrays(A[None]*r*.42+seed*.13 % 1, B[:, None]*r*.42+seed*.29 % 1), -1), C*g.uniform(.85, 1.1), True)


def stone_bank(m, line, h=.8, lift=None, seed=0, r=(.20, .42), into=(0, 0)):
    """A dry bank of river stones laid by hand, two or three courses, packed with earth and small stones, leaning into the earth behind. into: the way the earth lies."""
    g = np.random.default_rng(seed)
    P = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
    z0, course = 0., 0
    while z0 < h:
        t = g.uniform(0, .2)
        big = r[1]-(r[1]-r[0])*min(1, z0/h)
        while t < s[-1]:
            q = big*g.uniform(.50, 1.18)
            if z0 > h*.5 and g.random() < .20:      # one that has rolled away
                t += q*1.2
                continue
            x, y = np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])
            z = (float(lift(x, y)) if lift else 0.)+z0+q*.30
            boulder(m, (x+into[0]*z0*.45, y+into[1]*z0*.45, z), q, int(g.integers(9999)), .74, moss=.35+.4*(z0 > h*.4))
            t += q*1.45
        z0 += big*.92
        course += 1
    k = int(np.ceil(s[-1]/.5))+1                            # the packing between and behind them
    S_ = np.linspace(0, s[-1], k)
    L_ = np.column_stack([np.interp(S_, s, P[:, 0]), np.interp(S_, s, P[:, 1])])
    G = np.array([[(x+into[0]*(.10+t*h*.5), y+into[1]*(.10+t*h*.5), (float(lift(x, y)) if lift else 0.)-.1+t*(h+.12)) for x, y in L_] for t in (0., .4, .8, 1.)]+[[(x+into[0]*(.6+h*.5), y+into[1]*(.6+h*.5), (float(lift(x, y)) if lift else 0.)+h-.12) for x, y in L_]])
    G += F.noise3(G, seed, .5, 2)[..., None]*.05
    d_ = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ np.array([-into[0], -into[1], .3])
    m.grid("LmEarth", G, np.stack(np.broadcast_arrays(S_[None]/2., np.array([0, .25, .5, .62, .95])[:, None]), -1), np.array([.45, .6, .7, .8, .9])[:, None, None]*np.array([1., .95, .8])*np.ones(G.shape), True, back=bool(d_ < 0))
    for i in range(int(s[-1]*7)):                           # small ones wedged in the gaps
        t, z = g.uniform(0, s[-1]), g.uniform(0, h)
        x, y = np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])
        boulder(m, (x+into[0]*(z*.45+.02), y+into[1]*(z*.45+.02), (float(lift(x, y)) if lift else 0.)+z), g.uniform(.06, .12), int(g.integers(9999)), .8, moss=.4)
    for a, b in zip(P, P[1:]):
        c, d = (a+b)/2, b-a
        m.solid((c[0]+into[0]*h*.2, c[1]+into[1]*h*.2, (float(lift(c[0], c[1])) if lift else 0.)+h/2), (float(np.hypot(*d[:2]))+.1, r[1]*1.7, h), math.atan2(d[1], d[0]))


def bough(m, at, a, long=2.6, r=.09, seed=0):
    """A fallen bough, half sunk, with its broken arms."""
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    P = [at+K.out(a)*long*t+K.side(a)*.18*math.sin(t*4+seed)+[0, 0, r*.15+.07*math.sin(t*3)] for t in np.linspace(-.5, .5, 7)]
    F.limb(m, P, np.linspace(r, r*.45, 7), W, "beam0", 7, (1.0, .97, .92))
    for i in (2, 3, 4, 5):
        d = K.out(a+g.uniform(.4, 1.5)*(1 if g.random() < .5 else -1))+[0, 0, g.uniform(-.05, .28)]
        F.limb(m, [P[i], P[i]+F.unit(d)*long*.14, P[i]+F.unit(d+[0, 0, g.uniform(-.25, .25)]+K.out(a)*.4)*long*g.uniform(.20, .34)], [r*.5, r*.34, r*.12], W, "beam1", 5, (1.0, .97, .92))
