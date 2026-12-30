"""Bone: the ribs of something that swam, its back, its skull, a jaw stood on end. The sheet is sheets/hide.py, rows bone and horn."""
import math

import numpy as np

from lite import cover, craft
from lite.mesh import Mesh

unit, TAU = craft.unit, math.tau
Z = np.array([0, 0, 1.])
BONE = np.array((.90, .86, .76))


def V(*q): return np.array(q, float)


def rib(m, P, foot, top, bow=.5, r=.15, seed=0, broken=1., n=13):
    """One rib from its foot in the mud up to the spine: bowed out, thick in the middle, flattened. broken: how much of it is left, from the foot."""
    a, b = np.asarray(foot, float), np.asarray(top, float)
    o = unit(V(*(a-b)[:2], 0))
    t = np.linspace(0, broken, n)
    L = np.array([a+(b-a)*q**1.35+Z*(b-a)[2]*(q-q**1.35)+o*bow*math.sin(math.pi*min(1, q*1.05))**.9 for q in t])
    R = r*(.62+.55*np.sin(math.pi*np.clip(t*.9+.08, 0, 1)))
    if broken < 1:
        R[-1] *= .55
        d_, g_ = unit(L[-1]-L[-2]), np.random.default_rng(seed+4)
        for k_ in range(5):                                 # snapped, not sawn: long splinters, no two of a length
            a_ = k_*TAU/5+g_.uniform(-.3, .3)
            e_ = V(math.cos(a_), math.sin(a_), 0)*R[-1]*.55
            cover.bundle(m, [L[-1]-d_*.12+e_, L[-1]+d_*g_.uniform(.08, .20)+e_*.8, L[-1]+d_*g_.uniform(.24, .55)+e_*.4], [R[-1]*.60, R[-1]*.38, .004], P.skin, tie=9, sides=5, row="bone", col=BONE*g_.uniform(.6, .95), rope=0, pinch=1.)
    for q in (.42, .60, .78):                                # lashed to what stands behind it, wherever there is that much of it
        i = int(q/broken*(n-1)) if q < broken*.95 else 0
        if i:
            craft.bind(m, L[i], L[i+1]-L[i-1] if i+1 < n else L[i]-L[i-1], R[i]*1.02, 5, P.fibre, .019, sides=10, col=.8)
    cover.bundle(m, L, R, P.skin, tie=.45, sides=12, seed=seed, row="bone", col=BONE*np.random.default_rng(seed).uniform(.82, 1.), rope=0, pinch=.98)
    return L


def spine(m, P, path, r=.30, seed=0, every=.62):
    """A back of knuckled bones along a path, each with its spur up and its two wings."""
    P_ = np.asarray(path, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
    n = max(2, round(s[-1]/every))
    g = np.random.default_rng(seed)
    at = lambda t: V(*[np.interp(t, s, P_[:, k]) for k in range(3)])
    for i in range(n):
        a, b = at(s[-1]*(i+.06)/n), at(s[-1]*(i+.94)/n)
        k = r*g.uniform(.92, 1.06)*(.30+.70*math.sin(math.pi*(i+.5)/n)**.45)
        f, x, y = craft.frame(a, b)
        craft.turned(m, a, b-a, [(0, k*1.0), (np.linalg.norm(b-a)*.25, k*.80), (np.linalg.norm(b-a)*.75, k*.80), (np.linalg.norm(b-a), k*1.0)], P.skin, "bone", sides=8, col=.86)
        c = (a+b)/2
        for d, l, w in ((y, 2.0, .34), (x*.95+y*.12, 1.7, .26), (-x*.95+y*.12, 1.7, .26)):
            d = unit(d-f*.35)
            cover.bundle(m, [c+d*k*.6, c+d*k*(.6+l*.5), c+d*k*(.6+l)], [k*w*1.25, k*w, k*w*.45], P.skin, tie=2., sides=5, row="bone", col=BONE*.95, rope=0, pinch=.98, seed=seed+i)


SOCKETS = ((.375, .76, .066, .34, .017, .075), (.180, .82, .036, .28, .011, .05), (.560, .80, .050, .20, .009, .03), (.905, .50, .022, .20, .007, .03))          # eye, the window behind it, the one before it, nostril: along, across, how long, how wide, rim, depth


def skull(P, l=2.6, seed=0, gape=.42, teeth=True):
    """The long skull of a swamp leviathan, snout along +y, lying with its jaw on z = 0: brow horns, deep sockets, teeth."""
    m, g = Mesh(), np.random.default_rng(seed)
    # half widths and heights along its length, back to snout
    T = np.array([0, .10, .22, .36, .50, .66, .82, .94, 1.])
    W = np.array([.17, .27, .33, .29, .200, .150, .140, .135, .04])*l
    H = np.array([.15, .235, .265, .235, .165, .125, .112, .092, .03])*l
    n = 26 if l > 1.5 else 14
    hump = lambda x, c, w: math.exp(-((x-c)/w)**2)
    hole = lambda x, c, w: math.exp(-((x-c)/w)**4)
    for low in (False, True):
        t = np.linspace(0, 1, 30 if l > 1.5 else 16) if not low else np.linspace(.08, 1, 13)
        w = np.interp(t, T, W)*(1. if not low else .86)
        h = np.interp(t, T, H)*(1. if not low else .62)
        rows, uv, col = [], [], []
        tilt = gape*l*.30
        for i, q in enumerate(t):
            y = l*q
            base = .20*l*.5+.03*l+tilt*q*.55 if not low else .115*l
            ring = []
            for j in range(n+1):
                a = math.pi*j/n
                c, s = math.cos(a), max(0., math.sin(a))
                k = math.copysign(abs(c)**.8, c)
                e = abs(c)
                z, o, dark = s**.85*h[i], 0., .9+.10*math.sin(q*30+j)*math.sin(j*1.7)
                if not low:
                    z += l*(.060*hump(q, .27, .06)*hump(e, .66, .20)+.030*hump(q, .55, .20)*hump(e, .0, .16)+.022*hump(q, .93, .04)*hump(e, .30, .22))          # brow, the ridge of its nose, the lip
                    eye = hole(q, .375, .070)*hole(e, .76, .24)                     # the sockets, and a window behind and before each
                    back, fore = hole(q, .165, .050)*hole(e, .84, .13), hole(q, .555, .060)*hole(e, .84, .11)
                    nose = hole(q, .895, .030)*hole(e, .42, .16)
                    pit = max(eye, .9*back, .8*fore, .85*nose)
                    o = -.34*eye-.26*back-.20*fore
                    z -= l*(.055*eye+.030*nose+.02*back)
                    k *= 1+.10*hump(q, .27, .05)*hump(e, .8, .25)+.12*hump(q, .40, .10)*hump(e, 1., .10)          # brow and cheek stand out
                    dark *= 1-.95*pit
                    dark *= .80+.20*abs(math.sin(q*13+2*math.sin(j*.9)))**.4*(1 if e > .1 else .9)          # old cracks
                else:
                    z, dark = -s**.9*h[i], .85*dark
                ring.append(V(k*w[i]*(1+o), y, base+z))
                blot = .5+.5*math.sin(q*23+3*math.sin(j*.7+q*9))*math.sin(j*1.1+4*math.sin(q*7))          # rain, blood and green have been into it
                dark *= .60+.44*blot
                stain = V(1., .97, .90)*blot+V(.86, .80, .60)*(1-blot)
                col.append(BONE*stain*V(1., .93, .80)*.92*dark*(.62+.38*min(1, (z+.02*l)/(.10*l)) if not low else .7))
            rows.append(ring)
            uv.append([(y/2, P.skin.v("bone", .05+.9*abs((j/9) % 2-1))) for j in range(n+1)])
        G = np.array(rows)
        C = np.array(col).reshape(len(t), n+1, 3)
        m.grid(P.skin.mat, G, np.array(uv), C, True, flip=not low)
        inner = G*[.90, 1, 1]+[0, 0, -.03 if not low else .03]
        m.grid(P.skin.mat, inner, np.array(uv), C*.32, True, flip=low)
        if not low:                                         # the sockets are holes: what lies inside each rim is taken out of the bone, outside and in
            for k_ in (-1, -2):
                p_, *more = m.parts[P.skin.mat][k_]
                c_ = np.asarray(p_).reshape(-1, 3, 3).mean(1)
                q_ = c_[:, 1]/l
                a_ = np.arccos(np.clip((np.abs(c_[:, 0])/np.maximum(np.interp(q_, T, W)*(1. if k_ == -2 else .9), 1e-3)), 0, 1)**(1/.8))
                keep = np.ones(len(c_), bool)
                for q0, e0, qa, ab, *_ in SOCKETS:
                    keep &= ((q_-q0)/(qa*.92))**2+((a_-math.acos(e0))/(ab*.92))**2 > 1
                m.parts[P.skin.mat][k_] = tuple(np.asarray(v)[keep] for v in (np.asarray(p_).reshape(-1, 3, 3), *[np.asarray(v).reshape(len(c_), *np.shape(v)[1:]) for v in more]))
        gum = [G[i, j]*V(.985, 1, 1)+Z*(.010*l if not low else -.010*l) for j in (0,) for i in range(1, len(t))]
        for s_ in (1, -1):                                  # the thick edge its teeth are rooted in
            cover.bundle(m, [p*V(s_, 1, 1) for p in gum], [.020*l]*(len(gum)-1)+[.012*l], P.skin, tie=.4, sides=6, row="bone", col=BONE*V(.86, .78, .64), rope=0, pinch=.86, seed=seed+s_)
        if low:                                             # and the chin that joins its two halves
            cover.bundle(m, [V(-.112*l, .93*l, base-.012*l), V(-.07*l, .985*l, base-.02*l), V(0, 1.0*l, base-.022*l), V(.07*l, .985*l, base-.02*l), V(.112*l, .93*l, base-.012*l)], .034*l, P.skin, tie=.3, sides=7, row="bone", col=BONE*V(.9, .82, .68), rope=0, pinch=.95)
        for e in range(2):                                  # the rim's thickness
            j = 0 if e == 0 else n
            for i in range(len(t)-1):
                q = [G[i, j], G[i+1, j], inner[i+1, j], inner[i, j]]
                craft._quad(m, P.skin.mat, q, [(i*.1, P.skin.v("bone", .2)), (i*.1+.1, P.skin.v("bone", .2)), (i*.1+.1, P.skin.v("bone", .3)), (i*.1, P.skin.v("bone", .3))], BONE*.7, [Z*(1 if low else -1)]*4)
                if teeth and (i > (11 if l > 1.5 else 6) and i % 2 or low and i > 3):
                    for r in (.5,):
                        p = G[i, j]*(1-r)+G[i+1, j]*r
                        d = Z*(1 if low else -1)*l*g.uniform(.040, .075)*(1.7 if (i//2) % 4 == 1 else .8)
                        cover.bundle(m, [p-d*.3, p+d*.4+V(0, .012*l, 0), p+d+V(0, .0, 0)], [.013*l, .010*l, .001], P.skin, tie=2, sides=5, row="bone", col=(1., .97, .86), rope=0, pinch=1.)
    top = lambda q, e: (np.interp(q, T, W)*e**.8, l*q, .20*l*.5+.03*l+gape*l*.30*q*.55+math.sqrt(1-e*e)**.85*np.interp(q, T, H))
    for s in (-1, 1):                                       # each socket, the window behind it, and a nostril: a rim of bone round the dark
        for q, e, a_, b_, r, deep in SOCKETS:
            k0 = math.acos(e)
            ring = [V(s, 1, 1)*V(*top(q+a_*math.cos(k), max(.02, math.cos(min(1.5, max(.06, k0+b_*math.sin(k)))))))*V(1.02, 1, 1) for k in np.linspace(0, TAU, 25 if l > 1.5 else 11)]          # the rim lies on the bone all the way round
            c = np.mean(ring[:-1], 0)
            n_ = unit(V(s*(e**1.2+.25), .05, math.sqrt(1-e*e)+.10))
            cover.bundle(m, ring, r*l*.48, P.skin, tie=9, sides=6, row="bone", col=BONE*V(1., .93, .80)*.80, rope=0, pinch=.94, seed=seed+int(q*99))
            low = c-n_*deep*l*1.5
            for u0, u1 in zip(ring, ring[1:]):              # the dark of it, a bowl
                t = [low, u0, u1]
                for t in (t, t[::-1]):
                    m.tris(P.skin.mat, t, [(.1, P.skin.v("bone", .5)), (.12, P.skin.v("bone", .4)), (.12, P.skin.v("bone", .6))], np.array([[.02]*3, [.20, .17, .13], [.20, .17, .13]]) if t[0] is low else np.array([[.20, .17, .13], [.20, .17, .13], [.02]*3]))
        b = V(s*.20*l, .22*l, .30*l)                        # horns swept back from the brow
        cover.bundle(m, [b-V(s*.05*l, 0, .06*l), b+V(s*.06*l, -.04*l, .03*l), b+V(s*.17*l, -.12*l, .09*l), b+V(s*.25*l, -.10*l, .20*l), b+V(s*.27*l, .02*l, .31*l), b+V(s*.24*l, .13*l, .37*l)], [.056*l, .052*l, .042*l, .029*l, .016*l, .002], P.skin, tie=.22, sides=9, row="horn", col=(2.2, 1.9, 1.5), rope=0, pinch=.93, seed=seed)
    m.solid((0, l*.45, l*.2), (l*.55, l*.9, l*.42))
    return m


def jaw(P, h=6.5, wide=3.4, seed=0):
    """Two jawbones stood on end that meet at the top: an arch to pass under."""
    m = Mesh()
    for s in (-1, 1):
        t = np.linspace(0, 1, 15)
        L = [V(s*wide/2*(1-q**2.6)*(1+.22*math.sin(math.pi*q)), .25*math.sin(q*3), -.4+(h+.4)*q) for q in t]
        cover.bundle(m, L, [.30*(1.05-.62*q) for q in t], P.skin, tie=1.2, sides=8, seed=seed+s, row="bone", col=BONE, rope=0, pinch=.985)
        for a, b in zip(L[::3], L[3::3]):
            m.hull(np.array([p+d for p in (a, b) for d in (V(.2, 0, 0), V(-.2, 0, 0), V(0, .2, 0), V(0, -.2, 0))]))
    craft.lashing(m, V(0, .03, h-.32), Z, .42, .40, 6, .022, P.fibre)
    return m
