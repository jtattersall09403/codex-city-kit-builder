"""Towers that carry a light: the stair round the outside, round rooms one over another, the lamp, and what has been put up where the top has gone."""
import math
import numpy as np
import tower as T
from looks import BAY, B, F, I, W, WH, WV                                         # noqa: F401
from lite import cover, craft, joinery, works
from lite.mesh import Mesh
from stone import WARM, hole, rod, weathered                                             # noqa: F401
from vault import block, rnd
P = T.polar; TAU = math.tau; OFF = lambda a, b: abs((a-b+math.pi) % TAU-math.pi)


def outerstair(r=5.3, z0=0., z1=8.4, a0=-1.9, wide=1.15, turn=1, seed=0, loose=(), rope=True, land=.9, run=.33, taper=1.):
    """Stone treads built into a round wall, climbing round its outside from angle a0: each a single slab with a corbel under it, its edge worn. turn: 1 goes round against the clock. loose: numbers of treads that have slipped. rope: iron stanchions with a rope through them.
    `m.ends` = (angle at the foot, angle where it arrives); a landing `land` metres long lies at its head."""
    from stone import TONES
    m = Mesh(); g = rnd(seed, 401); n = max(1, round((z1-z0)/.205)); h = (z1-z0)/n; da = run/(r+wide*.5)*turn; post = []
    R_IN = lambda z: r*(1+(taper-1)*(z-z0)/(z1-z0))-.06          # the wall draws in as it rises, and every stone reaches into it
    def slab(a, b, z, th, c, tip=0., r=r):
        ro_ = r+wide; r_ = R_IN(z)
        A = np.linspace(min(a, b), max(a, b), 4); D = lambda q, zz: np.array([P(x, q, zz-tip*(q-r)) for x in A]); ro = r+wide+g.uniform(-.03, .04); dip = .016; top_ = np.array([D(r_-.1, z), D(r+wide*.5, z-dip), D(ro-.03, z-.004), D(ro, z-.035)]); u = g.uniform(0, 1, 2); m.grid('iwdress', top_, top_[..., :2]/BAY+u, c, True, back=True); T_ = np.array([D(ro, z-.035), D(ro-.01, z-th)]); m.grid('iwdress', T_, np.stack((np.broadcast_to(A*ro/BAY, (2, 4)), [[0]*4, [-th/BAY]*4]), -1)+u[0], c*.88, False, back=True); b_ = np.array([D(ro-.01, z-th), D(r_-.1, z-th)]); m.grid('iwdress', b_, b_[..., :2]/BAY, c*.55, False, back=True)
        for x, s in ((A[0], -1), (A[-1], 1)): d = np.array([-math.sin(x), math.cos(x), 0])*s; T.facing(m, 'iwdress', [P(x, r_-.1, z), P(x, r+wide*.5, z-dip), P(x, ro, z-.035-tip*wide), P(x, ro-.01, z-th-tip*wide), P(x, r_-.1, z-th)], d, None, c*.82)
        m.hull([P(x, q, zz-tip*(q-r)) for x in (A[0], A[-1]) for q in (r-.05, ro) for zz in (z-th, z)])
    line = lambda x: z0+h*(x-a0)/da-.26                                      # the slope its under side keeps to: one smooth ramp of stone, never a saw's teeth
    low_ = min(z0, 0)-.6; under = lambda x: low_ if line(x) < z0+1.55 else line(x)
    def step(i, a, z, c, tip):
        b = a+da; r_ = R_IN(z)-.1; ro = r+wide+g.uniform(-.008, .008); X_ = (a, (a+b)/2, b); u = g.uniform(0, 1, 2); y = lambda q: z-tip*(q-r)-.014*math.sin(math.pi*min(1, max(0, (q-r)/wide))); grounded = line((a+b)/2) < z0+1.55; lo = [low_]*3 if grounded else [line(a+da*.02), line((a+b)/2), line(b-da*.02)]
        nose = a-da*.13; G = np.array([[P(x, q, y(q)-dz) for x in (nose, *X_[1:])] for q, dz in ((r_, 0), (r+wide*.5, 0), (ro+.03, 0), (ro+.045, .035))]); m.grid('iwdress', G, G[..., :2]/BAY+u, c, True, back=True)
        rim = [P(nose, ro+.045, y(ro)-.035), P(b, ro+.045, y(ro)-.035), P(b, ro+.045, y(ro)-.105), P(nose, ro+.045, y(ro)-.105)]; T.facing(m, 'iwdress', rim, P(a, 1, 0), [(0, 0), (.1, 0), (.1, .02), (0, .02)]+u, c*.95); T.facing(m, 'iwdress', [rim[3], rim[2], P(b, ro-.02, y(ro)-.125), P(nose, ro-.02, y(ro)-.125)], (0, 0, -1), None, c*.55)          # the tread's lip
        t_ = np.array([-math.sin(a), math.cos(a), 0])*-np.sign(da); N_ = [P(nose, q, y(q)-dz) for q, dz in ((r_, 0), (ro+.04, 0), (ro+.04, .10), (r_, .10))]; T.facing(m, 'iwdress', N_, t_, None, c*.92); T.facing(m, 'iwdress', [N_[3], N_[2], P(a, ro, z-.11), P(a, r_, z-.11)], (0, 0, -1), None, c*.5); T.facing(m, 'iwdress', [P(a, r_, z-.10), P(a, ro, z-.10), P(a, ro, z-h-.02), P(a, r_, z-h-.02)], t_, None, c*.74)          # its nose and its riser
        top = z-.10; cuts = [top]; k_ = top
        while k_-max(lo) > .62: k_ -= g.uniform(.30, .42); cuts.append(k_)
        for j, zt in enumerate(cuts):                                       # the outer face, stone by stone down to the slope or the ground
            zb = [cuts[j+1]+.008]*3 if j+1 < len(cuts) else lo; cc = c if j == 0 else np.array(TONES[int(g.integers(5))][0])*g.uniform(.8, 1.05); rr = ro-.03+g.uniform(-.010, .012); s_ = [x*ro/BAY for x in X_]
            for k in range(2): T.facing(m, 'iwdress', [P(X_[k], rr, zt), P(X_[k+1], rr, zt), P(X_[k+1], rr, zb[k+1]), P(X_[k], rr, zb[k])], P((X_[k]+X_[k+1])/2, 1, 0), np.array([(s_[k], zt/BAY), (s_[k+1], zt/BAY), (s_[k+1], zb[k+1]/BAY), (s_[k], zb[k]/BAY)])+u+j*.37, cc*.96)
        for x, w_, zl in ((a+da*.01, t_, lo[0]), (b-da*.01, -t_, lo[2])): T.facing(m, 'iwdress', [P(x, r_, top), P(x, ro-.035, top), P(x, ro-.035, zl), P(x, r_, zl)], w_, None, c*.45)
        if lo[0] > low_: T.facing(m, 'iwdress', [P(a, r_, lo[0]), P(a, ro-.03, lo[0]), P(b, ro-.03, lo[2]), P(b, r_, lo[2])], (0, 0, -1), np.array([(a*r, 0), (a*r, wide), (b*r, wide), (b*r, 0)])/BAY+u, c*.62)
        m.hull([P(x, q, zz) for x in (a, b) for q in (r-.05, ro) for zz in (z-h-.27, z)])
    ip = next((i for i in range(n) if line(a0+da*(i+.5)) >= z0+1.55), n); xp = a0+da*ip; zp = low_          # where it leaves the ground it springs from a pier
    while ip < n and zp < line(xp)-.02: hh = min(.34, line(xp)+.05-zp); ri = R_IN(max(z0, zp))-.1; block(m, P(xp+da*.30, (ri+r+wide+.04)/2, zp), (.46, r+wide+.04-ri, max(.08, hh-.006)), yaw=xp+da*.30+math.pi/2, seed=int(zp*9)+70, arris=.045, jag=.01, skip='', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.78, 1.05)); zp += hh
    def corbel(x, z, k):                                                    # three stones let into the wall, each reaching further than the one under it
        for j, (out, hh) in enumerate(((.94, .30), (.66, .27), (.36, .25))): z -= hh; ri = R_IN(z)-.10; block(m, P(x, (ri+r+wide*out)/2, z), (.40-.03*j, r+wide*out-ri, hh-.006), yaw=x+math.pi/2, seed=k*3+j, arris=.045, jag=.008, skip='', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.72, .98))
    for i in range(n):
        a = a0+da*i; z = z0+h*(i+1); c = np.array(TONES[int(g.integers(5))][0])*g.uniform(.86, 1.14); step(i, a, z, c, .05 if i in loose else 0.); mid = a+da*.55
        if z-z0 > 1.9 and i % 4 == 0: corbel(mid, line(mid)+.10, i)
        if i % 4 == 1: post.append((mid, z))
    e = a0+da*n; A = np.linspace(e, e+turn*land/(r+.5), 3); [slab(a, b+turn*.01, z1, .22, .95*WARM) for a, b in zip(A, A[1:])]; [corbel(a, z1-.18, 90+k) for k, a in enumerate((A[0]+turn*.04, A[-1]-turn*.04))]; post.append((A[-1], z1)); m.ends = (a0, float(A[1]))
    if rope:
        tops = []
        for a, z in post: p = P(a, r+wide-.10, z-.04); q = P(a+g.uniform(-.006, .006), r+wide-.07, z+.95); m.beam('iwmetal', p, q, .032, .032, uvrow=(I.v('bar', 0), I.v('bar', 1))); craft.turned(m, q, (0, 0, 1), [(0, .022), (.03, .040), (.07, .030), (.09, .01)], I, 'worn', 6); tops.append(q-[0, 0, .10])
        for p, q in zip(tops, tops[1:]): craft.rope(m, craft.sag(p, q, .10, 5), .016, F)
    return weathered(m, z0)


def roundroom(r=3.7, high=3.5, holes=(), seed=0, floor='iwflag', stair=None, well=None, mat='iwbrick', thick=.95, last=False, hearth=None):
    """A round room from inside, its floor at z = 0. holes: (angle, kind) with kind door, window or slit. stair: (angle at its foot, angle at its head): treads let into the wall up to the next floor at `high`+.3. well: (a0, a1) of floor that is open for the stair below. last: its ceiling is whole."""
    from stone import TONES
    m = Mesh(); g = rnd(seed, 411); K = dict(niche=(.36, 1.15, 2.02), door=(.60, 0., 2.12), window=(.42, 1.05, 2.15), slit=(.14, 1.1, 2.3), hearth=(.72, 0., 1.35)); ho = [(a, *K[k]) for a, k in holes]; n = 48; wide = 1.02
    T.ringwall(m, r, .9, high+.3, mat, True, holes=[h for h in ho if h[3] > .9], n=n, rows=2, col=.96); T.ringwall(m, r-.06, 0, .9, 'iwstone', True, holes=[(a, w, z, min(h, .91)) for a, w, z, h in ho if z < .9], n=n, col=.92)
    from stone import faced_round; faced_round(m, r-.06, -1, seed+5, tol=.03); mat == 'iwbrick' and faced_round(m, r, -1, seed+6, tol=.03, brick=True)
    for i in range(30):
        a = TAU*(i+.5)/30
        if all(OFF(a, h[0])*r > h[1]+(.10 if h[1] > .7 else .34) for h in ho if h[2] < 1.): block(m, P(a, r-.02, .82), (TAU*r/30-.01, .26, .14), yaw=a+math.pi/2, seed=i, arris=.03, jag=.008, skip='', col=g.uniform(.82, 1.06)*WARM)
    for (a, k), h in zip(holes, ho):
        w, lo, hi = h[1:]; y = a+math.pi/2; d = P(a, 1, 0); t = np.array([-d[1], d[0], 0])
        T.reveal(m, a, w, lo, hi, r-.07, r+thick*(.35 if k == 'door' else .34 if k == 'niche' else .85), 'iwstone', 0. if k == 'door' else 0. if k == 'niche' else w*.25, .46 if k == 'niche' else .88, 'iwglass' if k in ('window', 'slit') else None)
        if k == 'niche': rb = r+thick*.34; T.facing(m, 'iwdress', [d*rb+t*q+[0, 0, z] for q, z in ((-w-.3, lo-.1), (w+.3, lo-.1), (w+.3, hi+.2), (-w-.3, hi+.2))], -d, [(q/BAY, z/BAY) for q, z in ((-w-.3, lo-.1), (w+.3, lo-.1), (w+.3, hi+.2), (-w-.3, hi+.2))], .40)
        if k == 'window': [m.beam('iwmetal', d*(r+.5)+t*q*w+[0, 0, lo], d*(r+.5)+t*q*w+[0, 0, hi], .03, .03, uvrow=(I.v('bar', 0), I.v('bar', 1))) for q in (-.5, 0, .5)]
        z = lo; j = 0
        while z < hi-.05: hh = min(g.uniform(.26, .40), hi-z); hh = hi-z if hi-z-hh < .15 else hh; [block(m, d*(r+(.08 if k == 'door' else -.03))+t*q*(w+.10+.05*(j % 2)-.065*(k == 'door'))+[0, 0, z], (.22+.10*(j % 2), .46 if k == 'door' else .24, hh-.008), yaw=y, seed=j, arris=.03, jag=.008, skip='', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.78, 1.06)*(np.array([.80, .96, .60]) if g.random() < .28 else 1)) for q in (-1, 1)]; z += hh; j += 1
        if k in ('door', 'niche'):
            from stone import seghead; q_ = Mesh(); seghead(q_, 0, hi, w-(.06 if k == 'door' else 0), 0., 1, g, rise=.22 if k == 'door' else w*.9); m.add(q_, P(a, r-.07, 0), a-math.pi/2)
        else: block(m, d*(r-.03)+[0, 0, hi], (2*w+.62, .26, .26), yaw=y, seed=5, arris=.035, skip='', jag=.01)
        lo > .3 and block(m, d*(r-.06)+[0, 0, lo-.12], (2*w+.42, .32, .12), yaw=y, seed=6, arris=.03, skip='')
    A = np.linspace(0, TAU, n+1); inside = lambda a: well and ((a-min(well)) % TAU) < abs(well[1]-well[0])
    for i in range(n):
        a, b = A[i], A[i+1]; cut = inside((a+b)/2); q = [0., r*.5, r-wide-.06] + ([] if cut else [r+.03])
        m.hull([P(x, s, z) for x in (a, b) for s in (0., q[-1]) for z in (-.28, 0)])          # each bin by itself, so that the floor begins where the stair ends
    if floor == 'iwflag': import shapely as sh; from stone import flagged; flagged(m, sh.Point(0, 0).buffer(r+.02, 24), 0., lambda P_, a_, b_: .70+.28*np.clip((r-np.hypot(a_, b_))/.7, 0, 1))
    if floor != 'iwflag': roundboards(m, r, r-wide-.06, inside, seed)
    if stair:
        a0, a1 = stair; N = max(2, round((high+.3)/.21)); h = (high+.3)/N; da = (a1-a0)/N
        for i in range(N):
            a, z = a0+da*i, h*(i+1); q = np.linspace(a, a+da*1.24, 3); q = np.sort(q); c = g.uniform(.82, 1.08)*WARM; G = np.array([[P(x, s, z-(.014 if k == 1 else 0)) for x in q] for k, s in enumerate((r-wide, r-wide*.5, r+.03))]); m.grid('iwdress', G, G[..., :2]/BAY+g.uniform(0, 1, 2), c, False, back=True); lz = (lambda x: h*(x-a0)/da-.30) if i > 9 else (lambda x: z-h-.24); G = np.array([[P(x, r-wide, z) for x in q], [P(x, r-wide, lz(x) if i > 9 else z-h-.02) for x in q]]); aw = abs(da)*(r-wide*.5)*1.16; m.add(block(Mesh(), (0, 0, 0), (aw, wide+.05, .078), arris=.026, jag=.004, seed=i, skip='', col=1.08*c), P(a+da*.44, r-wide*.5-.035, z-.070), a+da*.44+math.pi/2); m.grid('iwdress', G, np.stack((np.broadcast_to(q*r/BAY, (2, 3)), [[0]*3, [-(h+.24)/BAY]*3]), -1)+g.uniform(0, 1, 2), c*.95, False); G = np.array([[P(x, s, lz(x)) for x in q] for s in (r+.03, r-wide)]); m.grid('iwdress', G, G[..., :2]/BAY, c*.5, False, back=True)
            for x, s in ((q[0], -1), (q[-1], 1)): T.facing(m, 'iwdress', [P(x, r-wide, lz(x)), P(x, r+.03, lz(x)), P(x, r+.03, z), P(x, r-wide, z)], np.array([-math.sin(x), math.cos(x), 0])*s, None, c*.8)
            m.hull([P(x, s, zz) for x in (q[0], q[-1]) for s in (r-wide, r+.03) for zz in (z-h-.24, z)]); [block(m, P(a+da*.5, (r+.06+r-wide*o_)/2, z-h*.5-.22-zd), (.34-.03*j, wide*o_+.06, hh-.006), yaw=a+da*.5+math.pi/2, seed=i*3+j, arris=.04, jag=.006, skip='', col=g.uniform(.74, 1.)*WARM) for j, (o_, zd, hh) in enumerate(((.90, .26, .26), (.60, .50, .24), (.32, .72, .22)))] if i > 9 and i % 4 == 2 else None
        under = Mesh(); nu = min(10, N); rw = r-wide+.05                       # the lower flight stands on a wall of its own
        for i in range(nu):
            a, b = a0+da*i, a0+da*(i+1); zt = h*i-.02; T.facing(under, 'iwstone', [P(a, rw, -.02), P(b, rw, -.02), P(b, rw, zt), P(a, rw, zt)], -P((a+b)/2, 1, 0))
        e_ = a0+da*nu; zt = h*(nu-1)-.02; T.facing(under, 'iwstone', [P(e_, rw, -.02), P(e_, r, -.02), P(e_, r, zt), P(e_, rw, zt)], np.array([-math.sin(e_), math.cos(e_), 0])*np.sign(da), None, .8)
        from stone import faced, faced_round; faced_round(under, rw, -1, seed+9, tol=.03, high=(h, h+1e-6), proud=(.010, .030)); ca, sa = math.cos(e_), math.sin(e_); sg = np.sign(da); faced(under, lambda P_: (P_[:, 0]*ca+P_[:, 1]*sa, P_[:, 2], (-P_[:, 0]*sa+P_[:, 1]*ca)*sg), lambda s_, z_, d_: np.column_stack((np.asarray(s_)*ca-np.asarray(d_)*sg*sa, np.asarray(s_)*sa+np.asarray(d_)*sg*ca, z_)), seed+10, tol=.01, high=(h, h+1e-6)); m.add(under)
        tops = [P(a0+da*(i+.5), r-wide+.07, h*(i+1)) for i in range(0, N-1, 2)]
        for p in tops: craft.turned(m, p, (0, 0, 1), [(0, .060), (.02, .056), (.04, .028), (.30, .021), (.33, .038), (.36, .040), (.39, .022), (.62, .021), (.65, .036), (.68, .022), (.86, .021), (.90, .030)], I, 'worn', 8)
        for p, q in zip(tops, tops[1:]):                                     # wrought scrolls between its posts, back to back
            e = q-p; o_ = craft.unit(np.array([*e[:2], 0.])); mid = (p+q)/2+[0, 0, .50]
            for s_ in (-1, 1): V_ = np.linspace(.5, 2.75*math.pi, 15); R0 = .026+.0146*V_; craft.bent(m, [mid+o_*s_*(.105-.0+ra*math.cos(v)*.9)+[0, 0, ra*math.sin(v)*1.1+s_*.105*e[2]/max(.2, np.hypot(*e[:2]))] for v, ra in zip(V_, R0)], .024, .020, I, 'bar', up=np.cross(o_, (0, 0, 1)), arris=.003)
        for p, q in zip(tops, tops[1:]): craft.member(m, p+[0, 0, .92], q+[0, 0, .92], .095, .070, WH, 'beam1', seed=int(p[2]*9), col=.66); rod(m, p+[0, 0, .345], q+[0, 0, .345], .014); rod(m, p+[0, 0, .665], q+[0, 0, .665], .014)
    if well: [block(m, P(a, r-.02, -.09), (.44, .26, .17), yaw=a+math.pi/2, seed=i, arris=.03, jag=.006, skip='', col=g.uniform(.82, 1.06)*WARM) for i, a in enumerate(np.arange(min(well)-.05, max(well)+.06, .43/r))]          # a course of stone where the two storeys meet
    if well:                                                                 # a rail at the edge of the well
        a0, a1 = sorted(well); A_ = np.linspace(a0, a1, 7); pts = [P(a, r-wide-.10, 0) for a in A_]; [joinery.turn(m, p, (0, 0, 1), joinery.BALUSTERS['spindle'], WH, r=.045, h=.90, sides=8) for p in pts]; [craft.member(m, p+[0, 0, .93], q+[0, 0, .93], .09, .07, WH, 'beam1', seed=i, col=.8) for i, (p, q) in enumerate(zip(pts, pts[1:]))]; [m.solid((p+q)/2+[0, 0, .5], (.1, float(np.linalg.norm(q-p)), 1.), (a+b)/2) for p, q, a, b in zip(pts, pts[1:], A_, A_[1:])]
    if last:
        for k, x in enumerate(np.arange(-r+.4, r, .85)): y = math.sqrt(max(.01, r*r-x*x)); e_ = .10+min(.5, .13*abs(x)/y); [block(m, (x, s_*(y-.05), high-.40), (.30, .34+.16*min(1.6, abs(x)/y), .17), arris=.035, seed=k+20*(s_ > 0), skip='', jag=.006, col=g.uniform(.84, 1.04)*WARM) for s_ in (-1, 1)]; craft.member(m, (x, -y-e_, high-.12), (x, y+e_, high-.12), .18, .22, W, f'beam{k % 2}', seed=k, col=.6)
        y = -r
        while y < r: b = g.uniform(.24, .33); x = math.sqrt(max(.01, r*r-min(abs(y), abs(y+b))**2)); v = f'board{int(g.integers(4))}'; u = g.uniform(0, 1); T.facing(m, 'iwwood', [(-x, y, high), (x, y, high), (x, y+b-.01, high), (-x, y+b-.01, high)], (0, 0, -1), [(u, W.v(v, 0)), (u+x, W.v(v, 0)), (u+x, W.v(v, 1)), (u, W.v(v, 1))], g.uniform(.4, .6)); y += b
        m.solid((0, 0, high+.1), (2*r, 2*r, .2))
    for i in range(24):
        a = TAU*(i+.5)/24
        if all(OFF(a, h[0])*r > h[1]+.25 for h in ho if h[2] < .5): m.solid(P(a, r+.2, high/2), (.44, TAU*r/24+.12, high+.5), a)
    from lite import weather
    import dataclasses
    from stone import KINDS
    return weather.apply(m, dataclasses.replace(T.CLIMATE, damp=.8, foot=.45, runs=.3), KINDS, foot=0., indoors=True)


def roundboards(m, r, ri, inside, seed=0):
    """Boards and joists for a round floor with a well in its rim: its top is z = 0, its underside is the ceiling of the room below."""
    g = rnd(seed, 421); y = -r
    def spans(y0, y1):
        ym = (y0+y1)/2; xs = np.arange(-r+.05, r, .12); ok = [math.hypot(x, max(abs(y0), abs(y1))) < (ri if inside and inside(math.atan2(ym, x) % TAU) else r+.05) for x in xs]; out = []; a = None
        for x, k in zip(xs, ok):
            if k: a = x if a is None else a; b = x
            elif a is not None: out.append((a-.04, b+.04)); a = None
        return out+([(a-.04, b+.04)] if a is not None else [])
    while y < r-.05:
        b = min(g.uniform(.24, .32), r-y)
        for p, q in spans(y, y+b): q-p > .25 and craft.member(m, (p, y+b/2, -.03), (q, y+b/2, -.03), b-.010, .06, W, f'board{int(g.integers(4))}', seed=int(g.integers(999)), col=g.uniform(.66, 1.), up=(0, 0, 1)); q-p > .25 and T.facing(m, 'iwwood', [(p, y-.01, -.055), (q, y-.01, -.055), (q, y+b+.01, -.055), (p, y+b+.01, -.055)], (0, 0, -1), [(0, W.v('board1', 0)), ((q-p)/2, W.v('board1', 0)), ((q-p)/2, W.v('board1', 1)), (0, W.v('board1', 1))], .50)
        y += b
    if inside:                                                              # the trimmer: what the cut joists are let into, round the edge of the well
        A_ = np.linspace(0, TAU, 73); S_ = [a for a in A_ if inside(a)]; S_ = S_ if not S_ or max(np.diff(S_), default=0) < .2 else [a-TAU if a > math.pi else a for a in S_]; S_ = sorted(S_)
        if len(S_) > 2: craft.bent(m, [P(a, ri+.03, -.19) for a in np.linspace(S_[0]-.10, S_[-1]+.10, 12)], .17, .26, W, 'beam1', up=(0, 0, 1), seed=seed, col=.60)
    for k, x in enumerate(np.arange(-r+.45, r, .82)):
        ys = np.arange(-r, r, .1); ok = [math.hypot(x, v) < (ri+.1 if inside and inside(math.atan2(v, x) % TAU) else r+.1) for v in ys]; seg = [v for v, o in zip(ys, ok) if o]
        for v_, s_ in (((seg[0], -1), (seg[-1], 1)) if seg else ()):          # a stone in the wall bears each end
            yr = math.sqrt(max(r*r-x*x, 0))
            if abs(v_) > yr-.25: block(m, (x, s_*(yr-.05), -.46), (.29, .34+.16*min(1.6, abs(x)/max(.3, yr)), .17), arris=.035, seed=k+20*(s_ > 0), skip='', jag=.006, col=WARM*.94)
        if seg: craft.member(m, (x, seg[0]-(.22+min(.5, .14*abs(x)/max(.3, math.sqrt(max(.01, r*r-x*x)))) if abs(seg[0]) > math.sqrt(max(r*r-x*x, 0))-.25 else 0), -.18), (x, seg[-1]+(.22+min(.5, .14*abs(x)/max(.3, math.sqrt(max(.01, r*r-x*x)))) if abs(seg[-1]) > math.sqrt(max(r*r-x*x, 0))-.25 else 0), -.18), .17, .22, W, f'beam{k % 2}', seed=k, col=.58)


def sealamp(r=.62, high=1.55, seed=0):
    """The great lamp: a bronze dish on three lion-footed legs, a cage of glass over it in eight leaves, a cowl with a turned cap. Its flame stands at `m.flame`."""
    m = Mesh(); n = 8
    for i in range(3): a = TAU*i/3+.3; craft.bent(m, [P(a, r*.35, .62), P(a, r*.75, .48), P(a, r*.92, .20), P(a, r*1.12, .03)], .15, .11, B, 'bar', arris=.02, taper=.8); craft.turned(m, P(a, r*.95, .30), P(a, 1, .4), [(0, .09), (.03, .10), (.06, .06), (.075, .01)], B, 'plate', 10); craft.turned(m, P(a, r*1.14, 0), (0, 0, 1), [(0, .14), (.05, .15), (.10, .10), (.13, .05)], B, 'plate', 10)
    craft.turned(m, (0, 0, .46), (0, 0, 1), [(0, .05), (.03, .16), (.06, .12), (.14, .20), (.24, r*.82), (.32, r*1.04), (.36, r*1.08), (.385, r*1.0)], B, 'plate', 20); z0, z1 = .86, .86+high
    for i in range(n):
        a, b = TAU*i/n, TAU*(i+1)/n; p, q = P(a, r, z0), P(b, r, z0); e = [0, 0, high]; m.quad('iwglass', p, q, q+e, p+e, [(0, 0), (1, 0), (1, 1), (0, 1)], 1.); m.quad('iwglass', q, p, p+e, q+e, [(0, 0), (1, 0), (1, 1), (0, 1)], .8); m.beam('iwmetal', p-[0, 0, .03], p+e, .05, .05, uvrow=(B.v('bar', 0), B.v('bar', 1)))
        for z in (z0, z0+high*.5, z1): m.beam('iwmetal', P(a, r, z), P(b, r, z), .06, .05, uvrow=(B.v('strap', 0), B.v('strap', 1)))
    craft.turned(m, (0, 0, z1), (0, 0, 1), [(0, r*1.16), (.05, r*1.18), (.12, r*1.0), (.30, r*.62), (.42, r*.34), (.48, r*.36), (.56, r*.30), (.60, r*.12), (.74, .07), (.84, .11), (.94, .07), (1.06, .01)], B, 'plate', 16); m.parts['iwmetal'] = [(P_, U_, C_*np.array([.60, .82, .72]), N_) for P_, U_, C_, N_ in m.parts['iwmetal']]; m.solid((0, 0, 1.2), (r*2, r*2, 2.4)); m.flame = (0, 0, z0+.05); return m


def sailhood(r=4.3, high=4.2, mouth=-.6, seed=0, spars=7, span=2.15, col=(.20, .18, .17)):
    """A hunched hood of tarred sail on ships' spars over the top of a round tower: open toward the angle `mouth`, lashed down all round, patched. Its zero is the tower's top. span: half of what is left open, in radians, at the foot."""
    m = Mesh(); g = rnd(seed, 431); A = np.linspace(mouth+span*.44, mouth+TAU-span*.44, spars); head = P(mouth+math.pi, r*.34, high); feet = [P(a, r-.12, .1) for a in A]; lift = [1.+(.34 if i in (0, spars-1) else 0) for i in range(spars)]
    top = [head+P(mouth, r*(.95 if i in (0, spars-1) else .25), .25 if i in (0, spars-1) else 0.)*[1, 1, 1] for i in range(spars)]; mid = [(f+t)/2+craft.unit([*((f+t)/2)[:2], 0])*r*.13+[0, 0, high*.16] for f, t in zip(feet, top)]
    path = lambda i, t: feet[i]*(1-t)**2+2*mid[i]*t*(1-t)+top[i]*t*t
    for i in range(spars): q = [path(i, t) for t in np.linspace(0, 1.05, 7)]; [works.pole(m, a, b, .085-.006*k, W, seed=i*7+k, taper=.94, col=.72) for k, (a, b) in enumerate(zip(q, q[1:]))]; craft.bind(m, path(i, .97), craft.unit(path(i, 1.)-path(i, .9)), .09, 5, F, .016); block(m, feet[i]-[0, 0, .1], (.42, .42, .30), yaw=A[i], seed=i, arris=.05, skip='b')
    for t in (.30, .56, .80): [works.pole(m, path(i, t), path(i+1, t), .05, W, seed=i*3+int(t*50), taper=.96, col=.66) for i in range(spars-1)]; [craft.bind(m, path(i, t), craft.unit(path(i, t+.05)-path(i, t-.05)), .085, 4, F, .014) for i in range(spars)]          # a hoop from spar to spar, lashed at each
    def S(u, t):
        x = u*(spars-1); i = min(int(x), spars-2); f = x-i; a, b = path(i, t*.98+.02), path(i+1, t*.98+.02); p = a*(1-f)+b*f; o = craft.unit([p[0], p[1], r*.4]); belly = math.sin(math.pi*f); return p+o*(.09-.20*belly*(math.sin(math.pi*min(1, t*1.1))*.8+.12)+.02*math.sin(23*u+9*t))+[0, 0, -.10*belly*t]
    c = np.array(col); cover.skin(m, S, WV, 'linen', out=lambda p: craft.unit([p[0], p[1], r*.4]) if np.ndim(p) else (0, 0, 1), wide=.9, both=True, col=c) if False else _sail(m, S, c, g, spars)
    for i in range(spars): q = [S(i/(spars-1), t)+craft.unit([*S(i/(spars-1), t)[:2], r*.4])*.02 for t in np.linspace(.03, .97, 7)]; craft.rope(m, q, .018, F)
    for e in (0., 1.): craft.rope(m, [S(e, t) for t in np.linspace(0, 1, 9)], .026, F)
    for k in range(18): u = (k+.5)/18; p = S(u, 0.); a = math.atan2(p[1], p[0]); craft.rope(m, [p, P(a, r+.04, -.25)], .011, F)
    return m


def _sail(m, S, c, g, spars):
    """Strips of sailcloth a hand over each other, sewn up and down, patches on them."""
    n = (spars-1)*6; U = np.linspace(0, 1, n+1); V = np.linspace(0, 1, 11); G = np.array([[S(u, t) for u in U] for t in V]); v0, v1 = WV.v('linen', 0), WV.v('linen', 1); per = 1                     # a strip of cloth is half a metre wide, so its yarns keep their size
    for i in range(0, n, per):
        k = g.uniform(.78, 1.2); q = G[:, i:i+per+1]; uu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, 0], axis=0), axis=1))]*1.1+g.uniform(0, 1); uv = np.stack((np.broadcast_to(uu[:, None], (len(V), per+1)), np.broadcast_to(v0+(v1-v0)*(np.linspace(0, .46, per+1)+.5*(i % 2)), (len(V), per+1))), -1); shade = (1.-.22*V)[:, None, None]*np.ones((1, per+1, 1)); m.grid('iwweave', q, uv, (c*k)[None, None]*shade, True); e_ = G[:, i]; out_ = [craft.unit([*p[:2], 2.]) for p in e_]; [T.facing(m, 'iwweave', [p+a*.012-b*.02, p+a*.012+b*.02, q+a2*.012+b*.02, q+a2*.012-b*.02], s*a, [(0, WV.v('linen', .1)), (.02, WV.v('linen', .1)), (.02, WV.v('linen', .5)), (0, WV.v('linen', .5))], c*.55) for p, q, a, a2 in zip(e_, e_[1:], out_, out_[1:]) for b in (craft.unit(np.cross(q-p, a)),) for s in (1, -1)]          # the sewn lap
    for _ in range(7):
        u, t = g.uniform(.05, .9), g.uniform(.15, .8); w, h = .035, .09; q = np.array([[S(a, b)+craft.unit([*S(a, b)[:2], 2.])*.025 for a in np.linspace(u, u+w, 3)] for b in np.linspace(t, t+h, 3)]); m.grid('iwweave', q, np.stack(np.meshgrid(np.linspace(0, .35, 3), np.linspace(WV.v('sacking', .2), WV.v('sacking', .8), 3)), -1), np.array([.42, .36, .28])*g.uniform(.7, 1.2), True)


def loft(w=3.6, d=3.4, high=3.0, seed=0, lean_=(2.5, -3.5), roof=True, window='s'):
    """A room of driftwood stood on a stump: four crooked posts, boards of unlike length nailed over them with gaps, a shutter propped open, a roof of boards. Its zero is the stump's top; it leans, and is meant to."""
    m = Mesh(); g = rnd(seed, 441); C = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]
    for i, (x, y) in enumerate(C): from drift import pole; q = [np.array([x, y, -.6]), np.array([x+g.uniform(-.07, .07), y+g.uniform(-.07, .07), high*.5]), np.array([x+g.uniform(-.05, .05), y, high+.35])]; [pole(m, a, b, .12, W, col=.86, seed=i) for a, b in zip(q, q[1:])]
    for s in range(4):
        a, b = np.array(C[s]), np.array(C[(s+1) % 4]); L = float(np.linalg.norm(b-a)); u = (b-a)/L; o = np.array([u[1], -u[0]]); z = .02; k = 0
        [craft.member(m, (*(a-u*.2), zz), (*(b+u*.2), zz), .11, .14, W, 'beam0', seed=s, col=.7) for zz in (.05, high-.05)]
        while z < high-.1:
            h = g.uniform(.17, .30); t = g.uniform(-.02, .02); cut = ('sewn'[s] == window or s == 0 and window == 's') and 1.0 < z < 1.9; E = [(-.18-g.uniform(0, .2), L+.15+g.uniform(0, .25))] if not cut else [(-.15, L*.30), (L*.72, L+.2)]
            for p, q in E: g.random() > .05 and craft.member(m, (*(a+u*p+o*(.14+.02*(k % 2))), z+h/2), (*(a+u*q+o*(.14+.02*(k % 2))), z+h/2+t*2), .035, h-.012, W, f'board{k % 4}', seed=int(g.integers(999)), col=g.uniform(.70, 1.12))
            z += h; k += 1
        m.solid((*((a+b)/2+o*.12), high/2), (L, .14, high), math.atan2(u[1], u[0]))
    cover.boards(m, (-w/2, -d/2), (1, 0), (0, 1), w, d, .02, W); m.solid((0, 0, -.05), (w, d, .14))
    if roof:
        for k in range(round((w+1)/.26)): x = -w/2-.5+.26*k+.13; craft.member(m, (x, -d/2-.5, high+.18+g.uniform(0, .03)), (x+g.uniform(-.03, .03), d/2+.5+g.uniform(-.1, .2), high+.80), .255, .035, W, f'board{k % 4}', seed=k, col=g.uniform(.62, .95), up=(0, -.18, 1))
        [craft.member(m, (-w/2-.4, y, high+.18+.62*(y+d/2+.5)/(d+1)-.09), (w/2+.4, y, high+.18+.62*(y+d/2+.5)/(d+1)-.09), .11, .13, W, 'beam1', seed=3, col=.66) for y in (-d/2, 0, d/2)]
    q = [(-w*.22, -d/2-.18, 1.95), (w*.24, -d/2-.18, 1.95)]; [craft.member(m, (x, -d/2-.18, 1.95), (x, -d/2-.75, 1.55), .20, .03, W, f'board{i % 4}', seed=i, col=.9, up=(0, -.6, .8)) for i, x in enumerate(np.arange(-w*.2, w*.26, .205))]
    return T.tilt(m, *lean_)


def mole(line, wide=3.0, z=1.0, foot=-2.5, seed=0, posts=True):
    """A landing of great stones along a line, flagged on top, with mooring posts of oak and a few steps down to the water at its end."""
    m = Mesh(); g = rnd(seed, 451); L_ = [np.array(p, float) for p in line]
    for a, b in zip(L_, L_[1:]):
        L = float(np.linalg.norm(b-a)); u = (b-a)/L; o = np.array([-u[1], u[0]]); y = math.atan2(u[1], u[0]); Q = [(*(a+o*wide/2*-1), z), (*(b-o*wide/2), z), (*(b+o*wide/2), z), (*(a+o*wide/2), z)]; (lambda f_: f_(m, [tuple(p_[:2]) for p_ in (a+o*(wide/2-.37)*-1, b-u*.34-o*(wide/2-.37), b-u*.34+o*(wide/2-.37), a+o*(wide/2-.37))], z+.012))(__import__('stone').flagged); m.solid((*((a+b)/2), (z+foot)/2), (L, wide, z-foot), y)
        for s in (-1, 1):
            zz = z; k = 0
            while zz > foot+.1:
                h = g.uniform(.38, .54); x = -g.uniform(0, .5)
                while x < L: w = g.uniform(.7, 1.5); x0, x1 = max(x, 0), min(x+w, L); x += w; x1-x0 > .12 and block(m, (*(a+u*(x0+x1)/2+o*s*(wide/2-.14+.03*k+g.uniform(-.02, .03))), zz-h), (x1-x0-.012, .46, h-.01), yaw=y, seed=int(g.integers(999)), arris=.06, jag=.02, skip='' if k == 0 else 'tb', col=g.uniform(.76, 1.06)*WARM)
                zz -= h; k += 1
                if k > 5: break
        if posts:                                                           # posts: 1 or -1, the side of the line they stand on
            for x in np.arange(1., L, 3.4): p = a+u*x+o*(1 if posts is True else posts)*(wide/2+.05); works.pole(m, (*p, foot), (*p, z+.85), .13, W, seed=int(x*3), col=.7); craft.bind(m, (*p, z+.5), (0, 0, 1), .135, 4, F, .018)
        e = b+u*.0
    for i in range(5): block(m, (*(e+u*(.18+.34*i)), z-.26*(i+1)-.6), (.38, min(wide, 1.8), .6), yaw=y, seed=i, arris=.05, jag=.014, skip='b', col=g.uniform(.8, 1.)*WARM); m.solid((*(e+u*(.18+.34*i)), z-.26*(i+1)-.5), (.36, 1.8, 1.), y)
    a_, b_ = L_[-2], L_[-1]; u = (b_-a_)/np.linalg.norm(b_-a_); o = np.array([-u[1], u[0]]); y = math.atan2(u[1], u[0]); zz = z          # its end, toward the water, is built of the same stones
    for k in range(6):
        h_ = g.uniform(.40, .52); n_ = 3-k % 2; [block(m, (*(b_-u*.18+o*(i-(n_-1)/2)*wide/n_), zz-h_), (.46+.03*k, wide/n_-.012, h_-.01), yaw=y, seed=i+k*5, arris=.06, jag=.02, skip='' if k == 0 else 'tb', col=g.uniform(.76, 1.06)*WARM) for i in range(n_)]; zz -= h_
    return weathered(m, .3)


def drum(**k):
    """The workings' drum with every stone of its face cut and set: the lighthouse's tower, whole or torn."""
    from stone import faced_round
    m = T.drum(**{**k, 'proud': 0, 'cracks': 0})
    if k.get('crown') == 'broken':                                          # its torn edge is the ends of its own stones, right through the wall
        from stone import TONES
        Q = np.concatenate([np.asarray(p[0], float).reshape(-1, 3) for n in ('iwstone', 'iwbrick') for p in m.parts.get(n, [])]); r = k['r']; n_ = max(24, round(TAU*r/.30)); g = rnd(k.get('seed', 0), 441); R_ = np.hypot(Q[:, 0], Q[:, 1]); i_ = (np.arctan2(Q[:, 1], Q[:, 0]) % TAU/TAU*n_).astype(int) % n_; top = np.array([Q[(i_ == i) & (R_ > r*.94), 2].max(initial=0.) for i in range(n_)]); full = k['high']-.05
        for i in range(n_):
            lo = min(top[i-1], top[(i+1) % n_], top[i]-.02)
            if top[i] > full and lo > full: continue
            z = max(.2, lo-.16); end = top[i]+g.uniform(-.04, .16)
            while z < end-.08:
                h = min(g.uniform(.24, .36), end-z); cut = g.uniform(.38, .62); d = .98
                for a_, b_ in ((0, cut), (cut, 1)): block(m, P(TAU*(i+.5)/n_+g.uniform(-.012, .012), r-.02-d*(a_+b_)/2, z), (TAU*r/n_*g.uniform(1.02, 1.28), d*(b_-a_)-.01, h-.006), yaw=TAU*(i+.5)/n_+math.pi/2+g.uniform(-.06, .06), arris=.045, jag=.022, seed=int(g.integers(999)), skip='', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.62, .98))
                z += h
    return faced_round(m, k['r'], 1, k.get('seed', 0)+3, taper=k.get('taper', .985), top=k['high'], tol=.045, skip=((2.93, 3.34),) if k.get('band', True) else ())
