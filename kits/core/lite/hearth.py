"""A fire as people keep it: coals banked and alive, logs burnt through in the middle, ash round them, stones black on the side the fire licks, and what the pot hangs from.

    E = embers.stock('CbEmber')
    f = hearth.fire(m, (x, y, z), .36, E, W, id='cook')                       # coals, ash and logs; f is the row for lite/fire.py
    f = hearth.ring(m, (x, y, z), .55, E, W, 'CbRiver', id='camp')            # the same inside a ring of field stones
    hearth.crane(m, (x, y, z), IRON, high=1.15, reach=.55, hook=.5)           # a post with its swinging arm, and an iron to hang a pot from
    hearth.trivet(m, (x, y, z), IRON, r=.17, high=.20);  hearth.spit(m, (x, y, z), W, IRON, wide=1.1)
    hearth.soot(P, at, .9)                                                    # a tint for any wall, hood or beam near it: 1 is clean, .2 black

The pot itself is the game's, over its own small fire. lit=False is the morning after: grey ash, black ends, no light."""
import math

import numpy as np

from . import craft
from .grown import root

unit, Z, TAU = craft.unit, np.array([0, 0, 1.]), math.tau


def soot(P, at, reach=.9, most=.82):
    """How much light a smoked face keeps at each point of P: blackest just above the fire, and up from it in a widening tongue."""
    P = np.asarray(P, float); d = P-np.asarray(at, float); up = np.maximum(d[..., 2], 0); r = np.hypot(d[..., 0], d[..., 1]); w = reach*(.45+.35*up/reach); return 1-most*np.exp(-(r/w)**2*.7)*np.exp(-up/(2.4*reach))*(d[..., 2] > -.3)


def lump(m, c, r, stock, row, g, col=1., n=7, flat=.75):
    """A broken lump, bedded: a stone, a coal. 5 n triangles."""
    A = np.linspace(0, TAU, n+1)[:-1]+g.uniform(0, TAU); R = [g.uniform(.80, 1.16, n) for _ in range(3)]; a = np.asarray(r, float)*np.ones(3); q = np.array([[c+np.array([math.cos(t)*a[0]*w*k[i], math.sin(t)*a[1]*w*k[i], a[2]*h*flat+a[2]*.05*math.sin(3*t+k[0]*9)]) for i, t in enumerate(A)] for (w, h), k in zip(((.92, -.55), (1., .15), (.66, .82)), R)]); q = np.concatenate([q, q[:, :1]], 1); mat, M = (stock, 1.5) if isinstance(stock, str) else (stock.mat, stock.metres)
    u0, v0 = g.random(2); v = (lambda t: v0+t) if isinstance(stock, str) else (lambda t: np.asarray(stock.v(row, np.clip(.15+t/stock.tall(row), .03, .97)))); s = np.linspace(0, TAU*a[:2].mean(), n+1)/M; UV = np.stack(np.broadcast_arrays(u0+s[None], v(np.array([0, a[2]*1.1, a[2]*2.1])/(M if isinstance(stock, str) else 1))[:, None]), -1); C = np.array([.55, 1., 1.08])[:, None, None]*np.broadcast_to(np.asarray(col, float), 3)*np.ones((3, n+1, 1)); m.grid(mat, q, UV, C.clip(0, 1.2), True)
    t = q[2, :-1]; top = t.mean(0)+[0, 0, a[2]*.10]; w = [(u0+(p[0]-c[0])/M, float(v(.6*a[2]+(p[1]-c[1])*.5))) for p in t]; w0 = (u0, float(v(.6*a[2]))); m.tris(mat, [[t[i], t[(i+1) % n], top] for i in range(n)], [[w[i], w[(i+1) % n], w0] for i in range(n)], np.broadcast_to(np.asarray(col, float), 3)*1.08)


def cobble(m, c, r, stock, row, g, col=1., yaw=0., n=9, rough=0.):
    """A stone worn round, as people pick them for a hearth: no edge on it, no two alike. 10 n triangles. rough: 1 for a field stone with flats and hollows still on it."""
    a = np.asarray(r, float)*np.ones(3); A = np.linspace(0, TAU, n+1); B = np.radians([-62, -34, -6, 22, 50, 74]); p = g.uniform(0, 6.3, 4); cy, sy = math.cos(yaw), math.sin(yaw); P = []
    for b in B: w = 1+.07*np.sin(2*A+p[0]+b)+.05*np.sin(3*A+p[1]-2*b); x, y = a[0]*np.cos(A)*math.cos(b)**.8*w, a[1]*np.sin(A)*math.cos(b)**.8*w; P.append(np.asarray(c)+np.stack([x*cy-y*sy, x*sy+y*cy, a[2]*math.sin(b)*(1+.06*np.sin(A+p[2]))], -1))
    if rough:          # flats knocked into it: what stands past a few planes is laid back on them
        o = np.asarray(c, float); D = np.array(P)-o
        for _ in range(7): f = g.normal(0, 1, 3)*(1, 1, .8); f = f/np.linalg.norm(f); e = np.abs(f*(cy*cy*a[0]+sy*sy*a[1], sy*sy*a[0]+cy*cy*a[1], a[2])); h = np.linalg.norm(e)*(1-.26*rough*g.uniform(.4, 1.)); D = D-np.clip(D @ f-h, 0, None)[..., None]*f*.9
        P = list(D*(1+.028*rough*g.normal(0, 1, D.shape[:2]))[..., None]+o)
    P = np.array(P); P[:, -1] = P[:, 0]; mat, M = (stock, 1.5) if isinstance(stock, str) else (stock.mat, stock.metres); v0, u0 = g.uniform(.15, .55), g.random(); hi = .30 if isinstance(stock, str) else min(.4, a[2]*2.6/stock.tall(row)); v = np.array([v0+hi*(math.sin(b)+1)/2 for b in B]); v = v if isinstance(stock, str) else np.asarray(stock.v(row, v.clip(.03, .97))); k = np.array([.42, .72, .95, 1.06, 1.10, 1.10])[:, None, None]*np.broadcast_to(np.asarray(col, float), 3)*(1+.07*np.sin(2*A+p[3]))[None, :, None]
    m.grid(mat, P, np.stack(np.broadcast_arrays((u0+A*a[:2].mean()/M)[None], v[:, None]), -1), k.clip(0, 1.2), True); m.poly(mat, P[-1, :-1], [(u0+.03*math.cos(q), float(v[-1])+.01*math.sin(q)) for q in A[:-1]], k[-1, 0])


def log(m, a, b, r, embers, wood, burnt, g, row='beam0'):
    """A split log in a fire: sound wood at its cold end, charred and thinned where it burns. burnt: shares of its length between which the fire has it."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b-a); f = lambda t: a+(b-a)*t; lo, hi = burnt; k = lambda t0, t1, n: np.array([f(t) for t in np.linspace(t0, t1, n)]); s = int(g.integers(1 << 30)); thin = lambda t: r*(1 if t < lo else 1-.35*math.sin(math.pi*min(1, (t-lo)/max(hi-lo, 1e-6)*.5+.25)))
    if lo > .05: root(m, k(0, lo+.03, 3), r, r*.97, wood, row, None, np.array([.82, .78, .74]), seed=s, sides=7); _butt(m, a, unit(a-b), r, wood, .9)
    root(m, k(max(0, lo-.01), min(1, hi), max(4, round(L*(hi-lo)/.07)+1)), r*1.03, thin(hi)*.9, embers, 'char', None, 1., seed=s+1, sides=7)
    if hi < .97: root(m, k(hi-.03, 1, 3), r, r*.95, wood, row, None, np.array([.8, .76, .72]), seed=s+2, sides=7); _butt(m, b, unit(b-a), r, wood, .9)
    else: _butt(m, b, unit(b-a), r*.75, embers, 1., 'char')


def _butt(m, c, n, r, stock, col, row='end'):
    row = row if row in stock.rows else next(iter(stock.rows)); _, x, y = craft.frame(c, c+n); A = np.linspace(0, TAU, 8)[:-1]; q = [c+n*.002+(x*math.cos(t)+y*math.sin(t))*r*.97 for t in A]; size = stock.tall(row)/stock.metres; uv = [(size*(.5+.46*math.cos(t)), float(stock.v(row, .5+.46*math.sin(t)))) for t in A]; k = 1 if np.cross(q[1]-q[0], q[2]-q[0]) @ n > 0 else -1; m.poly(stock.mat, np.array(q)[::k], uv[::k], col)


def fire(m, at, r, embers, wood=None, id='fire', kind=None, lit=True, logs=4, seed=0, fixture='built in', **more):
    """A fire's bed of radius r: a skirt of ash, a low heap of live coals, single coals rolled out of it, and logs laid in like spokes or across. Returns its row for lite/fire.py, or None unlit.
    700 to 1,000 triangles."""
    g = np.random.default_rng([abs(int(seed)), 97]); at = np.asarray(at, float); n = 16; A = np.linspace(0, TAU, n+1); wob = 1+.07*np.sin(3*A+g.uniform(0, 6))+.05*np.sin(5*A+g.uniform(0, 6)); S = embers; M = S.metres
    def dish(T, row, hh, lift, tone): P = np.array([at+np.stack([np.cos(A)*wob*r*t, np.sin(A)*wob*r*t, lift+hh*(1-(t/T[-1])**2)+.010*np.sin(4*A+t*9)*(t > .05)*(t < T[-1])], -1) for t in T]); P[:, -1] = P[:, 0]; c = S.tall(row); V = np.asarray(S.v(row, np.clip(.5+(P[..., 1]-at[1])/max(c, 2.1*r)*.96, .02, .98))); m.grid(S.mat, P, np.stack([(P[..., 0]-at[0])/max(c, 2.1*r)*c/M*.96+.5+.1*seed, V], -1), np.array(tone)[:, None, None]*np.ones((1, n+1, 3)), True, flip=True)
    dish([.02, .5, .8, 1.0, 1.16], 'ash', .018, .004, [.8, .85, .95, .9, .6]); dish([.02, .28, .52, .74, .88], 'coals' if lit else 'cold', .30*r*.85, .016, [1., 1., 1., .8, .35])
    for i in range(round(26*max(1, r/.35))): q, t = r*math.sqrt(g.uniform(.0, 1.05)), g.uniform(0, TAU); s = g.uniform(.016, .040)*min(1.3, r/.3); lump(m, at+[q*math.cos(t), q*math.sin(t), .016+.255*r*max(0, 1-(q/(.88*r))**2)+s*.3], (s*1.2, s, s*.8), S, ('coals' if g.random() < .7-.5*q/r else 'cold') if lit else 'cold', g, 1. if q < .7*r else .8, 5)
    if wood is not None:
        for i in range(logs): t = TAU*(i+g.uniform(-.2, .2))/max(logs, 1)+.4; d = np.array([math.cos(t), math.sin(t), 0]); L = r*g.uniform(1.25, 1.75); rr = g.uniform(.030, .048)*min(1.4, r/.3); inn = at+d*r*g.uniform(.0, .22)+Z*(.19*r+.13*(i % 2)*r+.10+rr*.4); log(m, at+d*L+Z*rr*1.0, inn, rr, S, wood, (g.uniform(.34, .5), 1.) if L > r else (.1, 1.), g)
    wide = round(max(.56, 1.84*r), 2)          # the game's smallest fire is .55 m across: a bed under .3 wants a candle's flame, or none
    return dict(id=id, kind=kind or ('hearth' if wide >= .85 else 'cook'), at=[round(float(v), 3) for v in at+Z*.06], width=wide, light=True, fixture=fixture, own_logs=wood is not None and logs > 0, **more) if lit else None


def ring(m, at, r, embers, wood, stone, stones=None, size=.13, id='fire', stone_col=(.86, .82, .76), seed=0, bed=None, bed_col=None, boulders=False, **more):
    """A fire inside a ring of field stones, each bedded in the ground, no two of one size, black where the fire licks them. stone: the name of a sheet of stone with no joints in it, or a Stock.
    bed: a stock of clay or mud: the stones are set close in a pressed rim of it, as people build one indoors, its inside burnt, the coals up to it. 2,600 triangles with its fire.
    bed_col: the clay's own colour, where it is not the stones'. boulders: rough field stones as big as a head, built up two thirds into a thick rim of clay: size=.17 or so."""
    g = np.random.default_rng([abs(int(seed)), 101]); at = np.asarray(at, float); t = g.uniform(0, TAU); end = t+TAU; row = None if isinstance(stone, str) else next(iter(stone.rows))
    if bed is not None:
        n = 28; A = np.linspace(0, TAU, n+1); w = 1+.05*np.sin(3*A+g.uniform(0, 6))+.035*np.sin(7*A+g.uniform(0, 6)); w[-1] = w[0]; lump_ = 1+.16*np.sin(11*A+g.uniform(0, 6))+.10*np.sin(5*A+g.uniform(0, 6)); lump_ = 1+(lump_-1)*(.35 if boulders else 1.); lump_[-1] = lump_[0]; q = [(.62, 0.), (.52, .30), (.24, .66), (-.10, .76), (-.42, .60), (-.62, .24), (-.72, .04)] if not boulders else [(.40, 0.), (.34, .36), (.14, .74), (-.16, .84), (-.46, .70), (-.66, .32), (-.78, .05)]
        P = np.array([at+np.stack([(r+size*a*w)*np.cos(A), (r+size*a*w)*np.sin(A), size*h*lump_], -1) for a, h in q]); k0 = next(iter(bed.rows)); run = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1).cumsum()]; v = np.asarray(bed.v(k0, np.clip(.1+run/bed.tall(k0), .03, .97)))
        m.grid(bed.mat, P, np.stack(np.broadcast_arrays((A*r/bed.metres)[None], v[:, None]), -1), np.array([.55, .80, .92, .78, .42, .20, .12])[:, None, None]*(1+.10*np.sin(4*A+seed))[None, :, None]*np.broadcast_to(np.asarray(stone_col if bed_col is None else bed_col, float), 3), True, flip=bool(np.cross(P[2, 1]-P[2, 0], P[3, 0]-P[2, 0])[2] < 0))
    while t < end-.6*size/r:
        s = size*(g.uniform(.95, 1.5) if g.random() < .45 else g.uniform(.5, .9)) if bed is None else size*g.uniform(.82, 1.18); c = at+np.array([math.cos(t), math.sin(t), 0])*(r+g.uniform(-.02, .03))+Z*s*.34; before = len(m.parts.get(stone if row is None else stone.mat, [])); k = np.array(stone_col)*g.uniform(.58, 1.15)*(1+g.normal(0, .05, 3)); lump(m, c, (s*g.uniform(.8, 1.15), s*g.uniform(.62, 1.05), s*g.uniform(.45, .95)), stone, row, g, k, 9, .8) if bed is None else cobble(m, c+Z*s*.10, (s*g.uniform(.66, .84), s*g.uniform(.56, .70), s*g.uniform(.50, .66)), stone, row, g, k, t+math.pi/2) if not boulders else cobble(m, c+(c-at)*(1, 1, 0)*(.34*size/r)+Z*s*.03, (s*g.uniform(.66, .86), s*g.uniform(.52, .66), s*g.uniform(.58, .78)), stone, row, g, k, t+math.pi/2, 10, .9); parts = m.parts[stone if row is None else stone.mat]
        for i in range(before, len(parts)): P, UV, C, N = parts[i]; d = P-at; hot = np.clip((r+size*.35-np.hypot(d[..., 0], d[..., 1]))/(size*.9), 0, 1)[..., None]; parts[i] = (P, UV, C*(1-.80*hot), N)
        t += (s*1.02+size*.62)/r if bed is None else s*1.34/r
    return fire(m, at, r*(.72 if bed is None else .84), embers, wood, id, seed=seed, **more)


def crane(m, at, iron, high=1.15, reach=.55, hook=.45, turn=0., r=.013, row='bar'):
    """An iron post beside a hearth whose arm swings over it: a scrolled brace, a ratchet hanger and its hook. Returns where the hook is."""
    row = row if row in iron.rows else next(iter(iron.rows)); at = np.asarray(at, float); d = np.array([math.cos(turn), math.sin(turn), 0]); top = at+Z*high; rod = lambda P, q, s=6: craft.rope(m, P, q, iron, row, sides=s, tail=True); rod([at, at+Z*high*.5, top+Z*.03], r*1.25); rod([top, top+d*reach*.5+Z*.012, top+d*reach, top+d*(reach+.03)+Z*.035], r)
    c = at+Z*high*.58; t = np.linspace(0, 1, 9)[:, None]; brace = c+d*(reach*.72)*t**1.7+Z*(high*.42-.01)*np.sin(t*math.pi/2); rod(list(brace), r*.8, 5); s = np.linspace(0, 1.5*math.pi, 8); rod([c+d*(.045-.045*math.cos(q)*(1-q/9))-Z*.045*math.sin(q)*(1-q/9) for q in s], r*.6, 4)
    for h in (.06, high*.56, high-.02): craft.turned(m, at+Z*(h-.012), Z, [(0, r*1.5), (.006, r*2.), (.018, r*2.), (.024, r*1.5)], iron, row, 8)
    p = top+d*reach*.9; rod([p+Z*.02, p-Z*hook*.45], r*.5, 4); q = p-Z*hook*.40; craft.member(m, q+Z*.05, q-Z*(hook*.5), .004, .030, iron, row, up=d, arris=0); e = q-Z*(hook*.5); rod([e, e-Z*.03, e-Z*.055+d*.018, e-Z*.050+d*.042, e-Z*.025+d*.050], r*.55, 5); return e-Z*.055


def trivet(m, at, iron, r=.17, high=.20, row='bar'):
    """Three feet and a ring to stand a pot on over the coals."""
    row = row if row in iron.rows else next(iter(iron.rows)); at = np.asarray(at, float); A = np.linspace(0, TAU, 13); craft.rope(m, [at+[r*math.cos(t), r*math.sin(t), high] for t in A], .009, iron, row, sides=5, tail=False)
    for k in range(3): t = TAU*k/3+.3; d = np.array([math.cos(t), math.sin(t), 0]); craft.rope(m, [at+d*r+Z*high, at+d*r*1.08+Z*high*.5, at+d*r*1.22+Z*.012, at+d*r*1.42+Z*.014], .009, iron, row, sides=5)


def spit(m, at, wood, iron, wide=1.1, high=.72, seed=0, yaw=0., row='bar'):
    """Two forked green-wood posts and an iron across them with its crank. Returns the middle of the bar."""
    row = row if row in iron.rows else next(iter(iron.rows)); at = np.asarray(at, float); d = np.array([math.cos(yaw), math.sin(yaw), 0]); o = np.array([-d[1], d[0], 0])
    for s in (-1, 1): p = at+d*s*wide/2; f = p+Z*(high-.07); root(m, [p-Z*.12, p+Z*high*.5+o*.01*s, f], .030, .025, wood, 'beam0', None, .8, seed=seed+s); [root(m, [f-Z*.02, f+o*k*.045+Z*.05, f+o*k*.060+Z*.12], .019, .013, wood, 'beam0', None, .8, seed=seed+5*k+s) for k in (-1, 1)]
    a, b = at-d*(wide/2+.10)+Z*high, at+d*(wide/2+.12)+Z*high; craft.rope(m, [a, b, b-Z*.10, b-Z*.10+d*.09], .009, iron, row, sides=6); return (a+b)/2
