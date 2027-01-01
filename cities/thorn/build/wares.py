"""Thorn's wares: what its people sell, carry and store out of doors, built on the one sheet `wares`, so all the goods of a street are one draw.

These are the fixed goods. Whatever a visitor may pick up lies among them as the game's own thing, placed by the intake from draft/dressing.json.
Every maker returns a Mesh standing on z = 0, its front to -y. `SIZE` gives each one's floor, (across, deep, high).
"""
import math
import numpy as np
from skins import WARES, HEAPS
from lite.mesh import Mesh


def band(k, u, v):
    """Metres along a row and 0..1 up it, as sheet coordinates."""
    a, b = WARES[k]; u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); return np.stack([u/4, a+.003+(b-a-.006)*np.clip(v, 0, 1)], -1)


def turn(m, k, at, prof, n=10, round_=1., col=1., squash=1., v=None, close=True, u0=0., lump=0., seed=0, staves=False):
    """A turned body: prof = (radius, height) from the foot; the row's own foot and top meet the body's. staves: the grain runs up it, not round it."""
    p = np.array(prof, float); big = p[:, 0].max(); n = n if big > .22 or n == 12 else min(n, 8) if big > .18 else min(n, 7) if big > .13 else 6; A = np.linspace(0, math.tau, n+1); r = np.random.default_rng(seed); w = 1+lump*r.uniform(-1, 1, (len(p), n)); w = np.c_[w, w[:, :1]]; at = np.asarray(at, float)
    G = np.stack([at[0]+p[:, :1]*np.cos(A)*w, at[1]+p[:, :1]*np.sin(A)*squash*w, np.broadcast_to(at[2]+p[:, 1:], w.shape)], -1); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = t/t[-1] if v is None else np.asarray(v, float)
    c = np.broadcast_to(np.asarray(col, float), (len(p),))[:, None]*np.ones(n+1); m.grid('wares', G, band(k, u0+p[:, 1:], .06+.86*A[None]/math.tau) if staves else band(k, u0+A[None]/math.tau*round_, t[:, None]), c, True, False)


def heap(m, k, at, r, h, n=8, col=1., squash=1., seed=0, low=.0):
    """A mound of something, its picture laid over it from above; the rim is uneven, as a mound is."""
    if r < .24: n = min(n, 7 if r > .17 else 6)
    rings = 3 if r > .2 else 2; a, b, c, d = HEAPS[k]; q = np.random.default_rng(seed); A = np.arange(n)*math.tau/n+q.uniform(-.15, .15, n); at = np.asarray(at, float); R = np.array([1., .62, .28] if rings == 3 else [1., .55])[:, None]*q.uniform(.92, 1.06, (rings, n)); Z = np.array([low, .62, .95] if rings == 3 else [low, .68])[:, None]*q.uniform(.9, 1.12, (rings, n)); X, Y = np.cos(A)*R, np.sin(A)*R
    P = np.stack([at[0]+X*r, at[1]+Y*r*squash, at[2]+Z*h], -1); U = np.stack([(a+c)/2+X*(c-a)*.46, (b+d)/2+Y*(d-b)*.46], -1); P = np.concatenate([P, P[:, :1]], 1); U = np.concatenate([U, U[:, :1]], 1); m.grid('wares', P, U, np.array([.72, .95, 1.05])[:rings, None]*np.ones(n+1)*col, True, False)
    top = np.array([at[0], at[1], at[2]+h]); mid = np.array([(a+c)/2, (b+d)/2]); m.tris('wares', np.stack([np.stack([P[-1, i], P[-1, i+1], top]) for i in range(n)]), np.stack([np.stack([U[-1, i], U[-1, i+1], mid]) for i in range(n)]), 1.08*col)


def slab(m, c, size, yaw=0., k='boards', col=1., u0=0., skip='b', v0=0.):
    """A board or a box of boards: the grain runs along its longest side."""
    w, d, h = size; a, s = math.cos(yaw), math.sin(yaw); R = np.array([[a, -s], [s, a]]); f = lambda x, y, z: np.array([*(R@[x*w/2, y*d/2]), z*h])+c; t = WARES[k]; tall = (t[1]-t[0])*4; free = v0
    for name, q, L, T, g in (('t', [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], w, d, 1.05), ('b', [(-1, 1, 0), (1, 1, 0), (1, -1, 0), (-1, -1, 0)], w, d, .4), ('f', [(-1, -1, 0), (1, -1, 0), (1, -1, 1), (-1, -1, 1)], w, h, .9), ('k', [(1, 1, 0), (-1, 1, 0), (-1, 1, 1), (1, 1, 1)], w, h, .8), ('r', [(1, -1, 0), (1, 1, 0), (1, 1, 1), (1, -1, 1)], d, h, .85), ('l', [(-1, 1, 0), (-1, -1, 0), (-1, -1, 1), (-1, 1, 1)], d, h, .8)):
        if name in skip: continue
        if k == 'boards' and T/tall < .6: v0 = .40+(free*3.7 % 1)*max(.55-T/tall, 0)          # inside one plank, clear of its joints
        v1 = v0+T/tall; uv = band(k, [u0, u0+L, u0+L, u0], [v0, v0, v1, v1]) if L >= T or T < tall*1.02 else band(k, [u0, u0, u0+T, u0+T], [v0, v0+L/tall, v0+L/tall, v0]); m.quad('wares', *(f(*p) for p in q), uv, g*col)


def pole(m, a, b, r, k='boards', n=5, col=1., u0=0.):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = np.linalg.norm(d); d = d/L; s = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); s /= np.linalg.norm(s); t = np.cross(s, d); A = np.linspace(0, math.tau, n+1); G = np.stack([q+r*(np.cos(A)[:, None]*s+np.sin(A)[:, None]*t) for q in (a, b)])
    m.grid('wares', G, band(k, np.array([[u0], [u0+L]]), A[None]/math.tau*(min(1, math.tau*r/((WARES[k][1]-WARES[k][0])*4)))), (.78+.22*np.sin(A))[None]*np.ones((2, 1))*col, True, True)


# ---------------------------------------------------------------- things to put things in
def basket(fill=None, r=.27, h=.34, ears=True, seed=0, heaped=1.):
    m = Mesh(); n = 10
    if r > .22: turn(m, 'wicker', (0, 0, 0), [(r*.72, 0), (r*.92, h*.45), (r, h), (r*1.09, h+.012), (r*1.05, h+.045), (r*.94, h+.03), (r*.90, h*.72)], n, 2, [.55, .85, .8, 1.05, 1.2, .85, .4], u0=seed*.3, v=[0, .4, .82, .88, .96, 1., .6])
    else: turn(m, 'wicker', (0, 0, 0), [(r*.72, 0), (r, h), (r*.93, h+.01)] if fill else [(r*.72, 0), (r, h), (r*.93, h+.01), (r*.7, .03)], n, 2, [.55, 1.05, .9, .4][:3 if fill else 4], u0=seed*.3, v=[0, .9, 1., .4][:3 if fill else 4])
    if fill: heap(m, fill, (0, 0, h*.80), r*(.84 if r > .22 else .77), (.10+.10*heaped)*r/.27, 8, seed=seed)
    if ears:
        for g in (-1, 1): A = np.linspace(0, math.pi, 5); Q = [np.array([g*(r*1.02+.02*math.sin(a)), .09*math.cos(a), h-.02+.10*math.sin(a)]) for a in A[::2]]; [pole(m, a, b, .014, 'rope', 3) for a, b in zip(Q, Q[1:])]
    m.solid((0, 0, h/2), (r*1.8, r*1.8, h)); return m


def tray(fill, r=.34, seed=0):
    m = Mesh(); turn(m, 'wicker', (0, 0, 0), [(r*.86, 0), (r, .075), (r*.90, .06)], 12, 2, [.6, 1.05, .7], v=[.1, .8, .9]); heap(m, fill, (0, 0, .035), r*.86, .085, 8, seed=seed); return m


def jar(k='sea', h=.78, r=.25, seed=0, lid=False, belly=.55):
    """A store jar, foot to lip, with the ware's painted belt round its shoulder."""
    m = Mesh(); f = r*.52; q = [(f, 0), (f*1.05, h*.04), (r*.86, h*.26), (r, h*belly), (r*.86, h*.74), (r*.50, h*.90), (r*.46, h*.94), (r*.62, h), (r*.50, h), (r*.40, h*.88)]; c = [.55, .7, .95, 1.05, 1.05, .9, .85, 1.1, .8, .25]; v = [0, .06, .30, .60, .80, .92, .95, 1, 1, .95]; keep = (0, 2, 3, 4, 5, 7, 9) if h >= .6 else (0, 2, 3, 4, 6, 7, 9) if h >= .42 else (0, 3, 4, 6, 7); turn(m, k, (0, 0, 0), [q[i] for i in keep], 10 if h > .85 else 9 if h > .6 else 8, 1, [c[i] for i in keep], v=[v[i] for i in keep], u0=seed*.37)
    if h > .72:
        for g in (-1, 1): Q = [np.array([g*r*x, 0, h*z]) for x, z in ((.48, .90), (.82, .955), (1.02, .84), (.87, .66))]; [pole(m, a_, b_, .021, k, 3, .95) for a_, b_ in zip(Q, Q[1:])]
    if lid: turn(m, 'boards', (0, 0, h-.005), [(r*.60, 0), (r*.60, .03), (.02, .035)], 10, 1, [.7, 1, 1]); turn(m, 'rope', (0, 0, h+.03), [(.03, 0), (.045, .03), (.0, .06)], 6, .3)
    else: turn(m, 'iron', (0, 0, h*.86), [(r*.48, 0), (.0, .001)], 10 if h >= .5 else 7, 1, .18)
    m.solid((0, 0, h/2), (r*1.7, r*1.7, h)); return m


def bowlset(k='earth', seed=0):
    """Bowls one in another, and two more beside."""
    m = Mesh(); r = np.random.default_rng(seed)
    for x, y, n in ((0, 0, 4), (.27, .05, 2), (.12, -.22, 1)):
        for i in range(n): turn(m, k if (i+n) % 2 else {'sea': 'earth', 'earth': 'sea'}[k], (x+r.uniform(-.01, .01), y, i*.045), [(.05, 0), (.135, .09), (.07, .035)] if i == n-1 else [(.05, 0), (.135, .09)], 8, .5, [.6, 1.05, .4][:3 if i == n-1 else 2], v=[0, .75, .5][:3 if i == n-1 else 2], u0=i*.4)
    return m


def sack(open_=None, h=.62, r=.24, seed=0, col=1.):
    m = Mesh(); q = np.random.default_rng(seed)
    if open_: turn(m, 'sack', (0, 0, 0), [(r*.95, 0), (r*1.12, h*.24), (r*.98, h*.77), (r*1.12, h*.84), (r*.60, h*.76)], 8, 1, np.array([.55, .88, .95, 1.1, .5])*col, v=[0, .28, .85, .95, 1.], lump=.05, seed=seed, squash=.88, u0=seed*.21); heap(m, open_, (0, 0, h*.765), r*.86, .10, 8, squash=.88, seed=seed)
    else: turn(m, 'sack', (0, 0, 0), [(r*.92, 0), (r*1.15, h*.26), (r*.92, h*.72), (r*.24, h*.92), (r*.46, h*1.03), (.0, h*.95)], 8, 1, np.array([.55, .9, 1.05, .6, 1.1, .35])*col, v=[0, .26, .72, .92, 1, .93], lump=.07, seed=seed, squash=.82, u0=seed*.21); turn(m, 'rope', (0, 0, h*.905), [(r*.28, -.014), (r*.28, .014)], 6, .5, squash=.82)
    m.solid((0, 0, h*.42), (r*1.9, r*1.6, h*.84)); return m


def laid(seed=0, col=1.):
    """A full sack lying down, 0.7 long."""
    m = Mesh(); s = sack(None, .70, .20, seed, col); A = np.linspace(0, math.tau, 9); turn(s, 'sack', (0, 0, 0), [(.0, .0), (.186, .02)], 8, .8, np.array([.95, .9])*col, squash=.82, v=[.5, .1])
    for P, U, C, N in s.parts['wares']: Q = np.stack([P[..., 2]-.35, P[..., 1], .165-P[..., 0]*.82], -1); M = np.stack([N[..., 2], N[..., 1], -N[..., 0]], -1); m.tris('wares', Q, U, C*np.clip(.72+Q[..., 2:]*1.2, .5, 1.08), M)
    m.solid((0, 0, .15), (.68, .36, .3)); return m


def pile(n=3, seed=0):
    """Full sacks laid crosswise, the counted house's own way."""
    m = Mesh(); r = np.random.default_rng(seed); k = 0
    for z, row in enumerate(((-.40, 0, .40), (-.2, .2), (0,))[:n]):
        for x in row: m.add(laid(seed+k, r.uniform(.9, 1.08)), (r.uniform(-.03, .03), x, z*.27), r.uniform(-.09, .09)+(math.pi if k % 2 else 0)); k += 1
    m.hulls, m.boxes = [], []; m.solid((0, 0, .15), (.75, 1.15, .3)); n > 1 and m.solid((0, 0, .42), (.72, .75, .26)); return m


def crate(w=.72, d=.52, h=.46, fill=None, seed=0):
    """Boards with a gap between, on battens; open, or nailed shut."""
    m = Mesh(); r = np.random.default_rng(seed); t = .022; hh = h/3; u = r.uniform(0, 3)
    if not fill: slab(m, (0, 0, .012), (w-.046, d-.046, h-.014), 0, 'boards', .16, 0, 'bt')          # the dark behind the gaps
    for y, q in ((-1, 'k'), (1, 'f')):
        for i in range(3): slab(m, (0, y*(d/2-t/2), i*hh+.012), (w, t, hh-.024), 0, 'boards', r.uniform(.82, 1.12), u+i*.7, 'b'+('t'+q if not fill else ''), .1+i*.26)
    for x, q in ((-1, 'f'), (1, 'k')):
        for i in range(3): slab(m, (x*(w/2-t/2), 0, i*hh+.012), (d-2*t, t, hh-.024), math.pi/2, 'boards', r.uniform(.8, 1.08), u+i*.9, 'blr'+('t'+q if not fill else ''), .1+i*.26)
        for y in (-1, 1): slab(m, (x*(w/2-.05), y*(d/2+.011), 0), (.06, .022, h+.01), 0, 'boards', .72, u, 'b'+('k' if y < 0 else 'f'), .5)
    if fill: slab(m, (0, 0, h*.5), (w-2*t, d-2*t, .01), 0, 'boards', .35, 0, 'bfklr'); heap(m, fill, (0, 0, h*.66), w*.46, .2, 10, squash=(d-2*t)/(w*.92), seed=seed)
    else: [slab(m, (0, (i-1)*d/3, h), (w, d/3-.012, .02), 0, 'boards', r.uniform(.86, 1.1), u+i, 'b', .05+.3*i) for i in range(3)]
    m.solid((0, 0, h/2), (w, d+.02, h)); return m


def barrel(h=.86, r=.29, seed=0, fill=None):
    m = Mesh(); P = np.array([(r*.82, 0), (r*.98, h*.32), (r*.98, h*.68), (r*.82, h)]); n = 11; t = np.random.default_rng(seed+5)          # each stave a plank of its own, end to end
    for i in range(n):
        A = np.array([i, i+1])*math.tau/n; G = np.stack([P[:, :1]*np.cos(A), P[:, :1]*np.sin(A), np.broadcast_to(P[:, 1:], (4, 2))], -1); u = t.uniform(0, 3); v = (.345, .965) if i % 2 else (.965, .345)
        m.grid('wares', G, band('boards', np.linspace(u, u+h*.7, 4)[:, None]*np.ones(2), np.array(v)[None]*np.ones((4, 1))), np.array([.55, .95, 1., .82])[:, None]*np.ones(2)*t.uniform(.86, 1.12), True, False)
    for z in (.12, .30, .88): q = np.interp(z, [0, .32, .68, 1], [.82, .98, .98, .82])*r+.007; turn(m, 'iron', (0, 0, z*h), [(q, -.026), (q, .026)], n, 1)
    if fill: heap(m, fill, (0, 0, h-.10), r*.78, .16, 8, seed=seed); turn(m, 'boards', (0, 0, h-.12), [(r*.82, .12), (r*.78, .12), (r*.76, 0)], n, 1, [.9, .7, .3])
    else: a = np.arange(n)*math.tau/n; m.poly('wares', np.stack([r*.77*np.cos(a), r*.77*np.sin(a), 0*a+h-.03], -1), band('boards', .5+r*np.cos(a), .5+.40*np.sin(a)), .8); turn(m, 'boards', (0, 0, h-.03), [(r*.82, .03), (r*.77, 0)], n, 1, [1., .45])
    m.solid((0, 0, h/2), (r*1.7, r*1.7, h)); return m


def coil(r=.27, n=3):
    """A rope laid down in turns, one ribbed ring, its end led off over the side."""
    m = Mesh(); q = []; c = []; v = []
    for i in range(n): k = r*(1-.04*i); q += [(k*.94, i*.056), (k, i*.056+.028)]; c += [.45, 1.]; v += [.92 if i % 2 else .08, .5]
    z = n*.056; k = r*(1-.04*n); q += [(k*.92, z+.004), (k*.74, z+.004), (k*.70, 0)]; c += [1., 1., .35]; v += [.85, .1, .9]
    turn(m, 'rope', (0, 0, 0), q, 11 if r > .25 else 9, math.tau*r, c, v=v); P = [(k*.84, -.04, z+.02), (r*1.02, .10, z*.72), (r*1.22, .22, .022), (r*1.05, .42, .022)]; [pole(m, a, b, .022, 'rope', 4) for a, b in zip(P, P[1:]+[None]) if b is not None]; e = np.array(P[-1]); d = e-P[-2]; d /= np.linalg.norm(d); s = np.array([-d[1], d[0], 0]); t = np.array([0, 0, 1.]); m.tris('wares', np.array([[e+s*.022, e+t*.022, e+d*.03], [e+t*.022, e-s*.022, e+d*.03], [e-s*.022, e-t*.022, e+d*.03], [e-t*.022, e+s*.022, e+d*.03]]), np.repeat(band('rope', [[0, .02, .01]], [[.3, .3, .7]]), 4, 0), .7); m.solid((0, 0, n*.025), (r*2, r*2, n*.06)); return m


def bolt(i, w=.62, r=.075, k=0.):
    """One rolled cloth, its loose edge hanging; i picks the dye."""
    m = Mesh(); A = np.linspace(0, math.tau, 7); X = np.array([-w/2, w/2]); G = np.stack([np.stack([np.full(7, x), r*np.sin(A), r-r*np.cos(A)], -1) for x in X]); u = np.array([[.5*(i % 8)+.02], [.5*(i % 8)+.48]]); m.grid('wares', G, band('bolts', u, A[None]/math.tau), (.8-.25*np.cos(A))[None]*np.ones((2, 1)), True, False)
    for x, g in ((-w/2, -1), (w/2, 1)): a = np.arange(6)*math.tau/6; P = np.stack([np.full(6, x), r*np.cos(a), r+r*np.sin(a)], -1)[::g]; m.poly('wares', P, band('bolts', .5*(i % 8)+.25+.2*np.cos(a)[::g], .5+.4*np.sin(a)[::g]), .62)
    return m


def bolts(n=7, seed=0):
    """Rolled cloth in a pyramid."""
    m = Mesh(); r = np.random.default_rng(seed); rows = [4, 3, 2, 1]; k = 0
    for z, c in enumerate(rows):
        for j in range(c):
            if k >= n: break
            m.add(bolt(int(r.integers(8))), (r.uniform(-.03, .03), (j-(c-1)/2)*.152, z*.131)); k += 1
    return m


def hung(i, w=.62, h=1.05, seed=0):
    """A length of dyed cloth over a rail at its top edge: falls to both sides, moved a little by the air."""
    m = Mesh(); r = np.random.default_rng(seed); S = np.linspace(0, 1, 5); u = .5*(i % 8)
    for g, L in ((-1, h), (1, h*r.uniform(.45, .8))):
        n = 5 if L > 1.1 else 4 if L > .75 else 3; T = np.r_[np.linspace(0, 1-.07/L, n-1), 1]          # the last row is its fringe
        G = np.array([[(-w/2+w*s*(1-.05*t), g*(.028+.05*t*(1+math.sin(6*s+seed))), -L*t-.02*math.sin(5*s+1)*t) for s in S] for t in T]); U = band('bolts', u+.02+.46*S[None], np.where(np.arange(n) % 2, .02, .98)[:, None]); c = (1.02-.26*np.abs(np.sin(6*S+seed)))[None]*np.linspace(1, .92, n)[:, None]; F = band('rope', np.array([[0], [.07]]), .1+.8*S[None])
        a = len(m.parts.get('wares', [])); m.grid('wares', G[:-1], U[:-1], c[:-1], True, g < 0); m.grid('wares', G[-2:], F, c[-2:]*1.05, True, g < 0)
        m.parts['wares'] += [(P[:, ::-1]-[0, g*.008, 0], V[:, ::-1], np.broadcast_to(C, P.shape)[:, ::-1]*.6, -N[:, ::-1]) for P, V, C, N in m.parts['wares'][a:]]          # its wrong side is the same triangles turned over: split the other way, the two would cross
    return m


def rug(L=1.7, w=.95, fall=0.):
    """A woven rug laid down: a finger thick, never quite flat, one corner turned, its warp ends knotted in a fringe."""
    m = Mesh(); X = np.linspace(-L/2, L/2, 9); Y = np.linspace(-w/2, w/2, 5); x, y = np.meshgrid(X, Y); z = .016+.007*np.sin(6*x+4*y)+.005*np.sin(11*x-7*y); turned = np.clip((x/L+y/w-.80)/.2, 0, 1); z += .07*turned**1.5; x2 = x-.10*turned
    m.grid('wares', np.stack([x2, y, z], -1), band('rug', X[None], (Y[:, None]+w/2)/w), 1-.12*np.abs(np.sin(6*x+4*y)), True, False)
    for g, q in ((-1, 0), (1, -1)): e = np.stack([x2[q], y[q], z[q]], -1); f = e*[1, 1, 0]+[0, g*.006, .001]; m.grid('wares', np.stack([f, e] if g < 0 else [e, f]), band('rug', X[None], np.array([[.02], [.06]])), .6, True, False)
    for g, q in ((-1, 0), (1, -1)):          # the fringe: knotted tufts, no two the same
        for k, a in enumerate(np.linspace(-w/2+.02, w/2-.02, 14)): h = float(np.interp(a, Y, z[:, q])); r = float(np.interp(a, Y, x2[:, q])); t = .075+.02*math.sin(k*5.1+g); s = .018*math.sin(k*3.7); P = [(r, a-.022, h), (r, a+.022, h), (r+g*t, a+.030+s, .004), (r+g*t, a-.026+s, .004)]; m.quad('wares', *(P[::-1] if g > 0 else P), band('rope', [0, 0, t, t], [.15, .8, .8, .15]), [.8, .8, 1.1, 1.1])
    return m


def bale(seed=0):
    """Goods sewn in sacking and roped both ways: it bulges between the ropes and is drawn in under them, its ends folded over."""
    m = Mesh(); r = np.random.default_rng(seed); w, d, h = .76, .50, .46; X = np.array([-.5, -.44, -.27, 0, .27, .44, .5])*w; F = np.array([.78, .97, .955, 1.03, .955, .97, .78]); n = 8; A = np.linspace(0, math.tau, n+1)+math.pi/8
    c, s = np.cos(A), np.sin(A); e = .42; sx, sz = np.sign(c)*np.abs(c)**e, np.sign(s)*np.abs(s)**e; J = 1+.035*r.uniform(-1, 1, (len(X), n)); J = np.c_[J, J[:, :1]]; Y = F[:, None]*sx*d/2*J; Z = h/2+F[:, None]*sz*h/2*J; Z = np.maximum(Z, .0); G = np.stack([np.broadcast_to(X[:, None], Y.shape), Y, Z], -1)
    m.grid('wares', G, band('sack', A[None]*.32+seed*.17, (.06+.66*(X/w+.5))[:, None]), np.clip(.80+.24*sz, .5, 1.05)[None]*np.array([.8, .95, .84, 1, .84, .95, .8])[:, None], True, False)
    for q in (0, -1): P = G[q, :-1]; P = P if q else P[::-1]; m.poly('wares', P, band('sack', P[:, 1]+.4, .1+P[:, 2]*1.1), .78)
    strap = lambda C, t, back=False: m.grid('wares', np.stack([C-t*.021, C+t*.021], 0), band('rope', np.linspace(0, 1.6, len(C))[None], np.array([[.1], [.9]])), .95, True, back)          # a rope drawn tight is flat on the bale
    for x in (-.27, .27): k = np.interp(x*w, X, F); o = np.stack([np.sign(c)*abs(c)**.5, np.sign(s)*abs(s)**.5], -1)*.012; C = np.stack([np.full(n+1, x*w), k*sx*d/2+o[:, 0], h/2+k*sz*h/2+o[:, 1]], -1); strap(C, np.array([-1., 0, 0]), True)
    xs = np.array([-.5, -.46, -.27, 0, .27, .46, .5])*w; t = np.interp(xs, X, F)*h/2+h/2; y = float(r.uniform(-.03, .03)); C = np.stack([xs, 0*xs+y, t+.014], -1); C[0, 0] -= .012; C[-1, 0] += .012; C = np.concatenate([[[-w/2-.012, y, .04]], C, [[w/2+.012, y, .04]]]); strap(C, np.array([0, 1., 0])); C = C[1:]
    for x in (-.27, .27): turn(m, 'rope', (x*w, C[0, 1], h*.985), [(.0, .045), (.034, .022), (.030, .0)][::-1], 7, .3, [.6, .9, 1.])
    m.solid((0, 0, h/2), (w, d, h)); return m


def wheel(m, c, r, yaw=0.):
    """A cart's wheel in the plane of its axle's end: felloe, tyre, hub and six spokes."""
    A = np.linspace(0, math.tau, 12); a, s = math.cos(yaw), math.sin(yaw); at = lambda x, q, z: np.array([c[0]+x*a-q*s, c[1]+x*s+q*a, c[2]+z])
    for q0, q1, k, f in ((r, .027, 'iron', 1), (r-.075, .035, 'boards', -1)): G = np.array([[at(q0*math.cos(t), y, q0*math.sin(t)) for t in A] for y in (-q1, q1)]); m.grid('wares', G, band(k, A[None]*q0, np.array([[.1], [.9]])), .8, True, f > 0)
    for g in (-1, 1): G = np.array([[at(q*math.cos(t), g*.035, q*math.sin(t)) for t in A] for q in (r-.075, r-.012)]); m.grid('wares', G, band('boards', A[None]*r, np.array([[.42], [.60]])), .95, True, g < 0)
    for i in range(6): t = i*math.tau/6; pole(m, at(.05*math.cos(t), 0, .05*math.sin(t)), at((r-.07)*math.cos(t), 0, (r-.07)*math.sin(t)), .024, n=3)
    pole(m, at(0, -.10, 0), at(0, .10, 0), .062, n=6, col=.8); b = np.arange(6)*math.tau/6; [m.poly('wares', [at(.062*math.cos(t), g*.10, .062*math.sin(t)) for t in b[::-g]], np.array(band('iron', .1+.05*np.cos(b), .5+.4*np.sin(b))), .9) for g in (-1, 1)]


def cart(load=('sack', 'gourd'), seed=0):
    """A two-wheeled hand cart set down on its shafts, 2.6 long, its load in it; the handles to -y."""
    m = Mesh(); z = .52; w, L = .86, 1.35
    for i in range(4): slab(m, ((i-1.5)*w/4, .1, z), (L, w/4-.008, .03), math.pi/2, 'boards', .9+.05*(i % 2), i*.8, '', .1+.2*i)
    for g in (-1, 1):
        pole(m, (g*w/2, .1+L/2, z), (g*w*.42, -1.42, .42), .03, n=5); [slab(m, (g*(w/2+.01), .1+y*L/2.2, z), (.045, .045, .39), 0, 'boards', .8, y) for y in (-1, 0, 1)]
        for q in (.12, .27): slab(m, (g*(w/2+.01), .1, z+q), (L, .02, .09), math.pi/2, 'boards', 1., q*3, '', .3)
        wheel(m, (g*(w/2+.12), .16, .40), .40, math.pi/2); pole(m, (g*w*.40, -.75, z-.05), (g*w*.40, -.80, .0), .024, n=4)
    slab(m, (0, .1+L/2, z+.03), (w, .025, .32), 0, 'boards', .95, 1.); pole(m, (-w/2-.12, .16, .40), (w/2+.12, .16, .40), .03, n=5); r = np.random.default_rng(seed)
    for i, (x, y) in enumerate(((-.2, .45), (.2, .42), (-.2, -.1), (.2, -.14))):
        k = load[(i+seed) % len(load)]; m.add(sack(None if i % 2 else None, .52, .20, seed+i) if k == 'sack' else jar('sea', .5, .18, i, True) if k == 'jar' else bolts(6, i) if k == 'bolts' else basket(k, .20, .26, False, seed+i), (x, y, z+.03), r.uniform(0, 6))
    m.hulls, m.boxes = [], []; m.solid((0, .1, .43), (1.1, 1.35, .86)); [m.hull([(g*x+dx, y, z_+dz) for x, y, z_ in ((.385, -.55, .46), (.361, -1.42, .42)) for dx in (-.04, .04) for dz in (-.04, .04)]) for g in (-1, 1)]; return m          # each shaft by itself: one block over both was a floor in the air between them


def rack(kind='cloth', seed=0, L=2.3, h=1.75):
    """Two trestles and a rail: dyed lengths, or split fish, or bunches of herbs drying."""
    m = Mesh(); r = np.random.default_rng(seed)
    for g in (-1, 1): [pole(m, (g*L/2+g*.02, q*.34, 0), (g*L/2, -q*.05, h+.06), .03, n=5, col=.9) for q in (-1, 1)]; pole(m, (g*L/2, -.24, .5), (g*L/2, .24, .5), .02, n=4)
    rails = ((0, h),) if kind == 'cloth' else ((-.0, h), (0, h-.62)); [pole(m, (-L/2-.12, y, z), (L/2+.12, y, z), .024, n=5) for y, z in rails]; x = -L/2+.12
    for g in (-1, 1): [pole(m, (g*L/2+u*.055, v*.05, h-.03+u*v*.03), (g*L/2-u*.055, v*.05, h+.03), .013, 'rope', 4) for u in (-1, 1) for v in (-1, 1)]; pole(m, (g*L/2, 0, h-.035), (g*L/2, 0, h+.035), .058, 'rope', 7, .85)          # lashed where the trestle crosses the rail
    if kind == 'cloth':
        while x < L/2-.4: w = r.uniform(.42, .62); m.add(hung(int(r.integers(8)), w, r.uniform(.8, 1.25), int(r.integers(9))), (x+w/2, 0, h+.024)); x += w+r.uniform(.03, .12)
    else:
        for y, z in rails:
            for q in np.arange(-L/2+.14, L/2-.08, .19): bunch(m, (q+r.uniform(-.02, .02), y, z-.02), 'fish' if kind == 'fish' else ['greens', 'greens', 'petals', 'madder'][int(r.integers(4))], .46 if kind == 'fish' else .34, .075 if kind == 'fish' else .085, 0. if kind == 'fish' else r.uniform(0, 3))
    m.solid((0, 0, h/2), (L+.1, .3, h)); return m


def bunch(m, at, k, h=.34, r=.08, yaw=0.):
    """Something tied and hung head down: herbs, peppers, a fish."""
    if k == 'fish':          # its tail fin at the cord, then the narrow of it, the body and the head; dark back, pale belly
        a, b, c, d = HEAPS['shell']; A = np.arange(5)*math.tau/4; p = [(.62, .012, .0), (.20, .012, .17), (.72, .034, .42), (1., .042, .66), (.72, .034, .86), (.10, .008, 1.)]
        G = np.array([[(at[0]+r*q*math.cos(t), at[1]+w*math.sin(t), at[2]-h*z) for t in A] for q, w, z in p]); U = np.array([[(a+(c-a)*(.2+.5*z), b+(d-b)*(.5+.35*math.cos(t))) for t in A] for q, w, z in p]); s = .5+.5*np.cos(A)[None]*np.ones((6, 1)); C = (1-s)[..., None]*np.array([.30, .38, .43])+s[..., None]*np.array([.86, .86, .80]); C[0] *= .6; C[4] *= .82; m.grid('wares', G, U, C, True, False); return
    a, b, c, d = HEAPS[k]; n = 3; A = np.linspace(0, math.tau, n+1)+yaw; p = [(.012, 0), (r*.5, -h*.3), (r, -h*.68), (.01, -h)]; sq = .3 if k == 'fish' else 1.; G = np.array([[(at[0]+q*math.cos(t), at[1]+q*math.sin(t)*sq, at[2]+z) for t in A] for q, z in p]); U = np.array([[(a+(c-a)*(.08+.84*abs((i/2*2) % 2-1)), b+(d-b)*(.95+.9*z/h)) for i in range(n+1)] for q, z in p]); m.grid('wares', G, U, np.array([.6, .85, 1., .7])[:, None]*np.ones(n+1), True, True)


# ---------------------------------------------------------------- the odd things a household leaves by its wall
def pail(seed=0):
    m = Mesh(); turn(m, 'boards', (0, 0, 0), [(.12, 0), (.155, .27), (.135, .27), (.11, .10), (.0, .10)], 9, .8, [.6, 1, .8, .4, .3], u0=seed*.3, staves=True); [turn(m, 'iron', (0, 0, z), [(.128+.12*z, -.012), (.130+.12*z, .012)], 9) for z in (.05, .21)]; Q = [np.array([.165*math.cos(a), -.172*math.sin(a), .25-.13*math.sin(a)]) for a in np.linspace(0, math.pi, 5)]; [pole(m, a, b, .010, 'iron', 3) for a, b in zip(Q, Q[1:])]; m.solid((0, 0, .14), (.3, .3, .28)); return m


def broom(seed=0):
    """A reed broom, stood on its handle against the wall."""
    m = Mesh(); pole(m, (0, -.42, .02), (.05, -.10, 1.16), .016, n=4); d = np.array([.05, .32, 1.14]); d /= np.linalg.norm(d); a = np.array([.045, -.13, 1.05]); [pole(m, a+d*t0, a+d*t1, r, 'wicker', 6, c) for t0, t1, r, c in ((0, .10, .035, .7), (.10, .40, .062, 1.))]; return m


def nest(seed=0):
    """Baskets put away one in another, mouth down."""
    m = Mesh(); r = np.random.default_rng(seed)
    for i in range(3): q = .29-.012*i; turn(m, 'wicker', (r.uniform(-.02, .02), r.uniform(-.02, .02), .13*i), [(q, 0), (q*.93, .16), (q*.72, .30), (0, .31)], 9, 1.2, [.6, .95, 1.05, .9], u0=i*.4)
    m.solid((0, 0, .28), (.55, .55, .56)); return m


def rolls(seed=0):
    """Rush mats rolled and stood on end, leaning on the wall and on each other."""
    m = Mesh(); r = np.random.default_rng(seed)
    for i, x in enumerate((-.17, .04, .23)[:2+seed % 2]): h, q, k = r.uniform(1.0, 1.45), r.uniform(.07, .10), r.uniform(-.12, .12); a, b = np.array([x, -.34, 0.]), np.array([x+k, -.12, h]); pole(m, a, b, q, 'wicker', 7, r.uniform(.8, 1.1)); d = b-a; [pole(m, a+d*(t-.015), a+d*(t+.015), q*1.06, 'rope', 7, .8) for t in (.25, .75)]; d = d/np.linalg.norm(d); s = np.cross(d, [1., 0, 0]); s /= np.linalg.norm(s); t = np.cross(d, s); A = np.arange(7)*math.tau/7; R = b-d*.012+q*(np.cos(A)[:, None]*s+np.sin(A)[:, None]*t); T = np.stack([np.repeat((b-d*.03)[None], 7, 0), R, np.roll(R, -1, 0)], 1); m.tris('wares', T, band('wicker', np.tile([0, .08, .16], (7, 1)), np.tile([.1, .9, .9], (7, 1))), np.repeat(np.tile([.3, .75, .75], (7, 1))[..., None], 3, 2))          # the rolled end, dark at the heart
    m.solid((0, -.22, .5), (.55, .32, 1.)); return m


def faggot(seed=0):
    """Two bundles of cut brushwood, tied, one thrown over the other."""
    m = Mesh(); r = np.random.default_rng(seed)
    for z, a in ((.10, .06), (.27, -.28)):
        c, s = math.cos(a), math.sin(a)
        for i in range(8): t, q = i*2.4, .085*math.sqrt(i/7); o = np.array([0, q*math.cos(t), z+q*math.sin(t)]); L = r.uniform(.36, .46); p0, p1 = [np.array([g*L*c-o[1]*s, g*L*s+o[1]*c, max(o[2]+r.uniform(-.015, .015), .02)]) for g in (-1, 1)]; pole(m, p0, p1, r.uniform(.016, .026), 'boards', 3, r.uniform(.6, 1.05), r.uniform(0, 3))
        [pole(m, (g*.20*c-.012*c, g*.20*s, z), (g*.20*c+.012*c, g*.20*s, z), .112, 'rope', 7) for g in (-1, 1)]
    m.solid((0, 0, .18), (.9, .4, .36)); return m


def tiles(seed=0):
    """Roof tiles left over from the last mending."""
    m = Mesh(); r = np.random.default_rng(seed)
    for x, n in ((-.17, 6), (.17, 4)): [slab(m, (x+r.uniform(-.015, .015), r.uniform(-.02, .02), i*.048), (.30, .40, .044), r.uniform(-.09, .09), 'earth', r.uniform(.75, 1.1), i*.31, 'b', .55) for i in range(n)]
    lo, hi = WARES['earth']; m.parts['wares'] = [(P, np.stack([U[..., 0], .545+.020*np.clip((U[..., 1]-lo)/(hi-lo), 0, 1)], -1), C, N) for P, U, C, N in m.parts['wares']]          # the bare clay of a pot's neck: a roof tile has no painted belt
    m.solid((0, 0, .14), (.64, .42, .28)); return m


def fallen(k='earth', h=.8, r=.26, seed=0):
    """A jar on its side, out of use: its mouth to the street."""
    j = jar(k, h, r, seed); turn(j, k, (0, 0, 0), [(.0, .015), (r*.52, .0)], 8, 1., .6, v=[.01, .05]); m = Mesh(); a = 1.50; c, s = math.cos(a), math.sin(a)
    for n, rows in j.parts.items(): m.parts[n] = [(np.stack([P[..., 0], P[..., 1]*c-P[..., 2]*s+h/2, P[..., 1]*s+P[..., 2]*c+r*.98], -1), U, C, np.stack([N[..., 0], N[..., 1]*c-N[..., 2]*s, N[..., 1]*s+N[..., 2]*c], -1)) for P, U, C, N in rows]
    m.solid((0, 0, r), (r*1.7, h, r*1.8)); return m


# ---------------------------------------------------------------- what hangs on a wall: the wall is y 0, the street is toward -y
def peg(m, x, z, out=.13): pole(m, (x, .04, z-.02), (x, -out, z+.03), .02, n=4, col=.8)


def carpet(w=1.2, h=1.9, seed=0):
    """A woven carpet hung out on a pole over two pegs, its fringe down."""
    m = Mesh(); [peg(m, g*w*.42, h+.03) for g in (-1, 1)]; pole(m, (-w/2-.12, -.09, h+.05), (w/2+.12, -.09, h+.05), .024, n=5); X = np.linspace(-.5, .5, 7); T = np.linspace(0, 1, 7)[::-1]; x, t = np.meshgrid(X, T); y = -.075-.018*np.sin(9*x+seed)*t-.012*np.sin(5*t+seed)+.03*t; P = np.stack([x*w*(1-.03*t), y-.03*(1-t), h+.05-t*h], -1)
    m.grid('wares', P, band('rug', (T*h+.4*seed)[:, None], X[None]+.5), 1-.16*np.abs(np.sin(9*x+seed))*t, True, False); m.quad('wares', P[0, 0]-[0, 0, .09], P[0, -1]-[0, 0, .09], P[0, -1], P[0, 0], band('rope', [0, w, w, 0], [.1, .1, .9, .9]), 1.05); dye = ((1, 1, 1), (.62, .80, 1.05), (1.08, .92, .62), (.78, 1.0, .74), (.86, .62, .70))[seed % 5]; m.parts['wares'] = [(P_, U, C*np.array(dye), N) for P_, U, C, N in m.parts['wares']]; return m


def ropes(seed=0):
    """Two hanks of rope on pegs, one below the other's shoulder: each hangs long and narrow from its peg, bound below it by turns of its own end, which is left loose."""
    m = Mesh(); D = np.array([(1.12, 0), (1.03, .15), (.82, .18), (.62, .135), (.34, .30), (.02, .52), (-.38, .66), (-.76, .56), (-1.0, .30), (-1.09, 0)]); O = np.array([(w, 0, h) for h, w in D]+[(-w, 0, h) for h, w in D[-2::-1]]); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; n = len(O)          # its weight opens it at the foot; the binding draws it in
    turns = np.array([(.052, -.006), (.036, -.092), (.004, -.052), (-.028, -.092), (-.044, -.006)]); out = np.gradient(O[:, [0, 2]], axis=0); out = np.stack([-out[:, 1], out[:, 0]], 1); out[[0, -1]] = 0, 1; out /= np.linalg.norm(out, axis=1, keepdims=True)          # it closes over the peg
    for x, z, r in ((-.27, .62, .27), (.30, .50, .32)):
        peg(m, x, z+r*1.02, .2); e = turns[None]; G = np.stack([x+r*O[:, :1]+out[:, :1]*e[..., 0], np.broadcast_to(e[..., 1], (n, 5)), z+r*O[:, 2:]+out[:, 1:]*e[..., 0]], -1)
        m.grid('wares', G, band('rope', run[:, None]*r, np.array([.05, .5, .95, .5, .05])[None]), np.array([.75, 1.08, .55, 1.0, .5])[None]*np.ones((n, 1)), True, False)
        b = z+r*.62; w = .135*r+.056; B = np.linspace(0, math.pi, 5); R = np.array([[(x-w*np.cos(t), -.004-.114*np.sin(t)**.6, b+h+.006*np.cos(t)) for t in B] for h in (-.045, -.015, .015, .045)]); m.grid('wares', R, band('rope', (B*w)[None], np.array([.05, .95, .05, .95])[:, None]), np.array([.7, 1.05, .8, .95])[:, None]*np.ones((1, 5)), True, False)
        P = np.array([(x+w*.5, -.107, b-.03), (x+w*.95, -.116, b-.15), (x+w*.6, -.106, b-r*1.0)]); [pole(m, a, c, .015, 'rope', 3, .95) for a, c in zip(P, P[1:])]
    return m


def strands(seed=0, L=3.2):
    """Rope in the making: new lengths slung along a wall from hook to hook, each sagging by its own weight, their spare ends coiled on the last hook."""
    m = Mesh(); hooks = np.linspace(-L/2, L/2, 4)
    for i, z in enumerate((.12, .44)):
        X = np.linspace(-L/2, L/2, 25); [peg(m, x, z, .16) for x in hooks]; t = (np.arange(25) % 8)/8; dip = 4*t*(1-t)*np.array([.17, .11, .20, 0])[(np.arange(25)//8)]*(1+.25*math.sin(seed+i*2.)); P = np.column_stack((X, -.12-.02*np.sin(3*X), z+.03-dip)); A = np.linspace(0, math.tau, 7); r = .024
        G = P[:, None]+np.stack([0*A, r*np.cos(A), r*np.sin(A)], -1)[None]; m.grid('wares', G, band('rope', (X*1.02)[:, None], np.abs(np.linspace(-1, 1, 7))[None]), (.85+.25*np.sin(A))[None]*np.full((25, 1), .74-.08*i), True, False)
    m.add(ropes(seed), (L/2-.5, 0, -.75)); return m


def hides(seed=0, L=1.55):
    """Two skins laced to a rail by the neck, legs and flank hanging as the beast wore them; the raw side of one is turned out."""
    m = Mesh(); r = np.random.default_rng(seed); [peg(m, g*L*.44, 1.2, .17) for g in (-1, 1)]; pole(m, (-L/2, -.14, 1.23), (L/2, -.14, 1.23), .026, n=5); x = -L/2+.41
    edge = np.array([(.10, 0), (.13, -.07), (.36, -.16), (.34, -.30), (.25, -.38), (.27, -.62), (.25, -.84), (.40, -1.02), (.35, -1.15), (.17, -1.04), (.05, -1.10)])
    for i in range(2):
        k = r.uniform(.84, 1.0); e = np.r_[edge, (edge*[-1, 1])[::-1]]*k*[1., 1.+r.uniform(-.06, .1)]+r.uniform(-.014, .014, (22, 2)); c = np.array([0, -.55*k]); col = np.array([(1.0, .72, .46), (.72, .50, .34), (1.25, 1.02, .78)][(i+seed) % 3]); y = lambda q: -.15-.045*np.cos(4.5*q[..., 0]+i)-.03*np.sin(-3*q[..., 1])
        for a, b in zip(e, np.roll(e, -1, 0)):
            T = np.array([c, c+(a-c)*.6, a, b, c+(b-c)*.6]); P = np.column_stack((x+T[:, 0], y(T), 1.20+T[:, 1])); s = np.array([1.08, 1., .62, .62, 1.])[:, None]*col; U = band('sack', T[:, 0]+i*.7+1, .5+T[:, 1]*.38+.2)
            for q in ((0, 1, 4), (1, 2, 3), (1, 3, 4)): q = list(q); n = np.cross(P[q[1]]-P[q[0]], P[q[2]]-P[q[0]]); q = q if n[1] < 0 else q[::-1]; m.tris('wares', P[q][None], U[q][None], s[q][None])
        for g in (-1, 1): pole(m, (x+g*.09, -.15, 1.19), (x+g*.10, -.14, 1.27), .010, 'rope', 3)
        x += r.uniform(.70, .78)
    return m


def drying(seed=0, L=1.5):
    """Bunches drying on a rail under the eaves."""
    m = Mesh(); r = np.random.default_rng(seed); [peg(m, g*L*.44, .62, .16) for g in (-1, 1)]; pole(m, (-L/2, -.13, .65), (L/2, -.13, .65), .02, n=4); x = -L/2+.14
    while x < L/2-.08: bunch(m, (x, -.13, .64), ('greens', 'madder', 'greens', 'saffron', 'roots')[int(r.integers(5))], r.uniform(.30, .52), r.uniform(.07, .10), r.uniform(0, 2)); x += r.uniform(.17, .26)
    return m


def trays(seed=0):
    """Winnowing trays hung flat to be out of the way: a big one and two smaller."""
    m = Mesh()
    for x, z, r in ((-.02, .98, .36), (-.34, .34, .25), (.33, .38, .28)):
        A = np.linspace(0, math.tau, 13); q = [(.02, -.035), (r, -.10), (r*1.03, -.02)]; m.grid('wares', np.array([[(x+a*math.sin(t), y, z+a*math.cos(t)) for t in A] for a, y in q]), band('wicker', np.linspace(0, 1.6, 13)[None]+.3*seed, np.array([.05, .9, .97])[:, None]), np.array([.8, 1.1, .6])[:, None]*np.ones(13), True, False)
    return m


def ladder(h=3.3, seed=0):
    """A roof ladder, stood close against its wall."""
    m = Mesh(); y = lambda z: -.42+.36*z/h
    for g in (-1, 1): pole(m, (g*.25, y(0), 0), (g*.20, y(h), h), .034, n=5, col=.9)
    for i in range(int(h/.33)): z = .3+.33*i; pole(m, (-.27, y(z)-.02, z), (.27, y(z)-.02, z+.01*math.sin(i*2.7+seed)), .019, n=4, col=1.05)
    m.solid((0, -.22, h/2), (.5, .44, h)); return m


def steps(fills, w=1.5, n=3, seed=0):
    """A seller's stepped shelf, the goods rising to the back; 0.9 deep."""
    m = Mesh(); r = np.random.default_rng(seed); k = 0
    for i in range(n):
        z = .22+i*.24; y = -.30+i*.30; slab(m, (0, y, z), (w, .29, .03), 0, 'boards', 1., i*.9, '', .1+.25*i); slab(m, (0, y-.115, z-.06), (w, .03, .06), 0, 'boards', .8, i*.5, 'b')
        for g in (-1, 1): slab(m, (g*(w/2-.05), y, 0), (.05, .24, z), 0, 'boards', .7, i, 'bt')
        for x in np.linspace(-w/2+.19, w/2-.19, max(2, round(w/.40))) if fills else ():
            f = fills[k % len(fills)]; k += 1; at = (x+r.uniform(-.02, .02), y, z+.03)
            if f in ('sea', 'earth'): m.add(jar(f, r.uniform(.24, .34), r.uniform(.09, .12), k), at)
            elif f == 'bowls': m.add(bowlset('earth' if k % 2 else 'sea', k), at, r.uniform(0, 1), .62)
            else: m.add(basket(f, .17, .13, False, k, .9), at)
    m.hulls, m.boxes = [], []; [m.solid((0, -.30+i*.30, (.235+i*.24)/2), (w, .29, .235+i*.24)) for i in range(n)]; return m          # each step is solid up to its own board, or what lies on the lower ones is pushed out


def timber(L=2.6, n=9, seed=0):
    """Sawn balks on bearers."""
    m = Mesh(); r = np.random.default_rng(seed); [slab(m, (x, 0, 0), (.10, .72, .09), 0, 'boards', .7) for x in (-L*.32, L*.32)]; k = 0
    for z, c in enumerate((4, 3, 2)):
        for j in range(c):
            if k < n: slab(m, (r.uniform(-.08, .08), (j-(c-1)/2)*.19, .09+z*.165), (L*r.uniform(.88, 1.), .175, .155), r.uniform(-.012, .012), 'boards', r.uniform(.82, 1.12), r.uniform(0, 3), '', r.uniform(0, .5)); k += 1
    m.solid((0, 0, .3), (L, .8, .6)); return m


def block(m, c, size, yaw=0., col=1., seed=0, edge=.022):
    """One dressed stone: its edges worn round, no two corners alike."""
    r = np.random.default_rng(seed); w, d, h = size; q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]); R = np.array([[math.cos(yaw), math.sin(yaw)], [-math.sin(yaw), math.cos(yaw)]]); J = r.uniform(.6, 1.7, (4, 1))*edge; a, b, e, g = HEAPS['stone']; pad = (e-a)*.02; a, b, e, g = a+pad, b+pad, e-pad, g-pad
    ring = lambda k, z: np.c_[(q*[w/2, d/2]-q*J*k)@R, np.full((4, 1), z)-(J*.4 if z > h*.9 and k > .5 else 0)]+c; L0, L1, L2 = ring(.5, 0.), ring(0., h-edge), ring(1., h+edge*.2)
    for i in range(4):
        j = (i+1) % 4; f = float(r.random() < .5); u = [(a, b), (e, b), (e, g), (a, g)]; u = u if f else [(e, g), (a, g), (a, b), (e, b)]
        m.quad('wares', L0[i], L0[j], L1[j], L1[i], u, [col*.62, col*.62, col*.95, col*.95]); m.quad('wares', L1[i], L1[j], L2[j], L2[i], [(a, g-.006), (e, g-.006), (e, g), (a, g)], col*1.12)
    m.quad('wares', *L2, [(a, b), (e, b), (e, g), (a, g)], col*1.05); return m


def bench():
    """A stone seat: one long slab on three blocks, its front edge worn by sitting."""
    m = Mesh(); [block(m, (x, 0, -.06), (.26, .46, .46), 0, .85, 20+i, .015) for i, x in enumerate((-.78, 0., .78))]; block(m, (-.49, 0, .39), (.965, .60, .11), .004, 1., 31, .018); block(m, (.49, .006, .39), (.965, .60, .108), -.005, .95, 32, .018); m.solid((0, 0, .25), (1.95, .6, .5)); return m


def millstone():
    m = Mesh(); n = 20; A = np.linspace(0, math.tau, n+1); a, b, c, d = HEAPS['stone']; p = [(.43, 0), (.445, .02), (.44, .125), (.42, .15), (.26, .157), (.10, .165), (.07, .15), (.07, .05)]; cut = np.where(np.arange(n+1) % 2, 1., .72)
    G = np.array([[(r*math.cos(t), r*math.sin(t), z) for t in A] for r, z in p]); U = np.array([[(a+(c-a)*(.5+.44*(r if k > 2 else .45-.2*z/.15)*math.cos(t)/.45), b+(d-b)*(.5+.44*(r if k > 2 else .45-.2*z/.15)*math.sin(t)/.45)) for t in A] for k, (r, z) in enumerate(p)])
    C = np.array([.5, .75, .9, 1.05, 1., .95, .4, .2])[:, None]*np.where(((np.arange(8) > 2) & (np.arange(8) < 6))[:, None], cut[None], 1.); m.grid('wares', G, U, C[..., None]*np.array([.92, .90, .86]), True, False); turn(m, 'boards', (0, 0, .03), [(.068, 0), (.064, .24), (.05, .26), (0., .26)], 8, 1, [.5, .9, 1., 1.]); m.solid((0, 0, .09), (.86, .86, .18)); return m


def netting(seed=0):
    """Nets put away for the day: rolled along their head rope, tied in three places, the corks showing."""
    m = Mesh(); r = np.random.default_rng(seed); X = np.array([-.60, -.54, -.32, -.1, .13, .35, .54, .60]); A = np.linspace(0, math.tau, 11)
    for y, z, q in ((-.13, .13, .13), (.14, .13, .14), (0., .33, .12)):
        w = q*(1+.16*np.sin(X*9+r.uniform(0, 6)))*np.array([.55, 1, 1, 1, 1, 1, 1, .55]); G = np.stack([np.stack([np.full(11, x), y+a*np.cos(A), z-.012*np.cos(x*9)+a*np.sin(A)*.94], -1) for x, a in zip(X, w)]); m.grid('wares', G, band('rope', A[None]*.9+X[:, None]*.4, (X[:, None]*2.2+A[None]*.3) % .98), (.62+.24*np.sin(A))[None]*np.ones((8, 1)), True, False)
        for x in (-.60, .60): g = 1 if x > 0 else -1; a = np.arange(7)*math.tau/7*g; a_ = w[-1 if g > 0 else 0]; m.poly('wares', np.stack([np.full(7, x), y+a_*np.cos(a), z+a_*.94*np.sin(a)], -1), band('rope', .3+.12*np.cos(a), .5+.4*np.sin(a)), .55)
    for i in range(8): x = -.5+i*.14; turn(m, 'earth', (x, -.13-.13*math.cos(.4), .16+.1*math.sin(i)), [(.0, -.045), (.042, .0), (.0, .045)], 5, .3, v=[.2, .3, .4])
    m.solid((0, 0, .2), (1.1, .5, .4)); return m
