"""Stone and brick laid piece by piece: what an arch, a buttress, a coping, a brick stove, a niche and a fallen wall share. Each stone is a block of its own with worn edges,
so a face of them has joints that are deep and an outline that is broken.

    mason.arch(m, (x, y, z), 1.3, .9, out=(0, -1, 0))        # a ring of wedge stones round an opening, about the middle of its spring line
    mason.laid(m, a, b, z0, z1)                               # courses of real bricks from a to b, standing out of the wall on the right of a to b
    mason.coat(m, a, b, shape)                                # what is left of a wall's plaster, with its thickness, as a shapely shape in metres along and up
All metres. `col` is a colour or a function of points [n, 3]."""
import functools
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


@functools.lru_cache(4)
def _outlines(look, n=1024):
    """Where each brick of a coursed sheet lies: (bricks, 6, 2) in metres across and up its tile, counter-clockwise from the lower left, the long sides with a point at their middle."""
    from sheets import field, masonry
    k = n/masonry.METRES
    ident = field.courses(look.seed*1000, [v*2048/masonry.METRES for v in look.high], [v*2048/masonry.METRES for v in look.long], warp=look.crooked*2048/masonry.METRES, round_=look.corner*2048/masonry.METRES, shape=(2048, 2048))[0][::2, ::2]
    o = np.argsort(ident.ravel(), kind="stable")
    cuts = np.flatnonzero(np.diff(ident.ravel()[o]))+1
    out = []
    for q in np.split(o, cuts):
        y, x = (q//n).astype(float), (q % n).astype(float)
        x, y = (x-x[0]+n/2) % n-n/2+x[0], (y-y[0]+n/2) % n-n/2+y[0]          # a brick over the tile's edge is one brick
        x, y = x/k, masonry.METRES-y/k
        cx, cy = (x.min()+x.max())/2, (y.min()+y.max())/2
        a, b = (x-cx)/max(np.ptp(x)/2, .01), (y-cy)/max(np.ptp(y)/2, .01)
        c = [np.argmax(s*a+t*b) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        near = np.abs(a) < .12
        lo, hi = y[near].min(), y[near].max()
        out.append([(x[c[0]], y[c[0]]), (cx, lo), (x[c[1]], y[c[1]]), (x[c[2]], y[c[2]]), (cx, hi), (x[c[3]], y[c[3]])])
    return np.array(out)


def proud(m, at, box, share, look=None, mat=BRICK, metres=4., col=1., seed=0, out=(.010, .030), inset=.006, washed=None):
    """The bricks of a coursed sheet given the shape they are painted with: each stands out of its joint by its own measure, its sides falling dark into the mortar, one in four with a corner gone.
    at(s, h) -> (points, unit normals) of the face, s and h in metres as the sheet is laid (uv = s/4, h/4); box (s0, h0, s1, h1); share(s, h) -> 0 to 1, how many are built there; washed(s, h) -> bool: it
    still wears limewash. 16 triangles a brick."""
    import stock as sheets_
    R = chance(("proud", seed))
    B = _outlines(look or sheets_.BRICKS)
    side = np.minimum(B[:, 5, 1]-B[:, 0, 1], B[:, 3, 1]-B[:, 2, 1])
    B = B[(side > .052) & (np.abs((B[:, 5, 1]-B[:, 0, 1])-(B[:, 3, 1]-B[:, 2, 1])) < .020)]          # no wedges: what the sheet pinched stays flat
    s0, h0, s1, h1 = box
    F, S = [], []
    for i in range(math.floor(s0/metres)-1, math.ceil(s1/metres)+1):
        for j in range(math.floor(h0/metres)-1, math.ceil(h1/metres)+1):
            Q = B+[i*metres, j*metres]
            for q in Q[(Q[..., 0].min(1) > s0) & (Q[..., 0].max(1) < s1) & (Q[..., 1].min(1) > h0) & (Q[..., 1].max(1) < h1)]:
                c = q.mean(0)
                if R.random() > share(*c):
                    continue
                q = q+np.sign(c-q)*inset*np.array([R.uniform(.6, 1.5), R.uniform(.5, 1.1)])
                low = np.zeros(6)
                for k in (0, 2, 3, 5):          # corners knocked off: a little way in, and worn down to the break
                    if R.random() < .34:
                        q[k] += (c-q[k])*np.array([R.uniform(.06, .24), R.uniform(.10, .42)])
                        low[k] = R.uniform(.2, .75)
                if R.random() < .16:          # one in six has lost its face at one end
                    for k in R.choice(((0, 5), (2, 3), (0, 1), (3, 4))):
                        low[k] = R.uniform(.6, .9)
                shade_ = R.uniform(.62, 1.08)
                F.append((q, R.uniform(*out), [shade_*R.uniform(.82, 1.12)*(1+.25*v) for v in low], R.uniform(-.006, .006), bool(washed and washed(*c)), low))
    if not F:
        return
    q = np.array([f[0] for f in F])
    P, N = at(q[..., 0].ravel(), q[..., 1].ravel())
    P, N = P.reshape(*q.shape[:2], 3), N.reshape(*q.shape[:2], 3)
    lean = np.linspace(-1, 1, 6)[[0, 2, 5, 5, 2, 0]]
    d = np.array([f[1] for f in F])[:, None]+np.array([f[3] for f in F])[:, None]*lean
    d = np.maximum(d*(1-np.array([f[5] for f in F])), .002)
    T = P+N*d[..., None]
    shade = np.array([f[2] for f in F])
    wash = np.array([f[4] for f in F])
    uv_ = q/metres
    flip = np.cross(P[0, 2]-P[0, 0], P[0, 5]-P[0, 0]) @ N[0, 0] < 0
    for on, M, tint in ((~wash, mat, np.ones(3)), (wash, WHITE, np.array([.80, .70, .60]))):
        if not on.any():
            continue
        a, n, t, u, x, g = P[on], N[on], T[on], uv_[on], d[on], shade[on]
        if on is wash:          # from the middle of a block of the white stone: never over its joints
            k = np.array([(.835, .17), (.44, .17), (.29, .79), (.85, .94), (.45, .94), (.22, .06)])[np.arange(len(u)) % 6]
            u = u-u.mean(1, keepdims=True)+k[:, None]
        tri, UV, C, NN = [], [], [], []
        for f in ((0, 1, 5), (1, 4, 5), (1, 2, 3), (1, 3, 4)):
            f = list(f)
            tri.append(t[:, f]); UV.append(u[:, f]); NN.append(n[:, f]); C.append(g[:, f])
        for k in range(6):
            l = (k+1) % 6
            o = t[:, [k, l]]-t.mean(1, keepdims=True)
            o = (o/np.maximum(np.linalg.norm(o, axis=-1, keepdims=True), 1e-9)*.8+n[:, [k, l]]*.6)
            lo = a[:, [k, l]]
            r = u[:, l]-u[:, k]          # the side goes on with the brick's own sheet, as deep as it is
            r = np.stack([-r[:, 1], r[:, 0]], 1)/np.maximum(np.linalg.norm(r, axis=1), 1e-9)[:, None]
            bk, bl = u[:, k]+r*x[:, k, None]/metres, u[:, l]+r*x[:, l, None]/metres
            for v, w, c_, z, at_ in (((lo[:, 0], lo[:, 1], t[:, l]), (bk, bl, u[:, l]), (.28, .28, .88), (0, 1, 1), (k, l, l)), ((lo[:, 0], t[:, l], t[:, k]), (bk, u[:, l], u[:, k]), (.28, .88, .88), (0, 1, 0), (k, l, k))):
                tri.append(np.stack(v, 1)); UV.append(np.stack(w, 1)); C.append(g[:, list(at_)]*np.array(c_)); NN.append(np.stack([o[:, i] for i in z], 1))
        tri, UV, C, NN = (np.concatenate(k) for k in (tri, UV, C, NN))
        NN = NN/np.maximum(np.linalg.norm(NN, axis=-1, keepdims=True), 1e-9)
        C = C[..., None]*tint
        C = np.clip(C*(col(tri.reshape(-1, 3)).reshape(tri.shape) if callable(col) else col), 0, 1)
        if flip:
            tri, UV, C, NN = tri[:, ::-1], UV[:, ::-1], C[:, ::-1], NN[:, ::-1]
        m.tris(M, tri, UV, C, NN)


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
            u0, v0, k_ = calm(R, 2*h[i]*1.1, 2*h[j]*1.1, stock.metres) if tuple(stock.rows["all"]) != (0., 1.) else (R.random(), R.random(), 1.)          # a sheet that is one stone all over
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


def footing(line, z0, z1, wide=.55, stock=STONE, col=1., seed=0, gone=.12, course=.30, water=None, long=(.62, .98), edge=5., cut=False):
    """The stump of a wall of cut stone along points (x, y), in level courses that break joint: whole up to its second course, then broken down in steps from its corners, a stone here and there
    pushed off its bed. Two stones thick. water: the height the tide stands at; weed hangs from the course that is over it.
    cut: stones squared and closely laid, as a street's own walls were."""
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
                turn = yaw+(R.uniform(-.09, .09) if loose else R.uniform(-.012, .012))
                if cut:
                    X, e = V(math.cos(turn), math.sin(turn), R.uniform(-.04, .04) if loose else R.uniform(-.008, .008)), course*(1.01 if j < n-1 else R.uniform(.90, 1.06))
                    dressed(m, (*x[:2], z0+j*course+e/2), X, np.cross(Z, X), Z, (q-p-.012, wide*R.uniform(.94, 1.04), e), col=col, seed=seed*100+j*37+int(p*20)+i*1000, rough=.030, round_=14., stock=stock)
                else:
                    rock(m, (*x[:2], z0+j*course-(.004 if j else 0)), (q-p-.008, wide*R.uniform(.95, 1.02), course*1.01), turn, (R.uniform(-.05, .05) if loose else 0, 0), col, seed*100+j*37+int(p*20)+i*1000, 3, 13., .030, stock)
                if water is not None and z0+j*course < water+.10 < z0+(j+1)*course:          # weed on the stones the tide reaches, none where a stone is gone
                    for side in (-1, 1):
                        e = o*side*wide/2
                        weed(m, a+u*(p+.03)+e, a+u*(q-.03)+e, water+.04, max(3, round((q-p)*9)), .30, seed*7+side+i*3+int(p*20), o*side)
    return m


def stain(m, mat, tone, below=1e9, step=.32, where=None):
    """Damp, soot or slime in a wall's own colour: the faces of `mat` under `below` are cut as fine as `step` and their corners darkened by tone(points) -> (n, 3). No card stands on the wall. where(points) -> bool keeps others whole."""
    out = []
    for P, U, C, N in m.parts[mat]:
        P, U, C, N = (np.asarray(v, float).reshape(-1, 3, k) for v, k in ((P, 3), (U, 2), (C, 3), (N, 3)))
        for _ in range(12):
            E = np.stack([np.linalg.norm(P[:, (i+1) % 3]-P[:, i], axis=1) for i in range(3)], 1)
            mid = np.stack([(P[:, (i+1) % 3]+P[:, i])/2 for i in range(3)], 1)
            ok = np.minimum(np.stack([P[:, i, 2] for i in range(3)], 1), np.stack([P[:, (i+1) % 3, 2] for i in range(3)], 1)) < below
            if where is not None:
                ok &= where(mid.reshape(-1, 3)).reshape(-1, 3)
            E = np.where(ok, E, 0)
            k = E.argmax(1)
            big = E.max(1) > step
            if not big.any():
                break
            new = []
            for A in (P, U, C, N):          # split at the middle of the longest side: both faces that share it do the same
                B = A[big]
                r = np.arange(len(B))
                a, b, c = B[r, k[big]], B[r, (k[big]+1) % 3], B[r, (k[big]+2) % 3]
                h_ = (a+b)/2
                new.append(np.concatenate([A[~big], np.stack([a, h_, c], 1), np.stack([h_, b, c], 1)]))
            P, U, C, N = new
        C = C*tone(P.reshape(-1, 3)).reshape(C.shape)
        out.append(tuple(v.astype("f4") for v in (P, U, C, N)))
    m.parts[mat] = out
    return m


def drum(m, at, r0, r1, h, col=1., seed=0, chips=5, stock=STONE, k=20):
    """A drum of a stone column, standing: its skin dressed stone at its own grain all the way round, its two arrises bruised, bites out of them, shallow hollows where the face has scaled. 36 k triangles. k in fours: the sheet turns back at each quarter, and a turn between two corners is a smear."""
    R = chance(("drum", seed))
    T = np.array([0, .018, .05, .5*h, h-.05, h-.018, h]) if h > .3 else np.array([0, .018, h/2, h-.018, h])
    a, z = np.meshgrid(np.linspace(0, math.tau, k+1), T)
    r = r0+(r1-r0)*z/h
    r = r-np.where((z < .001) | (z > h-.001), .018, 0.)
    for _ in range(chips):
        b, e, s, q = R.uniform(0, math.tau), R.choice((0., h, h, R.uniform(.2, .8)*h)), R.uniform(.14, .42), R.uniform(.12, .34)*r0
        d = np.abs((a-b+math.pi) % math.tau-math.pi)
        r = r-q*np.clip(1-(d/s)**2-((z-e)/(s*r0*1.3))**2, 0, 1)**.8
    r = r*(1+.010*np.sin(3*a+seed)*np.cos(z*5+seed)+.006*np.sin(7*a+z*9))
    G = np.stack([at[0]+r*np.cos(a), at[1]+r*np.sin(a), at[2]+z], -1)
    n = 4
    w = math.tau*r0/n
    u0, v0, f = calm(R, w*1.05, h*1.05, stock.metres)
    s = (a/math.tau*n) % 2
    s = np.where(s > 1, 2-s, s)-.5          # out and back, so that no seam shows
    U = np.stack([u0+s*w*f/stock.metres, v0+(z-h/2)*f/stock.metres], -1)
    deep = np.clip(((r0+(r1-r0)*z/h)-r)/(.10*r0), 0, 1)
    C = tone(col, G.reshape(-1, 3)).reshape(G.shape)*(R.uniform(.88, 1.04)*(1-.34*deep*(z > .02)*(z < h-.02)-.25*((z < .001) | (z > h-.001))))[..., None]
    m.grid(stock.mat, G, U, C, True)
    for z_, e in ((h, 1), (0, -1)):
        P = np.stack([G[-1 if e > 0 else 0][:-1]], 0)[0]
        P = P if e > 0 else P[::-1]
        m.poly(stock.mat, list(P), [(u0+(p[0]-at[0])*f/stock.metres, v0+(p[1]-at[1])*f/stock.metres) for p in P], tone(col, P).mean(0)*(.9 if e > 0 else .5))
    return m


def sunken(line, top=-.20, bed=-3.4, wide=.60, seed=0, col=1., courses=3, course=.32, long=(.62, 1.15), rise=(), weeds=True, body=True, stock=STONE, chips=0):
    """What is left of a house under the water: along `line` of (x, y) a wall from the bed up to `top` of coursed stone, its last courses stones of their own with a ragged head, each corner bonded long and short, rubble
    at its foot and weed on its ledges. rise: for a corner of the line, how much higher it still stands. body: False leaves what is below its last courses to `sunkleg`. 5,500 triangles."""
    m = Mesh()
    R = chance(("sunken", seed))
    P = [V(*p, 0) for p in line]
    low = top-courses*course
    for i, (a, b) in enumerate(zip(P, P[1:])):
        L = np.linalg.norm(b-a)
        u = (b-a)/L
        o = V(u[1], -u[0], 0)
        a_, b_ = a-u*wide/2*(i > 0), b+u*wide/2*(i < len(P)-2)
        for s in (1, -1) if body else ():          # its body, the sheet's own blocks; a footing course stands out below
            for w0, w1, z0, z1 in ((wide/2+.16, wide/2+.13, bed-.3, bed+.42), (wide/2+.02, wide/2, bed+.42, low+.03)):
                n = max(2, round(L/.9))
                X, Y = np.meshgrid(np.linspace(0, 1, n+1), np.linspace(0, 1, 4))
                G = a_+(b_-a_)*X[..., None]+o*(s*(w0+(w1-w0)*Y)+.018*np.sin(X*L*2.3+Y*4+i))[..., None]+Z*(z0+(z1-z0)*Y)[..., None]
                m.grid(WHITE, G, np.stack([X*L/4+.13*i, .22+G[..., 2]/4], -1), tone(col, G.reshape(-1, 3)).reshape(G.shape)*(.72+.20*Y)[..., None], False, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (o*s) < 0))
            G = np.array([[a_+o*s*(wide/2+.13)+Z*(bed+.42), b_+o*s*(wide/2+.13)+Z*(bed+.42)], [a_+o*s*wide*.3+Z*(bed+.43), b_+o*s*wide*.3+Z*(bed+.43)]])
            m.grid(WHITE, G, np.array([[(0, .03), (L/4, .03)], [(0, .07), (L/4, .07)]]), tone(col, G.reshape(-1, 3)).reshape(G.shape)*.55, False, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])[2] < 0))
        for p, e, there in ((a_, -1, i == 0), (b_, 1, i == len(P)-2)):          # the broken ends of its body
            if there and body:
                for w0, w1, z0, z1 in ((wide/2+.16, wide/2+.13, bed-.3, bed+.42), (wide/2+.02, wide/2, bed+.42, low)):
                    G = np.array([[p-o*w0+Z*z0, p+o*w0+Z*z0], [p-o*w1+Z*z1, p+o*w1+Z*z1]])
                    m.grid(WHITE, G, np.array([[(.1, .22+z0/4), (.1+wide/4, .22+z0/4)], [(.1, .22+z1/4), (.1+wide/4, .22+z1/4)]]), tone(col, G.reshape(-1, 3)).reshape(G.shape)*.8, False, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (u*e) < 0))
        for j in range(courses):
            s = -R.uniform(0, .4)
            while s < L-.05:
                w = R.uniform(*long)
                p, q = max(0, s), min(L, s+w)
                s += w
                near = min(p if i else 9, L-q if i < len(P)-2 else 9)
                if q-p < .16 or j == courses-1 and near > .9 and R.random() < .42 or j == courses-2 and near > 1.4 and R.random() < .14:
                    continue
                loose = j == courses-1 and R.random() < .25
                t = R.uniform(-.10, .10) if loose else R.uniform(-.01, .01)
                X = u*math.cos(t)+o*math.sin(t)
                dressed(m, a+u*(p+q)/2+o*(R.uniform(-.07, .07) if loose else R.uniform(-.015, .015))+Z*(low+course*(j+.5)-.012*j), X, np.cross(Z, X), Z, (q-p-.014, wide*R.uniform(.94, 1.03), course+(.022 if j < courses-1 else R.uniform(-.03, .01))), col=col, seed=seed*97+i*31+j*7+int(p*9), rough=.022, round_=18., n=4 if chips else 3, stock=stock, chips=chips)
    for i, e in enumerate(rise):          # a corner that stands higher, long and short by turns
        for k in range(math.ceil(e/course)):
            a = P[i] if i < len(P)-1 else P[i-1]
            b = P[i+1] if i < len(P)-1 else P[i]
            u = unit(b-a) if (k % 2 or i == 0) else unit(P[i]-P[i-1])*-1.
            dressed(m, P[i]+u*.17+V(R.uniform(-.03, .03), R.uniform(-.03, .03), 0)+Z*(top+course*(k+.5)-.055), u, np.cross(Z, u), Z, (R.uniform(.82, 1.), wide*.98, course+.02), col=col, seed=seed*131+i*9+k, rough=.040, round_=14., n=4, stock=stock, chips=chips)
    for k in range(9 if body else 0):          # what fell off it, on the bed
        i = R.randrange(len(P)-1)
        t, o = R.random(), unit(np.cross(P[i+1]-P[i], Z))*R.choice((-1, 1))*R.uniform(.55, 1.5)
        w = R.uniform(.35, .75)
        rock(m, P[i]+(P[i+1]-P[i])*t+o+Z*(bed-.08), (w, w*R.uniform(.5, .8), w*R.uniform(.4, .6)), R.uniform(0, 3), (R.uniform(-.25, .25), R.uniform(-.25, .25)), col, seed*50+k, 3, 12., .06)
    if weeds:
        for a, b in zip(P, P[1:]):
            L = np.linalg.norm(b-a)
            o = unit(np.cross(b-a, Z))
            for s in (-1, 1):
                weed(m, a+o*s*wide*.52, b+o*s*wide*.52, top-course-.03, round(L*4), .50, seed*7+s, o*s, (.30, .42, .18))
                weed(m, a+o*s*(wide/2+.10), b+o*s*(wide/2+.10), bed+.95, round(L*3), .60, seed*7+s+3, o*s, (.26, .36, .16))
    return m


def facing(m, a, b, z0, z1, out, course=.40, long=(.55, 1.05), stock=STONE, col=1., seed=0, deep=.07, n=(5, 4), gone=.04, proud=.022):
    """A wall's face of stones laid one by one from a to b and z0 to z1: each has its own hollows, its own tilt and place in the wall, its edges gone round and a corner or two broken off; where one has fallen out it is dark.
    Its joints are as deep as the stones are round. 2 n n triangles a stone."""
    R = chance(("facing", seed))
    a, b, o = V(*a[:2], 0), V(*b[:2], 0), unit(V(*out[:2], 0))
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    rows = max(1, round((z1-z0)/course))
    hs = np.array([R.uniform(.82, 1.18) for _ in range(rows)])
    zs = z0+np.r_[0, np.cumsum(hs)]/hs.sum()*(z1-z0)
    G = np.array([[a-o*deep*.55+Z*z0, b-o*deep*.55+Z*z0], [a-o*deep*.55+Z*z1, b-o*deep*.55+Z*z1]])          # what is behind: the dark of the wall
    m.grid(stock.mat, G, np.array([[(0, 0), (L, 0)], [(0, z1-z0), (L, z1-z0)]])/stock.metres, tone(col, G.reshape(-1, 3)).reshape(G.shape)*.20, False, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ o < 0))
    su, sv = np.linspace(-1, 1, n[0]+1), np.linspace(-1, 1, n[1]+1)
    su, sv = (np.sign(v)*np.abs(v)**.62 for v in (su, sv))
    for j in range(rows):
        s = -R.uniform(0, long[0])
        while s < L-.02:
            w = R.uniform(*long)
            p, q = max(0., s), min(L, s+w)
            s += w
            if L-q < .16:
                q, s = L, L+1
            if q-p < .05 or R.random() < gone:
                continue
            h = zs[j+1]-zs[j]
            X, Y = np.meshgrid(su, sv)
            e = (np.abs(X)**9+np.abs(Y)**7)
            k = [R.uniform(0, 6.3) for _ in range(5)]
            d = deep*(1-.95*np.clip(e, 0, 1)**1.3)-deep+R.uniform(-proud, proud)+.011*np.sin(X*2.1+k[0]+Y*1.3)+.008*np.sin(Y*3.3+k[1]-X*1.7)+X*R.uniform(-.014, .014)+Y*R.uniform(-.010, .010)
            tone_ = np.full(X.shape, R.uniform(.74, 1.10))*(1-.42*np.clip(e, 0, 1))
            for _ in range(R.choice((0, 1, 1, 2))):          # a corner broken off
                cx, cy, r_ = R.choice((-1, 1)), R.choice((-1, 1)), R.uniform(.45, .95)
                f = np.clip(1-((1-X*cx)*(q-p)/.42+(1-Y*cy)*h/.42)/r_, 0, 1)
                d = d-deep*.95*f
                tone_ = tone_*(1+.25*(f > .02)*(f < .7))
            d = np.maximum(d, -deep)
            jt = .010
            P = a+u*((p+q)/2+X*((q-p)/2-jt)*(1+.02*np.sin(Y*3+k[2])))[..., None]+Z*((zs[j]+zs[j+1])/2+Y*(h/2-jt*.8)*(1+.03*np.sin(X*3+k[3])))[..., None]+o*(d+deep*.45)[..., None]
            run = lambda ax: np.insert(np.cumsum(np.linalg.norm(np.diff(P, axis=ax), axis=2), axis=ax), 0, 0., axis=ax)          # round its edges the picture runs on
            U = np.stack([R.random()+run(1)/stock.metres, R.random()+run(0)/stock.metres], -1)
            m.grid(stock.mat, P, U, tone(col, P.reshape(-1, 3)).reshape(P.shape)*tone_[..., None], True, flip=bool(np.cross(P[1, 2]-P[1, 1], P[2, 1]-P[1, 1]) @ o < 0))


def sunkleg(line, i, top=-.20, bed=-3.4, wide=.60, seed=0, col=1., courses=3, course=.32, stock=STONE, **k):
    """One leg of the walls that `sunken(body=False)` crowns, from its footing to where that begins: both faces and its broken end stone by stone, a footing course that stands out, a ledge. 5,000 triangles."""
    m = Mesh()
    P = [V(*p, 0) for p in line]
    a, b = P[i], P[i+1]
    u = unit(b-a)
    o = V(u[1], -u[0], 0)
    low = top-courses*course
    a_, b_ = a-u*wide/2*(i > 0), b+u*wide/2*(i < len(P)-2)
    for s in (1, -1):
        for w, z0, z1, c in ((wide/2+.15, bed-.15, bed+.40, .55), (wide/2, bed+.40, low+.02, course*1.22)):
            facing(m, a_+o*s*w, b_+o*s*w, z0, z1, o*s, c, stock=stock, col=col, seed=seed*13+i*5+s+int(z0*7), **k)
        q = [a_+o*s*(wide/2+.17)+Z*(bed+.39), b_+o*s*(wide/2+.17)+Z*(bed+.39), b_+o*s*wide*.3+Z*(bed+.43), a_+o*s*wide*.3+Z*(bed+.43)]
        q = q if np.cross(q[1]-q[0], q[2]-q[0])[2] > 0 else q[::-1]
        L_ = np.linalg.norm(b_-a_)/stock.metres
        m.quad(stock.mat, *q, [(0, 0), (L_, 0), (L_, wide*.25/stock.metres), (0, wide*.25/stock.metres)], tone(col, q)*.55)
    for p, e, there in ((a_, -1, i == 0), (b_, 1, i == len(P)-2)):
        if there:
            for w, z0, z1, c in ((wide/2+.15, bed-.15, bed+.40, .55), (wide/2, bed+.40, low+.02, course*1.22)):
                facing(m, p-o*w, p+o*w, z0, z1, u*e, c, (.28, .55), stock, col, seed*17+i+int(z0*3)+5, **k)
    return m


def tumble(l=3.0, out=1.5, high=.75, seed=0, col=1., stock=STONE, big=2, silt=(.30, .52, .78)):
    """What came down off a wall and lies against its foot: y = 0 is the wall, it runs out to -y over l of x. Blocks with their corners gone, leaning on each other, smaller the further they rolled; `big` boulders among them;
    silt drifted over the lowest of it. 4,500 triangles."""
    m = Mesh()
    R = chance(("tumble", seed))
    got = []
    for k in range(260):
        boulder = len(got) < big
        t = R.random()**1.5
        w = R.uniform(.72, .95) if boulder else R.uniform(.46, .66)*(1-.55*t)+.08
        x, y = (R.choice((-1, 1))*R.uniform(.15, .36)*l, -R.uniform(.55, .8)*out) if boulder else (R.gauss(0, .30)*l, -w*.5-t*out)
        if abs(x) > l*.55 or any(math.hypot(x-a, y-b) < (w+c)*.36 for a, b, c in got):
            continue
        got.append((x, y, w))
        h = high*max(0., 1+y/out*1.25)*max(0, 1-(x/l*1.9)**2)
        r = R.uniform(0, 3.1)
        T = np.array([math.cos(r), math.sin(r), R.uniform(-.28, .28)])
        size = (w, w*R.uniform(.55, .85), w*R.uniform(.45, .8))
        dressed(m, (x, y, h*.72+size[2]*.34), T, np.cross(Z, T), np.cross(T, np.cross(Z, T))+V(0, -.25*(h > .2), 0), size, col=col, seed=seed*50+k, n=5 if boulder else 3, round_=7. if boulder else 15., rough=.07 if boulder else .05, stock=stock, chips=3, bite=(.60, .86))
        if len(got) > 30:
            break
    X, Y = np.meshgrid(np.linspace(-l*.75, l*.75, 21), np.linspace(.05, -out*1.5, 11))
    f = (1-np.clip(np.abs(X)/(l*.75), 0, 1)**2.5)*np.clip(1+Y/(out*1.5), 0, 1)**1.3
    H = .30*f*(1+.35*np.sin(X*3.1+seed)+.25*np.sin(Y*4.7+X*2))-.05
    G = np.stack([X, Y, H], -1)
    m.grid("SrClay", G, np.stack([X/4+.3, Y/4*.4+.45], -1), np.array(silt)*(1+.25*np.sin(X*7+Y*5))[..., None], True, flip=bool(np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0])[2] < 0))
    return m


def dressed(m, c, X, Y, N, size, wedge=0., col=1., seed=0, n=3, round_=12., rough=.030, back=False, stock=STONE, chips=0, bite=(.72, .90)):
    """One cut stone that has stood for an age, free to lie as an arch needs it: its middle c, its axes X (wide), Y (long) and N (out of the wall), size along them, its edges gone round and small
    hollows in its faces, its light smooth over them. wedge: how much wider it is at the far end of Y and narrower at the near one: a voussoir is .1 to .4. back: make the face that lies in the wall too. chips: how many of its corners
    and edges are knocked off to a flat break, bite: how near its middle a break comes. 12 n^2 triangles."""
    R = chance(("dressed", seed))
    A = np.array([unit(X), unit(Y), unit(N)])
    h = np.asarray(size, float)/2
    K = [(np.array([R.gauss(0, 1) for _ in range(3)])*1.7, R.uniform(0, 6.3), R.uniform(.4, 1.)) for _ in range(6)]
    S = np.sin(np.linspace(-1, 1, n+1)*math.pi/2)
    S = np.sign(S)*np.abs(S)**.72          # the net is closer at the edges, where it turns
    shade = R.uniform(.84, 1.06)
    Ch = []
    for _ in range(chips):
        d = np.array([R.choice((-1, 1))*R.uniform(.7, 1.1), R.choice((-1, 1))*R.uniform(.7, 1.1), R.uniform(.7, 1.1)*R.choice((1, 1, -1))])
        if R.random() < .45:
            d[R.randrange(3)] *= .12
        Ch.append((d, np.abs(d).sum()*R.uniform(*bite)))
    for ax in range(3):
        for s in (-1, 1):
            if ax == 2 and s < 0 and not back:
                continue
            i, j = [k for k in range(3) if k != ax]
            Q = np.zeros((n+1, n+1, 3))
            Q[..., ax] = s
            Q[..., i], Q[..., j] = np.meshgrid(S, S)
            r_ = Q/(np.abs(Q)**round_).sum(-1, keepdims=True)**(1/round_)
            k = 1+rough*sum(a*np.sin(r_ @ f+p) for f, p, a in K)/2.2
            r0, broke = r_, np.zeros(r_.shape[:2], bool)
            g = np.sign(r_)*np.abs(r_)**(round_-1)/h
            for d, lim in Ch:          # what is past a break comes back to its plane, and looks the way the break does
                over = np.maximum(0, r0 @ d-lim)
                r0 = r0-(over/(d @ d))[..., None]*d
                g = np.where((over > 0)[..., None], d/h, g)
                broke |= over > 0
            L = r0*k[..., None]*h
            L[..., 0] *= 1+wedge*r_[..., 1]
            P = np.asarray(c, float)+L @ A
            g = (g/np.maximum(np.linalg.norm(g, axis=-1), 1e-9)[..., None]) @ A
            u0, v0, k_ = calm(R, 2*h[i]*1.1, 2*h[j]*1.1, stock.metres) if tuple(stock.rows["all"]) != (0., 1.) else (R.random(), R.random(), 1.)          # a sheet that is one stone all over
            uv = np.stack([u0+Q[..., i]*h[i]*k_/stock.metres, v0+Q[..., j]*h[j]*k_/stock.metres], -1)
            edge = np.abs(Q[..., i])**6+np.abs(Q[..., j])**6
            C = tone(col, P.reshape(-1, 3)).reshape(P.shape)*(shade*(1.-.24*np.clip(edge, 0, 1)*(ax == 2)-(.22 if ax != 2 else 0)*np.clip(-Q[..., 2], 0, 1)))[..., None]
            C = np.where(broke[..., None], C*1.16, C)
            f = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ A[ax]*s < 0
            _faces(m, stock.mat, P, uv, C, g, f)


def _faces(m, mat, P, UV, C, G, flip):
    n = P.shape[0]
    i = np.arange(n*n).reshape(n, n)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    t = q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
    t = t[:, ::-1] if flip else t
    m.tris(mat, P.reshape(-1, 3)[t], UV.reshape(-1, 2)[t], C.reshape(-1, 3)[t], G.reshape(-1, 3)[t])


def stones(m, path, out, wide, deep, long=.34, col=1., seed=0, n=3, gap=.006, **k):
    """A course of cut stones end to end along a path of points: a jamb, an arch, a vault's rib. out: the way each looks, a vector or a function of a point. The path runs through the middle of their
    backs; each is a wedge where the path turns."""
    P = np.asarray(path, float)
    R = chance(("stones", seed))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    at = lambda t: np.array([np.interp(t, s, P[:, i]) for i in range(3)])
    c = max(1, round(s[-1]/long))
    T = np.linspace(0, s[-1], c+1)
    T[1:-1] += [R.uniform(-.12, .12)*long for _ in range(c-1)]
    look = out if callable(out) else (lambda p: V(*out))
    for i, (a, b) in enumerate(zip(T, T[1:])):
        p, q = at(a), at(b)
        t, mid = unit(q-p), (p+q)/2
        o = unit(look(mid)-t*(look(mid) @ t))
        x = np.cross(t, o)
        d = deep*R.uniform(.94, 1.06)
        dressed(m, mid+o*d/2, x, t, o, (wide*R.uniform(.97, 1.03), np.linalg.norm(q-p)-gap, d), col=col, seed=seed*97+i, n=n, **k)


def aedicule(w=.62, h=1.05, up=1.05, d=.26, seed=0, frame=.15, col=(.80, .74, .63)):
    """A niche out of a drowned villa set into a plaster wall: a round-headed hollow lined with stone, jambs of long worn blocks, a ring of wedges over them, and one thick sill with its edges gone.
    Back at y = 0, its sill's top at z = up. 3,400 triangles."""
    import trove
    m = Mesh()
    S = trove.PITTED
    r, c = w/2, np.array(col)
    zs = up+h-r-frame
    A = np.linspace(0, math.pi, 15)
    ring = [V(-r, -d, up), V(-r, -d, (up+zs)/2), *[V(-r*math.cos(a), -d, zs+r*math.sin(a)) for a in A], V(r, -d, (up+zs)/2), V(r, -d, up)]
    back = [V(0, 0, p[2])+V(p[0], p[1], 0)*V(1, 1, 1)+unit(V(p[0], 0, max(0., p[2]-zs)))*.014 for p in ring]          # the mortar behind them: the stones' own flanks are what is seen
    G = np.array([back, [p*V(1, .12, 1) for p in back]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[0], axis=0), axis=1))]
    U = np.stack([np.stack([.30+s/8, np.full(len(s), .72+k*d/8)], -1) for k in (0, 1)])
    m.grid(WHITE, G, U, np.stack([np.full((len(s), 3), .40), np.full((len(s), 3), .22)])*c, False, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ V(1, 0, 0) < 0))
    B = [V(p[0], -d*.12, p[2]) for p in ring][::-1]
    B = B if sum(np.cross(a, b)[1] for a, b in zip(B, B[1:]+B[:1])) < 0 else B[::-1]          # it looks out of the wall: three corners in a line say nothing
    m.poly("SrBrick", B, [(p[0]/4+.2, p[2]/4+.1) for p in B], (.52, .44, .40))
    for q in (-1, 1):
        x = q*(r+frame/2)
        stones(m, [V(x, 0, up), V(x, 0, zs)], (0, -1, 0), frame, d+.035, .30, c, seed+q+3, 4, gap=.010, rough=.030, round_=20., stock=S)
    n = 9
    for i in range(n):
        a = math.pi*(i+.5)/n
        o = V(-math.cos(a), 0, math.sin(a))
        L = (r+frame/2)*math.pi/n+.003
        dressed(m, V(0, -(d+.035)/2, zs)+o*(r+frame/2), np.cross(o, V(0, -1, 0)), o, (0, -1, 0), (L-.005, frame, d+.035), frame/2/(r+frame/2), c, seed*31+i+50, 4, 22., .020, S, chips=1)
    dressed(m, V(0, -(d+.12)/2, up-.055), V(1, 0, 0), Z, V(0, -1, 0), (w+2*frame+.13, .11, d+.12), 0, c*.96, seed+77, 7, 16., .026, S, chips=2)
    m.solid((0, -d/2, up+h/2), (w+2*frame, d, h))
    return m
