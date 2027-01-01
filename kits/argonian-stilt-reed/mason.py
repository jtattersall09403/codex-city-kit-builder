"""Stone and brick laid piece by piece: what an arch, a buttress, a coping, a brick stove, a niche and a fallen wall share. Each stone is a block of its own with worn edges,
so a face of them has joints that are deep and an outline that is broken.

    mason.arch(m, (x, y, z), 1.3, .9, out=(0, -1, 0))        # a ring of wedge stones round an opening, about the middle of its spring line
    mason.laid(m, a, b, z0, z1)                               # courses of real bricks from a to b, standing out of the wall on the right of a to b
    mason.coat(m, a, b, shape)                                # what is left of a wall's plaster, with its thickness, as a shapely shape in metres along and up
All metres. `col` is a colour or a function of points [n, 3]."""
import shapely
from shapely.geometry import Polygon

from stock import *  # noqa: F403
from stock import BRICK, CLAY, PLASTER, WHITE, WOOD, Mesh, V, Z, chance, craft, math, mesh, np, unit

# where each sheet is whole, with no joint and no crack painted in it: (v0, v1) from its top, and the metres it covers
STONE = craft.Stock(WHITE, dict(all=(.008, .118)), 4., "stone")
CALM = [(.13, .46, .150, .285), (.355, .52, .785, .875), (.75, .99, .785, .870), (.67, .85, .555, .635), (.11, .245, .655, .765), (.245, .40, .31, .43)]          # and where that sheet is dressed stone with a fine grain: (u0, u1, v0, v1), v from its top
CLAYS = craft.Stock(CLAY, dict(all=(.25, .37)), 4., "stone")
COAT = craft.Stock(PLASTER, dict(all=(.30, .40)), 4., "stone")
RED = [np.array(c) for c in ((.82, .60, .56), (.96, .74, .68), (.66, .47, .48), (.52, .42, .46), (1., .84, .80), (.78, .54, .46))]          # over the clay's brown: the brick sheet's own tones


def tone(col, P):
    P = np.asarray(P, float).reshape(-1, 3)
    c = np.asarray(col(P) if callable(col) else col, float)
    return np.broadcast_to(c if c.ndim else np.full(3, float(c)), P.shape) if c.ndim < 2 else c


def calm(R, w, h, metres=4.):
    """Where on the stone's sheet a face w long and h high lies with a fine even grain: its middle (u, v), and the scale that makes it fit."""
    c = [(a, b, p, q) for a, b, p, q in CALM if (b-a)*metres > w and (q-p)*metres > h] or [CALM[0]]
    a, b, p, q = c[R.randrange(len(c))]
    k = min(1., .98*(b-a)*metres/max(w, 1e-6), .98*(q-p)*metres/max(h, 1e-6))
    du, dv = (b-a)/2-k*w/2/metres, (q-p)/2-k*h/2/metres
    return (a+b)/2+R.uniform(-du, du), 1-(p+q)/2+R.uniform(-dv, dv), k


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
    if stock is STONE:
        u0, v0, k = calm(R, 2*np.abs((np.r_[F, B]-c) @ long).max(), 2*half)
    ku = k if stock is STONE else 1.
    uv = lambda P, d=0.: np.stack([u0+((P-c) @ long+d)*ku/stock.metres, v0+((P-c) @ up)*k/stock.metres], -1)
    m.quad(stock.mat, *I, uv(I), tone(col, I), [n]*4)
    for i in range(4):
        j = (i+1) % 4
        q = np.array([O[i], O[j], I[j], I[i]])
        s = unit(n*.35+way[i])
        m.quad(stock.mat, *q, uv(q), tone(col, q)*1.03, [s, s, n, n])
        if sides[i]:
            q = np.array([B[i], B[j], O[j], O[i]])
            if stock is STONE:
                e_ = unit(F[j]-F[i])
                qc = q.mean(0)
                us, vs, ks = calm(R, 2*np.abs((q-qc) @ e_).max(), 2*np.abs((q-qc) @ n).max())
                m.quad(stock.mat, *q, np.stack([us+((q-qc) @ e_)*ks/stock.metres, vs+((q-qc) @ n)*ks/stock.metres], -1), tone(col, q)*.86, [way[i], way[i], s, s])
                continue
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


def _worn(m, F, d, stock, c, col, R, k):
    """An old brick: F its face, d how it stands out of the mortar."""
    F, n = np.asarray(F, float), unit(d)
    L, H = np.linalg.norm(F[1]-F[0]), np.linalg.norm(F[3]-F[0])
    ls, lt = .007/L, .007/H
    ss, ts = [0, ls*1.3, .3+R.uniform(-.06, .06), .68+R.uniform(-.06, .06), 1-ls*1.3, 1], [0, lt*1.5, 1-lt*1.5, 1]
    gone = {(R.choice((1, 4)), R.choice((1, 2))): R.uniform(.4, 1.) for _ in range(R.choice((0, 1, 1, 2)))}
    P, T = np.zeros((4, 6, 3)), np.zeros((4, 6))
    for j, t in enumerate(ts):
        for i, s in enumerate(ss):
            edge = i in (0, 5) or j in (0, 3)
            p = (F[0]*(1-s)+F[1]*s)*(1-t)+(F[3]*(1-s)+F[2]*s)*t
            chip = gone.get((min(4, max(1, i)), min(2, max(1, j))), 0.)
            out = -np.linalg.norm(d)*1.05 if edge else R.gauss(0, .0016)*k-(.0016 if i in (1, 4) else 0)*k*R.random()*1.6-.010*k*chip
            P[j, i] = p+n*out+(0 if edge else (F[1]-F[0])*R.gauss(0, .005)+(F[3]-F[0])*R.gauss(0, .014))*k
            T[j, i] = (.50 if edge else R.uniform(.80, 1.12)*(1.22 if chip else 1.))
    a, b = stock.rows["all"]
    u0, v0 = R.random(), a+.02+R.random()*max(0., b-a-.04-H/stock.metres)
    uv = np.array([[(u0+s*L/stock.metres, v0+t*H/stock.metres) for s in ss] for t in ts])
    C = T[..., None]*np.broadcast_to(tone(col, P.reshape(-1, 3)), (24, 3)).reshape(4, 6, 3)*c
    m.grid(stock.mat, P, uv, C, True, flip=bool(np.cross(P[1, 3]-P[1, 2], P[2, 2]-P[1, 2]) @ n < 0))


def laid(m, a, b, z0, z1, keep=None, course=.078, long=.235, proud=.022, gap=.012, col=1., seed=0, bed=True, stock=CLAYS, tones=RED, rough=.35, e=.007, worn=0.):
    """Courses of bricks along a wall's face from a to b (its outside on the right), each one modelled. keep(s, h): which are there, s along and h over z0. bed: the mortar behind them. 10 triangles a brick.
    worn: over 0, old bricks: the face of each uneven, its arrises chipped and a corner or two gone, courses not quite level. 30 triangles a brick."""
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
            if worn:
                _worn(m, F, d, stock, c, col, R, worn)
                continue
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


def rock(m, at, size, yaw=0., tilt=(0., 0.), col=1., seed=0, n=3, round_=5., rough=.10, stock=STONE):
    """A stone the water has had for an age: a cut block or a boulder with every edge gone round and hollows in it, its light smooth over it. round_: 2 a cobble, 9 still a block.
    12 n^2 triangles. at: the middle of its foot."""
    R = chance(("rock", seed))
    S = np.linspace(-1, 1, n+1)
    h = np.asarray(size, float)/2
    K = [(np.array([R.gauss(0, 1) for _ in range(3)])*1.5, R.uniform(0, 6.3), R.uniform(.4, 1.)) for _ in range(5)]
    cy, sy = math.cos(yaw), math.sin(yaw)
    M = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1.]])

    def skin(q):
        q = np.asarray(q, float)
        d = q/(np.abs(q)**round_).sum(-1, keepdims=True)**(1/round_)
        k = 1+rough*sum(a*np.sin(d @ f+p) for f, p, a in K)/2.2
        x = d*k[..., None]*h
        x[..., 2] += x[..., 0]*tilt[0]+x[..., 1]*tilt[1]+h[2]
        return x @ M.T+np.asarray(at, float)

    c = np.asarray(at, float)+Z*h[2]
    shade = R.uniform(.86, 1.04)
    for ax in range(3):
        for s in (-1, 1):
            if ax == 2 and s < 0:
                continue
            i, j = [k for k in range(3) if k != ax]
            Q = np.zeros((n+1, n+1, 3))
            Q[..., ax] = s
            Q[..., i], Q[..., j] = np.meshgrid(S, S)
            P = skin(Q)
            r_ = Q/(np.abs(Q)**round_).sum(-1, keepdims=True)**(1/round_)
            g = np.sign(r_)*np.abs(r_)**(round_-1)/h          # the solid's own normal, so that no seam shows where two faces of the net meet
            g = g @ M.T
            g /= np.maximum(np.linalg.norm(g, axis=-1), 1e-9)[..., None]
            u0, v0, k_ = calm(R, 2*h[i]*1.1, 2*h[j]*1.1, stock.metres)
            uv = np.stack([u0+Q[..., 0 if i == 0 else 1]*h[i]*k_/stock.metres, v0+Q[..., 2 if j == 2 else 1]*h[j]*k_/stock.metres], -1)
            C = tone(col, P.reshape(-1, 3)).reshape(P.shape)*shade*(.78+.22*np.clip(g[..., 2:]+.6, 0, 1))
            for a in range(n):
                for b in range(n):
                    q = [(a, b), (a, b+1), (a+1, b+1), (a+1, b)]
                    p = np.array([P[z] for z in q])
                    if np.cross(p[1]-p[0], p[2]-p[0]) @ (p.mean(0)-c) < 0:
                        q = q[::-1]
                    m.quad(stock.mat, *[P[z] for z in q], [uv[z] for z in q], np.array([C[z] for z in q]), [g[z] for z in q])


def weed(m, a, b, z, n=24, long=.35, seed=0, out=(0, -1, 0), col=(.34, .46, .20), wood=None):
    """Bladder weed that hangs from a stone's edge where the tide leaves it: fronds from a to b at height z, 6 triangles each."""
    R = chance(("weed", seed))
    a, b, o = V(*a[:2], z), V(*b[:2], z), unit(out)
    u = unit(b-a)
    mat = wood or WOOD
    for _ in range(n):
        p = a+(b-a)*R.random()+o*R.uniform(.004, .03)+Z*R.uniform(-.05, .03)
        L, w, s = long*R.uniform(.4, 1.), R.uniform(.014, .034), R.uniform(-.10, .10)
        P = [p-o*.07+Z*.012, p+Z*.004+o*.014, p+u*s*.4+o*R.uniform(.02, .06)-Z*L*.5, p+u*s+o*R.uniform(.01, .05)-Z*L]
        W = (w*.7, w, w*1.25, w*.3)
        c = np.array(col)*R.uniform(.55, 1.15)*np.array([R.uniform(.9, 1.5), 1., 1.])
        G = np.array([[q-u*k, q+u*k] for q, k in zip(P, W)])
        v = [float(mat.v("beam0", .3)), float(mat.v("beam0", .5))]
        m.grid(mat.mat, G, np.array([[(.2+i*.05, v[0]), (.2+i*.05, v[1])] for i in range(4)]), c, True, flip=bool(np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0]) @ o < 0))


def footing(line, z0, z1, wide=.55, stock=STONE, col=1., seed=0, gone=.12, course=.30, water=None, long=(.62, .98), edge=5.):
    """The stump of a wall of cut stone along points (x, y), in level courses that break joint: whole up to its second course, then broken down in steps from its corners, a stone here and there
    pushed off its bed. Two stones thick. water: the height the tide stands at; weed hangs from the course that is over it."""
    m = Mesh()
    R = chance(("footing", seed))
    n = max(2, round((z1-z0)/course))
    for i, (a, b) in enumerate(zip(line, line[1:])):
        a, b = V(*a, 0), V(*b, 0)
        L = np.linalg.norm(b-a)
        u = (b-a)/L
        yaw, o = math.atan2(u[1], u[0]), np.cross(Z, u)
        m.solid((*((a+b)/2)[:2], (z0+z1)/2), (L, wide, z1-z0), yaw)
        lo, hi = (wide/2 if i else -wide/2), L+(wide/2 if i < len(line)-2 else 0)          # one leg runs through the corner, the next butts on it
        for j in range(n):
            s = lo-(.34 if j % 2 else 0)
            while s < hi-.05:
                w = R.uniform(*long)
                p, q = max(lo, s), min(hi, s+w)
                q = hi if hi-q < .22 else q
                s = q if q == hi else s+w
                near = min(abs(p-lo) if i else 9, abs(hi-q) if i < len(line)-2 else 9)/max(L, .1)          # how far from a corner
                stand = 2+(n-2)*max(0., 1-1.7*near)*(1+.3*math.sin(p*2.1+seed))+.9*math.sin(p*1.3+seed*2.)*math.cos(p*.6+seed)
                if q-p < .12 or j > 1 and (j+1 > stand+.5 or R.random() < gone) or j == 1 and R.random() < gone*.4:
                    continue
                loose = j > 0 and R.random() < .16
                x = a+u*(p+q)/2+o*(R.uniform(-.018, .018)+(R.choice((-1, 1))*R.uniform(.05, .13) if loose else 0))
                rock(m, (*x[:2], z0+j*course-(.004 if j else 0)), (q-p-.008, wide*R.uniform(.95, 1.02), course*1.01), yaw+(R.uniform(-.09, .09) if loose else R.uniform(-.012, .012)), (R.uniform(-.05, .05) if loose else 0, 0), col, seed*100+j*37+int(p*20)+i*1000, 3, 13., .030, stock)
                if water is not None and z0+j*course < water+.10 < z0+(j+1)*course:          # weed on the stones the tide reaches, none where a stone is gone
                    for side in (-1, 1):
                        e = o*side*wide/2
                        weed(m, a+u*(p+.03)+e, a+u*(q-.03)+e, water+.12, max(3, round((q-p)*12)), .42, seed*7+side+i*3+int(p*20), o*side)
    return m
