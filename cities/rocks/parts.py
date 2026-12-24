"""The family of parts every country's kit has, made from the country's own character: `family(K)` gives {name: Mesh}.

K is a `Kind` (countries.py): the character of its cliffs, of its banks and of its caps, its tints, and what grows on it.
Every piece: x along, -y out toward whoever looks at it, z = 0 the ground line, `seat` how deep it goes below.
"""
from dataclasses import dataclass, replace
from math import atan2, cos, pi, radians, sin
import numpy as np
import scene                                        # noqa: F401  (puts kits/core on the path)
from lite import cliff
from lite.cliff import Country, boulder, card, ease, lay, run, stand, tube
from lite.mesh import Mesh
from lite.rock import _noise


@dataclass(frozen=True)
class Kind:
    id: str                                         # rocks-mesa
    word: str                                       # Mesa: in every model's name
    cliff: Country
    bank: Country
    cap: Country
    tint: object
    bank_tint: object = None
    turfed: bool = True                             # do caps and bank tops wear turf
    fringe: float = 1.                              # how much of a lip hangs with turf
    rubble: str = 'rubble'                          # the row its scree lies in
    grit: tuple = (1., 1., 1.)                      # and what that is tinted by
    talus: dict = None                              # how its blocks break
    stack: bool = False
    has: tuple = ('cliff', 'cap', 'foot', 'loose', 'bank', 'made', 'way', 'hollow')
    grow: object = None                             # grow(K, name, mesh, g): what lives on a face
    shape: object = None                            # shape of a cliff run, seeded
    tile: tuple = None
    bank_tile: tuple = None
    heights: tuple = (('08', .8), ('15', 1.5), ('30', 3.))      # its banks
    skip: tuple = ()                                # parts of the family this country does not have
    extra: dict = None                              # {name: f(K, seed)}: what no other country has
    roots: tuple = ()                               # (a metre, longest, thickest): the mat of roots that binds the lip of its banks
    earth: tuple = None                             # its bank is earth: what trodden ground of it is tinted by
    out: float = .55                                # how far its cap stands out over the face
    crag: dict = None                               # how its outcrops break, where that is not as its cliffs do
    thick: float = 1.1                              # and how thick it is
    cap_tint: object = None                         # where the hard cap is another rock than the cliff
    limit: int = 1500                               # triangles of bare rock in a run, where more grows on it


def fringe(K, m, g, share, along=None, z=0., col=None, deep=1.):
    """Turf hanging over the edge the mesh has kept in `face`: cards of about .9 m, uneven, each tipped its own way."""
    col = np.array(K.bank.turf) * (.80, .88, .80) if col is None else col; V, P = m.face; row = m.lip if along is None else along; s = V[row, :, 0]; x = s.min()
    top = np.full(V.shape[1], row)
    while x < s.max() - .3:
        w = g.uniform(.6, 1.15); x1 = min(x + w, s.max())
        if g.random() < share:
            i, j = (int(np.abs(s - q).argmin()) for q in (x - .04, x1 + .04)); a, b = P[top[i], i].copy(), P[top[j], j].copy()
            if abs(a[2] - b[2]) < .5 and np.linalg.norm(a - b) < 1.7 and min(a[2], b[2]) > z + .1:
                n = np.array((b[1] - a[1], a[0] - b[0], 0)); n /= max(np.linalg.norm(n), 1e-9); a += n * .03; b += n * .03; a[2] += .05; b[2] += .05; l = g.uniform(.26, .5) * deep
                card(m, a, b, n * g.uniform(.03, .14) + (0, 0, -l), row='fringe', bow=.03, slide=g.uniform(0, 4), col=np.array(col) * g.uniform(.75, 1.), N=(*(n[:2] * .6), .8))
        x = x1 - .02
    return m


def chunk(K, seed, size, tris=34, tint=None):
    """A small block for a heap: planes only."""
    return boulder(K.cliff, seed, size, tris=int(tris * K.limit / 1500), **{**dict(worn=.06, sides=4, flat=.66), **(K.talus or {}), 'beds': False, 'joints': 0}, tint=tint or K.tint)


def put(m, q, at, yaw=0., scale=1., hull=True, tip=(0., 0.)):
    n = len(m.hulls); m.add(q, at, yaw, scale)
    if not hull: del m.hulls[n:]
    return m


def fan(K, seed, length, high, out, tris=170, blocks=9, size=(.35, 1.1), row=None, col=None, ground=None):
    """What has fallen and lies against the foot: a cone of rubble with whole blocks in it. Its back stands 0.6 m inside the face."""
    g = np.random.default_rng(seed); nx, ny = max(12, round(length / .3)), 14; x = np.linspace(0, length, nx); t = np.linspace(0, 1, ny); X, T = np.meshgrid(x, t); peak = np.sin(pi * np.clip(x / length, 0, 1)) ** .7 * (.75 + .5 * _noise(np.stack((x, 0 * x, 0 * x), -1), seed, 3.2, 3)); peak = np.maximum(peak, 0); reach = out * (.35 + .65 * np.clip(peak, 0, 1.1))
    d = -.6 + T * (reach + .6 + .5); Z = high * peak * np.clip(1 - np.maximum(d, 0) / np.maximum(reach, .2), 0, 1) ** 1.25; P = np.stack((X, -d, Z), -1); Z = Z + .13 * _noise(P, seed + 1, 1.3, 3) * np.clip(Z / .3, 0, 1); edge = np.minimum(np.minimum(X, length - X) / .8, (1 - T) * 5); Z = Z - .42 * (1 - ease(edge)); P[..., 2] = Z
    V = P.reshape(-1, 3); F = cliff.grid(ny, nx); F = F[:, ::-1] if np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]])[2] < 0 else F; v, f = cliff.simplify(V, F, tris); N, u = cliff.normals(v, f, .3); m = Mesh(); p = v[f]
    tone = .95 + .18 * _noise(p, seed + 3, 2.2, 3) - .20 * np.clip(.25 - p[..., 2], 0, .3) / .3; lay(m, row or K.rubble, p, p[..., 0] + seed % 4, -p[..., 1] * 1.12, np.clip(tone[..., None] * np.array(col or K.grit), .05, 1), N)
    from scipy.spatial import cKDTree
    kt = cKDTree(V[:, :2])
    for i in range(blocks):
        s = size[0] * (size[1] / size[0]) ** (g.random() ** 1.6); px, q = g.uniform(.12, .88) * length, g.uniform(.1, 1.) ** .8; j = int(px / length * (nx - 1)); py = -q * reach[j]; pz = float(V[kt.query((px, py))[1], 2]); put(m, chunk(K, seed * 31 + i, s, tris=int(24 + 26 * s)), (px, py, pz - .12 * s), g.uniform(0, 6.28), hull=s > .45)
    m.far = Mesh(); vv, ff = cliff.simplify(V, F, 36); NN, _ = cliff.normals(vv, ff, .3); q = vv[ff]; lay(m.far, row or K.rubble, q, q[..., 0], -q[..., 1], np.broadcast_to(.8 * np.array(col or K.grit), q.shape), NN, fold=False)
    for a in range(0, nx - 1, max(1, nx // max(2, round(length / 2)))):
        b = min(nx - 1, a + max(1, nx // max(2, round(length / 2)))); q = P[::3, [a, (a + b) // 2, b]].reshape(-1, 3); m.hull(np.concatenate((q, q - (0, 0, .5))))
    m.seat = .4; m.high = float(V[:, 2].max()); m.ends = []; return m


def slab(K, seed, w, d, h, tris, tip=(0, 0), top=.03, tint=None, cover=False, C=None):
    """Rock flat enough to stand on: a low `stand` with a level top."""
    C = C or K.cliff; C = replace(C, rough=(top, C.rough[1]), foot=(.12, .4), notch=(), hard=(), seam=(C.seam[0], C.seam[1] * .6), chip=C.chip * .6, sway=.1)
    m = stand(C, seed, (w / 2, d / 2), h, sides=7, taper=.06, crown=.02, square=.7, tris=tris, tint=tint or K.tint, cover=cover, seat=.9); return m


def bank(K, seed, length, high, joined=False, turn=0, bare=None, **more):
    B = K.bank; g = np.random.default_rng(seed); k = min(1.6, length * .34); a = dict(fall=(0, 0) if joined or turn else (k, k), seat=.7, back=1.8, tris=int(np.clip((length or 3.2) * (high + 1.) * 13 + 60, 130, 900)), cover=K.turfed, tint=K.bank_tint or K.tint, h=.075 if high < 2 else .09, tile=K.bank_tile, solid=.5, most=20)
    B = replace(B, lean=B.lean, foot=(B.foot[0] * min(1, high / 1.5), B.foot[1] * min(1., high / 1.5)), top=min(B.top, .12 * high)); m = run(B, seed, length, high, turn=turn, radius=3., **{**a, **more})
    if K.fringe and K.turfed: fringe(K, m, g, K.fringe, deep=min(1., .45 + .5 * high))
    if K.roots: rooted(K, m, g, bare=bare)
    if K.grow: K.grow(K, 'bank', m, g)
    return m


def rooted(K, m, g, thick=1., bare=None):
    """The mat that holds a lip together: roots come out under the turf, hang, cross each other, and some find the ground again."""
    V, P = m.face; many, long, r = K.roots; L = float(np.ptp(V[0, :, 0])); step = L / (P.shape[1] - 1); low = V[: m.lip, :, 2]
    for i in range(int(L * many * thick)):
        x = g.uniform(.15, L - .15)
        if bare and bare[0] < x < bare[1]: continue
        j = int(np.clip(x / step, 2, P.shape[1] - 3)); top = P[m.lip, j]
        if top[2] < .25: continue
        l = min(top[2] + .15, long * g.uniform(.35, 1.) ** 1.3); big = g.random() < .25; e = P[m.lip, min(j + 2, P.shape[1] - 1)] - P[m.lip, j - 2]; e[2] = 0; e /= max(np.linalg.norm(e), 1e-6); n = np.array((e[1], -e[0], 0)); w = g.normal(0, .35) * l; pts = [top - n * .12 - (0, 0, .10), top + n * .07 - (0, 0, .12 + .1 * l)]
        for f in (.45, .75, 1.):
            q = int(np.clip(j + w * f / step, 1, P.shape[1] - 2)); k = int(np.abs(low[:, q] - (top[2] - f * l)).argmin()); a = P[k, q]; pts.append(a + n * (.05 + g.uniform(0, .05)) + (0, 0, 0))
        R = r * g.uniform(.45, .8) * (1.9 if big else 1); cliff.tube(m, np.array(pts), np.array((1.1, 1., .8, .55, .25)) * R, 5 if big else 4, np.linspace(.85, .55, 5) * g.uniform(.8, 1.1), slide=g.uniform(0, 4))
    return m


def wood(g, base=.9): return float(base * g.uniform(.72, 1.05))


def stakes(m, g, length, high, gap=.62, y=-.12, over=.3, r=.055, lean=.12, sunk=.8):
    """Crooked poles driven in by hand: none is upright, no two are as tall, and the heads are split by the mallet."""
    x = g.uniform(.1, .25)
    while x < length - .05:
        t = high + g.uniform(.1, .1 + over); a = g.normal(0, lean, 2); k = r * g.uniform(.8, 1.3); w = np.cumsum(g.normal(0, .025, (4, 2)), 0); z = np.array((-sunk, high * .3, high * .75, t)); tube(m, np.stack((x + a[0] * z / max(t, 1) + w[:, 0], y - .05 - .10 * abs(a[1]) + .10 * z / max(high, .5) + w[:, 1] * .5, z), 1), [k * 1.1, k, k * .92, k * .8], 6, wood(g, 1.), slide=g.uniform(0, 4), cap=True); x += gap * g.uniform(.8, 1.25)


def behind(K, m, g, length, high, back=1.7):
    """The made ground a revetment holds: level, turfed, and into the hill at its back."""
    nx, ny = max(5, round(length / .5)), 5; x = np.linspace(-.0, length, nx); d = np.linspace(0, back, ny); X, D = np.meshgrid(x, d); Z = high - .07 + .05 * _noise(np.stack((X, D, 0 * X), -1), int(g.integers(99)), 1.1, 2) - .5 * ease((D - back * .6) / (back * .4)); P = np.stack((X, D - .05, Z), -1); F = cliff.grid(ny, nx); p = P.reshape(-1, 3)[F]
    if np.cross(p[0, 1] - p[0, 0], p[0, 2] - p[0, 0])[2] < 0: p = p[:, ::-1]
    N, _ = cliff.normals(p.reshape(-1, 3), np.arange(p.size // 3).reshape(-1, 3)); lay(m, 'turf' if K.turfed else K.rubble, p, p[..., 0], p[..., 1], np.array(K.bank.turf if K.turfed else K.grit) * .92, np.broadcast_to((0, 0, 1.), p.shape)); m.solid((length / 2, back / 2 - .1, high / 2 - .32), (length, back, high + .5))


def cheeks(K, m, seed, length, high):
    """The two ends of a made face: the country's own bank coming round it, so that no end stands open."""
    for i, x in enumerate((-.05, length + .05)):
        q = stand(replace(K.bank, foot=(.2, .5), notch=(), hard=(), flute=0, sway=.1), seed + i, (.75, 1.05), high * .97, taper=.35, crown=.12, tris=90, tint=K.bank_tint or K.tint, cover=K.turfed, seat=.6, tile=K.bank_tile); put(m, q, (x, .72, 0), i * 3.)
        if K.fringe and K.turfed: card(m, (x - .45, -.10, high + .05), (x + .45, -.10, high + .05), (0, -.12, -.42), row='fringe', bow=.04, slide=i * 1.7, N=(0, -.6, .8))


def held(K, seed, what, length, high):
    """A bank held up by people. what: wattle, logs or stone."""
    g = np.random.default_rng(seed); m = Mesh()
    if what == 'stone':                             # laid dry: the country's own stone, picked for size, leaned into the hill
        C = replace(K.cliff, beds=(.20, .40), proud=.02, joints=(.30, .85), stagger=1., setback=.0, block=.055, tilt=.05, crack=(.030, .10), seam=(.026, .10), wear=.03, rough=(.018, .5), warp=.05, slant=.06, chip=.05, sway=.05, lean=.12, foot=(.05, .3), notch=(), flute=0, dip=0, hard=(), top=.05, seed=K.cliff.seed + 70)
        m = run(C, seed, length, high, seat=.5, back=1.7, tris=int(170 * length * high ** .7 / 1.6), h=.045, cover=K.turfed, tint=K.tint, most=16, ends=(True, True), tile=K.tile); cheeks(K, m, seed, length, high)
        return _held(m, g, high, length)
    if what == 'wattle':
        nx, nz = round(length / .34), max(3, round(high / .4)); x, z = np.linspace(0, length, nx), np.linspace(-.35, high, nz); X, Z = np.meshgrid(x, z); D = -.10 + .10 * np.clip(Z / high, 0, 1) - .07 * _noise(np.stack((X, 0 * X, Z), -1), seed, 1.6, 2) - .025 * np.cos(2 * pi * X / .62); Z = Z + (Z > high - .05) * .05 * _noise(np.stack((X, 0 * X, 0 * X), -1), seed + 2, .7, 2); P = np.stack((X, D, Z), -1); F = cliff.grid(nz, nx); p = P.reshape(-1, 3)[F]; v, f = P.reshape(-1, 3), F
        N, u = cliff.normals(v, f, .2); f = f[:, ::-1] if u[:, 1].mean() > 0 else f; N, u = cliff.normals(v, f, .2); p = v[f]; damp = .50 + .42 * np.clip((p[..., 2] - .05) / .7, 0, 1) + .10 * _noise(p, seed + 4, 1.1, 2); lay(m, 'wattle', p, p[..., 0], p[..., 2] + .35, np.clip(damp, .3, 1)[..., None], N); stakes(m, g, length, high)
        tube(m, np.stack((x, D[-1] - .015, Z[-1] + .02), 1)[::2], .045, 5, .85)
        m.solid((length / 2, 0, high / 2), (length, .26, high + .2))
    if what == 'logs':
        z = 0.; r = high / (2 * max(2, round(high / .38))); n = 0
        while z + r < high + .02:
            b = g.uniform(-.03, .03, 4); L = np.linspace(-.22 - g.uniform(0, .2), length + .22 + g.uniform(0, .2), 4); tube(m, np.stack((L, -.06 + .05 * n * r + b, z + r + b[::-1] * .5), 1), r * np.array((1.08, 1.04, 1.0, .95))[::(-1) ** n], 8, wood(g, .5 + .4 * min(1, z / high + .3)), slide=g.uniform(0, 4), cap=True); z += 2 * r * .97; n += 1
        stakes(m, g, length, high * .8, gap=length / 3.2, y=-r - .14, over=.35, r=.085, lean=.06, sunk=1.); m.solid((length / 2, 0, high / 2), (length + .3, 2 * r + .1, high))
    behind(K, m, g, length, high); cheeks(K, m, seed, length, high)
    return _held(m, g, high, length)


def _held(m, g, high, length=0.):
    m.far = None; m.seat = .35; m.high = high; m.ends = [(0., 0., 0.), (length, 0., 0.)] if length else []; m.length = length; m.prof = [[0., high], [length, high]] if length else None; return m


def tread(K, m, g, a, b, deep, z, thick, how, tint):
    """One step from a to b (its front edge), going `deep` in. Stone is the country's own; a log step is a log with earth behind it."""
    a, b = np.asarray(a, float), np.asarray(b, float); f = b - a; L = np.linalg.norm(f); f /= L; n = np.array((-f[1], f[0]))
    if how == 'log':
        q = [(*a, z - .10), (*(a + b) / 2, z - .10 + g.uniform(-.02, .02)), (*b, z - .10)]; tube(m, q, .105 * g.uniform(.9, 1.1), 7, wood(g, .95), slide=g.uniform(0, 4), cap=True); P = np.array([(*a, z - .02), (*b, z - .02), (*(b + n * deep), z - .02), (*(a + n * deep), z - .02)]); p = P[[0, 1, 2, 0, 2, 3]].reshape(2, 3, 3); lay(m, K.rubble, p, p[..., 0] + z, p[..., 1], np.array(K.grit) * .85, np.broadcast_to((0, 0, 1.), p.shape))
    else:
        nx = 3; x = np.linspace(-.02, 1.02, nx); w = g.uniform(-.045, .045, nx); h = g.uniform(-.02, .02, nx); F = [a + f * L * t - n * k for t, k in zip(x, w)]; bv = .035; top = [np.array((*(q + n * bv), z + e)) for q, e in zip(F, h)]; nose = [np.array((*q, z + e - bv)) for q, e in zip(F, h)]; low = [np.array((*(q + n * .03), z - thick)) for q in F]; back = [np.array((*(q + n * deep), z + .01)) for q in F]; mat = K.cliff.mat; c = g.uniform(.80, 1.02)
        def q4(p0, p1, p2, p3, col):
            P = np.array((p0, p1, p2, p3)); u = np.stack((P[:, 0] * f[0] + P[:, 1] * f[1], P[:, 2] + (P[:, :2] @ n)), 1) / 3.2 + g.random(2); N = np.cross(P[1] - P[0], P[2] - P[0]); N /= np.linalg.norm(N); rgb = np.clip(tint(np.array([[(p[0], -p[1], p[2]) for p in P]]), np.broadcast_to(N, (1, 4, 3)), {k: np.zeros((1, 4)) + v for k, v in dict(curve=0, open=0, tone=0, top=0, own=1, over=0, edge=9, light=1).items()})[0] * col, 0, 1)
            if K.cliff.row: cliff.dress(m, K.cliff, P[[[0, 1, 2], [0, 2, 3]]], u[[[0, 1, 2], [0, 2, 3]]] * .64, rgb[[[0, 1, 2], [0, 2, 3]]], np.broadcast_to(N, (2, 3, 3)))
            else: m.quad(mat, *P, u, rgb)
        for i in range(nx - 1): q4(nose[i], nose[i + 1], top[i + 1], top[i], c * 1.05); q4(low[i], low[i + 1], nose[i + 1], nose[i], c * .72); q4(top[i], top[i + 1], back[i + 1], back[i], c)
        q4(low[-1], np.array((*(F[-1] + n * deep), z - thick)), back[-1], nose[-1], c * .7); q4(np.array((*(F[0] + n * deep), z - thick)), low[0], nose[0], back[0], c * .7)
    c = (a + b) / 2 + n * deep / 2; m.solid((*c, z - thick / 2), (L, deep, thick), atan2(f[1], f[0]))


def cliff_stair(K, seed, high=5., how='stone', wide=1.5):
    """A way up a cliff, cut into it: a landing at the foot, steps along the face, a landing at the top."""
    g = np.random.default_rng(seed); n = int(np.ceil(high / .26)); rise = high / n; go = .40; length = 10. if high <= 5 else 16.; x0 = (length - n * go) / 2
    own = K.shape and K.shape(seed, length, high)
    def slot(s, z, d):
        d = own(s, z, d) if own else d; t = np.clip((s - x0) / go * rise, 0, high) - .16; q = ease((z - t) / .10 + .5) * ease((s - x0 + 1.3) / .5) * ease((length - x0 + 1.4 - s) / .5); return d * (1 - q) + q * (np.minimum(d, .1) * .35 - wide) + (1 - q) * .18
    m = run(K.cliff, seed, length, high, shape=slot, tris=min(940, K.limit), tint=K.tint, cover=K.turfed, back=2.8, limit=1500, tile=K.tile)
    for i in range(n): tread(K, m, g, (x0 + i * go, .02 - g.uniform(0, .05)), (x0 + i * go, wide + .12), 0, 0, 0, 'none', K.tint) if False else _riser(K, m, g, x0 + i * go, go, (i + 1) * rise, rise, wide, how)
    m.solid((x0 - .7, wide / 2 - .1, -.2), (1.5, wide + .2, .4)); m.deep = 1.7; return m


def _riser(K, m, g, x, go, z, rise, wide, how):
    """A step that climbs along x: its front looks back down the stair (-x)."""
    tread(K, m, g, (x, wide + .15), (x, -.06 - g.uniform(0, .10)), go + .06, z, rise + .10, how, K.tint)


def ground(K, m, p, N, c):
    """Trodden ground on a piece: the bank's own earth where it is earth, else its rubble."""
    if K.earth: m._put(K.bank.mat, p, p[..., :2] / 5. + (0, .1), np.clip(c[..., None] * np.array(K.earth), 0, 1), N)
    else: lay(m, K.rubble, p, p[..., 0], p[..., 1] + 5, np.clip(c[..., None] * np.array(K.grit), 0, 1), N)


def cleft(hulls, a, b):
    """The solids of a face with a way cut through them, from a to b along it."""
    from scipy.spatial import ConvexHull
    out = []
    for h in hulls:
        i, j = np.triu_indices(len(h), 1)
        for at, side in ((a, -1), (b, 1)):
            s = (h[:, 0] - at) * side; q = s[i] * s[j] < 0; t = (s[i] / np.where(s[i] == s[j], 1, s[i] - s[j]))[q]; p = np.concatenate((h[s >= 0], h[i][q] + (h[j][q] - h[i][q]) * t[:, None]))
            if len(p) > 3 and np.ptp(p, axis=0).min() > .06: out.append(p[ConvexHull(p, qhull_options='QJ').vertices])
    return out


def bank_way(K, seed, high, how, wide=1.5, length=5.):
    """A way up a bank, with the bank either side of it: steps go straight in; a trodden ramp climbs along the face, as a path worn by feet does."""
    g = np.random.default_rng(seed); n = int(np.ceil(high / .26)); rise = high / n; go = .40
    if how == 'ramp':
        reach = 3.3 * high; length = reach + 3.; x0 = 1.5; wide = 1.7; floor = lambda s: np.clip((s - x0) / reach, 0, 1) * high
        def slot(s, z, d): q = ease((z - floor(s) + .06) / .14) * ease((s - x0 + 1.2) / .6) * ease((x0 + reach + .9 - s) / .5); return d * (1 - q) + q * (np.minimum(d, .1) * .3 - wide) + .38 * (1 - q) * ease((s - x0) / .8) * ease((x0 + reach + .7 - s) / .6) * ease(1 - np.abs(floor(s) - .1 - z) / .9)
        m = bank(K, seed, length, high, joined=True, shape=slot, tris=int(420 + 130 * high), back=3., most=30, bare=(x0 + .5, x0 + reach + .6)); m.deep = 1.9; x = np.linspace(-1.1, reach + .35, 14); t = np.array((.35, .06, .10, .8, wide + .2)); X, Y = np.meshgrid(x, t); Y[1:3] += .10 * _noise(np.stack((X[1:3], Y[1:3], 0 * X[1:3]), -1), seed + 4, 1.1, 2) + np.array((0, .12))[:, None]; Z = np.clip(X / reach, 0, 1) * high + np.array((-.55, -.08, .02, .0, .10))[:, None] - .22 * ease((X - reach + .1) / .4) - .10 * ease((-X - .3) / .7) + .04 * _noise(np.stack((X, Y, 0 * X), -1), seed, .9, 2); P = np.stack((X + x0, Y, Z), -1).reshape(-1, 3); F = cliff.grid(5, 14); F = F[:, ::-1] if np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])[:, 2].sum() < 0 else F; p = P[F]; N, _ = cliff.normals(P, F); ground(K, m, p, N, .86 + .10 * _noise(p, seed + 2, 1.2, 2))
        m.hull(np.array([(x0 + u, y, v) for y in (-.3, wide) for u, v in ((-1.1, 0), (0, 0), (reach, high), (reach + .8, high), (reach + .8, high - .6), (0, -.6), (-1.1, -.6))]))
        for f in np.arange(.12, .95, .27): q = x0 + f * reach; tube(m, [(q + g.normal(0, .05), -.12, f * high + .0), (q + g.normal(0, .05), wide + .1, f * high + .04)], .05, 6, wood(g), slide=f * 3, cap=True)
        return m
    mid = length / 2; reach = n * go
    def slot(s, z, d): q = ease((wide / 2 + .22 - np.abs(s - mid - .12 * np.sin(z * 2))) / .28); inn = .55 - (np.maximum(z, -.4) + .14) * go / rise; return d * (1 - q) + q * inn
    m = bank(K, seed, length, high, joined=True, shape=slot, tris=int(230 + 100 * high), back=reach + .9, most=30, bare=(mid - 1., mid + 1.)); m.set_back = reach + .1; m.hulls = cleft(m.hulls, mid - wide / 2 - .15, mid + wide / 2 + .15)
    for i in range(n):
        y = -.55 + i * go; tread(K, m, g, (mid - wide / 2 - .1, y), (mid + wide / 2 + .1, y), go + .06, (i + 1) * rise, rise + .1, 'log' if how == 'log' else 'stone', K.bank_tint or K.tint)
    return m


def landing(K, seed, w=4., d=3., high=.55):
    """A level stand at the top or the foot of a way: split poles laid side by side on bearers, on posts driven into the ground."""
    g = np.random.default_rng(seed); m = Mesh(); x = 0.; r = .105
    for y in (.35, d - .35): tube(m, [(-.25, y, high - .30), (w / 2, y + .03, high - .31), (w + .25, y, high - .29)], .11, 7, wood(g, .7), slide=y, cap=True)
    while x < w:
        k = r * g.uniform(.82, 1.12); a, b = -g.uniform(0, .16), d + g.uniform(0, .16); z = high - k - .012 + g.uniform(-.012, .012); s = g.normal(0, .02); q = Mesh(); tube(q, [(x + k, a, z), (x + k + s, (a + b) / 2, z - .012), (x + k + s * .5, b, z)], (k * 1.04, k, k * .94), 7, wood(g, 1.02) * g.uniform(.75, 1.05), slide=g.uniform(0, 4), cap=True); m.add(q); x += 2 * k * .97
    for y in (.5, d - .5): tube(m, [(.0, y, high + .02), (w, y + .02, high + .02)], .022, 4, .5, slide=1.)           # the binding that holds the poles down
    for x in (-.1, w * .5, w + .1):
        for y in (.12, d - .12): h = high + g.uniform(.15, .75); tube(m, [(x, y, -.8), (x + g.normal(0, .02), y, high * .6), (x + g.normal(0, .05), y + g.normal(0, .04), h)], (.095, .09, .075), 7, wood(g, .9), slide=g.uniform(0, 4), cap=True)
    m.solid((w / 2, d / 2 + .05, high - .12), (w + .1, d + .15, .24)); return _held(m, g, high)


def hollow(K, seed, high=5., wide=5.2, tall=2.9, deep=3.8, length=10.):
    """A shelter under the face. The land must stay at the foot's level as far in as it goes, so its own top reaches back over it."""
    own = K.shape and K.shape(seed, length, high) if K.id != 'rocks-black-coast' else None
    def bite(s, z, d):
        d = own(s, z, d) if own else d; x = (s - length / 2 + .35 * np.sin(z * 1.3)) / (wide / 2 * (1 + .08 * np.sin(s * 2.2))); top = tall * np.sqrt(np.clip(1 - np.abs(x) ** 2.4, 0, 1)) * (1 + .10 * _noise(np.stack((s, 0 * s, 0 * s), -1), seed + 3, 1.8, 2)); q = ease((top - z) / .55) * (np.abs(x) < 1) * (z > -.02); back = deep * ease((1 - np.abs(x)) / .45) * ease((top - z) / (tall * .55)) ** .7; return d - q * np.maximum(back, 0)
    m = run(K.cliff, seed, length, high, shape=bite, tris=min(1040, K.limit), tint=K.tint, cover=K.turfed, back=deep + 2.2, limit=1500, h=.10, tile=K.tile, solid=.5, most=40); m.deep = deep; return m


def pillar(C, seed, half, high, tint, pitch=5.4, wide=1.3, out=.75, start=-1.2, tris=3600, tile=None, climb=None, **more):
    """A great rock with a way up it: its beds break back in one ledge that winds round to the top, wide enough to walk, never steeper
    than 25 degrees. `climb`: how high the ledge goes, where the tip above it is for looking at. Between one round and the next the face leans out over the ledge by about `out` metres, as cliffs do."""
    g = np.random.default_rng(seed + 3); w1, w2 = g.uniform(0, 6.28, 2); climb = climb or high; turns = int(np.ceil(climb / pitch)) + 1
    def way(a, k): return ((np.mod(a - start, 2 * pi)) / (2 * pi) + k) * pitch + .28 * np.sin(2 * a + w1) * np.minimum(1, k + 1) - .28 * np.sin(2 * start + w1)
    def shape(a, z, d):
        last = np.zeros_like(z); f0 = np.full_like(z, -9.); f1 = way(a, 0)
        for k in range(turns): f = way(a, k); f = np.where(f > climb - .4, 99, f); last = np.where(z > f - .06, k + 1, last); f0 = np.where(z > f - .06, f, f0); f1 = np.where(z > f - .06, way(a, k + 1), f1)
        t = np.clip((z - f0) / np.maximum(np.minimum(f1, climb) - f0, .5), 0, 1); w = (wide + .22) * (1 + .07 * np.sin(3 * a + w2) + .05 * np.sin(z * 1.7 + a)); step = np.where(last > 0, -last * (w - out) - out * (1 - ease((t - .28) / .7)), 0)
        near = np.exp(-((z - f0) / .9) ** 2) * (last > 0); d = d * (1 - .72 * np.clip(z / high, 0, 1) ** 1.2 * min(1, more.get('taper', .2) * 1.5)); return d * (1 - .75 * near) + step - .9 * ease((z - high + 1.5) / 1.5) ** 1.5
    slim = float(min(half)) * .72; taper = more.get('taper', .35); inner = shape; shape = lambda a, z, d: np.maximum(inner(a, z, d), .8 - slim * (1 - taper * np.clip(z / high, 0, 1) ** 1.4)); m = stand(C, seed, half, high, shape=shape, tint=tint, tris=tris, tile=tile, **more); V = m.face[0]; n = V.shape[1]; lean = np.asarray(more.get('lean', (0, 0)), float)
    from scipy.spatial import ConvexHull
    def hull(P): m.hulls.append(P[ConvexHull(P, qhull_options='QJ').vertices])
    m.hulls = []; side = 14; a = np.arange(n) * 2 * pi / n; mid = lambda z: lean * (max(z, 0) / high) ** 1.2
    for i in range(side):                           # what lies between one round of the ledge and the next, a wedge at a time
        c = np.arange(i * n // side - 1, (i + 1) * n // side + 2); c = np.unique(np.r_[c[::max(1, len(c) // 4)], c[-1]]); t = (c * 2 * pi / n - start) / (2 * pi); t -= np.floor(t.mean()); P = V[:, c % n]
        for k in range(-1, turns):
            along = lambda k: (t + k) * pitch + .28 * np.sin(2 * a[c % n] + w1) * min(1, k + 1) - .28 * np.sin(2 * start + w1); low = along(k) if k >= 0 else np.full(len(c), -9.); top = along(k + 1); top = np.where(top > climb - .4, 99, top); q = (P[..., 2] <= top + .05) & (P[..., 2] >= low + .02)
            cuts = (-9., .35, 1., 2.1, 9.) if k >= 0 else (-9., 9.)     # in slices, so that no solid fills the space over the ledge
            for u, v in zip(cuts, cuts[1:]):
                w = q & (P[..., 2] >= low + u - .02) & (P[..., 2] <= low + v + .14) if k >= 0 else q
                if w.sum() < 6 or np.ptp(P[..., 2][w]) < .1: continue
                X = P[w]; z = X[:, 2].min(), X[:, 2].max(); X = X[::max(1, len(X) // 30)]; hull(np.concatenate((X, [(*mid(e), e) for e in z])))
    return m


def arch(K, seed, span=7., high=6., thick=1.5, foot=1.9, tris=1450, cell=1.5, C=None, cover=False, deep=1.):
    """A bridge of the country's own rock: what stood round a hole after the hole was worn through. It is walked under and over.
    It is cut by the country's beds, and broken along the faces between blocks of `cell` metres."""
    from scipy.spatial import cKDTree, ConvexHull
    from scipy.ndimage import gaussian_filter
    C = C or K.cliff; g = np.random.default_rng(seed); nt, na = 110, 64; t = np.linspace(0, 1, nt)[:, None]; a = np.arange(na)[None] * 2 * pi / na; th = pi * t; lean = g.uniform(-.12, .12); bulge = 1 + .10 * np.sin(2 * th + g.uniform(0, 6))
    cx = -np.cos(th) * (span + thick) / 2 * bulge; cz = np.sin(th) ** .8 * (high - thick * .55) * (1 + lean * np.cos(th)) - 1.6 * (np.abs(np.cos(th)) > .96) * (np.abs(np.cos(th)) - .96) / .04; cy = .35 * np.sin(th * 2.1 + 1) + 0 * cx
    dx, dz = np.gradient(cx[:, 0]), np.gradient(cz[:, 0]); l = np.hypot(dx, dz); nx, nz = (-dz / l)[:, None], (dx / l)[:, None]; swell = ease(np.abs(np.cos(th)) ** 2.); R = (thick / 2 + (foot - thick / 2) * swell * .8) * (1 + .30 * _noise(np.stack((t * 9, 0 * t, 0 * t), -1), seed + 9, 1.6, 2))
    out, side = np.cos(a), np.sin(a); sq = 1 / np.maximum(np.abs(out), np.abs(side)) ** .55; P = np.stack((cx + nx * out * R * sq, cy + side * (R * 1.05 * deep) * sq, cz + nz * out * R * sq), -1); n = np.stack((nx * out, side + 0 * nx, nz * out), -1)
    q = g.uniform((-span, -4, -2), (span, 4, high + 2), (int(max(24, span * 8 * high / cell ** 3 * 1.1)), 3)); kt = cKDTree(q); w, i = kt.query(P + .25 * np.stack([_noise(P, seed + k, 1.7, 2) for k in range(3)], -1), 2); block = np.random.default_rng(seed + 1).uniform(-1, 1, len(q))[i[..., 0]]; tip = np.random.default_rng(seed + 2).normal(0, 1, (len(q), 3))[i[..., 0]]; crack = np.exp(-((w[..., 1] - w[..., 0]) / .12) ** 2)
    b, o = cliff.layers(C); bed = o[np.clip(np.searchsorted(b, P[..., 2], 'right') - 1, 0, len(b) - 1)]; d = .24 * thick * block + .16 * ((P - q[i[..., 0]]) * tip).sum(-1).clip(-1.4, 1.4) + .6 * bed - .13 * crack + .06 * _noise(P, seed + 5, .8, 3); d = gaussian_filter(d, .7, mode=('nearest', 'wrap')); P = P + n * d[..., None]
    F = cliff.grid(nt, na, True); X = P.reshape(-1, 3); v, f = cliff.simplify(X, F, tris); fc = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); tree = cKDTree(X); j = tree.query(v)[1]; f = f[:, ::-1] if (fc * n.reshape(-1, 3)[j[f[:, 0]]]).sum() < 0 else f
    c = gaussian_filter(d, 1, mode=('nearest', 'wrap')) - gaussian_filter(d, 5, mode=('nearest', 'wrap')); I = dict(curve=np.clip(c / .10, -1, 1), open=crack, tone=block, top=(n[..., 2] > .55) * 1., own=0 * d + 1, over=np.clip(-n[..., 2] * .5, 0, 1), edge=0 * d + high, light=0 * d + .95); T = K.tile or cliff.TILE
    def made(count):
        v, f = cliff.simplify(X, F, count); j = tree.query(v)[1]; fc = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = f[:, ::-1] if (fc * n.reshape(-1, 3)[j[f[:, 0]]]).sum() < 0 else f; info = {k: e.reshape(-1)[j] for k, e in I.items()}; N, u = cliff.normals(v, f); top = (u[:, 2] > .72) & (info['top'][f].mean(1) > .5) & (v[f][..., 2].mean(1) > high * .6) if cover else np.zeros(len(f), bool); return cliff.paint(C, v, f, N, u, info, K.tint, cliff.boxed(v, f, u, T), top, v)
    m = made(tris); m.far = made(150); m.hulls = []
    for k in np.array_split(np.arange(nt), 11): p = P[[k[0], k[len(k) // 2], min(k[-1] + 1, nt - 1)]].reshape(-1, 3)[::3]; m.hulls.append(p[ConvexHull(p, qhull_options='QJ').vertices])
    m.seat = 1.; m.high = high; m.ends = []; return m


def family(K, only=None):
    """{name: function} of the kit. Called one by one, so that one piece is made without the rest."""
    C, B, t = K.cliff, K.bank, K.tint; s = C.seed * 100; out = {}; grown = lambda name, m, seed: (K.grow(K, name, m, np.random.default_rng(seed)) if K.grow else None, m)[1]; kw = dict(tint=t, tile=K.tile, cover=K.turfed, limit=K.limit)
    def add(name, f): out[name] = f
    if 'cliff' in K.has:
        for i, (tag, h) in enumerate((('', 5.), ('High', 10.))):
            for j, L in enumerate((6, 10, 16)): add(f'Run{L:02}{tag}', lambda L=L, h=h, q=s + 10 * i + j: grown('run', run(C, q, L, h, shape=K.shape and K.shape(q, L, h), **kw), q))
            add('Out' + tag, lambda h=h, q=s + 10 * i + 4: grown('run', run(C, q, 0, h, turn=60, shape=K.shape and K.shape(q, 4.2, h), **kw), q)); add('In' + tag, lambda h=h, q=s + 10 * i + 5: grown('run', run(C, q, 0, h, turn=-60, radius=5., shape=K.shape and K.shape(q, 5.2, h), **kw), q))
            for side in 'LR': add('End' + side + tag, lambda h=h, side=side, q=s + 10 * i + 6 + (side == 'R'): grown('run', run(C, q, 8 if h < 6 else 12, h, fall=(h * 1.05, 0) if side == 'L' else (0, h * 1.05), shape=K.shape and K.shape(q, 8 if h < 6 else 12, h), **kw), q))
    if K.stack:
        S = replace(C, foot=(.12, .5), notch=())
        for j, L in enumerate((6, 10, 16)): add(f'Stack{L:02}', lambda L=L, q=s + 30 + j: run(S, q, L, 10., seat=.6, **kw))
        add('StackOut', lambda: run(S, s + 34, 0, 10., turn=60, seat=.6, **kw)); add('StackIn', lambda: run(S, s + 35, 0, 10., turn=-60, radius=5., seat=.6, **kw))
    if 'cap' in K.has:
        def cap(q, L, turn=0, fall=(0, 0), **a):
            g = np.random.default_rng(q); m = run(K.cap, q, L, K.thick, turn=turn, radius=5. if turn < 0 else 4., fall=fall, seat=0., back=2.8, under=1.5, out=K.out, cover=K.turfed, tint=K.cap_tint or t, solid=.7, h=.08, tris=int(np.clip((L or 5) * 38 * K.limit / 1500, 150, 420)), most=20, tile=K.tile, **a); m.under = 1.5
            if K.turfed and K.fringe: fringe(K, m, g, K.fringe)
            return grown('cap', m, q)
        add('Cap06', lambda: cap(s + 40, 6)); add('Cap10', lambda: cap(s + 41, 10)); add('CapOut', lambda: cap(s + 42, 0, 60)); add('CapIn', lambda: cap(s + 43, 0, -60)); add('CapEndL', lambda: cap(s + 44, 5, fall=(2.4, 0))); add('CapEndR', lambda: cap(s + 45, 5, fall=(0, 2.4)))
    if 'foot' in K.has:
        add('Scree06', lambda: fan(K, s + 50, 6, 1.5, 2.6)); add('Scree10', lambda: fan(K, s + 51, 10, 2.3, 3.8, tris=230, blocks=13, size=(.4, 1.5)))
        def talus():
            g = np.random.default_rng(s + 52); m = fan(K, s + 52, 7, 1.1, 2.8, tris=110, blocks=6, size=(.4, .8))
            for x, y, z, k in ((1.6, -.5, .2, 1.7), (3.4, -.9, .1, 2.3), (5.2, -.4, .25, 1.5), (2.5, -2.2, -.05, 1.2), (4.6, -2.3, -.1, 1.4), (3.1, .0, 1.15, 1.4)): put(m, boulder(C, int(g.integers(1e6)), k, tris=int(85 * k * K.limit / 1500), tint=t, tile=K.tile, **{**dict(worn=.07), **(K.talus or {})}), (x, y, z - .15 * k), g.uniform(0, 6))
            return m
        add('Talus', talus); add('Fallen', lambda: fallen(K, s + 53))
    if 'loose' in K.has:
        for j, (tag, L, W, h, n) in enumerate((('OutcropLow', 2.6, 1.7, 1.3, 520), ('OutcropMid', 3., 2.1, 3., 1000), ('OutcropTall', 2.9, 2.4, 6., 1450))): add(tag, lambda L=L, W=W, h=h, n=n, q=s + 60 + j: grown('outcrop', stand(replace(C, **(K.crag or {})), q, (L, W), h, taper=.30 if not K.crag else .16, crown=.55, sides=6, square=.75 if not K.crag else .95, seat=1.6 if h > 2 else 1.1, tris=min(n, K.limit - 30), tint=t, tile=K.tile, limit=1500), q))
        for j, (tag, k) in enumerate((('05', .5), ('12', 1.2), ('25', 2.5), ('50', 5.))):
            for i, v in enumerate('AB'): add(f'Boulder{tag}{v}', lambda k=k, q=s + 70 + 2 * j + i, i=i: boulder(C, q, k, parts=1 + (i and k > 1), tint=t, tile=K.tile, **{**dict(flat=(.72, .6)[i], long=(1.2, 1.5)[i]), **(K.talus or {})}))
        add('Ledge', lambda: slab(K, s + 80, 4.4, 3., .7, 420)); add('Shelf', lambda: slab(K, s + 81, 6.4, 4.6, 1.5, 760))
    if 'bank' in K.has:
        for i, (tag, h) in enumerate(K.heights):
            for j, L in enumerate((4, 8)): add(f'Bank{L}x{tag}', lambda L=L, h=h, q=s + 100 + 10 * i + j: bank(K, q, L, h))
            add(f'BankOn{tag}', lambda h=h, q=s + 102 + 10 * i: bank(K, q, 8, h, joined=True)); add(f'BankOut{tag}', lambda h=h, q=s + 103 + 10 * i: bank(K, q, 0, h, turn=60)); add(f'BankIn{tag}', lambda h=h, q=s + 104 + 10 * i: bank(K, q, 0, h, turn=-60))
    if 'made' in K.has:
        for j, (what, h) in enumerate((('Wattle', .8), ('Wattle', 1.5), ('Logs', 1.5), ('Laid', 1.5))): add(f"{what}{'08' if h < 1 else '15'}", lambda what=what, h=h, q=s + 140 + j: held(K, q, dict(Wattle='wattle', Logs='logs', Laid='stone')[what], 4., h))
    if 'way' in K.has:
        add('StepsBank15', lambda: bank_way(K, s + 150, 1.5, 'log')); add('RampBank15', lambda: bank_way(K, s + 151, 1.5, 'ramp')); add('Landing', lambda: landing(K, s + 152))
        if 'cliff' in K.has: add('StairCliff', lambda: grown('stair', cliff_stair(K, s + 153), s + 153))
        if 'cliff' not in K.has: add('StepsBank08', lambda: bank_way(K, s + 154, .8, 'log'))
    if 'hollow' in K.has: add('Hollow', lambda: grown('hollow', hollow(K, s + 160), s + 160))
    for j, (name, f) in enumerate((K.extra or {}).items()): add(name, lambda f=f, j=j: f(K, s + 170 + j))
    return {k: f for k, f in out.items() if k not in K.skip}


def fallen(K, seed):
    """One great slab that came off the face and lies tipped against it, broken across."""
    g = np.random.default_rng(seed); m = Mesh(); t = {**dict(worn=.07), **(K.talus or {})}; t['flat'], t['long'] = .34, 1.55
    for x, y, z, k, a, tip in ((1.9, -1.5, .55, 4.2, .1, .52), (5., -1.9, .15, 3.1, -.35, .30), (3.7, -3.3, -.05, 1.1, 1., .1), (.2, -3., -.05, .9, 2., .1)):
        q = boulder(K.cliff, int(g.integers(1e6)), k, tris=int(110 * k * K.limit / 1500), tint=K.tint, tile=K.tile, joints=1, sink=.3, **t); c, s = cos(tip), sin(tip); R = np.array(((1, 0, 0), (0, c, -s), (0, s, c)))
        for mat, rows in q.parts.items(): q.parts[mat] = [(P @ R.T, U, K_, N @ R.T) for P, U, K_, N in rows]
        q.hulls = [h @ R.T for h in q.hulls]; put(m, q, (x, y, z), a)
    m.far = None; m.seat = .5; m.high = 2.5; m.ends = []; return m
