"""The works in the river: weirs, fish-mazes, pens, traps, racks and nets, and the pool under a house. z = 0 is the water unless a line says otherwise."""
from stock import *  # noqa: F403
from stock import BEAST, COPPER, REED, RIVER, Mesh, V, Z, beasts, chance, cover, craft, math, np, unit, wares, works


def _wetline(m, l, b, d, skin, deep, seed=0):
    """What the water leaves on a hull: a black, slimed strake that ends in an uneven line a hand above it, weed on it below. z = 0 is the hull's own water, `deep` over it the real one."""
    lap = skin == "lapped"
    g = np.random.default_rng([5, abs(int(seed))])
    S = np.sin(np.linspace(-1, 1, 19)*1.25)/math.sin(1.25)*.985
    e = 1.35 if lap else 1.6
    wide = b/2*(1-np.abs(S)**(2.4 if lap else 2.6))**(.75 if lap else .7)
    top = d*(.60+.52*S*S) if lap else d*(.55+.45*S*S*np.where(S > 0, 1.1, .9))
    low = -.12+.42*d*np.abs(S)**3.2 if lap else -.38*d*(1-np.abs(S)**3)
    flat = .16 if lap else .06
    for q in (-1, 1):
        rag = g.uniform(-.012, .016, len(S))
        rows = []
        for h, k in ((-.06, 0), (.0, 0), (.055, .5), (.095, 1)):
            z = np.maximum(deep+h+k*rag, low+.01)
            t = np.clip((z-low)/(top-low), 0, 1)**(1/e)
            y = wide*(flat+(1-flat)*t**(.62 if lap else .55))+(.034 if lap else .006)*np.minimum(1, wide/.2)*(1 if k < 1 else .8)
            rows.append(np.stack([S*(l/2-.16*(1-t)*np.abs(S)), q*np.maximum(y, .006), z], -1))
        G = np.array(rows)
        uv = np.stack([G[..., 0]/4.+.2*q, np.broadcast_to(np.array([.02, .045, .07, .09])[:, None], G.shape[:2])], -1)
        c = np.array([[.09, .13, .07], [.12, .17, .08], [.24, .29, .14], [.36, .36, .26]])[:, None]*np.ones((4, len(S), 1))
        m.grid("SrWhite", G, uv, c*g.uniform(.8, 1.15, (1, len(S), 1)), True, flip=bool(np.cross(G[1, 9]-G[1, 8], G[2, 8]-G[1, 8])[1]*q < 0))


def boat(l, b, d, wood, skin="smooth", seats=2, deep=0., **k):
    """The shared boat with bottom boards in it, so that no water shows inside her: z = 0 is the water.
    deep: how far she is let down into it, laden; her boards are raised by as much, out to her sides."""
    from shapely.geometry import Polygon
    m = works.boat(l, b, d, wood, skin, REED, seats=seats, **k)
    _wetline(m, l, b, d, skin, deep, k.get("seed", 0))
    if deep:
        lap = skin == "lapped"          # her own lines, as works.boat draws them
        z = deep+.085
        S = np.linspace(-.93, .93, 15)
        wide = b/2*(1-np.abs(S)**(2.4 if lap else 2.6))**(.75 if lap else .7)
        top = d*(.60+.52*S*S) if lap else d*(.55+.45*S*S*np.where(S > 0, 1.1, .9))
        low = -.12+.42*d*np.abs(S)**3.2 if lap else -.38*d*(1-np.abs(S)**3)
        t = np.clip((z-low)/(top-low), 0, 1)**(1/(1.35 if lap else 1.6))
        flat = .16 if lap else .06
        y = np.maximum(wide*(flat+(1-flat)*t**(.62 if lap else .55))-.016, .01)
        x = S*l/2
        p = np.array([*zip(x, y), *zip(x[::-1], -y[::-1])])
        m.poly(wood.mat, np.column_stack([p, np.full(len(p), z-.028)]), None, .20)
        cover.boards_over(m, Polygon(p).buffer(0), (1, 0), z, wood, .19, .022, .78, (0, .0), seed=5, under=False)
        out = Mesh()
        out.add(m, (0, 0, -deep))
        return out
    n = 4
    for i in range(n):
        y = (i+.5)/n*2-1
        L = l*(.40-.10*y*y)
        craft.member(m, V(-L*1.02, y*b*.30, .075), V(L*.92, y*b*.30, .075), b*.60/n-.012, .025, wood, works.BOARDS[i % 4], up=(0, 0, 1), arris=0, col=.72, seed=i)
    for x in (-l*.24, l*.02, l*.26):
        craft.member(m, V(x, -b*.36, .10), V(x, b*.36, .10), .05, .03, wood, "beam1", arris=0, col=.62)
    return m


def withies(m, a, b, z0, z1, o, col=1., seed=0, step=.105, r=.021, swing=.075, posts=2, both=False, wet=.25, sides=3):
    """Round withies woven in front of a fence from a to b, each in front of one post and behind the next, so that the wall stands out and in as wattle does: 24 triangles each a metre and a half.
    o: the way the side that is seen looks. posts: how many posts' spans there are. wet: up to what height they are black from the water."""
    g = np.random.default_rng([13, abs(int(seed))])
    a, b, o = np.asarray(a, float)[:2], np.asarray(b, float)[:2], np.asarray(o, float)[:2]
    k = 2*max(1, posts)
    z, i = z0, 0
    while z < z1:
        thick = r*g.uniform(.78, 1.2)
        for sd in ((1, -1) if both else (1,)):
            P = [V(*(a+(b-a)*j/k+o*sd*(.018+(swing if (j//2+i) % 2 == (sd > 0) else .012) if j % 2 == 0 else .018+swing*.45)), z+g.uniform(-.012, .012)) for j in range(k+1)]
            craft.rope(m, P, thick, REED, "bark", sides=sides, tail=False, col=np.asarray(col, float)*g.uniform(.62, 1.12)*(np.array([.42, .50, .34]) if z < wet else 1.))
        z += step*g.uniform(.82, 1.2)
        i += 1


def wattled(m, a, b, z0, z1, o, col=1., seed=0, stake=.42, step=.098, r=.020, sides=3, wet=.26, both=False, wood=None, high=.10, foot=None, r0=.030):
    """A wall's weave as hands do it, in front of a closed back: stakes between its posts, and withies of two to five feet laid in before one and behind the next, each with its own shade, thickness and wander,
    its butt left standing out where the next takes over. o: the way the side that is seen looks. stake: from one to the next. foot: where they go down to. 6 triangles a stake a row at three sides."""
    g = np.random.default_rng([29, abs(int(seed))])
    a, b, o = np.asarray(a, float)[:2], np.asarray(b, float)[:2], unit(V(*np.asarray(o, float)[:2], 0))[:2]
    L = float(np.hypot(*(b-a)))
    k = max(1, round(L/stake))
    u = (b-a)/L
    off = g.uniform(-.10, .10, k+1)*stake
    off[0] = off[-1] = 0
    at = np.arange(k+1)*L/k+off
    lean = g.uniform(-.03, .03, k+1)
    if wood is not None:
        for j in range(1, k):
            works.pole(m, (*(a+u*(at[j]-lean[j])+o*.052), (z0 if foot is None else foot)), (*(a+u*(at[j]+lean[j])+o*.052), z1+g.uniform(.3, 1.3)*high), r0*g.uniform(.85, 1.15), wood, tide=.14, seed=seed*7+j, sides=6, taper=.9, caps=(False, True), col=.72)
    for sd in ((1, -1) if both else (1,)):
        z, i = z0, 0
        while z < z1:
            j = -int(g.integers(0, 3))
            while j < k:
                n = int(g.integers(2, 6))
                j0, j1 = max(0, j), min(k, j+n)
                if j1 > j0:
                    thick = r*g.uniform(.66, 1.25)
                    tilt, lie = g.normal(0, .010), g.normal(0, .006)
                    P = []
                    for q in np.arange(j0*2, j1*2+1)/2:
                        on = q == int(q)
                        front = (int(q)+i+(sd < 0)) % 2 == 0
                        out = (.052+r0+thick*.8 if front else .016) if on else .048
                        s = float(np.interp(q, np.arange(k+1), at))
                        P.append(V(*(a+u*s+o*sd*out), z+lie+tilt*(q-j0)+.010*math.sin(2.1*q+i)))
                    if j0 > 0 and g.random() < .7:
                        P = [P[0]-V(*u, 0)*g.uniform(.04, .12)+V(*(o*sd), 0)*g.uniform(.02, .05)+Z*g.uniform(-.03, .03)]+P
                    c = np.asarray(col, float)*np.array(((1., .93, .80), (1.06, .88, .66), (.84, .82, .78), (.96, .80, .60)))[g.integers(4)]*g.uniform(.46, 1.14)
                    craft.rope(m, P, thick, REED, "bark", sides=sides, tail=False, col=c*(np.array([.36, .44, .26]) if z < wet*g.uniform(.6, 1.3) else 1.))
                j += n
            z += step*g.uniform(.80, 1.22)
            i += 1


def weir(line, over=.6, foot=-2.2, who=RIVER, seed=0, over1=None, crest=True, both=True, every=.8):
    """A wattle fence in the water along points: stakes from the bed, weave between them, a thick woven crest `over` the water (rising to over1)."""
    m = Mesh()
    P = [V(*p[:2], 0) for p in line]
    d = np.r_[0, np.cumsum([np.linalg.norm(b-a) for a, b in zip(P, P[1:])])]
    L = d[-1]
    at = lambda s: V(np.interp(s, d, [p[0] for p in P]), np.interp(s, d, [p[1] for p in P]), 0)
    H = lambda s: over+((over if over1 is None else over1)-over)*s/L
    R = chance(("weir", seed, round(L, 2)))
    n = max(1, round(L/every))
    S = np.linspace(0, L, n+1)
    for i, s in enumerate(S):
        p = at(s)
        u = unit(at(min(s+.1, L))-at(max(s-.1, 0)))
        o = V(-u[1], u[0], 0)*(.05 if i % 2 else -.05)
        works.pole(m, p+o+Z*(foot-.4), p+o+Z*(H(s)+R.uniform(.12, .38)), R.uniform(.042, .062), who.wood, tide=.12, seed=i, sides=6, taper=.8)
    for i in range(n):
        a, b = at(S[i]), at(S[i+1])
        h = (H(S[i])+H(S[i+1]))/2
        t = np.asarray(who.tint)*R.uniform(.78, .98)
        cover.withy(m, a, b, foot, h-.10, WATTLE, col=t, seed=i, both=both, wet=(0, .34), true=True)
        u = unit(b-a)
        wattled(m, a, b, .03, h-.13, (u[1], -u[0]), t*1.12, seed*31+i, np.linalg.norm(b-a)/2, .084, .0225, 3, .18, both, who.wood, .22, -.5, .026)
        if crest:
            for k in range(3):          # the last withies, thick enough to walk a hand along
                off = .055*(1 if (i+k) % 2 else -1)
                u = unit(b-a)
                o = V(-u[1], u[0], 0)
                z = h-.12+.065*k
                craft.rope(m, [a-u*.06-o*off+Z*(z+R.uniform(-.015, .015)), (a+b)/2+o*off*.2+Z*z, b+u*.06+o*off+Z*(z+R.uniform(-.015, .015))], .032, REED, "bark", sides=5, col=t, tail=False)
        m.solid((a+b)/2+Z*(foot+h)/2, (np.linalg.norm(b-a), .16, h-foot), math.atan2(*(b-a)[1::-1]))
    return m


def maze(r0=1.7, r1=6.2, turns=2.25, start=0., low=.18, high=1.5, n=None):
    """The line of a fish-maze: a spiral that winds in from the river, its fence higher at every turn. Returns lines of about 4 m, each with its two heights,
    for `weir`. A plank way (`crown`) can run on its top."""
    N = 200
    A = np.linspace(0, turns*2*math.pi, N)
    r = r1+(r0-r1)*A/A[-1]
    P = np.stack([r*np.cos(A+start), r*np.sin(A+start)], 1)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    k = n or round(d[-1]/4.)
    cut = np.linspace(0, d[-1], k+1)
    out = []
    for a, b in zip(cut, cut[1:]):
        s = np.linspace(a, b, 6)
        out.append(([(float(np.interp(x, d, P[:, 0])), float(np.interp(x, d, P[:, 1]))) for x in s], low+(high-low)*a/d[-1], low+(high-low)*b/d[-1]))
    return out


def crown(line, z0, z1, who=RIVER, w=.42, seed=0):
    """A plank way along the top of a fence: short boards end to end on cross pegs."""
    m = Mesh()
    R = chance(("crown", seed))
    d = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(line, line[1:])])]
    P = [V(*p, z0+(z1-z0)*s/d[-1]) for p, s in zip(line, d)]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        u = unit(b-a)
        o = V(-u[1], u[0], 0)
        for s in (-.5, .5):
            craft.member(m, a+o*w*s*.98-u*.05+Z*.05, b+o*w*s*.98+u*.05+Z*(.05+R.uniform(-.006, .006)), w*.46, .05, who.wood, works.BOARDS[(i+int(s+1)) % 4], col=R.uniform(.8, 1.1), seed=i, arris=.006)
        works.pole(m, a-o*(w*.7)-Z*.02, a+o*(w*.7)-Z*.02, .035, who.wood, seed=i, sides=5, col=.8)
        m.hull([p+o*s+Z*z for p in (a, b) for s in (-w/2, w/2) for z in (-.02, .08)])
    return m


def trap(l=1.3, r=.27, seed=0, cord=1.):
    """An eel trap: a long basket with a funnel mouth, lying along x, on its cord."""
    m = Mesh()
    craft.turned(m, (-l/2, 0, r), (1, 0, 0), [(0, r*.96), (l*.10, r), (l*.55, r*.86), (l*.86, r*.42), (l, r*.24)], REED, "cane", sides=10, col=.95, cap=False)
    craft.turned(m, (-l/2+.01, 0, r), (1, 0, 0), [(0, r*.95), (l*.16, r*.55), (l*.34, r*.24)], REED, "cane", sides=10, col=.45, cap=False)
    for x, k in ((0, 1.02), (.10, 1.05), (.34, .98), (.60, .86), (.84, .48)):
        craft.bind(m, (-l/2+l*x, 0, r), (1, 0, 0), r*k, 1, REED, .020, sides=10)
    if cord:
        craft.rope(m, [(-l/2, 0, 2*r), (-l/2-.15, .1, r*1.2), (-l/2-.4, .3, .03), (-l/2-.4-cord*.4, .15, .03)], .014, REED, sides=4)
    m.solid((0, 0, r*.9), (l, 1.7*r, 1.8*r))
    return m


def rack(w=3.0, high=2.1, who=RIVER, rows=2, fish=True, seed=0, deep=.9, kinds=None):
    """A drying rack: two A-frames and poles between them. The split fish on it are items of their own, harvested where they hang: `hung`, which Site.put lays.
    kinds: what hangs, in turn: (kind, which of hang.HARVEST)."""
    m = Mesh()
    m.hung = []
    R = chance(("rack", seed))
    for x in (-w/2, w/2):
        for s in (-1, 1):
            works.pole(m, (x, s*deep/2, -.35), (x, -s*.12, high+.25), .045, who.wood, seed=int(x*3)+s, sides=6)
        craft.bind(m, (x, 0, high), Z, .085, 5, REED, .018)
        works.pole(m, (x, -deep*.42, .55), (x, deep*.42, .55), .032, who.wood, sides=5, col=.85)
        m.solid((x, 0, high/2), (.12, deep*.8, high))
    lines = [(0, high-.02)]+[(s*deep*.24, high-.75) for s in (-1, 1)][:max(0, rows-1)*2]
    for y, z in lines:
        works.pole(m, (-w/2-.22, y, z), (w/2+.22, y, z), .034, who.wood, seed=int(z*9), sides=6)
        x = -w/2+.18
        while fish and x < w/2-.12:
            kind, which = R.choice(kinds) if kinds else ("fish", R.randrange(99))
            m.hung.append((kind, V(x, y, z-.02), R.uniform(-.6, .6)+(math.pi if R.random() < .5 else 0), which))
            x += R.uniform(.16, .30)
    return m


def net(corners, sag=.9, cell=.42, r=.009, seed=0, floats=True, high=None):
    """A net slung between four points (or a grid given by high(u, v)): cords both ways, a head rope with floats. For drying over a yard or hung on a wall."""
    m = Mesh()
    q = [V(*c) for c in corners]
    S = lambda u, v: (1-v)*((1-u)*q[0]+u*q[1])+v*((1-u)*q[3]+u*q[2])-Z*sag*(4*u*(1-u)*.5+4*v*(1-v)*.5+4*u*(1-u)*v*(1-v)*.4)
    w, l = np.linalg.norm(q[1]-q[0]), np.linalg.norm(q[3]-q[0])
    a, b = max(3, min(26, round(w/cell))), max(3, min(26, round(l/cell)))
    for i in range(a+1):          # the meshes lie slantwise, as they are knotted
        for s in (-1, 1):
            pts = [(i/a+s*t*l/w, t) for t in np.linspace(0, 1, 7)]
            pts = [(u, v) for u, v in pts if -.001 <= u <= 1.001]
            if len(pts) > 1:
                craft.rope(m, [S(u, v) for u, v in pts], r, REED, sides=3, tail=False, col=.62)
    for v0 in np.arange(1, a*l/w)/(a*l/w):
        for u0, s in ((0, 1), (1, -1)):
            pts = [(u0+s*(v-v0)*l/w, v) for v in np.linspace(v0, 1, 6)]
            pts = [(u, v) for u, v in pts if -.001 <= u <= 1.001]
            if len(pts) > 1:
                craft.rope(m, [S(u, v) for u, v in pts], r, REED, sides=3, tail=False, col=.62)
    E = [[S(t, 0) for t in np.linspace(0, 1, 9)], [S(1, t) for t in np.linspace(0, 1, 9)], [S(1-t, 1) for t in np.linspace(0, 1, 9)], [S(0, 1-t) for t in np.linspace(0, 1, 9)]]
    for e in E:
        craft.rope(m, e, .020, REED, sides=4, tail=False, col=.8)
    if floats:
        R = chance(("float", seed))
        for p in E[0][1:-1]:
            craft.turned(m, p-V(.09, 0, .02), (1, .1*R.uniform(-1, 1), 0), [(0, .03), (.04, .065), (.14, .065), (.18, .03)], REED, "bark", sides=7, col=1.1)
    return m


def shoal(n=5, r=.55, seed=0):
    """Bait line: a floating pole with cords and gourds, marking a trap below."""
    m = Mesh()
    works.pole(m, (-r, 0, .02), (r, 0, .03), .045, RIVER.wood, sides=6)
    for i in range(n):
        x = -r+.1+2*(r-.1)*i/max(1, n-1)
        craft.turned(m, (x, .08*(-1) ** i, -.02), Z, [(0, .03), (.05, .085), (.12, .07), (.17, .02), (.21, .025)], REED, "bark", sides=8, col=1.2)
    return m


def chimes(w=1.2, n=9, seed=0, long=(.25, .7)):
    """A rail of copper chimes under a bar, x across, hung at z = 0."""
    import frame
    m = Mesh()
    R = chance(("chimes", seed))
    works.pole(m, (-w/2-.1, 0, 0), (w/2+.1, 0, 0), .030, RIVER.wood, sides=6)
    for i in range(n):
        frame.tube(m, V(-w/2+w*i/(n-1), 0, -.02), long[0]+(long[1]-long[0])*abs(math.sin(i*.9+seed)), R, r=.020)
    return m


def pool(plan, ledge=1.1, depth=1.6, who=RIVER, gap=None, seed=0, high=2.2, walls=True, step=None, lay=.30, woven=False):
    """The room under a house, from within: posts and wattle down into the water on all sides, a ledge of planks round the wall, open water in the middle. Its water is z = 0, the
    ledge at `lay`, the floor of the house at `high`. gap: the edge of the plan the river lane comes in by. step: ledge edges left out. woven: seen from the river: stakes and their weave on its outside, its posts bound (`wattled`)."""
    import shapely
    from shapely.geometry import Polygon
    m = Mesh()
    p = np.asarray(plan, float)
    g = Polygon(p)
    n = len(p)
    inner = g.buffer(-ledge, join_style=2)
    ring = g-inner
    if gap is not None:
        a, b = p[gap], p[(gap+1) % n]
        c, u = (a+b)/2, unit(b-a)
        o = np.array([-u[1], u[0]])
        ring = ring-Polygon([c-u*.9-o*.2, c+u*.9-o*.2, c+u*.9+o*(ledge+.1), c-u*.9+o*(ledge+.1)])
    cover.boards_over(m, ring, (0, 1), lay, who.wood, .24, .05, .80, (0, .03), seed=seed)
    for q in shapely.get_parts(shapely.constrained_delaunay_triangles(ring)):
        m.hull([(*k, z) for k in np.array(q.exterior.coords)[:-1] for z in (lay-.14, lay)])
    for i in range(n):
        a, b = p[i], p[(i+1) % n]
        L = np.hypot(*(b-a))
        k = max(1, round(L/1.2))
        for j in range(k):
            q = a+(b-a)*j/k
            works.pole(m, (*q, -depth-.3), (*q, high), .10, who.wood, tide=.18, seed=i*9+j, sides=8, caps=(False, False))
        if walls:
            if i == gap:
                u = (b-a)/L
                for s, e in ((a, a+u*(L/2-.9)), (b-u*(L/2-.9), b)):
                    if np.hypot(*(e-s)) > .1:
                        cover.withy(m, s, e, -depth, high, WATTLE, col=np.asarray(who.tint)*.95, seed=i, wet=(0, .3), true=True)
                        m.solid((*(s+e)/2, (high-depth)/2), (np.hypot(*(e-s)), .14, high+depth), math.atan2(u[1], u[0]))
                cover.withy(m, a+u*(L/2-.9), a+u*(L/2+.9), .75, high, WATTLE, col=np.asarray(who.tint)*.95, seed=i, true=True)
                for k_ in range(13):          # what keeps the gars in and the river's light coming
                    q_ = a+u*(L/2-.88+1.76*k_/12)
                    works.pole(m, (*q_, -depth), (*q_, .80), .026, who.wood, tide=.15, seed=k_, sides=5, caps=(False, False))
                for z_ in (.12, .42, .70):
                    craft.rope(m, [V(*(a+u*(L/2-.9)), z_), V(*(a+u*(L/2+.9)), z_)], .02, REED, 'bark', sides=4, tail=False)
                m.solid((*(a+b)/2, .8+high/2), (L, .14, high-.7), math.atan2(u[1], u[0]))
            else:
                cover.withy(m, a, b, -depth, high, WATTLE, col=np.asarray(who.tint)*.95, seed=i, wet=(0, .3), true=True)
                m.solid((*(a+b)/2, (high-depth)/2), (L, .14, high+depth), math.atan2(*(b-a)[::-1]))
        if walls:          # thick withies woven in and out of its posts, on the river's side
            u = (b-a)/L
            o = np.array([u[1], -u[0]])*(1 if Polygon(p).exterior.is_ccw else -1)
            if woven:
                for j in range(k):
                    q, e_ = a+(b-a)*(j+.0)/k, a+(b-a)*(j+1)/k
                    wattled(m, q, e_, .03 if i != gap else .95, high-.10, o, np.asarray(who.tint)*np.array([2.0, 1.72, 1.36]), seed*17+i*9+j, .40, .100, .022, 3, .30, False, who.wood, .10, -.6)
                    craft.coils(m, (*q, high-.34), .104, 4, REED, .020, sides=8, col=.9, seed=i*9+j)
                    craft.coils(m, (*q, .62), .104, 3, REED, .020, sides=8, col=.75, seed=i*9+j+1)
                continue
            withies(m, a, b, .06 if i != gap else .95, high-.06, o, np.asarray(who.tint)*np.array([1.26, 1.14, .98]), seed*17+i, .082, .031, .115, k, False, .22, 4)
    c = np.array(inner.exterior.coords)
    for a, b in zip(c, c[1:]):          # the pool's own posts, close enough that a gar cannot pass
        L = np.hypot(*(b-a))
        k = max(1, round(L/.42))
        for j in range(k):
            q = a+(b-a)*j/k
            works.pole(m, (*q, -depth-.3), (*q, lay+.10*((i+j) % 3)), .05, who.wood, tide=.16, seed=j, sides=6)
        craft.member(m, (*a, lay-.08), (*b, lay-.08), .07, .16, who.wood, "beam1", col=.8)
    bed = g.buffer(.3, join_style=2)
    q = np.array(shapely.orient_polygons(bed).exterior.coords)[:-1]
    m.poly("SrClay", np.column_stack([q, np.full(len(q), -depth)]), None, .38)
    m.hull([(*k, z) for k in q for z in (-depth-.3, -depth)])
    return m
