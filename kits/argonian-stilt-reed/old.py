"""What was here before: drowned villas, columns, the Company's brick arcade and the white harbour floor. Walls are thick, plastered or bare, and break off where the
flood or a builder took them. Only the joint with the new work is this kit's: whole Imperial buildings are the imperial-frontier kit's."""
from stock import *  # noqa: F403
from stock import BRICK, IRON, PLASTER, TILE, WHITE, WOOD, Mesh, V, Z, chance, craft, math, mesh, np, parts, unit, works
from shapely.geometry import Polygon

import mason
import trove
from lite import joinery

TONE = {PLASTER: (.95, .95, .92), BRICK: (.95, .92, .90), WHITE: (1., .99, .94)}


def green(P, tide, c=1.):
    """Dark and green under the tide line, slimed for a hand over it."""
    k = np.clip((P[:, 2]-tide)/.45, 0, 1)[:, None]
    return np.array([.40, .46, .34])*(1-k)*c+np.array([1., 1., 1.])*k*c


def thick(m, a, b, z0, tops, holes=(), mat=PLASTER, core=BRICK, w=.42, tide=0., seed=0, ends=(True, True), inner=True, sills=True, out=True, stepped=False):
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
    if stepped:
        # A short bevel between courses catches the worn end of each brick.
        stairs = [T[0]]
        for (x,h),(y,k) in zip(T,T[1:]):
            if abs(h-k)>.045:
                stairs.extend([((x+y)/2-.027,h),((x+y)/2+.027,k)])
            stairs.append((y,k))
        T = stairs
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
    return T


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


def _dress(m, a, b, foot, T, holes, share, tide, seed):
    """A brick wall's outside: what plaster is left of it, a low arch of brick on end over each opening, a stone sill, bricks that stand out where it wears, and the loose ones on its head."""
    import shapely
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.hypot(*(b-a))
    u = V(*(b-a)/L, 0)
    n = V(u[1], -u[0], 0)
    R = chance(("dress", seed))
    o = V(*a, 0)+n*.21
    open_ = shapely.union_all([shapely.box(s0-.10, h0-.1, s1+.10, h1+.42) for s0, s1, h0, h1 in holes]) if holes else Polygon()
    base = -foot+tide
    high = max(h for _, h in T)
    at = lambda s: float(np.interp(s, [t[0] for t in T], [t[1] for t in T]))
    top = shapely.box(.42, base+.25, L-.42, high) & Polygon([(0, 0), (L, 0), *[(s, h-.10) for s, h in T[::-1]]]).buffer(-.001)
    if share < .5:
        k, small = (max(2, round(share*L*1.4)), 1.) if share > .2 else (max(4, round(share*L*6)), .38)          # little of it left: scraps, not a sheet
        g = shapely.union_all([mason.blob(R.uniform(.8, L-.8), base+R.uniform(.7, max(.8, high-base-.5)), R.uniform(.5, 1.25)*small, R.uniform(.35, .85)*small, seed*10+i) for i in range(k)])
    else:
        k = max(2, round((1-share)*L*1.6))
        g = top-shapely.union_all([mason.blob(R.uniform(0, L), base+R.uniform(.0, high-base), R.uniform(.5, 1.2), R.uniform(.3, .8), seed*10+i) for i in range(k)]+[mason.blob(L*(i+.5)/5, base+.1, L/7, R.uniform(.35, .8), seed*10+50+i) for i in range(5)])
    g = shapely.simplify((g & top)-open_, .012)
    pa, pb = o[:2], (o+u*L)[:2]
    mason.coat(m, pa, pb, g, foot, .04, PLASTER, lambda P: np.array([.92, .88, .82])*(1. if share > .2 else .66)*(.84+.16*np.sin(P[:, 0]*5+P[:, 1]*5+P[:, 2]*7))[:, None]*(.72+.28*np.clip((P[:, 2]-tide-.2)/1.2, 0, 1))[:, None])
    for s0, s1, h0, h1 in holes:
        if h1 > at((s0+s1)/2)-.12:          # the wall is broken down below this opening's head: there is nothing to span
            continue
        mason.arch(m, o+u*(s0+s1)/2+Z*(foot+h1), (s1-s0)/2+.02, .16, .27, .20, .035, max(7, 2*round((s1-s0)/.18)+1), n, mason.CLAYS, lambda P: mason.RED[0]*.86*_weather(P, tide), seed+int(s0*7), False, e=.007)
        craft.member(m, o+u*(s0-.02)+Z*(foot+h1+.02)-n*.14, o+u*(s1+.02)+Z*(foot+h1+.02)-n*.14, .26, .12, WOOD, "beam0", col=.55, seed=seed)
        if h0 > .3:
            craft.member(m, o+u*(s0-.12)+Z*(foot+h0-.06)-n*.10, o+u*(s1+.12)+Z*(foot+h0-.06)-n*.10, .36, .13, STONE, "all", col=.88, seed=seed, arris=.02)
    clear = lambda s, h: h+foot > tide-.2 and h < at(s)-.08 and .4 < s < L-.4 and not open_.contains(shapely.Point(s, h)) and not g.contains(shapely.Point(s, h))
    worn = shapely.union_all([mason.blob(R.uniform(.5, L-.5), base+R.uniform(.1, high-base), R.uniform(.5, 1.1), R.uniform(.2, .5), seed*20+i) for i in range(7)])
    mason.laid(m, pa, pb, foot+base-.2, foot+high-.05, keep=lambda s, h: worn.contains(shapely.Point(s, h+base-.2)) and clear(s, h+base-.2) and R.random() < .75, bed=False, seed=seed, col=lambda P: _weather(P, tide))
    for i in range(int(L*1.3)):          # and those that lie loose where it broke off
        s = R.uniform(.5, L-.5)
        mason.stone(m, V(*a, 0)+u*s+n*R.uniform(-.12, .14)+Z*(foot+min(at(s-.1), at(s+.1))-.02), (R.uniform(.12, .24), .11, .075), math.atan2(u[1], u[0])+R.uniform(-.5, .5), 0, mason.CLAYS, R.choice(mason.RED)*R.uniform(.7, 1.), seed*30+i)


def villa(w=7.2, l=9.6, foot=-3.6, heads=(1.6, 2.4, 1.0, .4), doors=(), wins=(), tide=0., seed=0, mat=PLASTER, roof=None, floor=None, coats=None):
    """The upper storey of a drowned villa about its middle, walls from `foot` (the ground) to broken heads: heights over z = 0 at its four corners from the south-west round. doors: (edge, at, sill z, wide, high);
    wins: the same. roof: (from, to) shares of the length where the tiles still lie. floor: the height of a floor that still lies in it.
    coats: the walls are brick, and this share of their plaster is still on, in torn sheets with a thick lip; each opening then has its own low arch of brick."""
    m = Mesh()
    P = [(-w/2, -l/2), (w/2, -l/2), (w/2, l/2), (-w/2, l/2)]
    R = chance(("villa", seed))
    for i in range(4):
        a, b = P[i], P[(i+1) % 4]
        h0, h1 = heads[i]-foot, heads[(i+1) % 4]-foot
        L = math.dist(a, b)
        H = [(e[1]-e[3]/2, e[1]+e[3]/2, e[2]-foot, e[2]-foot+e[4]) for e in (*doors, *wins) if e[0] == i]
        bite = R.uniform(.35, .65)
        T = thick(m, a, b, foot, [(0, h0), (bite, (h0+h1)/2-R.uniform(.2, 1.0)*(roof is None)), (1, h1)], H, mat if coats is None else BRICK, tide=tide, seed=seed*5+i, sills=coats is None or floor is not None, stepped=floor is not None and i==1)
        if coats is not None:
            _dress(m, a, b, foot, T, H, coats, tide, seed*5+i)
        for k in range(int(min(h0, 7.)/.42)):          # the corner's own stones, long and short by turns
            z = foot+.42*k
            if z > -1.3 or k == 0:
                hi = .42 if z > -1.3 else 2.2
                mason.dressed(m, (a[0], a[1], z+hi/2), (1, 0, 0), (0, 1, 0), Z, ((.66, .50)[(k+i) % 2], (.50, .66)[(k+i) % 2], hi+.002), col=lambda P: _weather(P, tide+.1)*np.array([.70, .62, .52]), seed=seed*90+i*20+k, rough=.014, round_=20., n=3)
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
                if floor is not None:
                    # A section of surviving roof. Build each course with
                    # an exposed lip, and cover the underside in boards
                    # whose grain follows the ridge.
                    slope = (t-f)/L
                    along = V(0,1,0)
                    courses = max(1,round(L/.32))
                    columns = max(1,round((b-a)/.25))
                    for j in range(courses):
                        u,v = j*L/courses,(j+1)*L/courses
                        for half in (.25,.75):
                            centre = f+slope*(u+(v-u)*half)-Z*.066
                            craft.member(m,centre+a*along,centre+b*along,
                                         (v-u)*.502,.067,WOOD,"board1",
                                         up=unit(V(s*slope[2],0,abs(slope[0]))),
                                         arris=.004,col=.67+.06*((k+j)%3),seed=j+k*31)
                        for h in range(columns):
                            y = a+(b-a)*h/columns
                            Y = a+(b-a)*(h+1)/columns
                            x0,x1 = (y,Y) if s>0 else (Y,y)
                            A,B = [f+along*x+slope*u+Z*.041 for x in (x0,x1)]
                            D,C = [f+along*x+slope*v+Z*.009 for x in (x0,x1)]
                            shade = .76+.066*((h*3+j*7+k)%5)
                            m.quad(TILE,A,B,C,D,[(x/4,z/4) for x,z in ((x0,u),(x1,u),(x1,v),(x0,v))],shade)
                            m.quad(TILE,A-Z*.046,B-Z*.046,B,A,col=shade*.64)
                            # The raised rolled joint is only one tile long.
                            rib = along*s*.027+Z*.029
                            edge = along*s*.052
                            for left,right in ((0,rib),(rib,edge)):
                                m.quad(TILE,A+left,A+right,D+right,D+left,
                                       [(0,0),(.016,0),(.016,.08),(0,.08)],shade*.93)
                    if k == 0:
                        craft.member(m, f+V(0,a,-.04), t+V(0,a,-.04), .13,.16,WOOD,"beam1",seed=seed)
                else:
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
    c = lambda z: np.array([1., .95, .86]) if tide is None or z > tide+.2 else np.array([.56, .50, .36])
    if not fallen:
        m.box(WHITE, (0, 0, foot), (r*3, r*3, .30-foot*0+.1), col=c(foot))
        z = foot+.40
        craft.turned(m, (0, 0, z), Z, [(0, r*1.35), (.07, r*1.4), (.12, r*1.2), (.18, r*1.02)], st, "all", sides=14, col=c(z))
        z += .18
        for k in range(n):
            h = high/n
            w = r*(1-.12*z/high)
            o, q, e = (R.uniform(-.015, .015), R.uniform(-.015, .015), z), R.uniform(.88, 1.02), 0 if tide is None else tide+.2-z
            prof = [(0, w*.95), (.03, w), (h-.03, w*.985), (h-.002, w*.94)]
            if True:          # chipped stone at its own grain; the water's line is in its colour
                line = -9. if tide is None else tide+.2
                skin = lambda P, q=q: np.where((P[:, 2] > line+.06*np.sin(P[:, 0]*19+P[:, 1]*13))[:, None], np.array([1., .95, .86]), np.array([.52, .50, .38]))*q*(1-.22*np.clip(1-np.abs(P[:, 2]-line)/.25, 0, 1))[:, None]
                mason.drum(m, o, w, w*.985, h-.004, skin, seed*13+k, 7 if broken and k == n-1 else 5)
            elif .06 < e < h-.06:          # the drum the water stands at: slimed below, pale above
                craft.turned(m, o, Z, [*prof[:2], (e-.03, w*.997), (e, w*1.004)], st, "all", sides=14, col=c(z)*q, cap=False)
                craft.turned(m, o, Z, [(e-.002, w*.997), *prof[2:]], st, "all", sides=14, col=c(z+h)*q, cap=k == n-1)
            else:
                craft.turned(m, o, Z, prof, st, "all", sides=14, col=c(z)*q, cap=k == n-1)
            z += h
        if not broken:
            craft.turned(m, (0, 0, z), Z, [(0, r*.9), (.05, r*1.0), (.16, r*1.35), (.22, r*1.4)], st, "all", sides=14, col=1.)
            for k, (q, h, d) in enumerate(((2.86, .085, .215), (3.10, .075, .298))):          # its slab, in two beds
                mason.dressed(m, (.008*k, -.01*k, z+d+h/2), (1, 0, 0), (0, 1, 0), Z, (r*q, r*q, h), col=(1.5, 1.42, 1.28), seed=seed*7+k, n=5, rough=.035, round_=16., back=True)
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


def _weather(P, tide=0., top=None, soot=.80):
    """How an old face of brick or stone darkens: slime under the tide line and in tongues above it, soot under what stands out at `top`, and no two square metres of one tone."""
    P = np.asarray(P, float).reshape(-1, 3)
    s = P[:, 0]+P[:, 1]*.83
    w = np.sin(s*1.9+P[:, 2]*.7)*.5+np.sin(s*.77-P[:, 2]*1.6+2.)*.5
    c = green(P, tide+.30+.30*w)*(.90+.10*np.sin(s*2.7+1.3*P[:, 2]+np.sin(P[:, 2]*2.1)))[:, None]
    if top is not None:
        c = c*(soot+(1-soot)*np.clip((top-P[:, 2])/.8, 0, 1))[:, None]
    return np.clip(c, 0, 1)


def buttress(m, x, y, low, high, w=.88, d=.45, ring=False, seed=0, plain=False):
    """A pier against a wall's face at y, its middle at x: a foot of white stone in courses with a splay, a shaft of brick with stone let into its corners, and a weathered cap.
    plain: the shaft all brick, and its cap one thick stone with a drip under it, a dressed border round its face, chisel strokes across it and a slope back to the wall."""
    R = chance(("buttress", seed, round(x, 1)))
    m.box(WHITE, (x, y-.33, low), (w+.16, .66, -.45-low), col=(.50, .60, .46))
    for k in range(3):
        z = -.45+.34*k
        c = lambda P: _weather(P, .1)
        if k % 2:
            mason.stone(m, (x, y-.32, z), (w+.18, .66, .34), 0, 0, STONE, c, seed*9+k, .02)
        else:
            for s in (-1, 1):
                mason.stone(m, (x+s*(w+.18)/4, y-.32, z), ((w+.18)/2-.012, .66, .34), 0, 0, STONE, c, seed*9+k*3+s, .02)
    z0, z1 = .57, high
    m.box(BRICK, (x, y-d/2+.02, z0), (w-.03, d, z1-z0), col=.88)
    n = max(2, round((z1-z0)/.46))
    for k in range(0 if plain else n):          # a long stone and a short one by turns, let into each corner
        z = z0+(z1-z0)*(k+R.uniform(.3, .6))/n
        for s in (-1, 1):
            q = R.uniform(.20, .34)
            mason.stone(m, (x+s*(w/2-q/2+.012), y-d/2-.012, z), (q, d+.03, .21), 0, 0, STONE, R.uniform(.80, .98), seed*50+k*2+s, .02)
    if plain:
        capstone(m, x, y, z1, w, d, seed)
    else:
        mason.laid(m, (x-w/2+.02, y-d+.02), (x+w/2-.02, y-d+.02), z0, z1, keep=lambda s, h: R.random() < .30, bed=False, seed=seed, proud=.016)
    for _ in range(0 if plain else 1):
      craft.member(m, (x-w/2-.10, y-d/2-.03, z1+.06), (x+w/2+.10, y-d/2-.03, z1+.06), d+.20, .13, STONE, "all", arris=.02, col=.98, seed=seed)
    f, b = y-d-.05, y+.02
    P = [V(x-w/2-.02, f, z1+.12), V(x+w/2+.02, f, z1+.12), V(x+w/2+.02, b, z1+.46), V(x-w/2-.02, b, z1+.46)]          # its cap leans back into the wall
    if not plain:
        mason.block(m, P, [V(p[0], p[1]+.02, z1+.10) for p in P], STONE, .02, .92, seed)
    if ring:
        mason.stone(m, (x, y-d-.005, 2.42), (.30, .06, .30), 0, 0, STONE, .82, seed+3, .03)
        craft.rope(m, [V(x+.15*math.sin(a), y-d-.07-.02*math.cos(a), 2.43+.15*math.cos(a)) for a in np.linspace(0, 2*math.pi, 13)], .024, IRON, "bar", sides=6, tail=False, col=.75)
        craft.pin(m, V(x, y-d+.02, 2.59), V(x, y-d-.10, 2.59), .032, IRON, "bar")
    m.solid((x, y-d/2, (low+high)/2), (w, d, high-low))


def capstone(m, x, y, z, w, d, seed=0, col=(1.12, 1.0, .86)):
    """The cap of a pier at height z: one stone, wider than the brick, its face worked by a chisel inside a smooth border, its top cut to a slope that throws the rain off."""
    R = chance(("capstone", seed, round(x, 1)))
    col = np.array(col)*R.uniform(.88, .96)
    craft.member(m, (x-w/2-.05, y-d/2-.02, z+.03), (x+w/2+.05, y-d/2-.02, z+.03), d+.10, .07, STONE, "all", arris=.014, col=col*.74, seed=seed)          # the drip's shadowed course
    X, f, lo, hi = w/2+.13, y-d-.12, z+.065, z+.345
    q = lambda a, h, o=0.: V(x+a, f+o, h)
    e = .045
    F, I = [q(-X, lo), q(X, lo), q(X, hi), q(-X, hi)], [q(-X+e, lo+e, .016), q(X-e, lo+e, .016), q(X-e, hi-e, .016), q(-X+e, hi-e, .016)]
    O = [q(-X+e, lo+e), q(X-e, lo+e), q(X-e, hi-e), q(-X+e, hi-e)]
    for i in range(4):
        j = (i+1) % 4
        m.quad(WHITE, F[i], F[j], O[j], O[i], None, col)
        m.quad(WHITE, O[i], O[j], I[j], I[i], None, col*(.95 if i == 0 else .55))
    n = 13          # strokes of the chisel, aslant
    for k in range(n):
        a, b = -X+e+(2*X-2*e)*k/n, -X+e+(2*X-2*e)*(k+1)/n
        mid = (a+b)/2+R.uniform(-.008, .008)
        p = [(a, 0), (mid, .012), (b, 0)]
        for (a0, o0), (a1, o1), t in zip(p, p[1:], (.80, 1.0)):
            m.quad(WHITE, q(a0, lo+e, .016-o0), q(a1, lo+e, .016-o1), q(a1, hi-e, .016-o1), q(a0, hi-e, .016-o0), None, col*t*R.uniform(.92, 1.04))
    b, top = y+.02, z+.60
    B = [V(x-X, b, lo), V(x+X, b, lo), V(x+X, b, top), V(x-X, b, top)]
    m.quad(WHITE, F[1], B[1], B[2], F[2], None, col*.84)
    m.quad(WHITE, B[0], F[0], F[3], B[3], None, col*.84)
    m.quad(WHITE, F[0], B[0], B[1], F[1], None, col*.45)
    m.quad(WHITE, F[3], F[2], B[2], B[3], None, col*1.06)


def bay(w=4.8, high=4.4, low=-3.0, quay=1.2, depth=6., arch=2.6, lower=True, upper=True, seed=0, back=False, doorleaf=True, plain=False):
    """One bay of the Company's arcade along x, its front at y = 0 looking to -y, its road-roof at z = high. A round arch in two orders, white stone outside and brick within, over a door on
    the quay (z = quay). Under it a second arch goes down through the water to the harbour floor (z = low), its crown out of the water. The bay's own wall is .9 back, and a pier stands at x = 0."""
    m = Mesh()
    r = chance(("bay", seed))
    s0 = (w-arch)/2
    f = mesh.Face(V(0, 0, low), V(w, 0, low), V(0, 0, high), V(w, 0, high))
    f.u0 = seed*1.73
    H = lambda z: z-low
    spring, lsp, lri = quay+1.60, -.62, 1.20
    up = [(s0+arch, H(quay)), *arc(arch, H(spring), 1.0, 12, s0), (s0, H(quay))][::-1] if upper else None
    lo = [(s0+arch, 0.), *arc(arch, H(lsp), lri, 12, s0), (s0, 0.)][::-1] if lower else None
    ops = [o for o in (up, lo) if o]
    import shapely
    g = shapely.box(0, 0, w, H(high))
    for o in ops:
        g = g-Polygon(o)
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(g, .85))):
        c = np.array(shapely.orient_polygons(t).exterior.coords)[:3]
        P = f.at(c[:, 0], c[:, 1])
        m.tris(BRICK, P, f.uv(c[:, 0], c[:, 1], BRICK)*1.4, _weather(P, .1, high-.3), None)          # courses of the size of the piers' own
    for o in ops:
        under = o is lo
        for (a, b), (c, d) in zip(o, o[1:]):          # the arch's thickness
            P = f.at(np.array([a, c, c, a]), np.array([b, d, d, b]), np.array([0, 0, -.9, -.9]))
            n = np.cross(P[1]-P[0], P[3]-P[0])
            mid = f.at(np.array([w/2]), np.array([(H(quay)+1.2) if not under else .9]), np.array([-.45]))[0]
            if n @ (mid-P.mean(0)) < 0:
                P = P[::-1]
            m.quad(BRICK, *P, None, np.clip(green(P, 0.)*np.where(P[:, 1] > .5, .52, .80)[:, None], 0, 1))
        z = lsp if under else spring
        c = lambda P: _weather(P, .05)
        mason.arch(m, (w/2, 0, z), arch/2, lri if under else 1.0, .30, .34, .10, 13, col=c, seed=seed*3+under)
        for x in (s0-.02, s0+arch+.02):          # its springers, and the stones of its jambs
            craft.member(m, V(x-.27, -.05, z-.10), V(x+.27, -.05, z-.10), .34, .18, STONE, "all", col=np.array([.6, .66, .54]) if under else .98, arris=.02)
        if not under:
            for s in (-1, 1):
                x = w/2+s*(arch/2+.15)
                for k in range(4):
                    q = (.42, .28)[(k+(s > 0)) % 2]
                    h = (spring-.20-quay)/4
                    mason.stone(m, (x+s*(q-.30)/2, .13, quay+h*k), (q, .40, h-.010), 0, 0, STONE, r.uniform(.82, 1.0), seed*40+k*2+(s > 0), .015)
            a2 = arch/2-.15          # the second order, of brick, a hand inside the first
            mason.arch(m, (w/2, .36, spring), a2, .85, .17, .22, 0., 21, stock=mason.CLAYS, col=mason.RED[0]*.9, seed=seed+7, key=False, e=.008, joint=None)
            for s in (-1, 1):
                x = w/2+s*(a2+.085)
                m.box(BRICK, (x, .47, quay), (.19, .22, spring-quay), col=.74)
    if upper:          # the wall behind the arch: brick, its door under a low arch
        y = .9
        fb = mesh.Face(V(s0-.02, y, quay), V(s0+arch+.02, y, quay), V(s0-.02, y, quay+3.), V(s0+arch+.02, y, quay+3.))
        d = (arch+.04-1.3)/2
        parts.walled(m, fb, BRICK, holes=[[(d, 0), (d+1.3, 0), (d+1.3, 2.15), (d, 2.15)]] if doorleaf else (), tint=lambda P: np.ones((len(P), 3))*(.60, .57, .54), lay=parts.Lay(fb, BRICK, crest=False))
        if doorleaf:
            for x in (d, d+1.3):
                craft.member(m, V(s0-.02+x, y-.03, quay), V(s0-.02+x, y-.03, quay+2.16), .14, .20, WOOD, "beam0", col=.80)
            craft.member(m, V(s0-.02+d-.10, y-.04, quay+2.2), V(s0-.02+d+1.40, y-.04, quay+2.2), .20, .15, WOOD, "beam1", col=.80)
    for x0, x1, z0, z1 in ((0, s0, low, high), (s0+arch, w, low, high), (s0, s0+arch, lsp+lri, quay-.02), (s0, s0+arch, quay+2.9, high)):
        m.solid(((x0+x1)/2, .45, (z0+z1)/2), (x1-x0, .9, z1-z0))
    if lower:          # over the swimmers' door the arch is walled up, dark and wet
        z0 = low+2.40
        P = [V(s0, .84, z0), V(s0+arch, .84, z0), V(s0+arch, .84, .62), V(s0, .84, .62)]
        m.quad(BRICK, *P, None, (.20, .24, .19))
        m.solid((w/2, .9, (z0+.6)/2), (arch, .12, .6-z0))
    if upper:
        m.solid((w/2, 1.05, quay+1.5), (arch, .3, 3.))
        m.solid((w/2, .4, quay-.1), (arch, 1., .2))
        m.quad(WHITE, V(s0, -.02, quay), V(s0+arch, -.02, quay), V(s0+arch, .95, quay), V(s0, .95, quay), None, .9)
    for z, o, h in ((high-.12, .15, .16), (quay-.12, .10, .20)):          # courses of cut stone, no two of one length
        X = np.r_[0, np.sort([w*(i+r.uniform(-.2, .2))/5 for i in range(1, 5)]), w]
        for i, (a, b) in enumerate(zip(X, X[1:])):
            craft.member(m, V(a+.004, -o/2+.06, z), V(b-.004, -o/2+.06, z), .24+o*r.uniform(.85, 1.1), h, STONE, "all", col=r.uniform(.84, 1.), seed=i, arris=.016)
    n = 16
    for i in range(n):          # a course of bricks on end, every other one out, carries the upper one
        x = w*(i+.5)/n
        q = [V(x-.055, -.085, high-.36), V(x+.055, -.085, high-.36), V(x+.055, -.085, high-.20), V(x-.055, -.085, high-.20)]
        mason.block(m, q, [p+V(0, .085, 0) for p in q], mason.CLAYS, .008, r.choice(mason.RED)*r.uniform(.72, .95), i, (1, 1, 0, 1))
    R2 = chance(("proud", seed))
    P_ = Polygon(up).buffer(.45) if up else Polygon()
    L_ = Polygon(lo).buffer(.40) if lo else Polygon()
    patch = shapely.unary_union([mason.blob(R2.uniform(.4, w-.4), H(R2.uniform(.4, high-.6)), R2.uniform(.4, .9), R2.uniform(.2, .5), seed*9+i) for i in range(5)])-P_-L_
    keep = lambda s, h: h > .1 and h < high-.45 and not (abs(h-quay+.12) < .16) and .45 < s < w-.45 and patch.contains(shapely.Point(s, h-low)) and R2.random() < .72
    plain or mason.laid(m, (0, 0), (w, 0), 0., high-.4, keep=lambda s, h: keep(s, h), bed=False, seed=seed, proud=.018, col=lambda P: _weather(P, .1))
    buttress(m, 0, 0, low, high-.95, ring=True, seed=seed, plain=plain)
    m.quad(WHITE, V(0, -.1, high), V(w, -.1, high), V(w, depth, high), V(0, depth, high), None, .88)          # the road on its roof, and its parapet
    m.solid((w/2, depth/2, high-.15), (w, depth+.1, .3))
    P = lambda x0, x1, y, z0, z1: [V(x0, y, z0), V(x1, y, z0), V(x1, y, z1), V(x0, y, z1)]
    m.quad(BRICK, *P(0, w, -.14, high-.02, high+.62), None, .86)
    m.quad(BRICK, *P(0, w, .10, high, high+.62)[::-1], None, .9)
    X = np.r_[0, np.sort([w*(i+r.uniform(-.2, .2))/6 for i in range(1, 6)]), w]
    for i, (a, b) in enumerate(zip(X, X[1:])):          # its coping, stone by stone, one of them slipped
        t = r.uniform(-.012, .012)
        craft.member(m, V(a+.005, -.02+t, high+.68), V(b-.005, -.02-t, high+.68+t*.5), .40*r.uniform(.94, 1.04), .13, STONE, "all", arris=.022, col=r.uniform(.84, 1.02), seed=i)
    m.solid((w/2, -.02, high+.37), (w, .3, .74))
    if back:
        m.quad(BRICK, V(w, depth, low), V(0, depth, low), V(0, depth, high), V(w, depth, high), None, .8)
        # A closed exterior has its rooms in a separate cell. Carry the
        # backing from just beyond the leaves to the rear face so a swimmer
        # cannot slip into the undrawn space behind the arcade.
        rear = min(1., depth-.3)
        m.solid((w/2, (depth+rear)/2, (low+high)/2), (w, depth-rear, high-low))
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
    import shapely.affinity
    from lite import cover
    m = Mesh()
    y0, y1 = -l/2, l/2

    def stained(P):          # rust and soot run down the white stone, and its foot drinks
        t = np.arctan2(P[:, 2]-spring, np.abs(P[:, 0]))*2.2+P[:, 1]
        k = np.clip(.5+.5*np.sin(t*5.1+1.3*np.sin(P[:, 2]*3.7+P[:, 0]))+.35*np.sin(t*13+P[:, 2]*9), 0, 1)[:, None]
        foot = np.clip(1-(P[:, 2]-floor)/.7, 0, 1)[:, None]*(P[:, 2:3] > floor-.1)
        return (1-k*np.array([.20, .30, .42]))*(1-foot*np.array([.50, .34, .55]))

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
        if not well:          # a row of its own for the damp at the foot
            ring = [ring[0], (-w/2, z0+.55), *ring[1:-1], (w/2, z0+.55), ring[-1]]
        d = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(ring, ring[1:])])]
        P = np.array([[V(x, y, z) for x, z in ring] for y in Y])
        UV = np.array([[(y/4, q/4) for q in d] for y in Y])
        C = green(P.reshape(-1, 3), tide).reshape(P.shape)*np.array([.90, .86, .82])
        if not well:
            C = C*(1-np.clip(1-(P[..., 2:3]-z0)/.5, 0, 1)*np.array([.58, .40, .56]))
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
                # The spandrel above the curve is concave. Face the stair
                # from both ends and carry the bed joints through to the wall.
                for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(Polygon(q))):
                    xz = np.asarray(shapely.orient_polygons(tri).exterior.coords)[:3]
                    if y == y2:
                        xz = xz[::-1]
                    pts = np.column_stack((xz[:,0], np.full(3,y), xz[:,1]))
                    m.tris(BRICK, pts, xz/4, green(pts,tide)*.79, None)
            z = ring[k][1]
            m.quad(BRICK, V(x, y3, z), V(x, y2, z), V(x, y2, floor), V(x, y3, floor), None, .62)
            wet = np.array([.34, .38, .33])          # wet, and some of its bricks stand out
            m.quad(BRICK, V(-w/2, y2, spr), V(-w/2, y3, spr), V(-w/2, y3, floor), V(-w/2, y2, floor), None, wet)
            R3 = chance(("well", seed))
            mason.laid(m, (-w/2, y3), (-w/2, y2), spr, floor-.21, keep=lambda s, h: R3.random() < .5, bed=False, seed=seed, col=wet*1.7)
        for y in ribs:          # ribs of white stone
            for (a, b), (c, e) in zip(ring, ring[1:]):
                if open_(min(a, c), y) and max(b, e) > spr:
                    continue
                if not well:
                    continue
                craft.member(m, V(a*.985, y, b-.03 if b > spr else b), V(c*.985, y, e-.03 if e > spr else e), .30, .12, STONE, "all", up=(0, 1, 0) if False else unit(V(-(a+c)/2, 0, spr-(b+e)/2+.01)), arris=0, col=np.clip(green(np.array([[0, 0, (b+e)/2]]), tide)[0], 0, 1)*.95, ends=(False, False))
            if not well:          # the upper ones are seen from a step away: stone by stone, up the wall and over
                path = [V(-w/2, y, z0), V(-w/2, y, spr), *[V(-w/2*math.cos(a), y, spr+ris*math.sin(a)) for a in np.linspace(0, math.pi, 41)[1:-1]], V(w/2, y, spr), V(w/2, y, z0)]
                mason.stones(m, path, lambda p: V(-p[0], 0, max(0., spr-p[2])*(p[2] > spr)+min(0., spr-p[2])*2.) if abs(p[0]) > .01 else V(0, 0, -1), .31, .115, .40, lambda P: np.clip(green(P, tide), 0, 1)*np.array([.84, .81, .76])*stained(P), seed=int(y*9)+50, n=5, gap=.014, rough=.042, round_=18., stock=trove.PITTED)
        return ring
    top = shell_(floor, floor+spring, rise, -9)
    line = np.array(top, float)          # the bricks by the door and along the walls stand out of their joints
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]

    def face(s_, h_):
        x_, z_ = np.interp(h_, run, line[:, 0]), np.interp(h_, run, line[:, 1])
        dx, dz = (np.interp(h_+.06, run, line[:, k])-np.interp(h_-.06, run, line[:, k]) for k in (0, 1))
        n_ = np.stack([dz, 0*dx, -dx], -1)
        return np.stack([x_, s_, z_], -1), n_/np.linalg.norm(n_, axis=-1, keepdims=True)

    def share(s_, h_):
        up = min(h_, run[-1]-h_)          # how far up its own wall
        return max(0., 1.07-.20*max(0., s_+3.4))*(1. if up < 2.0 else .5)*(1. if s_ > y0+.45 else .3)
    bloom = lambda s_, h_: math.sin(s_*2.3+1.1*math.sin(h_*3.))+math.sin(h_*3.7+s_*.6+1.) > 1.72 and .5 < min(h_, run[-1]-h_) or -2.35 < s_ < -1.55+.3*math.sin(h_*9) and 1.75+.25*math.sin(s_*11) < run[-1]-h_ < 2.5+.3*math.sin(s_*7)
    mason.proud(m, face, (y0+.02, .01, y1-.02, run[-1]-.01), share, col=np.array([.90, .86, .82]), seed=seed, washed=bloom)
    # The bloom follows the relief of the washed bricks above.
    for s in (-1, 1):
        m.solid((s*(w/2+.12), 0, floor+spring/2+.3), (.24, l, spring+.6))
        m.hull([V(s*w/2, y, floor+spring) for y in (y0, y1)]+[V(s*w*.33, y, floor+spring+rise*.76) for y in (y0, y1)]+[V(s*w/2+s*.2, y, floor+spring+rise) for y in (y0, y1)])
    m.solid((0, 0, floor+spring+rise+.05), (w, l, .2))
    g = shapely.box(-w/2, y0, w/2, y1)-shapely.box(*hatch)
    R = chance(("vault", seed))
    y = y0
    while y < y1-.02:          # each board split and hewn, its ends worn, its joints open and full of dirt, no two level
        b = min(R.choice((.16, .19, .23, .26, .31, .35))*R.uniform(.94, 1.06), y1-y)
        t = floor+R.uniform(-.007, .002)
        near = y < .6          # by the door, where every foot falls
        clear = hatch[1]-.01 < y+b/2 < hatch[3]+.01
        X = [hatch[2], w/2] if clear else [-w/2, w/2]
        cut = X[0]+(X[1]-X[0])*R.uniform(.25, .75)
        X = [X[0], cut, X[1]] if R.random() < (.9 if near else .7) else X
        for p, q in zip(X, X[1:]):
            c = R.choice((.46, .58, .66, .74, .84, .98))*R.uniform(.92, 1.08)*np.array([1., R.uniform(.90, 1.02), R.uniform(.78, 1.0)])
            gap = R.uniform(.012, .030) if near else .010
            ph = R.uniform(0, 6.3)
            joinery.plank(m, V(p+(.008 if p > X[0] else .002), y+b/2, t), V(q-(.008 if q < X[-1] else .002), y+b/2, t+R.uniform(-.004, .004)), b-gap, .06, WOOD, col=c, seed=R.randrange(9999), hewn=1.5 if near else 1.1, nails=2, split=.75 if near else .4, bevel=1., crack=True, bays=.85, rub=.007, row=f'board{R.randrange(4)}',
                           tone=lambda P, ph=ph: np.clip(.66+.62*np.exp(-((P[:, 0]-.25)/.95)**2)+.13*np.sin(P[:, 0]*3.1+ph)+.08*np.sin(P[:, 0]*8.3+2*ph), .45, 1.35))          # where feet go it is rubbed pale; by the walls it is black
            for x in (-1.35, -.45, .45, 1.35):          # a nail or two in every joist, its rust round it
                if near and p+.15 < x < q-.15:
                    for e in (-.30, .28):
                        o = V(x+R.uniform(-.012, .012), y+b/2+e*b+R.uniform(-.012, .012), t+.0075)
                        for z_, h_, k_ in ((.013, 0, (.34, .20, .13)), (.0075, .0008, (.07, .06, .055))):
                            m.quad(WOOD.mat, o+V(-z_, 0, h_), o+V(0, -z_, h_), o+V(z_, 0, h_), o+V(0, z_, h_), [(.5, .5)]*4, np.array(k_))
        y += b
    for s in (-1, 1):          # a tarred batten where the boards meet the brick
        for p, q in (((y0, hatch[1]), (hatch[3], y1)) if s < 0 else ((y0, y1),)):
            craft.member(m, V(s*(w/2-.022), p, floor-.022), V(s*(w/2-.022), q, floor-.022), .06, .07, WOOD, "beam1", arris=.014, col=.55, seed=int(p*7))
    m.quad(WOOD.mat, V(hatch[2], y0, floor-.09), V(w/2, y0, floor-.09), V(w/2, y1, floor-.09), V(hatch[2], y1, floor-.09), None, .12)
    for q in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
        m.hull([(*k, floor+z) for k in np.array(q.exterior.coords)[:-1] for z in (-.18, 0)])
    for y in np.arange(y0+.4, y1, 1.0):
        if not hatch[1] < y < hatch[3]:
            craft.member(m, V(-w/2, y, floor-.20), V(w/2, y, floor-.20), .16, .26, WOOD, "beam0", col=.7, seed=int(y*5))
    c = np.array(shapely.box(*hatch).exterior.coords)
    for a, b in zip(c, c[1:]):
        craft.member(m, V(*a, floor-.09), V(*b, floor-.09), .10, .22, WOOD, "beam1", col=np.array([.62, .54, .46]))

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
