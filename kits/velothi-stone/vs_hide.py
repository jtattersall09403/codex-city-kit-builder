"""What the Dunmer of Thornmarsh put up themselves: hide sewn over hoops, stone cut square, terraces with no bend in them.

    hide_dome(r, h)      a netch-hide house, lit through: its door is a low porch of stone and hoop
    barn(w, d, h)        a square stone barn with a slab roof
    hide_room(r, h)      the inside of a hide dome
"""
from vs_stock import *  # noqa: F401,F403
from vs_stock import WALL, TRIM, FLOOR, METAL, HIDE, PLANK, BRZ, WOOD, DARK, ROPE, FIBRE, CUT, Face, Mesh, Polygon, block, box, craft, curve, damp, egg, faced, math, mesh, np, parts, rand, row, sh, strip, sweep, tube, unit
import vs_tower as T

STONE = craft.Stock(TRIM, dict(a=CUT["plain"], end=CUT["plain"]), 2., "stone")


def _skin(r, h, nu=28, nv=7, k=1., gap=None, sag=.05, hoops=14):
    A = np.linspace(0, math.tau, nu+1) if gap is None else np.linspace(-math.pi/2+gap, 1.5*math.pi-gap, nu+1)
    V = np.linspace(0, 1, nv+1)
    q = r*np.cos(V*math.pi/2)**.72*k
    z = h*np.sin(V*math.pi/2)**.95*k
    dip = 1-sag*np.abs(np.sin(A*hoops/2))[None]*np.sin(V*math.pi)[:, None]
    q = np.maximum(q, .30)
    return A, V, np.stack([q[:, None]*dip*np.cos(A)[None], q[:, None]*dip*np.sin(A)[None], np.broadcast_to(z[:, None], (nv+1, nu+1))], -1)


def hide_dome(r=4., h=4.4, wall=.9, seed=0):
    """Door to -y. Stands on z = 0: a low ring of black stone, the hide over fourteen hoops, a horn vent at its crown."""
    m, R = Mesh(), rand(f"hide{r}")
    n = 14
    q = r/math.cos(math.pi/n)
    B = -math.pi/2+math.pi/n+np.arange(n)*math.tau/n
    P = np.stack([q*np.cos(B), q*np.sin(B)], 1)
    for i in range(n):
        a, b = P[i-1], P[i]
        if i == 0:
            continue                                        # the porch stands here
        f = Face((*a, -.4), (*b, -.4), (*(a*.985), wall), (*(b*.985), wall))
        faced(m, f, WALL, tint=damp(0., 1.), turn=i*.21)
    parts.ringstrip(m, P*.985, wall-.14, wall, .10, TRIM, strip("scallop"), flags=[0 if i == n-1 else 1 for i in range(n)], col=1.05, back=.25)
    A, V, G = _skin(r*.985, h, 56, 8, hoops=n)
    G = G+[0, 0, wall]
    uv = np.stack(np.broadcast_arrays((A*r/3)[None], (V*h*1.3/3)[:, None]), -1)
    tint = np.interp(V, [0, .5, 1], [1.05, .95, .7])
    m.grid(HIDE, G, uv, tint[:, None, None]*np.ones((9, 57, 3)), True)
    T.assert_out(m, HIDE, (0, 0, 1))
    for i in range(n):                                      # the hoops show as ridges, bound at the ring
        a = i*math.tau/n
        t = np.linspace(0, .93, 9)
        c = np.stack([np.maximum(r*.985*np.cos(t*math.pi/2)**.72, .3)*math.cos(a), np.maximum(r*.985*np.cos(t*math.pi/2)**.72, .3)*math.sin(a), wall+h*np.sin(t*math.pi/2)**.95], 1)
        tube(m, PLANK, c*[1.004, 1.004, 1.], np.linspace(.055, .035, 9), 6, .75)
        craft.turned(m, (c[0][0]*1.0, c[0][1]*1.0, wall-.06), T.Z_, [(0, .10), (.16, .10), (.22, .07)], BRZ, "plate", 7)
    z = wall+h
    craft.turned(m, (0, 0, z-.10), T.Z_, [(0, .46), (.12, .50), (.20, .38), (.42, .30), (.60, .40), (.66, .40)], WOOD, "beam0", 10)
    for i in range(3):
        a = i*math.tau/3+.5
        K = curve([(.34*math.cos(a), .34*math.sin(a), z+.40), (.55*math.cos(a), .55*math.sin(a), z+.95), (.30*math.cos(a), .30*math.sin(a), z+1.55), (-.1*math.cos(a), -.1*math.sin(a), z+1.9)], 3)
        d = np.gradient(K, axis=0)
        o = np.array([math.cos(a), math.sin(a), 0.])
        O = unit(np.array([o*v[2]-T.Z_*(v@o) for v in d]))
        sweep(m, TRIM, K, np.linspace(.12, .02, len(K)), np.linspace(.12, .02, len(K)), O, 1.1)
    # the porch: the doorway of the stone people, a hood of hide on two hoops
    w = 2.5
    y0, y1 = -r-1.1, -r*.90
    f = Face((-w/2, y0, 0), (w/2, y0, 0), (-w/2, y0, 3.3), (w/2, y0, 3.3))
    g = Polygon(egg(w/2, -.0, w, 3.3, foot=.98))
    o = egg(w/2, 0, *T.DOOR)
    faced(m, f, WALL, g, [o], (.6,), tint=damp(0., 1.), turn=.3)
    parts.opening(m, f, o, .42, TRIM, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.8, inner=.4)
    m.parts[METAL][-1] = tuple(v*.12 if i == 2 else v for i, v in enumerate(m.parts[METAL][-1]))
    T.surround(m, f, o, .26, .12, "web")
    p = egg(0, 0, w, 3.3, foot=.98)
    s = np.r_[p[1:], p[:1]]
    for a, b in zip(s, s[1:]):
        Q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
        low = max(a[1], b[1]) < .9
        m.quad(WALL if low else HIDE, *Q, None, .9)
        T.assert_out(m, WALL if low else HIDE, (a[0]+b[0], 0, a[1]+b[1]-3.))
    for y in (y0+.02, (y0+y1)/2):
        tube(m, PLANK, [(x*1.03, y, zz*1.015) for x, zz in s], .06, 6, .75)
    m.hull([(x, y, zz) for x, zz in p[::2] for y in (y0+.3, y1)])
    m.hull([(q*c_*math.cos(a), q*c_*math.sin(a), zz) for a in B for c_, zz in ((1, -.4), (1, wall))])
    m.hull([(r*c_*math.cos(a), r*c_*math.sin(a), wall+zz) for a in B for c_, zz in ((.97, 0), (.75, h*.62), (.2, h))])
    return m


def hide_room(r=3.6, h=3.9, wall=1.0, seed=0, n=14):
    """One round room, gold by day. Its door is at -y, through a short porch."""
    m, R = Mesh(), rand(f"hroom{r}")
    q = r/math.cos(math.pi/n)
    B = -math.pi/2+math.pi/n+np.arange(n)*math.tau/n
    P = np.stack([q*np.cos(B), q*np.sin(B)], 1)
    for i in range(n):
        a, b = P[i], P[i-1]
        if i == 0:
            continue
        f = Face((*a, 0), (*b, 0), (*a, wall), (*b, wall))
        faced(m, f, WALL, None, (), (.4,), tint=lambda X: (.65+.35*np.clip(X[:, 2]/.8, 0, 1))[:, None]*np.ones(3), turn=i*.17)
        m.solid(f.at(f.L/2, wall/2, -.2), (f.L+.1, .4, wall), f.yaw())
        m.solid(f.at(f.L/2, wall+1.2, -.1), (f.L, .3, 2.4), f.yaw())
    O = [P[i] for i in range(n)][::-1]
    parts.ringstrip(m, O, wall-.12, wall, .06, TRIM, strip("rib"), flags=[0 if i == n-1 else 1 for i in range(n)], col=1.05, back=.2)
    A, V, G = _skin(r*1.0, h, 56, 8, hoops=n)
    G = G+[0, 0, wall]
    uv = np.stack(np.broadcast_arrays((A*r/3)[None], (V*h*1.3/3)[:, None]), -1)
    door = lambda T3: (np.abs(np.arctan2(T3[..., 0], -T3[..., 1])) < .26) & (T3[..., 2] < 2.9) & (T3[..., 1] < 0)
    m.grid(HIDE, G, uv, np.interp(V, [0, .5, 1], [.95, 1., .7])[:, None, None]*np.ones((9, 57, 3)), True)
    T.assert_out(m, HIDE, (0, 0, -1))
    X, U, C, N = m.parts[HIDE][-1]
    k = ~door(X.mean(1))
    m.parts[HIDE][-1] = (X[k], U[k], C[k], N[k])
    for i in range(n):
        a = i*math.tau/n
        t = np.linspace(0, .95, 9)
        c = np.stack([np.maximum(r*np.cos(t*math.pi/2)**.72, .3)*math.cos(a), np.maximum(r*np.cos(t*math.pi/2)**.72, .3)*math.sin(a), wall+h*np.sin(t*math.pi/2)**.95], 1)
        tube(m, PLANK, c*[.985, .985, 1.], np.linspace(.065, .045, 9), 7, .8)
        craft.turned(m, (c[0][0]*.985, c[0][1]*.985, wall-.02), T.Z_, [(0, .09), (.12, .09), (.18, .06)], BRZ, "plate", 7)
    for z, k in ((.42, None), (.74, None)):                 # two rings of withy that hold the hoops apart
        q2 = r*math.cos(z*math.pi/2)**.72*.965
        tube(m, PLANK, [(q2*math.cos(a), q2*math.sin(a), wall+h*math.sin(z*math.pi/2)**.95) for a in np.linspace(0, math.tau, 25)], .035, 5, .7)
    craft.turned(m, (0, 0, wall+h-.22), T.Z_, [(0, .34), (.10, .42), (.26, .40)], WOOD, "beam0", 12)
    w = 2.3                                                 # the porch, from within
    p = egg(0, 0, w, 3.0, foot=.98)
    s = np.r_[p[1:], p[:1]]
    y0, y1 = -r-1.0, -r*.93
    for a, b in zip(s, s[1:]):
        Q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
        mat = WALL if max(a[1], b[1]) < 1. else HIDE
        m.quad(mat, *Q, None, .8)
        T.assert_out(m, mat, (-(a[0]+b[0]), 0, 2.4-(a[1]+b[1])))
    tube(m, PLANK, [(x*.99, y1, zz*.995) for x, zz in s], .09, 7, .8)
    f = Face((w/2, y0, 0), (-w/2, y0, 0), (w/2, y0, 3.), (-w/2, y0, 3.))
    o = egg(w/2, 0, *T.DOOR)
    faced(m, f, WALL, Polygon(p+[w/2, 0]), [o])
    parts.opening(m, f, o, .4, TRIM, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.8, inner=.4)
    m.parts[METAL][-1] = tuple(v*.12 if i == 2 else v for i, v in enumerate(m.parts[METAL][-1]))
    T.surround(m, f, o, .22, .08, "web")
    m.solid((0, y0-.5, 1.4), (2.4, .3, 2.8))
    for x in (-w/2-.1, w/2+.1):
        m.solid((x, (y0+y1)/2, 1.4), (.2, y1-y0+.4, 2.8))
    F = [(*v, 0.) for v in P]
    m.poly(FLOOR, F, None, .92)
    m.quad(FLOOR, (-w/2, y0-.5, .0), (w/2, y0-.5, .0), (w/2, -r*.95, .0), (-w/2, -r*.95, .0), None, .85)
    m.solid((0, -.6, -.2), (2*q, 2*q+1.4, .4))
    return m


def barn(w=7., d=9., h=4.2, rise=1.6, holes=0, seed=0, vents=True):
    """Square cut, straight, no curve but the door. Door to -y. Its roof is slabs on a low pitch, its ends hipped by one stone."""
    m, R = Mesh(), rand(f"barn{w}{d}{seed}")
    a, b = w/2, d/2
    C = [(-a, -b), (a, -b), (a, b), (-a, b)]
    for i in range(4):
        p, q = np.array(C[i]), np.array(C[(i+1) % 4])
        f = Face((*p, -.4), (*q, -.4), (*(p*.985), h), (*(q*.985), h))
        hs = []
        if i == 0:
            o = egg(f.L/2, .4, *T.DOOR)
            hs = [o, np.array([(f.L/2-.55, -.1), (f.L/2+.55, -.1), (f.L/2+.55, .41), (f.L/2-.55, .41)])]
            parts.opening(m, f, o, .42, TRIM, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.8, inner=.4)
            m.parts[METAL][-1] = tuple(v*.12 if k == 2 else v for k, v in enumerate(m.parts[METAL][-1]))
            T.surround(m, f, o, .30, .14, "web")
        elif vents:
            for s in np.linspace(f.L*.2, f.L*.8, 3):
                o = np.array([(s-.16, h-.6), (s+.16, h-.6), (s+.16, h+.10), (s-.16, h+.10)])
                hs.append(o)
                parts.opening(m, f, o, .4, TRIM, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.7, inner=.3)
                m.parts[METAL][-1] = tuple(v*.08 if k == 2 else v for k, v in enumerate(m.parts[METAL][-1]))
        faced(m, f, WALL, None, hs, (1., 2.), tint=damp(0., 1.7), turn=i*.3)
        for s in ([.45, f.L-.45] if i in (0, 2) else np.linspace(.45, f.L-.45, 4)):      # straight buttresses, level heads
            c = f.at(s, 0, .16)
            block(m, (*c[:2], -.4), (.7, .5, h*.78+.4), R, yaw=f.yaw(), solid=False, col=.85)
    Q = np.array(C)*.985
    parts.ringstrip(m, Q, h-.36, h, .16, TRIM, strip("rib"), col=1.05, back=.1)
    ov = .42
    A, B = a+ov, b+ov
    ridge = [np.array([0, -B+A*.85, h+rise]), np.array([0, B-A*.85, h+rise])]
    corners = [np.array([x*A/a*1., y*B/b*1., h]) for x, y in C]
    planes = [([corners[0], corners[1]], [ridge[0], ridge[0]]), ([corners[1], corners[2]], [ridge[0], ridge[1]]), ([corners[2], corners[3]], [ridge[1], ridge[1]]), ([corners[3], corners[0]], [ridge[1], ridge[0]])]
    for i, ((p, q), (s, t)) in enumerate(planes):
        n = 5
        for j in range(n):                                  # lapped courses of slab, each with a lip
            u0, u1 = j/n, (j+1)/n
            P = [p+(s-p)*u0, q+(t-q)*u0, q+(t-q)*u1, p+(s-p)*u1]
            up = np.array([0, 0, .13])
            L = np.linalg.norm(P[1]-P[0])
            X = [P[0]+up, P[1]+up, P[2]+up*.3, P[3]+up*.3]
            uv = [(np.dot(x-p, unit(q-p))/4+j*.27+i*.4, u0*1.1+k*.24) for x, k in zip(X, (0, 0, 1, 1))]
            m.quad(FLOOR, *X, uv, R.uniform(.85, 1.02)) if np.linalg.norm(X[2]-X[3]) > .01 else m.tris(FLOOR, X[:3], uv[:3], .95)
            m.quad(TRIM, P[0]-up*.2, P[1]-up*.2, X[1], X[0], [(0, row("plain", .6)), (L/2, row("plain", .6)), (L/2, row("plain", .2)), (0, row("plain", .2))], 1.0)
    m.poly(FLOOR, [c-[0, 0, .03] for c in corners[::-1]], None, .4)
    craft.member(m, ridge[0]+[0, -.2, .10], ridge[1]+[0, .2, .10], .42, .22, STONE, "a", arris=.03, col=1.1)
    for p in corners:
        r_ = ridge[0] if p[1] < 0 else ridge[1]
        craft.member(m, p+[0, 0, .14], r_+[0, 0, .08], .30, .16, STONE, "a", arris=.02, col=1.05)
    m.solid((0, 0, h/2-.2), (w, d, h+.4))
    m.hull([*(c for c in corners), *ridge])
    return m


def hoop_fence(L=4., h=1.0, seed=0):
    m, R = Mesh(), rand(f"fence{L}{seed}")
    n = round(L/1.3)
    for i in range(n+1):
        x = i*L/n
        craft.member(m, (x, 0, -.4), (x+R.uniform(-.05, .05), R.uniform(-.05, .05), h+.12), .10, .10, WOOD, "beam0", arris=.012, up=(0, 1, 0))
    for z in (h*.45, h*.92):
        for i in range(n):
            craft.member(m, (i*L/n-.1, .07, z+R.uniform(-.03, .03)), ((i+1)*L/n+.1, .07, z+R.uniform(-.03, .03)), .05, .09, WOOD, f"board{i % 4}", arris=.008)
    m.solid((L/2, 0, h/2), (L, .2, h))
    return m
