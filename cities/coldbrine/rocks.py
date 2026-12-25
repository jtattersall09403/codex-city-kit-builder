"""Two mouths in the rock: the hollow under the pans' wall, with its brine pool and the crab's hole, and the older shaft's mouth in the hill.

Each in its own metres: x out of the mouth, y to the left of someone who comes out, z over its own floor. land.HOLLOW and land.ADIT say where they stand.
"""
import math

import numpy as np

import land
import salt
from stock import CRUST, FLOOR, O, ROCK, SALT, T as TARRED, TAR, beam, craft, curve, mesh, noise2, rand, tube, unit

POOL = (.9, -1.95, 1.75, 1.25)                              # the brine: its middle, half its length and width
LEVEL = -.10
HOLE = (-3.6, .75)                                          # the crab's: where the hole begins


def outside(at, u, v):
    x, y = at["at"]
    c, s = math.cos(at["turn"]), math.sin(at["turn"])
    return x+u*c-v*s, y+u*s+v*c


def low(at, V):
    return land.ground(*outside(at, V[:, 0], V[:, 1]))-at["floor"]


def ell(x, y, a):
    q = np.hypot((x-POOL[0])/POOL[2], (y-POOL[1])/POOL[3])
    return q+.10*np.sin(3*np.arctan2(y-POOL[1], x-POOL[0])+1)


def whole(T, n, least=150):
    """Which faces belong to the rock itself: a crumb that the cuts have left in the air is not made."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, of = connected_components(coo_matrix((np.ones(2*len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(n, n)))
    return np.bincount(of[T[:, 0]])[of[T[:, 0]]] >= least


def _block(at, lo, hi, solid, cuts, tris, inner, name, sill=None):
    """A rock in the open with hollows in it. cuts: (wall, floor, rough); inner(m): which faces are salt."""
    U = salt.Hollow(lo, hi, .16)
    U.F[:] = -.9
    U.stand(solid, (lo, hi), seed=sum(map(ord, name)) % 50)
    for wall, floor, rough in cuts:
        U.cut(wall, floor, (lo, hi), rough, 4, .4)
    U.F[:, :, 0] = np.maximum(U.F[:, :, 0], -.05)
    V, T, deep, N = U.skin(tris, rim=False)
    if sill is not None:                                    # its threshold is trodden level
        k = sill(*V.T)
        V[k, 2] = np.minimum(V[k, 2], .0)
    g = low(at, V)
    T = T[(V[T][..., 2]-g[T]).max(1) > -.12]                # what lies wholly under the ground is not made
    T = T[whole(T, len(V))]
    m = V[T].mean(1)
    M = mesh.Mesh()
    s = inner(m)
    tone = np.interp(deep, [0, .1, .3, .55, .85], [1.15, 1.02, .80, .55, .34])*np.interp(N[:, 2], [-1, -.3, .4, .95], [.7, .85, 1., 1.08])*(1+.10*noise2(V[:, 0], V[:, 1], 4))
    wet = np.interp(V[:, 2]-g, [0, .5], [.72, 1.])
    moss = np.clip(N[:, 2]-.55, 0, .4)*2.*np.clip(.6+noise2(V[:, 0]*1.4, V[:, 1]*1.4, 8), 0, 1)
    c = (tone*wet)[:, None]*np.array([.92, .90, .86])*(1-moss[:, None]*np.array([.34, .20, .58]))
    salt.lay(M, V, T[~s], c, 3.2, mat=ROCK)
    if s.any():
        flat = N[T].mean(1)[:, 2] > .86
        c = salt.colour(V, N, deep*.8)
        salt.lay(M, V, T[s & ~flat], c, 4., mat=SALT)
        low_ = m[:, 2] < .6
        salt.lay(M, V, T[s & flat & ~low_], c, 4., mat=SALT)
        salt.lay(M, V, T[s & flat & low_], np.clip(c*(.84, .82, .80), 0, 1), 4., mat=FLOOR)
    return M, U


def stand(M, U, at, lo, hi, step=.8):
    """What a person bumps into and stands on: upright blocks read from the rock as it was cut, so that none stands out past what is drawn."""
    xs, ys = (np.arange(lo[a], hi[a]+step, step) for a in (0, 1))
    zs = np.arange(lo[2], hi[2]+.05, .1)

    def runs(x, y):
        """The stretches of rock over one point, from below."""
        f = U.at(np.stack([np.full(len(zs), x), np.full(len(zs), y), zs], -1))
        on = np.r_[False, f > 0, False]
        e = np.flatnonzero(on[1:] != on[:-1])
        edge = lambda k: zs[0] if k == 0 else zs[-1] if k == len(zs) else zs[k-1]+.1*abs(f[k-1])/max(abs(f[k-1])+abs(f[k]), 1e-9)
        return [(edge(a), edge(b)) for a, b in zip(e[::2], e[1::2])]
    C = {(i, j): runs(x, y) for i, x in enumerate(xs) for j, y in enumerate(ys)}
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            x, y = (xs[i]+xs[i+1])/2, (ys[j]+ys[j+1])/2
            g = float(land.ground(*outside(at, x, y)))-at["floor"]
            for a, b in runs(x, y):
                if b < g-.12:                               # the ground itself is solid there
                    continue
                P = []
                for u, v in ((i, j), (i+1, j), (i+1, j+1), (i, j+1)):
                    r = max(C[u, v], key=lambda q: min(b, q[1])-max(a, q[0]), default=(0., 0.))
                    p, q = r if min(b, r[1])-max(a, r[0]) > .05 else (a, b)
                    # a corner over which the rock is gone keeps the middle's height; none goes further than a slope would
                    top, foot = float(np.clip(q, b-.7, b+.7)), float(np.clip(p, a-.7, a+.7))
                    if a < g-.3:
                        foot = min(g, b)-.5
                    P += [(xs[u], ys[v], max(top, foot+.06)), (xs[u], ys[v], foot)]
                M.hull(P)


def drop(U, x, y, z=2.):
    return z-U.reach((x, y, z), (0, 0, -1.), 5.)


def hollow():
    """A room under a hump of old rock, open to the west, its inside clear salt. A pool of brine with white rims; at the back the round hole."""
    at = land.HOLLOW

    def solid(x, y, z):
        a = (np.sqrt(((x+1.4)/6.3)**2+((y-.3)/6.9)**2+((z+1.2)/5.4)**2)-1)*5.2
        b = (np.sqrt(((x-2.8)/3.6)**2+((y-4.4)/3.0)**2+((z+.8)/3.9)**2)-1)*3.
        c = (np.sqrt(((x-2.2)/3.4)**2+((y+4.9)/2.6)**2+((z+.8)/3.2)**2)-1)*2.6
        return np.minimum(np.minimum(a, b), c)+.28*np.sin(x*.9+1)*np.sin(y*.8)
    room = lambda x, y, z: (np.sqrt(((x-.4)/4.3)**2+(y/4.0)**2+((z-.5)/2.75)**2)-1)*3.
    mouth = lambda x, y, z: np.maximum(np.abs(y-.2)-2.5-.12*(x-2), z-2.55+.09*(y-.2)**2)+np.where(x < 1, 9., 0.)
    hole = lambda x, y, z: (np.hypot((y-HOLE[1])/1.32, (z-1.12)/1.36)-1)*1.32+np.where((x > -2.) | (x < -5.4), 9., 0.)
    floor = lambda x, y: -.03*np.sin(x*2)*np.sin(y*2.3)-.62*np.clip((1.12-ell(x, y, 0))/.35, 0, 1)
    M, U = _block(at, (-8.2, -8., -.9), (6.8, 8., 5.2), solid, [(room, floor, .9), (mouth, floor, .9), (hole, lambda x, y: x*0+.05, .1)], 13000, lambda m: ((room(*m.T) < .75) | (hole(*m.T) < .5)) & (m[:, 0] < 3.4), "hollow", lambda x, y, z: (x > 1.6) & (np.abs(y-.2) < 2.95+.12*(x-2)) & (z < .60))
    g = np.random.default_rng(6)
    A = np.linspace(0, math.tau, 49)
    # the rims: three sills of crust, the lowest at the brine
    for q0, h, w in ((.98, .035, .30), (1.36, .075, .13), (1.60, .06, .09)):
        G = []
        for a in A:
            k = q0*(1+.05*math.sin(5*a+q0*9)+.035*math.sin(9*a)+.02*math.sin(17*a+q0*5))
            row = []
            for e, dz in ((-w*.55, -.13), (-w*.42, .0), (0, h), (w*.5, h*.6), (w, -.05)):
                r = k+e
                x, y = POOL[0]+POOL[2]*r*math.cos(a), POOL[1]+POOL[3]*r*math.sin(a)
                f = min(drop(U, x, y, 1.0), .16) if e >= 0 else 0.
                row.append((x, y, (max(f, LEVEL+.02) if q0 < 1 else f)+dz*(1+.45*math.sin(a*13+e*9)*(dz > 0))+(.02 if q0 < 1 else 0.)))
            G.append(row)
        G[-1] = G[0]
        G = np.array(G)
        up = np.cross(G[1, 2]-G[0, 2], G[0, 3]-G[0, 2])[2]
        M.grid(CRUST, G, G[..., :2]/3., np.array([.7, .95, 1., 1., .7])[None].repeat(len(A), 0), True, flip=bool(up > 0))
    grown = []
    for a, q in zip(g.uniform(0, math.tau, 110), g.choice((1.02, 1.36, 1.60), 110, p=(.4, .35, .25))):       # and grown knobs along them
        q = q*(1+.05*math.sin(5*a+q*9)+.035*math.sin(9*a))+g.normal(0, .035)
        x, y = POOL[0]+POOL[2]*q*math.cos(a), POOL[1]+POOL[3]*q*math.sin(a)
        grown.append(((x, y, max(min(drop(U, x, y, 1.), .16), LEVEL+.02)+.03), (0, 0, 1), g.uniform(.03, .10)))
    salt.heads(M, grown)
    salt.cubes(M, [(POOL[0]+POOL[2]*r*math.cos(a), POOL[1]+POOL[3]*r*math.sin(a), drop(U, POOL[0]+POOL[2]*r*math.cos(a), POOL[1]+POOL[3]*r*math.sin(a), 1.)-.01, g.uniform(.05, .22)) for a, r in zip(g.uniform(0, 6.28, 46), g.normal(1.3, .17, 46))], g, tint=(1., 1., .98))
    # the walls have wept: tongues of crust on the salt, thickest behind the pool
    way = lambda t: np.array([math.cos(t), math.sin(t), 0.])
    zs = np.arange(2.7, .75, -.06)
    made = 0
    for i in range(420):
        if made > 46:
            break
        a = g.uniform(math.radians(205), math.radians(296)) if i % 2 else g.uniform(math.radians(88), math.radians(152))
        d = way(a)
        t = np.array([U.reach((.4, 0., z), d, 7.) for z in zs])
        edge = [k for k in range(1, len(zs)-6) if t[k] < 5.3 and t[k+2]-t[k] > .07 and t[k+1:k+6].min() > t[k]-.02]      # the lip of a ledge, with the rock standing back under it
        if not edge:
            continue
        k = edge[g.integers(len(edge))]
        L = min(zs[k]-.15, g.uniform(.12, .62)*(.5+zs[k]/3.4))
        p = np.array([.4, 0., zs[k]])+d*(t[k]+.05)
        n = int(L/.06)
        if (np.interp(np.linspace(zs[k], zs[k]-L, 6), zs[::-1], t[::-1]) < t[k]-.03).any():
            continue
        r = g.uniform(.020, .050)
        run = [p+d*.10+[0, 0, .16], p+[0, 0, .02], p-[0, 0, L*.12], p-[0, 0, L*.4], p-[0, 0, L*.72], p-[0, 0, L]]     # out of the rock by a wide root
        tube(M, CRUST, run, r*np.array([2.4, 2.0, 1.25, .85, .52, .10]), 7, (.86, .85, .82), lumps=.16, u=i*.37)
        made += 1
    # what the crab has pushed out of its hole, and its marks through it
    salt.cubes(M, [(x, y, drop(U, x, y, 1.6)-.02, .06+abs(g.normal(0, .17))) for x, y in zip(g.normal(-2.6, .5, 60), HOLE[1]+g.choice((-1, 1), 60)*g.normal(1.65, .3, 60)) if U.at([(x, y, .8)])[0] < -.05], g)
    e = [np.array([-5.0, HOLE[1]-1.9, -.4]), np.array([-5.0, HOLE[1]+1.9, -.4]), np.array([-5.0, HOLE[1]+1.9, 3.]), np.array([-5.0, HOLE[1]-1.9, 3.])]
    M.quad(TAR, *e, [(.05, .92), (.0505, .92), (.0505, .9205), (.05, .9205)], (.010, .010, .011))
    stand(M, U, at, (-8.2, -8., -.9), (6.8, 8., 5.2))
    return M


def waters():
    """The brine in the hollow: (level, ring)."""
    at = land.HOLLOW
    ring = []
    for a in np.linspace(0, math.tau, 29)[:-1]:
        r = .97*(1+.05*math.sin(5*a+8.8)+.035*math.sin(9*a))
        ring.append(tuple(float(v) for v in outside(at, POOL[0]+POOL[2]*r*math.cos(a), POOL[1]+POOL[3]*r*math.sin(a))))
    return [(at["floor"]+LEVEL, ring)]


def adit():
    """The older shaft's mouth: a cut in the hill, a face of rock, a frame that has begun to go."""
    at = land.ADIT

    def solid(x, y, z):
        a = (np.sqrt(((x+4.2)/5.2)**2+((y+.4)/4.3)**2+((z+.8)/5.6)**2)-1)*4.6
        b = (np.sqrt(((x+1.2)/2.6)**2+((y-3.5)/2.4)**2+((z+.5)/4.0)**2)-1)*2.6
        c = (np.sqrt(((x+.6)/2.4)**2+((y+3.4)/2.0)**2+((z+.5)/3.1)**2)-1)*2.2
        return np.minimum(np.minimum(a, b), c)+.22*np.sin(x*1.1)*np.sin(y*.9+1)
    way = lambda x, y, z: np.maximum(np.abs(y)-1.32, z-2.5+.25*y**2)+np.where(x < -3.4, 9., 0.)
    M, U = _block(at, (-9.4, -7., -.8), (3.6, 7., 5.3), solid, [(way, lambda x, y: x*0, 1.)], 7500, lambda m: (np.abs(m[:, 1]) < 2.4) & (m[:, 0] < .5) & (m[:, 2] < 3.3) & (way(*m.T) < .7), "adit")
    R, g = rand("adit"), np.random.default_rng(8)
    for x, l, h in ((1.15, (.20, -.05), 2.32), (-.7, (.05, -.34), 2.30)):           # two sets, the outer one leaning
        t = []
        for k, q in ((-1, l[0]), (1, l[1])):
            a, b = np.array([x+.15*q, k*1.22, -.35]), np.array([x+R.uniform(-.05, .05)+.4*abs(q), k*1.18+q, h])
            craft.bent(M, curve([a, (a+b)/2+[0, q*.6, 0], b], 5), .24, .24, O, "beam0", arris=.022, col=.8)
            M.hull([v+[i*.12, j*.12, 0] for v in (a, b) for i in (-1, 1) for j in (-1, 1)])
            t.append(b)
        d = unit(t[1]-t[0])
        craft.member(M, t[0]-d*.55+[0, 0, .13], t[1]+d*.5+[0, 0, .13], .27, .27, O, "beam1", col=.85, arris=.024)
        if x > 0:
            top = t
        else:
            for i in range(6):                              # poles over them, one broken off
                y = -1.05+i*.42
                a, b = np.array([1.55+R.uniform(-.2, .3), y, 2.68+top[0][2]*0]), np.array([-1.2, y*1.02, 2.62])
                if i == 3:
                    a = a+(b-a)*.45+[0, 0, -.12]
                tube(M, O.mat, [a, (a+b)/2+[0, 0, -.04], b], .065, 6, R.uniform(.6, .9), metres=2., around=.14, cap=True)
    for i, (a, b) in enumerate((((1.75, .35, .02), (1.45, 1.0, 1.75)), ((1.9, -1.55, .05), (1.35, -.55, .32)))):       # boards that once shut it, pulled off
        craft.member(M, a, b, .26, .04, O, f"board{i}", up=(1, 0, .2), col=.85)
    M.quad(TAR, (-2.7, -1.9, -.3), (-2.7, 1.9, -.3), (-2.7, 1.9, 3.1), (-2.7, -1.9, 3.1), [(.05, .92), (.0505, .92), (.0505, .9205), (.05, .9205)], (.010, .010, .011))
    spots = []
    for _ in range(80):
        x, s = g.uniform(-.5, 5.2), g.choice((-1, 1))
        y = s*(1.45+abs(g.normal(0, .45))+.12*max(x, 0))
        z = float(land.ground(*outside(at, x, y)))-at["floor"]
        if x < 1.4 and U.at([(x, y, z+.4)])[0] > 0:
            continue
        spots.append((x, y, z-.03, .08+abs(g.normal(0, .22))))
    salt.cubes(M, spots, g)
    stand(M, U, at, (-9.4, -7., -.8), (3.6, 7., 5.3))
    return M


def pieces():
    return dict(Hollow=hollow(), Adit=adit())


def site():
    return [("Hollow", *land.HOLLOW["at"], land.HOLLOW["turn"], land.HOLLOW["floor"], 1.), ("Adit", *land.ADIT["at"], land.ADIT["turn"], land.ADIT["floor"], 1.)]


if __name__ == "__main__":
    for k, m in pieces().items():
        lo, hi = m.bounds()
        print(k, m.count, lo.round(2), hi.round(2))
