"""Carved stone that is not built of blocks: heads, serpents, figures. Each is a solid cut from simple shapes, thinned to a game's cost.

    head('reptile', 1.3)      a head that juts from a stair's side, a wall or a pier's top: its neck at y 0, looking towards -y
    head('crocodile', 9.)     as long as a house, jaws open; `way=(wide, high)` cuts a way in over its tongue
    serpent(h)                a pier with a snake wound round it, its head out at the top
    idol(h, pose)             a seated figure: 'knees' hands on its knees, 'bowl' hands held up under a bowl, 'broken' without its head
"""
import math

import numpy as np

import xanlook as look
from lite.mesh import Mesh
from stones import SLAB, hull, noise, weather


def box(P, c, s, r=.05, A=None):
    q = P-np.asarray(c, float); q = q @ A if A is not None else q; q = np.abs(q)-(np.asarray(s, float)/2-r); return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-r


def egg(P, c, s): q = (P-np.asarray(c, float))/np.asarray(s, float); n = np.linalg.norm(q, axis=-1); return (n-1)*min(s)*np.where(n > 1, 1, 1)


def bar(P, a, b, r0, r1=None):
    a, b = np.asarray(a, float), np.asarray(b, float); r1 = r0 if r1 is None else r1; d = b-a; t = np.clip(((P-a) @ d)/(d @ d), 0, 1); return np.linalg.norm(P-a-t[..., None]*d, axis=-1)-(r0+(r1-r0)*t)


def taper(P, u0, u1, w0, w1, z0, z1, axis=1, r=.03):
    """A block along -y from u0 to u1 whose width goes from w0 to w1 and whose (foot, head) go from z0 to z1."""
    u = -P[..., 1]; t = np.clip((u-u0)/(u1-u0), 0, 1); w = (w0+(w1-w0)*t)/2; lo, hi = z0[0]+(z1[0]-z0[0])*t, z0[1]+(z1[1]-z0[1])*t
    q = np.stack([np.abs(P[..., 0])-w+r, np.abs(u-(u0+u1)/2)-(u1-u0)/2+r, np.abs(P[..., 2]-(lo+hi)/2)-(hi-lo)/2+r], -1); return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-r


def join(*F, k=.04):
    out = F[0]
    for f in F[1:]: h = np.clip(.5+.5*(f-out)/k, 0, 1); out = f+(out-f)*h-k*h*(1-h)
    return out


def tilt(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def sculpt(f, lo, hi, cell, tris, mat=SLAB, rough=.004, open_=None, seed=1, crease=.60):
    """The surface of f (below 0 is stone) between lo and hi. open_: a face number (0 to 5: -x +x -y +y -z +z) that lies against something and is left out."""
    import fast_simplification as fs
    from scipy.ndimage import gaussian_filter, map_coordinates
    from skimage.measure import marching_cubes
    ax = [np.arange(a-2*cell, b+2.5*cell, cell) for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); F = f(P)+rough*2.5*noise(P, 9/max(np.ptp(lo), 1.)+4., seed).reshape(P.shape[:3])
    F = np.maximum(F, np.max(np.maximum(np.asarray(lo)-P, P-np.asarray(hi)), -1)); V, T, *_ = marching_cubes(F, 0, spacing=(cell,)*3); V = V+[a[0] for a in ax]; T = T[:, ::-1]
    g = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); q = V[T].mean(1); inner = [((q-[a[0] for a in ax])/cell+d*g/np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]).T for d in (.7,)][0]
    if np.mean(map_coordinates(F, inner, order=1)) < 0: T = T[:, ::-1]
    V, T = V.astype('f4'), T.astype('i4'); V, T = fs.simplify(V, T, target_count=int(tris), agg=4) if len(T) > tris else (V, T); V = V.astype(float)
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); a = np.linalg.norm(n, axis=1); ok = a > 1e-8
    if open_ is not None: k, s = open_//2, open_ % 2; ok &= ~(np.abs(V[T][:, :, k]-(hi if s else lo)[k]).max(1) < .4*cell)
    T, n, a = T[ok], n[ok], a[ok]; u = n/a[:, None]; by = [[] for _ in V]
    for i, t in enumerate(T):
        for v in t: by[v].append(i)
    N = np.empty((len(T), 3, 3))
    for i, t in enumerate(T):
        for j, v in enumerate(t): q = np.array(by[v]); s = n[q[u[q] @ u[i] > crease]].sum(0); N[i, j] = s/max(np.linalg.norm(s), 1e-12)
    vn = np.zeros_like(V); np.add.at(vn, T.ravel(), np.repeat(n, 3, 0)); vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); G = lambda p: map_coordinates(F, ((p-[x[0] for x in ax])/cell).T, order=1, mode='nearest'); far = 5*cell
    hollow = np.clip((G(V+vn*far)/far), -.2, 1.); hollow2 = np.clip(G(V+vn*2.4*far)/(2.4*far), -.2, 1); C = np.clip(.42+.36*hollow+.26*hollow2, .25, 1.08)
    k = np.abs(u).argmax(1); uv = np.empty((len(T), 3, 2)); p = V[T]
    for i, (x, y) in enumerate(((1, 2), (0, 2), (0, 1))): w = k == i; uv[w] = p[w][..., (x, y)]/4+i*.31
    m = Mesh(); m.tris(mat, p, uv, np.repeat(C[T][..., None], 3, -1), N); return m


def head(kind='reptile', L=1.3, tris=None, way=None, whole=False, seed=1):
    """L: from the back of the neck to the tip of the snout. whole: its neck is closed too, for one that lies loose."""
    croc = kind == 'crocodile'
    def f(P):
        Q = P/L; X = np.abs(Q[..., 0]); Q = np.stack([X, Q[..., 1], Q[..., 2]], -1)
        if croc:
            up = join(taper(Q, -.02, .42, .50, .46, (.27, .62), (.27, .60), r=.03), taper(Q, .36, .99, .42, .27, (.29, .52), (.30, .42), r=.03), box(Q, (.0, -.93, .43), (.24, .16, .12), .04), k=.05)
            jaw = join(taper(Q, -.02, 1.0, .48, .25, (-.02, .11), (-.02, .08), r=.02), taper(Q, -.02, .20, .50, .46, (-.02, .40), (-.02, .20), r=.03), k=.04)
            eye = join(egg(Q, (.165, -.36, .605), (.070, .105, .068)), box(Q, (.168, -.35, .662), (.115, .19, .030), .012), k=.03); nose = egg(Q, (.065, -.95, .49), (.045, .055, .045)); F = join(up, jaw, eye, nose, k=.03)
            for i in range(10): u = .34+.066*i; w = .21-.080*(u-.36)/.63; F = np.minimum(F, np.minimum(bar(Q, (w-.022, -u, .31), (w-.014, -u, .205+.02*(i % 3)), .024, .006), bar(Q, (w-.030, -u-.033, .07), (w-.022, -u-.033, .17-.02*(i % 2)), .021, .006)))
            for i in range(5): F = join(F, box(Q, (.085, -.05-.07*i, .635-.004*i), (.05, .05, .07), .012), k=.02)       # scutes down the neck
            hide = np.clip((Q[..., 1]+.86)*4, 0, 1)*np.clip((Q[..., 2]-.28)*14, 0, 1); a, b = -Q[..., 1]*17, np.arctan2(Q[..., 2]-.40, X)*9.; F = F-.0135*hide*np.clip(np.abs(np.sin(math.pi*(a+.5*(np.floor(b) % 2))))*np.abs(np.sin(math.pi*b))-.12, 0, .55)          # square scutes over the hide
            if way: w, h = way[0]/L, way[1]/L; F = np.maximum(F, -box(Q, (0, -.30, .115+h/2), (w, 1.0, h), .02))
            return F*L
        up = join(taper(Q, -.02, .48, .56, .50, (.36, .80), (.38, .78), r=.04), taper(Q, .40, 1., .46, .34, (.42, .68), (.44, .60), r=.045), k=.05); jaw = join(taper(Q, -.02, .92, .52, .32, (.04, .22), (-.02, .11), r=.035), taper(Q, -.02, .24, .54, .48, (.04, .5), (.04, .4), r=.04), k=.04)
        eye = np.maximum(egg(Q, (.235, -.46, .66), (.085, .115, .10)), -egg(Q, (.325, -.48, .66), (.03, .04, .045))); brow = join(bar(Q, (.235, -.22, .72), (.225, -.50, .83), .05, .045), bar(Q, (.225, -.50, .83), (.17, -.68, .74), .045, .03), k=.03); nose = join(egg(Q, (.095, -.93, .655), (.065, .085, .065)), k=.02)
        F = join(up, jaw, brow, nose, k=.035); F = np.minimum(F, eye); F = np.minimum(F, bar(Q, (0, -.30, .27), (0, -.98, .20), .055, .035))
        for i in range(5): u = .50+.105*i; w = .215-.06*(u-.5)/.5; F = np.minimum(F, np.minimum(bar(Q, (w-.03, -u, .44), (w-.022, -u, .30-.05*(i == 3)), .036, .010), bar(Q, (w-.035, -u-.05, .10), (w-.03, -u-.05, .21), .030, .010)))
        for i in range(5): a = math.pi*(.02+.115*i); c, s = math.sin(a), math.cos(a); F = np.minimum(F, box(Q, (.36*c*.86+.02, -.01-.012*i, .52+.40*s), (.11, .14, .34), .025, np.array([[s, 0, c], [0, 1, 0], [-c, 0, s]])))        # the feather ruff
        return F*L
    w = .62*L if not croc else .30*L; m = sculpt(f, (-w, -1.04*L, -.04*L), (w, .02*L, (1.02 if not croc else .74)*L), L/(118 if not croc else 120), tris or (5200 if not croc else 14000), rough=.0022*L if not croc else .0007*L, open_=None if croc or whole else 3, seed=seed, mat='XanCarve' if L > 1.2 else SLAB)
    if L > 5:                      # on a colossus the blocks are twice the size, so that their joints are seen from the sea
        m.parts['XanCarve'] = [(P, UV*.46, C, N) for P, UV, C, N in m.parts['XanCarve']]
    if not croc and 'XanCarve' in m.parts:            # scales by its size: small on the snout, larger on the neck
        m.parts['XanCarve'] = [(P, UV*1.9, C, N) for P, UV, C, N in m.parts['XanCarve']]
    if not croc:
        for g in (-1, 1): c = np.array((g*.262, -.47, .665))*L; q = .062*L; T_ = np.linspace(0, math.tau, 10); V = np.linspace(-math.pi/2, math.pi/2, 7); m.grid(SLAB, [[c+q*np.array((math.cos(v)*math.cos(t)*.8, math.cos(v)*math.sin(t)*1.25, math.sin(v))) for t in T_] for v in V], [[(t/9, v/4) for t in T_] for v in V], .42)
    if croc:                       # its teeth are single stones, without hide or joints
        P, UV, C, N = m.parts['XanCarve'][0]; q = P.mean(1)/L; q[:, 0] = abs(q[:, 0]); d = np.full(len(q), 9.)
        for i in range(10): u = .34+.066*i; w_ = .21-.080*(u-.36)/.63; d = np.minimum(d, np.minimum(bar(q, (w_-.022, -u, .275), (w_-.014, -u, .205+.02*(i % 3)), .024, .006), bar(q, (w_-.030, -u-.033, .105), (w_-.022, -u-.033, .17-.02*(i % 2)), .021, .006)))
        g = d < .006; m.parts['XanCarve'][0] = (P[~g], UV[~g], C[~g], N[~g]); m.tris(SLAB, P[g], UV[g], C[g]*1.12, N[g])
    if croc:                       # a course of signs let into each side of the snout, and a key along the jaw
        for name, z0, z1, w0, w1, u0, u1, o in (('glyph', .345, .405, .42, .27, .42, .94, .014), ('fret', .035, .072, .48, .25, .10, .96, .010)):
            for g in (-1, 1):
                X = lambda u: g*((w0+(w1-w0)*((u-(.36 if name == 'glyph' else -.02))/(.63 if name == 'glyph' else 1.02)))/2+o)*L; q = [(X(u0), -u0*L, z0*L), (X(u1), -u1*L, z0*L), (X(u1), -u1*L, z1*L), (X(u0), -u0*L, z1*L)]; b0, b1, t = look.BAND[name]; k = t/((z1-z0)*L)/4*(u1-u0)*L; uv = [(0, b0), (k, b0), (k, b1), (0, b1)]; q, uv = (q, uv) if g < 0 else ([q[1], q[0], q[3], q[2]], [uv[0], uv[1], uv[2], uv[3]]); n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); q = q if n[0]*g > 0 else q[::-1]; m.quad('XanTrim', *q, uv if n[0]*g > 0 else uv[::-1], .95)
                for zz, up in ((z0, -1), (z1, 1)): e = [(X(u0), -u0*L, zz*L), (X(u1), -u1*L, zz*L), (X(u1)-g*.03*L, -u1*L, zz*L), (X(u0)-g*.03*L, -u0*L, zz*L)]; n = np.cross(np.subtract(e[1], e[0]), np.subtract(e[2], e[0])); m.quad(SLAB, *(e if n[2]*up > 0 else e[::-1]), None, .9 if up > 0 else .5)
    if way: w, z = way[0], .115*L; m.solid((0, -.5*L, z/2), (w+.2, L, z)); m.solid((0, -.28*L, (z+way[1]+.62*L)/2), (.40*L, .56*L, .62*L-z-way[1])); [m.solid((s*(w/2+(.23*L-w/2)/2), -.33*L, .25*L), (.23*L-w/2, .5*L, .5*L)) for s in (-1, 1)]
    if not way: hull(m, [(x*L, -y*L, z*L) for x in (-.26, .26) for y, z in ((0, 0), (.95, 0), (0, .8), (.55, .8), (1., .6))])
    return weather(m, green=.40)


def rearing(k=1., tris=2300, seed=1):
    """A snake's neck and head that rears off a pier: it leaves the stone at the origin, rises over a metre in an S, spreads its hood and looks down along -y with its jaws open."""
    from scipy.spatial import cKDTree
    from stones import block, rot
    import random
    K = np.array([(0, .10, -.10), (0, -.10, .04), (0, -.30, .26), (0, -.36, .52), (0, -.30, .78), (0, -.36, 1.00), (0, -.54, 1.10)]); u = np.linspace(0, len(K)-1, 160); from scipy.interpolate import CubicSpline; C = CubicSpline(np.arange(len(K)), K)(u); T = cKDTree(C); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; H = np.array((0, -.50, 1.10)); a = .32; D = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    def f(P):
        d, i = T.query(P.reshape(-1, 3), workers=4); v = u[i]/(len(K)-1); R = .165-.055*v; body = (d-R).reshape(P.shape[:3]); X = (P-H) @ D; X = np.stack([np.abs(X[..., 0]), X[..., 1], X[..., 2]], -1)
        hood = egg(P*np.array((1, 1, 1)), (0, -.315, .74), (.30, .105, .36)); belly = .010*np.cos(P[..., 2]*62)*(P[..., 1] < -.30)*(np.abs(P[..., 0]) < .11)
        skull = join(egg(X, (0, -.05, .02), (.165, .24, .105)), taper(X, .02, .46, .27, .15, (-.045, .085), (-.030, .045), r=.03), egg(X, (.10, -.08, .055), (.075, .13, .060)), k=.05); jaw = taper((X-(0, 0, -.05)) @ np.array([[1, 0, 0], [0, math.cos(.42), math.sin(.42)], [0, -math.sin(.42), math.cos(.42)]]), -.02, .40, .22, .11, (-.055, .0), (-.04, .0), r=.02)
        brow = bar(X, (.135, .02, .105), (.095, -.24, .085), .034, .018); F = join(join(body, hood, k=.07)+belly, skull, k=.05); F = join(F, jaw, brow, k=.022); F = np.maximum(F, -egg(X, (.045, -.445, .035), (.014, .022, .012)))
        for x, y, r_, l in ((.055, -.40, .022, .15), (.062, -.31, .012, .06), (.070, -.24, .012, .05)): F = np.minimum(F, bar(X, (x, y, -.02), (x*.96, y+.02, -.02-l), r_, .004))
        return F
    m = sculpt(f, (-.42, -1.05, -.22), (.42, .24, 1.36), .0185, tris, rough=.0012, seed=seed, mat='XanCarve'); P, UV, C_, N = m.parts['XanCarve'][0]; m.parts['XanCarve'][0] = (P, UV*2.6, C_, N); R = random.Random(seed)
    for g in (-1, 1):
        c = H+D @ np.array((g*.142, -.135, .052)); q = .034; T_ = np.linspace(0, math.tau, 9); V = np.linspace(-math.pi/2, math.pi/2, 6); m.grid('XanMetal', [[c+q*np.array((math.cos(v)*math.cos(t), math.cos(v)*math.sin(t)*1.3, math.sin(v))) for t in T_] for v in V], [[(t/20, .30+v/30) for t in T_] for v in V], 1.1)
    for rows in m.parts.values():
        for i, (P, UV, C_, N) in enumerate(rows): rows[i] = (P*k, UV, C_, N)
    return m


def serpent(h=3.66, w=.80, coils=2.6, tris=2700, seed=1, thick=1.35, low=1.75, rear=1.):
    """A pier with a serpent round it that rears its head off the stone. It bears weight as a pier of the same height does. thick: the body's; low: how far under the capital it leaves the pier; rear: the size of its neck and head."""
    from scipy.spatial import cKDTree
    import random
    from stones import block
    t = np.linspace(0, 1, 420); a = -math.pi/2-math.tau*coils*(1-t); r = w*.62; z = .72+(h-1.55-low)*t; C = np.column_stack((r*np.cos(a), r*np.sin(a), z)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; T = cKDTree(C); top = C[-1]
    def f(P):
        d, i = T.query(P.reshape(-1, 3), workers=4); q = t[i]; R = thick*(.045+.095*np.clip(q*3.2, 0, 1)); body = (d-R).reshape(P.shape[:3]); n = np.max(np.abs(P[..., :2]), -1); core = np.maximum(n-w*.42+.006*np.cos(P[..., 2]*9), np.abs(P[..., 2]-h/2)-h/2+.55); return np.minimum(body, core)
    o = .15*(thick-1); m = sculpt(f, (-w*.95-o, -w*.95-o, .5), (w*.95+o, w*.95+o, h-.42), .036, tris, rough=.002, seed=seed)
    P, UV, C_, N = m.parts[SLAB][0]; mid = P.mean(1); d, i = T.query(mid); g = d < thick*(.045+.105*np.clip(t[i]*3.2, 0, 1)); k = i[g]; tan = C[np.minimum(k+1, 419)]-C[np.maximum(k-1, 0)]; tan /= np.linalg.norm(tan, axis=1)[:, None]; out = C[k]*(1, 1, 0); out /= np.linalg.norm(out, axis=1)[:, None]; side = np.cross(tan, out); Q = P[g]-C[k][:, None]
    a = np.arctan2((Q*side[:, None]).sum(-1), (Q*out[:, None]).sum(-1)); a = np.where(np.ptp(a, axis=1)[:, None] > math.pi, np.where(a < 0, a+math.tau, a), a); m.parts[SLAB][0] = (P[~g], UV[~g], C_[~g], N[~g]); m._put('XanCarve', P[g], np.stack([(s[k][:, None]+(Q*tan[:, None]).sum(-1))*.62, a*.155*thick*.62], -1), C_[g]*1.06, N[g])
    m.add(rearing(rear, seed=seed), tuple(top+(0, .02, .02))); R = random.Random(seed)
    for z0, o, q in ((0, .42, .30), (.30, .24, .26), (h-.62, .10, .18), (h-.44, .28, .18), (h-.26, .48, .26)): block(m, (0, 0, z0), (w+o, w+o, q), None, .045, 'd' if z0 < h/2 else '', R=R, rough=.16)
    G4 = [np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1.]]) for c_, s_ in ((1, 0), (0, 1), (-1, 0), (0, -1))]; b = w*.42+.012
    for A in G4:                # signs cut in relief under the capital, a key over the foot
        for z0, hh, name in ((h-.99, .34, 'glyph'), (.60, .22, 'fret')):
            v0, v1, t_ = look.BAND[name]; kk = t_/(hh-.10)/4; m.quad(SLAB, *[A @ np.array(q) for q in ((-b, -b, z0), (b, -b, z0), (b, -b, z0+hh), (-b, -b, z0+hh))], None, .5); at = lambda x, z, o_, A=A, z0=z0: A @ np.array((x-b, -b-o_, z0+z)); raised(m, at, [(0, 2*b, 0, .05), (0, 2*b, hh-.05, hh)], .045); n_ = 2 if name == 'glyph' else 3
            for i in range(n_):
                x0, x1 = 2*b*i/n_+.012, 2*b*(i+1)/n_-.012; e = .022; raised(m, at, [(x0, x1, .058, .058+e), (x0, x1, hh-.058-e, hh-.058), (x0, x0+e, .058+e, hh-.058-e), (x1-e, x1, .058+e, hh-.058-e)], .034); c0, c1 = x0+2*e, x1-2*e; q0, q1 = .058+2*e, hh-.058-2*e
                if c1-c0 > .05 and q1-q0 > .03: raised(m, at, [(c0, c1, q0, (q0+q1)/2-.008), (c0+(c1-c0)*.35*(i % 2), c1-(c1-c0)*.35*((i+1) % 2), (q0+q1)/2+.008, q1)], .030)
    m.solid((0, 0, h/2), (w*1.3, w*1.3, h)); return weather(m)


def raised(m, at, rects, out, mat=SLAB, col=1.):
    """Bars that stand out of a flat ground. at(x, z, o): the point x along, z up and o out of it; rects: (x0, x1, z0, z1)."""
    for i, (x0, x1, z0, z1) in enumerate(rects):
        e = min(x1-x0, z1-z0)*.16; c = col*(.92+.07*(i*7 % 3)); I = [at(x0+e, z0+e, out), at(x1-e, z0+e, out), at(x1-e, z1-e, out), at(x0+e, z1-e, out)]; O = [at(x0, z0, 0), at(x1, z0, 0), at(x1, z1, 0), at(x0, z1, 0)]; m.quad(mat, *I, None, c)
        for j, t in enumerate((.45, .70, 1.05, .70)): k = (j+1) % 4; m.quad(mat, O[j], O[k], I[k], I[j], None, c*t)


def idol(h=5.2, pose='knees', lean=0., roll=0., tris=9000, seed=1):
    """A seated god of the old country on its own block, reptile-faced, square-shouldered. Its middle is the origin, it looks towards -y. lean: radians it has tipped forward, roll: over to its left; a thrown one lies at 1.4."""
    def f(P):
        Q = P/h; X = np.stack([np.abs(Q[..., 0]), Q[..., 1], Q[..., 2]], -1)
        F = join(taper(X*(1, 1, 1), -.17, .15, .36, .32, (.10, .62), (.10, .56), r=.03), box(X, (.0, .03, .60), (.50, .22, .13), .04), k=.05)                 # trunk and shoulders
        leg = join(box(X, (.145, -.17, .205), (.17, .40, .135), .035), box(X, (.150, -.315, .11), (.145, .13, .20), .03), box(X, (.15, -.37, .035), (.15, .22, .07), .02), k=.02); F = join(F, leg, k=.02)
        F = np.minimum(F, join(box(X, (0, .02, .085), (.50, .44, .13), .015), box(X, (0, .19, .30), (.46, .08, .42), .015), k=.01))      # the seat and its back
        if pose == 'bowl': F = join(F, box(X, (.262, .005, .50), (.125, .17, .27), .03), bar(X, (.262, -.02, .41), (.12, -.31, .41), .055, .046), k=.02); r = np.linalg.norm(X[..., :2]-(0, -.34), axis=-1); F = np.minimum(F, np.maximum(np.maximum(r-(.11+.7*(X[..., 2]-.42)), np.abs(X[..., 2]-.465)-.045), -np.maximum(r-(.08+.7*(X[..., 2]-.42)), .445-X[..., 2])))
        else: F = join(F, box(X, (.262, .005, .50), (.125, .17, .27), .03), box(X, (.225, -.16, .345), (.115, .34, .105), .025, tilt(.30)), box(X, (.18, -.345, .292), (.13, .11, .05), .015), k=.015); F = np.minimum(F, box(X, (.262, -.0, .555), (.145, .19, .035), .008))
        F = np.minimum(F, np.maximum(np.abs(np.linalg.norm(Q[..., (0, 2)]-(0, .50), axis=-1)-.085)-.018, np.abs(Q[..., 1]+.15)-.03))                         # the ring on its breast
        if pose != 'broken':
            hd = join(box(X, (0, -.02, .77), (.25, .24, .22), .04), taper(X, .06, .32, .22, .15, (.70, .80), (.70, .765), r=.025), taper(X, .02, .29, .21, .14, (.645, .685), (.65, .68), r=.015), bar(X, (.105, -.09, .845), (.085, -.20, .82), .022, .016), k=.025); hd = np.minimum(hd, egg(X, (.112, -.12, .80), (.022, .032, .028)))
            crest = np.minimum(np.minimum(box(X, (0, .02, .90), (.36, .15, .05), .012), box(X, (0, .03, .95), (.27, .13, .06), .012)), box(X, (.150, .02, .79), (.085, .12, .24), .012)); crest = np.minimum(crest, box(X, (0, .055, .79), (.32, .07, .26), .012)); F = np.minimum(join(F, hd, k=.03), crest)
        else: F = join(F, box(X, (0, .0, .67), (.17, .16, .09), .03), k=.03)
        if pose != 'broken':                                                    # fangs over the lower jaw, a row of teeth, nostrils, a heavy brow
            for x, y, r_ in ((.055, -.300, .013), (.066, -.255, .010), (.074, -.205, .010), (.082, -.155, .010), (.020, -.312, .009)): F = np.minimum(F, bar(X, (x, y, .706), (x, y-.004, .652 if r_ > .012 else .668), r_, .003))
            F = np.maximum(F, -egg(X, (.032, -.318, .752), (.014, .018, .010))); F = join(F, box(X, (.085, -.145, .838), (.085, .13, .022), .008, tilt(-.12)), k=.01)
        F = F+.004*np.cos(Q[..., 2]*95)*((Q[..., 2] > .86) & (Q[..., 2] < .99))
        return F*h
    m = sculpt(f, (-.36*h, -.50*h, 0), (.36*h, .26*h, 1.0*h), h/105, tris, rough=.0016*h, open_=4 if max(abs(lean), abs(roll)) < .5 else None, seed=seed, mat='XanCarve')
    m.parts['XanCarve'] = [(P, UV*1.35, C, N) for P, UV, C, N in m.parts['XanCarve']]
    def strip(name, x, y, z0, z1, u=0.): v0, v1, t = look.BAND[name]; k = t/((z1-z0)*h)/4; m.quad('XanTrim', *[(i*x*h, y*h, z*h) for i, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))], [(u, v0), (u+2*x*h*k, v0), (u+2*x*h*k, v1), (u, v1)], 1.)
    strip('fret', .243, -.2025, .022, .068)
    def frame(P0, ex, ez, w_, h_, panel, b=.030):
        b = min(b, h_*.17)
        #        # a panel in low relief inside a border of signs, on a flat face of the seat: seen when a god lies on its face
        P0, ex, ez = (np.asarray(v, float) for v in (P0, ex, ez)); n_ = np.cross(ex, ez)*.004*h; at = lambda x, z: P0*h+ex*x*h+ez*z*h+n_
        up = lambda x, z, o: P0*h+ex*x*h+ez*z*h+np.cross(ex, ez)*o*h
        m.quad(SLAB, up(0, 0, .007), up(w_, 0, .007), up(w_, h_, .007), up(0, h_, .007), None, .36); R_ = [(0, w_, 0, b*.8), (0, w_, h_-b*.8, h_), (0, b*.8, b*.8, h_-b*.8), (w_-b*.8, w_, b*.8, h_-b*.8)]; nn = max(1, round((w_-2*b)/max((h_-2*b)*.62, .05)))
        for i in range(nn):                                 # rings of a key, one inside another
            x0, x1 = b+(w_-2*b)*i/nn+.006, b+(w_-2*b)*(i+1)/nn-.006; z0, z1 = b+.006, h_-b-.006; q = .017
            while x1-x0 > 2.6*q and z1-z0 > 2.6*q: R_ += [(x0, x1, z0, z0+q), (x0, x1, z1-q, z1), (x0, x0+q, z0+q, z1-q), (x1-q, x1, z0+q*(2.2 if len(R_) % 3 else 1), z1-q)]; x0, x1, z0, z1 = x0+2*q, x1-2*q, z0+2*q, z1-2*q
        if h_ < .2:             # a narrow side: signs, each in its own frame, two bars and a boss
            R_ = R_[:4]; H_ = h_-2*b; n2 = max(2, round((w_-2*b)/H_)); wd = (w_-2*b)/n2
            for i in range(n2):
                x0, x1, z0, z1 = b+wd*i+.004, b+wd*(i+1)-.004, b+.004, h_-b-.004; q = .008; R_ += [(x0, x1, z0, z0+q), (x0, x1, z1-q, z1), (x0, x0+q, z0+q, z1-q), (x1-q, x1, z0+q, z1-q)]; c0, c1, d0, d1 = x0+2*q, x1-2*q, z0+2*q, z1-2*q; m_ = (d0+d1)/2
                R_ += [[(c0, c1, d0, d0+q), (c0, c0+q, d0+q, d1), (c0+2*q, c1, m_, m_+q), (c1-q, c1, d0+q, m_)], [(c0, c1, d1-q, d1), ((c0+c1)/2-q, (c0+c1)/2+q, d0, d1-2*q), (c0, c0+q, d0, m_), (c1-q, c1, d0, m_)], [(c0+q, c1-q, d0+q, d1-q), (c0, c0+q*.6, d0, d1), (c1-q*.6, c1, d0, d1)]][i % 3]
        raised(m, lambda x, z, o: up(x, z, o+.006), R_, .011)
        for x0, x1, z0, z1 in ((b*.8, w_-b*.8, h_-b*.72, h_-b*.08), (b*.8, w_-b*.8, b*.08, b*.72)):
            v0, v1, t_ = look.BAND['glyph']; k = t_/((z1-z0)*h)/4*(x1-x0)*h; m.quad('XanTrim', up(x0, z0, .0178), up(x1, z0, .0178), up(x1, z1, .0178), up(x0, z1, .0178), [(0, v0), (k, v0), (k, v1), (0, v1)], 1.35)
    frame((.225, .2305, .10), (-1, 0, 0), (0, 0, 1), .45, .405, ('serpent', 'maze', 'tree'))                       # the back of the seat
    for g in (-1, 1): frame((g*.2505, -.195 if g > 0 else .235, .025), (0, g, 0), (0, 0, 1), .43, .12, ('maze',))         # its sides
    if max(abs(lean), abs(roll)) > .5: frame((-.24, .23, .0195), (1, 0, 0), (0, -1, 0), .48, .42, ('keeper', 'tree', 'serpent'))      # and what stood on the ground
    if pose != 'broken': strip('glyph', .172, -.0585, .880, .920, .2); strip('meander', .128, -.0385, .925, .975)
    weather(m, damp=1.6, green=.5); A = np.array([[1, 0, 0], [0, math.cos(lean), -math.sin(lean)], [0, math.sin(lean), math.cos(lean)]]) @ np.array([[math.cos(roll), 0, math.sin(roll)], [0, 1, 0], [-math.sin(roll), 0, math.cos(roll)]])
    for rows in m.parts.values():
        for k, (P, UV, C, N) in enumerate(rows): rows[k] = (P @ A.T, UV, C, N @ A.T)
    for x, y, z in ((.27, (-.48, .24), (0, .26)), (.27, (-.18, .24), (.26, .66)), (.18, (-.30, .12), (.66, .98))): hull(m, np.array([(i*x*h, j*h, k*h) for i in (-1, 1) for j in y for k in z]) @ A.T)
    return m


PIECES = {f.__name__: f for f in (head, serpent, idol, rearing)}
