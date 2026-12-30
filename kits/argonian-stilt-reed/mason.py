"""Stone and brick laid piece by piece: what an arch, a buttress, a coping, a brick stove, a niche and a fallen wall share. Each stone is a block of its own with worn edges,
so a face of them has joints that are deep and an outline that is broken.

    mason.arch(m, (x, y, z), 1.3, .9, out=(0, -1, 0))        # a ring of wedge stones round an opening, about the middle of its spring line
    mason.laid(m, a, b, z0, z1)                               # courses of real bricks from a to b, standing out of the wall on the right of a to b
    mason.coat(m, a, b, shape)                                # what is left of a wall's plaster, with its thickness, as a shapely shape in metres along and up
All metres. `col` is a colour or a function of points [n, 3]."""
import shapely
from shapely.geometry import Polygon

from stock import *  # noqa: F403
from stock import BRICK, CLAY, PLASTER, WHITE, Mesh, V, Z, chance, craft, math, mesh, np, unit

# where each sheet is whole, with no joint and no crack painted in it: (v0, v1) from its top, and the metres it covers
STONE = craft.Stock(WHITE, dict(all=(.008, .118)), 4., "stone")
CLAYS = craft.Stock(CLAY, dict(all=(.25, .37)), 4., "stone")
COAT = craft.Stock(PLASTER, dict(all=(.30, .40)), 4., "stone")
RED = [np.array(c) for c in ((.82, .60, .56), (.96, .74, .68), (.66, .47, .48), (.52, .42, .46), (1., .84, .80), (.78, .54, .46))]          # over the clay's brown: the brick sheet's own tones


def tone(col, P):
    P = np.asarray(P, float).reshape(-1, 3)
    c = np.asarray(col(P) if callable(col) else col, float)
    return np.broadcast_to(c if c.ndim else np.full(3, float(c)), P.shape) if c.ndim < 2 else c


def block(m, front, back, stock=STONE, e=.014, col=1., seed=0, sides=(1, 1, 1, 1)):
    """One stone: `front` its four corners counter-clockwise from outside, `back` the four behind them. e: how far its edges are worn; its light rolls over them.
    sides: which of its flanks are made (from corner i to i+1). 10 triangles, and 2 a flank."""
    F, B = np.asarray(front, float), np.asarray(back, float)
    n = mesh.normal(F)
    c = F.mean(0)
    R = chance(("block", seed, tuple(np.round(c, 2))))
    e = min(e, .24*min(np.linalg.norm(F[1]-F[0]), np.linalg.norm(F[2]-F[1])))
    way = [unit(np.cross(F[(i+1) % 4]-F[i], n)) for i in range(4)]          # out of each flank
    I = np.array([F[i]-(way[i]+way[i-1])*e for i in range(4)])
    O = np.array([F[i]-n*e*.9 for i in range(4)])
    long = unit(F[1]-F[0]) if np.linalg.norm(F[1]-F[0]) >= np.linalg.norm(F[2]-F[1]) else unit(F[2]-F[1])
    up = np.cross(n, long)
    a, b = stock.rows["all"]
    half = np.ptp((np.r_[F, B]-c) @ up)/2
    room = max(0., (b-a)*stock.metres-2*half)
    k = min(1., (b-a)*stock.metres/max(2*half, 1e-6))
    u0, v0 = R.random(), 1-(a+(half*k+R.random()*room)/stock.metres)
    uv = lambda P, d=0.: np.stack([u0+((P-c) @ long+d)/stock.metres, v0+((P-c) @ up)*k/stock.metres], -1)
    m.quad(stock.mat, *I, uv(I), tone(col, I), [n]*4)
    for i in range(4):
        j = (i+1) % 4
        q = np.array([O[i], O[j], I[j], I[i]])
        s = unit(n*.35+way[i])
        m.quad(stock.mat, *q, uv(q), tone(col, q)*1.03, [s, s, n, n])
        if sides[i]:
            q = np.array([B[i], B[j], O[j], O[i]])
            t = np.stack([u0+.31*i+((q-c) @ unit(F[j]-F[i]))/stock.metres, 1-(a+.004+np.clip(((q-c) @ -n)/stock.metres, 0, b-a-.008))], -1)
            m.quad(stock.mat, *q, t, tone(col, q)*.86, [way[i], way[i], s, s])


def bar(m, a, b, wide, deep, stock=STONE, n=None, out=(0, -1, 0), e=.016, col=1., seed=0, gap=.008, long=.8, wander=.10):
    """A line of cut stones from a to b, their faces looking `out`: a coping, a sill, a string course, a jamb. wide: across the line and the way they look; deep: back from the face."""
    a, b, o = V(*a), V(*b), unit(out)
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    t = np.cross(o, u)
    R = chance(("bar", seed, round(L, 2)))
    n = n or max(1, round(L/long))
    S = np.r_[0, np.sort([(i+R.uniform(-wander, wander)*2)/n for i in range(1, n)]), 1]*L
    for i, (s, q) in enumerate(zip(S, S[1:])):
        w = wide/2*R.uniform(1-wander*.5, 1.)
        f = o*R.uniform(-.5, .5)*wander*.08
        F = [a+u*(s+gap/2)+t*w*(-1)+f, a+u*(q-gap/2)+t*w*(-1)+f, a+u*(q-gap/2)+t*w+f, a+u*(s+gap/2)+t*w+f]
        F = F if mesh.normal(F) @ o > 0 else F[::-1]
        c = R.uniform(.86, 1.02)
        block(m, F, [p-o*(deep+0.)-f for p in F], stock, e, (lambda P, c=c: tone(col, P)*c), seed+i)


def arch(m, at, half, rise, tall=.26, deep=.3, proud=.06, n=11, out=(0, -1, 0), stock=STONE, col=1., seed=0, key=True, a0=0., a1=math.pi, gap=.010, e=.016, joint=BRICK, lost=()):
    """A ring of wedge stones round an opening `half` wide to each side and `rise` high over its spring line, whose middle is `at` on the wall's face. No two of one height; the keystone, if any,
    stands out. a0, a1: from the right spring round to the left. lost: which stones have gone. joint: the sheet of the mortar behind them, None for none."""
    at, o = V(*at), unit(out)
    x = unit(np.cross(Z, o))          # to the right of one who looks at the face
    R = chance(("arch", seed, n))
    E = lambda t, k: at+x*(half+k)*math.cos(t)+Z*(rise+k)*math.sin(t)
    W = [1.]*n
    if key and n % 2:
        W[n//2] = 1.12
    W = np.array([w*R.uniform(.93, 1.07) for w in W])
    A = a0+(a1-a0)*np.r_[0, np.cumsum(W)]/W.sum()
    g = gap/2/max(half, .05)
    for i, (s, t) in enumerate(zip(A, A[1:])):
        if joint:
            q = [E(s, tall*.05), E(s, tall*.93), E(t, tall*.93), E(t, tall*.05)]
            q = [p+o*(proud-.03) for p in q]
            m.quad(joint, *(q if mesh.normal(q) @ o > 0 else q[::-1]), None, tone(col, q)*.42)
            q = [E(s, .012)+o*(proud-.02), E(t, .012)+o*(proud-.02), E(t, .012)-o*deep, E(s, .012)-o*deep]
            m.quad(joint, *(q if mesh.normal(q) @ (at-q[0]) > 0 else q[::-1]), None, tone(col, q)*.36)
        if i in lost:
            continue
        mid = key and n % 2 and i == n//2
        h = tall*(1.22 if mid else R.uniform(.90, 1.06))
        p = o*(proud*(1.6 if mid else R.uniform(.82, 1.12)))
        F = [E(s+g, 0)+p, E(s+g, h)+p, E(t-g, h)+p, E(t-g, 0)+p]
        F = F if mesh.normal(F) @ o > 0 else F[::-1]
        c = R.uniform(.84, 1.03)
        block(m, F, [q-p-o*deep for q in F], stock, e, (lambda P, c=c: tone(col, P)*c), seed*31+i)


def laid(m, a, b, z0, z1, keep=None, course=.078, long=.235, proud=.022, gap=.012, col=1., seed=0, bed=True, stock=CLAYS, tones=RED, rough=.35, e=.007):
    """Courses of bricks along a wall's face from a to b (its outside on the right), each one modelled. keep(s, h): which are there, s along and h over z0. bed: the mortar behind them. 10 triangles a brick."""
    a, b = V(*a[:2], z0), V(*b[:2], z0)
    L, H = np.linalg.norm(b-a), z1-z0
    u = (b-a)/L
    o = np.cross(u, Z)
    R = chance(("laid", seed, round(L, 2)))
    n = max(1, round(H/course))
    h = H/n
    if bed:
        m.quad(BRICK, a, b, b+Z*H, a+Z*H, None, np.array([.42, .40, .36]))
    for j in range(n):
        s = -long*(.5*(j % 2)+R.uniform(0, .05))
        while s < L-.02:
            w = long*(R.uniform(.92, 1.08) if R.random() > .12 else .5)
            p, q = max(0, s)+gap/2, min(L, s+w)-gap/2
            s += w
            if q-p < .03 or keep and not keep((p+q)/2, (j+.5)*h):
                continue
            d = o*proud*R.uniform(1-rough, 1+rough)
            t = R.uniform(-.0035, .0035)
            F = [a+u*p+Z*(j*h+gap/2+t)+d, a+u*q+Z*(j*h+gap/2-t)+d, a+u*q+Z*((j+1)*h-gap/2-t)+d, a+u*p+Z*((j+1)*h-gap/2+t)+d]
            c = R.choice(tones)*R.uniform(.80, 1.02)
            block(m, F, [f-d for f in F], stock, e, (lambda P, c=c: tone(col, P)*c), seed*7+j, sides=(0, 0, 0, 0))


def blob(x, z, rx, rz, seed=0, rough=.22, n=46):
    """A torn round shape, as plaster falls."""
    R = chance(("blob", seed, round(x, 2), round(z, 2)))
    p = [R.uniform(0, 6.28) for _ in range(5)]
    A = np.linspace(0, math.tau, n, endpoint=False)
    k = [1+rough*(.5*math.sin(2*a+p[0])+.45*math.sin(3*a+p[1])+.35*math.sin(5*a+p[2])+.3*math.sin(8*a+p[3])+.22*math.sin(13*a+p[4]))+R.uniform(-rough, rough)*.42 for a in A]
    return Polygon([(x+rx*q*math.cos(a), z+rz*q*math.sin(a)) for a, q in zip(A, k)]).buffer(0)


def coat(m, a, b, shape, z0=0., thick=.035, mat=PLASTER, col=1., core=.62):
    """What is left of the plaster on a wall from a to b (outside on the right): `shape` in metres along and over z0, thick, its broken lip paler than its face."""
    a, b = V(*a[:2], z0), V(*b[:2], z0)
    u = unit(b-a)
    o = np.cross(u, Z)
    at = lambda s, h, d: a+u*s+Z*h+o*d
    uv = lambda c: np.stack([c[:, 0]/4+.13, (c[:, 1]+z0)/4], -1)
    for g in shapely.get_parts(shape):
        if g.geom_type != "Polygon" or g.area < .004:
            continue
        g = shapely.orient_polygons(g)
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
            c = np.array(shapely.orient_polygons(t).exterior.coords)[:3]
            P = np.array([at(s, h, thick) for s, h in c])
            m.tris(mat, P, uv(c), tone(col, P), None)
        for r in (g.exterior, *g.interiors):          # the lip slopes back to the brick
            c = np.array(r.coords)[:-1]
            d = np.roll(c, -1, 0)-np.roll(c, 1, 0)
            w = np.stack([d[:, 1], -d[:, 0]], 1)/np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
            for i in range(len(c)):
                j = (i+1) % len(c)
                (s0, h0), (s1, h1) = c[i]+w[i]*thick*.6, c[j]+w[j]*thick*.6
                q = [at(s0, h0, .0), at(s1, h1, .0), at(*c[j], thick), at(*c[i], thick)]
                m.quad(COAT.mat, *q, uv(np.array([c[i]+w[i]*.05, c[j]+w[j]*.05, c[j], c[i]])), tone(col, q)*np.array([[core], [core], [1.], [1.]])*np.array([1., .97, .90]))


def stone(m, at, size, yaw=0., tilt=0., stock=STONE, col=1., seed=0, rough=.16):
    """A tumbled stone: a box whose corners have all gone their own way, its top and flanks worn. 26 triangles."""
    R = chance(("stone", seed))
    w, d, h = size
    c, s = math.cos(yaw), math.sin(yaw)
    P = {}
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (0, 1):
                q = V(x*w/2*R.uniform(1-rough, 1+rough)*(1-.10*z), y*d/2*R.uniform(1-rough, 1+rough)*(1-.10*z), h*z*R.uniform(1-rough, 1)+x*w/2*tilt)
                P[x, y, z] = V(at[0]+c*q[0]-s*q[1], at[1]+s*q[0]+c*q[1], at[2]+q[2])
    top = [P[-1, -1, 1], P[1, -1, 1], P[1, 1, 1], P[-1, 1, 1]]
    low = [P[-1, -1, 0], P[1, -1, 0], P[1, 1, 0], P[-1, 1, 0]]
    block(m, top, low, stock, min(size)*.20, (lambda p, k=R.uniform(.84, 1.04): tone(col, p)*k), seed)


def footing(line, z0, z1, wide=.55, stock=STONE, col=1., seed=0, gone=.12, course=.34):
    """The stump of a wall of cut stone along points (x, y): courses from z0 up to a head that breaks off between z0 and z1, its stones lying on each other a little out of true. Two stones thick."""
    m = Mesh()
    R = chance(("footing", seed))
    at = 0.
    for a, b in zip(line, line[1:]):
        a, b = V(*a, 0), V(*b, 0)
        L = np.linalg.norm(b-a)
        u = (b-a)/L
        yaw = math.atan2(u[1], u[0])
        n = max(1, round((z1-z0)/course))
        for j in range(n):
            s = -R.uniform(0, .4)
            while s < L:
                w = R.uniform(.55, 1.05)
                top = .5+.5*math.sin((at+s)*1.1+seed)*math.cos((at+s)*.47+seed*2)
                if (j == 0 or j/n < top) and R.random() > gone:
                    p = a+u*(s+w/2)+np.cross(Z, u)*R.uniform(-.05, .05)
                    stone(m, (*p[:2], z0+j*course), (w-.02, wide*R.uniform(.86, 1.05), course*.99), yaw+R.uniform(-.05, .05), R.uniform(-.03, .03), stock, col, seed*100+j*37+int((at+s)*10), .06)
                s += w
        at += L
        m.solid((*((a+b)/2)[:2], (z0+z1)/2), (L, wide, z1-z0), yaw)
    return m
