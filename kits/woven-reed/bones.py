"""Bone: the ribs of something that swam, its back, its skull, a jaw stood on end. The sheet is sheets/hide.py, rows bone and horn."""
import functools
import math
from pathlib import Path

import numpy as np

from lite import beasts, cover, craft, sculpt
from lite.mesh import Mesh

unit, TAU = craft.unit, math.tau
MADE = str(Path(__file__).resolve().parent/"made")
Z = np.array([0, 0, 1.])
BONE = np.array((.90, .86, .76))


def V(*q): return np.array(q, float)


@functools.lru_cache(4)
def _painted(name):
    """A great carved piece for the bone's own sheet: its corners, their smooth normals, where each face lies on the sheet, and the colours of its bake held by its points. A sheet cut into as many
    islands as a skull has hollows draws an edge at every one of them; this draws none."""
    from PIL import Image
    Q, N, U = (np.asarray(q, float).reshape(-1, k) for q, k in zip(sculpt._figure(MADE, "beast", name), (3, 3, 2)))
    im = np.asarray(Image.open(MADE+"/beast_d.jpg").convert("RGB"), float)/255
    im = np.where(im <= .04045, im/12.92, ((im+.055)/1.055)**2.4)
    h, w = im.shape[:2]
    mid = U.reshape(-1, 3, 2).mean(1, keepdims=True)
    E = (U.reshape(-1, 3, 2)*.55+mid*.45).reshape(-1, 2)          # a little in from each corner, off the gaps
    C = im[np.clip(((1-E[:, 1])*h).astype(int), 0, h-1), np.clip((E[:, 0]*w).astype(int), 0, w-1)]
    _, same = np.unique(np.round(np.asarray(Q)*2000).astype(int), axis=0, return_inverse=True)
    same, n = same.ravel(), same.max()+1
    mean = lambda X: np.stack([np.bincount(same, X[:, j], n)/np.bincount(same, minlength=n) for j in range(X.shape[1])], 1)[same]
    n_ = mean(np.asarray(N)); n_ /= np.maximum(np.linalg.norm(n_, axis=1, keepdims=True), 1e-9)
    for _ in range(2): C = mean(C*.5+np.repeat(C.reshape(-1, 3, 3).mean(1), 3, 0)*.5)
    T = np.asarray(Q).reshape(-1, 3, 3)
    face = np.abs(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])).argmax(1)
    ax = np.array([(1, 2), (0, 2), (1, 0)])[face]
    uv = np.stack([np.take_along_axis(T, ax[:, None, j:j+1].repeat(3, 1), 2)[..., 0] for j in (0, 1)], -1).reshape(-1, 2)/2.+np.repeat(np.array([.1, .43, .71])[face], 3)[:, None]
    C = C/np.array([.533, .437, .258])                      # over the sheet's own mean
    L = C.mean(1, keepdims=True)/np.median(C.mean(1))
    return np.asarray(Q), n_, uv, C*np.clip(L, .05, 1.15)**1.1          # what lies deep is darker still: a socket is read by its dark


def _laid(m, P, name, R, at, k, col=1., wide=1.):
    """A carved piece (carve.py beast) turned by R, k times its size."""
    big = name in ("skull", "jaw")
    Q, N, U, *C = _painted(name) if big else sculpt._figure(MADE, "beast", name)
    S = V(wide, 1, 1)*k
    n = (N/S) @ R.T
    p = (Q*S) @ R.T+at
    m.tris(P.bone.mat if big else P.beast, p, U, np.clip(C[0]*col, 0, 1.2) if big else np.broadcast_to(np.asarray(col, float)*np.ones(3), p.shape), n/np.linalg.norm(n, axis=-1, keepdims=True))
    return p


def rib(m, P, foot, top, bow=.5, r=.15, seed=0, broken=1., n=13):
    """One rib from its foot in the mud up to the spine: bowed out, flat as a rib is, knuckled at its head, no two of one thickness. broken: how much of it is left, from the foot."""
    a, b = np.asarray(foot, float), np.asarray(top, float)
    g = np.random.default_rng(seed+4)
    o = unit(V(*(a-b)[:2], 0))
    side = np.cross(o, Z)
    t = np.linspace(0, broken, n)
    way = g.uniform(-.10, .10)
    L = np.array([a+(b-a)*q**1.35+Z*(b-a)[2]*(q-q**1.35)+o*bow*math.sin(math.pi*min(1, q*1.05))**.9+side*way*math.sin(q*2.6+seed) for q in t])
    R = r*(.66+.50*np.sin(math.pi*np.clip(t*.9+.08, 0, 1)))*(1+.07*np.sin(t*17+seed)+.05*np.sin(t*41+2*seed))*g.uniform(.90, 1.08)
    tone = BONE*g.uniform(.80, 1.)
    if broken < 1:
        R[-1] *= .62
        d_ = unit(L[-1]-L[-2])
        for k_ in range(11):                                # snapped, not sawn: long splinters, no two of a length
            a_ = k_*TAU/11+g.uniform(-.3, .3)
            e_ = V(math.cos(a_), math.sin(a_), 0)*R[-1]*.62
            beasts.bone(m, [L[-1]-d_*.14+e_, L[-1]+d_*g.uniform(.05, .16)+e_*.85, L[-1]+d_*g.uniform(.10, .30)+e_*.7], [R[-1]*.40, R[-1]*.30, .012], P.bone, sides=5, flat=.7, col=tone*g.uniform(.55, .95), seed=seed+k_)
    for q in ((.39+.06*math.sin(seed), .76) if broken==1 else ()):                                # lashed to what stands behind it, wherever there is that much of it
        i = int(q/broken*(n-1)) if q < broken*.95 else 0
        if i:
            craft.bind(m, L[i], L[i+1]-L[i-1] if i+1 < n else L[i]-L[i-1], R[i]*1.13, 5, P.fibre, .022, sides=12, col=.8)
    beasts.bone(m, L, R*1.12, P.bone, sides=12, flat=.93, knob=(None, 1.35 if broken == 1 else None), col=tone, seed=seed, up=side)
    return L


def spine(m, P, path, r=.30, seed=0, every=.62):
    """A back of carved joints along a path, each with its spur up and its two wings, the worn cushion seen between them."""
    P_ = np.asarray(path, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
    n = max(2, round(s[-1]/every))
    g = np.random.default_rng(seed)
    at = lambda t: V(*[np.interp(t, s, P_[:, k]) for k in range(3)])
    for i in range(n):
        a, b = at(s[-1]*(i+.02)/n), at(s[-1]*(i+.98)/n)
        k = r*g.uniform(.94, 1.06)*(.42+.58*math.sin(math.pi*(i+.5)/n)**.45)/.27
        f = unit(b-a)
        x = unit(np.cross(f, Z))+Z*g.normal(0, .05)
        x = unit(x-f*(x @ f))
        R = np.stack([x, f, np.cross(x, f)], 1)
        long = np.linalg.norm(b-a)/.56
        _laid(m, P, "joint", R @ np.diag([k, long, k]), (a+b)/2, 1., g.uniform(.84, 1.02))


def skull(P, l=2.6, seed=0, gape=.42, teeth=True):
    """The long skull of a swamp leviathan, carved (carve.py), snout along +y, lying with its jaw on z = 0. gape: how far its mouth stands open. Under 1.5 m it is the small one, its jaw shut."""
    m = Mesh()
    k = l/2.6
    if l < 1.5:
        _laid(m, P, "little", np.eye(3), V(0, 0, .15*l), k, .95)
    else:
        a = gape*.42
        c, s = math.cos(a), math.sin(a)
        _laid(m, P, "jaw", np.eye(3), V(0, 0, .03*l), k, .92)
        _laid(m, P, "skull", np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), V(0, 0, .135*l), k, 1.)
    m.solid((0, l*.45, l*.2), (l*.55, l*.9, l*.42))
    return m


def jaw(P, h=6.5, wide=3.4, seed=0):
    """Two jawbones stood on end that meet at the top: an arch to pass under."""
    m = Mesh()
    for s in (-1, 1):
        t = np.linspace(0, 1, 15)
        L = [V(s*wide/2*(1-q**2.6)*(1+.22*math.sin(math.pi*q)), .25*math.sin(q*3), -.4+(h+.4)*q) for q in t]
        beasts.bone(m, L, [.30*(1.05-.62*q) for q in t], P.bone, sides=10, flat=.8, col=BONE, seed=seed+s)
        for a, b in zip(L[::3], L[3::3]):
            m.hull(np.array([p+d for p in (a, b) for d in (V(.2, 0, 0), V(-.2, 0, 0), V(0, .2, 0), V(0, -.2, 0))]))
    craft.lashing(m, V(0, .03, h-.32), Z, .42, .40, 6, .022, P.fibre)
    return m
