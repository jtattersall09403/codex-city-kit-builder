"""The few cuts Gideon's furniture is made with. Metres; front to -y; every board has a thickness, eased edges and grain along its length.

Sheets (512 pixels a metre, all from kits/core/sheets): `oak` the town joiners' brown oak, `tar` the ships' and old offices' darkened oak, `metal` iron
over bronze, `fibre` rope and rush, `cloth` wool, `slab` worn stone. `python joinery.py` draws them into work/furniture-sheets; nothing drawn is kept in git.
"""
import hashlib, inspect, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT / 'kits/core') not in sys.path:
    sys.path.insert(0, str(ROOT / 'kits/core'))
from lite import craft, mesh                                    # noqa: E402
from lite.mesh import Mesh                                      # noqa: E402
from sheets import cloth, fibre, field, metal, stone, wood      # noqa: E402

SHEETS = ROOT / 'work/furniture-sheets'
CLOTH = cloth.Cloth(cells=dict(red=((118, 40, 34), (190, 160, 112), 'fringe:band'), blue=((52, 70, 92), (184, 164, 122), 'fringe:stripe'),
                               ochre=((168, 124, 62), (92, 50, 38), 'fringe:step'), linen=((176, 162, 134), (128, 108, 84), 'straight:plain')), fade=.2, dirt=.25)
DRAW = dict(oak=lambda: wood.timber(wood.Wood(base=(116, 82, 54), grey=.12, wear=.22, checks=.12, knots=2.5, rings=110., tool='planed', joints=False, depth=.12, seed=5)),
            tar=lambda: wood.timber(wood.Wood(base=(88, 62, 44), grey=.10, smoke=.15, wear=.3, checks=.2, knots=3., tool='adze', joints=False, depth=.2, seed=9)),
            metal=lambda: metal.pair(metal.Metal(), metal.BRONZE), fibre=lambda: fibre.fibre(fibre.Fibre(age=.25)), cloth=lambda: cloth.cloth(CLOTH), slab=stone.slab)
METRES = dict(oak=wood.METRES, tar=wood.METRES, metal=metal.METRES, fibre=fibre.METRES, cloth=cloth.METRES, slab=4.)
SKINS = dict(oak=(1., None, 30, .25), tar=(1., None, 30, .25), metal=(1., None, 160., 1.), fibre=(1., None, 12, .12), cloth=(1., None, 12, .1), slab=(1., None, 30, .25))
mesh.TILE.update(METRES)
OAK, TAR = (craft.Stock(k, wood.rows(), wood.METRES) for k in ('oak', 'tar'))
IRON, BRONZE = (craft.Stock('metal', metal.rows(i), metal.METRES, 'iron', whole=metal.EDGED) for i in (0, 1))
ROPE = craft.Stock('fibre', fibre.rows(), fibre.METRES)
BOARDS = ('board0', 'board1', 'board2', 'board3')


def draw():
    SHEETS.mkdir(parents=True, exist_ok=True)
    for k, f in DRAW.items():
        key = hashlib.md5((inspect.getsource(sys.modules[f.__module__]) if k == 'slab' else inspect.getsource(sys.modules[__name__]).split('METRES =')[0]).encode()).hexdigest()
        mark = SHEETS / f'{k}.key'
        if not mark.exists() or mark.read_text() != key:
            r = f()
            field.save(SHEETS, k, *r[:4], alpha=r[4] if len(r) > 4 else None)
            for a, b in (('_d', ''),):
                (SHEETS / f'{k}{a}.png').replace(SHEETS / f'{k}{b}.png')
            mark.write_text(key)


def shade(*p):
    """Each board its own tone, the same every time."""
    return .84 + .16 * (math.sin(sum(v * w for v, w in zip(p, (127.1, 311.7, 74.7, 53.3)))) * 43758.5453 % 1)


def wd(m, x0, x1, y0, y1, z0, z1, S=OAK, col=1., arris=.004, ends=(True, True), beam=None):
    """A board or post between two corners, its grain along its longest side."""
    d = np.array([x1 - x0, y1 - y0, z1 - z0])
    a = int(np.argmax(d))
    c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    p, q = c.copy(), c.copy()
    p[a], q[a] = (x0, y0, z0)[a], (x1, y1, z1)[a]
    w, h, up = {0: (d[1], d[2], (0, 0, 1)), 1: (d[0], d[2], (0, 0, 1)), 2: (d[0], d[1], (0, 1, 0))}[a]
    k = int(abs(c @ (71, 37, 53)) * 10)
    narrow = max(w, h) < .13 if beam is None else beam
    craft.member(m, p, q, w, h, S, f'beam{k % 2}' if narrow else BOARDS[k % 4], arris=min(arris, .2 * min(w, h)), up=up, col=col * shade(*c, d[a]), seed=k, ends=ends)


def bar(m, a, b, w, h, S=OAK, col=1., up=(0, 0, 1), arris=.004, taper=1.):
    """A slanting timber."""
    craft.member(m, a, b, w, h, S, 'beam0' if 'beam0' in S.rows else 'bar', arris=arris, up=up, col=col * shade(*a, *b[:1]), seed=int(abs(np.sum(a)) * 100), taper=taper)


def boards(m, x0, x1, y0, y1, z0, z1, n, S=OAK, gap=.003, along='x', col=1.):
    """A top or a side of n boards, each a hair higher or lower than the next."""
    q = np.linspace(0, 1, n + 1)
    q[1:-1] += [.04 * math.sin(7 * i + x1 * 9) / n * 2 for i in range(1, n)]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        dz = .0015 * (i % 2)
        if along == 'x':
            wd(m, x0, x1, y0 + (y1 - y0) * a + gap * (i > 0), y0 + (y1 - y0) * b, z0, z1 - dz, S, col, beam=False)
        elif along == 'y':
            wd(m, x0 + (x1 - x0) * a + gap * (i > 0), x0 + (x1 - x0) * b, y0, y1, z0, z1 - dz, S, col, beam=False)
        else:                                   # upright boards side by side
            wd(m, x0 + (x1 - x0) * a + gap * (i > 0), x0 + (x1 - x0) * b, y0 + dz, y1, z0, z1, S, col, beam=False)


def frame_uv(P, S, row, long):
    """Board row uv for a flat face; long: the axis of the grain."""
    P = np.asarray(P, float)
    o = [i for i in range(3) if i != long and np.ptp(P[:, i]) > 1e-6]
    o = max(o, key=lambda i: np.ptp(P[:, i])) if o else (long + 1) % 3
    t = (P[:, o] - P[:, o].min())
    return P[:, long] / S.metres + P[0, o] * .7, o, t


def raised(m, x0, x1, z0, z1, y, S=OAK, n=-1, sink=.019, lift=.013, bev=.05, col=1., arch=False):
    """A raised panel in its frame, facing -y (n=-1) or +y: a sunk edge, a bevel and a flat field, its grain upright. arch: a round-headed field."""
    y0, y1 = y - n * sink, y - n * (sink - lift)
    b = min(bev, .28 * min(x1 - x0, z1 - z0))
    out = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    k = int(abs(x0 * 71 + z0 * 37 + y * 13) * 10) % 4
    va, vb = S.v(BOARDS[k], 0.), S.v(BOARDS[k], 1.)
    uv = lambda q: [(z / S.metres + x0 * .7 + k * .13, va + (vb - va) * (.02 + .96 * (x - x0) / (x1 - x0))) for x, z in q]
    c = col * shade(x0, z0, y)
    if arch:
        r = (x1 - x0) / 2 - b
        A = np.linspace(0, math.pi, 7)
        cx, cz = (x0 + x1) / 2, z1 - b - r
        ins = [(x0 + b, z0 + b), (x1 - b, z0 + b)] + [(cx + r * math.cos(t), cz + r * math.sin(t)) for t in A]
        rim = [(x0, z0), (x1, z0)] + [(x1, cz), (x1, cz + r * .55), (x1, z1), (cx, z1), (x0, z1), (x0, cz + r * .55), (x0, cz)]
    else:
        ins, rim = [(x0 + b, z0 + b), (x1 - b, z0 + b), (x1 - b, z1 - b), (x0 + b, z1 - b)], out
    P = lambda q, yy: np.array([(x, yy, z) for x, z in q])
    F, U = P(ins, y1), np.array(uv(ins))
    m.poly(S.mat, F if n < 0 else F[::-1], U if n < 0 else U[::-1], c)
    R, V = P(rim, y0), np.array(uv(rim))
    for i in range(len(ins)):
        j = (i + 1) % len(ins)
        q = [(R[i], V[i]), (R[j], V[j]), (F[j], U[j]), (F[i], U[i])]
        if np.linalg.norm(R[i] - R[j]) < 1e-6:
            q = q[1:]
        q = q if n < 0 else q[::-1]
        m.poly(S.mat, [p for p, _ in q], [u for _, u in q], c * light(np.cross(q[1][0] - q[0][0], q[2][0] - q[1][0])))


def light(n):
    """A bevel is seen by its tone: paler where dust and light lie on it, darker where it looks down."""
    return .90 + .26 * float(np.clip(n[2] / max(np.linalg.norm(n), 1e-12) * 2.2, -1, 1)) if len(n) else 1.


def openness(m, reach=.40, low=.42, n=20):
    """Shade in the corners, under tops and at the back of shelves, into the vertex colours: how much is open round each corner of each face."""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    from lite.shade import rays
    T = np.concatenate([r[0] for rows in m.parts.values() for r in rows]).astype('f4')
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    scene = rs.EmbreeScene()
    TriangleMesh(scene, T)
    if lo[2] > -.001:
        TriangleMesh(scene, np.array([[(-9, -9, 0), (9, -9, 0), (9, 9, 0)], [(-9, -9, 0), (9, 9, 0), (-9, 9, 0)]], 'f4'))
    for mat, rows in m.parts.items():
        for k, (P, U, C, N) in enumerate(rows):
            if mat in ('cloth', 'fibre'):                # thin and laid twice: it would shade itself
                continue
            flat_n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            flat_n = np.repeat((flat_n / np.maximum(np.linalg.norm(flat_n, axis=1), 1e-12)[:, None])[:, None], 3, 1).reshape(-1, 3)
            q = (P * .94 + P.mean(1, keepdims=True) * .06).reshape(-1, 3)
            up = np.where(np.abs(flat_n[:, 2:3]) > .9, [[1., 0, 0]], [[0, 0, 1.]])
            t = np.cross(up, flat_n)
            t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
            b = np.cross(flat_n, t)
            got = np.zeros(len(q))
            O = (q + flat_n * .003).astype('f4')
            for d in rays(n):
                w = (t * d[0] + b * d[1] + flat_n * d[2]).astype('f4')
                got += np.clip(np.asarray(scene.run(O, w, query='DISTANCE', dists=np.full(len(O), reach, 'f4'))) / reach, 0, 1) ** .7
            got = got / n
            rows[k] = (P, U, C * (low + (1 - low) * got.reshape(-1, 3))[..., None], N)


def panelled(m, x0, x1, z0, z1, y, k, S=OAK, n=-1, t=.028, rail=.075, stile=.07, foot=None, arch=False, col=1.):
    """A framed wall of k raised panels: rails between stiles, pegged where they meet. Its face lies at y."""
    f = foot or rail
    a, b = sorted((y, y - n * t))
    for z, h in ((z0, f), (z1 - rail, rail)):
        wd(m, x0, x1, a, b, z, z + h, S, col, ends=(False, False))
    w = (x1 - x0 - stile * (k + 1)) / k
    for i in range(k + 1):
        q = x0 + i * (w + stile)
        wd(m, q, q + stile, a - .0015, b + .0015, z0 + f - .001, z1 - rail + .001, S, col, ends=(False, False))
        for z in (z0 + f * .5, z1 - rail * .5):
            peg(m, (q + stile / 2, y, z), (0, n, 0), S)
        if i < k:
            raised(m, q + stile, q + stile + w, z0 + f, z1 - rail, y, S, n, arch=arch, col=col)
            wd(m, q + stile, q + stile + w, y - n * t * .75 - .002, y - n * t * .75 + .002, z0 + f, z1 - rail, S, col * .7, 0, (False, False), False)


def peg(m, at, n, S=OAK, r=.009):
    """The end of a trenail, a hair proud."""
    at, n = np.asarray(at, float), np.asarray(n, float)
    s = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0))
    t = np.cross(n, s)
    A = np.linspace(0, math.tau, 6, endpoint=False)
    P = np.array([at + n * .0015 + (s * math.cos(q) + t * math.sin(q)) * r for q in A])
    if np.cross(P[1] - P[0], P[2] - P[1]) @ n < 0:
        P = P[::-1]
    v = S.v('end', .5)
    m.poly(S.mat, P, [(.12 + .010 * math.cos(q), v + .010 * math.sin(q)) for q in A], .62)


def turned(m, at, axis, prof, S, row, sides=8, col=1., cap=True):
    """craft.turned; but wood keeps its grain along the axis, as it is turned out of a billet."""
    if S.mat not in ('oak', 'tar'):
        return craft.turned(m, at, axis, prof, S, row, sides, col, cap)
    row = 'beam0' if row not in S.rows or row == 'end' else row
    at = np.asarray(at, float)
    f, x, y = craft.frame(at, at + np.asarray(axis, float))
    A = np.linspace(0, math.tau, sides + 1)
    P = np.array(prof, float)
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    wide = min(.96, max(.2, math.tau * P[:, 1].max() / S.tall(row)))
    G = np.array([[at + f * z + (x * math.cos(t) + y * math.sin(t)) * r for t in A] for z, r in P])
    o = abs(at @ (3.1, 1.7, .9)) % 1
    v = S.v(row, .02 + wide * np.abs(((A / math.tau * 2 + .1) % 2) - 1))        # there and back, so the two edges meet
    U = np.stack(np.broadcast_arrays((run / S.metres + o)[:, None], v[None]), -1)
    out = np.cross(G[0, 1] - G[0, 0], f) @ (G[len(P) // 2, 0] - at - f * P[len(P) // 2, 0])
    m.grid(S.mat, G, U, col, smooth=True, flip=out < 0)
    if cap:
        for g, n, (z, r) in ((G[0], -f, P[0]), (G[-1], f, P[-1])):
            if r > .004:
                q = g[:-1]
                q = q if np.cross(q[1] - q[0], q[2] - q[1]) @ n > 0 else q[::-1]
                c = S.v('end', .5)
                m.poly(S.mat, q, [(.125 / 2 + ((p - at) @ x) / 2.2 * min(1, .1 / r), c + ((p - at) @ y) / 2.2 * min(1, .1 / r)) for p in q], col * .9)


def post(m, x, y, z0, z1, prof, S=OAK, sides=8, col=1.):
    """A turned post: prof is (share of its height, radius)."""
    h = z1 - z0
    turned(m, (x, y, z0), (0, 0, 1), [(a * h, r) for a, r in prof], S, 'beam0', sides, col * shade(x, y, z0), cap=True)


BALUSTER = [(0, .026), (.06, .026), (.08, .016), (.14, .030), (.34, .034), (.58, .017), (.80, .015), (.84, .025), (.88, .017), (.94, .026), (1, .026)]


def knob(m, x, y, z, r=.013, S=BRONZE, n=-1):
    craft.turned(m, (x, y, z), (0, n, 0), [(-.002, r * .5), (r * .9, r * .5), (r * 1.3, r), (r * 2.0, r * .7), (r * 2.2, 0.001)], S, 'worn', 5, cap=False)


def strap(m, a, b, w=.034, t=.006, S=IRON, up=(0, 0, 1)):
    """A forged strap lying on the wood, a nail at each end. It lies in the plane whose normal is `up`."""
    a, b, u = (np.asarray(q, float) for q in (a, b, up))
    craft.member(m, a + u * t * .3, b + u * t * .3, w, t, S, 'strap', arris=.0014, up=up, seed=int(abs(a.sum()) * 97))
    for q in (a * .88 + b * .12, a * .12 + b * .88):
        craft.pin(m, q - u * .02, q + u * t * .75, .006, S, 'worn', 5, (False, True))


def flat(m, ring, y0, y1, S=OAK, col=1.):
    """A board sawn to an outline of (x, z), its faces at y0 (front) and y1."""
    ring = np.asarray(ring, float)
    nx = np.roll(ring, -1, 0)
    if (ring[:, 0] * nx[:, 1] - ring[:, 1] * nx[:, 0]).sum() < 0:
        ring = ring[::-1]
    lo, d = ring.min(0), np.ptp(ring, axis=0)
    a = int(d[1] > d[0])
    row = BOARDS[int(abs(lo.sum() * 31 + y0 * 17)) % 4]
    f = min(1., d[1 - a] / S.tall(row))
    U = np.column_stack((ring[:, a] / S.metres + y0 * .7, S.v(row, (ring[:, 1 - a] - lo[1 - a]) / max(d[1 - a], 1e-6) * f)))
    P = lambda y: np.column_stack((ring[:, 0], np.full(len(ring), y), ring[:, 1]))
    c = col * shade(*lo, y0)
    m.poly(S.mat, P(y0), U, c)
    m.poly(S.mat, P(y1)[::-1], U[::-1], c)
    va, vb = S.v('edge', 0.), S.v('edge', min(1., (y1 - y0) / S.tall('edge')))
    F, B, run = P(y0), P(y1), 0.
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        L = np.linalg.norm(ring[j] - ring[i])
        m.quad(S.mat, F[j], F[i], B[i], B[j], [((run + L) / S.metres, va), (run / S.metres, va), (run / S.metres, vb), ((run + L) / S.metres, vb)], c * .93)
        run += L


def side(m, ring, x0, x1, S=OAK, col=1.):
    """A board sawn to an outline of (y, z), standing between x0 and x1."""
    k = Mesh()
    flat(k, [(-y, z) for y, z in ring], x0, x1, S, col)            # drawn facing front, then turned to look to -x
    for mat, rows in k.parts.items():
        for P, U, C, N in rows:
            m._put(mat, np.stack([P[..., 1], -P[..., 0], P[..., 2]], -1), U, C, np.stack([N[..., 1], -N[..., 0], N[..., 2]], -1))


def arched(x0, x1, z0, z1, rise, n=6):
    """A rail whose under side is a low round arch."""
    A = np.linspace(0, math.pi, n + 1)
    c, r = (x0 + x1) / 2, (x1 - x0) / 2 - .02
    return [(x0, z1), (x0, z0), (c - r, z0)] + [(c - r * math.cos(t), z0 + rise * math.sin(t)) for t in A[1:-1]] + [(c + r, z0), (x1, z0), (x1, z1)]


def twice(m, mat):
    """The other side of the sheet just laid, cut into the same triangles, so that neither side shows through the other."""
    P, U, C, N = m.parts[mat][-1]
    m._put(mat, P[:, ::-1], U[:, ::-1], C[:, ::-1] * .85, -N[:, ::-1])


def weave(m, P, row='mat', col=1., both=True):
    """Rush or matting over a grid of points P[r, c]."""
    P = np.asarray(P, float)
    a, b = fibre.rows()[row]
    u = np.linspace(0, np.linalg.norm(P[0, -1] - P[0, 0]) / fibre.METRES, P.shape[1])
    v = 1 - np.linspace(a, min(b, a + np.linalg.norm(P[-1, 0] - P[0, 0]) / fibre.METRES), P.shape[0])
    U = np.stack(np.broadcast_arrays(u[None], v[:, None]), -1)
    m.grid('fibre', P, U, col)
    if both:
        twice(m, 'fibre')


def wool(m, P, cell, col=1., both=True, at=0.):
    """Cloth over a grid of points P[r, c], r from the rod to the free edge; `cell` is one of the sheet's cloths."""
    P = np.asarray(P, float)
    _, v0, _, v1 = cloth.cells(CLOTH)[cell]
    e = .004
    U = np.stack(np.broadcast_arrays(np.linspace(at, at + np.linalg.norm(P[0, -1] - P[0, 0]) / cloth.METRES, P.shape[1])[None], 1 - np.linspace(v0 + e, v1, P.shape[0])[:, None]), -1)
    m.grid('cloth', P, U, col, flip=True)
    if both:
        twice(m, 'cloth')


if __name__ == '__main__':
    draw()
