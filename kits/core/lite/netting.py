"""Fishing nets that hang, fall and heap as knotted twine does: let go and settled, not drawn by a formula.

    N = netting.stock('CbNet')                                                     # sheets/net.py fine(): LOOKS cutout=True, two=True, gloss=12, spec=.12
    netting.slung(m, [(0, 0, 2.2), (2.6, 0, 2.3)], N, drop=1.5, rope=FIBRE)        # from two hooks, or from any number along its head: between them it sags
    netting.hammock(m, a, b, c, d, N, sag=.5)                                      # under a roof, by its four corners: what hangs over a hall
    netting.thrown(m, (x, y, z), 1.6, 1.1, N, over=H)                              # over things: H(x, y) is the height of what lies under it. It falls past an edge
    netting.heap(m, (x, y, z), 1.1, .8, N, rope=FIBRE, corks=WOOD)                 # dropped on a floor in folds, its cork line wound over it
    netting.cords(m, P, FIBRE)                                                     # the twine itself, every cord and knot, for one within an arm's length

A net is no cloth. Its meshes are lozenges that close when they are pulled one way and open the other, so it has almost no stiffness across the corner: it necks between its hooks, goes long and
narrow under its own weight, and lies in soft folds close on whatever is under it. That is what `settle` works out, a grid of knots with cords between them, in half a second. Nets in kit
after kit were a lattice over a smooth curved face, which the eye takes for wire. Metres. The twine on the sheet is 4 mm in meshes of 6 cm; `dense` lays it finer."""
import math

import numpy as np

from . import craft

unit = craft.unit


def stock(mat): return craft.Stock(mat, dict(net=(0., 1.)), 1., 'fibre')


def settle(P, rest, pinned, floor=None, steps=260, turns=7, shear=.06, grip=.55, rng=None, bulk=0.):
    """Let a grid of knots P (rows, columns, 3) come to rest: cords of length `rest` (along a column, along a row) between neighbours, which pull and do not push. pinned: a mask of the knots that are
    held. floor(x, y): the height of what is under it, for arrays. shear: how far a mesh resists closing, 0 to 1. bulk: what each layer that lies on another adds to its height."""
    P = np.array(P, float); old = P.copy(); hold = P[pinned].copy(); g = np.array([0, 0, -9.8/60/60]); w = np.where(pinned, 0., 1.)[..., None]; rv, ru = rest; diag = math.hypot(ru, rv)
    pairs = [((slice(k, n-1, 2), slice(None)), (slice(k+1, n, 2), slice(None)), rv, 1.) for n in (P.shape[0],) for k in (0, 1)]+[((slice(None), slice(k, n-1, 2)), (slice(None), slice(k+1, n, 2)), ru, 1.) for n in (P.shape[1],) for k in (0, 1)]
    slant = [((slice(0, -1), slice(0, -1)), (slice(1, None), slice(1, None)), diag), ((slice(0, -1), slice(1, None)), (slice(1, None), slice(0, -1)), diag)] if shear else []
    free = P[..., :2].copy()
    for it in range(steps):
        v = (P-old)*.965; old = P.copy(); P = P+(v+g)*w
        for _ in range(turns):
            for a, b, r, k in pairs:
                n = min(P[a].shape[0], P[b].shape[0]), min(P[a].shape[1], P[b].shape[1]); A, B = P[a][:n[0], :n[1]], P[b][:n[0], :n[1]]; wa, wb = w[a][:n[0], :n[1]], w[b][:n[0], :n[1]]
                d = B-A; L = np.linalg.norm(d, axis=-1, keepdims=True); e = np.maximum(L-r, 0)/np.maximum(L, 1e-9)*k; s = np.maximum(wa+wb, 1e-9); A += d*e*wa/s; B -= d*e*wb/s
            for a, b, r in slant:
                d = P[b]-P[a]; L = np.linalg.norm(d, axis=-1, keepdims=True); e = (L-r*1.0)/np.maximum(L, 1e-9)*shear*.5; P[a] = P[a]+d*e*.5*w[a]; P[b] = P[b]-d*e*.5*w[b]
        if floor is not None:
            z = floor(P[..., 0], P[..., 1])+.004; deep = (P[..., 2] < z-.05)[..., None]; P[..., :2] = np.where(deep, free, P[..., :2]); z = np.where(deep[..., 0], floor(free[..., 0], free[..., 1])+.004, z); free = P[..., :2].copy(); on = P[..., 2] < z          # what hangs past an edge is stopped by its side
            if on.any(): P[..., 2] = np.where(on, z, P[..., 2]); P[..., :2] = np.where(on[..., None], old[..., :2]+(P[..., :2]-old[..., :2])*(1-grip), P[..., :2])
        P[pinned] = hold
    return pile(P, floor, bulk) if bulk else P


def pile(P, floor, bulk):
    """Raise each knot by the layers that lie under it: folds lie on folds."""
    from scipy.ndimage import gaussian_filter
    q = .05; c = np.floor(P[..., :2]/q).astype(int).reshape(-1, 2); z0 = P[..., 2].ravel(); order = np.lexsort((z0, c[:, 1], c[:, 0])); s = c[order]; new = np.r_[True, (np.diff(s, axis=0) != 0).any(1)]
    start = np.maximum.accumulate(np.where(new, np.arange(len(s)), 0)); rank = np.empty(len(s)); rank[order] = np.arange(len(s))-start; return P+np.stack([np.zeros(P.shape[:2])]*2+[bulk*gaussian_filter(rank.reshape(P.shape[:2]), 1.1, mode='nearest')], -1)


def lay(m, P, S, col=1., dense=1., two=False, size=None):
    """The sheet over settled knots, its meshes drawn by how the net hangs. size: its width and depth unsettled, so that the twine goes where the cords went."""
    P = np.asarray(P, float); a, b = P.shape[:2]; W, H = size; U, V = np.meshgrid(np.linspace(0, W, b)*dense, np.linspace(0, H, a)*dense); N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    hang = np.clip(.80+.34*(P[..., 2]-P[..., 2].min())/max(np.ptp(P[..., 2]), .2), .5, 1.1); fold = np.clip(.72+.35*np.abs(N[..., 2])+.25*np.abs(N[..., 1]), .6, 1.05); C = (hang*fold)[..., None]*np.broadcast_to(np.asarray(col, float), 3)
    m.grid(S.mat, P, np.stack([U, V], -1), np.clip(C, 0, 1.2), True)
    if two: m.grid(S.mat, P+[.004, .003, .006], np.stack([U+.47, V+.31], -1), np.clip(C*.7, 0, 1.2), True)


def cords(m, P, fibre, r=.0024, col=1., knots=True, every=1, row=None):
    """The twine itself along the lozenges of a settled net: 6 triangles a cord, 8 a knot. For a net of a square metre before the eye, no more."""
    row = row or ('rope' if 'rope' in fibre.rows else next(iter(fibre.rows))); P = np.asarray(P, float)[::every, ::every]; a, b = P.shape[:2]
    for s in (1, -1):
        for o in range(-(a-1), b) if s > 0 else range(0, a+b-1):
            q = [P[i, j] for i in range(a) for j in ((i+o) if s > 0 else (o-i),) if 0 <= j < b and (i+j) % 2 == (o % 2)]
            if len(q) > 1: craft.rope(m, q, r, fibre, row, sides=3, tail=False, col=col)
    if knots:
        for i in range(a):
            for j in range(b): craft.turned(m, P[i, j]-[0, 0, r*1.7], [0, 0, 1], [(0, r*.6), (r*1.7, r*2.1), (r*3.4, r*.6)], fibre, row, 4, np.asarray(col)*.85, False)


def _rim(m, line, rope, r=.009, col=1., corks=None, every=.28, g=None, lead=None):
    line = np.asarray(line, float); s = np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()]; craft.rope(m, list(line[::2] if len(line) > 24 else line), r, rope, 'rope' if 'rope' in rope.rows else next(iter(rope.rows)), sides=5, tail=True, col=col)
    if corks is not None:
        for t in np.arange(every*.5, s[-1], every):
            p = np.array([np.interp(t, s, line[:, k]) for k in range(3)]); q = np.array([np.interp(min(t+.05, s[-1]), s, line[:, k]) for k in range(3)]); d = unit(q-p) if np.linalg.norm(q-p) > 1e-6 else np.array([1., 0, 0]); w = g.uniform(.024, .032); l = g.uniform(.055, .075)
            craft.turned(m, p-d*l/2, d, [(0, w*.62), (.008, w*.95), (l*.5, w), (l-.008, w*.95), (l, w*.62)], corks, 'end' if 'end' in corks.rows else next(iter(corks.rows)), 9, np.array([1., .80, .58])*g.uniform(.8, 1.15))


def slung(m, hooks, S, drop=1.5, rope=None, slack=1.55, col=1., seed=0, floor=None, wall=None, corks=None, cell=.085, two=True, dense=1.3):
    """A net hung by its head from two hooks or more: it necks under each and swags between them. slack: how much longer its head is than the way from hook to hook. wall: (point, way out): a wall it
    hangs before and never goes into. Returns its knots."""
    g = np.random.default_rng([abs(int(seed)), 201]); K = np.asarray(hooks, float); s = np.r_[0, np.linalg.norm(np.diff(K, axis=0), axis=1).cumsum()]; W = s[-1]*slack; b, a = max(6, round(W/cell)), max(5, round(drop/cell)); t = np.linspace(0, s[-1], b+1)
    head = np.stack([np.interp(t, s, K[:, k]) for k in range(3)], -1); out = unit(np.cross(unit((K[-1]-K[0])*[1, 1, 0]), [0, 0, 1])) if wall is None else unit(wall[1]); P = np.array([head-[0, 0, drop*i/a*.8]+out*(.10*np.sin(np.linspace(0, W*9, b+1)+seed+i*.12)[:, None]+.03)*min(1, i/3) for i in range(a+1)]); P[1:] += g.normal(0, .006, P[1:].shape)
    pin = np.zeros((a+1, b+1), bool); at = [int(round(x/s[-1]*b)) for x in s]; f = floor; h_ = max(1, round(.13*b/len(K)))          # a handful of it is tied to each hook: folds run down from there
    for j, q in zip(at, K):
        for e in range(-h_, h_+1):
            if 0 <= j+e <= b: pin[0, j+e] = True; P[0, j+e] = q+[0, 0, -.006*abs(e)]+out*.016*(e % 2)+unit((K[-1]-K[0])*[1, 1, 0])*.007*e
    for i in range(1, a+1): P[i] += (P[0]-P[i])*[1, 1, 0]*max(0., .55-.5*i/a)
    P = settle(P, (drop/a, W/b), pin, f)
    if wall is not None: d = (P-np.asarray(wall[0], float)) @ out; P = P+np.maximum(.015-d, 0)[..., None]*out
    lay(m, P, S, col, dense, two, (W, drop))
    if rope is not None: _rim(m, P[0]+[0, 0, .004], rope, col=col, corks=corks, g=g); [craft.bind(m, K[i], [0, 0, 1], .012, 2, rope, .007, 6) for i in range(len(K))]; _rim(m, P[-1], rope, .006, np.asarray(col)*.9); [_rim(m, P[:, j], rope, .005, np.asarray(col)*.9) for j in (0, -1)]
    return P


def hammock(m, a, b, c, d, S, sag=.5, rope=None, col=1., seed=0, cell=.10, two=False, dense=1.2, load=()):
    """A net slung by its four corners a, b, c, d (in order round it), bellied. load: [(u, v, weight)] things caught in it, each pulling it down where it lies."""
    g = np.random.default_rng([abs(int(seed)), 203]); a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d)); W = max(np.linalg.norm(b-a), np.linalg.norm(c-d)); H = max(np.linalg.norm(d-a), np.linalg.norm(c-b)); k = 1+1.5*(sag/max(min(W, H), .3))**2; n, r = max(6, round(W*k/cell)), max(6, round(H*k/cell)); u, v = np.meshgrid(np.linspace(0, 1, n+1), np.linspace(0, 1, r+1)); u, v = u[..., None], v[..., None]
    P = (a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v; P[..., 2] -= .3*sag*(np.sin(math.pi*u)*np.sin(math.pi*v))[..., 0]; P += g.normal(0, .008, P.shape); pin = np.zeros(P.shape[:2], bool); pin[[0, 0, -1, -1], [0, -1, 0, -1]] = True; P[[0, 0, -1, -1], [0, -1, -1, 0]] = a, b, c, d; P = settle(P, (H*k/r, W*k/n), pin)
    for x, y, w in load: P[..., 2] -= w*np.exp(-(((u[..., 0]-x)*W)**2+((v[..., 0]-y)*H)**2)/.03)
    lay(m, P, S, col, dense, two, (W*k, H*k))
    if rope is not None:
        for q in (P[0], P[-1], P[:, 0], P[:, -1]): _rim(m, q, rope, .007, col)
    return P


def thrown(m, at, w, d, S, over=None, yaw=0., rope=None, col=1., seed=0, cell=.05, slack=1.12, two=True, dense=1.5, lift=.35, corks=None):
    """A net thrown over things on a bench, a floor, a cask: let fall from `lift` above, askew, and settled close on them; past an edge it hangs. over(x, y): heights for arrays, in the mesh's own
    metres (at's z is added): give the boards, the things, and far below past the edge. Returns its knots."""
    g = np.random.default_rng([abs(int(seed)), 207]); at = np.asarray(at, float); n, r = max(8, round(w*slack/cell)), max(8, round(d*slack/cell)); u, v = np.meshgrid(np.linspace(-.5, .5, n+1), np.linspace(-.5, .5, r+1)); c, s = math.cos(yaw), math.sin(yaw); X, Y = u*w, v*d; f = (lambda x, y: np.zeros(np.shape(x))) if over is None else over
    X = X*(1+.05*np.sin(9*v+seed)); Y = Y*(1+.06*np.sin(7*u+seed*2)); x0, y0 = X*c-Y*s, X*s+Y*c; P = np.stack([x0, y0, float(np.max(f(x0, y0)))+lift*.3+.05*np.sin(11*u+5*v+seed)+.04*np.sin(13*v-4*u)], -1)+np.stack([g.normal(0, .006, X.shape) for _ in range(3)], -1)
    P = settle(P, (d*slack/r, w*slack/n), np.zeros(P.shape[:2], bool), f, grip=.42, bulk=.007)+at; lay(m, P, S, col, dense, two, (w*slack, d*slack))
    if rope is not None: _rim(m, P[0], rope, .007, col, corks, g=g); _rim(m, P[-1], rope, .004, np.asarray(col)*.9)
    return P


def heap(m, at, w, d, S, high=.24, yaw=0., rope=None, corks=None, col=1., seed=0, cell=.075, floor=None, dense=1.3):
    """A net dropped where somebody stood: gathered in the hand, let down on itself, so that it lies in folds over folds, thick in the middle, a skirt of it trailing. 3,000 to 4,000 triangles."""
    from scipy.ndimage import gaussian_filter
    g = np.random.default_rng([abs(int(seed)), 211]); at = np.asarray(at, float); f = (lambda x, y: np.zeros(np.shape(x))) if floor is None else floor; L = 2.6*math.sqrt(w*d); n = r = max(16, round(L/cell)); u, v = np.meshgrid(np.linspace(-1, 1, n+1), np.linspace(-1, 1, r+1))
    q = np.hypot(u, v)+1e-9; a = np.arctan2(v, u); k = g.uniform(0, 6.3, 4); e = .30+.70*q**1.4; fan = a+.30*np.sin(3*a+k[0])+.20*np.sin(5*a+k[1]+2*q); R = e*(.55+.16*np.sin(6*a+k[2])+.10*np.sin(11*a+k[3]))*min(1., 1.)
    X, Y = R*np.cos(fan)*w*.62, R*np.sin(fan)*d*.62; Z = .9*high*(1-np.clip(q, 0, 1.2)/1.2)*5*(.4+.6*gaussian_filter(g.random(u.shape), 2)*2)+.25; P = np.stack([X, Y, Z+f(X, Y)], -1); P = settle(P, (L/r, L/n), np.zeros(u.shape, bool), f, steps=170, turns=5, shear=.02, grip=.75)
    P[..., :2] = gaussian_filter(P[..., :2], (.6, .6, 0)); lift = high*.62*np.exp(-((P[..., 0]/(w*.44))**2+(P[..., 1]/(d*.44))**2)**1.7); rough = gaussian_filter(g.standard_normal(u.shape), 1.3)*.9; P[..., 2] += lift*(.55+.45*(.5+.5*np.tanh(rough*3)))+.018*np.maximum(0, rough)*3*(q < 1.2); P = pile(P, f, .011); P[..., 2] = np.maximum(gaussian_filter(P[..., 2], .7), f(P[..., 0], P[..., 1])+.006); c, s = math.cos(yaw), math.sin(yaw); P = P @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])+at
    lay(m, P, S, col, dense, True, (L, L))
    if rope is not None: _rim(m, P[0]+[0, 0, .008], rope, .009, col, corks, .22, g)
    return P
