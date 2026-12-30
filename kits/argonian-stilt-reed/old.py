"""What was here before: drowned villas, columns, the Company's brick arcade and the white harbour floor. Walls are thick, plastered or bare, and break off where the
flood or a builder took them. Only the joint with the new work is this kit's: whole Imperial buildings are the imperial-frontier kit's."""
from stock import *  # noqa: F403
from stock import BRICK, PLASTER, TILE, WHITE, WOOD, Mesh, V, Z, chance, craft, math, mesh, np, parts, unit, works
from shapely.geometry import Polygon

TONE = {PLASTER: (.95, .95, .92), BRICK: (.95, .92, .90), WHITE: (1., .99, .94)}


def green(P, tide, c=1.):
    """Dark and green under the tide line, slimed for a hand over it."""
    k = np.clip((P[:, 2]-tide)/.45, 0, 1)[:, None]
    return np.array([.40, .46, .34])*(1-k)*c+np.array([1., 1., 1.])*k*c


def thick(m, a, b, z0, tops, holes=(), mat=PLASTER, core=BRICK, w=.42, tide=0., seed=0, ends=(True, True), inner=True, sills=True, out=True):
    """A thick wall from a to b (its outside on the right), z0 up to a broken head: tops = [(share of the way, height over z0), ...]. holes: (s0, s1, h0, h1) through it, metres along
    and over z0, each lined and with a stone sill; a hole that reaches the top is a gap."""
    a, b = np.asarray(a, float)[:2], np.asarray(b, float)[:2]
    L = np.hypot(*(b-a))
    u = V(*(b-a)/L, 0)
    n = V(u[1], -u[0], 0)
    R = chance(("thick", seed, round(L, 2)))
    T = [(0., tops[0][1])]
    for (s0, h0), (s1, h1) in zip(tops, tops[1:]):          # a broken head goes down in steps of a brick or two
        k = max(1, round((s1-s0)*L/.55)) if abs(h1-h0) > .12 else 1
        for i in range(1, k+1):
            t = i/k
            T += [(s0+(s1-s0)*t, h0+(h1-h0)*t+(R.uniform(-.16, .16) if i < k else 0))]
    T = [(s*L, h) for s, h in T]
    H = max(h for _, h in T)+.02
    g = Polygon([(0, 0), (L, 0), *[(s, h) for s, h in reversed(T)]])
    for s0, s1, h0, h1 in holes:
        g = g-Polygon([(s0, h0), (s1, h0), (s1, h1), (s0, h1)])
    sky = Polygon([(-.01, -.01), (L+.01, -.01), (L+.01, H), (-.01, H)])-g
    A, B = V(*a, z0), V(*b, z0)
    for side in (1, -1):
        if side < 0 and not inner or side > 0 and not out:
            continue
        d = n*w/2*side
        p, q = (A, B) if side > 0 else (B, A)
        f = mesh.Face(p+d, q+d, p+d+Z*H, q+d+Z*H)
        f.u0 = (seed*1.7) % 4
        import shapely
        G = g if side > 0 else shapely.transform(g, lambda P: np.column_stack([L-P[:, 0], P[:, 1]]))
        for piece in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(shapely.orient_polygons(G), 1.2))):
            c = np.array(shapely.orient_polygons(piece).exterior.coords)[:3]
            P = f.at(c[:, 0], c[:, 1])
            uv = f.uv(c[:, 0], c[:, 1], mat)
            m.tris(mat, P, uv, np.clip(green(P, tide)*TONE[mat], 0, 1), None)
    for r in [g.exterior, *g.interiors] if g.geom_type == "Polygon" else [r for p in g.geoms for r in (p.exterior, *p.interiors)]:          # the thickness shows the core
        c = np.array(r.coords)
        if not r.is_ccw and r is getattr(g, "exterior", None):
            c = c[::-1]
        for (s0, h0), (s1, h1) in zip(c, c[1:]):
            if h0 < .01 and h1 < .01 or not ends[0] and s0 < .01 and s1 < .01 or not ends[1] and s0 > L-.01 and s1 > L-.01:
                continue
            P = [A+u*s0+Z*h0-n*w/2, A+u*s1+Z*h1-n*w/2, A+u*s1+Z*h1+n*w/2, A+u*s0+Z*h0+n*w/2]
            nn = np.cross(P[1]-P[0], P[3]-P[0])
            mid = Polygon(c).representative_point()
            e = unit(u*(s1-s0)+Z*(h1-h0))
            away = np.cross(e, n)          # out of the wall's own substance
            t = V(0, 0, 0)+A+u*(s0+s1)/2+Z*(h0+h1)/2+away*.03
            s_, h_ = (t-A) @ u, t[2]-z0
            if g.buffer(1e-6).contains(__import__("shapely").Point(s_, h_)):
                away = -away
            if nn @ away < 0:
                P = P[::-1]
            Q = np.array(P)
            m.quad(core, *P, None, np.clip(green(Q, tide)*np.asarray(TONE[core])*(.92 if abs(h1-h0) > abs(s1-s0) else 1.02), 0, 1))
    if sills:
        for s0, s1, h0, h1 in holes:
            if h0 > .3:
                craft.member(m, A+u*(s0-.10)+Z*(h0-.05), A+u*(s1+.10)+Z*(h0-.05), w+.16, .11, STONE, "all", col=.85, seed=seed)
            top = np.interp((s0+s1)/2, [t[0] for t in T], [t[1] for t in T])
            if h1 < top-.15:
                craft.member(m, A+u*(s0-.16)+Z*(h1+.09), A+u*(s1+.16)+Z*(h1+.09), w+.06, .18, STONE, "all", col=.95, seed=seed+1)
    at = 0.
    for s0, s1, h0, h1 in sorted(holes):
        for x0, x1, y0, y1 in ((at, s0, 0, None), (s0, s1, 0, h0), (s0, s1, h1, None)):
            solid(m, A, u, x0, x1, y0, y1, T, w)
        at = s1
    solid(m, A, u, at, L, 0, None, T, w)


STONE = craft.Stock(WHITE, dict(all=(.006, .119)), 4., "stone")


def solid(m, A, u, x0, x1, y0, y1, T, w):
    if x1-x0 < .05:
        return
    n = V(u[1], -u[0], 0)
    X = [x0, *[s for s, _ in T if x0+.3 < s < x1-.3][::2], x1]
    for a, b in zip(X, X[1:]):
        h = [y1 if y1 is not None else np.interp(s, [t[0] for t in T], [t[1] for t in T]) for s in (a, b)]
        if max(h)-y0 < .05:
            continue
        m.hull([A+u*s+Z*z+n*d for s, hh in ((a, h[0]), (b, h[1])) for z in (y0, max(hh, y0+.02)) for d in (-w/2, w/2)])


def villa(w=7.2, l=9.6, foot=-3.6, heads=(1.6, 2.4, 1.0, .4), doors=(), wins=(), tide=0., seed=0, mat=PLASTER, roof=None, floor=None):
    """The upper storey of a drowned villa about its middle, walls from `foot` (the ground) to broken heads: heights over z = 0 at its four corners from the south-west round. doors: (edge, at, sill z, wide, high);
    wins: the same. roof: (from, to) shares of the length where the tiles still lie. floor: the height of a floor that still lies in it."""
    m = Mesh()
    P = [(-w/2, -l/2), (w/2, -l/2), (w/2, l/2), (-w/2, l/2)]
    R = chance(("villa", seed))
    for i in range(4):
        a, b = P[i], P[(i+1) % 4]
        h0, h1 = heads[i]-foot, heads[(i+1) % 4]-foot
        L = math.dist(a, b)
        H = [(e[1]-e[3]/2, e[1]+e[3]/2, e[2]-foot, e[2]-foot+e[4]) for e in (*doors, *wins) if e[0] == i]
        bite = R.uniform(.35, .65)
        thick(m, a, b, foot, [(0, h0), (bite, (h0+h1)/2-R.uniform(.2, 1.0)*(roof is None)), (1, h1)], H, mat, tide=tide, seed=seed*5+i)
        craft.member(m, V(*a, foot), V(*a, foot+min(h0, 3.4)), .52, .52, STONE, "all", col=np.array([.60, .66, .55]), seed=i, arris=.03)
        for z in (-.62,):          # a string course where the storeys met
            u = V(*(np.array(b)-a)/L, 0)
            n = V(u[1], -u[0], 0)
            craft.member(m, V(*a, z)+n*.24, V(*b, z)+n*.24, .16, .14, STONE, "all", col=np.array([.55, .60, .50]), seed=i+3)
    if floor is not None:
        import shapely
        from lite import cover
        cover.boards_over(m, shapely.box(-w/2+.2, -l/2+.2, w/2-.2, l/2-.2), (1, 0), floor, WOOD, .26, .05, .62, (0, .02), seed=seed)
        m.solid((0, 0, floor-.09), (w-.3, l-.3, .18))
    if roof:
        y0, y1 = (-l/2+l*t for t in roof)
        z = min(heads)+.02
        rise = w*.24
        for s in (-1, 1):
            n = max(1, round((y1-y0)/1.2))
            for k in range(n):
                a, b = y0+(y1-y0)*k/n, y0+(y1-y0)*(k+1)/n
                cut = R.uniform(0, .5) if k in (0, n-1) else R.uniform(0, .12)
                e, t = V(s*(w/2+.45), 0, z-.22), V(0, 0, z+rise)
                f = e+(t-e)*cut
                q = [V(f[0], a, f[2]), V(f[0], b, f[2]), V(t[0], b, t[2]), V(t[0], a, t[2])]
                L = np.linalg.norm(t-f)
                uv = [(a/4, -L/4), (b/4, -L/4), (b/4, 0), (a/4, 0)]
                if s < 0:
                    q, uv = q[::-1], uv[::-1]
                m.quad(TILE, *q, uv, .92)
                m.quad(WOOD.mat, *[p-Z*.07 for p in q[::-1]], [(p[1]/2, .30+.2*p[0]/w) for p in q[::-1]], .55)
                m.quad(TILE, q[0]-Z*.07, q[1]-Z*.07, q[1], q[0], [(a/4, 0), (b/4, 0), (b/4, .02), (a/4, .02)], .6) if s > 0 else m.quad(TILE, q[2]-Z*.07, q[3]-Z*.07, q[3], q[2], [(b/4, 0), (a/4, 0), (a/4, .02), (b/4, .02)], .6)
                m.hull([p+Z*d for p in q for d in (-.08, 0)])
        for y in np.arange(y0+.1, y1+.4, 1.2):
            for s in (-1, 1):
                craft.member(m, V(s*(w/2+.4), y, z-.32), V(0, y, z+rise-.12), .10, .16, WOOD, "beam0", col=.6, seed=int(y*3))
        for y in np.arange(y0, y1-.2, .42):
            craft.turned(m, (0, y, z+rise-.02), (0, 1, .02), [(0, .13), (.42, .115)], craft.Stock(TILE, dict(all=(.02, .10)), 4., "stone"), "all", sides=8, col=.95)
    return m


def column(high=3.6, r=.26, broken=False, fallen=False, foot=-.4, tide=None, seed=0):
    """A white column on its plinth, in drums; broken: its head gone, on a slant; fallen: its drums in a row along x where they rolled."""
    m = Mesh()
    R = chance(("column", seed))
    st = craft.Stock(WHITE, dict(all=(.006, .119)), 4., "stone")
    n = max(2, round(high/.9))
    c = lambda z: np.array([1., .99, .95]) if tide is None or z > tide+.2 else np.array([.52, .58, .44])
    if not fallen:
        m.box(WHITE, (0, 0, foot), (r*3, r*3, .30-foot*0+.1), col=c(foot))
        z = foot+.40
        craft.turned(m, (0, 0, z), Z, [(0, r*1.35), (.07, r*1.4), (.12, r*1.2), (.18, r*1.02)], st, "all", sides=14, col=c(z))
        z += .18
        for k in range(n):
            h = high/n
            w = r*(1-.12*z/high)
            craft.turned(m, (R.uniform(-.015, .015), R.uniform(-.015, .015), z), Z, [(0, w*.95), (.03, w), (h-.03, w*.985), (h-.002, w*.94)], st, "all", sides=14, col=c(z)*R.uniform(.88, 1.02), cap=k == n-1)
            z += h
        if not broken:
            craft.turned(m, (0, 0, z), Z, [(0, r*.9), (.05, r*1.0), (.16, r*1.35), (.22, r*1.4)], st, "all", sides=14, col=1.)
            m.box(WHITE, (0, 0, z+.22), (r*3, r*3, .14))
        m.hull([V(x, y, h) for x in (-r, r) for y in (-r, r) for h in (foot, z)])
    else:
        x = 0.
        for k in range(n):
            h = high/n
            yaw = R.uniform(-.25, .25)
            d = V(math.cos(yaw), math.sin(yaw), R.uniform(-.05, .05))
            p = V(x, R.uniform(-.2, .2), r*.8)
            craft.turned(m, p, d, [(0, r*.94), (.03, r), (h-.03, r), (h, r*.94)], st, "all", sides=14, col=c(0)*R.uniform(.8, 1.))
            m.hull([p+d*t+V(-d[1], d[0], 0)*a+Z*b for t in (0, h) for a in (-r*.8, r*.8) for b in (-r*.7, r*.7)])
            x += h+R.uniform(.08, .4)
    return m


def arc(w, z0, rise, n=8, s0=0.):
    """The line of an arch's head, from the right spring to the left."""
    return [(s0+w/2+w/2*math.cos(a), z0+rise*math.sin(a)) for a in np.linspace(0, math.pi, n+1)]


def bay(w=4.8, high=4.4, low=-3.0, quay=1.2, depth=6., arch=2.6, lower=True, upper=True, seed=0, back=False, doorleaf=True):
    """One bay of the Company's arcade along x, its front at y = 0 looking to -y, its road-roof at z = high. A round brick arch over a door on the quay (z = quay), and under it, under
    water, a second arch down to the harbour floor (z = low), with white stone at its springs and its foot. The bay's own wall is behind the arch, .9 back."""
    m = Mesh()
    r = chance(("bay", seed))
    s0 = (w-arch)/2
    f = mesh.Face(V(0, 0, low), V(w, 0, low), V(0, 0, high), V(w, 0, high))
    H = lambda z: z-low
    up = [(s0+arch, H(quay)), *arc(arch, H(quay)+1.72, .86, 9, s0), (s0, H(quay))][::-1] if upper else None
    lo = [(s0+arch, 0.), *arc(arch, 1.5, .95, 9, s0), (s0, 0.)][::-1] if lower else None
    ops = [o for o in (up, lo) if o]
    import shapely
    g = shapely.box(0, 0, w, H(high))
    for o in ops:
        g = g-Polygon(o)
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(g, 1.3))):
        c = np.array(shapely.orient_polygons(t).exterior.coords)[:3]
        P = f.at(c[:, 0], c[:, 1])
        k = WHITE if c[:, 1].mean() < .0 else BRICK
        m.tris(k, P, f.uv(c[:, 0], c[:, 1], k), np.clip(green(P, .0), 0, 1), None)
    for o in ops:
        under = o is lo
        for (a, b), (c, d) in zip(o, o[1:]):          # the arch's thickness
            P = f.at(np.array([a, c, c, a]), np.array([b, d, d, b]), np.array([0, 0, -.9, -.9]))
            n = np.cross(P[1]-P[0], P[3]-P[0])
            mid = f.at(np.array([w/2]), np.array([(H(quay)+1.2) if not under else .9]), np.array([-.45]))[0]
            if n @ (mid-P.mean(0)) < 0:
                P = P[::-1]
            m.quad(BRICK, *P, None, np.clip(green(P, 0.)*.80, 0, 1))
        ring = [q for q in o[1:-1]]          # voussoirs, every third of white stone, standing a little proud
        for i, ((a, b), (c, d)) in enumerate(zip(ring, ring[1:])):
            cx, cz = w/2, (1.5 if under else H(quay)+1.72)
            k = 1.27
            q = [(a, b), (c, d), (cx+(c-cx)*k, cz+(d-cz)*k), (cx+(a-cx)*k, cz+(b-cz)*k)]
            P = np.array([f.at(np.array([x]), np.array([y]), np.array([.09]))[0] for x, y in q])
            if np.cross(P[1]-P[0], P[2]-P[0]) @ f.out < 0:
                P, q = P[::-1], q[::-1]
            mat = WHITE
            m.quad(mat, *P, f.uv(np.array([x for x, _ in q]), np.array([y for _, y in q]), mat), np.clip(green(P, 0.)*(1.25 if mat == WHITE else .80), 0, 1))
        for x in (s0, s0+arch):
            z = quay+1.68 if not under else low+1.42
            craft.member(m, V(x-.24, -.04, z), V(x+.24, -.04, z), .20, .18, STONE, "all", col=np.array([.6, .66, .54]) if under else 1.)
    if upper:          # the wall behind the arch: brick, with its door
        y = .9
        fb = mesh.Face(V(s0-.02, y, quay), V(s0+arch+.02, y, quay), V(s0-.02, y, quay+3.), V(s0+arch+.02, y, quay+3.))
        d = (arch+.04-1.3)/2
        parts.walled(m, fb, PLASTER, holes=[[(d, 0), (d+1.3, 0), (d+1.3, 2.15), (d, 2.15)]] if doorleaf else (), tint=lambda P: np.ones((len(P), 3))*(.92, .86, .80), lay=parts.Lay(fb, PLASTER, crest=False))
        if doorleaf:
            for x in (d, d+1.3):
                craft.member(m, V(s0-.02+x, y-.02, quay), V(s0-.02+x, y-.02, quay+2.2), .12, .16, WOOD, "beam0")
            craft.member(m, V(s0-.02+d-.12, y-.03, quay+2.2), V(s0-.02+d+1.42, y-.03, quay+2.2), .18, .14, WOOD, "beam1")
    for x0, x1, z0, z1 in ((0, s0, low, high), (s0+arch, w, low, high), (s0, s0+arch, low+2.45, quay-.02), (s0, s0+arch, quay+2.9, high)):
        m.solid(((x0+x1)/2, .45, (z0+z1)/2), (x1-x0, .9, z1-z0))
    if upper:
        m.solid((w/2, 1.05, quay+1.5), (arch, .3, 3.))
        m.solid((w/2, .4, quay-.1), (arch, 1., .2))
        m.quad(WHITE, V(s0, -.02, quay), V(s0+arch, -.02, quay), V(s0+arch, .95, quay), V(s0, .95, quay), None, .9)
    for z, o in ((high-.32, .10), (quay-.12, .08), (0.30, .05)):
        craft.member(m, V(0, -o/2, z), V(w, -o/2, z), .12+o, .20, STONE, "all", col=.95 if z > .5 else np.array([.62, .68, .54]), seed=int(z*9), ends=(False, False))
    for x in (0, ):          # the buttress between bays
        m.box(BRICK, (x, -.16, low), (.62, .34, high-low-.5), col=.92)
        m.box(WHITE, (x, -.18, high-.5), (.70, .42, .16), col=1.)
        m.solid((x, -.16, (low+high-.5)/2), (.62, .34, high-low-.5))
    m.quad(WHITE, V(0, -.1, high), V(w, -.1, high), V(w, depth, high), V(0, depth, high), None, .88)          # the road on its roof, and its parapet
    m.solid((w/2, depth/2, high-.15), (w, depth+.1, .3))
    m.box(BRICK, (w/2, -.02, high), (w, .24, .62), col=.9, skip="ew")
    craft.member(m, V(0, -.02, high+.68), V(w, -.02, high+.68), .36, .13, STONE, "all", arris=.02, ends=(False, False))
    m.solid((w/2, -.02, high+.37), (w, .3, .74))
    if back:
        m.quad(BRICK, V(w, depth, low), V(0, depth, low), V(0, depth, high), V(w, depth, high), None, .8)
        m.solid((w/2, depth-.1, (low+high)/2), (w, .3, high-low))
    return m


def quay(l=4.8, w=3.6, z=1.2, low=-3., seed=0, edge="s", rings=True):
    """A length of quay along x, paved in white stone, its edge to -y: worn coping, a wall down to the harbour floor with a tide line and iron rings."""
    m = Mesh()
    m.quad(WHITE, V(0, -w, z), V(l, -w, z), V(l, 0, z), V(0, 0, z), None, .92)
    f = mesh.Face(V(0, -w, low), V(l, -w, low), V(0, -w, z), V(l, -w, z))
    for a, b in ((low, 0.), (0., .45), (.45, z)):
        P = [V(0, -w, a), V(l, -w, a), V(l, -w, b), V(0, -w, b)]
        m.quad(WHITE, *P, f.uv(np.array([0, l, l, 0]), np.array([a, a, b, b])-low, WHITE), np.clip(green(np.array(P), 0.), 0, 1))
    n = 4
    R = chance(("quay", seed))
    for i in range(n):
        craft.member(m, V(l*i/n+.01, -w+.14, z+.03), V(l*(i+1)/n-.012, -w+.14, z+.03), .44, .16, STONE, "all", arris=.025, col=R.uniform(.85, 1.02), seed=i)
    if rings:
        from lite import ironwork  # noqa: F401
        from stock import IRON
        craft.rope(m, [V(l/2+.12*math.sin(a), -w-.05-.03*math.cos(a), .62+.12*math.cos(a)) for a in np.linspace(0, 2*math.pi, 11)], .018, IRON, "bar", sides=5, tail=False)
        craft.pin(m, V(l/2, -w+.05, .76), V(l/2, -w-.08, .76), .025, IRON, "bar")
    m.solid((l/2, -w/2, (z+low)/2), (l, w, z-low))
    return m


def waterstair(w=3.6, z=1.2, low=-3., seed=0, tread=.34):
    """Broad steps of white stone from the quay (z, at y = 0) down to -y and on under the water to the harbour floor."""
    m = Mesh()
    n = round((z-low)/.21)
    R = chance(("steps", seed))
    for i in range(n):
        h = z-(i+1)*(z-low)/n
        y = -i*tread
        c = np.array([1., .99, .94])*R.uniform(.86, .98) if h > .25 else np.array([.50, .58, .42]) if h > -.4 else np.array([.62, .70, .62])
        craft.member(m, V(-w/2, y-tread/2, h-.10), V(w/2, y-tread/2, h-.10), tread+.02, .21, STONE, "all", arris=.02, col=c, seed=i)
        m.solid((0, y-tread/2, h-.3), (w, tread, .6))
    L = n*tread
    for s in (-1, 1):
        f = [V(s*(w/2+.18), 0, z), V(s*(w/2+.18), -L, low+.1), V(s*(w/2+.18), 0, low)]
        m.hull([p+V(x, 0, dz) for p in f[:2] for x in (-.17, .17) for dz in (-.12, .22)])
        craft.member(m, f[0]+Z*.05-V(0, -.1, 0), f[1]+Z*.12, .34, .22, STONE, "all", col=.85, arris=.02, seed=s)
    return m


def lampstone(high=1.3, seed=0):
    """A squat lamp of pale stone for the harbour floor: a carved shaft with a hollow head where a light that needs no air burns. `fires` is empty: its glow is a light's row."""
    m = Mesh()
    st = craft.Stock(WHITE, dict(all=(.006, .119)), 4., "stone")
    craft.turned(m, (0, 0, -.2), Z, [(0, .30), (.24, .30), (.30, .20), (high*.72, .15), (high*.80, .26), (high*.84, .27)], st, "all", sides=8, col=np.array([.80, .88, .80]))
    for k in range(4):
        a = k*math.pi/2+.4
        craft.member(m, V(math.cos(a)*.17, math.sin(a)*.17, high*.62), V(math.cos(a)*.16, math.sin(a)*.16, high*.92), .08, .08, STONE, "all", arris=.01, col=np.array([.85, .92, .85]))
    craft.turned(m, (0, 0, high*.90), Z, [(0, .27), (.06, .29), (.20, .10), (.26, .02)], st, "all", sides=8, col=np.array([.80, .88, .80]))
    craft.turned(m, (0, 0, high*.68), Z, [(0, .07), (.07, .11), (.15, .06), (.19, .01)], craft.Stock("SrGlass", dict(all=(.22, .24)), 1., "glass"), "all", sides=8, col=np.array([.75, 1., .95]))
    m.solid((0, 0, high/2), (.5, .5, high))
    return m


def bench(l=1.8, seed=0, shrine=False):
    """A stone bench for the harbour floor or the quay; shrine: a niche stone at its end, where offerings lie."""
    m = Mesh()
    craft.member(m, V(-l/2, 0, .40), V(l/2, 0, .40), .46, .14, STONE, "all", arris=.03, col=.95, seed=seed)
    for s in (-1, 1):
        craft.member(m, V(s*l*.36, 0, -.1), V(s*l*.36, 0, .34), .34, .24, STONE, "all", arris=.02, col=.85, seed=s)
    if shrine:
        x = l/2+.6
        for y in (-.32, .32):
            craft.member(m, V(x, y, -.2), V(x, y, 1.2), .30, .16, STONE, "all", arris=.02, col=.95, seed=int(y*9))
        craft.member(m, V(x, -.48, 1.28), V(x, .48, 1.28), .40, .18, STONE, "all", arris=.03, col=1., seed=4)
        craft.member(m, V(x, -.34, .50), V(x, .34, .50), .34, .10, STONE, "all", arris=.02, col=.95, seed=5)
        m.box(WHITE, (x+.16, 0, -.2), (.08, .6, 1.4), col=.7)
        m.solid((x, 0, .5), (.4, .9, 1.1))
    m.solid((0, 0, .23), (l, .46, .46))
    return m


def vault(w=4.2, l=8.4, floor=0., low=-3.0, spring=1.7, rise=1.3, hatch=(-.6, 2.0, .6, 4.4), water=-1.1, lower=True, seed=0):
    """A Company warehouse from within, along y, its door at -y: a brick barrel vault over a boarded floor, a hatch with a stair, and below it the flooded store with its arch out to the harbour."""
    import shapely
    from lite import cover
    m = Mesh()
    y0, y1 = -l/2, l/2

    def shell_(z0, spr, ris, tide, well=None):          # well: (x0, y0, x1, y1) left open for a stair
        n = 9
        A = np.linspace(0, math.pi, n+1)
        if well:
            A = np.sort(np.r_[A[np.abs(A-math.acos(-2*well[2]/w)) > .12], math.acos(-2*well[2]/w)])
        ring = [(-w/2, z0), (-w/2, spr)]+[(-w/2*math.cos(a), spr+ris*math.sin(a)) for a in A[1:-1]]+[(w/2, spr), (w/2, z0)]
        Y = np.linspace(y0, y1, 6)
        ribs = Y[1:-1:2]
        if well:
            Y = np.sort(np.r_[Y[np.min(np.abs(Y[:, None]-[well[1], well[3]]), 1) > .1], well[1], well[3]])
        d = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(ring, ring[1:])])]
        P = np.array([[V(x, y, z) for x, z in ring] for y in Y])
        UV = np.array([[(y/4, q/4) for q in d] for y in Y])
        C = green(P.reshape(-1, 3), tide).reshape(P.shape)*np.array([.90, .86, .82])
        f = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0])[0] < 0
        open_ = lambda x, y: well and x < well[2]-.01 and well[1] < y < well[3]
        if not well:
            m.grid(BRICK, P, UV, np.clip(C, 0, 1), False, flip=bool(f))
        else:
            k = 1+int(np.argmin([abs(x-well[2])+(z < spr) for x, z in ring[1:]]))          # the ring's point at the well's edge
            for i in range(len(Y)-1):
                for a, b in ((0, 2), (1, k+1), (k, len(ring))):
                    if (a, b) == (1, k+1) and open_(-w/2, (Y[i]+Y[i+1])/2):
                        continue
                    m.grid(BRICK, P[i:i+2, a:b], UV[i:i+2, a:b], np.clip(C[i:i+2, a:b], 0, 1), False, flip=bool(f))
            x, y2, y3 = well[2], well[1], well[3]          # the well's own brick sides, from the vault up to the boards
            arc_ = [(-w/2, floor)]+[(a, b) for a, b in ring[1:k+1]]+[(x, floor)]
            for y, q in ((y2, arc_), (y3, arc_[::-1])):
                Q = np.array([V(a, y, b) for a, b in q])
                m.poly(BRICK, Q, None, .62)
            z = ring[k][1]
            m.quad(BRICK, V(x, y3, z), V(x, y2, z), V(x, y2, floor), V(x, y3, floor), None, .62)
            m.quad(BRICK, V(-w/2, y2, spr), V(-w/2, y3, spr), V(-w/2, y3, floor), V(-w/2, y2, floor), None, .62)
        for y in ribs:          # ribs of white stone
            for (a, b), (c, e) in zip(ring, ring[1:]):
                if open_(min(a, c), y) and max(b, e) > spr:
                    continue
                craft.member(m, V(a*.985, y, b-.03 if b > spr else b), V(c*.985, y, e-.03 if e > spr else e), .30, .12, STONE, "all", up=(0, 1, 0) if False else unit(V(-(a+c)/2, 0, spr-(b+e)/2+.01)), arris=0, col=np.clip(green(np.array([[0, 0, (b+e)/2]]), tide)[0], 0, 1)*.95, ends=(False, False))
        return ring
    top = shell_(floor, floor+spring, rise, -9)
    for s in (-1, 1):
        m.solid((s*(w/2+.12), 0, floor+spring/2+.3), (.24, l, spring+.6))
        m.hull([V(s*w/2, y, floor+spring) for y in (y0, y1)]+[V(s*w*.33, y, floor+spring+rise*.76) for y in (y0, y1)]+[V(s*w/2+s*.2, y, floor+spring+rise) for y in (y0, y1)])
    m.solid((0, 0, floor+spring+rise+.05), (w, l, .2))
    g = shapely.box(-w/2, y0, w/2, y1)-shapely.box(*hatch)
    cover.boards_over(m, g, (1, 0), floor, WOOD, .28, .06, .85, (0, 0), seed=seed)
    for q in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
        m.hull([(*k, floor+z) for k in np.array(q.exterior.coords)[:-1] for z in (-.18, 0)])
    for y in np.arange(y0+.4, y1, 1.0):
        if not hatch[1] < y < hatch[3]:
            craft.member(m, V(-w/2, y, floor-.20), V(w/2, y, floor-.20), .16, .26, WOOD, "beam0", col=.7, seed=int(y*5))
    c = np.array(shapely.box(*hatch).exterior.coords)
    for a, b in zip(c, c[1:]):
        craft.member(m, V(*a, floor-.09), V(*b, floor-.09), .10, .22, WOOD, "beam1", col=.9)

    def end(y, ring, z0, door=None, arch_=None, tide=-9, out=1):
        g = Polygon([(x, z) for x, z in ring])
        if door:
            g = g-shapely.box(-door/2, z0-.01, door/2, z0+2.15)
        if arch_:
            g = g-Polygon([(-arch_/2, z0-.01), (arch_/2, z0-.01), *[(x-arch_/2, z) for x, z in arc(arch_, z0+1.5, .9)]])
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(g, 1.3))):
            c = np.array(shapely.orient_polygons(t).exterior.coords)[:3]
            P = np.column_stack([c[:, 0], np.full(3, y), c[:, 1]])
            uv = np.column_stack([c[:, 0]/4, c[:, 1]/4])
            if out > 0:
                P, uv = P[::-1], uv[::-1]
            m.tris(BRICK, P, uv, np.clip(green(P, tide)*(.9, .86, .82), 0, 1), None)
        x = (door or arch_ or 0)/2
        for s in (-1, 1):
            m.solid((s*(x+w/2)/2, y-out*.12, z0+spring*.7+.4), (w/2-x, .24, spring*1.4+.9))
        if door:
            m.solid((0, y-out*.12, z0+2.6), (door, .24, .9))
            for s in (-1, 1):
                craft.member(m, V(s*(door/2+.05), y+out*.03, z0), V(s*(door/2+.05), y+out*.03, z0+2.2), .12, .16, WOOD, "beam0")
            craft.member(m, V(-door/2-.2, y+out*.04, z0+2.22), V(door/2+.2, y+out*.04, z0+2.22), .16, .16, WOOD, "beam1")
    end(y0, top, floor, door=1.3, out=1)
    end(y1, top, floor, out=-1)
    if lower:
        lring = shell_(low, floor-1.1, .82, water, hatch)
        end(y0, lring, low, arch_=2.2, tide=water, out=1)
        end(y1, lring, low, tide=water, out=-1)
        m.quad(WHITE, V(-w/2, y0, low), V(w/2, y0, low), V(w/2, y1, low), V(-w/2, y1, low), None, np.array([.55, .62, .52]))
        m.solid((0, 0, low-.1), (w, l, .2))
        for s in (-1, 1):
            m.solid((s*(w/2+.12), 0, (low+floor)/2), (.24, l, floor-low))
    return m
