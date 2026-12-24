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
    limit: int = 1500                               # triangles of bare rock in a run, where more grows on it


def fringe(K, m, g, share, along=None, z=0., col=(.9, 1., .8), deep=1.):
    """Turf hanging over the edge the mesh has kept in `face`: cards of about .9 m, uneven, each tipped its own way."""
    V, P = m.face; row = m.lip if along is None else along; s = V[row, :, 0]; x = s.min()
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


def bank(K, seed, length, high, joined=False, turn=0, **more):
    B = K.bank; g = np.random.default_rng(seed); k = min(1.6, length * .34); a = dict(fall=(0, 0) if joined or turn else (k, k), seat=.7, back=1.8, tris=int(np.clip((length or 3.2) * (high + 1.) * 13 + 60, 130, 900)), cover=K.turfed, tint=K.bank_tint or K.tint, h=.075 if high < 2 else .09, tile=K.bank_tile, solid=.5, most=20)
    B = replace(B, lean=B.lean, foot=(B.foot[0] * min(1, high / 1.5), B.foot[1] * min(1., high / 1.5)), top=min(B.top, .12 * high)); m = run(B, seed, length, high, turn=turn, radius=3., **{**a, **more})
    if K.fringe and K.turfed: fringe(K, m, g, K.fringe)
    if K.grow: K.grow(K, 'bank', m, g)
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
    def slot(s, z, d):
        t = np.clip((s - x0) / go * rise, 0, high) - .16; q = ease((z - t) / .10 + .5) * ease((s - x0 + 1.3) / .5) * ease((length - x0 + 1.4 - s) / .5); return d * (1 - q) + q * (np.minimum(d, .1) * .35 - wide) + (1 - q) * .18
    m = run(K.cliff, seed, length, high, shape=slot, tris=min(940, K.limit), tint=K.tint, cover=K.turfed, back=2.8, limit=1500, tile=K.tile)
    for i in range(n): tread(K, m, g, (x0 + i * go, .02 - g.uniform(0, .05)), (x0 + i * go, wide + .12), 0, 0, 0, 'none', K.tint) if False else _riser(K, m, g, x0 + i * go, go, (i + 1) * rise, rise, wide, how)
    m.solid((x0 - .7, wide / 2 - .1, -.2), (1.5, wide + .2, .4)); m.deep = 1.7; return m


def _riser(K, m, g, x, go, z, rise, wide, how):
    """A step that climbs along x: its front looks back down the stair (-x)."""
    tread(K, m, g, (x, wide + .15), (x, -.06 - g.uniform(0, .10)), go + .06, z, rise + .10, how, K.tint)


def bank_way(K, seed, high, how, slope=1.45, wide=1.5, length=5.):
    """A way up a bank, straight in: steps or a trodden ramp, with the bank either side of it."""
    g = np.random.default_rng(seed); mid = length / 2; steps = how != 'ramp'; n = int(np.ceil(high / .26)); rise = high / n; go = .40 if steps else .8
    def slot(s, z, d):
        q = ease((wide / 2 + .22 - np.abs(s - mid - .12 * np.sin(z * 2))) / .28); inn = .55 - (np.maximum(z, -.4) + (.14 if steps else .0)) * (go / rise if steps else 3.4); return d * (1 - q) + q * inn
    m = bank(K, seed, length, high, joined=True, shape=slot, tris=int(260 + 110 * high), back=1.5, most=30)
    if steps:
        for i in range(n):
            y = -.55 + i * go; tread(K, m, g, (mid - wide / 2 - .1, y), (mid + wide / 2 + .1, y), go + .06, (i + 1) * rise, rise + .1, 'log' if how == 'log' else 'stone', K.bank_tint or K.tint)
    else:
        run_ = 3.4 * high; x = np.linspace(-wide / 2 - .1, wide / 2 + .1, 5); t = np.linspace(0, 1, 9); X, T = np.meshgrid(x, t); Y = -.62 + T * (run_ + .3); Z = T * high * 1.04 - .05 + .05 * (np.abs(X) / wide * 2) ** 2 + .03 * _noise(np.stack((X, Y, 0 * X), -1), seed, .8, 2); P = np.stack((X + mid + .12 * np.sin(Z * 2), Y, Z), -1).reshape(-1, 3); F = cliff.grid(9, 5); p = P[F]; p = p[:, ::-1] if np.cross(p[0, 1] - p[0, 0], p[0, 2] - p[0, 0])[2] < 0 else p; N, _ = cliff.normals(P, F); lay(m, K.rubble, p, p[..., 1], p[..., 0] + 5, np.clip((.8 + .15 * np.abs(p[..., :1] - mid)) * np.array(K.grit), 0, 1), np.broadcast_to(np.array((0, -sin(.286), cos(.286))), p.shape))
        q = np.array([(mid + i * wide / 2, y, z) for i in (-1, 1) for y, z in ((-.62, -.05), (run_ - .32, high), (-.62, -.4), (run_ - .32, high - .5))]); m.hull(q)
        for i in range(3):                          # a pole pegged across it keeps the earth from washing down
            f = .22 + .28 * i; y, z = -.62 + f * (run_ + .3), f * high * 1.04 - .05; tube(m, [(mid - wide / 2 - .15, y, z + .02), (mid + wide / 2 + .15, y + g.normal(0, .05), z + .03)], .055, 6, wood(g), slide=i, cap=True)
    return m


def landing(K, seed, w=4., d=3., high=.5):
    """A level stand at the top or the foot of a way: logs round trodden ground."""
    g = np.random.default_rng(seed); m = Mesh(); r = high / 2 / 1.9
    for n, z in enumerate((r, r * 2.9)):
        for a, b in (((-.25, 0), (w + .25, 0)), ((w, d + .2), (w, -.25)), ((0, -.25), (0, d + .2))): e = g.uniform(-.06, .06); tube(m, [(a[0], a[1], z + e * .2), (b[0], b[1], z - e * .2)], r * g.uniform(.94, 1.06), 7, wood(g, .7 + .25 * n), slide=g.uniform(0, 4), cap=True)
    nx, ny = 7, 6; X, Y = np.meshgrid(np.linspace(0, w, nx), np.linspace(0, d + .3, ny)); Z = high - .06 + .03 * _noise(np.stack((X, Y, 0 * X), -1), seed, .9, 2); P = np.stack((X, Y, Z), -1).reshape(-1, 3); p = P[cliff.grid(ny, nx)]; p = p[:, ::-1] if np.cross(p[0, 1] - p[0, 0], p[0, 2] - p[0, 0])[2] < 0 else p; lay(m, K.rubble, p, p[..., 0], p[..., 1], np.clip((.78 + .12 * _noise(p, seed + 1, 1., 2))[..., None] * np.array(K.grit), 0, 1), np.broadcast_to((0, 0, 1.), p.shape))
    for x, y in ((-.02, -.2), (w * .36, -.22), (w * .7, -.2), (w + .2, d * .4), (-.2, d * .5)): tube(m, [(x, y, -.8), (x + g.normal(0, .03), y + g.normal(0, .02), high * .6), (x + g.normal(0, .06), y, high + g.uniform(.08, .35))], [.08, .075, .06], 6, wood(g), slide=g.uniform(0, 4), cap=True)
    m.solid((w / 2, d / 2 + .1, high / 2 - .3), (w + .1, d + .3, high + .5)); return _held(m, g, high)


def hollow(K, seed, high=5., wide=5.2, tall=2.9, deep=3.8, length=10.):
    """A shelter under the face. The land must stay at the foot's level as far in as it goes, so its own top reaches back over it."""
    def bite(s, z, d):
        x = (s - length / 2 + .35 * np.sin(z * 1.3)) / (wide / 2 * (1 + .08 * np.sin(s * 2.2))); top = tall * np.sqrt(np.clip(1 - np.abs(x) ** 2.4, 0, 1)) * (1 + .10 * _noise(np.stack((s, 0 * s, 0 * s), -1), seed + 3, 1.8, 2)); q = ease((top - z) / .55) * (np.abs(x) < 1) * (z > -.02); back = deep * ease((1 - np.abs(x)) / .45) * ease((top - z) / (tall * .55)) ** .7; return d - q * np.maximum(back, 0)
    m = run(K.cliff, seed, length, high, shape=bite, tris=min(1040, K.limit), tint=K.tint, cover=K.turfed, back=deep + 2.2, limit=1500, h=.10, tile=K.tile, solid=.5, most=40); m.deep = deep; return m


def pillar(C, seed, half, high, tint, pitch=5.4, wide=1.3, out=.75, start=-1.2, tris=3600, tile=None, **more):
    """A great rock with a way up it: its beds break back in one ledge that winds round to the top, wide enough to walk, never steeper
    than 25 degrees. Between one round and the next the face leans out over the ledge by about `out` metres, as cliffs do."""
    g = np.random.default_rng(seed + 3); w1, w2 = g.uniform(0, 6.28, 2); turns = int(np.ceil(high / pitch)) + 1
    def way(a, k): return ((np.mod(a - start, 2 * pi)) / (2 * pi) + k) * pitch + .28 * np.sin(2 * a + w1) * np.minimum(1, k + 1) - .28 * np.sin(2 * start + w1)
    def shape(a, z, d):
        last = np.zeros_like(z); f0 = np.full_like(z, -9.); f1 = way(a, 0)
        for k in range(turns): f = way(a, k); f = np.where(f > high - .4, 99, f); last = np.where(z > f - .06, k + 1, last); f0 = np.where(z > f - .06, f, f0); f1 = np.where(z > f - .06, way(a, k + 1), f1)
        t = np.clip((z - f0) / np.maximum(np.minimum(f1, high) - f0, .5), 0, 1); w = wide * (1 + .18 * np.sin(3 * a + w2) + .12 * np.sin(z * 1.7 + a)); step = np.where(last > 0, -last * (w - out) - out * (1 - ease((t - .28) / .7)), 0)
        near = np.exp(-((z - f0) / .9) ** 2) * (last > 0); return d * (1 - .75 * near) + step - .9 * ease((z - high + 1.5) / 1.5) ** 1.5
    m = stand(C, seed, half, high, shape=shape, tint=tint, tris=tris, tile=tile, **more); V = m.face[0]; n = V.shape[1]; lean = np.asarray(more.get('lean', (0, 0)), float)
    from scipy.spatial import ConvexHull
    def hull(P): m.hulls.append(P[ConvexHull(P, qhull_options='QJ').vertices])
    m.hulls = []; side = 14; a = np.arange(n) * 2 * pi / n; mid = lambda z: lean * (max(z, 0) / high) ** 1.2
    for i in range(side):                           # what lies between one round of the ledge and the next, a wedge at a time
        c = np.arange(i * n // side, (i + 1) * n // side + 1) % n; c = c[::max(1, len(c) // 3)]; P = V[:, c]
        for k in range(-1, turns):
            low = way(a[c], k) if k >= 0 else np.full(len(c), -9.); top = way(a[c], k + 1); top = np.where(top > high - .4, 99, top); q = (P[..., 2] <= top + .05) & (P[..., 2] >= low + .02)
            if q.sum() < 6 or np.ptp(P[..., 2][q]) < .15: continue
            X = P[q]; z = X[:, 2].min(), X[:, 2].max(); X = X[::max(1, len(X) // 40)]; hull(np.concatenate((X, [(*mid(v), v) for v in z])))
    return m


def family(K, only=None):
    """{name: function} of the kit. Called one by one, so that one piece is made without the rest."""
    C, B, t = K.cliff, K.bank, K.tint; s = C.seed * 100; out = {}; grown = lambda name, m, seed: (K.grow(K, name, m, np.random.default_rng(seed)) if K.grow else None, m)[1]; kw = dict(tint=t, tile=K.tile, cover=K.turfed, limit=K.limit)
    def add(name, f): out[name] = f
    if 'cliff' in K.has:
        for i, (tag, h) in enumerate((('', 5.), ('High', 10.))):
            for j, L in enumerate((6, 10, 16)): add(f'Run{L:02}{tag}', lambda L=L, h=h, q=s + 10 * i + j: grown('run', run(C, q, L, h, shape=K.shape and K.shape(q, L, h), **kw), q))
            add('Out' + tag, lambda h=h, q=s + 10 * i + 4: grown('run', run(C, q, 0, h, turn=60, **kw), q)); add('In' + tag, lambda h=h, q=s + 10 * i + 5: grown('run', run(C, q, 0, h, turn=-60, radius=5., **kw), q))
            for side in 'LR': add('End' + side + tag, lambda h=h, side=side, q=s + 10 * i + 6 + (side == 'R'): grown('run', run(C, q, 8 if h < 6 else 12, h, fall=(h * 1.05, 0) if side == 'L' else (0, h * 1.05), **kw), q))
    if K.stack:
        S = replace(C, foot=(.12, .5), notch=())
        for j, L in enumerate((6, 10, 16)): add(f'Stack{L:02}', lambda L=L, q=s + 30 + j: run(S, q, L, 10., seat=.6, **kw))
        add('StackOut', lambda: run(S, s + 34, 0, 10., turn=60, seat=.6, **kw)); add('StackIn', lambda: run(S, s + 35, 0, 10., turn=-60, radius=5., seat=.6, **kw))
    if 'cap' in K.has:
        def cap(q, L, turn=0, fall=(0, 0), **a):
            g = np.random.default_rng(q); m = run(K.cap, q, L, 1.1, turn=turn, radius=5. if turn < 0 else 4., fall=fall, seat=0., back=2.8, under=1.5, out=.55, cover=K.turfed, tint=t, solid=.7, h=.08, tris=int(np.clip((L or 5) * 38 * K.limit / 1500, 150, 420)), most=20, tile=K.tile, **a); m.under = 1.5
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
        for j, (tag, L, W, h, n) in enumerate((('OutcropLow', 2.6, 1.7, 1.3, 520), ('OutcropMid', 3., 2.1, 3., 1000), ('OutcropTall', 2.9, 2.4, 6., 1450))): add(tag, lambda L=L, W=W, h=h, n=n, q=s + 60 + j: grown('outcrop', stand(C, q, (L, W), h, taper=.30, crown=.55, sides=6, square=.75, seat=1.6 if h > 2 else 1.1, tris=min(n, K.limit - 30), tint=t, tile=K.tile, limit=1500), q))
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
