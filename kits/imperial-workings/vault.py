"""Brick vaults on stone piers: the bay, its four sides, its floor. One bay is 4.2 m square and 4.2 m to the next floor.

Every maker gives a Mesh. A side stands along x at y = 0 with the bay to its south (-y), its face looking south; a bay's own pieces have
their middle at the bay's middle. Turn a side by quarters for the other three. `wear` runs from 0 (kept) to 1 (failing).
"""
import math
import numpy as np
from looks import BAY, B, F, I, W                                                  # noqa: F401
from lite import craft, cover, hollow, ironwork
from lite.mesh import Mesh, Face

H, HALF, SPRING, RISE = BAY, BAY/2, 2.1, 1.5                        # floor to floor; half a bay; where the arches start; how high they rise
PIER, RIB, FACE = .36, .30, .17                                     # half a pier; half an arch's width; how far a wall's face lies in from the bay's edge
IN_A, IN_B = HALF-PIER-.02, RISE-.26                                # the arch's own opening: half its span, its rise


def rnd(*k): return np.random.default_rng(abs(hash(k)) % 2**32 if not all(isinstance(q, int) for q in k) else list(map(abs, k)))
def arc(a, b, n=12, t0=0., t1=math.pi): t = np.linspace(t0, t1, n+1); return np.column_stack((a*np.cos(t), SPRING+b*np.sin(t)))


def block(m, c, size, mat='iwdress', arris=.025, yaw=0., col=1., skip='b', jag=0., seed=0):
    """A dressed stone standing on c, its upright edges and its top edge taken off."""
    w, d, h = size; a = min(arris, .3*min(size)); g = np.random.default_rng(abs(int(seed))); co, si = math.cos(yaw), math.sin(yaw); c = np.asarray(c, float)
    ring = lambda q, z: [(x+(g.uniform(-jag, jag) if jag else 0), y+(g.uniform(-jag, jag) if jag else 0), z) for x, y in ((-w/2+a+q, -d/2+q), (w/2-a-q, -d/2+q), (w/2-q, -d/2+a+q), (w/2-q, d/2-a-q), (w/2-a-q, d/2-q), (-w/2+a+q, d/2-q), (-w/2+q, d/2-a-q), (-w/2+q, -d/2+a+q))]
    R = [np.array(ring(0, 0)), np.array(ring(0, h-a)), np.array(ring(a, h))]; T = lambda P: np.column_stack((P[:, 0]*co-P[:, 1]*si, P[:, 0]*si+P[:, 1]*co, P[:, 2]))+c; u0 = g.uniform(0, 1)
    k = BAY; per = np.r_[0, np.cumsum([math.dist(R[0][i], R[0][(i+1) % 8]) for i in range(8)])]/k+u0
    for j in range(2):
        A, Z = T(R[j]), T(R[j+1])
        for i in range(8):
            n = (i+1) % 8
            m.quad(mat, A[i], A[n], Z[n], Z[i], [(per[i], A[i][2]/k), (per[i+1], A[n][2]/k), (per[i+1], Z[n][2]/k+.004*j), (per[i], Z[i][2]/k+.004*j)], np.asarray(col)*(1. if j == 0 else 1.12))
    if 't' not in skip: m.poly(mat, T(R[2]), None, np.asarray(col)*1.05)
    if 'b' not in skip: m.poly(mat, T(R[0])[::-1], None, col)
    return m


CLAY = np.array([1., .50, .36])


def brick(m, p, size=(.22, .105, .072), yaw=0., col=1.):
    """One loose brick: its own clay on every side, its arrises knocked off. The brick sheet is a wall and shows three courses on a thing this small."""
    c = np.asarray(col, float); c = float(c.mean()) if c.ndim else float(c); k = int(abs(p[0]*911+p[1]*577+p[2]*131)*10) % 997; return block(m, p, size, 'iwdress', .009, yaw, CLAY*min(1.25, c*1.05), '', .004, k)


def column(m, z0, z1, p, seed=0, wear=.3, col=1.):
    """A square post laid course by course: stones of unlike height, each a little out of line with the last."""
    g = np.random.default_rng(abs(int(seed))+300); z = z0; i = 0
    while z < z1-.02:
        h = g.uniform(.30, .50); h = z1-z if z1-z-h < .22 else h; c = col*g.uniform(.60, 1.14)*(np.array([1., .985, .95]) if g.random() < .7 else np.array([1.02, .94, .82])); c = c*(np.array([.84, .91, .70]) if z-z0 < .5 and g.random() < .6 else 1.); q = p+g.uniform(-.020, .014); o = g.uniform(-.008, .008, 2)
        if i % 2 or g.random() < .3: block(m, (*o, z), (q, q, h-.012), arris=.044, seed=int(g.integers(999)), skip='b', col=c, jag=.007)
        else:
            e = g.uniform(.36, .64)*q; x = -q/2+e/2
            for w, xx in ((e-.007, x), (q-e-.007, q/2-(q-e)/2)): block(m, (xx+o[0], o[1], z), (w-.006, q, h-.012), arris=.042, seed=int(g.integers(999)), skip='b', col=c*g.uniform(.84, 1.10), jag=.007)
        m.box('iwstone', (0, 0, z-.03), (p-.055, p-.055, .036), 0, .55, skip='tb') if i else None; z += h; i += 1
    return m


def pier(high=SPRING, foot=True, seed=0, wear=.3):
    """The stone post at a bay's corner, with its foot and the stone the arches start from."""
    m = Mesh(); p = 2*PIER
    if foot: block(m, (0, 0, 0), (p+.18, p+.18, .24), arris=.06, seed=seed); block(m, (0, 0, .24), (p+.08, p+.08, .12), arris=.05, seed=seed+1)
    z = .36 if foot else 0.
    column(m, z, high-.22, p, seed); block(m, (0, 0, high-.22), (p+.10, p+.10, .09), arris=.03, seed=seed+3, skip=''); block(m, (0, 0, high-.13), (p+.22, p+.22, .13), arris=.045, seed=seed+4, skip='')
    m.solid((0, 0, high/2), (p, p, high)); return m


def rib(seed=0, wear=.3, lost=0):
    """The arch between two piers, stone by stone. lost: this many of its stones have dropped out of its crown."""
    m = Mesh(); g = np.random.default_rng(seed+50); n = 13; t = np.linspace(0, math.pi, n+1); gone = set(range(n//2-lost//2, n//2-lost//2+lost))
    A = lambda q, a, b: (a*math.cos(q), SPRING+b*math.sin(q))
    for i in range(n):
        if i in gone: continue
        w = RIB+g.uniform(-.012, .012); d = g.uniform(-.012, .012)-(wear*g.uniform(.01, .05) if g.random() < wear*.4 else 0); c = g.uniform(.58, 1.14)*(np.array([1., .985, .94]) if g.random() < .7 else np.array([1.02, .93, .80])); e = .0055
        q0, q1 = t[i]+e, t[i+1]-e; I0, I1 = A(q0, IN_A-d, IN_B-d), A(q1, IN_A-d, IN_B-d); O0, O1 = A(q0, HALF+.02, RISE+.16), A(q1, HALF+.02, RISE+.16); L = math.dist(I0, I1); u = g.uniform(0, 1); v = g.uniform(0, 1); k = BAY; a = .042
        m.quad('iwdress', (I0[0], w-a, I0[1]), (I0[0], -w+a, I0[1]), (I1[0], -w+a, I1[1]), (I1[0], w-a, I1[1]), [(u, v), (u+2*w/k, v), (u+2*w/k, v+L/k), (u, v+L/k)], c)
        s = lambda P, q: (P[0]+a*math.cos(q), P[1]+a*math.sin(q))
        for y, f in ((-w, 1), (w, -1)):
            S0, S1 = s(I0, q0), s(I1, q1); Q = [(I0[0], y+a*f, I0[1]), (S0[0], y, S0[1]), (S1[0], y, S1[1]), (I1[0], y+a*f, I1[1])]; R = [(S0[0], y, S0[1]), (O0[0], y, O0[1]), (O1[0], y, O1[1]), (S1[0], y, S1[1])]
            for P, cc in ((Q, 1.12), (R, .96)):
                P = P if f > 0 else P[::-1]; uv = [(p[0]/k+u, p[2]/k+v) for p in P]; m.quad('iwdress', *P, uv, c*cc)
    for i in range(n):                                                   # the mortar behind the joints
        if i in gone: continue
        I0, I1, O0, O1 = A(t[i], IN_A+.022, IN_B+.022), A(t[i+1], IN_A+.022, IN_B+.022), A(t[i], HALF, RISE+.1), A(t[i+1], HALF, RISE+.1); w = RIB-.022
        m.quad('iwstone', (I0[0], w, I0[1]), (I0[0], -w, I0[1]), (I1[0], -w, I1[1]), (I1[0], w, I1[1]), None, .60); m.quad('iwstone', (I0[0], -w, I0[1]), (O0[0], -w, O0[1]), (O1[0], -w, O1[1]), (I1[0], -w, I1[1]), None, .60); m.quad('iwstone', (I1[0], w, I1[1]), (O1[0], w, O1[1]), (O0[0], w, O0[1]), (I0[0], w, I0[1]), None, .60)
    if gone:                                                            # the raw ends beside the gap
        for i, s in ((min(gone), 1), (max(gone)+1, -1)):
            P = [(*A(t[i], a, b), ) for a, b in ((IN_A, IN_B), (HALF, RISE+.16))]; q = [(P[0][0], -RIB, P[0][1]), (P[1][0], -RIB, P[1][1]), (P[1][0], RIB, P[1][1]), (P[0][0], RIB, P[0][1])]; m.quad('iwstone', *(q if s < 0 else q[::-1]), None, .6)
    for q0, q1 in ((0, .9), (.9, math.pi-.9), (math.pi-.9, math.pi)):
        if gone and q0 == .9: continue
        m.hull([(*(lambda p: (p[0], y, p[1]))(A(q, a, b)),) for q in (q0, q1) for a, b in ((IN_A, IN_B), (HALF, RISE+.3)) for y in (-RIB, RIB)])
    return m


def toothed(cx, cz, rx, rz, seed=0, n=40, bond=.115, course=.082):
    """The outline of a hole in brickwork, along its beds and joints: brick comes away a brick at a time."""
    q = np.array([(cx+rx*math.cos(t)*(1+.10*math.sin(3*t+seed)+.06*math.sin(7*t+2*seed)), cz+rz*math.sin(t)*(1+.08*math.sin(5*t+seed)+.05*math.sin(9*t+seed))) for t in np.linspace(0, math.tau, n, endpoint=False)]); q = np.column_stack((np.round(q[:, 0]/bond)*bond, np.round(q[:, 1]/course)*course)); h = [tuple(q[0])]
    for i, b in enumerate([*q[1:], q[0]]):
        a = h[-1]; b = tuple(b)
        if a == b: continue
        if a[0] != b[0] and a[1] != b[1]: h.append((b[0], a[1]) if i % 2 else (a[0], b[1]))
        h.append(b)
    return np.array(h[:-1] if h[0] == h[-1] else h)


def lip(m, h, y, deep, mat='iwbrick', col=.62, seed=0):
    """The broken thickness round a hole h (x, z) in a wall whose face is y: every face looks into the hole. Loose bricks stand out of it."""
    c = h.mean(0); g = np.random.default_rng(abs(int(seed))+70)
    for a, b in zip(h, np.roll(h, -1, axis=0)):
        L = math.dist(a, b)
        if L < 1e-4: continue
        Q = np.array([(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y+deep, b[1]), (a[0], y+deep, a[1])]); U_ = [(0, 0), (L/BAY, 0), (L/BAY, deep/BAY), (0, deep/BAY)]; n = np.cross(Q[1]-Q[0], Q[2]-Q[0]); mid = (np.asarray(a)+b)/2; f = n @ [c[0]-mid[0], 0, c[1]-mid[1]] < 0; m.quad(mat, *(Q[::-1] if f else Q), U_[::-1] if f else U_, col*g.uniform(.8, 1.15))
        if g.random() < .62: d = (c-mid)/max(np.linalg.norm(c-mid), 1e-6)*g.uniform(.0, .07); brick(m, (mid[0]+d[0], y+g.uniform(.05, max(.06, deep-.06)), mid[1]+d[1]-.035), (.22 if g.random() < .5 else .12, .105, .07), g.uniform(-.4, .4), g.uniform(.65, 1.1))


def hole(seed, r, at=(0, 0), n=15, rag=.35):
    """A ragged ring, for a place where brick has come away."""
    g = np.random.default_rng(abs(seed)+9); t = np.linspace(0, math.tau, n, endpoint=False); q = r*(1+g.uniform(-rag, rag, n)); return np.column_stack((at[0]+q*np.cos(t), at[1]+q*np.sin(t)))


def cap(seed=0, wear=.3, broken=0.):
    """The groined brick vault over one bay. broken: the radius of the hole that earth and roots have come through."""
    m = Mesh(); X = np.linspace(0, 1, 8)**.85*HALF; A = np.linspace(-1, 1, 15); T = np.sin(A*math.pi/2); y_of = lambda x, t: x*t; Z = lambda y: SPRING+RISE*np.sqrt(np.clip(1-(y/HALF)**2, 0, 1)); g = np.random.default_rng(seed); at = g.uniform(-.45, .45, 2)
    F_ = lambda y: np.interp(y, *(lambda s: (s, np.r_[0, np.cumsum(np.hypot(np.diff(s), np.diff(Z(s))))]))(np.linspace(-HALF, HALF, 161)))
    for i in range(4):
        x = X[1 if broken else 0:, None]*np.ones(15); y = x*T; P = np.stack((x, y, Z(y)), -1); U = np.stack((x/BAY, F_(y)/BAY), -1); damp = 1-.30*np.clip((SPRING+.7-P[..., 2])/.7, 0, 1)-.12*(np.abs(T) > .97)
        c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][i]; P = np.stack((P[..., 0]*c-P[..., 1]*s, P[..., 0]*s+P[..., 1]*c, P[..., 2]), -1)
        if broken:
            d = np.hypot(P[..., 0]-at[0], P[..., 1]-at[1]); h = broken*(1+.28*np.sin(5*np.arctan2(P[..., 1]-at[1], P[..., 0]-at[0])+seed)); keep = d > h; r, k = d.shape
            for a in range(r-1):
                for b in range(k-1):
                    q = [(a, b), (a+1, b), (a+1, b+1), (a, b+1)]
                    if sum(keep[v] for v in q) >= 3: m.quad('iwbrick', *[P[v] for v in q[::-1]], [U[v] for v in q[::-1]], np.array([damp[v] for v in q[::-1]]))
        else: m.grid('iwbrick', P, U, damp, True)
    if broken:
        cx, cy = at; top = SPRING+RISE
        f = lambda Q: hollow.ball(Q, (cx, cy, top-.15), (broken*1.62, broken*1.62, 1.15)); hollow.skin(m, 'iwearth', f, (cx-2.2, cy-2.2, top-.40), (cx+2.2, cy+2.2, top+1.4), .17, .34, .7, seed, tris=1300, col=(.42, .38, .32))
        for i in range(46):                                             # the vault's own thickness, brick by brick round the rent
            a = math.tau*i/46+g.uniform(-.03, .03); r_ = broken*(1+.28*math.sin(5*a+seed))*g.uniform(1.02, 1.16); x_, y_ = cx+r_*math.cos(a), cy+r_*math.sin(a); k_ = max(abs(x_), abs(y_)); t_ = min(abs(x_), abs(y_))
            if k_ < HALF: m.box('iwbrick', (x_, y_, float(Z(min(t_, HALF)))+g.uniform(-.05, .05)), (.105, .22, .20), a+g.uniform(-.25, .25), g.uniform(.6, 1.05), skip='')
    for i in range(4):
        q = i*math.pi/2; R = lambda x, y, z: (x*math.cos(q)-y*math.sin(q), x*math.sin(q)+y*math.cos(q), z)
        m.hull([R(x, y, z) for x in (-HALF, HALF) for y, z in ((-HALF, SPRING), (-HALF, H), (-HALF+.25, SPRING+.75), (-HALF+.25, H))]) if i % 2 == 0 else None
    m.solid((0, 0, SPRING+RISE+.25), (BAY, BAY, .3)); return m


def face(kind='wall', seed=0, wear=.3):
    """A bay's side, shut: stone foot, brick, a string of stone at the springing, brick in the head of the arch. kinds: wall, plain, niche, window, break, door, drain, portal, bricked."""
    m = Mesh(); g = np.random.default_rng(seed+11); y = -FACE; hw = HALF
    if kind == 'plain':                                                 # no vault over it: brick from the foot to the next floor
        m.poly('iwbrick', [(-hw, y, .52), (hw, y, .52), (hw, y, H), (-hw, y, H)], [(0, .52/BAY), (1, .52/BAY), (1, 1), (0, 1)], .92); block(m, (0, y+.02, 0), (BAY, .20, .52), arris=.03, seed=seed, col=.8); m.solid((0, .02, H/2), (BAY, .30, H)); return m
    E = [(x, z) for x, z in arc(HALF, RISE, 12)]; k = BAY; soil = .74+.1*g.random()
    def flat(mat, pts, holes=(), yy=y, col=1.):
        P = np.array([(x, yy, z) for x, z in pts]); m.poly(mat, P, [(x/k+.5, z/k) for x, z in [*pts, *[q for h in holes for q in h]]], col, [np.array([(x, yy, z) for x, z in h]) for h in holes])
    def rim(ring, deep, mat='iwstone', col=.7, shut=False):
        n = len(ring); R = np.asarray(ring); s = np.sum(R[:, 0]*np.roll(R[:, 1], -1)-np.roll(R[:, 0], -1)*R[:, 1]) > 0; R = R if s else R[::-1]
        for i in range(n):
            a, b = R[i], R[(i+1) % n]; L = math.dist(a, b); m.quad(mat, (a[0], y, a[1]), (b[0], y, b[1]), (b[0], y+deep, b[1]), (a[0], y+deep, a[1]), [(0, 0), (L/k, 0), (L/k, deep/k), (0, deep/k)], col)
    lost = []; cut = None
    if kind == 'niche': cut = [(-.55, .75), (.55, .75), *[(.55*math.cos(t), 1.45+.42*math.sin(t)) for t in np.linspace(0, math.pi, 8)]]
    if kind == 'window': cut = [(-.24, 2.30), (.24, 2.30), *[(.24*math.cos(t), 2.92+.20*math.sin(t)) for t in np.linspace(0, math.pi, 6)]]
    if kind == 'break': cut = toothed(round(g.uniform(-.3, .3), 2), 1.36, .86, .66, seed).tolist()
    way = dict(door=(.62, 1.55, .62), drain=(.55, .42, .40), portal=(1.42, 2.32, .0), bricked=(1.2, 1.5, .9)).get(kind)             # half width, straight height, rise of the head
    foot, mid = .52, SPRING-.10
    if way:
        w, s, r = way; head = [(w*math.cos(t), s+r*math.sin(t)) for t in np.linspace(0, math.pi, 9)] if r else [(w, s), (-w, s)]; o = [(w, 0), *head, (-w, 0)]
        out = [(-hw, 0), *o[::-1], (hw, 0), *E]; flat('iwbrick', out, (), y, 1.); a = .20
        if kind != 'portal':                                            # its stone frame, block by block
            ring = [(w, 0), (w, s*.36), (w, s*.70), *head, (-w, s*.70), (-w, s*.36), (-w, 0)]; cen = (0, s)
            for i in range(len(ring)-1):
                p, q = ring[i], ring[i+1]; b = a*(1.22 if i % 2 else .92); far = lambda v: (v[0]+b*(1 if v[0] > 0 else -1), v[1]) if v[1] < s else (v[0]+b*v[0]/max(w, .1), v[1]+b*(v[1]-s)/max(r, .1)+(b if abs(v[0]) < .02 else 0)*0)
                P, Q = far(p), far(q); yy = y-.07-g.uniform(0, .015); c = g.uniform(.82, 1.08); uv = lambda *v: [(t[0]/k+i*.13, t[1]/k) for t in v]
                m.quad('iwdress', (p[0], yy, p[1]), (P[0], yy, P[1]), (Q[0], yy, Q[1]), (q[0], yy, q[1]), uv(p, P, Q, q), c)
                m.quad('iwdress', (P[0], yy, P[1]), (P[0], y+.01, P[1]), (Q[0], y+.01, Q[1]), (Q[0], yy, Q[1]), None, .8); m.quad('iwdress', (q[0], yy, q[1]), (q[0], .20, q[1]), (p[0], .20, p[1]), (p[0], yy, p[1]), [(0, 0), (.12, 0), (.12, .1), (0, .1)], .72)
                if i in (0, len(ring)-2): pass
            for i in range(len(ring)-1): pass
    else: flat('iwbrick', [(-hw, foot), (hw, foot), *E], [cut] if cut is not None else ())
    if kind == 'portal': rim(o, .40, 'iwbrick', .62)
    if cut is not None and kind != 'break':
        rim(cut, .34 if kind == 'niche' else .30)
        if kind == 'niche': P = [(x, z) for x, z in cut]; flat('iwbrick', P, (), y+.34, .55); m.box('iwdress', (0, y+.12, .66), (1.34, .44, .09), 0, .98)
        else:
            flat('iwglass', cut, (), y+.30, 1.); [m.beam('iwmetal', (x, y+.13, 2.28), (x, y+.13, 3.10), .025, .025, uvrow=(I.v('bar', 0), I.v('bar', 1))) for x in (-.12, 0, .12)]; m.box('iwdress', (0, y-.02, 2.19), (.70, .16, .11), 0, 1.)
    if kind == 'break':
        lip(m, np.array(cut), y, .36, seed=seed); c = np.mean(cut, 0); V = lambda Q: hollow.ball(Q, (c[0], y+.30, c[1]), (1.30, 1.25, 1.05)); hollow.skin(m, 'iwearth', V, (c[0]-1.7, y+.34, c[1]-1.3), (c[0]+1.7, y+1.9, c[1]+1.4), .16, .30, .7, seed, tris=900, col=(.60, .54, .46), open_='')
        for i in range(20): r_ = abs(g.normal(0, .42)); brick(m, (c[0]+g.normal(0, .5), y-.16-r_, max(0., .22-.32*r_)*g.random()), (.22, .105, .07), g.uniform(0, 3), g.uniform(.7, 1.1))
        for i in range(9): s_ = g.uniform(.12, .30); m.box('iwdress', (c[0]+g.uniform(-.6, .6), y+.45+g.uniform(0, .5), c[1]-.72+g.uniform(0, .25)), (s_*1.4, s_, s_*.8), g.uniform(0, 3), g.uniform(.5, .8), skip='')
    for x0, x1 in ([(-hw, hw)] if not way else [(-hw, -way[0]-(.2 if kind != 'portal' else 0)), (way[0]+(.2 if kind != 'portal' else 0), hw)]):              # the foot stands out, the string above it too
        if x1-x0 > .06: L = x1-x0; block(m, ((x0+x1)/2, y+.02, 0), (L, .20, foot), arris=.03, seed=seed, col=soil)
    if kind != 'portal':
        for x0, x1 in ([(-hw, hw)] if not way or way[1]+way[2] < mid-.1 else [(-hw, -way[0]-.05), (way[0]+.05, hw)]): block(m, ((x0+x1)/2, y+.03, mid), (x1-x0, .22, .11), arris=.025, seed=seed+2, skip='')
    if not way: m.solid((0, .02, H/2), (BAY, .30, H))
    else: w = way[0]; [m.solid((s*(w+hw)/2, .02, H/2), (hw-w, .30, H)) for s in (-1, 1)]; z = way[1]+way[2]*.8; m.solid((0, .02, (z+H)/2), (2*w, .30, H-z))
    return m


def bricked(seed=0, broken=True):
    """New brick that shuts an old way, in the opening of `face('bricked')`; broken: something came through it from the far side."""
    m = Mesh(); w, s, r = 1.2, 1.5, .9; O = [(w, 0), *[(w*math.cos(t), s+r*math.sin(t)) for t in np.linspace(0, math.pi, 10)], (-w, 0)]; k = BAY*.93; y = -.02; g = np.random.default_rng(seed); T_ = np.linspace(0, math.tau, 40, endpoint=False); q_ = np.array([(.04+1.00*math.cos(t)*(1+.05*math.sin(3*t+seed)+.03*math.sin(8*t)), 1.13+1.04*math.sin(t)*(1+.04*math.sin(5*t+seed))) for t in T_]); q_ = np.column_stack((np.round(q_[:, 0]/.115)*.115, np.round(q_[:, 1]/.082)*.082)); h = [q_[0]]; [h.extend([(b[0], a[1]), b] if i % 2 else [(a[0], b[1]), b]) if a[0] != b[0] and a[1] != b[1] else h.append(b) if (a != b).any() else None for i, (a, b) in enumerate(zip(q_, q_[1:]))]; h = np.array([p for i, p in enumerate(map(tuple, h)) if p != tuple(h[i-1])]); fresh = (1.18, 1.02, .92)
    for yy, f in ((y, 1), (y+.38, -1)):
        P = np.array([(x, yy, z) for x, z in O]); q = np.array([(x, yy, z) for x, z in h]); m.poly('iwbrick', P if f > 0 else P[::-1], [(x/k+.3, z/k) for x, z in [*(O if f > 0 else O[::-1]), *(h if broken else [])]], fresh, [q] if broken else ())
    if broken:
        n = len(h)
        lip(m, h, y, .38, 'iwbrick', .72, seed)
        for i in range(0): a, b = h[i], h[(i+1) % n]; m.quad('iwbrick', (b[0], y, b[1]), (a[0], y, a[1]), (a[0], y+.38, a[1]), (b[0], y+.38, b[1]), [(0, 0), (math.dist(a, b)/BAY, 0), (math.dist(a, b)/BAY, .09), (0, .09)], .62)
        A_ = np.linspace(0, math.tau, 19); D_ = np.array([[(1.35*q*(1+.15*math.sin(3*a+1)+.1*math.sin(7*a))*math.cos(a), -.55+.95*q*(1+.15*math.sin(3*a+1))*math.sin(a), h_) for a in A_] for q, h_ in ((1., -.004), (.7, .05), (.35, .13), (0, .17))]); m.grid('iwearth', D_, D_[..., :2]/BAY*2, (1.5, 1.15, .95), True)      # mortar and brick dust
        for i in range(84):
            r = abs(g.normal(0, .55)); p = np.array([g.normal(.1, .62), -.22-r, max(0, .20-.22*r)*g.random()*2 if i < 44 else 0]); cut_ = g.random(); from drift import stone; brick(m, p, (.22 if cut_ < .45 else g.uniform(.08, .16), .105, .072), g.uniform(0, 3), g.uniform(.55, 1.2)*np.array(fresh)) if cut_ < .72 else stone(m, p+[0, 0, .03], g.uniform(.05, .15, 3), i+seed*90, 'iwbrick' if i % 3 else 'iwdress', g.uniform(.6, 1.2), .25)
        for i in range(9): p = np.array([g.normal(.1, .4), .55+abs(g.normal(0, .3)), 0]); brick(m, p, (.22, .105, .072), g.uniform(0, 3), g.uniform(.7, 1.1))
        m.solid((0, .1, .18), (2.4, .25, .36)); [m.solid((q*.98, .1, 1.1), (.44, .25, 2.2)) for q in (-1, 1)]
    else: m.solid((0, .1, 1.2), (2.4, .25, 2.4))
    return m


def floor(seed=0, wear=.3, sunk=0.):
    """The flags of a bay. sunk: how deep its middle has settled."""
    m = Mesh(); n = 8; q = np.linspace(-HALF, HALF, n+1); X, Y = np.meshgrid(q, q); r = np.cos(X/HALF*math.pi/2)*np.cos(Y/HALF*math.pi/2); g = np.random.default_rng(seed); Z = -sunk*r+wear*.03*r*g.uniform(-1, 1, X.shape)
    m.grid('iwflag', np.stack((X, Y, Z), -1), np.stack((X, Y), -1)/BAY, .92-.25*np.clip(-Z/.12, 0, 1), True); m.solid((0, 0, -.15-sunk*.5), (BAY, BAY, .3)); return m


def gutter(long=BAY, wide=.42, seed=0):
    """A drain in a floor, along x: two rows of worn kerb and black silt between."""
    m = Mesh(); g = rnd(seed, 15); m.quad('iwearth', (-long/2, -wide/2, .012), (long/2, -wide/2, .012), (long/2, wide/2, .012), (-long/2, wide/2, .012), None, (.16, .19, .14))
    for s in (-1, 1):
        x = -long/2
        while x < long/2-.05: L = min(g.uniform(.4, .8), long/2-x); block(m, (x+L/2, s*(wide/2+.07)+g.uniform(-.012, .012), -.06), (L-.012, .15, .11+g.uniform(-.015, .012)), arris=.03, seed=int(g.integers(99)), col=g.uniform(.8, 1.)); x += L
    return m


def edge(seed=0, rail=True, gap=None, wear=.3, w=BAY):
    """Where a floor ends at a drop: a kerb of stone on the arch below, brick under it down to the arch's back, and an iron rail. The drop lies to the south."""
    m = Mesh(); g = np.random.default_rng(seed); x = -w/2; k = BAY
    while x < w/2-.05: L = min(g.uniform(.6, 1.05), w/2-x); L = w/2-x if w/2-x-L < .3 else L; block(m, (x+L/2, -RIB+.20, -.16), (L-.012, .48, .24+g.uniform(-.008, .008)), arris=.03, seed=int(g.integers(999)), col=g.uniform(.86, 1.06), skip=''); x += L
    E = [(q[0], q[1]-H) for q in arc(HALF, RISE+.1, 12)]; P = [(w/2, -.16), (-w/2, -.16), *[e for e in E[::-1]]]
    if w == BAY: m.poly('iwbrick', np.array([(a, -RIB+.02, b) for a, b in P]), [(a/k+.5, b/k) for a, b in P], .8); m.solid((0, -RIB+.2, -.2), (w, .5, .4))
    if rail:
        y = -RIB+.12; r = lambda a, b, d=.035: m.beam('iwmetal', a, b, d, d, uvrow=(I.v('bar', 0), I.v('bar', 1)), ends=True); S = [(-w/2, w/2)] if gap is None else [(-w/2, gap[0]), (gap[1], w/2)]
        for a, b in S:
            if b-a < .2: continue
            n = max(1, round((b-a)/.19)); lean = wear*g.uniform(-.06, .06); top = lambda t: (a+(b-a)*t, y+lean*math.sin(t*3), 1.08+wear*.03*math.sin(5*t+seed))
            for i in range(4): r(top(i/4), top((i+1)/4), .045); r((a+(b-a)*i/4, y, .22), (a+(b-a)*(i+1)/4, y, .22), .03)
            for i in range(n+1):
                if g.random() < wear*.12 and 0 < i < n: continue
                t = i/n; big = i in (0, n) or i % 7 == 0; p = top(t); r((p[0], y, .06), p, .045 if big else .020)
            m.solid(((a+b)/2, y, .55), (b-a, .10, 1.1))
    return m


def grille(seed=0, state='shut', wear=.4):
    """The front of a cell: bars from the floor to the arch with a gate in them. state: shut, open, torn (bars bent out and a gap to climb through), bare (no gate: the leaf is hung as a door of its own)."""
    m = Mesh(); g = np.random.default_rng(seed); v = lambda r: (I.v(r, 0), I.v(r, 1)); bar = lambda a, b, w=.026, t=None: m.beam('iwmetal', a, b, w, t or w, uvrow=v('bar')); top = lambda x: SPRING+IN_B*math.sqrt(max(0, 1-(x/IN_A)**2)); hw = IN_A; G = (.10, 1.06); hg = 2.02
    n = round(2*hw/.135)
    for i in range(n+1):
        x = -hw+2*hw*i/n
        if G[0]+.02 < x < G[1]-.02: bar((x, 0, hg+.03), (x, 0, top(x))); continue
        if state == 'torn' and -1.0 < x < -.35:
            s = 1 if x > -.68 else -1; P = [(x, 0, 0), (x+s*.05, -.02, .5), (x+s*.20, -.10, 1.05), (x+s*.07, -.03, 1.6), (x, 0, top(x))]; [bar(a, b) for a, b in zip(P, P[1:])]; continue
        bar((x, 0, 0), (x, 0, top(x)))
    for z in (.10, 1.08, hg, 2.62):
        w = hw*math.sqrt(max(0, 1-((max(z, SPRING)-SPRING)/IN_B)**2)); S = [(-w, w)] if z >= hg else [(-w, G[0]), (G[1], w)]
        for a, b in S:
            if state == 'torn' and z == 1.08 and a < -.3: continue
            m.beam('iwmetal', (a, 0, z), (b, 0, z), .016, .06, uvrow=v('strap'))
    for x in G: bar((x, 0, 0), (x, 0, hg), .05)
    if state != 'bare': gate = leaf_bars(G[1]-G[0]-.06, hg-.10); m.add(gate, (G[0]+.03, 0, .04), dict(shut=0., open=-1.9, torn=-.5)[state])
    if state == 'torn': m.solid((-1.45, 0, 1.1), (.55, .08, 2.2)); m.solid((-.1, 0, 1.1), (.4, .08, 2.2))
    else: m.solid(((-hw+G[0])/2, 0, 1.4), (hw+G[0], .08, 2.8))
    m.solid(((G[1]+hw)/2, 0, 1.4), (hw-G[1], .08, 2.8)); m.solid((.58, 0, 2.6), (.96, .08, 1.1))
    if state == 'shut': m.solid((.58, 0, 1.), (.96, .08, 2.))
    return m


def leaf_bars(w=.90, h=1.92):
    """A barred gate, hung at x = 0."""
    m = Mesh(); v = lambda r: (I.v(r, 0), I.v(r, 1)); f = lambda a, b, t=.04: m.beam('iwmetal', a, b, t, t, uvrow=v('bar'), ends=True)
    for z in (0, h*.5, h): f((0, 0, z), (w, 0, z), .05 if z else .06)
    for i in range(7): f((w*i/6, 0, 0), (w*i/6, 0, h), .05 if i in (0, 6) else .024)
    m.box('iwmetal', (w-.10, 0, h*.5-.13), (.17, .07, .26), 0, 1., uv=[(0, 1-.0), (.3, 1.), (.3, .8), (0, .8)])
    for z in (h*.14, h*.86): craft.pin(m, (-.03, 0, z-.06), (-.03, 0, z+.06), .024, I, 'bar')
    return m


def leaf_wood(w=1.18, h=2.08, head=.60, straps=3, seed=0, thick=.075):
    """A door of three thicknesses of oak bound with iron, hung at x = 0, its round head cut to the arch. It looks both ways."""
    m = Mesh(); s = h-head; n = 5; r = w/2; top = lambda x: s+head*math.sqrt(max(0, 1-((x-r)/r)**2))
    for i in range(n):
        a, b = w*i/n+.004, w*(i+1)/n-.004; xs = np.linspace(a, b, 4); T = [(x, top(x)) for x in xs[::-1]]; O = [(a, 0), (b, 0), *T]; c = .82+.2*((i*7+seed) % 5)/5; q = W.rows; S = W
        for y, f in ((-thick/2, 1), (thick/2, -1)): P = np.array([(x, y, z) for x, z in O]); uv = [(z/2+i*.21, S.v('board1' if i % 2 else 'board0', (x-a)/(b-a))) for x, z in O]; m.poly('iwwood', P if f > 0 else P[::-1], uv if f > 0 else uv[::-1], c)
        for (x0, z0), (x1, z1) in zip(O, O[1:]+O[:1]): m.quad('iwwood', (x1, -thick/2, z1), (x0, -thick/2, z0), (x0, thick/2, z0), (x1, thick/2, z1), [(z1/2, S.v('edge', 0)), (z0/2, S.v('edge', 0)), (z0/2, S.v('edge', 1)), (z1/2, S.v('edge', 1))], .7)
    for y, f in ((-thick/2, -1), (thick/2, 1)):
        for j in range(straps): z = .28+(s-.38)*j/max(1, straps-1); ironwork.strap(m, (.0, y, z), (w*.94, y, z), (0, f, 0), .10, .075, I, thick=.010, rivets=(I, 'worn', .012, .22), sides=6)
        ironwork.ring(m, (w*.86, y, s*.58), (0, f, 0), .075, .016, I)
    return m


def steps(down=H/2, run=BAY-.60, w=2.6, seed=0, side=True, wear=.4):
    """A stone stair that goes down to the south from the bay's north edge; its foot is a landing at the bay's south edge."""
    m = Mesh(); n = round(down/.21); r = down/n; t = run/n; g = np.random.default_rng(seed); y = HALF
    for i in range(n):
        z = -r*(i+1); worn = wear*.02; X = np.linspace(-w/2, w/2, 5); dip = worn*np.cos(X/w*math.pi); c = g.uniform(.86, 1.05); y1 = y-t
        P = np.array([[(x, yy-.02*(yy == y1), z+(0 if False else -d)) for x, d in zip(X, dip)] for yy in (y1, y)]); m.grid('iwdress', P, np.stack((P[..., 0], P[..., 1]), -1)/BAY+[i*.21, 0], c*1.02, False)
        zt = z+r; Q = np.array([[(x, y, z-.02) for x in X], [(x, y-.018, zt-d-(0 if i else 0)) for x, d in zip(X, dip if i else dip*0)]]); m.grid('iwdress', Q, np.stack((Q[..., 0], Q[..., 2]), -1)/BAY+[i*.21, 0], c*.82, False); y = y1
    m.quad('iwflag', (-HALF, -HALF, -down), (HALF, -HALF, -down), (HALF, y, -down), (-HALF, y, -down), None, .9); m.solid((0, (y-HALF)/2, -down-.15), (BAY, y+HALF, .3))
    m.hull([(x, yy, z) for x in (-w/2, w/2) for yy, z in ((HALF, -.02), (HALF, -down-.3), (y, -down-.02), (y, -down-.3))])
    if side:
        for s in (-1, 1):
            x = s*w/2; P = [(HALF, -down), (HALF, .0), (HALF, .34), (y+.1, -down+.60), (y-.12, -down+.60), (y-.12, -down)]; a, b = x+s*.02, x+s*.30
            for xx, f in ((a, -s), (b, s)): R = np.array([(xx, p, q) for p, q in P]); R = R if (f > 0) != True else R[::-1]; m.poly('iwbrick', R if f < 0 else R, [(q[1]/BAY, q[2]/BAY) for q in R], .85)
            for (p0, q0), (p1, q1) in ((P[2], P[3]), (P[3], P[4])): craft.member(m, ((a+b)/2, p0, q0+.04), ((a+b)/2, p1, q1+.04), .36, .10, STONE_BAR, 'one', 'one', arris=.02)
            m.quad('iwbrick', (min(a, b), P[4][0], -down), (max(a, b), P[4][0], -down), (max(a, b), P[4][0], P[4][1]), (min(a, b), P[4][0], P[4][1]), None, .8); m.hull([(xx, p, q) for xx in (a, b) for p, q in P])
    return m


STONE_BAR = craft.Stock('iwdress', {'one': (.30, .39)}, BAY, 'stone')


def shaft(high=BAY-SPRING):
    """A pier's upper length, from where the lower arches start to the floor above it."""
    m = Mesh(); p = 2*PIER; column(m, 0., high, p, 5); m.solid((0, 0, high/2), (p, p, high)); return m


def basin(deep=2., flush=False, seed=0):
    """The side of a cistern under a floor's edge, facing the water to the south: brick with a slimed line, down to its bed."""
    m = Mesh(); y = -FACE if flush else -RIB+.02; z = 0. if flush else -.40
    for a, b, c in ((-deep, -.55, np.array((.42, .50, .36))), (-.55, z, np.array((.62, .68, .52)))): m.poly('iwbrick', [(-HALF, y, a), (HALF, y, a), (HALF, y, b), (-HALF, y, b)], [(0, a/BAY), (1, a/BAY), (1, b/BAY), (0, b/BAY)], c)
    m.solid((0, y+.15, -deep/2), (BAY, .3, deep)); return m


def bed(deep=2., seed=0):
    """The floor of a cistern's bay, silted."""
    m = Mesh(); m.quad('iwearth', (-HALF, -HALF, -deep), (HALF, -HALF, -deep), (HALF, HALF, -deep), (-HALF, HALF, -deep), None, (.62, .72, .55)); m.solid((0, 0, -deep-.15), (BAY, BAY, .3)); return m
