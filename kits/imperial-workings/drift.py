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
    """works.pole in a colour of three parts."""
    q = Mesh(); works.pole(q, a, b, r, stock, seed=seed, **k); q.shade(lambda P, N: np.ones((len(P), 1))*np.asarray(col, float)/.88); m.add(q)


def wet(low=.35, dark=.45, warm=(1., .97, .92)):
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
    m = Mesh(); g = rnd(seed, 3); c = np.array(TONE[state]); t = lambda: c*g.uniform(.86, 1.1); x, X = wide-.10, wide-.30; z = high-.34; r = .125
    a, b = (-x, g.uniform(-.04, .04), -.08), (-X, 0, z); a2, b2 = (x, g.uniform(-.04, .04), -.08), (X, 0, z)
    if state == 'fallen':
        pole(m, a, b, r, W, col=t(), seed=seed); craft.member(m, (-X-.35, .05, z+.10), (x-.55, -.35, .22), .24, .22, W, 'beam0', seed=seed, col=t()); pole(m, (x-.15, -.9, .12), (x-.65, 1.0, .14), r, W, col=t(), seed=seed+1); m.solid((-x+.1, 0, 1.2), (.3, .3, 2.4)); return m
    pole(m, a, b, r, W, col=t(), seed=seed)
    if state == 'cracked': k = (X+.06, .10, 1.25); pole(m, a2, k, r, W, col=t(), seed=seed+1); pole(m, (k[0]-.05, k[1]-.08, k[2]-.10), b2, r*.95, W, col=t(), seed=seed+2); craft.bind(m, k, (0, 0, 1), r*1.05, 4, F); pole(m, (x-.45, .22, 0), (X-.05, .16, z), r*.7, W, col=(1.2, 1.15, 1.05), seed=9)
    else: pole(m, a2, b2, r, W, col=t(), seed=seed+1)
    drop = .06 if state == 'cracked' else 0.; craft.member(m, (-X-.36, 0, z+.11), (X+.36, .02, z+.11-drop), .25, .22, W, f'beam{seed % 2}', seed=seed, col=t())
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
            for r, y0, y1 in ((.175, .27, .295), (.145, .295, .345), (.055, .345, .385)): craft.pin(m, (s*.34, q*y0, .17), (s*.34, q*y1, .17), r, I, 'plate', sides=12, heads=(False, True), head=1.)
    craft.hoop if 0 else None; ironwork.ring(m, (L*.53, 0, z-.04), (1, 0, 0), .05, .014, I); ironwork.ring(m, (-L*.53, 0, z-.04), (-1, 0, 0), .05, .014, I)
    if fill: heap(m, (0, 0, z+h*.62), (L*.44, w*.42, .22), 16, seed, 'iwrock', dict(rock=(1., .95, .9), gold=(1.7, 1.30, .60)).get(fill, 1.), .20)
    m.solid((0, 0, .60), (L, w, .92)); return m


def stone(m, c, size, seed, mat='iwstone', col=1., jag=.12, flat=False):
    """A lump with eight broken corners, lying any way."""
    g = np.random.default_rng(seed); s = np.asarray(size, float)/2; V = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)*s*(1+g.uniform(-jag, jag, (8, 3))*2); a, b, e = g.uniform(0, 6.3), g.uniform(-.5, .5)*(not flat), g.uniform(-.5, .5)*(not flat)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Ry = np.array([[math.cos(e), 0, math.sin(e)], [0, 1, 0], [-math.sin(e), 0, math.cos(e)]]); V = V @ (Rz @ Rx @ Ry).T+c; u = g.uniform(0, 1, 2)
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)):
        P = V[list(f)]; L, H = math.dist(P[0], P[1])/BAY, math.dist(P[1], P[2])/BAY; m.quad(mat, *P, [(u[0], u[1]), (u[0]+L, u[1]), (u[0]+L, u[1]+H), (u[0], u[1]+H)], np.asarray(col)*g.uniform(.8, 1.12))
    return V


def heap(m, at, half, n, seed, mat='iwstone', col=1., big=.34, mats=None, core=True):
    """Fallen stuff: a mound under, the larger lumps at its foot. half: how far it reaches each way, how high it is."""
    g = np.random.default_rng(seed); at = np.asarray(at, float); a, b, h = half
    if core:
        A = np.linspace(0, math.tau, 13); R = [(1., 0), (.78, .34), (.45, .72), (.0, .92)]; k = lambda i, j: 1+.22*(np.random.default_rng([seed, i % 12, j]).random()*2-1); G = np.array([[at+[a*r*math.cos(t)*k(i, j), b*r*math.sin(t)*k(i, j), h*q*k(i, j+5)-.03*(j == 0)] for i, t in enumerate(A)] for j, (r, q) in enumerate(R)]); m.grid('iwearth', G, G[..., :2]/BAY, .75, True); m.hull(G.reshape(-1, 3))
    for i in range(n):
        t, r = g.uniform(0, math.tau), g.uniform(0, 1)**.55; s = big*g.uniform(.45, 1.15)*(.65+.5*r); M = mat if mats is None else mats[int(g.integers(len(mats)))]; z = h*max(0, 1-r**1.4)*.95
        stone(m, at+[a*r*math.cos(t), b*r*math.sin(t), z+s*.12], (s*1.3, s, s*.62) if M != 'iwbrick' else (.22, .11, .075), seed*97+i, M, col)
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
        craft.pin(m, (x, 0, z), (s*(w/2+.34), 0, z), .026, I, 'bar'); craft.member(m, (s*(w/2+.30), 0, z), (s*(w/2+.30), .30*s, z-.26*s), .03, .05, I, 'bar', arris=.004); craft.pin(m, (s*(w/2+.28), .30*s, z-.26*s), (s*(w/2+.62), .30*s, z-.26*s), .022, W, 'edge')
    hoist.drum(m, (-w/2+.09, 0, z), (w/2-.09, 0, z), .17, W, 'beam0', (F, 'rope'), 15, .021, cheek=.30, sides=12); [craft.member(m, (-w/2, y, .30), (w/2, y, .30), .12, .10, W, 'beam0', col=c) for y in (-.42, .42)]
    m.solid((0, 0, .65), (w+.2, 1.1, 1.3)); return m


def bent(high=5., seed=0, state='whole', w=.72):
    """One frame of a trestle, its cap at z = 0, its feet `high` below; two raking legs and their braces."""
    m = Mesh(); g = rnd(seed, 9); c = np.array(TONE[state]); T = lambda: c*g.uniform(.84, 1.1); k = .16; craft.member(m, (-w-.45, 0, -.13), (w+.45, 0, -.13), .28, .26, W, 'beam0', seed=seed, col=T())
    for s in (-1, 1): pole(m, (s*(w+high*k), 0, -high-.3), (s*w, 0, -.22), .15, W, col=T(), seed=seed+s); pole(m, (s*.22, 0, -high-.3), (s*.20, 0, -.22), .13, W, col=T(), seed=seed+s+4) if high > 3 else None; m.hull([(s*(w+high*k)+a, b, -high) for a in (-.15, .15) for b in (-.15, .15)]+[(s*w+a, b, 0) for a in (-.15, .15) for b in (-.15, .15)])
    n = max(1, round(high/2.6)); z = [-.35-(high-.5)*i/n for i in range(n+1)]; X = lambda z: w-z*k
    for i in range(n):
        if g.random() < .16: continue
        a, b = z[i], z[i+1]; q = 1 if i % 2 else -1; craft.member(m, (-q*X(a), -.16, a), (q*X(b), -.16, b), .16, .06, W, 'board1', seed=i, col=T()); craft.member(m, (q*X(a), .16, a), (-q*X(b), .16, b), .16, .06, W, 'board2', seed=i+3, col=T())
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
        r = g.uniform(.07, .20); x, z = g.normal(0, .10), g.uniform(.15, high); A = np.linspace(math.pi, math.tau, 8); R = [(0., .035), (.6, .042), (.95, .015), (1., -.005), (.7, -.03), (0, -.05)]
        G = np.array([[(x+r*q*math.cos(a)*(1+.1*math.sin(5*a+i)), r*q*math.sin(a)*.9, z+h*r*4-.25*r*q) for a in A] for q, h in R]); C = np.array([1.05, 1.05, 1.15, 1.2, 1.35, 1.2])[:, None, None]*np.array([.86, 1.0, .84])*np.ones((6, 8, 1)); m.grid('iwchalk', G, G[..., :2]/BAY*3, C, True, flip=False)
    return m
