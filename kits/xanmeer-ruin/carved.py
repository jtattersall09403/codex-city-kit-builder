"""Carved stone that is not built of blocks: heads, serpents, figures. Each is a solid cut from simple shapes, thinned to a game's cost.

    head('reptile', 1.3)      a head that juts from a stair's side, a wall or a pier's top: its neck at y 0, looking towards -y
    head('crocodile', 9.)     as long as a house, jaws open; `way=(wide, high)` cuts a way in over its tongue
    serpent(h)                a pier with a snake wound round it, its head out at the top
    idol(h, pose)             a seated figure: 'knees' hands on its knees, 'bowl' hands held up under a bowl, 'broken' without its head
"""
import math
import random
from pathlib import Path

import numpy as np

import xanlook as look
from lite import sculpt as sculpt_
from lite.mesh import Mesh
from stones import SLAB, block, hull, noise, rot, weather

MADE = Path(__file__).resolve().parent/'made'
SHEET = dict(god_votive='votive', god_bowl='gods', god_knees='kneeling', head='beasts', cobra='beasts', half='works', sun='works', torn='earth', **dict.fromkeys(('figure', 'turtle', 'lizard', 'headlet', 'mask_scale', 'mask_snake', 'mask_old'), 'small'))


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


def laid(m, name, k=1., at=(0, 0, 0), yaw=0., **kw):
    """A sculpt of sculpts.py, k times the size it was carved at."""
    sheet = SHEET[name]; sculpt_.place(m, MADE, sheet, name, 'Xan'+sheet.capitalize(), at, yaw, tall=k*sculpt_._figure(MADE, sheet, name)[0][..., 2].max(), solid=False, **kw); return m


LITTLE = dict(figure=.30/4.02, turtle=1., lizard=1., headlet=.24)


def little(kind='figure', k=1.):
    """A carver's small work: a seated god a hand and a half high, a turtle, a lizard at rest, a snake's head. Each is an item a player takes (kits/xanmeer-ruin/items.json): it stands by itself, with `item` in its row."""
    m = Mesh(); laid(m, kind, LITTLE[kind]*k); lo, hi = m.bounds(); m.solid(tuple((lo+hi)/2), tuple(hi-lo)); return m


def faces(w=1.24, h=1.0, n=5, seed=1, plate=True):
    """The faces of the old ones, green stone bedded in the back of a niche or in a wall, each on its own dark plate of slab with four bronze pins. Its foot is z 0, its back y 0. They are set in mortar: nobody takes one. plate=False: bedded in the stone itself, all of the old kind."""
    m = Mesh(); R = random.Random(f'faces{w}{n}{seed}'); K = ('old', 'scale', 'snake'); at = {1: [(0, .52, 1.25)], 3: [(-.33, .50, .95), (0, .58, 1.2), (.33, .50, .95)], 5: [(-.40, .28, .78), (-.40, .74, .84), (0, .54, 1.25), (.40, .28, .80), (.40, .74, .84)]}[n]
    for i, (x, z, k) in enumerate(at):
        x, z = x*w, z*h; k *= min(w/1.24, h)*.98; e = .24*k; plate and block(m, (x, -.012, z-e), (1.84*e if K[(i*2+seed) % 3 if n > 1 else 0] == 'old' else 1.5*e, .05, 2*e), None, .012, 'k', 'XanRock', .50, R, .03); laid(m, 'mask_'+K[(i*2+seed) % 3 if n > 1 else 0], k, (x, -.034, z-.015*k), deep=1.45)
        for a in (-1, 1) if plate else ():
            for b in (-1, 1): block(m, (x+a*.64*e, -.045, z+b*.86*e-.012), (.024, .03, .024), None, .006, '', 'XanMetal', .7, R)
    return m


def head(kind='reptile', L=1.3, tris=None, way=None, whole=False, seed=1):
    """L: from the back of the neck to the tip of the snout. The reptile is a sculpt, closed at the neck; whole: it lies loose."""
    if kind == 'reptile':
        m = Mesh(); laid(m, 'head', L, col=.82)
        hull(m, [(x*L, -y*L, z*L) for x in (-.26, .26) for y, z in ((0, .1), (.95, .1), (0, .9), (.55, .8), (1., .65))]); return weather(m, green=.14)
    croc = kind == 'crocodile'
    def f(P):
        Q = P/L; X = np.abs(Q[..., 0]); Q = np.stack([X, Q[..., 1], Q[..., 2]], -1)
        if croc:
            up = join(taper(Q, -.02, .42, .50, .46, (.27, .62), (.27, .60), r=.03), taper(Q, .36, .99, .42, .27, (.29, .52), (.30, .42), r=.03), box(Q, (.0, -.93, .43), (.24, .16, .12), .04), k=.05)
            jaw = join(taper(Q, -.02, 1.0, .48, .25, (-.02, .11), (-.02, .08), r=.02), taper(Q, -.02, .20, .50, .46, (-.02, .40), (-.02, .20), r=.03), k=.04)
            eye = join(egg(Q, (.165, -.36, .605), (.070, .105, .068)), box(Q, (.168, -.35, .662), (.115, .19, .030), .012), k=.03); nose = egg(Q, (.065, -.95, .49), (.045, .055, .045)); F = join(up, jaw, eye, nose, k=.03)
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
        R_ = random.Random(5)
        for i in range(10):
            u = .34+.066*i; w_ = .21-.080*(u-.36)/.63
            for g_ in (-1, 1):
                for x, u_, z0, z1, r_, dn in ((w_-.022, u, .290, .195+.02*(i % 3), .026, 1), (w_-.030, u+.033, .095, .180-.02*(i % 2), .023, -1)):
                    fang(m, (g_*x*L, -u_*L, z0*L), r_*L, (z1-z0)*L, g_, R_)      # a tooth, and the gum it stands in
    if croc:                       # the roof of its mouth and its throat are dressed stone, ribbed across, without hide
        P, UV, C, N = m.parts['XanCarve'][0]; q = P.mean(1)/L; nz = N.mean(1)[:, 2]; ny = N.mean(1)[:, 1]; g = (nz < -.35) & (q[:, 2] > .20) & (q[:, 2] < .48) & (np.abs(q[:, 0]) < .24) | (ny < -.6) & (q[:, 2] > .09) & (q[:, 2] < .42) & (np.abs(q[:, 0]) < .25) & (q[:, 1] > -.40) | (np.abs(N.mean(1)[:, 0]) > .6) & (np.abs(q[:, 0]) < way[0]/L/2+.02 if way else False) & (q[:, 2] > .10)
        m.parts['XanCarve'][0] = (P[~g], UV[~g], C[~g], N[~g]); k_ = np.abs(N[g].mean(1)).argmax(1); W = P[g]; uv_ = np.where((k_ == 0)[:, None, None], W[..., [1, 2]], np.where((k_ == 1)[:, None, None], W[..., [0, 2]], W[..., [0, 1]]))/4; m.tris('XanInner', W, uv_, C[g]*.95, N[g])
        for i in range(17):                                      # its palate: ribs of cut stone side by side, each a little lower than the roof between them
            u = .352+.0362*i; w_ = .42-.17*(u-.36)/.63; zz = (.290 if u > .40 else .285)*L; w1_ = w_*L*.98; n_ = 1; w1_ += .5
            for j in range(n_): block(m, (w1_*((j+.5)/n_-.5), -u*L, zz-.085-.035*(i % 2)), (w1_/n_-.004, .0361*L, .16), None, .009, 'u', SLAB, R_.uniform(.60, .86), R_, .12)
            if i % 2 and u < .93:                                # every second one carries a line of signs overhead
                v0, v1, tall = look.BAND[('glyph', 'fret')[i//2 % 2]]; d_ = .0361*L*.40; k_ = tall/(2*d_)/4; x_ = (w_/2-.055)*L; z_ = zz-.085-.035-.012; m.quad('XanTrim', (-x_, -u*L-d_, z_), (-x_, -u*L+d_, z_), (x_, -u*L+d_, z_), (x_, -u*L-d_, z_), [(0, v0), (0, v1), (2*x_*k_, v1), (2*x_*k_, v0)], .82)
    if croc:                       # the corners of its jaws, where the two meet
        for g_ in (-1, 1):
            for j_ in range(4): block(m, (g_*(.205-.004*j_)*L, -.285*L, (.10+.050*j_)*L), (.10*L, .15*L, .050*L+.006), rot(g_*.06), .03, '', SLAB, R_.uniform(.7, .95), R_, .12)
    if croc:                       # a course of signs let into each side of the snout, and a key along the jaw
        for name, z0, z1, w0, w1, u0, u1, o in (('glyph', .345, .405, .42, .27, .42, .94, .014), ('fret', .035, .072, .48, .25, .10, .96, .010)):
            for g in (-1, 1):
                X = lambda u: g*((w0+(w1-w0)*((u-(.36 if name == 'glyph' else -.02))/(.63 if name == 'glyph' else 1.02)))/2+o)*L; q = [(X(u0), -u0*L, z0*L), (X(u1), -u1*L, z0*L), (X(u1), -u1*L, z1*L), (X(u0), -u0*L, z1*L)]; b0, b1, t = look.BAND[name]; k = t/((z1-z0)*L)/4*(u1-u0)*L; uv = [(0, b0), (k, b0), (k, b1), (0, b1)]; q, uv = (q, uv) if g < 0 else ([q[1], q[0], q[3], q[2]], [uv[0], uv[1], uv[2], uv[3]]); n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); q = q if n[0]*g > 0 else q[::-1]; m.quad('XanTrim', *q, uv if n[0]*g > 0 else uv[::-1], .95)
                for zz, up in ((z0, -1), (z1, 1)): e = [(X(u0), -u0*L, zz*L), (X(u1), -u1*L, zz*L), (X(u1)-g*.03*L, -u1*L, zz*L), (X(u0)-g*.03*L, -u0*L, zz*L)]; n = np.cross(np.subtract(e[1], e[0]), np.subtract(e[2], e[0])); m.quad(SLAB, *(e if n[2]*up > 0 else e[::-1]), None, .9 if up > 0 else .5)
    if way: w, z = way[0], .115*L; hull(m, [(x*b*L, -u*L, q*L) for x in (-1, 1) for u, t, b in ((0, .110, .235), (.99, .080, .122)) for q in (0, t)]);      # the whole jaw bears, not its middle alone: one walks between the teeth
    if way: m.solid((0, -.28*L, (z+way[1]+.62*L)/2), (.40*L, .56*L, .62*L-z-way[1])); [m.solid((s*(w/2+(.23*L-w/2)/2), -.33*L, .25*L), (.23*L-w/2, .5*L, .5*L)) for s in (-1, 1)]
    if not way: hull(m, [(x*L, -y*L, z*L) for x in (-.26, .26) for y, z in ((0, 0), (.95, 0), (0, .8), (.55, .8), (1., .6))])
    return weather(m, green=.40)


def fang(m, at, r, long, side, R):
    """A crocodile's tooth in one stone: it bends back and inward, its root is ridged, its edges are chipped, and it stands in a low swollen gum. long: up is positive, down negative."""
    n, k = 9, 17; t = np.linspace(0, 1, n); a = np.linspace(0, math.tau, k); up = np.sign(long); o = R.uniform(0, 6); lean = R.uniform(.8, 1.3); P, C = [], []
    for s in t:
        w = r*(1.02*(1-s)**.62*(1-.10*s)+.035)*(1+.06*math.sin(math.pi*min(s*3, 1))); ridge = (1-s)**1.3*.085; e = 1+ridge*np.cos(a*7+o)+.10*np.abs(np.cos(a))**9*(1-s*.4); c = np.array(at)+(-side*.34*r*lean*math.sin(s*1.9), .62*r*lean*s**1.7, long*s)
        P.append(np.stack([c[0]+w*.80*e*np.cos(a), c[1]+w*1.08*e*np.sin(a), 0*a+c[2]], -1)); C.append(np.clip((.66+.40*s)*(1+1.9*ridge*np.cos(a*7+o))*(1+.06*np.cos(3*a+9*s+o)), .3, 1.1))
    P, C = np.array(P), np.array(C); m.grid(SLAB, P, np.stack([np.tile(a/math.tau*r*6.3/4*2, (n, 1))+o, np.tile(t[:, None]*abs(long)/2, (1, k))], -1), C[..., None]*np.array((1.06, 1.02, .92)), flip=up < 0)
    b = np.linspace(0, math.tau, k); G, D = [], []
    for w, z, q in ((1.02, .46, .34), (1.20, .40, .62), (1.38, .20, .80), (1.52, -.04, .70), (1.56, -.26, .5)): e = 1+.10*np.cos(b*3+o)+.05*np.cos(b*5+2*o); G.append(np.stack([at[0]+r*w*.84*e*np.cos(b), at[1]+r*w*1.12*e*np.sin(b), at[2]+up*r*z*(1+.16*np.cos(b*2+o))], -1)); D.append(np.full(k, q)*(1+.10*np.cos(b*6+o)))
    G, D = np.array(G), np.array(D); m.grid('XanRock', G, np.stack([np.tile(b/2, (5, 1)), np.tile(np.linspace(0, .4, 5)[:, None], (1, k))], -1), D[..., None]*np.array((1., .93, .82)), flip=up > 0)


def rearing(k=1., col=1.):
    """A snake's neck and head that rears off a pier: it leaves the stone at the origin, rises over a metre in an S, spreads its hood and looks down along -y with its jaws open."""
    m = Mesh(); laid(m, 'cobra', k, col=col); return m


def serpent(h=3.66, w=.80, coils=2.6, tris=2700, seed=1, thick=1.62, low=1.75, rear=1.):
    """A pier with a serpent round it that rears its head off the stone. It bears weight as a pier of the same height does. thick: the body's; low: how far under the capital it leaves the pier; rear: the size of its neck and head."""
    from scipy.spatial import cKDTree
    t = np.linspace(0, 1, 420)
    # Stay seated even where the tail rounds a corner of the square shaft.
    # Slow the final turn and swing out into the rising neck.
    turn = np.maximum(0., t-.93)/.07
    a = -math.pi/2-math.tau*coils*(1-t-.035*(1-turn**2))
    face = .42*w/(np.cos(a)**8+np.sin(a)**8)**.125
    r = face + (.095*thick)*np.clip(t*3, 0, 1)**.7 - .035*np.exp(-t*22)
    r += turn**2*(.62*w-r)
    z = .525+(h-1.355-low)*(t+.022*np.sin(t*17+seed*2.)*np.minimum(1,t*10))
    C = np.column_stack((r*np.cos(a), r*np.sin(a), z))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    T = cKDTree(C)
    top = C[-1]
    def f(P):
        d, i = T.query(P.reshape(-1, 3), workers=4); q = t[i]; R = thick*(.012+.128*np.clip(q*2.4, 0, 1)**.7)*(1+.07*np.sin(q*31+seed))*(1-.18*turn[i]); body = (d-R).reshape(P.shape[:3]); n = np.max(np.abs(P[..., :2]), -1); core = np.maximum(n-w*.42+.006*np.cos(P[..., 2]*9), np.abs(P[..., 2]-h/2)-h/2+.55); return np.minimum(body, core)
    o = .15*(thick-1); m = sculpt(f, (-w*.95-o, -w*.95-o, .5), (w*.95+o, w*.95+o, h-.42), .036, tris, rough=.002, seed=seed)
    P, UV, C_, N = m.parts[SLAB][0]; mid = P.mean(1); d, i = T.query(mid); g = d < thick*(.016+.136*np.clip(t[i]*2.4, 0, 1)**.7)
    # Use a single scale coordinate for each shared vertex, including across
    # the inside bend. A frame chosen at the triangle centre tears the grain.
    _, k = T.query(P[g])
    tangent = np.gradient(C, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    radial = C * (1, 1, 0)
    radial -= tangent * np.sum(radial*tangent, axis=1, keepdims=True)
    radial /= np.linalg.norm(radial, axis=1, keepdims=True)
    side = np.cross(tangent, radial)
    offset = P[g]-C[k]
    along = s[k]+np.sum(offset*tangent[k], axis=-1)
    angle = np.arctan2(np.sum(offset*side[k], axis=-1), np.sum(offset*radial[k], axis=-1))
    angle = np.where((np.ptp(angle, axis=1)[:, None] > math.pi) & (angle < 0), angle+math.tau, angle)
    m.parts[SLAB][0] = (P[~g], UV[~g], C_[~g], N[~g])
    m._put('XanSnake', P[g], np.stack([along*.66, angle/math.tau], -1), C_[g]*1.06, N[g])
    m.add(rearing(rear), tuple(top+(0, .02, .02)))
    return _pier_ends(m, h, w, seed)


def serpent_stack(h=4.6, w=.85, coils=4.2, seed=1, rear=1.15, low=1.30):
    """A jointed pier. Flatten the weight-bearing turns at its foot, then
    lift a single open loop to the throat. Starts with a tail on the plinth."""
    m = Mesh()
    rng = random.Random(seed)
    lift = h-.83-low
    if lift < 1.45 or coils < 2:
        raise ValueError("stacked turns need a shaft over 1.45 m and at least two turns")
    for j in range(4):
        block(m, (0, 0, .525+j*(h-1.08)/4), (.83*w, .83*w, (h-1.08)/4+.002),
              None, .021, '', R=rng, rough=.033, tone=.82)
    t = np.linspace(0, 1, round(coils*34)+1)
    end = np.maximum(0., (t-.95)/.05)
    hand = (-1)**seed
    a = -math.pi/2-hand*math.tau*coils*(1-t-.025*(1-end**2))
    # Two flat turns seated on the plinth, one steep rising turn, then
    # a full neck. Each carver sets the turn and its cant differently.
    z = .585+(lift-.585)*(.155*t+.845*t**2.65)
    z += (.078*np.sin(a+seed)+.045*np.sin(a*1.33))*t*np.sin(math.pi*t)
    radius = np.interp(t,[0,.12,.27,.46,.66,.84,1],[.015,.054,.083,.129,.193,.248,.177])
    radius *= 1+.085*np.sin(18*t+seed)
    axis = w*.415/(np.cos(a)**6+np.sin(a)**6)**(1/6)
    axis += radius*.70-.025*np.exp(-30*t)+.039*np.sin(12*t+seed)*np.sin(math.pi*t)
    axis += end**2*(w*.62-axis)
    centre = np.stack([axis*np.cos(a), axis*np.sin(a), z], 1)
    tangent = np.gradient(centre, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    side = hand*np.cross(tangent, [0.,0.,1.])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    down = np.cross(tangent, side)
    b = np.linspace(0, math.tau, 15)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(centre, axis=0), axis=1))]
    stretch = np.clip((lift-.585)*(.155+2.24*t**1.65)/coils/(2*radius), .66, 1.)
    stretch += (1-stretch)*t**4
    surface = centre[:,None] + radius[:,None,None]*(
        side[:,None]*np.cos(b)[:,None]+(down*stretch[:,None])[:,None]*np.sin(b)[:,None])
    uv = np.stack(np.broadcast_arrays(arc[:,None]*.65, b/math.tau), -1)
    tint = (.94+.09*np.cos(b)-.13*np.sin(b))[None,:,None]*np.ones_like(surface)
    m.grid('XanSnake', surface, uv, tint)
    # Recessed stone eyes and carved belly shields on the hood.
    head = rearing()
    # Project the shields onto the actual throat triangles, keeping the
    # flanks buried and the centre a shallow, rounded plate.
    neck = np.concatenate([r[0] for r in head.merged().values()])
    def skin(x,z):
        p, q, r = neck.transpose(1,0,2)
        u, v = q-p, r-p
        det = u[:,0]*v[:,2]-v[:,0]*u[:,2]
        dx, dz = x[...,None]-p[:,0], z[...,None]-p[:,2]
        good = abs(det)>1e-10
        a = (dx*v[:,2]-dz*v[:,0])/np.where(good,det,1.)
        b = (dz*u[:,0]-dx*u[:,2])/np.where(good,det,1.)
        front = np.where(good & (a>=0) & (b>=0) & (a+b<=1),
                         p[:,1]+a*u[:,1]+b*v[:,1], np.inf)
        return front.min(axis=-1)
    for g in (-1,1):
        for x, size, tone in ((.145, (.032,.066,.044),.38), (.161,(.028,.039,.030),1.1),
                              (.184,(.008,.009,.021),.24)):
            u,v = np.meshgrid(np.linspace(0,math.tau,13),np.linspace(-math.pi/2,math.pi/2,7))
            xyz = np.stack([np.cos(v)*np.cos(u),np.cos(v)*np.sin(u),np.sin(v)],-1)
            xyz = xyz*size+(g*x,-.621,1.119)
            head.grid(SLAB,xyz, np.stack([u,v],-1)*.04,tone)
    for j in range(9):
        z0 = .205+j*.061
        s, t = np.meshgrid(np.linspace(-1,1,10),np.linspace(0,1,5))
        x = s*.107
        z = z0+t*.061+.023*s**2
        y = skin(x,z)+.014-(1-s**4)*.026*np.sin(t*math.pi)**.65
        P = np.stack([x,y,z], -1)
        head.grid(SLAB,P,P[...,[0,2]]*.42,.97)
    m.add(head, tuple(centre[-1]+(0,.02,.02)), scale=rear)
    return _pier_ends(m, h, w, seed)


def _pier_ends(m, h, w, seed):
    R = random.Random(seed)
    # Joint the lower plinth across the grain, with a continuous dark bed.
    block(m, (0, 0, .015), (w+.32, w+.32, .268), None, .026, 'd', R=R, tone=.48)
    for g in (-1, 1):
        block(m, (g*(w+.42)/4, 0, 0), ((w+.42)/2-.007, w+.42, .30),
              None, .038, 'd', R=R, rough=.20, tone=.87)
    for z0, o, q in ((.30, .24, .26), (h-.62, .10, .18), (h-.44, .28, .18), (h-.26, .48, .26)): block(m, (0, 0, z0), (w+o, w+o, q), None, .045, 'd' if z0 < h/2 else '', R=R, rough=.16)
    G4 = [np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1.]]) for c_, s_ in ((1, 0), (0, 1), (-1, 0), (0, -1))]; b = w*.42+.012
    for A in G4:                # signs cut in relief under the capital, a key over the foot
        for z0, hh, name in ((h-.99, .34, 'glyph'), (.60, .22, 'fret')):
            v0, v1, t_ = look.BAND[name]; kk = t_/(hh-.10)/4; m.quad(SLAB, *[A @ np.array(q) for q in ((-b, -b, z0), (b, -b, z0), (b, -b, z0+hh), (-b, -b, z0+hh))], None, .78); at = lambda x, z, o_, A=A, z0=z0: A @ np.array((x-b, -b-o_, z0+z)); k_ = 1. if name == 'glyph' else .38; raised(m, at, [(0, 2*b, 0, .05), (0, 2*b, hh-.05, hh)], .045*k_); n_ = 2 if name == 'glyph' else 3
            for i in range(n_):
                x0, x1 = 2*b*i/n_+.012, 2*b*(i+1)/n_-.012; e = .022; raised(m, at, [(x0, x1, .058, .058+e), (x0, x1, hh-.058-e, hh-.058), (x0, x0+e, .058+e, hh-.058-e), (x1-e, x1, .058+e, hh-.058-e)], .034*k_); c0, c1 = x0+2*e, x1-2*e; q0, q1 = .058+2*e, hh-.058-2*e
                if c1-c0 > .05 and q1-q0 > .03: raised(m, at, [(c0, c1, q0, (q0+q1)/2-.008), (c0+(c1-c0)*.35*(i % 2), c1-(c1-c0)*.35*((i+1) % 2), (q0+q1)/2+.008, q1)], .030)
    for points, _, colour, _ in m.parts[SLAB]:
        p = points.reshape(-1, 3)
        stain = np.clip(.55+noise(p, 5, seed)+.6*noise(p, 22, seed), 0, 1)
        stain *= np.clip(1.4-p[:, 2], 0, 1)
        colour *= 1-stain.reshape(points.shape[:2])[..., None]*(.50, .24, .62)
    m.solid((0, 0, h/2), (w*1.3, w*1.3, h))
    return weather(m)


def raised(m, at, rects, out, mat=SLAB, col=1.):
    """Bars that stand out of a flat ground. at(x, z, o): the point x along, z up and o out of it; rects: (x0, x1, z0, z1)."""
    for i, (x0, x1, z0, z1) in enumerate(rects):
        e = min(x1-x0, z1-z0)*.16; c = col*(.92+.07*(i*7 % 3)); I = [at(x0+e, z0+e, out), at(x1-e, z0+e, out), at(x1-e, z1-e, out), at(x0+e, z1-e, out)]; O = [at(x0, z0, 0), at(x1, z0, 0), at(x1, z1, 0), at(x0, z1, 0)]; m.quad(mat, *I, None, c)
        for j, t in enumerate((.45, .70, 1.05, .70)): k = (j+1) % 4; m.quad(mat, O[j], O[k], I[k], I[j], None, c*t)


def relief(m, name, origin, across, up, step=1):
    """Stone relief from the panel's chisel depths, edges bedded below
    the surrounding stone. Vectors from the bottom left span its face."""
    with np.load(MADE/'panels.npz') as panels:
        depth = panels[name][::step, ::step]
    x, z = np.asarray(across), np.asarray(up)
    normal = np.cross(x, z)
    normal = normal/np.linalg.norm(normal)
    a, b, c, d = look.PANEL[name]
    u, v = np.meshgrid(np.linspace(0, 1, depth.shape[1]), np.linspace(0, 1, depth.shape[0]))
    plane = origin+u[..., None]*x+v[..., None]*z
    high = depth*min(2.1, 2.4*np.linalg.norm(x))
    face = plane+normal*(high+.012)[..., None]
    colour = (.72+high*4.8)[..., None]*np.ones(3)
    m.grid('XanRelief', face, np.stack([a+(c-a)*u, b+(d-b)*v], -1), colour)
    for row in ((0, slice(None)), (slice(None), -1), (-1, slice(None, None, -1)), (slice(None, None, -1), 0)):
        rim = np.stack((plane[row]-.11*normal, face[row]))
        m.grid(SLAB, rim, np.stack((rim @ (x+z), rim @ normal), -1)*.25, .65)


def _pectoral(m, k):
    """Two arcs of overlapping pendants on a curved stone backing.
    The ends tuck under the shoulder ornaments, the centre clears the bowl."""
    def position(a, t, extra=0.):
        c = math.cos(a)
        return k*np.array(((.49+.21*t)*math.sin(a), .045-(.48+.16*t+extra)*c,
                          2.56-.08*c-t*(.16+.17*c)))
    angles = np.linspace(-1.48,1.48,33)
    def ribbon(lower, upper, offset, mat, v0, v1):
        faces = np.array([[position(a, t, offset) for a in angles] for t in (lower, upper)])
        m.grid(mat, faces, np.stack(np.meshgrid(np.linspace(0,1,len(angles)),(v0,v1)),-1), .9)
    ribbon(1., 0., 0., SLAB, .14, .25)
    v, v1, _ = look.BAND['eye']
    ribbon(.66, .14, .02, 'XanTrim', v, v1)
    for j, a in enumerate(np.linspace(-1.35,1.35,19)):
        for t, width, height in ((.98,.096,.11), (.12,.069,.061)):
            loc = position(a,t,.017)-np.array([0,0,k*height*.52])
            block(m, loc, (width*k,.12*k,height*k), rot(a), .018*k, '', R=random.Random(j),
                  rough=.04, tone=.96 if j%2 else .86)



    # Fluted vessel follows the bowl silhouette. Keep the lip and inner
    # wall continuous, with the fluting dying away towards the foot.
    theta = np.linspace(0,math.tau,97)
    profile = ((.16,1.58),(.29,1.61),(.41,1.68),(.52,1.78),(.58,1.89),
               (.61,1.99),(.62,2.044),(.653,2.06),(.655,2.124),(.63,2.15),
               (.53,2.15),(.509,2.12),(.483,1.98),(.39,1.885),(.22,1.79),(.0,1.75))
    r, z = np.array(profile).T
    radius = r[:,None]+.029*np.maximum(0,np.cos(theta*24))**.65*((z>1.60)&(z<2.04)&(np.arange(len(z))<7))[:,None]
    points = np.stack([radius*np.cos(theta),radius*np.sin(theta)-.9,np.broadcast_to(z[:,None],radius.shape)],-1)
    uv = np.stack(np.meshgrid(theta/math.tau,np.arange(len(z))*.022),-1)
    m.grid(SLAB,k*points,uv,.96)
    # Retaining blocks around the stepped headdress.
    for g in (-1,1):
        for j,(x,y,z,w,h) in enumerate(((.46,-.38,3.39,.13,.21),(.36,-.32,3.57,.12,.21),(.246,-.23,3.74,.11,.29))):
            block(m,k*np.array((g*x,y,z)),k*np.array((w,.135,h)),None,.017*k,'',R=random.Random(j))
    for i in range(-3,4):
        block(m,k*np.array((i*.11,-.378,3.42)),k*np.array((.086,.072,.128)),None,.012*k,'',R=random.Random(i))



def idol(h=5.2, pose='knees', lean=0., roll=0., cut=False):
    """A seated god of the old country on its own block, crocodile-faced, in a crown of steps. Its middle is the origin, it looks towards -y. pose: 'knees', 'bowl', 'votive' (with a pendant and folded kilt) or 'broken'. cut: carve the reverse and underside in relief. lean: radians it has tipped forward, roll: over to its left; a thrown one lies at 1.4."""
    m = Mesh(); k = h/4.02; laid(m, 'god_'+pose if pose in ('bowl', 'votive') else 'god_knees', k, below=.640 if pose == 'broken' else None)
    if pose == 'votive': _pectoral(m,k)
    if pose == 'broken': R = random.Random(int(h*10)); block(m, (0, .26*k, 2.36*k), (.92*k, .80*k, .30*k), None, .05, 'd', R=R, rough=.45); block(m, (.08*k, .22*k, 2.62*k), (.60*k, .52*k, .20*k), rot(.3, .12), .05, 'd', R=R, rough=.6)          # what is left of the neck
    # its crown, its block and the edges of its seat are flat dressed stone: laid on as such, with sheets of their own, so that they are crisp before the eye
    R_ = random.Random(f'crown{h}{pose}{roll}')
    def ring_(name, x0, x1, y0, y1, z0, z1, o=.004):
        v0, v1, tall = look.BAND[name]; q = tall/(z1-z0)/4; u = R_.random()
        for a_, b_ in (((x0, y0-o), (x1, y0-o)), ((x1+o, y0), (x1+o, y1)), ((x1, y1+o), (x0, y1+o)), ((x0-o, y1), (x0-o, y0))): l_ = math.hypot(b_[0]-a_[0], b_[1]-a_[1]); m.quad('XanTrim', (*a_, z0), (*b_, z0), (*b_, z1), (*a_, z1), [(u, v0), (u+l_*q, v0), (u+l_*q, v1), (u, v1)], .92); u += l_*q
    if pose != 'broken':
        for w_, d_, z_, h_, name in ((1.00, 1.04, 3.400, .180, 'fret'), (.82, .92, 3.578, .172, 'glyph'), (.60, .72, 3.748, .290, 'glyph')):
            block(m, (0, .14*k, z_*k), (w_*k, d_*k, h_*k), None, .016*k, '', R=R_, rough=.05, tone=R_.uniform(.84, .98)); e_ = .022*k; ring_(name, -w_*k/2+e_, w_*k/2-e_, .14*k-d_*k/2+e_, .14*k+d_*k/2-e_, z_*k+e_, (z_+h_)*k-e_, .0235*k)
        x0, y0, x1, y1 = look.PANEL['maze']; t_ = (3.748+.290)*k+.004; m.quad('XanRelief', (-.235*k, (.14-.29)*k, t_), (.235*k, (.14-.29)*k, t_), (.235*k, (.14+.29)*k, t_), (-.235*k, (.14+.29)*k, t_), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .95)
    block(m, (0, -.16*k, -.004*k), (2.15*k, 2.35*k, .285*k), None, .024*k, '', R=R_, rough=.04, tone=.94); ring_('glyph', -1.075*k+.02, 1.075*k-.02, (-.16-1.175)*k+.02, (-.16+1.175)*k-.02, .035*k, .240*k, .0225)
    # the slab at its back is dressed stone too, with a guardian on the side nobody was meant to see and signs down its edges
    block(m, (0, .825*k, .27*k), (2.12*k, .41*k, 2.585*k), None, .022*k, 'd', R=R_, rough=.04, tone=.96); yb = (.825+.205)*k+.010
    for q_, (n_, xa, xb, za, zb) in enumerate((('serpent', -.50, .50, .62, 2.56), ('keeper', -.96, -.54, 1.62, 2.56), ('tree', .54, .96, 1.62, 2.56), ('tree', -.96, -.54, .62, 1.56), ('keeper', .54, .96, .62, 1.56))):
        if cut:
            relief(m, n_, (xb*k, yb, za*k), ((xa-xb)*k, 0, 0), (0, 0, (zb-za)*k), 1 if not q_ else 2)
            continue
        x0, y0, x1, y1 = look.PANEL[n_]; m.quad('XanRelief', (xb*k, yb, za*k), (xa*k, yb, za*k), (xa*k, yb, zb*k), (xb*k, yb, zb*k), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .95)
    for g_ in (-1, 1):
        v0, v1, tall = look.BAND['glyph']; q_ = tall/(.30*k)/4; X_ = g_*(1.06*k+.010); ya, yb_ = (.825-.15)*k, (.825+.15)*k; l_ = 2.0*k; e_ = [(X_, ya, .5*k), (X_, yb_, .5*k), (X_, yb_, .5*k+l_), (X_, ya, .5*k+l_)]; uv_ = [(0, v0), (0, v1), (l_*q_, v1), (l_*q_, v0)]; m.quad('XanTrim', *(e_ if g_ > 0 else [e_[1], e_[0], e_[3], e_[2]]), uv_ if g_ > 0 else [uv_[1], uv_[0], uv_[3], uv_[2]], .92)
    if abs(lean) > .5 or abs(roll) > .5:          # thrown down, it shows the underside of its block: that is cut with a guardian too
        x0, y0, x1, y1 = look.PANEL[('keeper', 'serpent', 'tree')[int(h*10) % 3]]; lo, hi = m.bounds(); c_ = (lo[1]+hi[1])/2; w_, d_ = .80*(hi[0]-lo[0])/2*.92, .80*(hi[1]-lo[1])/2; names = ('keeper', 'serpent', 'tree', 'maze'); gap = .025
        for q_, (ax, ay) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))):
            x0, y0, x1, y1 = look.PANEL[names[(q_+int(h*10)) % 4]]; X_ = sorted((ax*gap, ax*w_)); Y_ = sorted((ay*gap, ay*d_))
            if cut:
                relief(m, names[(q_+int(h*10)) % 4], (X_[0], c_+Y_[1], lo[2]-.012),
                       (X_[1]-X_[0], 0, 0), (0, Y_[0]-Y_[1], 0), 2)
                continue
            m.quad('XanRelief', *[(x, c_+y, lo[2]-.012) for x, y in ((X_[0], Y_[1]), (X_[1], Y_[1]), (X_[1], Y_[0]), (X_[0], Y_[0]))], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .9)
    A = np.array([[1, 0, 0], [0, math.cos(lean), -math.sin(lean)], [0, math.sin(lean), math.cos(lean)]]) @ np.array([[math.cos(roll), 0, math.sin(roll)], [0, 1, 0], [-math.sin(roll), 0, math.cos(roll)]])
    for rows in m.parts.values():
        for i, (P, UV, C, N) in enumerate(rows): rows[i] = (P @ A.T, UV, C, N @ A.T)
    for x, y, z in ((.27, (-.35, .25), (0, .26)), (.27, (-.18, .25), (.26, .66)), (.18, (-.30, .12), (.66, .98)))[:2 if pose == 'broken' else 3]: hull(m, np.array([(i*x*h, j*h, q*h) for i in (-1, 1) for j in y for q in z]) @ A.T)
    return weather(m, foot=min(0., (m.bounds()[0][2])), damp=1.2, green=.42)


PIECES = {f.__name__: f for f in (head, serpent, idol, rearing, little, faces)}
