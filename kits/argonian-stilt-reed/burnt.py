"""The Mine-Burners' set: galleries framed in props charred in the rising, reed between them, one over another; the casing with a stair in it; stakes and a basket of fire.

A bay is 2.4 along x and 3.0 deep (y), its floor at z = 0 and the next one's at 2.6. Bays go end to end, turn on a square bay, and stand two or three high. The Empire's numbers are still cut in the props."""
import stock
from stock import *  # noqa: F403
from stock import BURNER, DARK, IRON, REED, WATTLE, WOOD, Mesh, V, Z, chance, cover, craft, math, np, unit, works

UP, BAY, DEEP = 2.6, 2.4, 3.0
CHAR = .62
BLACK = stock.CHAR          # what stood in the fire: split and cracked, at a tint near 1


def prop(m, a, b, w=.24, seed=0, mark=False):
    """A mine prop: squared, charred, its foot and its head let into a sole and a cap."""
    R = chance(("prop", seed))
    craft.member(m, a, b, w*R.uniform(.92, 1.08), w*R.uniform(.92, 1.08), BLACK, f"beam{seed % 2}", arris=.022, col=R.uniform(.72, 1.), seed=seed, up=(1, 0, 0) if abs(unit(np.subtract(b, a))[0]) < .8 else (0, 0, 1))
    if mark:          # the Empire's tally and beside it the family's own cut
        c = np.asarray(a)+(np.asarray(b)-a)*.62
        for k in range(4):
            craft.member(m, c+V(-.07+.045*k, -w*.53, -.05), c+V(-.07+.045*k+(.05 if k == 3 else 0), -w*.53, .07), .014, .010, WOOD, "beam0", arris=0, up=(0, 1, 0), col=1.3)


def frame(m, x, z=0., seed=0, legs=True, slant=.30):
    """One set of timbers across the gallery at x: two slanting props, a cap, a sole."""
    s = slant
    for k in (-1, 1):
        if legs:
            prop(m, V(x, k*DEEP/2, z-.05), V(x, k*(DEEP/2-s), z+UP-.38), .24, seed*7+k+1, mark=k < 0 and seed % 2 == 0)
    prop(m, V(x, -DEEP/2-.12, z+UP-.27), V(x, DEEP/2+.12, z+UP-.27), .27, seed*7+4)
    craft.member(m, V(x, -DEEP/2-.05, z-.14), V(x, DEEP/2+.05, z-.14), .24, .22, DARK, "beam1", col=CHAR, seed=seed)


def panel(m, a, b, z0, high, seed=0, broken=0., gap=True):
    """Woven hurdles between two props, in courses, with a finger of light between one and the next; some gone."""
    import shapely  # noqa: F401
    a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]
    L = np.hypot(*(b-a))
    u = (b-a)/L
    R = chance(("panel", seed))
    n = 3 if gap else 1
    for i in range(n):          # three hurdles with a finger's width of light between
        if R.random() < broken:
            continue
        s, e = L*i/n+.03, L*(i+1)/n-.03
        z1, z2 = z0+R.uniform(0, .05), z0+high-R.uniform(.03, .16)
        o = np.array([u[1], -u[0]])
        cover.withy(m, a+u*s, a+u*e, z1, z2, WATTLE, col=np.asarray(BURNER.tint)*R.uniform(.80, 1.), seed=abs(seed)*3+i)
        for x in (s+.02, (s+e)/2, e-.02):          # the stakes it is woven on, proud of it on both sides
            works.pole(m, V(*(a+u*x), z1-.03), V(*(a+u*x), z2+R.uniform(.02, .09)), .026, BLACK, sides=5, seed=i, col=.95, caps=(False, True))
        for t in (.34, .67):          # one course laid over the next, a rod bound along the lap
            for d in (.018, -.018):
                craft.rope(m, [V(*(a+u*s+o*d), z1+(z2-z1)*t), V(*(a+u*e+o*d), z1+(z2-z1)*t+R.uniform(-.02, .02))], .013, REED, 'bark', sides=4, col=.55, tail=False)
    m.solid((*(a+b)/2, z0+high/2), (L, .12, high), math.atan2(u[1], u[0]))


def gallery(levels=1, sides=("panel", "panel"), ends=(None, None), floor=True, roof=True, seed=0, doors=(None, None), last=True, inside=False):
    """A bay of gallery along x from 0 to BAY, levels high. sides: what closes the south and north sides of each level: panel, rail, plank or None (open). ends: the same for the ends.
    doors: a door's middle along the side, or None. roof: tarred reed over the top bay. last: with the timber set at its far end too."""
    m = Mesh()
    import house
    for k in range(levels):
        z = k*UP
        for i, x in enumerate((0., BAY) if last else (0.,)):
            frame(m, x, z, seed*3+i+k*5)
        for y in (-DEEP/2+.18, DEEP/2-.18):          # lagging poles overhead
            works.pole(m, V(-.1, y, z+UP-.10), V(BAY+.1, y, z+UP-.10), .07, DARK, seed=k, sides=6, col=CHAR*1.2, taper=1.)
        if floor:
            cover.boards(m, (0, -DEEP/2), (0, 1), (1, 0), DEEP, BAY, z, DARK, wide=.26, thick=.05, col=CHAR*1.35, seed=seed+k, over=.05)
            m.solid((BAY/2, 0, z-.08), (BAY, DEEP, .16))
        for s, what, d in zip((-1, 1), sides, doors):
            y = s*(DEEP/2-.10)
            a, b = ((.12, y), (BAY-.12, y)) if s < 0 else ((BAY-.12, y), (.12, y))
            if what == "rail":
                import frame as f
                f.rail(m, [(*a, z), (*b, z)], BURNER, seed=seed+k)
            elif what in ("panel", "plank"):
                runs = [(a, b)]
                if d is not None and k == 0:
                    runs = [(a, (d-.55 if s < 0 else d+.55, y)), ((d+.55 if s < 0 else d-.55, y), b)]
                    for x in (d-.60, d+.60):
                        prop(m, V(x, y, z), V(x, y, z+2.12), .12, seed+int(x*7))
                    prop(m, V(d-.75, y, z+2.14), V(d+.75, y, z+2.14), .15, seed+3)
                for p, q in runs:
                    if abs(p[0]-q[0]) > .15:
                        if what == "panel":
                            panel(m, p, q, z+.02, UP-.42, seed+k*3+s+1, gap=abs(p[0]-q[0]) > 1)
                        else:
                            house.planks(m, p, q, z+.02, UP-.42, BLACK, seed, col=.95)
                            m.solid(((p[0]+q[0])/2, y, z+UP/2), (abs(p[0]-q[0]), .1, UP-.3))
        for x, what in zip((.0, BAY), ends):
            if what:
                a, b = ((x, DEEP/2-.2), (x, -DEEP/2+.2)) if x == 0 else ((x, -DEEP/2+.2), (x, DEEP/2-.2))
                if what == "panel":
                    panel(m, a, b, z+.02, UP-.42, seed+9)
                elif what == "plank":
                    house.planks(m, a, b, z+.02, UP-.42, BLACK, seed, col=.95)
                    m.solid((x, 0, z+UP/2), (.1, DEEP-.4, UP-.3))
                elif what == "rail":
                    import frame as f
                    f.rail(m, [(*a, z), (*b, z)], BURNER, seed=seed+k)
    z = levels*UP
    if roof:          # a low lean-to of tarred reed, higher to the north
        for x in (0., BAY):
            prop(m, V(x, -DEEP/2-.45, z+.02), V(x, DEEP/2+.35, z+.62), .16, seed+int(x))
            prop(m, V(x, DEEP/2-.1, z-.2), V(x, DEEP/2-.1, z+.5), .16, seed+5)
        S = lambda u, t: V(-.06+(BAY+.12)*u, -DEEP/2-.62+(DEEP+1.1)*t, z+.08+.62*t)
        cover.thatch(m, S, REED, course=.95, sheaf=.8, thick=.12, col=np.asarray(BURNER.tint)*.72, seed=seed)
        m.hull([S(u, t)+Z*d for u in (0, 1) for t in (0, 1) for d in (-.02, .12)])
    else:
        cover.boards(m, (0, -DEEP/2), (0, 1), (1, 0), DEEP, BAY, z, DARK, wide=.26, thick=.05, col=CHAR*1.35, seed=seed+8, over=.05)
        m.solid((BAY/2, 0, z-.08), (BAY, DEEP, .16))
    return m


def casing(high=5.2, r=1.5, who=BURNER, seed=0, doors=((0, -math.pi/2),), inside=False, hood=True):
    """A shaft of scorched planks round a post with a stair wound inside it. doors: (height, bearing) of each way in, 1.1 wide. hood: a cone of shingle at the top."""
    import frame as f
    m = Mesh()
    n = 12
    A = [2*math.pi*i/n+math.pi/n for i in range(n)]
    for i in range(n):
        a, b = A[i-1], A[i]
        mid = (a+b)/2 if i else A[0]-math.pi/n
        p, q = (V(r*math.cos(t), r*math.sin(t), 0) for t in ((mid-math.pi/n), (mid+math.pi/n)))
        spans, at = [], -.2
        for h, bearing in sorted(doors):
            if abs((mid-bearing+math.pi) % (2*math.pi)-math.pi) < math.pi/n*1.15:
                if h-at > .05:
                    spans.append((at, h))
                at = h+2.15
        spans.append((at, high))
        import house
        for lo, hi in spans:
            house.planks(m, p, q, lo, hi-lo, BLACK, seed+i, col=1., wide=.26)
            m.solid((*(p+q)[:2]/2, (lo+hi)/2), (np.linalg.norm(q-p), .10, hi-lo), math.atan2(*(q-p)[1::-1]))
        for z in np.arange(.5, high, 1.3):
            if any(lo < z < hi for lo, hi in spans):
                k = 1.03
                craft.member(m, p*(k, k, 1)+Z*z, q*(k, k, 1)+Z*z, .05, .09, IRON, "strap", up=(0, 0, 1), arris=0, ends=(False, False))
    craft.turned(m, (0, 0, -.4), Z, [(0, .20), (high+.4, .17)], DARK, "beam0", sides=10, col=CHAR*1.4)
    m.add(f.spiral(.18, high, r-.34, who, turn=high/2.9, seed=seed, start=doors[0][1]+.4, prop=False))
    if hood:
        S = lambda u, t: V(math.cos(2*math.pi*u)*(r+.45)*(1-t)+.001, math.sin(2*math.pi*u)*(r+.45)*(1-t), high-.15+1.5*t+.35*t*t)
        cover.shingles(m, S, DARK, course=.42, wide=.34, col=CHAR*1.8, out=lambda u, t: V(math.cos(2*math.pi*u), math.sin(2*math.pi*u), 1.))
    return m


def firebasket(drop=2.2, r=.42, seed=0):
    """An iron basket of fire on a chain; z = 0 is what it hangs from."""
    m = Mesh()
    craft.chain(m, [(0, 0, 0), (0, 0, -drop+.55)], IRON, "bar", .12, .016)
    for i in range(8):
        a = i*math.pi/4
        d = V(math.cos(a), math.sin(a), 0)
        craft.member(m, d*r-Z*(drop-.05), d*r*.55-Z*(drop+.36), .035, .012, IRON, "strap", arris=0, up=d)
        if i % 2 == 0:
            craft.rope(m, [d*r-Z*(drop-.05), Z*(-drop+.55)], .010, IRON, "bar", sides=4, tail=False)
    for z, k in ((-.05, 1.), (.16, .80), (.36, .55)):
        craft.rope(m, [V(r*k*math.cos(a), r*k*math.sin(a), -drop-z) for a in np.linspace(0, 2*math.pi, 13)], .016, IRON, "bar", sides=5, tail=False)
    craft.turned(m, (0, 0, -drop-.34), Z, [(0, r*.5), (.10, r*.68)], DARK, "end", sides=10, col=.5)
    m.fires = [dict(kind="brazier", at=[0, 0, -drop-.18], width=r*1.3, light=True, fixture="the fire basket")]
    return m


def firebox(w=1.5, d=1.0, seed=0):
    """The watch's fire: a clay bed in a kerb of charred timber, on boards that must not catch."""
    from stock import CLAY
    import riverside
    m = Mesh()
    for k in range(2):
        for s in (-1, 1):
            craft.member(m, V(-w/2-.08, s*d/2, .10+.17*k), V(w/2+.08, s*d/2, .10+.17*k), .15, .16, BLACK, "beam0", seed=k+s)
            craft.member(m, V(s*w/2, -d/2-.08, .11+.17*k), V(s*w/2, d/2+.08, .11+.17*k), .15, .16, BLACK, "beam1", seed=k+s+4)
    m.box("SrClay", (0, 0, .10), (w-.1, d-.1, .18), col=(.4, .36, .34))
    riverside.coals(m, w*.8, d*.8, .20, seed, 20, 4)
    m.solid((0, 0, .17), (w+.1, d+.1, .34))
    m.fires = [dict(kind="cook", at=[0, 0, .26], width=d*.7, light=True, fixture="the watch's fire", light_at=[0, 0, 1.0])]
    return m


def headframe(high=6.0, w=2.6, seed=0):
    """Four raking legs over a shaft with a wheel at the head, for the basket or a hoist."""
    m = Mesh()
    top = [V(x, y, high) for x in (-.5, .5) for y in (-.35, .35)]
    for i, t in enumerate(top):
        prop(m, V(np.sign(t[0])*w/2, np.sign(t[1])*w/2, -.2), t, .26, seed+i, mark=i == 0)
    for z in (.36, .70):
        k = 1-z
        q = [V(sx*(.5+(w/2-.5)*k), sy*(.35+(w/2-.35)*k), high*z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for a, b in zip(q, q[1:]+q[:1]):
            prop(m, a-unit(b-a)*.15, b+unit(b-a)*.15, .16, seed+int(z*9))
    for s in (-1, 1):
        prop(m, V(-.7, s*.35, high), V(.7, s*.35, high), .24, seed+s+5)
    prop(m, V(0, -.6, high+.16), V(0, .6, high+.16), .20, seed+9)
    from lite import hoist  # noqa: F401
    c = V(0, 0, high+.62)          # the wheel: two iron-shod rims, spokes and a nave, and the chain that runs over it down to the basket
    for y in (-.09, .09):
        craft.rope(m, [c+V(.56*math.cos(a), y, .56*math.sin(a)) for a in np.linspace(0, 2*math.pi, 17)], .045, DARK, "beam0", sides=5, tail=False, col=.8)
    craft.turned(m, c-V(0, .08, 0), V(0, 1, 0), [(0, .49), (.16, .49)], DARK, "beam1", sides=16, col=.6, cap=False)
    craft.turned(m, c-V(0, .14, 0), V(0, 1, 0), [(0, .10), (.03, .13), (.25, .13), (.28, .10)], DARK, "beam0", sides=10, col=.75)
    for k in range(6):
        a = k*math.pi/3
        for y in (-.09, .09):
            craft.member(m, c+V(.10*math.cos(a), y, .10*math.sin(a)), c+V(.54*math.cos(a), y, .54*math.sin(a)), .07, .045, DARK, "beam1", arris=0, col=.75, up=(0, 1, 0))
    craft.chain(m, [c+V(.54*math.cos(a), 0, .54*math.sin(a)) for a in np.linspace(math.pi, 0, 9)]+[c+V(.54, 0, -.5), V(.30, 0, high-.25)], IRON, "bar", .12, .016, col=.8)
    craft.pin(m, V(0, -.3, high+.62), V(0, .3, high+.62), .04, IRON, "bar")
    for s in (-1, 1):
        prop(m, V(-.3, s*.24, high+.1), V(0, s*.24, high+.68), .12, 3)
        prop(m, V(.3, s*.24, high+.1), V(0, s*.24, high+.68), .12, 4)
    for t in top:
        m.hull([V(np.sign(t[0])*w/2+x, np.sign(t[1])*w/2+y, -.2) for x in (-.14, .14) for y in (-.14, .14)]+[t+V(x, y, 0) for x in (-.14, .14) for y in (-.14, .14)])
    return m


def embers(w=2.4, d=1.6, high=.7, seed=0):
    """A bank of peat that has burned for two hundred years: a crusted heap with cracks of fire. Its glow is a light's row and its flames a fire's."""
    from stock import CLAY
    m = Mesh()
    g = np.random.default_rng(seed)
    n, k = 13, 9
    X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, k))
    H = high*np.clip(1-(X**2+Y**2)**.9, 0, 1)**.7*(1+.28*np.sin(3*X+seed)*np.cos(4*Y))+g.uniform(-.05, .05, X.shape)*(X**2+Y**2 < .9)
    H = np.where(X**2+Y**2 >= .98, -.10, np.nan_to_num(H))
    P = np.stack([X*w/2, Y*d/2, H], -1)
    c = np.where(H > high*.45, .16, .28)[..., None]*np.array([1., .72, .55])
    m.grid(CLAY, P, np.stack([X*w/8, Y*d/8], -1), c, True)
    for i in range(9):
        a = g.uniform(0, 6.28)
        q = g.uniform(.15, .55)
        p = V(math.cos(a)*w/2*q, math.sin(a)*d/2*q, 0)
        h = high*(1-q**1.8)**.7
        e = p+V(*g.uniform(-.35, .35, 2), 0)
        craft.rope(m, [p+Z*(h+.02), (p+e)/2+Z*(h+.03), e+Z*(h-.02)], .035, craft.Stock("SrGlass", dict(all=(.20, .235)), 1., "glass"), "all", sides=3, tail=False, col=np.array([1., .40, .14]))
    m.solid((0, 0, high*.35), (w*.8, d*.8, high*.7))
    m.fires = [dict(kind="coals", at=[0, 0, high*.95], width=min(w, d)*.6, light=True, fixture="the burning peat")]
    return m
