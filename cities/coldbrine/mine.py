"""Under the ground. One inside: metres from the middle of the black pool, its water at z 0, x east and y north as outside.

    the stair      from the headframe's portal down two turns, past a hole in the rock that looks on the pool
    the chamber    round, 18 metres across; the shaft over it; the ledge, the landing
    the galleries  timbered; one goes to the working face, one to the older shaft, half fallen, and out by the mouth in the hill
    the burrow     gnawed round and smooth: the lair, the way out to the hollow
    the gallery    behind a rough wall with a door in it: where nine lie
"""
import math
import pickle

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import stock

import salt
from stock import CRUST, FE, FLOOR, HERE, O, OLD, ROPE, RUST, SALT, T as TARRED, TAR, WALL, beam, board, craft, curve, mesh, rand, tube, unit
from lite import hoist

R0, TOP = 9., 10.
ROPE_AT = (1.5, 0.)
# ways: points (x, y, floor), half as wide, how high
STAIR = [(16.5, -4.6, 9.0), (16.5, -8.2, 9.0), (9.4, -14.4, 5.6), (7.4, -15.2, 5.6), (-2.6, -14.0, 2.6), (-5.4, -11.4, 2.6), (-7.6, -4.6, .55)]
GAL = [(-7.6, 4.0, .45), (-13., 9., .6), (-19., 13., .6), (-27., 15., .8), (-32., 21.5, 1.1), (-35., 26.5, 1.3)]
FACE = [(-19., 13., .6), (-17.2, 19., .6)]
OUT = [(-37.4, 30., 3.0), (-41., 33., 3.0), (-47.6, 33.6, 3.0)]
HOLE = [(-27., 15., .8), (-29.6, 10.4, .55), (-31.6, 6.4, .4)]
RUN = [(-33., 4., .4), (-38., 1.2, .5), (-44.6, -.9, .7)]
LAIR = (-32., 5.0, .4)
NECK = [(-29.4, 2.6, .4), (-25.6, 1.4, .4)]
ROOM = (-27.0, -15.6, -4.0, 6.4)                             # the walled gallery: west, east, south, north
OLD_AT = (-36., 27.5)
WORK = (-16.6, 21.6)
DOOR = (-26.75, 1.75, math.atan2(-1.2, 3.8))                 # the walled gallery's: middle of the wall, and the way through it
NAME = "Coldbrine Mine"


def along(P, x, y):
    """How far from a way, and its floor there."""
    P = np.asarray(P, float)
    d, z = np.full(np.shape(x), 99., "f4"), np.zeros(np.shape(x), "f4")
    for a, b in zip(P, P[1:]):
        e = b[:2]-a[:2]
        t = np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e), 0, 1)
        q = np.hypot(x-a[0]-e[0]*t, y-a[1]-e[1]*t)
        z = np.where(q < d, a[2]+(b[2]-a[2])*t, z)
        d = np.minimum(d, q)
    return d, z


def pool_edge(a):
    """Where the ledge ends and the water begins, by angle from the middle: the ledge runs from the stair round by the west to the galleries."""
    a = np.mod(np.asarray(a, float), math.tau)
    k = np.clip(np.minimum(a-math.radians(100), math.radians(236)-a)/math.radians(16), 0, 1)
    return 9.6-3.1*k*k*(3-2*k)+.18*np.sin(a*7)


def chamber_floor(x, y):
    r = np.hypot(x, y)
    return np.interp(r-pool_edge(np.arctan2(y, x)), [-2.2, -.7, -.05, .12], [-2.1, -1.7, -.35, .45])+.03*np.sin(x*2.3)*np.sin(y*1.9)


def way(U, P, w, h, rough=1., own=.45, seed=3, arch=.25, floor=None, pad=1.8):
    P = np.asarray(P, float)
    box = P.min(0)-(w+pad, w+pad, .8), P.max(0)+(w+pad, w+pad, h+pad)

    def wall(x, y, z):
        d, f = along(P, x, y)
        return np.maximum(d-w, z-f-h+arch*(d/w)**2)
    U.cut(wall, floor or (lambda x, y: along(P, x, y)[1]+.025*np.sin(x*3.1)*np.sin(y*2.7)), box, rough, seed, own)


def carved():
    """The whole hollow, remembered."""
    import hashlib
    from pathlib import Path
    src = Path(__file__).read_text().split("# ---- what stands "+"in it")[0]+Path(salt.__file__).read_text()
    sig = hashlib.sha1(src.encode()).hexdigest()
    f = HERE/"draft"/"maps"/"mine-rock.pkl"
    if f.exists():
        s, q = pickle.loads(f.read_bytes())
        if s == sig:
            return q
    U = salt.Hollow((-48.2, -18.6, -2.7), (19.6, 37., 13.6), .17)
    # the chamber: a drum that steps in overhead
    zs, rs = [-3, 0, 3., 5.5, 7.6, 9., 10., 11.], [8.6, 9., 9.2, 8.7, 7.3, 5.4, 3.0, -1.5]
    U.cut(lambda x, y, z: (np.hypot(x, y)-np.interp(z, zs, rs)*(1+.035*np.sin(3*np.arctan2(y, x)+1)))*.86, chamber_floor, ((-11.5, -11.5, -2.7), (11.5, 11.5, 12.)), 1., 3, .75)
    sx, sy = ROPE_AT
    U.cut(lambda x, y, z: np.maximum(np.maximum(np.abs(x-sx), np.abs(y-sy))-.98, 8.2-z), lambda x, y: x*0-9, ((sx-2, sy-2, 7.5), (sx+2, sy+2, 13.7)), 0.)
    way(U, STAIR, 1.45, 2.75, own=.38)
    # the hole that looks on the pool, from the second turn
    a, b = np.array((-4.6, -11.6)), np.array((-3.2, -7.4))
    way(U, [(*a, 3.45), (*b, 3.45)], .95, 1.75, own=.35, floor=lambda x, y: x*0+3.45)
    way(U, GAL, 1.35, 2.65)
    way(U, FACE, 1.35, 2.65)
    for P in (GAL, FACE):                                   # they trimmed what stood in the timbers' way
        way(U, P, 1.55, 2.82, rough=0., arch=.0)
    # the working place: its far side cut in benches
    cx, cy = WORK
    U.cut(lambda x, y, z: np.maximum(np.maximum(np.abs(x-cx)-3.3, np.abs(y-cy)-2.9), z-.6-3.3), lambda x, y: .6+.42*np.clip(np.floor((y-cy-1.1+.25*np.sin(x*1.4))/.62)+1, 0, 4)+.42*np.clip(np.floor((x-cx-2.0)/.7)+1, 0, 2)*(y > cy-1.2), ((cx-5, cy-5, 0), (cx+5, cy+5, 5.5)), 1., 3, .5)
    # the older shaft, half fallen in: a slope of broken salt from the gallery up to the way out
    ox, oy = OLD_AT
    zs2, rs2 = [0, 1.5, 4., 6.5, 8.5, 9.6], [4.9, 5.1, 4.7, 3.4, 2.4, -1.]
    U.cut(lambda x, y, z: np.hypot(x-ox, y-oy)-np.interp(z, zs2, rs2)*(1+.09*np.sin(3*np.arctan2(y-oy, x-ox))), slope, ((ox-7, oy-7, .3), (ox+7, oy+7, 11.)), 1., 3, .8)
    way(U, OUT, 1.35, 2.6)
    # the burrow: gnawed, not cut
    for P, w, h in ((HOLE, 1.35, 2.5), (RUN, 1.45, 2.55)):
        P = np.array(curve(P, 5))
        box = P.min(0)-(3.4, 3.4, .8), P.max(0)+(3.4, 3.4, 4.2)

        def wall(x, y, z, P=P, w=w, h=h):
            d, f = along(P, x, y)
            q = np.hypot(d/w, (z-f-h*.46)/(h*.56))
            return (q-1)*w+.07*np.sin(x*5.2+y*3.1+z*2.)*np.abs(np.sin(z*2.2+x))
        U.cut(wall, lambda x, y, P=P, w=w: along(P, x, y)[1]+.10*(along(P, x, y)[0]/w)**2, box, .16, 5, .5, .07)
    lx, ly, lz = LAIR
    U.cut(lambda x, y, z: (np.sqrt(((x-lx)/4.4)**2+((y-ly)/3.7)**2+((z-1.2)/2.5)**2)-1)*3.2+.08*np.sin(x*4+z*3)*np.sin(y*4.4), lambda x, y: lz+.22*np.clip(np.hypot((x-lx)/4.2, (y-ly)/3.5), 0, 1.4)**4, ((lx-7, ly-6, -.4), (lx+7, ly+6, 6)), .22, 5, .5, .07)
    # the walled gallery: a long low hall whose roof came down along the north side
    x0, x1, y0, y1 = ROOM
    way(U, NECK, 1.3, 2.5, .5)
    U.cut(lambda x, y, z: np.maximum(np.maximum(np.maximum(x0-x, x-x1), np.maximum(y0-y, y-y1)), z-.4-np.interp(y, [y0, y0+1.5, 3.5, 5.2, y1], [3.1, 3.9, 4.2, 4.6, 2.6])), lambda x, y: .4+np.interp(y, [4.5, 5.2, 6.4], [0, .35, 1.3])*(1+.3*np.sin(x*1.3)), ((x0-2, y0-2, 0), (x1+2, y1+2, 6.4)), 1., 3, .7)
    X, Y, Z = np.meshgrid(*U.ax, indexing="ij")            # where the hall's corner came through into the passage there is rock again
    np.maximum(U.F, (1.-np.sqrt(((X+27.45)/1.05)**2+((Y-4.15)/1.0)**2+((Z-1.7)/1.7)**2))*.9, out=U.F)
    np.minimum(U.F, np.maximum(np.maximum(np.abs(X-2.2)-1.25-.10*np.sin(Z*3), np.abs(Z-5.5)-1.15-.08*np.sin(X*4)), np.maximum(-16.62-.07*np.sin(X*3+Z*2)-Y, Y+15.)), out=U.F)      # the place dressed back for the lamp on the stair
    V, T, deep, N = U.skin(74000)
    col = salt.colour(V, N, deep)
    q = dict(V=V, T=T, deep=deep, N=N, col=col, F=U.F.astype("f2"), lo=U.lo, h=U.h)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(pickle.dumps((sig, q)))
    return q


def slope(x, y):
    """The older shaft's floor: level where the gallery comes in, then a heap that one climbs by its middle to the way out."""
    a, b = np.array(GAL[-1][:2]), np.array(OUT[0][:2])
    e = b-a
    t = ((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e)
    s = np.abs(-(x-a[0])*e[1]+(y-a[1])*e[0])/np.linalg.norm(e)
    way_ = np.interp(t, [-.05, 1.0], [1.3, 3.0])
    heap = 1.3+np.interp(s, [1.2, 3.4, 5.], [0, 1.5, 2.6])*np.interp(t, [-1.2, -.2, .6], [.1, .75, 1.])
    return np.maximum(way_, heap+.12*np.sin(x*2.1)*np.sin(y*2.6)) if True else way_


# ---- what stands in it ------------------------------------------------------------------------------------------------------------------------------------

_block = None


def rock():
    global _block
    if _block is None:
        q = carved()
        U = salt.Hollow.__new__(salt.Hollow)
        U.F, U.lo, U.h = q["F"].astype("f4"), q["lo"], q["h"]
        _block = q, U
    return _block


def floor_at(x, y, z=2.):
    """The floor as it was cut, under a point in the air."""
    d = rock()[1].reach((x, y, z), (0, 0, -1.), 6.)
    return z-d


def stairs(M):
    """Broad steps cut in the salt, each worn hollow in the middle, down three flights."""
    P = np.array(STAIR)
    for a, b in ((P[1], P[2]), (P[3], P[4]), (P[5], P[6])):
        e = b-a
        L = np.hypot(*e[:2])
        d, s = e[:2]/L, np.array([-e[1], e[0]])/L
        n = round(L/.43)
        for i in range(n):
            z, z1 = a[2]+e[2]*i/n+.015, a[2]+e[2]*(i+1)/n+.015
            Y = np.linspace(-1.62, 1.62, 8)
            dip = -.045*np.exp(-(Y/.55)**2)
            p = lambda t, zz: np.array([(*(a[:2]+d*t+s*y), zz+k) for y, k in zip(Y, dip)])
            t0, t1 = L*i/n-.02, L*(i+1)/n
            tint = salt.TINTS[(i*5+int(a[2])) % 5]*(.95 if i % 3 else .8)
            G = np.array([p(t0, z), p(t1-.03, z), p(t1, z-.03), p(t1+.01, z1-.06)])
            c = np.array([.62, 1., 1.12, .55])[:, None, None]*tint*np.interp(np.abs(Y), [.5, 1.6], [1., .72])[None, :, None]
            up = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[2]
            uv = np.stack([np.broadcast_to(Y/4., (4, 8)), np.array([0, .1, .11, .15])[:, None]+i*.13+np.zeros((4, 8))], -1)
            M.grid(SALT, G, uv, np.clip(c, 0, 1), False, flip=bool(up < 0))
        M.hull([(*(a[:2]+d*t+s*y), z+k) for t, z in ((0, a[2]), (L, b[2])) for y in (-1.5, 1.5) for k in (0., -.35)])


def rims(M, g):
    """Old water lines: white crust that has grown on the rock all round the chamber, one line over another, with cubes and knobs on it. Every row of it is laid
    on the rock at its own height, so that it follows each step and hollow; it swells, thins and breaks off as a stain does."""
    U = rock()[1]
    n = 220
    A = np.linspace(0, math.tau, n+1)
    at = lambda z: np.array([U.reach((0, 0, h), (math.cos(a), math.sin(a), 0), 13.) for a, h in zip(A, z)])
    for z, out in ((.10, .20), (.66, .13), (1.62, .20), (2.75, .16), (4.45, .18), (5.9, .13)):
        zz = z+.05*np.sin(A*4+z*5)+.025*np.sin(A*19+z)
        r = at(zz)
        ok = r < (10.3 if z > .5 else 9.9)
        if 2.2 < z < 5.7:                                    # none across the old opening that looks on the pool
            ok &= np.abs((A-math.atan2(-8.7, -3.6)+math.pi) % math.tau-math.pi) > .44
        ok &= np.sin(A*5+z*3)+.7*np.sin(A*11+z*7)+.4*np.sin(A*2+z) > -.75      # where the water found no hold
        air = np.array([U.reach(((q-.35)*math.cos(a), (q-.35)*math.sin(a), h), (0, 0, -1.), 1.) for a, h, q in zip(A, zz, r)])
        ok &= air > .24 if z > .5 else True                 # a line that comes down to the floor ends there
        swell = out*(.75+.3*np.sin(A*9+z*3)+.25*np.sin(A*23+z))
        drip = .10+.22*np.abs(np.sin(A*17+z*7))*np.abs(np.sin(A*5+z))
        drip = np.minimum(drip, (air-.08)/1.15) if z > .5 else drip
        i = 0
        while i < n:
            if not ok[i]:
                i += 1
                continue
            j = i
            while j < n and ok[j+1] and abs(r[j+1]-r[j]) < .45:
                j += 1
            if j-i >= 5:
                k = np.arange(i, j+1)
                fade = np.clip(np.minimum(k-i, j-k)/5., 0, 1)**.7
                G = []
                for up, thick, c in ((.10, -.05, .86), (.055, .55, .95), (.0, 1., 1.), (-.35, .85, .97), (-.75, .45, .88), (-1.15, -.05, .7)):      # how high, how far out, how light
                    h = zz+(up if up > 0 else up*drip)*np.r_[np.zeros(i), .04+.96*fade, np.zeros(n-j)]
                    rr = np.clip(at(h)[k], r[k]-.25, r[k]+.22)  # over a hollow it hangs a little
                    rr = np.median([rr, np.r_[rr[0], rr[:-1]], np.r_[rr[1:], rr[-1]]], 0)      # no single notch of the rock tears it into a comb
                    rr = rr-(swell[k]*fade*thick if thick > 0 else thick)
                    G.append(np.stack([rr*np.cos(A[k]), rr*np.sin(A[k]), h[k]], -1))
                G = np.array(G)
                run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[2], axis=0), axis=1))]; fall = np.r_[np.zeros((1, len(k))), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)]
                UV = np.stack(np.broadcast_arrays((run/1.6)[None], fall/1.6+z), -1)       # by its own length, so that no crack is drawn out
                m = len(k)//2
                e = np.cross(G[2, m+1]-G[2, m], G[3, m]-G[2, m])
                tone = np.array([.86, .95, 1., .97, .88, .7])[:, None, None]*(.80+.20*np.abs(np.sin(A[k]*13+z*3))*np.abs(np.cos(A[k]*5-z)))[None, :, None]*np.array((1., .965, .92))
                M.grid(CRUST, G, UV, tone, True, flip=bool(e[0]*math.cos(A[k[m]])+e[1]*math.sin(A[k[m]]) < 0))
                lip = lambda t, f, dz=0.: np.array([(r[t]-swell[t]*fade[t-i]*f)*math.cos(A[t]), (r[t]-swell[t]*fade[t-i]*f)*math.sin(A[t]), zz[t]+dz])
                salt.cubes(M, [(*lip(t, g.uniform(.2, .7), .03), g.uniform(.04, .11)*max(.35, fade[t-i])) for t in g.integers(i+2, j-1, int((j-i)*.35))], g, tint=(1., 1., .98))
                salt.heads(M, [(lip(t, g.uniform(.4, .85), g.uniform(-.05, .04)), np.array([-math.cos(A[t]), -math.sin(A[t]), .5]), g.uniform(.03, .08)*max(.4, fade[t-i])) for t in g.integers(i+2, j-1, int((j-i)*1.1))], seed=int(z*100)+i)
                for t in g.integers(i+3, j-2, int((j-i)*.22)) if j-i > 7 else ():
                    c = lip(t, .6, -.04)
                    L, w = g.uniform(.10, .34)*max(.3, fade[t-i]), g.uniform(.02, .045)*max(.4, fade[t-i])
                    tube(M, CRUST, [c+[0, 0, .08], c, c-[0, 0, L*.4], c-[0, 0, L]], [w*1.7, w*1.3, w*.8, .005], 6, 1., lumps=.14, u=t*.1)
            i = j+1


def fur(M, x, y, z, r, g, h=.5):
    """Salt that has climbed a post from its foot."""
    n = 11
    A = np.linspace(0, math.tau, n)
    top = np.array([1+.07*math.sin(2*a+x*3)+.05*math.sin(5*a+y*5) for a in A])       # it has climbed higher on one side than on another
    j = 1+g.uniform(-.12, .16, (7, n))
    rows = []
    for i, (k, rr) in enumerate(((-.25, 2.3), (.0, 2.15), (.22, 1.72), (.50, 1.52), (.82, 1.42), (1.0, 1.22), (1.04, .5))):
        rows.append([(x+r*rr*j[i, q]*math.cos(a), y+r*rr*j[i, q]*math.sin(a), z+(k*h*top[q]*(.8+.2*j[i, q]) if k > 0 else k)) for q, a in enumerate(A)])
    G = np.array(rows)
    G[:, -1] = G[:, 0]
    M.grid(CRUST, G, np.array([[(a*r*1.6/1.6+x, k*h/1.6) for a in A] for k in (-.2, 0, .3, .55, .8, 1., 1.3)]), np.array([.55, .72, .88, .97, 1., .95, .8])[:, None].repeat(n, 1), True)
    grown = []
    for a in g.uniform(0, math.tau, 12):
        k = g.uniform(0, .85)
        rr = r*np.interp(k, [0, .22, .5, .8, 1], [2.1, 1.66, 1.45, 1.28, 1.])
        grown.append(((x+rr*math.cos(a), y+rr*math.sin(a), z+k*h), (math.cos(a), math.sin(a), .35), r*g.uniform(.22, .55)))
    salt.heads(M, grown, seed=int(abs(x)*97+abs(y)*13))


def cracked(M, a, k, b, w, h, S, row, arris, col, seed=0):
    """A timber that has given way: two straight lengths that meet in a break at k, with the torn grain standing out on the side that was pulled."""
    a, k, b = (np.asarray(v, float) for v in (a, k, b))
    e, f = unit(k-a), unit(b-k)
    side = tuple(np.eye(3)[0] if abs(unit(b-a)[2]) > .7 else np.eye(3)[2])
    craft.member(M, a, k+e*w*.30, w, h, S, row, col=col, arris=arris, seed=seed, up=side)
    craft.member(M, k-f*w*.22, b, w*.97, h*.97, S, row, col=col*.94, arris=arris, seed=seed+7, up=side)
    out = k-(a+b)/2
    out = unit(out) if np.linalg.norm(out) > .01 else np.array([0, 0, -1.])
    dice = np.random.default_rng(seed+11)
    across = unit(np.cross(e, out))
    for i in range(6):
        t, u = (i+.5)/6-.5, dice.choice((-1, 1))
        q = k+across*t*w*.86+out*min(w, h)*.42
        n = unit((e if u > 0 else -f)+out*dice.uniform(.12, .42))
        craft.member(M, q-n*.10, q+n*dice.uniform(.10, .26), .034, .026, S, row, col=min(1., col*1.5), arris=0., seed=seed+20+i, taper=.15, up=tuple(across))


def frame(M, R, g, p, d, w=1.17, h=2.28, lean=(0., 0.), S=O, sag=0., crust=.35):
    """One set of timbers across a gallery: two posts, a cap, poles over it. p: the floor's middle; d: along the gallery. lean: how far each post's head has gone, across."""
    p, d = np.asarray(p, float), unit(np.r_[np.asarray(d, float)[:2], 0])
    s = np.array([-d[1], d[0], 0])
    top = []
    for k, q in ((-1, lean[0]), (1, lean[1])):
        a = p+s*k*w
        a[2] = floor_at(*a[:2], p[2]+1.2)-.05
        b = p+s*(k*(w-.05)+q)+[0, 0, h]+d*R.uniform(-.06, .06)
        if abs(q) > .12:
            cracked(M, a, a+(b-a)*.56+s*q*.38, b, .19, .19, S, "beam0", .018, R.uniform(.6, .85), R.randrange(99))
        else:
            craft.member(M, a, b, .19, .19, S, f"beam{R.randrange(2)}", up=tuple(d), col=R.uniform(.6, .9), arris=.018, seed=R.randrange(99))
        if crust and R.random() < .8:
            fur(M, a[0], a[1], a[2], .13, g, crust*R.uniform(.5, 1.5))
        M.hull([v+s*i*.1+d*j*.1 for v in (a, b) for i in (-1, 1) for j in (-1, 1)])
        top.append(b)
    a, b = top
    e = unit(b-a)
    P = [a-e*.30+[0, 0, .10], (a+b)/2+[0, 0, .10-sag], b+e*.30+[0, 0, .10]]
    if sag > .05:
        cracked(M, P[0], P[1], P[2], .22, .22, S, "beam1", .02, R.uniform(.6, .85))
    else:
        craft.member(M, P[0], P[2], .22, .22, S, "beam1", col=R.uniform(.65, .9), arris=.02, seed=R.randrange(99))
    return top


def lagging(M, R, a, b, n=6, S=O, miss=.15):
    """Poles from one set to the next, over the caps."""
    a, b = [np.asarray(v, float) for v in (a, b)]
    for i in range(n):
        if R.random() < miss:
            continue
        t = (i+.5)/n
        p, q = a[0]+(a[1]-a[0])*t, b[0]+(b[1]-b[0])*t
        d = unit(q-p)
        up = np.array([0, 0, .26])
        tube(M, OLD, [p-d*R.uniform(.12, .35)+up, (p+q)/2+up+[0, 0, R.uniform(-.05, .02)], q+d*R.uniform(.12, .35)+up], R.uniform(.045, .07), 6, R.uniform(.5, .8), metres=2., around=.14, cap=True)


LAMPS = []


def lamp(M, g, p, wall=None):
    """A lamp of the place's own: a block of clear salt hollowed for a wick, so that the light stands inside it. wall: the way out from a wall, for one on two pegs."""
    x, y, z = p
    if wall is not None:
        o = unit(np.array([*wall, 0.]))
        s = np.array([-o[1], o[0], 0])
        for k in (-.09, .09):
            tube(M, OLD, [np.array([x, y, z-.03])+s*k-o*.45, np.array([x, y, z-.02])+s*k+o*.16], .022, 5, .7, metres=2., around=.08, cap=True)
    r = .15
    c = np.array([(1., .80, .52), (1., .62, .34)])
    A = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    q = lambda i, k, zz: np.array([x+A[i % 4][0]*k*(1+.06*math.sin(i*3+x)), y+A[i % 4][1]*k, z+zz])
    for i in range(4):
        rows = [(r*.92, 0.), (r, .05), (r, .19), (r*.82, .25), (r*.50, .25), (r*.42, .13)]
        for n, ((k0, z0), (k1, z1), cc) in enumerate(zip(rows, rows[1:], (.62, .95, 1.25, 1.5, 1.7))):      # white salt that the flame shows amber through, brightest by the lip
            v = (0, .06, .20, .28, .36, .46)
            M.quad(CRUST, q(i, k0, z0), q(i+1, k0, z0), q(i+1, k1, z1), q(i, k1, z1), [((i+e)*.30+x, v[n+f]+y) for e, f in ((0, 0), (1, 0), (1, 1), (0, 1))], np.clip(c[i % 2]*cc, 0, 1))
    M.poly(SALT, [q(i, r*.42, .13) for i in range(4)], None, (.16, .10, .06))                # the oil
    craft.member(M, (x+.02, y, z+.12), (x, y, z+.185), .016, .016, FE, "bar", arris=0., col=.25)     # its wick
    for i in range(4):                                      # soot where the flame has licked the lip
        M.quad(SALT, q(i, r*.80, .2515), q(i+1, r*.80, .2515), q(i+1, r*.505, .2525), q(i, r*.505, .2525), [(0, 0), (.1, 0), (.1, .1), (0, .1)], (.34, .22, .14))
    LAMPS.append((x, y, z+.185))


def landing(M, R, g):
    """One plank landing over the water on posts furred with salt, from the foot of the stair."""
    a, d = np.array([-7.0, -4.35]), unit(np.array([5.4, 2.6]))
    s = np.array([-d[1], d[0]])
    L, w, z = 5.6, 1.25, .50
    P = lambda t, y, h=0.: np.array([*(a+d*t+s*y), z+h])
    for t in (.5, 2.2, 3.9, 5.3):
        for y in (-1.12, 1.12):
            craft.member(M, P(t, y, -2.6), P(t, y, -.07 if t < 5 else .42), .20, .20, O, "beam0", col=.75, arris=.02, up=(*d, 0))
            fur(M, *P(t, y)[:2], -.10, .14, g, .42)
        craft.member(M, P(t, -1.4, -.13), P(t, 1.4, -.13), .17, .14, O, "beam1", col=.7)
    for y in (-.9, 0, .9):
        craft.member(M, P(-.4, y, -.02-.03), P(L, y, -.05), .13, .10, O, "beam0", col=.6)
    t = -.35
    while t < L:
        q = R.uniform(.19, .29)
        if R.random() > .04:
            board(M, P(t+q/2, -w-R.uniform(0, .12), .03+R.uniform(-.008, .008)), P(t+q/2+R.uniform(-.02, .02), w+R.uniform(0, .12), .03+R.uniform(-.008, .012)), q-.014, .05, R, arris=.008)
        t += q
    M.hull([P(t, y, h) for t in (-.6, L+.05) for y in (-w-.05, w+.05) for h in (.06, -.12)])
    # a small windlass with the rope's tail on it
    c = P(1.0, .80, .06)
    for y in (-.32, .32):
        o = c+np.array([*(d*y), 0])
        craft.member(M, o, o+[0, 0, .78], .12, .09, O, "beam0", up=(*s, 0), col=.8)
        craft.member(M, o+np.array([*(s*-.35), .02]), o+[0, 0, .52], .07, .07, O, "edge", col=.7)
    stock.drum(M, c+np.array([*(d*-.42), .62]), c+np.array([*(d*.42), .62]), .085, O, "beam1", (ROPE, "rope"), 8, .022)
    lamp(M, g, P(L-.3, -1.02, .05))
    lamp(M, g, P(.25, 1.0, .05))
    return P


def shaft(M, R, g):
    """Square timber down the shaft, the rope and the bucket over the water."""
    x, y = ROPE_AT
    w = .86
    for i, z in enumerate(np.arange(8.35, 13.6, .74)):
        for s in (-1, 1):
            e = .16 if i else .55
            craft.member(M, (x-w-e, y+s*w, z), (x+w+e, y+s*w, z), .19, .19, O, "beam0", col=.75 if i else .95, arris=.016)
            craft.member(M, (x+s*w, y-w-e, z+.19), (x+s*w, y+w+e, z+.19), .19, .19, O, "beam1", col=.72 if i else .95, arris=.016)
    for s in (-1, 1):
        t = -w
        while t < w-.02:
            q = min(R.uniform(.2, .3), w-t)
            for a, b in (((x+t+q/2, y+s*(w+.12), 8.3), (x+t+q/2, y+s*(w+.12), 13.6)), ((x+s*(w+.12), y+t+q/2, 8.45), (x+s*(w+.12), y+t+q/2, 13.6))):
                craft.member(M, a, b, q-.01, .04, O, f"board{R.randrange(4)}", up=(0, s, 0) if a[0] == x+t+q/2 else (s, 0, 0), col=R.uniform(.5, .8), ends=(False, False), arris=0.)
            t += q
    import yard
    top = np.array([x, y, 4.1])
    yard.bucket(M, R, top)
    craft.rope(M, [np.array([x+.012*math.sin(z), y, z]) for z in np.linspace(top[2]-.05, 13.6, 12)], .030, ROPE)


PROPS = (-19.79, 12.54)                                       # where the squared props are stacked (draft/rooms/Mine/furnish.json)


def sets(M, R, g):
    """The timbered galleries: sets two metres apart, poles over them, a run of planks on the floor for the barrows."""
    def run(P, step, start, stop, bend=0.):
        P = np.asarray(P, float)
        d = np.diff(P, axis=0)
        L = np.r_[0, np.cumsum(np.hypot(d[:, 0], d[:, 1]))]
        at = lambda t: np.array([np.interp(t, L, P[:, i]) for i in range(3)])
        prev = None
        for t in np.arange(start, L[-1]-stop, step):
            e = at(t+.5)-at(t-.5)
            b = bend*(t/L[-1])**2
            f = frame(M, R, g, at(t), e, lean=(R.uniform(0, 1)*b, -R.uniform(0, 1)*b), sag=.35*b)
            if prev is not None:
                lagging(M, R, prev, f, miss=.15+.4*b)
            prev = f
        return at, L[-1]
    at, L = run(GAL[:4], 2.1, 1.7, .4)
    run(GAL[3:], 1.9, 1.4, .3, bend=.55)
    run(FACE, 2.0, 1.6, .9)
    run(OUT[1:], 1.9, .5, .5, bend=.2)
    run(STAIR[:2], 1.9, .7, .2)
    for P in (GAL[:3], FACE):                              # the barrow run
        P = np.asarray(P, float)
        d = np.diff(P, axis=0)
        S = np.r_[0, np.cumsum(np.hypot(d[:, 0], d[:, 1]))]
        t = .6
        while t < S[-1]-1.:
            q = R.uniform(2.0, 2.8)
            a, b = [np.array([np.interp(v, S, P[:, i]) for i in range(3)]) for v in (t, min(t+q, S[-1]-.2))]
            e = unit(b-a)
            s = np.array([-e[1], e[0], 0])
            near = a+(b-a)*np.clip(((np.array([*PROPS, 0])-a)[:2] @ (b-a)[:2])/((b-a)[:2] @ (b-a)[:2]), 0, 1)
            N = mesh.Mesh() if math.dist(near[:2], PROPS) < .75 else M      # none into the stack of props: the boards there have been taken up
            for y in (-.16, .13):
                board(N, a+s*(y+R.uniform(-.03, .03))+[0, 0, .055], b+s*(y+R.uniform(-.03, .03))+[0, 0, .055], .26, .05, R, col=R.uniform(.5, .8), arris=.006)
            t += q+.04


def seated(spots):
    """Only the lumps that lie on something: none over the edge of a bench, and each let down to the lowest ground under it."""
    out = []
    for x, y, z, s in spots:
        f = [floor_at(x+a*s*.42, y+b*s*.42, z+.35+.3*s) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))]
        if max(f)-min(f) < .5*s+.04:
            out.append((x, y, min(f)-.02-.10*s, s))           # well down: what is drawn of the floor lies a little under what was cut
    return out


def broken(M, g):
    """Salt that has come down: against the walls' feet, on the older shaft's slope, at the working face."""
    U = rock()[1]
    spots = []

    def strew(cx, cy, r0, r1, n, big, z=2., keep=None):
        k = 0
        for _ in range(n*12):
            if k >= n:
                break
            a, r = g.uniform(0, 6.28), g.uniform(r0, r1)
            x, y = cx+r*math.cos(a), cy+r*math.sin(a)
            if keep and not keep(x, y) or float(U.at([(x, y, z)])[0]) > -.05:
                continue
            f = floor_at(x, y, z)
            spots.append((x, y, f-.02, min(big, .10+abs(g.normal(0, big*.42)))))
            k += 1
    away = lambda P, w: lambda x, y: float(along(P, np.array(x), np.array(y))[0]) > w
    ox, oy = OLD_AT
    climb = [(*GAL[-2][:2], 0), (*GAL[-1][:2], 0), (*OUT[0][:2], 0), (*OUT[1][:2], 0)]
    strew(ox, oy, 0, 5.2, 210, .95, 4.6, away(climb, .95))
    strew(ox, oy, 0, 4.8, 60, .16, 4.6)
    strew(*WORK, 1.2, 4.2, 70, .5, 2.9, lambda x, y: away([(*FACE[0][:2], 0), (*FACE[1][:2], 0), (*WORK, 0)], 1.0)(x, y))
    for P in (GAL, OUT, FACE):
        for a, b in zip(P, P[1:]):
            for _ in range(int(math.dist(a[:2], b[:2])*3)):
                t, s = g.random(), g.choice((-1, 1))*g.uniform(1.12, 1.4)
                e = unit(np.subtract(b[:2], a[:2]))
                p = np.array(a[:2])+(np.array(b[:2])-a[:2])*t+np.array([-e[1], e[0]])*s
                z = a[2]+(b[2]-a[2])*t
                if U.at([(*p, z+.5)])[0] < 0:
                    spots.append((*p, floor_at(*p, z+.6)-.02, g.uniform(.08, .34)))
    ledge = lambda x, y: math.hypot(x, y) > pool_edge(math.atan2(y, x))+1.35 and away(GAL, 1.3)(x, y) and away(STAIR, 1.6)(x, y)
    strew(0, 0, 7.6, 9.4, 46, .5, 1.3, ledge)
    x0, x1, y0, y1 = ROOM
    for _ in range(150):                                   # the walled gallery: the roof that fell, along the north and the east
        x, y = g.uniform(x0+.2, x1), min(y1, 5.3+abs(g.normal(0, .55)))
        if U.at([(x, y, 2.4)])[0] < 0:
            spots.append((x, y, floor_at(x, y, 2.6)-.03, .14+abs(g.normal(0, .42))))
    for _ in range(40):
        x, y = g.uniform(x0, x1), y0+abs(g.normal(0, .25))
        if U.at([(x, y, 1.4)])[0] < 0 and x > x0+1.6:
            spots.append((x, y, floor_at(x, y, 1.5)-.02, g.uniform(.1, .38)))
    x, y, a = DOOR                                          # what has come off the rough wall, on the floor at its foot
    for u in (-1.35, -1.12, -1.5, 1.2, 1.42, 1.6, -1.25, 1.33):
        p = np.array([x, y])+np.array([-math.sin(a), math.cos(a)])*u-np.array([math.cos(a), math.sin(a)])*g.uniform(.34, .62)
        if U.at([(*p, 1.2)])[0] < 0:
            spots.append((*p, floor_at(*p, 1.3)-.02, g.uniform(.12, .28)))
    salt.cubes(M, seated(spots), g)


def squared(M, g, p, yaw):
    """A block dressed for the barrow: its edges chipped, no face quite flat."""
    c, s = math.cos(yaw), math.sin(yaw)
    rows = []
    n = 4
    for h, k in ((0., .95), (.03, 1.), (.17, 1.01), (.29, .99), (.325, .90)):
        ring = []
        for (ax, ay), (bx, by) in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ((1, -1), (1, 1), (-1, 1), (-1, -1))):
            for t in np.arange(n)/n:
                e = .93 if t == 0 else 1.
                u, v = (ax+(bx-ax)*t)*.25*k*e+g.normal(0, .006), (ay+(by-ay)*t)*.22*k*e+g.normal(0, .006)
                ring.append((p[0]+c*u-s*v, p[1]+s*u+c*v, p[2]+h+g.normal(0, .005)))
        rows.append(ring+ring[:1])
    G = np.array(rows)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[1], axis=0), axis=1))]/2.6+g.random()
    M.grid(SALT, G, np.array([[(l, h/2.6) for l in L] for h in (0, .03, .17, .29, .34)]), np.array([.5, .68, .84, .95, 1.])[:, None].repeat(4*n+1, 1), False)
    M.poly(SALT, G[-1][:-1], None, (.92, .91, .92))
    M.solid((p[0], p[1], p[2]+.165), (.5, .44, .32), yaw)


def face(M, R, g):
    """Where they cut: blocks squared and stacked for the barrow, and a lamp on the bench."""
    cx, cy = WORK
    n = 0
    for i, (x, y) in enumerate(((-2.6, -.9), (-2.05, -1.0), (-2.6, -.35))):
        for k in range(3 if i == 0 else 2 if i == 1 else 1):
            z = floor_at(cx+x, cy+y, 2.4)+k*.33
            salt.cubes(M, [(cx+x, cy+y, z-.11, .52)], np.random.default_rng(3), tint=(.95, .9, .86)) if False else squared(M, g, (cx+x, cy+y, z), .06*((i+k) % 3-1))
            n += 1
    lamp(M, g, (cx+1.9, cy+.75, floor_at(cx+1.9, cy+.75, 3.4)))
    lamp(M, g, (cx-2.6, cy-.35, floor_at(cx-2.6, cy-.35, 2.4)+.34))


def rough_wall(M, R, g):
    """The wall they put up in front of the ninth: salt blocks and fieldstone thrown together in clay, a frame let into it, too well made for the rest."""
    x, y, a = DOOR
    d, s = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    W, H = 1.2, 2.2
    q = lambda u, z, o=0.: np.array([*(np.array([x, y])+s*u+d*o), z])
    z0 = .38
    for side in (-1, 1):                                   # a face each way
        ring = [q(-2.4, z0-.3, side*.26), q(-W/2-.17, z0-.3, side*.26), q(-W/2-.17, z0+H+.2, side*.26), q(W/2+.17, z0+H+.2, side*.26), q(W/2+.17, z0-.3, side*.26), q(2.4, z0-.3, side*.26), q(2.4, 4.4, side*.26), q(-2.4, 4.4, side*.26)]
        n = np.cross(ring[1]-ring[0], ring[-1]-ring[0])
        if n[:2] @ d*side < 0:
            ring = ring[::-1]
        M.poly(WALL, ring, [(p[:2] @ s/4., p[2]/4.) for p in ring], (.66, .64, .62))
    for u in (-W/2-.08, W/2+.08):
        craft.member(M, q(u, z0-.05), q(u, z0+H), .19, .60, TARRED, "beam0", up=(*d, 0), col=.85, arris=.018) if False else craft.member(M, q(u, z0-.05), q(u, z0+H), .60, .19, TARRED, "beam0", up=(*s, 0), col=.85, arris=.018)
    craft.member(M, q(-W/2-.5, z0+H+.12), q(W/2+.5, z0+H+.14), .62, .26, TARRED, "beam1", col=.85, arris=.02)
    M.hull([q(u, z, o) for u in (-2.2, -W/2-.02) for z in (0, 3.6) for o in (-.27, .27)])
    M.hull([q(u, z, o) for u in (W/2+.02, 2.2) for z in (0, 3.6) for o in (-.27, .27)])


# where each of the nine lies: x, y, the way his head points. The salt has grown over them
NINE = [(-25.6, 5.0, .3), (-23.6, 5.35, 2.7), (-21.3, 5.0, .1), (-19.4, 5.3, 1.3), (-17.4, 4.6, 2.2), (-16.4, 2.6, 1.7), (-25.2, -3.2, 3.0), (-22.0, -3.35, .1), (-19.0, -3.3, 2.9)]


def shrouds(M, g):
    """The salt that has grown round each of the nine: a low white bed of crust with the shape of someone in it, open where the bones lie."""
    for i, (x, y, a) in enumerate(NINE):
        z = floor_at(x, y, 1.6)
        c, s = math.cos(a), math.sin(a)
        U = np.linspace(-1, 1, 11)
        G = []
        for t in np.linspace(0, math.tau, 19):
            row = []
            for k, h in ((1., -.04), (.86, .09), (.66, .13), (.48, .045), (.02, .03)):
                u, v = 1.08*k*math.cos(t), (.44+.07*math.cos(t)+.06*math.sin(3*t+i))*k*math.sin(t)
                row.append((x+c*u-s*v, y+s*u+c*v, z+h*(1+.35*math.sin(2*t+i))))
            G.append(row)
        G[-1] = G[0]
        G = np.array(G)
        up = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2]
        M.grid(CRUST, G, G[..., :2]/3., np.array([.7, .95, 1., .85, .8])[None].repeat(19, 0), True, flip=bool(up < 0))
        salt.cubes(M, [(x+c*u-s*v, y+s*u+c*v, z+.03, g.uniform(.04, .14)) for u, v in zip(g.uniform(-1.1, 1.1, 14), g.choice((-1, 1), 14)*g.uniform(.38, .55, 14))], g, tint=(1., 1., .98))


def bent_props(M, R, g):
    """What held the walled gallery's roof, and did not."""
    for x, l, sag in ((-24.6, .1, .1), (-21.4, .3, .5), (-18.2, .2, .25)):
        y0, y1 = -3.75, 5.15
        a, b = np.array([x, y0, floor_at(x, y0+.1, 1.6)-.05]), np.array([x+R.uniform(-.2, .2), y1, floor_at(x, y1, 2.4)-.1])
        ta, tb = np.array([x, y0+.05, 3.35]), np.array([b[0]+l*.4, y1-l, 3.25])
        for p, q in ((a, ta), (b, tb)):
            cracked(M, p, p+(q-p)*(.52 if p is a else .60)+[l*.45, l*.35 if p is a else -l*.35, 0], q, .26, .26, O, "beam0", .022, .72, int(-x))
            fur(M, *p[:3], .18, g, .55)
            M.hull([v+[i*.13, j*.13, 0] for v in (p, q) for i in (-1, 1) for j in (-1, 1)])
        cracked(M, ta+[0, -.2, .14], ta+(tb-ta)*(.5+.1*l)+[0, 0, .14-sag*.4], tb+[0, .2, .14], .28, .30, O, "beam1", .024, .7, int(-x)+3)
    a, b = np.array([-22.9, 5.4, .9]), np.array([-20.2, 4.3, .62])                      # one lies where it fell
    craft.member(M, a, b, .26, .26, O, "beam0", col=.75, arris=.02)
    craft.member(M, (-19.4, 5.6, 2.3), (-17.2, 5.0, .62), .22, .22, O, "beam1", col=.7, arris=.02)


def nest(M, g):
    """The crab's bed: salt crushed small and pushed up in a ring by what turns round in it."""
    x, y, z = LAIR
    A = np.linspace(0, math.tau, 25)
    G = np.array([[(x+.2+r*(1+.06*math.sin(3*a))*math.cos(a), y+.4+.86*r*math.sin(a), floor_at(x+.2+r*math.cos(a), y+.4+.86*r*math.sin(a), 1.8)+h*(.82+.18*math.sin(a-1.1+math.pi)) + (.0 if h else -.10)) for a in A] for r, h in ((2.62, 0), (2.3, .22), (1.98, .36), (1.66, .17), (1.2, .09), (.02, .07))])
    G[:, -1] = G[:, 0]
    up = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2]
    M.grid(CRUST, G, G[..., :2]/3., np.array([.62, .82, .95, .8, .7, .7])[:, None].repeat(25, 1), True, flip=bool(up < 0))
    s = []
    for a in g.uniform(0, 6.28, 90):
        r = g.normal(1.92, .13)
        s.append((x+.2+r*math.cos(a), y+.4+.86*r*math.sin(a), floor_at(x+.2+r*math.cos(a), y+.4+.86*r*math.sin(a), 1.8)+.33*(.82-.18*math.sin(a-1.1))-.03, g.uniform(.05, .15)))
    salt.cubes(M, s, g, mat=CRUST, tint=(.88, .86, .83))


ENDS = dict(shaft=(16.5, -4.75, 9.0, math.pi/2), older=(-47.3, 33.6, 3.0, math.pi), hole=(-43.9, -.75, .68, math.pi+.3))      # the three ways out: where, and the way one goes


def ends(M, R):
    """The three ways out: a frame, and the pale day in it."""
    for k, (x, y, z, a) in ENDS.items():
        d, s = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        p = np.array([x, y, z])
        w, h = (1.0, 2.35) if k != "hole" else (1.5, 2.7)
        if k != "hole":
            for q in (-1, 1):
                craft.member(M, p+s*q*(w+.12)-[0, 0, .1], p+s*q*(w+.12)+[0, 0, h], .24, .24, TARRED if k == "shaft" else O, "beam0", up=tuple(d), col=.85, arris=.02)
            craft.member(M, p-s*(w+.5)+[0, 0, h+.13], p+s*(w+.5)+[0, 0, h+.13], .28, .28, TARRED if k == "shaft" else O, "beam1", col=.85, arris=.02)
        e = [p+d*.30-s*(w+.6)-[0, 0, .2], p+d*.30+s*(w+.6)-[0, 0, .2], p+d*.30+s*(w+.6)+[0, 0, h+.7], p+d*.30-s*(w+.6)+[0, 0, h+.7]]
        if np.cross(e[1]-e[0], e[2]-e[0]) @ d > 0:
            e = e[::-1]
        M.quad(TAR, *e, [(.05, .92), (.0505, .92), (.0505, .9205), (.05, .9205)], (.012, .013, .014))


THROW = dict(state=dict(state=142289973066397282095750656655833066317, inc=141594020766391051164819261345714058667), has_uint32=1, uinteger=2178997413)      # the throw of the rubble that was looked at and found good; the crust has dice of its own


def dulled(V, T, rounds=3):
    """The rock without the thin blades that cutting it down to few facets leaves: where two sides of a point look away from each other, the point goes back among its neighbours."""
    key, idv = np.unique(V.round(3), axis=0, return_inverse=True)
    idv = idv.reshape(-1)
    P, F = np.zeros((len(key), 3)), idv[T]
    P[idv] = V
    e = np.concatenate((F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]))
    for _ in range(rounds):
        u = unit(np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]))
        s, c = np.zeros_like(P), np.zeros(len(P))
        for k in range(3):
            np.add.at(s, F[:, k], u)
            np.add.at(c, F[:, k], 1)
        thin = np.linalg.norm(s, axis=1)/np.maximum(c, 1) < .45
        w, m = np.zeros_like(P), np.zeros(len(P))
        for a, b in ((0, 1), (1, 0)):
            np.add.at(w, e[:, a], P[e[:, b]])
            np.add.at(m, e[:, a], 1)
        P = np.where(thin[:, None], .35*P+.65*w/np.maximum(m, 1)[:, None], P)
    return P[idv]


def pieces():
    """{piece: Mesh}, all in the mine's own metres."""
    q, U = rock()
    out = {}
    LAMPS.clear()
    V, T, col = q["V"], q["T"], q["col"]
    V = dulled(V, T)
    m = V[T].mean(1)
    side = (m[:, 0]-(-10.6))*np.cos(.72)*1.+(m[:, 1]-6.6)*-np.sin(.72)*1. > 0
    pool = np.where(m[:, 1] > 2., side, m[:, 0] > -12.)
    bur = ~pool & np.where(m[:, 0] > -26., m[:, 1] < 8.5, m[:, 1] < 12.6)
    fn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    floor_ = (fn[:, 2] > .86*np.linalg.norm(fn, axis=1)) & (m[:, 2] > .3) & ~((np.hypot(m[:, 0]+36, m[:, 1]-27.5) < 5.6))
    idv = np.unique(V.round(3), axis=0, return_inverse=True)[1].reshape(-1)
    ids = idv[T[floor_]]      # a level step on a wall is rock: floor is what one can walk on from facet to facet
    joined = connected_components(coo_matrix((np.ones(2*len(ids)), (ids[:, :2].ravel(), ids[:, 1:].ravel())), shape=(len(V), len(V))), directed=False)[1][ids[:, 0]]
    floor_[floor_] = np.bincount(joined, np.linalg.norm(fn[floor_], axis=1)/2)[joined] > 4.
    c = np.flatnonzero(floor_)                              # nor on a lump that stands up from it
    near = cKDTree(m[c, :2]).query_ball_point(m[c, :2], 1.3)
    floor_[c] = [m[t, 2] < np.median(m[q, 2])+.14 for t, q in zip(c, near)]
    lie = fn[:, 2] > .55*np.linalg.norm(fn, axis=1)
    side = np.sort(np.stack([idv[T], idv[np.roll(T, -1, 1)]], -1), -1).reshape(-1, 2)            # who shares an edge with whom
    order = np.lexsort(side.T)
    pair = np.flatnonzero((side[order[1:]] == side[order[:-1]]).all(1))
    pa, pb = order[pair]//3, order[pair+1]//3
    tree = cKDTree(m[c, :2])
    d_, q_ = tree.query(m[:, :2], 8)
    level = np.median(m[c, 2][q_], 1)
    for _ in range(4):                                      # the edge of the floor runs clean: no flap of rock lies on it, and no tooth of floor stands in the rock
        w = np.bincount(np.r_[pa, pb], np.r_[floor_[pb], floor_[pa]], len(T))
        floor_ = (floor_ & (w > 1)) | (~floor_ & (w > 1) & lie & (m[:, 2] < level+.16) & (d_[:, 0] < .8))
    both = floor_[pa] & floor_[pb]                          # what that has cut loose, or left touching at a corner, is rock again
    joined = connected_components(coo_matrix((np.ones(both.sum()), (pa[both], pb[both])), shape=(len(T), len(T))), directed=False)[1]
    floor_ &= np.bincount(joined, np.linalg.norm(fn, axis=1)/2*floor_)[joined] > 4.
    for a, b in zip(STAIR, STAIR[1:]):                          # and none beside the steps, which are cut from the rock
        d, L = np.subtract(b, a)[:2], math.dist(a[:2], b[:2])
        if abs(b[2]-a[2]) > .5:
            t = ((m[:, :2]-a[:2])@d)/L**2
            floor_ &= ~((t > -.03) & (t < 1.03) & (np.abs((m[:, 0]-a[0])*d[1]-(m[:, 1]-a[1])*d[0])/L < 3.) & (np.abs(m[:, 2]-a[2]-t*(b[2]-a[2])) < 1.8))
    lower = np.where(floor_[pa], m[pb, 2]-m[pa, 2], m[pa, 2]-m[pb, 2]) < .02
    cut = (floor_[pa] != floor_[pb]) & ~lower               # not where the floor breaks off over the pool
    ends_ = side[order[pair[cut]]]                          # where floor meets rock
    where = np.zeros((idv.max()+1, 3))
    where[idv] = V
    seam = where[ends_]
    for n, k in (("MinePool", pool), ("MineGalleries", ~pool & ~bur), ("MineBurrow", bur)):
        M = out[n] = mesh.Mesh()
        low = k & floor_
        salt.lay(M, V, T[k & ~low], col, 4., calm=3)
        if low.any():                                       # trodden: small salt and silt, pressed smooth
            salt.lay(M, V, T[low], np.clip(col*(.62, .60, .58), 0, 1), 4., mat=FLOOR)
    g = np.random.default_rng(12)
    g.bit_generator.state = {**g.bit_generator.state, **THROW}
    M = out["MineCrust"] = mesh.Mesh()
    rims(M, np.random.default_rng(12))
    M = out["MineStair"] = mesh.Mesh()
    stairs(M)
    M = out["MineLanding"] = mesh.Mesh()
    R = rand("mine landing")
    landing(M, R, g)
    M = out["MineShaft"] = mesh.Mesh()
    shaft(M, R, g)
    M = out["MineTimber"] = mesh.Mesh()
    sets(M, rand("mine sets"), g)
    ends(M, R)
    for p, w in (((-9.9, 7.75, 2.05), (.62, -.55)), ((-18.9, 11.35, 1.95), (.1, 1.)), ((-24., 12.75, 2.0), (-.2, 1.)), ((15.2, -7.4, 10.7), (1., .1)), ((8.6, -16.35, 7.1), (0., 1.)), ((2.4, -15.9, 5.9), (0., 1.)), ((-5.9, -12.9, 4.2), (.2, 1.))):
        o = unit(np.array([*w, 0.]))                        # up against the rock, wherever it is there
        c = np.array(p)+o*.5
        t = min(U.reach(c+[0, 0, h], -o, 2.) for h in (.0, .14, .28))
        lamp(M, g, c-o*(t-.21), w)
    M = out["MineBroken"] = mesh.Mesh()
    broken(M, g)
    dice, foot = np.random.default_rng(5), []               # and what crumbles from the wall, all along its foot
    for a, b in seam:
        for _ in range(dice.poisson(math.dist(a, b)*2.6*(1+.9*math.sin(a[0]*1.7+a[1]*1.3)))):
            p = a+(b-a)*dice.random()+[*dice.normal(0, .07, 2), 0]
            foot.append((*p[:2], p[2]-.02, float(np.clip(abs(dice.normal(0, .13)), .06, .34))))
    salt.cubes(M, foot, dice)
    M = out["MineFace"] = mesh.Mesh()
    face(M, rand("mine face"), g)
    M = out["MineWall"] = mesh.Mesh()
    rough_wall(M, rand("mine wall"), g)
    M = out["MineNine"] = mesh.Mesh()
    shrouds(M, g)
    bent_props(M, rand("mine props"), g)
    M = out["MineNest"] = mesh.Mesh()
    nest(M, g)
    import yard
    import mine_solid
    H, B = mine_solid.blocks()
    for c, put in [*((np.mean(h, 0), ("hulls", h)) for h in H), *((b[:3], ("boxes", list(map(float, b)))) for b in B)]:
        side = (c[0]+10.6)*math.cos(.72)-(c[1]-6.6)*math.sin(.72) > 0 if c[1] > 2. else c[0] > -12.
        n = "MinePool" if side else "MineBurrow" if c[1] < (8.5 if c[0] > -26. else 12.6) else "MineGalleries"
        getattr(out[n], put[0]).append(np.asarray(put[1], float) if put[0] == "hulls" else put[1])
    out["GalleryDoor"] = yard.leaf(1.18, 2.18, TARRED, seed=9)
    return out


def standing(names):
    """(piece, x, y, turn, z) inside."""
    x, y, a = DOOR
    s = np.array([-math.sin(a), math.cos(a)])
    p = np.array([x, y])-s*.59-np.array([math.cos(a), math.sin(a)])*.16
    return [(k, 0., 0., 0., 0.) for k in names if k != "GalleryDoor"]+[("GalleryDoor", *p, a+math.pi/2, .39)]


VIEWS = dict(pool=((-7.6, -3.6, 2.15), (3.2, 1.6, 2.6), 16), window=((-4.0, -9.1, 4.65), (-.7, 0, 1.9), 18), stair=((9.6, -13.6, 7.2), (15.8, -8.6, 9.6), 18), stair2=((6.8, -15.0, 7.3), (-3, -14, 3.6), 18), ledge=((-7.6, 3.0, 2.1), (2, -3.2, 2.2), 16),
             gallery=((-9.3, 5.35, 1.75), (-17.5, 12., 1.55), 18), face=((-18.8, 19.2, 2.2), (-14.8, 22.8, 1.5), 16), older=((-33.4, 23.6, 2.9), (-37.4, 30.4, 3.6), 15), older2=((-39.2, 31.4, 4.7), (-34., 24.6, 2.2), 15), lair=((-31.3, 8.0, 2.0), (-32.5, 3.4, .8), 15),
             burrow=((-43., -.4, 2.2), (-34, 3.6, 1.6), 18), wall=((-30.4, 3.2, 1.9), (-26.6, 1.8, 1.6), 17), nine=((-25.7, .9, 2.0), (-17., 1.6, 1.3), 15), chest=((-19.5, -.8, 2.1), (-25.8, 3.6, 1.2), 15),
             bin=((-6.0, .9, 2.15), (-8.4, 3.3, .9), 16), bench=((-15.4, 21.9, 2.3), (-17.8, 19.9, 1.), 16), props=((-17.2, 11.6, 2.2), (-20.6, 13.1, .8), 16), plan=((-15, 9, 75), (-15, 9.01, 0), 24))


if __name__ == "__main__":
    import time
    t = time.time()
    q, U = rock()
    print(len(q["T"]), "faces of rock", round(time.time()-t, 1), "s")
    P = pieces()
    for k, m in P.items():
        print(k, m.count)
    print("all", sum(m.count for m in P.values()), round(time.time()-t, 1), "s")
