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
        R[-1] *= .45
    cover.bundle(m, L, R, P.skin, tie=.9, sides=7, seed=seed, row="bone", col=BONE*np.random.default_rng(seed).uniform(.82, 1.), rope=0, pinch=.98)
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


def skull(P, l=2.6, seed=0, gape=.42, teeth=True):
    """The long skull of a swamp leviathan, snout along +y, lying with its jaw on z = 0: brow horns, deep sockets, teeth."""
    m, g = Mesh(), np.random.default_rng(seed)
    # half widths and heights along its length, back to snout
    T = np.array([0, .10, .22, .36, .50, .66, .82, .94, 1.])
    W = np.array([.20, .29, .34, .30, .215, .165, .150, .135, .04])*l
    H = np.array([.16, .235, .255, .225, .150, .110, .098, .080, .03])*l
    n = 14
    for low in (False, True):
        t = T if not low else np.array([.08, .2, .36, .5, .66, .82, .94, 1.])
        w = np.interp(t, T, W)*(1. if not low else .86)
        h = np.interp(t, T, H)*(1. if not low else .40)
        rows, uv, col = [], [], []
        tilt = gape*l*.30
        for i, q in enumerate(t):
            y = l*q
            base = .20*l*.5+tilt*q*.55 if not low else .10
            ring = []
            for j in range(n+1):
                a = math.pi*j/n
                c, s = math.cos(a), math.sin(a)
                k = math.copysign(abs(c)**.8, c)
                z = s**.85*h[i]
                if not low:
                    brow = math.exp(-((q-.30)/.06)**2)*math.exp(-((abs(c)-.62)/.22)**2)
                    eye = math.exp(-((q-.40)/.055)**2)*math.exp(-((abs(c)-.80)/.20)**2)
                    z += (.055*brow-.02*eye)*l
                    k *= 1-.34*eye+.06*brow
                    nose = math.exp(-((q-.90)/.035)**2)*math.exp(-((abs(c)-.45)/.2)**2)
                    z -= .03*nose*l
                    dark = 1-.80*eye-.6*nose
                else:
                    z, dark = -s**.9*h[i], .85
                ring.append(V(k*w[i], y, base+z))
                col.append(BONE*dark*(.92+.08*math.sin(q*30+j)))
            rows.append(ring)
            uv.append([(y/2, P.skin.v("bone", .05+.9*abs((j/5) % 2-1))) for j in range(n+1)])
        G = np.array(rows)
        C = np.array(col).reshape(len(t), n+1, 3)
        m.grid(P.skin.mat, G, np.array(uv), C, True, flip=not low)
        inner = G*[.90, 1, 1]+[0, 0, -.03 if not low else .03]
        m.grid(P.skin.mat, inner, np.array(uv), C*.32, True, flip=low)
        for e in range(2):                                  # the rim's thickness
            j = 0 if e == 0 else n
            for i in range(len(t)-1):
                q = [G[i, j], G[i+1, j], inner[i+1, j], inner[i, j]]
                craft._quad(m, P.skin.mat, q, [(i*.1, P.skin.v("bone", .2)), (i*.1+.1, P.skin.v("bone", .2)), (i*.1+.1, P.skin.v("bone", .3)), (i*.1, P.skin.v("bone", .3))], BONE*.7, [Z*(1 if low else -1)]*4)
                if teeth and i > 1:
                    for r in np.linspace(.15, .85, 2 if i < len(t)-2 else 1):
                        p = G[i, j]*(1-r)+G[i+1, j]*r
                        d = Z*(1 if low else -1)*l*g.uniform(.045, .085)*(1.3 if i % 2 else 1)
                        cover.bundle(m, [p-d*.3, p+d*.4+V(0, .012*l, 0), p+d+V(0, .0, 0)], [.013*l, .010*l, .001], P.skin, tie=2, sides=5, row="bone", col=(1., .97, .86), rope=0, pinch=1.)
    for s in (-1, 1):                                       # horns swept back from the brow
        b = V(s*.22*l, .24*l, .42*l)
        cover.bundle(m, [b-V(0, -.05*l, .06*l), b+V(s*.10*l, -.08*l, .06*l), b+V(s*.20*l, -.26*l, .05*l), b+V(s*.22*l, -.46*l, -.04*l)], [.060*l, .052*l, .034*l, .006], P.skin, tie=.5, sides=7, row="horn", col=(1., .96, .9), rope=0, pinch=.96, seed=seed)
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
