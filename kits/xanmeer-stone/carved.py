"""Carved stone that is not built of blocks: heads, serpents, figures. Each is a solid cut from simple shapes, thinned to a game's cost.

    head('reptile', 1.3)      a head that juts from a stair's side, a wall or a pier's top: its neck at y 0, looking towards -y
    head('crocodile', 9.)     as long as a house, jaws open; `way=(wide, high)` cuts a way in over its tongue
    serpent(h)                a pier with a snake wound round it, its head out at the top
    idol(h, pose)             a seated figure: 'knees' hands on its knees, 'bowl' hands held up under a bowl, 'broken' without its head
"""
import math

import numpy as np

import look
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


def head(kind='reptile', L=1.3, tris=None, way=None, seed=1):
    """L: from the back of the neck to the tip of the snout."""
    croc = kind == 'crocodile'
    def f(P):
        Q = P/L; X = np.abs(Q[..., 0]); Q = np.stack([X, Q[..., 1], Q[..., 2]], -1)
        if croc:
            up = join(taper(Q, -.02, .42, .50, .46, (.27, .62), (.27, .60), r=.03), taper(Q, .36, .99, .42, .27, (.29, .52), (.30, .42), r=.03), box(Q, (.0, -.93, .43), (.24, .16, .12), .04), k=.05)
            jaw = join(taper(Q, -.02, 1.0, .48, .25, (-.02, .11), (-.02, .08), r=.02), taper(Q, -.02, .20, .50, .46, (-.02, .40), (-.02, .20), r=.03), k=.04)
            eye = join(egg(Q, (.17, -.36, .62), (.075, .10, .075)), box(Q, (.17, -.35, .655), (.17, .24, .05), .02), k=.02); nose = egg(Q, (.065, -.95, .49), (.045, .055, .045)); F = join(up, jaw, eye, nose, k=.03)
            for i in range(10): u = .34+.066*i; w = .21-.080*(u-.36)/.63; F = np.minimum(F, np.minimum(bar(Q, (w-.022, -u, .31), (w-.014, -u, .205+.02*(i % 3)), .024, .006), bar(Q, (w-.030, -u-.033, .07), (w-.022, -u-.033, .17-.02*(i % 2)), .021, .006)))
            for i in range(5): F = join(F, box(Q, (.085, -.05-.07*i, .635-.004*i), (.05, .05, .07), .012), k=.02)       # scutes down the neck
            F = F+.007*np.cos(Q[..., 1]*70)*np.clip(1-abs(Q[..., 2]-.50)*8, 0, 1)*(X > .13)
            if way: w, h = way[0]/L, way[1]/L; F = np.maximum(F, -box(Q, (0, -.30, .115+h/2), (w, 1.0, h), .02))
            return F*L
        up = join(taper(Q, -.02, .48, .56, .50, (.36, .80), (.38, .78), r=.04), taper(Q, .40, 1., .46, .34, (.42, .68), (.44, .60), r=.045), k=.05); jaw = join(taper(Q, -.02, .92, .52, .32, (.04, .22), (-.02, .11), r=.035), taper(Q, -.02, .24, .54, .48, (.04, .5), (.04, .4), r=.04), k=.04)
        eye = np.maximum(egg(Q, (.235, -.46, .66), (.085, .115, .10)), -egg(Q, (.325, -.48, .66), (.03, .04, .045))); brow = join(bar(Q, (.235, -.22, .72), (.225, -.50, .83), .05, .045), bar(Q, (.225, -.50, .83), (.17, -.68, .74), .045, .03), k=.03); nose = join(egg(Q, (.095, -.93, .655), (.065, .085, .065)), k=.02)
        F = join(up, jaw, brow, nose, k=.035); F = np.minimum(F, eye); F = np.minimum(F, bar(Q, (0, -.30, .27), (0, -.98, .20), .055, .035))
        for i in range(5): u = .50+.105*i; w = .215-.06*(u-.5)/.5; F = np.minimum(F, np.minimum(bar(Q, (w-.03, -u, .44), (w-.022, -u, .30-.05*(i == 3)), .036, .010), bar(Q, (w-.035, -u-.05, .10), (w-.03, -u-.05, .21), .030, .010)))
        for i in range(5): a = math.pi*(.02+.115*i); c, s = math.sin(a), math.cos(a); F = np.minimum(F, box(Q, (.36*c*.86+.02, -.01-.012*i, .52+.40*s), (.11, .14, .34), .025, np.array([[s, 0, c], [0, 1, 0], [-c, 0, s]])))        # the feather ruff
        return F*L
    w = .62*L if not croc else .30*L; m = sculpt(f, (-w, -1.04*L, -.04*L), (w, .02*L, (1.02 if not croc else .74)*L), L/(88 if not croc else 120), tris or (2600 if not croc else 14000), rough=.0022*L, open_=3, seed=seed)
    if not way: hull(m, [(x*L, -y*L, z*L) for x in (-.26, .26) for y, z in ((0, 0), (.95, 0), (0, .8), (.55, .8), (1., .6))])
    return weather(m, green=.40)


def serpent(h=3.66, w=.80, coils=2.6, tris=3400, seed=1):
    """A pier with a serpent round it. It bears weight as a pier of the same height does."""
    from scipy.spatial import cKDTree
    t = np.linspace(0, 1, 420); a = -math.pi/2-math.tau*coils*(1-t)+.0; r = w*.62; z = .72+(h-1.55)*t; C = C_ = np.column_stack((r*np.cos(a), r*np.sin(a), z)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; T = cKDTree(C); top = C[-1]
    H = top+(0, .06, .02)
    def f(P):
        d, i = T.query(P.reshape(-1, 3), workers=4); q = t[i]; R = .055+.095*np.clip(q*3.2, 0, 1); body = (d-R*(1+.05*np.cos(s[i]*52))).reshape(P.shape[:3]); Q = P-H; X = np.stack([np.abs(Q[..., 0]), Q[..., 1], Q[..., 2]], -1)
        hd = join(taper(X, -.12, .32, .36, .46, (-.03, .26), (.0, .29), r=.05), taper(X, .24, .74, .44, .24, (.02, .24), (.05, .17), r=.04), k=.06); jaw = taper(X, -.05, .58, .32, .18, (-.16, -.05), (-.21, -.13), r=.03); hd = join(hd, jaw, bar(X, (.13, -.10, .24), (.12, -.38, .23), .045, .03), k=.03); hd = np.minimum(hd, egg(X, (.165, -.27, .17), (.045, .06, .05))); hd = np.minimum(hd, bar(X, (.085, -.55, .05), (.085, -.55, -.10), .025, .006))
        n = np.max(np.abs(P[..., :2]), -1); core = np.maximum(n-w*.42+.006*np.cos(P[..., 2]*9), np.abs(P[..., 2]-h/2)-h/2+.55); return np.minimum(np.minimum(body, join(hd, body, k=.05)), core)
    m = sculpt(f, (-w*.95, -w*.62-.75, .5), (w*.95, w*.95, h-.42), .036, tris, rough=.002, seed=seed); import random; from stones import block
    # its skin is the carved scales of the sheet, laid along it
    P, UV, C, N = m.parts[SLAB][0]; mid = P.mean(1); d, i = T.query(mid); g = d < .055+.105*np.clip(t[i]*3.2, 0, 1); g &= np.linalg.norm(mid-H-(0, -.25, .1), axis=1) > .42; k = i[g]; tan = C_[np.minimum(k+1, 419)]-C_[np.maximum(k-1, 0)]; tan /= np.linalg.norm(tan, axis=1)[:, None]; out = C_[k]*(1, 1, 0); out /= np.linalg.norm(out, axis=1)[:, None]; side = np.cross(tan, out); v0, v1, _ = look.BAND['scales']; Q = P[g]-C_[k][:, None]
    a = np.arctan2((Q*side[:, None]).sum(-1), (Q*out[:, None]).sum(-1)); a = np.where(np.ptp(a, axis=1)[:, None] > math.pi, np.where(a < 0, a+math.tau, a), a); m.parts[SLAB][0] = (P[~g], UV[~g], C[~g], N[~g]); m._put('XanTrim', P[g], np.stack([(s[k][:, None]+(Q*tan[:, None]).sum(-1))/2.2, v0+(v1-v0)*np.clip(np.abs(a)/math.pi, .03, .97)], -1), C[g], N[g])
    R = random.Random(seed)
    for z0, o, q in ((0, .42, .30), (.30, .24, .26), (h-.62, .10, .18), (h-.44, .28, .18), (h-.26, .48, .26)): block(m, (0, 0, z0), (w+o, w+o, q), None, .045, 'd', R=R)
    m.solid((0, 0, h/2), (w*1.3, w*1.3, h)); return weather(m)


def idol(h=5.2, pose='knees', tris=7500, seed=1):
    """A seated god of the old country on its own block, reptile-faced, square-shouldered. Its middle is the origin, it looks towards -y."""
    def f(P):
        Q = P/h; X = np.stack([np.abs(Q[..., 0]), Q[..., 1], Q[..., 2]], -1)
        F = join(taper(X*(1, 1, 1), -.17, .15, .36, .32, (.10, .62), (.10, .56), r=.03), box(X, (.0, .03, .60), (.50, .22, .13), .04), k=.05)                 # trunk and shoulders
        leg = join(bar(X, (.13, -.02, .20), (.165, -.33, .215), .080, .072), bar(X, (.165, -.33, .20), (.150, -.29, .03), .066, .060), box(X, (.15, -.37, .035), (.13, .20, .07), .02), k=.03); F = join(F, leg, k=.02)
        F = np.minimum(F, join(box(X, (0, .02, .085), (.50, .44, .13), .015), box(X, (0, .19, .30), (.46, .08, .42), .015), k=.01))      # the seat and its back
        if pose == 'bowl': F = join(F, bar(X, (.255, .0, .60), (.275, -.20, .50), .062, .052), bar(X, (.275, -.20, .50), (.11, -.32, .60), .052, .045), k=.02); r = np.linalg.norm(X[..., :2]-(0, -.34), axis=-1); F = np.minimum(F, np.maximum(np.maximum(r-(.12+.8*(X[..., 2]-.62)), np.abs(X[..., 2]-.675)-.05), -np.maximum(r-(.09+.8*(X[..., 2]-.62)), .65-X[..., 2])))
        else: F = join(F, bar(X, (.255, .02, .60), (.285, -.10, .40), .062, .055), bar(X, (.285, -.10, .40), (.175, -.30, .30), .054, .046), box(X, (.17, -.335, .295), (.10, .12, .05), .015), k=.02)
        F = np.minimum(F, np.maximum(np.abs(np.linalg.norm(Q[..., (0, 2)]-(0, .50), axis=-1)-.085)-.018, np.abs(Q[..., 1]+.15)-.03))                         # the ring on its breast
        if pose != 'broken':
            hd = join(box(X, (0, -.02, .77), (.25, .24, .22), .04), taper(X, .06, .32, .22, .15, (.70, .80), (.70, .765), r=.025), taper(X, .02, .29, .21, .14, (.645, .685), (.65, .68), r=.015), bar(X, (.105, -.09, .845), (.085, -.20, .82), .022, .016), k=.025); hd = np.minimum(hd, egg(X, (.112, -.12, .80), (.022, .032, .028)))
            crest = np.minimum(np.minimum(box(X, (0, .02, .90), (.36, .15, .05), .012), box(X, (0, .03, .95), (.27, .13, .06), .012)), box(X, (.165, .02, .78), (.05, .12, .22), .012)); F = np.minimum(join(F, hd, k=.03), crest)
        else: F = join(F, box(X, (0, .0, .67), (.17, .16, .09), .03), k=.03)
        F = F+.004*np.cos(Q[..., 2]*95)*((Q[..., 2] > .86) & (Q[..., 2] < .99))
        return F*h
    m = sculpt(f, (-.36*h, -.50*h, 0), (.36*h, .26*h, 1.0*h), h/105, tris, rough=.0016*h, open_=4, seed=seed); hull(m, [(x*h, y*h, z*h) for x in (-.27, .27) for y in (-.48, .24) for z in (0, .26)]); hull(m, [(x*h, y*h, z*h) for x in (-.27, .27) for y in (-.18, .24) for z in (.26, .66)]); hull(m, [(x*h, y*h, z*h) for x in (-.18, .18) for y in (-.30, .12) for z in (.66, .98)]); return weather(m, damp=1.6, green=.5)


PIECES = {f.__name__: f for f in (head, serpent, idol)}
