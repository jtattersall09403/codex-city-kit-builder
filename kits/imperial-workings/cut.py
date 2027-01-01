"""Rooms and works cut out of the solid: chalk, soft rock or peat, never laid. Furniture of the same stone is left standing as the room is dug, and every edge has worn round.
A chamber takes a whole number of bays; its doorways and passages are open in the middle of a bay's side, 1.5 m wide and 2.25 m high."""
import math
import numpy as np
from looks import BAY, B, F, I, W                                                  # noqa: F401
from lite import craft, hoist, hollow
from lite.mesh import Mesh, TILE
from lite.rock import _noise
from drift import pole, stone, SIDES, KINDS, TONE
from vault import block, rnd
H2 = BAY/2; WAY, TALL = .75, 2.25


def tone(foot=.5, pale=1.0, soot=(), smoke=None):
    """Damp at the foot, green in the lap of it, smoke over a fire: soot is ((x, y, z, reach), ...)."""
    def f(P, N):
        n = _noise(P, 5, 1.5, 3); k = pale*(.90+.13*n)*(1-.16*np.clip(_noise(P, 11, 3.1, 3), 0, 1)); low = np.clip((foot+.35*n-P[:, 2])/.7, 0, 1)*(N[:, 2] < .7); C = k[:, None]*(1-low[:, None]*np.array([.52, .38, .66])); wet = np.clip(_noise(P*[1, 1, .22], 31, 1.1, 3)*1.6-.75, 0, 1)*(np.abs(N[:, 2]) < .7); C = C*(1-wet[:, None]*np.array([.46, .40, .56]))
        if smoke is not None: n2 = _noise(P, 23, 2.4, 4); q = np.clip((P[:, 2]-smoke-.30*n-.42*n2)/.50, 0, 1)*np.clip(.80+.5*n2, .25, 1); C = C*(1-q[:, None]*np.array([.90, .92, .95]))
        band = np.clip(1-np.abs(P[:, 2]-1.62-.10*np.sin(P[:, 0]*.6)-.05*n)/.05, 0, 1)*(n > -.25)*(N[:, 2] < .6)*(smoke is not None); C = C*(1-.62*band[:, None])
        for x, y, z, r in soot: h = np.clip((P[:, 2]-z+1.1)/1.6, 0, 1.6); q = np.clip(1.45-np.hypot(P[:, 0]-x, P[:, 1]-y)/(.55+.55*r*h*.5)-.35*n, 0, 1)*np.clip((P[:, 2]-z+.75)/.5, 0, 1); C = C*(1-.93*q[:, None])          # it widens as it climbs
        for x, y, z, r in soot: q = np.clip(1.5-np.linalg.norm((P-[x, y, .7])*[1, 1, .8], axis=1)/1.0, 0, 1); C = C*(1-q[:, None]*np.array([.94, .955, .965]))          # the fire's own hole is black
        dirt = np.clip(_noise(P, 41, 1.6, 4)*1.3+.1, 0, 1)*(N[:, 2] > .7)*(P[:, 2] < .3); C = C*(1-dirt[:, None]*np.array([.34, .42, .52]))
        up = np.clip((N[:, 2]-.75)/.2, 0, 1)*(P[:, 2] < .25); C = C*(1-up[:, None]*(np.array([.30, .38, .52])*(.75+.45*n)[:, None]))          # what is walked on is grey with boots
        return np.clip(C, 0, 1.15)
    return f


def level(m):
    """What is walked on in cut chalk goes over to the sheet that has no beds in it. Call it once the skin is made."""
    out = []
    for P, U, C, N in m.parts.pop('iwchalk', []):
        n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); k = n[:, 2] > .72*np.maximum(np.linalg.norm(n, axis=1), 1e-12)
        for q, mat in ((k, 'iwtrod'), (~k, 'iwchalk')): q.any() and out.append((mat, (P[q], U[q], C[q], N[q])))
    [m.parts.setdefault(mat, []).append(r) for mat, r in out]; return m


def boxd(P, lo, hi, r=.05): lo, hi = np.asarray(lo, float), np.asarray(hi, float); return hollow.room(P, ((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]), hi-lo, r)


def chamber(bays=(2, 2), high=3.0, ways=(('s', 0),), bunks=(), benches=(), niches=(), tables=(), pillars=(), hearth=None, seed=0, mat='iwchalk', cell=.15, tris=9000, wall=.55, pale=1., windows=(), smoke=None, gutter=False):
    """One room of bays[0] by bays[1], its middle at the origin. ways: (side, which bay from the west or the south) open to the next piece. bunks: (side, along, levels) places to lie 2.1 by 0.9 cut
    into a wall. benches: (x0, y0, x1, y1) 0.45 high, left standing. tables the same at 0.78. niches: (side, along, foot, wide, high). pillars: (x, y, half). hearth: (side, along). windows: (side, along) a splayed slot to the day, its glass and its light the caller's. smoke: the height
    above which old fires have blackened it. gutter: a worn channel down the middle along x."""
    m = Mesh(); W_, D = bays[0]*BAY, bays[1]*BAY; w, d = W_/2-wall, D/2-wall; g = rnd(seed, 31); deep = {q[0] for q in (*bunks, *niches, *windows)}|({hearth[0]} if hearth else set()); e = lambda s: 1.0 if s in deep else 0.; lo, hi = (-W_/2-e('w'), -D/2-e('s'), -.5), (W_/2+e('e'), D/2+e('n'), high+.6)     # a side with places dug into it wants a metre of solid ground beyond its bay, and no way there
    def wallpt(s, a, off=0.): return dict(n=(a, d+off), s=(a, -d-off), e=(w+off, a), w=(-w-off, a))[s]
    mid = lambda s, i: -(bays[0] if s in 'ns' else bays[1])*H2+H2+i*BAY
    def space(P):
        v = hollow.room(P, (0, 0, 0), (2*w, 2*d, high), .42); v = np.maximum(v, np.where(P[..., 2] < .5, -P[..., 2], -9)); cut = []
        flat = np.maximum(boxd(P, (-w, -d, -.0), (w, d, 1.0), .03), 0*v-9); v = np.minimum(v, flat)
        for s, i in ways: x, y = wallpt(s, mid(s, i), -.4); q = wallpt(s, mid(s, i), 1.6); cut.append(hollow.way(P, [(x, y, 0), (q[0], q[1], 0)], WAY, TALL, .55))
        for s, a, n in bunks:
            for k in range(n):
                z = .42+k*1.12; x, y = wallpt(s, a, .22); e = (1.06, .62) if s in 'ns' else (.62, 1.06); cut.append(boxd(P, (x-e[0], y-e[1], z), (x+e[0], y+e[1], z+.86), .14))
        for s, a, z, ww, hh in niches: x, y = wallpt(s, a, .02); e = (ww/2, .36) if s in 'ns' else (.36, ww/2); cut.append(boxd(P, (x-e[0], y-e[1], z), (x+e[0], y+e[1], z+hh), .08))
        for s, a in windows:
            for t in np.linspace(0, 1, 6): x, y = wallpt(s, a, -.05+t*.95); e = (.62-.34*t, .14) if s in 'ns' else (.14, .62-.34*t); cut.append(boxd(P, (x-e[0], y-e[1], 1.05+.55*t), (x+e[0], y+e[1], 2.15+.30*t), .08))
        if hearth: x, y = wallpt(hearth[0], hearth[1], .15); e = (.72, .58) if hearth[0] in 'ns' else (.58, .72); cut += [boxd(P, (x-e[0], y-e[1], .22), (x+e[0], y+e[1], 1.35), .22), boxd(P, (x-.24, y-.24+0, .9), (x+.24, y+.24, high+3), .12)]
        if cut: v = hollow.any_of(v, *cut)
        for x0, y0, x1, y1 in benches: v = hollow.less(v, boxd(P, (x0, y0, -.6), (x1, y1, .45), .05))
        for x0, y0, x1, y1 in tables: v = hollow.less(v, boxd(P, (x0, y0, -.6), (x1, y1, .78), .05), ); v = hollow.any_of(v, boxd(P, (x0-.02, y0-.02, .12), (x0+.12, y1+.02, .62), .04)) if x1-x0 > 9 else v
        for x, y, r in pillars: v = hollow.less(v, np.linalg.norm(P[..., :2]-[x, y], axis=-1)-(r+.35*np.clip((np.abs(P[..., 2]-high*.45)-high*.28)/(high*.3), 0, 1)**2), soft=.25)
        if gutter: v = np.minimum(v, np.maximum(np.hypot(P[..., 1]-.12*np.sin(P[..., 0]*.7), P[..., 2]-.10)-.25, np.abs(P[..., 0])-w))
        return v+.007*np.sin((P[..., 0]*.8+P[..., 1]*.8+P[..., 2]*1.3)*19.)*(P[..., 2] > .12)          # the slanting ribs a pick leaves
    hollow.skin(m, mat, space, lo, hi, cell, .075, .85, seed+3, .22, .5, tris=tris, tint=tone(pale=pale, smoke=smoke, soot=() if not hearth else ((*wallpt(hearth[0], hearth[1]), 1.75, 2.5),)), sharp=.72); level(m)
    m.solid((0, 0, -.2), (W_, D, .4)); m.solid((0, 0, high+.3), (W_, D, .5))
    for s in 'nesw':                                                   # walls between the doorways
        L = W_ if s in 'ns' else D; o = sorted(mid(q, i) for q, i in ways if q == s); a = -L/2
        for c in [*o, None]:
            b = L/2 if c is None else c-WAY
            if b-a > .05: x, y = wallpt(s, (a+b)/2, wall/2+(.62 if any(q[0] == s for q in bunks) else 0)); m.solid((x, y, high/2), (b-a, wall, high) if s in 'ns' else (wall, b-a, high))
            if c is not None: a = c+WAY; x, y = wallpt(s, c, wall/2); m.solid((x, y, TALL+.5), (2*WAY, wall, 1.) if s in 'ns' else (wall, 2*WAY, 1.))
    for s, a, n in bunks:
        for k in range(n): x, y = wallpt(s, a, .30); z = .42+k*1.12; m.solid((x, y, z-.12), (2.1, .9, .24) if s in 'ns' else (.9, 2.1, .24)); 
        for q in (-1, 1): x, y = wallpt(s, a+q*1.2, .3); m.solid((x, y, high/2), (.26, .9, high) if s in 'ns' else (.9, .26, high))
    for z, T in ((.45, benches), (.78, tables)): [m.solid(((a+c)/2, (b+e)/2, z/2), (c-a, e-b, z)) for a, b, c, e in T]
    for x, y, r in pillars: m.solid((x, y, high/2), (2*r, 2*r, high))
    return m


def flints(m, z=2.45, seed=0, step=.17, sheet='iwdress', slope=.05):
    """The band of flints that runs through chalk: dark knobs with a pale rind, half out of the wall, in ones and in runs, at about the height z. Call it once the walls stand: it asks them where they are."""
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    T = np.concatenate([q[0] for k in ('iwchalk', 'iwtrod') for q in m.parts.get(k, [])]); E = EmbreeScene(); TriangleMesh(E, T.astype('f4')); g = rnd(seed, 39); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); n = 0
    for ax in (0, 1):
        for f in (-1, 1):
            u = np.arange(lo[ax]+.3, hi[ax]-.3, step)
            for i, a in enumerate(u):
                if math.sin(a*2.1+f+seed)+.7*math.sin(a*5.3+2*f) < -.9: continue
                for k in range(int(g.integers(1, 4))):
                    h = z+slope*a+.05*math.sin(a*1.7)+g.normal(0, .035); o = np.zeros(3); o[ax] = a+g.uniform(-.08, .08); o[1-ax] = (lo[1-ax]+hi[1-ax])/2; o[2] = h; d = np.zeros(3); d[1-ax] = f; r = float(E.run(o[None].astype('f4'), d[None].astype('f4'), query='DISTANCE')[0])
                    if r > 30: continue
                    s = g.uniform(.05, .12); q = [s*1.5, s*1.5, s]; q[1-ax] = s*1.1; p = o+d*(r+s*.30); stone(m, p, q, seed*311+n, sheet, np.array([.36, .34, .33])*g.uniform(.7, 1.5), .10); n += 1
                    if n % 2 == 0: q = [s*1.75, s*1.75, s*1.2]; q[1-ax] = s*.55; stone(m, o+d*(r+s*.36)+[0, 0, .01], q, seed*311+n+7, 'iwtrod', 1.0, .12)          # the pale rind it sits in
    return m


def chips(seed=0, long=3., deep=.7, n=46, mat='iwchalk', big=.11):
    """What falls from a cut wall and is never swept: broken stone along its foot, thick at the wall (y = 0) and thin toward the south."""
    m = Mesh(); g = rnd(seed, 38)
    for i in range(n): s = big*g.uniform(.18, 1.)**1.6+.018; y = -deep*g.uniform(0, 1)**2.2-.03; stone(m, (g.uniform(-long/2, long/2), y, s*.22), (s*1.35, s, s*.72), seed*61+i, mat, g.uniform(.62, 1.02)*np.array([1., .95, .86]), .2)
    return m


def passage(kind='straight', seed=0, down=H2, mat='iwchalk', pale=1., half=WAY, high=TALL):
    """The way between rooms, one bay long: straight, turn, tee, end or down, as a drift is but narrower."""
    m = Mesh(); d = down if kind == 'down' else 0.; o = KINDS[kind]; far = H2+.6
    if d: sp = lambda P: hollow.way(P, [(0, far, 0), (0, H2-.4, 0), (0, -H2+.4, -d), (0, -far, -d)], half, high, .5)
    elif kind == 'end': sp = lambda P: hollow.way(P, [(0, .6, 0), (0, -far, 0)], half, high, .5)
    else: sp = lambda P: hollow.any_of(*[hollow.way(P, [(0, 0, 0), (SIDES[s][0]*far, SIDES[s][1]*far, 0)], half, high, .5) for s in o])
    if d:
        n = 10; rz, ty = d/n, (BAY-.8)/n
        def sp(P): y = P[..., 1]; i = np.clip(np.floor((H2-.4-y)/ty)+1, 0, n); w = hollow.way(P, [(0, far, 0), (0, H2-.4, 0), (0, -H2+.4, -d), (0, -far, -d)], half, high, .5); return np.maximum(np.minimum(w, np.maximum(np.abs(P[..., 0])-half, np.abs(P[..., 2]+i*rz-.4)-.42)), -(P[..., 2]+i*rz))
        for i in range(n+1): m.solid((0, H2-.4-(i-.5)*ty if 0 < i else H2-.2, -i*rz-.25), (2*half, ty if i else .4, .5)) if i else m.solid((0, H2-.2, -.25), (2*half, .4, .5))
        m.solid((0, -H2+.2, -d-.25), (2*half, .4, .5))
    else: m.solid((0, 0, -.2), (BAY, BAY, .4))
    hollow.skin(m, mat, sp, (-H2, -H2, -d-.4), (H2, H2, high+.45), .15 if d else .19, .06, .9, seed+41, .2, .6, tris=1500 if d else 900, tint=tone(foot=.4-d, pale=pale), sharp=.72); level(m)
    for s in 'nesw':
        x, y = SIDES[s]
        if s not in o: m.solid((x*(half+H2)/2, y*(half+H2)/2, high/2-d/2), (H2-half if x else BAY, H2-half if y else BAY, high+d))
        elif not d: [m.solid((x*(half+H2)/2+(y != 0)*q*(half+H2)/2, y*(half+H2)/2+(x != 0)*q*(half+H2)/2, high/2), (H2-half, H2-half, high)) for q in (-1, 1)]
    return m


def front(seed=0, state='hung', mat='iwstone'):
    """A house door in a rock-cut way: an odd frame of old timber with a sill and a light over it, its face at y = 0 toward the south. state: hung (the leaf is a piece of its own), jammed (boards of a leaf, askew), walled (stone)."""
    m = Mesh(); g = rnd(seed, 33); c = np.array([(1., .95, .9), (.72, .80, .78), (1.05, .82, .66), (.7, .66, .62), (.86, .92, .74), (1.1, 1.02, .9)][seed % 6]); w = .52
    for s in (-1, 1): craft.member(m, (s*(w+.08), .10, -.02), (s*(w+.08-.02*(seed % 3)), .10, 2.08), .17, .20, W, f'beam{seed % 2}', seed=seed+s, col=c); m.solid((s*(w+.12), .1, 1.1), (.26, .24, 2.2))
    craft.member(m, (-w-.24, .10, 2.12), (w+.24, .10, 2.12+.02*(seed % 3-1)), .20, .18, W, 'beam0', seed=seed, col=c); block(m, (0, -.02, -.05), (2*w+.46, .62, .13), 'iwtrod', .055, .02*(seed % 3-1), .92, '', .03, seed)
    if state == 'jammed':
        for i in range(4): x = -w+.13+i*.26; craft.member(m, (x+.05, .06+.02*i, .03), (x-.04, .16-.02*i, 2.02-.12*(i % 2)), .245, .04, W, f'board{i}', seed=i+seed, col=c*.85, up=(0, 1, 0))
        m.solid((0, .1, 1.05), (2*w, .12, 2.1)); [craft.member(m, (-w, .03, z), (w, .02, z+.05), .12, .035, W, 'board2', seed=int(z*9), col=c*.8, up=(0, 1, 0)) for z in (.42, 1.62)]
    if state == 'walled':
        z = .0
        for j in range(6):
            x = -w; h = g.uniform(.28, .38)
            while x < w-.05: L = min(g.uniform(.24, .46), w-x); block(m, (x+L/2, .13+g.uniform(-.02, .02), z), (L-.012, .22, h-.012), arris=.03, seed=int(g.integers(99)), skip='', jag=.012, col=g.uniform(.8, 1.05)); x += L
            z += h
        m.solid((0, .1, 1.05), (2*w, .24, 2.1))
    return m


def leaf(seed=0, w=.98, h=2.02):
    """A house door carried down from somewhere else, its old paint wearing off: four boards on two rails, or a framed one with panels. Hung at x = 0, it looks both ways."""
    m = Mesh(); g = rnd(seed, 37); c = 1.55*np.array([(.52, .95, .60), (1.25, 1.0, .46), (.86, .90, .96), (1.22, .66, .48), (.66, .90, 1.12), (1., .96, .90)][seed % 6]); T = lambda: c*g.uniform(.82, 1.1)
    if seed % 2: 
        for i in range(4): craft.member(m, ((i+.5)*w/4, 0, .02), ((i+.5)*w/4+g.uniform(-.006, .006), 0, h-g.uniform(0, .03)), w/4-.006, .045, W, f'board{i}', seed=seed+i, col=T(), up=(0, 1, 0))
        for z in (.32, 1.05, h-.28): [craft.member(m, (.03, y, z), (w-.03, y, z), .13, .03, W, 'board2', seed=int(z*9), col=T()*.9, up=(0, 1, 0)) for y in (-.034, .034)]
    else:
        [craft.member(m, ((i+.5)*w/5, 0, .04), ((i+.5)*w/5, 0, h-.04), w/5-.003, .022, W, f'board{i % 4}', seed=seed+i, col=T()*.8, up=(0, 1, 0)) for i in range(5)]
        for x in (.065, w/2, w-.065): craft.member(m, (x, 0, .0), (x, 0, h), .12, .055, W, 'beam1', seed=int(x*9), col=T(), up=(0, 1, 0))
        for z in (.10, .74, 1.36, h-.07): craft.member(m, (.0, 0, z), (w, 0, z), .13, .060, W, 'board3', seed=int(z*7), col=T(), up=(0, 1, 0))
    for y in (-.04, .04): from lite import ironwork; ironwork.ring(m, (w-.10, y, 1.0), (0, 1 if y > 0 else -1, 0), .05, .010, I)
    m.solid((w/2, 0, h/2), (w, .07, h)); return m


def fort(size=(16., 13.), high=7.2, seed=0, keep=(-3.4, 2.6, 7.4, 6.4, 12.6), tower=(6.3, 4.5, 2.7, 11.0), gate=(-2.4, 4.6), bridge=9.5, stair=True, lean_=.13, cell=.36, tris=33000, windows=()):
    """A fort that was never built: one hill with the ground quarried away from it. Its foot is z = 0 and its front looks south. keep: (x, y, wide, deep, top); tower: (x, y, radius, top); gate: (x, height of its sill)
    with a bridge of rock left standing `bridge` metres long to it. All of it is one skin, its faces ribbed by picks, its edges gone round in the rain. Gives .gate: where its door hangs."""
    m = Mesh(); w, d = size[0]/2, size[1]/2; kx, ky, kw, kd, kt = keep; tx, ty, tr, tt = tower; gx, gz = gate; L = bridge
    def slab(P, x, y, hw, hd, top, k=lean_, r=.5): z = np.clip(P[..., 2], -2, top); q = np.stack((np.abs(P[..., 0]-x)-(hw-k*z), np.abs(P[..., 1]-y)-(hd-k*z), P[..., 2]-top), -1)+r; return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-r
    def solid(P):
        X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; a = slab(P, 0, 0, w+.9, d+.9, high); b = slab(P, kx, ky, kw/2+1.2, kd/2+1.2, kt, .10); r = np.hypot(X-tx, Y-ty); c = np.maximum(r-(tr+.5-.07*np.clip(Z, 0, tt)), Z-tt)
        yard_ = boxd(P, (-w+1.7, -d+1.7, high-1.25), (w-1.7, d-1.7, high+4), .35); a = np.maximum(a, -yard_)                  # a walk behind a parapet
        for (x0, y0, hw, hd, top, n) in ((0, 0, w, d, high, 0), (kx, ky, kw/2, kd/2, kt, 1)):                             # merlons: the parapet let down between them, no two gaps alike
            v = a if n == 0 else b; k = 1.75 if n == 0 else 1.9; u = np.where(np.abs(np.abs(X-x0)-hw+lean_*top) < np.abs(np.abs(Y-y0)-hd+lean_*top), Y-y0, X-x0); gap = np.abs(((u/k+.5+.10*np.sin(u*1.3+seed)) % 1)-.5)*k; notch = np.maximum(.42+.10*np.sin(u*2.1+seed)-gap, 0)*0+gap-(.40+.10*np.sin(u*1.7+seed+n)); v = np.maximum(v, -np.maximum(notch, (top-.80-.18*np.sin(u*.9+n))-Z)); v = np.maximum(v, Z-(top-.86)); a, b = (v, b) if n == 0 else (a, v)
        inner = boxd(P, (kx-kw/2+1.0, ky-kd/2+1.0, kt-1.3), (kx+kw/2-1.0, ky+kd/2-1.0, kt+4), .4); b = np.maximum(b, -inner); cin = np.maximum(r-(tr-.85), (tt-1.1)-Z); an = np.arctan2(Y-ty, X-tx)*tr; gap = np.abs(((an/1.7+.5) % 1)-.5)*1.7-.36; c = np.maximum(np.maximum(c, -cin), Z-(tt-.80))
        for bx, by, br_, bt in ((-w+.2, -d+.2, 2.1, high-.6), (w-.2, -d+.2, 2.3, high-.3), (w*.42, -d-.1, 1.5, high-2.0), (-w+.1, d*.1, 1.6, high-1.6), (-w+.2, d-.2, 2.2, high-.8), (w*.1, d+.1, 1.6, high-1.4)):          # the corners were left fat, and a few ribs between them
            q = np.maximum((np.hypot(X-bx, Y-by)-(br_-.17*np.clip(Z, 0, bt)))*.95, Z-bt); a = hollow.any_of(a, q, soft=.32)
        v = hollow.any_of(a, b, c, soft=.28)
        # the bridge: a wall of rock with a hole worn and cut through it
        br = np.maximum(np.abs(X-gx)-(1.75+.22*np.clip(gz-Z, 0, 9)*.8), np.maximum(Z-gz, np.maximum(-d-L-Y, Y+d-2.2))); hole = hollow.ball(P, (gx, -d-L*.52, .6), (4., L*.36, gz-1.45)); v = hollow.any_of(v, np.maximum(br, -hole), soft=.35)
        v = np.maximum(v, -hollow.way(P, [(gx, -d-1.6, gz), (gx, -d+3.6, gz)], 1.18, 2.75, .5))
        for x, y, z, side in (): h = np.array([.17, 1.6, .52]) if side in 'ns' else np.array([1.6, .17, .52]); q = np.abs(P-[x, y, z])-h; v = np.maximum(v, -(np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)))
        rib = .034*np.sin((X*.75+Y*.75)*6.+Z*7.+1.2*np.sin(Z*.9))*np.clip(Z, 0, 1)+.15*(np.abs(((Z/1.35+.06*np.sin(X*.8)+.06*np.sin(Y*.7)) % 1)-.5) > .455); return v+rib
    lo, hi = (-w-3.2, -d-L-.1, -.9), (w+3.4, d+2.4, max(kt, tt)+.8)
    def tint(P, N):
        n = _noise(P, 5, 2.6, 4); q = _noise(P*[1, 1, .16], 9, .9, 3); up = np.clip(N[:, 2], 0, 1); down = np.clip(-N[:, 2]*2, 0, 1); C = np.ones((len(P), 3))*(.93+.10*n)[:, None]; run = np.clip(q*1.9-.10, 0, 1)*(1-up)*.62; C = C*(1-1.25*run[:, None]*np.array([.60, .62, .78])); C = C*(1-(np.clip((1.1+.6*n-P[:, 2])/1.5, 0, 1)*.60)[:, None]*np.array([.75, .52, 1.])); C = C*(1-(up*np.clip(.5+n, 0, 1)*.40)[:, None]*np.array([.7, .45, 1.])); return np.clip(C*(1-.35*down[:, None]), 0, 1.12)
    hollow.skin(m, 'iwchalk', lambda P: -solid(P), lo, hi, cell, .055, 2.1, seed+51, .5, .4, tris=tris, tint=tint, sharp=.62, open_='')
    F3 = np.concatenate([p[0] for p in m.parts['iwchalk']]); from embreex.rtcore_scene import EmbreeScene; from embreex.mesh_construction import TriangleMesh; E = EmbreeScene(); TriangleMesh(E, F3.astype('f4'))
    for x, y, z, side in windows:                                        # each slot was cut square into a panel dressed flat for it, with a hood and a sill left standing
        o = dict(n=(0, 1), s=(0, -1), e=(1, 0), w=(-1, 0))[side]; n = np.array([*o, 0.]); t = np.array([-o[1], o[0], 0.]); yaw = math.atan2(o[1], o[0])+math.pi/2; c = np.array([x, y, z], float); hit = []
        for u in (-.45, 0, .45):
            for w_ in (-.6, 0, .7): q = c+t*u+[0, 0, w_]+n*6; r = E.run(q[None].astype('f4'), -n[None].astype('f4'), query='DISTANCE'); hit.append(6-float(r[0]))
        f = max(hit)-.04; B = c+n*f; q = lambda u, d_, w_: B+t*u+n*d_+[0, 0, w_]
        for s in (-1, 1): block(m, q(s*.33, -.56, -.72), (.34, 1.36, 1.62), 'iwchalk', .035, yaw, .96, 'b', .012, int(9+s+x))
        block(m, q(0, -.54, .88), (1.06, 1.52, .22), 'iwchalk', .05, yaw, 1.0, '', .015, int(3+abs(y))); block(m, q(0, -.53, -.90), (1.02, 1.54, .16), 'iwchalk', .05, yaw, 1.0, '', .015, int(5+abs(x))); Q = np.array([q(-.17, +.045, -.75), q(.17, +.045, -.75), q(.17, +.045, .9), q(-.17, +.045, .9)]); k = np.cross(Q[1]-Q[0], Q[2]-Q[0]) @ n < 0; m.quad('iwearth', *(Q[::-1] if k else Q), None, .05)
    gg = np.random.default_rng(seed+61)                                  # the battlements were cut square and are square still where nobody has leaned on them
    def merlon(x, y, z, yaw, wide=1.12, deep=.66, h=1.0):
        q = gg.random(); c = gg.uniform(.86, 1.06); wide *= gg.uniform(.86, 1.08); h *= gg.uniform(.86, 1.10) if q > .22 else gg.uniform(.30, .60)
        block(m, (x, y, z-.35), (wide, deep, .35+h*.62), 'iwchalk', .06, yaw, c*.97, 'b', .035, int(gg.integers(999))); q > .22 and block(m, (x+gg.uniform(-.02, .02), y, z+h*.60), (wide*gg.uniform(.92, 1.0), deep*.96, h*.40), 'iwchalk', .085, yaw+gg.uniform(-.03, .03), c, '', .045, int(gg.integers(999)))
        if q < .22: stone(m, (x+gg.uniform(-.3, .3), y, z+h+.02), gg.uniform(.22, .42, 3), int(gg.integers(999)), 'iwchalk', c, .2)
    for x0, y0, hw, hd, z in ((0, 0, w-lean_*high-.38+.95, d-lean_*high-.38+.95, high-.86), (kx, ky, kw/2-.52, kd/2-.52, kt-.86)):
        for (ax, ay, L_, yaw) in ((0, -hd, hw, 0), (0, hd, hw, 0), (-hw, 0, hd, math.pi/2), (hw, 0, hd, math.pi/2)):
            n = max(2, round(2*L_/1.82)); [merlon(x0+(ax or u), y0+(ay or u), z, yaw) for u in np.linspace(-L_+.35, L_-.35, n) if not (z < 7 and ay < 0 and abs(x0+u-gx) < 1.2 and False)]
    for i in range(8): a = math.tau*(i+.5)/8; merlon(tx+2.06*math.cos(a), ty+2.06*math.sin(a), tt-.80, a+math.pi/2, .92, .56, .92)
    for s in (-1, 1):                                                   # the gate's own frame, and a low wall each side of the bridge, worn through in places
        for j in range(4): block(m, (gx+s*(.80+.03*(j % 2)), -d+2.45, gz+j*.55), (.34+.06*(j % 2), .46, .545), 'iwchalk', .035, 0, .94+.04*(j % 2), 'b', .012, j+9)
        g_ = np.random.default_rng(seed+int(s)+3); yy = -d-.9
        while yy > -d-L+.5: l_ = g_.uniform(.7, 1.3); (g_.random() > .20) and block(m, (gx+s*1.52, yy-l_/2, gz-.12), (.40, l_-.03, g_.uniform(.42, .66)), 'iwchalk', .07, 0, g_.uniform(.9, 1.02), 'b', .035, int(g_.integers(99))); yy -= l_
    for i in range(5): block(m, (gx+(i-2)*.42, -d+2.42, gz+2.2+.10*(2-abs(i-2))), (.41, .50, .40), 'iwchalk', .035, 0, .98-.03*(i % 2), '', .012, i+20)
    top = high-1.25; m.solid((0, 0, gz/2-.3), (2*w-1., 2*d-1., gz+.6)); m.solid((0, 1.7, (gz+top)/2), (2*w-1., 2*d-4.4, top-gz)); [m.solid(((a+b)/2, -d+1.9, (gz+top)/2), (b-a, 3.4, top-gz)) for a, b in ((-w+.5, gx-.95), (gx+.95, w-.5))]          # solid to the gate's sill; over it, the way in is left open
    [m.solid((s*(w-.35), 0, high/2), (1.6, 2*d, high)) for s in (-1, 1)]; m.solid((0, d-.35, high/2), (2*w, 1.6, high)); [m.solid(((a+b)/2, -d+.35, high/2), (b-a, 1.6, high)) for a, b in ((-w, gx-.95), (gx+.95, w))]; m.solid((gx, -d+.35, gz/2), (1.9, 1.6, gz)); m.solid((gx, -d-L/2, gz-.5), (3.4, L, 1.)); m.solid((kx, ky, kt/2), (kw-.6, kd-.6, kt-1.3)); m.solid((tx, ty, tt/2), (tr*1.7, tr*1.7, tt-1.))
    if stair:                                                           # up the east face, each step cut square and then trodden hollow
        n = 17; y0, r, t = -d+1.6, (high-1.25)/17, .38; face = lambda z: w-lean_*z
        for i in range(n): z = r*(i+1); xo = w+1.25-lean_*z*.35; xi = face(z)-.5; block(m, ((xo+xi)/2, y0+(i+.5)*t, -.3 if i < 3 else z-1.3), (xo-xi, t+.02, z+.3 if i < 3 else 1.3), 'iwchalk', .045, 0, .90+.10*((i*7) % 5)/5, '', .012, i)
        q = [(w+1.25, y0, -.4), (w-.5, y0, -.4), (w+1.25, y0+n*t+1.4, -.4), (w-.5, y0+n*t+1.4, -.4)]
        for i in range(6): z1 = r*3*(i+1)-.9; (z1 > .2) and block(m, (w+.35-lean_*z1*.4, y0+(i*3+1.5)*t+.15, -.4), (1.5, 3*t+.25, z1+.45), 'iwchalk', .10, 0, .84, 'b', .05, i+40)
        z = r*n; block(m, (w-.35, y0+n*t+.62, z-1.4), (2.6-lean_*z, 1.28, 1.4), 'iwchalk', .06, 0, .95, '', .02, 77); block(m, (w-.1, y0+n*t+.62, -.4), (1.6, 1.2, z-.9), 'iwchalk', .12, 0, .84, 'b', .05, 78); m.stair = (w, y0, n, t, r)
    if stair: m.hull([(x, y, z) for x in (w-.8, w+1.8) for y, z in ((-d+1.6, 0), (-d+1.6+17*.38, high-1.25), (-d+1.6+17*.38+1.3, high-1.25), (-d+1.6+17*.38+1.3, 0))])
    level(m)
    m.gate = (gx, -d+2.6, gz); return m


def blocks(seed=0, n=5, mat='iwchalk'):
    """Cut blocks, stacked on skids as the crew left them."""
    m = Mesh(); g = rnd(seed, 34); L, D, H_ = 1.15, .62, .55; k = 0
    for x in (-.8, .8): craft.member(m, (x, -1.3, .07), (x, 1.3, .07), .16, .14, W, 'beam0', seed=int(x*5)+9, col=.7)
    for z, row in enumerate(((-.66, 0, .66), (-.36, .34), (0,))):
        for y in row:
            for x in ((-.60, .60) if z < 2 else (.1,)):
                if k >= n*2: break
                k += 1; block(m, (x+g.uniform(-.04, .04), y+g.uniform(-.03, .03), .14+z*H_), (L, D, H_-.01), mat, .035, g.uniform(-.05, .05), g.uniform(.82, 1.02), '', .02, k)
    m.solid((0, 0, .7), (2.4, 2., 1.4)); return m


def crane(seed=0, high=5.2, reach=3.6, load=True):
    """A quarry crane: a mast on crossed sleepers, stayed behind, an arm with a knee, a windlass on the mast; its rope goes from the drum up the mast, along the arm and down to the hook."""
    m = Mesh(); g = rnd(seed, 35); c = .82; b = lambda a, e, s=.24, r='beam0', k=0: craft.member(m, a, e, s, s, W, r, seed=k, col=c)
    b((0, 0, 0), (0, 0, high), .34); b((-1.5, 0, .13), (1.5, 0, .13), .28, 'beam1', 1); b((0, -1.7, .14), (0, 1.9, .14), .28, 'beam1', 2); [b((x*1.35, 0, .2), (x*.12, 0, 1.9), .17, 'beam1', 3) for x in (-1, 1)]; b((0, 1.75, .2), (0, .14, 2.4), .17, 'beam1', 5)
    tip = np.array([0, -reach, high+.75]); b((0, .55, high-.10), tip+[0, -.25, .06], .26, 'beam0', 6); b((0, -.10, high-1.9), (0, -reach*.62, high+.34), .18, 'beam1', 7); craft.hoop(m, (0, 0, high-.12), (0, 0, 1), .35, .35, .16, I, 'strap'); craft.hoop(m, (0, 0, high-1.9), (0, 0, 1), .35, .35, .10, I, 'strap')
    for s in (-1, 1): craft.member(m, tip+[s*.17, .22, .0], tip+[s*.17, -.34, -.02], .05, .30, W, 'board1', col=c)
    hoist.sheave(m, tip+[0, -.1, -.02], (1, 0, 0), .19, .09, I, 'bar'); z = 1.05
    for s in (-1, 1): craft.member(m, (s*.42, -.62, z-.12), (s*.42, .22, z-.12), .11, .16, W, 'beam1', col=c); craft.member(m, (s*.42, -.55, z-.2), (s*.16, 0, .4), .11, .11, W, 'beam1', col=c); craft.pin(m, (s*.36, -.45, z), (s*.72, -.45, z), .024, I, 'bar'); craft.member(m, (s*.68, -.45, z), (s*.68, -.45+.28*s, z+.26), .03, .05, I, 'bar', arris=.004); craft.pin(m, (s*.66, -.45+.28*s, z+.26), (s*.98, -.45+.28*s, z+.26), .02, W, 'edge')
    hoist.drum(m, (-.36, -.45, z), (.36, -.45, z), .13, W, 'beam0', (F, 'rope'), 11, .018, cheek=.23, sides=10); craft.rope(m, [(0, -.45-.14, z+.05), (0, -.42, high-.5), tip+[0, .12, .12]], .018, F); drop = 2.1 if load else 3.6; e = tip+[0, -.1-.20, -drop]; craft.rope(m, [tip+[0, -.1-.20, 0], e], .018, F); hoist.hook(m, e+[0, 0, -.06], .09, .026, I, 'bar')
    if load: L = block(m, e+[0, 0, -1.28], (1.0, .6, .52), 'iwchalk', .03, .25, .95, '', .015, 4); hoist.sling(m, e+[0, 0, -.12], e+[0, 0, -1.02], (1.0, .6, .52), .014, F, 'rope', .25)
    m.solid((0, 0, high/2), (.4, .4, high)); m.solid((0, 0, .15), (3., .3, .3)); m.solid((0, .1, .15), (.3, 3.5, .3)); m.solid((0, -.4, .8), (1., .6, .9)); return m


def wedged(w=3.6, d=3.2, seed=0, gap=None):
    """A plank floor wedged between two walls that stand w apart, on beams driven into sockets. gap: (x0, y0, x1, y1) left open for a stair."""
    m = Mesh(); g = rnd(seed, 36)
    for y in np.linspace(-d/2+.2, d/2-.2, max(2, round(d/1.1))): craft.member(m, (-w/2-.25, y, -.17), (w/2+.25, y+g.uniform(-.05, .05), -.17+g.uniform(-.02, .02)), .19, .22, W, 'beam0', seed=int(y*9)+20, col=.8)
    n = round(d/.25)
    for i in range(n):
        y = -d/2+(i+.5)*d/n; S = [(-w/2, w/2)]
        if gap and gap[1] < y < gap[3]: S = [(-w/2, gap[0]), (gap[2], w/2)]
        for a, b in S:
            if b-a > .2: craft.member(m, (a+g.uniform(0, .08), y, -.03), (b-g.uniform(0, .08), y, -.03), d/n-.012, .05, W, f'board{i % 4}', seed=i+seed, col=g.uniform(.74, 1.05), arris=.004)
    m.solid((0, 0, -.12), (w, d, .24)) if not gap else [m.solid(((a+b)/2, (y0+y1)/2, -.12), (b-a, y1-y0, .24)) for a, b, y0, y1 in ((-w/2, w/2, -d/2, gap[1]), (-w/2, w/2, gap[3], d/2), (-w/2, gap[0], gap[1], gap[3]), (gap[2], w/2, gap[1], gap[3])) if b-a > .1 and y1-y0 > .1]
    return m
