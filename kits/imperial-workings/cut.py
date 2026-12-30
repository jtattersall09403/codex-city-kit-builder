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


def tone(foot=.5, pale=1.0, soot=()):
    """Damp at the foot, green in the lap of it, smoke over a fire: soot is ((x, y, z, reach), ...)."""
    def f(P, N):
        n = _noise(P, 5, 1.5, 3); k = pale*(.90+.13*n); low = np.clip((foot+.35*n-P[:, 2])/.7, 0, 1)*(N[:, 2] < .7); C = k[:, None]*(1-low[:, None]*np.array([.42, .34, .50]))
        for x, y, z, r in soot: q = np.clip(1.25-np.linalg.norm((P-[x, y, z])*[1, 1, .6], axis=1)/r, 0, 1); C = C*(1-.72*q[:, None])
        return np.clip(C, 0, 1.15)
    return f


def boxd(P, lo, hi, r=.05): lo, hi = np.asarray(lo, float), np.asarray(hi, float); return hollow.room(P, ((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]), hi-lo, r)


def chamber(bays=(2, 2), high=3.0, ways=(('s', 0),), bunks=(), benches=(), niches=(), tables=(), pillars=(), hearth=None, seed=0, mat='iwchalk', cell=.15, tris=9000, wall=.55, pale=1.):
    """One room of bays[0] by bays[1], its middle at the origin. ways: (side, which bay from the west or the south) open to the next piece. bunks: (side, along, levels) places to lie 2.1 by 0.9 cut
    into a wall. benches: (x0, y0, x1, y1) 0.45 high, left standing. tables the same at 0.78. niches: (side, along, foot, wide, high). pillars: (x, y, half). hearth: (side, along)."""
    m = Mesh(); W_, D = bays[0]*BAY, bays[1]*BAY; w, d = W_/2-wall, D/2-wall; g = rnd(seed, 31); deep = {q[0] for q in (*bunks, *niches)}|({hearth[0]} if hearth else set()); e = lambda s: 1.0 if s in deep else 0.; lo, hi = (-W_/2-e('w'), -D/2-e('s'), -.5), (W_/2+e('e'), D/2+e('n'), high+.6)     # a side with places dug into it wants a metre of solid ground beyond its bay, and no way there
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
        if hearth: x, y = wallpt(hearth[0], hearth[1], .15); e = (.72, .58) if hearth[0] in 'ns' else (.58, .72); cut += [boxd(P, (x-e[0], y-e[1], .22), (x+e[0], y+e[1], 1.35), .22), boxd(P, (x-.24, y-.24+0, .9), (x+.24, y+.24, high+3), .12)]
        if cut: v = hollow.any_of(v, *cut)
        for x0, y0, x1, y1 in benches: v = hollow.less(v, boxd(P, (x0, y0, -.6), (x1, y1, .45), .05))
        for x0, y0, x1, y1 in tables: v = hollow.less(v, boxd(P, (x0, y0, -.6), (x1, y1, .78), .05), ); v = hollow.any_of(v, boxd(P, (x0-.02, y0-.02, .12), (x0+.12, y1+.02, .62), .04)) if x1-x0 > 9 else v
        for x, y, r in pillars: v = hollow.less(v, np.linalg.norm(P[..., :2]-[x, y], axis=-1)-(r+.35*np.clip((np.abs(P[..., 2]-high*.45)-high*.28)/(high*.3), 0, 1)**2), soft=.25)
        return v
    hollow.skin(m, mat, space, lo, hi, cell, .055, .8, seed+3, .25, .5, tris=tris, tint=tone(pale=pale, soot=() if not hearth else ((*wallpt(hearth[0], hearth[1]), 1.5, 1.5),)), sharp=.72)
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
    hollow.skin(m, mat, sp, (-H2, -H2, -d-.4), (H2, H2, high+.45), .15 if d else .19, .06, .9, seed+41, .2, .6, tris=1500 if d else 900, tint=tone(foot=.4-d, pale=pale), sharp=.72)
    for s in 'nesw':
        x, y = SIDES[s]
        if s not in o: m.solid((x*(half+H2)/2, y*(half+H2)/2, high/2-d/2), (H2-half if x else BAY, H2-half if y else BAY, high+d))
        elif not d: [m.solid((x*(half+H2)/2+(y != 0)*q*(half+H2)/2, y*(half+H2)/2+(x != 0)*q*(half+H2)/2, high/2), (H2-half, H2-half, high)) for q in (-1, 1)]
    return m


def front(seed=0, state='hung', mat='iwstone'):
    """A house door in a rock-cut way: an odd frame of old timber with a sill and a light over it, its face at y = 0 toward the south. state: hung (the leaf is a piece of its own), jammed (boards of a leaf, askew), walled (stone)."""
    m = Mesh(); g = rnd(seed, 33); c = np.array([(1., .95, .9), (.72, .80, .78), (1.05, .82, .66), (.7, .66, .62), (.86, .92, .74), (1.1, 1.02, .9)][seed % 6]); w = .52
    for s in (-1, 1): craft.member(m, (s*(w+.08), .10, -.02), (s*(w+.08-.02*(seed % 3)), .10, 2.08), .17, .20, W, f'beam{seed % 2}', seed=seed+s, col=c); m.solid((s*(w+.12), .1, 1.1), (.26, .24, 2.2))
    craft.member(m, (-w-.24, .10, 2.12), (w+.24, .10, 2.12+.02*(seed % 3-1)), .20, .18, W, 'beam0', seed=seed, col=c); block(m, (0, .05, -.04), (2*w+.3, .42, .12), arris=.03, seed=seed, skip='')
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
