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
    """A bed that burns: ash, black lumps with fire between them, ends of logs in it."""
    R = chance(("coals", seed))
    A = np.linspace(0, 2*math.pi, 13)
    G = np.array([[V(math.cos(a)*w/2*k, math.sin(a)*d/2*k, z+h) for a in A] for k, h in ((1., -.02), (.7, .02), (.35, .045), (0, .05))])
    m.grid(CLAY, G, G[..., :2]/4., np.array([.22, .30, .26, .22])[:, None, None]*np.ones((4, 13, 3)), True)
    for i in range(n):
        a, q = R.uniform(0, 6.3), .46*R.random()**.6
        p = V(math.cos(a)*w*q, math.sin(a)*d*q, z+.03*(1-q))
        r = R.uniform(.018, .042)
        hot = R.random() < .55
        craft.turned(m, p, V(R.uniform(-.5, .5), R.uniform(-.5, .5), 1), [(0, r), (r*.8, r*.95), (r*1.4, r*.3)], GLOW if hot else DARK, "all" if hot else "beam0", sides=5, col=np.array([1., R.uniform(.16, .42), .05]) if hot else .12, cap=not hot)
    for i in range(logs):
        a = i*2*math.pi/logs+R.uniform(-.3, .3)
        e = V(math.cos(a), math.sin(a), 0)
        works.pole(m, e*min(w, d)*.44+Z*(z+.05), e*.03+Z*(z+.13), .034, stock.CHAR, seed=i, sides=7, col=.9)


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
    """A block: two cheeks with the wheel between, strapped in iron, an eye over it. z = 0 is what it hangs from; its wheel's axle at -.20-r, along y."""
    m = Mesh()
    z = -.20-r
    A = np.linspace(0, 2*math.pi, 13)
    for s in (-1, 1):
        y0, y1 = .022, .042
        craft.turned(m, V(0, s*y0, z), (0, s, 0), [(0, r*.98), (.004, r*1.04), (y1-y0-.004, r*1.04), (y1-y0, r*.96)], WOOD, "board1", sides=14, col=.95)
        craft.member(m, V(0, s*.046, z-r*1.12), V(0, s*.046, z+r*1.35), .034, .007, IRON, "strap", up=(0, 1, 0), arris=0, col=.85)
        craft.turned(m, V(0, s*.048, z), (0, s, 0), [(0, .020), (.010, .018), (.014, .008)], IRON, "bar", sides=8)
    craft.turned(m, V(0, -.018, z), (0, 1, 0), [(0, r*.92), (.007, r*.80), (.029, r*.80), (.036, r*.92)], WOOD, "beam0", sides=14, col=.6)
    craft.member(m, V(0, -.050, z+r*1.34), V(0, .050, z+r*1.34), .034, .012, IRON, "strap", arris=0)
    craft.rope(m, [V(.030*math.cos(a), 0, z+r*1.34+.034+.030*math.sin(a)) for a in A[::2]], .008, IRON, "bar", sides=5, tail=False)
    craft.rope(m, [V(-.012, 0, z+r*1.34+.05), V(-.008, 0, -.03), V(.004, .01, .02)], .013, REED, sides=5, tail=False)
    craft.rope(m, [V(.012, 0, z+r*1.34+.05), V(.010, .008, -.03), V(-.004, 0, .02)], .013, REED, sides=5, tail=False)
    craft.bind(m, (0, 0, -.06), Z, .020, 4, REED, .009, sides=6)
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


def harpoons(n=3, w=.6, l=2.0, seed=0):
    """Eel spears and gaffs: long iron heads with barbs, bound far down their shafts, leaned on a wall."""
    m = Mesh()
    R = chance(("harpoon", seed))
    for i in range(n):
        x, L = ((i+.5)/n-.5)*w, l*R.uniform(.86, 1.)
        a, b = V(x+R.uniform(-.02, .05), -.22, .10), V(x, -.12, L*.84)
        works.pole(m, a, b, .021, WOOD, sides=8, seed=i, taper=.86)
        d = unit(b-a)
        s = unit(np.cross(d, V(0, -1, 0)))
        o = np.cross(s, d)
        tip = b+d*L*.17
        craft.turned(m, b-d*.10, d, [(0, .027), (.13, .023), (.16, .013)], IRON, "strap", sides=8, col=.75)
        craft.bind(m, b-d*.15, d, .022, 6, REED, .008, sides=7)
        h = tip-b
        Ln = np.linalg.norm(h)
        if (i+seed) % 3 == 2:          # one is a gaff
            craft.rope(m, [b, b+d*Ln*.5, b+d*Ln*.95+s*.03, b+d*Ln*1.02+s*.10, b+d*Ln*.80+s*.155, b+d*Ln*.55+s*.13], .013, IRON, "bar", sides=6, tail=False, col=.8)
        else:
            for f in (1, -1):          # a blade with a rib down it, and barbs turned back
                E = [(0, .010), (.34, .016), (.40, .058), (.55, .040), (1., .0)] if i % 2 == 0 else [(0, .010), (.22, .012), (.30, .048), (.42, .018), (.58, .040), (.68, .020), (1., .0)]
                for (t0, w0), (t1, w1) in zip(E, E[1:]):
                    for sd in (-1, 1):
                        q = [b+h*t0, b+h*t0+s*sd*w0-d*(.03 if w0 > .03 else 0), b+h*t1+s*sd*w1-d*(.03 if w1 > .03 else 0), b+h*t1]
                        q[0], q[3] = q[0]+o*f*.009*(1-t0), q[3]+o*f*.009*(1-t1)
                        if np.cross(q[1]-q[0], q[2]-q[0]) @ (o*f) < 0:
                            q = q[::-1]
                        m.quad(IRON.mat, *q, [(e @ s*.8, float(IRON.v("strap", .15+.7*min(1, abs((e-b) @ d)/Ln)))) for e in q], .95 if sd*f > 0 else .7)
    craft.member(m, (-w*.6, -.075, l*.62), (w*.6, -.075, l*.62), .05, .035, WOOD, "beam0", col=.85)
    for s in (-1, 1):
        craft.member(m, (s*w*.52, 0, l*.62), (s*w*.52, -.09, l*.62), .05, .05, WOOD, "beam1", col=.8)
    for i in range(n):
        x = ((i+.5)/n-.5)*w
        craft.rope(m, [V(x-.045, -.07, l*.62), V(x-.03, -.19, l*.625), V(x+.03, -.19, l*.615), V(x+.045, -.07, l*.62)], .008, REED, sides=4, tail=False)
    return m


def hooks(w=.5, n=3, seed=0):
    """Big fish-hooks on their snoods from a lath: a wall at y = 0, the lath at z = 0."""
    m = Mesh()
    R = chance(("hooks", seed))
    craft.member(m, (-w/2, -.02, 0), (w/2, -.02, 0), .032, .05, WOOD, "beam0", up=(0, 0, 1), col=.85)
    for i in range(n):
        x, L = ((i+.5)/n-.5)*w, R.uniform(.10, .22)
        craft.rope(m, [V(x, -.05, .01), V(x, -.055, -L)], .005, REED, sides=3, tail=False)
        k = R.uniform(.8, 1.2)
        craft.rope(m, [V(x, -.055, -L), V(x, -.055, -L-.10*k), V(x+.02*k, -.055, -L-.145*k), V(x+.055*k, -.055, -L-.135*k), V(x+.066*k, -.055, -L-.09*k)], .0065, IRON, "bar", sides=5, tail=False, col=.8)
    return m


def tub(r=.27, h=.34, seed=0, wood=DARK, fill=(.20, .24, .24)):
    """A stave tub with two hoops, wet inside."""
    m = Mesh()
    n = 14
    for i in range(n):
        a = 2*math.pi*(i+.5)/n
        e = V(math.cos(a), math.sin(a), 0)
        craft.member(m, e*r*.86, e*r+Z*(h+(.09 if i in (0, n//2) else 0)), 2*r*math.sin(math.pi/n)*1.0, .022, wood, works.BOARDS[(i*3) % 4], up=e, arris=0, col=.75+.25*((i*7) % 5)/4, seed=i, ends=(False, True))
    for z in (.18, .74):
        q = r*(.86+.14*z)+.014
        craft.rope(m, [V(q*math.cos(a), q*math.sin(a), h*z) for a in np.linspace(0, 2*math.pi, 15)], .011, IRON, "strap", sides=4, tail=False, col=.8)
    craft.turned(m, (0, 0, h*.70), Z, [(0, r*.93), (.003, r*.93)], craft.Stock(CLAY, dict(all=(.05, .30)), 4., "stone"), "all", sides=14, col=np.asarray(fill))
    m.solid((0, 0, h/2), (1.7*r, 1.7*r, h))
    return m


def growth(r=.20, seed=0, up=.34, n=54):
    """Shells crowded on a pile where the water comes and goes, thickest at its foot, with weed hanging among them. z = 0 is the water; r is the pile's own radius. 10 triangles a shell."""
    m = Mesh()
    g = np.random.default_rng([7, abs(int(seed))])
    side = g.uniform(0, 6.3, 5)          # they sit in clumps
    for i in range(n):
        a, z = side[i % 5]+g.normal(0, .42), -.06+up*g.random()**1.8*1.1
        e = V(math.cos(a), math.sin(a), g.uniform(-.3, .5))
        s = g.uniform(.009, .021)*(1.1-.5*max(z, 0)/up)
        craft.turned(m, V(math.cos(a)*(r-.006), math.sin(a)*(r-.006), z), e, [(0, s), (s*1.3, s*.45)], FIELD, "all", sides=5, col=np.array([.84, .84, .74])*g.uniform(.35, 1.), cap=False)
        craft.turned(m, V(math.cos(a)*(r-.006), math.sin(a)*(r-.006), z)+unit(e)*s*1.25, e, [(0, s*.44), (.001, s*.40)], FIELD, "all", sides=4, col=.16)
    for i in range(7):
        a = g.uniform(0, 6.3)
        p = V(math.cos(a), math.sin(a), 0)*(r+.006)+Z*up*g.uniform(.25, .8)
        craft.rope(m, [p, p+V(math.cos(a), math.sin(a), 0)*.012-Z*.10, p-Z*g.uniform(.16, .30)], .008, REED, "bark", sides=3, tail=False, col=np.array([.20, .30, .12]))
    return m


def driftwood(l=1.6, seed=0):
    """Fallen sticks the river left: crooked, grey, forked."""
    m = Mesh()
    R = chance(("drift", seed))
    for i in range(4):
        L = l*R.uniform(.5, 1.)
        a = R.uniform(-.5, .5)+i*.5
        p = V(R.uniform(-.3, .3), R.uniform(-.25, .25), .03+.025*i)
        d, o = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        k = R.uniform(-.12, .12)
        P = [p-d*L/2, p-d*L*.15+o*k, p+d*L*.2-o*k*.6+Z*.02, p+d*L/2+Z*R.uniform(0, .12)]
        r = R.uniform(.016, .034)
        for q, e, f, g_ in zip(P, P[1:], (1., .85, .65), (.85, .65, .35)):
            works.pole(m, q, e, r*f, WOOD, sides=6, taper=g_/f, seed=i, col=.62)
        works.pole(m, P[1], P[1]+d*L*.22+o*L*.18+Z*.10, r*.5, WOOD, sides=5, taper=.4, seed=i, col=.62)
    return m
