"""The Mine-Burners' set: galleries framed in props charred in the rising, reed between them, one over another; the casing with a stair in it; stakes and a basket of fire.

A bay is 2.4 along x and 3.0 deep (y), its floor at z = 0 and the next one's at 2.6. Bays go end to end, turn on a square bay, and stand two or three high. The Empire's numbers are still cut in the props."""
import stock
import handworn
from handworn import RUSTY, hewn, rebrick
from stock import *  # noqa: F403
from stock import BURNER, DARK, IRON, REED, SEAR, WATTLE, WOOD, Mesh, V, Z, chance, cover, craft, math, np, unit, works

UP, BAY, DEEP = 2.6, 2.4, 3.0
CHAR = .62
BLACK = stock.CHAR          # what stood in the fire: split and cracked, at a tint near 1


def prop(m, a, b, w=.24, seed=0, mark=False):
    """A mine prop: squared, charred, its foot and its head let into a sole and a cap."""
    R = chance(("prop", seed))
    craft.member(m, a, b, w*R.uniform(.92, 1.08), w*R.uniform(.92, 1.08), BLACK if seed % 3 == 0 else SEAR, f"beam{seed % 2}", arris=.022, col=R.uniform(.72, 1.), seed=seed, up=(1, 0, 0) if abs(unit(np.subtract(b, a))[0]) < .8 else (0, 0, 1))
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
        cover.withy(m, a+u*s, a+u*e, z1, z2, WATTLE, col=np.asarray(BURNER.tint)*R.uniform(.80, 1.), seed=abs(seed)*3+i, true=True)
        for x in (s+.02, (s+e)/2, e-.02):          # the stakes it is woven on, proud of it on both sides
            works.pole(m, V(*(a+u*x), z1-.03), V(*(a+u*x), z2+R.uniform(.02, .09)), .026, BLACK, sides=5, seed=i, col=.95, caps=(False, True))
        for t in (.34, .67):          # one course laid over the next, a rod bound along the lap
            for d in (.018, -.018):
                craft.rope(m, [V(*(a+u*s+o*d), z1+(z2-z1)*t), V(*(a+u*e+o*d), z1+(z2-z1)*t+R.uniform(-.02, .02))], .013, REED, 'bark', sides=4, col=.55, tail=False)
    m.solid((*(a+b)/2, z0+high/2), (L, .12, high), math.atan2(u[1], u[0]))


def gallery(levels=1, sides=("panel", "panel"), ends=(None, None), floor=True, roof=True, seed=0, doors=(None, None), last=True, inside=False, gates=()):
    """A bay of gallery along x from 0 to BAY, levels high. sides: what closes the south and north sides of each level: panel, rail, plank or None (open). ends: the same for the ends.
    doors: a door's middle along the side, or None. roof: tarred reed over the top bay. last: with the timber set at its far end too.
    gates: (level, middle) of each gap left in the south rail for a ladder. roof="eave": only the south edge of the thatch, where a floor above covers the rest and a ladder goes up through it."""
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
                f.rail(m, [(*a, z), (*b, z)], BURNER, seed=seed+k, gaps=[(c-.12-.40, c-.12+.40) for q, c in gates if q == k] if s < 0 else ())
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
                            house.planks(m, p, q, z+.02, UP-.42, SEAR, seed, col=.85)
                            m.solid(((p[0]+q[0])/2, y, z+UP/2), (abs(p[0]-q[0]), .1, UP-.3))
        for x, what in zip((.0, BAY), ends):
            if what:
                a, b = ((x, DEEP/2-.2), (x, -DEEP/2+.2)) if x == 0 else ((x, -DEEP/2+.2), (x, DEEP/2-.2))
                if what == "panel":
                    panel(m, a, b, z+.02, UP-.42, seed+9)
                elif what == "plank":
                    house.planks(m, a, b, z+.02, UP-.42, SEAR, seed, col=.85)
                    m.solid((x, 0, z+UP/2), (.1, DEEP-.4, UP-.3))
                elif what == "rail":
                    import frame as f
                    f.rail(m, [(*a, z), (*b, z)], BURNER, seed=seed+k)
    z = levels*UP
    if roof:          # a low lean-to of tarred reed, higher to the north
        for x in (0., BAY):
            prop(m, V(x, -DEEP/2-.45, z+.02), V(x, DEEP/2+.35, z+.62), .16, seed+int(x))
            prop(m, V(x, DEEP/2-.1, z-.2), V(x, DEEP/2-.1, z+.5), .16, seed+5)
        far = .17 if roof == "eave" else 1.
        S = lambda u, t: V(-.06+(BAY+.12)*u, -DEEP/2-.62+(DEEP+1.1)*t*far, z+.08+.62*t*far)
        cover.thatch(m, S, REED, course=.95, sheaf=.8, thick=.12, col=np.asarray(BURNER.tint)*.72, seed=seed)
        m.hull([S(u, t)+Z*d for u in (0, 1) for t in (0, 1) for d in (-.02, .12)])
    else:
        cover.boards(m, (0, -DEEP/2), (0, 1), (1, 0), DEEP, BAY, z, DARK, wide=.26, thick=.05, col=CHAR*1.35, seed=seed+8, over=.05)
        m.solid((BAY/2, 0, z-.08), (BAY, DEEP, .16))
    return m


def pile(m, a, b, r, seed=0):
    """A landing's pile, dressed with an axe on every side, split by the sun and dark at its foot."""
    hewn(m, a, b, r*1.06, WOOD, sides=9, seed=seed, taper=.94, steps=7, bow=.012, rough=.10, col=np.array([.46, .33, .25]), strips=3)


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
        for lo, hi in spans:
            R = chance(("stave", seed, i, lo))          # staves as deep as a hand is wide, each proud of the next or behind it, a dark joint between
            w, o = np.linalg.norm(q-p)/4, unit((p+q)*(1, 1, 0))
            for k in range(4):
                c = p+(q-p)*(k+.5)/4+o*R.uniform(-.022, .016)
                craft.member(m, c+Z*(lo-R.uniform(0, .04)), c+Z*(hi+R.uniform(-.02, .04)), w-R.uniform(.010, .022), .07, SEAR if R.random() < .10 else WOOD, R.choice(works.BOARDS), up=o, arris=.014, ends=(False, lo+hi > 0), col=np.array([.60, .47, .38])*R.choice((.48, .62, .78, .98)), seed=i*4+k)
            m.solid((*(p+q)[:2]/2, (lo+hi)/2), (np.linalg.norm(q-p), .10, hi-lo), math.atan2(*(q-p)[1::-1]))
        for z in np.arange(.5, high, 1.3):
            if any(lo < z < hi for lo, hi in spans):
                k = 1.03
                craft.member(m, p*(k, k, 1)+Z*z, q*(k, k, 1)+Z*z, .05, .13, RUSTY, "strap", up=(0, 0, 1), arris=.008, ends=(False, False), col=(.74, .68, .64))
                e = (p+q)/2*(k+.018, k+.018, 1)+Z*z
                craft.turned(m, e, e*(1, 1, 0), [(0, .020), (.012, .012)], IRON, "bar", sides=5, col=.55)
    craft.turned(m, (0, 0, -.4), Z, [(0, .20), (high+.4, .17)], DARK, "beam0", sides=10, col=CHAR*1.4)
    m.add(f.spiral(.18, high, r-.34, who, turn=high/2.9, seed=seed, start=doors[0][1]+.4, prop=False))
    if hood:
        S = lambda u, t: V(math.cos(2*math.pi*u)*(r+.45)*(1-t)+.001, math.sin(2*math.pi*u)*(r+.45)*(1-t), high-.15+1.5*t+.35*t*t)
        cover.shingles(m, S, WOOD, course=.40, wide=.27, thick=.048, col=np.array([.62, .50, .42]), seed=seed, out=lambda u, t: V(math.cos(2*math.pi*u), math.sin(2*math.pi*u), 1.))
    return m


def firebasket(drop=2.2, r=.42, seed=0):
    """An iron basket of fire on a chain; z = 0 is what it hangs from."""
    m = Mesh()
    craft.chain(m, [(0, 0, 0), (0, 0, -drop+.55)], RUSTY, "bar", .20, .034, col=(1., .84, .72))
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


def pales(line, high=1.8, seed=0, every=.34, lean=.14, rails=(.45, 1.15)):
    """A hedge of poles burnt hard and pointed, along points on the ground (x, y, z), its heads leaning out to the left of the line: each split and cracked by the fire, its point hewn in three cuts that
    show the wood, tied to two rails in the round; now and then one props the rest. About 90 triangles a pale and 32 a tie."""
    m = Mesh()
    P = [V(*p) if len(p) == 3 else V(*p, 0) for p in line]
    g = np.random.default_rng([21, abs(int(seed))])
    d = np.r_[0, np.cumsum([np.linalg.norm(b-a) for a, b in zip(P, P[1:])])]
    at = lambda s: V(*[np.interp(s, d, [p[k] for p in P]) for k in range(3)])
    way = lambda s: unit(at(min(s+.2, d[-1]))-at(max(s-.2, 0)))
    S = []
    s = .1
    while s < d[-1]:
        S.append(s)
        s += every*g.uniform(.8, 1.25)

    def pale(a, b, r, k):
        hot = g.random()
        handworn.hewn(m, a, b, r, BLACK if hot < .3 else SEAR, sides=7, seed=k*13+seed*101, taper=.88, steps=2, tip=g.uniform(.20, .34), bow=g.uniform(0, .012), col=g.uniform(.72, 1.05), strips=int(hot > .55),
                      pale=np.array([.80, .61, .45])*g.uniform(.75, 1.1), foot=False)
    at_z = {}
    for k, s in enumerate(S):
        p, u = at(s), way(s)
        o = V(-u[1], u[0], 0)
        h = high*g.uniform(.78, 1.18)
        tip = p+Z*h+o*h*lean*g.uniform(.5, 1.4)+u*g.uniform(-.08, .08)
        r = g.choice([.056, .070, .086], p=(.35, .40, .25))*g.uniform(.94, 1.08)
        pale(p-Z*.4, p+(tip-p)*.84, r, k)
        at_z[k] = (p, (tip-p)/h, r, u, o)
        if k % 4 == 1:
            pale(p-o*.35-Z*.25, p+o*.62+Z*.80+u*g.uniform(-.2, .2), .042, k+77)
    for i, z in enumerate(rails):
        off = lambda k: at_z[k][0]+at_z[k][1]*z-at_z[k][4]*(at_z[k][2]+.030)
        for a in range(0, len(S)-1, 3):          # rails in lengths, lapped at a pale
            b = min(a+3, len(S)-1)
            handworn.hewn(m, off(a)-at_z[a][3]*.12, off(b)+at_z[b][3]*.12+Z*g.uniform(-.03, .03), .032, SEAR, sides=6, seed=a+i*7+seed*31, col=.9, taper=.88, bow=.006, foot=True)
        for k in range(len(S)):
            p, w, r, u, o = at_z[k]
            handworn.lashed(m, p+w*z, w, u if np.cross(u, w) @ -o > 0 else -u, r, .030, 2 if (k+i) % 2 else 3, .0095, col=.72, seed=k+i*50, both=(k+i) % 3 != 1)
    n = max(1, round(d[-1]/1.7))
    for a, b in zip(np.linspace(0, d[-1], n+1), np.linspace(0, d[-1], n+1)[1:]):
        u = unit(at(b)-at(a))
        m.solid((at(a)+at(b))/2+Z*high/2, (np.linalg.norm(at(b)-at(a)), .3, high), math.atan2(u[1], u[0]))
    return m


def chimney(high=5.6, w=.95, seed=0):
    """A stack of the mine's own brick on z = 0, stepped in at the shoulder, two courses standing out under its head, iron straps, soot down its sides, a clay pot on it."""
    m = Mesh()
    B = "SrBrick"
    h1 = high*.42
    for z0, z1, k, c in ((-.6, h1, 1., .62), (h1, h1+.12, 1.07, .72), (h1+.12, high-.42, .74, .60), (high-.42, high-.33, .82, .55), (high-.33, high-.20, .92, .60), (high-.20, high-.02, .80, .42)):
        m.box(B, (0, 0, z0), (w*k, w*k, z1-z0), col=np.array([1., .96, .92])*c*1.8)
    for z in (h1*.55, h1+(high-h1)*.45):
        q = w*(1. if z < h1 else .74)
        craft.hoop(m, (0, 0, z), Z, q, q, .07, IRON, "strap", col=.8)
    craft.turned(m, (0, 0, high-.04), Z, [(0, .24), (.26, .19), (.30, .22), (.34, .21), (.33, .15), (.12, .14)], craft.Stock("SrClay", dict(all=(.05, .30)), 4., "stone"), "all", sides=12, col=(.42, .30, .25), cap=False)
    g = np.random.default_rng([4, abs(int(seed))])
    for i in range(9):          # bricks that stand a finger proud, and gaps where one has gone
        a, z = int(g.integers(4))*math.pi/2, g.uniform(.3, high-.6)
        q = w*(1. if z < h1-.1 else .74)
        c, s = math.cos(a), math.sin(a)
        t = g.uniform(-.36, .36)*q
        m.box(B, (c*q/2-s*t, s*q/2+c*t, z-.04), (.05 if abs(c) > .5 else .22, .22 if abs(c) > .5 else .05, .075), col=np.array([1., .92, .86])*g.uniform(.45, .85))
    m.solid((0, 0, high/2), (w, w, high))
    return rebrick(m)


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
    for s in (-1, 1):          # every joint of the legs seized with rope, and bolted through an iron plate
        for q in (-1, 1):
            foot, head = V(q*w/2, s*w/2, -.2), V(q*.5, s*.35, high)
            f = unit(head-foot)
            for z in (.36, .70):
                p = foot+(head-foot)*((high*z+.2)/(high+.2))
                for k in (-1, 1):          # round the leg over and under the rails, and round each rail beside it: every turn lies on its wood
                    craft.wrap(m, p+f*k*.145, f, .285, .285, 3, REED, .022, up=(0, 1, 0), col=.85, seed=int(z*9)+q+k)
                for e in (V(-q, 0, 0), V(0, -s, 0)):
                    craft.wrap(m, p+e*.21, e, .180, .180, 3, REED, .020, col=.85, seed=int(z*9)+q)
            for e in (V(0, s, 0),):
                p = foot+(head-foot)*.955+e*.135
                craft.member(m, p-f*.24, p+f*.24, .17, .014, IRON, "plate", up=e, arris=0, col=.85)
                for t in (-.15, 0, .15):
                    craft.turned(m, p+f*t+e*.006, e, [(0, .030), (.020, .028), (.028, .012)], IRON, "bar", sides=6, col=1.1)
    c = V(0, 0, high+.62)          # the wheel: two iron-shod rims, spokes and a nave, and the chain that runs over it down to the basket
    for y in (-.09, .09):
        craft.rope(m, [c+V(.56*math.cos(a), y, .56*math.sin(a)) for a in np.linspace(0, 2*math.pi, 17)], .045, DARK, "beam0", sides=5, tail=False, col=.8)
    craft.turned(m, c-V(0, .08, 0), V(0, 1, 0), [(0, .49), (.16, .49)], DARK, "beam1", sides=16, col=.6, cap=False)
    craft.turned(m, c-V(0, .14, 0), V(0, 1, 0), [(0, .10), (.03, .13), (.25, .13), (.28, .10)], DARK, "beam0", sides=10, col=.75)
    for k in range(6):
        a = k*math.pi/3
        for y in (-.09, .09):
            craft.member(m, c+V(.10*math.cos(a), y, .10*math.sin(a)), c+V(.54*math.cos(a), y, .54*math.sin(a)), .07, .045, DARK, "beam1", arris=0, col=.75, up=(0, 1, 0))
    craft.chain(m, [c+V(.54*math.cos(a), 0, .54*math.sin(a)) for a in np.linspace(math.pi, 0, 9)]+[c+V(.54, 0, -.5), V(.54, 0, high-.16)], RUSTY, "bar", .20, .034, col=(1., .84, .72))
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
    from stock import COAL
    from lite import hearth
    n, k = 25, 17
    U, T = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, k))
    X, Y = U*np.sqrt(1-T*T/2), T*np.sqrt(1-U*U/2)          # a square let down on a round: no corner, no point
    q2 = np.clip(X**2+Y**2, 0, 1)
    H = high*(1-q2**.9)**.75*(1+.22*np.sin(3*X+seed)*np.cos(4*Y))+.030*np.sin(9*X+seed)*np.sin(8*Y+2)+g.uniform(-.022, .022, X.shape)
    H = np.where(q2 > .97, -.10, H)
    P = np.stack([X*w/2, Y*d/2, H], -1)
    hot = .62*np.clip(1.05-1.25*q2**.8+.45*np.sin(5*X+seed)*np.sin(4*Y)+.3*np.sin(11*X+2*Y)*np.sin(9*Y+seed), 0, 1)          # alive at its heart, a grey crust at its skirt
    c = np.where(hot > .14, hot, .14)[..., None]*np.array([1., .92, .86])
    v = .05+.90*np.abs((Y*d/2/COAL.metres/1.15/COAL.tall("coals")+.2) % 2-1)
    m.grid(COAL.mat, P, np.stack([X*w/2/1.6+.1*Y, np.asarray(COAL.v("coals", v))], -1), c, True)
    for i in range(70):          # pieces of it that have rolled and gone out, bedded in the crust
        a, q = g.uniform(0, 6.283), g.uniform(.1, 1.05)
        r = g.uniform(.035, .10)
        hearth.lump(m, V(math.cos(a)*w/2*q, math.sin(a)*d/2*q, high*max(0., 1-q**1.8)**.75+r*.2), (r*1.5, r, r*.8), BLACK, "beam0", g, np.array([.7, .66, .64])*g.uniform(.5, 1.5))
    for i in range(34):          # sods broken off it, dead or alive
        a, q = g.uniform(0, 6.283), g.uniform(.45, 1.12)
        z = high*max(0., 1-q**1.8)**.75
        r = g.uniform(.05, .13)
        hearth.lump(m, V(math.cos(a)*w/2*q, math.sin(a)*d/2*q, z), (r*1.3, r, r*.8), COAL, "cold" if g.random() < .7 else "coals", g, np.array([1., .9, .82])*g.uniform(.5, 1.))
    m.solid((0, 0, high*.35), (w*.8, d*.8, high*.7))
    m.fires = [dict(kind="coals", at=[0, 0, high*.95], width=min(w, d)*.6, light=True, fixture="the burning peat")]
    return m


def marker(high=2.3, r=.15, seed=0):
    """A burner's grave-post: a charred trunk cut by hand into the bands a mine prop is not, collars and waists, a belt of diamonds, a belt of teeth, the family's rings, and a head like a closed flame. The cuts go
    through the char, so every one of them shows brown."""
    m = Mesh()
    g = np.random.default_rng([63, abs(int(seed))])
    n, lit = 8, np.array([1.20, .92, .66])

    def drum(z0, z1, r0, r1, st, c, k=0):          # eight flats between two heights
        A = (np.arange(n+1)+.5*k)*math.tau/n
        G = np.array([[V(q*math.cos(a), q*math.sin(a), z) for a in A] for z, q in ((z0, r0), (z1, r1))])
        L = math.hypot(z1-z0, r1-r0)
        for j in range(n):
            v = g.uniform(.05, .55)
            u = g.random()
            m.grid(st.mat, G[:, j:j+2], np.array([[(u+o*L/st.metres, float(st.v("beam0", v+.35*i))) for i in (0, 1)] for o in (0, 1)]), np.broadcast_to(np.asarray(c, float)*g.uniform(.8, 1.1), (2, 2, 3)), False, flip=True)
    drum(-.5, .42, r*1.08, r, BLACK, .95)
    z, k = .42, int(seed)
    while z < high-.62:
        drum(z, z+.03, r, r*.74, WOOD, lit*.55)
        drum(z+.03, z+.07, r*.74, r*.74, WOOD, lit*.45)
        drum(z+.07, z+.10, r*.74, r*.98, WOOD, lit*.75)
        h = (.30, .26, .20)[k % 3]
        a0, b0 = z+.10, z+.10+h
        drum(a0, b0, r*.98, r*.96, SEAR, .9)
        for j in range(n):
            a = (j+.5)*math.tau/n
            d, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
            o = d*r*.915+Z*(a0+h/2)
            if k % 3 == 0:          # a diamond standing out of each flat
                w = r*.30
                top = o+d*.030
                E = [o+Z*h*.42, o+t*w, o-Z*h*.42, o-t*w]
                for i in range(4):
                    T = [E[i], top, E[(i+1) % 4]]
                    T = T if np.cross(T[1]-T[0], T[2]-T[0]) @ d > 0 else T[::-1]
                    m.tris(WOOD.mat, T, [(.1, float(WOOD.v("beam0", q))) for q in (.3, .4, .5)], lit*g.uniform(.45, .95))
            elif k % 3 == 1:          # a tooth hanging from the collar
                top = o+Z*h*.46+d*.034
                E = [o+Z*h*.48-t*r*.34, o+Z*h*.48+t*r*.34, o-Z*h*.40+d*.004]
                for i in range(3):
                    T = [E[i], top, E[(i+1) % 3]]
                    T = T if np.cross(T[1]-T[0], T[2]-T[0]) @ (d+Z*.1) > 0 else T[::-1]
                    m.tris(WOOD.mat, T, [(.1, float(WOOD.v("beam0", q))) for q in (.3, .4, .5)], lit*g.uniform(.45, .95))
            else:          # two strokes a flat, cut slantwise
                for e in (-.25, .25):
                    craft.member(m, o+d*.004+Z*h*e-t*r*.26-Z*.03, o+d*.004+Z*h*e+t*r*.26+Z*.03, .020, .016, WOOD, "beam0", arris=0, up=d, col=lit*.8, ends=(False, False))
        z, k = b0, k+1
    for h0, h1, q0, q1, st, c in ((0, .04, 1., .70, WOOD, lit*.6), (.04, .10, .70, .66, WOOD, lit*.45), (.10, .18, .66, 1.12, SEAR, .9), (.18, .34, 1.12, .92, SEAR, .85), (.34, .54, .92, .40, BLACK, .9), (.54, .66, .40, .02, BLACK, .8)):
        drum(z+h0, z+h1, r*q0, r*q1, st, c)
    for s in (-1, 1):          # two eyes cut in the head
        craft.turned(m, V(r*.82, s*r*.42, z+.26), V(1, s*.5, 0), [(0, .032), (.022, .026), (.008, .012)], WOOD, "beam0", sides=7, col=lit*.9)
    m.hull([V(x, y, q) for x in (-r, r) for y in (-r, r) for q in (-.3, high)])
    return m
