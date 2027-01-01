"""What everything stands on and is reached by. All metres; a deck's top is z = 0 in its own metres.

    THE SNAP RULE. The grid is 2.4. A deck is 2.4 or 4.8 by 2.4 to 7.2, a walk 1.8 or 1.2 wide and 2.4 or 4.8 long, and all of them end
    square on the grid with a beam under the end, so any two meet edge to edge. Floors stand 2.4 apart (a step deck 1.2). A stair climbs
    1.2 in 1.2 or 2.4 in 2.4. A piece turns by 15 degrees about a post. Piles are a piece of their own, cut to the ground under them.
"""
import shapely
from shapely.geometry import Polygon, box

from stock import *  # noqa: F403
from stock import RIVER, REED, Mesh, V, Z, chance, cover, craft, math, np, unit, works, WOOD, COPPER, BEAST, beasts

G, RISE, THICK = 2.4, 2.4, .05
TIDE = .35                      # how far over still water the wood is dark


WARM = {"murkmire-coast": np.array([1., .80, .60]), "archon-harbour": np.array([1., .84, .66])}          # whose piles are of red wood, not grey


def pile(m, x, y, top, foot, r=.13, who=RIVER, water=0., lean=(0, 0), seed=0, cap=True, solid=True):
    """One pile from the ground at foot to its head at top; its water line is on it. top, foot and water in one frame."""
    R = chance((seed, round(x, 2), round(y, 2)))
    a, b = V(x+lean[0], y+lean[1], foot-.5), V(x+R.uniform(-.03, .03), y+R.uniform(-.03, .03), top)
    works.pole(m, a, b, r*R.uniform(.88, 1.12), who.wood, tide=water+TIDE, seed=R.randrange(999), sides=8, taper=.88, caps=(False, cap), col=WARM.get(who.id, 1.)*.88)
    if solid:
        m.hull([p+V(dx, dy, 0) for p in (a, b) for dx in (-r, r) for dy in (-r, r)])
    return b


def piles(points, foot, who=RIVER, water=-3., brace=True, r=.13, top=-.26, seed=0, rails=()):
    """The legs of a deck or a house: points (x, y), each down to foot (a number, or a function of x and y). brace: crossed poles tied
    between neighbours in a row. rails: pairs of points joined by a level pole."""
    m = Mesh()
    f = foot if callable(foot) else (lambda x, y: foot)
    P = [V(x, y, 0) for x, y in points]
    for i, p in enumerate(P):
        pile(m, p[0], p[1], top, f(p[0], p[1]), r, who, water, seed=(seed, i), cap=False)
    R = chance(("brace", seed))
    done = set()
    for i, p in enumerate(P):
        for j, q in enumerate(P):
            d = np.linalg.norm(q-p)
            if j <= i or d > 3.7 or min(abs(p-q)[:2]) > .3 or (i, j) in done:
                continue
            done.add((i, j))
            lo = max(f(p[0], p[1]), f(q[0], q[1]), water-.3)+.35
            if not brace or top-lo < 1.1 or R.random() < .30:
                continue
            o = np.cross(unit(q-p), Z)*r*1.05
            a, b = (p, q) if R.random() < .5 else (q, p)
            works.pole(m, a+o+Z*lo, b+o+Z*(top-.35), .055, who.wood, seed=R.randrange(999), sides=5, col=.8)
            if R.random() < .45:
                works.pole(m, b-o+Z*lo, a-o+Z*(top-.35), .055, who.wood, seed=R.randrange(999), sides=5, col=.75)
            craft.bind(m, b+Z*(top-.45), Z, r*1.15, 3, REED, .014, sides=6)
            craft.bind(m, a+Z*(lo+.12), Z, r*1.15, 3, REED, .014, sides=6)
    for a, b in rails:
        a, b = V(*a, top-.16), V(*b, top-.16)
        works.pole(m, a-unit(b-a)*.25, b+unit(b-a)*.25, .08, who.wood, seed=R.randrange(999), sides=6, col=.8)
    return m


def rail(m, line, who=RIVER, high=1.0, gaps=(), seed=0, every=2.0, kind="pole", base=0.):
    """A rail along points of a deck's edge, posts, top pole and a rope; gaps: shares (s0, s1) of metres along it left open."""
    R = chance(("rail", seed, len(line)))
    P = [V(*p, base) if len(p) == 2 else V(*p) for p in line]
    along = 0.
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm((b-a)[:2])
        cuts = [(max(0, s-along), min(L, e-along)) for s, e in gaps if s-along < L and e-along > 0]
        free, at = [], 0.
        for s, e in sorted(cuts):
            if s-at > .5:
                free.append((at, s))
            at = e
        if L-at > .5:
            free.append((at, L))
        for s, e in free:
            n = max(1, round((e-s)/every))
            Q = [a+(b-a)*((s+(e-s)*k/n)/L) for k in range(n+1)]
            for q in Q:
                h = high+R.uniform(.03, .16)
                works.pole(m, q-Z*.30, q+Z*h, .045, who.wood, seed=R.randrange(999), sides=6, col=.9)
                if who.trim == "spike":
                    craft.turned(m, q+Z*(h-.02), Z, [(0, .045), (.22, .004)], who.wood, "beam0", sides=5, col=1.15, cap=False)
                elif who.trim == "copper" and R.random() < .3:
                    tube(m, q+Z*(h-.10)+V(.06, 0, 0), R.uniform(.18, .34), R)
            for p, q in zip(Q, Q[1:]):
                works.pole(m, p+Z*high*.97-unit(q-p)*.12, q+Z*high*.95+unit(q-p)*.12, .038, who.wood, seed=R.randrange(999), sides=5, col=.95)
                craft.rope(m, craft.sag(p+Z*high*.52, q+Z*high*.52, .07, 4), .015, REED, sides=4, tail=False)
                craft.turns(m, p+Z*high*.96, Z, .11, .13, 2, .012, REED)
                m.solid((p+q)/2+Z*high/2, (np.linalg.norm(q-p), .10, high), math.atan2(*(q-p)[1::-1]))
        along += L
    return m


def tube(m, at, long, R, r=.018):
    """One copper chime on its cord, hung from `at`."""
    craft.rope(m, [at, at-Z*.10], .004, REED, sides=3, tail=False)
    craft.turned(m, at-Z*(.10+long), Z, [(0, r), (long, r)], COPPER, "bar", sides=6, col=R.uniform(.8, 1.2))


def deck(w=4.8, l=4.8, hole=None, who=RIVER, edges="", gaps=(), seed=0, worn=0., beams=True, rnd=False, along="x"):
    """A boarded deck w by l about its middle, its top at 0. hole: (x0, y0, x1, y1) or a radius at the middle, trimmed round. edges: the sides
    with a rail, letters of nsew. worn: the share of boards gone. rnd: round, w across. `box(...)`-sized collision, the hole left open."""
    m = Mesh()
    R = chance(("deck", w, l, seed))
    g = shapely.Point(0, 0).buffer(w/2, 6 if w < 8 else 8) if rnd else box(-w/2, -l/2, w/2, l/2)
    h = None if hole is None else shapely.Point(0, 0).buffer(hole, 4) if isinstance(hole, (int, float)) else box(*hole)
    q = g if h is None else g-h
    if worn:
        n = int(w*l*worn/.5)+1
        q2 = q
        for _ in range(n):
            y, x = R.uniform(-l/2, l/2), R.uniform(-w/2, w/2)
            q2 = q2-box(x-R.uniform(.3, 1.2), y-.16, x+R.uniform(.3, 1.2), y+.16)
        q = q2
    cover.boards_over(m, q, (1, 0) if along == "x" else (0, 1), 0., who.wood, .22, THICK, .95, (0, .06), seed=seed)
    if beams:          # joists across the boards, and a beam under each end
        span = np.linspace(-w/2+.09, w/2-.09, max(2, round(w/1.2)+1)) if along == "x" else np.linspace(-l/2+.09, l/2-.09, max(2, round(l/1.2)+1))
        for i, s in enumerate(span):
            line = shapely.LineString([(s, -l), (s, l)] if along == "x" else [(-w, s), (w, s)]) & (g if h is None else g-h)
            for p in shapely.get_parts(line):
                if p.length > .4:
                    (x0, y0), (x1, y1) = p.coords[0], p.coords[-1]
                    if i in (0, len(span)-1) or rnd:
                        craft.member(m, (x0, y0, -.17), (x1, y1, -.17), .13, .22, who.wood, f"beam{i % 2}", col=.86, seed=i)
                    else:
                        works.pole(m, (x0, y0, -.13), (x1, y1, -.13), .07, who.wood, seed=i+seed, sides=6, col=.75)
    if h is not None:          # the trimmer round the hole
        c = np.array(h.exterior.coords)
        for a, b in zip(c, c[1:]):
            if np.hypot(*(b-a)) > .25:
                craft.member(m, (*a, -.11), (*b, -.11), .07, .16, who.wood, "beam1", col=.9, seed=3)
    x, y = w/2-.07, l/2-.07
    side = dict(n=[(x, y), (-x, y)], s=[(-x, -y), (x, -y)], e=[(x, -y), (x, y)], w=[(-x, y), (-x, -y)])
    for e in edges:
        rail(m, side[e], who, gaps=[g_[1:] for g_ in gaps if g_[0] == e], seed=(seed, e))
    for p in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.simplify(g if h is None else g-h, .02))) if rnd or h is not None else [g]:
        c = np.array(p.exterior.coords)[:-1]
        m.hull([(*a, z) for a in c for z in (-.16, 0)])
    return m


def ring(r0, r1, who=RIVER, open_=(), seed=0, posts=8, edge=True):
    """A round deck with a round hole: about a post, a trunk or a hut. open_: angles (degrees from, to) where its rail is left out."""
    m = deck(2*r1, 2*r1, r0, who, seed=seed, rnd=True)
    if edge:
        n = max(10, round(2*math.pi*r1/1.5))
        A = np.linspace(0, 360, n+1)
        for a, b in zip(A, A[1:]):
            c = ((a+b)/2) % 360
            if not any(s <= c <= e or s <= c+360 <= e for s, e in open_):
                p, q = ([(r1-.09)*math.cos(math.radians(t)), (r1-.09)*math.sin(math.radians(t))] for t in (a, b))
                rail(m, [p, q], who, seed=(seed, a), every=3.)
    return m


def lookout(r0, r1, well, up=(0, 180), who=RIVER, seed=0):
    """A round deck r1 about a post of radius r0 that a wound stair comes up through: between the angles `up` (degrees) the deck begins at `well`, so that whoever climbs has the sky over his head, and the well has a rail of its own
    but for the last of it, where the stair is stepped off."""
    m = Mesh()
    a0, a1 = up
    P = [(0, 0)]+[(3*r1*math.cos(math.radians(a)), 3*r1*math.sin(math.radians(a))) for a in np.linspace(a0, a1, 13)]
    pt = shapely.Point(0, 0)
    q = pt.buffer(r1, 8)-pt.buffer(r0, 4)-(shapely.Polygon(P).buffer(0) & pt.buffer(well, 8))
    cover.boards_over(m, q, (1, 0), 0., who.wood, .22, THICK, .95, (0, .06), seed=seed)
    for i, s in enumerate(np.linspace(-r1+.25, r1-.25, 6)):
        for p in shapely.get_parts(shapely.LineString([(s, -3*r1), (s, 3*r1)]) & q):
            if p.length > .4:
                (x0, y0), (x1, y1) = p.coords[0], p.coords[-1]
                craft.member(m, (x0, y0, -.17), (x1, y1, -.17), .13, .22, who.wood, f"beam{i % 2}", col=.86, seed=i)
    at = lambda r, t: [r*math.cos(math.radians(t)), r*math.sin(math.radians(t))]
    for r, A in ((r1-.09, np.linspace(0, 360, 13)), (well+.06, np.linspace(a0, a1-42, 6))):
        for a, b in zip(A, A[1:]):
            rail(m, [at(r, a), at(r, b)], who, seed=(seed, r, a), every=3.)
    for a, b in zip(np.linspace(a0, a1, 10), np.linspace(a0, a1, 10)[1:]):          # the edge of the well
        craft.member(m, (*at(well, a), -.11), (*at(well, b), -.11), .07, .16, who.wood, "beam1", col=.9, seed=3)
    for p in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.simplify(q, .02))):
        c = np.array(p.exterior.coords)[:-1]
        m.hull([(*a, z) for a in c for z in (-.16, 0)])
    return m


def walk(l=4.8, w=1.8, who=RIVER, rails="", seed=0, worn=0., rise=0., sag=0.):
    """A plank walk along x from 0 to l, its boards across it. rails: n, s or both. rise: how much higher its far end is. It ends square on a beam."""
    m = Mesh()
    R = chance(("walk", l, w, seed, rise))
    H = lambda x: rise*x/l-sag*4*x/l*(1-x/l)
    n = round(l/.27)
    for i in range(n):
        if R.random() < worn:
            continue
        x = (i+.5)*l/n
        a, b = -w/2-R.uniform(0, .10), w/2+R.uniform(0, .10)
        z = H(x)-.022+R.uniform(-.006, .006)
        craft.member(m, (x, a, z), (x+R.uniform(-.02, .02), b, z+R.uniform(-.01, .01)), l/n-R.uniform(.012, .035), .044, who.wood, R.choice(works.BOARDS), arris=0 if i % 3 else .006, up=(0, 0, 1), col=R.uniform(.78, 1.1), seed=R.randrange(999))
    for y in (-w/2+.22, w/2-.22):
        works.pole(m, (0, y, H(0)-.125), (l, y, H(l)-.125), .075, who.wood, seed=R.randrange(999), sides=6, col=.8, taper=1.)
    for x in (.09, l-.09):
        craft.member(m, (x, -w/2-.05, H(x)-.27), (x, w/2+.05, H(x)-.27), .14, .16, who.wood, "beam0", col=.85, seed=int(x*7))
    for s in rails:
        y = (w/2-.05)*(1 if s == "n" else -1)
        rail(m, [(x, y, H(x)) for x in ((0, l) if not rise else (0, l/2, l))], who, seed=(seed, s))
    m.hull([(x, y, H(x)+z) for x in (0, l) for y in (-w/2, w/2) for z in (-.15, 0)])
    return m


def stair(rise=2.4, run=None, w=1.2, who=RIVER, rails="ns", seed=0, nosing=False, wharf=False):
    """A stair along x from the deck at 0 up to a deck `rise` higher at x = run (as long as it is high). Treads let into two strings."""
    run = run or rise
    m = Mesh()
    R = chance(("stair", rise, run, seed))
    n = max(3, round(rise/.24))
    for i in range(1, n):
        x, z = run*(i-.5)/n+.04, rise*i/n
        if wharf:
            left,right=-w/2-.04,w/2+.04
            if i%2: left,right=right,left
            craft.member(m,(x,left,z-.038),(x,right,z-.038),run/n+.05,.076,who.wood,
                         "board"+str(i%2),arris=.008,col=R.uniform(.77,1.1),seed=i+seed)
            for y in (-w/2+.06,w/2-.06):
                works.pole(m,(x,y,z-.104),(x,y,z+.004),.018,who.wood,sides=6)
        else:
            craft.member(m, (x, -w/2-.04, z-.03), (x, w/2+.04, z-.03+R.uniform(-.006, .006)), run/n+.05, .078, who.wood, R.choice(works.BOARDS), arris=.014, col=R.uniform(.8, 1.1), seed=i)
        m.solid((x, 0, z-.07), (run/n+.05, w, .14))
    if nosing:          # The upper deck ends at x=run, without a projecting board.
        depth = run/n-.048
        x = run-depth/2
        craft.member(m, (x, -w/2-.04, rise-.039), (x, w/2+.04, rise-.039), depth, .078, who.wood, "board1", arris=.009, col=.91, seed=seed)
        m.solid((x, 0, rise-.07), (depth, w, .14))
    d = V(run, 0, rise)
    if wharf:
        for i in range(1,n):
            x,z=run*(i-1)/n+.015,rise*i/n
            craft.member(m,(x,-w*.49,z-.027),(x,w*.49,z-.027),.026,.05,
                         who.wood,"beam"+str(i%2),arris=.006,seed=seed+i,col=.68+.033*i)
        for side in (-1,1):
            foot=V(0,side*(w/2+.03),0)
            for t in (.19,.34,.66,.81):
                works.pole(m,foot+d*t-Z*.21,foot+d*t+Z*.966,.048,who.wood,sides=7,seed=seed)
                craft.turns(m,foot+d*t+Z*.89,Z,.10,.11,3,.009,REED)
            works.pole(m,d*.042+foot+Z*.48,d*.96+foot+Z*.48,.043,who.wood,sides=7,taper=1.)
    for y in (-w/2+.05, w/2-.05):
        craft.member(m, V(-.05, y, -.12), d+V(-.05, y, -.12-.02), .09, .27, who.wood, "beam1", arris=.012, col=.85, seed=int(y*10)+seed)
    for s in rails:
        y = (w/2+.03)*(1 if s == "n" else -1)
        for t in (.06, .94) if rise < 1.5 else (.06, .5, .94):
            p = d*t+V(0, y, 0)
            works.pole(m, p-Z*.25, p+Z*1.0, .045, who.wood, seed=R.randrange(999), sides=6)
        works.pole(m, d*.02+V(0, y, .95), d*.98+V(0, y, .95), .038, who.wood, seed=R.randrange(999), sides=5, taper=1.)
        for t in (.06, .94):
            craft.turns(m, d*t+V(0, y, .93), Z, .11, .13, 2, .012, REED)
    return m


def ropewalk(l=9.6, w=1.2, drop=.9, who=RIVER, cut=None, seed=0):
    """A bridge of planks on four ropes along x from 0 to l, both ends at 0, sagging by drop. cut: the share of it still there, its end trailing down."""
    m = Mesh()
    R = chance(("rope", l, seed))
    H = lambda x: -drop*4*x/l*(1-x/l)
    n = round(l/.36)
    keep = 1. if cut is None else cut
    for i in range(n):
        x = (i+.5)*l/n
        if R.random() < .06 or x > keep*l:
            continue
        z, tilt = H(x), R.uniform(-.03, .03)
        craft.member(m, (x, -w/2, z-.02-tilt), (x, w/2, z-.02+tilt), .24*R.uniform(.7, 1.), .04, who.wood, R.choice(works.BOARDS), arris=0 if i % 2 else .006, col=R.uniform(.78, 1.12), seed=i)
        if i % 3 == 0:
            for s in (-1, 1):
                craft.rope(m, [(x, s*w/2, z-.03), (x+.02, s*(w/2+.10), z+.92)], .010, REED, sides=3, tail=False)
    for y, up, r in ((-w/2+.08, -.055, .028), (w/2-.08, -.055, .028), (-w/2-.10, .92, .024), (w/2+.10, .92, .024)):
        craft.rope(m, [(x, y*(1-.06*4*x/l*(1-x/l)), H(x)*(1 if up < 0 else .92)+up) for x in np.linspace(0, l*keep, max(4, round(12*keep)))], r, REED, sides=5)
    for x in (0,) if cut else (0, l):
        for s in (-1, 1):
            works.pole(m, (x, s*(w/2+.12), -.8), (x, s*(w/2+.12), 1.15), .085, who.wood, seed=int(x)+s, sides=7)
            craft.bind(m, (x, s*(w/2+.12), .90), Z, .085, 4, REED, .016)
    X = np.linspace(0, l*keep, 7)
    for a, b in zip(X, X[1:]):
        m.hull([(x, y, H(x)+z) for x in (a, b) for y in (-w/2, w/2) for z in (-.12, 0)])
        for s in (-1, 1):
            m.hull([(x, s*w/2+d, H(x)+z) for x in (a, b) for d in (0, .08*s) for z in (0, .9)])
    return m


def spiral(r0, high, wide=1.15, who=RIVER, turn=1., step=.24, start=0., seed=0, prop=True):
    """A stair wound round a post of radius r0, from 0 up to high, over `turn` turns, each tread pinned into the post and propped. Its rope rail is outside."""
    m = Mesh()
    R = chance(("spiral", high, seed))
    n = round(high/step)
    pts = []
    for i in range(1, n+1):
        a, z = start+turn*2*math.pi*(i-.5)/n, high*i/n
        d, t = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        go = 2*math.pi*turn/n*(r0+wide*.6)
        craft.member(m, d*(r0-.10)+Z*(z-.03), d*(r0+wide)+Z*(z-.03+R.uniform(-.012, .012)), go*1.12, .06, who.wood, R.choice(works.BOARDS), arris=.006, up=(0, 0, 1), col=R.uniform(.8, 1.12), seed=i)
        m.solid(d*(r0+wide/2)+Z*(z-.08), (wide, go*1.1, .16), a)
        if prop:
            works.pole(m, d*(r0-.03)+Z*(z-.60), d*(r0+wide*.72)+Z*(z-.06), .038, who.wood, seed=i, sides=5, col=.8, caps=(False, False))
        if i % 3 == 1 or i == n:
            p = d*(r0+wide-.05)+Z*z
            works.pole(m, p-Z*.15, p+Z*.98, .035, who.wood, seed=i+50, sides=5)
            pts.append(p+Z*.92)
    craft.rope(m, craft.smooth_path(pts, .5), .020, REED, sides=5)
    return m


def mooring(high=1.3, foot=-3., who=RIVER, seed=0):
    """A mooring post with its rope and, for a people that has one, its mark at the head. z = 0 is the deck it stands by."""
    m = Mesh()
    b = pile(m, 0, 0, high, foot, .15, who, foot+2., seed=seed)
    craft.bind(m, (0, 0, high-.32), Z, .140, 5, REED, .014, sides=10)
    head(m, b, .15, who, seed)
    return m


def head(m, at, r, who=RIVER, seed=0, s=1.):
    """What a people sets on a post's head: a cap of shell, a black spike, a ring of chimes, a turned rope."""
    R = chance(("head", seed))
    if who.trim == "spike":
        beasts.bone(m, [at-Z*.12, at+Z*.45*s+V(.04, 0, 0), at+Z*1.05*s+V(.20, .03, 0)], [r*.9, r*.55, .006], BEAST, "black", sides=6)
        craft.bind(m, at-Z*.06, Z, r*1.05, 4, REED, .018)
    elif who.trim == "shell":
        craft.turned(m, at-Z*.03, Z, [(0, r*1.35), (.05*s, r*1.45), (.14*s, r*1.0), (.20*s, r*.35), (.22*s, .01)], BEAST, "shell", sides=10)
    elif who.trim == "copper":
        for i in range(5):
            a = i*2*math.pi/5+R.random()
            tube(m, at-Z*.06+V(math.cos(a), math.sin(a), 0)*r*1.5, R.uniform(.2, .45), R)
        craft.rope(m, [at-Z*.05+V(math.cos(a), math.sin(a), 0)*r*1.5 for a in np.linspace(0, 2*math.pi, 11)], .018, REED, sides=4, tail=False)
    elif who.trim == "rope":
        craft.bind(m, at-Z*.12, Z, r, 6, REED, .024)
