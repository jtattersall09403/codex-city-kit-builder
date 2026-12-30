"""Fittings of brick, iron, wood and cord that are looked at from a step away: a stove and its pipe, a niche, a hoist, a padded seat, a carpet, a net thrown down, a catch under it, a packed crate.
hang.py gives the older names to some of them.

    fit.pipe(m, [(0, 0, 1), (0, 0, 2), (0, .4, 2.4)], .085)       # sheet iron in lengths, a gored elbow at each bend
    fit.carpet(1.3, 2.0)                                            # knotted in steps, fringed, lying on z = 0
    fit.netheap(1.0, .7, .35)                                       # a wet net where it was dropped, its head-rope and corks
All metres; what stands does so on z = 0, what is on a wall has its back at y = 0 and looks to -y."""
import mason
from stock import *  # noqa: F403
from stock import BEAST, COPPER, DYES, GOODS, IRON, REED, WHITE, WOOD, Mesh, V, Z, beasts, chance, craft, math, np, unit, wares

BLACKED = np.array([.60, .64, .68])          # iron that is blacked and used every day: no rust
RUST = np.array([1., .74, .56])
WET = [np.array(c) for c in ((.42, .36, .40), (.62, .40, .30), (.34, .38, .44), (.78, .58, .46), (.50, .44, .36), (.70, .66, .62))]          # mussel and clam, wet
SHELLS = [np.array(c) for c in ((1., .90, .78), (.86, .66, .54), (.74, .74, .72), (1., .78, .62), (.60, .52, .50))]
SOFT = craft.Stock("SrCloth", {"sail": (float(DYES.rows["sail"][0])*.72+float(DYES.rows["sail"][1])*.28, float(DYES.rows["sail"][0])*.45+float(DYES.rows["sail"][1])*.55)}, DYES.metres, "cloth")          # the middle of the undyed cloth: takes any dye as a tint


def rivet(m, p, n, r=.009, col=1.):
    """A flat round head on a face that looks along n. 8 triangles."""
    n = unit(n)
    a = unit(np.cross(n, V(.3, .5, .81)))
    b = np.cross(n, a)
    q = [p+(a*math.cos(t)+b*math.sin(t))*r for t in np.arange(4)*math.pi/2+.4]
    e = [p+(a*math.cos(t)+b*math.sin(t))*r*.55+n*r*.6 for t in np.arange(4)*math.pi/2+.4]
    u, v = .37, float(IRON.v("worn", .5))
    k = [(u, v), (u+.01, v), (u+.01, v+.004), (u, v+.004)]
    m.quad(IRON.mat, *e, k, col, [n]*4)
    for i in range(4):
        j = (i+1) % 4
        m.quad(IRON.mat, q[i], q[j], e[j], e[i], k, np.asarray(col)*.8, [unit(q[i]-p), unit(q[j]-p), n, n])


def pipe(m, path, r=.085, long=.44, col=RUST, sides=12, seed=0, seam=True):
    """A stove's pipe of rolled sheet along a path: each length slips over the next with a rolled lip and a ring of rivets, bends are cut in three gores."""
    R = chance(("pipe", seed))
    P = [V(*p) for p in path]
    pts, bend = [P[0]], [False]
    for i in range(1, len(P)-1):
        a, b = unit(P[i]-P[i-1]), unit(P[i+1]-P[i])
        t = min(1.7*r, .45*np.linalg.norm(P[i]-P[i-1]), .45*np.linalg.norm(P[i+1]-P[i]))
        if a @ b > .995:
            continue
        for k in range(4):
            s = k/3
            pts.append((P[i]-a*t)*(1-s)**2+P[i]*2*s*(1-s)+(P[i]+b*t)*s*s)
            bend.append(k < 3)
    pts.append(P[-1])
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        d, L = unit(b-a), np.linalg.norm(b-a)
        if bend[k]:
            craft.turned(m, a-d*.012, d, [(0, r*1.07), (.010, r*1.09), (.014, r*1.01), (L+.012, r*1.0)], IRON, "plate", sides, np.asarray(col)*R.uniform(.62, .9), False)
            continue
        n = max(1, round(L/long))
        for i in range(n):
            s = L/n*i
            c = np.asarray(col)*np.array([1., R.uniform(.88, 1.06), R.uniform(.80, 1.1)])*R.uniform(.72, 1.)
            craft.turned(m, a+d*s, d, [(0, r*1.05), (.006, r*1.10), (.016, r*1.10), (.022, r*1.045), (.050, r*1.04), (.054, r), (L/n, r*.985)], IRON, "plate", sides, c, False)
            f, x, y = craft.frame(a, b)
            for j in range(6):
                t = j*math.tau/6+.3
                o = x*math.cos(t)+y*math.sin(t)
                rivet(m, a+d*(s+.036)+o*r*1.035, o, .0075, .9)
            if seam:          # the fold where the sheet was closed
                o = x*math.cos(.9+i*.4)+y*math.sin(.9+i*.4)
                craft.member(m, a+d*(s+.055)+o*r*.985, a+d*(s+L/n-.01)+o*r*.975, .012, .010, IRON, "bar", arris=0, up=o, col=c*.9)


def collar(m, at, r, n=Z, wide=.16, col=RUST, sides=14):
    """The plate where a pipe goes through planks: a flange with its bolts, and a cone that sheds the wet."""
    n = unit(n)
    craft.turned(m, at, n, [(0, r+wide), (.008, r+wide), (.012, r+wide-.012), (.018, r+.05), (.075, r+.012), (.085, r+.002)], IRON, "plate", sides, np.asarray(col)*.8, False)
    f, x, y = craft.frame(at, V(*at)+n)
    for j in range(7):
        t = j*math.tau/7
        rivet(m, V(*at)+n*.012+(x*math.cos(t)+y*math.sin(t))*(r+wide*.72), n, .012, .9)


def ember(m, at, r, seed=0, hot=.5):
    """A burning lump: a broken stone of coal with the glow in its cracks and on its low side."""
    R = chance(("ember", seed))
    A = np.arange(6)*math.tau/6
    k = [[R.uniform(.72, 1.1) for _ in A] for _ in range(2)]
    G = [[V(*at)+V(r*q*w*math.cos(a+i*.4), r*q*w*math.sin(a+i*.4), z*r) for a, q in zip(A, k[i])] for i, (w, z) in enumerate(((.85, 0), (1., .55)))]
    top = V(*at)+Z*r*R.uniform(1.0, 1.3)
    u = lambda: [(R.random(), .22), (R.random(), .225), (R.random(), .23)]
    lit = lambda k_: np.array([1., .34, .06])*k_
    for j in range(6):
        i = (j+1) % 6
        m.quad("SrGlass", G[0][j], G[0][i], G[1][i], G[1][j], [(.1, .22), (.13, .22), (.13, .23), (.1, .23)], np.array([lit(1.)]*2+[lit(hot)]*2))
        t = np.array([G[1][j], G[1][i], top])
        if R.random() < hot*.55:
            m.tris("SrGlass", t, np.array(u()), np.array([lit(hot), lit(hot), lit(.25)]))
        else:
            m.tris("SrBeast", t, np.array([(.1, .3), (.12, .3), (.11, .31)])+R.random()*.1, np.full((3, 3), .20))


def stove(w=1.0, d=.62, h=.72, pipe_=2.4, bend=(0., .0), seed=0, brick="SrBrick", pot=False, through=None):
    """A brick stove: real courses round a fire mouth with a brick arch, coals on a grate behind it, a stone kerb and an iron plate with its lids. `fires`: the coals. through: where the pipe leaves
    the room at `pipe_`, the way that skin faces into the room: its plate is bolted there."""
    m = Mesh()
    R = chance(("stove", seed))
    half, foot, spring = .175, .13, .30
    y0 = -d/2
    dark = np.array([.30, .24, .20])
    for x in (-1, 1):
        m.box(brick, (x*(w/2+half)/2, 0, 0), (w/2-half, d, h), col=.52)
    m.box(brick, (0, 0, 0), (2*half, d, foot), col=dark, skip="b")
    m.box(brick, (0, d*.20, foot), (2*half, d*.60, h-foot), col=dark*.5)
    m.box(brick, (0, y0+.10, spring+.105), (2*half, .20, h-spring-.105), col=.50)
    for x in (-1, 1):          # its sides, blackened
        q = [V(x*half, y0, foot), V(x*half, y0+.22, foot), V(x*half, y0+.22, h*.6), V(x*half, y0, h*.6)]
        m.quad(brick, *(q if x < 0 else q[::-1]), None, dark*.8)
    gone = lambda s, z: not (abs(s-w/2) < half+.03 and foot-.02 < z < spring+.02 or ((s-w/2)/(half+.125))**2+((z-spring)/.235)**2 < 1 and z > spring-.02)
    soot = lambda P: np.clip(1-.62*np.exp(-((P[:, 0]/.26)**2+((P[:, 2]-spring-.12)/.20)**2))-.18*(P[:, 2] < .07), .2, 1)[:, None]*np.ones(3)
    mason.laid(m, (-w/2, y0), (w/2, y0), 0, h, gone, .072, .22, .020, .012, soot, seed, bed=False)
    for a, b, s in (((-w/2, d/2), (-w/2, y0), 1), ((w/2, y0), (w/2, d/2), 2)):
        mason.laid(m, a, b, 0, h, None, .072, .22, .020, .012, soot, seed+s, bed=False)
    mason.arch(m, (0, y0, spring), half, .10, .105, .12, .034, 9, stock=mason.CLAYS, col=np.array([.86, .60, .54]), seed=seed, key=False, e=.007, joint=brick)
    for x in (-1, 1):          # corners set in stone
        mason.bar(m, (x*(half+.045), y0-.028, foot-.03), (x*(half+.045), y0-.028, spring), .085, .10, mason.CLAYS, 3, e=.008, col=(.62, .44, .40), seed=seed+x)
    # what burns: ash, a grate, coals and two billets
    G = np.array([[V(x, y, foot+.012+.028*math.exp(-(x/.12)**2)+.006*R.random()) for x in np.linspace(-half, half, 7)] for y in np.linspace(y0+.0, y0+.22, 4)])
    m.grid(WHITE, G, G[..., :2]/4+V(.68, .97), (.42, .40, .40), True)
    for k in range(6):
        craft.member(m, (-half+.03+k*(2*half-.06)/5, y0+.03, foot+.055), (-half+.03+k*(2*half-.06)/5, y0+.21, foot+.055), .012, .014, IRON, "bar", arris=0, col=(.9, .5, .35))
    craft.member(m, (-half, y0+.035, foot+.050), (half, y0+.035, foot+.050), .016, .020, IRON, "bar", arris=0, col=.8)
    for k in range(26):
        ember(m, (R.uniform(-half+.04, half-.04), y0+R.uniform(.05, .18), foot+.062+.034*(k > 14)), R.uniform(.024, .040), seed*50+k, R.uniform(.35, .95))
    for k in range(2):
        a, b = V(-.12+.05*k, y0+.05+.06*k, foot+.12), V(.13-.02*k, y0+.17-.07*k, foot+.15)
        craft.turned(m, a, b-a, [(0, .022), (np.linalg.norm(b-a), .026)], WOOD, "beam0", 6, np.array([.20, .15, .13]))
    # its door, folded back on its hinges
    hinge = V(half+.075, y0-.055, foot-.02)
    o = unit(V(.86, -.50, 0))
    up = np.cross(Z, o)
    craft.member(m, hinge+o*.155+Z*.0, hinge+o*.155+Z*.34, .29, .012, IRON, "plate", arris=.003, up=up, col=RUST*.85)
    for z in (.055, .285):
        craft.member(m, hinge-o*.03+Z*z-up*.010, hinge+o*.28+Z*z-up*.010, .010, .034, IRON, "strap", arris=0, col=RUST)
        craft.turned(m, hinge+Z*(z-.03), Z, [(0, .013), (.06, .013)], IRON, "bar", 6, .9)
        for t in (.05, .15, .25):
            rivet(m, hinge+o*t+Z*z-up*.017, -up, .009)
            rivet(m, hinge+o*t+Z*z+up*.007, up, .009)
    craft.rope(m, [hinge+o*.25+Z*.15+up*.01, hinge+o*.25+Z*.155+up*.05, hinge+o*.25+Z*.19+up*.05, hinge+o*.25+Z*.195+up*.01], .007, IRON, "bar", sides=5, tail=False)
    # the top: a kerb of worn stones and the plate let into it
    for a, b, q in (((-w/2-.03, y0-.045), (w/2+.03, y0-.045), (0, -1, 0)), ((-w/2-.045, d/2), (-w/2-.045, y0-.03), (-1, 0, 0)), ((w/2+.045, y0-.03), (w/2+.045, d/2), (1, 0, 0))):
        mason.bar(m, (*a, h+.032), (*b, h+.032), .075, .13, out=q, e=.012, col=(.70, .66, .60), seed=seed+int(q[0]*3), long=.42)
        back = V(*q)*-.13          # their tops
        P = [V(*a, h+.068), V(*b, h+.068), V(*b, h+.068)+back, V(*a, h+.068)+back]
        m.quad(WHITE, *P, np.array([(p[0]/4+p[1]/4+.1, .965+(p @ V(*q))*.0+.02*(i > 1)) for i, p in enumerate(P)]), np.array([.66, .62, .56]))
    craft.member(m, (-w/2+.08, .015, h+.056), (w/2-.08, .015, h+.056), d-.14, .022, IRON, "plate", arris=.004, up=Z, col=BLACKED)
    for x, q in ((-w*.24, .135), (w*.03, .105))[int(pot):]:
        z = h+.067
        craft.turned(m, (x, -.01, z), Z, [(0, q+.018), (.008, q+.016), (.010, q+.004), (.004, q), (.004, q-.004), (.012, q-.010), (.014, .02), (.015, .004)], IRON, "plate", 14, BLACKED*1.1)
        craft.member(m, (x-.045, -.01, z+.022), (x+.045, -.01, z+.022), .012, .010, IRON, "bar", arris=0)
    if pot:          # a cast pot let into the plate, for good
        x, z = -w*.32, h+.060
        craft.turned(m, (x, -.01, z), Z, [(0, .150), (.03, .158), (.10, .165), (.135, .150), (.150, .152), (.165, .172), (.175, .172), (.170, .150), (.10, .148)], IRON, "plate", 18, BLACKED, False)
        craft.turned(m, (x, -.01, z+.10), Z, [(0, .150), (.001, .003)], GOODS, "heap" if "heap" in GOODS.rows else "sack", 14, (.62, .44, .26))
        for q in (-1, 1):
            craft.rope(m, [V(x+q*.155, -.045, z+.12), V(x+q*.215, -.040, z+.13), V(x+q*.215, .020, z+.13), V(x+q*.155, .025, z+.12)], .010, IRON, "bar", sides=6, tail=False)
    z = h+.065
    p = V(w*.33, d*.12, z)
    collar(m, p, .088, Z, .05)
    top = pipe_
    P = [p, p+Z*.80] if abs(bend[0])+abs(bend[1]) > .02 else [p]
    if len(P) > 1:
        P.append(V(p[0]+bend[0], p[1]+bend[1], max(z+1.0, top-.45)))
    P.append(V(p[0]+bend[0], p[1]+bend[1], top))
    pipe(m, P, .083, sides=10, seed=seed)
    if through is not None:
        n = unit(V(*through))
        collar(m, P[-1]+n*.05, .110, n, .07)
    f, q = P[0]+Z*.34, V(0, -1, 0)          # the damper's handle
    craft.rope(m, [f+q*.08, f+q*.14, f+q*.15+Z*.05], .007, IRON, "bar", sides=5, tail=False)
    # a hearth stone with what has fallen on it
    mason.bar(m, (-w*.42, y0-.34, .018), (w*.42, y0-.34, .018), .045, .30, out=(0, -1, 0), e=.010, col=(.52, .48, .44), seed=seed+9, long=.5)
    m.quad(WHITE, V(-w*.42, y0-.34, .040), V(w*.42, y0-.34, .040), V(w*.42, y0, .040), V(-w*.42, y0, .040), [(.1, .955), (.1+w*.2, .955), (.1+w*.2, .985), (.1, .985)], np.array([[.50, .47, .43]]*2+[[.22, .20, .19]]*2))
    for k in range(9):
        a, s = V(R.uniform(-.26, .26), y0-R.uniform(.05, .30), .040), R.uniform(.010, .022)
        craft.turned(m, a, V(R.uniform(-.3, .3), R.uniform(-.3, .3), 1), [(0, s), (s*.8, s*.8), (s*1.3, .003)], WOOD, "beam0", 5, .22)
    for k in range(6):          # and its wood, split, at its side
        i, j = k % 3, k//3
        a = V(w/2+.13+.115*i+.05*j, y0+.04+R.uniform(0, .05), .055+.092*j)
        b = a+V(R.uniform(-.02, .02), d-.14-R.uniform(0, .08), 0)
        c = np.array([1., .90, .74])*R.uniform(.72, 1.)
        craft.member(m, a, b, .10, .085, WOOD, "beam%d" % (k % 2), arris=.022, up=unit(V(R.uniform(-.7, .7), 0, 1)), col=c, seed=k)
    m.solid((0, 0, h/2), (w, d, h))
    m.fires = [dict(kind="coals", at=[0, y0+.11, foot+.10], width=.22, light=True, fixture="the stove's fire mouth", light_at=[0, y0-.30, .45])]
    return m


def niche(w=.62, h=1.05, up=1.05, d=.26, seed=0):
    """A niche out of a drowned villa: a hollow of brick, round at its back and closed over by a quarter of a dome, in a frame of cut stone with its keystone. Back at y = 0, sill at z = up."""
    m = Mesh()
    r = w/2
    zs = up+h-r-.16
    A = np.linspace(0, math.pi, 13)
    low = [[V(-r*math.cos(a), -d+(d-.012)*math.sin(a), z) for a in A] for z in np.linspace(up, zs, 6)]
    dome = [[V(-r*math.cos(a)*math.cos(e), -d+(d-.012)*math.sin(a)*math.cos(e), zs+r*.98*math.sin(e)) for a in A] for e in np.linspace(0, 1.52, 7)[1:]]
    G = np.array(low+dome)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[0], axis=0), axis=1))]
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 6], axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(s[None]/4+.31, t[:, None]/4+.22), -1)
    deep = np.sin(A)[None, :]*np.r_[np.full(6, 1.), np.linspace(1.05, 1.3, 6)][:, None]
    m.grid("SrBrick", G, uv, np.clip(1-.50*deep, 0, 1)[..., None]*np.array([.98, .92, .86]), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ V(1, -1, 0) < 0))
    P = [V(-r, -d, up), V(r, -d, up), *[V(r*math.cos(a), -d+(d-.012)*math.sin(a), up) for a in A[1:-1]]]
    m.poly(WHITE, P, [(p[0]/4+.4, .965+p[1]*.05) for p in P], (.66, .62, .54))
    pale = np.array([.93, .88, .78])
    for q in (-1, 1):
        mason.bar(m, (q*(r+.075), -d-.02, up), (q*(r+.075), -d-.02, zs-.055), .15, d+.02, n=3, col=pale, seed=seed+q, e=.012, wander=.12)
        mason.bar(m, (q*(r+.085)-.105, -d-.045, zs-.026), (q*(r+.085)+.105, -d-.045, zs-.026), .058, d+.045, n=1, col=pale, seed=seed+5*q, e=.010)
    mason.arch(m, (0, -d, zs), r, r, .165, d, .022, 11, col=pale, seed=seed, e=.012, gap=.007)
    mason.bar(m, (-r-.21, -d-.10, up-.045), (r+.21, -d-.10, up-.045), .10, d+.10, n=3, col=pale, seed=seed+8, e=.014)
    q = [V(-r-.21, -d-.10, up+.003), V(r+.21, -d-.10, up+.003), V(r+.21, 0, up+.003), V(-r-.21, 0, up+.003)]
    m.quad(WHITE, *q, [(.2, .92), (.2+w/4+.1, .92), (.2+w/4+.1, .985), (.2, .985)], pale*np.array([[.98], [.98], [.62], [.62]]))
    mason.bar(m, (-r-.12, -d-.03, up-.125), (r+.12, -d-.03, up-.125), .058, d+.03, n=3, col=pale*.92, seed=seed+11, e=.012)
    for x in (-r*.62, r*.62):          # two stepped corbels carry it
        for k, (z, o) in enumerate(((-.20, .86), (-.29, .60), (-.38, .34))):
            mason.bar(m, (x-.065, -(d+.03)*o, up+z), (x+.065, -(d+.03)*o, up+z), .088, (d+.03)*o, n=1, col=pale*(.92-.08*k), seed=seed+20+k, e=.016)
    return m


def hoist(l=2.2, drop=1.0, seed=0, straps=.85):
    """A beam in iron straps with a sheave in its block, a chain and a forged hook: the beam along x at z = 0."""
    m = Mesh()
    craft.member(m, (-l/2, 0, 0), (l/2, 0, 0), .16, .20, WOOD, "beam0", arris=.022, col=.88, seed=seed)
    n = max(2, round(l/straps))
    for i in range(n):          # strap, bolts and nut
        x = -l/2+(i+.5)*l/n
        if abs(x) < .16:
            x = .22
        craft.hoop(m, (x, 0, 0), (1, 0, 0), .165, .205, .055, IRON, "strap", col=RUST)
        for s in (-1, 1):
            for z in (-.055, .055):
                craft.turned(m, (x, s*.090, z), (0, s, 0), [(0, .015), (.010, .015), (.014, .008), (.022, .008), (.023, .002)], IRON, "worn", 6, .9)
    for s in (-1, 1):          # the block: two cheeks under a saddle over the beam
        craft.member(m, (0, s*.088, .13), (0, s*.088, -.12), .07, .012, IRON, "strap", arris=0, up=(0, 1, 0), col=RUST)
        craft.member(m, (0, s*.060, -.10), (0, s*.052, -.36), .11, .026, WOOD, "board1", arris=.008, up=(0, 1, 0), col=.70)
        craft.member(m, (0, s*.076, -.10), (0, s*.068, -.37), .036, .010, IRON, "strap", arris=0, up=(0, 1, 0), col=RUST)
    craft.member(m, (0, -.095, .116), (0, .095, .116), .07, .014, IRON, "strap", arris=0, col=RUST)
    craft.turned(m, (0, -.036, -.26), (0, 1, 0), [(0, .104), (.010, .106), (.022, .078), (.050, .078), (.062, .106), (.072, .104)], IRON, "plate", 16, RUST*.8)
    craft.turned(m, (0, -.095, -.26), (0, 1, 0), [(0, .010), (.004, .022), (.186, .022), (.190, .010)], IRON, "worn", 8, .9)
    craft.chain(m, [V(.082, 0, -.26), V(.082, 0, -.26-drop)], IRON, "bar", .075, .013, col=RUST)
    craft.chain(m, [V(-.082, 0, -.26), V(-.082, 0, -.26-drop*.55), V(-.10, .02, -.26-drop*.72)], IRON, "bar", .075, .011, col=RUST*.9)
    P = V(.082, 0, -.28-drop)
    craft.turned(m, P-Z*.075, Z, [(0, .018), (.014, .032), (.046, .032), (.060, .016), (.085, .012)], IRON, "worn", 8, .85)
    A = np.linspace(.42*math.pi, -1.12*math.pi, 11)
    H = [P-Z*.07, P-Z*.11, *[P+V(.075*math.cos(a), 0, -.205+.080*math.sin(a)) for a in A]]
    H.append(H[-1]+V(-.012, 0, .035))
    craft.rope(m, H[:-1], .019, IRON, "bar", sides=7, tail=False, col=.85)
    craft.turned(m, H[-2], H[-1]-H[-2], [(0, .019), (.03, .012), (.055, .002)], IRON, "bar", 7, .85)
    return m


def pad(w, d, h=.12, col=(.46, .13, .11), tufts=(3, 2), seed=0):
    """A stuffed cushion with buttons drawn down into it and a cord round its seam; its foot at z = 0."""
    m = Mesh()
    nx, ny = max(9, tufts[0]*4+1), max(7, tufts[1]*4+1)
    X, Y = np.linspace(-1, 1, nx), np.linspace(-1, 1, ny)
    B = [((i+.5)/tufts[0]*2-1, (j+.5)/tufts[1]*2-1) for i in range(tufts[0]) for j in range(tufts[1])]
    U, T = np.meshgrid(X, Y)
    f = np.maximum(0, 1-np.abs(U)**6)**.5*np.maximum(0, 1-np.abs(T)**6)**.5
    dip = sum(np.exp(-(((U-a)*w/2)**2+((T-b)*d/2)**2)/.032**2) for a, b in B)
    fold = .10*np.abs(np.sin(U*tufts[0]*math.pi/2+math.pi/2*(tufts[0] % 2 == 0)))*np.abs(np.sin(T*tufts[1]*math.pi/2+math.pi/2*(tufts[1] % 2 == 0)))
    H = h*(.45+f*(.45+fold-.34*np.clip(dip, 0, 1)))
    G = np.stack([U*w/2, T*d/2, H], -1)
    c = np.asarray(col)*(1-.42*np.clip(dip, 0, 1)-.18*(1-f))[..., None]
    uv = np.stack([U*w/8+.3+seed*.17, np.asarray(SOFT.v("sail", (T+1)/2*min(1, d/.45)))], -1)
    m.grid(SOFT.mat, G, uv, c, True)
    S = G*np.array([1, 1, 0])
    rim = np.concatenate([G[0], G[1:, -1], G[-1, :-1][::-1], G[1:-1, 0][::-1]])
    foot = np.concatenate([S[0], S[1:, -1], S[-1, :-1][::-1], S[1:-1, 0][::-1]])*np.array([.96, .96, 1])
    rim, foot = np.r_[rim, rim[:1]], np.r_[foot, foot[:1]]
    s = np.arange(len(rim))*.02
    v0, v1 = float(SOFT.v("sail", .1)), float(SOFT.v("sail", .3))
    m.grid(SOFT.mat, np.array([foot, rim]), np.array([np.stack([s, np.full(len(s), v0)], -1), np.stack([s, np.full(len(s), v1)], -1)]), np.array([np.full(rim.shape, .45), np.full(rim.shape, .9)])*np.asarray(col), True)
    keep = [i for i in range(len(rim)) if i % 2 == 0]
    craft.rope(m, [rim[i]*np.array([1.01, 1.01, 1.]) for i in keep], .008, REED, sides=4, tail=False, col=(.95, .72, .40))
    for a, b in B:
        craft.turned(m, (a*w/2, b*d/2, h*.50), Z, [(0, .014), (.006, .012), (.009, .003)], COPPER, "worn", 6, 1.)
    return m


def carpet(w=1.3, l=2.0, seed=0, knot=.034, field=(.54, .17, .14), pale=(.92, .80, .58), deep=(.20, .27, .33), gold=(.78, .50, .22)):
    """A carpet knotted in steps: a border of keys between guard lines, three stepped lozenges in a field strewn with small crosses, worn along its middle and fringed at both ends. Lies on z = 0,
    its length along y. Knots of one colour in a row are one strip."""
    m = Mesh()
    R = chance(("carpet", seed))
    nx, ny = round(w/knot), round(l/knot)
    nx += 1-nx % 2
    p = R.uniform(0, 6)
    X, Y = np.linspace(-w/2, w/2, nx+1), np.linspace(-l/2, l/2, ny+1)
    z = lambda x, y: .012+.006*math.sin(3*y+p)*math.sin(2.3*x+1)+.022*math.exp(-((x-w/2)/.07)**2)*max(0, math.sin(2.2*y+p))+.020*math.exp(-((y+l/2)/.06)**2)*max(0, math.sin(4*x+p))
    P = np.array([[V(x+.012*math.sin(2*y+p), y, z(x, y)) for x in X] for y in Y])
    C = [np.array(c) for c in (field, pale, deep, gold)]
    key = ("1111110", "1000010", "1011010", "1001110")          # one turn of the border, from its outer edge in

    def knots(i, j):
        e = min(i, nx-1-i, j, ny-1-j)
        t = i if min(j, ny-1-j) == e else j
        if e < 8:
            return (2, 1, 2)[e] if e < 3 else (3 if key[e-3][t % 7] == "1" else 0) if e < 7 else 1
        n = max(1, round((ny-16)/18))
        u, v = abs(i-(nx-1)/2)//2*2, abs(((j-8+.5)/(ny-16)*n) % 1-.5)*(ny-16)/n//2*2
        r = u+v
        if r < 13:
            return 1 if r < 1 else 0 if r < 3 else 3 if r < 5 else 2 if r < 11 else 1
        a, b = (i-(nx-1)//2) % 8, j % 8
        return 1 if (a, b) == (4, 4) else 3 if abs(a-4)+abs(b-4) == 1 else 0
    q, col, uvs = [], [], []
    s = lambda y: float(SOFT.v("sail", abs((y/.42) % 2-1)*.94+.03))
    worn = lambda i, j: .24*math.exp(-(X[i]/(w*.24))**2)*(.5+.5*math.sin(5*Y[j]+p))
    for j in range(ny):
        i = 0
        while i < nx:
            k, n = knots(i, j), i+1
            while n < nx-3 and i > 2 and n-i < 9 and knots(n, j) == k:
                n += 1
            f = R.uniform(.90, 1.)*(.90+.10*math.sin(j*1.9)*math.sin(j*.7+p))
            c = [np.clip(C[k]*(1-worn(a, j))+np.array([.62, .54, .42])*worn(a, j), 0, 1)*f for a in (i, n)]
            q.append([P[j, i], P[j, n], P[j+1, n], P[j+1, i]])
            col.append([c[0], c[1], c[1], c[0]])
            uvs.append([(a/4, s(b)) for a, b in ((X[i], Y[j]), (X[n], Y[j]), (X[n], Y[j+1]), (X[i], Y[j+1]))])
            i = n
    q, col, uvs = (np.array(a)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, k) for a, k in ((q, 3), (col, 3), (uvs, 2)))
    m.tris(SOFT.mat, q, uvs, col, None)
    for e in (0, -1):          # tassels
        s = -1 if e == 0 else 1
        for i in range(0, nx):
            x = -w/2+(i+.5)*w/nx
            a = V(x, s*l/2, P[e, i][2])
            b = V(x+R.uniform(-.018, .018), s*(l/2+R.uniform(.055, .085)), .006)
            t = np.array([a-V(.010, 0, 0), a+V(.010, 0, 0), b+V(.006, 0, 0), b-V(.006, 0, 0)])
            t = t if s < 0 else t[::-1]
            t = t if np.cross(t[1]-t[0], t[2]-t[0])[2] > 0 else t[::-1]
            m.quad(SOFT.mat, *t, [(.3, .0+float(SOFT.v("sail", .4)))]*4, np.array(pale)*R.uniform(.6, .9))
    return m


def rolled(l=1.3, r=.09, turns=3, field=(.54, .17, .14), pale=(1., .86, .60), deep=(.24, .30, .36), seed=0):
    """A carpet rolled and tied, along z from 0: its spiral shows at the ends."""
    m = Mesh()
    C = [np.array(c) for c in (deep, field, pale, field, deep, field, pale, deep)]
    S = np.linspace(0, l, 17)
    A = np.linspace(0, math.tau, 13)
    for i, (a, b) in enumerate(zip(S, S[1:])):
        c = C[(i*5 if i % 3 else 2) % len(C)] if 1 < i < 14 else C[(i+1) % 3]
        G = np.array([[V(r*math.cos(t)*(1+.03*math.sin(3*t+z*4)), r*math.sin(t), z) for t in A] for z in (a, b)])
        m.grid(SOFT.mat, G, np.array([[(t*r/4, float(SOFT.v("sail", .2+.5*(z-a)/(b-a)))) for t in A] for z in (a, b)]), c*(.92 if i % 2 else 1), True)
    T = np.linspace(.6, math.tau*turns, 9*turns)
    for z, s in ((0, -1), (l, 1)):
        for e, c in ((0, deep), (1, pale)):
            o = r/turns/math.tau
            for t0, t1 in zip(T, T[1:]):
                p = [V(o*t*k*math.cos(t), o*t*k*math.sin(t), z+s*.001) for t, k in ((t0, 1), (t1, 1))]+[V((o*t-r/turns*(.45))*math.cos(t), (o*t-r/turns*.45)*math.sin(t), z-s*.010) for t in (t1, t0)]
                if e == 0:
                    p = [V((o*t-r/turns*f)*math.cos(t), (o*t-r/turns*f)*math.sin(t), z-s*h) for t, f, h in ((t0, .40, .012), (t1, .40, .012), (t1, 1., .012), (t0, 1., .012))]
                p = p if (np.cross(p[1]-p[0], p[2]-p[0])[2] > 0) == (s > 0) else p[::-1]
                m.quad(SOFT.mat, *p, [(.3, float(SOFT.v("sail", .5)))]*4, np.array(c)*(.8 if e else .3))
    for z in (l*.24, l*.74):
        craft.bind(m, (0, 0, z), Z, r*1.02, 3, REED, .010, sides=12)
    return m


def heap_of(w, d, h, seed=0, folds=9., bump=.055):
    """The height of a soft heap over (x, y): a mound with folds that run out from it."""
    R = chance(("heap", seed))
    p, q, a0 = R.uniform(0, 6), R.uniform(0, 6), R.uniform(0, 3)

    def f(x, y):
        r = math.hypot(x/(w/2), y/(d/2))
        a = math.atan2(y/d, x/w)
        e = 1+.13*math.sin(2*a+p)+.09*math.sin(3*a+q)
        t = min(1, r/e)
        k = max(0., 1-t*t)
        s = abs(math.sin(a*folds/2+1.6*t+q))
        return h*k**.75*(.72+.20*math.sin(3.1*x/w+p)*math.cos(2.7*y/d+a0)+.28*s*min(1, 2*t))+bump*s*(k > 0)*min(1, 3*(1-t)+.25), t
    return f


def netting(m, f, w, d, cell=.07, r=.0045, col=(.62, .56, .44), out=1., seed=0, step=None):
    """Cords crossing slantwise over a height f(x, y) -> (z, how far out 0..1), drawn into a net's lozenges, knots left to the eye."""
    R = chance(("netting", seed))
    n = math.ceil((w+d)/cell/2)
    k = step or cell*.98
    for s in (-1, 1):
        for i in range(-n, n+1):
            run, L = [], []
            for j in range(-n, n+1):
                x, y = (i+j)*cell/2*1.25, s*(j-i)*cell/2
                x += .010*math.sin(y*23+seed)
                if abs(x) > w/2 or abs(y) > d/2:
                    if len(run) > 1:
                        L.append(run)
                    run = []
                    continue
                z, t = f(x, y)
                if t >= out:
                    if len(run) > 1:
                        L.append(run)
                    run = []
                    continue
                run.append(V(x, y, z+r*1.5))
            if len(run) > 1:
                L.append(run)
            for q in L:
                craft.rope(m, q, r, REED, sides=3, tail=False, col=np.asarray(col)*R.uniform(.72, 1.))


def netheap(w=1.0, d=.75, h=.34, seed=0, cell=.082, corks=7, col=(.60, .54, .42), r=.0055):
    """A wet net where it was dropped: folds over folds, the last of them a net one sees through, its head-rope wound over it with the corks on."""
    m = Mesh()
    R = chance(("netheap", seed))
    f = heap_of(w, d, h, seed)
    A, T = np.linspace(0, math.tau, 29), np.linspace(.02, 1.25, 10)          # the folds beneath, dark and wet, out to where the heap ends
    G, C = np.zeros((10, 29, 3)), np.zeros((10, 29, 3))
    for i, a in enumerate(A):
        for j, t in enumerate(T):
            x, y = t*w/2*math.cos(a), t*d/2*math.sin(a)
            z, e = f(x, y)
            while e >= .985 and t > .1:
                t -= .02
                x, y = t*w/2*math.cos(a), t*d/2*math.sin(a)
                z, e = f(x, y)
            G[j, i] = V(x, y, z-.016 if j < 9 else -.005)
            C[j, i] = np.asarray(col)*(.22+.42*min(1, z/max(h, .01))+.10*(i % 2))
    u = np.stack([np.broadcast_to(A[None]*w/8, (10, 29)), np.asarray(SOFT.v("sail", np.broadcast_to(np.linspace(0, 1, 10)[:, None], (10, 29))))], -1)
    m.grid(SOFT.mat, G, u, C, True)
    netting(m, f, w*1.3, d*1.3, cell, r, col, .985, seed)
    A = np.linspace(0, 4.6*math.pi, 40)
    P = []
    for i, a in enumerate(A):
        q = .90-.55*i/39+.06*math.sin(3*a)
        x, y = q*w/2*math.cos(a), q*d/2*math.sin(a)
        P.append(V(x, y, f(x, y)[0]+.014))
    craft.rope(m, P, .011, REED, sides=5, col=(.95, .86, .66))
    for k in range(corks):
        i = 2+int((k+.5)*36/corks)
        t = unit(P[i+1]-P[i-1])
        craft.turned(m, P[i]-t*.035+Z*.012, t, [(0, .016), (.010, .030), (.060, .030), (.070, .016)], WOOD, "beam0", 8, np.array([1., .74, .48])*R.uniform(.75, 1.))
    m.solid((0, 0, h*.3), (w*.7, d*.7, h*.6))
    return m


def shell(m, at, r, yaw=0., tilt=.3, kind=0, col=None, seed=0):
    """A clam or a scallop lying on its lip: a ribbed fan, 48 triangles; kind 1 a whelk, kind 2 a mussel or a clam, shut."""
    R = chance(("shell", seed))
    c = np.asarray(SHELLS[seed % len(SHELLS)] if col is None else col)
    at = V(*at)
    x, y = V(math.cos(yaw), math.sin(yaw), 0), V(-math.sin(yaw), math.cos(yaw), 0)
    if kind == 1:
        T = np.linspace(0, 1, 7)
        P = [at+x*r*(1.3*(t-.5))+Z*r*.42 for t in T]
        craft.turned(m, P[0], x, [(0, .002), (r*.35, r*.13), (r*.42, r*.10), (r*.70, r*.30), (r*.78, r*.25), (r*1.1, r*.46), (r*1.35, r*.30), (r*1.6, r*.10)], BEAST, "shell", 8, c)
        return
    if kind == 2:
        n, w = 11, R.uniform(.34, .44)
        A = np.linspace(0, math.tau, n)
        up = unit(Z+x*tilt*.45+y*R.uniform(-.25, .25))
        x = unit(x-up*(x @ up))
        y = np.cross(up, x)
        G = np.array([[at+x*r*(.62*q*math.cos(a)*(1+.16*math.cos(a))-.40*(1-q))+y*r*w*q*math.sin(a)*(1-.22*math.cos(a))+up*r*(.03+.30*math.sqrt(1-q*q)) for a in A] for q in (1., .84, .48, .04)])
        beasts.skin(m, G, BEAST, "shell", out=up, tone=np.array([[c*k]*n for k in (1., .52, .70, .85)]))
        return
    n = 9
    A = np.linspace(-1.25, 1.25, n)
    G, C = [], []
    for k, q in enumerate((.10, .55, .88, 1.0)):
        G.append([at+x*r*q*math.sin(a)+y*r*(q*math.cos(a)-.45)+Z*r*(.52*math.sin(math.pi*min(1, .12+.80*q))+(.05 if i % 2 else 0)*q+tilt*(q*math.cos(a)-.45)*.4) for i, a in enumerate(A)])
        C.append([c*(1.-.28*(i % 2 == 0))*(1-.25*(k == 2)) for i in range(n)])
    G = np.array(G)
    beasts.skin(m, G, BEAST, "shell", out=Z, tone=np.array(C))
    # its lower edge, so no light shows beneath
    e = G[-1]
    m.grid(BEAST.mat, np.array([e, e*np.array([1, 1, 0])+V(0, 0, at[2])]), np.array([[(.1+i*.004, .4+k*.01) for i in range(n)] for k in range(2)]), c*.35, True, flip=True)


def catch(w=1.2, d=.46, h=.13, seed=0, n=50):
    """Shell of three kinds heaped wet on a table, whose top is z = 0, under a fine net held down by its corks."""
    m = Mesh()
    R = chance(("catch", seed))
    g = lambda x, y: h*max(0., 1-(abs(x)/(w*.50))**2.2-(abs(y)/(d*.50))**2.2)**.85
    q = []
    while len(q) < n:
        x, y = R.uniform(-w*.46, w*.46), R.uniform(-d*.46, d*.46)
        if g(x, y) > .003 and all(math.hypot(x-a, y-b) > .058 for a, b in q) or R.random() < .01:
            q.append((x, y))
    X, Y = np.linspace(-w*.47, w*.47, 13), np.linspace(-d*.47, d*.47, 7)
    G = np.array([[V(x, y, max(.002, g(x, y)-.020)) for x in X] for y in Y])
    m.grid(BEAST.mat, G, G[..., :2]/4+V(.2, .3), (.20, .18, .16), True)
    for k, (x, y) in enumerate(q):
        shell(m, (x, y, max(.0, g(x, y)-.018)), R.uniform(.070, .102), R.uniform(0, 6.3), R.uniform(-.8, .8), 1 if k % 9 == 3 else 0 if k % 6 == 1 else 2, None if k % 9 == 3 or k % 6 == 1 else WET[k % len(WET)], R.randrange(99))
    f = lambda x, y: (g(x, y)+.030+.014*abs(math.sin(9*x+3*y))-.05*(abs(y) > d*.47), 0.)
    netting(m, f, w*.98, d*1.02, .118, .0036, (.50, .56, .46), seed=seed)
    for s in (-1, 1):
        P = [V(x, s*d*.50, .012+.010*math.sin(8*x)) for x in np.linspace(-w*.5, w*.5, 9)]
        craft.rope(m, P, .008, REED, sides=4, col=.8)
        for x in np.linspace(-w*.40, w*.40, 5):
            craft.turned(m, (x-.028, s*d*.50, .026), (1, 0, 0), [(0, .012), (.008, .022), (.048, .022), (.056, .012)], WOOD, "beam0", 7, np.array([1., .70, .44])*R.uniform(.8, 1.))
    return m


def amphora(m, at, axis=Z, h=.62, r=.14, col=(.92, .70, .52), sides=14):
    """A jar of the old town with a foot, a neck and two ears."""
    from stock import CLAY
    pot = craft.Stock(CLAY, dict(all=(.05, .30)), 4., "stone")
    f, x, y = craft.frame(at, V(*at)+unit(axis))
    craft.turned(m, at, axis, [(0, r*.16), (h*.03, r*.24), (h*.05, r*.18), (h*.16, r*.52), (h*.34, r*.90), (h*.50, r), (h*.64, r*.86), (h*.74, r*.46), (h*.80, r*.30), (h*.92, r*.28), (h*.955, r*.42), (h*.99, r*.42), (h*1., r*.30), (h*.93, r*.2)], pot, "all", sides, col)
    for z in (.44, .56):
        craft.turned(m, V(*at)+f*h*z, axis, [(0, r*.97), (.004, r*1.02), (.014, r*1.02), (.018, r*.97)], pot, "all", sides, np.asarray(col)*.45, False)
    for s in (-1, 1):
        P = [V(*at)+f*h*a+x*s*r*b for a, b in ((.90, .26), (.915, .55), (.86, .72), (.76, .74), (.66, .80))]
        craft.rope(m, P, r*.085, pot, "all", sides=5, tail=False, col=np.asarray(col)*.92)


def packed(w=.70, d=.50, h=.36, seed=0):
    """An open crate in straw with a sealed jar of the old town and two smaller ones lying in it."""
    m = Mesh()
    R = chance(("packed", seed))
    box = wares.crate("roots", WOOD, GOODS, w, d, h, seed+2)
    box.parts.pop(GOODS.mat, None)          # straw in it, not roots
    m.add(box)
    X, Y = np.linspace(-w/2+.03, w/2-.03, 9), np.linspace(-d/2+.03, d/2-.03, 7)
    G = np.array([[V(x, y, h-.035+.13*max(0, 1-(x/(w*.5))**2)*max(0, 1-(y/(d*.5))**2)+R.uniform(0, .025)) for x in X] for y in Y])
    m.grid(SOFT.mat, G, np.stack([G[..., 0]/4+.2, np.asarray(SOFT.v("sail", .1+.8*(G[..., 1]/d+.5)))], -1), (.84, .68, .40), True)
    for k in range(230):          # straw, stalk by stalk, some of it sticking out
        a = V(R.uniform(-w*.47, w*.47), R.uniform(-d*.47, d*.47), 0)
        a[2] = h-.022+.13*max(0, 1-(a[0]/(w*.5))**2)*max(0, 1-(a[1]/(d*.5))**2)
        t = R.uniform(0, 6.3)
        b = a+V(math.cos(t)*R.uniform(.06, .15), math.sin(t)*R.uniform(.06, .15), R.uniform(-.03, .09) if k < 50 else R.uniform(-.012, .012))
        o = unit(np.cross(b-a, Z))*.006
        m.quad(REED.mat, a-o, a+o, b+o*.5, b-o*.5, [(.2, float(REED.v("cane", .3))), (.2, float(REED.v("cane", .4))), (.3, float(REED.v("cane", .4))), (.3, float(REED.v("cane", .3)))], np.array([1., .86, .54])*R.uniform(.7, 1.))
    amphora(m, (-w*.36, -d*.12, h+.06), (1, .35, .22), .56, .125)
    amphora(m, (w*.10, d*.30, h+.05), (-.2, .10, 1.), .30, .085, (.62, .74, .66))
    return m


def brace(m, foot, head, out, w=.12, wood=WOOD, curve=.16, plates=True, col=.9):
    """A grown knee from a post to a beam, with an iron plate and its bolts at each end."""
    a, b = V(*foot), V(*head)
    o = V(*out)
    n = 7
    P = [a+(b-a)*t+(V(*[(b-a)[0], (b-a)[1], 0])*-1+Z*0)*curve*math.sin(math.pi*t) for t in np.linspace(0, 1, n)]
    craft.bent(m, P, w, w*1.1, wood, "beam0", up=o, arris=.018, col=col)
    if plates:
        for p, q in ((P[0], P[1]), (P[-1], P[-2])):
            d = unit(q-p)
            for s in (-1, 1):
                c = p+unit(o)*s*(w/2+.006)
                craft.member(m, c-d*.03, c+d*.17, .075, .010, IRON, "strap", arris=0, up=unit(o), col=RUST)
                for t in (.02, .12):
                    rivet(m, c+d*t+unit(o)*s*.006, unit(o)*s, .014, .95)


def rope_hank(m, at, r=.10, long=.42, n=5, t=.012, col=1., seed=0):
    """Rope made up for a hook: long turns, and a few round their middle."""
    R = chance(("hank", seed))
    at = V(*at)
    for k in range(n):
        a = R.uniform(-.25, .25)
        P = [at+V(r*.55*math.sin(q)*math.cos(a)+.012*(k-n/2), r*.4*math.sin(q)*math.sin(a)-.02-.010*(k % 2), -long/2+long/2*math.cos(q)*R.uniform(.94, 1.03)) for q in np.linspace(0, math.tau, 15)]
        craft.rope(m, P, t, REED, sides=5, tail=False, col=col)
    craft.bind(m, at-Z*long*.36+V(0, -.02, 0), Z, r*.42, 4, REED, t, sides=9, col=np.asarray(col)*.9)


def web(m, at, u, v, r=.34, seed=0):
    """A spider's web across a corner, from `at` out along u and v: a few threads and the rounds between them."""
    R = chance(("web", seed))
    at, u, v = V(*at), unit(u), unit(v)
    A = np.linspace(0, math.pi/2, 5)
    D = [(u*math.cos(a)+v*math.sin(a))*r*R.uniform(.7, 1.1) for a in A]
    c = np.array([.9, .88, .82])
    for d in D:
        craft.rope(m, [at, at+d], .0016, REED, sides=3, tail=False, col=c)
    for t in (.28, .46, .64, .84):
        for a, b in zip(D, D[1:]):
            craft.rope(m, [at+a*t, at+(a+b)*t*.46, at+b*t], .0013, REED, sides=3, tail=False, col=c*.9)


def case(w=.9, d=.6, h=.5, seed=0, cord=True, col=1.):
    """A shut packing case of split boards in battens, corded, with rope handles: what waits on a quay. About 260 triangles."""
    m = Mesh()
    R = chance(("case", seed))
    n = max(2, round(h/.17))
    tone = lambda: np.asarray(col)*np.array([1., R.uniform(.86, .96), R.uniform(.70, .86)])*R.uniform(.62, 1.)
    m.box("SrDark", (0, 0, .02), (w-.05, d-.05, h-.05), col=.25, skip="b")
    for k in range(n):
        z = (k+.5)*h/n
        for a, b, o in (((-w/2, -d/2), (w/2, -d/2), (0, -1, 0)), ((w/2, d/2), (-w/2, d/2), (0, 1, 0)), ((-w/2, d/2), (-w/2, -d/2), (-1, 0, 0)), ((w/2, -d/2), (w/2, d/2), (1, 0, 0))):
            craft.member(m, (*a, z), (*b, z+R.uniform(-.004, .004)), h/n-.012, .022, WOOD, "board%d" % R.randrange(4), arris=0, up=o, col=tone(), seed=R.randrange(999))
    for k in range(max(2, round(d/.2))):
        q = max(2, round(d/.2))
        craft.member(m, (-w/2-.012, -d/2+(k+.5)*d/q, h), (w/2+.012, -d/2+(k+.5)*d/q, h), d/q-.010, .024, WOOD, "board%d" % (k % 4), arris=0, col=tone(), seed=k+seed)
    for x in (-1, 1):
        for y in (-1, 1):
            craft.member(m, (x*(w/2-.03), y*(d/2+.018), 0), (x*(w/2-.03), y*(d/2+.018), h), .07, .022, WOOD, "beam1", arris=0, up=(0, y, 0), col=tone(), seed=x+y)
        P = [V(x*(w/2+.012), -.11, h*.70), V(x*(w/2+.05), -.06, h*.60), V(x*(w/2+.055), .06, h*.60), V(x*(w/2+.012), .11, h*.70)]
        craft.rope(m, P, .012, REED, sides=4, tail=False)
    if cord:
        for x in (-w*.22, w*.22):
            craft.rope(m, [V(x, -d/2-.035, 0), V(x, -d/2-.035, h*.97), V(x, -d/2+.04, h+.028), V(x, d/2-.04, h+.028), V(x, d/2+.035, h*.97), V(x, d/2+.035, 0)], .012, REED, sides=4, tail=False)
    m.solid((0, 0, h/2), (w, d, h))
    return m


def cases(places, seed=0):
    """Cases stood and stacked: places is a list of (x, y, z, turn, (w, d, h))."""
    m = Mesh()
    for k, (x, y, z, a, q) in enumerate(places):
        m.add(case(*q, seed=seed+k), (x, y, z), a)
    return m


def furled(l=6., r=.17, seed=0, ties=9, col=(.46, .40, .30)):
    """A net or a sail rolled up along a spar that lies on x at z = 0, hanging a little under it, thick and thin between its ties, ends of it loose."""
    m = Mesh()
    R = chance(("furled", seed))
    X = np.linspace(-l/2, l/2, 6*ties+1)
    A = np.linspace(0, math.tau, 9)
    p = R.uniform(0, 6)
    G, C = [], []
    for i, x in enumerate(X):
        e = abs(math.sin(math.pi*i/6))
        k = r*(.55+.45*e)*(1+.16*math.sin(3.7*x+p))*min(1., .35+(l/2-abs(x))/(l*.12))
        G.append([V(x, k*math.cos(a), -k*.75+k*math.sin(a)*(1.15 if math.sin(a) < 0 else .8)) for a in A])
        C.append([np.asarray(col)*(.62+.38*e)*(1-.22*(j % 2)) for j in range(9)])
    m.grid(SOFT.mat, np.array(G), np.array([[(x/4, float(SOFT.v("sail", abs(j/4-1)))) for j in range(9)] for x in X]), np.array(C), True, flip=True)
    for i in range(1, ties):
        craft.bind(m, V(X[6*i], 0, -r*.18), (1, 0, 0), r*.62, 2, REED, .014, sides=8)
    for s in (-1, 1):          # the net's own cords round it
        for q in range(3):
            craft.rope(m, [V(x, r*.98*math.cos(s*x*4.2+q*2.1), -r*.6+r*.98*math.sin(s*x*4.2+q*2.1)) for x in np.linspace(-l*.44, l*.44, round(l*4.5))], .010, REED, sides=3, tail=False, col=(.9, .82, .62))
    for k in range(5):
        x = R.uniform(-l*.4, l*.4)
        craft.rope(m, [V(x, 0, -r), V(x+.04, .02, -r-R.uniform(.2, .4)), V(x+.02, .05, -r-R.uniform(.5, .9))], .012, REED, sides=3, tail=False)
    return m
