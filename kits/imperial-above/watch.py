"""What a road-watch is made of: the great iron cage in ribs and hoops under a dome, the floor it stands on with its grate, the ring pit below with its benches and pens, and what stands by the road.

    m = cage(r=5.2, wall=3.1, top=8.6, gate=-math.pi/2)        # any radius; its zero is the middle of the floor
    m = ringpit(...)                                           # the shell of the room under it, its pens named by angle"""
import math
import numpy as np
import tower as T
from looks import BAY, B, F, I, W, WH, WV, R                                      # noqa: F401
from lite import craft, cover, drape, hearth, joinery, works
from lite.mesh import Mesh
from vault import block, rnd
from stone import brace, rod, voussoir
from stone import WARM, weathered
from drift import stone
P = T.polar; TAU = math.tau; OFF = lambda a, b: abs((a-b+math.pi) % TAU-math.pi)
RUST = np.array([1., .86, .74])


def strap(m, path, w=.085, t=.022, out=None, col=1.):
    """A flat bar bent along a path, its broad face looking `out` at each point (a function of the point, or one way)."""
    Q = np.asarray(path, float); v = (I.v('strap', 0), I.v('strap', 1)); L = 0.
    for i in range(len(Q)-1):
        a, b = Q[i], Q[i+1]; d = np.linalg.norm(b-a); o = np.asarray(out((a+b)/2) if callable(out) else out, float); u = (b-a)/d; s = np.cross(u, o); s /= np.linalg.norm(s); n = np.cross(s, u); u0, u1 = L/1., (L+d)/1.; L += d; e = u*.006
        for f in (1, -1): A = [a-e-s*w/2+n*t/2*f, b+e-s*w/2+n*t/2*f, b+e+s*w/2+n*t/2*f, a-e+s*w/2+n*t/2*f]; T.facing(m, 'iwmetal', A, n*f, [(u0, v[0]), (u1, v[0]), (u1, v[1]), (u0, v[1])], col)
        for f in (1, -1): A = [a-e+s*w/2*f-n*t/2, b+e+s*w/2*f-n*t/2, b+e+s*w/2*f+n*t/2, a-e+s*w/2*f+n*t/2]; T.facing(m, 'iwmetal', A, s*f, [(u0, v[0]), (u1, v[0]), (u1, v[0]+.02), (u0, v[0]+.02)], np.asarray(col)*.8)


def profile(wall, top, r, n=9):
    """The cage's outline: (radius, height) straight up, then round to the crown."""
    V = np.linspace(0, math.pi/2, n+1)[1:]; return [(r, 0.), (r, wall*.5), (r, wall), *[(r*math.cos(v)**.86+.42*(1-math.cos(v)), wall+(top-wall)*math.sin(v)**1.05) for v in V]]


def cage(r=5.2, wall=3.1, top=8.6, ribs=16, gate=-math.pi/2, seed=0, between=3, bent=(1.15,), lamp=True):
    """ribs: how many great ribs; between: the thin bars from one to the next. bent: angles where a bar or two was pushed out. The gate is a leaf of its own (cagegate)."""
    m = Mesh(); g = rnd(seed, 201); pr = np.array(profile(wall, top, r)); radial = lambda q: np.array([q[0], q[1], .001+max(0, q[2]-wall)*1.15*math.hypot(q[0], q[1])/r]); ro = lambda z: float(np.interp(z, pr[:, 1], pr[:, 0])); half = .62/r
    for i in range(ribs):
        a = gate+TAU*(i+.5)/ribs; c = g.uniform(.82, 1.08)*(RUST if g.random() < .5 else 1.); q = [P(a, x, z) for x, z in pr]; strap(m, q, .21, .085, radial, c); strap(m, [P(a, x+.075, z) for x, z in pr], .085, .07, radial, c*.9)        # a rib is a flat bar with a fillet down its back
        block(m, P(a, r, -.06), (.42, .42, .20), yaw=a, seed=i, arris=.05, skip='b'); craft.turned(m, P(a, r+.02, .13), (0, 0, 1), [(0, .13), (.05, .14), (.12, .10), (.20, .095), (.23, .115), (.27, .09)], I, 'plate', 8, c)
        for (xa, za), (xb, zb) in zip(pr, pr[1:]):                          # a rivet every hand and a half up each rib
            nr = max(1, round(math.hypot(xb-xa, zb-za)/.42)); [craft.turned(m, P(a, xa+(xb-xa)*(j+.5)/nr+.088, za+(zb-za)*(j+.5)/nr), P(a, 1, 0), [(0, .026), (.014, .019), (.020, .004)], I, 'worn', 5) for j in range(nr)]
        for z in (1.1, 2.1, wall): rod(m, P(a, r-.06, z), P(a, r+.10, z), .030, I, 'worn', sides=6)
        bx = P(a, r, wall/2); m.solid(bx, (.16, .18, wall), a)
    bars = ribs*(between+1)
    for i in range(bars):
        if i % (between+1) == (between+1)//2 and ribs % 1 == 0 and abs(((i/bars*ribs-.5) % 1)) < 1e-6: continue
        a = gate+TAU*i/bars; near_gate = OFF(a, gate) < half+.02; k = (i % 2 == 0); hi = pr[-4][1] if k else pr[4][1]
        if abs(((i/(between+1)-.5) % 1)) < 1e-6: continue
        push = next((.42*math.exp(-(OFF(a, b)*r/.34)**2) for b in bent if OFF(a, b)*r < .8), 0.); Z = [*np.linspace(2.25 if near_gate else .05, wall, 3 if near_gate or not push else 7), *[z for z in pr[3:, 1] if z <= hi]]
        m_ = [P(a, ro(z)+push*math.exp(-((z-1.5)/.55)**2), z) for z in Z]; craft.bent(m, m_, .030, .030, I, 'bar', col=g.uniform(.72, 1.05)) if push else [m.beam('iwmetal', p, q, .040, .040, uvrow=(I.v('bar', 0), I.v('bar', 1)), col=g.uniform(.72, 1.)) for p, q in zip(m_, m_[1:])]
        if not k: craft.turned(m, m_[-1], craft.unit(m_[-1]-m_[-2]), [(0, .018), (.03, .045), (.07, .02), (.16, .004)], I, 'worn', 5)                       # a short bar ends in a spear
    n = ribs*3
    for z, w in ((.10, .15), (1.1, .12), (2.25, .15), (wall, .22), (pr[4][1], .14), (pr[6][1], .12), (pr[8][1], .11)):
        x = ro(z)+.035; A = [gate+TAU*j/n for j in range(n+1)]
        if z < 2.2: A = [a for a in A if OFF(a, gate) > half]; A = [gate+half, *A, gate+TAU-half] if z > 1 else [gate+half, *A, gate+TAU-half]
        A = sorted(set(A)); strap(m, [P(a, x, z) for a in A], w, .045, lambda q: np.array([q[0], q[1], 0.]), g.uniform(.85, 1.05)*RUST)
    c = pr[-1]; craft.turned(m, (0, 0, top-.16), (0, 0, 1), [(0, .30), (.06, .52), (.16, .56), (.22, .46), (.28, .22), (.46, .13), (.60, .20), (.72, .24), (.86, .17), (1.02, .06), (1.35, .012)], I, 'plate', 12, RUST)            # the boss all ribs run into
    if lamp: craft.chain(m, craft.sag((0, 0, top-.16), (0, 0, top-2.3), 0, 8), I, 'bar', .15, .021)
    for s in (-1, 1): a = gate+s*half; strap(m, [P(a, r, .0), P(a, r, 2.25)], .10, .05, radial); [craft.turned(m, P(a, r+.07, z-.06), (0, 0, 1), [(0, .035), (.12, .035)], I, 'worn', 7) for z in (.42, 1.78)] if s < 0 else None
    for i in range(20):
        a = gate+TAU*(i+.5)/20
        if OFF(a, gate) > half+.14: m.solid(P(a, r, wall/2), (.12, TAU*r/20+.05, wall), a)
    return m


def cagegate(w=1.22, h=2.15, seed=0):
    """The leaf of a barred gate, hung at its left edge: flat bars, a lock plate, two long hinges, spikes at its head."""
    m = Mesh(); v = (I.v('strap', 0), I.v('strap', 1)); n = 7
    for x in (.035, w-.035): m.beam('iwmetal', (x, 0, .03), (x, 0, h), .07, .035, uvrow=v, up=(0, 1, 0), ends=True)
    for z in (.10, .62, 1.16, h-.10): m.beam('iwmetal', (0, 0, z), (w, 0, z), .06 if z != 1.16 else .12, .03, uvrow=v, up=(0, 1, 0), ends=True)
    for i in range(1, n): x = w*i/n; m.beam('iwmetal', (x, 0, .05), (x, 0, h), .028, .028, uvrow=(I.v('bar', 0), I.v('bar', 1))); craft.turned(m, (x, 0, h), (0, 0, 1), [(0, .016), (.02, .03), (.05, .014), (.11, .003)], I, 'worn', 5)
    for f in (-1, 1): block(m, (w-.14, f*.03, .98), (.24, .03, .34), 'iwmetal', arris=.008, skip='', col=.8)
    ironring(m, (w-.14, -.06, 1.10), (0, 1, 0), .045, .008); m.solid((w/2, 0, h/2), (w, .07, h)); return m


def deckring(r0=1.55, r1=5.75, seed=0, well=None, grate=True):
    """A plank floor laid round a grate, in bays from beam to beam; its top is z = 0. well: (angle, half width in radians, inner radius, outer radius) left open for a stair. The grate is flat bars crossed, in an iron kerb, one bar bent."""
    m = Mesh(); g = rnd(seed, 211); n = 12; A = np.linspace(0, TAU, n+1)+.13
    for i, a in enumerate(A[:-1]): craft.member(m, P(a, r0-.05, -.20), P(a, r1, -.20), .22, .26, W, f'beam{i % 2}', seed=i, col=.66)
    import shapely as sh; from lite import cover
    floor = sh.Point(0, 0).buffer(r1, 24).difference(sh.Point(0, 0).buffer(r0+.06, 20))          # boards laid one way right across, cut to the kerb and to the stair
    if well: rm = (well[2]+well[3])/2; d_, t_ = P(well[0], 1, 0), P(well[0]+math.pi/2, 1, 0); w_ = [(d_*q+t_*s*well[1]*rm)[:2] for s, q in ((-1, well[2]), (1, well[2]), (1, well[3]), (-1, well[3]))]          # the stair in it is straight, and so is its opening; floor = floor.difference(sh.Polygon(w_).buffer(.02, join_style='mitre'))
    cover.boards_over(m, floor, (1, 0), 0., W, w=.27, thick=.06, col=.84, seed=seed)
    for i in range(24):
        a0, a1 = TAU*i/24+.13, TAU*(i+1)/24+.13
        if not well or OFF((a0+a1)/2, well[0]) > well[1]+.06: m.hull([P(a, q, z) for a in (a0, a1) for q in (r0-.1, r1) for z in (-.3, 0)])
        else: [m.hull([P(a, q, z) for a in (a0, a1) for q in s for z in (-.3, 0)]) for s in ((r0-.1, well[2]), (well[3], r1)) if s[1]-s[0] > .1]
    N = 30; strap(m, [P(TAU*i/N, r0+.02, -.02) for i in range(N+1)], .16, .05, lambda q: np.array([q[0], q[1], 0]), RUST)
    if grate:
        for k in range(-6, 7):
            x = k*r0/6.6; y = math.sqrt(max(r0*r0-x*x, 0)); v = (I.v('strap', 0), I.v('strap', 1)); b = .10 if k == 3 else 0.
            for turn in (0, 1):
                f = (lambda s, z: (x, s, z)) if turn == 0 else (lambda s, z: (s, x, z)); z = -.03-.03*turn; pts = [f(-y, z), f(0, z-b), f(y, z)]; [m.beam('iwmetal', p, q, .045, .03, uvrow=v, col=g.uniform(.75, 1.1)) for p, q in zip(pts, pts[1:])]
        m.solid((0, 0, -.06), (2*r0*.92, 2*r0*.92, .1))
    return m


def drumfoot(r=6.1, high=2.4, seed=0, slits=5, arches=True):
    """The low drum the cage stands on: battered stone, a brick band, a moulded rim, and round its foot blind arches where the beasts were brought in, bricked up since. Its zero is the ground."""
    m = Mesh(); g = rnd(seed, 221); n = 60; T.ringwall(m, r+.22, -1.6, .25, 'iwstone', False, n=n, r1=r+.10); T.ringwall(m, r+.06, .25, high-.34, 'iwstone', False, n=n, r1=r); N = 26; from stone import faced_round; faced_round(m, r+.06, 1, seed+5, taper=r/(r+.06), top=high, tol=.05, skip=((high-.98, high-.72),))
    for z, out, hh in ((-.25, .24, .52), (high-.36, .10, .17), (high-.19, .24, .19)):
        k = N if z < 0 else N+6
        for i in range(k): a = TAU*i/k+g.uniform(-.01, .01); rr = r+out; block(m, P(a, rr-.24, z), (TAU*rr/k*g.uniform(.94, .99), .5, hh), yaw=a+math.pi/2, seed=int(g.integers(999)), skip='b' if z < 0 else '', arris=.05, jag=.014, col=g.uniform(.78, 1.1)*WARM)
    from stone import stepped
    for j in range(slits if arches else 0):                                 # a stepped buttress halfway between two arches, and a slit on either hand of it
        a = TAU*(j+1.)/slits; m.add(stepped(min(4.1, high-.75), .92, j), P(a, r+.02, 0), a+math.pi/2)
        for q in (-1, 1): b = a+q*1.28/r; d = P(b, 1, 0); T.facing(m, 'iwearth', [P(b+s_*.085/r, r+.072, z_) for s_, z_ in ((-1, .95), (1, .95), (1, 1.72), (-1, 1.72))], d, None, .05); [block(m, P(b+s_*.17/r, r+.03, .84+.25*k_), (.20+.05*(k_ % 2), .30, .245), yaw=b+math.pi/2, arris=.03, jag=.006, seed=k_+j, skip='', col=g.uniform(.74, 1.)*WARM) for s_ in (-1, 1) for k_ in range(4)]; block(m, P(b, r+.03, 1.72), (.58, .32, .17), yaw=b+math.pi/2, arris=.03, seed=j, skip='', col=.92*WARM); block(m, P(b, r+.04, .76), (.56, .34, .13), yaw=b+math.pi/2, arris=.03, seed=j+3, skip='', col=.9*WARM)
    nb = 34
    for i in range(nb): a = TAU*(i+.5)/nb; block(m, P(a, r-.02, high-.60), (.30, .78, .24), yaw=a+math.pi/2, seed=i % 7, skip='', arris=.045, jag=.006, col=g.uniform(.78, 1.0)*WARM) or block(m, P(a, r-.00, high-.80), (.27, .52, .20), yaw=a+math.pi/2, seed=i % 5, skip='', arris=.05, jag=.006, col=g.uniform(.70, .92)*WARM)          # teeth under the rim
    T.ringwall(m, r+.085, high-.96, high-.74, 'iwbrick', False, n=n, r1=r+.085); A_ = np.linspace(0, TAU, n+1); [m.grid('iwbrick', (lambda G_: G_[:, ::-1] if up_ else G_[:, ::-1])(np.array([[P(x_, q_, zz_) for x_ in A_] for q_ in (r-.02, r+.085)])), np.array([[(x_*r/BAY, q_) for x_ in A_] for q_ in (0, .03)]), .8, False, back=not up_) for zz_, up_ in ((high-.74, 1), (high-.96, 0))]
    for i in range(0):
        a, z = g.uniform(0, TAU), g.uniform(.3, high-.85); w, h = g.uniform(.35, .85), g.uniform(.22, .38)
        if all(OFF(a, TAU*(j+.5)/slits)*r > .95+w/2 for j in range(slits) if arches): block(m, P(a, r-.08+g.uniform(0, .05), z), (w, .30, h), yaw=a+math.pi/2, seed=i, skip='', jag=.02, arris=.045, col=g.uniform(.52, .80)*np.array([1., .94, .84]))
    for j in range(slits if arches else 0):
        a = TAU*(j+.5)/slits; d = P(a, 1, 0); t = np.array([-d[1], d[0], 0]); w = .68; s = .95; Q = lambda x, o, z: d*(math.sqrt(max((r+.02)**2-x*x, 0))+o)+t*x+[0, 0, z]; V = np.linspace(0, math.pi, 10); C = [(-w, .2), (w, .2), *[(w*math.cos(v), s+w*.9*math.sin(v)) for v in V]]
        T.facing(m, 'iwbrick', [Q(x, .03, z) for x, z in C], d, [(x/BAY, z/BAY) for x, z in C], .34)          # bricked up since, behind the grille
        for x in np.linspace(-w+.14, w-.14, 6): zt = s+w*.9*math.sqrt(max(0, 1-(x/w)**2)); m.beam('iwmetal', Q(x, .07, .2), Q(x, .07, zt), .040, .040, uvrow=(I.v('bar', 0), I.v('bar', 1)))
        for z in (.30, .78, 1.24): m.beam('iwmetal', Q(-w, .085, z), Q(w, .085, z), .060, .022, uvrow=(I.v('strap', 0), I.v('strap', 1)), up=(0, 0, 1))
        for z in (.30, .78, 1.24):                                         # its straps are riveted at each bar, and it has a lock
            for x in np.linspace(-w+.14, w-.14, 6): craft.turned(m, Q(x, .10, z), d, [(0, .024), (.014, .018), (.020, .004)], I, 'worn', 6)
            z == .78 and block(m, Q(.12, .09, z-.11), (.24, .05, .22), 'iwdress', yaw=a+math.pi/2, arris=.01, seed=1, skip='', col=np.array([.30, .22, .18]))
        for v0, v1 in zip(np.linspace(0, math.pi, 20), np.linspace(0, math.pi, 20)[1:]):          # an inner order of brick
            Rk = lambda v, q, o_: Q((w-.02-q)*math.cos(v), o_, s+((w*.9)-.02-q)*math.sin(v)); cb = np.array([1.7, .78, .54])*g.uniform(.62, .95); mid = (v0+v1)/2; T.facing(m, 'iwdress', [Rk(v0+.012, 0, .085), Rk(v0+.012, .13, .085), Rk(v1-.012, .13, .085), Rk(v1-.012, 0, .085)], d, None, cb); T.facing(m, 'iwdress', [Rk(v0+.012, .13, .085), Rk(v1-.012, .13, .085), Rk(v1-.012, .13, .0), Rk(v0+.012, .13, .0)], -(t*math.cos(mid)+np.array([0, 0, math.sin(mid)])), None, cb*.6)
        from drift import stone as lump_; [lump_(m, Q(g.uniform(-w, w), .16+g.uniform(0, .5), .03+g.uniform(0, .12)), (g.uniform(.16, .40), g.uniform(.16, .30), g.uniform(.12, .24)), seed*30+j*9+k_, 'iwstone', .8) for k_ in range(9)]
        block(m, Q(0, .02, .10), (2*w+.5, .40, .16), yaw=a+math.pi/2, arris=.04, seed=j+3, skip='b', jag=.01, col=.9*WARM)
        for v0, v1 in zip(V, V[1:]): c = g.uniform(.78, 1.1)*WARM; R_ = lambda v, q, o: Q((w+q)*math.cos(v), o, s+(w*.9+q)*math.sin(v)); e = .01; A_ = [R_(v0+e, 0, .11), R_(v0+e, .26, .11), R_(v1-e, .26, .11), R_(v1-e, 0, .11)]; mid = (v0+v1)/2; up = t*math.cos(mid)+np.array([0, 0, math.sin(mid)]); T.facing(m, 'iwdress', A_, d, None, c); T.facing(m, 'iwdress', [A_[1], A_[2], R_(v1-e, .26, -.02), R_(v0+e, .26, -.02)], up, None, c*.85); T.facing(m, 'iwdress', [A_[0], A_[3], R_(v1-e, 0, .0), R_(v0+e, 0, .0)], -up, None, c*.65)
        for q in (-1, 1): [block(m, Q(q*(w+.12), -.05, .18+.26*k), (.26 if k % 2 else .34, .26, .25), yaw=a+math.pi/2, seed=k, arris=.03, skip='b') for k in range(3)]
    A = np.linspace(0, TAU, n+1); G = np.array([[P(a, q, high) for a in A] for q in (r-1.2, r+.22)]); m.grid('iwflag', G[:, ::-1], G[:, ::-1][..., :2]/BAY, .9, False)
    for i in range(18): a = TAU*(i+.5)/18; m.solid(P(a, r-.35, high/2-.5), (1.1, TAU*r/18+.1, high+1.), a)
    return weathered(m)


def pengate(w=1.9, h=2.3, state='shut', seed=0):
    """The iron gate of a beast pen in its frame, across y = 0, seen from -y: shut, open (pushed up into its slot by two thirds) or burst (its bars bent out toward you and torn from the foot rail)."""
    m = Mesh(); g = rnd(seed, 231); v = (I.v('strap', 0), I.v('strap', 1)); up = h*.66 if state == 'open' else 0.; n = max(5, round(w/.24))
    for x in (-w/2-.05, w/2+.05): m.beam('iwmetal', (x, .0, 0), (x, .0, h+.1), .11, .09, uvrow=v, up=(0, 1, 0), ends=True); [rod(m, (x, -.07, z), (x, .07, z), .022, I, 'worn', sides=6) for z in (.3, h*.5, h-.1)]
    m.beam('iwmetal', (-w/2-.1, 0, h+.06), (w/2+.1, 0, h+.06), .12, .10, uvrow=v, up=(0, 1, 0), ends=True)
    for z in (.10, h*.36, h*.68, h-.08):
        if state == 'burst' and z < h*.6: continue
        m.beam('iwmetal', (-w/2, .018, z+up), (w/2, .018, z+up), .075, .024, uvrow=v, up=(0, 1, 0), ends=True)
    for i in range(1, n):
        x = -w/2+w*i/n; c = g.uniform(.75, 1.05)
        if state != 'burst': craft.turned(m, (x, 0, .02+up), (0, 0, 1), [(0, .006), (.07, .019), (h-.04, .019), (h, .010)], I, 'bar', 6, c); continue
        k = math.exp(-((i-n/2)/(n*.30))**2); s = math.copysign(1, x+1e-3); craft.bent(m, [(x, 0, h-.05), (x, -.02, h*.72), (x+s*.16*k, -.34*k, h*.48), (x+s*.34*k, -.75*k, h*.26), (x+s*.40*k, -.95*k-g.uniform(0, .15), h*.10+.5*k*g.random())], .038, .038, I, 'bar', col=c)
    if state == 'burst': craft.bent(m, [(-w/2, 0, .10), (-w*.2, -.30, .13), (w*.10, -.62, .30), (w*.16, -.90, .22)], .075, .024, I, 'strap', up=(0, 1, 0)); m.solid((-w*.42, 0, h/2), (.3, .12, h)); m.solid((w*.42, 0, h/2), (.3, .12, h))
    else: m.solid((0, 0, h/2+up), (w, .1, h))
    return m


def bench(a0, a1, r=5.0, tiers=2, rise=.44, deep=.62, seed=0):
    """Stone benches round a pit from angle a0 to a1, each seat a run of single slabs worn hollow by those who sat, rising outward. r: the face of the lowest."""
    m = Mesh(); g = rnd(seed, 241)
    for k in range(tiers):
        q, z = r+k*deep, (k+1)*rise; n = max(2, round((a1-a0)*q/1.15)); A = np.linspace(a0, a1, n+1); T.ringwall(m, q+.06, 0 if k == 0 else k*rise-.02, z-.10, 'iwstone', True, a0, a1, n=44, col=.86)
        for a, b in zip(A, A[1:]):
            e = .006/q; S_ = np.linspace(a+e, b-e, 5); c = g.uniform(1.0, 1.28)*WARM; w_ = g.uniform(.008, .020); dz = g.uniform(-.008, .008); G = np.array([[P(s, rr, z+dz-w_*math.sin((j/4)*math.pi)*(1. if i == 1 else .5 if i == 0 else 0.)) for j, s in enumerate(S_)] for i, rr in enumerate((q+.015, q+.26, q+deep+.05))]); m.grid('iwdress', G[:, ::-1], G[:, ::-1][..., :2]/BAY+g.uniform(0, 1, 2), c, True)
            lip = np.array([[P(s, rr, zz) for s in S_] for rr, zz in ((q-.01, z+dz-.11), (q-.012, z+dz-.03), (q+.015, z+dz-.005))]); m.grid('iwdress', lip[:, ::-1], np.stack((np.broadcast_to(S_*q/BAY, (3, 5)), np.broadcast_to([[0], [.02], [.03]], (3, 5))), -1)[:, ::-1]+g.uniform(0, 1), c*.9, True); u = np.array([[P(s, rr, z+dz-.11) for s in S_] for rr in (q-.01, q+.10)]); m.grid('iwdress', u, u[..., :2]/BAY, c*.5, False)
        for a, f in ((a0, -1), (a1, 1)): d = np.array([-math.sin(a), math.cos(a), 0])*f; T.facing(m, 'iwstone', [P(a, q, 0), P(a, q+deep+.05, 0), P(a, q+deep+.05, z-.02), P(a, q, z-.02)], d, None, .8); [block(m, P(a, q+.18+.34*j_, z-rise+.0)+d*.03, (.33, .16, rise-.002), yaw=a, arris=.03, jag=.006, seed=j_+k*3+(f > 0), skip='b', col=g.uniform(.76, 1.)*WARM) for j_ in range(2)]
        h = max(2, round((a1-a0)*q/.45)); AA = np.linspace(a0-.12/q, a1+.12/q, h+1); [m.hull([P(a, rr, zz) for a in (p, s) for rr in (q, q+deep+.07) for zz in (0, z)]) for p, s in zip(AA, AA[1:])]
    for k in range(2, int((a1-a0)*r/1.15), 3): a = a0+(a1-a0)*k/max(2, round((a1-a0)*r/1.15)); greatring(m, P(a, r+.02, rise-.17), -P(a, 1, 0), R=.11, bar=.021)
    return m


def ringpit(r=7.0, high=4.05, pens=((math.pi*.5, 1.9, 2.3), (math.pi*.02, 1.9, 2.3), (math.pi*.98, 1.9, 2.3), (math.pi*.26, 2.5, 3.15)), stair=-math.pi/2, sand=4.9, seed=0, scorched=3, lit=()):
    """The room of the pit: a ring of stone with brick over it, arches for the pens and for the stair, sand in the middle with a worn kerb, flags round it. pens: (angle, width, height); scorched: the one that burnt."""
    m = Mesh(); g = rnd(seed, 251); ho = [(a, w/2+.06, 0., h+.05) for a, w, h in pens]+[(stair, .78, 0., 2.3)]; T.ringwall(m, r, 1.75, high, 'iwbrick', True, holes=[h for h in ho if h[3] > 1.75]+[(a_, .36, 1.98, 2.78) for a_ in lit], n=52, rows=3); T.ringwall(m, r-.10, 0, 1.75, 'iwstone', True, holes=[(a, w, z, min(h, 1.76)) for a, w, z, h in ho], n=52, rows=2, col=.95); from stone import faced_round; faced_round(m, r-.10, -1, seed+5, tol=.03, high=(.28, .46)); faced_round(m, r, -1, seed+6, tol=.03, brick=True)
    k = 34
    for i in range(k):                                                      # the string course between them, of single stones
        a = TAU*(i+.5)/k
        if all(OFF(a, h[0])*r > h[1]+.45 for h in ho): block(m, P(a, r-.02, 1.68), (TAU*r/k-.012, .42, .19), yaw=a+math.pi/2, seed=i, arris=.035, jag=.01, skip='', col=g.uniform(.84, 1.08)*WARM)
    for a, w, h in (*pens, (stair, 1.44, 2.25)):                            # each way in has jambs and a flat arch of wedges
        d = P(a, 1, 0); t = np.array([-d[1], d[0], 0]); y = a+math.pi/2; z = 0.; j = 0; rr = r-.12
        while z < h-.05: hh = min(g.uniform(.30, .46), h-z); hh = h-z if h-z-hh < .18 else hh; [block(m, d*(rr+.02)+t*q*(w/2+(.20 if j % 2 else .14))+[0, 0, z], (.40 if j % 2 else .28, .36, hh-.01), yaw=y, seed=int(g.integers(99)), arris=.035, jag=.01, skip='', col=g.uniform(.8, 1.1)*WARM) for q in (-1, 1)]; z += hh; j += 1
        n = 7; lean_ = .06
        for i in range(n): x = (i-(n-1)/2)/n*(w+.62); ww = (w+.62)/n-.01; block(m, d*(rr+.02)+t*x+[0, 0, h+.01], (ww, .38+.04*(i == n//2), .42+(.10 if i == n//2 else 0)), yaw=y, seed=i, arris=.035, jag=.012, skip='', col=g.uniform(.8, 1.1)*WARM)
    for a_ in lit:                                                          # niches for a light, each under its own low arch
        from stone import seghead; T.reveal(m, a_, .36, 1.98, 2.78, r-.02, r+.58, 'iwstone', .05, .8); d_ = P(a_, 1, 0); t_ = np.array([-d_[1], d_[0], 0]); T.facing(m, 'iwbrick', [d_*(r+.58)+t_*q+[0, 0, z] for q, z in ((-.36, 1.98), (.36, 1.98), (.36, 2.78), (-.36, 2.78))], -d_, [(q/BAY, z/BAY) for q, z in ((-.36, 1.98), (.36, 1.98), (.36, 2.78), (-.36, 2.78))], .8); q_ = Mesh(); seghead(q_, 0, 2.78, .36, 0., 1, g, rise=.32, over=.26); [block(q_, (s_*(.36+.11), -.02, 1.98+.20*j_), (.24+.05*(j_ % 2), .24, .194), arris=.03, seed=j_+5*(s_ > 0), skip='', jag=.006, col=g.uniform(.8, 1.06)*WARM) for s_ in (-1, 1) for j_ in range(3)]; block(q_, (0, -.05, 1.86), (1.14, .34, .125), arris=.035, seed=4, skip='', jag=.008); m.add(q_, P(a_, r-.02, 0), a_-math.pi/2)
    A = np.linspace(0, TAU, 53); import shapely as sh; from stone import flagged; flagged(m, sh.Point(0, 0).buffer(r+.08, 24).difference(sh.Point(0, 0).buffer(sand+.22, 24)), 0., lambda P_, a_, b_: .66+.32*np.clip((r-np.hypot(a_, b_))/.8, 0, 1))
    Q = np.array([[P(a, q, -.10+.035*math.sin(3*a+q*2.2)*math.sin(2.1*q)+.03*math.sin(7*a+q)) for a in A] for q in (.05, 1.1, 2.2, 3.3, 4.2, sand)]); rub = .84+.16*np.sin(3*A[None]+np.arange(6)[:, None]*1.7); m.grid('iwsand', Q[:, ::-1], Q[:, ::-1][..., :2]/2.1, (np.array([1.06, .96, .80])*rub[..., None])[:, ::-1], True)
    n = 21
    for i in range(n): a = TAU*(i+.5)/n; block(m, P(a, sand+.12, -.16), (TAU*(sand+.12)/n-.014, .46, .30+g.uniform(-.01, .02)), yaw=a+math.pi/2, seed=i, arris=.045, jag=.014, skip='b', col=g.uniform(.8, 1.1)*WARM)
    for i in range(26):
        a = TAU*(i+.5)/26
        if all(OFF(a, h[0])*r > h[1]+.35 for h in ho): m.solid(P(a, r+.12, high/2), (.44, TAU*r/26+.1, high), a)
    for a, w, *_ in ho: d = P(a, 1, 0); t = np.array([-d[1], d[0], 0]); h = _[-1]; m.solid(P(a, r+.12, (high+h)/2+.2), (.44, 2*w+.5, high-h-.3), a); [m.solid(d*(r+.12)+t*q*(w+.28)+[0, 0, high/2], (.44, .55, high), a) for q in (-1, 1)]
    for i in range(12): a0, a1 = TAU*i/12, TAU*(i+1)/12; m.hull([P(a, q, z) for a in (a0, a1) for q in (0., sand) for z in (-.4, -.10)]); m.hull([P(a, q, z) for a in (a0, a1) for q in (sand, r+.1) for z in (-.4, 0.)])
    return m


def pen(w=1.9, h=2.3, deep=3.3, seed=0, scorched=False, step=0.):
    """A beast's pen behind its gate: its mouth at y = 0, going to +y. Stone to the shoulder, brick barrel over it, a stone trough, a ring in the wall, straw trodden to dirt; scored by claws, or burnt black."""
    import dress
    m = Mesh(); g = rnd(seed, 261); a = w/2+.35; s = h*.58; k = .30 if scorched else 1.; rise = h+.25-s; V = np.linspace(0, math.pi, 11); soot = lambda z: k*np.array([1., .96, .92])*(1.-.25*min(1, max(0, z-s)))
    for q in (-1, 1): [T.facing(m, 'iwstone', [(q*a, y0, 0), (q*a, y1, 0), (q*a, y1, s), (q*a, y0, s)], (-q, 0, 0), None, k*.82*c) for y0, y1, c in ((0, deep/2, 1.), (deep/2, deep, .9))]; m.solid((q*(a+.2), deep/2, h/2), (.4, deep, h+.6))
    for v0, v1 in zip(V, V[1:]): p = [(a*math.cos(v), s+rise*math.sin(v)) for v in (v0, v1)]; mid = (v0+v1)/2; T.facing(m, 'iwbrick', [(p[0][0], 0, p[0][1]), (p[1][0], 0, p[1][1]), (p[1][0], deep, p[1][1]), (p[0][0], deep, p[0][1])], (-math.cos(mid), 0, -math.sin(mid)), [(0, v0*a/BAY), (0, v1*a/BAY), (deep/BAY, v1*a/BAY), (deep/BAY, v0*a/BAY)], soot(p[0][1])*.72)
    bk = [(-a, 0), (a, 0), *[(a*math.cos(v), s+rise*math.sin(v)) for v in V]]; T.facing(m, 'iwstone', [(x, deep, z) for x, z in bk], (0, -1, 0), None, k*.75); m.quad('iwflag', (-a, 0, 0), (a, 0, 0), (a, deep, 0), (-a, deep, 0), None, k*.8); m.solid((0, deep+.2, h/2), (2*a, .4, h+.6)); m.solid((0, deep/2, -.15), (2*a, deep, .3))
    for q in (-1, 1): T.facing(m, 'iwstone', [(q*a, 0, 0), (q*(w/2-.02), 0, 0), (q*(w/2-.02), 0, h+.3), (q*a, 0, h+.3)], (0, 1, 0), None, .6)
    x = -a+.30
    if not scorched:
        for p, sz in (((x, deep-.75, 0), (.50, 1.15, .36)),): block(m, p, sz, arris=.05, seed=seed, jag=.02); m.quad('iwearth', (x-.16, deep-1.22, .365), (x+.16, deep-1.22, .365), (x+.16, deep-.28, .365), (x-.16, deep-.28, .365), None, .35); m.solid((x, deep-.75, .2), (.5, 1.15, .4))
        m.add(dress.muck(seed=seed % 4, half=(a-.15, deep*.42), straw=150), (0, deep*.5, .0)); from looks import WV as _
    else:
        for i in range(9): p = (g.uniform(-a+.2, a-.2), g.uniform(.4, deep-.3), .0); block(m, p, (g.uniform(.15, .4), g.uniform(.12, .3), g.uniform(.06, .16)), yaw=g.uniform(0, 3), seed=i, arris=.04, jag=.03, col=.28)
    ironring(m, (a-.06, deep-.9, .95), (1, 0, 0), .085); rod(m, (a+.02, deep-.9, 1.04), (a-.09, deep-.9, 1.04), .018, I, 'worn')
    for j in range(2 if not scorched else 4):                               # claw marks in threes
        y, z = g.uniform(.5, deep-.6), g.uniform(.6, 1.1); [m.quad('iwearth', (a-.006, y+c*.09, z), (a-.006, y+c*.09+.018, z), (a-.006, y+c*.09+.20, z+.5), (a-.006, y+c*.09+.19, z+.5), None, .25) if False else T.facing(m, 'iwearth', [(a-.006, y+c*.09, z), (a-.006, y+c*.09+.020, z), (a-.006, y+c*.09+.20, z+.5), (a-.006, y+c*.09+.19, z+.5)], (-1, 0, 0), None, .2) for c in range(4)]
    return m


def pier(m, high, p=.5, seed=0):
    """A square pier of single stones, each course its own height, on a stepped foot, with a moulded head."""
    g = rnd(seed, 281); m.box('iwstone', (0, 0, 0), (p-.08, p-.08, high-.05), 0, .5); block(m, (0, 0, -.02), (p+.26, p+.26, .20), arris=.05, seed=seed, skip='b', jag=.008, col=.9*WARM); block(m, (0, 0, .175), (p+.12, p+.12, .13), arris=.045, seed=seed+1, skip='', jag=.006, col=.96*WARM); z = .30; j = 0
    while z < high-.42: h = min(g.uniform(.34, .50), high-.40-z); h = high-.40-z if high-.40-z-h < .2 else h; block(m, (*g.uniform(-.006, .006, 2), z), (p+g.uniform(-.014, .014), p+g.uniform(-.014, .014), h-.004), yaw=g.uniform(-.015, .015), arris=.034, seed=int(g.integers(999)), skip='', jag=.004, col=g.uniform(.72, 1.08)*WARM*(np.array([.86, .93, .72]) if z < .8 and g.random() < .6 else 1)); z += h; j += 1
    for w_, h_, o_ in ((p+.06, .09, .40), (p+.16, .13, .31), (p+.28, .18, .18)): block(m, (0, 0, high-o_), (w_, w_, h_), arris=.035, seed=seed+int(w_*9), skip='', jag=.005, col=g.uniform(.86, 1.02)*WARM)


def parapet(r=4.9, high=.92, gaps=(), seed=0):
    """The wall round the sand: two courses and a heavy coping of single stones, worn round where hands have been, an iron ring on a cast plate at every fifth. gaps: (angle, half width in metres) where one goes through, each between two taller stones."""
    from stone import TONES
    m = Mesh(); g = rnd(seed, 295); n = 26; da = TAU/n; free = lambda a, w: all(OFF(a, b)*r > h+w for b, h in gaps)
    for j, (z, h, t) in enumerate(((-.16, .36, .40), (.20, high-.38, .36))):
        for i in range(n+4*j):
            k = n+4*j; a = TAU*(i+.5*(j % 2)+.25)/k; w = TAU*r/k
            if free(a, w*.45): block(m, P(a, r, z), (w-.010, t, h-.006), yaw=a+math.pi/2, arris=.035, jag=.007, seed=i*2+j, skip='b', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.78, 1.02)*(np.array([.86, .95, .70]) if g.random() < .35 else 1)); j == 0 and m.solid(P(a, r, high/2), (w, .44, high), a+math.pi/2)
    k = 22
    for i in range(k):
        a = TAU*(i+.5)/k; w = TAU*r/k
        if not free(a, w*.45): continue
        block(m, P(a, r, high-.25), (w*1.004, .68, .27), yaw=a+math.pi/2, arris=.052, jag=.010, seed=i+70, skip='', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.86, 1.10)*(np.array([.90, .97, .80]) if g.random() < .3 else 1))
        if i % 2 == 1:
            for s in (1, -1): d = P(a, s, 0); greatring(m, P(a, r, 0)+d*.185+[0, 0, high-.36], d, R=.14)
    for b, h in gaps:
        for s in (-1, 1): a = b+s*(h+.18)/r; block(m, P(a, r, -.16), (.42, .56, high+.20), yaw=a+math.pi/2, arris=.05, jag=.008, seed=int(b*9)+s, skip='b', col=.86*WARM); block(m, P(a, r, high+.03), (.50, .64, .13), yaw=a+math.pi/2, arris=.045, seed=int(b*9)+s+3, skip='', jag=.006, col=.96*WARM); m.solid(P(a, r, high/2), (.42, .56, high+.3), a+math.pi/2)
    return m


def roofbeams(r=7.0, hole_=1.6, high=4.05, seed=0, posts=8, rp=5.75):
    """What holds the plank floor over the pit: posts of stone, a ring beam on brackets, spokes to an iron kerb, boards over them. Its zero is the pit's floor."""
    from vault import column
    m = Mesh(); g = rnd(seed, 271)
    for i in range(posts): a = TAU*(i+.5)/posts; c = Mesh(); c.box('iwstone', (0, 0, 0), (.41, .41, high-.7), 0); pier(c, high-.62, .50, seed+i); m.add(c, P(a, rp, 0), a); m.solid(P(a, rp, high/2), (.5, .5, high), a)
    for i in range(posts):
        a, b = TAU*(i+.5)/posts, TAU*(i+1.5)/posts; p, q = P(a, rp, high-.47), P(b, rp, high-.47); craft.member(m, p, q, .28, .30, W, 'beam0', seed=i, col=.66); u = craft.unit(q-p); [brace(m, x+u*s*.25-[0, 0, 1.06], u*s, .74, .90, .15, seed=i*2+(s > 0), col=.58) for x, s in ((p, 1), (q, -1))]
    n = 24
    for i in range(n): a = TAU*i/n; craft.member(m, P(a, hole_-.05, high-.20), P(a, r+.15, high-.20), .17, .24, W, f'beam{i % 2}', seed=i, col=.62)
    A = np.linspace(0, TAU, n*2+1)
    q = hole_+.05
    while q < r+.1:
        w = g.uniform(.25, .34)
        for i in range(0, n, 2): a, b = TAU*i/n, TAU*(i+2)/n; k = g.uniform(.44, .68); D = [P(a, q, high-.08), P(b, q, high-.08), P(b, q+w-.014, high-.08), P(a, q+w-.014, high-.08)]; v = W.v(f'board{int(g.integers(4))}', 0), W.v(f'board{int(g.integers(4))}', 1); L = (b-a)*q/2; u0 = g.uniform(0, 1); v0, v1 = W.v('board1', 0), W.v('board1', 1); T.facing(m, 'iwwood', D, (0, 0, -1), [(u0, v0), (u0+L, v0), (u0+L, v1), (u0, v1)], k)
        q += w
    G = np.array([[P(a, x, high-.06) for a in A] for x in (hole_, r+.15)]); m.grid('iwearth', G, G[..., :2]/BAY, .05, False); strap(m, [P(a, hole_, high-.10) for a in A], .30, .05, lambda q: -np.array([q[0], q[1], 0]), RUST)
    for a_ in A[::2]: pass
    for k in range(-5, 6):
        x = k*hole_/5.6; y = math.sqrt(max(hole_**2-x*x, 0)); [m.beam('iwmetal', p, q_, .05, .035, uvrow=(I.v('strap', 0), I.v('strap', 1)), col=.8) for p, q_ in (((x, -y, high-.02), (x, y, high-.02)), ((-y, x, high+.02), (y, x, high+.02)))]
    return m


def ringpost(high=2.1, seed=0):
    """The post in the middle of a beast ring: a hewn trunk in an iron shoe, scored by claws to the height of a man, rings let into it and a length of chain that ends in an open collar."""
    from lite import hollow                                                            # noqa: F401
    m = Mesh(); g = rnd(seed, 291); craft.member(m, (0, 0, -.5), (0, 0, high), .34, .34, W, 'beam0', seed=seed, col=.74); block(m, (0, 0, -.12), (.86, .86, .24), arris=.07, jag=.02, seed=seed, skip='b')
    craft.turned(m, (0, 0, .10), (0, 0, 1), [(0, .30), (.02, .31), (.09, .29), (.13, .255), (.16, .25)], I, 'plate', 12, .9)          # the shoe it stands in
    for j, (r0, r1, z, n_) in enumerate(((.27, .92, .02, 11), (.92, 1.46, -.15, 16))):          # two worn rings of steps, every second stone cut with a hand's depth of letters
        for i in range(n_):
            v0, v1 = TAU*i/n_+.008, TAU*(i+1)/n_-.008; h_ = .24; A_ = np.linspace(v0, v1, 4); c_ = g.uniform(.72, 1.04)*WARM; tp = z+h_+g.uniform(-.008, .008); e_ = .03; top_ = [P(x, r1-e_, tp) for x in A_]+[P(x, r0, tp) for x in A_[::-1]]; T.facing(m, 'iwdress', top_, (0, 0, 1), None, c_)
            for x0, x1 in zip(A_, A_[1:]): d_ = P((x0+x1)/2, 1, 0); T.facing(m, 'iwdress', [P(x0, r1-e_, tp), P(x1, r1-e_, tp), P(x1, r1, tp-e_), P(x0, r1, tp-e_)], d_+[0, 0, 1], None, c_*1.08); T.facing(m, 'iwdress', [P(x0, r1, tp-e_), P(x1, r1, tp-e_), P(x1, r1, z-.1), P(x0, r1, z-.1)], d_, None, c_*.86)
        m.solid((0, 0, z+.10), (r1*1.72, r1*1.72, .28))
    for z, t in ((.16, .12), (high-.14, .10)): craft.hoop(m, (0, 0, z), (0, 0, 1), .34, .34, t, I, 'strap')
    for a, z in ((0., 1.25), (math.pi/2, .95), (math.pi, 1.45)): d = P(a, 1, 0); rod(m, d*.15+[0, 0, z], d*.22+[0, 0, z], .030, I, 'worn'); ironring(m, d*.235+[0, 0, z-.07], d)
    for k in range(7): a = k*math.pi/2+g.uniform(-.1, .1); z = g.uniform(.6, 1.5); d = P(round(a/(math.pi/2))*math.pi/2, 1, 0); t = np.array([-d[1], d[0], 0]); x = g.uniform(-.1, .02); [T.facing(m, 'iwwood', [d*.174+t*(x+c*.035)+[0, 0, z], d*.174+t*(x+c*.035+.012)+[0, 0, z], d*.174+t*(x+c*.035+.05)+[0, 0, z+.36], d*.174+t*(x+c*.035+.042)+[0, 0, z+.36]], d, [(0, W.v('end', .4)), (.02, W.v('end', .4)), (.02, W.v('end', .6)), (0, W.v('end', .6))], 1.15) for c in range(4)]
    q = [(.24, 0, 1.12), (.34, .05, .68), (.52, .12, .30), (.80, .25, .285), (1.10, .18, .12), (1.35, .38, .115)]; craft.chain(m, craft.smooth_path([np.array(p) for p in q], .1) if hasattr(craft, 'smooth_path') else q, I, 'bar', .13, .020); craft.hoop(m, (1.47, .46, .125), (0, 0, 1), .30, .30, .05, I, 'strap'); m.solid((0, 0, high/2), (.38, .38, high)); return m


def ironring(m, c, axis, r=.075, bar=.012, col=1.):
    """A ring of round bar hanging or lying in the plane that `axis` stands on."""
    from lite.craft import frame
    _, x, y = frame(np.asarray(c, float), np.asarray(c, float)+np.asarray(axis, float)); craft.rope(m, [np.asarray(c, float)+x*r*math.cos(t)+y*r*math.sin(t) for t in np.linspace(0, TAU, 13)], bar, I, 'bar', sides=5, tail=False, col=col)


def greatring(m, c, out, R=.15, bar=.026, col=1.):
    """A mooring ring as it was cast for a harbour or a pit: a heavy bronze lug on a plate with four studs, the ring through it, hanging. c: on the face; out: the way the face looks."""
    c, d = np.asarray(c, float), craft.unit(np.asarray(out, float)); s = np.array([-d[1], d[0], 0]); green = np.array([.72, 1., .84])*col
    craft.member(m, c-d*.01+[0, 0, .02], c+d*.035+[0, 0, .02], .20, .24, B, 'plate', arris=.010, col=green); craft.bent(m, [c+d*.03+[0, 0, .085], c+d*.085+[0, 0, .075], c+d*.105+[0, 0, .02], c+d*.075+[0, 0, -.03], c+d*.03+[0, 0, -.035]], .085, .035, B, 'bar', up=s, arris=.008, col=green)
    [craft.turned(m, c+d*.035+s*a+[0, 0, .02+b], d, [(0, .018), (.010, .015), (.016, .004)], B, 'worn', 7, green) for a in (-.075, .075) for b in (-.09, .09)]
    o = c+d*.070+[0, 0, .020-R]; A = np.linspace(0, TAU, 21); craft.bent(m, [o+s*R*math.cos(a)+d*.05*(1-math.sin(a))*.5+[0, 0, R*math.sin(a)] for a in A], bar*2, bar*2, B, 'bar', up=d, arris=bar*.62, col=green*[1.05, .95, .85])


def brazier(r=.26, high=.34, seed=0):
    """An iron fire basket on three feet for a wall's head: hoops, bars that lean out, coals in it. It stands at z = 0."""
    from looks import E
    m = Mesh(); g = rnd(seed, 297)
    for i in range(12): a = TAU*i/12; m.beam('iwmetal', P(a, r*.62, .10), P(a, r, .10+high), .026, .016, uvrow=(I.v('strap', 0), I.v('strap', 1)))
    for z, q in ((.10, r*.64), (.10+high*.55, r*.86), (.10+high, r*1.01)): strap(m, [P(a, q, z) for a in np.linspace(0, TAU, 17)], .045, .014, lambda p: np.array([p[0], p[1], .001]), .9)
    for i in range(3): a = TAU*i/3+.4; craft.bent(m, [P(a, r*.50, .12), P(a, r*.78, .06), P(a, r*.84, .0)], .034, .020, I, 'bar', up=(0, 0, 1), arris=.004)
    craft.turned(m, (0, 0, .09), (0, 0, 1), [(0, r*.62), (.02, r*.64)], I, 'plate', 12, .7); A = np.linspace(0, TAU, 9); z = .10+high*.62
    for a, b in zip(A, A[1:]): T.facing(m, 'iwember', [(0, 0, z+.05), P(a, r*.80, z-.02), P(b, r*.80, z-.02)], (0, 0, 1), [(.5, .5), (.5+.4*math.cos(a), .5+.4*math.sin(a)), (.5+.4*math.cos(b), .5+.4*math.sin(b))], .9)
    for i in range(7): stone(m, (*(P(g.uniform(0, TAU), g.uniform(0, r*.62), 0)[:2]), z+.02), (.13, .10, .09), seed*9+i, 'iwdress', .22)
    m.solid((0, 0, .2), (r*1.6, r*1.6, .4)); return m


def roadchain(wide=5.0, seed=0):
    """Two squat posts of stone and a chain of great links between them, with a hook at one end and a lamp-iron on the other."""
    m = Mesh()
    for s in (-1, 1): x = s*wide/2; block(m, (x, 0, -.4), (.66, .66, .58), arris=.06, jag=.015, seed=2+s); block(m, (x, 0, .18), (.48, .48, .74), arris=.06, jag=.012, seed=4+s, skip='b'); block(m, (x, 0, .92), (.60, .60, .14), arris=.05, seed=6+s, skip=''); block(m, (x, 0, 1.06), (.36, .36, .14), arris=.07, seed=8+s, skip='b'); m.solid((x, 0, .55), (.6, .6, 1.3)); ironring(m, (x-s*.30, 0, .68), (0, 1, 0), .085, .016)
    craft.chain(m, craft.sag((-wide/2+.34, 0, .66), (wide/2-.34, 0, .66), .30, 18), I, 'bar', .20, .024); m.solid((0, 0, .5), (wide-.6, .12, .5)); return weathered(m)


def scaffold(w=3.0, d=2.4, high=4.6, seed=0, tent=True, penned=True):
    """A lookout of poles lashed at every crossing: a boarded deck at `high` with rails, a ladder up its west side, a tent of old blanket on it, and under it a small pen of bars."""
    m = Mesh(); g = rnd(seed, 281); C = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]
    for i, (x, y) in enumerate(C): works.pole(m, (x*1.12, y*1.12, -.5), (x, y, high+1.15), .085, W, col=.8, seed=i); m.solid((x*1.05, y*1.05, high/2), (.2, .2, high))
    for z in (high*.5, high-.12):
        for i in range(4): a, b = C[i], C[(i+1) % 4]; u = craft.unit((b[0]-a[0], b[1]-a[1], 0)); k = 1+.12*(1-z/high); p, q = np.array([a[0]*k, a[1]*k, z])-u*.28+[0, 0, .1*(i % 2)], np.array([b[0]*k, b[1]*k, z])+u*.28+[0, 0, .1*(i % 2)]; works.pole(m, p, q, .062, W, col=.76, seed=i+5); [craft.bind(m, (c[0]*k, c[1]*k, z+.1*(i % 2)), (0, 0, 1), .10, 3, F, .013) for c in (a,)]
    for i in range(4): a, b = C[i], C[(i+1) % 4]; works.pole(m, (a[0]*1.05, a[1]*1.05, high*.5+.12), (b[0]*1.01, b[1]*1.01, high-.22), .050, W, col=.72, seed=i+11)          # braced over the pen's roof, not through it
    cover.boards(m, (-w/2-.25, -d/2-.25), (1, 0), (0, 1), w+.5, d+.5, high, W); m.solid((0, 0, high-.05), (w+.5, d+.5, .12))
    for i in range(4):
        a, b = C[i], C[(i+1) % 4]
        if i != 3: [works.pole(m, (*a, high+z), (*b, high+z+.03), .038, W, col=.8, seed=i+20) for z in (.5, .98)]; [works.pole(m, (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, high-.02), (a[0]+(b[0]-a[0])*t+.02, a[1]+(b[1]-a[1])*t, high+1.06+.08*math.sin(t*29+i)), .019, W, col=.9, seed=int(t*40)+i) for t in np.linspace(.09, .91, 9 if i % 2 == 0 else 7)]; craft.bind(m, (*a, high+.98), (0, 0, 1), .09, 3, F, .012)
    m.add(works.ladder(high, W, F), (-w/2-.35, .0, 0), -math.pi/2)
    if tent:
        z = high+1.75; [works.pole(m, (x, 0, high), (x, 0, z), .04, W, seed=7) for x in (-w/2+.35, w/2-.2)]; works.pole(m, (-w/2+.1, 0, z), (w/2+.1, 0, z), .04, W, seed=8)
        for f in (-1, 1): cover.skin(m, lambda u, t, f=f: np.array([-w/2+.12+(w-.10)*u, f*(.02+(d/2+.26)*t), z+.06-1.02*t**1.08-.15*math.sin(math.pi*t)*(.55+.45*math.sin(u*math.pi*3+1)**2)+.05*math.sin(u*17+f*3)*t]), WV, 'sacking', out=(0, f, .8), both=True, wide=.6, col=np.array([.50, .41, .28]))
        for f in (-1, 1): E_ = [np.array([-w/2+.12+(w-.10)*u, f*(d/2+.28), z-.96+.05*math.sin(u*17+f*3)]) for u in np.linspace(0, 1, 13)]; drape._fray(m, np.array(E_), np.array([0, .25*f, -1.]), WV, np.array([.42, .34, .22]), g, .09, out=np.array([0, f, 0.])); [craft.rope(m, [E_[k_], (E_[k_][0], f*(d/2+.20), high+.06)], .011, F) for k_ in (1, 4, 8, 11)]; [craft.turned(m, (E_[k_][0], f*(d/2+.20), high-.02), (0, -.25*f, 1), [(0, .022), (.13, .020), (.15, .030), (.18, .02)], W, 'beam0', 7, .8) for k_ in (1, 4, 8, 11)]
    if penned:
        for x_, y_ in C: craft.member(m, (x_*.82, y_*.82, -.1), (x_*.82, y_*.82, 1.50), .11, .11, W, 'beam0', seed=int(x_*9), col=.62); joinery.finial(m, (x_*.82, y_*.82, 1.50), (0, 0, 1), W, 'knob', r=.06, h=.13)
        for z_ in (.34, 1.08): craft.member(m, (-.42, -d*.41-.03, z_), (.46, -d*.41-.03, z_), .018, .085, I, 'strap', arris=.003); [craft.turned(m, (x_, -d*.41-.035, z_), (0, -1, 0), [(0, .022), (.012, .016), (.018, .003)], I, 'worn', 6) for x_ in (-.34, -.1, .14, .38)]; craft.turned(m, (-.44, -d*.41-.03, z_-.06), (0, 0, 1), [(0, .03), (.12, .03)], I, 'worn', 8)
        block(m, (.40, -d*.41-.04, .62), (.20, .07, .24), 'iwdress', arris=.012, seed=1, skip='', col=np.array([.28, .21, .17])); g_ = rnd(seed, 283); import dress as dr_; dr_.straws(m, lambda: (np.array([g_.uniform(-w*.38, w*.38), g_.uniform(-d*.38, d*.38), .075]), (1, 0, 0)), 60, g_, long=(.15, .4), flat=.06, col=(.74, .62, .42))
    if penned:          # the beasts that wait their turn: a low cage with a barred roof, a door on hinges, straw in it
        for x_ in np.linspace(-w*.41, w*.41, 9): m.beam('iwmetal', (x_, -d*.41, 1.35), (x_, d*.41, 1.35), .024, .024, uvrow=(I.v('bar', 0), I.v('bar', 1)))
        cover.boards(m, (-w*.43, -d*.43), (1, 0), (0, 1), w*.86, d*.86, .06, W, wide=.22, thick=.05, col=.6, seed=seed+4)
        for i in range(4):
            a, b = np.array(C[i])*.82, np.array(C[(i+1) % 4])*.82; n = 9; [m.beam('iwmetal', (*(a+(b-a)*k/n), 0), (*(a+(b-a)*k/n), 1.35), .028, .028, uvrow=(I.v('bar', 0), I.v('bar', 1)), col=.85) for k in range(n)]; [m.beam('iwmetal', (*a, z), (*b, z), .05, .025, uvrow=(I.v('strap', 0), I.v('strap', 1))) for z in (.12, .74, 1.33)]; c = (a+b)/2; m.solid((*c, .7), (float(np.linalg.norm(b-a)), .08, 1.4), math.atan2(b[1]-a[1], b[0]-a[0]))
    return m
