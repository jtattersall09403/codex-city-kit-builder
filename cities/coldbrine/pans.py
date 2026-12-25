"""The seven pans: the walls with their salt, the painted floors, the gates, the raked heaps, the crab's track and the well above them.

Every piece stands on its pan's own middle, x east and y north, z over the water. land.py says where the walls run and how high each water lies.
"""
import math

import numpy as np

import stock
from scipy.spatial import cKDTree
from shapely import contains_xy, distance, points
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

import land
import salt
from land import FLOORS, LEVEL, WALLS, ground
from stock import CRUST, FLOOR, O, OLD, ROPE, RUST, WALL, beam, board, craft, mesh, noise1, noise2, rand, tube, unit, wind

DEEP = .045                                                 # a finger
TOP = .20                                                   # a wall's top over its own water
# what the floor is, in the middle and where it is thin; the salt along the shore is white in every pan
TINT = [((.30, .62, .16), (.62, .80, .30)), ((.10, .50, .34), (.36, .74, .50)), ((.95, .15, .07), (1., .40, .20)), ((.46, .025, .05), (.80, .12, .12)), ((.95, .40, .38), (1., .66, .60)), ((.80, .79, .78), (1., .98, .94)), ((1., 1., 1.), (1., 1., 1.))]
GATES = [(8., 1), (2., 1), (12., 1), (6., 1), (-8., 1), (-20., 1), (-28., 1)]          # the easting of the gate in each pan's foot wall
MEND = (4, -1.5, 8.5)                                       # pan 4's foot wall, mended with timber between these eastings
MID = [np.array(f.centroid.coords[0]) for f in FLOORS]


def _path(i):
    """The wall's middle line with its arc length, its normal towards the pan, and which side of it lies the foot wall."""
    P = np.asarray(WALLS[i], float)
    if i == 0:
        P = P[:-1]
    T = np.roll(P, -1, 0)-np.roll(P, 1, 0) if i == 0 else np.gradient(P, axis=0)
    T = unit(T)
    n = np.stack([-T[:, 1], T[:, 0]], -1)
    q = P+n*1.4
    if contains_xy(FLOORS[i], q[:, 0], q[:, 1]).mean() < .5:
        n = -n
    if i == 0:
        P, n = np.r_[P, P[:1]], np.r_[n, n[:1]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return P, n, s


def gate_at(i):
    """Arc length, point and inward normal of the gate in pan i's foot wall."""
    P, n, s = _path(i)
    foot = np.abs(P[:, 1]-land.line(i+1, P[:, 0])) < .6
    k = np.where(foot)[0]
    k = k[np.argmin(np.abs(P[k, 0]-GATES[i][0]))]
    return s[k], P[k], n[k]


def step_up(i, s, L):
    """Where a wall comes to the one above it, its last metre stands half a step higher."""
    return 0. if i == 0 else (.23 if min(s, L-s) < 1.25 else 0.)


def top_at(i, s, L):
    return LEVEL[i]+TOP+.045*float(noise1(s*.45, i*7+1))+.018*float(noise1(s*1.9, i*7+2))+step_up(i, s, L)


def wall(i):
    M = mesh.Mesh()
    R = rand(f"wall{i}")
    P, n, s = _path(i)
    L = s[-1]
    gs, gp, gn = gate_at(i)
    st = list(np.linspace(0, L, max(8, round(L/.46))+1))
    fixed = [gs-.36, gs-.30, gs, gs+.30, gs+.36, *(() if i == 0 else (1.24, 1.27, L-1.27, L-1.24))]
    st = sorted([q for q in st if all(abs(q-f) > .22 for f in fixed)]+fixed)
    at = lambda q: np.array([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])])
    nt = lambda q: unit(np.array([np.interp(q, s, n[:, 0]), np.interp(q, s, n[:, 1])]))
    body, crust, tone, cuv, buv, cc = [], [], [], [], [], []
    gr, grown, flakes = np.random.default_rng(50+i), [], []
    hulls = []
    for k, q in enumerate(st):
        p, m = at(q), nt(q)
        e = 0. if i == 0 else min(q, L-q)
        same = 0. if i == 0 and k == len(st)-1 else q       # the ring closes on itself
        mend = i == MEND[0] and MEND[1] < p[0] < MEND[2] and abs(p[1]-land.line(i+1, p[0])) < .8
        w = .80+.14*float(noise1(same*.6, i*7+3))-.16*mend
        zt = top_at(i, same if i == 0 else q, L)-.05*mend
        notch = abs(q-gs) < .33
        if notch:
            zt = LEVEL[i]-.10
        out = p-m*(w/2+.10)
        zb = ground(*out)
        below = land.pan_of(*(p-m*1.3))
        if below is not None:
            zb = max(zb, LEVEL[below]-.30)
        zb = min(zb, zt-.12)
        lean = .10+.13*max(0., zt-zb)
        off = [(-(w/2+lean), zb-.35), (-(w/2+.06), zt-.10), (-(w/2-.02), zt-.015), (-.08, zt+.012), (w/2-.05, zt), (w/2+.02, zt-.07), (w/2+.09, LEVEL[i]-.35)]
        if notch:
            off = [(-(w/2+lean), zb-.35), (-(w/2+.02), zt-.05), (-(w/2-.03), zt), (-.08, zt), (w/2-.05, zt), (w/2+.02, zt-.03), (w/2+.09, LEVEL[i]-.35)]
        j = np.array([.04*float(noise1(q*2.3+h*5.1, i+40+h)) for h in range(7)])*(i == 0 and (q < 1 or q > L-1) and 0. or 1.)
        body.append([[*(p+m*(a+j[h])), z+(.0 if h in (0, 6) else j[h]*.35)] for h, (a, z) in enumerate(off)])
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(off), axis=0).T))]
        buv.append([(q/4., 1-(.1+v/4.)) for v in d])
        up = zt-LEVEL[i]
        tone.append([.42, .72, .92, .96, .9, .7, .55])
        hulls.append(([(p+m*(-(w/2+lean))), (p+m*(w/2+.12))], zb-.3, zt))
        # the salt: from the water's edge up the inner face, over the top, and as far across as it has crept; in places right over and down the outside
        foot = 0. if notch or mend else float(np.clip(.26+.30*float(noise1(same*1.15, i*7+11))+.16*float(noise1(same*3.7, i*7+12)), .05, .75))       # it runs out over the pan's floor in tongues: salt grows from the water up, and no shadow lies under it
        full = np.array([(w/2+.12+foot, (LEVEL[i]-DEEP if i < 6 else LEVEL[i])-(.16 if not foot else .045)), (w/2+.05, zt-.09), (w/2-.05, zt+.005), (0., zt+.012), (-(w/2-.02), zt-.012), (-(w/2+.07), zt-.12), (-(w/2+lean*.75), max(zb+.02, zt-.62))])
        for f, h in ((1, 5), (2, 4), (3, 3), (4, 2), (5, 1)):   # it lies on the stones as they are
            full[f] += (j[h], j[h]*.35)
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(full, axis=0).T))]
        creep = float(noise1(same*.9, i*7+5))+.6*float(noise1(same*2.7, i*7+6))
        reach = run[2]+(run[4]-run[2])*np.clip(.48+.42*creep, .08, 1.)
        tongue = np.clip((creep-.62)/.5, 0, 1)*(run[6]-run[4])
        reach = reach+tongue
        reach = max(run[1]+.05, reach+gr.uniform(-.13, .13)*(0 if i == 0 and (k == 0 or k == len(st)-1) else 1))      # its edge is ragged
        if notch or mend:
            reach = run[1]+.05
        t = np.array([0., .10, .22, .34, .46, .60, .74, .88, 1.])
        if notch or mend:
            rr = t*reach
        else:                                                # a row of corners on each edge of the wall, so that no stone comes through
            reach = max(reach, run[2]+.10)
            rr = np.r_[0, run[1]*.55, run[1], (run[1]+run[2])/2, run[2], run[2]+(reach-run[2])*np.array([.3, .6, .85, 1.])]
        q2 = np.stack([np.interp(rr, run, full[:, 0]), np.interp(rr, run, full[:, 1])], -1)
        N = np.gradient(q2, axis=0)
        N = np.stack([-N[:, 1], N[:, 0]], -1)/np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
        N = np.where((N[:, 1:] < -.3), -N, N)
        thick = max(.022, .054+.044*float(noise1(same*1.7, i*7+8))+.036*float(noise1(same*4.3, i*7+4)))*np.array([.2, 1., 1.25, 1.2, 1., .85, .75, .55, .0])
        edge = np.exp(-((rr-run[1])/.13)**2)*max(.0, .03+.07*float(noise1(same*1.35, i*7+9))+.06*float(noise1(same*3.9, i*7+10)))*(0 if notch else 1)          # the lip that hangs over the water
        bump = .022*np.sin(np.arange(9)*2.1+q*7.3+2*math.sin(q*2.9))*np.array([0, 1, 1, 1, 1, 1, 1, .6, 0])
        q2 = q2+N*(thick+bump+gr.uniform(-.010, .022, 9)*np.array([0, 1, 1, 1, 1, 1, 1, 1, 0]))[:, None]+np.stack([edge*.45, -edge*.6], -1)
        q2[-1] -= N[-1]*.012
        crust.append([[*(p+m*a), z] for a, z in q2])
        if not notch and not mend:
            for _ in range(1 if gr.random() < .85 else 0):   # grown knobs at the water and along the salt's own edge, and broken bits on the stones past it
                h = gr.choice((1, 1, 2, 5, 6, 7))
                v = q2[h]+(q2[h+1]-q2[h])*gr.random()
                o = p+m*v[0]+np.array([-m[1], m[0]])*gr.uniform(-.23, .23)
                grown.append(((*o, v[1]-.01), (*(m*N[h][0]), N[h][1]), gr.uniform(.035, .10)))
            if gr.random() < .5:
                v = np.array([np.interp(min(run[-1], reach+gr.uniform(.0, .22)), run, full[:, e]) for e in (0, 1)])
                if v[0] > -(w/2-.04):
                    o = p+m*v[0]+np.array([-m[1], m[0]])*gr.uniform(-.23, .23)
                    flakes.append((*o, v[1]-.004, gr.uniform(.04, .12)))
        cuv.append([(q/3., v/3.) for v in rr])
        cc.append([(.62, .60, .58), (.86, .85, .84), (1., 1., 1.), (1., 1., .99), (1., .99, .97), (.97, .95, .92), (.93, .90, .86), (.84, .80, .75), (.66, .61, .55)])
    B, C = np.array(body), np.array(crust)
    if i == 0:
        B[-1], C[-1] = B[0], C[0]
    for mat, G, UV, col in ((WALL, B, buv, tone), (CRUST, C, cuv, cc)):
        col = np.array(col)
        up = np.cross(G[:-1, 4]-G[:-1, 3], G[1:, 3]-G[:-1, 3])[:, 2].sum()        # grid's own winding makes the normal (next column) x (next row)
        M.grid(mat, G, np.array(UV), col, True, flip=bool(up < 0))
    salt.heads(M, grown, CRUST, i)
    salt.cubes(M, flakes, gr, CRUST, (1., .985, .96))
    # stones that stand out of the outer edge, no two alike, and some that have rolled to the foot
    q = 1.5
    while q < L-1.5:
        p, m = at(q), nt(q)
        zt = top_at(i, q, L)
        if abs(q-gs) > .8 and not (i == MEND[0] and MEND[1]-.4 < p[0] < MEND[2]+.4 and abs(p[1]-land.line(i+1, p[0])) < .8):
            a = R.uniform(.16, .30)
            stone(M, (*(p-m*(.31+R.uniform(-.03, .05))), zt-.07), (a*1.35, a, .10+R.uniform(0, .04)), R, R.uniform(.7, 1.))
            if R.random() < .12:
                f = p-m*R.uniform(.85, 1.3)
                if land.pan_of(*f) is None:
                    stone(M, (*f, ground(*f)-.02), (a*1.3, a*1.1, .2), R, .8)
        q += R.uniform(.7, 2.6)
    if i != 0:                                              # the ends run into the wall above: close them
        for k, sg in ((0, 1), (-1, -1)):
            ring = B[k][::sg]
            M.poly(WALL, ring, None, .6)
    for (a, z0, z1), (b, y0, y1) in zip(hulls, hulls[1:]):
        if abs(z1-y1) > .15:                                # at the notch and the step each side keeps its own height
            y1 = z1 = min(z1, y1)
        M.hull([(*p, z) for (c, d), lo, hi in ((a, z0, z1), (b, y0, y1)) for p in (c, d) for z in (lo, hi)])
    if i == MEND[0]:
        mended(M, i, at, nt, s, P, R)
    gate(M, i, gp, gn, R)
    c = MID[i]
    return moved(M, (-c[0], -c[1], 0))


def moved(M, d):
    out = mesh.Mesh()
    out.add(M, d)
    return out


def stone(M, c, size, R, col=.85, mat=WALL):
    """A fieldstone: a dozen crooked faces."""
    c = np.asarray(c, float)
    a = R.uniform(0, 3)
    k = 6
    rings = []
    for h, r in ((-.5, .8), (.05, 1.), (.75, .82), (1., .45)):
        rings.append([c+[math.cos(a)*x-math.sin(a)*y, math.sin(a)*x+math.cos(a)*y, h*size[2]+R.uniform(-.012, .012)] for x, y in ((size[0]*r*math.cos(t)*R.uniform(.85, 1.15), size[1]*r*math.sin(t)*R.uniform(.85, 1.15)) for t in np.linspace(0, math.tau, k+1)[:-1])])
    G = np.array(rings)
    G = np.concatenate([G, G[:, :1]], 1)
    u = R.random()
    UV = np.array([[(u+j*size[0]/4., u+h*.05) for j in range(k+1)] for h in range(4)])
    M.grid(mat, G, UV, np.array([.5, .85, 1., 1.])[:, None].repeat(k+1, 1)*col, False)
    M.poly(mat, G[-1, :-1], None, col)


def mended(M, i, at, nt, s, P, R):
    """Boards on stakes, where a length of this wall went and was never built again in stone."""
    foot = np.abs(P[:, 1]-land.line(i+1, P[:, 0])) < .8
    k = np.where(foot & (P[:, 0] > MEND[1]) & (P[:, 0] < MEND[2]))[0]
    a, b = s[k[0]], s[k[-1]]
    zt = LEVEL[i]+TOP
    q = np.linspace(a, b, 7)
    o = lambda v, d: at(v)-nt(v)*d
    base = lambda v: LEVEL[i+1]-.35
    for v in q:
        p = o(v, .56)
        g = base(v)
        t = np.array([*(p+nt(v)*R.uniform(.02, .10)), zt+R.uniform(.10, .42)])
        beam(M, (*(p-nt(v)*.10), g-.4), t, .13, .11, R, arris=.012)
        wind(M, (*(p+nt(v)*.0), zt+.0), (0, 0, 1), .17, .15, 3, .013, ROPE)
    for v0, v1 in zip(q, q[1:]):
        z = LEVEL[i+1]+.02
        while z < zt+.02:
            h = R.uniform(.17, .23)
            u = unit(np.r_[nt((v0+v1)/2), 0])
            A, B = np.r_[o(v0-.06, .46), z+h/2+R.uniform(-.02, .02)], np.r_[o(v1+.07, .46), z+h/2+R.uniform(-.02, .02)]
            craft.member(M, A, B, .035, h-.012, O, f"board{R.randrange(4)}", col=R.uniform(.6, .95), seed=R.randrange(99), arris=.006)
            z += h
    for v0, v1 in zip(q[::2], q[2::2]):                      # the walk along its top
        for d in (.17, -.08):
            board(M, np.r_[o(v0-.1, d), zt+.02+R.uniform(0, .012)], np.r_[o(v1+.1, d), zt+.02+R.uniform(0, .012)], .235, .042, R, arris=.006)


def gate(M, i, p, m, R):
    """Two posts, a sill trough that throws the brine clear of the stones, a board that slides between them, and a plank to walk over."""
    t = np.array([-m[1], m[0]])
    L = LEVEL[i]
    q = lambda along, inn, z: np.array([*(p+t*along+m*inn), z])
    below = LEVEL[i+1] if i < 6 else ground(*(p-m*1.4))
    for s in (-1, 1):
        for inn, h in ((.34, .62+R.uniform(-.05, .08)), (-.42, .30)):
            craft.member(M, q(s*.33, inn, L-.45 if inn > 0 else min(below-.25, L-.4)), q(s*(.33+R.uniform(-.01, .02)), inn+R.uniform(-.02, .02), L+TOP+h), .12, .12, O, "beam0", up=(*m, 0), col=R.uniform(.6, .85), arris=.01, seed=i*3+s)
        craft.member(M, q(s*.285, .40, L-.03), q(s*.285, -.75, L-.09), .03, .20, O, "board1", col=.6, seed=i+s)          # the trough's sides
    craft.member(M, q(0, .40, L-.12), q(0, -.80, L-.18), .56, .035, O, "board2", col=.5, seed=i)
    craft.member(M, q(-.47, .34, L+TOP+.50), q(.47, .34, L+TOP+.50), .10, .10, O, "beam1", col=.8, seed=i)
    lift = (.02, .16, .03, .02, .14, .02, .10)[i]                                                                           # some stand open a hand
    craft.member(M, q(0, .27, L-.10+lift), q(0, .27, L+.30+lift), .52, .034, O, f"board{i % 4}", up=(*m, 0), col=.75, seed=i+9)
    craft.member(M, q(0, .235, L+.10+lift), q(0, .235, L+TOP+.74+lift*.6), .07, .035, O, "edge", up=(*m, 0), col=.9, seed=i)
    craft.pin(M, q(0, .20, L+TOP+.56), q(0, .30, L+TOP+.56), .014, RUST, "worn", sides=5)
    for d in (.10, -.17):
        board(M, q(-.72, d, L+TOP+.035), q(.72, d+R.uniform(-.02, .02), L+TOP+.035), .25, .045, R, arris=.007)
    # the salt the drip has built under the lip, to the floor below
    rr = rand(f"drip{i}")
    zt = L-.20
    H = max(.12, zt-below)
    A = np.linspace(-.42*math.pi, .42*math.pi, 8)
    base = q(0, -.46, below-.05)
    G = np.array([[base-np.r_[m, 0]*(r*math.cos(a)*(.85+.25*rr.random()))+np.r_[t, 0]*r*1.15*math.sin(a)+[0, 0, h] for a in A] for h, r in ((0, .62), (.05+H*.10, .46), (.05+H*.38, .30), (.05+H*.75, .22), (.05+H, .10))])
    UV = np.array([[(j*.05, h*.08) for j in range(8)] for h in range(5)])
    up = np.cross(G[0, 4]-G[0, 3], G[1, 3]-G[0, 3]) @ -np.r_[m, -.2]
    M.grid(CRUST, G, UV, .98, True, flip=bool(up < 0))
    M.hull([q(a, d, z) for a in (-.72, .72) for d in (-.30, .24) for z in (L-.1, L+TOP+.055)])


def shade(i, x, y):
    """The colour of the floor there."""
    d = distance(LineString(FLOORS[i].exterior.coords), points(x, y))
    deep, thin = (np.array(c) for c in TINT[i])
    a = noise2(x*.30, y*.55, i*5+1)+.6*noise2(x*.9, y*1.2, i*5+2)
    k = np.clip(.5+.55*a, 0, 1)[..., None]
    C = deep*(1-k)+thin*k
    streak = np.clip(noise2(x*.5+y*.2, y*2.2, i*5+3)-.35, 0, 1)[..., None]           # salt that the wind has drawn into lines
    C = C*(1-.38*streak)+.95*.38*streak
    shore = np.clip(1.35-(d-.45+.35*noise2(x*1.1, y*1.1, i*5+4))/.75, 0, 1)[..., None]
    C = C*(1-shore)+np.array((1., .985, .96))*shore
    return C


def track():
    """Where the crab has walked: its middle line over the white pan, over the wall at the west, to the hollow."""
    h = np.array(land.HOLLOW["at"])
    from stock import curve
    y1 = float(land.line(6, -11.))
    return curve([(-11.2, y1-.9), (-15., 12.2), (-21.5, 11.6), (-28.5, 8.6), (-35.5, 9.2), (-41., 8.2), (-46., 6.6), tuple(h)], 12)


def marks():
    """The holes: x, y, half width, and which way the leg came in. Two rows 1.4 m apart, a pair of points at each stride."""
    T = LineString(track())
    out = []
    g = np.random.default_rng(3)
    for side in (-1, 1):
        s = .3+(side > 0)*.42
        while s < T.length:
            a, b = T.interpolate(s), T.interpolate(min(T.length, s+.1))
            t = unit((b.x-a.x, b.y-a.y))
            n = np.array([-t[1], t[0]])
            for k, (da, dn) in enumerate(((0, 0), (.24, .17))):
                p = np.array([a.x, a.y])+t*(da+g.normal(0, .03))+n*side*(.70+dn*.9+g.normal(0, .02))
                out.append((*p, .085-.022*k+g.uniform(-.008, .008), math.atan2(n[1]*side, n[0]*side)))
            s += .86+g.uniform(-.05, .05)
    return out


def floor_z(i, x, y):
    if i < 6:
        return LEVEL[i]-DEEP+.012*noise2(x*1.3, y*1.3, i+60)
    return LEVEL[6]+.045+.055*noise2(x*.33, y*.45, 66)+.018*noise2(x*1.6, y*1.6, 67)      # the white pan is dry but where it dips


def floor(i):
    M = mesh.Mesh()
    F = FLOORS[i]
    inner = F.buffer(-1.0)
    c = MID[i]
    x0, y0, x1, y1 = F.bounds
    size = .85 if i < 6 else .75
    holes = [(x, y, r, a) for x, y, r, a in marks() if i == 6 and inner.contains(Point(x, y)) and Point(x, y).distance(inner.exterior) > .2]
    ring = lambda x, y, r, a, k=1.: [(x+r*k*(1.25*math.cos(t)*math.cos(a)-.85*math.sin(t)*math.sin(a)), y+r*k*(1.25*math.cos(t)*math.sin(a)+.85*math.sin(t)*math.cos(a))) for t in np.linspace(0, math.tau, 9)[:-1]]
    H = [Polygon(ring(*h, 1.75)) for h in holes]
    tree = cKDTree([h[:2] for h in holes]) if holes else None
    import mapbox_earcut as earcut
    tris = []
    for region in (inner, F.difference(inner)):
        a = x0
        while a < x1:
            b = y0
            while b < y1:
                q = box(a, b, a+size, b+size)
                if region.intersects(q):
                    g = q if region.contains(q) else region.intersection(q)
                    if tree is not None:
                        for k in tree.query_ball_point((a+size/2, b+size/2), 1.0):
                            g = g.difference(H[k])
                    for part in getattr(g, "geoms", [g]):
                        if part.geom_type != "Polygon" or part.area < 1e-4:
                            continue
                        rings = [np.array(part.exterior.coords)[:-1], *[np.array(r.coords)[:-1] for r in part.interiors]]
                        V = np.concatenate(rings)
                        t = earcut.triangulate_float64(V, np.cumsum([len(r) for r in rings]).astype("uint32")).reshape(-1, 3)
                        tris.append(V[t])
                b += size
            a += size
    T = np.concatenate(tris)
    cr = (T[:, 1, 0]-T[:, 0, 0])*(T[:, 2, 1]-T[:, 0, 1])-(T[:, 1, 1]-T[:, 0, 1])*(T[:, 2, 0]-T[:, 0, 0])
    T = np.where((cr < 0)[:, None, None], T[:, ::-1], T)

    def put(mat, T2, dz, C):
        x, y = T2[..., 0], T2[..., 1]
        Z = floor_z(i, x, y)+dz
        e = .15
        N = unit(np.stack([-(floor_z(i, x+e, y)-floor_z(i, x-e, y))/(2*e), -(floor_z(i, x, y+e)-floor_z(i, x, y-e))/(2*e), np.ones_like(x)], -1))
        k = mesh.TILE[mat]
        M.tris(mat, np.stack([x-c[0], y-c[1], Z], -1), np.stack([x/k, y/k], -1), C, N)
    if i < 6:
        put(FLOOR, T, 0., shade(i, T[..., 0], T[..., 1]))
    else:
        Z = floor_z(i, T[..., 0], T[..., 1])
        wet = np.clip((LEVEL[6]+.05-Z+.05*noise2(T[..., 0]*2.1, T[..., 1]*2.1, 71))/.26, 0, 1)[..., None]**1.3
        put(CRUST, T, 0., (1-wet)*np.array((1., .995, .98))+wet*np.array((.66, .60, .56)))
    for (x, y, r, a) in holes:                              # a clean pointed pit with the salt pushed up round it, deeper on the side the leg leaned to
        z = float(floor_z(6, x, y))
        d = np.array([math.cos(a), math.sin(a)])
        gm = np.random.default_rng(int(abs(x)*1000+abs(y)*77))
        R3 = [(ring(x, y, r, a, 2.1), 0.), (ring(x, y, r, a, 1.45), .017), (ring(x, y, r, a, 1.08), .010), (ring(x-d[0]*r*.18, y-d[1]*r*.18, r, a, .74), -.055), (ring(x-d[0]*r*.5, y-d[1]*r*.5, r, a, .36), -.125)]
        push = gm.uniform(.1, 1.5, 8)                        # pushed up here, broken down there: no two alike
        G = np.array([[(px-c[0]+(gm.normal(0, .009) if n else 0), py-c[1]+(gm.normal(0, .009) if n else 0), (float(floor_z(6, px, py)) if n == 0 else z+h*(push[e] if n < 3 else 1))) for e, (px, py) in enumerate(P)] for n, (P, h) in enumerate(R3)])
        G = np.concatenate([G, G[:, :1]], 1)
        out_ = [1., .86, .74, .60, .42]                      # the picture runs down the sides as it lies on the top, so that nothing is drawn out
        th = np.linspace(0, math.tau, 9)
        u = np.array([[((x+k*.17*math.cos(q))/3., (y+k*.17*math.sin(q))/3.) for q in th] for k in out_])
        M.grid(CRUST, G, u, np.array([1., 1.04, .92, .62, .40])[:, None].repeat(9, 1), True, flip=False)
        tip = np.array([x-c[0]-d[0]*r*.8, y-c[1]-d[1]*r*.8, z-.165])
        for k in range(8):
            M.tris(CRUST, [G[4, k], G[4, k+1], tip], [u[4, k], u[4, k+1], (x/3., y/3.)], [[.40]*3, [.40]*3, [.24]*3])
    # what carries a walker: one flat block a strip
    a = x0
    while a < x1:
        g = F.intersection(box(a, y0, min(a+2., x1), y1))
        for part in getattr(g, "geoms", [g]):
            if part.geom_type == "Polygon" and part.area > .3:
                z = LEVEL[i]-DEEP if i < 6 else LEVEL[6]+.04
                M.hull([(u-c[0], v-c[1], z-d) for u, v in list(part.convex_hull.exterior.coords)[:-1] for d in (0., .20)])      # as slanted as the pan's own edge
        a += 2.
    return M


def heap(seed):
    """Salt raked up to drain: a cone that has slumped, its foot wet."""
    M = mesh.Mesh()
    R = rand(f"heap{seed}")
    h, r = (.62, .70, .48, .30)[seed], (.80, .92, .74, .86)[seed]
    n = 19
    A = np.linspace(0, math.tau, n)
    g = np.random.default_rng(seed+20)
    lob = 1+.13*np.sin(2*A+seed*1.7)+.08*np.sin(3*A+seed)+.05*np.sin(7*A+seed*2)
    cut = 1-.30*np.exp(-((A-2.2-seed)/.42)**2)                # where the shovel has been in it
    top = np.array([.10*math.cos(seed*2.), .10*math.sin(seed*2.+1)])
    G = []
    for t, q in ((-.10, 1.34), (.015, 1.20), (.09, .98), (.26, .80), (.47, .60), (.68, .40), (.87, .20), (1., .03)):       # its foot has slumped out flat
        j = 1+g.uniform(-.055, .055, n)
        rr = r*q*(lob if q > .5 else 1+(lob-1)*q)*(cut if .1 < t < .95 else 1.)*j
        G.append(np.stack([rr*np.cos(A)+top[0]*max(t, 0), rr*np.sin(A)+top[1]*max(t, 0), h*(t+(g.uniform(-.025, .025, n) if .05 < t < 1 else np.zeros(n)))], -1))
    G = np.array(G)
    G[:, -1] = G[:, 0]
    M.grid(CRUST, G, G[..., :2]/1.6+seed*.3, np.array([.80, .90, .92, .95, .98, 1., 1., 1.])[:, None].repeat(n, 1), True)
    for _ in range(16):                                     # lumps that rolled off it
        a, d = R.uniform(0, 6.28), r*R.uniform(.9, 1.35)
        q = R.uniform(.03, .075)
        salt.cubes(M, [(d*math.cos(a), d*math.sin(a), -.01, q*1.8)], g, CRUST, (1., .985, .96))
    M.hull([(r*.8*math.cos(a), r*.8*math.sin(a), 0) for a in A[::2]]+[(0, 0, h*.8)])
    return M


def heaps():
    """The rows on the white pan, clear of the track and of the gate."""
    T = LineString(track())
    g = np.random.default_rng(9)
    out = []
    for row, y0 in enumerate((13.6, 6.2)):
        for k in range(12):
            x = -38.+k*2.55+g.uniform(-.2, .2)
            y = y0+.055*(x-5)*.6+g.uniform(-.2, .2)
            p = Point(x, y)
            if FLOORS[6].buffer(-2.0).contains(p) and T.distance(p) > 1.9:
                out.append((x, y, int(g.integers(0, 3)) if k % 5 != 3 else 3, g.uniform(0, 6.28)))
    return out


def well():
    """The old well above the top pan: a ring of stones worn low, a windlass on two posts, and the trough that takes the brine to the first pan."""
    M = mesh.Mesh()
    R = rand("well")
    x, y = land.WELL
    g = max(ground(x+a, y+b) for a in (-1.2, 1.2) for b in (-1.2, 1.2))
    lo = min(ground(x+a, y+b) for a in (-1.5, 0, 1.5) for b in (-1.5, 0, 1.5))
    A = np.linspace(0, math.tau, 19)
    prof = [(1.42, lo-g-.4), (1.34, .30), (1.28, .56), (1.15, .62), (.92, .60), (.84, .50), (.82, -.6), (.82, -2.2)]
    G = np.array([[(r*(1+.035*math.sin(5*a+h*3)+.02*math.sin(9*a))*math.cos(a), r*(1+.03*math.cos(4*a+h))*math.sin(a), h+(.05*math.sin(3*a+1) if .2 < h else 0)) for a in A] for r, h in prof])
    G[:, -1] = G[:, 0]
    M.grid(WALL, G, np.array([[(a*1.3/4., h/4.+k*.02) for a in A] for k, (r, h) in enumerate(prof)]), np.array([.55, .85, 1., 1., .9, .6, .35, .15])[:, None].repeat(19, 1), True)
    M.poly(WALL, [(.83*math.cos(a), .83*math.sin(a), -1.6) for a in A[:-1]], None, (.03, .035, .04))
    for a in np.linspace(0, math.tau, 13)[:-1]+.2:
        stone(M, (1.1*math.cos(a), 1.1*math.sin(a), .55), (.24, .17, .14), R, R.uniform(.75, 1.))
    for s in (-1, 1):
        craft.member(M, (s*1.12, .1, .2), (s*1.05, .0, 1.75), .15, .15, O, "beam0", col=.8, arris=.012, seed=3+s)
    from lite import hoist
    stock.drum(M, (-1.2, 0, 1.55), (1.2, 0, 1.55), .10, O, "beam1", (ROPE, "rope"), 7, .018)
    for s in (-1, 1):
        craft.member(M, (s*1.22, -.30, 1.55), (s*1.22, .30, 1.55), .05, .06, O, "edge", col=.9)
    craft.rope(M, craft.smooth_path([(.12, .115, 1.55), (.12, .10, .3), (.13, .08, -1.6)], .5), .016, ROPE, sides=5)
    # the trough, on two crossed legs, to the first pan
    d = unit(np.array([MID[0][0]-x+2, MID[0][1]-y]))
    e = 1.0
    while land.pan_of(x+d[0]*e, y+d[1]*e) is None:
        e += .1
    e += .9
    a, b = np.array([*(d*.75), .72]), np.array([*(d*e), LEVEL[0]+TOP+.22-g])
    n = np.array([-d[1], d[0], 0])
    craft.member(M, a, b, .34, .035, O, "board0", col=.7)
    for s in (-1, 1):
        craft.member(M, a+n*s*.17+[0, 0, .09], b+n*s*.17+[0, 0, .09], .032, .22, O, f"board{1+(s > 0)}", col=.85, seed=s+4)
    for t in (.35, .8):
        p = a+(b-a)*t
        z = ground(x+p[0], y+p[1])-g if land.pan_of(x+p[0], y+p[1]) is None else LEVEL[0]-.3-g
        for s in (-1, 1):
            craft.member(M, (*(p[:2]+n[:2]*s*.34), z-.3), (*(p[:2]-n[:2]*s*.20), p[2]+.12), .07, .07, O, "edge", col=.8)
    M.solid((0, 0, .1), (2.4, 2.4, 1.0))
    M.g = g
    return M


def steps(M, x, y, d, z0, z1, R, wide=1.3):
    """Two or three flat stones up to a wall's top, coming in along d."""
    n = max(1, math.ceil((z1-z0)/.30)-1)
    t = np.array([-d[1], d[0]])
    for k in range(n):
        h = z0+(z1-z0)*(k+1)/(n+1)
        p = np.array([x, y])-np.array(d)*(.62+(n-1-k)*.36)
        q = [(-wide/2, -.24), (wide/2*R.uniform(.8, 1.), -.26), (wide/2, .30), (-wide/2*R.uniform(.85, 1.), .30)]
        ring = [np.array([*(p+t*a+np.array(d)*b), h+R.uniform(-.008, .008)]) for a, b in q]
        low = [r-[0, 0, h-z0+.35] for r in ring]
        if np.cross(ring[1]-ring[0], ring[2]-ring[1])[2] < 0:
            ring, low = ring[::-1], low[::-1]
        M.poly(WALL, ring, None, 1.)
        for i in range(4):
            j = (i+1) % 4
            M.quad(WALL, low[i], low[j], ring[j], ring[i], None, .75)
        M.hull(ring+low)


STAIRS = [(6, "east"), (6, "foot"), (0, "top"), (3, "east"), (1, "east")]


def ways():
    """Stones to climb by: from the road on to the white pan's wall and two others, from the yard, and at the top."""
    M = mesh.Mesh()
    R = rand("ways")
    for i, where in STAIRS:
        P, n, s = _path(i)
        if where == "east":
            k = int(np.argmax(P[:, 0]-.2*np.abs(P[:, 1]-(land.LINES[i]+land.LINES[i+1])/2)))
        elif where == "foot":
            k = int(np.argmin(np.hypot(P[:, 0]+17., P[:, 1]-3.)))
        else:
            k = int(np.argmin(np.hypot(P[:, 0]-22., P[:, 1]-90.)))
        p, m = P[k], n[k]
        z1 = top_at(i, s[k], s[-1])
        z0 = ground(*(p-m*1.1))
        if z1-z0 > .30:
            steps(M, *p, m, z0, z1, R)
    return M


def waters():
    return [(LEVEL[i], list(orient(F).exterior.coords)[:-1]) for i, F in enumerate(FLOORS)]


def pieces():
    out = {}
    for i in range(7):
        out[f"PanWall{i+1}"] = wall(i)
        out[f"PanFloor{i+1}"] = floor(i)
    for k in range(4):
        out[f"Heap{'ABCD'[k]}"] = heap(k)
    out["Well"], out["PanSteps"] = well(), ways()
    return out


def site():
    out = []
    for i in range(7):
        out += [(f"PanWall{i+1}", *MID[i], 0., 0., 1.), (f"PanFloor{i+1}", *MID[i], 0., 0., 1.)]
    for x, y, k, a in heaps():
        out.append((f"Heap{'ABCD'[k]}", x, y, a, float(floor_z(6, x, y)), 1.))
    x, y = land.WELL
    out += [("Well", x, y, 0., max(ground(x+a, y+b) for a in (-1.2, 1.2) for b in (-1.2, 1.2)), 1.), ("PanSteps", 0., 0., 0., 0., 1.)]
    return out


def work_spots():
    """Where two diggers rake: on the white pan by its rows, and on the wall's foot in the pan above it."""
    return [((-25.5, 12.6, LEVEL[6]+.05), (-25.5, 14.5)), ((-12., 26.3, LEVEL[5]-DEEP), (-14., 28.))]


if __name__ == "__main__":
    n = 0
    for k, m in pieces().items():
        n += m.count
        print(k, m.count, len(m.boxes), len(m.hulls))
    print(n, len(marks()), "marks", len(heaps()), "heaps")
