"""Towers of Velothi stone, and what stands on, hangs from and joins them.

A tower is a run of storeys. Every storey is 4 m high and .4 m narrower at its head than at its foot, so any storey of width w carries the one of width w-.4:
a small tower is the upper part of a great one. Widths that places use: 9.6, 8.0, 6.4 at the foot.

    storey(9.6, "SDAS")      the four sides as letters, south, east, north, west:
                             P plain   A blind arch with a name stone   S slit with red glass   W window behind bronze   D doorway   N niche with a shelf
    claw(9.6, 5)             the buttress of one corner, over five storeys and past the roof
    head(7.6, "dome")        dome, shells (a terrace), open (never finished), fallen, hook
    lip(), leaf(), span(9)   the stone step under a high door; the bronze door; the arch from a roof to the next door
    stack(...)               a whole tower as placements of these
"""
from vs_stock import *  # noqa: F401,F403
from vs_stock import WALL, TRIM, METAL, LAMP, FLOOR, BRZ, CUT, Face, LineString, Mesh, Polygon, block, box, craft, curve, damp, egg, faced, inset, math, np, parts, ragged, rand, row, sh, strip, sweep, tube, unit

H = 4.
STEP = .4
DOOR = (1.5, 2.7)                                           # the one doorway: widest, height
GATE = (2.4, 3.7)


def square(w):
    a = w/2
    return np.array([(-a, -a), (a, -a), (a, a), (-a, a)])


def faces(w, h=H, step=STEP, z=0.):
    lo, hi = square(w), square(w-step*h/H)
    return [Face((*lo[i], z), (*lo[(i+1) % 4], z), (*hi[i], z+h), (*hi[(i+1) % 4], z+h)) for i in range(4)]


def surround(m, f, o, w=.26, out=.10, band="web", notch=True):
    parts.band(m, f, o, w, out, TRIM, strip(band), skipbase=notch, col=1.05)
    # the inner edge of the raised stone, from its face back to the wall
    q = np.roll(o, -1, 0) if notch else o
    for a, b in zip(q[:-1] if notch else q, q[1:] if notch else np.roll(q, -1, 0)):
        P = [f.at(*a, out), f.at(*b, out), f.at(*b), f.at(*a)]
        d = math.dist(a, b)/2
        m.quad(TRIM, *P, [(0, row("plain", .1)), (d, row("plain", .1)), (d, row("plain", .4)), (0, row("plain", .4))], .8)


def side(m, f, kind, R, tint, z0=.0, lamp=True):
    """One face of a storey."""
    mid, holes = f.L/2, []
    wide = f.L > 6.8
    if kind == "D":
        o = egg(mid, z0, *DOOR)
        holes.append(o)
        parts.opening(m, f, o, .42, TRIM, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.75, inner=.35)
        m.parts[METAL][-1] = tuple(v*.12 if i == 2 else v for i, v in enumerate(m.parts[METAL][-1]))
        surround(m, f, o, .30, .14)
        n = egg(mid, z0+3.02, .66, .50, foot=.9)
        parts.band(m, f, n, .02, .12, TRIM, strip("plain"), skipbase=False, col=1.)
        m.poly(TRIM, f.at(n[:, 0], n[:, 1], .12), np.stack([n[:, 0]/2+.1, row("web", .5)+(n[:, 1]-z0-3.27)/2*.98], 1), 1.1)
    if kind in "AS" or kind == "W" or kind == "N":
        S = [mid-f.L*.24, mid+f.L*.24] if wide and kind in "AS" else [mid]
        for s in S:
            w, t, b = {"A": (1.7, 3.0, .42), "S": (1.7, 3.0, .42), "W": (1.5, 2.3, .95), "N": (1.6, 2.0, .85)}[kind]
            o = egg(s, b, w, t)
            holes.append(o)
            deep = {"A": .24, "S": .24, "W": .42, "N": .62}[kind]
            I = f.at(o[:, 0], o[:, 1], -deep)
            parts.opening(m, f, o, deep, TRIM, back=False, col=.8, inner=.5)
            if kind == "S":
                # Cut from the back of the recess, with a continuous cast lip.
                # Starting at the storey's front leaves a projecting hollow tube.
                q = egg(s, b+.65, .40, 1.42, foot=.72, n=3)
                seat = Face(*(p-f.out*deep for p in (f.bl, f.br, f.tl, f.tr)))
                m.poly(WALL, I, None, .76, [seat.at(q[:, 0], q[:, 1])])
                edge = (BRZ.v("strap", .98), BRZ.v("strap", .02))
                parts.band(m, seat, q, .082, .04, METAL, edge, skipbase=False, col=1.12)
                lip = Face(*(p+f.out*.04 for p in (seat.bl, seat.br, seat.tl, seat.tr)))
                parts.opening(m, lip, q, .095, TRIM, backmat=LAMP,
                              rect=lambda uv: uv*np.ptp(q, 0), col=.88, inner=.62)
            elif kind == "A":
                m.poly(WALL, I, None, .66)
                c = [f.at(s+x, b+y, -deep+.05) for x, y in ((-.55, .95), (.55, .95), (.55, 1.51), (-.55, 1.51))]
                u = R.uniform(0, .5)
                m.quad(TRIM, *c, [(u, row("names", 1)), (u+.55, row("names", 1)), (u+.55, row("names")), (u, row("names"))], 1.05)
                for p, q in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    k = [c[p], c[p]-f.out*.05, c[q]-f.out*.05, c[q]]
                    m.quad(TRIM, *k, [(0, row("plain", .3)), (.02, row("plain", .3)), (.02, row("plain", .6)), (0, row("plain", .6))], .8)
            elif kind == "W":
                m.poly(LAMP, I, np.stack([(o[:, 0]-s)*1.6, o[:, 1]*1.6], 1), 1.)
                for x in (-.44, 0, .44):                    # the bronze before the glass
                    t1 = .52*t+.48*t*math.sqrt(max(0, 1-(x/(w/2))**2))
                    craft.member(m, f.at(s+x, b, -.20), f.at(s+x, b+t1, -.20), .05, .05, BRZ, "bar", arris=0., up=f.out)
                for y in (.7, 1.45):
                    craft.member(m, f.at(s-w*.48, b+y, -.20), f.at(s+w*.48, b+y, -.20), .05, .05, BRZ, "bar", arris=0., up=f.out)
            else:
                m.poly(WALL, I, None, .5)
                for y in (.0, .95):
                    craft.member(m, f.at(s-w*.5, b+y, -.31), f.at(s+w*.5, b+y, -.31), .60, .09, craft.Stock(TRIM, dict(a=(CUT["plain"][0], CUT["plain"][1]), end=CUT["plain"]), 2., "stone"), "a", arris=0., col=.95)
            surround(m, f, o, .20, .07, "rib" if kind != "W" else "names", notch=False)
            craft.member(m, f.at(s-w*.52, b-.08, .02), f.at(s+w*.52, b-.08, .02), .34, .16, craft.Stock(TRIM, dict(a=CUT["plain"], end=CUT["plain"]), 2., "stone"), "a", arris=.02, col=1.05)
    faced(m, f, WALL, None, holes, (.5, 1.5), tint=tint, turn=R.uniform(0, 1))


def storey(w, sides="AAAA", band="rib", foot=False, seed=0):
    """One storey. band: what runs round its head (None: nothing). foot: it stands in the earth: a plinth, and damp."""
    m, R = Mesh(), rand(f"storey{w}{sides}{seed}")
    tint = damp(0., 1.8) if foot else None
    F = faces(w)
    for f, k in zip(F, sides):
        side(m, f, k, R, tint)
    if foot:
        for i, (f, k) in enumerate(zip(F, sides)):          # two courses of great blocks, broken by a door
            gap = [(f.L/2-DOOR[0]/2-.34, f.L/2+DOOR[0]/2+.34)] if k == "D" else []
            for y0, y1, o in ((-.6, .42, .30), (.42, .80, .16)):
                E = [(-o, f.L+o)] if not gap else [(-o, gap[0][0]), (gap[0][1], f.L+o)]
                for a, b in E:
                    P = lambda s, y, d: f.bl+(f.br-f.bl)*(s/f.L)+np.array([0, 0, y])+f.out*d
                    # The stepped plinth projects beyond the tapered hull.
                    # A foot can reach either course from adjoining rubble.
                    m.solid(P((a+b)/2, (y0+y1)/2, (o-.07)/2), (b-a, o+.07, y1-y0), f.yaw())
                    c = [P(a, y0, o), P(b, y0, o), P(b, y1-.07, o), P(a, y1-.07, o)]
                    e = [P(a, y1-.07, o), P(b, y1-.07, o), P(b, y1, o-.07), P(a, y1, o-.07)]
                    t = [P(a, y1, o-.07), P(b, y1, o-.07), P(b, y1, -.05), P(a, y1, -.05)]
                    for Q, k_, col in ((c, (.95, .1), .62), (e, (.3, .1), 1.05), (t, (.6, .2), .8)):
                        u0, u1 = a/2, b/2
                        m.quad(TRIM, *Q, [(u0, row("plain", k_[0])), (u1, row("plain", k_[0])), (u1, row("plain", k_[1])), (u0, row("plain", k_[1]))], col)
                    for s, q in ((a, -1), (b, 1)):
                        if gap and s in gap[0]:
                            Q = [P(s, y0, o), P(s, y0, 0), P(s, y1, 0), P(s, y1, o)]
                            m.quad(TRIM, *(Q if q > 0 else Q[::-1]), [(0, row("plain", .9)), (.15, row("plain", .9)), (.15, row("plain", .2)), (0, row("plain", .2))], .8)
    if band:
        t, o = TALLS[band], .13
        parts.ringstrip(m, square(w-STEP), H-t, H, o, TRIM, strip(band), col=1.08, back=.06)
    a, b = w/2, (w-STEP)/2
    if "D" not in sides:
        m.hull([(x*q, y*q, z) for q, z in ((a, -.6 if foot else 0.), (b, H)) for x in (-1, 1) for y in (-1, 1)])
    else:
        # Leave the reveal clear all the way to the bronze leaf. Each
        # return closes against the inset core, including the corner mitres.
        j=DOOR[0]/2
        z0=-.6 if foot else 0.
        for i,kind in enumerate(sides):
            face=F[i]
            t=unit(face.br-face.bl)
            out=np.cross(t,Z_)
            for a0,a1,deep in ((-1,1,0.),) if kind!="D" else ((-1,0,0.),(0,1,0.),(0,0,.42)):
                points=[]
                for z,q in ((z0,a),(H,b)):
                    for y in (q-.56,q-deep):
                        for x in (a0*y if a0 else (-j if not a1 else j),
                                  a1*y if a1 else (j if not a0 else -j)):
                            points.append(x*t+y*out+z*Z_)
                m.hull(points)
        m.hull([(x*(q-.56),y*(q-.56),z) for q,z in ((a,z0),(b,H)) for x in (-1,1) for y in (-1,1)])
    return m


TALLS = {k: v for k, v in vs_sheets.TRIM.items()}           # noqa: F405


def claw(w, n, flare=1.35, over=3.6, wide=.62, hook=1., foot=-.6, fat=1.):
    """The buttress of the corner at (+, +): a stone rib that springs from the ground, lies along the corner and closes over the roof like a finger. n storeys."""
    m = Mesh()
    top = n*H
    r = lambda z: (w-STEP*z/H)/2                            # the corner's own place at each height
    out = unit([1., 1., 0])
    Q = [(foot, flare+.35), (.5, flare*.72), (1.4, flare*.40), (2.8, flare*.16), (4.2, .05)]
    Q = [q for q in Q if q[0] < top-1.]
    for z in np.arange(6., top-.5, 2.9):
        Q.append((z, .02))
    Q += [(top-.2, .05), (top+over*.32, .16), (top+over*.62, -.10*hook), (top+over*.86, -.62*hook), (top+over, -1.25*hook)]
    P = curve([(*(out[:2]*(r(min(z, top))*math.sqrt(2)+o)), z) for z, o in Q], 3)
    d = np.gradient(P, axis=0)
    O = unit(np.stack([out[0]*d[:, 2], out[1]*d[:, 2], -(d[:, 0]*out[0]+d[:, 1]*out[1])], 1))
    q = np.clip((P[:, 2]-top)/over, 0, 1)
    low = np.clip(1-(P[:, 2]+.6)/4., 0, 1)
    W = wide*fat*(1+.55*low)*(1-.86*q**1.5)
    D = .62*fat*(1+.5*low)*(1-.80*q**1.5)
    sweep(m, TRIM, P-O*D[:, None]*.42, W, D, O, .95+.12*q-.33*low)
    i = np.searchsorted(P[:, 2], 3.2)
    m.hull([p for k in (0, i) for a in (-1, 1) for b in (0, 1) for p in [P[k]+np.array([-out[1], out[0], 0])*a*W[k]/2-O[k]*D[k]*(.42-b)]])
    if top > 3.5:
        j = np.searchsorted(P[:, 2], top)
        m.hull([p for k in (i, j) for a in (-1, 1) for b in (0, 1) for p in [P[k]+np.array([-out[1], out[0], 0])*a*W[k]/2-O[k]*D[k]*(.42-b)]])
    return m


def shells(m, a, b, z, high=.95, each=1.15, thick=.24, col=1., miss=(), seed=0):
    """A parapet of standing shells from a to b, seen from outside with a on the left; miss: numbers of those that have fallen."""
    a, b = np.array([*a, z], float), np.array([*b, z], float)
    L = np.linalg.norm(b-a)
    n = max(1, round(L/each))
    e, o = (b-a)/L, unit(np.cross(b-a, [0, 0, 1.]))
    w = L/n
    R = rand(f"shells{L}{seed}")
    for i in range(n):
        if i in miss:
            continue
        c = a+e*(i+.5)*w
        A = np.linspace(0, math.pi, 8)
        ring = [(-w*.40, 0), (w*.40, 0)]+[(w*.5*math.cos(t)*(1. if 0 < k < 7 else .98), high*.34+high*.66*math.sin(t)) for k, t in enumerate(A)]
        U = np.array(ring)
        t = R.uniform(.86, 1.1)*col
        front = c+e*U[:, :1]+Z_*U[:, 1:]+o*thick/2
        back = front-o*thick
        v = lambda y: row("scallop", .98-min(.96, y/high*.96))
        uv = [(x/w*.25+.125, v(y)) for x, y in ring]        # one shell of the carved band to each
        m.poly(TRIM, front, uv, t)
        m.poly(TRIM, back[::-1], uv[::-1], t*.9)
        for k in range(1, len(ring)):
            j = (k+1) % len(ring)
            if j == 1:
                continue
            m.quad(TRIM, front[k], back[k], back[j], front[j], [(0, row("plain", .2)), (thick/2, row("plain", .2)), (thick/2, row("plain", .5)), (0, row("plain", .5))], t*1.05)
    m.solid((a+b)/2+Z_*high*.42, (L, thick, high*.84), math.atan2(e[1], e[0]))


Z_ = np.array([0, 0, 1.])


def assert_out(m, mat, way):
    """The grid laid last is turned about if it looks the wrong way."""
    P, U, C, N = m.parts[mat][-1]
    n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]).sum(0)
    if n @ np.asarray(way, float) < 0:
        m.parts[mat][-1] = tuple(np.asarray(v)[:, ::-1]*(-1 if i == 3 else 1) for i, v in enumerate((P, U, C, N)))


def terrace(m, w, z=0., hatch=False):
    a = w/2-.02
    g = box(-a, -a, a, a)
    f = Face((-a, -a, z), (a, -a, z), (-a, a, z), (a, a, z)) if False else None
    q = np.array(sh.segmentize(g, 2.2).exterior.coords)[:-1]
    m.poly(FLOOR, [(x, y, z) for x, y in q][::-1] if sh.LinearRing(q).is_ccw is False else [(x, y, z) for x, y in q], None, .9)


def dome(m, r, high, z=0., steps=5, n=20, a0=0., a1=math.tau, tip=True, mat=WALL, col=1., tread=.12):
    """A dome in rings, each set back on the one below: the outline is the egg's."""
    prof = [(r, 0.)]
    for i in range(1, steps+1):
        t = i/steps
        z1 = high*math.sin(t*math.pi/2*.94)
        r1 = r*math.cos(t*math.pi/2*.94)
        prof += [(prof[-1][0]-.05*r/3, z1), (max(r1, .28), z1+.05*(1-t))]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        flat = abs(z1-z0) < .12
        A = np.linspace(a0, a1, n+1)
        P = np.array([[(q*math.cos(a), q*math.sin(a), z+h) for a in A] for q, h in ((r0, z0), (r1, z1))])
        if flat:
            uv = np.stack(np.broadcast_arrays((A*r0/2)[None], np.array([row("plain", .1), row("plain", .8)])[:, None]), -1)
            m.grid(TRIM, P, uv, np.array([1.1, .62])[:, None, None]*col*np.ones((2, n+1, 3)), True)
        else:
            uv = np.stack(np.broadcast_arrays((A*r0/4)[None]+z0*.37, np.array([z0, z1])[:, None]/4+z0*.21), -1)
            m.grid(mat, P, uv, np.array([.78, 1.05])[:, None, None]*col*np.ones((2, n+1, 3)), True)
    if tip:
        zt = z+prof[-1][1]
        craft.turned(m, (0, 0, zt-.05), Z_, [(0, .34), (.12, .36), (.20, .20), (.34, .15), (.52, .25), (.66, .24), (.80, .11), (1.25, .055), (1.9, .012)], BRZ, "plate", 9)
    return prof


def head(w, kind="dome", seed=0, gap=""):
    """gap: the sides, of s e n w, where the middle of the parapet or the wall is left open for an arch or a plank. What a tower ends in, on a last storey whose head is w wide. Stands on z = 0."""
    m, R = Mesh(), rand(f"head{w}{kind}{seed}")
    Q = square(w)
    if kind in ("dome", "shells"):
        terrace(m, w+.2)
        m.solid((0, 0, -.15), (w, w, .3))
        for i in range(4):
            a, b = Q[i], Q[(i+1) % 4]
            e = unit(b-a)
            L_ = np.linalg.norm(b-a)-1.1
            n_ = max(1, round(L_/1.15))
            open_ = {j for j in range(n_) if abs((j+.5)/n_-.5)*L_ < 1.25} if "senw"[i] in gap else set()
            shells(m, a+e*.55, b-e*.55, 0., seed=i, miss=open_ or (() if kind == "dome" else ({1} if i == seed % 4 else ())))
    if kind == "dome":
        r = w/2-1.05
        parts_ring = [(r+.32, 0.), (r+.32, .55), (r+.18, .62), (r, .62)]
        for (r0, z0), (r1, z1) in zip(parts_ring, parts_ring[1:]):
            A = np.linspace(0, math.tau, 21)
            P = np.array([[(q*math.cos(a), q*math.sin(a), h) for a in A] for q, h in ((r0, z0), (r1, z1))])
            tall = z1-z0 > .3
            v = (row("web", 1), row("web", 0)) if tall else (row("plain", .2), row("plain", .6))
            m.grid(TRIM, P, np.stack(np.broadcast_arrays((A*r0/2)[None], np.array(v)[:, None]), -1), 1. if tall else 1.1, True)
        dome(m, r, r*1.12, .62)
        m.hull([(q*math.cos(a), q*math.sin(a), h) for a in np.arange(8)*math.tau/8 for q, h in ((r+.3, 0.), (r*.92, .62+r*.4), (r*.45, .62+r*1.02))])
    if kind in ("open", "fallen"):
        lo, hi = (.3, 2.6) if kind == "fallen" else (.45, 1.75)
        floor = 0.
        terrace(m, w-.2, floor)
        m.solid((0, 0, -.15), (w, w, .3))
        for i in range(4):
            a, b = Q[i], Q[(i+1) % 4]
            f = Face((*a, 0), (*b, 0), (*(a*(1-.03)), 4.), (*(b*(1-.03)), 4.))
            L = f.L
            if kind == "open":                              # courses as the masons left them, rising to one corner
                # Leave the unfinished courses legible under knocks to the
                # arris. Keep the corners level where the two walls meet.
                top = []
                for k in range(6):
                    left,right=L*k/6,L*(k+1)/6
                    height=lo+.31*(k if i%2 else 5-k)*(1. if i<2 else .5)
                    loss=R.uniform(.03,.145)
                    top.extend([(left,height-(loss*.58 if k else 0)),
                                (left+(right-left)*.18,height),
                                (left+(right-left)*.62,height-.019),
                                (right-(right-left)*.16,height-loss*.3),
                                (right,height-(loss if k<5 else 0))])
            else:
                top = ragged(L, hi, lo if i != seed % 4 else .15, f"{seed}{i}".__hash__() % 9973 if False else seed*10+i)
            if "senw"[i] in gap:
                top = [q for q in top if abs(q[0]-L/2) > 1.0]
                k_ = next(j for j, q in enumerate(top) if q[0] > L/2)
                y0, y1 = top[k_-1][1], top[k_][1]
                top = top[:k_]+[(L/2-1., y0), (L/2-1., .02), (L/2+1., .02), (L/2+1., y1)]+top[k_:]
                top = [q for j, q in enumerate(top) if j == 0 or q != top[j-1]]
            broken(m, f, top, .55)
        for k in range(7 if kind == "open" else 9):
            x, y = R.uniform(-w/2+1.1, w/2-1.1), R.uniform(-w/2+1.1, w/2-1.1)
            if kind == "open":
                x, y = -w/2+1.2+(k % 3)*.86, w/2-1.3-(k//3)*.62
                block(m, (x, y, floor), (.78, .52, .36), R, yaw=R.uniform(-.06, .06))
                if k < 4:
                    block(m, (x+.05, y, floor+.36), (.74, .50, .34), R, yaw=R.uniform(-.09, .09))
            else:
                block(m, (x, y, floor-.05), (R.uniform(.4, .9), R.uniform(.35, .6), R.uniform(.25, .45)), R, yaw=R.uniform(0, 3), tilt=R.uniform(-.3, .3))
    return m


def broken(m, f, top, thick=.6, holes=(), cuts=(.5, 1.5), tint=None, ends=True, turn=0., returns=False):
    """A thick wall along the face f whose top is the stepped line top = [(s, h)]: both its faces, its broken bed joints and its two ends, with the blocks' own solids."""
    s = np.array(top, float)
    g = Polygon([(0, 0), (f.L, 0), *s[::-1]])
    faced(m, f, WALL, g, holes, cuts, tint=tint, turn=turn)
    faced(m, f, WALL, g, holes, cuts, d=-thick, tint=(lambda P: (tint(P) if tint else np.ones((len(P), 3)))*.86), flip=True, turn=turn+.4)
    for (s0, h0), (s1, h1) in zip(s, s[1:]):
        if abs(s1-s0)+abs(h1-h0) < 1e-6:
            continue
        P = [f.at(s0, h0), f.at(s1, h1), f.at(s1, h1, -thick), f.at(s0, h0, -thick)]
        if returns:
            # Carry bed joints across a masonry return at their original scale.
            m.quad(WALL if abs(h0-h1)>.01 else FLOOR, *P, None, .87)
            continue
        L = math.hypot(s1-s0, h1-h0)/2
        u = (s0*.31+h0*.17) % 1
        m.quad(TRIM, *P, [(u, row("plain", .1)), (u+L, row("plain", .1)), (u+L, row("plain", .1+min(.85, thick/.36))), (u, row("plain", .1+min(.85, thick/.36)))], 1.12 if abs(h1-h0) < 1e-6 else .85)
    if ends:
        for at, h, q in ((0., s[0][1], 0), (f.L, s[-1][1], 1)):
            P = [f.at(at, 0), f.at(at, h), f.at(at, h, -thick), f.at(at, 0, -thick)]
            m.quad(WALL, *(P if q == 0 else P[::-1]), [(0, 0), (0, h/4), (thick/4, h/4), (thick/4, 0)] if q == 0 else [(thick/4, 0), (thick/4, h/4), (0, h/4), (0, 0)], .85)
    e = (f.br-f.bl)/f.L
    yaw = math.atan2(e[1], e[0])
    i = 0
    G = [(a, b) for a, b in zip(s[::2], s[1::2])] if len(s) % 2 == 0 else [(s[0], s[-1])]
    H_ = [Polygon(h).bounds for h in holes]
    while i < len(G):                                       # solids: neighbours of nearly one height together
        a, b = G[i][0][0], G[i][1][0]
        h = G[i][0][1]
        while i+1 < len(G) and abs(G[i+1][0][1]-h) < .32 and G[i+1][1][0]-a < 4.:
            i += 1
            b = G[i][1][0]
        E = [(a, b, 0., h)]
        for x0, y0, x1, y1 in H_:
            out = []
            for p, q, u, v in E:
                if q <= x0 or p >= x1:
                    out.append((p, q, u, v))
                    continue
                out += [(p, x0, u, v)] if p < x0-.05 else []
                out += [(x1, q, u, v)] if q > x1+.05 else []
                p2, q2 = max(p, x0), min(q, x1)
                out += [(p2, q2, y1, v)] if v > y1+.05 else []
                out += [(p2, q2, u, y0)] if y0 > u+.05 else []
            E = out
        for p, q, u, v in E:
            if q-p > .05 and v-u > .05:
                c = f.at((p+q)/2, (u+v)/2, -thick/2)
                m.solid(c, (q-p, thick, v-u), yaw)
        i += 1


def lip(wide=2.6, deep=1.15):
    """The stone step under a door that opens on the air, on two brackets. Its top at z = 0, the wall at y = 0, out to -y."""
    m, R = Mesh(), rand("lip")
    S = craft.Stock(TRIM, dict(a=CUT["rib"], end=CUT["plain"]), 2., "stone")
    craft.member(m, (-wide/2, -deep/2+.1, -.13), (wide/2, -deep/2+.1, -.13), deep+.2, .26, S, "a", arris=.03, col=1.05)
    m.solid((0, -deep/2+.1, -.13), (wide, deep+.2, .26))
    for x in (-wide*.32, wide*.32):
        P = curve([(x, .1, -1.45), (x, -.18, -1.05), (x, -.42, -.62), (x, -.86, -.30)], 3)
        d = np.gradient(P, axis=0)
        O = unit(np.stack([0*d[:, 0], -d[:, 2], d[:, 1]], 1))
        sweep(m, TRIM, P+np.array([0, .12, .1]), .30, .34, O, .8)
    for x in (-wide*.42, wide*.42):                         # a bronze ring each side to hold by
        craft.turned(m, (x, -deep+.16, 0.), Z_, [(0, .07), (.05, .07), (.07, .03), (.20, .03), (.24, .055), (.30, .02)], BRZ, "plate", 7)
    return m


def leaf(w=DOOR[0], t=DOOR[1]):
    """The door: cast bronze over boards, cut to the opening, with the web on it. Stands on z = 0 in the middle of its opening, its face to -y."""
    m = Mesh()
    o = egg(0, 0, w-.02, t-.015)
    d = .05
    F, B = [np.stack([o[:, 0], np.full(len(o), y), o[:, 1]], 1) for y in (-d, d)]
    v0, v1 = 1-metal.ROWS["plate"][0]*.5, 1-metal.ROWS["plate"][1]*.5
    uv = np.stack([.5+o[:, 0]*.9, v1+(v0-v1)*(.03+.94*o[:, 1]/t)], 1)
    # The exposed plate greens where water runs behind the web.
    patina = np.clip(.52+.33*np.cos(11*o[:,0]+o[:,1])-.12*o[:,1],0,1)
    m.poly(METAL, F, uv, [.38,.46,.43]+patina[:,None]*[-.14,.69,.51])
    m.poly(METAL, B[::-1], uv[::-1], .46)
    n = len(o)
    for i in range(n):
        j = (i+1) % n
        m.quad(METAL, F[i], B[i], B[j], F[j], [(0, .78), (.1, .78), (.1, .80), (0, .80)], .7)
    c = np.array([0, 0, t*.54])
    A = np.arange(8)*math.tau/8+math.pi/8
    def edge(a, q):
        k = np.array([math.cos(a), math.sin(a)])
        L = LineString([(0, c[2]), (k[0]*4, c[2]+k[1]*4)]).intersection(Polygon(o*[1, 1]))
        return np.array(L.coords[-1])*q+np.array([0, c[2]])*(1-q)
    for y, s in ((-d, -1), (d, 1)):
        at = lambda p, k=0.: np.array([p[0], y+s*k, p[1]])
        for a in A:
            craft.member(m, at(edge(a, .10), .012), at(edge(a, .965), .012), .055, .034, BRZ, "bar", arris=0., up=(0, s, 0), col=1.84 if s<0 else 1.)
        for q in (.40, .70):
            for a, b in zip(A, np.roll(A, -1)):
                p, r_ = edge(a, q), edge(b, q)
                craft.member(m, at(p, .01), at(r_, .01), .045, .028, BRZ, "bar", arris=0., up=(0, s, 0), col=1.84 if s<0 else 1.)
        for i in range(1, n):                               # the rim
            j = (i+1) % n
            if j == 0 and i == n-1:
                pass
            craft.member(m, at(o[i]*[.965, .985]+[0, .015], .008), at(o[j]*[.965, .985]+[0, .015], .008), .075, .034, BRZ, "bar", arris=0., up=(0, s, 0), col=1.84 if s<0 else 1.)
        # Scalloped hammered plates sit below the web. A rivet holds each
        # crossing on both faces, with opposed hinge straps and a kicked foot.
        for j,a in enumerate(A):
            for q in (.40,.70,.935):
                p=at(edge(a,q),.023)
                craft.turned(m,p,(0,s,0),[(0,.034),(.015,.034),(.033,.014)],BRZ,"plate",6,col=1.7 if s<0 else 1.)
            b=A[(j+1)%8]
            for q in (.55,.81):
                run=np.linspace(edge(a,q),edge(b,q),6)
                run+=(np.array([0.,c[2]])-run)*(.108*np.sin(np.linspace(0,math.pi,6)))[:,None]
                tube(m,METAL,[at(k,.013) for k in run],.012,5)
        for height,half in ((.115,.545),(.62,.63),(1.85,.62)):
            z=height*t/2.7
            x=half*w/1.5
            craft.member(m,(-x,y+s*.017,z),(x,y+s*.017,z),
                         .078,.025,BRZ,"strap",arris=.004,up=(0,s,0))
            for v in (-.92,-.61,.61,.92):
                craft.turned(m,(x*v,y+s*.026,z),(0,s,0),[(0,.029),(.021,.023)],BRZ,"plate",6)
        craft.turned(m, (0, y, c[2]), (0, s, 0), [(0, .16), (.03, .16), (.06, .10), (.09, .035)], BRZ, "plate", 18)
        ring = [(x, y+s*.075, 1.12+z) for x, z in [(.32+.128*math.sin(a), .128*math.cos(a)-.128) for a in np.linspace(0, math.tau, 22)]]
        tube(m, METAL, ring, .032, 8, 1.48)
        craft.pin(m, (.34, y, 1.12), (.34, y+s*.08, 1.12), .025, BRZ, "plate", heads=(False, True))
    m.solid((0, 0, t/2), (w*.92, .10, t))
    return m


def span(L, wide=1.8, thick=.42, rise=None, walk=True, seed=0):
    """An arch without a parapet, from (0, 0, 0) to (L, 0, 0): its walk is level, its underside the egg's own curve, springing from both walls."""
    m, R = Mesh(), rand(f"span{L}")
    rise = rise or min(L*.62, 5.)
    n = max(8, round(L/.7))
    X = np.linspace(0, L, n+1)
    q = (X/L-.5)*2
    U = -thick-rise*(1-np.sqrt(np.clip(1-np.abs(q)**2.3, 0, 1)))
    for s in (-1, 1):
        y = s*wide/2
        P = np.array([[(x, y, u), (x, y, 0.)] for x, u in zip(X, U)])
        uv = P[..., [0, 2]]/4
        m.grid(WALL, P, uv, np.array([.72, 1.])[None, :, None]*np.ones((n+1, 2, 3)), False, flip=s < 0)
        assert_out(m, WALL, (0, s, 0))
        E = np.array([[(x, y, u), (x, y+s*.09, u), (x, y+s*.09, u+.26), (x, y, u+.26)] for x, u in zip(X, U)])      # the ring of the arch stands proud
        run = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(U)))]/2
        for a, b, v0, v1, c in ((0, 1, row("plain", .1), row("plain", .3), .6), (1, 2, row("rib", 1), row("rib"), 1.05), (2, 3, row("plain", .1), row("plain", .3), 1.1)):
            m.grid(TRIM, E[:, [a, b]], np.stack(np.broadcast_arrays(run[:, None], np.array([v0, v1])[None]), -1), c, False, flip=s < 0)
            assert_out(m, TRIM, [(0, 0, -1), (0, s, 0), (0, 0, 1)][a])
    P = np.array([[(x, y, u) for y in (-wide/2-.09, wide/2+.09)] for x, u in zip(X, U)])
    m.grid(WALL, P, P[..., :2]/4, .5, True, flip=True)
    assert_out(m, WALL, (0, 0, -1))
    P = np.array([[(x, y, 0.) for y in np.linspace(-wide/2, wide/2, 3)] for x in X])
    if walk:
        m.grid(FLOOR, P, P[..., :2]/4+R.random(), 1., False)
    k = max(2, round(L/2.4))
    E = np.linspace(0, L, k+1)
    for a, b in zip(E, E[1:]):
        u = np.interp([a, b], X, U)
        m.hull([(x, y, z) for x, h in ((a, u[0]), (b, u[1])) for y in (-wide/2, wide/2) for z in (0., h)])
    return m


def chimney(h=6., w=1.05, pots=2):
    """A square black chimney: battered, banded twice, with clay-dark throats. Stands on z = 0."""
    m = Mesh()
    f = 0.
    for z0, z1, a, b in ((-.8, h*.62, w, w*.90), (h*.62, h-.35, w*.90, w*.80)):
        A, B = square(a), square(b)
        for i in range(4):
            j = (i+1) % 4
            faced(m, Face((*A[i], z0), (*A[j], z0), (*B[i], z1), (*B[j], z1)), WALL, turn=i*.31+f, tint=damp(0., 2.))
        parts.ringstrip(m, B, z1-.12, z1+.12, .09, TRIM, strip("rib"), col=1.05, back=.1)
        f += .4
    q = square(w*.92)
    parts.ringstrip(m, q, h-.35, h, .02, TRIM, strip("scallop"), col=1., back=.5)
    k = w*.92/2-.16
    m.quad(METAL, (-k, -k, h-.02), (k, -k, h-.02), (k, k, h-.02), (-k, k, h-.02), [(.3, .3)]*4, .05)
    m.hull([(x*r_, y*r_, z) for r_, z in ((w/2, -.8), (w*.45, h)) for x in (-1, 1) for y in (-1, 1)])
    return m


def stack(name, w, sides, top="dome", gap="", claws=True, over=3.6, hook=1., seed=0, flare=1.35, bands=("rib", "scallop")):
    """A tower: {key: Mesh} and its placements [(key, x, y, turn, z)] about the middle of its foot. sides: one word of four letters for each storey, from the ground up."""
    P, R = {}, []
    n = len(sides)
    for i, s in enumerate(sides):
        v = round(w-STEP*i, 2)
        last = i == n-1
        b = "web" if last else bands[i % len(bands)]
        k = f"Storey{round(v*10)}{s}{'F' if i == 0 else ''}{b[0]}{seed or ''}"
        P[k] = lambda v=v, s=s, i=i, b=b: storey(v, s, b, foot=i == 0, seed=seed)
        R.append((k, 0., 0., 0., i*H))
    v = round(w-STEP*n, 2)
    if top:
        k = f"Head{round(v*10)}{top.title()}{gap}{seed or ''}"
        P[k] = lambda: head(v, top, seed, gap)
        R.append((k, 0., 0., 0., n*H))
    if claws:
        k = f"Claw{round(w*10)}n{n}h{round(over*10)}{round(hook*10)}"
        P[k] = lambda: claw(w, n, flare, over, hook=hook, fat=w/9.6*.35+.65)
        for i in range(4) if claws is True else claws:
            R.append((k, 0., 0., i*math.pi/2, 0.))
    return P, R


def glass(w, sides):
    """Glow just beyond each reveal, in local metres. One point per pane."""
    for f, kind in zip(faces(w), sides):
        if kind not in "SW":
            continue
        for frac in ((.26, .74) if f.L > 6.8 and kind == "S" else (.5,)):
            z = 1.78 if kind == "S" else 2.10
            yield f.at(f.L*frac, z, .14), (.85 if kind == "S" else 1.2)
