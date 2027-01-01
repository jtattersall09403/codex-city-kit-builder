"""Timbered drifts and what the miners left in them. A drift lies on the same bays of 4.2 m as the vaults and is open in the middle of a bay's side,
2.7 m wide and 2.6 m high, so any drift meets any other and the `portal` side of a vault. The props are pieces of their own: `state` whole, charred,
cracked or fallen makes one mine sound and the next one burnt."""
import math
import numpy as np
from looks import BAY, B, F, I, W                                                  # noqa: F401
from lite import cover, craft, hoist, hollow, ironwork, works                       # noqa: F401
from lite.mesh import Mesh
from lite.rock import _noise
from vault import rnd
HALF = BAY/2; WIDE, HIGH = 1.35, 2.6
TONE = dict(whole=(1., 1., 1.), charred=(.20, .185, .18), cracked=(.80, .80, .80), fallen=(.62, .60, .58))
KINDS = dict(straight='ns', turn='se', tee='nse', cross='nesw', end='s', down='ns')
SIDES = dict(n=(0, 1), e=(1, 0), s=(0, -1), w=(-1, 0))


def pole(m, a, b, r, stock, col=1., seed=0, **k):
    """works.pole in a colour of three parts; one as thick as a leg is a tree with its bark on."""
    if r >= .13 and stock.mat == 'iwwood':
        import dress
        a, b = np.asarray(a, float), np.asarray(b, float); u = (b-a)/np.linalg.norm(b-a); g_ = np.random.default_rng([abs(int(seed)), 5]); s_ = np.cross(u, (.3, .8, .1)); s_ /= np.linalg.norm(s_); dress.limb(m, [a+(b-a)*t+s_*.035*math.sin(3.1*t+g_.uniform(0, 6)) for t in np.linspace(0, 1, 7)], [r*1.10, r*1.02, r, r*.96, r*.92], 10, np.asarray(col, float)*.95, 1., True)
        for e, f in ((a, -1), (b, 1)): craft.pin(m, e-u*f*.02, e+u*f*.006, r*(1.04 if f < 0 else .90), stock, 'edge', sides=10, head=1.)
        return
    q = Mesh(); works.pole(q, a, b, r, stock, seed=seed, **k); q.shade(lambda P, N: np.ones((len(P), 1))*np.asarray(col, float)/.88); m.add(q)


def wet(low=.35, dark=.55, warm=(.92, .78, .60)):
    def tint(P, N): n = _noise(P, 5, 1.7, 3); k = 1-dark*np.clip((low+.25*n-P[:, 2])/.5, 0, 1)*(N[:, 2] < .7); return np.clip((k*(.86+.16*n))[:, None]*np.array(warm), 0, 1.2)
    return tint


def drift(kind='straight', seed=0, down=BAY/2, wide=WIDE):
    """The bare way through the rock. down: how far the floor falls to the south, for kind `down`."""
    m = Mesh(); d = down if kind == 'down' else 0.; o = KINDS[kind]; far = HALF+.6
    line = {s: [(0, 0, 0), (SIDES[s][0]*far, SIDES[s][1]*far, 0)] for s in o}
    if kind == 'down': sp = lambda P: hollow.way(P, [(0, far, 0), (0, HALF-.3, 0), (0, -HALF+.3, -d), (0, -far, -d)], wide, HIGH)
    elif kind == 'turn': q = [(HALF-1.9*math.cos(a)*1.105, -HALF+1.9*math.sin(a)*1.105, 0) for a in np.linspace(0, math.pi/2, 7)]; sp = lambda P: hollow.way(P, [(0, -far, 0), *q[0:], (far, 0, 0)], wide, HIGH)
    elif kind == 'end': sp = lambda P: hollow.any_of(hollow.way(P, [(0, .35, 0), (0, -far, 0)], wide, HIGH), hollow.ball(P, (.2, .5, 1.1), (1.7, 1.35, 1.75)), soft=.3)
    else: sp = lambda P: hollow.any_of(*[hollow.way(P, l, wide, HIGH) for l in line.values()], soft=.35 if len(o) > 2 else 0)
    base = sp; flat = (lambda P: np.maximum(base(P), -P[..., 2]-.0)) if not d else base
    hollow.skin(m, 'iwrock', flat, (-HALF, -HALF, -d-.55), (HALF, HALF, HIGH+.75), .30, .17, 1.2, seed+21, .22, .9, tris=1500 if kind in ('tee', 'cross') else 1150, floors='iwearth', tint=wet())
    for s in 'nesw':
        x, y = SIDES[s]
        if s in o: [m.solid((x*1.5+(y != 0)*q*(HALF+wide)/2, y*1.5+(x != 0)*q*(HALF+wide)/2, 1.2), ((HALF-wide) if y else 1.2, (HALF-wide) if x else 1.2, 2.6)) for q in (-1, 1)] if kind != 'down' else None
        elif kind != 'down': m.solid((x*(wide+HALF)/2, y*(wide+HALF)/2, 1.2), (HALF-wide if x else BAY, HALF-wide if y else BAY, 2.6))
    if d:
        m.hull([(x, y, z) for x in (-HALF, HALF) for y, z in ((HALF, 0), (HALF, -d-.3), (HALF-.3, 0), (-HALF+.3, -d), (-HALF, -d), (-HALF, -d-.3))]); [m.solid((q*(HALF+wide)/2, 0, 1.2-d/2), (HALF-wide, BAY, 2.6+d)) for q in (-1, 1)]
        n = 9
        for i in range(n):                                              # treads of split log, pegged into the slope
            t = (i+.6)/n; y = HALF-.3-t*(BAY-.6); z = -d*t; craft.member(m, (-1.0+.05*(i % 3), y, z+.03), (1.02, y+.04*((i*7) % 3-1), z+.03+.02*(i % 2)), .17, .13, W, 'beam0', seed=i, col=.8)
    else: m.solid((0, 0, -.15), (BAY, BAY, .3))
    m.solid((0, 0, HIGH+.45), (BAY, BAY, .5)) if not d else None; return m


def props(state='whole', seed=0, wide=WIDE, high=HIGH):
    """A set of timber across the way: two legs that lean in, a cap notched over them, wedges, a foot to each."""
    m = Mesh(); g = rnd(seed, 3); c = np.array(TONE[state]); t = lambda: c*g.uniform(.86, 1.1); x, X = wide-.10, wide-.30; z = high-.36; r = .155
    a, b = (-x, g.uniform(-.04, .04), -.08), (-X, 0, z); a2, b2 = (x, g.uniform(-.04, .04), -.08), (X, 0, z)
    if state == 'fallen':
        pole(m, a, b, r, W, col=t(), seed=seed); craft.member(m, (-X-.35, .05, z+.10), (x-.55, -.35, .22), .24, .22, W, 'beam0', seed=seed, col=t()); pole(m, (x-.15, -.9, .12), (x-.65, 1.0, .14), r, W, col=t(), seed=seed+1); m.solid((-x+.1, 0, 1.2), (.3, .3, 2.4)); return m
    pole(m, a, b, r, W, col=t(), seed=seed)
    if state == 'cracked': k = (X+.06, .10, 1.25); pole(m, a2, k, r, W, col=t(), seed=seed+1); pole(m, (k[0]-.05, k[1]-.08, k[2]-.10), b2, r*.95, W, col=t(), seed=seed+2); craft.bind(m, k, (0, 0, 1), r*1.05, 4, F); pole(m, (x-.45, .22, 0), (X-.05, .16, z), r*.7, W, col=(1.2, 1.15, 1.05), seed=9)
    else: pole(m, a2, b2, r, W, col=t(), seed=seed+1)
    drop = .06 if state == 'cracked' else 0.; craft.member(m, (-X-.36, 0, z+.11), (X+.36, .02, z+.12-drop), .29, .27, W, f'beam{seed % 2}', seed=seed, col=t())
    for s in (-1, 1):
        craft.member(m, (s*(X+.20), -.09, z+.25), (s*(X+.20), .16, z+.29), .10, .05, W, 'board0', seed=seed+4, col=t()); m.solid((s*(x-.1), 0, z/2), (.26, .26, z)); craft.member(m, (s*x-.2, 0, -.03), (s*x+.2, 0, -.03), .26, .09, W, 'board1', seed=seed, col=t())
        if g.random() < .6 and state == 'whole': craft.pin(m, (s*(X+.02), -.14, z+.02), (s*(X+.02), .14, z+.02), .014, I, 'bar')
    m.solid((0, 0, z+.12), (2*X+.7, .25, .24)); return m


def lagging(state='whole', seed=0, long=1.4, sides='lr', wide=WIDE, high=HIGH):
    """Split boards laid behind the props, from one set to the next: over the roof and down the sides named."""
    m = Mesh(); g = rnd(seed, 4); c = np.array(TONE[state]); X = wide-.18; z = high-.10
    for i in range(7):
        if g.random() < (.12 if state == 'whole' else .34): continue
        x = -X+.12+i*(2*X-.24)/6; s = g.uniform(-.02, .03); e = g.uniform(-.10, .12, 2); craft.member(m, (x+s, -long/2-.10+e[0]*(state != 'whole'), z+s), (x-s, long/2+.10+e[1], z+s*.6), .27, .045, W, f'board{i % 4}', seed=seed+i, col=c*g.uniform(.82, 1.1), arris=.004)
    for q, name in ((-1, 'l'), (1, 'r')):
        if name not in sides: continue
        for i in range(5):
            if g.random() < (.14 if state == 'whole' else .4): continue
            h = .30+i*.42; x = q*(wide+.02-(.20*h/high)); k = g.uniform(-.04, .04); craft.member(m, (x, -long/2-.08, h+k), (x, long/2+.10, h-k), .045, .30, W, f'board{(i+1) % 4}', seed=seed+i+9, col=c*g.uniform(.8, 1.08), arris=.004)
    return m


def rails(kind='straight', seed=0, long=BAY):
    """Iron on sleepers, 0.62 m apart. turn: from the south side to the east; broken: it stops, torn up."""
    m = Mesh(); g = rnd(seed, 5); G = .31
    if kind == 'turn': R = HALF; mid = lambda t: (HALF-R*math.cos(t*math.pi/2), -HALF+R*math.sin(t*math.pi/2), t*math.pi/2); n = 8; L = R*math.pi/2
    else: mid = lambda t: (0, -long/2+long*t, 0); n = 4; L = long
    k = round(L/.60)
    for i in range(k): x, y, a = mid((i+.5)/k); a += g.uniform(-.06, .06); u = np.array([math.cos(a), -math.sin(a) if kind == 'turn' else 0, 0]); u = np.array([math.cos(a), -math.sin(a), 0]); p = np.array([x, y, .03]); craft.member(m, p-u*(.52+g.uniform(-.05, .05)), p+u*(.52+g.uniform(-.05, .05)), .17, .09, W, f'beam{i % 2}', seed=seed+i, col=g.uniform(.6, .85))
    for s in (-1, 1):
        P = []
        for i in range(n+1):
            t = i/n
            if kind == 'broken' and t > .6+.1*s: break
            x, y, a = mid(t); P.append((x+s*G*math.cos(a), y-s*G*math.sin(a), .10+(.30*(t-.5)**2*4*(s > 0) if kind == 'broken' and t > .5 else 0)))
        for a, b in zip(P, P[1:]): m.beam('iwmetal', a, b, .035, .07, uvrow=(I.v('bar', 0), I.v('bar', 1)), ends=True)
    return m


def cart(seed=0, wreck=False, fill=None):
    """A mine cart: a tub of boards that narrows to its foot, banded, on four cast wheels. fill: rock, gold or nothing."""
    m = Mesh(); g = rnd(seed, 6); L, w, h = 1.22, .78, .66; z = .36; lo, hi = (L*.40, w*.36), (L/2, w/2); col = .72; P = lambda s, q, t: np.array([s*(lo[0]+(hi[0]-lo[0])*t), q*(lo[1]+(hi[1]-lo[1])*t), z+h*t])
    for q in (-1, 1):
        for i in range(3):
            if wreck and q > 0 and i == 1: continue
            t = (i+.5)/3; craft.member(m, P(-1, q, t)-[.03, 0, 0], P(1, q, t)+[.03, 0, 0], .035, h/3-.006, W, f'board{i}', seed=seed+i, col=col*g.uniform(.85, 1.1)); craft.member(m, P(q, -1, t), P(q, 1, t), .035, h/3-.006, W, f'board{i}', seed=seed+i+4, col=col*g.uniform(.85, 1.1))
        for s in (-1, 0, 1): a, b = P(s*.94, q, -.04), P(s*.94, q, 1.02); o = np.array([0, q*.022, 0]); m.beam('iwmetal', a+o, b+o, .06, .012, uvrow=(I.v('strap', 0), I.v('strap', 1)), ends=True)
        a, b = P(-1, q, 1.0), P(1, q, 1.0); m.beam('iwmetal', a+[-.03, 0, .02], b+[.03, 0, .02], .055, .02, uvrow=(I.v('strap', 0), I.v('strap', 1)), ends=True); a, b = P(q, -1, 1.), P(q, 1, 1.); m.beam('iwmetal', a+[0, 0, .02], b+[0, 0, .02], .055, .02, uvrow=(I.v('strap', 0), I.v('strap', 1)), ends=True)
        craft.member(m, (-L*.52, q*.20, z-.06), (L*.52, q*.20, z-.06), .09, .10, W, 'beam0', col=.6)
    m.quad('iwwood', *[(x, y, z+.03) for x, y in ((-lo[0], -lo[1]), (lo[0], -lo[1]), (lo[0], lo[1]), (-lo[0], lo[1]))], None, .5)
    for s in (-1, 1):
        craft.pin(m, (s*.34, -.40, .17), (s*.34, .40, .17), .026, I, 'bar')
        for q in (-1, 1):
            if wreck and s*q > 0 and s > 0: continue
            craft.turned(m, (s*.34, q*.27, .17), (0, q, 0), [(0, .03), (.0, .165), (.012, .175), (.045, .175), (.052, .150), (.026, .138), (.026, .062), (.082, .055), (.088, .012)], I, 'plate', 18, .95)
    0 if wreck else ironwork.ring(m, (L*.53, 0, z-.04), (1, 0, 0), .05, .014, I); 0 if wreck else ironwork.ring(m, (-L*.53, 0, z-.04), (-1, 0, 0), .05, .014, I)
    if fill: heap(m, (0, 0, z+h*.62), (L*.44, w*.42, .22), 16, seed, 'iwrock', dict(rock=(1., .95, .9), gold=(1.7, 1.30, .60)).get(fill, 1.), .20)
    m.solid((0, 0, .60), (L, w, .92)); return m


def stone(m, c, size, seed, mat='iwstone', col=1., jag=.12, flat=False):
    """A broken block, no two alike: its corners knocked off unevenly, its faces a little out of square, one corner gone altogether. Small ones are plainer."""
    from scipy.spatial import ConvexHull
    g = np.random.default_rng(seed); s = np.asarray(size, float)/2; small = max(size) < .13; V = []; lost = int(g.integers(8)); j = min(jag, .16)
    for i, q in enumerate(np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)):
        k = q*(1+g.uniform(-j, j, 3)*.8); b = g.uniform(.14, .34)*(2.0 if i == lost else 1.)
        if small: V.append(k*(1-b*.6)); continue
        for a in range(3): e = k.copy(); e[a] *= 1-b*g.uniform(1.1, 1.9); V.append(e*(1-.10*b))
    V = np.array(V)*s; a, b, e = g.uniform(0, 6.3), g.uniform(-.45, .45)*(not flat), g.uniform(-.45, .45)*(not flat)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Ry = np.array([[math.cos(e), 0, math.sin(e)], [0, 1, 0], [-math.sin(e), 0, math.cos(e)]]); V = V @ (Rz @ Rx @ Ry).T+c; H_ = ConvexHull(V); T = V[H_.simplices]; N = H_.equations[:, :3]; back = (np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])*N).sum(1) < 0; T[back] = T[back][:, ::-1]
    ax = np.argmax(np.abs(N), 1); o = np.array([(1, 2), (0, 2), (0, 1)])[ax]; U = np.take_along_axis(T, np.repeat(o[:, None], 3, 1), 2)/BAY+g.uniform(0, 1, 2); near = np.zeros((len(V), 3)); np.add.at(near, H_.simplices.ravel(), np.repeat(N, 3, 0)); near /= np.maximum(np.linalg.norm(near, axis=1), 1e-9)[:, None]; idx = np.where(back[:, None], H_.simplices[:, ::-1], H_.simplices); S = N[:, None]*.72+near[idx]*.28; S /= np.linalg.norm(S, axis=-1)[..., None]          # its arrises are soft, its faces flat
    m.tris(mat, T, U, (np.asarray(col, float)*np.ones(3))[None, None]*np.ones((len(T), 3, 1))*(.97+.07*N[:, 2])[:, None, None], S); return V


def heap(m, at, half, n, seed, mat='iwstone', col=1., big=.34, mats=None, core=True):
    """Fallen stuff: a mound under, the larger lumps at its foot. half: how far it reaches each way, how high it is."""
    g = np.random.default_rng(seed); at = np.asarray(at, float); a, b, h = half
    if core:
        A = np.linspace(0, math.tau, 13); R = [(1., 0), (.78, .34), (.45, .72), (.0, .92)]; k = lambda i, j: 1+.22*(np.random.default_rng([seed, i % 12, j]).random()*2-1); G = np.array([[at+[a*r*math.cos(t)*k(i, j), b*r*math.sin(t)*k(i, j), h*q*k(i, j+5)-.03*(j == 0)] for i, t in enumerate(A)] for j, (r, q) in enumerate(R)]); m.grid('iwearth', G, G[..., :2]/BAY, .75, True); m.hull(G.reshape(-1, 3))
    for i in range(n):
        t, r = g.uniform(0, math.tau), g.uniform(0, 1)**.55; s = big*g.uniform(.45, 1.15)*(.65+.5*r); M = mat if mats is None else mats[int(g.integers(len(mats)))]; z = h*max(0, 1-r**1.4)*.95
        if M == 'iwbrick': from vault import brick; brick(m, at+[a*r*math.cos(t), b*r*math.sin(t), max(z-.02, 0)], (.22 if i % 3 else .12, .105, .072), g.uniform(0, 3), g.uniform(.6, 1.1)); continue
        stone(m, at+[a*r*math.cos(t), b*r*math.sin(t), z+s*.12], (s*1.3, s, s*.62), seed*97+i, M, col)
    return m


def vein(seed=0, long=3.6, wide=.30, rich=1., rock=None):
    """White quartz in a drift's side, with gold in it: it runs along x at the height of a breast, out from the rock at y = 0 toward the south."""
    m = Mesh(); g = rnd(seed, 60); n = int(long/.16); lie = (lambda x, z: 0.) if rock is None else (lambda x, z: rock(x, z))          # rock(x, z): how far north of y = 0 the face lies there
    def put(p, *a): p = np.asarray(p, float); p[1] = lie(p[0], p[2])+p[1]+.012; stone(m, p, *a)
    for i in range(n):
        x = -long/2+long*(i+.5)/n; z = 1.25+.22*math.sin(x*1.6+seed)+.10*math.sin(x*4.1); w = wide*(.55+.45*math.sin(x*2.3+1)**2)
        for j in range(4): put((x+g.normal(0, .06), .0, z+g.normal(0, w*.42)), (g.uniform(.05, .13), g.uniform(.05, .10), g.uniform(.04, .10)), seed*70+i*4+j, 'iwdress', g.uniform(.9, 1.35)*np.array([1., .93, .80]), .25)
        for j in range(int(2*rich)): put((x+g.normal(0, .08), -.035, z+g.normal(0, w*.5)), g.uniform(.018, .05, 3), seed*90+i*5+j, 'iwchalk', np.array([1.15, .76, .20])*g.uniform(.8, 1.15), .25)
    return m


def revolve(m, P, R, sides=14, mat='iwrock', col=1., seed=0, lump=.13, flat=1.):
    """A round thing of rock about a line of points P with a reach R at each, uneven as dripstone is."""
    P = np.asarray(P, float); g = np.random.default_rng([abs(int(seed)), 61]); ph = g.uniform(0, 6.3, 5); A = np.linspace(0, math.tau, sides+1); z = P[:, 2]; G = np.array([[p+[r*k*math.cos(a), r*k*math.sin(a)*flat, 0] for a in A for k in [1+lump*(math.sin(3*a+ph[0]+.5*p[2])+.7*math.sin(5*a+ph[1])+.6*math.sin(8*a+ph[2]))]] for p, r in zip(P, R)]); rr = max(.3, float(np.median(R))); U = np.stack(np.broadcast_arrays(A[None]/math.tau*max(1, round(math.tau*rr/BAY*1.5)), z[:, None]/BAY if mat != 'iwcloth' else linen(z)[:, None]), -1); m.grid(mat, G, U, np.asarray(col, float)*np.ones(3), True); return m


def dripstone(high=5., r=.55, kind='column', seed=0):
    """What water has built in a cavern. column: floor to roof, waisted; spike: up from the floor; tooth: a cluster hung from z = high."""
    m = Mesh(); g = rnd(seed, 62); c = np.array([.78, .80, .72]); Z = np.linspace(0, 1, 13)
    if kind == 'column': w = np.array([1.9, 1.35, 1.02, .78, .62, .54, .56, .68, .90, 1.3, 1.9, 2.7, 3.6])*r; revolve(m, [(.12*math.sin(3*t), .10*math.sin(2*t+1), -.3+t*(high+1.9)) for t in Z], w*(1+.10*np.sin(Z*37+seed)), 16, col=c, seed=seed, lump=.12); m.solid((0, 0, high/2), (r*1.3, r*1.3, high))
    for i in range(9 if kind == 'tooth' else 5 if kind == 'spike' else 6):
        a, q = g.uniform(0, 6.3), g.uniform(.0, 1.)*r*(2.4 if kind != 'column' else 2.6); h = high*g.uniform(.12, .34)*(1-.25*q/max(r, .1)/2.4); k = g.uniform(.10, .24)*(1.5 if kind == 'spike' else 1.); x, y = q*math.cos(a), q*math.sin(a); up = kind == 'spike' or kind == 'column' and i % 2; z0, z1 = (-.1, h*.8) if up else (high+.2, high-h); revolve(m, [(x, y, z0+(z1-z0)*t) for t in np.linspace(0, 1, 7)] if up else [(x, y, z1+(z0-z1)*t) for t in np.linspace(0, 1, 7)], (np.array([1.4, 1., .78, .6, .42, .24, .05]) if up else np.array([.04, .2, .36, .55, .75, 1., 1.6]))*k, 11, col=c*g.uniform(.8, 1.05), seed=seed*9+i, lump=.20)
    return m


def linen(y): from looks import DYES; return DYES.v('linen', .30+.12*np.sin(np.asarray(y)*2.))


def gills(m, c, R, g):
    """The blades under a cap, from the stalk out."""
    for i in range(22): a = math.tau*i/22+g.uniform(-.05, .05); d = np.array([math.cos(a), math.sin(a), 0]); q = [c+d*R*.14-[0, 0, R*.02], c+d*R*.80-[0, 0, R*.10], c+d*R*.76-[0, 0, R*.20], c+d*R*.16-[0, 0, R*.17]]; uv = [(.1, float(linen(0.)))]*4; k = np.array([.62, .80, .66])*g.uniform(.6, .9); m.quad('iwcloth', *q, uv, k)


def toadstool(high=1.3, seed=0, n=3):
    """Tall pale caps that light a cavern: a clump of n, the greatest `high`. The light is a row of the space's own."""
    m = Mesh(); g = rnd(seed, 63)
    for i in range(n):
        h = high*(1. if i == 0 else g.uniform(.35, .75)); a = g.uniform(0, 6.3); q = 0 if i == 0 else g.uniform(.25, .6)*high*.5; x, y = q*math.cos(a), q*math.sin(a); l = g.uniform(-.12, .12, 2)*h; R = h*g.uniform(.30, .42); A = np.linspace(0, math.tau, 15); T = [(x+l[0]*t*t, y+l[1]*t*t, h*t*.96) for t in np.linspace(0, 1, 6)]; revolve(m, [(p[0], p[1], p[2]-.04) for p in T], np.array([.085, .060, .048, .045, .048, .07])*h, 12, 'iwcloth', (.88, .98, .86), i, .05)
        c = np.array(T[-1]); prof = [(0., .40), (.35, .36), (.68, .22), (.92, .02), (1., -.10), (.95, -.12), (.6, -.01), (.15, .02)]; tip = g.uniform(-.30, .30, 2); G = np.array([[c+[R*u*math.cos(b)*(1+.05*math.sin(4*b+i)), R*u*math.sin(b)*(1+.05*math.sin(4*b+i)), R*(v+u*(tip[0]*math.cos(b)+tip[1]*math.sin(b))+.03*math.sin(6*b+i)*u)] for b in A] for u, v in prof]); K = np.array([.62, .74, .90, 1.05, 1.2, 1.3, 1.35, .9])[:, None, None]*np.array([.80, 1.0, .84])*(1+.10*np.sin(A*7+i)+.08*np.sin(A*17+2*i))[None, :, None]; G, K = G[:, ::-1], np.broadcast_to(K, G.shape)[:, ::-1]; m.grid('iwcloth', G, np.stack((G[..., 0]*.3, linen(G[..., 1])), -1), K, True); gills(m, c, R, g)
    return m


def heap_ore(seed=0, half=(.75, .5, .30), n=44):
    """What a cart has spilled: broken rock. What of it is worth picking up is laid on it as held ore, by a goods row."""
    m = heap(Mesh(), (0, 0, 0), half, n, seed, mats=('iwrock',), big=.26, col=(1.25, 1.1, .9)); g = rnd(seed, 65)
    return m


def fall(seed=0, half=(1.5, 1.2, 1.5), n=34, mats=('iwrock', 'iwrock', 'iwstone')): return heap(Mesh(), (0, 0, 0), half, n, seed, mats=mats, big=.55)
def spill(seed=0, half=(.9, .7, .35), n=26, mats=('iwbrick', 'iwbrick', 'iwstone')): return heap(Mesh(), (0, 0, 0), half, n, seed, mats=mats, big=.36)


def portal(state='whole', seed=0, deep=.9, wide=1.42, high=2.42):
    """The mouth of an adit: two heavy sets with a lintel, sills between them and boards over: before a hillside, or in the `portal` side of a vault (there at y = 0, the way going north)."""
    m = Mesh(); c = np.array(TONE[state]); g = rnd(seed, 7)
    for y in (-.22, deep):
        for s in (-1, 1): craft.member(m, (s*(wide+.03), y, -.1), (s*(wide-.06), y, high-.06), .30, .28, W, 'beam0', seed=seed+int(y*9)+s, col=c*g.uniform(.85, 1.08), up=(0, 1, 0)); m.solid((s*wide, y, high/2), (.30, .28, high))
        craft.member(m, (-wide-.42, y, high+.09), (wide+.42, y+.01, high+.09), .32, .32, W, 'beam1', seed=seed+3, col=c*g.uniform(.85, 1.08))
        for s in (-1, 1): craft.pin(m, (s*(wide-.03), y-.18, high-.10), (s*(wide-.03), y+.18, high-.10), .02, I, 'bar')
    for i in range(8): x = -wide-.2+i*(2*wide+.4)/7; craft.member(m, (x, -.42-.05*(i % 3), high+.28), (x+.02, deep+.2, high+.30), .37, .05, W, f'board{i % 4}', seed=i, col=c*g.uniform(.8, 1.05))
    for s in (-1, 1):
        for i in range(6): h = .25+i*.40; craft.member(m, (s*(wide+.18), -.30, h), (s*(wide+.18), deep+.1, h+.01), .05, .36, W, f'board{(i+2) % 4}', seed=i+s, col=c*g.uniform(.8, 1.05))
    m.solid((0, deep/2-.1, high+.2), (2*wide+.8, deep+.6, .4)); return m


def headframe(state='whole', high=8.4, back=4.6, seed=0):
    """The frame over a shaft: two posts and two long legs that take the pull of the winch to the south, a cast wheel at the head, its rope down the shaft and away to the winch."""
    m = Mesh(); c = np.array(TONE[state]); g = rnd(seed, 8); w = 1.25; T = lambda: c*g.uniform(.86, 1.1); Z = high; mem = lambda a, b, s=.26, r='beam0': craft.member(m, a, b, s, s, W, r, seed=int(g.integers(99)), col=T())
    for s in (-1, 1):
        mem((s*(w+.35), .9, -.2), (s*w*.72, .28, Z), .30); mem((s*(w+.55), -back, -.2), (s*w*.72, -.20, Z-.2), .30); m.hull([(s*(w+.35)+a, .9+b, z) for a in (-.15, .15) for b in (-.15, .15) for z in (0, .1)]+[(s*w*.72+a, .28+b, Z) for a in (-.15, .15) for b in (-.15, .15)])
        for z in (2.9, 5.6): t = z/Z; mem((s*(w+.35-(.35+w*.28)*t), .9-.62*t, z), (s*(w+.55-(.55+w*.28)*t), -back+(back-.2)*t, z), .18, 'beam1')
        t0, t1 = 2.9/Z, 5.6/Z; mem((s*(w+.33-.63*t0), .9-.62*t0, 2.9), (s*(w+.52-.8*t1), -back+(back-.2)*t1, 5.6), .15, 'beam1')
        craft.hoop(m, (s*w*.72, .1, Z-.15), (0, 0, 1), .36, .74, .12, I, 'strap')
    for z in (2.9, 5.6, Z-.1): t = z/Z; x = w+.35-(.35+w*.28)*t; mem((-x-.25, .9-.62*t, z), (x+.25, .9-.62*t, z), .22); x = w+.55-(.55+w*.28)*t; mem((-x-.2, -back+(back-.2)*t, z), (x+.2, -back+(back-.2)*t, z), .22)
    for a, b in ((-1, 1), (1, -1)): mem((a*(w+.1), .72, .8), (b*(w-.05), .56, 2.8), .14, 'beam1'); mem((a*(w-.1), .66-.1, 3.0), (b*(w-.28), .42, 5.5), .14, 'beam1')
    R = .72; ax = (0, .05, Z+.30); craft.pin(m, (-w*.72-.25, .05, Z+.30), (w*.72+.25, .05, Z+.30), .055, I, 'bar'); hoist.wheel(m, ax, (1, 0, 0), R, I, 'strap', deep=.09, wide=.10, spokes=6, spoke=.05, hub=(.11, .26), n=18, iron=(I, 'bar'))
    for s in (-1, 1): craft.member(m, (s*w*.72, -.55, Z+.12), (s*w*.72, .62, Z+.12), .26, .26, W, 'beam0', col=T())
    craft.rope(m, [(0, .05+R, Z+.30), (0, .05+R, -2.2)], .022, F); a = math.radians(128); craft.rope(m, [(0, .05-R*math.sin(math.radians(35)), Z+.30+R*math.cos(math.radians(35))), (0, -back-1.2, 1.35)], .022, F); return m


def winch(state='whole', seed=0, w=1.7):
    """A drum in two frames, turned by a crank at each end; its rope leaves it at the top, to the north."""
    m = Mesh(); c = np.array(TONE[state]); z = 1.02
    for s in (-1, 1):
        x = s*w/2
        for y in (-.55, .55): craft.member(m, (x, y, 0), (x, y*.12, z+.05), .15, .15, W, 'beam0', seed=seed+int(y*9), col=c*.95)
        craft.member(m, (x, -.75, .06), (x, .75, .06), .17, .15, W, 'beam1', seed=seed, col=c*.85); craft.member(m, (x, -.30, .46), (x, .30, .46), .10, .12, W, 'beam1', seed=seed+1, col=c); craft.hoop(m, (x, 0, z+.02), (0, 0, 1), .17, .26, .10, I, 'strap')
        craft.pin(m, (x, 0, z), (s*(w/2+.26), 0, z), .040, I, 'bar'); craft.member(m, (s*(w/2+.22), -.03*s, z+.026*s), (s*(w/2+.22), .33*s, z-.286*s), .045, .085, I, 'strap', arris=.004); craft.pin(m, (s*(w/2+.20), .30*s, z-.26*s), (s*(w/2+.56), .30*s, z-.26*s), .032, W, 'edge')
    hoist.drum(m, (-w/2+.09, 0, z), (w/2-.09, 0, z), .17, W, 'beam0', (F, 'rope'), 15, .021, cheek=.30, sides=12); [craft.member(m, (-w/2, y, .30), (w/2, y, .30), .12, .10, W, 'beam0', col=c) for y in (-.42, .42)]
    m.solid((0, 0, .65), (w+.2, 1.1, 1.3)); return m


def bent(high=5., seed=0, state='whole', w=.72):
    """One frame of a trestle, its cap at z = 0, its feet `high` below; two raking legs and their braces."""
    m = Mesh(); g = rnd(seed, 9); c = np.array(TONE[state]); T = lambda: c*g.uniform(.84, 1.1); k = .16; craft.member(m, (-w-.45, 0, -.13), (w+.45, 0, -.13), .28, .26, W, 'beam0', seed=seed, col=T())
    for s in (-1, 1): pole(m, (s*(w+high*k), 0, -high-.3), (s*w, 0, -.22), .15, W, col=T(), seed=seed+s); pole(m, (s*.22, 0, -high-.3), (s*.20, 0, -.22), .13, W, col=T(), seed=seed+s+4) if high > 3 else None; m.hull([(s*(w+high*k)+a, b, -high) for a in (-.15, .15) for b in (-.15, .15)]+[(s*w+a, b, 0) for a in (-.15, .15) for b in (-.15, .15)])
    n = max(1, round(high/2.6)); z = [-.35-(high-.5)*i/n for i in range(n+1)]; X = lambda z: w-z*k
    for i in range(n):
        a, b = z[i], z[i+1]; q = 1 if i % 2 else -1; craft.member(m, (-q*X(a), -.16, a), (q*X(b), -.16, b), .20, .09, W, 'beam0', seed=i, col=T()); craft.member(m, (q*X(a), .16, a), (-q*X(b), .16, b), .20, .09, W, 'beam1', seed=i+3, col=T())
        craft.member(m, (-X(b)-.2, .15, b), (X(b)+.2, .15, b), .20, .09, W, 'beam1', seed=i+5, col=T())
    return m


def deck(long=BAY, seed=0, state='whole', broken=False, w=.72):
    """The way over a trestle from one frame to the next, along y: stringers, sleepers with gaps between, rails, a plank to walk on. broken: it ends in the air."""
    m = Mesh(); g = rnd(seed, 10); c = np.array(TONE[state]); T = lambda: c*g.uniform(.84, 1.1); e = long*(.55 if broken else 1.)
    for s in (-1, 1): craft.member(m, (s*(w-.1), -long/2-.1, .13), (s*(w-.1), -long/2+e+.1+(.5*(s > 0)*broken), .13-(.12*broken)), .20, .26, W, 'beam0', seed=seed+s, col=T())
    n = round(e/.42)
    for i in range(n):
        if g.random() < .10+(.3*(i/n)*broken): continue
        y = -long/2+(i+.5)*e/n; a = g.uniform(-.05, .05)*(1+3*broken); craft.member(m, (-w-.30+a, y-a, .315), (w+.30+a, y+a, .315), .20, .11, W, f'beam{i % 2}', seed=seed+i, col=T())
    r = rails('broken' if broken else 'straight', seed, long); m.add(Mesh()); q = Mesh(); q.parts = {'iwmetal': r.parts['iwmetal']}; m.add(q, (0, 0, .30)); craft.member(m, (0, -long/2, .39), (.02, -long/2+e-.1, .39), .26, .045, W, 'board3', seed=seed, col=T()); m.solid((0, -long/2+e/2, .28), (2*w+.5, e, .24)); return m


def chute(long=3.6, fall_=2.2, seed=0, state='whole'):
    """A trough of planks on legs that lets ore slide from a bin's gate down to the south."""
    m = Mesh(); c = np.array(TONE[state])*.85; g = rnd(seed, 11); a, b = np.array([0, long/2, fall_+.5]), np.array([0, -long/2, .5])
    for x in (-.28, 0, .28): craft.member(m, a+[x, 0, 0], b+[x, 0, 0], .29, .05, W, f'board{int(x*4)+1}', col=c*g.uniform(.9, 1.1))
    for s in (-1, 1):
        craft.member(m, a+[s*.44, 0, .16], b+[s*.44, 0, .16], .05, .38, W, 'board3', col=c*g.uniform(.9, 1.1))
        for t in (.12, .5, .9): p = a+(b-a)*t; craft.member(m, (s*(.52+p[2]*.10), p[1], -.05), p+[s*.50, 0, .30], .12, .12, W, 'beam0', col=c*g.uniform(.9, 1.1), seed=int(t*9))
    for t in (.12, .5, .9): p = a+(b-a)*t; craft.member(m, p+[-.62, 0, -.08], p+[.62, 0, -.08], .12, .10, W, 'beam1', col=c)
    craft.member(m, a+[-.4, -.35, .30], a+[.4, -.35, .30], .04, .5, W, 'board0', col=c); m.hull([p+[x, 0, z] for p in (a, b) for x in (-.5, .5) for z in (-.1, .3)]); return m


def fungus(seed=0, n=7, high=1.8):
    """Pale shelves that grow out of a post or a wall at y = 0 toward the south, one over another."""
    m = Mesh(); g = rnd(seed, 12)
    for i in range(n):
        r = g.uniform(.07, .20); x, z = g.normal(0, .10), g.uniform(.15, high); A = np.linspace(math.pi, math.tau, 8); R = [(0., .070), (.55, .066), (.90, .035), (1., .0), (.72, -.045), (.2, -.10)]
        G = np.array([[(x+r*q*math.cos(a)*(1+.1*math.sin(5*a+i)), r*q*math.sin(a)*.9, z+h*r*4-.25*r*q) for a in A] for q, h in R]); C = np.array([1.05, 1.05, 1.15, 1.2, 1.35, 1.2])[:, None, None]*np.array([.74, .74, .52])*np.ones((6, 8, 1)); m.grid('iwchalk', G, G[..., :2]/BAY*3, C, True, flip=False)
    return m


def hut(w=6.6, d=5.2, high=2.7, seed=0, outside=True, door=.6, window=(-1.6,), shaft=None, state='whole', stove=True):
    """A miners' building of upright boards on a frame, w by d, its long side and its door to the south; its floor is z = 0. outside gives the shell with its shingled roof; else the room in it, built to the
    same openings. shaft: (x, y, half) a hole in the floor with a kerb, for a winch house. The two are one building: call it twice."""
    m = Mesh(); g = rnd(seed, 13); c = np.array(TONE[state]); hx, hy = w/2, d/2; T = lambda: c*g.uniform(.80, 1.10); DW, DH = .62, 2.05
    walls = [((-hx, -hy), (hx, -hy), 's'), ((hx, -hy), (hx, hy), 'e'), ((hx, hy), (-hx, hy), 'n'), ((-hx, hy), (-hx, -hy), 'w')]; rise = d*.36; k = 0
    def openings(n): return ([(door, DW, 0., DH)]+[(x, .38, 1.05, 1.80) for x in window]) if n == 's' else [(0., .38, 1.05, 1.80)] if n in 'ew' else []
    for a, b, n in walls:
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b-a); u = (b-a)/L; o = np.array([u[1], -u[0]]); q = round(L/.24); mid = L/2; op = [(mid+(x if n in 'se' else -x), hw, lo, hi) for x, hw, lo, hi in openings(n)]
        for i in range(q):
            s = (i+.5)*L/q; top = high+(rise*(1-abs(s-mid)/mid) if n in 'ew' else 0)-(.02 if n in 'ew' else 0); t = g.uniform(-.008, .012); foot = -.35+g.uniform(-.06, .06); h = next((e for e in op if abs(s-e[0]) < e[1]), None); S = [(foot, top)] if h is None else [(foot, h[2]), (h[3], top)]
            for lo, hi in S:
                if hi-lo < .08: continue
                if outside: p = a+u*s+o*(.03+t); craft.member(m, (*p, lo), (*(p+u*g.uniform(-.01, .01)), hi), L/q-.006, .035, W, f'board{i % 4}', seed=k, col=T(), up=(*o, 0), arris=.004)
                else: p = a+u*s-o*.02; craft.member(m, (*p, max(lo, 0)), (*p, hi), L/q-.004, .04, W, f'board{i % 4}', seed=k, col=T()*.85, up=(*o, 0), arris=0)
                k += 1
        for x, hw, lo, hi in op:                                           # each opening's frame, on both faces of the wall
            for e in (-1, 1): p = a+u*(x+e*(hw+.03)); craft.member(m, (*p, max(lo-.02, 0)), (*p, hi+.06), .10, .17, W, 'beam0', seed=k, col=T()*.9, up=(*o, 0))
            p, r = a+u*(x-hw-.14), a+u*(x+hw+.14); craft.member(m, (*p, hi+.06), (*r, hi+.06), .17, .12, W, 'beam1', seed=k, col=T()*.9)
            if lo > 0: craft.member(m, (*p, lo-.05), (*r, lo-.05), .22, .06, W, 'board1', seed=k, col=T()*.9); craft.member(m, (*(a+u*x), lo), (*(a+u*x), hi), .05, .04, W, 'beam1', col=T()*.8); m.quad('iwglass', *[(*(a+u*(x+e*hw)+o*(-.03 if outside else .03)), z) for e, z in ((-1, lo), (1, lo), (1, hi), (-1, hi))][::1 if outside else -1], [(0, 0), (1, 0), (1, 1), (0, 1)][::1 if outside else -1], 1.)
        S = [(0, L)] if not any(e[2] == 0 for e in op) else [(0, op[0][0]-op[0][1]), (op[0][0]+op[0][1], L)]
        for x0, x1 in S: p = a+u*(x0+x1)/2; m.solid((*p, high/2), (x1-x0 if n in 'ns' else .16, .16 if n in 'ns' else x1-x0, high))
        if len(S) == 2: p = a+u*op[0][0]; m.solid((*p, (DH+high)/2), (2*DW, .16, high-DH))
    for x in (-hx, hx):
        for y in (-hy, hy): craft.member(m, (x, y, -.5), (x, y, high), .20, .20, W, 'beam0', seed=int(x+y*3), col=T()*.85)
    for y in (-hy, hy): craft.member(m, (-hx-.15, y, high+.02), (hx+.15, y, high+.02), .20, .22, W, 'beam0', seed=int(y*5), col=T()*.85)
    e = .45
    if outside:
        for s in (-1, 1):
            f = lambda U_, V_, s=s: np.stack(np.broadcast_arrays((-hx-e+(2*hx+2*e)*U_)*s*-1, s*(hy+e)*(1-V_), high+.10-rise*e/hy+(rise+rise*e/hy)*V_-.05*np.sin(np.pi*U_)), -1)
            cover.shingles(m, lambda u, t, f=f: f(u, t), W, course=.42, wide=.34, seed=seed+s, col=.82*c, out=(0, s*.4, 1))
        for i in range(7): x = -hx-.3+i*(w+.6)/6; [craft.member(m, (x, s*(hy+e-.03), high+.02-rise*e/hy), (x, 0, high+rise-.02), .09, .13, W, 'beam1', seed=i, col=T()*.8) for s in (-1, 1)]
        craft.member(m, (-hx-.5, 0, high+rise+.12), (hx+.5, 0, high+rise+.12), .22, .10, W, 'board2', col=T()*.9); [m.hull([(x, s*y, z) for x in (-hx-e, hx+e) for y, z in ((hy+e, high-.1), (0, high+rise), (0, high+rise+.2), (hy+e, high+.1))]) for s in (-1, 1)]
        craft.member(m, (door-.75, -hy-.35, -.08), (door+.75, -hy-.35, -.08), .55, .14, W, 'board1', col=T())
        if stove: block_pipe(m, (hx-.9, .9, high+.4), 2.2)
    else:
        for s in (-1, 1): [craft.member(m, (-hx, s*hy*(1-r), high+rise*r+.03), (hx, s*hy*(1-r), high+rise*r+.03), hy*1.07/8, .03, W, f'board{q % 4}', seed=q+40, col=T()*.45, up=(0, s*.6, 1), arris=0) for q, r in enumerate((np.arange(8)+.5)/8)]
        for i in range(6): x = -hx+.3+i*(w-.6)/5; [craft.member(m, (x, s*(hy-.02), high-.02), (x, 0, high+rise-.10), .10, .15, W, 'beam1', seed=i, col=T()*.72) for s in (-1, 1)]; craft.member(m, (x, -hy, high+.02), (x, hy, high+.02), .14, .18, W, 'beam0', seed=i, col=T()*.72) if i % 2 == 0 else None
        for r in (.30, .62): [craft.member(m, (-hx, s*hy*(1-r), high+rise*r+.02), (hx, s*hy*(1-r), high+rise*r+.02), .28, .03, W, f'board{int(r*9) % 4}', seed=int(r*50)+s, col=T()*.55, up=(0, s*.5, 1)) for s in (-1, 1)]
        for x in (-hx*.36, hx*.36):
            for s in (-1, 1):
                if s < 0 and abs(x-door) < DW+.25: continue
                craft.member(m, (x, s*(hy-.09), 0), (x, s*(hy-.09), high), .16, .16, W, 'beam0', seed=int(x*7+s), col=T()*.8); [craft.member(m, (x, s*(hy-.12), high-.62), (x+q*.58, s*(hy-.12), high-.04), .10, .10, W, 'beam1', seed=int(x*9+q), col=T()*.8) for q in (-1, 1)]
        n = round(d/.25)
        for i in range(n):
            y = -hy+(i+.5)*d/n; S = [(-hx, hx)] if not shaft or abs(y-shaft[1]) > shaft[2] else [(-hx, shaft[0]-shaft[2]), (shaft[0]+shaft[2], hx)]
            for x0, x1 in S: craft.member(m, (x0, y, -.025), (x1, y, -.025), d/n-.008, .05, W, f'board{i % 4}', seed=i+31, col=T()*.9, arris=.004)
        if not shaft: m.solid((0, 0, -.12), (w, d, .24))
        else:
            sx, sy, h = shaft; [m.solid(((x0+x1)/2, (y0+y1)/2, -.12), (x1-x0, y1-y0, .24)) for x0, x1, y0, y1 in ((-hx, hx, -hy, sy-h), (-hx, hx, sy+h, hy), (-hx, sx-h, sy-h, sy+h), (sx+h, hx, sy-h, sy+h)) if x1-x0 > .05 and y1-y0 > .05]
            for i in range(4): t = i*math.pi/2; p = np.array([math.cos(t), math.sin(t)]); r = np.array([-p[1], p[0]]); A, Z = np.array([sx, sy])+p*(h+.08)-r*(h+.2), np.array([sx, sy])+p*(h+.08)+r*(h+.2); craft.member(m, (*A, .11), (*Z, .11), .18, .22, W, 'beam0', seed=i, col=T()*.8); m.solid((*(np.array([sx, sy])+p*(h+.08)), .11), ((.18, 2*h) if i % 2 == 0 else (2*h, .18))+(.22,)); B_ = [np.array([sx, sy])+p*h+r*v*h for v in (-1, 1)]; m.quad('iwrock', (*B_[1], 0), (*B_[1], -4.), (*B_[0], -4.), (*B_[0], 0), None, [1., .12, .12, 1.])
        m.solid((0, 0, high+.6), (w, d, .3))
    return m


def block_pipe(m, at, h): x, y, z = at; craft.turned(m, at, (0, 0, 1), [(0, .11), (h-.3, .11), (h-.28, .19), (h, .19), (h+.04, .02)], I, 'plate', 9, .8)


def stove(seed=0):
    """A stove built up of cast plates, with a door that hangs on two pins, a grate, a rail, three bowed feet and a jointed pipe up through the roof."""
    m = Mesh(); c = (0, -.45, .20); craft.turned(m, c, (0, 0, 1), [(-.02, .05), (0, .36), (.05, .37), (.07, .33), (.26, .345), (.28, .37), (.31, .37), (.33, .345), (.54, .33), (.56, .38), (.60, .38), (.62, .30), (.63, .02)], I, 'plate', 18, .62)
    for a in (.5, 2.6, 4.7): q = np.array([math.cos(a), math.sin(a), 0]); craft.bent(m, [np.array(c)+q*.26+[0, 0, .02], np.array(c)+q*.37-[0, 0, .07], np.array(c)+q*.33-[0, 0, .15], np.array(c)+q*.41-[0, 0, .20]], .06, .05, I, 'bar', col=.6)
    y = -.45-.345; m.box('iwmetal', (0, y-.012, .33), (.30, .04, .22), 0, .52); m.box('iwearth', (0, y-.035, .37), (.20, .01, .11), 0, .05); [m.beam('iwmetal', (x, y-.045, .36), (x, y-.045, .49), .012, .012, .7, uvrow=(I.v('bar', 0), I.v('bar', 1))) for x in (-.075, -.025, .025, .075)]; [craft.pin(m, (-.165, y-.02, z), (-.165, y-.02, z+.05), .014, I, 'bar', sides=7, col=.7) for z in (.36, .47)]; craft.pin(m, (.12, y-.03, .44), (.12, y-.10, .44), .013, I, 'bar', sides=7); craft.member(m, (.12, y-.10, .39), (.12, y-.10, .49), .02, .02, I, 'bar', arris=.003)
    A = np.linspace(-2.6, -.54, 9); craft.bent(m, [(.44*math.cos(a), -.45+.44*math.sin(a), .70) for a in A], .018, .018, I, 'bar', col=.8); [craft.pin(m, (.36*math.cos(a), -.45+.36*math.sin(a), .70), (.44*math.cos(a), -.45+.44*math.sin(a), .70), .009, I, 'bar', sides=6) for a in (A[0], A[4], A[8])]
    craft.turned(m, (0, -.36, .80), (0, 0, 1), [(0, .11), (.05, .11), (.06, .085), (.70, .085), (.71, .10), (.76, .10), (.77, .085), (1.45, .085), (1.46, .10), (1.51, .10), (1.52, .085), (2.6, .085)], I, 'plate', 12, .42, cap=False)
    for i in range(6): m.box('iwstone', (-.42+.28*(i % 4)+(.14 if i > 3 else 0), -.18 if i < 4 else -.95, 0), (.27, .5, .06), 0, .72+.06*(i % 3))
    m.box('iwstone', (0, -.52, 0), (1.1, .66, .055), 0, .75); m.solid((0, -.45, .45), (.72, .72, .9)); return m


def terraces(f, half=(26, 20), top=16., low=-2., cell=.8, seed=0, tris=9000, mat='iwrock', tint=None, at=(0, 0), rough=.45, floors='iwearth', dig=None):
    """A hill cut in benches: f(X, Y) is its height, with its steps sharp. Faces are broken rock, floors are mud. One great piece."""
    m = Mesh(); a, b = half; lo, hi = (at[0]-a, at[1]-b, low), (at[0]+a, at[1]+b, top)
    def space(P): h = f(P[..., 0], P[..., 1]); return h-P[..., 2] if dig is None else np.minimum(h-P[..., 2], dig(P))
    V, Q = hollow.skin(m, mat, space, lo, hi, cell, rough, 2.6, seed, .12, 1.5, tris=tris, tint=tint, floors=floors, sharp=.45, open_=''); m.ground = (V, Q); return m
