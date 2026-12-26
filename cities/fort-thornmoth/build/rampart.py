"""The curtain walls and the walk along them: what the Legion squared, what the settlers toothed in, what the keepers finish in mud, reed and rope."""
import math
import numpy as np
from shapely.geometry import box
from kit import *
from masons import *
from fittings import *
from lite import climber

IN_GATE = -T-.5                                                           # the gatehouse's inner face, out from the wall's outer foot (gates.IN_)
IN, H = .62, 6.3                                                         # the battlement's inner face from the outer foot; its head over the yard
LOOK = climber.Look(cells=skins.LEAVES, leaf='leaf', stem='spar', flower=.05, size=1.24, full=.60, fine=False)


def _stem(m, look, P, r0, r1):
    """A creeper's stem in the bark of our own reed sheet: the shared one shows whatever lies at the sheet's foot, here a rope."""
    from mending import tube; P = np.asarray(P, float); tube(m, list(P), list(np.linspace(r0*1.15, r1, len(P))), 'reed', 'bark', 4, np.array([.80, .68, .54]))


climber._stem = _stem


def P_(side): a, u, n, y = SIDES[side]; return lambda s, d, z: np.array([*(a+u*s-n*d), z])          # d: metres in from the outer foot


def curtain(m, side, s0, s1, r, head='stone', holes=(), patches=(), ends=(0, 0), hurdles=(), lost=.07, back=True, top=None):
    """One length of wall: outer face leaning in, the walk behind a battlement. head: 'stone' merlons, or 'mud', the keepers' own parapet on a wall that lost its head."""
    a, u, n, y = SIDES[side]; P = P_(side); L = s1-s0; zt = Z+H if head == 'stone' else WALK; h = zt-FOOT; o = LEAN*h; f = Face(P(s0, 0, FOOT), P(s1, 0, FOOT), P(s0, o, zt), P(s1, o, zt)); tint = weather(Z, zt); hs = [np.asarray(q)-[s0, 0] for q in holes]; pt = [patch(f, s-s0, y_, w, t, r) for s, y_, w, t in patches]
    skin(m, f, hs+pt, tint, step=3.6, rows=(3.5, 4.6)); [fill(m, f, q, tint) for q in pt]
    if back:          # the court's side, plain, darker at its foot
        g = Face(P(s1, T, Z-.4), P(s0, T, Z-.4), P(s1, T, WALK), P(s0, T, WALK)); hb = [np.column_stack((L-q[::-1, 0], q[::-1, 1]+FOOT-Z+.4)) for q in hs]; hb = [np.roll(q, -(int(np.argmin(q[:, 1]+q[:, 0]*1e-3))), 0) for q in hb]; tb = weather(Z, None)
        for c, d in zip(cuts(L, 5), cuts(L, 5)[1:]): [panel(m, g, 'bond', hb, h0, h1, c, d, lambda V: tb(V)*.92) for h0, h1 in ((0, 1.6), (1.6, g.H))]
    for p, q in zip(cuts(L, 3.2)+s0, (cuts(L, 3.2)+s0)[1:]):
        k = .80+.10*r.random(); m.quad('ashlar', P(p, IN, WALK), P(q, IN, WALK), P(q, T+.12, WALK), P(p, T+.12, WALK), None, [[k*.8]*3, [k*.8]*3, [k*1.1]*3, [k*1.1]*3]); m.quad('ashlar', P(q, T+.12, WALK-.16), P(p, T+.12, WALK-.16), P(p, T+.12, WALK), P(q, T+.12, WALK), None, .8); m.quad('ashlar', P(q, T, WALK-.16), P(p, T, WALK-.16), P(p, T+.12, WALK-.16), P(q, T+.12, WALK-.16), None, .4)
        if back: [m.box('ashlar', P(p+(q-p)*(i+.5)/3, T-.01, WALK-.02), ((q-p)/3-.012, .24, .13+.03*((i+int(p)) % 2)), y, np.array([1., .97, .9])*r.uniform(.78, 1.02), .97, 'bew') for i in range(3)]          # a low kerb over the drop
        if head == 'stone': m.quad('bond', P(q, IN, WALK), P(p, IN, WALK), P(p, IN, zt), P(q, IN, zt), None, .8); m.quad('ashlar', P(p, o, zt), P(q, o, zt), P(q, IN, zt), P(p, IN, zt), None, .85)
    if head == 'stone':
        merlons(m, a, u, n, s0, s1, zt, r, y, off=o+(IN-o)/2, thick=IN-o-.02, lost=lost, gaps=hurdles)
        e = [f.at(x, h-.98+k*.17, d) for x in (0, L) for k, d in ((0, .0), (0, .11), (1, .11), (1, .0))]; m.quad('ashlar', e[1], e[5], e[6], e[2], None, .9); m.quad('ashlar', e[0], e[4], e[5], e[1], None, .5); m.quad('ashlar', e[2], e[6], e[7], e[3], None, .9)
    else:          # mud brick in lifts, its top worn into a saddle where men lean
        S_ = cuts(L, 1.7)+s0; K = [zt+r.uniform(.82, 1.12) for _ in S_]
        for i, (p, q) in enumerate(zip(S_, S_[1:])):
            sag = r.uniform(.05, .16); mid = (p+q)/2; zm = min(K[i], K[i+1])-sag
            for x0, x1, z0, z1 in ((p, mid, K[i], zm), (mid, q, zm, K[i+1])): mudded(m, [P(x0, o, zt), P(x1, o, zt), P(x1, o+.05, z1), P(x0, o+.05, z0)], x0/2, 1.); mudded(m, [P(x1, IN+.05, zt), P(x0, IN+.05, zt), P(x0, IN, z0), P(x1, IN, z1)], x0/2+.4, .85); m.quad('reed', P(x0, o+.05, z0), P(x1, o+.05, z1), P(x1, IN, z1), P(x0, IN, z0), [(x0/2, REED.v('cane', .9)), (x1/2, REED.v('cane', .9)), (x1/2, REED.v('cane', .55)), (x0/2, REED.v('cane', .55))], 1.1)
    for x, on, g in ((s0, ends[0], -1), (s1, ends[1], 1)):
        if on: q = [P(x, 0, FOOT), P(x, T, FOOT), P(x, T, WALK), P(x, IN, WALK), P(x, IN, zt+(.9 if head != 'stone' else 0)), P(x, o, zt+(.9 if head != 'stone' else 0))]; m.poly('rubble', q if g > 0 else q[::-1], None, .85)
    for s, w in hurdles:          # a gap in the battlement closed with reed
        canes(m, P(s-w/2, .30, 0)[:2], P(s+w/2, .30, 0)[:2], zt-.05, .95, .86, seed=int(s), ragged=.05, ties=(.3, .8)); [trunk(m, P(x, .38, zt-.5), P(x, .38, zt+1.0), .045, .04, .9, 5) for x in (s-w/2+.05, s+w/2-.05)]
    G = sorted([(q[:, 0].min()+s0, q[:, 0].max()+s0, q[:, 1].max()+FOOT) for q in hs]); c = [s0]+[v for p, q, _ in G for v in (p, q)]+[s1]
    for p, q in zip(c[::2], c[1::2]): m.solid(P((p+q)/2, T/2, (FOOT+WALK)/2), (q-p, T, WALK-FOOT), y)
    for p, q, t in G: m.solid(P((p+q)/2, T/2, (t+WALK)/2), (q-p, T, WALK-t), y)
    m.solid(P((s0+s1)/2, (o+IN)/2, WALK+.55), (L, IN-o, 1.1), y); return f


def fallen(m, side, s0, s1, r):
    """Where the wall came down: its head gone to a ragged saddle, and planks on rope over the gap."""
    a, u, n, y = SIDES[side]; P = P_(side); k = 8; S_ = np.linspace(s0, s1, k); D = np.array([0, 1.0, 1.7, 2.3, 2.5, 2.05, 1.2, 0])+np.r_[0, r.uniform(-.25, .25, k-2), 0]; Y = WALK-D; tint = weather(Z, None)
    for i in range(k-1):
        p, q, zp, zq = S_[i], S_[i+1], Y[i], Y[i+1]; oa, ob = LEAN*(zp-FOOT), LEAN*(zq-FOOT); v = np.array([P(p, 0, FOOT), P(q, 0, FOOT), P(q, ob, zq), P(p, oa, zp)]); m.quad('bond', *v, [(p/4, FOOT/4), (q/4, FOOT/4), (q/4, zq/4), (p/4, zp/4)], tint(v)); m.quad('bond', P(q, T, Z-.4), P(p, T, Z-.4), P(p, T, zp), P(q, T, zq), [(q/4, Z/4), (p/4, Z/4), (p/4, zp/4), (q/4, zq/4)], .8)
        mz = [(zp+zq)/2+r.uniform(.05, .35) for _ in range(2)]; c = P((p+q)/2, T*.5, max(zp, zq)*.5+min(zp, zq)*.5+.22); R = [P(p, oa, zp), P(q, ob, zq), P(q, T, zq), P(p, T, zp)]
        for j in range(4): m.tris('rubble', [R[j], R[(j+1) % 4], c], [(R[j][0]/3, R[j][1]/3), (R[(j+1) % 4][0]/3, R[(j+1) % 4][1]/3), (c[0]/3, c[1]/3)], .8+.2*(j % 2))
        m.solid(P((p+q)/2, T/2, (FOOT+min(zp, zq))/2), (q-p, T, min(zp, zq)-FOOT), y)
    c, d = P(s0-.45, 0, 0), P(s0-.45, 1, 0); boards(m, P(s0-.5, .66, 0), u, -n, s1-s0+1., 1.06, WALK+.12, .27, .07, .95, 41); m.solid(P((s0+s1)/2, 1.19, WALK+.05), (s1-s0+1., 1.06, .14), y)
    for s in (s0+.9, (s0+s1)/2, s1-.9): trunk(m, P(s, .52, WALK-.02), P(s, 1.86, WALK-.02), .06, .055, .8, 5)
    for s in (s0+1.45, s1-1.5): trunk(m, P(s, .95, WALK-2.6), P(s, .95, WALK), .09, .08, .8, 6, cap=False)          # props off the broken head
    for d in (.60, 1.78):
        A, B = P(s0-.4, d, WALK), P(s1+.4, d, WALK); [trunk(m, q-[0, 0, .3], q+[0, 0, 1.12], .055, .05, .9, 6) for q in (A, B)]; [bind(m, q+[0, 0, z], (0, 0, 1), .13, 4, .018) for q in (A, B) for z in (.98,)]; [craft.rope(m, craft.sag(A+[0, 0, z], B+[0, 0, z], .16, 6), .02, ROPE, sides=3, tail=False) for z in (.98, .5)]


def link(m, side, s0, s1, d0, d1, z=WALK, rails=(1,), post=True, seed=0, drop=0.):
    """The keepers' plank gallery carried past a gate: split boards on poles, a roped rail on its open side."""
    a, u, n, y = SIDES[side]; P = P_(side); boards(m, P(s0, d0, 0), u, -n, s1-s0, d1-d0, z, .28, .07, .92, seed); N = max(2, round((s1-s0)/2.6)+1)
    for s in np.linspace(s0+.25, s1-.25, N):
        trunk(m, P(s, d0-.25, z-.16), P(s, d1+.22, z-.16), .085, .08, .8)
        face = -IN_GATE if abs(s-20) < 4.4 else T          # the gatehouse stands further in than the wall
        if post and abs(s-20) > 1.7+.35: trunk(m, P(s, face-.06, z-.3-(d1-face)), P(s, d1-.03, z-.2), .065, .06, .75, 5, cap=False)
    if 1 in rails: rail(m, [P(s0+.05, d1-.06, z), P(s1-.05, d1-.06, z)], .95, 2.2)
    m.solid(P((s0+s1)/2, (d0+d1)/2, z-.06), (s1-s0, d1-d0, .14), y); m.solid(P((s0+s1)/2, d1-.03, z+.5), (s1-s0, .08, 1.), y)


def courtstair(m, r):
    """Up from the court to the walk, against the east wall: the Legion's flight, its cheek wall mended, a reed rail."""
    P = P_(1); st = steps(m, P(8.35, 2.46, 0)[:2], math.pi/2, 1.3, WALK, Z+.02, .30, r); top = 8.35; L = st; q = [P(top, 3.12, Z-.3), P(top+L, 3.12, Z-.3), P(top+L, 3.12, Z+.02), P(top, 3.12, WALK)]; m.quad('bond', *q[::-1], None, weather(Z, None)(np.array(q[::-1])))
    q = [P(top, 3.16, WALK-.20), P(top+L, 3.16, Z-.18), P(top+L, 3.16, Z+.06), P(top, 3.16, WALK+.04)]; m.quad('ashlar', *q[::-1], None, 1.12); m.quad('ashlar', q[3], q[2], P(top+L, 2.98, Z+.06), P(top, 2.98, WALK+.04), None, 1.15)          # a string of dressed stone along the flight
    boards(m, P(6.7, T, 0), SIDES[1][1], -SIDES[1][2], 1.75, 1.34, WALK, .27, .07, .95, 12); [trunk(m, P(s, 3.02, Z-.2), P(s, 3.02, WALK-.08), .10, .09, .85) for s in (6.85, 8.2)]; [trunk(m, P(s, T-.1, WALK-.16), P(s, 3.25, WALK-.16), .08, .07, .8) for s in (6.85, 8.2)]; m.quad('bond', P(top, T, Z-.3), P(top, 3.12, Z-.3), P(top, 3.12, WALK-.08), P(top, T, WALK-.08), None, .6)
    m.solid(P(7.6, 2.47, WALK-.06), (1.8, 1.34, .14), SIDES[1][3]); rail(m, [P(6.72, T+.1, WALK), P(6.72, 3.06, WALK), P(8.4, 3.06, WALK)], .95, 1.7); A, B = P(8.4, 3.06, WALK), P(8.35+L*.97, 3.06, Z+.25)
    for t in (.33, .66, 1.): q = A+(B-A)*t; trunk(m, q-[0, 0, .15], q+[0, 0, 1.], .05, .045, .85, 5)
    craft.rope(m, np.vstack([craft.sag(A+[0, 0, .93]+(B-A)*i/3, A+[0, 0, .93]+(B-A)*(i+1)/3, .05, 3)[(0 if i == 0 else 1):] for i in range(3)]), .024, ROPE, sides=3, tail=False)


def gatesteps(m):
    """From the walk up to the door of the room over the road."""
    P = P_(1); r = np.random.default_rng(4); steps(m, P(14.75, 1.24, 0)[:2], -math.pi/2, 1.12, Z+6.4, WALK, .27, r); q = [P(14.75, IN+.02, Z+6.4), P(15.6, IN+.02, Z+6.4), P(15.6, 1.84, Z+6.4), P(14.75, 1.84, Z+6.4)]; m.quad('ashlar', *q, None, .9)
    v = [P(15.6, 1.84, WALK-.2), P(13.1, 1.84, WALK-.2), P(13.1, 1.84, WALK), P(14.75, 1.84, Z+6.4), P(15.6, 1.84, Z+6.4)]; m.poly('ashlar', v, None, .8); m.solid(P(15.2, 1.24, Z+5.8), (.85, 1.2, 1.2), SIDES[1][3])


def kept(m, side, s, kind, seed=0):
    """What a watch hangs behind its battlement: a shield, spears, a coil and a pail, a mat to sit out of the wind on. All flat to the stone: the walk is narrow."""
    a, u, n, y = SIDES[side]; P = P_(side); d = IN+.12; g = np.random.default_rng(seed); peg = lambda s_, z: m.beam('metal', P(s_, IN-.02, z), P(s_, IN+.13, z+.03), .025, .025, .6)
    if kind == 'shield':
        for k, dz in enumerate((0, .02)):
            c = P(s+k*.82, IN+.07, WALK+.78+dz); R = .33; A = np.arange(14)*math.tau/14; ring = lambda r_, e: [c-np.append(n, 0)*e+np.append(u, 0)*r_*math.cos(t)*-1+np.array([0, 0, r_*math.sin(t)]) for t in A]; row = 'mat' if k else 'reed'
            O, I = ring(R, .02), ring(R*.86, .055); ok = np.cross(O[1]-O[0], O[2]-O[0])@np.append(-n, 0) > 0; f = 1 if ok else -1; uv = [(.4*math.cos(t), REED.v(row, .5+.45*math.sin(t))) for t in A]; m.poly('reed', I[::f], uv[::f], (.95, .85)[k])
            for i in range(14): j = (i+1) % 14; q = [O[i], O[j], I[j], I[i]]; m.quad('spar', *(q if ok else q[::-1]), [(i*.07, .02), (i*.07+.07, .02), (i*.07+.07, .04), (i*.07, .04)], .9)
            craft.pin(m, c-np.append(n, 0)*.05, c-np.append(n, 0)*.12, .075, IRON, 'worn', 9, (False, True)); peg(s+k*.82, WALK+1.05)
    if kind == 'spears':
        for k in range(4): b, t = P(s+k*.13, IN+.34, WALK), P(s+k*.15+.04, IN+.05, WALK+2.0+.06*(k % 2)); trunk(m, b, t, .017, .015, 1.05, 5, cap=False); e = (t-b)/np.linalg.norm(t-b); m.beam('metal', t-e*.03, t+e*.24, .055, .014, 1.5, taper=.2) if False else m.beam('metal', t-e*.03, t+e*.22, .042, .014, 1.5)
    if kind == 'coil':
        peg(s, WALK+.98); c = P(s, IN+.09, WALK+.80); A = np.linspace(0, math.tau*3, 25); craft.rope(m, [c+np.append(u, 0)*(.15+.006*i/4)*math.sin(t)+np.array([0, 0, .18*math.cos(t)])-np.append(n, 0)*.012*(i/8) for i, t in enumerate(A)], .016, ROPE, sides=3, tail=False); import wares; m.add(wares.pail(2), P(s+.55, IN+.20, WALK+.005))
    if kind == 'mat': q = [P(s, IN+.05, WALK+.92), P(s+1.15, IN+.05, WALK+.92), P(s+1.15, IN+.09, WALK+.10), P(s, IN+.09, WALK+.10)]; v0, v1 = REED.v('mat', .97), REED.v('mat', .03); f = np.cross(q[1]-q[0], q[3]-q[0])@np.append(-n, 0) > 0; uv = [(0, v1), (.58, v1), (.58, v0), (0, v0)]; m.quad('reed', *(q if f else q[::-1]), uv if f else uv[::-1], 1.); trunk(m, P(s-.1, IN+.06, WALK+.93), P(s+1.25, IN+.06, WALK+.93), .022, .02, .9, 5); m.box('ashlar', (*P(s+.3, IN+.26, 0)[:2], WALK), (.42, .30, .34), y+.06, .8, .92, 'b')


def spills(m, side, rows):
    a, u, n, y = SIDES[side]
    for s0, s1, d, seed in rows: h = Z+H-FOOT; g = Mesh(); climber.spill(g, Face(P_(side)(s0, 0, FOOT), P_(side)(s1, 0, FOOT), P_(side)(s0, LEAN*h-.26, Z+H), P_(side)(s1, LEAN*h-.26, Z+H)), .1, s1-s0-.1, LOOK, drop=d, back=0., holes=[], over=.05, seed=seed); m.add(outside(g, a, n))


def outside(g, a, n):
    """What of a creeper hangs outside the battlement: none of it comes through to the walk."""
    k = Mesh()
    for mat, (Q, UV, C, N) in g.merged().items():
        keep = (-(Q.reshape(-1, 3, 3)[..., :2]-np.asarray(a)[:2])@np.asarray(n)[:2]).max(1) < IN-.06; k.parts.setdefault(mat, []).append([v.reshape(len(keep), *v.shape[1:])[keep] if len(v) == len(keep) else v.reshape(len(keep), 3, -1)[keep] for v in (Q, UV, C, N)])
    return k


def build():
    r = np.random.default_rng(17); S_, E, N, W = Mesh(), Mesh(), Mesh(), Mesh(); K = Mesh()
    # South: by the broken tower the wall lost its head; the keepers finished it in mud brick.
    curtain(S_, 0, 4., 15., r, 'mud', patches=((9.6, 6.4, 6.2, 3.4),), ends=(0, 0)); curtain(S_, 0, 15., 36., r, patches=((27, 5.7, 3.2, 2.2), (33.3, 4.9, 1.6, 1.1)), ends=(1, 0), hurdles=((20.6, 1.5),)); [buttress(S_, *SIDES[0][:3], s, 5.6 if s < 15 else 6.3, SIDES[0][3], r) for s in (6.6, 15.4, 23., 30.6)]; skirt(S_, *SIDES[0][:3], 4.8, 35.2, r); spills(S_, 0, ((24., 29., 2.8, 8),))
    # East, to the city: gatehouse between, river door north of it.
    o = outline('round', 33., Z-FOOT, 1.7, 2.7, 5); curtain(E, 1, 4., 15.65, r, patches=((12.2, 6.2, 2.4, 1.7),)); f = curtain(E, 1, 24.35, 36., r, holes=[o], patches=((29.2, 5.1, 1.7, 1.3),), lost=0.); [buttress(E, *SIDES[1][:3], s, 6.3, SIDES[1][3], r) for s in (8.2, 26.6)]
    a, u, n, y = SIDES[1]; q = o-[24.35, 0]; A, B = f.at(q[:, 0], q[:, 1]), np.array([[*(a+u*s-n*T), FOOT+h] for s, h in o])
    for i in range(1, len(q)): j = (i+1) % len(q); E.quad('bond', A[i], A[j], B[j], B[i], None, .62)
    band(E, f, q, .42, .12, 'ashlar', (0, .14)); E.quad('ashlar', P_(1)(32.15, -.45, Z+.03), P_(1)(33.85, -.45, Z+.03), P_(1)(33.85, T+.2, Z+.03), P_(1)(32.15, T+.2, Z+.03), None, [.7, .7, .95, .95]); [skirt(E, a, u, n, p, q_, r) for p, q_ in ((4.8, 15.3), (24.7, 31.7), (34.3, 35.3))]; spills(E, 1, ((5., 9., 2.6, 5),))
    leaf(E, (*(a+u*32.17-n*(T-.12)), Z+.03), math.pi, .84, 2.62, 1.8, 1, 6); leaf(E, (*(a+u*33.83-n*(T-.12)), Z+.03), math.pi, .84, 2.62, 1.8, -1, 7)          # the river door stands open into the court
    # North, over the river's bend, and west, to the world's road.
    curtain(N, 2, 4., 24.5, r, patches=((13, 5.6, 3.2, 2.4), (20.4, 6.4, 2., 1.6)), ends=(0, 1), hurdles=((8.2, 1.4),)); fallen(N, 2, 24.5, 29., r); curtain(N, 2, 29., 36., r, ends=(1, 0), patches=((31.6, 6.6, 3.4, 2.2),), lost=.2); [buttress(N, *SIDES[2][:3], s, 6.3, SIDES[2][3], r) for s in (9.5, 16.8, 23.6)]; skirt(N, *SIDES[2][:3], 4.8, 35.2, r); spills(N, 2, ((18., 22.4, 2.2, 14),))
    curtain(W, 3, 4., 15.65, r, patches=((8.4, 5.6, 2.6, 2.),), lost=.2); curtain(W, 3, 24.35, 36., r, patches=((29.6, 5.8, 4.2, 3.),), hurdles=((27.2, 1.5),), lost=.3); [buttress(W, *SIDES[3][:3], s, 6.3, SIDES[3][3], r) for s in (12.4, 33.)]; skirt(W, *SIDES[3][:3], 4.8, 15.3, r); skirt(W, *SIDES[3][:3], 24.7, 35.2, r); spills(W, 3, ((25.2, 29., 2.6, 11), (9.6, 13.2, 3.0, 21)))
    link(K, 1, 12.6, 27.2, 2.66, 3.86, seed=3); link(K, 3, 14.4, 25.6, 2.40, 3.60, seed=4)
    for side, s in ((1, 12.6), (1, 25.8), (3, 14.4), (3, 24.2)): boards(K, P_(side)(s, T+.05, 0), SIDES[side][1], -SIDES[side][2], 1.4, .95 if side == 1 else .7, WALK+.0, .3, .07, .9, int(s)); K.solid(P_(side)(s+.7, T+.45, WALK-.06), (1.4, .95, .14), SIDES[side][3])
    [kept(K, *q) for q in ((2, 12.2, 'shield'), (2, 15.2, 'spears'), (2, 16.9, 'mat'), (2, 20.0, 'coil'), (2, 22.4, 'shield', 2), (0, 12.6, 'mat'), (0, 24.6, 'shield', 3), (0, 29.2, 'spears'), (3, 9.6, 'coil'), (3, 28.4, 'shield', 4), (1, 7.0, 'coil'))]
    courtstair(K, r); gatesteps(K); gallery(K, *SIDES[1][:3], 28.8, 35.2, 7.1-1.0)
    for s in (17.2, 30.4): trunk(K, P_(1)(s if s > 25 else 10.4, 1.95, WALK-.4), P_(1)(s if s > 25 else 10.4, 1.95, WALK+.1), .05, .05, .7, 5)
    return dict(WallS=S_, WallE=E, WallN=N, WallW=W, WalkWorks=K)
