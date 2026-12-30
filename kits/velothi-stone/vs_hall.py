"""Halls, tomb rooms and tower rooms, seen from within.

A hall runs along +y in bays of 3 m. Three sections: 5.0 wide and 4.2 high, 7.4 and 5.4, 9.0 and 6.6. A bay takes a letter for its west side and one for its east:

    p blind arch      u two shelves for urns      t two tomb shelves, one closed      a ash alcove      w dark panelling
    d doorway of the kit's one size, with its leaf          o the same, open through            b broken through, for roots, rock or water      g glass with the day or a lamp behind it

    hall("Tomb", "pu tt ab", 7.4, "door", "altar")         {key: maker}, placements
    tower_room(7.2, "dpgp", up=True)                       one square floor of a tower, with its stair
    round_room(3.6, "dpapupap")                            under a dome
    drift(outline, high)                                   ash, sand or silt over any floor
"""
from vs_stock import *  # noqa: F401,F403
from vs_stock import WALL, TRIM, FLOOR, METAL, LAMP, ASH, PANEL, PLANK, BRZ, DARK, WOOD, CUT, Face, Mesh, Polygon, block, box, craft, curve, egg, faced, math, mesh, noise2, np, parts, rand, row, sh, strip, sweep, tube, unit
import vs_tower as T

BAY = 3.
SECTION = {5.0: 4.2, 7.4: 5.4, 9.0: 6.6}
SPRING = 3.4  # clear the 3.05 m glazed surround and the 0.24 m band
STONE = craft.Stock(TRIM, dict(a=CUT["plain"], rib=CUT["rib"], names=CUT["names"], end=CUT["plain"]), 2., "stone")
low = lambda P: (.62+.38*np.clip(P[:, 2]/1.3, 0, 1))[:, None]*np.ones(3)


def profile(w, h, n=8):
    """The vault from the west spring over the crown to the east, [(x, z)]: the egg's head, with a stepped channel along its crown."""
    A = np.linspace(0, math.pi/2, n+1)
    k = w*.13
    half = [(-w/2*math.cos(a)**.92, SPRING+(h-SPRING)*math.sin(a)) for a in A]
    half = [p for p in half if p[0] < -k-.12]
    zc = SPRING+(h-SPRING)*math.sqrt(1-(k/(w/2))**2)
    half += [(-k, zc), (-k, zc+.30), (-k*.55, zc+.30), (-k*.55, zc+.58)]
    return np.array(half+[(-x, z) for x, z in half[::-1]])


def bay_variant(index, seed):
    """Keep shelf positions and the three reusable bay meshes on the same seed."""
    return (index + seed) % 3


def sealed_low(seed, side):
    """Independent of how many random choices went into the other wall."""
    return rand(f"tomb:{seed}:{side}").random() < .6


def shelf_tops(kind, seed, side):
    """Usable rectangles inside the opening, measured from wall to back."""
    if kind == "u":
        yield "low", .28, 2.05, .80, 1.
        # The head curves in above the second shelf.
        yield "high", 1.46, 1.50, .80, .85
    elif kind == "t":
        if sealed_low(seed, side):
            yield "high", 1.22, 2.05, .80, .85
        else:
            yield "low", .22, 2.05, .80, .85


def wall_side(m, f, kind, R, z=0., high=None, shut_low=None, *, carved=False):
    """One side of a room, three metres or so of it, seen from within."""
    from vs_relief import fan, frame
    surround = frame if carved else T.surround
    n = 10 if carved else 4
    c, holes = f.L/2, []
    tint = low
    if kind == "p":
        o = egg(c, .30, min(1.5, f.L*.6), 1.98, n=n)
        parts.opening(m, f, o, .16, TRIM, back=False, col=.8, inner=.6)
        m.poly(WALL, f.at(o[:, 0], o[:, 1], -.16), None, .74)
        surround(m, f, o, .17 if carved else .15, .095 if carved else .05, "rib", notch=False)
        if carved:
            fan(m,f,c,2.285,.103)
            fan(m,f,c,.15,.103,.24)
        holes.append(o)
    elif kind in "uta":
        w, t, b, deep = dict(u=(2.35, 2.36, .28, .98), t=(2.34, 2.12, .22, .92), a=(2.2, 2.42, 0., 1.15))[kind]
        w = min(w, f.L-.5)
        if kind == "t":
            o = np.array([(c-w/2, b), (c+w/2, b), (c+w/2, b+t-.12), (c+w/2-.12, b+t), (c-w/2+.12, b+t), (c-w/2, b+t-.12)])
        else:
            o = egg(c, b, w, t, foot=.94, n=n)
        holes.append(o)
        parts.opening(m, f, o, deep, WALL, back=False, col=.72, inner=.42)
        I = f.at(o[:, 0], o[:, 1], -deep)
        m.poly(WALL, I, None, .5)
        surround(m, f, o, .16, .075 if carved else .06, "rib", notch=kind == "a")
        if carved and kind == "u":
            fan(m,f,c,b+t,.09)
        if kind in "ut":
            y1 = b+(1.18 if kind == "u" else 1.0)
            craft.member(m, f.at(c-w/2, y1-.06, -deep/2+.02), f.at(c+w/2, y1-.06, -deep/2+.02), deep, .12, STONE, "a", arris=0., col=.95)
            m.solid(f.at(c, y1-.06, -deep/2+.02), (w, deep, .12), f.yaw())
        if kind == "u":                                     # a name under each shelf's lip
            craft.member(m, f.at(c-w*.46, b-.09, .03), f.at(c+w*.46, b-.09, .03), .14, .18, STONE, "a", arris=.02, col=1.)
        if kind == "t":
            shut = R.random() < .6 if shut_low is None else shut_low
            for i, y0 in enumerate((b, b+1.0)):
                if (i == 0) == shut:                        # the slab that shuts it, with the name of who lies there
                    top = y1-.12 if i == 0 else b+t
                    slab = [(c-w/2, y0), (c+w/2, y0)]
                    slab += [(c+w/2, top), (c-w/2, top)] if i == 0 else list(o[2:])
                    X, Z = np.array(slab).T
                    uv = np.stack(((X-c)/2, row("plain", .95-.90*(Z-y0)/(top-y0))), 1)
                    m.poly(TRIM, f.at(X, Z, -.10), uv, .95)
                    P = [f.at(c+x, y, -.085) for x, y in ((-w*.38, y0+.28), (w*.38, y0+.28), (w*.38, y0+.60), (-w*.38, y0+.60))]
                    u = R.random()
                    m.quad(TRIM, *P, [(u, row("names", 1)), (u+w*.38, row("names", 1)), (u+w*.38, row("names")), (u, row("names"))], 1.15)
                    m.solid(f.at(c, (y0+top)/2, -.5), (w, .8, top-y0), f.yaw())
        if kind == "a":
            a = w*.94/2
            craft.member(m, f.at(c-a, .23, -.08), f.at(c+a, .23, -.08), .22, .46, STONE, "a", arris=.03, col=1.)
            P = [f.at(c+x, y, .035) for x, y in ((-.8, .09), (.8, .09), (.8, .37), (-.8, .37))]
            u = R.random()
            m.quad(TRIM, *P, [(u, row("names", 1)), (u+.8, row("names", 1)), (u+.8, row("names")), (u, row("names"))], 1.15)
            S_, D_ = np.meshgrid(np.linspace(-a, a, 7), np.linspace(-.18, -deep, 5))
            hz = .36+.16*np.exp(-((S_/.55)**2+((D_+.75)/.35)**2))+.03*np.sin(S_*9+D_*7)
            P = f.at(c+S_, hz, D_)
            m.grid(ASH, P, P[..., :2]/2.5, .62, True, flip=True)
            T.assert_out(m, ASH, (0, 0, 1))
            m.solid(f.at(c, .22, -.55), (w*.94, 1.05, .44), f.yaw())
    elif kind in "do":
        o = egg(c, 0, *T.DOOR, n=n)
        holes.append(o)
        parts.opening(m, f, o, .55, TRIM, back=False if kind == "o" else None, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.85, inner=.55)
        surround(m, f, o, .28, .15 if carved else .12, "web", notch=True)
        if carved:
            fan(m,f,c,2.71,.159,.39)
        if kind == "d":
            m.parts[METAL][-1] = tuple(v*.12 if i == 2 else v for i, v in enumerate(m.parts[METAL][-1]))
            m.solid(f.at(c, 1.35, -.75), (1.7, .4, 2.7), f.yaw())
    elif kind == "g":
        o = egg(c, .95, 1.3, 1.9, n=n)
        holes.append(o)
        parts.opening(m, f, o, .55, TRIM, back=False, col=.95, inner=1.)
        m.poly(LAMP, f.at(o[:, 0], o[:, 1], -.55), np.stack([(o[:, 0]-c)*1.7, o[:, 1]*1.7], 1), 1.)
        for x in (-.36, 0, .36):
            craft.member(m, f.at(c+x, .97, -.38), f.at(c+x, 2.78-abs(x)*.5, -.38), .05, .05, BRZ, "bar", arris=0., up=f.out)
        surround(m, f, o, .22 if carved else .2, .10 if carved else .07, "names", notch=False)
        craft.member(m, f.at(c-.8, .88, .05), f.at(c+.8, .88, .05), .34, .13, STONE, "a", arris=.02, col=1.05)
    elif kind == "b":
        g = np.random.default_rng(R.randrange(9999))
        A = np.linspace(0, math.tau, 13)[:-1]
        o = np.array([(c+(.92+.22*g.uniform(-1, 1))*math.cos(a)*1.0, 1.12+(.98+.16*g.uniform(-1, 1))*math.sin(a)) for a in A])
        o[:, 1] = np.maximum(o[:, 1], .06)
        holes.append(o)
        parts.opening(m, f, o, .5, WALL, back=False, col=.8, inner=.4)
        Q = [o, (o-[c, 1.12])*1.45+[c, 1.05], (o-[c, 1.12])*1.1+[c, 1.35], (o-[c, 1.12])*.15+[c, 1.6]]
        G = np.array([[f.at(p[0], p[1], -d) for p in [*q, q[0]]] for q, d in zip(Q, (.5, .75, 1.5, 1.9))])
        uv = np.stack(np.broadcast_arrays(np.linspace(0, 2.4, 13)[None], np.array([0, .3, .7, 1.])[:, None]), -1)
        m.grid(ASH, G, uv, np.array([.30, .26, .16, .08])[:, None, None]*np.array((1., .78, .58))*np.ones((4, 13, 1)), True)
        m.poly(ASH, G[-1, :-1], None, .06)
        m.solid(f.at(c, 1.3, -1.3), (2.4, 1., 2.6), f.yaw())
        for k in range(6):
            x = R.uniform(-1.1, 1.1)
            p = f.at(c+x, 0, R.uniform(.1, .75))
            block(m, (*p[:2], z), (R.uniform(.3, .6), R.uniform(.25, .4), R.uniform(.2, .34)), R, yaw=R.uniform(0, 3), tilt=R.uniform(-.3, .3), solid=False)
    elif kind == "w":
        n = round(f.L/.27)
        for i in range(n):
            s = (i+.5)*f.L/n
            craft.member(m, f.at(s, .20, .03), f.at(s, 2.02, .03), f.L/n-.012, .05, DARK, f"board{R.randrange(4)}", arris=0., up=f.out, col=R.uniform(.75, 1.15), seed=i)
        for y, t in ((.11, .22), (2.09, .16)):
            craft.member(m, f.at(0, y, .05), f.at(f.L, y, .05), .10, t, DARK, "beam0", arris=.012, col=1.1)
        for i in range(0, n, 2):
            for y in (.34, 1.86):
                craft.pin(m, f.at((i+.5)*f.L/n, y, .05), f.at((i+.5)*f.L/n, y, .062), .014, BRZ, "plate", sides=5, heads=(False, True))
    faced(m, f, WALL, None, holes, (.45, 1.3), tint=tint, turn=0.)
    if kind in "pw":
        m.solid(f.at(f.L/2, f.H/2, -.25), (f.L, .5, f.H), f.yaw())
    else:
        w = Polygon(holes[0]).bounds
        for a, b in ((0, w[0]), (w[2], f.L)):
            m.solid(f.at((a+b)/2, f.H/2, -.3), (b-a, .6, f.H), f.yaw())
        m.solid(f.at(f.L/2, (w[3]+f.H)/2+.15, -.3), (f.L, .6, f.H-w[3]+.3), f.yaw())
        if w[1] > .15:
            m.solid(f.at(f.L/2, w[1]/2, -.3), (f.L, .6, w[1]), f.yaw())
        if kind in "utg":
            m.solid(f.at(f.L/2, 1.4, -1.15), (w[2]-w[0]+.2, .3, 2.8), f.yaw())


def rib(m, w, h, y=0., deep=.34, wide=.46):
    """The stone rib between two bays: it stands on the floor and goes over, thick at the hip."""
    p = profile(w, h)
    L = [(-w/2, .0), (-w/2, 1.2), *p[:len(p)//2-3]]
    for s in (1, -1):
        Q = np.array([(s*x, y, z) for x, z in L])
        d = np.gradient(Q, axis=0)
        O = np.stack([s*np.abs(d[:, 2])*1., 0*d[:, 0], -np.abs(d[:, 0])], 1)
        D = deep*np.interp(Q[:, 2], [0, .5, 2.4, h], [1.5, 1.15, 1., .72])
        sweep(m, TRIM, Q, wide*np.interp(Q[:, 2], [0, .5, h], [1.25, 1., .85]), D, O, np.interp(Q[:, 2], [0, 1.2, h], [.72, 1., .95]), cap=True)
        m.solid((s*(w/2-deep*.5), y, 1.25), (deep*1.1, wide, 2.5))


def bay(w, sides="pp", seed=0, floor=True, water=False):
    m, R = Mesh(), rand(f"bay{w}{sides}{seed}")
    h = SECTION[w]
    for x, k, (y0, y1) in ((-w/2, sides[0], (0, BAY)), (w/2, sides[1], (BAY, 0))):
        f = Face((x, y0, 0), (x, y1, 0), (x, y0, SPRING), (x, y1, SPRING))
        wall_side(m, f, k, R, shut_low=sealed_low(seed, -1 if x < 0 else 1))
        # Square returns let the moulding end under the rib at each join.
        ring = [(x, y0), (x, y1), (x*1.2, y1), (x*1.2, y0)]
        parts.ringstrip(m, ring, SPRING-.24, SPRING, .07, TRIM, strip("names" if k in "ta" else "rib"), flags=(1, 0, 0, 0), col=1.05, back=.05)
    p = profile(w, h)
    Y = (0, BAY)
    G = np.array([[(x, y, z) for x, z in p] for y in Y])
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = len(p)
    q = n//2
    uv = np.stack(np.broadcast_arrays((np.array(Y)/4+R.random())[:, None], (L/4)[None]), -1)
    c = np.interp(np.arange(n), [0, q-4, q-1, q, n-1-(q-4), n-1], [.95, .74, .34, .34, .74, .95])
    m.grid(WALL, G[:, :q-3], uv[:, :q-3], c[None, :q-3, None]*np.ones((2, 1, 3)), True)
    T.assert_out(m, WALL, (0, 0, -1))
    m.grid(WALL, G[:, q-4:q+4], uv[:, q-4:q+4], c[None, q-4:q+4, None]*np.ones((2, 1, 3)), False)
    T.assert_out(m, WALL, (0, 0, -1))
    m.grid(WALL, G[:, q+3:], uv[:, q+3:], c[None, q+3:, None]*np.ones((2, 1, 3)), True)
    T.assert_out(m, WALL, (0, 0, -1))
    rib(m, w, h)
    if floor:
        X = np.linspace(-w/2, w/2, round(w/1.5)+1)
        F = np.array([[(x, y, 0.) for x in X] for y in (0, BAY/2, BAY)])
        m.grid(FLOOR, F, F[..., :2]/4+R.randrange(4)/4, np.clip(.62+.38*np.minimum(X+w/2, w/2-X)/.9, 0, 1)[None, :, None]*np.ones((3, 1, 3)), True, flip=True)
        T.assert_out(m, FLOOR, (0, 0, 1))
        m.solid((0, BAY/2, -.2), (w+.6, BAY, .4))
    m.solid((0, BAY/2, h+.8), (w, BAY, .3))
    return m


def end(w, kind="blank", seed=0, with_rib=True):
    """The wall that closes a hall. Stands along x at y = 0 and faces +y. door, open (through to a side `o`), blank, altar (a deep niche), gate (open through, .8 thick, both faces), glass."""
    m, R = Mesh(), rand(f"end{w}{kind}{seed}")
    h = SECTION[w]
    p = profile(w, h)
    def face(y, s):
        f = Face((s*w/2, y, 0), (-s*w/2, y, 0), (s*w/2, y, h+1), (-s*w/2, y, h+1))
        g = Polygon([(0, 0), (w, 0), *[(w/2+x, z) for x, z in p[::-1]]])
        return f, g
    f, g = face(0., 1)
    holes = []
    if kind == "open":                                      # a doorway with nothing behind it: it joins the back of a side `o`
        o = egg(w/2, 0, *T.DOOR)
        holes.append(o)
        parts.opening(m, f, o, .55, TRIM, back=False, col=.85, inner=.6)
        T.surround(m, f, o, .34, .15, "web")
        q = [(-.75, .02, 0), (.75, .02, 0), (.75, -1.15, 0), (-.75, -1.15, 0)]
        m.poly(FLOOR, q[::-1], None, .7)
        m.solid((0, -.56, -.2), (1.5, 1.2, .4))
    if kind == "door":
        o = egg(w/2, 0, *T.DOOR)
        holes.append(o)
        parts.opening(m, f, o, .55, TRIM, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.85, inner=.5)
        m.parts[METAL][-1] = tuple(v*.12 if i == 2 else v for i, v in enumerate(m.parts[METAL][-1]))
        T.surround(m, f, o, .34, .15, "web")
    elif kind == "altar":
        t = min(h-1.2, 3.7)
        o = egg(w/2, .0, w*.46, t, foot=.92)
        holes.append(o)
        parts.opening(m, f, o, 1.0, WALL, back=False, col=.8, inner=.5)
        I = f.at(o[:, 0], o[:, 1], -1.0)
        m.poly(WALL, I, None, .62)
        c = [f.at(w/2+x, y, -.96) for x, y in ((-w*.17, 1.55), (w*.17, 1.55), (w*.17, 1.95), (-w*.17, 1.95))]
        m.quad(TRIM, *c, [(0, row("web", 1)), (w*.17, row("web", 1)), (w*.17, row("web")), (0, row("web"))], 1.25)
        T.surround(m, f, o, .34, .14, "scallop")
        F = [f.at(s, .0, d) for s, d in ((w*.28, 0), (w*.28, -1.), (w*.72, -1.), (w*.72, 0))]
        m.poly(FLOOR, F[::-1], None, .7)
        m.solid(f.at(w/2, 0, -.5)-[0, 0, .2], (w*.5, 1., .4))
    elif kind in ("gate", "bars"):
        o = egg(w/2, 0, 2.4 if w > 5 else 2., 3.5 if w > 5 else 3.)
        holes.append(o)
        parts.opening(m, f, o, .8, TRIM, back=False, col=.85, inner=.85)
        T.surround(m, f, o, .32, .14, "ship")
        b, k = face(-.8, -1)
        faced(m, b, WALL, k, [o], (1.3,), tint=low, turn=R.random())
        T.surround(m, b, o, .32, .14, "web")
        X = o[0][0], o[1][0]
        q = [f.at(X[0], 0, 0), f.at(X[1], 0, 0), f.at(X[1], 0, -.8), f.at(X[0], 0, -.8)]
        m.poly(FLOOR, q[::-1] if np.cross(q[1]-q[0], q[2]-q[0])[2] < 0 else q, None, .8)
        m.solid((0, -.4, -.2), (w, .8, .4))
    faced(m, f, WALL, g, holes, (.45, 1.3), tint=low, turn=R.random())
    d = .8 if kind in ("gate", "bars") else .5
    if holes:
        x0, y0, x1, y1 = Polygon(holes[0]).bounds
        for a, b in ((0, x0), (x1, w)):
            m.solid(f.at((a+b)/2, h/2, -d/2), (b-a, d, h))
        m.solid(f.at(w/2, (y1+h)/2, -d/2), (x1-x0, d, h-y1))
        if kind not in ("gate", "bars", "open"):
            m.solid(f.at(w/2, y1/2, -1.2), (x1-x0, .4, y1))
    else:
        m.solid(f.at(w/2, h/2, -d/2), (w, d, h))
    if with_rib:
        rib(m, w, h, .10)
    return m


def hall(name, bays, w=7.4, first="door", last="blank", seed=0, y=0., x=0.):
    """bays: "pu tt ab", a word of two letters a bay. Returns {key: maker} and placements [(key, x, y, turn, z)]."""
    P, R = {}, []
    B = bays.split()
    c = round(w*10)
    for i, s in enumerate(B):
        k = f"Bay{c}{s}{bay_variant(i, seed)}"
        P[k] = lambda s=s, v=bay_variant(i, seed): bay(w, s, v)
        R.append((k, x, y+i*BAY, 0., 0.))
    for kind, yy, a in ((first, y, 0.), (last, y+len(B)*BAY, math.pi)):
        if kind:
            # The first bay already has a rib at its entrance.
            k = f"End{c}{kind.title()}" + ("Start" if yy == y else "")
            P[k] = lambda kind=kind, last_end=yy != y: end(w, kind, with_rib=last_end)
            R.append((k, x, yy, a, 0.))
    return P, R


def flight(m, x0, y0, z0, z1, run, w=1.15, along=(1, 0), R=None, rail=None):
    """A stone stair against a wall: from (x0, y0, z0), climbing along `along` to z1 over `run` metres."""
    R = R or rand("flight")
    n = round((z1-z0)/.225)
    e = np.array([*along, 0.], float)
    s = np.array([-e[1], e[0], 0.])
    for i in range(n):
        c = np.array([x0, y0, 0])+e*(i+.5)*run/n
        z = z0+(i+1)*(z1-z0)/n
        t = (z1-z0)/n
        craft.member(m, c-s*w/2+[0, 0, z-t*.75], c+s*w/2+[0, 0, z-t*.75], run/n+.05, t*1.5, STONE, "a", arris=.018, col=.95+.1*R.random(), seed=i)
        nose = c-e*(run/n*.5+.025)+[0, 0, z-.045]
        craft.member(m, nose-s*(w/2+.027), nose+s*(w/2+.027), .068, .085,
                     STONE, "rib", arris=.009, col=1.08, seed=i)
    if rail:
        # Rise with the tread line. Finish before the beam of the landing.
        posts = []
        for i in range(0, n-3, 3):
            p = np.array([x0, y0, z0])+e*(i+.5)*run/n+s*rail*(w/2-.05)
            p[2] += (i+1)*(z1-z0)/n
            top = p+[0., 0., .85]
            craft.member(m, p-[0., 0., .025], top, .054, .054, BRZ, "bar", arris=.004)
            craft.member(m, p, p+[0., 0., .10], .1, .1, BRZ, "plate", arris=.008)
            posts.append(top)
        if len(posts)>1:
            craft.member(m, posts[0], posts[-1], .077, .088, BRZ, "strap", arris=.012)
    a, b = np.array([x0, y0, z0]), np.array([x0, y0, z1])+e*run
    for q in (-1, 1):                                       # its raking side, closed
        o = s*q*(w/2-.03)
        P = [a+o, a+o+[0, 0, -.05], b*[1, 1, 0]+o+[0, 0, max(z0, z1-1.4)], b+o+[0, 0, -.12]]
        P = [a+o, a+e*1.6+o, b*[1, 1, 0]+[0, 0, z1-1.35]+o, b+o+[0, 0, -.10]]
        n_ = np.cross(P[1]-P[0], P[2]-P[0])
        m.poly(WALL, P if n_ @ (s*q) > 0 else P[::-1], None, .85)
    craft.member(m, a-s*w/2, b-s*w/2-[0., 0., .1], .145, .16, STONE, "rib", arris=.015)
    U = [a+e*1.6-s*w/2, a+e*1.6+s*w/2, b*[1, 1, 0]+[0, 0, z1-1.35]+s*w/2, b*[1, 1, 0]+[0, 0, z1-1.35]-s*w/2]
    m.poly(WALL, U if np.cross(U[1]-U[0], U[2]-U[0])[2] < 0 else U[::-1], None, .5)
    m.hull([p+s*q*w/2+[0, 0, d] for p in (a, b) for q in (-1, 1) for d in (0, -.3)])
    return n


def tower_room(w=7.2, sides="dpgp", h=T.H, up=False, down=False, seed=0, joists=True, *, carved=False):
    """One floor of a tower: sides south, east, north, west. up / down: the stair to the next floor climbs along the north wall from west to east; its hole is in this ceiling / this floor. Beams carry the floor over it."""
    m, R = Mesh(), rand(f"room{w}{sides}{seed}")
    a = w/2
    C = [(-a, -a), (a, -a), (a, a), (-a, a)]
    k = 2 if w > 5.4 else 1
    for i, s in enumerate(sides):                           # from within, each wall runs from its right-hand corner to its left
        p, q = np.array(C[(i+1) % 4]), np.array(C[i])
        E = [p+(q-p)*t for t in np.linspace(0, 1, k+1)]
        L = list(s*k) if s not in "dog" or k == 1 else [s, "p"] if i == 3 else ["p", s]
        for j, (u, v) in enumerate(zip(E, E[1:])):
            f = Face((*u, 0), (*v, 0), (*u, h-.02), (*v, h-.02))
            f.u0 = j*f.L
            wall_side(m, f, L[j], R, carved=carved)
    Q = C[::-1]
    parts.ringstrip(m, Q[::1], h-.62, h-.36, .09, TRIM, strip("rib"), col=1.05, back=.05)
    if carved:
        for z in (h-.67,h-.42):
            parts.ringstrip(m,Q,z,z+.056,.119,TRIM,strip("plain"),col=.94,back=.04)
    for x, y in C:                                          # a rib in each corner
        o = unit([-x, -y, 0.])
        P = np.array([(x, y, 0), (x, y, 1.), (x, y, h-1.2), (x*.985, y*.985, h-.5)])
        sweep(m, TRIM, P, .46, np.array([.5, .38, .36, .52]), o, [.7, 1, 1, .95])
        m.solid((x+o[0]*.18, y+o[1]*.18, h/2), (.4, .4, h), math.pi/4)
    hole = box(-a+1.0, a-1.28, a-.9, a-.02)
    if joists:
        for x in np.linspace(-a+.6, a-.6, max(4, round(w/1.05))):
            y1 = a-1.34 if up and -a+.9 < x < a-.8 else a
            craft.member(m, (x, -a-.05, h-.24), (x, y1, h-.24), .22, .30, DARK, f"beam{R.randrange(2)}", col=R.uniform(.8, 1.1), arris=.015, seed=R.randrange(99))
        if up:
            craft.member(m, (-a, a-1.36, h-.25), (a, a-1.36, h-.25), .24, .32, DARK, "beam0", arris=.015)
        g = box(-a, -a, a, a)
        g = g.difference(hole) if up else g
        n = 12
        for i in range(n):
            y0, y1 = -a+i*w/n, -a+(i+1)*w/n
            for q in sh.get_parts(g.intersection(box(-a, y0, a, y1))):
                if q.geom_type == "Polygon" and q.area > .01:
                    A = np.array(sh.geometry.polygon.orient(q, -1).exterior.coords)[:-1]
                    v0, v1 = DARK.rows[f"board{i % 4}"]
                    m.poly(PANEL, [(*p, h-.09) for p in A], np.stack([A[:, 0]/2+i*.37, 1-(v0+.004+(v1-v0-.008)*(A[:, 1]-y0)/(y1-y0))], 1), R.uniform(.5, .72))
        m.solid((0, -.66 if up else 0, h-.13), (w, w-1.32 if up else w, .24))
        if up:
            H_ = [(-a+1.0, a-1.28), (a-.9, a-1.28), (a-.9, a-.02), (-a+1.0, a-.02)]
            for p, q in zip(H_, H_[1:]+H_[:1]):
                m.quad(TRIM, (*q, h-.09), (*p, h-.09), (*p, h), (*q, h), [(0, .1), (1, .1), (1, .13), (0, .13)], .7)
    g = box(-a, -a, a, a)
    g = g.difference(hole) if down else g
    for q in sh.get_parts(g):
        A = sh.segmentize(sh.geometry.polygon.orient(q), 1.8)
        rs = [np.array(r.coords)[:-1] for r in (A.exterior, *A.interiors)]
        V = np.concatenate(rs)
        S = np.split(np.c_[V, np.zeros(len(V))], np.cumsum([len(r) for r in rs])[:-1])
        m.poly(FLOOR, S[0], V/4+.3, .9, S[1:])
    if down:
        m.solid((0, -.64, -.12), (w, w-1.28, .24))
        for x0, x1 in ((-a, -a+1.0), (a-.9, a)):
            m.solid(((x0+x1)/2, a-.64, -.12), (x1-x0, 1.28, .24))
        for x in np.linspace(-a+1.1, a-.95, 6):             # a bronze rail round the hole
            for z in (0., .81):
                craft.member(m, (x, a-1.36, z), (x, a-1.36, z+.12), .118, .118, BRZ, "plate", arris=.012)
            craft.member(m, (x, a-1.36, 0), (x, a-1.36, .92), .05, .05, BRZ, "bar", arris=0.)
        craft.member(m, (-a+1.0, a-1.36, .95), (a-.9, a-1.36, .95), .09, .07, BRZ, "strap", arris=0.)
        craft.member(m, (-a+1.02, a-1.36, .95), (-a+1.02, a-.05, .95), .09, .07, BRZ, "strap", arris=0.)
        craft.member(m, (-a+1., a-1.36, .48), (a-.9, a-1.36, .48), .04, .04, BRZ, "bar", arris=0.)
        for x in (-a+1.04, a-.94):
            craft.turned(m, (x, a-1.36, .9), (0,0,1), [(0,.06),(.1,.08),(.16,.04),(.19,.015)], BRZ, "plate", 8)
        m.solid((.05, a-1.36, .5), (w-1.9, .1, 1.))
        m.solid((-a+1.02, a-.7, .5), (.1, 1.3, 1.))
    else:
        m.solid((0, 0, -.2), (w+.8, w+.8, .4))
    if up:
        flight(m, -a+.75, a-.62, 0., h, (a-.9) - (-a+.75), 1.10, (1, 0), R, rail=-1)
        if carved:
            from vs_relief import stair_trim
            stair_trim(m,-a+.75,a-.62,h,w-1.65)
    return m


def round_room(r=3.6, sides="dpuapaup", wall=2.5, high=3.2, seed=0, floor=True, oculus=False):
    """A room under a dome: one letter a side, eight or more sides, the first at the south, then round to the east."""
    m, R = Mesh(), rand(f"round{r}{sides}{seed}")
    # Lift the spring above the openings without moving the crown or its lamp.
    lift = max(0., SPRING-wall)
    wall, high = wall+lift, high-lift
    if high <= 0:
        raise ValueError("dome too low for the openings")
    n = len(sides)
    q = r/math.cos(math.pi/n)
    A = -math.pi/2+(np.arange(n)+.5)*math.tau/n             # corner i lies between side i and side i+1
    P = np.stack([q*np.cos(A), q*np.sin(A)], 1)
    for i, k in enumerate(sides):
        a, b = P[i], P[i-1]
        f = Face((*a, 0), (*b, 0), (*a, wall), (*b, wall))
        wall_side(m, f, k, R)
        o = unit([-P[i][0], -P[i][1], 0.])
        z = [0, .9, wall-.05]
        L = [(*P[i], t) for t in z]+[(P[i][0]*c, P[i][1]*c, wall+high*s) for c, s in ((math.cos(t), math.sin(t)) for t in (.35, .75, 1.1))]
        d = np.gradient(np.array(L), axis=0)
        O = np.array([o*abs(v[2])-np.array([0, 0, np.hypot(v[0], v[1])]) for v in d])
        sweep(m, TRIM, L, .34, np.array([.36, .26, .25, .24, .20, .16]), O, [.72, 1, 1, .9, .8, .6])
    parts.ringstrip(m, P[::-1], wall-.26, wall, .08, TRIM, strip("names"), col=1.05, back=.05)
    prof = [(r, 0.)]
    for i in range(1, 6):                                   # the dome in steps, seen from beneath
        t = i/5*1.45
        prof += [(prof[-1][0], high*math.sin(t)), (max(.35, r*math.cos(t)), high*math.sin(t))]
    N = n*2
    B = -math.pi/2+(np.arange(N+1)+0.)*math.tau/N
    for j, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
        G = np.array([[(c*math.cos(t)*(1/math.cos(math.pi/n) if i % 2 and z == 0 else 1), c*math.sin(t)*(1/math.cos(math.pi/n) if i % 2 and z == 0 else 1), wall+z) for i, t in enumerate(B)] for c, z in ((r0, z0), (r1, z1))])
        flat = abs(z1-z0) < 1e-6
        dark = 1.-.55*z1/high
        if flat:
            uv = np.stack(np.broadcast_arrays((B*r0/2)[None], np.array([row("scallop"), row("scallop", 1)])[:, None]), -1)
        else:
            uv = np.stack(np.broadcast_arrays((B*r0/4)[None], np.array([z0, z1])[:, None]/4), -1)
        m.grid(TRIM if flat else WALL, G, uv, dark, True, flip=True)
    if not oculus:
        rt, zt = prof[-1]
        m.poly(TRIM, [(rt*math.cos(t), rt*math.sin(t), wall+zt) for t in B[:-1][::-1]], None, .3)
    if floor:
        F = [(*p, 0.) for p in P]
        m.poly(FLOOR, F, None, .92)
        m.solid((0, 0, -.2), (2*q, 2*q, .4))
    m.solid((0, 0, wall+high+.2), (2*r, 2*r, .3))
    return m


def drift(outline, high, mat=ASH, col=(.62, .61, .60), cell=.8, z=0., solid=True, grit=0):
    """Ash, sand or silt over a floor. Negative depth exposes the floor.

    With grit, put the mesh origin 12 mm above the support. Each grain
    straddles that plane. The count is the number of candidate positions.
    """
    m = Mesh()
    g = Polygon(outline)
    x0, y0, x1, y1 = g.bounds
    X, Y = np.arange(x0, x1+cell*.99, cell), np.arange(y0, y1+cell*.99, cell)
    X, Y = np.minimum(X, x1), np.minimum(Y, y1)
    XX, YY = np.meshgrid(X, Y, indexing="ij")
    ZZ = np.broadcast_to(np.asarray(high(XX, YY), float), XX.shape)
    inside = sh.contains_xy(g.buffer(.02), XX, YY)
    C = np.asarray(col(XX, YY) if callable(col) else np.broadcast_to(np.asarray(col, float), (*XX.shape, 3)), float)
    P = np.stack([XX, YY, z+np.maximum(ZZ, -.12)], -1)
    N = np.stack([-np.gradient(P[..., 2], cell, axis=0), -np.gradient(P[..., 2], cell, axis=1), np.ones_like(XX)], -1)
    N = unit(N)
    q = lambda B: np.stack([B[:-1, :-1], B[1:, :-1], B[1:, 1:], B[:-1, 1:]], 2)
    keep = (q(inside[..., None])[..., 0].sum(-1) >= 3) & (q(ZZ[..., None])[..., 0].max(-1) > -.03)
    idx = [0, 1, 2, 0, 2, 3]
    f = lambda B: q(B)[keep][:, idx].reshape(-1, B.shape[-1])
    m.tris(mat, f(P), f(P)[:, :2]/mesh.TILE[mat], f(C), f(N))
    if grit:
        # Flat fans of windblown grains on the floor beside the main bank.
        rng = np.random.default_rng(71)
        x, y = rng.uniform(x0, x1, grit), rng.uniform(y0, y1, grit)
        h = high(x, y)
        for a, b in zip(x[(h < -.011) & (h > -.042)], y[(h < -.011) & (h > -.042)]):
            if not g.contains(sh.Point(a, b)):
                continue
            radius = rng.uniform(.008, .046)
            t = rng.uniform(0, math.tau)+np.arange(4)*math.pi/2
            fan = np.stack([a+radius*np.cos(t), b+radius*.7*np.sin(t),
                            np.full(4, z-.014)], -1)
            tip = np.array([a, b, z-.005])
            pts = np.stack([fan, np.roll(fan,-1,0), np.tile(tip,(4,1))],1).reshape(-1,3)
            m.tris(mat, pts, pts[:,:2]/mesh.TILE[mat], np.tile(C[0,0]*rng.uniform(.6,1.3),(12,1)))
    if solid:
        s = 3
        for i in range(0, len(X)-1, s):
            for j in range(0, len(Y)-1, s):
                i1, j1 = min(i+s, len(X)-1), min(j+s, len(Y)-1)
                c = P[[i, i1, i1, i], [j, j, j1, j1]]
                if c[:, 2].max() > z+.12:
                    m.hull([*(c), *(c*[1, 1, 0]+[0, 0, z-.2])])
    return m


def well_bay(w=7.4, sides="pp", r=1., depth=4., lip=.5, seed=1, *, shell=None):
    """One flooded bay. Leave a real shaft in both paving and collision."""
    m=bay(w,sides,seed,floor=False) if shell is None else shell
    mid=np.array([0.,BAY/2,0.])
    angles=np.linspace(0,math.tau,25)
    corners=np.arctan2([BAY,BAY,-BAY,-BAY],[w,-w,-w,w]) % math.tau
    angles=np.sort(np.r_[angles,corners])
    D=np.c_[np.cos(angles),np.sin(angles),np.zeros(len(angles))]
    W=np.minimum(w/2/np.maximum(abs(D[:,0]),1e-6),BAY/2/np.maximum(abs(D[:,1]),1e-6))
    outer=mid+D*W[:,None]
    inner=mid+D*r
    below=inner-[0,0,depth]
    for i in range(len(angles)-1):
        j=i+1
        q=np.array([inner[i],outer[i],outer[j],inner[j]])
        m.quad(FLOOR,*q,q[:,:2]/4,.74)
        m.hull([*q,*(q-[0,0,.24])])
        m.quad(WALL,inner[i],inner[j],below[j],below[i],
               [(angles[i]*r/4,0),(angles[j]*r/4,0),(angles[j]*r/4,depth/4),(angles[i]*r/4,depth/4)],.62)
        m.hull([inner[i],inner[j],below[i],below[j],inner[i]+D[i]*.2,inner[j]+D[j]*.2,
                below[i]+D[i]*.2,below[j]+D[j]*.2])
    m.poly(FLOOR,below[:-1],None,.42)
    m.solid((0,BAY/2,-depth-.15),(2*r,2*r,.3))
    from vs_tide import coping
    coping(m,mid,r,lip,rand(f"well{seed}"))
    return m
