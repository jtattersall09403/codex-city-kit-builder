"""What the Velothi made for their dead: low tombs, fronts cut in rock, ash pits, the split dome of a buried hall.

    low()              a small black house for one: a bed of stone, a stepped lid. open=True shows what is inside
    front(w)           a doorway with its hood and name, to set against a cliff, a bank or a hall's side
    ash_pit()          an eight-sided basin of ash, warm at the middle
    shell(r, h)        a stepped dome on the ground: whole, or split from its crown to the grass
    ribs(L, w, h)      a house of stone ribs; roof=True has its shell of slabs
"""
from vs_stock import *  # noqa: F401,F403
from vs_stock import WALL, TRIM, FLOOR, METAL, ASH, BRZ, CUT, Face, Mesh, Polygon, block, box, craft, curve, damp, egg, faced, math, mesh, np, parts, rand, row, sh, strip, sweep, tube, unit
import vs_tower as T

STONE = craft.Stock(TRIM, dict(a=CUT["plain"], names=CUT["names"], rib=CUT["rib"], end=CUT["plain"]), 2., "stone")


def low(L=2.5, w=1.25, h=1.35, open_=False, seed=0, sunk=.4):
    """Its foot is at y = -w/2 .. w/2; its name faces -y."""
    m, R = Mesh(), rand(f"low{L}{h}{seed}")
    A = lambda a, b, z: [np.array((x*a/2, y*b/2, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lv = [(L+.34, w+.34, -sunk), (L+.34, w+.34, .16), (L+.18, w+.18, .24), (L, w, .24), (L-.12, w-.10, h*.72)]
    if not open_:
        lv += [(L+.16, w+.18, h*.72), (L+.16, w+.18, h*.72+.13), (L-.16, w-.14, h*.72+.20), (L-.16, w-.14, h*.72+.32), (L-.56, w-.50, h*.72+.40), (L-.56, w-.50, h)]
    for i, ((a0, b0, z0), (a1, b1, z1)) in enumerate(zip(lv, lv[1:])):
        P, Q = A(a0, b0, z0), A(a1, b1, z1)
        for k in range(4):
            j = (k+1) % 4
            d = np.linalg.norm(P[j]-P[k])
            u = R.random() if i == 3 else k*.3+i*.21
            tall = z1-z0 > .3 and i == 3
            s = "names" if tall and k in (0, 2) else "ship" if tall else "plain"
            v0, v1 = (row(s, 1), row(s, 0)) if tall else (row("plain", .9), row("plain", max(.1, .9-np.linalg.norm(Q[k]-P[k])/.32)))
            m.quad(TRIM, P[k], P[j], Q[j], Q[k], [(u, v0), (u+d/2, v0), (u+d/2, v1), (u, v1)], [.5, .5, .85, .85] if i == 0 else .78 if z0 < .3 and i < 3 else 1.02 if abs(z1-z0) > .05 else 1.12)
    top = A(*lv[-1])
    if open_:
        I, B = A(L-.44, w-.42, h*.72), A(L-.50, w-.48, .30)
        for k in range(4):
            j = (k+1) % 4
            m.quad(TRIM, top[k], top[j], I[j], I[k], [(0, row("plain", .1)), (1, row("plain", .1)), (1, row("plain", .5)), (0, row("plain", .5))], 1.1)
            m.quad(WALL, I[k], I[j], B[j], B[k], None, .5)
        g = [p+[0, 0, .12] for p in B]
        m.poly(ASH, g, None, .5)
        q = Mesh()                                          # its lid, slid off and broken in two
        for x, t in ((-.62, .05), (.68, -.09)):
            block(q, (x, w*.92, .06), (L*.46, w*.86, .17), R, yaw=t, tilt=.42)
        m.add(q)
        for x, y, a, b in ((0, -w/2+.1, L, .22), (0, w/2-.1, L, .22), (-L/2+.1, 0, .22, w), (L/2-.1, 0, .22, w)):
            m.solid((x, y, h*.36), (a, b, h*.72))
        m.solid((0, 0, .2), (L, w, .4))
    else:
        m.poly(TRIM, top, [(p[0]/2, row("plain", .5)+p[1]*.12) for p in top], 1.12)
        m.solid((0, 0, h*.42-sunk/2), (L+.16, w+.18, h*.84+sunk))
        craft.turned(m, (0, 0, h-.01), T.Z_, [(0, .13), (.05, .13), (.10, .07), (.19, .09), (.27, .02)], BRZ, "plate", 7)
    return m


def front(w=3.2, h=3.7, door=True, deep=.6, seed=0):
    """A tomb's face: its plane is y = 0, looks to -y. door: shut with a dark leaf's place; False: an open mouth to join a passage."""
    m, R = Mesh(), rand(f"front{w}{seed}")
    f = Face((-w/2, 0, 0), (w/2, 0, 0), (-w/2+.12, .10, h), (w/2-.12, .10, h))
    o = egg(w/2, 0, *T.DOOR)
    g = Polygon([(0, -.3), (w, -.3), (w, h*.86), (w*.80, h*.86), (w*.80, h), (w*.2, h), (w*.2, h*.86), (0, h*.86)])
    faced(m, f, WALL, g, [o, np.array([(w/2-.54, -.4), (w/2+.54, -.4), (w/2+.54, .01), (w/2-.54, .01)])], (.6,), tint=damp(0, 1.5), turn=R.random())
    parts.opening(m, f, o, deep, TRIM, back=None if door else False, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.85, inner=.5)
    if door:
        m.parts[METAL][-1] = tuple(v*.12 if i == 2 else v for i, v in enumerate(m.parts[METAL][-1]))
        m.solid((0, deep+.1, 1.4), (1.7, .3, 2.8))
    T.surround(m, f, o, .30, .15, "web")
    craft.member(m, f.at(w*.12, 3.18, .10), f.at(w*.88, 3.18, .10), .30, .34, STONE, "names", arris=.02, col=1.1)
    craft.member(m, f.at(-.02, h*.86+.05, .02), f.at(w+.02, h*.86+.05, .02), .62, .12, STONE, "a", arris=.02, col=1.1)
    T.shells(m, (-w*.29, .12), (w*.29, .12), h, high=.62, each=.95, thick=.3)
    for s in (0., w):
        P = curve([f.at(s, -.3, .5), f.at(s, .6, .30), f.at(s, 1.8, .12), f.at(s, h*.84, .06), f.at(s, h*1.03, .20), f.at(s, h*1.13, -.02)], 3)
        d = np.gradient(P, axis=0)
        O = unit(np.stack([0*d[:, 0], -d[:, 2], d[:, 1]], 1))
        q = np.linspace(0, 1, len(P))
        sweep(m, TRIM, P-O*.12, .40*(1.2-.75*q**3), .40*(1.2-.7*q**3), O, .8+.3*q)
    for s, (a, b) in enumerate(((-w/2-.05, -.62), (.62, w/2+.05))):
        m.solid(((a+b)/2, .3, h*.43), (b-a, .8, h*.86))
    m.solid((0, .3, (2.7+h)/2), (1.4, .7, h-2.7))
    for x in (-w/2, w/2):                                   # its two flanks, for a front that stands clear of the rock
        q = [(x, 0, -.3), (x, .9, -.3), (x, .9, h*.86), (x, .1, h*.86)]
        m.quad(WALL, *(q if x > 0 else q[::-1]), None, .75)
    T_ = [(-w/2, .1, h*.86), (w/2, .1, h*.86), (w/2, .9, h*.86), (-w/2, .9, h*.86)]
    m.quad(FLOOR, *T_, None, .8)
    return m


def ash_pit(r=1.35, h=.46, warm=True, n=8, seed=0):
    m, R = Mesh(), rand(f"pit{r}")
    A = np.arange(n+1)*math.tau/n+math.pi/n
    ring = lambda q, z: np.array([(q*math.cos(a), q*math.sin(a), z) for a in A])
    lv = [(r+.12, -.05), (r+.12, .10), (r, .16), (r-.03, h-.10), (r+.09, h-.06), (r+.09, h), (r-.24, h), (r-.30, h-.22)]
    for i, ((a, z0), (b, z1)) in enumerate(zip(lv, lv[1:])):
        P = np.stack([ring(a, z0), ring(b, z1)])
        s = "names" if i == 2 else "plain"
        v = (row(s, 1), row(s)) if i == 2 else (row(s, .7), row(s, .4))
        m.grid(TRIM, P, np.stack(np.broadcast_arrays((A*r/2)[None], np.array(v)[:, None]), -1), (.8, .9, 1.05, .8, 1.05, 1.15, .7)[i], False)
        T.assert_out(m, TRIM, (0, 0, 1)) if i in (1, 5) else None
    G = np.stack([ring(q, z) for q, z in ((r-.28, h-.20), (r*.62, h-.13), (r*.30, h-.03), (.01, h+.02))])
    c = np.array([(.50, .49, .48), (.62, .60, .58), (.40, .36, .34), (.20, .16, .15)])
    m.grid(ASH, G, G[..., :2]/2.5, c[:, None]*np.ones((4, n+1, 3)), True)
    T.assert_out(m, ASH, (0, 0, 1))
    m.hull([p for q, z in ((r+.1, 0.), (r+.05, h)) for p in ring(q, z)[:-1]])
    return m


def shell(r=6., h=5.4, crack=None, steps=6, n=30, base=1.2, seed=0, thick=.5):
    """A stepped dome on a low drum. crack: the direction, in radians, that it is split along: it opens at the crown and runs down to the grass."""
    m, R = Mesh(), rand(f"shell{r}")
    half = lambda t: 0. if crack is None else .055+.17*t**1.4     # how wide the split is, in radians, by height
    lv = [(r+.35, -.8), (r+.35, base-.25), (r+.10, base-.12), (r, base)]
    for i in range(1, steps+1):
        t = i/steps*math.pi/2*.93
        z = base+(h-base)*math.sin(t)
        q = r*math.cos(t)
        lv += [(lv[-1][0]-.05, z), (max(q, .4), z+.06)]
    for i, ((a, z0), (b, z1)) in enumerate(zip(lv, lv[1:])):
        t = np.clip((z0-base*.3)/h, 0, 1)
        g = half(t)
        rough = [R.uniform(-.035, .035) for _ in range(2)] if crack is not None else (0, 0)
        c0 = 0. if crack is None else crack
        A = np.linspace(c0+g+rough[0], c0+math.tau-g+rough[1], n+1)
        P = np.array([[(q*math.cos(t_), q*math.sin(t_), z) for t_ in A] for q, z in ((a, z0), (b, z1))])
        flat = abs(z1-z0) < .2 and i > 0
        band = i == 1 and False
        if flat:
            m.grid(TRIM, P, np.stack(np.broadcast_arrays((A*a/2)[None], np.array([row("scallop", .98), row("scallop", .02)] if i > 2 else [row("plain", .2), row("plain", .8)])[:, None]), -1), 1.05, True)
        else:
            m.grid(WALL, P, np.stack(np.broadcast_arrays((A*a/4)[None]+z0*.3, np.array([z0, z1])[:, None]/4+z0*.2), -1), np.array([.58 if i == 0 else .8, 1.05])[:, None, None]*np.ones((2, n+1, 3)), True)
        T.assert_out(m, TRIM if flat else WALL, P[:, n//2].mean(0)*[1, 1, .6])
        if crack is not None:                               # the wall's thickness in the split
            for s, k in ((0, 0), (1, n)):
                p, q = P[0, k], P[1, k]
                e = lambda v: v*[1-thick/max(np.hypot(*v[:2]), thick*1.1)]*3 if False else np.array([v[0]*(1-thick/max(np.hypot(*v[:2]), .7)), v[1]*(1-thick/max(np.hypot(*v[:2]), .7)), v[2]-.15])
                Q = [p, q, e(q), e(p)]
                m.quad(WALL, *Q, None, .55)
                m.quad(WALL, *Q[::-1], None, .55)
    if crack is not None:                                   # the dark inside, so that nobody looks through it at grass
        A = np.linspace(crack-.5, crack+.5, 5)
        P = np.array([[(q*math.cos(t_), q*math.sin(t_), z) for t_ in A] for q, z in ((r-.9, -.5), (r-.9, base), (r*.62, base+(h-base)*.7), (.2, h-.5))])
        m.grid(ASH, P, P[..., [0, 2]]/2.5, .035, True)
        T.assert_out(m, ASH, (math.cos(crack), math.sin(crack), .3))
    else:
        craft.turned(m, (0, 0, lv[-1][1]-.05), T.Z_, [(0, .46), (.14, .48), (.24, .26), (.42, .20), (.66, .34), (.86, .30), (1.05, .14), (1.7, .06), (2.4, .015)], BRZ, "plate", 9)
    for k in range(8):
        a = k*math.tau/8
        if crack is not None and abs((a-crack+math.pi) % math.tau-math.pi) < .2:
            continue
        L = [((r+.35+.5)*1., -.7), (r+.62, .5), (r+.42, base+.3), (r*.93+.1, base+(h-base)*.38), (r*.76+.1, base+(h-base)*.66), (r*.60, base+(h-base)*.93), (r*.46, base+(h-base)*1.06)]
        P = curve([(q*math.cos(a), q*math.sin(a), z) for q, z in L], 3)
        d = np.gradient(P, axis=0)
        o = np.array([math.cos(a), math.sin(a), 0.])
        O = unit(np.array([o*v[2]-T.Z_*(v@o) for v in d]))
        q = np.linspace(0, 1, len(P))
        sweep(m, TRIM, P-O*.18, .62*(1.25-.9*q**1.5), .52*(1.2-.75*q**1.5), O, .72+.35*q)
    m.hull([(q*math.cos(a), q*math.sin(a), z) for a in np.arange(10)*math.tau/10 for q, z in ((r+.35, -.8), (r+.3, base), (r*.72, base+(h-base)*.68), (r*.2, h))])
    return m


def ribs(L=9., w=6., h=5.2, n=5, roof=None, seed=0, down=()):
    """A house of stone ribs, pair by pair along y; roof: the share of its shell that is still on it, from the far end. down: numbers of ribs that have fallen, one side."""
    m, R = Mesh(), rand(f"ribs{L}{seed}")
    Y = np.linspace(0, L, n)
    prof = lambda s: [(s*(w/2+.45), -.5), (s*(w/2+.25), .4), (s*(w/2+.12), 1.6), (s*w*.46, h*.52), (s*w*.33, h*.80), (s*w*.12, h*.97), (-s*w*.05, h*1.06)]
    for i, y in enumerate(Y):
        for s in (-1, 1):
            k = (i, s)
            Q = prof(s)
            if k in down:
                Q = Q[:3]+[(s*w*.485, h*.42)]
            P = curve([(x, y, z) for x, z in Q], 4)
            d = np.gradient(P, axis=0)
            O = unit(np.stack([s*d[:, 2], 0*d[:, 0], -s*d[:, 0]], 1))
            q = np.linspace(0, 1, len(P))
            sweep(m, TRIM, P-O*.2, .60*(1.2-.65*q), .62*(1.15-.6*q), O, .75+.3*q)
            for a, b in ((0, len(P)//3), (len(P)//3, 2*len(P)//3), (2*len(P)//3, len(P)-1)):
                m.hull([P[t]+[0, e, 0]+O[t]*g for t in (a, b) for e in (-.25, .25) for g in (-.25, .3)])
    for s in (-1, 1):                                       # the sill they stand on, and what is left of the walls between
        f = Face((s*(w/2+.1), 0 if s > 0 else L, 0), (s*(w/2+.1), L if s > 0 else 0, 0), (s*(w/2+.05), 0 if s > 0 else L, 3), (s*(w/2+.05), L if s > 0 else 0, 3))
        T.broken(m, f, T.ragged(L, 1.9, .3, seed*3+s+5), .5, tint=damp(0, 1.4))
    if roof:
        y0 = L*(1-roof)
        for s in (-1, 1):
            C = curve([(x, 0, z) for x, z in prof(s)[2:]], 3)
            k = 6                                           # courses of slabs, lapped like a shell's rings
            I = np.linspace(0, len(C)-1, k+1).round().astype(int)
            for j in range(k):
                a, b = C[I[j]], C[I[j+1]]
                n_ = unit([s*(b-a)[2], 0, -s*(b-a)[0]])
                m_ = max(1, round((L-y0)/1.15))
                E = np.linspace(y0-.2, L+.25, m_+1)
                for q, (u, v) in enumerate(zip(E, E[1:])):
                    if (q == 0 and R.random() < .5) or R.random() < .05:
                        continue
                    o, t = .36+R.uniform(0, .05), .10
                    P = [np.array([a[0], u+.01, a[2]])+n_*(o+.10), np.array([a[0], v-.01, a[2]])+n_*(o+.10), np.array([b[0], v-.01, b[2]])*1.+n_*o, np.array([b[0], u+.01, b[2]])+n_*o]
                    c = R.uniform(.72, 1.05)
                    B = [p-n_*t for p in P]
                    uv = [(q*.29+x, y) for x, y in ((0, row("scallop", .97)), (.25, row("scallop", .97)), (.25, row("scallop", .02)), (0, row("scallop", .02)))]
                    fl = lambda X, U, c: (m.quad(TRIM, *X, U, c) if np.cross(X[1]-X[0], X[2]-X[0]) @ X_n(X, B, P) > 0 else m.quad(TRIM, *X[::-1], U[::-1], c))
                    X_n = lambda X, B, P: n_ if X is P else -n_
                    fl(P, uv, c)
                    fl(B, uv, c*.4)
                    m.quad(TRIM, P[0], P[1], B[1], B[0], [(0, .1), (.5, .1), (.5, .12), (0, .12)], c*1.1)
                    T.assert_out(m, TRIM, (0, 0, -1))
    return m
