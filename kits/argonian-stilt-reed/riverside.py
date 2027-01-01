"""Small works of river people: what stands and hangs round a weir and a forge. Each is fixed and for looks; what a player takes is an item laid by a goods row.

    riverside.creel(.62, .20)            # an upright open basket for eels, light through it, on z = 0
    riverside.firering(1.2)              # field stones round a bed of coals, forked uprights and a bar, on z = 0
    riverside.pulley(.10)                # an iron-strapped block and its sheave, hung from z = 0
    riverside.harpoons(3, .6, 2.0)       # barbed heads bound on shafts, leaned on a wall at y = 0
    riverside.growth(.2)                 # weed and shell round a pile's foot, water at z = 0
Sizes in metres."""
from stock import *  # noqa: F403
from stock import CLAY, DARK, IRON, REED, RIVER, WHITE, WOOD, Mesh, V, Z, chance, cover, craft, math, np, unit, works
import stock
import weave

FIELD = craft.Stock(WHITE, dict(all=(.01, .115)), 4., "stone")
GLOW = craft.Stock("SrGlass", dict(all=(.20, .235)), 1., "glass")


def rod(m, P, r=.007, col=.9, row="bark"):
    craft.rope(m, P, r, REED, row, sides=3, tail=False, col=col)


def creel(h=.62, r=.20, seed=0, neck=.45):
    """Withies stood round a hoop and bound at every hand's breadth, open between: 700 triangles."""
    m = Mesh()
    R = chance(("creel", seed))
    prof = lambda t: r*float(np.interp(t, [0, .12, .45, .80, .92, 1.], [.80, .95, 1., .74, neck, neck*1.12]))
    n = 15
    T = (0, .3, .62, .86, 1.)
    for i in range(n):
        a = 2*math.pi*(i+R.uniform(-.15, .15))/n
        rod(m, [V(prof(t)*math.cos(a), prof(t)*math.sin(a), h*t) for t in T], .0065, R.uniform(.62, 1.))
    for k, t in enumerate((.02, .17, .32, .47, .62, .76, .90, 1.)):
        q = prof(t)+.007
        rod(m, [V(q*math.cos(a), q*math.sin(a), h*t+.004*math.sin(3*a+k)) for a in np.linspace(0, 2*math.pi, 13)], .011 if t in (.02, 1.) else .008, R.uniform(.75, 1.05))
    craft.turned(m, (0, 0, .012), Z, [(0, prof(0)*.98), (.012, prof(0)*.98)], REED, "cane", sides=10, col=.45)
    m.solid((0, 0, h/2), (1.6*r, 1.6*r, h))
    return m


def boulder(m, p, r, seed=0, col=.6, squash=.72):
    """One river stone, no two alike: 60 triangles."""
    g = np.random.default_rng(abs(int(seed)))
    n, k = 7, 5
    A = np.linspace(0, 2*math.pi, n+1)
    B = np.linspace(-.42*math.pi, .5*math.pi, k)
    lump = 1+g.uniform(-.14, .14, (k, n+1))
    lump[:, -1] = lump[:, 0]
    lump[-1] = lump[-1, 0]
    s = np.array([g.uniform(.88, 1.2), g.uniform(.82, 1.05), squash])
    t = g.uniform(0, 6.3)
    D = np.array([[V(math.cos(b)*math.cos(a), math.cos(b)*math.sin(a), math.sin(b)) for a in A] for b in B])*lump[..., None]*s*r
    c, s_ = math.cos(t), math.sin(t)
    D = D @ np.array([[c, s_, 0], [-s_, c, 0], [0, 0, 1]])
    u0, v0 = g.uniform(0, 1, 2)
    uv = np.stack([np.broadcast_to(u0+A[None]*r/4., (k, n+1)), np.broadcast_to(np.asarray(FIELD.v("all", .1+.8*(.5+.5*np.sin(B))))[:, None], (k, n+1))], -1)
    shade = np.clip(.55+.45*(D[..., 2:]/(r*squash)+.5), .3, 1.)
    m.grid(FIELD.mat, np.asarray(p)+D, uv, shade*np.asarray(col, float)*np.ones(3), True)


def coals(m, w, d, z, seed=0, n=26, logs=3):
    """A bed that burns: ash, live coals, ends of logs in it (weave.embers)."""
    weave.embers(m, w, d, z-.01, seed, logs)


def firering(w=1.2, seed=0, spit=True, who=RIVER, kind="cook"):
    """Field stones two deep on a clay pad, coals inside, forked uprights with an iron bar over them. The same fire and the same size as gear.hearth(w, w)."""
    m = Mesh()
    R = chance(("ring", seed))
    r = w/2
    craft.turned(m, (0, 0, 0), Z, [(0, r*1.0), (.035, r*.98), (.05, r*.80)], craft.Stock(CLAY, dict(all=(.05, .30)), 4., "stone"), "all", sides=14, col=.42)
    for k, (q, z, n, s) in enumerate(((.84, .07, 13, .115), (.79, .175, 12, .095))):
        for i in range(n):
            a = 2*math.pi*(i+.5*k+R.uniform(-.12, .12))/n
            boulder(m, V(math.cos(a)*r*q, math.sin(a)*r*q, z), s*R.uniform(.88, 1.12)*w/1.2, seed*50+i+k*20, np.array([.80, .78, .74])*R.uniform(.38, .72))
    coals(m, r*1.36, r*1.36, .10, seed)
    m.solid((0, 0, .11), (w, w, .22))
    m.fires = [dict(kind=kind, at=[0, 0, .15], width=w*.52, light=True, fixture="the stone fire ring", light_at=[0, 0, .95])]
    if spit:
        for s in (-1, 1):
            works.pole(m, (s*w*.46, 0, .02), (s*w*.45, 0, 1.10), .030, who.wood, sides=7, col=.8, seed=s)
            for k in (-1, 1):
                works.pole(m, (s*w*.45, 0, 1.06), (s*w*.45, k*.075, 1.24), .019, who.wood, sides=5, col=.8)
        craft.member(m, (-w*.54, 0, 1.15), (w*.54, 0, 1.15), .024, .024, IRON, "bar", arris=.004)
        craft.rope(m, [(0, 0, 1.15), (0, 0, .98)], .010, IRON, "bar", sides=4, tail=False)
    return m


def firebasin(w=1.1, d=.85, seed=0, who=RIVER, kind="coals"):
    """A long clay tray with rounded stones set in its rim's lee and coals between, iron-hung: the smith's fire. The size of gear.hearth(w, d)."""
    m = Mesh()
    R = chance(("basin", seed))
    A = np.linspace(0, 2*math.pi, 25)
    sq = lambda a, k: V(math.copysign(abs(math.cos(a))**.62, math.cos(a))*w/2*k, math.copysign(abs(math.sin(a))**.62, math.sin(a))*d/2*k, 0)
    lip = 1+np.array([R.uniform(-.018, .018) for _ in A])
    lip[-1] = lip[0]
    G = np.array([[sq(a, k*q)+Z*z*(1+(q-1)*2) for a, q in zip(A, lip)] for k, z in ((.97, -.01), (1.02, .06), (1.0, .15), (.95, .205), (.88, .215), (.81, .19), (.77, .11), (.0, .09))])
    c = np.array([.40, .52, .66, .74, .70, .42, .20, .14])[:, None, None]*np.ones((8, len(A), 3))
    m.grid(CLAY, G, np.stack([G[..., 0]/4+G[..., 2]/4+seed*.3, G[..., 1]/4+G[..., 2]/4], -1), c, True)
    n = 11
    for i in range(n):
        a = 2*math.pi*(i+R.uniform(-.15, .15))/n
        boulder(m, sq(a, .60)+Z*.15, R.uniform(.055, .082), seed*40+i, np.array([.82, .78, .74])*R.uniform(.20, .62), .8)
    coals(m, w*.58, d*.58, .12, seed, 34, 0)
    m.solid((0, 0, .10), (w, d, .20))
    m.fires = [dict(kind=kind, at=[0, 0, .15], width=min(w, d)*.5, light=True, fixture="the clay hearth", light_at=[0, 0, 1.15 if kind == "coals" else .95])]
    for s in (-1, 1):          # a forked prop at each end, and the bar with its hooks
        works.pole(m, (s*w*.45, 0, .1), (s*w*.44, 0, 1.13), .036, stock.CHAR, sides=7, seed=s, col=1.)
        for k in (-1, 1):
            works.pole(m, (s*w*.44, 0, 1.06), (s*w*.44, k*.08, 1.26), .021, stock.CHAR, sides=5, col=1.)
    craft.member(m, (-w*.54, 0, 1.15), (w*.54, 0, 1.15), .026, .026, IRON, "bar", arris=.004)
    for x, l in ((-.16, .20), (.12, .28)):
        craft.rope(m, [V(x, .0, 1.18), V(x+.012, .018, 1.15), V(x, .016, 1.12), V(x, 0, 1.12-l), V(x+.025, 0, 1.08-l), V(x+.05, 0, 1.12-l)], .006, IRON, "bar", sides=5, tail=False, col=.75)
    return m


def pulley(r=.10, seed=0):
    """A block: two thick cheeks cut to an egg, bellied outside, with the wheel between them, strapped in iron, an eye over it. z = 0 is what it hangs from; its wheel's axle at -.20-r, along y."""
    m = Mesh()
    z = -.20-r
    n = 16
    A = np.linspace(0, 2*math.pi, n+1)
    for s in (-1, 1):
        G = []
        for k, y in ((.001, .020), (.94, .020), (1., .026), (1.02, .044), (.90, .060), (.55, .068), (.001, .070)):
            G.append([V(k*r*1.05*math.cos(a), s*y, z+r*.12+k*r*1.42*math.sin(a)) for a in A])
        G = np.array(G)
        uv = np.stack([G[..., 2]/WOOD.metres+.3*s, np.asarray(WOOD.v("beam0", .5+G[..., 0]/(r*2.4)))], -1)
        m.grid(WOOD.mat, G, uv, np.array([.3, .45, .8, 1., 1., .9, .85])[:, None, None]*np.ones((7, n+1, 1))*np.array([1., .90, .78]), True, flip=s > 0)
        for (za, ya), (zb, yb) in zip(((-1.50, .046), (-1.0, .068), (.1, .078), (1.1, .070)), ((-1.0, .068), (.1, .078), (1.1, .070), (1.75, .044))):
            craft.member(m, V(0, s*ya, z+za*r), V(0, s*yb, z+zb*r), .036, .009, IRON, "strap", up=(0, 1, 0), arris=0, col=.85, ends=(False, False))
        craft.turned(m, V(0, s*.076, z), (0, s, 0), [(0, .026), (.010, .024), (.020, .012), (.021, .001)], IRON, "bar", sides=8)
    craft.turned(m, V(0, -.018, z), (0, 1, 0), [(0, r*.92), (.007, r*.78), (.029, r*.78), (.036, r*.92)], WOOD, "beam0", sides=14, col=.6)
    craft.member(m, V(0, -.050, z+r*1.75), V(0, .050, z+r*1.75), .036, .014, IRON, "strap", arris=0)
    e = z+r*1.75
    craft.rope(m, [V(.028*math.cos(a), 0, e+.030+.028*math.sin(a)) for a in A[::2]], .009, IRON, "bar", sides=5, tail=False)
    for q in (-1, 1):
        craft.rope(m, [V(q*.010, 0, e+.055), V(q*.012, q*.006, (e+.055)*.4), V(-q*.004, 0, .02)], .013, REED, sides=5, tail=False)
    craft.bind(m, (0, 0, e*.35), Z, .022, 4, REED, .010, sides=7)
    return m


def floats(P, n=7, r=.055, seed=0):
    """Cork wheels threaded on a line that runs through the points P."""
    m = Mesh()
    R = chance(("floats", seed))
    P = [V(*p) for p in P]
    craft.rope(m, P, .008, REED, sides=4, tail=False)
    d = np.r_[0, np.cumsum([np.linalg.norm(b-a) for a, b in zip(P, P[1:])])]
    at = lambda s: V(*[np.interp(s, d, [p[k] for p in P]) for k in range(3)])
    c = d[-1]*.5
    for i in range(n):
        s = c+(i-(n-1)/2)*.062*R.uniform(.9, 1.1)
        t = unit(at(s+.03)-at(s-.03))
        q = r*R.uniform(.85, 1.1)
        craft.turned(m, at(s)-t*.022, t+V(*(R.uniform(-.12, .12) for _ in range(3))), [(0, q*.55), (.004, q*.92), (.014, q), (.032, q), (.042, q*.9), (.046, q*.5)], WOOD, "end", sides=9, col=np.array([1., .74, .50])*R.uniform(.6, .95))
    return m


def floatheap(n=11, seed=0, r=.26):
    """Barrel floats off a net in a heap on their cord."""
    m = Mesh()
    R = chance(("heap", seed))
    Q = []
    for i in range(n):
        a, q = i*2.4, r*math.sqrt((i+.5)/n)
        up = .05 if i > 3 else .125
        p = V(q*math.cos(a), q*math.sin(a), up)
        b = R.uniform(0, 6.3)
        e = V(math.cos(b), math.sin(b), R.uniform(-.15, .15))
        craft.turned(m, p-e*.062, e, [(0, .018), (.004, .032), (.035, .050), (.088, .050), (.12, .032), (.124, .018)], WOOD, "beam0", sides=8, col=np.array([1., .78, .56])*R.uniform(.55, .95))
        Q.append(p+e*.07)
    craft.rope(m, [q+Z*(-.02 if k % 2 else .02) for k, q in enumerate(Q)], .007, REED, sides=3, tail=False)
    return m


def tray(w=.62, h=.80, seed=0, drop=.5):
    """A drying tray of split reed in a frame, hung on edge by two cords from z = 0."""
    m = Mesh()
    for s in (-1, 1):
        works.pole(m, (s*w/2, 0, -drop+.03), (s*w/2, 0, -drop-h-.03), .015, WOOD, sides=6, seed=s)
        craft.rope(m, [V(s*w*.42, 0, 0), V(s*w*.44, 0, -drop)], .006, REED, sides=3, tail=False)
    for k in range(5):
        z = -drop-h*k/4
        works.pole(m, (-w/2-.03, 0, z), (w/2+.03, 0, z), .014 if k in (0, 4) else .010, WOOD, sides=5, seed=k)
    cover.mat(m, (-w/2, 0), (w/2, 0), -drop-h, h, REED, col=.80, row="cane", seed=seed, both=True)
    for s in (-1, 1):
        for z in (-drop, -drop-h):
            craft.bind(m, (s*w/2, 0, z), Z, .018, 3, REED, .007, sides=6)
    return m


def sticks(n=11, l=.9, r=.075, seed=0):
    """Split mine props tied for the fire, stood on their ends."""
    m = Mesh()
    R = chance(("sticks", seed))
    for i in range(n):
        a, q = i*2.4, r*math.sqrt((i+.3)/n)
        p, k = V(q*math.cos(a), q*math.sin(a), 0), R.uniform(1.4, 2.3)
        works.pole(m, p*1.25, V(p[0]*k, p[1]*k, l*R.uniform(.72, 1.)), R.uniform(.010, .021), stock.CHAR if i % 3 else WOOD, sides=5, seed=i, col=R.uniform(.7, 1.))
    for z in (.26, .30):
        craft.bind(m, (0, 0, l*z/.5*.8), Z, r*1.32, 3, REED, .010, sides=9)
    m.solid((0, 0, l*.4), (2*r, 2*r, l*.8))
    return m


HEADS = dict(          # half a blade's outline, tip last: (how far along, how far out) in parts of its length
    barbed=[(0, .035), (.30, .045), (.22, .235), (.40, .125), (.62, .085), (.86, .045), (1., .0)],
    twice=[(0, .035), (.20, .045), (.10, .19), (.27, .10), (.47, .070), (.38, .205), (.55, .105), (.80, .055), (1., .0)],
    leaf=[(0, .040), (.12, .060), (.32, .155), (.52, .150), (.80, .070), (1., .0)])


def spearhead(m, b, d, s, l=.34, kind="barbed", col=.92):
    """A forged head from b along d, flat along s: a socket, its rivet, and a blade with a rib down its middle and a ground edge. kind: a key of HEADS, or `gaff`, a hook as thick as a thumb; `fork`, three tines."""
    b, d, s = np.asarray(b, float), unit(d), unit(s)
    o = np.cross(s, d)
    craft.turned(m, b-d*.13, d, [(0, .029), (.015, .031), (.03, .027), (.13, .021), (.20, .012)], IRON, "strap", sides=8, col=.8*col)
    if kind == "gaff":
        q = .24*l
        P = [b-d*.02, b+d*l*.35, b+d*l*.68]+[b+d*(l*.72+q*math.sin(a))+s*q*(1-math.cos(a)) for a in np.linspace(.15, math.pi+.25, 9)]
        craft.rope(m, P[:-1], .013, IRON, "bar", sides=6, tail=False, col=col)
        craft.turned(m, P[-2], P[-1]-P[-2], [(0, .0135), (.09, .001)], IRON, "bar", sides=6, col=1.15*col, cap=False)
        return
    if kind == "fork":
        for k in (-1, 0, 1):
            P = [b, b+d*.05+s*k*.05, b+d*.10+s*k*.062, b+d*(l*.8 if k else l)+s*k*.070]
            craft.rope(m, P, .0095, IRON, "bar", sides=5, tail=False, col=col)
            craft.turned(m, P[-1]-d*.02, d, [(0, .010), (.012, .021), (.06, .001)], IRON, "bar", sides=4, col=1.1*col, cap=False)
        return
    E = HEADS[kind]
    v = lambda t: float(IRON.v("plate", t))
    for f in (1, -1):
        for q in (-1, 1):
            for (t0, w0), (t1, w1) in zip(E, E[1:]):
                c0, c1 = b+d*l*max(t0, min(t1, t0)), b+d*l*max(t1, t0)
                a = [c0+o*f*.012*(1-.8*t0), b+d*l*t0+s*q*w0*l, b+d*l*t1+s*q*w1*l, c1+o*f*.012*(1-.8*max(t0, t1))]
                bev = [a[0], (a[0]+3*a[1])/4+o*f*.004, (a[3]+3*a[2])/4+o*f*.004, a[3]]
                for P, k in ((bev, .72 if q*f > 0 else .95), ([bev[1], a[1], a[2], bev[2]], 1.25)):
                    P = P if np.cross(P[2]-P[0], P[3]-P[1]) @ (o*f) > 0 else P[::-1]
                    m.quad(IRON.mat, *P, [(float((p-b) @ d)/IRON.metres+.2*q, v(.5+float((p-b) @ s)/(l*.6))) for p in P], col*k)
    craft.turned(m, b-d*.055+o*.024, o, [(0, .009), (.006, .006)], IRON, "bar", sides=5, col=1.1)


def harpoons(n=3, w=.6, l=2.0, seed=0, heads=("barbed", "leaf", "gaff", "twice", "barbed", "fork"), sill=False):
    """Eel spears and gaffs leaned in a rail on a wall at y = 0: big iron heads, each seized to its shaft with a hand's breadth of line, tied to the rail in the round.
    heads: what they carry in turn (`spearhead`). sill: with a notched board on the floor that their feet stand in."""
    m = Mesh()
    R = chance(("harpoon", seed))
    for i in range(n):
        x, L = ((i+.5)/n-.5)*w, l*(R.uniform(.80, .88) if (i+seed) % 2 else R.uniform(.92, 1.))
        a, b = V(x+R.uniform(-.02, .03), -.22, .10 if sill else .02), V(x, -.12, L*.84)
        works.pole(m, a, b, .021, WOOD, sides=8, seed=i, taper=.86)
        d = unit(b-a)
        s = unit(np.cross(d, V(R.uniform(-.25, .25), -1, 0)))
        spearhead(m, b, d, s, l*R.uniform(.155, .185), heads[i % len(heads)])
        craft.bind(m, b-d*.17, d, .021, 7, REED, .0095, sides=7)
        craft.bind(m, a+d*L*.40, d, .023, 4, REED, .009, sides=7, col=.8)
        craft.wrap(m, V(x, -.118, l*.62), Z, .056, .15, 2, REED, .011, up=(0, -1, 0), seed=i)          # tied to the rail
    craft.member(m, (-w*.6, -.075, l*.62), (w*.6, -.075, l*.62), .05, .042, WOOD, "beam0", col=.95, arris=.006)
    for s in (-1, 1):
        craft.member(m, (s*w*.52, 0, l*.62), (s*w*.52, -.09, l*.62), .05, .05, WOOD, "beam1", col=.8)
    if sill:
        craft.member(m, (-w*.6, -.20, .05), (w*.6, -.20, .05), .15, .10, WOOD, "beam1", col=.85, arris=.01)
        for i in range(n):
            craft.turned(m, V(((i+.5)/n-.5)*w, -.215, .101), Z, [(0, .034), (.001, .030)], WOOD, "end", sides=8, col=.25)
        m.solid((0, -.15, .5), (w*1.2, .28, 1.))
    return m


def hooks(w=.5, n=3, seed=0):
    """Big fish-hooks on their snoods from a lath: a wall at y = 0, the lath at z = 0. Each a bent bar with a barb and a flat eye, its snood knotted on."""
    m = Mesh()
    R = chance(("hooks", seed))
    craft.member(m, (-w/2, -.02, 0), (w/2, -.02, 0), .032, .06, WOOD, "beam0", up=(0, 0, 1), col=.85)
    for i in range(n):
        x, L = ((i+.5)/n-.5)*w, R.uniform(.08, .18)
        craft.pin(m, V(x, -.03, .005), V(x, -.075, .012), .009, WOOD, "beam0")
        craft.bind(m, V(x, -.055, .008), (0, 1, 0), .010, 2, REED, .007, sides=6)
        craft.rope(m, [V(x, -.066, .0), V(x, -.060, -L)], .006, REED, sides=4, tail=False)
        craft.bind(m, V(x, -.060, -L-.02), Z, .009, 4, REED, .006, sides=6)
        k = R.uniform(1.0, 1.4)
        y = -.060
        P = [V(x, y, -L), V(x, y, -L-.07*k)]+[V(x+.036*k*(1-math.cos(a)), y, -L-.12*k-.036*k*math.sin(a)) for a in np.linspace(0, math.pi+.2, 8)]
        craft.rope(m, P, .0085, IRON, "bar", sides=6, tail=False, col=.95)
        craft.turned(m, P[-1]-Z*.004, P[-1]-P[-2], [(0, .010), (.045*k, .001)], IRON, "bar", sides=5, col=1.2, cap=False)
        craft.turned(m, P[-1], P[-1]-P[-2]+V(-1.4, 0, -2.2)*np.linalg.norm(P[-1]-P[-2]), [(0, .006), (.030*k, .001)], IRON, "bar", sides=4, col=1.1, cap=False)
    return m


def tub(r=.27, h=.34, seed=0, wood=DARK, fill=(.20, .24, .24)):
    """A stave tub: one round wall of staves with a dark joint between each and the next, a thick rim, two riveted iron hoops, two staves left long and bored for a rope; wet inside."""
    m = Mesh()
    g = np.random.default_rng([3, abs(int(seed))])
    n, k = 13, 3
    t = .024
    prof = lambda z: r*(.86+.14*z/h)
    A = np.linspace(0, 2*math.pi, n*k+1)
    tone, up = g.uniform(.72, 1.1, n), g.uniform(-.004, .005, n)
    ears = (0, n//2)
    for i in range(n):
        a = A[i*k:i*k+k+1]
        top = h+up[i]+(.085 if i in ears else 0)
        belly = np.array([-.003, .001, .001, -.003])[:k+1]
        row = works.BOARDS[(i*3) % 4]
        u = lambda z: z/wood.metres+.137*i
        Zo = (0., h*.5, top)
        P = np.array([[V((prof(min(z, h))+e)*math.cos(q), (prof(min(z, h))+e)*math.sin(q), z) for q, e in zip(a, belly)] for z in Zo])
        wide = np.array([float(wood.v(row, .08+.84*j/k)) for j in range(k+1)])
        edge = np.array([.45, 1., 1., .45])[:k+1]
        m.grid(wood.mat, P, np.array([[(u(z), v) for v in wide] for z in Zo]), tone[i]*edge[None, :, None]*np.array([.62, 1., 1.08])[:, None, None]*np.ones((3, k+1, 3)), True)
        I = np.array([[V((prof(min(z, h))-t)*math.cos(q), (prof(min(z, h))-t)*math.sin(q), z) for q in a] for z in (top, h*.55)])
        m.grid(wood.mat, np.stack([P[-1], I[0]]), np.array([[(u(z), v) for v in wide] for z in (0, t)]), tone[i]*1.15*np.ones((2, k+1, 3)), True)
        m.grid(wood.mat, I, np.array([[(u(z), v) for v in wide] for z in (top, h*.55)]), tone[i]*np.array([.7, .34])[:, None, None]*np.ones((2, k+1, 3)), True)
        if i in ears:
            q = A[i*k]+math.pi/n
            for e in (1, -1):
                c = V(math.cos(q), math.sin(q), 0)
                craft.turned(m, c*(prof(h)+(.001 if e > 0 else -t-.001))+Z*(h+.045), c*e, [(0, .015), (.0012, .013)], wood, "end", sides=8, col=.12)
            for q, e in ((a[0], -1), (a[-1], 1)):
                c, s_ = V(math.cos(q), math.sin(q), 0), V(-math.sin(q), math.cos(q), 0)*e
                Q = [c*(prof(h)-t)+Z*(h-.004), c*prof(h)+Z*(h-.004), c*prof(h)+Z*top, c*(prof(h)-t)+Z*top]
                Q = Q if np.cross(Q[1]-Q[0], Q[2]-Q[0]) @ s_ > 0 else Q[::-1]
                m.quad(wood.mat, *Q, [(u(p[2]), float(wood.v(row, .4+.2*(j % 2)))) for j, p in enumerate(Q)], .6*tone[i])
    for z in (.17, .76):
        q = prof(h*z)+.0015
        craft.turned(m, V(0, 0, h*z-.018), Z, [(0, q-.002), (.002, q+.0065), (.034, q+.0085), (.036, q)], IRON, "strap", sides=26, col=.85, cap=False)
        a = g.uniform(0, 6.3)
        for e in (-.05, .05):
            c = V(math.cos(a+e), math.sin(a+e), 0)
            craft.turned(m, c*(q+.006)+Z*h*z, c, [(0, .008), (.005, .005)], IRON, "bar", sides=5, col=1.1)
    B = np.linspace(0, 2*math.pi, 25)
    G = np.array([[V(k_*prof(h*.62)*math.cos(a), k_*prof(h*.62)*math.sin(a), h*.62+.004*math.sin(3*a)*(k_ < .9)) for a in B] for k_ in (.96, .60, .28, .001)])
    m.grid(IRON.mat, G, np.stack([G[..., 0]*.4+.4, np.broadcast_to(float(IRON.v("plate", .5)), G.shape[:2])], -1), np.array([.5, .8, 1.1, 1.])[:, None, None]*np.ones((4, 25, 1))*np.asarray(fill)*1.6, True)
    m.solid((0, 0, h/2), (1.7*r, 1.7*r, h))
    return m


def growth(r=.20, seed=0, up=.34, n=54, big=1.):
    """What grows on a pile where the water comes and goes: a green crust with a torn upper edge, shells crowded in it, thickest at its foot, and weed hanging. z = 0 is the water; r is the pile's own radius.
    8 triangles a shell. big: how large they are."""
    m = Mesh()
    q = np.random.default_rng([9, abs(int(seed))])
    A = np.linspace(0, 2*math.pi, 13)
    edge = up*q.uniform(.75, 1.7, 13)
    edge[-1] = edge[0]
    lump = q.uniform(0, .016, (4, 13))
    lump[:, -1] = lump[:, 0]
    G = np.array([[V((r+e+lump[i, j])*math.cos(a), (r+e+lump[i, j])*math.sin(a), z0+t*edge[j]) for j, a in enumerate(A)] for i, (z0, t, e) in enumerate(((-.35, 0, .012), (-.02, .0, .016), (0, .55, .010), (0, 1., -.018)))])
    m.grid(FIELD.mat, G, np.stack([np.broadcast_to(A*r/4+.3*q.random(), G.shape[:2]), np.broadcast_to(np.array([.02, .05, .08, .10])[:, None], G.shape[:2])], -1), np.array([[.10, .14, .06], [.14, .19, .07], [.26, .33, .12], [.30, .32, .17]])[:, None]*q.uniform(.7, 1.2, (4, 13, 1))[:, [*range(12), 0]], True)
    g = np.random.default_rng([7, abs(int(seed))])
    side = g.uniform(0, 6.3, 5)          # they sit in clumps
    n = round(n*.66)
    for i in range(n):
        a, z = side[i % 5]+g.normal(0, .42), -.06+up*g.random()**1.8*1.1
        e = V(math.cos(a), math.sin(a), g.uniform(-.3, .5))
        s = big*g.uniform(.009, .021)*(1.1-.5*max(z, 0)/up)
        k_ = .012*min(1., max(0., 1.6-1.4*max(z, 0)/up))
        craft.turned(m, V(math.cos(a)*(r+k_), math.sin(a)*(r+k_), z), e, [(0, s), (s*1.3, s*.45)], FIELD, "all", sides=4, col=np.array([.84, .84, .74])*g.uniform(.35, 1.), cap=False)
        craft.turned(m, V(math.cos(a)*(r+k_), math.sin(a)*(r+k_), z)+unit(e)*s*1.25, e, [(0, s*.44), (.001, s*.40)], FIELD, "all", sides=4, col=.16)
    for i in range(7):
        a = g.uniform(0, 6.3)
        p = V(math.cos(a), math.sin(a), 0)*(r+.016)+Z*up*g.uniform(.25, .8)
        craft.rope(m, [p, p+V(math.cos(a), math.sin(a), 0)*.012-Z*.10, p-Z*g.uniform(.16, .30)], .008, REED, "bark", sides=3, tail=False, col=np.array([.20, .30, .12]))
    return m


def flotsam(w=2.4, d=1.2, seed=0, n=34):
    """What a slow river gathers and lets lie on its face: crooked sticks half under, cane, rotted leaves, a skin of bark, drawn out the way the water goes (x). z = 0 is the water."""
    m = Mesh()
    R = chance(("flotsam", seed))
    for i in range(n):
        x, y = R.gauss(0, w*.22), R.gauss(0, d*.22)
        L, r, a = R.uniform(.18, .75)*(1.9 if i % 9 == 0 else 1.), R.uniform(.004, .011)*(1.8 if i % 9 == 0 else 1.), R.gauss(0, .55)
        e, o = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        P = [V(x, y, 0)+e*L*t+o*L*R.uniform(-.07, .07)+Z*R.uniform(-.2, 1.1)*r for t in (-.5, -.2, .15, .5)]
        c = np.array([1., .90, .76])*R.uniform(.30, .80)
        craft.rope(m, P, r, WOOD, "beam0", sides=4, tail=False, col=c)
        if i % 3 == 0:          # a fork
            q = P[1+i % 2]
            craft.rope(m, [q, q+e*L*.16+o*L*R.choice((-.14, .14)), q+e*L*.30+o*L*R.choice((-.2, .2))+Z*R.uniform(0, .05)], r*.6, WOOD, "beam0", sides=3, tail=False, col=c)
    for i in range(n*3):          # leaves, flat on the water
        x, y, a, l = R.gauss(0, w*.26), R.gauss(0, d*.26), R.uniform(0, 6.3), R.uniform(.025, .060)
        e, o = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        p, z = V(x, y, .006+.004*R.random()), R.uniform(0, .010)
        Q = [p-e*l, p-o*l*.42, p+e*l+Z*z, p+o*l*.42]
        v = float(REED.v("bark", R.uniform(.2, .8)))
        c = np.array(R.choice(((.52, .46, .18), (.40, .28, .14), (.34, .44, .16), (.62, .46, .20))))*R.uniform(.6, 1.1)
        m.quad(REED.mat, *Q, [(0, v), (.02, v-.008), (.04, v), (.02, v+.008)], c, np.array([Z]*4))
    return m


def driftwood(l=1.6, seed=0, r=.030):
    """Fallen branches the river left: crooked, grey, forked, each tapering to twigs, some with a broken end that shows pale wood. r: the thickest at its butt."""
    m = Mesh()
    R = chance(("drift", seed))

    def branch(p, a, L, q, rise, deep, k):
        P, d, z = [p], a, p[2]
        n = 5 if deep else 3
        for i in range(n):
            d += R.uniform(-.38, .38)
            z = max(z+L/n*(rise*(i+1)/n+R.uniform(-.06, .06)), .5*q)
            P.append(V(P[-1][0]+math.cos(d)*L/n, P[-1][1]+math.sin(d)*L/n, z))
            if deep and i in (1, 2, 3) and R.random() < .75:
                branch(P[-1], d+R.choice((-1, 1))*R.uniform(.5, 1.0), L*R.uniform(.25, .48), q*(1-.16*i)*.55, rise+R.uniform(.15, .5), deep-1, k+i+1)
        c = np.array([1., .96, .88])*R.uniform(.55, .85)
        Q = np.array(P)          # one skin along the bend, thinner at every turn
        T = np.gradient(Q, axis=0)
        sides = 5 if deep else 3
        A = np.linspace(0, 2*math.pi, sides+1)
        x = unit(np.cross(T[0], Z))
        G = []
        for i, (o, t) in enumerate(zip(Q, T)):
            t = unit(t)
            x = unit(x-t*(x @ t))
            G.append(o+(np.cos(A)[:, None]*x+np.sin(A)[:, None]*np.cross(t, x))*q*(1-.725*i/n))
        run = np.r_[0, np.linalg.norm(np.diff(Q, axis=0), axis=1).cumsum()]/WOOD.metres
        m.grid(WOOD.mat, np.array(G), np.array([[(u+.21*k, float(WOOD.v("beam0", v))) for v in np.linspace(.05, .5+.4*(q > .02), sides+1)] for u in run]), np.ones((n+1, sides+1, 1))*c*(.45+.55*np.clip(np.sin(A)*.5+.6, 0, 1))[None, :, None], True)
        if deep:
            craft.turned(m, P[0], P[0]-P[1], [(0, q*1.0), (q*.5, q*.45), (q*.2, .001)], WOOD, "end", sides=5, col=(1., .84, .62))
    for i in range(3):
        a = R.uniform(-.5, .5)+i*R.uniform(.7, 1.3)
        branch(V(-math.cos(a)*l*.4+R.uniform(-.2, .2), -math.sin(a)*l*.4+R.uniform(-.2, .2), r*.6+.02*i), a, l*R.uniform(.6, 1.), r*R.uniform(.6, 1.), .05, 1, i*20+seed)
    return m


def tussock(w=1.1, seed=0, high=.13):
    """What rushes stand on at a water's edge: a hump of black mud held by roots, dead stalks bent over it. The living rushes are the game's own plants, set in its top. z = 0 is where it meets the bed."""
    m = Mesh()
    g = np.random.default_rng([15, abs(int(seed))])
    n = 12
    A = np.linspace(0, 2*math.pi, n+1)
    out = 1+.16*np.sin(2*A+g.uniform(0, 6))+.10*np.sin(5*A+g.uniform(0, 6))
    out[-1] = out[0]
    G = np.array([[V(w/2*k*q*math.cos(a), w/2*k*q*math.sin(a)*.8, z+(0 if k in (0., 1.15) else .012*math.sin(7*a+9*k))) for a, q in zip(A, out)] for k, z in ((1.15, -.12), (.95, high*.25), (.72, high*.72), (.42, high), (.0, high*1.02))])
    m.grid(CLAY, G, G[..., :2]/4*2+.1*seed, np.array([.10, .16, .24, .28, .26])[:, None, None]*np.ones((5, n+1, 1))*np.array([.90, 1., .82]), True)
    for i in range(16):          # last year's stalks
        a, q = g.uniform(0, 6.3), w*.36*math.sqrt(g.random())
        p = V(q*math.cos(a), q*math.sin(a)*.8, high*(1-.5*(q/(w*.5))**2)-.01)
        d = V(math.cos(a+g.normal(0, .6)), math.sin(a+g.normal(0, .6)), 0)
        h, L = g.uniform(.10, .42), g.uniform(.12, .55)
        craft.rope(m, [p, p+d*L*.18+Z*h, p+d*L*.65+Z*h*g.uniform(.5, .9), p+d*L+Z*max(.01-p[2]*.5, h*g.uniform(-.1, .4))], g.uniform(.0045, .008), REED, "bark", sides=3, tail=False, col=np.array([1., .88, .58])*g.uniform(.45, .95))
    return m


def mudpatch(w=1.6, d=1.0, seed=0, high=.030, damp=(.5, 0.), edge=.10):
    """Mud that was trodden in and has caked: a low crust with a torn edge, heel-prints and slip marks pressed in it, black where it is still wet. It lies on a floor at z = 0.
    damp: where it is wettest, in parts of its size. About 700 triangles."""
    m = Mesh()
    g = np.random.default_rng([11, abs(int(seed))])
    n, k = 40, 9
    A = np.linspace(0, 2*math.pi, n+1)
    ph = g.uniform(0, 6.3, 6)
    out = 1+edge*(1.3*np.sin(2*A+ph[0])+np.sin(3*A+ph[1])+.7*np.sin(5*A+ph[2])+.55*np.sin(9*A+ph[3])+.4*np.sin(14*A+ph[4]))
    out[-1] = out[0]
    T = np.array([1.0, .985, .95, .86, .74, .60, .44, .27, .0])
    X = np.array([[t*q*w/2*math.cos(a) for a, q in zip(A, out)] for t in T])
    Y = np.array([[t*q*d/2*math.sin(a) for a, q in zip(A, out)] for t in T])
    H = high*np.array([-.15, .45, .72, .80, .85, .9, .95, 1., 1.])[:, None]*np.ones((1, n+1))
    H = H*(1+.22*np.sin(7*X+ph[5])*np.cos(8*Y+ph[0]))
    dent = np.zeros_like(H)
    for i in range(9):          # feet: a heel and a ball
        q, a, t = math.sqrt(g.random())*.72, g.uniform(0, 6.3), g.uniform(0, 6.3)
        for f, r in ((0, .055), (.13, .070)):
            c = (q*w/2*math.cos(a)+f*math.cos(t), q*d/2*math.sin(a)+f*math.sin(t))
            dent = np.maximum(dent, np.exp(-(((X-c[0])**2+(Y-c[1])**2)/r**2)**2))
    H[2:] -= (dent*high*.62)[2:]
    wet = np.exp(-(((X-damp[0]*w/2)/(w*.32))**2+((Y-damp[1]*d/2)/(d*.36))**2))
    c = np.clip(.40-.26*wet-.16*dent+.10*np.sin(11*X+ph[1])*np.sin(12*Y+ph[2]), .07, .55)[..., None]*np.array([.60, .84, .90])          # river mud is brown: the sheet is fired clay
    c[0] *= .5
    P = np.stack([X, Y, H], -1)
    m.grid(CLAY, P, np.stack([X/4*2.2+.1*seed, Y/4*2.2], -1), c, True, flip=False)
    return m


def store(w=1.1, d=.36, h=1.62, shelves=4, seed=0, who=RIVER, rail=True):
    """A rack of shelves against a wall at y = 0: two pole ladders, boards laid on their rungs, every joint tied in the round, a withy rail along the front of each shelf. Its shelves are empty: what stands
    there is a player's to take, laid by goods rows. `store_levels(h, shelves)` gives the top of each."""
    m = Mesh()
    R = chance(("store", seed))
    P = {}
    for x in (-w/2, w/2):
        for y in (-.045, -d+.03):
            e = V(R.uniform(-.012, .012), R.uniform(-.008, .008), 0)
            works.pole(m, V(x, y, 0), V(x, y, h+(R.uniform(.05, .12)))+e, .027, who.wood, sides=7, seed=R.randrange(99), taper=.9, col=.95)
            P[x, y] = e
    for i, z in enumerate(store_levels(h, shelves)):
        for x in (-w/2, w/2):
            q = x-math.copysign(.040, x)
            works.pole(m, V(q, .0, z-.050), V(q, -d-.02, z-.050), .021, who.wood, sides=6, seed=i, col=.85, taper=1.)
            for y in (-.045, -d+.03):
                craft.wrap(m, V((x+q)/2, y, z-.050), (0, 0, 1), .100, .060, 2, REED, .011, up=(0, 1, 0), seed=i)
        cover.boards(m, (-w/2-.05, -d-.005), (1, 0), (0, 1), w+.10, d-.01, z, who.wood, wide=.17, thick=.028, seed=seed+i, col=.98)
        if rail and i:
            craft.rope(m, [V(-w/2-.05, -d-.004, z+.055), V(0, -d-.006, z+.050+R.uniform(-.008, .008)), V(w/2+.05, -d-.004, z+.055)], .010, REED, "bark", sides=5, tail=False, col=.8)
    m.solid((0, -d/2, h/2), (w+.08, d, h))
    return m


def store_levels(h=1.62, shelves=4): return [.16+(h-.30)*i/(shelves-1) for i in range(shelves)]
