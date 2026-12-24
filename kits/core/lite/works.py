"""The built things every place needs, made once: an awning on posts, a screen, a boat, a jetty, a ladder and a stair.

    from lite import works, rooms
    m.add(works.canopy(3.6, 2.9, DYES, 'red', WOOD, FIBRE, posts='sawn'))
    m.add(works.screen(2.0, 1.7, FIBRE, WOOD, broken=.08))
    m.add(works.boat(5.2, 1.4, .55, WOOD, skin='lapped'), (x, y, 0), yaw)
    m.add(works.jetty([(0, 0), (9, 0), (9, 6)], 2.2, WOOD, FIBRE, z=1.1))
    m.add(works.ladder(3.2, WOOD, FIBRE))
    st = rooms.stairs(lower, upper, width=.95)              # plans it, with 2.05 m of air over every tread, or gives None
    m.add(works.stairs(st, WOOD))

Each returns a Mesh with its collision and wears only the stocks it is given (lite/wares.py says how to make them). A counter,
a rig, a mooring stone and whatever else says whose place it is stay that place's own.

From Tsonac and Thorn (canopy, boat), the fort at Thornmoth (screen, lapped planks, jetty), Highwater (poles), and Thorn's rooms
(the planner, kits/core/lite/rooms.py).
"""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box
from . import craft, wares
from .mesh import Mesh

Z = np.array([0, 0, 1.])
_arr = lambda v: np.asarray(v, float)
BOARDS = ('board0', 'board1', 'board2', 'board3')


def pole(m, a, b, r, stock, kind='pole', col=.88, sides=7, taper=.86, tide=None, seed=0, caps=(True, True)):
    """A post or a rail between two points. 'pole': round and barked, never quite straight, thicker where a branch was. 'sawn':
    squared, 1.8 r a side. 'bamboo': jointed cane, a ridge at every joint (give it a fibre stock). tide: the height water stands
    at; the wood is dark and green below it."""
    a, b = _arr(a), _arr(b); L = np.linalg.norm(b-a); g = craft._chance(seed, a+b*.37); f, x, y = craft.frame(a, b)
    if kind == 'sawn': craft.member(m, a, b, 1.8*r, 1.8*r, stock, f'beam{int(g.integers(2))}', arris=.010, col=col, seed=int(g.integers(999)), taper=max(taper, .92), ends=caps); return
    if kind not in ('pole', 'bamboo'): raise ValueError(f'no pole {kind!r}')
    if kind == 'pole':
        k = 2 if L < .7 else 3 if L < 2.2 else 4 if L < 4 else 5; S = np.r_[0, np.sort((np.arange(1, k)+g.uniform(-.25, .25, k-1))/k), 1]; R = r*(1-(1-taper)*S)*np.r_[1, g.uniform(.94, 1.09, k-1), 1]; bend = np.r_[[[0, 0]], g.uniform(-.28, .28, (k-1, 2)), [[0, 0]]]*r
        if tide is not None and abs(f[2]) > .5:
            more = [s for s in ((tide-.10-a[2])/(b[2]-a[2]), (tide+.70-a[2])/(b[2]-a[2])) if .02 < s < .98 and min(abs(S-s)) > .02]; S2 = np.sort(np.r_[S, more]); R, bend, S = np.interp(S2, S, R), np.stack([np.interp(S2, S, bend[:, i]) for i in (0, 1)], 1), S2
        row, v = f'beam{int(g.integers(2))}', None; dark = np.ones(len(S))
    else:
        sides = min(sides, 6 if r > .06 else 5); n = max(2, round(L/.46)); S, R, dark = [0.], [r], [.9]
        for i in range(1, n): s = (i+g.uniform(-.12, .12))/n; e = min(.012/L, .2/n); S += [s-e, s, s+e]; R += [r*.97, r*1.10, r*.95]; dark += [1., 1.12, .62]
        S, R, dark = np.r_[S, 1.], np.r_[R, r]*(1-(1-taper)*np.r_[S, 1.]), np.r_[dark, .95]; bend = np.zeros((len(S), 2)); row = 'bark'
    A = np.linspace(0, math.tau, sides+1); C = a+(b-a)*S[:, None]+x*bend[:, :1]+y*bend[:, 1:]; P = C[:, None]+R[:, None, None]*(np.cos(A)[None, :, None]*x+np.sin(A)[None, :, None]*y); i, half = np.arange(sides+1), (sides+1)//2; t = np.where(i <= half, i/half, (sides-i)/(sides-half)); t = .04+.92*t if kind == 'pole' else .22+.5*t; u0 = g.random(); c = np.ones((len(S), sides+1, 3))*(col*g.uniform(.92, 1.06)*dark)[:, None, None]
    if tide is not None: c = c*(1-np.clip(1-(P[..., 2]-tide)/.70, 0, 1)[..., None]*np.array([.58, .48, .66]))
    m.grid(stock.mat, P, np.stack(np.broadcast_arrays((u0+S*L/stock.metres)[:, None], stock.v(row, t)[None]), -1), c, True, flip=True)
    end = 'end' if 'end' in stock.rows else row; size = stock.tall(end)/stock.metres*.48; o = math.floor(g.random()/(2*size+.004))*(2*size+.004)+size+.002
    for on, i, n in ((caps[0], 0, -f), (caps[1], -1, f)):
        if not on: continue
        ring = P[i, :-1]; uv = [(o+size*math.cos(q), float(stock.v(end, .5+.46*math.sin(q)))) for q in A[:-1]]
        if np.cross(ring[1]-ring[0], ring[2]-ring[1]) @ n < 0: ring, uv = ring[::-1], uv[::-1]
        for j in range(1, sides-1): m.tris(stock.mat, [ring[0], ring[j], ring[j+1]], [uv[0], uv[j], uv[j+1]], .92*col*(1 if kind == 'pole' else .5))


def bind(m, at, axis, r, n, fibre, rope=.011, sides=6, col=1.):
    """n turns of rope round something round: a sleeve that rises over each turn, its two ends down on the wood."""
    at = _arr(at); f, x, y = craft.frame(at, at+_arr(axis)); A = np.linspace(0, math.tau, sides+1); k = 2*n+1; o = 1/math.cos(math.pi/sides); R = _arr([r-.003 if i in (0, k-1) else r*o+rope*(1.5 if i % 2 else .3) for i in range(k)]); s = (np.arange(k)-n)*rope
    P = at+f*s[:, None, None]+R[:, None, None]*(np.cos(A)[:, None]*x+np.sin(A)[:, None]*y); u = A*r/fibre.metres; u = np.broadcast_to(u, (k, sides+1))+.13*(np.arange(k)//2)[:, None]; v = np.broadcast_to(_arr([float(fibre.v('rope', .5 if i % 2 else .02)) for i in range(k)])[:, None], u.shape)
    m.grid(fibre.mat, P, np.stack([u, v], -1), np.broadcast_to(_arr([1. if i % 2 else .5 for i in range(k)])[:, None]*col, u.shape), True, flip=True)


def planks(m, g, u, z, wood, w=.24, thick=.05, col=.92, over=(.0, .07), gap=.013, seed=0, under=True, new=.08):
    """Split boards laid along u over any outline g (metres, flat), top at z: no two of one width, tone or length, the odd one new, cut to the outline where it is not square to them."""
    r = np.random.default_rng(seed); u = craft.unit(np.r_[u, 0.][:2]); v = np.array([-u[1], u[0]]); R = np.stack([u, v]); q = sh.transform(g, lambda P: P @ R.T); x0, y0, x1, y1 = q.bounds; n = max(1, round((y1-y0)/w)); c = r.uniform(.78, 1.24, n); c = y0+np.r_[0, np.cumsum(c)]/c.sum()*(y1-y0)
    for i in range(n):
        for p in sh.get_parts(q & box(x0-1, c[i]+gap/2, x1+1, c[i+1]-gap/2)):
            if p.geom_type != 'Polygon' or p.area < .004: continue
            a, _, b, _ = p.bounds; square = p.area > .995*(b-a)*(p.bounds[3]-p.bounds[1]); lo, hi = p.bounds[1], p.bounds[3]
            P = _arr([(a-r.uniform(*over), lo), (b+r.uniform(*over), lo), (b, hi), (a, hi)]) if square else np.array(sh.orient_polygons(p).exterior.coords)[:-1]
            if square: P[2, 0], P[3, 0] = P[1, 0]+r.uniform(-.004, .004), P[0, 0]+r.uniform(-.004, .004)
            h = z+r.uniform(-.006, .006); tilt = r.uniform(-.004, .004, 2); H = h+tilt[0]*(P[:, 0]-a)/max(b-a, 1e-6)+tilt[1]*(P[:, 1]-lo)/(hi-lo); T = np.column_stack((P @ R, H)); B = T-Z*thick; k = col*(r.uniform(.72, 1.03) if r.random() > new else 1.26); row = BOARDS[int(r.integers(4))]; u0 = r.random(); k0 = r.uniform(0, max(.001, .94-min(.94, (hi-lo)/wood.tall(row)))); s = min(.94, (hi-lo)/wood.tall(row)); uv = np.column_stack((u0+P[:, 0]/wood.metres, wood.v(row, .03+k0+s*(P[:, 1]-lo)/(hi-lo))))
            m.poly(wood.mat, T, uv, k)
            if under: m.poly(wood.mat, B[::-1], uv[::-1], .45*k)
            for j in range(len(P)):
                o = (j+1) % len(P); d = P[o]-P[j]; L = math.hypot(*d)
                if L < 1e-4: continue
                cut = abs(d[0]) < .5*L; e = [float(wood.v('end' if cut else 'edge', y)) for y in ((.35, .62) if cut else (.1, .5))]; m.quad(wood.mat, B[j], B[o], T[o], T[j], [(u0+P[j, 0]/2, e[0]), (u0+P[j, 0]/2+L/wood.metres, e[0]), (u0+P[j, 0]/2+L/wood.metres, e[1]), (u0+P[j, 0]/2, e[1])], (.95 if cut else .62)*k)


# ------------------------------------------------------------------------------------------- shade and shelter
def canopy(w, l, stock, row, wood, fibre, posts='pole', high=2.75, fall=.35, r=.055, hem='swag', sag=.24, drop=.32, bury=.3, seed=0):
    """Cloth, or a woven mat where stock is a fibre one, on four posts: w across, l deep, its front to -y and lower by `fall`.

    posts 'pole' and 'bamboo' (wood is then a fibre stock's canes) carry rails lashed to them; 'sawn' ones have rails halved on, with
    pegged knees. A counter under it is the place's own."""
    m, x, y = Mesh(), w/2, l/2; stuff = fibre if posts == 'bamboo' else wood; k = .9*r; top = {-1: high-fall, 1: high}; out = .16
    for sx in (-1, 1):
        for sy in (-1, 1):
            h = top[sy]; pole(m, (sx*(x+.03), sy*(y+.03), -bury), (sx*x, sy*y, h+(.02 if posts == 'sawn' else .10)), r, stuff, posts, seed=seed+sx+3*sy, caps=(False, True)); m.solid((sx*x, sy*y, high/2), (.18, .18, high))
            if posts == 'sawn':
                for d in ((-sx, 0), (0, -sy)): d = _arr((*d, 0)); p = _arr((sx*x, sy*y, h-.60)); q = _arr((sx*x, sy*y, h-.13))+d*.46; q[2] += (top[1]-top[-1])/l*.46*-sy if d[1] else 0; craft.member(m, p+d*r*.5, q, .055, .070, wood, 'beam1', arris=.006, seed=seed, ends=(False, False), col=.86); craft.pin(m, p+d*.12+Z*.09-np.cross(d, Z)*.034, p+d*.12+Z*.09+np.cross(d, Z)*.034, .010, wood, 'end')
            else: bind(m, (sx*x, sy*y, h-.01), Z, r, 3, fibre, .014)
    off = 0 if posts == 'sawn' else 1          # a round rail lies against the inside of its post, a squared one across its head
    rail = {}
    for sy in (-1, 1): c = _arr((0, sy*(y-off*(r+k)), top[sy]-(.0 if off else .06))); rail[sy] = c+Z*k*(1 if off else 1.05); pole(m, c-[x+out, 0, 0], c+[x+out, 0, 0], k, stuff, posts, seed=seed+7+sy, taper=.92 if off else 1.)
    for sx in (-1, 1): a, b = (_arr((sx*(x-off*(r+k)), sy*(y+out*.6), top[sy]-(.02+2*k if off else .15)+sy*.05*fall)) for sy in (-1, 1)); pole(m, a, b, k*.85, stuff, posts, seed=seed+9+sx, taper=.95)
    a, b = rail[1], rail[-1]; e = x-r-.03 if off else x-r-.02; e = e if off else x+.10; q = [a+[-e, 0, .008], a+[e, 0, .008], b+[e, 0, .008], b+[-e, 0, .008]]
    if stock.kind == 'fibre': m.add(wares.mat(q, stock, sag=sag*.6, fringe=.16, seed=seed)); tie = np.linspace(-e+.06, e-.06, max(3, round(w/1.1)+1)); [craft.rope(m, [s+[t, -.03, -k], s+[t, -.028, .030], s+[t, .028, .030], s+[t, .03, -k], s+[t, .0, -2.2*k], s+[t, -.03, -k]], .008, fibre, sides=3, tail=False, col=.8) for s in (a, b) for t in tie]
    else: m.add(wares.cloth(q, stock, row, sag=sag, hem=hem, drop=drop, tie=fibre, held=True, seed=seed))
    return m


def screen(w, h, fibre, wood=None, kind='cane', post='pole', loose=.06, broken=0., gap=.35, seed=0):
    """A screen w long and h high standing along x, light through it, held between poles.

    kind 'cane': upright canes, each its own height, sewn between withies. 'weave': split withies in and out of stakes, course over
    course. loose: the share of canes that lean out of their place; broken: the share snapped, their heads hanging or gone. gap: how
    much of a cane's width is left open beside it."""
    m, g, stuff = Mesh(), np.random.default_rng(seed), fibre if post == 'bamboo' else wood; n = max(1, round(w/1.5)); r = .045; X = np.linspace(-w/2, w/2, n+1)
    for i, x in enumerate(X): pole(m, (x, .05 if kind == 'cane' else 0, -.25), (x+g.uniform(-.02, .02), .05 if kind == 'cane' else 0, h+g.uniform(.10, .22)), r, stuff, post, seed=seed+i, caps=(False, True), col=.85, sides=6)
    if kind == 'cane':
        x, top, T = -w/2+.03, .02, (.12, .52, .88)
        while x < w/2-.03:
            d = g.uniform(.020, .031); t = h*g.uniform(.93, 1.05); a = _arr((x+d/2, -.012, .01)); b = _arr((x+d/2+g.normal(0, .010), -.012, t)); c = g.uniform(.72, 1.10); snap = g.random() < broken; k = (g.random(), g.uniform(.03, .9))
            if g.random() < loose: b += [g.uniform(-.14, .14), -g.uniform(.02, .10), 0]; b[2] *= g.uniform(.86, 1.10)
            if snap:
                s = g.uniform(.35, .84); e = a+(b-a)*s; _cane(m, fibre, a, e, d/2, c, k, sharp=True)
                if g.random() < .7: _cane(m, fibre, e-Z*.01, e+craft.unit(_arr((g.uniform(-.6, .6), -g.uniform(.5, 1.), -g.uniform(.4, 1.6))))*(1-s)*h*g.uniform(.7, 1), d/2, c*.92, k)
            else: _cane(m, fibre, a, b, d/2, c, k)
            x += d*(1+gap*g.uniform(.4, 1.7))
        for t in T:
            for y in (-.034, .010): craft.rope(m, [(s, y+g.uniform(-.003, .003), h*t+g.uniform(-.012, .012)) for s in np.linspace(-w/2-.05, w/2+.05, 2*n+1)], .011, fibre, 'bark', sides=4, col=.85)
            for x in X: craft.turns(m, (x, .022, h*t), Z, .10, .125, 2, .010, fibre, col=.9)
    elif kind == 'weave':
        k = max(2, round(w/.34)); S = np.linspace(-w/2+.02, w/2-.02, k+1); H = h*g.uniform(.99, 1.05, k+1); z, j = .05, 0
        for s, t in zip(S, H): _cane(m, fibre, _arr((s, 0, -.12)), _arr((s, 0, t+.06)), .013, .85, (g.random(), g.uniform(.03, .9)))
        while z < h-.03:
            d = g.uniform(.054, .076); P = np.array([(s, .020*(-1 if (i+j) % 2 else 1), z+g.uniform(-.006, .006)) for i, s in enumerate(S)]); P[0, 0] -= g.uniform(.03, .10); P[-1, 0] += g.uniform(.03, .10)
            i0, i1 = 0, k
            if g.random() < broken*2.5: i0, i1 = (0, int(g.integers(1, k))) if g.random() < .5 else (int(g.integers(1, k)), k)
            P = P[i0:i1+1]
            if len(P) > 1 and (i0 or i1 < k): e = -1 if i1 < k else 0; P[e] += [0, -.06*g.random()-.03, -.05*g.random()]          # a snapped end sags out of the work
            if len(P) > 1: _withy(m, fibre, P, d*.5, g.uniform(.70, 1.08), g)
            z += d*(1+.25*gap*g.uniform(.4, 1.6)); j += 1
        for s in (-w/2, w/2):
            for t in (.16, .55, .93): craft.turns(m, (s, 0, h*t), Z, .115, .10, 2, .010, fibre, col=.9)
    else: raise ValueError(f'no screen {kind!r}')
    m.solid((0, 0, h/2), (w, .12, h)); return m


def _cane(m, stock, a, b, r, col, k, sharp=False):
    """One cane of three sides, darker at its foot; sharp: snapped to a splinter, else cut across."""
    f, x, y = craft.frame(a, b); L = np.linalg.norm(b-a); A = np.arange(4)*math.tau/3-math.pi/6; o = np.cos(A)[:, None]*x+np.sin(A)[:, None]*y; low, high = a+o*r, b+o*r*.86; high = high+f*(_arr([0, 1, 0, 0])*r*3.5)[:, None] if sharp else high; u, v = k; V = stock.v('reed', v+.05*np.abs(np.arange(4)/3*2-1)); c = np.array([.66, 1.])[:, None]*np.ones(4)*col
    m.grid(stock.mat, np.stack([low, high]), np.stack(np.broadcast_arrays(_arr([u, u+L/stock.metres])[:, None], V[None]), -1), c, True, flip=True); m.tris(stock.mat, [high[0], high[1], high[2]], [(u, V[0]), (u+.01, V[1]), (u, V[2])], .8*col)


def _withy(m, stock, P, h, col, g):
    """A split withy woven along P: flat behind, round before, three faces a step."""
    u = g.random(); q = [(0, -.5), (-.011, 0), (0, .5), (.004, 0)]; S = u+np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/stock.metres; G = np.stack([P+[0, a, b*h*2] for a, b in (*q, q[0])], 1); v = stock.v('bark', _arr([.08, .5, .92, .5, .08])); m.grid(stock.mat, G, np.stack(np.broadcast_arrays(S[:, None], v[None]), -1), _arr([.62, 1.05, .95, .7, .62])[None]*np.ones((len(P), 1))*col, True, flip=True)


# ------------------------------------------------------------------------------------------- water
def boat(l, b, d, wood, skin='smooth', fibre=None, seats=3, oars=True, seed=0):
    """An open boat l long, b broad and d deep, lying along x with its stem at +x, the water at z = 0.

    skin 'smooth': planks edge to edge, a deep round hull. 'lapped': each plank over the one below, a flatter, lighter boat. Ribs,
    rail, bottom boards, seats, stem and stern post, and a pair of oars. A mast and what she carries are the place's own."""
    if skin not in ('smooth', 'lapped'): raise ValueError(f'no skin {skin!r}')
    m, g, lap = Mesh(), np.random.default_rng(seed+3), skin == 'lapped'; N = 13; S = np.sin(np.linspace(-1, 1, N)*1.25)/math.sin(1.25); K = 4
    wide = (lambda s: b/2*(1-abs(s)**2.4)**.75) if lap else (lambda s: b/2*(1-abs(s)**2.6)**.7); top = (lambda s: d*(.60+.52*s*s)) if lap else (lambda s: d*(.55+.45*s*s*(1.1 if s > 0 else .9))); low = (lambda s: -.12+.42*d*abs(s)**3.2) if lap else (lambda s: -.38*d*(1-abs(s)**3)); flat = .16 if lap else .06
    def at(s, t, q, off=0.): w = wide(s); return _arr([s*(l/2-.16*(1-t)*abs(s)), q*max(w*(flat+(1-flat)*t**(.62 if lap else .55))+off*(1 if off < 0 else min(1, w/.20)), .004 if w > .02 else 0), low(s)+(top(s)-low(s))*t**(1.35 if lap else 1.6)])
    for q in (-1, 1):
        for k in range(K):
            t0, t1 = k/K, (k+1)/K; row = BOARDS[(k*2+(k > 1)) % 4]; u0, c0 = g.random(), g.uniform(.84, 1.05)*(.70+.11*k); va, vb = .06, .94; o0, o1 = (.030, .008) if lap else (.0, .0); A = np.array([at(s, t0, q, o0) for s in S]); B = np.array([at(s, t1, q, o1) for s in S]); U = u0+S*l/2/wood.metres; uv = np.stack([np.column_stack((U, np.full(N, wood.v(row, vb)))), np.column_stack((U, np.full(N, wood.v(row, va))))])
            m.grid(wood.mat, np.stack([A, B]), uv, _arr([c0*.86, c0])[:, None]*np.ones(N), True, flip=q > 0)
            if lap and k: C = np.array([at(s, t0, q, .006) for s in S]); m.grid(wood.mat, np.stack([C, A]), uv, .34, False, flip=q > 0)          # the lap's own under edge, in shade
            I0, I1 = (np.array([at(np.clip(s, -.965, .965), t, q, -.022) for s in S]) for t in (t0, t1)); m.grid(wood.mat, np.stack([I0, I1]), uv, _arr([c0*.55, c0*.74])[:, None]*np.ones(N), True, flip=q < 0)
            if not lap and k: _seam(m, wood, [at(s, t0, q, .002) for s in S], q, U)
        rail = [at(s, 1., q, -.008)+Z*.016 for s in S]; craft.bent(m, rail, .080, .050, wood, 'edge', up=(0, 1, 0), arris=.010, col=1.04, seed=seed)
        for s in S[2:-2]: R = [at(s, t, q, -.040) for t in (.22, .55, .97)]; [craft.member(m, p, e, .042, .036, wood, 'beam1', arris=0, col=.86, ends=(False, False), seed=seed) for p, e in zip(R, R[1:])]
    for z, k, f in ((-.004, .55, False), (.024, .50, True)):          # the keel plank closes the two sides, inside and out
        G = np.array([[at(s, 0, q)*[1, 1.04, 1]+Z*z for s in S] for q in (-1, 1)]); m.grid(wood.mat, G, np.stack([np.column_stack((S*l/4, np.full(N, wood.v('board1', t)))) for t in (.3, .7)]), k, True, flip=not f)
    for q in (-1, 1): foot, head = at(q, 0, 1)*[1, 0, 1], at(q, 1., 1)*[1, 0, 1]; path = [foot*[.80, 0, 1]+Z*(low(.80)-low(1)-.045), foot-[q*.03, 0, .035], (foot+head)/2+[q*.015, 0, 0], head+[q*.035, 0, .10+.16*d*(q > 0)]]; craft.bent(m, craft.smooth_path(path, .4), .070, .095, wood, 'beam0', up=(0, 1, 0), arris=.010, seed=seed+q, col=.88)
    craft.member(m, (-l*.41, 0, low(.82)-.030), (0, 0, low(0)-.035), .062, .08, wood, 'beam1', arris=.006, col=.7, ends=(False, False)); craft.member(m, (0, 0, low(0)-.035), (l*.41, 0, low(.82)-.030), .062, .08, wood, 'beam1', arris=.006, col=.7, ends=(False, False))
    z = max(.085, low(.5)+.05); sweep = 1/(1.35 if lap else 1.6); up = lambda s, h: ((h-low(s))/(top(s)-low(s)))**sweep; Q = [s for s in np.linspace(-.9, .9, 13) if low(s) < z-.03]; side = [(s*l/2, abs(at(s, up(s, z), 1, -.026)[1])) for s in Q]
    planks(m, Polygon([*side, *((x, -y) for x, y in side[::-1])]), (1, 0), z, wood, .19, .025, .80, (0, .0), seed=seed+6, under=False)          # out to her sides and clear of the waterline, or the sea lies inside her
    seat = low(0)+(top(0)-low(0))*.72; t = up(0, seat)
    for i, s in enumerate(np.linspace(-.46, .56, seats)): y = abs(at(s, t, 1, -.03)[1]); e = seat+(top(s)-top(0))*.6; planks(m, box(s*l/2-.12, -y, s*l/2+.12, y), (0, 1), e, wood, .24, .035, .98, (0, 0), seed=seed+20+i); [craft.member(m, (s*l/2, q*y*.55, z-.02), (s*l/2, q*y*.55, e-.03), .05, .05, wood, 'beam0', arris=0, col=.8, ends=(False, False)) for q in (-1, 1)]
    if oars:
        for q in (-1, 1): a, e = _arr((-l*.33, q*b*.20, seat+.045)), _arr((l*.24, q*b*.15, seat+.075)); pole(m, a, e, .021, wood, col=1.05, sides=5, taper=1.); planks(m, box(l*.20, q*b*.15-.055, l*.20+.50, q*b*.15+.055), (1, 0), seat+.088, wood, .2, .018, 1.05, (0, 0), seed=seed+30+q, new=0)
    if fibre is not None: s = .86; craft.rope(m, craft.smooth_path([at(1, 1., 1)*[1, 0, 1]+Z*.03, (l*.40, .03, top(.8)-.06), (l*.34, .05, z+.06), (l*.30, -.10, z+.035), (l*.25, .02, z+.035), (l*.30, .10, z+.035)], .2), .012, fibre, sides=4)
    m.solid((0, 0, (top(0)+low(0))/2-.05), (l*.72, b*.86, d*.7)); return m


def _seam(m, wood, line, q, U):
    """A caulked joint between two planks laid edge to edge: a dark line 9 mm wide, a hair proud of them."""
    P = _arr(line)+[0, q*.0015, 0]; m.grid(wood.mat, np.stack([P-Z*.0045, P+Z*.0045]), np.stack([np.column_stack((U, np.full(len(P), wood.v('edge', t)))) for t in (.4, .5)]), .22, False, flip=q > 0)


def jetty(line, w, wood, fibre, z=1.1, water=0., foot=-3., every=3.1, tall=1.0, end=True, start=False, seed=0):
    """A jetty w wide along a line of points, its boards' tops at z, on bents of round piles tied with rope.

    Every board is its own and the odd one is new. Piles stand `tall` above the deck at each second bent for a line to be made fast,
    and are dark and green under the water. Its near end lies on a bank, or with `start` on a bent of its own. At a turn the boards are cut to a mitre and a pile stands at both corners."""
    m, P, r = Mesh(), _arr(line)[:, :2], np.random.default_rng(seed); D = np.diff(P, axis=0); L = np.linalg.norm(D, axis=1); U = D/L[:, None]; V = np.stack([-U[:, 1], U[:, 0]], 1); n = len(D); side = []
    for i, p in enumerate(P):          # both edges, mitred at each turn
        if i in (0, n): side.append((p-V[min(i, n-1)]*w/2, p+V[min(i, n-1)]*w/2)); continue
        c = craft.unit(V[i-1]+V[i]); q = c*w/2/max(c @ V[i], .35); side.append((p-q, p+q))
    pile = lambda p, h, big=1., lean=(0, 0): (pole(m, (*(p+lean), foot), (*p, h), .150*big, wood, tide=water, seed=int(r.integers(9999)), col=.95, sides=8, caps=(False, True)), m.solid((*p, (foot+h)/2), (.28, .28, h-foot)))
    def tie(p, u=None):          # turns round the pile, and two that cross over the beam laid against it
        bind(m, (*p, z-.30), Z, .148, 3, fibre, .022, 8)
        if u is None: return
        v, c = _arr((-u[1], u[0], 0)), _arr((*p, z-.30)); f = _arr((*u, 0))
        for e in (-1, 1): craft.rope(m, [c+v*k*e+f*o+Z*h for k, o, h in ((-.16, .03, -.13), (-.07, .262, -.045), (.07, .262, .045), (.16, .03, .13))], .017, fibre, sides=4, tail=False)
    for i in range(n):
        a, b, u, v = P[i], P[i+1], U[i], V[i]; g = Polygon([side[i][0], side[i+1][0], side[i+1][1], side[i][1]]); planks(m, g, v, z, wood, .29, .065, .96, (.0, .09), seed=seed+11*i); mid = lambda s, t, h: _arr((*(a+u*s+v*t), h)); yaw = math.atan2(u[1], u[0]); m.solid(((*(sum(side[i])+sum(side[i+1]))/4, z-.15)), (L[i], w, .3), yaw)
        for t in (-w*.36, 0, w*.36): s0, s1 = ((np.interp(t, [-w/2, w/2], [(side[j][0]-a) @ u, (side[j][1]-a) @ u])) for j in (i, i+1)); pole(m, mid(s0+.02, t, z-.150), mid(s1-.02, t, z-.150), .080, wood, col=.72, sides=6, taper=.95, seed=seed+i)
        k = max(1, round(L[i]/every)); S = [L[i]*(j/k)-(.25 if j == k and i == n-1 else 0) for j in range(1, k+1) if not (j == k and i < n-1)]; S = S or [L[i]/2]; S = [.30, *S] if start and i == 0 else S
        for j, s in enumerate(S):
            last = i == n-1 and j == len(S)-1
            for q in (-1, 1):
                p = a+u*s+v*q*(w/2+.15); up = (j+(q > 0)) % 2 or last and end; pile(p, z+(tall*r.uniform(.92, 1.06) if up else .07), 1., v*q*.05); tie(p, u)
            pole(m, mid(s+.17, -w/2-.40, z-.302), mid(s+.17, w/2+.40, z-.302), .078, wood, col=.78, sides=6, seed=seed+j)
            if z-water > .75: pole(m, mid(s-.16, -w/2-.10, water+.02), mid(s-.16, w/2+.10, z-.40), .055, wood, col=.70, sides=6, seed=seed+j+5, tide=water)
    for i in range(1, n):
        c = craft.unit(side[i][1]-side[i][0])
        for q, p in zip((-1, 1), side[i]): p = p+c*q*.17; pile(p, z+(tall if q*(U[i-1][0]*U[i][1]-U[i-1][1]*U[i][0]) < 0 else .07)); tie(p)
        a, b = side[i]; pole(m, (*(a-c*.40), z-.302), (*(b+c*.40), z-.302), .078, wood, col=.78, sides=6, seed=seed+i)
    return m


# ------------------------------------------------------------------------------------------- climbing
def ladder(h, wood, fibre=None, w=.46, lean=.13, past=.35, kind='pole', seed=0):
    """A ladder up to a floor h above its foot, standing on z = 0 before a wall at y = 0, its foot `lean` metres out for each metre up, its poles `past` over the floor.
    Rungs are let through the poles and, with a fibre stock, bound."""
    m, g = Mesh(), np.random.default_rng(seed); H = h+past; at = lambda x, z: _arr((x*(1-.10*z/H), -.05-lean*(h-z), z)); stuff = fibre if kind == 'bamboo' else wood
    for s in (-1, 1): pole(m, at(s*w/2, -.03), at(s*w/2, H), .036, stuff, kind, sides=6, seed=seed+s, caps=(False, True))
    n = max(2, round(h/.30))
    for i in range(1, n+1):
        z = h*i/n-.02; p, q = at(-w/2-.065, z), at(w/2+.065, z+g.uniform(-.012, .012)); pole(m, p, q, .019, wood, col=1.02, sides=5, taper=1., seed=seed+i)
        if fibre is not None:
            for s in (-1, 1): bind(m, at(s*w/2, z), at(0, h)-at(0, 0), .037, 2, fibre, .010, 5)
    m.hull([at(x, z)+[0, y, 0] for x in (-w/2, w/2) for z in (0, h) for y in (-.05, .05)]); return m


def stairs(st, wood, risers=True, rail=.92, seed=0, thick=.045):
    """A timber stair on a plan made by rooms.stairs: boarded treads with a nosing, strings, a boarded landing on its own legs, and a rail
    on the open side. The plan's own frame: put it where the rooms are."""
    m, g = Mesh(), np.random.default_rng(seed); rise = st.flights[0][5]; bar = lambda a, b, w, h, row, up=(0, 0, 1), col=.9, ends=(True, True), arris=.006: craft.member(m, a, b, w, h, wood, row, arris=arris, up=up, col=col, seed=int(g.integers(999)), ends=ends); three = lambda p, z: _arr((*p, z)); newels = []
    def newel(p, z0, z1):
        if any(np.hypot(*(p-q)) < .14 for q in newels): return
        newels.append(p); bar(three(p, z0), three(p, z1), .095, .095, 'beam0', arris=.010, ends=(False, True)); craft.turned(m, three(p, z1), Z, [(0, .066), (.014, .072), (.030, .064), (.052, .020)], wood, 'beam1', 8)
    for x, (a, b, zs, go, n, _, p, r, u) in enumerate(st.flights):
        w = craft.unit(a-p); W = np.hypot(*(a-p)); lead = x+1 < len(st.flights); u3 = _arr((*u, 0)); w3 = _arr((*w, 0)); slope = craft.unit(_arr((*(u*go), rise)))
        for k in range(n):
            q = p+u*k*go; z = zs+(k+1)*rise; c = g.uniform(.86, 1.04); mid = q+u*(go/2-.014); bar(three(mid+w*.03, z-thick/2), three(mid+w*(W-.03), z-thick/2), go+.036, thick, BOARDS[k % 4], col=c, ends=(False, False), arris=.010); m.solid(three(q+u*go/2+w*W/2, z-rise/2), (go, W, rise), math.atan2(u[1], u[0]))
            if risers: s0, s1 = three(q+w*.03, 0), three(q+w*(W-.03), 0); e = [float(wood.v(BOARDS[(k+2) % 4], t)) for t in (.15, .75)]; m.quad(wood.mat, *([s1+Z*(z-rise), s0+Z*(z-rise), s0+Z*(z-thick), s1+Z*(z-thick)][::1 if np.cross(s0-s1, Z) @ -u3 > 0 else -1]), [(0, e[1]), (W/2, e[1]), (W/2, e[0]), (0, e[0])], .62)
        for off, col in ((.020, .85), (W-.006, .95)):          # the strings: a wall string, and one on the open side that the eye runs along
            A, B = three(p+w*off, zs+rise*.45), three(r+w*off, zs+(n+.45)*rise); bar(A-slope*.02, B-slope*(.02 if lead else .0), .042, .30, 'board1', up=np.cross(np.cross(slope, Z), slope), col=col, arris=.006, ends=(off > .1, off > .1))
        if risers: c0, c1 = zs+rise*.45-.13, zs+(n+.45)*rise-.13; Q = [three(p+w*.03, c0), three(r+w*.03, c1), three(r+w*(W-.03), c1), three(p+w*(W-.03), c0)]; Q = Q if np.cross(Q[1]-Q[0], Q[2]-Q[1])[2] < 0 else Q[::-1]; m.quad(wood.mat, *Q, [(0, float(wood.v('board3', .1))), (n*go/2, float(wood.v('board3', .1))), (n*go/2, float(wood.v('board3', .9))), (0, float(wood.v('board3', .9)))], .55)          # boarded under, or an open flight shows the back of its risers
        first = st.open if x == 0 else 0; inn = -w*.03; A, B = a+u*go*first+inn, b+inn; za, zb = zs+rise*(first+.5), zs+(n+.5)*rise
        newel(A-u*.02, zs if x == 0 else zs-.3, za+rail+.08); newel(B+u*.02, zb-.42, zb+rail+.08)
        bar(three(A, za+rail-.03), three(B, zb+rail-.03), .062, .070, 'beam1', arris=.014, ends=(False, False)); bar(three(A, za+.20), three(B, zb+.20), .040, .050, 'beam1', ends=(False, False))
        k = max(2, round(np.hypot(*(B-A))/.16))
        for t in np.linspace(0, 1, k+1)[1:-1]: q = A+(B-A)*t; z = za+(zb-za)*t; bar(three(q, z+.21), three(q, z+rail-.05), .030, .030, 'beam0', arris=0, ends=(False, False), col=.86)
    turn = [t for t in st.treads if not any(abs(t[1]-(zs+(k+1)*rise)) < 1e-6 and Polygon(t[0]).within(Polygon([a, b, r, p]).buffer(.03)) for a, b, zs, go, n, _, p, r, u in st.flights for k in range(n))]
    for ring, z, _ in turn:          # the landing, on joists and a leg at each corner
        G = Polygon(ring); u = st.flights[0][8]; planks(m, G.buffer(-.004), (-u[1], u[0]), z, wood, .21, thick, .95, (0, 0), seed=seed+5); R = np.array(sh.orient_polygons(G).exterior.coords)[:-1]; I = np.array(sh.orient_polygons(G.buffer(-.045, join_style='mitre')).exterior.coords)[:-1]
        for a, b in zip(R, np.roll(R, -1, 0)):
            if math.dist(a, b) > .2: e = craft.unit(b-a); o = np.array([-e[1], e[0]])*.026; bar(three(a+o, z-thick-.085), three(b+o, z-thick-.085), .048, .17, 'board2', col=.86)
        for q in I: bar(three(q, st.z0), three(q, z-thick), .085, .085, 'beam0', col=.8, arris=.008, ends=(False, False))
        m.solid(three(G.centroid.coords[0], z-.1), (*(np.ptp(R, 0)), .2))
    return m
