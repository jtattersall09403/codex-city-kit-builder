"""What stands in and round the white halls: columns, free arches, causeways, shafts and round rooms, seats, basins, domes, lamps and stone furniture. Metres."""
import math

import numpy as np

import bays
from bays import H, band, block, bone, rng, root, run, shaft, spun, toward
from stock import QUARTZ, FLOOD, METAL, BRONZE, COVER, DARK, PAVE, SILT, SILVER, TRIM, WELK, WHITE, jag, slab, sweep, unit
from lite import craft, parts
from lite.mesh import TILE, Face, Mesh


# ---- light ------------------------------------------------------------------------------------------------------------------------------------------------

def crystal(m, at, h=.34, r=.07, lean=(0, 0), sides=6, seed=0):
    """A welkynd crystal: a six sided stone with a slanted tip."""
    g = rng(f"crystal{seed}")
    at = np.asarray(at, float)
    A = np.arange(sides)*math.tau/sides+g.uniform(0, 1)
    ax = np.array((*lean, 1.))
    lv = [(r*.55, 0), (r, h*.22), (r*.82, h*.72)]
    R = [at+ax*z+np.stack([q*np.cos(A), q*np.sin(A), 0*A], -1) for q, z in lv]
    tip = at+ax*h+(g.uniform(-.3, .3)*r, g.uniform(-.3, .3)*r, 0)
    for a, b in zip(R, R[1:]):
        for i in range(sides):
            j = (i+1) % sides
            m.quad(WELK, a[i], a[j], b[j], b[i], [(i*.17, a[i][2]), (i*.17+.15, a[i][2]), (i*.17+.15, b[i][2]), (i*.17, b[i][2])], 1.)
    for i in range(sides):
        j = (i+1) % sides
        m.tris(WELK, [R[-1][i], R[-1][j], tip], [(i*.17, .3), (i*.17+.15, .3), (i*.17+.07, .5)], 1.)


def lamp_wall(depth=.024, *, curled=False):
    """A bronze hand set into a turned white socket on the wall."""
    m = Mesh()
    # Turn about the wall normal. The rim bites into the wall and the
    # bronze boss receives the arm below its centreline.
    socket = Mesh()
    shank = [(.118,-depth,"plain"),(.118,-.045,"flutes"),(.15,-.024,"mould")] if depth>.024 else []
    spun(socket, (0,0,0), shank+[(.176,-.024,"plain"),(.176,.019,"flutes"),
         (.164,.032,"mould"),(.135,.032,"plain"),(.125,.045,"mould"),
         (.075,.054,"plain"),(.068,.065,METAL),(.001,.065,METAL)], 16)
    turn = np.array([[1,0,0],[0,0,-1],[0,1,0]])
    for mat,(p,uv,c,n) in socket.merged().items():
        m.tris(mat,p@turn-[0,0,.073],uv,c,n@turn)
    if curled:
        # Flare the cast tendril into the white boss and cup the crystal.
        yz = [(.042,-.073),(.104,-.09),(.173,-.112),(.246,-.111),
              (.324,-.082),(.381,-.028),(.41,.05),(.42,.151),(.42,.216)]
        a = np.arange(6)*math.tau/6
        sweep(m, METAL, [(0,y,z) for y,z in yz], .033*np.stack([np.cos(a),np.sin(a)],1),
              up=(1,0,0), smooth=True, row=BRONZE.v("strap",[.03,.97]),
              scale=[1.86,1.43,.84,.72,.84,1.08,.82,.69,1.20],
              col=[.73,1.68,1.23,1.68,1.31,1.94,1.53,.86,1.86])
    else:
        P = [np.array((0, .0, -.05)), np.array((0, .20, -.12)), np.array((0, .38, .02)), np.array((0, .42, .22))]
        craft.bent(m, craft.smooth_path(P, .12), .07, .05, BRONZE, "bar", up=(1, 0, 0), arris=.006)
    for i in range(3):
        a = i*math.tau/3+.5
        c, s = math.cos(a), math.sin(a)
        craft.bent(m, [np.array((0, .42, .20))+(.02*c, .02*s, 0), np.array((0, .42, .20))+(.12*c, .12*s, .10), np.array((0, .42, .20))+(.09*c, .09*s, .28)], .022, .022, BRONZE, "bar", arris=0.)
    crystal(m, (0, .42, .20), .40, .075, seed=1)
    return m


def lamp_stand(filled=True):
    """A crystal in a cup on a tall white stem: 1.7 m."""
    m = Mesh()
    spun(m, (0, 0, 0), [(.26, 0, "plain"), (.24, .10, "mould"), (.10, .20, "mould"), (.075, .30, "flutes"), (.10, 1.15, "flutes"), (.12, 1.20, "mould"), (.10, 1.24, "mould"), (.24, 1.42, "wells"), (.25, 1.46, "plain"), (.17, 1.44, "plain")], 10)
    for i, (x, y, h) in enumerate(((0, 0, .42), (.09, .04, .27), (-.06, .08, .24), (-.03, -.09, .30))):
        if filled: crystal(m, (x, y, 1.38), h, .062, (x*.9, y*.9), seed=i)
    m.solid((0, 0, .8), (.3, .3, 1.6))
    return m


def cluster(seed=0, s=1.):
    """Raw welkynd grown out of the stone: seven crystals in a patch of rubble."""
    m, g = Mesh(), rng(f"cluster{seed}")
    for i in range(7):
        a, r = g.uniform(0, math.tau), .26*s*math.sqrt(i/7)
        crystal(m, (r*math.cos(a), r*math.sin(a), -.04), s*g.uniform(.25, .62)*(1-.5*i/7), s*g.uniform(.05, .10), (r*1.6*math.cos(a), r*1.6*math.sin(a)), seed=seed*9+i)
    for i in range(5):
        a = g.uniform(0, math.tau)
        block(m, (.36*s*math.cos(a), .36*s*math.sin(a), 0), g, .16*s)
    return m


# ---- columns and arches -----------------------------------------------------------------------------------------------------------------------------------

def _torn_flutes(m, foot, shoulder, broken, n, g, patina):
    """Continue one fluted course to a fractured lip. Keep the lower joint at n sides."""
    r, z, _ = foot
    R, Z, _ = shoulder
    taper = (R-r)/(Z-z)
    a = np.linspace(0, math.tau, 3*n+1)
    direction = np.stack([np.cos(a), np.sin(a), 0*a], -1)
    direction[-1] = direction[0]
    up = np.array([0., 0., 1.])
    phase, twist = g.uniform(0, math.tau, 2)
    depth = min(r, (broken-z)*.85)
    # A tilted shear with smaller missing bites. Continue the shaft's taper
    # into the surviving splinters, without starting the capital moulding.
    height = broken + depth*(.34*np.cos(a-phase)+.14*np.sin(3*a+twist)
                            +.083*np.sin(7*a+phase)+g.uniform(-.14, .12, len(a)))
    height[-1] = height[0]
    radius = r+taper*(height-z)
    base = r*direction+z*up
    edge = radius[:, None]*direction+height[:, None]*up
    u = a/math.tau*max(1, round(math.tau*R/.5))*.125
    v0, v1 = band("flutes")
    uv = np.stack([u, v0+(v1-v0)*(height-z)/(height.max()-z)], -1)
    normals = unit(direction-taper*up)
    tone = 1.-(1.-patina)*g.uniform(.24, .86, len(a))
    tone[-1] = tone[0]
    # Three broken edges to each unbroken chord. No T junctions at the collar.
    for i in range(0, 3*n, 3):
        j = i+3
        points = np.vstack([base[i], base[j], edge[i:j+1]])
        tex = np.vstack([[u[i], v0], [u[j], v0], uv[i:j+1]])
        normal = np.vstack([normals[i], normals[j], normals[i:j+1]])
        colours = np.repeat(np.r_[1., 1., tone[i:j+1]][:, None], 3, axis=1)
        faces = np.array([[0,1,4], [0,4,3], [0,3,2], [1,5,4]])
        m.tris(TRIM, points[faces], tex[faces], colours[faces], normal[faces])
    # Narrow chips face out, before the coarser bed of the fracture.
    bite = depth*g.uniform(.045, .22, (3*n, 1))
    lip = edge[:-1]+bite*(up-direction[:-1])
    rim = np.stack([edge, lip[np.arange(3*n+1) % (3*n)]])
    m.grid(WHITE, rim, rim[..., :2]/TILE[WHITE], .93*patina, smooth=False)
    jag(m, WHITE, lip, up, g, .21*depth, .86*patina)


def column(h=H, r=.27, broken=0, seed=0, lean=0., head=True, patina=1., *, torn=False, foot=None):
    """A free column, its foot at the origin. broken: how much of it still stands, metres (0: whole). lean: metres its top is out of true.
    torn extends a fluted course to a chipped edge when the break lands within it.
    """
    m, g = Mesh(), rng(f"col{h}{broken}{seed}")
    p = shaft(h, r, head)
    if foot is not None:
        foot(m)
        # Two extra rings let mineral runs fade between collar and base.
        lo,hi=p[3:5]
        rings=[(lo[0]+t*(hi[0]-lo[0]),lo[1]+t*(hi[1]-lo[1]),hi[2])
               for t in (.22,.82)]
        p = p[3:4]+rings+p[4:]
    n = 12
    if not broken:
        spun(m, (0, 0, 0), p, n)
        if head:
            bays.capital(m, h, r, n, seed=seed)
        m.poly(WHITE, [(p[-1][0]*math.cos(a), p[-1][0]*math.sin(a), h) for a in np.linspace(0, math.tau, n+1)[:-1]])
        m.solid((0, 0, h/2), (r*2, r*2, h))
    else:
        z, s = np.array([q[1] for q in p]), np.array([q[0] for q in p])
        q = [v for v in p if v[1] < broken-.12]
        name = next(v[2] for v in p if v[1] >= broken-.12)
        if torn and name == "flutes" and q and broken <= p[len(q)][1]:
            spun(m, (0, 0, 0), q, n)
            _torn_flutes(m, q[-1], p[len(q)], broken, n, g, patina)
        else:
            rr = float(np.interp(broken, z, s))
            spun(m, (0, 0, 0), q+[(float(np.interp(broken-.1, z, s)), broken-.1, name)], n)
            A = np.linspace(0, math.tau, n+1)[:-1]
            lo = np.array([(rr*math.cos(a), rr*math.sin(a), broken-.1) for a in A])
            ring = lo+np.array([(0, 0, g.uniform(.0, .42)+.18*math.cos(a-seed)) for a in A])
            for i in range(n):
                j = (i+1) % n
                m.quad(TRIM, lo[i], lo[j], ring[j], ring[i], [(i/n*.5, .60), ((i+1)/n*.5, .60), ((i+1)/n*.5, .64), (i/n*.5, .64)], patina)
            jag(m, WHITE, ring, (0, 0, 1), g, .22, .86*patina)
        m.solid((0, 0, broken/2), (r*2, r*2, broken))
    if lean:
        for rows in m.parts.values():
            for i, (P, U, C, N) in enumerate(rows):
                P = P.copy()
                P[..., 0] += lean*P[..., 2]/h
                rows[i] = (P, U, C, N)
        m.boxes = []
        k = 5
        top = broken or h
        for i in range(k):
            m.solid((lean*(i+.5)*top/k/h, 0, (i+.5)*top/k), (r*2.2, r*2.2, top/k))
    return m


def drums(n=3, r=.30, seed=0):
    """Column drums as they fell, in a loose line."""
    m, g = Mesh(), rng(f"drums{seed}")
    x = 0.
    for i in range(n):
        L = g.uniform(.6, 1.15)
        a, y = g.uniform(-.35, .35), g.uniform(-.25, .25)
        d = np.array((math.cos(a), math.sin(a), 0))
        c = np.array((x+L/2, y, r*.86))
        N = 12
        A = np.linspace(0, math.tau, N+1)
        up, side = np.array((0, 0, 1.)), np.array((-d[1], d[0], 0))
        P = np.stack([c+s*d*L/2+np.cos(A)[:, None]*side*r+np.sin(A)[:, None]*up*r for s in (-1, 1)])
        m.grid(TRIM, P, np.stack([np.stack([A/math.tau*.5+i*.2, 0*A+v], -1) for v in (.52, .73)]), .95, True)
        jag(m, WHITE, P[1, :-1], d, g, .10)
        jag(m, WHITE, P[0, :-1][::-1], -d, g, .10)
        m.solid(c, (L, r*1.7, r*1.8), a)
        x += L+g.uniform(.15, .6)
    return m


def tusk_arch(w=3., t=5.2, thick=.62, deep=.72, standing=(1., 1.), seed=0, crown=True, drop=True):
    """The free arch, their sign on a skyline: two tusks of dressed stone. standing: how much of each still stands from its foot, 1 for the whole. The way is along y."""
    m, g = Mesh(), rng(f"tusk{w}{t}{standing}")
    n = 11
    u = np.sin(np.linspace(0, math.pi/2, n+1))
    whole = min(standing) >= 1
    for q, part in ((1, standing[0]), (-1, standing[1])):
        o = bone(w+thick, t+thick*.5, n)[1:n+2]
        P = np.array([(q*x, 0, z) for x, z in o])
        k = n+1 if part >= 1 else max(3, round(part*n)+1)
        P = P[:k]
        s = np.interp(u[:k], [0, .12, .5, 1.], [1.18, .92, .98, 1.12])
        a, b = thick/2, deep/2
        ring = np.array([(-b, -a+.07), (-b+.07, -a), (b-.07, -a), (b, -a+.07), (b, a-.07), (b-.07, a), (-b+.07, a), (-b, a-.07)])
        path_up = np.array([unit((p[0]*.0+(-q if i == 0 else 0)+(P[max(i-1, 0)][2]-P[min(i+1, k-1)][2])*q, 0, abs(P[max(i-1, 0)][0]-P[min(i+1, k-1)][0])+.02)) for i, p in enumerate(P)])
        path_up = -path_up*np.sign(path_up[:, :1]*q+1e-9)*-1
        up = np.array([unit((q*(1-v), 0, v+.001)) for v in u[:k]])
        Q = sweep(m, WHITE, P, ring if q > 0 else ring, up=up, col=np.interp(u[:k], [0, .15, 1], [.66, .9, 1.]), scale=s, uv0=g.uniform(0, 3))
        if part < 1:
            r = Q[-1]
            d = unit(P[-1]-P[-2])
            m_ = r if np.cross(r[1]-r[0], r[2]-r[1]) @ d > 0 else r[::-1]
            jag(m, WHITE, m_, d, g, .35)
        for i in range(k-1):
            c = (P[i]+P[i+1])/2
            m.solid(c, (abs(P[i][0]-P[i+1][0])+thick*.8, deep, abs(P[i+1][2]-P[i][2])+.05))
        c = P[0]
        slab(m, TRIM, *sorted((c[0]-thick*.75, c[0]+thick*.75))[:1], -deep*.72, c[0]+thick*.75, deep*.72, -.6, .30, .05, row=band("mould"))
        m.solid((c[0], 0, -.15), (thick*1.5, deep*1.44, .9))
    if whole and crown:
        z = t+thick*.25
        a, b = thick*.62, deep*.62
        P = [(-a*.7, z-a), (a*.7, z-a), (a*1.15, z+a), (0, z+a*1.7), (-a*1.15, z+a)]
        for y, s in ((b, -1), (-b, 1)):
            m.poly(TRIM, [(x, y, v) for x, v in (P if s > 0 else P[::-1])], [((x+a)/4, .76+(v-z+a)/(a*2.7)*.22) for x, v in (P if s > 0 else P[::-1])], 1.)
        for i in range(5):
            p, r = P[i], P[(i+1) % 5]
            m.quad(WHITE, (r[0], -b, r[1]), (p[0], -b, p[1]), (p[0], b, p[1]), (r[0], b, r[1]), None, .9)
        if drop:
            crystal(m, (0, 0, z-a-.34), .40, .085, seed=3)
    return m


def causeway(w=5.2, t=4.6, road=3.4, state=1., seed=0, earthed=True):
    """One arch of a road carried over the marsh, centre to centre w+1.1: two piers, the bone between, a parapet broken by trees, and a road of earth on it. Along x."""
    m, g = Mesh(), rng(f"cause{seed}")
    L, d, top = (w+1.1)/2, road/2+.35, t+.95
    o = bone(w, t+1.2, s=L, h=-1.2)
    for y, s in ((-d, 1), (d, -1)):
        f = Face((-L*s, y, -1.2), (L*s, y, -1.2), (-L*s, y, top), (L*s, y, top))
        q = o-(0, -1.2)
        parts.panel(m, f, WHITE, [q], tint=lambda P: np.interp(P[:, 2], [-1.2, .1, .7, 2.], [.42, .5, .82, 1.])[:, None]*np.array((1., 1.02, .99)))
        parts.band(m, f, q, .34, .09, TRIM, band("plain"))
        a = Mesh()
        run(a, bays.CORNICE, -L, L, 0, band("mould"))
        m.add(a, (0, y, top-.42), 0. if s < 0 else math.pi)
        z = top                                               # what is left of the parapet
        x = -L
        while x < L-.3:
            e = min(L, x+g.uniform(.9, 1.7))
            if g.random() < .55*state+.1:
                h = g.uniform(.35, .85)
                slab(m, WHITE, x+.02, y-.14, e-.02, y+.14, z-.02, z+h, .03)
                m.solid(((x+e)/2, y, z+h/2), (e-x, .3, h))
            x = e
    P = o[np.r_[1:len(o), 0]]
    k = TILE[WHITE]
    r = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    G = np.stack([np.stack([P[:, 0]-L, 0*r-d, P[:, 1]], -1), np.stack([P[:, 0]-L, 0*r+d, P[:, 1]], -1)], 1)
    m.grid(WHITE, G, np.stack(np.broadcast_arrays((r/k)[:, None], np.array([0, 2*d/k])[None]), -1), .55, True, back=True)
    for q in (-1, 1):
        m.quad(WHITE, (q*L, -d*q, -1.2), (q*L, d*q, -1.2), (q*L, d*q, top), (q*L, -d*q, top), None, .8)
        m.solid((q*(w/4+L/2), 0, (top-1.2)/2), (L-w/2, 2*d, top+1.2))
    m.solid((0, 0, (t+top)/2+.1), (2*L, 2*d, top-t+.2))
    if earthed:
        earth(m, -L, -d+.14, L, d-.14, top, .28, g)
    else:
        m.quad(PAVE, (-L, -d, top), (L, -d, top), (L, d, top), (-L, d, top), None, .9)
    return m


def earth(m, x0, y0, x1, y1, z, h, g, row="turf", step=.75):
    """A bed of earth and turf heaped between edges."""
    nx, ny = max(2, round((x1-x0)/step)), max(2, round((y1-y0)/step))
    X, Y = np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1)
    P = np.array([[(x, y, z+.01+h*math.sin(math.pi*np.clip((j)/ny, 0, 1))**.6*(1+.35*math.sin(x*1.7+y*2.1))) for j, y in enumerate(Y)] for x in X])
    v0, v1 = (.752, .998)
    q = np.abs(((P[..., 1]/2.) % 2)-1)
    uv = np.stack([P[..., 0]/4., v0+(v1-v0)*np.clip(q, .02, .98)], -1)
    C = np.interp(P[..., 2]-z, [0, h*.7], [.45, .95])
    m.grid(COVER, P, uv, C, True, flip=True)
    if np.asarray(m.parts[COVER][-1][3])[..., 2].mean() < 0:
        m.parts[COVER].pop()
        m.grid(COVER, P, uv, C, True, back=True)


# ---- furniture --------------------------------------------------------------------------------------------------------------------------------------------

def bench(w=1.6):
    """A white bench on two shells, its seat worn hollow. Seat 0.44."""
    m = Mesh()
    for q in (-1, 1):
        P = [(-.18, 0), (.18, 0), (.12, .14), (.12, .26), (.20, .36), (-.20, .36), (-.12, .26), (-.12, .14)]
        for x, s in ((q*w*.34-.09, -1), (q*w*.34+.09, 1)):
            m.poly(TRIM, [(x, y, z) for y, z in (P if s > 0 else P[::-1])], [(y/4+.1, .40+z*.2) for y, z in (P if s > 0 else P[::-1])], .9)
        for i in range(8):
            a, b = P[i], P[(i+1) % 8]
            m.quad(WHITE, (q*w*.34-.09, *a), (q*w*.34+.09, *a), (q*w*.34+.09, *b), (q*w*.34-.09, *b), None, .85)
    n = 6
    X = np.linspace(-w/2, w/2, n+1)
    dip = .022*np.sin(np.linspace(0, math.pi, n+1))**2
    for a, b, za, zb in ((-.23, -.23, .36, .43), (-.23, -.20, .43, .445), (-.20, .20, .445, .445), (.20, .23, .445, .43), (.23, .23, .43, .36)):
        G = np.array([[(x, a, za-(d if za > .42 else 0)) for x, d in zip(X, dip)], [(x, b, zb-(d if zb > .42 else 0)) for x, d in zip(X, dip)]])
        m.grid(WHITE, G, np.stack([G[..., 0]/4, (G[..., 1]+G[..., 2])/4], -1), 1., False)
    for q in (-1, 1):
        P = [(q*w/2, y, z) for y, z in ((-.23, .36), (.23, .36), (.23, .43), (.20, .445), (-.20, .445), (-.23, .43))]
        m.poly(WHITE, P if q > 0 else P[::-1], None, .9)
    m.quad(WHITE, (-w/2, .23, .36), (w/2, .23, .36), (w/2, -.23, .36), (-w/2, -.23, .36), None, .5)
    m.solid((0, 0, .22), (w, .46, .44))
    return m


def table(w=2., d=.9, h=.86):
    """A stone table on two carved shells, a channel cut round its top."""
    m = Mesh()
    for q in (-1, 1):
        x = q*w*.33
        spun(m, (x, 0, 0), [(.30, 0, "plain"), (.28, .08, "mould"), (.15, .20, "wells"), (.17, .50, "wells"), (.36, h-.12, "wells")], 10)
        m.solid((x, 0, (h-.1)/2), (.45, .45, h-.1))
    slab(m, TRIM, -w/2, -d/2, w/2, d/2, h-.12, h, .02, row=band("knots"), under=True)
    m.solid((0, 0, h-.06), (w, d, .12))
    return m


def altar(w=2.2, d=1.05, h=1.02, glow=True):
    """An altar like a stack of wells, a hollow in its top where a great welkynd stone rests (the stone a player touches is the game's)."""
    m = Mesh()
    slab(m, TRIM, -w/2-.25, -d/2-.25, w/2+.25, d/2+.25, 0, .22, .03, row=band("mould"))
    slab(m, TRIM, -w/2+.12, -d/2+.12, w/2-.12, d/2-.12, .22, h-.16, .0, row=band("wells"))
    slab(m, TRIM, -w/2, -d/2, w/2, d/2, h-.16, h, .03, row=band("script"), under=True)
    if glow:
        spun(m, (0, 0, h), [(.36, 0, "plain"), (.33, .07, "mould"), (.25, .07, "mould"), (.20, .01, "plain"), (.01, .008, WELK)], 12)
    m.solid((0, 0, .11), (w+.5, d+.5, .22))
    m.solid((0, 0, h/2), (w, d, h))
    return m


def tomb(open_=False, seed=0, *, footing_only=False):
    """A lord's tomb: a chest of white stone 2.5 m long whose lid is a boat; open: the lid thrown off and broken."""
    m, g = Mesh(), rng(f"tomb{seed}")
    w, d, h = 2.5, 1.15, .95
    slab(m, TRIM, -w/2-.3, -d/2-.3, w/2+.3, d/2+.3, 0, .20, .03, row=band("mould"))
    from bloom_ay import bead, folio
    # The excavated version supplies its own hollow stone chest.
    # Keep its fallen lid, floor and solids, never a second set of sides.
    if not footing_only:
        slab(m, WHITE, -w/2, -d/2, w/2, d/2, .20, h-.03, .023, .65)
        for z0,z1,lip in ((.20,.299,.086),(.284,.328,.048),(.852,.903,.052),(.893,h,.082)):
            slab(m, WHITE, -w/2-lip, -d/2-lip, w/2+lip, d/2+lip, z0,z1,.019,
                 1.,under=z0>.8)
        # A pointed arcade with a separate folded leaf under each arch.
        # The feet die inside the sill, and the corner shafts bind both faces.
        for q in (-1,1):
            for out,length,offset,count in [((0,q,0),w,d/2,5),((q,0,0),d,w/2,2)]:
                normal = np.array(out)
                along = np.cross(normal,[0,0,1])
                span = (length-.15)/count
                for j in range(count):
                    centre = normal*offset+along*(j+.5-count/2)*span
                    arch = [centre+along*t*span+normal*.009+[0,0,z] for t,z in
                            [(-.41,.303),(-.446,.52),(-.4,.652),(-.28,.737),
                             (0,.83),(.28,.737),(.4,.652),(.446,.52),(.41,.303)]]
                    bead(m,arch,.041,normal=normal,n=5,taper=[.75,1,1,1,.8,1,1,1,.75])
                    foot = centre+[0,0,.293]
                    folio(m,foot,centre+[0,0,.753],normal,.093,.058,.011,n=5,shallow=True)
                    for side in (-1,1):
                        folio(m,foot,centre+along*side*.147+[0,0,.595],normal,
                              .047,.045,.011,n=4,shallow=True)
            for side in (-1,1):
                corner = np.array([side*w/2,q*d/2,0])
                bead(m,[corner+[0,0,z] for z in (.285,.333,.399,.72,.828,.87)],
                     .066,normal=(0,q,0),taper=[1.1,1.,.71,.79,1.1,1.],n=9)
    m.solid((0, 0, .1), (w+.6, d+.6, .2))
    m.solid((0, 0, h/2), (w, d, h))

    def lid(x0, x1, M):
        # Follow the camber in metres, measuring each meridian from
        # the keel. The flanks taper into the end caps without pinching.
        X = np.linspace(x0,x1,round((x1-x0)*5)+1)
        A = np.linspace(-1,1,13)
        def section(x):
            t = abs(x/(w/2+.08))
            return np.stack([np.full_like(A,x), A*(d/2+.071)*(1-.25*t**4),
                             .015+.36*(1-A**2)*(1-.55*t**3)],axis=1)
        G = np.array([section(x) for x in X])
        v = np.zeros(G.shape[:2])
        v[:,1:] = np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2),axis=1)
        v -= v[:,[len(A)//2]]
        M.grid(WHITE,G,np.stack([G[...,0],v],axis=2)/TILE[WHITE],1.,True,back=True)
        for e in (0,-1):
            P = G[e]
            M.poly(WHITE,P if e else P[::-1],None,.85)
        # Return the lip down to the bed, including the underside of
        # the displaced halves. Each rib is buried at both ends.
        for j in range(len(X)-1):
            a,b = G[j,0],G[j,-1]
            c,d1 = G[j+1,-1],G[j+1,0]
            M.quad(WHITE,a,b,c,d1,None,.68)
        # Twin rolls flank a high arris. Cut the exposed shoulders back
        # unevenly, keeping both margins below the cambered surface.
        for j,x in enumerate(np.linspace(-1.15,1.15,7)):
            if x0+.055 < x < x1-.055:
                path = section(x)
                outward = unit(np.cross([1,0,0], np.gradient(path,axis=0)))
                wear = rng(f"lid-{seed}-{j}")
                profile = np.array([-.044,.029,.014,.055,.014,.029,-.044])
                relief = (1-.24*A**2)[:,None]*profile
                relief[wear.integers(2,len(A)-2),wear.choice([1,3,5])] *= .28
                relief[[0,-1]] = .006
                path[[0,-1],1] *= .91
                dx = (.053-.013*A**2)[:,None]*np.array([-1,-.79,-.5,0,.5,.79,1])
                R = path[:,None]+dx[...,None]*[1,0,0]+outward[:,None]*relief[...,None]
                uv = np.stack([R[...,0],np.broadcast_to(v[0,:,None],dx.shape)],2)
                tone = np.array([.51,1.08,.67,1.18,.68,1.09,.53])
                M.grid(WHITE,R,uv/TILE[WHITE],np.broadcast_to(tone,dx.shape),True)
    if not open_:
        a = Mesh()
        lid(-w/2-.08, w/2+.08, a)
        m.add(a, (0, 0, h-.016))
        m.solid((0, 0, h+.15), (w, d*.7, .30))
    else:
        m.quad(DARK, (-w/2+.14, -d/2+.14, h+.004), (w/2-.14, -d/2+.14, h+.004), (w/2-.14, d/2-.14, h+.004), (-w/2+.14, d/2-.14, h+.004), None, .05)
        a, b = Mesh(), Mesh()
        lid(-w/2-.08, -.15, a)
        lid(.0, w/2+.08, b)
        m.add(a, (.2, d/2+.62, .05), .22)
        m.add(b, (.35, d/2+.75, .02), -.35)
        for i in range(4):
            block(m, (g.uniform(-1, 1), d/2+g.uniform(.4, 1.1), 0), g, .2)
    return m


def throne():
    """A white throne: the seat is the foot of a bone arch, its back 2.6 m high, a crystal at the crown."""
    m = Mesh()
    slab(m, TRIM, -.95, -.75, .95, .85, 0, .23, .03, row=band("mould"))
    slab(m, TRIM, -.42, -.30, .42, .42, .23, .67, .03, row=band("wells"))
    for q in (-1, 1):
        slab(m, TRIM, *(sorted((q*.42, q*.62))[0:1]), -.42, max(q*.42, q*.62), .42, .23, .98, .03, row=band("script"))
    f = Face((.70, -.42, .23), (-.70, -.42, .23), (.70, -.42, 2.9), (-.70, -.42, 2.9))
    o = bone(1.4, 2.6, s=.7)
    for y, s in ((-.42, 1), (-.66, -1)):
        P = [(.7-p[0] if s > 0 else .7-p[0], y, .23+p[1]) for p in o]
        m.poly(TRIM, P if (np.cross(np.subtract(P[1], P[0]), np.subtract(P[3], P[0]))[1] > 0) == (s > 0) else P[::-1], [((p[0]+.7)/4, .76+(p[2]-.23)/2.6*.23) for p in (P if (np.cross(np.subtract(P[1], P[0]), np.subtract(P[3], P[0]))[1] > 0) == (s > 0) else P[::-1])], 1.)
    for i in range(1, len(o)):
        a, b = o[i], o[(i+1) % len(o)]
        c = ((.7-a[0]-b[0]+.7)/2, (a[1]+b[1])/2+.23)
        toward(m, WHITE, ((.7-a[0], -.42, .23+a[1]), (.7-b[0], -.42, .23+b[1]), (.7-b[0], -.66, .23+b[1]), (.7-a[0], -.66, .23+a[1])), (c[0]*9, -.54, .5+(c[1]-.5)*9), .9)
    parts.band(m, f, o, .13, .06, TRIM, band("plain"))
    crystal(m, (0, -.40, 2.25), .34, .07, seed=5)
    m.solid((0, .05, .115), (1.9, 1.6, .23))
    m.solid((0, .06, .45), (.84, .72, .44))
    for q in (-1, 1):
        m.solid((q*.52, 0, .6), (.2, .84, .76))
    m.solid((0, -.54, 1.5), (1.3, .26, 2.6))
    return m


def plinth(w=.8, h=.9, rods=False, row="wells"):
    """A square plinth. rods: a pair of silver rods stands on it, for one of the posed dead."""
    m = Mesh()
    slab(m, TRIM, -w/2-.08, -w/2-.08, w/2+.08, w/2+.08, 0, .14, .02, row=band("mould"))
    slab(m, TRIM, -w/2+.04, -w/2+.04, w/2-.04, w/2-.04, .14, h-.10, 0, row=band(row))
    slab(m, TRIM, -w/2-.03, -w/2-.03, w/2+.03, w/2+.03, h-.10, h, .02, row=band("plain"), under=True)
    m.solid((0, 0, h/2), (w, w, h))
    if rods:
        for q in (-1, 1):
            craft.member(m, (q*.13, -.10, h), (q*.10, -.10, h+1.25), .026, .026, SILVER, "bar", arris=0.)
            craft.member(m, (q*.13, -.10, h), (q*.13, -.10, h+.05), .09, .09, SILVER, "strap", arris=.004)
        craft.member(m, (-.12, -.10, h+.86), (.12, -.10, h+.86), .02, .05, SILVER, "strap", arris=0.)
    return m


def cabinet(w=1.8, h=2.1, d=.52, shelves=4):
    """A stone press against a wall: open shelves 0.44 m deep between two half columns, for scrolls, tools and glass."""
    m = Mesh()
    slab(m, TRIM, -w/2, 0, w/2, d, 0, .16, .02, row=band("mould"))
    m.solid((0, d/2, .08), (w, d, .16))
    for q in (-1, 1):
        x0, x1 = sorted((q*w/2, q*(w/2-.14)))
        slab(m, TRIM, x0, 0, x1, d-.03, .16, h-.2, 0, row=band("flutes"))
        m.solid(((x0+x1)/2, d/2, h/2), (.14, d, h))
    m.quad(WHITE, (w/2, .03, .16), (-w/2, .03, .16), (-w/2, .03, h-.2), (w/2, .03, h-.2), None, .5)
    m.solid((0, .02, h/2), (w, .04, h))
    for i in range(1, shelves):
        z = .16+(h-.36)*i/shelves
        slab(m, TRIM, -w/2+.14, .03, w/2-.14, d-.05, z-.05, z, .008, row=band("plain"), under=True)
        m.solid((0, d/2, z-.025), (w-.28, d-.08, .05))
    slab(m, TRIM, -w/2-.05, 0, w/2+.05, d+.05, h-.2, h, .03, row=band("script"), under=True)
    m.solid((0, d/2, h-.1), (w, d, .2))
    return m


# ---- the round: seats, rims, shafts, domes ------------------------------------------------------------------------------------------------------------------

def arc(r, a0, a1, n):
    A = np.linspace(a0, a1, n+1)
    return np.stack([r*np.cos(A), r*np.sin(A)], -1)


def ringband(m, mat, r0, z0, r1, z1, a0, a1, n=2, row=None, col=1.):
    """The piece of a cone between two rings, seen from above or from within the ring."""
    p, q = arc(r0, a0, a1, n), arc(r1, a0, a1, n)
    P = np.stack([np.column_stack((p, np.full(n+1, z0))), np.column_stack((q, np.full(n+1, z1)))])
    k = TILE[mat]
    s = np.linspace(a0, a1, n+1)*max(r0, r1)/k
    L = math.hypot(r1-r0, z1-z0)
    v = (0, L/k) if row is None else row
    uv = np.stack([np.stack([s, 0*s+v[0]], -1), np.stack([s, 0*s+v[1]], -1)])
    c = np.broadcast_to(np.asarray(col, float).reshape(-1, 1) if np.ndim(col) else float(col), (2, n+1))
    m.grid(mat, P, uv, c, True)
    N = m.parts[mat][-1][3].reshape(-1, 3).mean(0)
    X = P.reshape(-1, 3).mean(0)
    want = np.array((-X[0], -X[1], 0))*(abs(z1-z0) > abs(r1-r0))+np.array((0, 0, 9.))*(abs(z1-z0) <= abs(r1-r0))
    if N @ want < 0:
        m.parts[mat].pop()
        m.grid(mat, P, uv, c, True, back=True)
    return m


def _tread(m, g, x, back, w, bottom, top):
    """A hollow worn into the middle of the step, with lichen on both cheeks."""
    y = w*np.array([-1.,-.78,g.uniform(-.35,.35),.76,1.])
    wear = g.uniform(.004,.031,5)
    wear[[0,-1]] += g.uniform(.022,.061,2)
    front = x+wear
    h = top-np.array([.018,.003,.011,.002,.016])-wear*.2
    X = np.stack([front+.012,front,front+.041,np.full(5,back)])
    Y = np.broadcast_to(y,X.shape)
    Z = np.stack([np.full(5,bottom),h-.036-wear*.26,h,h+.003])
    P = np.stack([X,Y,Z],axis=-1)
    C = np.array([.27,.68,1.,.61])[:,None,None]*np.array([.29,.77,1.,.72,.31])[None,:,None]
    C = C*g.uniform(.8,1.14,(4,5,1))*np.array([1.08,.96,.76])
    uv = np.stack(np.meshgrid(y,[bottom-top,-.043,0.,back-x]),axis=-1)/TILE[FLOOD]+g.random(2)
    m.grid(FLOOD,P,uv,C,back=True)
    for j in (0,-1):
        side = [*P[:,j],(back,y[j],bottom)]
        m.poly(FLOOD,side if j else side[::-1],col=.34)
    m.quad(FLOOD,P[3,0],(back,-w,bottom),(back,w,bottom),P[3,-1],col=.24)
    return P


def seats(rows=10, r0=7.5, deep=.80, rise=.42, span=math.pi/12, state="whole", seed=0, aisle=False):
    """A wedge of curved seats, 15 degrees about the +x axis, rising outward from the stage at z = 0. state: whole, worn, broken. aisle: a stair of half steps up its middle."""
    m, g = Mesh(), rng(f"seats{state}{seed}{aisle}")
    # Cut each row to its own stagger. The two rims share a bearing line,
    # but the projecting bead is scalloped and chipped at every bed joint.
    damp = rng(f"seat-green{state}{seed}{aisle}")

    faults = rng(f"faults{state}{seed}{aisle}")
    scars = rng(f"seat-scars{state}{seed}{aisle}")
    # Keep exact contact points for patina, including ragged edges of broken rows.
    m.seat_lips = [[] for _ in range(rows)]
    m.seat_aisle = .55 if aisle else 0.
    m.treads = []
    wear = rng(f"seat-wear{seed}{state}{aisle}")
    joint_r = np.array([.067,.10,.103,.098,.105,.135,.53*deep,deep+.077])
    joint_z = np.array([-.16,.62,.747,.915,.991,1.,.979,.911])*rise-np.array([0.,0.,.045,.075,.079,.073,.054,.018])

    def stones(lo, hi, row, r, z, out):
        length = (hi-lo)*r
        count = max(1, round(length/damp.uniform(1.04,1.64)))
        cuts = list(np.linspace(lo,hi,count+1))
        for j in range(1,count):
            cuts[j] += damp.uniform(-.19,.19)*(hi-lo)/count
        for j,(left,right) in enumerate(zip(cuts,cuts[1:])):
            size = (right-left)*r
            chip = damp.uniform(.18,.81)
            t = np.array([0.,.027,.088,chip-.049,chip,chip+.039,.919,.978,1.])
            t[1:3] *= scars.uniform(.53,1.31)
            t[3] = chip-min(chip-.129,scars.uniform(.012,.041))
            t[5] = chip+min(.878-chip,scars.uniform(.009,.048))
            t[-3:-1] = 1.-(1.-t[-3:-1])*scars.uniform(.46,1.36)
            theta = left+(right-left)*t
            inset = np.array([1.,.38,.091,0.,0.,0.,.07,.32,1.])
            spall = inset*damp.uniform(.013,.081)
            damage = damp.uniform(.012,.036) if damp.random()<.64 else .009
            spall[3:6] = np.array([scars.uniform(.06,.74),1.,scars.uniform(.05,.61)])*damage
            spall += damp.uniform(0.,.008,len(t))
            # Tiny secondary losses interrupt the long planes either side of the nick.
            spall[[2,6]] += scars.uniform(.001,.029,2)
            wet = np.clip(.66*inset+.15+damp.uniform(-.22,.43,len(t))+1.9*spall,0.,1.)
            # Head of the lip, chamfer, worn seat and sloping drainage channel.
            radii = np.array([.067,.05,-.020+out,-.029+out,.008+out,.079,.53*deep,deep+.077])
            heights = np.array([-.16,.62,.747,.915,.991,1.,.979,.911])*rise
            dist = r+radii[:,None]+spall[None]*np.array([0.,.24,.72,.83,1.,.56,0.,0.])[:,None]
            level = z+heights[:,None]-spall[None]*np.array([0.,0.,.39,.78,.73,.32,.064,0.])[:,None]
            # Neighbouring blocks shear at different angles across their bevels.
            for edge in [1,2,4,6,7]:
                depth = faults.uniform(.004,.026) if edge!=4 else damage*.24
                shear = faults.uniform(.21,1.,4)*depth
                dist[2:6,edge] += shear
                level[2:6,edge] -= shear[::-1]
            # Shared ends converge at the mortar rather than exposing a cut through the row.
            # The dished centre drains back to a silted groove.
            level[5:7,1:-1] -= wear.uniform(.001,.023,(2,7))
            dist[5,1:-1] += wear.uniform(.003,.047,7)
            dist[:,[0,-1]] = r+joint_r[:,None]
            level[:,[0,-1]] = z+joint_z[:,None]
            P = np.stack((dist*np.cos(theta),dist*np.sin(theta),level),axis=-1)
            wetness = wet[None,:,None]*np.array([1.22,1.15,.87,1.04,.84,.62,.94,1.])[:,None,None]
            c = np.maximum(.043,1.-wetness*np.array([.95,.84,1.19]))**1.46
            c *= np.array([.37,.82,.63,.86,.96,1.,.72,.28])[:,None,None]
            c[:,[0,-1]] *= .34
            c *= np.array([1.23,1.,.79])
            c[4:7] *= wear.uniform(.6,1.22,(3,9,1))
            # Rust and green wash descend from the break, with a dark tide line
            # below the moulding. Keep the polished high points bright.
            runnel = np.array([1.,.63,.17,.16,1.,.41,.14,.39,1.])*scars.uniform(.5,1.)
            stain = np.array([1.,.83,.94,.63,.26,.13,.28,.81])[:,None]*runnel
            c *= 1.-stain[...,None]*np.array([.74,.57,.89])
            if not aisle or abs(P[3,4,1])>.81:
                m.seat_lips[row].append(P)
            for mat,start,stop in ((TRIM if row%3==0 else FLOOD,0,2),(FLOOD,1,7),(FLOOD,6,8)):
                u = t*size/(4 if mat==TRIM else 2.6)+damp.random()
                if start==0:
                    v = band("knots") if row%3==0 else damp.uniform(.05,.75)+np.array([0.,.112])
                    c[0]*=np.array([.55,.74,.37])
                    c[1]*=.91+.18*np.sin(theta*380)[:,None]
                else:
                    v = np.cumsum(np.hypot(np.diff(radii),np.diff(heights)))[start-1:stop-1]/2.6+damp.uniform(.1,.75)
                uv = np.stack(np.meshgrid(u,v),axis=2)
                m.grid(mat,P[start:stop],uv,c[start:stop],True,back=True)
                if start==1:
                    # Keep the rubbed portions smooth. Split the normals only
                    # on the fractured planes along a joint or deep nick.
                    xyz,_,colour,normals = m.parts[mat][-1]
                    face = unit(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]))
                    offset = np.arctan2(xyz[...,1],xyz[...,0]).mean(1)
                    u = (offset-left)/(right-left)
                    broken = (u<t[1]) | (u>t[-2]) | ((u>t[3]) & (u<t[5]) & (damage>.03))
                    broken &= xyz[...,2].mean(1)>z+.69*rise
                    normals[broken] = face[broken,None]
                    colour[broken] *= faults.uniform(.55,1.62,(broken.sum(),1,1))
    a0, a1 = -span/2, span/2
    for i in range(rows):
        r, z = r0+i*deep, i*rise
        lost = state == "broken" and g.random() < .45
        o = g.uniform(-.03, .03)*(state != "whole")
        cut = sorted((a0+span*g.uniform(.1, .5), a0+span*g.uniform(.55, .95))) if lost else None
        for b0, b1, gone in ((a0, cut[0], 0), (cut[0], cut[1], 1), (cut[1], a1, 0)) if lost else ((a0, a1, 0),):
            if gone:                                        # the seat has broken away to its bed of rubble
                # Keep both bearing edges, drop the centre into a sunken bed.
                theta = np.linspace(b0,b1,5)
                sink = np.array([0.,.13,.23,.18,0.])*rise
                R = r+joint_r[:,None]+np.array([0.,.17,.68,.89,1.,.98,.27,0.])[:,None]*sink
                Z = z+joint_z[:,None]-np.array([0.,.69,.78,.92,1.,.91,.52,0.])[:,None]*sink
                P = np.stack([R*np.cos(theta),R*np.sin(theta),Z],axis=-1)
                uv = np.stack(np.meshgrid(theta*r,np.cumsum(np.hypot(np.diff(joint_r,prepend=0),np.diff(joint_z,prepend=0)))),axis=-1)/3.
                m.grid(FLOOD,P,uv,wear.uniform(.19,.56,(8,5)),back=True)
                block(m,P[5,2]-(0.,0.,.024),g,.36,FLOOD,.48)
                continue
            stones(b0,b1,i,r,z,o)
        q = 0.
        m.solid(((r+deep/2)*math.cos(q), 0, z+rise/2-.3), (deep+.10, 2*(r+deep)*math.tan(span/2), rise+.6))
        if aisle:
            w = m.seat_aisle
            m.treads.append(_tread(m,wear,r-.45,r+.15,w,z-.09,z+rise/2+.012))
            m.treads.append(_tread(m,wear,r-.086,r+deep,w,z+rise*.36,z+rise+.023))
            m.solid((r-.2, 0, z+rise/4), (.44, 2*w, rise/2))
        elif state != "whole" and g.random() < .25:
            # A thin lateral threads the drain and dives back under the rim.
            reach = min(.83, r*span*.42)
            sway = g.uniform(-.045,.045,5)
            path = [(r+deep*(.69+.14*math.sin(t*4.1))+sway[k], reach*t,
                     z+rise-.006-.061*t*t) for k,t in enumerate(np.linspace(-1.,1.,5))]
            root(m,path,.036)
    return m


def seat_end(rows=10, deep=.80, rise=.42, thickness=.52):
    """Stepped retaining cheek across the exposed cut at either end of a fan.

    Local x runs from the foot towards the rim. The middle of the masonry
    straddles the radial cut. Its buried half backs the outermost seat stones.
    """
    m = Mesh()
    for i in range(rows):
        x, end = i*deep, rows*deep
        z = i*rise
        y = thickness/2
        bed = z if i else -.25
        slab(m, TRIM if i%3==0 else FLOOD, x, -y, end, y, bed, z+rise+.015, .018,
             row=band("knots") if i%3==0 else None)
        m.solid(((x+end)/2, 0, (bed+z+rise)/2), (end-x, thickness, z+rise-bed))
    for rows in m.parts.values():
        for p,_,c,_ in rows:
            x,y,z=p.transpose(2,0,1)
            wet=np.clip(.75+.17*np.cos(9*x+2*z)+.28*np.sin(27*x-1.5*z)
                        -.21*np.sin(13*z),0.,1.)
            c*=1.-wet[...,None]*[.82,.69,.85]
    return m


def backfill(width=3., depth=3., height=4.6, ledge=0.):
    """Retaining course below exposed hilltop paving. Top at zero, back on -Y."""
    m = Mesh()
    x, y = width/2, depth/2
    slab(m, WHITE, -x, -y, x, y, -height, -.24, .035, .82, under=True)
    slab(m, TRIM, -x-.02, -y-.02, x+.02, y+.02+ledge, -.32, 0, .03, row=band("mould"), under=True)
    m.solid((0, 0, -height/2), (width,depth,height))
    if ledge:
        m.solid((0,y+ledge/2,-.16),(width,ledge,.32))
    return m


def coping(length=3., breadth=.94, rise=.14):
    """Dressed cap projecting over a wing wall and the engaged piers."""
    m = Mesh()
    slab(m, TRIM, -length/2, -breadth/2, length/2, breadth/2, 0., rise, .026,
         row=band("mould"), under=True)
    m.solid((0, 0, rise/2), (length, breadth, rise))
    return m


def walk(r0=15.5, r1=18.2, span=math.pi/12, col=1., post=True):
    """A wedge of the walk behind the highest seats, with a kerb on its outer side and a block for a column to stand on."""
    m = Mesh()
    ringband(m, PAVE, r0-.1, 0, r1-.35, 0, -span/2, span/2, 3, None, col)
    ringband(m, TRIM, r1-.35, 0, r1-.35, .24, -span/2, span/2, 3, (.13, .24), .9)
    ringband(m, WHITE, r1-.35, .24, r1, .24, -span/2, span/2, 3, None, 1.)
    a, b = arc(r1, -span/2, span/2, 3), None
    for i in range(3):
        toward(m, WHITE, [(*a[i], -.6), (*a[i+1], -.6), (*a[i+1], .24), (*a[i], .24)], (99, 0, 0), .8)
    m.solid(((r0+r1)/2, 0, -.2), (r1-r0+.1, 2*r1*math.tan(span/2), .4))
    m.solid((r1-.17, 0, .1), (.35, 2*r1*math.tan(span/2), .3))
    if post:
        slab(m, TRIM, r1-1.25, -.45, r1-.35, .45, 0, .16, .02, row=band("plain"))
    return m


def lintel(r=17.4, span=math.pi/12, seed=0):
    """A curved beam from column to column round a ring, a frieze of script on both faces. It lies at z = 0."""
    m, g = Mesh(), rng(f"lintel{seed}")
    n = 3
    A = np.linspace(-span/2-.02, span/2+.02, n+1)
    P = np.array([(r*math.cos(a), r*math.sin(a), .32) for a in A])
    for o0, o1, z0, z1, row in ((-.32, -.32, 0, .5, "script"), (.32, .32, 0, .5, "script"), (-.32, .32, 0, 0, "plain"), (-.40, .40, .66, .66, "plain"), (-.32, -.40, .5, .66, "mould"), (.32, .40, .5, .66, "mould")):
        for i in range(n):
            q = [np.array(((r+o)*math.cos(A[k]), (r+o)*math.sin(A[k]), z)) for k, o, z in ((i, o0, z0), (i+1, o0, z0), (i+1, o1, z1), (i, o1, z1))]
            c = P[i]*.5+P[i+1]*.5
            mid = sum(q)/4
            v0, v1 = band(row)
            toward_uv(m, TRIM, q, c+(mid-c)*30, [(i*.38, v0), (i*.38+.38, v0), (i*.38+.38, v1), (i*.38, v1)], .55 if z1 == 0 else 1.)
    for k in (0, -1):
        c = np.array((math.cos(A[k]), math.sin(A[k]), 0))
        toward(m, WHITE, [c*(r-.32), c*(r+.32), c*(r+.4)+(0, 0, .66), c*(r-.4)+(0, 0, .66)], c*r+np.array((-c[1], c[0], 0))*(9 if k else -9), .85)
    m.solid((r, 0, .33), (.7, 2*r*math.tan(span/2), .66))
    return m


def _rib(m, points, normal, width, proud, stone=False):
    """A raised arris with two facets. Use the worn bronze row for the rubbed crest."""
    line = np.asarray(points, float)
    side = unit(np.cross(np.gradient(line, axis=0), normal))*width/2
    P = np.stack((line-side, line+np.multiply(normal, proud), line+side), 1)
    length = np.r_[0., np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    if stone:
        mat, v = TRIM, (.012, .034, .056)
    else:
        mat, v = BRONZE.mat, BRONZE.v("worn", [0., .5, 1.])
    UV = np.stack(np.broadcast_arrays(length[:, None]/TILE[mat], v), -1)
    tone = np.broadcast_to((.62, 1. if stone else 1.35, .62), P.shape[:2])
    for pair in (slice(0, 2), slice(1, 3)):
        m.grid(mat, P[:, pair], UV[:, pair], tone[:, pair])


def _petals(m, radius, count=9, metal=BRONZE, course=None):
    """Three courses of shallow rounded lobes. Each bears two on the next course."""
    half = math.pi/count
    g = rng("wire")
    tarnish = rng(f"verdigris{course}")
    for tier, (lo, hi) in enumerate(((.271, .421), (.421, .64), (.64, .916))):
        if course is not None and tier!=course:
            continue
        # Cut only the crown of the ellipse. The feet meet the prior scallop on the tangent.
        foot = radius*lo*math.cos(half)
        centre = foot-.38*(radius*hi-foot)
        arc_end = math.acos((foot-centre)/(radius*hi-centre))
        t = np.linspace(-arc_end, arc_end, 37 if course is not None else 17)
        x = centre+(radius*hi-centre)*np.cos(t)
        y = radius*lo*math.sin(half)*np.sin(t)/math.sin(arc_end)
        for j in range(count):
            a = (2*j+tier % 2)*half
            c, s = math.cos(a), math.sin(a)
            spine = np.column_stack((x*c-y*s, y*c+x*s, t*0.))
            across = unit(np.cross(np.gradient(spine, axis=0), (0., 0., 1.)))
            # A gilt crest over a bronze bed, chased dark to either side.
            width = radius*.0051*g.uniform(.98, 1.02, len(t))
            width[[0, -1]] *= .69
            profile = across[:, None]*width[:, None, None]*np.array([-1., -.64, .64, 1.])[None, :, None]
            P = spine[:, None]+profile
            P[..., 2] = np.array([.002, .010, .008, .002])-.00065*tier
            length = np.r_[0., np.cumsum(np.linalg.norm(np.diff(spine, axis=0), axis=1))]
            patina = g.uniform(.42, 1.04, (len(t), 1, 1))
            ox=np.clip(np.cos(11*t+2.3*j)+.41*np.sin(34*t-j)-.56,0.,1.)[:,None,None]
            if course is None:
                patina=patina*(1.-ox*np.array([.82,.11,-.42]))
            else:
                # Local losses on one shoulder of the gilding expose the green bed.
                bite = tarnish.uniform(-.91,.94,(len(t),2))
                loss = np.clip(ox[:,0]+bite,0.,1.)
                P[:,1:3] -= across[:,None]*width[:,None,None]*loss[...,None]*np.array([-.46,.46])[None,:,None]
                P[:,1:3,2] -= .004*loss
                patina *= 1.-.34*ox
                # Thin concentric cuts pick up algae in the shade of the bead.
                for q in [-1,1]:
                    rim=P[:,0 if q<0 else -1]
                    T=rim[:,None]+across[:,None]*q*np.array([0.,.012,.028,.037])[None,:,None]
                    # Grit gathers on the lee edge where the chaser drifted.
                    pits=np.clip(.53*np.sin(21*t+j*q)+.41*np.cos(17*t-q)-.28,0.,1.)
                    T[...,2]=[.002,.003,.005,.001]+pits[:,None]*[0,.002,-.004,.001]
                    uv=np.stack(np.broadcast_arrays(length[:,None],metal.v("worn",[.1,.31,.72,.94])), -1)
                    corrosion = np.maximum(pits,loss[:,0 if q<0 else 1])
                    T[:,2] -= across*q*.014*corrosion[:,None]
                    scale = corrosion[:,None,None]*np.array([.92,1.,.67,.92])[None,:,None]
                    tint = [1.,1.,1.]+scale*[-.96,.44,1.74]
                    m.grid(metal.mat,T,uv,tint*np.array([.23,.59,1.46,.56])[None,:,None],back=q<0)
                    # The four deepest pits release copper salts over the
                    # neighbouring stone. Point each fan across its own rim.
                    from stock import WASH
                    from sheets import stains
                    for index in np.argsort(corrosion[1:-1])[-4:]+1:
                        d=across[index]*q
                        width_out=.034+.021*math.sin(index*.81+j)
                        along=np.cross(d,(0.,0.,1.))*(.074+.041*math.cos(index))
                        base=rim[index]+d*.021+(0.,0.,.004)
                        end=base+d*(.035+width_out)
                        u,v,U,V=stains.cells()['moss' if q>0 else 'moss-2']
                        m.quad(WASH,base-along,base+along,end+along*.76,end-along*.64,
                               [(u,v),(U,v),(U,V),(u,V)],(.63,1.11,.84))
            for k in range(3):
                stock, row = (SILVER, "worn") if k == 1 else (metal, "bar")
                uv = np.stack(np.broadcast_arrays(length[:, None]*2, stock.v(row, [0., 1.])), -1)
                tone = patina*np.array([[(1.55, .91, .34), (1.16, .63, .18)]]) if k == 1 else (.65, .67, .47)
                if course is not None:
                    exposed = loss if k==1 else loss[:,[0,0] if k==0 else [1,1]]
                    tone = tone*(1.-exposed[...,None]) + exposed[...,None]*[.063,.56,.46]
                m.grid(stock.mat, P[:, k:k+2], uv, tone)


def chased(course,r=7.5,metal=BRONZE):
    m=Mesh()
    _petals(m,r,metal=metal,course=course)
    return m


def _wash(m, stone, r, n, g):
    """Lichen on the shaded edge, pale worn laps where dancers paced the ring."""
    radii = r*np.array([.93, .915, .884, .84, .78, .71, .6, .5, .435, .33, .27, .21, .17])
    p = np.stack([arc(d, 0, math.tau, n) for d in radii])
    a = np.linspace(0, math.tau, n+1)[None, :]
    edge = np.array([1., .92, .82, .66, .49, .26, .12, .04, .02, .08, .24, .46, .72])[:, None]
    stain = edge*(.61+.32*np.sin(a*3)+.24*np.cos(a*5.0))+g.uniform(-.2, .2, p.shape[:2])
    stain[:, -1] = stain[:, 0]
    # Rain drains along the petals into the outer script. The walk between
    # the two bearings of each petal remains pale from use.
    f=radii[:,None]/r
    track=np.clip(.54+.45*np.cos(8*a+f*.71)+.18*np.sin(5*a),0.,1.)
    stain+=.53*track**3*(np.sin(11*f-2*a)**2+.22)*(f>.29)
    colour = (.93, .86, .76)-np.clip(stain, 0., 1.)[..., None]*(.72, .53, .64)
    P = np.concatenate([p, 0*p[..., :1]], -1)
    m.grid(stone, P, p/TILE[stone], colour)


def _fissures(m, stone, r, g):
    """Branching fractures with a flaked lip, most often where seat water pools."""
    for i in range(11):
        angle = g.uniform(0, math.tau)
        X = np.array([math.cos(angle), math.sin(angle), 0.])
        Y = np.array([-X[1], X[0], 0.])
        start = X*r*.986
        for j in range(2):
            t = np.linspace(0, 1, 9 if j == 0 else 5)
            run = X*r*g.uniform(.14, .37) if j == 0 else (Y*(-1)**i+.41*X)*r*.102
            side = unit(np.cross((0, 0, 1.), run))
            P = start-run*t[:, None]+side*(g.uniform(-.11, .11, len(t))*np.sin(t*math.pi))[:, None]
            w = g.uniform(.008, .051, len(t))*(1.-.94*t)
            pts = P[:, None]+side*w[:, None, None]*np.array([-1., .18, 1.])[None, :, None]
            pts[..., 2] = [.001, .0028, .001]
            tone = np.broadcast_to([.38, .055, .85], pts.shape[:2])
            m.grid(stone, pts, pts[..., :2]/TILE[stone], tone, False)
            if j == 0:
                start = P[g.integers(2, 7)]


def disc(r=7.5, n=48, mark=True, moss=True, stone=FLOOD, metal=BRONZE, separate=False):
    """The singers' stage. Engraved borders enclose a single veined bed of marble."""
    m = Mesh()
    g = rng("quill")
    rings = [(r, 0., None, PAVE)]
    if mark:
        _wash(m, stone, r, n, g)
        rings = [(r, r*.93, band("script"), TRIM), (r*.17, 0., band("wells"), TRIM)]
    for r0, r1, row, mat in rings:
        a, b = arc(r0, 0, math.tau, n), arc(r1, 0, math.tau, n)
        P = np.stack([np.column_stack((a, 0*a[:, 0])), np.column_stack((b, 0*b[:, 0]))])
        s = np.linspace(0, max(1, round(math.tau*r0/4)), n+1)
        uv = np.stack([np.stack([s, 0*s+row[0]], -1), np.stack([s, 0*s+row[1]], -1)]) if row else P[..., :2]/TILE[mat]
        tone = (.65, .61, .48) if mark else .95
        if mark and moss:
            # Water stands against the lip of the first tier and fans back
            # over the script. Narrower tongues run from the central socket.
            theta=np.linspace(0,math.tau,n+1)
            pool=np.clip(.35+.29*np.sin(7*theta)+.28*np.sin(19*theta+.84)+
                         .13*np.cos(31*theta)+.12*np.sin(theta),0,1)
            wet=np.array([1.,.52] if r1 else [.51,1.])[:,None]*pool
            tone=np.asarray(tone)*(1.-wet[...,None]*[.84,.63,.9])
        m.grid(mat, P, uv, tone, False)
    if mark:
        if not separate:
            _petals(m, r, metal=metal)
        for fraction, width in ((.115, .016), (.17, .026), (.214, .023), (.255, .028),
                                (.27, .011), (.93, .029), (.968, .013)):
            radius = r*fraction
            ringband(m, metal.mat, radius-width, .004, radius+width, .004, 0., math.tau,
                     n, metal.v("worn", [0., 1.]), 1.3)
            if moss:
                xyz,_,colour,_ = m.parts[metal.mat][-1]
                a = np.arctan2(xyz[...,1],xyz[...,0])
                salt = np.clip(.81*np.sin(13*a+radius)+.63*np.cos(37*a-radius)-.33,0.,1.)
                colour *= 1.+salt[...,None]*[-.94,-.47,.21]
    if mark and moss:
        from lite import cliff
        _fissures(m, stone, r, g)
        cover = bays.m_cover(m)
        from sheets import stains, strewn
        from stock import WASH, SHED
        cells=stains.cells()
        # Splash runs out across the concentric cuts in broken channels.
        # The leeward arc beneath the benches holds most of the debris.
        pockets=[]
        for i in range(67):
            a=g.uniform(0,math.tau) if i<22 else g.uniform(0,math.pi)
            d=g.uniform(.46,1.17) if i<12 else r*g.uniform(.944,.993)
            X=np.array([math.cos(a),math.sin(a),0.])
            Y=np.array([-X[1],X[0],0.])
            width=g.uniform(.052,.17) if i>=12 else g.uniform(.052,.107)
            for j in range(2):
                dr=g.uniform(.08,.32) if i>=12 else g.uniform(.09,.25)
                centre=d*X+Y*g.uniform(-width,width)-X*g.uniform(0,dr*.32)
                centre[2]=.005+j*.0017+g.uniform(-.0005,.0005)
                u,v,w,h=cells[g.choice(['moss','moss-2'])]
                side=Y*g.uniform(.42,.98)*width
                fall=dr*(X+g.uniform(-.42,.42)*Y)*.52
                quad=[centre-side-fall,centre-side+fall,centre+side+fall,centre+side-fall]
                m.quad(WASH,*quad,[(u,v),(u,h),(w,h),(w,v)],g.uniform(.56,1.37))
                if j==0:
                    pockets.append(centre)
                    if g.random()<.56:
                        # A curled edge just clears the film along the inlay.
                        top=centre+X*.105+(0,0,g.uniform(.03,.09))
                        cliff.card(cover,top-.33*side,top+.33*side,centre-top,'moss',
                                   bow=.014,col=1.29,N=(0,0,1))
        strewn.lay(m,SHED,pockets,size=.25,z=.005,seed=14,
                   kinds=('wisp',),col=(1.16,1.09,.85))
        strewn.lay(m,SHED,pockets[13::2],size=.33,z=.008,seed=114,
                   kinds=('wisp',),col=(1.36,1.26,.94))
    for i in range(6):
        m.solid((0, 0, -.25), (2*r*math.cos(math.pi/12), 2*r*math.sin(math.pi/12), .5), i*math.pi/6)
    return m


def rim(r=12., wide=1.5, top=1., deep=2.6, span=math.pi/12, state="whole", seed=0):
    """A wedge of a basin's wall about +x: a broad rim to walk on, carved without, a drop to the basin's floor within. state broken: its lip has slid in."""
    m, g = Mesh(), rng(f"rim{state}{seed}")
    a0, a1, n = -span/2, span/2, 3
    R = r+wide
    low = .0 if state == "whole" else -.35
    ringband(m, WHITE, r, -deep, r, top+low-.12, a0, a1, n, None, [.35, .9])
    ringband(m, TRIM, r-.07, top+low-.12, r-.07, top+low, a0, a1, n, (.02, .05), .95)
    ringband(m, PAVE, r-.07, top+low, R+.07, top, a0, a1, n, None, 1.)
    for z0, z1, o0, o1, row in ((-.7, -.02, .22, .22, (.13, .24)), (-.02, .06, .22, .02, (.13, .16)), (.06, top-.14, .02, .02, band("wells")), (top-.14, top, .09, .07, (.02, .05))):      # outside
        a, b = arc(R+o0, a0, a1, n), arc(R+o1, a0, a1, n)
        P = np.stack([np.column_stack((a, 0*a[:, 0]+z0)), np.column_stack((b, 0*b[:, 0]+z1))])
        s = np.linspace(a0, a1, n+1)*R/4
        m.grid(TRIM, P, np.stack([np.stack([s, 0*s+row[0]], -1), np.stack([s, 0*s+row[1]], -1)]), [[.7]*(n+1), [1.]*(n+1)] if z0 < 0 else .97, True)
        if m.parts[TRIM][-1][3].reshape(-1, 3).mean(0)[0] < 0 and z1-z0 > .1:
            u = m.parts[TRIM].pop()
            m._put(TRIM, *[x[:, ::-1] for x in u[:3]], -u[3][:, ::-1])
    if state != "whole":
        for i in range(4):
            block(m, (r-g.uniform(.1, .7), g.uniform(-1.2, 1.2), -deep+.2), g, .6)
    m.solid((r+wide/2, 0, (top+low*.5-deep)/2), (wide+.14, 2*R*math.tan(span/2), top+low*.5+deep))
    return m


def steps(w=2.4, rise=1., tread=.32, riser=.166, cheeks=True):
    """A free flight against a wall: its top step ends at y = 0 at height `rise`, its foot is on -y."""
    m = Mesh()
    n = max(1, round(rise/riser))
    h = rise/n
    for i in range(n):
        slab(m, PAVE, -w/2, -(n-i)*tread, w/2, 0. if i == n-1 else -(n-i-1)*tread+.02, i*h-(.3 if i == 0 else .0), (i+1)*h, .015, .95)
        m.solid((0, -(n-i)*tread/2, (i+.5)*h-.1), (w, (n-i)*tread, h+.2))
    if cheeks:
        L = n*tread
        for q in (-1, 1):
            x0, x1 = sorted((q*w/2, q*(w/2+.34)))
            slab(m, TRIM, x0, -L-.1, x1, 0, -.3, .42, .02, row=band("mould"))
            slab(m, TRIM, x0, -L*.5, x1, 0, .40, rise+.12, .02, row=band("plain"))
            m.solid(((x0+x1)/2, -L/2, .05), (.34, L+.1, .74))
            m.solid(((x0+x1)/2, -L/4, rise/2), (.34, L/2, rise+.2))
    return m


SIDES_OF = {8: 3.6213, 12: 5.5981}                          # a ring of 3 m bays: how many, and how far their faces are from the middle


def round_floor(n=12, mat=PAVE, mark=True, z=0.):
    m = disc(SIDES_OF[n]/math.cos(math.pi/n)+.02, 24, mark, moss=False)
    return m


def dome(n=8, high=2.8, eye=0., broken=0., seed=0):
    """The ceiling of a round room, its foot at z = 0: ribs on the piers, wells cut between. eye: radius of the opening at its crown. broken: the share of its panels gone."""
    m, g = Mesh(), rng(f"dome{n}{seed}")
    R = SIDES_OF[n]/math.cos(math.pi/n)
    lv = 5
    t = np.linspace(0, 1, lv+1)
    q = [(R*math.cos(v*math.pi/2) if not eye else eye+(R-eye)*math.cos(v*math.pi/2), high*math.sin(v*math.pi/2)) for v in t]
    for i in range(n):
        a0, a1 = (i-.5)*math.tau/n, (i+.5)*math.tau/n
        for j in range(lv):
            (r0, z0), (r1, z1) = q[j], q[j+1]
            if g.random() < broken and j > 0:
                continue
            P = [np.array((r*math.cos(a), r*math.sin(a), z)) for r, z, a in ((r0, z0, a0), (r0, z0, a1), (r1, z1, a1), (r1, z1, a0))]
            v0, v1 = band("wells")
            u = (0, .25*max(1, round(12/n)))
            toward_uv(m, TRIM, P if r1 > .05 else P[:3], (0, 0, -.5), [(u[0], v0), (u[1], v0), (u[1] if r1 > .05 else u[1]/2, v1), (u[0], v1)][:4 if r1 > .05 else 3], (.9, .85, .78, .7, .62)[j])
        craft.bent(m, [np.array(((r-.05)*math.cos(a0), (r-.05)*math.sin(a0), z-.05)) for r, z in q[:-1 if not eye else None]], .20, .22, RIB, "rib", up=(-math.sin(a0), math.cos(a0), 0), arris=0.)
    m.solid((0, 0, high+.3), (R*1.2, R*1.2, .5))
    return m


RIB = craft.Stock(TRIM, {"rib": (.89, .985), "end": (.89, .985)}, 4.)


def toward_uv(m, mat, P, eye, uv, col):
    P = np.array(P, float)
    n = np.cross(P[1]-P[0], P[2]-P[0])
    if n @ (np.asarray(eye, float)-P[0]) < 0:
        P, uv = P[::-1], uv[::-1]
    (m.tris if len(P) == 3 else lambda k, Q, u, c: m.quad(k, *Q, u, c))(mat, P, uv, col)


def spiral_step(rise=.75, n=5, wide=1.45, ring=12):
    """The stair of a shaft, one bay of it: five steps that stand out of the wall. The bay's face is at y = 0, the room on +y; it rises towards +x, to the left of whoever faces the wall."""
    m = Mesh()
    ap = SIDES_OF[ring]
    half = math.pi/ring
    A = np.linspace(-half, half, n+1)
    pt = lambda a, r: np.array((r*math.sin(a), ap-r*math.cos(a), 0.))
    for i in range(n):
        a, b = A[i], A[i+1]
        z = rise*(i+1)/n
        ro = lambda a: ap/math.cos(a)
        P = [pt(a, ro(a)), pt(b, ro(b)), pt(b, ap-wide), pt(a, ap-wide)]
        up = [p+(0, 0, z) for p in P]
        dn = [p+(0, 0, z-.34) for p in P]
        toward(m, PAVE, up, (0, 2, 50), 1.)
        toward(m, WHITE, dn, (0, 2, -50), .5)
        toward_uv(m, TRIM, [dn[3], dn[2], up[2], up[3]], (0, ap*3, z), [(0, .13), (.12, .13), (.12, .24), (0, .24)], .95)
        toward(m, WHITE, [dn[0], dn[3], up[3], up[0]], (-60, 1, z), .72)
        c = (pt((a+b)/2, ap-wide/2))
        m.solid((c[0], c[1], z-.2), (abs(P[0][0]-P[1][0])+.12, wide, .4), (a+b)/2)
    return m


def half_dome(r=8.5, foot=3.2, part=12, seed=0):
    """Half of a great white dome, split down one side: `part` wedges of 15 degrees about the middle, its broken edge ragged. Seen from both sides."""
    m, g = Mesh(), rng(f"half{seed}")
    lv = 9
    t = np.linspace(0, 1, lv+1)
    prof = [(r, 0), (r, foot)]+[(r*math.cos(v*math.pi/2)**.9, foot+r*.92*math.sin(v*math.pi/2)) for v in t[1:]]
    top = [lv+1]*(part+1)
    for i in range(part+1):
        e = min(i, part-i)
        top[i] = min(lv+1, 2+round(e*(1.0, 2.2)[i < part/2]+g.uniform(-1.6, 1.6))) if e < 6 else lv+1-int(g.integers(0, 2))
    a = lambda i: (i-part/2)*math.pi/12
    k = TILE[WHITE]
    for i in range(part):
        for j in range(lv+1):
            if j >= min(top[i], top[i+1])+(1 if abs(top[i]-top[i+1]) > 1 and g.random() < .5 else 0):
                continue
            (r0, z0), (r1, z1) = prof[j], prof[j+1]
            f = lambda q, v, off: np.array(((q-off)*math.cos(v), (q-off)*math.sin(v), z0 if q is r0 else z1))
            for off, eye in ((0., 1), (.55, -1)):
                P = [np.array(((q-off*(q > .5))*math.cos(v), (q-off*(q > .5))*math.sin(v), z-off*.6*(j > 1))) for q, z, v in ((r0, z0, a(i)), (r0, z0, a(i+1)), (r1, z1, a(i+1)), (r1, z1, a(i)))]
                c = sum(P)/4
                want = c+(np.array((c[0], c[1], c[2]*.8)))*eye*2
                u = [(i*r*.26/k, j*1.35/k), ((i+1)*r*.26/k, j*1.35/k), ((i+1)*r*.26/k, (j+1)*1.35/k), (i*r*.26/k, (j+1)*1.35/k)]
                if eye < 0 and j > 0:
                    toward_uv(m, TRIM, P if r1 > .1 else P[:3], want, [(i*.25, .752), (i*.25+.25, .752), (i*.25+.25, .998), (i*.25, .998)][:4 if r1 > .1 else 3], .8)
                else:
                    toward_uv(m, WHITE, P if r1 > .1 else P[:3], want, u[:4 if r1 > .1 else 3], .95 if eye > 0 else .8)
            for side in (i, i+1):                            # the thickness where it broke
                o = i-1 if side == i else i+1
                if not 0 <= o < part or j >= min(top[o], top[o+1]):
                    v = a(side)
                    P = [np.array((q*math.cos(v), q*math.sin(v), z)) for q, z in ((r0, z0), (r0-.55, z0-.33*(j > 1)), (r1-.55*(r1 > .5), z1-.33*(j > 0)), (r1, z1))]
                    toward(m, WHITE, P, np.array((r*math.cos(v), r*math.sin(v), z0))+np.array((-math.sin(v), math.cos(v), 0))*(20 if side == i+1 else -20), .72)
            if j+1 >= min(top[i], top[i+1]) and r1 > .5:
                P = [np.array((q*math.cos(v), q*math.sin(v), z1-d)) for q, v, d in ((r1, a(i), 0), (r1, a(i+1), 0), (r1-.55, a(i+1), .33), (r1-.55, a(i), .33))]
                toward(m, WHITE, P, (0, 0, 90), .85)
        v = a(i)+math.pi/24
        m.solid(((r-.28)*math.cos(v), (r-.28)*math.sin(v), foot/2+.6), (.6, 2*r*math.tan(math.pi/24), foot+1.2), v)
    for i in range(0, part+1, 2):                            # ribs without
        j1 = min(top[i], lv)
        P = [np.array(((q+.05)*math.cos(a(i)), (q+.05)*math.sin(a(i)), z)) for q, z in prof[:j1]]
        if len(P) > 1:
            craft.bent(m, P, .42, .30, RIB, "rib", up=(-math.sin(a(i)), math.cos(a(i)), 0), arris=.03)
    return m


def _bearing(m, x, z, span):
    """The two cast cheeks and bright ends of a transverse suspension pin."""
    craft.turned(m, (x, 0, z), (0, 1, 0),
                 [(-span, .063), (-span+.005, .077), (-span+.011, .074),
                  (-span+.021, .098), (-span+.038, .098), (-span+.048, .061),
                  (span-.048, .061), (span-.038, .098), (span-.021, .098),
                  (span-.011, .074), (span-.005, .077), (span, .063)],
                 BRONZE, "bar", sides=12)
    craft.pin(m, (x, -span, z), (x, span, z), .032, SILVER, "worn", sides=10)


def _shoe(m, x, y, z):
    """Flared bronze shoe driven into a stone mortise."""
    craft.turned(m, (x, y, z), (0, 0, 1),
                 [(-.012, .093), (.018, .093), (.031, .078),
                  (.041, .084), (.081, .047), (.125, .054)],
                 BRONZE, "strap", sides=12)


def keystone(live=True, oval=False, chip=0):
    """A keystone on its stand: a tall wedge of white stone that hangs in a bone of bronze over a glowing well."""
    m = Mesh()
    if oval:
        # A slotted foot takes two forked bronze braces. They spring apart to
        # clasp an oval hoop. Only the undamaged pendant still gives light.
        slab(m, TRIM, -.48, -.48, .48, .48, 0, .12, .022, row=band("mould"))
        slab(m, WHITE, -.40, -.40, .40, .40, .12, .70, .023, .78)
        from bloom_ay import bead, folio
        for j in range(4):
            facing=np.array([math.cos(j*math.pi/2),math.sin(j*math.pi/2),0.])
            side=np.cross((0,0,1),facing)
            root=facing*.394+(0,0,.12)
            for i in range(-2,3):
                a=i*.604
                folio(m,root+side*(.017*i),
                      root+side*.369*math.sin(a)+(0,0,.556-.058*i*i),
                      facing,.093,.045,.01,WHITE,.87,n=4,shallow=True)
            for q in [-1,1]:
                t=np.linspace(0,math.pi/2,7)[:,None]
                bead(m,root+.381*q*side*np.cos(t)+np.sin(t)*[0,0,.555],
                     .024,TRIM,normal=facing,n=4)
        slab(m, TRIM, -.46, -.46, .46, .46, .70, .79, .015, row=band("mould"), under=True)
        for q in (-1, 1):
            for y in (-.095, .095):
                _shoe(m, .15*q, y, .79)
                fork = [(.15*q, y, .78), (.17*q, y, .95), (.24*q, .7*y, 1.10),
                        (.37*q, .35*y, 1.26), (.485*q, 0, 1.47)]
                craft.bent(m, fork, .065, .060, BRONZE, "strap", up=(0, 1, 0), taper=.64, arris=.007)
            craft.bent(m, [(.15*q, 0, .78), (.10*q, 0, .98), (0., 0, 1.12)],
                       .065, .165, BRONZE, "bar", up=(0, 1, 0), taper=.45, arris=.006)
            _bearing(m, .48*q, 1.49, .116)
        _bearing(m, 0., 2.80, .152)
        # Blackened wire links alternate planes. The lowest one catches the
        # silver ferrule just above the fractured pendant.
        for j in range(8):
            t=np.linspace(0,math.tau,9)
            a=.023*np.cos(t)
            path=np.stack((a if j%2 else a*0,a*0 if j%2 else a,
                           2.39+.061*j+.041*np.sin(t)),1)
            bead(m,path,.0075,BRONZE.mat if j%2 else SILVER.mat,
                 normal=(0,1,0) if j%2 else (1,0,0),n=4)
        craft.turned(m,(0,0,2.326),(0,0,1),[(0,.045),(.019,.053),(.054,.02),(.073,.023)],
                     SILVER,"worn",sides=8)
        # Two half rings with their scarf joints on the vertical centre line.
        for q in (-1, 1):
            path = [(q*.57*math.sin(a), 0, 1.99-.88*math.cos(a)) for a in np.linspace(0, math.pi, 18)]
            craft.bent(m, path, .053, .077, BRONZE, "strap", up=(0, 1, 0), arris=.012)
            lip = [(.963*x, .039*q, 1.99+.974*(z-1.99)) for x, _, z in path]
            craft.bent(m, lip, .015, .012, SILVER, "worn", up=(0, 1, 0), arris=.002)
        # Each broken shard ends on its own oblique fracture plane.
        n = 7
        angles = np.arange(n)*math.tau/n+.39*chip
        radius = .321 if live else .149
        waist = np.stack([radius*np.cos(angles), radius*np.sin(angles), 1.98+.045*np.sin(angles)], 1)
        end = (0, 0, 1.28) if live else (.045*math.cos(chip), .015, 1.55+.10*chip)
        for i, point in enumerate(waist):
            other = waist[(i+1)%n]
            for a, b, tip in ((point, other, (0, 0, 2.37)), (other, point, end)):
                if live:
                    u=.071*i+(.37 if tip is end else 0.)
                    m.tris(WELK,[a,b,tip],[(u,.05),(u+.076,.05),(u+.052,.76)],.74+.24*math.sin(i*3))
                else:
                    # A quartz splinter retains silver on the broken side.
                    if i in (0,2,3,5,6):
                        m.tris(QUARTZ,[a,b,tip],[(.075*i,.12),(.075*i+.12,.16),(.075*i+.14,.83)],
                               np.array([.41,.94,1.33])*[.31,1.,1.32,.54,.91,1.17,.69][i]
                               *np.array([[.47],[1.],[1.42 if tip is end else .63]]))
                        continue
                    v = SILVER.v("worn", .15)
                    m.tris(SILVER.mat, [a,b,tip], [(0,v), (.16,v), (.08,SILVER.v("worn", .86))],
                           [.53, .86, 1.16, .68, .92, .46, 1.08][i])
        if not live:
            # Parallel shards cleave along old growth lines. Frosted outer
            # faces turn around a darker mineral core at the snapped end.
            for j in range(5):
                angle=angles[j]+.47*j
                ray=np.array([math.cos(angle),math.sin(angle),0.])
                centre=ray*.127+[0,0,1.971+.037*math.sin(5*angle)]
                top=centre-ray*.088+[0,0,.231+.046*math.cos(angle)]
                toe=centre+ray*.033+[0,0,-.135-.088*math.sin(3*angle+chip)]
                ring=centre+.069*np.stack([np.cos(angles),np.sin(angles),.37*np.sin(2*angles)],1)
                for k,v in enumerate(ring):
                    u=ring[(k+1)%n]
                    c=np.array([.59,.97,1.36])*(.97+.45*math.sin(angle+k))
                    m.tris(QUARTZ,[v,u,top],[(.18*j,.4),(.18*j+.066,.37),(.18*j+.046,.73)],c)
                    m.tris(QUARTZ,[u,v,toe],[(.18*j+.066,.37),(.18*j,.4),(.18*j+.036,.09)],c*.69)
        m.solid((0, 0, .395), (.93, .93, .79))
        m.solid((0, 0, 1.84), (1.1, .24, 2.10))
        return m
    slab(m, TRIM, -.62, -.62, .62, .62, 0, .18, .02, row=band("mould"))
    slab(m, TRIM, -.44, -.44, .44, .44, .18, .62, 0., row=band("wells"))
    slab(m, TRIM, -.60, -.36, .60, .36, .62, .72, .02, row=band("plain"), under=True)
    o = bone(1.0, 1.75, 8)
    for y in (-.20, .20):
        for side in (-1, 1):
            _shoe(m, .50*side, y, .72)
        craft.bent(m, [np.array((x, y, .72+z)) for x, z in o[1:]]+[np.array((o[0][0], y, .72))], .05, .06, BRONZE, "strap", up=(0, 1, 0), arris=.006)
    # A cross pin carries the stone even after the light has failed.
    _bearing(m, 0., 2.395, .286)
    for q in (-1, 1):
        _bearing(m, .445*q, 1.34, .266)
        for y in (-.20, .20):
            craft.bent(m, [(.445*q, y, 1.34), (.329*q, y, 1.65),
                           (.262*q, y, 1.98), (0, y, 2.395)],
                       .055, .039, SILVER, "worn", up=(0, 1, 0), arris=.006)
    craft.member(m, (0, 0, 1.92), (0, 0, 2.45), .045, .045, BRONZE, "bar", up=(0,1,0), arris=.004)
    slab(m, TRIM, -.195, -.14, .195, .14, 1.92, 2.02, .02, row=band("mould"))
    P = [(-.22, 1.95), (.22, 1.95), (.19, 1.18), (0, .91), (-.185, 1.18)]
    mat = WELK if live else WHITE
    for y, s in ((-.12, -1), (.12, 1)):
        toward(m, mat, [(x, y, z) for x, z in P[:4]], (0, s*9, 1.5))
        toward(m, mat, [(x, y, z) for x, z in (P[0], P[3], P[4])], (0, s*9, 1.5))
    for i in range(5):
        a, b = P[i], P[(i+1) % 5]
        toward(m, mat, [(a[0], -.12, a[1]), (b[0], -.12, b[1]), (b[0], .12, b[1]), (a[0], .12, a[1])], ((a[0]+b[0])*20, 0, 1.55+((a[1]+b[1])/2-1.55)*20), .9)
    if not live:
        for q in range(3):
            craft.member(m, np.array((-.1+q*.08, .122, 1.2+q*.1)), np.array((.02+q*.05, .122, 1.75)), .012, .012, BRONZE, "bar", arris=0.)
    spun(m, (0, 0, .72), [(.24, .0, "plain"), (.21, .05, "plain"), (.02, .02, WELK if live else "plain")], 10)
    m.solid((0, 0, .36), (1., 1., .72))
    m.solid((0, 0, 1.6), (.9, .45, 1.8))
    return m


def sluice(open_=.25):
    """A gate that opens only inward: a round white stone in a slot between two half columns, silted to its middle."""
    m = Mesh()
    for q in (-1, 1):
        slab(m, TRIM, *sorted((q*1.15, q*1.65))[:1], -.25, max(q*1.15, q*1.65), .45, 0, 3.6, .03, row=band("flutes"))
        m.solid((q*1.4, .1, 1.8), (.5, .7, 3.6))
    slab(m, TRIM, -1.8, -.3, 1.8, .55, 3.6, 4.1, .04, row=band("script"), under=True)
    m.solid((0, .1, 3.85), (3.6, .8, .5))
    n = 20
    A = np.linspace(0, math.tau, n+1)
    c = np.array((open_*2, .05, 1.42))
    for y, s in ((.20, 1), (-.10, -1)):
        for r0, r1, row in ((1.40, 1.05, band("knots")), (1.05, .42, band("wells")), (.42, .01, band("plain"))):
            G = np.stack([np.stack([c[0]+r*np.cos(A), 0*A+c[1]+y, c[2]+r*np.sin(A)], -1) for r in (r0, r1)])
            uv = np.stack([np.stack([A/math.tau*2, 0*A+v], -1) for v in row])
            m.grid(TRIM, G, uv, .95, True)
            if m.parts[TRIM][-1][3][..., 1].mean()*s < 0:
                m.parts[TRIM].pop()
                m.grid(TRIM, G, uv, .95, True, back=True)
    G = np.stack([np.stack([c[0]+1.4*np.cos(A), 0*A+c[1]+y, c[2]+1.4*np.sin(A)], -1) for y in (-.10, .20)])
    m.grid(WHITE, G, np.stack([np.stack([A*.35, 0*A+v], -1) for v in (0, .08)]), .8, True)
    m.solid((c[0], .10, 1.42), (2.4, .3, 2.7))
    return m


def silt(x0, y0, x1, y1, high, seed=0, edge=.04, base=0., step=.7):
    """A drift of grey silt over a floor or a fen. high(x, y): how deep it lies."""
    m, g = Mesh(), rng(f"silt{seed}")
    nx, ny = max(2, round((x1-x0)/step)), max(2, round((y1-y0)/step))
    X, Y = np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1)
    P = np.array([[(x, y, high(x, y)+(.05*math.sin(x*2.3)*math.sin(y*1.9) if high(x, y) > .1 else 0)) for y in Y] for x in X])
    C = np.clip(.62+.25*np.clip(P[..., 2]-base, 0, 1.4)+g.uniform(-.06, .06, P.shape[:2]), .3, 1.)
    m.grid(SILT, P, P[..., :2]/TILE[SILT], C, True)
    if m.parts[SILT][-1][3][..., 2].mean() < 0:
        m.parts[SILT].pop()
        m.grid(SILT, P, P[..., :2]/TILE[SILT], C, True, back=True)
    r = m.parts[SILT].pop()                                  # no sheet of it where none lies
    c = r[0].mean(1)
    on = np.array([high(x, y) > base+edge for x, y, _ in c])
    m._put(SILT, *[u[on] for u in r])
    from lite import collide
    for h in collide.follow(m.parts[SILT][-1][0], skin=.2, pitch=.5):
        m.hull(h)
    return m


def stake(h=2.3, seed=0, carved=True):
    """A ward-stake of the Veesa-Teeleel, driven in and leaning; carved: a face looks out of it."""
    from stock import F, W
    m, g = Mesh(), rng(f"stake{seed}")
    lean = np.array((g.uniform(-.06, .06), .22, 1.))
    a = np.array((0, 0, -.4))
    P = [a+lean*t for t in np.linspace(0, h+.4, 6)]
    craft.bent(m, P, .17, .15, W, "beam0", arris=.03, taper=.7, col=.85)
    top = P[-1]
    craft.bent(m, [top-(0, 0, .05), top+(0, .12, .20), top+(0, .30, .26)], .10, .08, W, "beam1", arris=.02, taper=.3, col=.9)
    if carved:
        for q in (-1, 1):
            c = a+lean*(h*.92)+(q*.05, .085, 0)
            craft.member(m, c, c+(q*.02, .03, .10), .05, .05, W, "edge", arris=.01, col=1.1)
            craft.member(m, a+lean*(h*.80)+(q*.075, .07, 0), a+lean*(h*.84)+(q*.02, .13, 0), .03, .03, W, "edge", arris=0., col=1.1)
    craft.lashing(m, a+lean*(h*.62), lean, .17, .15, 5, .016, F)
    for i in range(3):
        p = a+lean*(h*.60)
        craft.rope(m, [p+(.09*(i-1), .09, 0), p+(.10*(i-1), .12, -.22-.06*i), p+(.11*(i-1), .11, -.40-.10*i)], .012, F, sides=4)
    m.solid((0, .22*h/2, h/2), (.2, .4, h))
    return m


# ---- doors and the stage ------------------------------------------------------------------------------------------------------------------------------------

def leaf(w=1.56, t=2.86, bent=False):
    """Their door: one bone of green bronze on a pivot, ribs like reeds, a ring to pull. Its foot is at the origin, its face to +y; the hinge is on -x."""
    m = Mesh()
    o = bone(w, t, 8)
    for y, s in ((.05, 1), (-.05, -1)):
        P = [(x, y, z) for x, z in o]
        toward_poly(m, "AyMetal", P, s, [(p[0]*.5+.5, .04+.40*p[2]/t) for p in P], .8)
    for i in range(len(o)):
        a, b = o[i], o[(i+1) % len(o)]
        toward(m, "AyMetal", [(a[0], -.05, a[1]), (b[0], -.05, b[1]), (b[0], .05, b[1]), (a[0], .05, a[1])], ((a[0]+b[0])*9, 0, t/2+((a[1]+b[1])/2-t/2)*9), .7)
    for y, s in ((.055, 1), (-.055, -1)):
        for q in (.62, .34):
            i = bone(w*q, t*(q*.75+.25), 7)
            craft.bent(m, [np.array((x, y, z+.12)) for x, z in i[1:]]+[np.array((i[0][0], y, .12))], .045, .035, BRONZE, "strap", up=(0, 1, 0), arris=0.)
        craft.member(m, (0, y, .1), (0, y, t-.25), .06, .035, BRONZE, "strap", up=(0, 1, 0), arris=0.)
        for z in (.55, 1.55):
            x = float(np.interp(z, o[1:10][:, 1], o[1:10][:, 0]))-.03
            craft.member(m, (-x, y, z), (x, y, z), .10, .03, BRONZE, "strap", up=(0, 0, 1), arris=0.)
        A = np.linspace(0, math.tau, 11)
        craft.bent(m, [np.array((w*.27+.09*math.cos(a), y+s*.05, 1.12+.09*math.sin(a))) for a in A], .022, .022, BRONZE, "worn", up=(0, 1, 0), arris=0.)
    if bent:
        for rows in m.parts.values():
            for i, (P, U, C, N) in enumerate(rows):
                P = P.copy()
                P[..., 1] += .22*np.clip(P[..., 2]/t, 0, 1)**2*np.sin(P[..., 0]*2.2+.6)
                rows[i] = (P, U, C, N)
    m.solid((0, 0, t/2), (w*.9, .12, t))
    return m


def toward_poly(m, mat, P, s, uv, col):
    n = sum((np.cross(np.subtract(P[i], P[0]), np.subtract(P[i+1], P[0])) for i in range(1, len(P)-1)), np.zeros(3))
    if n[1]*s < 0:
        P, uv = P[::-1], uv[::-1]
    m.poly(mat, P, uv, col)


def stage_bay(kind="grate", seed=0):
    """A bay of a stage wall, 6 m high and finished behind: a tall niche with a bronze grating, or the singers' way with its door thrown down."""
    from bays import wall
    from bays import strip as strip_
    m = Mesh()
    if kind == "way":
        m.add(wall("door"))
    elif kind == "torn":
        m.add(wall("grate", seed))
    else:
        m.add(wall("grate", seed))
        a = Mesh()
        parts.panel(a, Face((bays_B/2, 0, 0), (-bays_B/2, 0, 0), (bays_B/2, 0, H), (-bays_B/2, 0, H)), WHITE, [])
        m.add(a, (0, -.5, 0), math.pi)
    if kind == "grate":
        # Replace the plain grille with one beaten frond. Its stem joins
        # the sill to the keystone and each of its tips enters the reveal.
        m.parts.pop(BRONZE.mat)
        opening = bone(1.7, 2.9)[1:11]
        _rib(m, [(0., -.104, .50), (0., -.104, 3.4)], (0., 1., 0.), .086, .108)
        for i in range(8):
            z = .56 + i*.30
            w = np.interp(z+.55-.50, opening[:,1], opening[:,0])+.035
            for q in (-1, 1):
                line = [(w*q*x, y, z+h) for x, y, h in
                        ((0., -.057, 0.), (.18, -.045, .23), (.48, -.032, .37),
                         (.84, -.047, .45), (1., -.086, .55))]
                _rib(m, line, (0., 1., 0.), .068, .048)
    else:
        # Bridge the reveal between the two independently snapped floor runs.
        slab(m, TRIM, -.83, -.62, .83, .12, -.15, .002, .018, row=band("wells"))
        m.solid((0,-.25,-.08),(1.66,.74,.16))
    m.add(strip_("top", True), (0, 0, H))
    # The same overlapping scales in relief across the white upper course.
    t = np.linspace(-math.pi/2, math.pi/2, 6)
    for x, z in ((-.54, .09), (.54, .09), (0., .47)):
        _rib(m, np.column_stack((x+.54*np.sin(t), 0*t, H+z+.38*np.cos(t))),
             (0., 1., 0.), .098, .085, stone=True)
    slab(m, TRIM, -bays_B/2, -.62, bays_B/2, .30, H+1.5, H+1.72, .03, row=band("plain"))
    if seed:
        from lite import climber
        from stock import FOLIAGE, LEAF, leaf
        green = climber.Look(cells=leaf.cells(FOLIAGE), leaf=LEAF, stem=TRIM,
                             full=.77, flower=.22, size=1.16)
        front = bays.face(z1=H+1.72)
        climber.spill(m, front, .05, (2.95 if seed%2 else 1.6), green,
                      drop=1.7+.48*seed, over=.30, seed=seed+15)
    return m


bays_B = 3.


def rubble(r=1.8, n=14, seed=0, mat=WHITE, big=.55, *, offcuts=False):
    """A spill of fallen blocks, the large ones in the middle."""
    m, g = Mesh(), rng(f"rubble{seed}")
    fracture = rng(f"offcuts{seed}") if offcuts else None
    for i in range(n):
        a, q = g.uniform(0, math.tau), r*math.sqrt(g.uniform(0, 1))
        s = big*g.uniform(.4, 1.)*(1.1-.6*q/r)
        block(m, (q*math.cos(a), q*math.sin(a), .25*(1-q/r)*g.uniform(0, 1)), g, s, mat, g.uniform(.75, .95), solid=s > .3, bed=0., fracture=fracture)
    return m


def coffer(w=1.15, d=.62, h=.62):
    """A lord's stone chest: a small tomb with a ridged lid and bronze at its corners. The player opens the game's container set over it."""
    m = Mesh()
    slab(m, TRIM, -w/2-.05, -d/2-.05, w/2+.05, d/2+.05, 0, .09, .015, row=band("mould"))
    from bloom_ay import bead, folio
    slab(m, WHITE, -w/2, -d/2, w/2, d/2, .09, h-.10, .009, .63)
    slab(m, TRIM, -w/2-.04, -d/2-.04, w/2+.04, d/2+.04, h-.10, h, .02, row=band("mould"), under=True)
    slab(m, TRIM, -w/2+.08, -d/2+.10, w/2-.08, d/2-.10, h-.01, h+.09, .04, row=band("plain"))
    # Centre whole sprays in the clear width between the bronze straps.
    for q in (-1,1):
        for normal,length,offset in [((q,0,0),d,w/2),((0,q,0),w,d/2)]:
            out = np.array(normal)
            side = np.cross((0,0,1),out)
            count = max(1,round((length-.12)/.46))
            span = (length-.12)/count
            rise = h-.19
            for j in range(count):
                foot = out*(offset-.005)+side*span*(j+.5-count/2)+[0,0,.089]
                for i in range(-2,3):
                    tip = foot+side*(span*.408*math.sin(i*.63))+[0,0,rise*(.89-.11*i*i)]
                    folio(m,foot+side*.016*i,tip,out,span*.119,.039,.009,
                          WHITE,1.04-.079*abs(i),n=5,shallow=True)
                t = np.linspace(-math.pi/2,math.pi/2,13)[:,None]
                bead(m,foot+side*.462*span*np.sin(t)+[0,0,.978*rise]*np.cos(t),
                     .019,normal=out,n=5)
    # A bronze hasp bridges the two lobes of the front panel.
    craft.member(m,(0,d/2+.028,h-.027),(0,d/2+.028,h-.244),
                 .061,.034,BRONZE,"strap",arris=.007)
    craft.turned(m,(0,d/2,h-.233),(0,1,0),
                 [(-.004,.053),(.036,.067),(.051,.055),(.057,.027)],
                 BRONZE,"bar",sides=14)
    craft.pin(m,(0,d/2,h-.233),(0,d/2+.057,h-.233),.014,SILVER,"worn",heads=(False,True))
    for q in (-1, 1):
        for s in (-1, 1):
            craft.member(m, (q*(w/2+.005), s*(d/2+.005), .10), (q*(w/2+.005), s*(d/2+.005), h-.10), .09, .09, BRONZE, "strap", arris=.004)
    m.solid((0, 0, h/2), (w+.08, d+.08, h+.1))
    return m


# ---- what the dead places are full of -----------------------------------------------------------------------------------------------------------------------

def guard_stock(m,w,z,tall,d=.49):
    """Retain a solid course of waterlogged paper behind bronze crossbars."""
    for level in (.23,.61):
        craft.member(m,(-w/2+.11,d,z+level*tall),(w/2-.11,d,z+level*tall),
                     .032,.038,BRONZE,"strap",arris=.005)
    for x in np.linspace(.17-w/2,w/2-.17,max(4,round(w/.32))):
        craft.member(m,(x,d+.021,z-.02),(x,d+.021,z+tall),
                     .026,.032,BRONZE,"strap",up=(0,1,0),arris=.004)
    return m


def shelf_books(m, w, d, h, shelves=4, full=.8, seed=0, back=.06, clear=()):
    """Solid courses of ruined paper behind guards. Leave usable shelves clear."""
    from stock import BOOK
    g = rng(f"shelf{seed}")
    for i in range(shelves):
        z = .16+(h-.36)*i/shelves
        if i in clear:
            continue
        guard_stock(m,w,z,(h-.36)/shelves)
        x = -w/2+.17
        while x < w/2-.24:
            if g.random() > full:
                x += g.uniform(.1, .4)
                continue
            L = min(g.uniform(.25, .7), w/2-.17-x)
            t, b = g.uniform(.22, .30), g.uniform(.17, .25)
            if g.random() < .2:
                t, b, L = g.uniform(.08, .2), .24, min(L, .24)
            u, v = g.uniform(0, 1), .02+.25*g.integers(0, 4)
            y0, y1 = back+.10, back+.10+b
            m.quad(BOOK, (x+L, y1, z), (x, y1, z), (x, y1, z+t), (x+L, y1, z+t), [(u+L/2, v), (u, v), (u, v+t/2), (u+L/2, v+t/2)], g.uniform(.7, 1.1))
            m.quad(BOOK, (x, y0, z+t), (x+L, y0, z+t), (x+L, y1, z+t), (x, y1, z+t), [(u, v), (u+L/2, v), (u+L/2, v+.05), (u, v+.05)], .5)
            for e, s in ((x, -1), (x+L, 1)):
                toward(m, BOOK, [(e, y0, z), (e, y1, z), (e, y1, z+t), (e, y0, z+t)], (e+s*9, .3, z), .5)
            x += L+g.uniform(.0, .05)
    return m


def bookcase(w=1.8, h=2.7, seed=0, full=.8, clear=()):
    m = cabinet(w, h, .52, 5)
    return shelf_books(m, w, .52, h, 5, full, seed, clear=clear)


def rock(size, seed=0, tris=900, rough=.16, hole=None, voxel=None, mat=DARK, worn=.25):
    """A slab or boulder of the dark limestone, its beds showing. size: half its width, depth and height, its foot at -.6. hole: (radius, height of its middle, depth from the front) of a round mouth worn through it."""
    import fast_simplification as fs
    from skimage.measure import marching_cubes
    from lite import collide
    s = np.asarray(size, float)
    v = voxel or max(s)/16
    lo, hi = -s-v*3, s+v*3
    ax = [np.arange(a, b+v, v) for a, b in zip(lo, hi)]
    Q = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    e = np.abs(Q)*(1, 1, 1)-s+worn
    F = np.linalg.norm(np.maximum(e, 0), axis=1)+np.minimum(e.max(1), 0)-worn
    n = 0
    for a, k in ((1.1, .6), (2.6, .3), (6., .14)):
        n = n+k*np.sin(Q[:, 0]*a+seed+1.3*np.sin(Q[:, 1]*a))*np.sin(Q[:, 1]*a*1.2+seed*2+np.sin(Q[:, 2]*a))*np.sin(Q[:, 2]*a*.9+seed*3+Q[:, 0]*a*.3)
    beds = np.abs(((Q[:, 2]*1.0+.25*Q[:, 0]+seed) % 1.3)-.65)
    F = F+rough*2*n+.12*np.exp(-(beds/.09)**2)
    if hole:
        r, z, d = hole
        c = np.hypot(Q[:, 0], (Q[:, 2]-z)*.86)-r
        F = np.maximum(F, -np.where(Q[:, 1] < s[1]+1, np.maximum(c, -(Q[:, 1]+s[1]-9)), 9)) if d is None else np.maximum(F, -np.maximum(c, Q[:, 1]-(-s[1]+d)))
    V, T, *_ = marching_cubes(F.reshape([len(a) for a in ax]), 0, spacing=(v,)*3)
    V = V+[a[0] for a in ax]
    if len(T) > tris:
        V, T = fs.simplify(V.astype("f4"), T.astype("i4"), target_count=int(tris), agg=4)
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    ok = np.linalg.norm(n, axis=1) > 1e-7
    T, n = T[ok], n[ok]
    if np.einsum("ij,ij->", n, V[T].mean(1)) < 0:
        T, n = T[:, ::-1], -n
    N = np.zeros_like(V, float)
    for k in range(3):
        np.add.at(N, T[:, k], n)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    u = n/np.linalg.norm(n, axis=1, keepdims=True)
    P = V[T].astype(float)
    side, uv = np.abs(u).argmax(1), np.empty((len(T), 3, 2))
    for a, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
        q = side == a
        uv[q] = np.stack((P[q][..., i], P[q][..., j]), -1)/3.2+a*.3
    green = np.clip((N[:, 2]-.35)*1.6, 0, 1)[:, None]*.55
    col = (1-green)*1.25+green*np.array((.55, .95, .42))*1.1
    m = Mesh()
    m._put(mat, P, uv, np.clip(col*.6, 0, 1)[T], np.where((np.einsum("ijk,ik->ij", N[T], u) > .5)[..., None], N[T], u[:, None]))
    for h in ([V] if not hole else []):
        m.hull(h[np.linspace(0, len(h)-1, min(len(h), 60)).astype(int)])
    if hole:
        r = hole[0]
        for q in (-1, 1):
            m.solid((q*(s[0]+r)/2, 0, 0), (s[0]-r, s[1]*2, s[2]*2))
        m.solid((0, 0, hole[1]+r+(s[2]-hole[1]-r)/2), (2*r, 2*s[1], s[2]-hole[1]-r))
    return m


def tilt(m, about, a):
    """Turn a piece about a level axis through its origin ('x' or 'y')."""
    c, s = math.cos(a), math.sin(a)
    R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) if about == "x" else np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for rows in m.parts.values():
        for i, (P, U, C, N) in enumerate(rows):
            rows[i] = (P @ R.T, U, C, N @ R.T)
    m.hulls = [np.asarray(h) @ R.T for h in m.hulls]
    for b in m.boxes:
        k = np.array([(i, j, q) for i in (-.5, .5) for j in (-.5, .5) for q in (-.5, .5)])*b[3:6]
        d, e = math.cos(b[6]), math.sin(b[6])
        m.hulls.append((k @ np.array([[d, -e, 0], [e, d, 0], [0, 0, 1]]).T+b[:3]) @ R.T)
    m.boxes = []
    return m


def drape(n=6, seed=0, long=(1.2, 3.2), wide=2.6):
    """Roots that hang over an edge at y = 0, z = 0 and down its face on -y."""
    m, g = Mesh(), rng(f"drape{seed}")
    for i in range(n):
        x = g.uniform(-wide, wide)
        P = [np.array((x, .12, -.02)), np.array((x, -.07, .03))]
        L, k = g.uniform(*long), 11
        s, q = g.uniform(0, 6), g.uniform(.03, .09)
        for j in range(1, k+1):
            P.append(np.array((x+q*math.sin(s+j*.9)+q*.6*math.sin(s*2+j*1.7), -.13-.05*math.sin(s+j*.6)**2, -L*j/k)))
        root(m, P, g.uniform(.025, .06), .85, 6)
    return m


# ---- the Orma's things ---------------------------------------------------------------------------------------------------------------------------------------

def smooth(m, c, prof, n=14, squash=1.):
    from stock import WORN
    m.lathe(WORN, c, prof, n, 1.1, squash)


def echo_jar(s=1.):
    """A jar of cut stone that gives back the note of a footstep: it lies on its side in a hole of the wall, its mouth to the way (+y)."""
    m = Mesh()
    smooth(m, (0, 0, 0), [(.02, 0), (.20*s, .04*s), (.30*s, .20*s), (.28*s, .38*s), (.15*s, .52*s), (.17*s, .58*s), (.13*s, .57*s), (.11*s, .50*s), (.2*s, .3*s), (.02, .12*s)])
    return tilt(m, "x", -math.pi/2)


def ringing_stones(n=7):
    """Stone bars on two ridges. The deep stones have the longer sounding cups."""
    from stock import ORT, WORN
    m = Mesh()
    g = rng("ring")
    rock = craft.Stock(ORT, {"r": (.1,.39), "end": (.4,.56)}, 3.2)
    rubbed = craft.Stock(WORN, {"r": (.4,.58), "end": (.2,.35)}, 3.2)
    for q in (-1,1):
        craft.bent(m,[(-1.1,q*.18,.62),(0,q*.15,.66),(1.1,q*.10,.62)],
                   .10,.10,rock,"r",arris=.03,col=.72)
        for x in (-.95,.95):
            # A flared foot and a neck cut back below the rail socket.
            craft.member(m,(x,q*.17,0),(x,q*.15,.62),.16,.16,rock,"r",
                         arris=.05,taper=.75,col=.75)
            craft.turned(m,(x,q*.17,0),(0,0,1),
                         [(0,.121),(.035,.135),(.072,.127),(.096,.104),(.16,.087)],
                         rock,"r",10,.67)
            craft.turned(m,(x,q*.167,0),(0,0,1),
                         [(.427,.072),(.456,.092),(.48,.088),(.494,.079),
                          (.535,.087),(.568,.101),(.60,.092)],rubbed,"r",10,.54)

    # Each cup hangs from two short stone tenons under its note.
    # Its open mouth faces the underside of the bar, clear of the blow.
    for i in range(n):
        x,L = -.9+i*1.8/(n-1),.98-.085*i
        seat = .62+.04*(1-abs(x)/1.1)
        rail = .15+(.03 if x<0 else -.05)*abs(x)/1.1
        # A narrower oval fits between the two collars at either end.
        oval = .56 if i in (0,n-1) else 1.
        for q in (-1,1):
            # Stop each tenon inside the lip, leaving the throat open.
            a,b = sorted([q*.073*oval,q*rail])
            slab(m,ORT,x-.043,a,x+.043,b,seat-.083,seat-.038,.007,.65,under=True)
        h = seat-.043
        low = h-.438+.288*i/(n-1)
        profile = [(0,low),(.064,low+.006),(.086,low+.033),(.092,low+.065),
                   (.077,h-.062),(.065,h-.04),(.103,h-.024),(.107,h+.008),
                   (.085,h+.024),(.055,h+.022),(.049,h-.043),(0,low+.045)]
        r,z = np.array(profile).T[:,:,None]
        a = np.linspace(0,math.tau,max(7,min(9,56//n+1)))
        P = np.stack(np.broadcast_arrays(x+r*np.cos(a),oval*r*np.sin(a),z),-1)
        P[:,-1] = P[:,0]
        uv = np.stack(np.broadcast_arrays(.09*a+.33*i,z+.61*i),-1)/3.2
        tint = np.array([.41,.63,.86,.90,.83,.64,.86,.95,.8,.33,.14,.07])
        m.grid(ORT,P,uv,np.broadcast_to(tint[:,None],P.shape[:2]))

        # The soft bearing stands proud of each rail. Leave an air gap
        # around the thinned centre instead of bedding that into the frame.
        for q in (-1,1):
            slab(m,WORN,x-.059,q*rail-.04,x+.059,q*rail+.04,
                 seat+.021,.716,.012,.36,under=True)

        # Rounded, chipped ends and broad, shallow strike hollows. A
        # pair of thumb grooves marks the limits of the striking area.
        half = [.277,.308,.35,.466,.5]
        if n<=8:
            half.insert(0,.17)
        t = np.r_[-np.array(half[::-1]),0.,half][:,None]
        X,Z = np.array([(-.99,-.39),(-.73,-1.),(.7,-1.),(.99,-.43),
                        (1.,.49),(.7,.93),(0,1.),(-.73,.88),(-1.,.42),(-.99,-.39)]).T
        groove = np.exp(-((abs(t)-.308)/.016)**2)
        end = (2*abs(t))**22
        mid = np.exp(-(t/.18)**2)
        grain = g.uniform(-.045,.045,(len(t),len(X)))
        wid = .085*np.minimum(1.,1.-.48*end-.19*groove-.08*mid+grain)
        thick = .0425*(1.-.32*end-.21*groove+grain)
        sockets = np.exp(-((abs(t)*L-rail)/.07)**4)
        top = np.minimum(.7725,.73+thick*Z-.006*mid*Z)
        bottom = .686+.027*sockets
        P = np.stack(np.broadcast_arrays(x+wid*X,L*t,np.maximum(top,bottom)), -1)
        P[:,-1] = P[:,0]
        u = np.r_[0,np.cumsum(np.hypot(.085*np.diff(X),.0425*np.diff(Z)))]
        uv = np.stack(np.broadcast_arrays(u+.47*i,L*t+.36*i),-1)/3.2
        shade = (.74+.12*Z-.55*groove+.11*mid+grain)*g.uniform(.54,1.)
        # Rubbed centre, rough cut ends. Share the normals across the joint.
        skin = Mesh()
        skin.grid(ORT,P,uv,shade,back=True)
        faces,maps,tint,normals = skin.parts[ORT][0]
        touch = np.abs(faces[...,1].mean(1))<.308*L
        for mat,mask in ((WORN,touch),(ORT,~touch)):
            m.tris(mat,faces[mask],maps[mask],tint[mask],normals[mask])
        for j in (0,-1):
            cap = P[j,:-1]
            m.poly(ORT,cap if j==0 else cap[::-1],col=.68)
    # The stock rails compute arris corners twice, once from each face.
    # Reuse the same position at cap seams without changing split normals.
    for mat,(p,uv,c,normals) in m.merged().items():
        points = p.reshape(-1,3)
        _,first,index = np.unique(points.round(10),axis=0,return_index=True,return_inverse=True)
        m.parts[mat] = [(points[first[index]].reshape(p.shape),uv,c,normals)]
    m.solid((0,0,.39),(2.2,.9,.78))
    return m


def knob_wall(seed=0, w=2.2, h=.7):
    """Writing for fingers: rows of knobs, hollows and short bars on a smooth slab, at the height of a hand. Its back is at y = 0."""
    from stock import WORN
    m, g = Mesh(), rng(f"knobs{seed}")
    k = 3.2
    P = np.array([[(x, .07-.05*max(abs(x)/(w/2), abs(z-.9-h/2)/(h/2))**8, z) for x in np.linspace(w/2, -w/2, 9)] for z in np.linspace(.9, .9+h, 5)])
    m.grid(WORN, P, P[..., [0, 2]]/k, 1.15, True)
    for r in range(4):
        x = -w/2+.12
        while x < w/2-.12:
            z = .9+.11+r*(h-.2)/3.2
            if g.random() < .7:
                c = np.array((x, .068, z))
                q = g.uniform(.016, .028)
                A = np.linspace(0, math.tau, 7)
                R = np.stack([np.stack([c[0]+q*np.cos(A), 0*A+c[1], c[2]+q*np.sin(A)], -1), np.stack([c[0]+q*.6*np.cos(A), 0*A+c[1]+q*.8, c[2]+q*.6*np.sin(A)], -1), np.stack([c[0]+0*A, 0*A+c[1]+q, c[2]+0*A], -1)])
                m.grid(WORN, R, R[..., [0, 2]]/k, 1.4, True, back=True)
            x += g.uniform(.07, .15)
    return m


def foxfire(seed=0, s=1.):
    """Pale fungus that gives its own light: what grew in the Orma's dark after them. Small caps on a patch of rot."""
    m, g = Mesh(), rng(f"fox{seed}")
    for i in range(13):
        a, r = g.uniform(0, math.tau), .55*s*math.sqrt(g.uniform(0, 1))
        h, q = g.uniform(.05, .22)*s, g.uniform(.03, .085)*s
        c = np.array((r*math.cos(a), r*math.sin(a), -.02))
        m.lathe("AyFox", c, [(q*.25, 0), (q*.2, h*.8), (q, h*.82), (q*.75, h+q*.35), (.004, h+q*.5)], 7, np.array((.55, .7, .9, 1., 1.)))
    return m


# ---- the frontier: a living house in a dead arch --------------------------------------------------------------------------------------------------------------

def infill(kind="window", w=5.2, t=4.6, seed=0, inner=False):
    """What closes an arch of the causeway: brick to the hip, plaster between oak above, following the bone. Its outer face is y = 0 looking to -y. kind: door, window, plain."""
    from stock import BRICK, PANE, PLASTER, W as OAK
    m, g = Mesh(), rng(f"infill{kind}{seed}{inner}")
    f = Face((-w/2, 0, 0), (w/2, 0, 0), (-w/2, 0, t), (w/2, 0, t)) if not inner else Face((w/2, .26, 0), (-w/2, .26, 0), (w/2, .26, t), (-w/2, .26, t))
    o = bone(w, t, 9, w/2)
    from shapely import Polygon, box as sbox, get_parts, orient_polygons
    hole = {"door": sbox(w/2-.62, 0, w/2+.62, 2.25), "window": sbox(w/2-.62, 1.35, w/2+.62, 2.55), "plain": Polygon()}[kind]
    whole = Polygon(o)
    courses = [(BRICK, whole & sbox(0, 0, w, 1.12), .85)]
    weathered = not inner and kind != "door"
    if not weathered:
        courses.append((PLASTER, whole & sbox(0, 1.12, w, t), 1.))
    else:
        import lime_ay
        window = kind == "window"
        lime_ay.lime(m,f,[hole.exterior.coords] if window else [],seed,1.27 if window else None,rear=o)
    for mat, part, c in courses:
        for p in get_parts(part-hole):
            if p.geom_type != "Polygon" or p.area < .01:
                continue
            q = np.array(orient_polygons(p).exterior.coords)[:-1]
            m.poly(mat, f.at(q[:, 0], q[:, 1]), f.uv(q[:, 0]+seed*1.3, q[:, 1], mat), c)
    p3 = lambda x, z, d=.03: f.at(x, z, d)
    O = lambda a, b, ww=.17, h=.12, r="beam0": craft.member(m, a, b, ww, h, OAK, r, col=g.uniform(.75, 1.), seed=int(g.integers(999)), up=f.out, arris=.012)
    half = lambda z: float(np.interp(z, o[1:11][:, 1], o[1:11][:, 0]-w/2))
    O(p3(w/2-half(1.12)+.05, 1.14), p3(w/2+half(1.12)-.05, 1.14), .20, .16)
    O(p3(w/2-half(2.72)+.05, 2.72), p3(w/2+half(2.72)-.05, 2.72), .16, .12, "beam1")
    for x in (-1.45, -.75, .75, 1.45):
        zt = float(np.interp(abs(x), o[1:11][::-1, 0]-w/2, o[1:11][::-1, 1]))
        O(p3(w/2+x, 1.2), p3(w/2+x, zt+(.07 if weathered else -.05)), .15, .11)
    high = 2.68 if weathered else 2.6
    for side in (-1,1):
        O(p3(w/2+side*1.45, 1.3), p3(w/2+side*half(2.6)-side*.15, high), .13, .09, "beam1")
    if kind == "window":
        q = [(w/2-.62, 1.35), (w/2+.62, 1.35), (w/2+.62, 2.55), (w/2-.62, 2.55)]
        for i in range(4):
            a, b = q[i], q[(i+1) % 4]
            toward(m, PLASTER, [f.at(*a), f.at(*b), f.at(*b, -.13), f.at(*a, -.13)], f.at(w/2, 1.95, 2.), .7)
        m.quad(PANE, *[f.at(*p, -.12) for p in q], [(0, 0), (1, 0), (1, 1), (0, 1)], 1.)
        for x in (-.62, 0, .62):
            O(p3(w/2+x, 1.3, -.05), p3(w/2+x, 2.6, -.05), .07, .07)
        O(p3(w/2-.8, 1.32, .06), p3(w/2+.8, 1.32, .06), .10, .22, "edge")
        if not inner:
            for q_ in (-1, 1):                               # shutters laid back
                for b in range(3):
                    x = w/2+q_*(.72+b*.19)
                    craft.member(m, p3(x, 1.4, .102), p3(x, 2.52, .102), .18, .035, OAK, f"board{b}", up=f.out, col=.9, arris=0.)
                for z in (1.6, 2.3):
                    craft.member(m, p3(w/2+q_*.64, z, .133), p3(w/2+q_*1.2, z, .133), .09, .03, OAK, "board3", up=f.out, arris=0.)
    elif kind == "door":
        for x in (-.70, .70):
            O(p3(w/2+x, 0, .02), p3(w/2+x, 2.35, .02), .18, .20)
        O(p3(w/2-.85, 2.36, .04), p3(w/2+.85, 2.36, .04), .22, .24)
        for i in range(4):
            q = [(w/2-.62, 0), (w/2+.62, 0), (w/2+.62, 2.25), (w/2-.62, 2.25)]
            a, b = q[i], q[(i+1) % 4]
            toward(m, OAK.mat, [f.at(*a), f.at(*b), f.at(*b, -.26), f.at(*a, -.26)], f.at(w/2, 1., 2.), .6)
    if weathered:
        lime_ay.pegs(m,f,window)
    if not inner:
        if kind == "door":
            for q in (-1, 1):
                m.solid((q*(w/4+.31), .13, t/2), (w/2-.62, .26, t))
            m.solid((0, .13, (2.3+t)/2), (1.24, .26, t-2.3))
        else:
            m.solid((0, .13, t/2), (w, .26, t))
    return m


def oak_leaf(w=1.2, h=2.22):
    """The house's own door: oak boards, two bronze straps taken from the ruin. Hinge at -x, face to -y."""
    from stock import W as OAK
    m = Mesh()
    n = 5
    for i in range(n):
        x = -w/2+(i+.5)*w/n
        craft.member(m, (x, 0, .02), (x, 0, h), w/n-.008, .055, OAK, f"board{i % 4}", up=(0, 1, 0), col=.8+.05*(i % 3), arris=.004)
    for z in (.45, 1.7):
        # Face and return both need fittings. The broad dimension of the
        # strap must follow the height of the door, not its depth.
        for side in (-1,1):
            craft.member(m, (-w/2+.02, side*.04, z), (w*.32, side*.04, z),
                         .024, .132, BRONZE, "strap", arris=.006, taper=.62)
            craft.turned(m,(-w/2+.035,side*.045,z),(0,0,1),
                         [(-.106,.036),(-.072,.047),(.072,.047),(.106,.036)],BRONZE,"bar",8)
        for x in (-w*.39,-w*.22,.0,w*.22):
            craft.pin(m,(x,-.051,z),(x,.051,z),.017,SILVER,"worn")
    x = w/2-.19
    for sign in (-1,1):
        craft.turned(m,(x,0,1.14),(0,sign,0),[(.025,.107),(.053,.088),(.058,.043),(.103,.041)],BRONZE,"bar")
        craft.bent(m,[(x+.09*math.sin(a),sign*.083,1.04+.11*math.cos(a))
                      for a in np.linspace(0,math.tau,20)],.029,.03,BRONZE,"worn",up=(0,1,0),arris=.006)
    craft.pin(m,(x,-.101,1.14),(x,.101,1.14),.029,SILVER,"worn")
    m.solid((0, 0, h/2), (w, .1, h))
    return m


def cascade(seed=0, rows=10, r0=7.5, deep=.8, rise=.42, thickness=.21, *, host=None):
    """A woody runner lodged in the broken tiers, anchored at the upper walk."""
    m, g = Mesh(), rng(f"cascade{seed}")
    from roots_ay import _curve, _root, _canopy
    cover = bays.m_cover(m)
    # The runner occupies the upper rows of its host. Trace the actual
    # sunken mortar between two stones, including a broken stone's edge.
    def grip(path, row, fraction):
        if host is None:
            return
        base = len(host.seat_lips)-rows
        if base+row < 0:
            return
        edges = [stone[5:7,k] for stone in host.seat_lips[base+row] for k in (0,-1)]
        # Exclude the radial cuts shared with the next wedge.
        edges = sorted(edges,key=lambda edge:edge[0,1])[1:-1]
        if not edges:
            return
        edge = min(edges,key=lambda e:abs(e[1,1]-path[-1,1]))
        joint = (1.-fraction)*edge[0]+fraction*edge[1]-[0.,0.,base*rise]
        # Turn down the seam before crossing the seat plane. Keep the last
        # stations on the seam so the tapered end can't cut a corner.
        n = min(len(path)-1,10)
        t = np.minimum(1.,np.linspace(0.,1.68 if rows==4 else 1.45,n))
        path[-n:,:2] += (joint[:2]-path[-n:,:2])*(t*t*(3.-2.*t))[:,None]
        # Let the last few rings fall progressively rather than folding
        # a shallow sweep back on itself when it reaches the joint.
        path[-4:,2] = np.linspace(path[-4,2],joint[2]-.038,4)

    spine = []
    phase = g.uniform(0.,math.tau)
    for i in reversed(range(rows)):
        r = r0+i*deep
        y = .57*math.sin(i*1.23+phase)+.17*math.cos(1.73*i+phase)
        # Leave the fine roots room to separate on either side of the
        # spine. A slow drift avoids a corkscrew seen from the stage.
        drift = .25*math.sin(i*.78+phase)+.29*y if host is not None else y
        z = (i+1)*rise
        girth = thickness*(.19+.81*i/rows)
        if i==rows-1:
            # The narrow end enters the back joint before the wood swells.
            spine.append((r+.91*deep,y+.31,z-.08))
            spine.append((r+.54*deep,drift+.14,z+.84*girth))
        # Bridge several risers in one arc. The fingers grip a lower
        # tread, occasionally following the joint instead of crossing it.
        spine.append((r-.105*deep,drift,z+.021+girth*g.uniform(.92,1.36)))
        if i:
            side = -1 if y>0 else 1
            reach = side*g.uniform(.63,1.24)
            arm = _curve([spine[-1],(r-.36*deep,y+.32*reach,z+.51*girth),
                          (r-.58*deep,y+.68*reach,z-.40*rise),
                          (r-.72*deep,y+.80*reach,z-.91*rise),
                          (r-.84*deep,y+reach,z-1.28*rise)],13)
            grip(arm,i-1,.28)
            # Spread the branch into a load-bearing heel, losing girth
            # only where the wood enters the seam. Keep the toe fixed.
            t = np.linspace(0.,1.,len(arm))
            arm[:-4,1] += side*.25*np.sin(np.linspace(0.,math.pi,len(arm)-4))**2
            heel = min(.119,girth*1.41)*(1.-.84*t**4)
            _root(cover,arm,heel,5,i,.99)
            if i%2:
                _canopy(cover,g,arm[5],g.uniform(.49,.78),droop=.29)
            if not i%2:
                fork = _curve([arm[4],(r-.53*deep,y+.43*reach,z-.32*rise),
                               (r-1.11*deep,y+.24*reach,z-.82*rise),
                               (r-1.56*deep,y+.31*reach,z-2.19*rise)],9)
                grip(fork,i-2,.93)
                fork[:-3,1] -= side*.19*np.sin(np.linspace(0.,math.pi,len(fork)-3))**2
                _root(cover,fork,min(.164,girth)*(.72-.61*np.linspace(0.,1.,len(fork))**3),4,i+.42,.91)
    spine.append((r0-.41*deep,y-.11,-.11))
    path = _curve(spine,round(6.5*rows))
    radius = thickness*np.linspace(1.,.15,len(path))
    radius[:5] *= [.11,.26,.52,.76,.94]
    if host is not None:
        grip(path,-1,.54)
        radius[-5:] *= [1.18,1.26,1.46,1.68,1.32]
    _root(cover,path,radius,7,seed,1.04)
    return m


def laid(m):
    """A thing thrown on its back."""
    from lite.mesh import Mesh
    out = Mesh()
    for k, rows in m.parts.items():
        for p, u, c, n in rows:
            s = lambda v: v[..., [0, 2, 1]]*(1, -1, 1)
            out._put(k, s(p), u, c, s(n))
    out.solid((0, -1.4, .0), (1.4, 2.8, .16))
    return out


def cave_mouth():
    """Where the white hall ends and the lamias' caverns begin: a wide bone broken through to green rock, shut by its own fall. The cavern is another kit's."""
    m = bays.wall("wide")
    slab(m, "AyDark", -1.5, -2.2, 1.5, 0., -.36, 0., .01, .45, under=True)
    m.solid((0., -1.1, -.18), (3., 2.2, .36))
    m.solid((0., -2.28, 2.1), (3., .16, 4.2))
    m.add(rubble(1.5, 18, 9, big=.8), (0, -1.0, 0))
    m.poly("AyDark", [(1.5, -2.2, 0), (-1.5, -2.2, 0), (-1.5, -2.2, 4.2), (1.5, -2.2, 4.2)], None, .35)
    for q in (-1, 1):
        m.solid((q*1.58, -1.35, 2.1), (.16, 1.7, 4.2))
        P = [(q*1.5, -2.2, 0), (q*1.5, -.5, 0), (q*1.5, -.5, 4.2), (q*1.5, -2.2, 4.2)]
        m.poly("AyDark", P if q > 0 else P[::-1], None, .4)
    return m


def shaft_head(sides=12, height=1.6):
    """The top of a shaft inside: a white kerb, and the sky's light over it."""
    from lite.mesh import Mesh
    from stock import TRIM, WHITE
    m, r = Mesh(), SIDES_OF[sides]/math.cos(math.pi/sides)
    ringband(m, WHITE, r, 0, r, height, 0, math.tau, sides, None, .9)
    ringband(m, TRIM, r-.12, height-.25, r-.12, height, 0, math.tau, sides, bays.band("mould"), 1.)
    n = sides
    P = [(r*1.02*math.cos(-i*math.tau/n), r*1.02*math.sin(-i*math.tau/n), height) for i in range(n)]
    m.poly("AyWelk", P, None, 1.)
    return m


def landing(depth=1.72):
    """The step before the upper door of a shaft: one bay of the stair laid level."""
    from lite.mesh import Mesh
    from stock import TRIM, slab
    m = Mesh()
    slab(m, TRIM, -1.5, 0, 1.5, depth, -.34, 0., .02, row=bays.band("mould"), under=True)
    m.solid((0, depth/2, -.17), (3., depth, .34))
    return m


def rods_down():
    """Two silver rods pulled up and thrown on the floor, bent."""
    from lite import craft
    from lite.mesh import Mesh
    from stock import SILVER
    m = Mesh()
    craft.bent(m, [(-.7, 0, .02), (0, .08, .02), (.6, .02, .02)], .026, .026, SILVER, "bar", arris=0.)
    craft.bent(m, [(-.5, .3, .02), (.1, .22, .05), (.6, .4, .02)], .026, .026, SILVER, "bar", arris=0.)
    return m


def choir_paving(seed=0,width=3.,run=3.):
    """Wet processional flags. Offset rows, a chased edge and a dark joint bed.
    The face at zero takes stands, join seams and the raised bronze stems.
    """
    m=Mesh()
    g=rng(f"polish-{seed}")
    half=width*.5
    slab(m,DARK,-half,-run/2,half,run/2,-.28,-.021,.005,.46)
    for j in range(4):
        y=(j-2)*run/4
        edges=[-half,-.77*half,-.26*half,.26*half,.77*half,half]
        if j%2:
            edges=[-half,-.77*half,-.5*half,0.,.5*half,.77*half,half]
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            outer=i in (0,len(edges)-2)
            mat=PAVE if outer else FLOOD
            colour=g.uniform(.52,.75) if outer else g.uniform(.62,.94)
            at=len(m.parts.get(mat,()))
            slab(m,mat,a+.002,y+.002,b-.002,y+run/4-.002,-.026,0.,
                 g.uniform(.005,.014),colour)
            offset=g.random(2)
            for points,uv,c,_ in m.parts[mat][at:]:
                uv[:]+=offset
                c[:]*=(.72+.28*np.clip(1+points[...,2]*54,0.,1.))[...,None]
    m.solid((0,0,-.25),(width,run,.5))
    return m
