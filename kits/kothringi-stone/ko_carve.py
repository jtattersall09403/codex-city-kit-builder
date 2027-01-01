"""Figures and faces that the Kothringi carved out of the rock where it stood: grown from soft solids, so one function gives any pose, any state of wear
and any depth in the wall. Needs scikit-image and fast-simplification."""
import functools
import math

import numpy as np

from ko_base import MOON, STONE, Mesh, wave  # noqa: F401


def _cap(P, a, b, r0, r1=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b-a
    t = np.clip(((P-a)@d)/(d@d), 0, 1)
    return np.linalg.norm(P-a-t[..., None]*d, axis=-1)-(r0+((r0 if r1 is None else r1)-r0)*t)


def _egg(P, c, r):
    q = (P-np.asarray(c, float))/np.asarray(r, float)
    k = np.linalg.norm(q, axis=-1)
    return (k-1)*min(r)


def _join(a, b, k=.05):
    h = np.clip(.5+.5*(b-a)/k, 0, 1)
    return b*(1-h)+a*h-k*h*(1-h)


def _head(P, c=(0, 0, 0), s=1., turn=0., nod=0., hair="bun", eyes=True, beard=False):
    """A calm long face, 0.24 high at s = 1, looking toward -y."""
    Q = (P-np.asarray(c, float))/s
    ct, st, cn, sn = math.cos(turn), math.sin(turn), math.cos(nod), math.sin(nod)
    Q = Q @ np.array([[ct, -st, 0], [st, ct, 0], [0, 0, 1]])
    Q = Q @ np.array([[1, 0, 0], [0, cn, -sn], [0, sn, cn]])
    X = np.concatenate([np.abs(Q[..., :1]), Q[..., 1:]], -1)
    d = _join(_egg(Q, (0, .012, .032), (.077, .096, .093)), _egg(Q, (0, -.020, -.046), (.053, .066, .066)), .045)
    d = _join(d, _egg(X, (.041, -.056, -.004), (.024, .022, .018)), .030)                          # cheekbones
    d = _join(d, _cap(X, (.006, -.0865, .034), (.036, -.0825, .039), .0080, .0085), .012)          # brows
    d = _join(d, _cap(X, (.036, -.0825, .039), (.062, -.056, .030), .0085, .006), .012)
    d = -_join(-d, _egg(X, (.031, -.094, .016), (.021, .015, .013)), .010)                         # sockets
    if eyes:
        d = _join(d, _egg(X, (.031, -.0745, .0145), (.0150, .0120, .0100)), .003)
        d = _join(d, _cap(X, (.019, -.0850, .0130), (.044, -.0790, .0135), .0022, .0018), .002)     # a shut lid's edge
    n_ = _join(_cap(Q, (0, -.0860, .030), (0, -.1010, -.010), .0062, .0085), _egg(Q, (0, -.1040, -.0155), (.0100, .0095, .0080)), .008)
    d = _join(d, _join(n_, _egg(X, (.0105, -.0945, -.0175), (.0062, .0080, .0058)), .005), .009)      # nose
    d = _join(d, _egg(Q, (0, -.082, -.046), (.026, .012, .018)), .014)                             # the mouth's swell, and two lips on it
    d = _join(d, _cap(X, (.003, -.0925, -.0405), (.021, -.0835, -.0450), .0052, .0024), .0025)
    d = _join(d, _cap(X, (0, -.0920, -.0515), (.017, -.0845, -.0490), .0060, .0028), .0025)
    d = _join(d, _egg(Q, (0, -.0745, -.084), (.021, .018, .016)), .022)                            # chin
    d = _join(d, _egg(X, (.078, .010, .010), (.010, .020, .031)), .010)                            # ears
    if hair:
        r = 1+.035*np.sin(np.arctan2(Q[..., 0], Q[..., 2])*26)
        cap = np.maximum(_egg(Q, (0, .020, .046), (.092, .106, .104))+.004*(r-1)*30, -(Q[..., 1]+.055+.6*np.maximum(.075-Q[..., 2], -.03)))
        d = _join(d, cap, .008)
        if hair == "bun":
            d = _join(d, _egg(Q, (0, .118, .075), (.048, .042, .045)), .02)
        if hair == "long":
            d = _join(d, np.maximum(_egg(Q, (0, .060, -.06), (.100, .070, .19)), -(Q[..., 1]-.01)), .03)
    if beard:
        d = _join(d, _egg(Q, (0, -.060, -.115), (.040, .035, .065))+.004*np.sin(Q[..., 0]*170), .02)
    return d*s


def _hewn(P, c, r, seed, n=34):
    """A block as the pick left it: flat facets about a middle, each with the strokes of the chisel across it."""
    g = np.random.default_rng(seed+40)
    D = g.normal(size=(n, 3))
    D /= np.linalg.norm(D, axis=1)[:, None]
    r = np.asarray(r, float)
    Q = (P-np.asarray(c, float))/r
    best, at = np.full(P.shape[:-1], -9.), np.zeros(P.shape[:-1], int)
    for i, k in enumerate(D):
        v = Q@k-g.uniform(.72, 1.)
        at = np.where(v > best, i, at)
        best = np.maximum(best, v)
    A = np.cross(D, [.3, .2, 1.])
    A /= np.linalg.norm(A, axis=1)[:, None]
    return best*min(r)+.0045*np.sin((P*A[at]).sum(-1)*80+3*wave(P, .35, seed))*(.5+.5*wave(P, .5, seed+9))


def _hand(P, h, to, s):
    """A hand at h that points along `to`: a flat palm, four fingers together and a thumb."""
    f = np.asarray(to, float)/np.linalg.norm(to)
    x = np.cross(f, (0, -.5, 1.))
    x /= np.linalg.norm(x)
    y = np.cross(x, f)
    q = np.stack([(P-h)@x, (P-h)@f, (P-h)@y], -1)
    d = _egg(q, (0, .035, 0), (.044, .058, .022))
    for i in range(4):
        u = -.033+.022*i
        d = _join(d, _cap(q, (u, .07, 0), (u*1.1, .145+.018*(i in (1, 2)), -.012), .0125, .010), .006)
    return _join(d, _cap(q, (s*.034, .02, 0), (s*.072, .075, -.01), .014, .011), .012)


def _body(P, pose, seated=False, drum=False, book=False, head=True):
    """A robed figure 1.75 high standing at the origin, looking toward -y. pose: hands left and right as points."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    fold = .024*np.sin(np.arctan2(x, -y)*13+2.2*np.sin(z*3.))*np.clip((1.12-z)/.5, 0, 1)
    if seated:
        d = _join(_cap(P, (0, .05, .52), (0, .03, 1.20), .185, .160), _cap(P, (-.11, .02, .55), (-.13, -.42, .56), .125, .10), .07)
        d = _join(d, _cap(P, (.11, .02, .55), (.13, -.42, .56), .125, .10), .06)
        d = _join(d, _cap(P, (0, -.43, .50), (0, -.47, .05), .20, .25)+fold, .08)
        d = _join(d, np.maximum(np.maximum(np.abs(x)-.36, np.abs(y-.10)-.33), np.abs(z-.22)-.23)-.02, .02)
        dz = -.02
    else:
        d = _join(_cap(P, (0, .02, .02), (0, .0, .86), .27, .165)+fold, _cap(P, (0, .0, .86), (0, .015, 1.24), .150, .165), .08)
        dz = 0.
    for s in (-1, 1):
        sh = np.array([s*.185, .02, 1.33+dz])
        h = np.asarray(pose["r" if s > 0 else "l"], float)
        mid = (sh+h)/2
        L = np.linalg.norm(h-sh)
        out = np.array([s*.6, .5, -.55])
        e = mid+out/np.linalg.norm(out)*math.sqrt(max(.30**2-(L/2)**2, .0004))
        d = _join(d, _cap(P, sh, e, .072, .056), .05)
        d = _join(d, _cap(P, e, h, .060, .040)+.0035*np.sin(z*92+3*x), .03)
        d = _join(d, _hand(P, h, pose.get("to", h-e), -s), .02)
    d = _join(d, _cap(P, (0, .02, 1.33+dz), (0, .0, 1.50+dz), .060, .052), .05)
    d = _join(d, _cap(P, (-.15, .02, 1.34+dz), (.15, .02, 1.34+dz), .075), .05)
    if head:
        d = _join(d, _head(P, (0, -.02, 1.63+dz), 1.22, pose.get("turn", 0.), pose.get("nod", 0.), pose.get("hair", "bun"), beard=pose.get("beard", False)), .015)
    if drum:
        d = np.minimum(d, np.maximum(np.linalg.norm(P[..., :2]-[0, -.36], axis=-1)-.24-.03*np.abs(z-.98)/.2, np.abs(z-.98)-.17)-.01)
    if book:
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x)-.20, np.abs(y+.30)-.14), np.abs(z-.70-.10*np.abs(x))-.022)-.006)
    return d


POSES = dict(
    reaching=dict(l=(-.42, -.40, 1.42), r=(.40, -.36, 1.52), turn=.3, hair="long"), praying=dict(l=(-.03, -.34, 1.22), r=(.03, -.34, 1.22), nod=.25, hair="bun"),
    drummer=dict(l=(-.15, -.36, 1.17), r=(.14, -.36, 1.17), nod=.2, hair="long", beard=True), mason=dict(l=(-.16, -.42, 1.12), r=(.34, -.20, 1.50), turn=-.25, hair=None, beard=True),
    singer=dict(l=(-.12, -.26, 1.05), r=(.12, -.20, 1.30), nod=-.28, hair="bun"), listening=dict(l=(-.15, -.10, 1.60), r=(.10, -.28, 1.02), turn=.45, hair="long"),
    reader=dict(l=(-.13, -.30, .73), r=(.13, -.30, .73), nod=.38, hair="bun"), sleeper=dict(l=(-.05, -.185, 1.13), r=(.05, -.20, 1.05), nod=-.12, hair="long", to=(0, -.05, -1.)))


@functools.lru_cache(None)
def _cut(kind, pose, step, tris, rock, wear, seed):
    """Triangles, normals and unworked-ness of a carving, once for each."""
    from skimage.measure import marching_cubes
    import fast_simplification as fs
    lo, hi = {"figure": ((-.84, -.80, -.05), (.84, .58, 2.0)), "face": ((-.13, -.15, -.17), (.13, .12, .17)), "head": ((-.24, -.26, -.26), (.24, .26, .22))}[kind]
    ax = [np.arange(a, b+step, step) for a, b in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    if kind == "figure":
        q = POSES[pose]
        d = _body(P, q, pose == "reader", pose == "drummer", pose == "reader", False)
        if rock:                                      # what the chisel has not freed: rough stone to the waist, and behind the back
            r = np.minimum(_hewn(P, (0, .50, .80), (.84, .36, 1.22), seed), _hewn(P, (0, .16, rock*.2), (.66, .56, rock*.95), seed+1))+.012*wave(P, .3, seed)
            d = _join(d, np.maximum(r, np.maximum(np.abs(P[..., 0])-.82, P[..., 1]-.5)), .018)
    elif kind == "head":                              # a figure's own head, cut at a third of the robe's step: a face is what the eye goes to
        q = POSES[pose]
        d = _head(P, (0, 0, 0), 1.22, q.get("turn", 0.), q.get("nod", 0.), q.get("hair", "bun"), beard=q.get("beard", False))
        d = _join(d, _cap(P, (0, .04, -.30), (0, .02, -.08), .064, .056), .03)
    else:
        d = _head(P, hair=pose if pose in ("bun", "long") else None, beard=pose == "beard", eyes=wear < .8)
        d = np.maximum(d, P[..., 1]-.06)
    d = d+wear*.010*(1+wave(P, .06 if kind != "figure" else .2, seed+3))
    if wear > .3:
        from scipy.ndimage import gaussian_filter
        d = gaussian_filter(d, wear*(.004 if kind != "figure" else .012)/step)
    edge = np.zeros(d.shape, bool)
    edge[[0, -1]] = edge[:, [0, -1]] = edge[:, :, [0, -1]] = True
    d = np.where(edge, np.maximum(d, step*.5), d)
    V, T, *_ = marching_cubes(d.astype("f4"), 0., spacing=(step,)*3)
    V = V+[a[0] for a in ax]
    v, t = fs.simplify(V.astype("f4"), T.astype("i4"), target_reduction=max(0., 1-tris/len(T)), agg=5)
    v = np.asarray(v, float)
    n = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]])
    if (n*(v[t].mean(1)-v.mean(0))).sum() < 0:
        t, n = t[:, ::-1], -n
    N = np.zeros_like(v)
    for k in range(3):
        np.add.at(N, t[:, k], n)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    from scipy.ndimage import map_coordinates                    # how open each place lies, read from the solid itself: hollows are dark, brows and folds catch the light
    o = 0.
    for r in ((.006, .016) if kind != "figure" else (.03, .07)):
        q = (v+N*r-[a[0] for a in ax])/step
        o = o+np.clip(map_coordinates(d, q.T, order=1, mode="nearest")/r, 0, 1)/2
    return v[t], N[t], o[t]


def _lay(m, P, N, mat, scale, dark, o=1.):
    n = np.abs(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])).argmax(1)
    uv = np.stack([np.take_along_axis(P, np.array([1, 0, 0])[n][:, None, None].repeat(3, 1), 2)[..., 0], np.take_along_axis(P, np.array([2, 2, 1])[n][:, None, None].repeat(3, 1), 2)[..., 0]], -1)/4*1.6
    c = np.clip(.80+.24*N[..., 2]-.16*np.clip(N[..., 1], 0, 1), .35, 1.)*dark*(.34+.66*np.asarray(o)**1.2)
    m.tris(mat, P*scale, uv*scale, np.repeat(c[..., None], 3, -1), N)


def figure(pose="praying", rock=.95, wear=.15, tris=4200, seed=0, scale=1.25, mat=MOON):
    """A moonstone figure, 1.95 high at this scale. rock: how high the unworked stone still holds it, 0 for one that stands free (`reader` sits, a book in her lap)."""
    m = Mesh()
    P, N, O = _cut("figure", pose, .013, round(tris*.72), rock, wear, seed)
    _lay(m, P, N, mat, scale, 1., O)
    P, N, O = _cut("head", pose, .0075, round(tris*.28), 0., min(wear, .25), seed)
    _lay(m, P+[0, -.02, 1.63-(.02 if pose == "reader" else 0)], N, mat, scale, 1., O)
    m.hull([(x*scale, y*scale, z*scale) for x in (-.32, .32) for y in (-.42, .3) for z in (0, 1.75)])
    return m


def face(kind="long", wear=.2, size=1.1, tris=1500, seed=0, mat=STONE):
    """A face cut in a wall, `size` high, standing out toward -y from a wall at y = 0. kind: bun, long, beard or bald. wear: .1 sharp, .5 rained on, .9 nearly gone."""
    m = Mesh()
    P, N, O = _cut("face", kind, .0055, tris, 0., wear, seed)
    k = size/.26
    _lay(m, P-[0, .03, 0], N, mat, k, .96, O)
    m.hull(((P-[0, .03, 0])*k).reshape(-1, 3)[::97])
    return m


def face_stone(h=2.3, kind="long", wear=.45, seed=0):
    """A standing block of living rock with one face cut in it, looking to -y: what stands at a tomb's way or lines a quarry's wall. Its foot is z = 0."""
    from ko_base import ROCK, STONE, cuboid, stones, tone
    import ko_stone as K
    m, g = Mesh(), np.random.default_rng(seed)
    w = h*.56
    stones(m, [cuboid((0, .30, -.3), (w, .74, h*.62+.3), 0, top=.97), cuboid((.02, .32, h*.60), (w*.93, .66, h*.40), .02, top=.78)], STONE, tone(g, 2, .84, .94), .09, .03, g)
    m.add(face(kind, wear, h*.52, 1700, seed), (0, -.03, h*.56))
    m.hull([(x, y, z) for x in (-w/2, w/2) for y in (-.12, .66) for z in (0, h)])
    return m


def effigy(L=1.95, tris=6400, wear=.08, seed=0, mat=STONE):
    """A knight asleep on a coffin's lid, along x with the head at -x, hands on the hilt of a sword that lies down the body: cut from the lid's own stone, .30 high. Its bed is z = 0."""
    from ko_base import cuboid, stones
    m, k = Mesh(), L/1.86
    B, HD = _cut("figure", "sleeper", .017, round(tris*.62), 0., wear, seed), _cut("head", "sleeper", .0075, round(tris*.38), 0., wear, seed)
    for (P, N, O), up in ((B, 0.), (HD, 1.63)):
        P = P+[0, -.02 if up else 0., up]
        keep = P[..., 1].min(1) < .10
        P, N, O = P[keep], N[keep], O[keep]
        R = np.array([[0, 0, -1.], [1, 0, 0], [0, -1, 0]])              # she stood looking to -y: now looks up, head to -x
        Q = P @ R.T*k
        _lay(m, Q+[L/2-.03, 0, .10+(.055 if up else 0.)], N @ R.T, mat, 1., .97, O)
    stones(m, [cuboid((.26, 0, .24), (1.15, .075, .035), 0), cuboid((-.33, 0, .245), (.05, .30, .045), 0), cuboid((-.46, 0, .25), (.22, .045, .045), 0), cuboid((-L/2+.19, 0, -.01), (.36, .56, .10), 0)], mat, .95, .012, .003)
    return m
