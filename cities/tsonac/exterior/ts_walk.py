"""Walk the city on its collision alone. A player steps up 0.45 m, needs 1.9 m of headroom and a body 0.6 m wide.

Starts on the raft quay; reports every street, stair, door and gate that cannot be reached.
"""
import sys
from math import hypot
from collections import deque
import numpy as np
import ts_build as B
import ts_plan as T
import ts_rocks
from scipy.spatial import ConvexHull
from ts_plan import U
STEP, CLIMB, HEAD = .25, .46, 1.9


def soup(c):
    out = []
    F = np.array([(0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4), (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5)])
    for k, m in c.mesh.items():
        if k == 'Leaf':
            continue
        for o, s, A in m.boxes:
            v = np.array([(x, y, z) for z in (-.5, .5) for y in (-.5, .5) for x in (-.5, .5)]) * s
            out.append((v @ np.asarray(A).T + o)[F])
        out += [np.asarray(t) for t in m.slabs]
    for o, s, A in leaves(c):
        v = np.array([(x, y, z) for z in (-.5, .5) for y in (-.5, .5) for x in (-.5, .5)]) * s
        out.append((v @ A.T + o)[F])
    for p in ts_rocks.solids(c.rocks):
        out.append(p[ConvexHull(p).simplices])
    return np.concatenate(out)


def leaves(c):
    """Each shut door as a box: nobody walks into a house."""
    for d in c.doors:
        w, h = d['size'] if d.get('double') else B.K.LEAF[:2]
        A = B.axes(d['yaw'])
        yield np.array(d['pos']) + A @ (w / 2, 0, h / 2), np.array((w + .1, .12, h + .1)), A


BODY = .2           # a solid this near a cell's middle leaves no room for a body


def filled(c, L):
    """Cells of each layer where a body would stand inside something solid: a wall, a pier, a shut door, a rock."""
    out = np.zeros(L.shape, bool)
    def mark(lo, hi, inside):
        i0, i1 = int((lo[0] - BODY + 56) / STEP), int((hi[0] + BODY + 56) / STEP) + 2; j0, j1 = int((lo[1] - BODY + 48) / STEP), int((hi[1] + BODY + 48) / STEP) + 2
        i0, j0 = max(i0, 0), max(j0, 0); z = L[:, j0:j1, i0:i1]
        if not z.size:
            return
        Y, X = np.meshgrid(np.arange(j0, j0 + z.shape[1]) * STEP - 48, np.arange(i0, i0 + z.shape[2]) * STEP - 56, indexing='ij')
        for up in (CLIMB + .06, .9, 1.35, 1.8):
            q = np.stack((np.broadcast_to(X, z.shape), np.broadcast_to(Y, z.shape), np.nan_to_num(z, nan=-99) + up), -1)
            out[:, j0:j1, i0:i1] |= inside(q)
    for o, s, A in [b for k, m in c.mesh.items() if k != 'Leaf' for b in m.boxes] + list(leaves(c)):
        o, s, A = np.asarray(o, float), np.asarray(s, float) / 2, np.asarray(A, float); r = np.abs(A) @ s
        mark(o - r, o + r, lambda q: (np.abs((q - o) @ A) < s + (BODY, BODY, 0)).all(-1))
    for p in ts_rocks.solids(c.rocks):
        e = ConvexHull(p).equations; mark(p.min(0), p.max(0), lambda q: ((q @ e[:, :3].T + e[:, 3]) < BODY / 2).all(-1))
    return out


def dressed():
    """The solids of all that stands in the outdoor spaces: our own furniture's boxes, and a box round each held thing."""
    import ts_dress, ts_yard
    from lean import Mesh, axes
    m, T, made = Mesh('things'), ts_dress.pieces()['pieces'], {}
    for ours in (True, False):
        for _, r, p, yaw in ts_dress.placed(ours):
            n, A = r['piece'], axes(yaw)
            if ours:
                if n not in made:
                    made[n] = ts_yard.build(n).boxes
                m.boxes += [(p + A @ np.asarray(o), s, A @ np.asarray(B_)) for o, s, B_ in made[n]]
            elif T[n]['kind'] not in ('rug', 'over', 'hung'):
                s = np.array(T[n]['size'], float); m.boxes.append((p + A @ np.array((*T[n]['middle'], s[2] / 2)), s, A))
    return m


def walk(c):
    """(triangles, layer heights [k, y, x], cells reached on foot). Cell (0, 0) stands at (-56, -48)."""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    tri = soup(c).astype('f4')
    s = rs.EmbreeScene()
    TriangleMesh(s, tri)
    xs, ys = np.arange(-56, 64, STEP), np.arange(-48, 52, STEP)
    X, Y = np.meshgrid(xs, ys)
    n = X.size
    down = np.tile(np.array((0, 0, -1), 'f4'), (n, 1))
    layers = []
    top = np.full(n, 60.)
    above = np.full(n, 60.)         # underside of whatever is over the present layer
    for i in range(14):
        O = np.column_stack((X.ravel(), Y.ravel(), top)).astype('f4')
        d = np.asarray(s.run(O, down, dists=np.full(n, 200, 'f4'), query='DISTANCE'))
        hit = d < 199
        if not hit.any():
            break
        z = np.where(hit, top - d, np.nan)
        layers.append(z.reshape(X.shape))
        top = np.where(hit, z - .01, -99)
    L = np.stack(layers)                        # surfaces from the top down, floors and undersides alike
    # clear height over each surface, by a ray up
    room = np.full(L.shape, 0.)
    up = -down
    for i in range(len(L)):
        z = L[i].ravel()
        ok = ~np.isnan(z)
        O = np.column_stack((X.ravel(), Y.ravel(), np.where(ok, z + .02, 90))).astype('f4')
        d = np.asarray(s.run(O, up, dists=np.full(n, 100, 'f4'), query='DISTANCE'))
        room[i] = np.where(ok, d, 0).reshape(X.shape)
    stand = (~np.isnan(L)) & (room >= HEAD) & ~filled(c, L)
    # a body needs clear cells either side at knee height
    wide = np.zeros_like(stand)
    for k in range(len(L)):
        ok = stand[k].copy()
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            q = np.roll(L, (-dy, -dx), (1, 2))
            free = np.zeros(ok.shape, bool)
            blocked = ((q > L[k] + .9) & (q < L[k] + 2.0)).any(0)
            ok &= ~blocked
        wide[k] = ok
    seen = np.zeros_like(wide)
    j0, i0 = int((-9 + 48) / STEP), int((46 + 56) / STEP)
    k0 = int(np.nanargmin(np.where(wide[:, j0, i0], abs(L[:, j0, i0] - T.Q), np.nan)))
    Q = deque([(k0, j0, i0)]); seen[k0, j0, i0] = True
    while Q:
        k, j, i = Q.popleft()
        z = L[k, j, i]
        for dj, di in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            a, b = j + dj, i + di
            if not (0 <= a < L.shape[1] and 0 <= b < L.shape[2]):
                continue
            for q in range(len(L)):
                if wide[q, a, b] and not seen[q, a, b] and abs(L[q, a, b] - z) <= CLIMB:
                    seen[q, a, b] = True; Q.append((q, a, b))
    return tri, L, seen


def eyes(c, step=4):
    """Where people's eyes are: over every metre of ground that can be walked to."""
    tri, L, seen = walk(c); k, j, i = np.nonzero(seen); q = (j % step == 1) & (i % step == 1)
    return np.stack((i[q] * STEP - 56, j[q] * STEP - 48, L[k[q], j[q], i[q]] + 1.65), 1)


def main(show=None):
    c = B.city()
    if '--bare' not in sys.argv:
        c.mesh['things'] = dressed()
    tri, L, seen = walk(c)
    near = lambda x, y, z, r=.6: any(seen[k, j, i] and abs(L[k, j, i] - z) < .5 for j in range(int((y - r + 48) / STEP), int((y + r + 48) / STEP) + 1) for i in range(int((x - r + 56) / STEP), int((x + r + 56) / STEP) + 1) for k in range(len(L)))
    full = filled(c, L); taken = lambda x, y, z: any(full[k, int((y + 48) / STEP + .5), int((x + 56) / STEP + .5)] and abs(L[k, int((y + 48) / STEP + .5), int((x + 56) / STEP + .5)] - z) < .3 for k in range(len(L)))
    bad = []
    for name, rs_ in T.FLATS.items():
        for q in rs_:
            a = T.m2(q)
            xx, yy = np.meshgrid(np.arange(a[0] + .4, a[2] - .3, .5), np.arange(a[1] + .4, a[3] - .3, .5))
            free = [abs(x + 17) > 3.6 and hypot(x, y) > 8.9 and hypot(x - T.RING[0], y - T.RING[1]) > T.RING[2] and not taken(x, y, q[4]) for x, y in zip(xx.ravel(), yy.ravel())]
            xx, yy = xx.ravel()[free], yy.ravel()[free]
            if (a[2] - a[0]) * (a[3] - a[1]) < 1:       # a patch of paving that fills a corner
                continue
            hits = np.mean([near(x, y, q[4], .3) for x, y in zip(xx.ravel(), yy.ravel())]) if xx.size else 1
            if hits < .8:
                bad.append(('street', name, q, round(float(hits), 2)))
    for st in T.STAIRS:
        a = T.m2(st[1:5])
        if not near((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, (st[6] + st[7]) / 2):
            bad.append(('stair', *st))
    for d in c.doors:
        leaf = d['size'][0] if d.get('double') else B.K.LEAF[0]
        a = d['yaw']
        p = np.array(d['pos'][:2]) + np.array((np.cos(a), np.sin(a))) * leaf / 2 + np.array((np.sin(a), -np.cos(a))) * 1.1
        if not near(*p, d['sill'], .45):
            bad.append(('door', d['name'], p.round(2).tolist(), round(float(d['sill']), 2)))
    if not near(-36, T.PYR['y'], B.SUMMIT, 1.5):
        bad.append(('summit',))
    print('reached', round(seen.any(0).sum() * STEP ** 2), 'm2; collision', len(tri), 'triangles; faults', len(bad))
    for b in bad:
        print(' ', b)
    if show:
        from PIL import Image
        top_ = np.where(seen, L, -9).max(0)
        im = np.zeros((*top_.shape, 3), 'u1')
        im[...] = (40, 40, 44)
        any_ = (~np.isnan(L)).any(0); im[any_] = (96, 78, 66)
        t = ((top_ - 0) / 20).clip(0, 1)
        im[top_ > -5] = np.stack((90 + 160 * t, 210 - 70 * t, 120 - 60 * t), -1)[top_ > -5].astype('u1')
        Image.fromarray(im[::-1]).resize((im.shape[1] * 3, im.shape[0] * 3), 0).save(show)
    return bad


if __name__ == '__main__':
    sys.exit(bool(main(sys.argv[1] if len(sys.argv) > 1 else None)))
