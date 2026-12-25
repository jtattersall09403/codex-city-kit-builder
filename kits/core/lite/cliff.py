"""Cliffs, banks and outcrops that join: one sculptor, and a country's character to give it.

    C = cliff.Country('mesa', beds=(.6, 1.6), joints=(1.4, 3.4), ...)     # how this country's rock breaks
    m = cliff.run(C, seed, 10, 5)                    # a face 10 m long and 5 m high, along +x, looking toward -y
    m = cliff.run(C, seed, 0, 5, turn=60)            # an outer corner of 60 degrees; -60 is an inner one
    m = cliff.run(C, seed, 8, 5, fall=(0, 7))        # its right end dies into a slope
    m = cliff.stand(C, seed, (3, 2.2), 4)            # a rock that stands alone: an outcrop, a boulder, a stack

`rock.carve` makes a lump. This makes a face. The surface is drawn as one sheet of points, each moved out by what the rock does there:
beds of the country's own thickness, each proud or set back; joints that part it into blocks; flutes where rain cuts clay; a foot, a
notch, a hollow; then wear. A thinner takes away what does not show. A tenth of a second to a second each, no bake.

Joining. The beds belong to the country and not to the piece, so they run on from piece to piece. Within `BLEND` metres of an end every
piece turns into the country's one end outline (`outline`), and past the end a lap 0.5 m long turns into the hill, so that two pieces set
end to end show no gap at any turn up to 20 degrees. The end line of a piece is `m.ends`: (x, y, heading) of each end.
x runs along the face, -y is out, z = 0 is the ground line; the piece goes `m.seat` metres below it.
`m.far` is the far model, `m.hulls` the solids to collide with. Materials: the country's own sheet, and `cover` where turf lies.
"""
from dataclasses import dataclass, field
from math import cos, pi, radians, sin
import numpy as np
from .mesh import Mesh
from .rock import _noise

BLEND, LAP = 1.3, .5
FINE, MOST = 2.6, 4600                         # triangles for each one asked for, and the most one sheet of rock may have
SHARP = .80                                    # rock breaks: only faces within 37 degrees of each other share their light
TILE = (8., 8.)                                # metres across and up the sheet; a run's length holds a whole number, so its picture meets the next


@dataclass(frozen=True)
class Country:
    mat: str
    seed: int = 1
    beds: tuple = (.6, 1.6)                         # thinnest and thickest bed, metres
    proud: float = .20                              # how far beds stand out or back
    joints: tuple = (1.4, 3.4)                      # metres between joints
    setback: float = .35                            # how far whole columns between joints stand out or back
    block: float = .12                              # how far single blocks do
    stagger: float = .3                             # 0: joints run through every bed; 1: each bed has its own
    tilt: float = .05                               # lean of each block's own face
    crack: tuple = (.07, .22)                       # width and depth of an open joint
    seam: tuple = (.05, .07)                        # the same between beds
    wear: float = .05                               # rounding, metres
    rough: tuple = (.05, 1.1)                       # lumps: height and wave
    warp: float = .12                               # how far beds and joints wander
    slant: float = .5                               # how far joints stray from upright, metres
    chip: float = .22                               # how much is broken off the corners of blocks
    sway: float = .45                               # slow swell of the whole face: buttresses and bays
    lean: float = .06                               # the face lies back this much a metre of height
    foot: tuple = (.5, .8)                          # it flares out this far at the ground, dying over this height
    notch: tuple = ()                               # (z, half height, depth) of an undercut
    flute: float = 0.                               # depth of rain gullies in place of blocks
    dip: float = 0.                                 # beds rise this much a metre along the face
    hard: tuple = ()                                # (z, thickness, out): beds every piece has
    top: float = .10                                # unevenness of the top edge
    turf: tuple = (1., 1., 1.)                      # what this country's turf is tinted by
    row: tuple = None                               # (top, foot) where its sheet holds several grounds, as shares of its height; the sheet is square, TILE metres across
    start: float = 0.                               # where on its sheet every joint falls, as a share of the width: its calmest place, for it is seen at each
    flow: float = 0.                                # how much of its way out the sheet follows where a face runs out: .8 for rock with a broad foot, or its picture is drawn long there
    area: float = 9.                                # triangles a square metre before the limit


def layers(C, high=60.):
    """The country's beds: heights of their joints, and how far each stands out. The same in every piece."""
    g = np.random.default_rng(C.seed + 900); z = [-6.]
    while z[-1] < high:
        z.append(z[-1] + C.beds[0] * (C.beds[1] / C.beds[0]) ** g.random())
    z = np.array(z); out = g.uniform(-1, 1, len(z)) * C.proud
    return z, out


def base(C, z):
    d = -C.lean * z + C.foot[0] * np.exp(-np.maximum(z, 0) / max(C.foot[1], .01))
    for h, half, deep in ([C.notch] if C.notch else []):
        d = d - deep * np.exp(-((z - h) / half) ** 4)
    for h, thick, out in C.hard:
        d = d + out * (np.abs(z - h) < thick / 2)
    return d


def outline(C, z):
    """How far out the face stands at each height, at the end of every piece of this country."""
    from scipy.ndimage import gaussian_filter1d
    q = np.arange(-6, 60, .04); b, out = layers(C); d = base(C, q) + out[np.clip(np.searchsorted(b, q, 'right') - 1, 0, len(out) - 1)]
    return np.interp(z, q, gaussian_filter1d(d, max(C.wear, .06) / .04))


def relief(C, seed, s, z, Q, length, closed=False):
    """(out, tone, open): metres out from the outline's mean, a tone -1..1 a block, and how near an open joint, at points of the face."""
    g = np.random.default_rng(seed); b, out = layers(C)
    zz = z + C.warp * _noise(Q, seed + 1, 3.1, 2) + C.dip * (s - length / 2); ss = s + C.warp * 1.4 * _noise(Q, seed + 2, 2.7, 2) + (0 if closed else C.slant * _noise(Q, seed + 12, 8., 2))
    k = np.clip(np.searchsorted(b, zz, 'right') - 1, 0, len(b) - 2)
    if closed:
        n = max(2, round(length / np.mean(C.joints))); w = g.uniform(*C.joints, n); j = np.r_[0, np.cumsum(w)] * length / w.sum()
    else:                                           # joints enough to reach past both ends, however beds slide them
        far = 2. * C.joints[1] + 1.; w = g.uniform(*C.joints, int((length + 2 * far + C.joints[1]) / C.joints[0]) + 2); j = np.r_[0, np.cumsum(w)] - far - g.uniform(0, C.joints[1]); n = int(np.searchsorted(j, length + far)) + 1; j = j[:n + 1]
    sh = g.uniform(-.5, .5, len(b)) * C.stagger * np.mean(C.joints); u = ss + sh[k]
    if closed:
        u = np.mod(u, length)
    c = np.clip(np.searchsorted(j, u, 'right') - 1, 0, n - 1); wide = j[c + 1] - j[c]; ls = (u - j[c]) / wide; lz = (zz - b[k]) / (b[k + 1] - b[k])
    col = g.uniform(-1, 1, n) * C.setback; blk = g.uniform(-1, 1, (len(b), n)); tx, tz = g.uniform(-1, 1, (2, len(b), n)); deep = g.uniform(.25, 1.2, n + 1); deep[g.random(n + 1) < .3] = .1
    if closed:
        deep[-1] = deep[0]
    near = np.maximum(np.minimum(ls, 1 - ls), 0) * wide; edge = deep[np.where(ls < .5, c, c + 1)]
    if C.flute:                                     # rain: ridges between gullies, deeper as they go down, each gully joined by smaller ones
        f = (4 * ls * (1 - ls)) ** .7; f2 = np.abs(np.mod(ss * 2.7 / np.mean(C.joints) + .7 * _noise(Q, seed + 6, 1.7, 2), 1) - .5) * 2
        d = C.flute * ((f - .6) * (.55 + .45 * edge) + .25 * (f2 - .5)); opened = 1 - f; d = d + out[k] + col[c] * .5
    else:
        opened = np.exp(-(near / C.crack[0]) ** 1.3) * edge
        d = out[k] + col[c] + blk[k, c] * C.block + C.tilt * wide * (ls - .5) * tx[k, c] - C.tilt * (b[k + 1] - b[k]) * (lz - .5) * (.6 + tz[k, c]) - C.crack[1] * opened
    seam = np.exp(-(np.clip(np.minimum(lz, 1 - lz), 0, 1) * (b[k + 1] - b[k]) / C.seam[0]) ** 1.3) * g.uniform(.2, 1, len(b))[k]; d = d - C.seam[1] * seam
    if C.chip:                                      # corners break off: more where the noise says so, none elsewhere
        zn = np.minimum(lz, 1 - lz) * (b[k + 1] - b[k]); d = d - C.chip * ease(.5 + 1.3 * _noise(Q, seed + 13, 1.5, 3)) * (np.exp(-near / .22) + np.exp(-zn / .18))
    d = d + C.sway * _noise(Q * (1, 1, .45), seed + 14, 7., 2)
    d = d + C.rough[0] * _noise(Q, seed + 3, C.rough[1], 4, .6)
    return d, blk[k, c], np.clip(opened + .6 * seam, 0, 1)


def ease(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def simplify(V, T, tris):
    import fast_simplification as fs
    if len(T) > tris:
        _, i, k = np.unique(np.round(V, 4), axis=0, return_index=True, return_inverse=True); T = k.ravel()[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; v0, t0 = V[i].astype('f4'), T.astype('i4')
        for agg in (3, 5, 7, 9):                    # the gentlest cut that gets there
            V, T = fs.simplify(v0, t0, target_count=int(tris), agg=agg)
            if len(T) < tris * 1.06:
                break
        for _ in range(4):                          # it can stall on slivers: weld them and go again
            if len(T) < tris * 1.06:
                break
            e = float(np.ptp(V, axis=0).max()) / 400 * (1 + 2 * _); _, i, k = np.unique(np.round(V / e), axis=0, return_index=True, return_inverse=True); T = k.ravel()[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; V = V[i]
            if len(T) > tris:
                V, T = fs.simplify(V.astype('f4'), T.astype('i4'), target_count=int(tris), agg=9)
    V, T = np.asarray(V, float), np.asarray(T); a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); T = T[a > 1e-5]
    used, back = np.unique(T, return_inverse=True); return V[used], back.reshape(-1, 3)


def normals(V, T, sharp=.62):
    """One normal a corner: smooth across faces that lie near its own plane, so that an edge stays an edge."""
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); u = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); at = T.ravel(); face = np.repeat(np.arange(len(T)), 3)
    o = np.argsort(at, kind='stable'); count = np.bincount(at, minlength=len(V)); first = np.r_[0, np.cumsum(count)[:-1]]; c = count[at]; corner = np.repeat(np.arange(len(at)), c); step = np.arange(c.sum()) - np.repeat(np.r_[0, np.cumsum(c)[:-1]], c); by = face[o[first[at[corner]] + step]]      # every face round every corner
    keep = (u[by] * u[face[corner]]).sum(1) > sharp; N = np.stack([np.bincount(corner[keep], n[by[keep], k], len(at)) for k in range(3)], 1); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); return N.reshape(-1, 3, 3), u


def grid(rows, cols, closed=False):
    i = np.arange(rows * cols).reshape(rows, cols)
    if closed:
        i = np.concatenate((i, i[:, :1]), 1)
    a, b, c, d = i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]; return np.concatenate((np.stack((a, b, c), -1).reshape(-1, 3), np.stack((a, c, d), -1).reshape(-1, 3)))


def bend(V, length, turn, radius):
    """From along, out and up to where it stands: straight, or round a corner with a straight piece past each end."""
    s, d, z = V[..., 0], V[..., 1], V[..., 2]
    if not turn:
        return np.stack((s, -d, z), -1)
    a = radians(turn); r = radius * np.sign(a); t = np.clip(s / length, 0, 1) * a; past = s - np.clip(s, 0, length)     # heading turns left round an outer corner, whose middle lies in the hill
    cx, cy = r * np.sin(t), r * (1 - np.cos(t)); return np.stack((cx + past * np.cos(t) + d * np.sin(t), cy + past * np.sin(t) - d * np.cos(t), z), -1)


def sod(V, n, top, out, cell, seed, w, sink=None, back=.26):
    """The turf on a top, as a sheet of its own: it lies 5 cm over the rock, thick as a spade is long, and bends down over the lip to an uneven
    edge, so that no rock comes up through it and its edge follows no triangle. V [rows, cols, 3] is the whole face with its top; n the row of the lip a column, top the first row past it;
    out the way out a column; w 0 at an end, where every piece has one depth. Gives (points, how much of each is bare earth, metres across)."""
    c = np.arange(V.shape[1]); line = np.stack((c * cell, 0 * c, 0 * c), -1); deep = .15 + w * np.clip(.13 * _noise(line, seed + 40, 1.1, 3) + .16 * np.clip(_noise(line, seed + 44, 2.6, 2), 0, 1) ** 1.5, -.09, .30); rows = []; lip = V[n, c]; peak = (V[..., :2] * out[None, :, :2]).sum(-1)
    for q, o, up in ((.96, -back, .03), (1., -.03, 0.), (.78, .035, 0.), (.40, .075, .01), (.05, .045, .035)):
        i = np.clip(n - deep * q / cell, 0, None); a = np.floor(i).astype(int); f = (i - a)[:, None]; p = V[a, c] * (1 - f) + V[np.minimum(a + 1, n), c] * f; stood = np.max([peak[np.minimum(a + k, n), c] for k in range(max(2, int(.3 / cell) + 1))], 0) if q < 1 else (p[:, :2] * out[:, :2]).sum(1)      # the first row goes back into the bank, so that the turf rests on it and no slit is open under its edge
        p = p + out * (stood - (p[:, :2] * out[:, :2]).sum(1) + o - .02 * (q == 1))[:, None]; p[:, 2] = lip[:, 2] - deep * q + up; rows.append(p)
    P = np.concatenate((np.array(rows), V[top:] + (0, 0, .05)))
    if sink is not None: P = P - np.stack((0 * sink, 0 * sink, .55 * sink), -1)[None] - (out * (.5 * sink)[:, None])[None]
    earth = np.zeros(P.shape[:2]); earth[0], earth[1], earth[2], earth[3] = 1., 1., .9, .45; return P, earth, np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]


SOIL = (.95, .52, .80)                         # what the turf row is tinted by where its cut edge shows the earth


def turfed(m, C, V, earth, across, tris, stand_, closed=False, light=None):
    """Lays that sheet: thinned by itself, so that its edge stays its own. stand_(V) gives where it stands."""
    from scipy.spatial import cKDTree
    X = V.reshape(-1, 3); v, t = simplify(X, grid(*V.shape[:2], closed), tris); i = cKDTree(X).query(v)[1]; W = stand_(v); N, u = normals(W, t, .3); f = np.cross(W[t[:, 1]] - W[t[:, 0]], W[t[:, 2]] - W[t[:, 0]])
    lies = (i[t] // V.shape[1]).min(1) >= 4 if closed else slice(None)      # a small top's hanging edge outweighs it: only what lies on top tells which side is up
    if f[lies, 2].sum() < 0: t = t[:, ::-1]; N, u = normals(W, t, .3)
    e = earth.reshape(-1)[i][t][..., None]; k = (1 if light is None else light.reshape(-1)[i][t])[..., None] if light is not None else 1.; y = np.repeat(across, V.shape[1])[i][t]; s = v[t][..., 0] if not closed else v[t][..., 0] * .8 + v[t][..., 1] * .6
    if not closed:                                  # its rim is measured along the rim, wherever that turns; what lies flat, from above
        arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[3, :, :2], axis=0), axis=1))]; rim = (i[t] // V.shape[1]).min(1) < 5; s = np.where(rim[:, None], arc[i % V.shape[1]][t], s); y = np.where(rim[:, None], y, y[..., :1] * 0 - v[t][..., 1])
    if closed: y = v[t][..., 1] * .8 - v[t][..., 0] * .6 - v[t][..., 2]
    tone = .90 + .16 * _noise(W[t], 78, 1.7, 3)[..., None]; col = np.array(C.turf) * k * tone * (1 - e) + np.array(C.turf) * np.array(SOIL) * 1.15 * tone * e; N = N + (0, 0, .35); N /= np.linalg.norm(N, axis=-1, keepdims=True); lay(m, 'turf', W[t], s, y, np.clip(col, .03, 1), N)


def solids(P, back, tol=.30, least=.9, limit=28):
    """Convex solids over a sheet of points P [rows, cols, 3], each a patch and the same patch moved by `back`; a patch is halved where its solid would stand off the rock."""
    from scipy.spatial import ConvexHull, QhullError
    todo = [(0, P.shape[0] - 1, 0, P.shape[1] - 1)]; out = []; B = P + back
    def solid(q):
        i, k, j, l = q; a, b = max(1, (k - i) // 6), max(1, (l - j) // 6); r, c = np.unique(np.r_[i:k + 1:a, k]), np.unique(np.r_[j:l + 1:b, l]); X = P[np.ix_(r, c)].reshape(-1, 3)
        H = ConvexHull(np.concatenate((X, B[np.ix_(r, c)].reshape(-1, 3))), qhull_options='QJ'); inside = -(X @ H.equations[:, :3].T + H.equations[:, 3]).max(1); return H.points[H.vertices], float(np.percentile(inside, 93))
    scored = [(solid(q), q) for q in todo]
    while scored:
        scored.sort(key=lambda v: v[0][1]); (h, off), q = scored.pop(); i, k, j, l = q; tall = np.linalg.norm(P[k, (j + l) // 2] - P[i, (j + l) // 2]); wide = np.linalg.norm(P[(i + k) // 2, l] - P[(i + k) // 2, j])
        if off < tol or max(tall, wide) < least or len(out) + len(scored) + 2 > limit or (k - i < 2 and l - j < 2):
            out.append(h); continue
        m = [(i, (i + k) // 2, j, l), ((i + k) // 2, k, j, l)] if (tall >= wide and k - i > 1) or l - j < 2 else [(i, k, j, (j + l) // 2), (i, k, (j + l) // 2, l)]
        for e in m:
            try:
                scored.append((solid(e), e))
            except QhullError:
                pass
    return out


def paint(C, V, T, N, u, info, tint, uvs, cover, at=None):
    """The mesh from its parts. info: {name: value a vertex}; tint(V, N, info) -> rgb a corner; cover: which faces wear turf."""
    m = Mesh(); W = V if at is None else at; here = {k: v[T] for k, v in info.items()}; k = ~cover
    if k.any():
        dress(m, C, W[T][k], uvs[k], np.clip(tint(V[T], N, here), .04, 1.)[k], N[k])
    if cover.any():
        k = cover; p = V[T][k]; lay(m, 'turf', W[T][k], p[..., 0], -p[..., 1], np.clip(here['light'][k][..., None] * np.array(C.turf), .1, 1), N[k])
    return m


def dress(m, C, P, uv, col, N, tile=TILE):
    """Its own sheet on it; or its own row of a sheet of several grounds, turned back at the row's edges."""
    if C.row: lay(m, C.row, P, uv[..., 0] * tile[0], uv[..., 1] * tile[1], col, N, C.mat, wide=TILE[0], move=False)
    else: m._put(C.mat, P, uv, col, N)


def lay(m, row, P, along, across, col, N, mat='cover', fold=True, wide=None, move=True):
    """Triangles on one row of the shared sheet. along and across: metres at each corner. Where a surface is wider than the row it is
    cut on the row's edge and the picture is turned back, so it meets itself; a row of stone is also moved along there, so no figure stands over its own reflection;
    move=False leaves it where it is, for rock that is seen all at once, where that move is a line ruled across it."""
    from sheets.cliff import COVER, ROWS
    p, q = ROWS[row] if isinstance(row, str) else row; wide = wide or COVER; high = (q - p) * wide; P = np.asarray(P, float).reshape(-1, 3, 3); n = len(P); col = np.broadcast_to(col, P.shape) if np.ndim(col) != 1 or len(np.atleast_1d(col)) == 3 else col
    A = np.concatenate((P, np.broadcast_to(np.asarray(N, float), P.shape), col, np.asarray(along, float).reshape(n, 3, 1), np.asarray(across, float).reshape(n, 3, 1) / high), -1); todo = list(A); out = []
    while todo:
        t = todo.pop(); v = t[:, 10]; lo, hi = v.min(), v.max(); c = np.floor(lo + 1e-6) + 1
        if hi <= c + 1e-6 or not fold:
            out.append(t); continue
        up = v > c; k = int(np.flatnonzero(up == (up.sum() == 1))[0]); a, b, d = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; ab = a + (b - a) * (c - a[10]) / (b[10] - a[10]); ad = a + (d - a) * (c - a[10]) / (d[10] - a[10]); ab[10] = ad[10] = c
        todo += [np.stack((a, ab, ad))] + [x for x in (np.stack((ab, b, d)), np.stack((ab, d, ad))) if np.linalg.norm(np.cross(x[1, :3] - x[0, :3], x[2, :3] - x[0, :3])) > 1e-6]
    A = np.array(out); band = np.floor(A[..., 10].mean(1) + 1e-9); f = A[..., 10] - band[:, None]; f = np.clip(np.where(band[:, None] % 2 == 0, f, 1 - f), *((.012, .988) if mat == 'cover' else (.005, .995))); m._put(mat, A[..., :3], np.stack((A[..., 9] / wide + (0 if isinstance(row, str) or not move else (band * .381966 % 1)[:, None]), 1 - (p + (q - p) * f)), -1), A[..., 6:9], A[..., 3:6])


def tube(m, path, r, sides=5, col=1., row='bark', slide=0., cap=False, flat=1.):
    """A root, a log, a stake: round, along points, its thickness at each; the bark runs along it."""
    from sheets.cliff import CELL, COVER, ROWS
    X = np.asarray(path, float); r = np.broadcast_to(np.asarray(r, float), len(X)); f = np.gradient(X, axis=0); f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9); up = np.array((0, 0, 1.)) if abs(f[0, 2]) < .9 else np.array((0, 1., 0)); rows, nor = [], []
    for x, d, q in zip(X, f, r):
        a = np.cross(d, up); a /= max(np.linalg.norm(a), 1e-9); up = np.cross(a, d); t = np.arange(sides + 1) * 2 * pi / sides; n = np.cos(t)[:, None] * a + np.sin(t)[:, None] * up; rows.append(x + q * n * 1.); nor.append(n)
    P, K = np.array(rows), np.array(nor); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))] + slide; p, q = ROWS[row]; V = 1 - (p + (q - p) * (.08 + .84 * np.minimum(np.arange(sides + 1) / (sides // 2), (sides - np.arange(sides + 1)) / (sides - sides // 2)))); C = np.asarray(col, float); C = C if C.ndim == 2 else np.broadcast_to(C.reshape(-1, 1), (len(X), 3))      # one tone, one a point, or a colour a point
    i = np.arange(len(X) * (sides + 1)).reshape(len(X), -1); F = np.concatenate((np.stack((i[:-1, :-1], i[1:, :-1], i[1:, 1:]), -1).reshape(-1, 3), np.stack((i[:-1, :-1], i[1:, 1:], i[:-1, 1:]), -1).reshape(-1, 3)))
    uv = np.stack(np.broadcast_arrays(L[:, None] / COVER, V), -1).reshape(-1, 2); g = P.reshape(-1, 3)[F]; ok = (np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]) * K.reshape(-1, 3)[F].mean(1)).sum(-1); F = np.where((ok < 0)[:, None], F[:, ::-1], F)
    m._put('cover', P.reshape(-1, 3)[F], uv[F], np.repeat(C, sides + 1, 0)[F], K.reshape(-1, 3)[F])
    if cap:                                         # the cut end shows its rings
        cp, cq = ROWS['cells']; u0 = CELL.index('end') / 8
        for e, s in ((0, -1), (len(X) - 1, 1)):
            t = np.arange(sides) * 2 * pi / sides; w = np.stack((u0 + (.5 + .45 * np.cos(t)) / 8, 1 - (cp + (cq - cp) * (.5 + .45 * np.sin(t)))), 1); o = P[e, :sides]
            for k in range(1, sides - 1):
                z = [0, k, k + 1]; tri = o[z]; n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                if n @ f[e] * s < 0: z = z[::-1]; tri = o[z]
                m.tris('cover', tri, w[z], float(np.mean(C)))


def card(m, a, b, down, cell=None, row='cells', col=1., bow=0., N=None, slide=0., cut=1.):
    """A cut-out picture from edge a-b along `down`: a cell (a fern, weed) or a length of hanging turf. Two bends when bow is given."""
    from sheets.cliff import CELL, COVER, ROWS
    a, b, d = (np.asarray(v, float) for v in (a, b, down)); p, q = ROWS[row]; n = np.cross(b - a, d); n /= max(np.linalg.norm(n), 1e-9)
    if cell: i = CELL.index(cell); u = ((i + .02) / 8, (i + .98) / 8)
    else: u = (slide / COVER, (slide + float(np.linalg.norm(b - a))) / COVER)
    t = np.array((0, .5, 1.)) if bow else np.array((0, 1.)); L = [a + d * k - n * bow * 4 * k * (1 - k) for k in t]; R = [b + d * k - n * bow * 4 * k * (1 - k) for k in t]; V = [1 - (p + (q - p) * (.01 + .98 * k * cut)) for k in t]
    for k in range(len(t) - 1):
        m.quad('cover', L[k], R[k], R[k + 1], L[k + 1], [(u[0], V[k]), (u[1], V[k]), (u[1], V[k + 1]), (u[0], V[k + 1])], col, None if N is None else np.broadcast_to(np.asarray(N, float), (4, 3)))


def boxed(V, T, u, tile, shift=(0, 0), level=1.05):
    """Each face takes the sheet from the side it looks to. V is along, out, up, so beds stay level and joints stay upright."""
    p = V[T]; a = np.abs(u * (1.15, 1, level)).argmax(1); uv = np.empty((len(T), 3, 2)); U, W = tile
    for k, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
        q = a == k; uv[q] = np.stack((p[q][..., i] / U, 1 + p[q][..., j] / W), -1) + (np.array(shift) if k == 1 else (.37 * (k + 1), 0 if k == 0 else .21))
    return uv


def shades(V, d, dull):
    from scipy.ndimage import gaussian_filter
    return np.clip((d - gaussian_filter(d, dull)) / .16, -1, 1)


def _plain(P, N, info):
    c = .86 + .16 * info['curve'] - .30 * info['open'] + .07 * info['tone']; return np.repeat(c[..., None], 3, -1)


def run(C, seed, length, high, turn=0, radius=4., fall=(0, 0), seat=1.2, back=2.4, tris=None, limit=1500, shape=None, tint=None, cover=False, ends=(True, True), solid=.8, h=None, tile=None, most=28, under=0., out=0., wide=None):
    """A length of face. fall: metres over which its left and right end sink away. shape(s, z, d) -> d changes the face (a hollow, a stair).
    under: metres of soffit drawn below, going in from its lower edge, for a piece that hangs out; out: how far the whole face stands out.
    back: how far the top goes in from the edge. cover: does the top wear turf. ends: False leaves an end as the rock makes it."""
    from scipy.ndimage import gaussian_filter
    if turn:
        length = abs(radians(turn)) * radius
    h = h or max(.07, min(.11, high / 60 + .03)); lap = [LAP if e and not f else 0. for e, f in zip(ends, fall)]; s = np.linspace(-lap[0], length + lap[1], max(9, round((length + sum(lap)) / h) + 1)); g = np.random.default_rng(seed + 5)
    line = np.stack((s, 0 * s, 0 * s), -1); w = np.ones(len(s))
    for e, t, f in ((ends[0], s, fall[0]), (ends[1], length - s, fall[1])):
        if e and not f:
            w = w * ease(t / BLEND)
    top = high + w * C.top * _noise(line, seed + 8, 3.3, 3)
    b = layers(C)[0]
    for f, t in ((fall[0], s), (fall[1], length - s)):
        if f:                                       # it goes down in the steps its beds make, and is under the ground at its end
            low = .02 if under else -.35; want = low + (top - low) * ease(t / f + .10 * _noise(line, seed + 9, 2., 2) * (t > .3)); step = b[np.clip(np.searchsorted(b, want, 'right') - 1, 0, len(b) - 1)]; q = np.clip((top - want) * 2, 0, 1) * (.85 if not C.flute else .1)
            top = gaussian_filter(want * (1 - q) + np.maximum(step, want - .8) * q, 2); top = np.minimum(top, high + C.top)
    nz, nt = max(5, round((high + seat) / h) + 1), max(3, round(back / (h * 1.6)))
    v = np.linspace(0, 1, nz)[:, None]; sinks = bool(fall[0] or fall[1]); Z = np.minimum(-seat + v * (top.max() + seat), top) if sinks else -seat + v * (top + seat); S = np.broadcast_to(s, Z.shape); Q = np.stack((S, 0 * S, Z), -1)
    d, tone, opened = relief(C, seed, S, Z, Q, length); own = d + base(C, Z)
    for f, t in ((fall[0], s), (fall[1], length - s)):
        if f:
            own = own - .9 * (1 - ease(t / (f * .8)))
    if shape:
        own = shape(S, Z, own)
    E = outline(C, Z); k = np.clip(C.wear / h, .3, 6); D = gaussian_filter(own, k, mode='nearest') if shape is None else gaussian_filter(own, min(k, .8), mode='nearest'); D = D * w + E * (1 - w)
    if sinks:
        D = np.take_along_axis(D, np.minimum(np.arange(nz)[:, None], (Z >= top - 1e-6).argmax(0)), 0)
    past = np.maximum(np.maximum(-s, s - length), 0) / LAP; D = D + out - .45 * past ** 1.4
    t = np.linspace(0, 1, nt)[1:, None] ** 1.2 * back; lip = D[-1]; turned = C.wear * .7 + .05
    Zt = top + turned * (1 - np.exp(-t / .25)) * .6 + w * (.5 * C.top * _noise(np.stack(np.broadcast_arrays(s, t, 0 * s), -1), seed + 11, 1.7, 3)) * ease(t / .5) - .55 * ease((t - back * .62) / (back * .38)) - .2 * past; Dt = gaussian_filter(lip, 1.) * (1 - np.exp(-t / .3)) + lip * np.exp(-t / .3) - t
    V = np.concatenate((np.stack((S, D, Z), -1), np.stack((np.broadcast_to(s, Zt.shape), Dt, Zt), -1))); V[nz - 1, :, 2] -= 0 if sinks else turned * .4
    I = dict(curve=np.concatenate((shades(V, D, .28 / h), 0 * Zt)), open=np.concatenate((opened * w, 0 * Zt)), tone=np.concatenate((tone * w, 0 * Zt)), top=np.concatenate((0 * Z, 0 * Zt + 1)), own=np.concatenate((np.broadcast_to(w, Z.shape), np.broadcast_to(w, Zt.shape))),
             over=np.concatenate((np.clip(np.maximum.accumulate(D[::-1], 0)[::-1] - D, 0, 1.5), 0 * Zt)), edge=np.concatenate((np.broadcast_to(top, Z.shape), np.broadcast_to(top, Zt.shape))), light=np.concatenate((0 * Z + 1, np.broadcast_to(.86 + .14 * _noise(np.stack(np.broadcast_arrays(s, t, 0 * s), -1), 77, 1.4, 2), Zt.shape))))
    if under:
        q = np.linspace(1, 0, max(3, round(under / h / 2)) + 1)[:-1, None]; U = np.stack(np.broadcast_arrays(s, D[0] - under * q, Z[0] - .10 * np.sin(pi * q) + .05 * _noise(np.stack(np.broadcast_arrays(s, q * under, 0 * s), -1), seed + 15, .9, 2) * np.sin(pi * q)), -1); V = np.concatenate((U, V)); I = {k: np.concatenate((np.zeros(U.shape[:2]) + (1. if k in ('own', 'light') else high if k == 'edge' else 0), a)) for k, a in I.items()}
    face_ = V; F = grid(*V.shape[:2]); area = length * (high + back * .6); I['w'] = np.broadcast_to(w, V.shape[:2]); green = None
    if cover:
        n0 = len(V) - nz - nt + 1; first = np.maximum((Z >= top - 1e-6).argmax(0), 2) if sinks else np.full(len(s), nz - 1); going = sum((1 - ease(t / (f * .75)) for f, t in ((fall[0], s), (fall[1], length - s)) if f), np.zeros(len(s))) * (.25 if under else 1.)       # a cap thins out to nothing on the level it lies on, with its turf still over it
        out_ = np.broadcast_to((0, 1., 0), (len(s), 3)); body = V[n0:].copy(); cell = float((top.max() + seat) / (nz - 1)); green = (*sod(np.concatenate((body[:nz], body[nz:])), np.minimum(first, nz - 1), nz, out_, cell, seed, w, going), I['light'][n0 + nz:])
        F = F if sinks else grid(n0 + nz + 2, V.shape[1]); drop = np.r_[0, np.minimum(.05 + .05 * np.arange(nt - 1), .09 if sinks else 9)][:, None] + .05; V = V.copy(); face_ = V.copy(); V[n0 + nz - 1:, :, 2] -= np.where(going > .3, 0, drop) if sinks else drop                 # under the turf the rock only turns in and down
    lip = nz - 1 + (len(V) - nz - nt + 1); m = _finish(C, V, face_, F, I, green, tris or int(np.clip(area * C.area, 160, limit)), tint or _plain, cover, length, turn, radius, high, seat, solid, tile, seed, most); m.lip = lip; return m


def _finish(C, Vr, V, F, I, green, tris, tint, cover, length, turn, radius, high, seat, solid, tile, seed, most):
    from scipy.spatial import cKDTree
    X = Vr.reshape(-1, 3); short = tile is None and length and length < .7 * TILE[0]; tile = tile or (length / max(1, round(length / TILE[0])) if length and not short else TILE[0], TILE[1])
    used = np.unique(F); near = cKDTree(X[used]); wave = lambda v, k, a, b: a * _noise(np.stack((v[:, 0], v[:, 1] * 0, v[:, 2]), -1), seed + k, b, 1)
    def made(n):
        v, t = simplify(X, F, n); i = used[near.query(v)[1]]; info = {k: a.reshape(-1)[i] for k, a in I.items()}; W = bend(v, length, turn, radius); N, _ = normals(W, t, SHARP); _, u = normals(v, t)
        uv = boxed(v, t, u, tile, level=.45 if C.row else 1.05); uv[..., 1] -= C.dip * v[t][..., 0] / tile[1] * (np.abs(u[:, 1:2]) > .5); uv[..., 0] += C.start; uv[..., 1] -= C.flow * C.foot[0] * np.exp(-np.maximum(v[t][..., 2], 0) / max(C.foot[1], .01)) / tile[1] * (np.abs(u * (1.15, 1, .45 if C.row else 1.05)).argmax(1) == 1)[:, None]      # where the face runs out into a foot the sheet goes out with it, and is not drawn long
        uv += np.stack((wave(v, 50, .34, 7.) / tile[0], wave(v, 51, .26, 8.) / tile[1]), -1)[t] * info['w'][t][..., None]      # the picture wanders between its ends, so no two places show the same part of it
        if length:                                  # by its two ends a piece shows what its neighbours do; between them, other parts of the picture, moved along its beds, so that no mark comes again at every joint or every width of the sheet
            q = v[t].mean(1); x = q[:, 0] + .45 * _noise(q, seed + 53, .8, 2); k = np.floor((x - .6) / min(99. if C.row else 4.6, max(.5, length - 1.2))).astype(int); a = x < .6; b = x > length - .6; move = np.random.default_rng(seed + 54).uniform(.22, .78, 12)[np.clip(k, 0, 11)]; uv[..., 0] += np.where(a, 0., np.where(b, 1 - length / tile[0] if short else 0., move))[:, None] * (np.abs(u[:, :1]) <= .7)
        return paint(C, v, t, N, u, info, tint, uv, np.zeros(len(t), bool), W)
    whole, tris = made, int(max(tris, min(MOST, tris * FINE)))
    def made(n):
        m = whole(n * (.80 if green else 1))
        if green: P, e, y, l = green; turfed(m, C, P, e, y, int(n * .22), lambda v: bend(v, length, turn, radius), light=np.concatenate((np.ones((len(P) - len(l), l.shape[1])), l)))
        return m
    m = made(tris); m.far = made(max(36, tris * .06)); m.seat = seat; m.high = high; m.sod = None if green is None else bend(green[0][3], length, turn, radius); m.turf = None if green is None else bend(green[0], length, turn, radius)      # the line it hangs from, and all of it, for what grows there
    P = bend(V, length, turn, radius); mid = radians(turn) / 2; m.hulls = [q for q in solids(P, solid * np.array((-sin(mid), cos(mid), -.35)), limit=most)]
    e = bend(np.array([[0, 0, 0], [length, 0, 0.]]), length, turn, radius); m.ends = [(*e[0, :2].round(4).tolist(), 0.), (*e[1, :2].round(4).tolist(), radians(turn))]; m.face = (V, P); m.up = C.lean * high; m.length = float(length); return m


def stand(C, seed, half, high, sides=6, taper=.35, lean=(0, 0), seat=None, tris=None, limit=900, crown=.35, tint=None, cover=False, square=.5, shape=None, h=None, most=24, tile=None, belly=0., peak=0.):
    """A rock that stands alone, cut from the same beds and joints. half: half its width and depth; taper: how much narrower it is at the top;
    sides: corners of its plan; square: 0 round, 1 straight sided; crown: how far down its top edge is broken away; lean: metres it leans at the top;
    belly: how far it swells between foot and top; peak: how many metres one side of its top has broken lower than the other."""
    from scipy.ndimage import gaussian_filter
    g = np.random.default_rng(seed + 5); half = np.asarray(half, float); seat = seat if seat is not None else min(1.6, .25 * high + .15); r = float(half.mean()); round_ = 2 * pi * r; h = h or float(np.clip(min(r, high) / 16, .03, .13)); n = int(np.clip(round_ / h, 36, 260)); a = np.arange(n) * 2 * pi / n
    at = np.sort(np.arange(sides) + g.uniform(-.28, .28, sides)) * 2 * pi / sides + g.uniform(0, 6); off = g.uniform(.80, 1.02, sides); plane = (off[:, None] / np.maximum(np.cos(a - at[:, None]), .05)).min(0); plan = np.clip(plane, .6, 1.35) * square + (1 - square)
    nz = max(6, round((high + seat) / h) + 1); v = np.linspace(0, 1, nz)[:, None]; top = high * (1 + .5 * crown * _noise(np.stack((np.cos(a), np.sin(a), 0 * a), -1) * r, seed + 8, r * 1.5, 2)); Z = -seat + v * (top + seat)
    q = np.clip(Z / high, 0, 1); R = plan * (1 - taper * q ** 1.4 + belly * np.sin(pi * q)); A = np.broadcast_to(a, Z.shape); S = A * r; Q = np.stack((np.cos(A) * R * half[0], np.sin(A) * R * half[1], Z), -1)
    d, tone, opened = relief(C, seed, S, Z, Q, round_, True); size = min(1., r / 2.2); d = d * size + C.foot[0] * size * np.exp(-np.maximum(Z, 0) / max(C.foot[1], .01))
    for z0, z1, deep in ([C.notch] if C.notch else []):
        d = d - deep * size * np.exp(-((Z - z0) / z1) ** 4)
    for z0, thick, out in C.hard:
        d = d + out * size * (np.abs(Z - z0) < thick / 2)
    if shape:
        d = shape(A, Z, d)
    elif high > 1.5:                                # its top edge is broken back, never a brim
        d = d - .5 * size * ease((Z / top - .80) / .2) ** 1.5 - np.maximum(d, 0) * ease((Z / top - .7) / .2)
    else:                                           # nor has a low one: no bed at its edge stands out over the one below
        d = np.where(Z > .4 * top, np.minimum.accumulate(np.where(Z > .4 * top, d, 9.), 0), d) - .10 * size * ease((Z / top - .75) / .25)
    k = float(np.clip(C.wear * min(1, r) / h, .5, 7)); d = gaussian_filter(d, k, mode=('nearest', 'wrap')); most_ = .66 * R * float(half.min()); d = np.where(d < 0, most_ * np.tanh(d / most_), d) if shape is None else d      # no bed is cut past the middle of a thin top: it would come out on the far side
    ring = lambda R, d: (R * half[0] + d, R * half[1] + d)
    x, y = ring(R, d); rows = [np.stack((np.cos(A) * x, np.sin(A) * y, Z), -1)]; nt = max(4, round(r * .9 / h / 1.4)); t = np.linspace(0, 1, nt)[1:, None]; edge = rows[0][-1]; c0 = edge.mean(0); f = 1 - t
    c = edge[None] * f[..., None] + c0 * (1 - f[..., None]); zc = edge[:, 2] * f + (1 - f) * (float(np.percentile(edge[:, 2], 90)) + crown * .12 * high); c = np.stack((c[..., 0], c[..., 1], zc + np.minimum(1, r) * C.rough[0] * 1.6 * _noise(np.stack((c[..., 0], c[..., 1], 0 * zc), -1), seed + 11, max(.5, r * .7), 3) * np.sin(pi * np.clip(f, 0, 1)) ** .5), -1); rows.append(c)
    V = np.concatenate(rows); V[nz - 1, :, 2] -= .25 * k * h
    if peak: w = ease(.5 + .75 * np.cos(a - 1.1 * seed) + .22 * np.sin(5 * a + seed)); w = np.concatenate((np.broadcast_to(w, Z.shape), w * f + w.mean() * (1 - f))); V[..., 2] -= peak * w * ease((V[..., 2] / high - .62) / .38)      # only its upper part: a way up below it stays as it was
    V[..., :2] += np.asarray(lean, float) * (np.clip(V[..., 2:3], 0, None) / high) ** 1.2
    flat = lambda e: np.concatenate((e, np.zeros(c.shape[:2])))
    I = dict(curve=flat(shades(V, d, max(1, .28 * size / h))), open=flat(opened), tone=flat(tone), top=np.concatenate((0 * Z, 0 * zc + 1)), own=np.ones(V.shape[:2]), over=flat(np.clip(np.maximum.accumulate(x[::-1], 0)[::-1] - x, 0, 1.5)), edge=np.full(V.shape[:2], float(high)), light=np.full(V.shape[:2], .95))
    F = grid(*V.shape[:2], True); T = tris or int(np.clip((round_ * high + 3 * r * r) * C.area, 90, limit)); from scipy.spatial import cKDTree
    X = V.reshape(-1, 3); tree = cKDTree(X); T0 = tile or TILE
    T = int(max(T, min(MOST, T * FINE))); green = None; reps = max(1, round(round_ / T0[0]))
    if cover: o = np.stack((np.cos(a), np.sin(a), 0 * a), -1); green = sod(V, np.full(n, nz - 1), nz, o, float((high + seat) / (nz - 1)), seed, np.ones(n), back=min(.26, .4 * float(half.min())))
    G = grid(nz + 2, n, True) if cover else F
    if cover: X = V.copy(); X[nz - 1:, :, 2] -= .05 + .06 * np.arange(len(V) - nz + 1)[:, None]; X = X.reshape(-1, 3)
    used = np.unique(G); near = cKDTree(X[used])
    def made(count):
        vv, tt = simplify(X, G, count * (.8 if cover else 1)); i = used[near.query(vv)[1]]; info = {k: e.reshape(-1)[i] for k, e in I.items()}; N, u = normals(vv, tt, SHARP); p = vv[tt]
        uv = boxed(vv, tt, u, T0) + np.array((seed * .37 % 1, seed * .23 % 1)); mid_ = p[..., :2].mean(1); side = (u[:, :2] * mid_).sum(1) / np.maximum(np.linalg.norm(mid_, axis=1), 1e-6) > .66; side &= np.linalg.norm(mid_ - np.asarray(lean, float) * (np.clip(p[..., 2].mean(1), 0, None) / high)[:, None] ** 1.2, axis=1) > .45 * r; turn_ = np.arctan2(p[..., 1], p[..., 0]) / (2 * pi); turn_ = turn_ - np.round(turn_ - turn_[:, :1])       # its sides are rolled in the sheet, its flats take it from above; a slim tip is not rolled, for as many widths as go round its foot would be squeezed to streaks there
        uv[side] = np.stack((turn_ * (reps if round_ > .7 * T0[0] else round_ / T0[0]) + seed * .37 % 1, (p[..., 2] + C.flow * (r * taper * np.clip(p[..., 2] / high, 0, 1) ** 1.4 - C.foot[0] * size * np.exp(-np.maximum(p[..., 2], 0) / max(C.foot[1], .01)))) / T0[1] + seed * .23 % 1), -1)[side]; m = paint(C, vv, tt, N, u, info, tint or _plain, uv, np.zeros(len(tt), bool))
        if cover: turfed(m, C, green[0], green[1], green[2], int(count * .25), lambda v: v, True)
        return m
    m = made(T); m.far = made(max(30, T * .06)); m.sod = None if green is None else green[0][3]; m.turf = None if green is None else green[0]; m.seat = seat; m.high = high; m.hulls = []; m.ends = []
    P = np.concatenate((V, V[:, :1]), 1); step = max(1, P.shape[1] // 4); mid = np.array((*(np.asarray(lean, float) * .3), 0.))
    from scipy.spatial import ConvexHull
    cut = [z for z in np.linspace(0, nz - 1, max(2, int(np.ceil((high + seat) / 2.2)) + 1)).astype(int)]      # slices of the whole rock: each a solid through its middle, so nothing falls in
    for i, j in zip(cut[:-1], cut[1:]):
        q = np.concatenate((V[i:j + 1:max(1, (j - i) // 3), ::max(1, n // 14)].reshape(-1, 3), V[j, ::max(1, n // 14)])); m.hulls.append(q[ConvexHull(q, qhull_options='QJ').vertices])
    q = V[nz - 1:, ::max(1, n // 12)].reshape(-1, 3); q = np.concatenate((q, q - (0, 0, .3))); m.hulls.append(q[ConvexHull(q, qhull_options='QJ').vertices]); m.reach = float(np.percentile(np.hypot(V[..., 0], V[..., 1]), 96)); m.face = (V, V); return m


def boulder(C, seed, size, tris=None, worn=.07, sides=9, flat=.72, long=1.25, parts=1, tint=None, beds=True, turn=0., moss=0., rough=.03, joints=1, tile=None, sink=.28, square=.8, tip=.22, grid=None):
    """A loose block, about `size` metres long: planes with worn edges and a bed or two, tipped as it fell. parts: how many blocks it is made of.
    square: 1 breaks along beds and joints into a block with lost corners, 0 is a lump of `sides` planes; tip: how far it lies off level."""
    from .rock import carve
    g = np.random.default_rng(seed); r = size / 2; R = np.array((1., 1 / long, flat)) * r * .92; lobes = [((0, 0, R[2] * .55), R)]
    for i in range(parts - 1):
        a = g.uniform(0, 6.28); k = g.uniform(.45, .65); lobes.append(((cos(a) * r * .75, sin(a) * r * .6, R[2] * .15), R * k * (1, 1.2, 1)))
    tl = g.uniform(-.35, .35, 2); jo = [((1, g.uniform(-.4, .4), g.uniform(-.2, .2)), g.uniform(-.35, .35) * r, max(.03, .05 * r), .22 * r) for _ in range(joints)] if size > .9 else []
    def planes(g):                                  # three pairs of faces, none quite square to the next, and the corners it lost in the fall
        from .rock import _dirs
        t = g.normal(0, tip, 2); a = np.array(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1.))) + g.normal(0, .13, (6, 3)); e = np.sign(g.normal(0, 1, (sides, 3))) * g.uniform(.25, 1, (sides, 3)); e[g.random(sides) < .5, int(g.integers(3))] = 0; d = np.concatenate((a, e)); d /= np.linalg.norm(d, axis=1, keepdims=True); off = np.r_[g.uniform(.80, .94, 6), .86 * np.abs(d[6:]).sum(1) * g.uniform(.78, .92, sides)]
        cx, sx, cy, sy = cos(t[0]), sin(t[0]), cos(t[1]), sin(t[1]); d = d @ np.array(((1, 0, 0), (0, cx, sx), (0, -sx, cx))) @ np.array(((cy, 0, -sy), (0, 1, 0), (sy, 0, cy))); return d, off
    m = carve(seed, lobes, int(FINE * (tris or np.clip(110 * size ** 1.05, 60, 880))), worn=worn, sides=sides, beds=(max(.18, .42 * r), .07 * r, tuple(tl)) if beds else None, joints=jo, rough=1.5 * rough * r, moss=0., depth=sink * size, grid=grid or (68 if size < 2 else 96), mat=C.mat, planes=planes if square else None)
    for q in (m, m.far):                            # carve colours for its own sheet: read its light and dark back, and give the country's
        rows = []
        for P, UV, K, N in q.parts[C.mat]:
            u = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-12); f = P.reshape(-1, 3); V = np.stack((f[:, 0], -f[:, 1], f[:, 2]), -1); k = K.mean(-1)
            info = dict(curve=np.clip((k / .9 - .95) / .3, -1, 1), open=0 * k, tone=0 * k + g.uniform(-.6, .6), top=np.zeros_like(k), own=0 * k + 1, over=0 * k, edge=0 * k + size, light=0 * k + 1)
            uv = boxed(V, np.arange(len(V)).reshape(-1, 3), u * (1, -1, 1), tile or TILE, (g.random(), g.random()))
            if size >= 2 and C.flow:                # a great one is rolled in the sheet too: a change of side is no ruled line down its face
                p_ = V.reshape(-1, 3, 3); w_ = u * (1, -1, 1); mid_ = p_[..., :2].mean(1); side = (w_[:, :2] * mid_).sum(1) / np.maximum(np.linalg.norm(mid_, axis=1), 1e-6) > .6; a_ = np.arctan2(p_[..., 1], p_[..., 0]) / (2 * pi); a_ = a_ - np.round(a_ - a_[:, :1]); uv[side] = np.stack((a_ * max(1, round(2 * pi * r * .85 / (tile or TILE)[0])) + g.random(), 1 + p_[..., 2] / (tile or TILE)[1]), -1)[side]
            else: side = np.abs(u * (1.15, 1, 1.05)).argmax(1) != 2
            if C.row:                               # a row of a sheet of several: the stone lies whole within it, where it is no higher than the row
                for q_ in (~side, side):
                    if q_.any(): uv[q_, :, 1] -= uv[q_, :, 1].min() - .012 * (C.row[1] - C.row[0]) * TILE[0] / (tile or TILE)[1]
            rows.append((P, uv, np.clip((tint or _plain)(np.stack((P[..., 0], -P[..., 1], P[..., 2]), -1), N, info), .04, 1), N))
        del q.parts[C.mat]
        for P, uv, K, N in rows: dress(q, C, P, uv, K, N, tile or TILE)
    m.seat = m.depth; m.high = m.top; m.ends = []; return m
