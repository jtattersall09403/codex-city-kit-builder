"""A sculpt written as a solid, brought to a game's cost: what a scene is known by, carved in code, with no picture maker.

    from lite import carving as cv
    cv.bake('kits/<kit>/made/<sheet>', [cv.Piece('head', solid, lo, hi, tris=3600, fine=relief, colour=paint), ...])

A piece is a function of points: `solid(P)` gives the distance to the stone in metres, below 0 inside, P being (n, 3). The body of the sculpt is that solid. What is smaller than a finger (scales, the lines of an
eye, signs, cracks, the marks of the tool) is `fine(P, k)`: metres it stands out (+) or is cut in (-) at the point P of the surface; k holds what is known there: `n` the way it looks. The tool meshes the
solid, thins it to `tris`, lays it out in its square of one sheet, and for every point of that square asks the function itself: where the surface is, how it leans, how deep it lies, what colour it is
(`colour(P, k)`: k has `n`, `shade` 0 in a fold to 1 in the open, `edge` how much it stands proud, `up`, and `fine`; linear colour back). So the sheet is as sharp as its texels, and no dense mesh is ever made.
It writes the three files that sculpt.py writes, and `sculpt.place` lays them. Up to four pieces share a sheet: `cell` (x, y, wide, high) as shares of it, or quarters in the order given."""
import math
import os
from pathlib import Path

for _k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_k, '1')       # the workers are the threads
import numpy as np                                               # noqa: E402

SIZE = 2048


# ---- solids: P is (n, 3) or (..., 3)
def length(q): return np.sqrt((q*q).sum(-1))


def box(P, c, s, r=.03, A=None):
    """A box of size s about c, its edges rounded by r. A: a 3x3 whose columns are its own axes."""
    q = P-np.asarray(c, 'f4'); q = q @ np.asarray(A, 'f4') if A is not None else q; q = np.abs(q)-(np.asarray(s, 'f4')/2-r); return length(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r


def egg(P, c, s, A=None):
    q = P-np.asarray(c, 'f4'); q = q @ np.asarray(A, 'f4') if A is not None else q; s = np.asarray(s, 'f4'); k = length(q/s); g = length(q/(s*s)); return np.where(k < 1e-4, -s.min(), k*(k-1)/np.maximum(g, 1e-6))


def rod(P, a, b, r0, r1=None):
    """A round bar from a to b, r0 thick at a and r1 at b."""
    a, b = np.asarray(a, 'f4'), np.asarray(b, 'f4'); r1 = r0 if r1 is None else r1; d = b-a; t = np.clip(((P-a) @ d)/(d @ d), 0, 1); return length(P-a-t[..., None]*d)-(r0+(r1-r0)*t)


def line(P, K, R):
    """A round body along the points K, R thick at each: smooth where K is."""
    out = None
    for a, b, r0, r1 in zip(K, K[1:], R, R[1:]): d = rod(P, a, b, r0, r1); out = d if out is None else np.minimum(out, d)
    return out


def join(*F, k=.04):
    """One body: where two meet they flow over k metres."""
    out = F[0]
    for f in F[1:]: h = np.maximum(k-np.abs(out-f), 0)/k; out = np.minimum(out, f)-h*h*k*.25
    return out


def cut(f, *G, k=.01):
    """What is left of f when each of G is taken out of it."""
    for g in G: h = np.maximum(k-np.abs(f+g), 0)/k; f = np.maximum(f, -g)+h*h*k*.25
    return f


def ease(a, lo, hi): t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)


def turn(x=0., y=0., z=0.):
    """A 3x3 whose columns are axes turned by x, then y, then z."""
    c, s = math.cos(x), math.sin(x); X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); c, s = math.cos(y), math.sin(y); Y = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); c, s = math.cos(z), math.sin(z); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ Y @ X


class Noise:
    """Smooth noise about -1 to 1, at `size` metres to a lump, `oct` finer ones over it."""
    def __init__(self, seed, size, oct=1, gain=.5): self.g = np.random.default_rng(seed).uniform(-1, 1, (32, 32, 32)).astype('f4'); self.size, self.oct, self.gain = size, oct, gain

    def __call__(self, P):
        out, a, s = 0., 1., self.size
        for i in range(self.oct):
            q = P/s+i*7.3; f = np.floor(q); t = q-f; t = t*t*(3-2*t); j = f.astype('i4') & 31; J = (j+1) & 31; g = self.g; x, y, z = t[..., 0], t[..., 1], t[..., 2]
            A = lambda jz: (g[j[..., 0], j[..., 1], jz]*(1-x)+g[J[..., 0], j[..., 1], jz]*x)*(1-y)+(g[j[..., 0], J[..., 1], jz]*(1-x)+g[J[..., 0], J[..., 1], jz]*x)*y
            out = out+a*(A(j[..., 2])*(1-z)+A(J[..., 2])*z)*1.6; a *= self.gain; s /= 2.03
        return out


class Cells:
    """The scales of a hide or the pieces of a cracked face: points scattered over a surface, `size(P)` metres apart. __call__ gives (how far inside its cell a point lies, 0 on the seam to about 1 in the middle, which cell)."""
    def __init__(self, tris, size, squash=(1, 1, 1), seed=1):
        from scipy.spatial import cKDTree
        r = np.random.default_rng(seed); T = np.asarray(tris, float); a = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; self.q = np.asarray(squash, float); size = size if callable(size) else (lambda P, s=size: np.full(len(P), s)); d = size(T.mean(1)); w = a/d**2; n = int(w.sum()*9)
        i = r.choice(len(T), n, p=w/w.sum()); u = r.uniform(size=(n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1-u, u); P = T[i, 0]+(T[i, 1]-T[i, 0])*u[:, :1]+(T[i, 2]-T[i, 0])*u[:, 1:]; s = size(P); Q = P*self.q; tree = cKDTree(Q); dead = np.zeros(n, bool); keep = []
        for k in range(n):                                          # thinned until no two are closer than a scale is wide
            if dead[k]: continue
            keep.append(k); dead[tree.query_ball_point(Q[k], s[k]*.80)] = True
        self.P, self.s, self.t = Q[keep], s[keep], cKDTree(Q[keep])

    def __call__(self, P):
        d, i = self.t.query(P*self.q, k=2); s = self.s[i[..., 0]]; return ((d[..., 1]-d[..., 0])/s).astype('f4'), i[..., 0]


class Relief:
    """A drawn relief laid on a flat face: H rows of heights in metres (0 the ground), its first row at the top, over a face with the corner `o`, along `x` and up `z`, w by h metres. `depth` times as deep; repeated along x every `every` metres where it is a band."""
    def __init__(self, H, o, x, z, w, h, depth=1., every=None, reach=.12): self.H = np.asarray(H, 'f4'); self.o, self.x, self.z = (np.asarray(v, 'f4') for v in (o, x, z)); self.n = np.cross(self.x, self.z); self.w, self.h, self.depth, self.every, self.reach = w, h, depth, every, reach

    def __call__(self, P, n=None):
        from scipy.ndimage import map_coordinates
        q = P-self.o; a, b, c = q @ self.x, q @ self.z, q @ self.n; on = (a > 0) & (a < self.w) & (b > 0) & (b < self.h) & (np.abs(c) < self.reach)
        if n is not None: on &= n @ self.n > .7
        out = np.zeros(len(P), 'f4'); k = on.nonzero()[0]
        if len(k): H = self.H; u = a[k]/(self.every or self.w)*H.shape[1]; v = (1-b[k]/self.h)*(H.shape[0]-1); out[k] = map_coordinates(H, [v, u % H.shape[1]], order=1, mode='grid-wrap' if self.every else 'nearest')*self.depth
        return out


# ---- the tool
class Piece:
    """name; solid; lo, hi: a box that holds it; tris; fine; colour; cells: a dict name -> (size, squash) of scales to lay, given to fine and colour as k[name]; open_: 'foot' leaves out what stands on the ground, 'back' what lies against a wall
    at the largest y; grid: metres of the mesh it is cut from; most: how far `fine` may move the surface; cell: its place on the sheet; calm: 3 where folds are steeper than a solid's distance may be, so that a texel finds the skin in short steps and no speckle stands in them; finish: called with the triangles before they are laid out."""
    def __init__(self, name, solid, lo, hi, tris=3000, fine=None, colour=None, cells=None, open_=None, grid=None, most=.05, cell=None, calm=1): self.__dict__.update(locals())


def many(f, *A, step=25000):
    """f over long arrays, on every processor at once. f may be any function: the workers are copies of this process."""
    import multiprocessing as mp
    n = len(A[0]); R = [slice(a, a+step) for a in range(0, n, step)]
    if len(R) < 3: return f(*A)
    _JOB[:] = [f, A, R]
    with mp.get_context('fork').Pool(os.cpu_count()) as q: B = q.map(_part, range(len(R)), 1)
    return tuple(np.concatenate(b) for b in zip(*B)) if isinstance(B[0], tuple) else np.concatenate(B)


_JOB = []


def _part(i):
    f, A, R = _JOB; return f(*(a[R[i]] for a in A))


def surface(p):
    """The thinned skin of a solid: corners and triangles."""
    import fast_simplification as fs
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(p.lo, float), np.asarray(p.hi, float); h = p.grid or float((hi-lo).max())/190; ax = [np.arange(a-2.37*h, b+2.5*h, h, dtype='f4') for a, b in zip(lo, hi)]
    C = [a[::4] for a in ax]; c = np.stack(np.meshgrid(*C, indexing='ij'), -1).reshape(-1, 3); far = many(p.solid, c).reshape([len(a) for a in C]); i = [np.minimum((np.arange(len(a))+2)//4, len(b)-1) for a, b in zip(ax, C)]; F = far[np.ix_(*i)].astype('f4'); j = np.nonzero(np.abs(F) < 7*h); F[j] = many(p.solid, np.stack([a[q] for a, q in zip(ax, j)], -1))       # looked at closely only beside the skin
    X = np.meshgrid(*ax, indexing='ij', sparse=True); F = np.maximum(F, np.maximum.reduce([np.broadcast_to(np.maximum(lo[i]-X[i], X[i]-hi[i]), F.shape) for i in range(3)])).astype('f4'); V, T, *_ = marching_cubes(F, 0, spacing=(h,)*3); V = V+[a[0] for a in ax]
    from scipy.ndimage import map_coordinates
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n, own = connected_components(coo_matrix((np.ones(len(T)*2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(len(V),)*2), directed=False); big = np.bincount(own[T[:, 0]]).argmax(); T = T[own[T[:, 0]] == big]; use, T = np.unique(T, return_inverse=True); V = V[use]; T = T.reshape(-1, 3)
    c = V[T].mean(1); g = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; q = ((c+g*h*.6-[a[0] for a in ax])/h).T
    if np.mean(map_coordinates(F, q, order=1, mode='nearest')) < 0: T = T[:, ::-1]
    if len(T) > p.tris*12: V, T = fs.simplify(V.astype('f4'), T.astype('i4'), target_count=int(p.tris*12), agg=2)      # the easy part fast, and what costs shape by Blender's own hand
    if len(T) > p.tris: V, T = _thin(np.asarray(V, float), T, p.tris)
    V = np.asarray(V, float)
    if p.open_ == 'foot': T = T[V[T][..., 2].max(1) > lo[2]+1.2*h]
    if p.open_ == 'back': T = T[V[T][..., 1].min(1) < hi[1]-1.2*h]
    return V, T


def _thin(V, T, n):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('t'); me.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = n/len(T); d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d'); me = o.data; V = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', V); t = np.empty(len(me.polygons)*3, 'i4'); me.polygons.foreach_get('vertices', t); return V.reshape(-1, 3).astype(float), t.reshape(-1, 3)


def unwrap(V, T, cell, angle=66):
    """Its places on the sheet, laid out by Blender inside `cell`: (n, 3, 2), v up."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('c'); me.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); o.select_set(True); bpy.context.view_layer.objects.active = o; me.uv_layers.new(name='u')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=.004, area_weight=.4); bpy.ops.uv.average_islands_scale()
    if abs(cell[3]/cell[2]-1) > .01:              # a cell that is not square: squashed first, so that its texels come out square
        bpy.ops.object.mode_set(mode='OBJECT'); U = np.empty(len(me.loops)*2, 'f4'); me.uv_layers[0].data.foreach_get('uv', U); U[::2] *= cell[3]/cell[2]; me.uv_layers[0].data.foreach_set('uv', U); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=.004, rotate=abs(cell[3]/cell[2]-1) < .01); bpy.ops.object.mode_set(mode='OBJECT')
    U = np.empty(len(me.loops)*2, 'f4'); me.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 3, 2).astype(float); vi = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', vi); vi = vi.reshape(-1, 3); x, y, w, h = cell; m = .004; return vi, np.stack([x+m+U[..., 0]*(w-2*m), y+m+U[..., 1]*(h-2*m)], -1)


def _texels(P, N, U, size):
    """Every texel that a triangle covers, and a hair more: (row, column, triangle, weights)."""
    R, C, K, W = [], [], [], []
    for i, u in enumerate(U*size):
        a, b, c = u; d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d) < 1e-9: continue
        lo, hi = np.floor(u.min(0)-1).astype(int), np.ceil(u.max(0)+1).astype(int); x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); x, y = x.ravel(), y.ravel(); q, r = x+.5-a[0], y+.5-a[1]; w1 = (q*(c[1]-a[1])-r*(c[0]-a[0]))/d; w2 = (r*(b[0]-a[0])-q*(b[1]-a[1]))/d; e = .9*max(np.linalg.norm(b-a), np.linalg.norm(c-b), np.linalg.norm(a-c))/abs(d); on = (w1 > -e) & (w2 > -e) & (w1+w2 < 1+e)
        R.append(y[on]); C.append(x[on]); K.append(np.full(on.sum(), i)); W.append(np.stack([1-w1[on]-w2[on], w1[on], w2[on]], 1))
    R, C, K, W = map(np.concatenate, (R, C, K, W)); inside = (W.min(1) >= 0); o = np.argsort(inside, kind='stable'); return R[o], C[o], K[o], W[o]


def _look(p, S, T, P, N):
    """What the sheet shows at points P of the light mesh, whose normals are N: (normal in space, colour)."""
    f = p.solid; P = P.astype('f4'); N = N.astype('f4'); near = P.copy()
    for _ in range(5*p.calm): near -= np.clip(f(near), -.03, .03)[:, None]*N/p.calm                       # down to the solid itself
    def grad(F, Q, e):
        g = 0.
        for s in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)): s = np.array(s, 'f4'); g = g+s*F(Q+s*e)[:, None]
        return g/np.maximum(length(g), 1e-9)[:, None]
    e = float(np.ptp(T.reshape(-1, 3), 0).max())/2600; n = grad(f, near, 2*e); k = dict(n=n, **{})
    for a in S: k[a] = S[a](near)
    d = p.fine(near, k) if p.fine else np.zeros(len(P), 'f4'); k['fine'] = d
    if p.fine:                                                      # the lean of what is carved into it: two steps along the face
        a = np.where(np.abs(n[:, 2:]) < .8, [[0, 0, 1.]], [[1., 0, 0]]).astype('f4'); t = np.cross(a, n); t /= length(t)[:, None]; b = np.cross(n, t); s = []
        for v in (t, b):
            q = []
            for g in (-1, 1):
                Q = near+g*e*v; r = dict(n=n); [r.__setitem__(a_, S[a_](Q)) for a_ in S]; q.append(p.fine(Q, r))
            s.append((q[1]-q[0])/(2*e))
        m = n-t*s[0][:, None]-b*s[1][:, None]; m /= length(m)[:, None]
    else: m = n
    top = near+n*d[:, None]; L = float(np.ptp(T.reshape(-1, 3), 0).max()); o = 0.; w = 0.
    for i, r in enumerate((.006, .014, .032, .07, .14)): r = r*L; o = o+np.clip(f(near+n*r)/r, 0, 1)*.8**i; w += .8**i       # how open it is about
    k['shade'] = o/w; k['up'] = m[:, 2]; k['edge'] = np.clip(-f(near-n*.012*L)/(.012*L), 0, 1.5); k['m'] = m; return m, np.clip(p.colour(near, k) if p.colour else np.full((len(P), 3), .3), 0, 1)


def ink(c): return np.rint(np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4)-.055)*255).astype('u1')


def bake(out, pieces, size=None):
    size = size or int(os.environ.get('CARVE', SIZE))              # CARVE=512: a quick look while it is worked
    from PIL import Image
    from scipy.ndimage import distance_transform_edt
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True); D = np.zeros((size, size, 3), 'f4'); M = np.zeros((size, size, 3), 'f4'); M[..., 2] = 1; have = np.zeros((size, size), bool); keep = {}; q = [(0, 0, .5, .5), (.5, 0, .5, .5), (0, .5, .5, .5), (.5, .5, .5, .5)] if len(pieces) > 1 else [(0, 0, 1, 1)]
    for i, p in enumerate(pieces):
        V, T = surface(p); T, U = unwrap(V, T, p.cell or q[i]); g = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); N = np.zeros_like(V)
        for j in range(3):                                          # each corner's own angle counts, so that a flat face stays flat
            a, b = V[T[:, (j+1) % 3]]-V[T[:, j]], V[T[:, (j+2) % 3]]-V[T[:, j]]; w = np.arccos(np.clip((a*b).sum(1)/np.maximum(np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1), 1e-12), -1, 1)); np.add.at(N, T[:, j], g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]*w[:, None])
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; PT, NT = V[T], N[T]; r, c, t, w = _texels(PT, NT, U, size); P_ = (PT[t]*w[..., None]).sum(1); N_ = (NT[t]*w[..., None]).sum(1); N_ /= np.maximum(np.linalg.norm(N_, axis=1), 1e-9)[:, None]
        e1, e2 = PT[:, 1]-PT[:, 0], PT[:, 2]-PT[:, 0]; u1, u2 = U[:, 1]-U[:, 0], U[:, 2]-U[:, 0]; d = u1[:, 0]*u2[:, 1]-u1[:, 1]*u2[:, 0]; X = (e1*u2[:, 1:]-e2*u1[:, 1:])/np.where(np.abs(d) < 1e-12, 1e-12, d)[:, None]; X = X[t]; X = X-N_*(X*N_).sum(1)[:, None]; X /= np.maximum(np.linalg.norm(X, axis=1), 1e-12)[:, None]; Y = np.cross(N_, X)*np.sign(d)[t][:, None]
        S = {k: Cells(PT, *(v if isinstance(v, tuple) else (v,))) for k, v in (p.cells or {}).items()}; m, col = many(lambda a, b: _look(p, S, PT, a, b), P_, N_)
        row = size-1-r; ok = (row >= 0) & (row < size) & (c >= 0) & (c < size); s = np.stack([(m*X).sum(1), (m*Y).sum(1), np.maximum((m*N_).sum(1), .12)], 1); s /= np.linalg.norm(s, axis=1)[:, None]; M[row[ok], c[ok]] = s[ok]; D[row[ok], c[ok]] = col[ok]; have[row[ok], c[ok]] = True
        keep.update({f'{p.name}_P': PT.astype('f4'), f'{p.name}_N': NT.astype('f4'), f'{p.name}_U': U.astype('f4')}); print(p.name, len(T), 'triangles,', len(P_), 'texels', flush=True)
    j = distance_transform_edt(~have, return_distances=False, return_indices=True); D, M = D[tuple(j)], M[tuple(j)]
    np.savez_compressed(out.with_name(out.name+'.npz'), **keep); Image.fromarray(ink(D)).save(out.with_name(out.name+'_d.jpg'), quality=92, subsampling=0); Image.fromarray(np.rint((M*.5+.5)*255).astype('u1')).save(out.with_name(out.name+'_n.jpg'), quality=92, subsampling=0)
