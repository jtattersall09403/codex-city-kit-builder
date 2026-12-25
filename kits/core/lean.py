"""Lean game geometry for any city: flat shells, real blocks, trim-sheet UVs, vertex colour, boxes to collide with.

Metres, Z up, counterclockwise faces. Relief lives in shared textures; geometry only carries what changes a
silhouette or catches a real shadow. A chamfer costs triangles but no extra vertices: its corners reuse the
normals of the two faces it joins, so the edge shades round.

A Mesh holds, per material, triangles of (position, normal, uv, rgb). `rgb` is the hand tint; `shade` multiplies
in ray-cast occlusion for a whole scene at once.
"""
from collections import defaultdict
from contextlib import contextmanager
from math import cos, sin, atan2, hypot, floor, ceil, pi
import random
import numpy as np
from shapely import Polygon, LineString, constrained_delaunay_triangles
from shapely.geometry.polygon import orient

Z = np.array((0., 0., 1.))


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) or 1)


class Trim:
    """Rows of one sheet that tiles in U. `rows` maps a name to (v0, v1) in 0..1 from the top; `span` is its width in metres."""

    def __init__(self, material, span, rows):
        self.material, self.span, self.rows = material, span, rows

    def v(self, row, t):
        a, b = self.rows[row]
        return a + (b - a) * t


class Mesh:
    def __init__(self, seed=0, lod=0):
        self.tri = defaultdict(list)      # material -> [array n x 3 x 11]
        self.spare = defaultdict(list)    # the same, of faces left out by `hide`: show_seen puts back those somebody can see after all
        self.boxes = []                   # collision boxes: centre, size, 3x3 axes
        self.slabs = []                   # collision triangles for ramps and irregular floors
        self.lod = lod
        self.thrift = 0                   # chamfers up to this many metres are left to the normal map (one of .042 stands 3 cm off its corner), and wider ones are cut only round a stone's top
        self.r = random.Random(seed)
        self.tint = np.ones(3)

    # -- raw faces ---------------------------------------------------------------------------------------------
    def poly(self, m, p, uv, n=None, rgb=None):
        """A convex fan. n is one normal, or one per corner."""
        p = np.asarray(p, float)
        uv = np.asarray(uv, float)
        if n is None:
            n = np.zeros(3)
            for i in range(1, len(p) - 1):
                n = n + np.cross(p[i] - p[0], p[i + 1] - p[0])
            if np.linalg.norm(n) < 1e-10:
                return
            n = unit(n)
        n = np.broadcast_to(np.asarray(n, float), p.shape)
        c = np.broadcast_to(self.tint if rgb is None else np.asarray(rgb, float) * self.tint, p.shape)
        v = np.column_stack((p, n, uv, c))
        self.tri[m].append(np.stack([np.stack((v[0], v[i], v[i + 1])) for i in range(1, len(v) - 1)]))

    def add(self, other, at=(0, 0, 0), yaw=0., scale=1., tint=None):
        c, s = cos(yaw), sin(yaw)
        R = np.array(((c, -s, 0), (s, c, 0), (0, 0, 1.)))
        at = np.asarray(at, float)
        sc = np.broadcast_to(np.asarray(scale, float), 3)
        for m, parts in other.tri.items():
            for a in parts:
                a = a.copy()
                a[..., :3] = (a[..., :3] * sc) @ R.T + at
                k = a[..., 3:6] / sc
                a[..., 3:6] = (k / np.linalg.norm(k, axis=-1, keepdims=True)) @ R.T
                if tint is not None:
                    a[..., 8:11] *= tint
                self.tri[m].append(a)
        for m, parts in other.spare.items():
            for a in parts:
                a = a.copy(); a[..., :3] = (a[..., :3] * sc) @ R.T + at; k = a[..., 3:6] / sc
                a[..., 3:6] = (k / np.linalg.norm(k, axis=-1, keepdims=True)) @ R.T
                if tint is not None:
                    a[..., 8:11] *= tint
                self.spare[m].append(a)
        for c0, size, A in other.boxes:
            self.boxes.append((R @ (np.asarray(c0) * sc) + at, np.asarray(size) * sc, R @ A))
        for t in other.slabs:
            self.slabs.append((t * sc) @ R.T + at)

    def arrays(self):
        return {m: np.concatenate(v) for m, v in self.tri.items() if v}

    def count(self):
        return sum(len(a) for v in self.tri.values() for a in v)

    def take(self, piece, o=(0, 0, 0), A=np.eye(3)):
        """Add a light-kit piece (lite/mesh.py): its v runs up, ours down."""
        for mat, lot in piece.parts.items():
            for P, UV, C, N in lot:
                self.tri[mat].append(np.concatenate((P @ np.asarray(A).T + o, N @ np.asarray(A).T, np.stack((UV[..., 0], 1 - UV[..., 1]), -1), C), -1))

    # -- collision ---------------------------------------------------------------------------------------------
    def hit(self, centre, size, yaw=0., axes=None):
        if axes is None:
            c, s = cos(yaw), sin(yaw)
            axes = np.array(((c, -s, 0), (s, c, 0), (0, 0, 1.)))
        self.boxes.append((np.asarray(centre, float), np.asarray(size, float), axes))

    # -- blocks ------------------------------------------------------------------------------------------------
    def block(self, m, o, axes, size, uv, chamfer=.03, jitter=0., hide='', taper=0., rgb=None):
        """One dressed stone. `o` is the centre of its foot, axes columns are right, back, up (front looks along -back).

        hide: letters of faces nobody sees, of l r f b d u (left right front back down up). uv(face, a, b, w, h, k)
        maps metres on a face to texture space.
        """
        r = self.r
        A = np.asarray(axes, float)
        w, d, h = size
        if self.lod:
            chamfer = jitter = 0
        c, jitter = min(chamfer, .3 * min(w - 2 * max(taper, 0), d - 2 * max(taper, 0), h)), min(jitter, .12 * min(w - 2 * max(taper, 0), d - 2 * max(taper, 0), h))
        if c <= self.thrift:
            c = 0
        cut = lambda f, g: not self.thrift or 'u' in (f, g)          # which edges are chamfered
        sx, sy, sz = (-1, 1), (-1, 1), (0, 1)
        corner = {}
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1):
                    q = np.array((sx[i] * (w / 2 - taper * k), sy[j] * (d / 2 - taper * k), sz[k] * h))
                    if jitter:
                        q = q + [r.uniform(-1, 1) * jitter, r.uniform(-1, 1) * jitter, r.uniform(-1, .4) * jitter * k]
                    corner[i, j, k] = q
        faces = {'l': (0, 0), 'r': (0, 1), 'f': (1, 0), 'b': (1, 1), 'd': (2, 0), 'u': (2, 1)}
        shown = [f for f in faces if f not in hide]
        inset = {}
        key = r.random()
        for f in shown:
            ax, side = faces[f]
            u, v = [(1, 2), (0, 2), (0, 1)][ax]
            loop = [(0, 0), (1, 0), (1, 1), (0, 1)]
            pts = {}
            for a, b in loop:
                idx = [0, 0, 0]
                idx[ax], idx[u], idx[v] = side, a, b
                q = corner[tuple(idx)].copy()
                # pull away only from edges shared with another visible face
                for t, s in ((u, a), (v, b)):
                    g = [k for k, (x, y) in faces.items() if x == t and y == s][0]
                    if g in shown and cut(f, g):
                        q[t] += c if s == 0 else -c
                pts[tuple(idx)] = q
            inset[f] = pts
            order = [[0, 0, 0] for _ in range(4)]
            for n_, (a, b) in enumerate(loop):
                order[n_][ax], order[n_][u], order[n_][v] = side, a, b
            order = [tuple(x) for x in order]
            q = [pts[x] for x in order]
            if np.cross(q[1] - q[0], q[2] - q[0])[ax] * (1 if side else -1) < 0:
                q, order = q[::-1], order[::-1]
            n = np.zeros(3)
            n[ax] = 1 if side else -1
            W, H = size[u], size[v]
            tex = []
            for p in q:
                a = p[u] + (W / 2 if u < 2 else 0)
                b = p[v] + (H / 2 if v < 2 else 0)
                tex.append(uv(f, a, b, W, H, key))
            self.poly(m, np.asarray(q) @ A.T + o, tex, A @ n, rgb)
        if hide and not self.lod:
            self._spare(m, o, A, size, uv, corner, faces, shown, c, key, rgb)
        if c <= 0:
            return
        names = list(shown)
        for i, f in enumerate(names):
            for g in names[i + 1:]:
                if faces[f][0] == faces[g][0] or not cut(f, g):
                    continue
                share = [k for k in inset[f] if k in inset[g]]
                if len(share) != 2:
                    continue
                a, b = share
                q = [inset[f][a], inset[f][b], inset[g][b], inset[g][a]]
                nf, ng = np.zeros(3), np.zeros(3)
                nf[faces[f][0]] = 1 if faces[f][1] else -1
                ng[faces[g][0]] = 1 if faces[g][1] else -1
                ns = [nf, nf, ng, ng]
                ax, side = faces[f]
                u, v = [(1, 2), (0, 2), (0, 1)][ax]
                tex = []
                for p in q:
                    tex.append(uv(f, p[u] + (size[u] / 2 if u < 2 else 0), p[v] + (size[v] / 2 if v < 2 else 0), size[u], size[v], key))
                if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), nf + ng) < 0:
                    q, ns, tex = q[::-1], ns[::-1], tex[::-1]
                self.poly(m, np.asarray(q) @ A.T + o, tex, np.asarray(ns) @ A.T, rgb)
        for k in corner:
            own = [f for f in shown if k in inset[f]]
            if len(own) == 3 and not self.thrift:
                q = [inset[f][k] for f in own]
                ns = []
                for f in own:
                    n = np.zeros(3)
                    n[faces[f][0]] = 1 if faces[f][1] else -1
                    ns.append(n)
                f = own[0]
                ax = faces[f][0]
                u, v = [(1, 2), (0, 2), (0, 1)][ax]
                tex = [uv(f, p[u] + (size[u] / 2 if u < 2 else 0), p[v] + (size[v] / 2 if v < 2 else 0), size[u], size[v], key) for p in q]
                if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), sum(ns)) < 0:
                    q, ns, tex = q[::-1], ns[::-1], tex[::-1]
                self.poly(m, np.asarray(q) @ A.T + o, tex, np.asarray(ns) @ A.T, rgb)

    # -- flat areas --------------------------------------------------------------------------------------------
    @contextmanager
    def aside(self):
        """What is drawn in here is only a spare: show_seen puts it in where somebody can see it."""
        keep, self.tri = self.tri, defaultdict(list) if self.lod else self.spare
        try:
            yield
        finally:
            self.tri = keep

    def _spare(self, m, o, A, size, uv, corner, faces, shown, c, key, rgb):
        """The faces a stone was told to leave out, cut to its chamfered outline, kept aside."""
        name = {v: k for k, v in faces.items()}
        for f, (ax, side) in faces.items():
            if f in shown:
                continue
            u, v = [(1, 2), (0, 2), (0, 1)][ax]
            q = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                idx = [0, 0, 0]; idx[ax], idx[u], idx[v] = side, a, b
                p = corner[tuple(idx)]
                if c > 0 and name[u, a] in shown and name[v, b] in shown and (not self.thrift or 'u' in (name[u, a], name[v, b])):          # the upright edge there is chamfered
                    s, t = p.copy(), p.copy(); s[u] += c if a == 0 else -c; t[v] += c if b == 0 else -c
                    q += [t, s] if a == b else [s, t]
                else:
                    q.append(p)
            q = np.array(q); n = np.zeros(3); n[ax] = 1 if side else -1
            if np.cross(q[1:-1] - q[0], q[2:] - q[0])[:, ax].sum() * n[ax] < 0:
                q = q[::-1]
            tex = [uv(f, p[u] + (size[u] / 2 if u < 2 else 0), p[v] + (size[v] / 2 if v < 2 else 0), size[u], size[v], key) for p in q]
            with self.aside():
                self.poly(m, q @ A.T + o, tex, A @ n, rgb)

    def floor(self, m, area, z, span, grid=0., rgb=None, down=False, wave=0., rot=0.):
        """Triangulate a polygon at height z (a number or a function of x, y), with UVs in world metres."""
        parts = [area] if area.geom_type == 'Polygon' else [g for g in getattr(area, 'geoms', []) if g.geom_type == 'Polygon']
        zf = z if callable(z) else (lambda x, y: z)
        for part in parts:
            if part.area < 1e-4:
                continue
            cells = [part]
            if grid and not self.lod:
                from shapely import box
                x0, y0, x1, y1 = part.bounds
                cells = []
                for i in range(floor(x0 / grid), ceil(x1 / grid)):
                    for j in range(floor(y0 / grid), ceil(y1 / grid)):
                        c = part.intersection(box(i * grid, j * grid, (i + 1) * grid, (j + 1) * grid))
                        cells += [g for g in getattr(c, 'geoms', [c]) if g.geom_type == 'Polygon' and g.area > 1e-4]
            for c in cells:
                for t in constrained_delaunay_triangles(c).geoms:
                    q = np.array(orient(t).exterior.coords)[:3]
                    if down:
                        q = q[::-1]
                    p = [(x, y, zf(x, y) + (wave * sin(x * 1.7 + sin(y * 1.1)) * sin(y * 1.3 + .7) if wave else 0)) for x, y in q[:, :2]]
                    ca, sa = cos(rot), sin(rot)
                    uv = [((x * ca + y * sa) / span, (-x * sa + y * ca) / span) for x, y in q[:, :2]]
                    col = None if rgb is None else (np.array([rgb(*a) for a in p]) if callable(rgb) else rgb)
                    n = None if not wave else (0, 0, 1.)
                    self.poly(m, p, uv, n, col)


def axes(yaw):
    c, s = cos(yaw), sin(yaw)
    return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1.)))


def shade(meshes, extra=None, rays=48, reach=2.6, strength=.72, floor_=.32, seed=3):
    """Multiply ray-cast occlusion into the vertex colours of many placed meshes at once. Seconds for a city."""
    import embreex.rtcore_scene as rtcs
    from embreex.mesh_construction import TriangleMesh
    scene = rtcs.EmbreeScene()
    soup = [a[..., :3].reshape(-1, 3, 3) for me in meshes for v in me.tri.values() for a in v]
    if extra is not None:
        soup.append(extra)
    TriangleMesh(scene, np.concatenate(soup).astype('f4'))
    rng = np.random.default_rng(seed)
    u, v = rng.random(rays), rng.random(rays) * 2 * pi
    dirs = np.column_stack((np.sqrt(u) * np.cos(v), np.sqrt(u) * np.sin(v), np.sqrt(1 - u)))
    for me in meshes:
        for m in list(me.tri):
            a = np.concatenate(me.tri[m])
            flat = a.reshape(-1, 11)
            keyed = np.round(np.column_stack((flat[:, :3] * 200, flat[:, 3:6] * 20))).astype('i4')
            uniq, first, inv = np.unique(keyed, axis=0, return_index=True, return_inverse=True)
            p, n = flat[first, :3], flat[first, 3:6]
            t = np.cross(n, np.where(np.abs(n[:, 2:3]) > .9, [[1., 0, 0]], [[0, 0, 1.]]))
            t /= np.linalg.norm(t, axis=1, keepdims=True)
            b = np.cross(n, t)
            D = dirs[None, :, 0:1] * t[:, None] + dirs[None, :, 1:2] * b[:, None] + dirs[None, :, 2:3] * n[:, None]
            O = np.repeat(p + n * .012, rays, 0)
            hit = scene.run(O.astype('f4'), D.reshape(-1, 3).astype('f4'), dists=np.full(len(O), reach, 'f4'), query='DISTANCE')
            hit = np.asarray(hit).reshape(-1, rays)
            open_ = np.where(hit < reach, (hit / reach) ** .8, 1.).mean(1)
            k = np.maximum(.66 if m == 'vine' else floor_, 1 - strength * (1 - open_))[inv.ravel()]         # leaves let light through, and shade themselves already
            flat = flat.copy()
            # shadows between stones stay warm
            flat[:, 8:11] *= np.column_stack((k ** .92, k, k ** 1.06))
            me.tri[m] = [flat.reshape(-1, 3, 11)]


def show_seen(meshes, eyes, least=.009, ground=None, **k):
    """Put back each face a stone was told to hide that somebody can in fact see. Returns how many triangles that took.

    Whoever builds says hide='bd' because a wall is behind and under the stone; where the stone stands proud of that wall, the game would show the sky through it. Run once, when all of the place stands. `eyes` as for lite.faces.backs; ground: triangles of the land, which hide what is behind them."""
    from lite.faces import seen
    T = np.concatenate([a[..., :3] for me in meshes for v in me.tri.values() for a in v] + ([] if ground is None else [ground])); n = 0
    own = [(me, m, a) for me in meshes for m, v in me.spare.items() for a in v]
    if not own:
        return 0
    at = np.repeat(np.arange(len(own)), [len(a) for *_, a in own]); F = np.concatenate([a[..., :3] for *_, a in own])
    for i in sorted({int(at[t]) for t in seen(T, F, eyes, least=least, **k)}):
        me, m, a = own[i]; me.tri[m].append(a); n += len(a)
    for me in meshes:
        me.spare.clear()
    return n


def back_up(meshes, eyes, soft=(), wall=('wall', 4.), rays=3000, rounds=3, dim=.62, least=.0004, ground=None):
    """Give a face of its own to every sheet a walker still meets from behind: the inside of a gallery's end wall, the back of a lintel over an open bay, the slit beside a corner stone. Returns the triangles added.

    soft: sheets already drawn on both sides. wall: (sheet, metres it covers) laid on the new face where the mesh has it; flat ground and timber keep their own. Run after show_seen."""
    from lite import faces
    D = faces._dirs(rays); added = 0; done = set(); key = lambda T: map(tuple, np.round(T[..., :3].mean(1) * 1000).astype(int).tolist())
    for turn in range(rounds):
        own = [(me, m, i, len(a)) for me in meshes for m, v in me.tri.items() for i, a in enumerate(v)]
        P = np.concatenate([me.tri[m][i][..., :3] for me, m, i, _ in own]); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); S = faces._scene(P if ground is None else np.concatenate((P, ground))); last = len(P) - 1
        c = cos(turn * 1.3), sin(turn * 1.3); d0 = (D @ np.array(((c[0], -c[1], 0), (c[1], c[0], 0), (0, 0, 1.)))).astype('f4')
        both = {}
        for i, q in enumerate(np.round(P.mean(1) * 500).astype(int).tolist()):
            both.setdefault(tuple(q), []).append(i)
        skip = np.repeat([m in soft for _, m, _, _ in own], [n for *_, n in own])
        for v in both.values():
            if len(v) > 1:
                skip[v] = True
        skip |= np.linalg.norm(N, axis=1) / 2 < least
        if done:
            skip |= np.array([q in done for q in key(P)])
        met = np.zeros(len(P), bool)
        for part in np.array_split(np.asarray(eyes, 'f4'), max(1, len(eyes) * rays // 1500000)):
            d = np.tile(d0, (len(part), 1)); h = S.run(np.repeat(part, rays, 0), d); q = np.clip(h, 0, last)
            b = (h >= 0) & (h <= last) & ((N[q] * d).sum(1) > 0) & ~skip[q]; b &= np.repeat(b.reshape(-1, rays).mean(1) < .5, rays)
            met[h[b]] = True
        k = 0
        for me, m, i, n in own:
            w = met[k:k + n]; k += n
            if not w.any():
                continue
            a = me.tri[m][i][w][:, ::-1].copy(); a[..., 3:6] *= -1; to = m; added += len(a)
            f = np.cross(a[:, 1, :3] - a[:, 0, :3], a[:, 2, :3] - a[:, 0, :3]); f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-12; a[..., 3:6] = f[:, None]
            done.update(key(a)); a[..., :3] += .0003 * f[:, None]; done.update(key(a))          # a third of a millimetre off its fellow: two sides on the same corners are one closed thing to a simplifier, which shrinks it for nothing and leaves a hole
            if wall[0] in me.tri and m not in ('wood', 'metal', 'flags', 'roof', 'soil', 'wallwet', wall[0]):
                to = wall[0]; x = np.where(np.abs(f[:, :1]) > np.abs(f[:, 1:2]), a[..., 1], a[..., 0]); y = np.where(np.abs(f[:, 2:]) > .7, np.where(np.abs(f[:, :1]) > np.abs(f[:, 1:2]), a[..., 0], a[..., 1]), a[..., 2]); a[..., 6], a[..., 7] = x / wall[1], -y / wall[1]
                a[..., 8:11] = 1.
            a[..., 8:11] *= dim; me.tri[to].append(a)
        if not met.any():
            break
    return added


def warm(meshes, lamps, reach=6., strength=1.7, colour=(1., .62, .27)):
    """The glow of lamps written into vertex colour, so a street is warm at every lamp though few of them cast light.
    lamps: (n, 3) positions. Only surfaces that face a lamp and are not cut off from it take its colour."""
    import embreex.rtcore_scene as rtcs
    from embreex.mesh_construction import TriangleMesh
    from scipy.spatial import cKDTree
    scene = rtcs.EmbreeScene()
    TriangleMesh(scene, np.concatenate([a[..., :3].reshape(-1, 3, 3) for me in meshes for m, v in me.tri.items() if m not in ('vine', 'cloth', 'hide', 'glow', 'lantern') for a in v]).astype('f4'))
    lamps = np.asarray(lamps, float)
    tree = cKDTree(lamps)
    for me in meshes:
        for m in list(me.tri):
            if m in ('glow', 'lantern'):
                continue
            flat = np.concatenate(me.tri[m]).reshape(-1, 11).copy()
            near = tree.query_ball_point(flat[:, :3], reach)
            i = np.repeat(np.arange(len(flat)), [len(q) for q in near])
            if not len(i):
                continue
            j = np.concatenate([q for q in near if len(q)]).astype(int)
            d = lamps[j] - flat[i, :3]
            L = np.linalg.norm(d, axis=1).clip(.05)
            face = np.einsum('ij,ij->i', d / L[:, None], flat[i, 3:6])
            face = np.where(m == 'vine', .6, .25 + .75 * face) * (face > (-2 if m == 'vine' else .02))
            w = face * (1 - L / reach) ** 1.5
            ok = np.nonzero(w > .01)[0]
            if not len(ok):
                continue
            o, e = flat[i[ok], :3] + flat[i[ok], 3:6] * .03, lamps[j[ok]]
            v = e - o
            far = np.linalg.norm(v, axis=1)
            hit = np.asarray(scene.run(o.astype('f4'), (v / far[:, None]).astype('f4'), dists=far.astype('f4'), query='DISTANCE'))
            see = hit > far - .35          # the lamp's own body does not shade its light
            g = np.bincount(i[ok][see], w[ok][see], len(flat)).clip(0, 1) * strength
            c = flat[:, 8:11]
            flat[:, 8:11] = np.maximum(c, np.minimum(1.02, c + g[:, None] * np.array(colour)))
            me.tri[m] = [flat.reshape(-1, 3, 11)]
