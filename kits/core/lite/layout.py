"""Every way of a place walked with the body of Skyrim's player, and every fitting held against its wall. Metres; only real solids and real triangles in their real pose.

    python kits/core/lite/layout.py show-<lane> [space ...] [--again]      what is wrong, each line with its cure; `tools/handover.py check` runs the same
    layout.looked(layout.space(name, [layout.piece(name, mesh)], doors))['found']      the same for a room in your hand, before anything is written

The body is measured, not chosen (skyrim-argonia, tools/places/reach.py and docs/research/skyrim/minor-place-promises.md): Skyrim's walking solid is a capsule
41.2 units wide, and 116 units high times the height of the race: 125 for a High Elf, the tallest. It steps up 32 units, what the game's walking mesh climbs
(tools/navmesh/params.py there). Sneaking does not make it lower. It is 1.79 m by 0.59 m with a step of 0.46 m; TALL leaves six centimetres over the tallest head.

What is looked for:
 1. A flight (steps or a ramp) that the body cannot take from its foot to its head: how high or how wide it is at the worst spot, and the piece in the way.
 2. A flight that ends against a wall or in the air, and one that leads to no floor.
 3. A floor the body cannot get to though something thinner can: a low arch, a narrow door, a post in the way. A door whose arrival is shut in. An upper floor without a stair.
 4. A fitting (frame, shutter, sign, bracket, creeper) that stands off its wall, and anything that touches nothing.

The ground is looked at every GRID metres, so a gap is judged to five centimetres, always in favour of the piece.
"""
import hashlib
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, cKDTree

U = 70.
WIDE, TALL, KNEE = 41.2/U, 125/U+.06, 32/U
GRID, LEVEL = .1, .64                           # m between the looks; the least up-turn of a top one stands on (50 degrees)
BIG = 1e4                                       # keys a column and a height together: no place is 10 km high


# ---- the solids as columns ------------------------------------------------------------------------------------------------------
def planes(P):
    """A convex solid's faces (normal outward, offset) from its corners."""
    return np.unique(np.round(ConvexHull(P, qhull_options='QJ').equations, 6), axis=0)


class Columns:
    """What is solid over each look at the ground: runs (column, from, to), those that touch made one, sorted upward."""
    def __init__(self, solids, lo, hi, earth=None, grid=GRID):
        """solids: [(corners, faces, owner)]; earth(x, y) -> height, the ground, whose owner is -1."""
        self.g = grid; self.o = np.floor(np.asarray(lo[:2], float)/grid)*grid; self.n = np.ceil((np.asarray(hi[:2], float)-self.o)/grid).astype(int)+1; nx, ny = self.n; C, A, B, N, W = [], [], [], [], []
        for P, E, who in solids:
            a = np.maximum(np.ceil((P[:, :2].min(0)-self.o)/grid-1e-9).astype(int), 0); b = np.minimum(np.floor((P[:, :2].max(0)-self.o)/grid+1e-9).astype(int), self.n-1)
            if (b < a).any(): continue
            i, j = np.meshgrid(np.arange(a[0], b[0]+1), np.arange(a[1], b[1]+1), indexing='ij'); i, j = i.ravel(), j.ravel(); q = np.column_stack((i, j))*grid+self.o
            s = q@E[:, :2].T+E[:, 3]; nz = E[:, 2]; up, dn, flat = nz > 1e-4, nz < -1e-4, np.abs(nz) <= 1e-4; ok = (s[:, flat] <= 1e-6).all(1)
            if not up.any() or not dn.any(): continue
            T = -s[:, up]/nz[up]; k = T.argmin(1); top = T[np.arange(len(T)), k]; low = (-s[:, dn]/nz[dn]).max(1); ok &= top > low
            if ok.any(): C.append((i*ny+j)[ok]); A.append(low[ok]); B.append(top[ok]); N.append(nz[up][k][ok]); W.append(np.full(ok.sum(), who))
        if earth is not None:
            i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); q = np.column_stack((i.ravel(), j.ravel()))*grid+self.o; h = earth(q[:, 0], q[:, 1]); H = h.reshape(nx, ny); gx, gy = np.gradient(H, grid)
            k = np.isfinite(h); C.append((i*ny+j).ravel()[k]); A.append(np.full(k.sum(), -500.)); B.append(h[k]); N.append((1/np.sqrt(1+gx**2+gy**2)).ravel()[k]); W.append(np.full(k.sum(), -1))
        c, a, b, n, w = (np.concatenate(v) if v else np.zeros(0) for v in (C, A, B, N, W)); c = c.astype('i8'); o = np.lexsort((a, c)); c, a, b, n, w = c[o], a[o], b[o], n[o], w[o].astype(int)
        most = np.maximum.accumulate(c*BIG+b+600)-c*BIG-600 if len(c) else b; new = np.r_[True, (c[1:] != c[:-1]) | (a[1:] > most[:-1]+.02)][:len(c)]; run = np.cumsum(new)-1; first = np.flatnonzero(new); m = len(first)
        self.raw = (c, a, b, w); self.c, self.lo = c[first], a[first]; self.hi = np.full(m, -np.inf); np.maximum.at(self.hi, run, b); best = np.zeros(m, int); k = np.flatnonzero(b >= self.hi[run]-1e-9); best[run[k]] = k
        self.nz, self.top, self.under = n[best], w[best], w[first]; self.key = self.c*BIG+self.lo; same = np.r_[self.c[1:] == self.c[:-1], False][:m]; self.clear = np.full(m, np.inf); k = np.flatnonzero(same); self.clear[k] = self.lo[k+1]-self.hi[k]

    def at(self, c): return np.column_stack((c//self.n[1], c % self.n[1]))*self.g+self.o

    def body(self, c, z, tall=TALL, wide=WIDE, knee=KNEE):
        """Does a body fit that stands at height z on column c? (fits, the run in its way or -1, how high over z that run begins)"""
        r = wide/2; m = int(r/self.g+1e-6); i, j = c//self.n[1], c % self.n[1]; bad = np.full(len(c), -1); gap = np.full(len(c), np.inf)
        for x in range(-m, m+1):
            for y in range(-m, m+1):
                d = math.hypot(x, y)*self.g
                if d > r+1e-6: continue
                p, q = i+x, j+y; on = (p >= 0) & (q >= 0) & (p < self.n[0]) & (q < self.n[1]); h = tall-(r-math.sqrt(max(r*r-d*d, 0)))          # the crown is round
                k = np.searchsorted(self.key, (p*self.n[1]+q)*BIG+z+h-1e-6)-1; hit = on & (k >= 0); hit[hit] &= (self.c[k[hit]] == (p*self.n[1]+q)[hit]) & (self.hi[k[hit]] > z[hit]+knee)
                g = np.where(hit, np.maximum(self.lo[np.maximum(k, 0)]-z, 0), np.inf); better = hit & (g < gap); bad[better] = k[better]; gap[better] = g[better]
        return bad < 0, bad, gap


class Stands:
    """The spots a body of one size can stand on, and which of them it walks between."""
    def __init__(self, K, tall=TALL, wide=WIDE, water=None, least=None):
        self.K = K; k = np.flatnonzero((K.nz >= LEVEL) & (K.clear > (tall if least is None else least)-WIDE/2)); c, z, run = K.c[k], K.hi[k], k
        if water is not None and len(c):            # one swims where it is deep: afloat, the feet hang 1.15 m under the water (the explorer's measure)
            top = water(*K.at(c).T)-1.15; deep = z < top; c, run, z = np.r_[c, c[deep]], np.r_[run, run[deep]], np.r_[np.maximum(z, top), z[deep]]      # and one dives: every deep spot is a spot at its bed too
        if least is None: ok = K.body(c, z, tall, wide)[0]; c, z, run = c[ok], z[ok], run[ok]
        o = np.lexsort((z, c)); self.c, self.z, self.run = c[o], z[o], run[o]; self.key = self.c*BIG+self.z; self.P = np.column_stack((K.at(self.c), self.z)) if len(c) else np.zeros((0, 3)); ny = K.n[1]; A, B = [], []
        for x, y in ((1, 0), (0, 1), (1, 1), (1, -1)):
            i, j = self.near(np.arange(len(self.c)), x, y); A.append(i); B.append(j)
        if water is not None and len(self.c):       # a swimmer goes up and down as well as along
            wet = self.z < water(*K.at(self.c).T)-1.1
            for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)): i, j = self.near(np.flatnonzero(wet), x, y, 4.); ok = wet[j]; A.append(i[ok]); B.append(j[ok])
            for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):          # over the lip between a passage and a deeper or a higher bed: up first, then across, where a body has room
                for m in (2, 3, 4, 5, 6, 7):
                    i, j = self.near(np.flatnonzero(wet), m*x, m*y, 4.); up = wet[j] & (self.z[j] > self.z[i]+KNEE); i, j = i[up], j[up]; ok = np.ones(len(i), bool)
                    for q in range(m): ok &= K.body(self.c[i]+(x*ny+y)*q, self.z[j], tall, wide)[0] if len(i) else True
                    A.append(i[ok]); B.append(j[ok])
            o = np.lexsort((self.z, self.run)); i, j = o[:-1], o[1:]; ok = (self.run[i] == self.run[j]) & (K.clear[self.run[i]] > self.z[j]-self.z[i]); A.append(i[ok]); B.append(j[ok])          # from the bed straight up to the air, however deep, where no ledge lies between
        if least is None and len(self.c):           # a body strides over a gap narrower than itself: between a deck and the first tread, between two boards
            for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                i = np.setdiff1d(np.arange(len(self.c)), self.near(np.arange(len(self.c)), x, y)[0], assume_unique=True)
                for m in (2, 3):
                    if m*K.g > wide or not len(i): break
                    a, b = self.near(i, m*x, m*y); ok = np.ones(len(a), bool)
                    for q in range(1, m): ok &= K.body(self.c[a]+(x*ny+y)*q, np.maximum(self.z[a], self.z[b]), tall, wide)[0]
                    A.append(a[ok]); B.append(b[ok])
        self.a, self.b = (np.concatenate(v) for v in (A, B)) if A else (np.zeros(0, int),)*2; self.join()

    def join(self, links=()):
        """The parts a body walks between, with a ladder's two ends made one."""
        if len(links): self.a, self.b = np.r_[self.a, [i for i, _ in links]].astype(int), np.r_[self.b, [j for _, j in links]].astype(int)
        self.part = self.parts(np.ones(len(self.a), bool))

    def near(self, i, x, y, rise=KNEE):
        """Of the spots i, those with a spot (x, y) columns on and no more than a step higher or lower, and that spot: the nearest in height."""
        ny = self.K.n[1]; c = self.c[i]; ok = (c % ny+y >= 0) & (c % ny+y < ny) & (c//ny+x >= 0) & (c//ny+x < self.K.n[0]); i = i[ok]; want = self.c[i]+x*ny+y; z = self.z[i]; k = np.searchsorted(self.key, want*BIG+z); best = np.full(len(i), -1); d = np.full(len(i), rise+1e-6)
        for q in (k-1, k):
            on = (q >= 0) & (q < len(self.c)); on[on] &= self.c[q[on]] == want[on]; e = np.where(on, np.abs(self.z[np.clip(q, 0, max(len(self.z)-1, 0))]-z), np.inf); m = e < d; best[m] = q[m]; d[m] = e[m]
        return i[best >= 0], best[best >= 0]

    def parts(self, keep): n = len(self.c); return connected_components(coo_matrix((np.ones(keep.sum()), (self.a[keep], self.b[keep])), (n, n)), directed=False)[1] if n else np.zeros(0, int)

    def find(self, p, within=.45, high=.6):
        """The spot nearest to a point, or -1."""
        if not len(self.c): return -1
        d = np.hypot(self.P[:, 0]-p[0], self.P[:, 1]-p[1]); k = np.flatnonzero((d < within) & (np.abs(self.z-p[2]) < high)); return int(k[np.argmin(d[k]+np.abs(self.z[k]-p[2]))]) if len(k) else -1


# ---- flights --------------------------------------------------------------------------------------------------------------------
REACH = 3                                       # columns each way over which a slope is read


def flights(S, least=.7):
    """The steps and ramps among bare standing spots S: [dict(spots, rise, steps, foot, head, run)]. Steps have level treads one over another; the ground's own slopes are none."""
    n = len(S.c); G = np.zeros((n, 2)); all_ = np.arange(n)
    for axis, (x, y) in enumerate(((1, 0), (0, 1))):
        z = np.full((2, n), np.nan)
        for s, sign in enumerate((-1, 1)):
            i = all_; at = all_
            for _ in range(REACH):              # from spot to spot, so that the floor over this one is not taken for the next tread
                k, j = S.near(at, sign*x, sign*y); m = np.full(n, -1); m[k] = j; keep = m[at] >= 0; i, at = i[keep], m[at][keep]
            z[s, i] = S.z[at]
        a, b = np.where(np.isnan(z[0]), S.z, z[0]), np.where(np.isnan(z[1]), S.z, z[1]); L = (~np.isnan(z)).sum(0)*REACH*S.K.g; G[:, axis] = np.where(L > 0, (b-a)/np.maximum(L, 1e-9), 0)
    for _ in range(2):                          # a tread is level in its middle: the slope is that of the breadth round it
        s = G.copy(); w = np.ones(n); np.add.at(s, S.a, G[S.b]); np.add.at(s, S.b, G[S.a]); np.add.at(w, S.a, 1); np.add.at(w, S.b, 1); G = s/w[:, None]
    g = np.hypot(*G.T); on = (g > .27) & (g < 1.5) & (S.K.top[S.run] >= 0); D = G/np.maximum(g, 1e-9)[:, None]; keep = on[S.a] & on[S.b] & ((D[S.a]*D[S.b]).sum(1) > .75); part = S.parts(keep); out = []
    order = np.argsort(part, kind='stable'); order = order[on[order]]
    for k in np.split(order, np.flatnonzero(np.diff(part[order]))+1) if len(order) else []:
        z = S.z[k]
        if len(k) < 30 or np.ptp(z) < least: continue
        flat = S.K.nz[S.run[k]] > .985; lev = np.sort(z[flat]); steps = np.split(lev, np.flatnonzero(np.diff(lev) > .07)+1) if len(lev) else []; steps = [s.mean() for s in steps if len(s) >= 10]; rises = np.diff(steps)
        stepped = flat.mean() > .7 and len(steps) >= 3 and rises.min() > .09 and rises.max() < .5 and np.std(rises) < .3*rises.mean(); lo, hi = z < z.min()+.24, z > z.max()-.24; d = D[k].mean(0)
        if stepped:                             # its treads alone: the sloping cheeks beside them are higher
            k = k[flat]; z = S.z[k]; lo, hi = z < steps[0]+.1, z > steps[-1]-.1
        out.append(dict(flat=float(flat.mean()), spots=k, rise=float(z[hi].mean()-z[lo].mean()), steps=len(steps) if stepped else 0, foot=S.P[k[lo]].mean(0), head=S.P[k[hi]].mean(0), run=d/max(np.hypot(*d), 1e-9), low=k[lo], high=k[hi]))
    return out


# ---- single members of what is drawn ---------------------------------------------------------------------------------------------------
def members(drawn):
    """The single pieces of which a model is drawn (a board, a rung, a stone): (triangles, which member each belongs to, which sheet each has). Two triangles are of one member where they share a corner."""
    T = [t for _, t in drawn if len(t)]
    if not T: return np.zeros((0, 3, 3)), np.zeros(0, int), np.zeros(0, int)
    sheet = np.repeat(np.arange(len(T)), [len(t) for t in T]); T = np.concatenate(T); n = len(T); v = np.unique(np.round(T.reshape(-1, 3), 4), axis=0, return_inverse=True)[1].ravel()
    return T, connected_components(coo_matrix((np.ones(3*n), (np.repeat(np.arange(n), 3), n+v)), (n+v.max()+1,)*2), directed=False)[1][:n], sheet


def unruly(T, w):
    """Middle, long axis, length and breadth of each member."""
    n = w.max()+1 if len(w) else 0; i = np.repeat(w, 3); P = T.reshape(-1, 3); k = np.maximum(np.bincount(i, minlength=n), 1); m = np.column_stack([np.bincount(i, P[:, a], n) for a in range(3)])/k[:, None]; D = P-m[i]; C = np.stack([np.bincount(i, D[:, a]*D[:, b], n) for a in range(3) for b in range(3)], 1).reshape(-1, 3, 3)/k[:, None, None]
    A = np.linalg.eigh(C)[1]; q = np.abs(np.einsum('ij,ijk->ik', D, A[i])); R = np.zeros((n, 3)); [np.maximum.at(R[:, a], i, q[:, a]) for a in range(3)]; return m, A[:, :, 2], 2*R[:, 2], 2*R[:, 1]


def rungs(T, w):
    """The ladders among a model's members: level bars of one length over one another, a foot apart (the slats of a shutter lie a hand apart and are none): [(middle of the lowest, of the highest, along the bars)]."""
    if not len(T): return []
    m, d, L, B = unruly(T, w); k = np.flatnonzero((L > .24) & (L < .95) & (B < .11) & (np.abs(d[:, 2]) < .3)); out = []
    if len(k) < 4: return []
    i, j = cKDTree(m[k]).query_pairs(.62, output_type='ndarray').T if len(k) else (k, k); v = m[k[j]]-m[k[i]]; up = np.abs(v[:, 2]); a = d[k[i]]; on = (up > .14) & (up < .5) & (np.abs((a*d[k[j]]).sum(1)) > .94) & (np.abs((v*a).sum(1)) < .07) & (np.abs(L[k[i]]-L[k[j]]) < .3*L[k[i]]) & (np.hypot(v[:, 0], v[:, 1]) < .5*up+.03)
    c = connected_components(coo_matrix((np.ones(on.sum()), (i[on], j[on])), (len(k),)*2), directed=False)[1]
    for q in np.flatnonzero(np.bincount(c) >= 4):
        e = k[c == q]; e = e[np.argsort(m[e, 2])]; z = m[e, 2]; gaps = np.diff(z); gaps = gaps[gaps > .05]
        if z[-1]-z[0] > 1.1 and len(gaps) >= 3 and .15 < gaps.mean() and gaps.max() < .5 and np.std(gaps) < .35*gaps.mean(): out.append((m[e[0]], m[e[-1]], d[e[0]]))
    return out


# ---- what a place is made of, read from its export --------------------------------------------------------------------------------
SOFT = ('leaf', 'moss', 'grass', 'fern', 'card', 'glow', 'lamp', 'ember', 'flame', 'day', 'moon', 'glass', 'pane', 'lit', 'web', 'smoke', 'mist', 'foam', 'fringe', 'feather')          # sheets a head brushes aside or light falls through


def moved(a, at, size=1.):
    """The frame of a row: counter-clockwise turn, place in metres, size."""
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])*np.broadcast_to(np.asarray(size, float), 3), np.asarray(at, float)


class Models:
    """The game files of an export, each read once."""
    def __init__(self, draft):
        self.files = {}; self.made = {}; d = Path(draft)/'Data'
        for f in d.rglob('*.nif'):
            if 'LOD' not in f.relative_to(d).parts: self.files[f.stem.lower()] = f
        b = {}; [b.update(json.loads(f.read_text())) for f in (Path(draft)/'bases.json', Path(draft)/'rooms/bases.json') if f.is_file()]; self.base = b

    def file(self, key): return self.files.get(Path(str((self.base.get(key) or {}).get('model', key)).replace('\\', '/')).stem.lower()) or self.files.get(str(key).lower())

    def get(self, key):
        """(what is drawn: [(sheet or word, triangles)], solids: [(corners, faces)])"""
        f = self.file(key)
        if f not in self.made:
            from lite import readback
            q = readback._File(f.read_bytes()); S = []
            for i, k in enumerate(q.kinds):
                if k in ('bhkRigidBody', 'bhkRigidBodyT'): S += [P*readback.HK/U for P in readback._solid(q, q.get('i', q.at[i])[0])]
            drawn = [(r['sheet'].split('\\')[-1] or r['word'], r['P'][r['I']]) for r in readback.dressed(f)]; drawn = [(m, t) for m, t in drawn if len(t)]; T, w, _ = members(drawn); self.made[f] = drawn, [(P, planes(P)) for P in S if len(P) > 3], w, rungs(T, w)
        return self.made[f]


def opens(models, key):
    """A leaf that swings: it is no wall."""
    return (models.base.get(key) or {}).get('sig') == 'DOOR' or any(w in key.lower() for w in ('door', 'leaf', 'wicket', 'hatchlid', 'trapdoor')) and not any(w in key.lower() for w in ('frame', 'jamb', 'way', 'case', 'surround', 'head', 'sill', 'stone', 'step'))


def open_up(rs, doors):
    """Takes the solids from every inner leaf; those of the doors that lead to another space stay shut."""
    for r in rs:
        if r.get('leaf') and r['solids']:
            m = np.concatenate([P for P, _ in r['solids']]); lo, hi = m.min(0), m.max(0)
            if not any((d['at'] > lo-1.2).all() and (d['at'] < hi+1.2).all() for d in doors): r['solids'] = []
    return rs


def rows(models, refs, gone):
    """Placed pieces [(key, frame)] as this module reads them: [dict(name, drawn, solids)]"""
    out = []
    for key, (R, t) in refs:
        if models.file(key) is None: gone.add(key); continue
        drawn, solids, w, climbs = models.get(key); I = np.linalg.inv(R).T; S = []
        for P, E in solids: Q = P@R.T+t; n = E[:, :3]@I.T; k = np.linalg.norm(n, axis=1); n = n/k[:, None]; S.append((Q, np.column_stack((n, -(Q@n.T).max(0)))))
        out.append(dict(name=key, leaf=opens(models, key), drawn=[(m, T@R.T+t) for m, T in drawn], solids=S, members=w, climbs=[(R@a+t, R@b+t, R@d) for a, b, d in climbs]))
    return out


def piece(name, m, at=(0, 0, 0), yaw=0., held=False):
    """A builder's own Mesh as a row of `space`, before anything is written."""
    from lite import ways as own
    R, t = moved(yaw, at); drawn = [(k, np.asarray(v[0], float)) for k, v in m.merged().items() if len(v[0])]; T, w, _ = members(drawn); S = []
    for P in own.bodies(m): Q = P@R.T+t; S.append((Q, planes(Q)))
    return dict(name=name, held=held, drawn=[(k, v@R.T+t) for k, v in drawn], solids=S, members=w, climbs=[(R@a+t, R@b+t, R@d) for a, b, d in rungs(T, w)])


def space(name, rows, doors=(), start=None, water=None, earth=None, pad=.6):
    """A room or a yard of your own in hand, for looked(): rows from piece() and furniture(), doors [dict(name, at, arrival)], earth(x, y) the ground's height, water a level."""
    V = np.concatenate([P for r in rows for P, _ in r['solids']]); D = [dict(also=[d['name']], partner=None, key=None, **{k: np.asarray(v, float) if k in ('at', 'arrival') else v for k, v in d.items()}) for d in doors]
    return dict(name=name, inside=earth is None, rows=list(rows), doors=D, start=[np.asarray(start if start is not None else D[0]['arrival'], float)], water=(lambda x, y: np.full(len(x), float(water))) if water is not None else None, earth=earth, lo=V.min(0)-pad, hi=V.max(0)+pad, gone=set(), flats=[])


def furniture(things, table):
    """The held furniture of a room or yard, by its measured outline at each height."""
    out = []
    for r in things:
        q = table.get(r.get('piece')) or {}
        if r.get('role') == 'goods' or not r.get('pose') or q.get('kind') in ('hung', 'over', 'rug', 'small', None): continue
        *p, a = r['pose']; R, t = moved(a, p); S = []
        for l in q.get('layers') or []:
            if l['z'][1] < .12: continue
            for o in l['outlines']:
                if len(o) < 3: continue
                P = np.array([(x, y, z) for z in (max(l['z'][0], 0), l['z'][1]) for x, y in o])@R.T+t
                try: S.append((P, planes(P)))
                except Exception: pass
        out.append(dict(name=f"{r['piece']} ({r['id']})", drawn=[], solids=S, held=True))
    return out


def read(f, empty=()): return json.loads(f.read_text()) if f.is_file() else empty


def listed(v, *names): return v if isinstance(v, list) else next((v[n] for n in names if n in v), []) if v else []


def sheets_of(rows):
    """A room's sheets of water as (outline, level): by their outline, or round `at` with `r`."""
    out = []
    for w in rows or []:
        z = w.get('level', w.get('z'))
        if z is None: continue
        if w.get('outline'): out.append(([p[:2] for p in w['outline']], float(z)))
        elif w.get('at') and w.get('r'): out.append(([(w['at'][0]+w['r']*math.cos(a), w['at'][1]+w['r']*math.sin(a)) for a in np.linspace(0, 2*math.pi, 25)[:-1]], float(z)))
    return out


def in_metres(r, M):
    """Are a room's models placed in metres with counter-clockwise turns? It says so itself, or its `bounds`, always in metres, do (docs/explorer.md)."""
    if r.get('ref_frame'): return r['ref_frame'] == 'metres-ccw'
    b = r.get('bounds'); P = np.array([(q.get('position') or q['pos'])[:3] for q in r.get('refs') or []], float)
    if not isinstance(b, dict) or not len(P): return False
    return bool(np.abs(P).max() <= 2.5*np.abs(np.array([b['lo'], b['hi']])).max()+1)


def spaces(folder, only=None):
    """Every scene and room of a built show: dict(name, rows, doors, start, water, earth, lo, hi), made when it is asked for."""
    folder = Path(folder); d = folder/'draft'; J = read(folder/'scenes.json', {}); scenes = J.get('scenes', []) if J else []; M = Models(d); table = read(Path(__file__).resolve().parents[1]/'furnish/table.json', {}).get('pieces', {})
    counts = read(d/'counts.json', {}) or {}; spots = listed(read(d/'spots.json'), 'spots'); O = (J or {}).get('anchor') or counts.get('anchor')
    if O is None: m = next((s for s in spots if s.get('metres') and s.get('at')), None); O = np.array(m['at'][:2])-U*np.array(m['metres'][:2]) if m else (0, 0)
    O = np.array([*O[:2], 0.]); metres = lambda p: (np.asarray(p, float)[:3]-O)/U
    refs = [json.loads(l) for f in ([d/'refs.jsonl'] if (d/'refs.jsonl').is_file() else sorted((d/'refs').glob('*.jsonl'))) for l in f.read_text().splitlines() if l.strip()]
    at = [(r.get('key') or r['base'].split(':')[-1], metres(r['pos']), -(r.get('turn', r.get('rz', 0)) or 0), r.get('scale', 1)) for r in refs if r.get('section') != 'occlusion']; P = np.array([a[1] for a in at]) if at else np.zeros((0, 3))
    doors = listed(read(d/'interactions.json'), 'rows', 'doors'); f = next((p for p in (d/'land.npz', d/'LAND.npz') if p.is_file()), None); earth = None
    if f:
        from scipy.interpolate import RegularGridInterpolator
        q = np.load(f); x, y = q['x'].astype(float), q['y'].astype(float); z = q['z' if 'z' in q.files else 'height'].astype(float); far = np.abs(x).max() > 5000
        if far: x, y, z = (x-O[0])/U, (y-O[1])/U, z/U
        z = z if z.shape == (len(y), len(x)) else z.T; ground = RegularGridInterpolator((y, x), z, bounds_error=False, fill_value=np.nan); earth = lambda x, y: ground(np.column_stack((y, x)))
    W = [w for w in listed(read(d/'water.json'), 'waters', 'rows') if w.get('outline')]
    def wet(level, sheets):
        def g(x, y):
            from shapely import Polygon, contains_xy
            h = np.full(len(x), -np.inf if level is None else float(level))
            for w in sheets: k = contains_xy(Polygon(w[0]), x, y); h[k] = np.maximum(h[k], w[1])
            return h
        return g
    for S in scenes:
        if only and S['id'] not in only: continue
        a = [*(S.get('at') or (0, 0))]; c = np.array(S['centre'][:2], float)+a; R = float(S['radius'])
        def outside(S=S, c=c, R=R, a=a):
            gone = set(); near = [(k, moved(t, p, s)) for k, p, t, s in at if np.hypot(*(p[:2]-c)) < R+40]; rs = rows(M, near, gone)
            for q in sorted((d/'outdoors').glob('*/room.json')):
                f = read(q.parent/'furnish.json', {}); o = read(q, {}).get('origin') or read(q, {}).get('at'); things = f.get('things', []) if f else []
                T = furniture(things, table); rs += [t for t in T if t['solids'] and np.hypot(*(t['solids'][0][0][:, :2].mean(0)-c)) < R+5]
            D = []
            for q in doors:
                p = q.get('pos') or q.get('position')
                if not p or q.get('room') or q.get('kind') not in (None, 'entry', 'hatch', 'door', 'gate', 'cave') or np.hypot(*(metres(p)[:2]-c)) > R+5: continue
                D.append(dict(name=q.get('slot') or q.get('id'), also=[q.get('slot'), q.get('id')], partner=q.get('partner'), at=metres(p), arrival=metres(q['arrival']) if q.get('arrival') else None, key=q.get('key') or q.get('leaf')))
            s = S['start']; sheets = [([metres([*p[:2], 0])[:2] for p in w['outline']], (w.get('level', w.get('z', (w.get('at') or [0, 0, 0])[2]))-0)/U) for w in W if w.get('kind') not in ('puddle', 'basin')]
            return dict(name=S['id'], inside=False, rows=open_up(rs, D), doors=D, start=[np.array([s[0]+a[0], s[1]+a[1], s[2]])], water=wet(S.get('water') if S.get('water') is not None or W else 0., sheets), earth=earth, lo=[*(c-R), -60.], hi=[*(c+R), 200.], gone=gone, flats=[])
        yield S['id'], outside
    for f in sorted((d/'rooms').glob('*/room.json')):
        n = f.parent.name
        if only and n not in only: continue
        def inside(f=f, n=n):
            r = read(f, {}); gone = set(); local = in_metres(r, M); R = []
            for q in r.get('refs') or []:
                p = np.array(q.get('position') or q['pos'], float)[:3]/(1 if local else U); R.append((q.get('mesh') or q['key'], moved((1 if local else -1)*(q['yaw'] if 'yaw' in q else q.get('turn', 0)), p, q.get('scale', 1))))
            rs = rows(M, R, gone); F = read(f.parent/'furnish.json', {}); rs += furniture(F.get('things', []) if F else [], table); D = []
            for q in r.get('doors') or []:
                p = q.get('position') or q.get('pos')
                if p: D.append(dict(name=q.get('slot') or 'a door', also=[q.get('slot'), q.get('id')], partner=q.get('partner'), at=np.array(p[:3], float), arrival=np.array(q['arrival'][:3], float) if q.get('arrival') else None, key=q.get('base') or q.get('leaf')))
            b = r.get('bounds'); V = [P for q in rs for P, _ in q['solids']]; V = np.concatenate(V) if V else np.zeros((1, 3)); lo, hi = (np.array(b['lo'], float)-.6, np.array(b['hi'], float)+.6) if isinstance(b, dict) else (V.min(0), V.max(0)); ws = sheets_of(r.get('waters')); level = r.get('water')
            s = [np.array(r['arrival'][:3], float)] if r.get('arrival') else []
            return dict(name=n, inside=True, rows=open_up(rs, D), doors=D, start=s or [q['arrival'] for q in D if q['arrival'] is not None][:1], water=wet(level if isinstance(level, (int, float)) else None, ws), earth=None, lo=lo, hi=hi, gone=gone, flats=[(k, np.array(v[:3], float)) for k, v in (r.get('checks') or {}).items() if len(v) > 2])
        yield n, inside


# ---- what is wrong with the ways ----------------------------------------------------------------------------------------------------
SIZES = (1.7, 1.5, 1.3, 1.1, .9, .7)
LEAST = 3.                                     # m2 of floor worth a word


def spot(p): return '({:.1f}, {:.1f}, {:.1f})'.format(*p)


class Ways:
    """One space looked at: its columns, where the body walks from the way in, and where something thinner gets to."""
    def __init__(self, s):
        self.s = s; self.names = [r['name'] for r in s['rows']]; self.K = Columns([(P, E, i) for i, r in enumerate(s['rows']) for P, E in r['solids']], s['lo'], s['hi'], s['earth'])
        self.W = Stands(self.K, water=s['water']); self.T = Stands(self.K, 1., .2, water=s['water']); self.B = Stands(self.K, least=.65); self.found = []; W, T = self.W, self.T; self.climb()
        self.start = next((i for i in (W.find(p) for p in s['start']) if i >= 0), -1); self.main = W.part == W.part[self.start] if self.start >= 0 else np.zeros(len(W.c), bool)
        k = [T.find(p, .6) for p in s['start']]; k = [i for i in k if i >= 0]; self.thin = np.isin(T.part, T.part[k]) if k else np.zeros(len(T.c), bool); self.tree = cKDTree(W.P[self.main]) if self.main.any() else None
        k = [T.find(d['arrival'], .6) for d in s['doors'] if d['arrival'] is not None]; k = [i for i in k if i >= 0]; self.trod = self.thin | np.isin(T.part, T.part[k]) if k else self.thin          # and from every door: a roof or a deck may be come to from inside alone
        held = np.array([bool(r.get('held')) for r in s['rows']]+[False]); self.floor = ~held[self.K.top[W.run]] if len(W.c) else np.zeros(0, bool); self.same = self.match(T); self.leaves = {d.get('key') for d in s['doors']}

    def climb(self):
        """Ladders join the floors at their two ends. One that ends at no floor, or under a hatch too tight to climb through, is told."""
        W, T, K = self.W, self.T, self.K; links = []; also = []; self.ladders = []
        for o, r in enumerate(self.s['rows']):
            own = K.top[W.run] == o if len(W.c) and r.get('climbs') and len(r['solids']) < 4 else np.zeros(len(W.c), bool)
            for a, b, d in r.get('climbs', ()):
                if not (self.s['lo'][0] < a[0] < self.s['hi'][0] and self.s['lo'][1] < a[1] < self.s['hi'][1]) or not len(W.c): continue
                flat = lambda p, lo, hi, far=1.0: np.flatnonzero(~own & (np.hypot(*(W.P[:, :2]-p[:2]).T) < far) & (W.z > p[2]+lo) & (W.z < p[2]+hi)); foot, head = flat(a, -.75, .25), flat(b, -.75, .55); self.ladders.append((r['name'], a, b))
                called = re.search('lad|rung|climb', r['name'], re.I)
                if not len(foot) or not len(head):
                    if called and not (len(foot) and self.door_by(b) or len(head) and self.door_by(a)): self.cut = getattr(self, 'cut', [])+[(r['name'], a, b, not len(foot), not len(head))]
                    continue
                near = lambda k, p: k[np.argmin(np.hypot(*(W.P[k, :2]-p[:2]).T))]; i, j = near(foot, a), near(head, b); apart = W.part[i] != W.part[j]; links.append((i, j)); n = np.array([d[1], -d[0]]); n = n/max(np.hypot(*n), 1e-6); side = []
                for s in (-1, 1):                                            # which side of the rungs is the climber's
                    tight = []
                    for z in np.arange(a[2]+.1, b[2]+.2, .15):
                        t = np.clip((z-a[2])/max(b[2]-a[2], 1e-6), 0, 1); q = np.rint((a[:2]+(b-a)[:2]*t+s*n*.38-K.o)/GRID).astype(int)
                        if (q < 0).any() or (q >= K.n).any(): continue
                        ok, run, gap = K.body(np.array([q[0]*K.n[1]+q[1]]), np.array([z]), TALL-.1, .42, 0.); tight += [] if ok[0] or self.who(run[0], z) == r['name'] else [(z, run[0])]
                    side.append(tight)
                best = min(side, key=len)
                if len(best) > 2 and (called or apart): self.say('ladder tight', [*(a[:2]+b[:2])/2, best[0][0]], f"the ladder of {r['name']} from {spot(a)} to {spot(b)} cannot be climbed: {self.who(best[len(best)//2][1], best[len(best)//2][0])} stands in front of its rungs from {best[0][0]:.1f} m up", 'keep 0.7 m clear before the rungs from foot to head, and open the hatch 0.8 by 0.9 m', b[2]-a[2])
        if links:
            W.join(links); t = {int(k): n for n, k in enumerate(self.match(T)) if k >= 0}; T.join([(t[i], t[j]) for i, j in links if i in t and j in t])

    def match(self, T):
        """The body's own spot on each spot of something thinner, or -1."""
        W = self.W
        if not len(W.c) or not len(T.c): return np.full(len(T.c), -1)
        pos = np.minimum(np.searchsorted(W.key, T.key-1e-4), len(W.c)-1); return np.where(np.abs(W.key[pos]-T.key) < 2e-4, pos, -1)

    def who(self, run, z):
        """The piece that a body standing at height z runs into in this run of solids: the one that fills most of its height there, never the floor it stands on."""
        if run < 0: return 'nothing'
        c, a, b, w = self.K.raw; i, j = np.searchsorted(c, self.K.c[run]), np.searchsorted(c, self.K.c[run], 'right'); over = np.minimum(b[i:j], z+TALL)-np.maximum(a[i:j], z+KNEE)
        if not len(over): return 'nothing'
        q = w[i:j][np.argmax(over)]; return 'the ground' if q < 0 else self.names[q]

    def say(self, kind, at, text, cure, size=0., about=()): self.found.append(dict(kind=kind, at=[round(float(v), 2) for v in at], text=text, cure=cure, size=round(float(size), 2), about=[int(q) for q in about]))

    def room_at(self, c, z):
        """How high and how wide a body may be at one spot: (height with its own width, width with its own height, the run in the way)."""
        c, z = np.array([c]), np.array([z]); _, run, _ = self.K.body(c, z); h = next((h for h in np.arange(TALL, .5, -.05) if self.K.body(c, z, h)[0][0]), 0.); w = next((w for w in (.5, .4, .3, .2, .1) if self.K.body(c, z, TALL, w)[0][0]), 0.); return h, w, int(run[0])

    def squeeze(self, c, z):
        """In words: what stops a body at this spot."""
        h, w, run = self.room_at(c, z); who = self.who(run, z); low = self.K.lo[run]-z if run >= 0 else 0
        if low > .9: return f'{who} hangs {max(low, h):.2f} m over the floor; a body needs {TALL:.2f}', f'lift it, lower the floor, or open what is over it to {TALL:.2f} m', who
        return f'{who} leaves {"no way" if w < .1 else f"a way {w:.1f} m wide"}; a body needs {WIDE:.2f}', 'make the way 0.9 m wide, or move what stands in it', who

    def pinched(self, T=None, want=None, least=LEAST):
        """Floors the body would stand on, that only something thinner gets to: told by what is in the way. `want` names the floors (parts of W) to look for."""
        from scipy.sparse.csgraph import dijkstra
        W = self.W; T = T or self.T; same = self.same if T is self.T else self.match(T)
        if self.tree is None or not len(T.c): return set()
        src = np.flatnonzero(same >= 0); src = src[self.main[same[src]]]
        if not len(src): return set()
        k = np.flatnonzero((same >= 0) & np.isin(T.part, np.unique(T.part[src]))); k = k[~self.main[same[k]] & self.floor[same[k]]]; part = W.part[same[k]]; n = np.bincount(part) if len(k) else np.zeros(0); big = np.flatnonzero(n*GRID**2 > least); big = big if want is None else np.intersect1d(big, want)
        if not len(big): return set()
        m = len(T.c); free = same >= 0; cost = np.where(free[T.a] & free[T.b], 1., 4.); g = coo_matrix((np.r_[cost, np.full(len(src), 1e-3)], (np.r_[T.a, np.full(len(src), m)], np.r_[T.b, src])), (m+1, m+1)).tocsr(); dist, prev = dijkstra(g, directed=False, indices=m, return_predecessors=True); by = {}
        for q in big:
            i = k[part == q]; i = i[np.argmin(dist[i])]; path = [i]
            while prev[path[-1]] not in (m, -9999): path.append(prev[path[-1]])
            path = np.array(path[::-1]); bad = path[same[path] < 0]; bad = bad if len(bad) else path[:1]; ok, run, gap = self.K.body(T.c[bad], T.z[bad]); j = bad[np.argmin(np.where(run >= 0, gap, 9))]; at = T.P[j]; text, cure, who = self.squeeze(T.c[j], T.z[j]); inn = W.P[W.part == q]
            if who in self.leaves: continue
            e = by.setdefault((who, *np.round(at[:2])), dict(at=at, text=text, cure=cure, area=0., to=inn[np.argmin(np.hypot(*(inn[:, :2]-inn[:, :2].mean(0)).T))], about=[])); e['area'] += n[q]*GRID**2; e['about'].append(q)
        for e in by.values(): self.say('shut off', e['at'], f"{e['area']:.1f} m2 of floor about {spot(e['to'])} cannot be reached: {e['text']}", e['cure'], e['area'], e['about'])
        return set(big.tolist())

    def level_by(self, p, r=.35):
        """The share of a disc round a spot that is floor at its height."""
        B = self.B; i = B.find(p, .15, .3)
        if i < 0: return 0.
        m = round(r/GRID); hit = n = 0
        for x in range(-m, m+1):
            for y in range(-m, m+1):
                if math.hypot(x, y)*GRID <= r+1e-6: n += 1; j = B.near(np.array([i]), x, y, .13)[1]; hit += len(j)
        return hit/n

    def stairs(self):
        W, B, K = self.W, self.B, self.K; all_ = cKDTree(W.P) if len(W.c) else None; thin = cKDTree(self.T.P[self.trod]) if self.trod.any() else None; self.flights = []; self.cuts = []
        if thin is None: return
        for f in flights(B):
            owner = np.bincount(K.top[B.run[f['spots']]]).argmax(); row = self.s['rows'][owner]; f['name'] = row['name']; self.cuts += [f] if f['flat'] > .6 and not row.get('held') and len(f['spots']) > 80 else []; P = B.P[f['spots']]; lo, hi = B.z[f['low']].mean(), B.z[f['high']].mean()
            if row.get('held') or not f['steps'] or len(P) < 60 or hi-lo < (.6 if re.search('stair|step|flight', row['name'], re.I) else 1.): continue          # three boards of a shelf are no stair
            wet = self.s['water'](*P[:, :2].T) if self.s['water'] else np.full(len(P), -np.inf); dry = P[:, 2] > wet-1.0
            if not dry.all():                                                # what lies deep under water is swum: the flight begins where one stands
                if dry.sum() < 60 or np.ptp(P[dry][:, 2]) < .6: continue
                f['spots'] = f['spots'][dry]; P = P[dry]; z = P[:, 2]; f['low'] = f['spots'][z < z.min()+.24]; f['high'] = f['spots'][z > z.max()-.24]; f['foot'] = B.P[f['low']].mean(0); f['swum'] = True; lo, hi = z.min(), hi
            if not re.search('stair|step|flight|ramp', row['name'], re.I) and not self.door_by(f['head'], 1.3):      # blocks heaped like steps, an oven or a tiered plinth, lead up to no floor
                b = B.P; k = (np.abs(b[:, 2]-hi) < .25) & (np.hypot(*(b[:, :2]-f['head'][:2]).T) < 1.3); k[f['spots']] = False
                if k.sum()*GRID**2 < .6: continue
            touch = lambda k: thin.query(B.P[k]*1., distance_upper_bound=.55)[0].min() < .55
            low, high = touch(f['low']), touch(f['high'])
            if not (low or high):                                            # a run of ledges, the back of a vault: no stair, unless its maker calls it one or a door stands at its end
                if (re.search('stair|steps|flight', row['name'], re.I) or self.door_by(f['head'], 1.3) or self.door_by(f['foot'], 1.3)) and f['steps'] >= 4:
                    self.say('flight cut off', f['foot'], f"a flight of {row['name']}, {f['steps']} steps from {spot(f['foot'])} to {spot(f['head'])}: nobody gets to either end of it", 'join its foot to the floor below and its head to the floor above, or take it away', hi-lo)
                continue
            # the body, no farther than a pace from the flight
            at = cKDTree(P*[1, 1, .5]); near = np.flatnonzero((W.P[:, 2] > lo-.35) & (W.P[:, 2] < hi+.35)); near = near[np.isfinite(at.query(W.P[near]*[1, 1, .5], distance_upper_bound=.7)[0])] if len(near) else near; on = np.zeros(len(W.c), bool); on[near] = True; part = W.parts(on[W.a] & on[W.b])
            foot, head = near[W.z[near] < lo+.28], near[W.z[near] > hi-.28]; both = np.intersect1d(part[foot], part[head]); f.update(name=row['name'], passes=len(both) > 0, lo=lo, hi=hi); self.flights.append(f); what = f"a flight of {row['name']}, {f['steps']} steps from {spot(f['foot'])} to {spot(f['head'])}"
            if not len(both):
                ok, run, gap = K.body(B.c[f['spots']], B.z[f['spots']]); z = B.z[f['spots']]; lev = np.round((z-lo)/.12).astype(int); worst = None
                for l in np.unique(lev):                                     # the tread with the least room at its best place
                    k = np.flatnonzero(lev == l); g = np.where(ok[k], 9., np.where(run[k] >= 0, gap[k], 9.)); b = k[np.argmax(g)]
                    if worst is None or g.max() < worst[0]: worst = (g.max(), b)
                g, b = worst
                if g < 9: text, cure, _ = self.squeeze(B.c[f['spots'][b]], z[b]); self.say('no headroom' if g > .9 else 'flight blocked', P[b], f'{what}: {text}', cure+': `rooms.stairs` finds a place for a flight with its well, headroom and landings', hi-lo)
                elif not len(head) or not len(foot): self.say('flight ends', f['head'] if not len(head) else f['foot'], f'{what}: no body can stand at its {"head" if not len(head) else "foot"}: it ends against a wall, under a roof or in the air', 'give it a landing 0.9 m deep with 1.85 m clear, or end it where a floor is', hi-lo)
                else: self.say('flight broken', P[len(P)//2], f'{what}: a body cannot walk it from foot to head, though it stands at both', 'no step higher than 0.34 m, no gap between the treads, 0.6 m clear between rail and wall', hi-lo)
                continue
            mine = np.zeros(len(W.c), bool); mine[near[at.query(W.P[near]*[1, 1, .5])[0] < .12]] = True; rest = W.parts(~mine[W.a] & ~mine[W.b]); size = np.bincount(rest)
            deep = self.s['water'](*f['foot'][None, :2].T)[0] if self.s['water'] else -np.inf
            for end, k in (('head', head), *(() if f.get('swum') or deep > f['foot'][2]+.15 else (('foot', foot),))):          # a stair goes down into water to be swum from
                k = k[np.isin(W.part[k], W.part[near[np.isin(part[near], both)]])]; out = k[~mine[k]]; e = f[end]
                if not len(out) or size[rest[out]].max()*GRID**2 < .25 and not self.door_by(e): self.say('leads nowhere', e, f'{what}: beyond its {end} there is no floor and no door', 'end it on a floor or at a door, or take it away', hi-lo); continue
                best = max(self.level_by(W.P[i]) for i in out[np.argsort(np.hypot(*(W.P[out, :2]-e[:2]).T))[:60:4]])
                if best < .72: self.say('landing', e, f'{what}: the landing at its {end} is too small to turn on', 'a landing is as deep as the flight is wide, 0.9 m at the least', hi-lo)

    def knock(self):
        """Flights that run into one another: where they cross, one has no room over the other."""
        t = cKDTree(self.T.P[self.trod]) if self.trod.any() else None; F = [f for f in self.cuts if t is not None and t.query(self.B.P[f['spots']])[0].min() < 1.1]          # not the back of a vault
        for i, f in enumerate(F):
            A = self.B.P[f['spots']]; t = cKDTree(A[:, :2])
            for g in F[:i]:
                if abs(float(f['run']@g['run'])) > .8 and f['name'] == g['name']: continue          # one over the other, turn on turn
                C = self.B.P[g['spots']]; d, j = t.query(C[:, :2], distance_upper_bound=.25); k = np.isfinite(d); dz = np.abs(C[k][:, 2]-A[j[k]][:, 2]); on = (dz > .5) & (dz < TALL)
                if on.sum() > 25: p = C[k][on].mean(0); self.say('flights cut', p, f"a flight of {f['name']} and one of {g['name']} run into one another: {np.median(dz[on]):.1f} m between their treads", 'turn one, or set its foot beyond the other\'s head: `ways.Flight(...).lay(m, others)` refuses a place where they meet', 3.)

    def door_by(self, p, r=1.6): return any(np.hypot(*(d['at'][:2]-p[:2])) < r and abs(d['at'][2]-p[2]) < 2.5 for d in self.s['doors'])

    def doors(self):
        W, K = self.W, self.K
        for d in self.s['doors']:
            a = d['arrival']
            if a is None: continue
            i = W.find(a); level = self.s['water'](a[None, 0], a[None, 1])[0] if self.s['water'] else -np.inf
            if i < 0 and level > a[2]+1.: i = W.find([a[0], a[1], level-1.15], .8, max(1., level-1.15-a[2])+.5)
            if i < 0:
                k = np.flatnonzero(np.hypot(*(self.B.P[:, :2]-a[:2]).T)+2*np.abs(self.B.P[:, 2]-a[2]) < .5); k = k[np.argsort(np.hypot(*(self.B.P[k, :2]-a[:2]).T))[:1]]
                if len(k): text, cure, _ = self.squeeze(self.B.c[k[0]], self.B.z[k[0]])
                else: text, cure = 'no floor is under it', 'the arrival stands on the floor, its height the floor\'s'
                self.say('door shut in', a, f"who comes through {d['name']} cannot stand where it says: {text}", cure, 9)
            elif not self.main[i]:
                n = (W.part == W.part[i]).sum()*GRID**2; self.say('door cut off', a, f"who comes through {d['name']} gets no farther than {n:.1f} m2: no way joins it to the way in", 'see what is shut off, or a flight that fails, near it; else it wants a stair or a path', 9+n, [W.part[i]])
            else:                                                             # straight on from the sill: nothing stands in the door's own way
                v = a[:2]-d['at'][:2]; L = np.hypot(*v); v = v/max(L, 1e-6)
                for t in np.arange(.8, L+.01, .1):                       # nearer than that one already has the door in hand
                    q = d['at'][:2]+v*t; c = np.rint((q-K.o)/GRID).astype(int); c = np.array([c[0]*K.n[1]+c[1]]); j = np.searchsorted(self.B.key, c*BIG+a[2]+KNEE, 'right')-1
                    if j[0] < 0 or self.B.c[j[0]] != c[0] or abs(self.B.z[j[0]]-a[2]) > .6: continue
                    ok, run, gap = K.body(c, self.B.z[j], TALL, .4)
                    if not ok[0]:
                        who = self.who(run[0], self.B.z[j[0]])
                        if d.get('key') and who == d['key']: continue
                        text, cure, _ = self.squeeze(c[0], self.B.z[j[0]]); self.say('in the door', [*q, self.B.z[j[0]]], f"the way in by {d['name']} is not clear: {text}", cure, 5); break

    def unseen(self):
        """Rooms alone: a floor in plain sight that no way leads to."""
        W = self.W
        if self.tree is None or not self.s['inside']: return
        thin = np.zeros(len(W.c), bool); t = self.same[self.thin & (self.same >= 0)]; thin[t] = True; k = np.flatnonzero(~self.main & ~thin & self.floor & np.isfinite(self.K.clear[W.run])); n = np.bincount(W.part[k]) if len(k) else np.zeros(0); lost = []
        for q in np.flatnonzero(n*GRID**2 > 2.5):
            i = k[W.part[k] == q]; P = W.P[i][::max(1, len(i)//40)]+[0, 0, 1.2]; M = W.P[self.main][::max(1, int(self.main.sum())//300)]+[0, 0, 1.6]; A, B = np.repeat(P, len(M), 0), np.tile(M, (len(P), 1)); D = B-A; L = np.linalg.norm(D, axis=1); j = L < 14
            if not j.any(): continue
            free = scene(self.s).run(A[j].astype('f4'), (D[j]/L[j][:, None]).astype('f4'), query='DISTANCE', dists=L[j].astype('f4')) >= L[j]*.999
            d, j = self.tree.query(W.P[i]*[1, 1, 1], k=1, distance_upper_bound=2.2); near = np.isfinite(d); up = np.median(W.P[i][near][:, 2]-self.tree.data[j[near]][:, 2]) if near.any() else 9.
            thick = np.median(W.K.hi[W.run[i]]-W.K.lo[W.run[i]])
            if len(i)*GRID**2 < 8 and KNEE < up < 3.2 and (up < 1.9 or thick > .9): continue          # the top of a tomb or a counter: nobody stands under it, so it is no storey
            if free.sum() > 5: lost.append((q, i))
        told = self.pinched(self.B, [q for q, _ in lost], 2.5) if lost else ()
        for q, i in lost:
            if q not in told: d = self.drop(i); self.say('no way', W.P[i].mean(0), f'{len(i)*GRID**2:.1f} m2 of floor at {spot(W.P[i].mean(0))} are seen and '+(f'only a drop of {d:.1f} m leads to them' if d else 'no way leads to them'), 'give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor', len(i)*GRID**2, [q])

    def drop(self, i):
        """How far one falls who steps off the walk onto these spots: the least, or None."""
        W = self.W; M = np.flatnonzero(self.main)
        if not len(M): return None
        d, j = cKDTree(W.P[M][:, :2]).query(W.P[i][:, :2], k=8, distance_upper_bound=.75); ok = j < len(M); f = np.where(ok, W.z[M[np.minimum(j, len(M)-1)]]-W.z[i][:, None], 0); f = f[(f > KNEE) & (f < 8.5)]; return float(f.min()) if len(f) else None

    def zones(self):
        for n, p in self.s['flats']:
            i = self.W.find(p, .8)
            if i >= 0 and not self.main[i]: self.say('spot cut off', p, f'the spot `{n}` of room.json cannot be walked to from the way in', 'see what is shut off near it', 3, [self.W.part[i]])


# ---- fittings -----------------------------------------------------------------------------------------------------------------------
NEAR, LOOSE, OFF, BACK = .025, .08, .045, .6                 # m: what is so near touches; what stands farther off shows light behind it; how far behind a fitting its wall is looked for


class Fixed:
    """Everything drawn in a space by its single members, and which of them touch."""
    eyes = None

    def __init__(self, s):
        from lite.walked import _scene
        T, M, S, O, n = [], [], [], [], 0
        for o, r in enumerate(s['rows']):
            if not r['drawn'] or not len(r.get('members', ())): continue
            t = np.concatenate([t for _, t in r['drawn']]); T.append(t); M.append(r['members']+n); k = r['members'].max()+1; n += k; O.append(np.full(k, o)); q = np.zeros(k, bool)
            a = np.concatenate([np.full(len(t), soft(m)) for m, t in r['drawn']]); q[r['members'][a]] = True; S.append(q)
        self.s = s; self.T = np.concatenate(T).astype('f4'); self.m = np.concatenate(M); self.soft = np.concatenate(S); self.own = np.concatenate(O); self.n = n; self.scene = _scene(self.T); i = np.repeat(self.m, 3); P = self.T.reshape(-1, 3)
        self.lo, self.hi = np.full((n, 3), np.inf), np.full((n, 3), -np.inf); np.minimum.at(self.lo, i, P); np.maximum.at(self.hi, i, P); self.size = np.linalg.norm(self.hi-self.lo, axis=1); self.order = np.argsort(self.m, kind='stable'); self.first = np.searchsorted(self.m[self.order], np.arange(n+1))

    def hits(self, O, D, L, mine, most=6):
        """Along each ray the members met that are not its own: [(ray, member, how far)], nearest first."""
        out = []; live = np.arange(len(O)); t0 = np.zeros(len(O)); O = np.asarray(O, 'f4'); D = np.asarray(D, 'f4')
        for _ in range(most):
            if not len(live): break
            q = self.scene.run(O[live]+D[live]*t0[live, None].astype('f4'), D[live], output=1); ok = (q['geomID'] >= 0) & (q['tfar']+t0[live] <= L[live]); live, t, p = live[ok], (q['tfar'][ok]+t0[live[ok]]), q['primID'][ok].astype(int); g = self.m[p]; out.append((live, g, t)); t0[live] = t+1e-4
        r, g, t = (np.concatenate(v) for v in zip(*out)) if out else (np.zeros(0, int),)*3; k = g != mine[r]; return r[k], g[k], t[k]

    def touch(self, most=36):
        """Which member touches which, by their own edges run through the others and by short feelers from them."""
        rng = np.random.default_rng(0); cnt = np.diff(self.first); pick = np.concatenate([self.order[a:b] if b-a <= most else self.order[a:b][np.linspace(0, b-a-1, most).astype(int)] for a, b in zip(self.first, self.first[1:])]); w = self.m[pick]; E = self.T[pick]; A = E.reshape(-1, 3); B = np.roll(E, -1, 1).reshape(-1, 3); w3 = np.repeat(w, 3); D = B-A; L = np.linalg.norm(D, axis=1); k = L > 1e-4
        r, g, _ = self.hits(A[k], D[k]/L[k][:, None], L[k], w3[k]); I, J = [w3[k][r]], [g]; c = self.groups(I, J); lone = np.isin(w, np.flatnonzero(np.bincount(c)[c] < 3)) | (self.size[w] < 1.5); E, w = E[lone], w[lone]; N = np.cross(E[:, 1]-E[:, 0], E[:, 2]-E[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; P = np.concatenate((E.mean(1), E[:, 0]*.9+E.mean(1)*.1)); N = np.concatenate((N, N)); w = np.concatenate((w, w))
        for s in (1, -1): r, g, _ = self.hits(P, s*N, np.full(len(P), NEAR), w, 3); I.append(w[r]), J.append(g)
        self.pairs = np.concatenate(I), np.concatenate(J); return self.pairs

    def groups(self, I, J, keep=None):
        i, j = np.concatenate(I), np.concatenate(J)
        if keep is not None: k = keep[i] & keep[j]; i, j = i[k], j[k]
        return connected_components(coo_matrix((np.ones(len(i)), (i, j)), (self.n,)*2), directed=False)[1]

    def box(self, k): return self.lo[k].min(0), self.hi[k].max(0)

    def gap(self, k, t, lo, hi, far=.8):
        """How far these members are from everything else, to a centimetre."""
        mine = np.zeros(self.n, bool); mine[k] = True; near = np.flatnonzero(((self.lo < hi+far) & (self.hi > lo-far)).all(1) & ~mine)
        if not len(near): return far
        o = self.tris(near); T = self.T[o].astype(float); A = dots(self.T[t].astype(float), .05); A = A[::max(1, len(A)//500)]; got = far
        for reach in (.12, far):
            Q = T[((T.min(1) < hi+reach) & (T.max(1) > lo-reach)).all(1)]; got = min(got, off(A, Q)) if len(Q) else got
            if got < reach: break
        return got

    def seen(self, k, t, m, far=14.):
        """Does a visitor on the walk see it?"""
        E = self.eyes
        if E is None: return True
        d = np.linalg.norm(E-m, axis=1); e = np.argsort(d)[:4000]; e = e[d[e] < far]; e = e[::max(1, len(e)//40)]
        if not len(e): return False
        P = self.T[t].mean(1)[::max(1, len(t)//12)]; A, B = np.repeat(E[e], len(P), 0), np.tile(P, (len(e), 1)); D = B-A; L = np.linalg.norm(D, axis=1); q = self.scene.run(A.astype('f4'), (D/L[:, None]).astype('f4'), output=1); g = q['primID'].astype(int); return bool(np.isin(self.m[np.maximum(g, 0)], k)[g >= 0].sum() > 2)

    def seated(self, k, lo, hi):
        """Does a block of these hold something in its body? The faces where two stones lie on each other are never seen and were not made, so a cap and its post meet only as bodies."""
        mine = np.zeros(self.n, bool); mine[k] = True; near = np.flatnonzero(((self.lo < hi+.05) & (self.hi > lo-.05)).all(1) & ~mine)
        if not len(near): return False
        T = self.T[self.tris(near)].astype(float); T = T[((T.min(1) < hi+.05) & (T.max(1) > lo-.05)).all(1)]
        if not len(T): return False
        A, B = T.reshape(-1, 3), np.roll(T, -1, 1).reshape(-1, 3); P = np.concatenate([A+(B-A)*f for f in (0, .25, .5, .75)]+[T.mean(1)]); P = P[((P > lo-.05) & (P < hi+.05)).all(1)]
        for q in k[np.argsort(-self.size[k])][:12]:
            V = self.T[self.tris([q])].reshape(-1, 3).astype(float)
            if np.linalg.eigvalsh(np.cov(V.T))[0] < 4e-4: continue            # a sheet, a cord or a root has no body
            try: E = ConvexHull(V).equations
            except Exception: continue
            if len(P) and (P@E[:, :3].T+E[:, 3] < .03).all(1).any(): return True
        return False

    def tris(self, k): return np.concatenate([self.order[self.first[q]:self.first[q+1]] for q in k])


def dots(T, step):
    """Points over triangles about `step` apart, their corners among them."""
    n = np.ceil(np.maximum(np.linalg.norm(T[:, 1]-T[:, 0], axis=1), np.linalg.norm(T[:, 2]-T[:, 0], axis=1))/step).astype(int).clip(1, 60); out = []
    for m in np.unique(n):
        k = T[n == m]; u, v = np.meshgrid(np.arange(m+1)/m, np.arange(m+1)/m, indexing='ij'); q = u+v <= 1+1e-9; u, v = u[q][:, None], v[q][:, None]; out.append((k[:, None, 0]+(k[:, 1]-k[:, 0])[:, None]*u+(k[:, 2]-k[:, 0])[:, None]*v).reshape(-1, 3))
    return np.concatenate(out)


def off(A, T):
    """The least distance from points A to triangles T."""
    best = np.inf; a, e, f = T[:, 0], T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; n = np.cross(e, f); N = np.maximum((n*n).sum(1), 1e-18)
    for i in range(0, len(A), max(1, 400000//len(T))):
        P = A[i:i+max(1, 400000//len(T)), None]; w = P-a; h = (w*n).sum(2); u = (np.cross(w, f)*n).sum(2)/N; v = (np.cross(e, w)*n).sum(2)/N; on = (u >= 0) & (v >= 0) & (u+v <= 1)
        if on.any(): best = min(best, float((np.abs(h)/np.sqrt(N))[on].min()))
        for p, d in ((a, e), (a, f), (a+e, f-e)): t = np.clip(((P-p)*d).sum(2)/np.maximum((d*d).sum(1), 1e-18), 0, 1); best = min(best, float(np.linalg.norm(P-p-t[..., None]*d, axis=2).min()))
    return best


def afloat(F, say):
    """What touches nothing: neither the ground nor anything that stands."""
    c = F.groups([F.pairs[0]], [F.pairs[1]]); big = np.zeros(c.max()+1, bool); big[c[F.size > 3.5]] = True; earth = F.s['earth']; n = np.bincount(c); low = F.lo[:, 2]
    if earth is not None:
        m = (F.lo+F.hi)/2; g = earth(m[:, 0], m[:, 1]); big[c[np.nan_to_num(low-g, nan=9) < .12]] = True
    if F.s['water']: big[c[low < F.s['water'](*((F.lo+F.hi)/2)[:, :2].T)+.15]] = True          # it swims, or its foot is out of sight in the water
    by = {}
    for q, k in zip(*_split(c)):
        if big[q] or F.soft[k].all(): continue
        lo, hi = F.box(k); size = np.linalg.norm(hi-lo)
        if size < .18 or F.s['rows'][F.own[k[0]]].get('leaf'): continue
        t = F.tris(k)
        if len(t) < 8: continue                                              # a dark sheet behind a door or a pane
        gap = F.gap(k, t, lo, hi)
        if gap < LOOSE or F.seated(k, lo, hi) or not F.seen(k, t, (lo+hi)/2): continue
        name = F.s['rows'][F.own[k[0]]]['name']; by.setdefault(name, []).append(((lo+hi)/2, size, gap, k))
    for name, R in by.items(): R.sort(key=lambda r: -r[1]); at, size, gap, k = R[0]; F.shown = getattr(F, 'shown', [])+[(name, at, size, k)]; say('floats', at, f"{len(R)} part{'s' if len(R) > 1 else ''} of {name} touch nothing, the largest {size:.2f} m long and {'more than 0.8' if gap >= .8 else f'{gap:.2f}'} m from anything", 'hang it from a hook, a bracket or a cord that is drawn, or move it until its back is on the wall', size)


def _split(c): o = np.argsort(c, kind='stable'); b = np.flatnonzero(np.diff(c[o]))+1; L = np.split(o, b); return [c[k[0]] for k in L], L


def frames(F, say):
    """Flat rings that stand upright (window frames, door cases, hoops) whose back is off the wall: a straight frame on a curved or a leaning wall."""
    small = F.size < 3.4; c = F.groups([F.pairs[0]], [F.pairs[1]], small & ~F.soft); by = {}
    for q, k in zip(*_split(c)):
        if not small[k[0]] or F.soft[k[0]] or len(k) > 300: continue
        lo, hi = F.box(k); d = hi-lo
        if d[2] < .3 or d[2] > 3.2 or np.hypot(*d[:2]) < .3 or np.hypot(*d[:2]) > 3.4: continue
        t = F.tris(k); P = dots(F.T[t].astype(float), min(.06, .05*max(d[2], .6))); C = np.cov((P-P.mean(0)).T); n = np.linalg.eigh(C)[1][:, 0]
        if abs(n[2]) > .5: continue
        n = n/np.linalg.norm(n); u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); v = np.cross(n, u); m = P.mean(0); x, y, z = (P-m)@u, (P-m)@v, (P-m)@n; cx, cy = (x.min()+x.max())/2, (y.min()+y.max())/2; w, h = np.ptp(x)/2, np.ptp(y)/2
        if np.ptp(z) > max(.3, .5*min(w, h)) or min(w, h) < .24: continue
        a = np.arctan2((y-cy)/h, (x-cx)/w); r = np.hypot((x-cx)/w, (y-cy)/h); arm = ((a+np.pi)/(2*np.pi)*32).astype(int) % 32; rim = np.full(32, -1.); np.maximum.at(rim, arm, r)
        mid = (np.abs(x-cx) < .5*w) & (np.abs(y-cy) < .5*h); cell = np.unique(np.column_stack(((x-cx)[mid]/w*10, (y-cy)[mid]/h*10)).astype(int)+20, axis=0) if mid.any() else ()
        foot = np.abs(np.arange(32)+.5-8) < 4.1; whole = rim > .62          # a door case has no fourth side: its foot is the floor
        if (whole[~foot].mean() < .9 if 2*h > 1.5 else whole.mean() < .9) or len(cell) > .5*81: continue          # no ring, or a filled sheet
        O = (m+u*cx+v*cy)+np.array([(a, b) for a in (-.3, 0, .3) for b in (-.3, 0, .3)])@np.array([u*w, v*h]); deep = []
        for e in (1, -1):                                                    # a frame goes round an opening; a coil or a hoop hangs on a plain wall
            r_, g_, t_ = F.hits(O, np.tile(n*e, (9, 1)), np.full(9, 1.), np.full(9, -1), 4); d_ = np.full(9, 1.); on = ~np.isin(g_, k); np.minimum.at(d_, r_[on], t_[on]); deep.append(np.median(d_))
        if min(deep) < .14 or not F.seen(k, t, m): continue
        O = (m+u*cx+v*cy)+1.22*np.array([(math.cos(q), math.sin(q)) for q in np.linspace(0, 2*math.pi, 13)[:-1]])@np.array([u*w, v*h]); wall = np.zeros(12, bool); plane = np.full(12, np.inf)
        for e in (1, -1): r_, g_, t_ = F.hits(O-n*e*.05, np.tile(n*e, (12, 1)), np.full(12, BACK), np.full(12, -1), 4); on = ~np.isin(g_, k); wall[r_[on]] = True; np.minimum.at(plane, r_[on], np.maximum(t_[on]-.05, 0))
        if wall.mean() < .5: continue                                        # a hoop round a pipe or a sleeve: no wall goes on beyond it
        # round its outer edge, in 32 arms: how near is anything that it could sit on, behind it or beside it
        mine = np.zeros(F.n, bool); mine[k] = True; near = np.flatnonzero(((F.lo < hi+BACK) & (F.hi > lo-BACK)).all(1) & ~mine & ~F.soft)
        if not len(near): continue
        T = F.T[F.tris(near)].astype(float); T = T[((T.min(1) < hi+BACK) & (T.max(1) > lo-BACK)).all(1)]
        if not len(T): continue
        gap = np.full(32, np.nan)
        for g in range(32):
            e = np.flatnonzero((arm == g) & (r > .84*rim[g]) & (r > .6))
            if len(e): gap[g] = off(P[e[::max(1, len(e)//12)]], T)
        let = plane[np.rint(((np.arange(32)+.5)/32*2*math.pi-math.pi)/(2*math.pi)*12).astype(int) % 12] < np.ptp(z)/2+OFF; gap = np.where(let & np.isfinite(gap), np.minimum(gap, OFF), gap)          # where the wall's face meets the frame's own thickness, it is let in
        gap = gap[np.isfinite(gap)]; seen = len(gap); bad = (gap > OFF) & (gap < BACK)
        if any(k[0] in q[3] for q in getattr(F, 'shown', ())): continue      # told already: it touches nothing
        if seen < (18 if 2*h > 1.5 else 20) or (gap >= BACK).any() or not .2 <= bad.mean() < (.92 if whole.all() else .8): continue     # it stands free of any wall, or sits on it
        name = F.s['rows'][F.own[k[0]]]['name']; by.setdefault(name, []).append((bad.sum()/seen, gap.max(), m, 2*w, 2*h, k))
    for name, R in by.items():
        R.sort(key=lambda r: -r[0]*r[1]); share, far, at, w, h, k = R[0]; F.off = getattr(F, 'off', [])+[(name, at, max(w, h), k)]; say('off its wall', at, f"{len(R)} frame{'s' if len(R) > 1 else ''} of {name} stand{'' if len(R) > 1 else 's'} off the wall behind: one {w:.1f} by {h:.1f} m, along {100*share:.0f} in 100 of its edge, by up to {100*far:.0f} cm", 'bend the frame to the wall or cut a flat seat for it: `seat.frame` does either', share*w*h)


def fittings(s, say, eyes=None):
    if not any(len(r.get('members', ())) for r in s['rows']): return
    F = Fixed(s); F.eyes = eyes; F.touch(); afloat(F, say); frames(F, say); return F


def scene(s):
    if '_scene' not in s:
        from lite.walked import _scene
        T = [t for r in s['rows'] for m, t in r['drawn'] if not soft(m)]; s['_scene'] = _scene(np.concatenate(T))
    return s['_scene']


def soft(name): return any(w in name.lower() for w in SOFT)


def ways(s):
    w = Ways(s)
    if w.start < 0: w.say('no start', s['start'][0] if s['start'] else (0, 0, 0), 'nobody can stand where the visitor arrives', 'put the start or the arrival on a floor with a body\'s room over it', 99)
    for n, a, b, foot, head in getattr(w, 'cut', ()): w.say('ladder ends', a if foot else b, f'the ladder of {n} from {spot(a)} to {spot(b)} has no floor to stand on at its {"foot" if foot else "head"}', 'end it at a floor: its poles stand a pace over the edge, its foot on the ground', b[2]-a[2])
    w.doors(), w.pinched(), w.stairs(), w.knock(), w.unseen(), w.zones(); told = {q for f in w.found if f['kind'] not in ('spot cut off',) for q in f['about']}
    w.found = [f for f in w.found if f['kind'] != 'spot cut off' or not set(f['about']) <= told]; return w


# ---- a whole kit ---------------------------------------------------------------------------------------------------------------------
KEEP = Path(__file__).resolve().parents[3]/'work/layout'


def looked(s):
    """One space's findings as plain data, with what its doors open on, so that a floor reached by way of another room is no fault."""
    w = ways(s); fittings(s, w.say, w.W.P[w.main]+[0, 0, 1.6] if w.main.sum() > 30 else None); at = lambda d: w.W.find(d['arrival']) if d['arrival'] is not None else -1; D = []
    for d in s['doors']: i = at(d); D.append(dict(names=[n for n in d['also'] if n], partner=d['partner'], part=int(w.W.part[i]) if i >= 0 else -1))
    return dict(found=w.found, start=int(w.W.part[w.start]) if w.start >= 0 else -1, doors=D, walked=round(float(w.main.sum()*GRID**2), 1), flights=len(getattr(w, 'flights', ())), ladders=len(w.ladders), gone=sorted(s['gone']))


def stamp(folder, name):
    """What a space is made of, as one word: its rows, the files of the models near it, and this code."""
    folder = Path(folder); d = folder/'draft'; h = hashlib.sha1()
    for f in (Path(__file__), Path(__file__).with_name('readback.py'), Path(__file__).resolve().parents[1]/'furnish/table.json', d/'bases.json'): h.update(f.read_bytes() if f.is_file() else b'-')
    r = d/'rooms'/name; keys = None
    if r.is_dir():
        for f in (r/'room.json', r/'furnish.json'): h.update(f.read_bytes() if f.is_file() else b'-')
        keys = {str(q.get('mesh') or q.get('key')) for q in read(r/'room.json', {}).get('refs') or []}
    else:
        for f in (folder/'scenes.json', d/'refs.jsonl', d/'interactions.json', d/'water.json', d/'land.npz', d/'LAND.npz', *sorted((d/'outdoors').glob('*/furnish.json'))): h.update(f.read_bytes() if f.is_file() else b'-')
        keys = {json.loads(l).get('key') for l in (d/'refs.jsonl').read_text().splitlines() if l.strip()} if (d/'refs.jsonl').is_file() else set()
    M = Models(d)
    for k in sorted(map(str, keys)):
        f = M.file(k); h.update(k.encode()+(hashlib.sha1(f.read_bytes()).digest() if f else b'-'))
    return h.hexdigest()[:20]


def _one(a):
    folder, name, again = a; f = KEEP/Path(folder).resolve().name/f'{name}.json'; now = stamp(folder, name); old = read(f, {})
    if old and old.get('stamp') == now and not again: return name, old
    t0 = time.time(); got = dict(stamp=now, **looked(next(spaces(folder, [name]))[1]())); got['took'] = round(time.time()-t0, 1); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(got)); return name, got


def joined(R):
    """Takes out what is reached by way of a door: {space: findings left}."""
    at = {}; [at.setdefault(n, []).append((k, d)) for k, r in R.items() for d in r['doors'] for n in d['names']]; go = {}
    for k, r in R.items():
        for d in r['doors']:
            for n in [d['partner'], *d['names']]:
                for j, e in at.get(n, ()):
                    if j != k and d['part'] >= 0 and e['part'] >= 0: go.setdefault((k, d['part']), set()).add((j, e['part'])); go.setdefault((j, e['part']), set()).add((k, d['part']))
    seen = {(k, r['start']) for k, r in R.items()}; todo = list(seen)
    while todo:
        for q in go.get(todo.pop(), ()):
            if q not in seen: seen.add(q); todo.append(q)
    return {k: [f for f in r['found'] if not f['about'] or any((k, q) not in seen for q in f['about'])] for k, r in R.items()}


def judge(folder, only=None, again=False, jobs=4):
    """{space: what was found} of a whole kit, its spaces side by side; one that has not changed is not looked at again."""
    import multiprocessing
    import os
    from concurrent.futures import ProcessPoolExecutor
    for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '1'          # one thread a space: they run side by side
    os.environ['PYTHONPATH'] = os.pathsep.join(filter(None, [str(Path(__file__).resolve().parents[1]), os.environ.get('PYTHONPATH', '')])); names = [n for n, _ in spaces(folder)]; todo = [(str(Path(folder).resolve()), n, again and (not only or n in only)) for n in names]
    with ProcessPoolExecutor(min(jobs, max(len(todo), 1)), mp_context=multiprocessing.get_context('spawn')) as ex: R = dict(ex.map(_one, todo))
    left = joined(R); return {n: dict(R[n], found=left[n]) for n in names if not only or n in only}


def meant(folder):
    """Ends and drops that a ruin has on purpose: cities/<city>/layout.json, {"meant": [{"space", "at": [x, y, z], "why"}]}. Only these kinds can be meant: a low head never is."""
    return (read(Path(folder)/'layout.json', {}) or {}).get('meant', [])


MEANT = ('leads nowhere', 'flight ends', 'flight cut off', 'no way', 'ladder ends')


def faults(folder, only=None, again=False):
    """The findings in lines, worst first in each space."""
    out = []; M = meant(folder)
    for n, r in judge(folder, only, again).items():
        for f in sorted(r['found'], key=lambda f: -f['size']):
            if f['kind'] in MEANT and any(m.get('space') == n and m.get('why') and math.dist(m['at'], f['at']) < 1.5 for m in M): continue
            out.append(f"{n}: {f['kind']} at {spot(f['at'])}: {f['text']}. Cure: {f['cure']}")
        if r['gone']: out.append(f"{n}: not looked at whole: no model of {', '.join(r['gone'][:4])}")
    return out


def main(a):
    again = '--again' in a; a = [q for q in a if not q.startswith('-')]
    if not a: print(__doc__); return 2
    p = Path(a[0]); p = p if (p/'draft').is_dir() else Path(__file__).resolve().parents[3]/'cities'/a[0]; got = faults(p, a[1:] or None, again); print('\n'.join(got) or 'every way is walked and every fitting sits on its wall'); print(len(got), 'findings'); return bool(got)


if __name__ == '__main__':
    sys.path[0] = str(Path(__file__).resolve().parents[1]); from lite import layout; sys.exit(layout.main(sys.argv[1:]))
