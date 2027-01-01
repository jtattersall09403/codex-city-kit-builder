"""Every way of a place walked with the body of Skyrim's player, and every fitting held against its wall. Metres; only real solids and real triangles in their real pose.

    python kits/core/lite/layout.py show-<lane> [space ...] [--again]      what is wrong, each line with its cure; `tools/handover.py check` runs the same
    from lite import layout; layout.space(placed, doors, start)            the same for a builder's own rows, before anything is written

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
import sys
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
        self.c, self.lo = c[first], a[first]; self.hi = np.full(m, -np.inf); np.maximum.at(self.hi, run, b); best = np.zeros(m, int); k = np.flatnonzero(b >= self.hi[run]-1e-9); best[run[k]] = k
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
            z = np.maximum(z, water(*K.at(c).T)-1.15)
        if least is None: ok = K.body(c, z, tall, wide)[0]; c, z, run = c[ok], z[ok], run[ok]
        o = np.lexsort((z, c)); self.c, self.z, self.run = c[o], z[o], run[o]; self.key = self.c*BIG+self.z; self.P = np.column_stack((K.at(self.c), self.z)) if len(c) else np.zeros((0, 3)); ny = K.n[1]; A, B = [], []
        for x, y in ((1, 0), (0, 1), (1, 1), (1, -1)):
            i, j = self.near(np.arange(len(self.c)), x, y); A.append(i); B.append(j)
        self.a, self.b = (np.concatenate(v) for v in (A, B)) if A else (np.zeros(0, int),)*2; self.part = self.parts(np.ones(len(self.a), bool))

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
        out.append(dict(spots=k, rise=float(np.ptp(z)), steps=len(steps) if stepped else 0, foot=S.P[k[lo]].mean(0), head=S.P[k[hi]].mean(0), run=d/max(np.hypot(*d), 1e-9), low=k[lo], high=k[hi]))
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
            self.made[f] = [(r['sheet'].split('\\')[-1] or r['word'], r['P'][r['I']]) for r in readback.dressed(f)], [(P, planes(P)) for P in S if len(P) > 3]
        return self.made[f]


def rows(models, refs, gone):
    """Placed pieces [(key, frame)] as this module reads them: [dict(name, drawn, solids)]"""
    out = []
    for key, (R, t) in refs:
        if models.file(key) is None: gone.add(key); continue
        drawn, solids = models.get(key); I = np.linalg.inv(R).T; S = []
        for P, E in solids: Q = P@R.T+t; n = E[:, :3]@I.T; k = np.linalg.norm(n, axis=1); n = n/k[:, None]; S.append((Q, np.column_stack((n, -(Q@n.T).max(0)))))
        out.append(dict(name=key, drawn=[(m, T@R.T+t) for m, T in drawn], solids=S))
    return out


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
                D.append(dict(name=q.get('slot') or q.get('id'), at=metres(p), arrival=metres(q['arrival']) if q.get('arrival') else None, key=q.get('key') or q.get('leaf')))
            s = S['start']; sheets = [([metres([*p[:2], 0])[:2] for p in w['outline']], (w.get('level', w.get('z', (w.get('at') or [0, 0, 0])[2]))-0)/U) for w in W if w.get('kind') not in ('puddle', 'basin')]
            return dict(name=S['id'], inside=False, rows=rs, doors=D, start=[np.array([s[0]+a[0], s[1]+a[1], s[2]])], water=wet(S.get('water') if S.get('water') is not None or W else 0., sheets), earth=earth, lo=[*(c-R), -60.], hi=[*(c+R), 200.], gone=gone, flats=[])
        yield S['id'], outside
    for f in sorted((d/'rooms').glob('*/room.json')):
        n = f.parent.name
        if only and n not in only: continue
        def inside(f=f, n=n):
            r = read(f, {}); gone = set(); local = r.get('ref_frame') == 'metres-ccw'; R = []
            for q in r.get('refs') or []:
                p = np.array(q.get('position') or q['pos'], float)[:3]/(1 if local else U); R.append((q.get('mesh') or q['key'], moved((1 if local else -1)*(q['yaw'] if 'yaw' in q else q.get('turn', 0)), p, q.get('scale', 1))))
            rs = rows(M, R, gone); F = read(f.parent/'furnish.json', {}); rs += furniture(F.get('things', []) if F else [], table); D = []
            for q in r.get('doors') or []:
                p = q.get('position') or q.get('pos')
                if p: D.append(dict(name=q.get('slot') or 'a door', at=np.array(p[:3], float), arrival=np.array(q['arrival'][:3], float) if q.get('arrival') else None, key=q.get('base') or q.get('leaf')))
            b = r.get('bounds'); V = [P for q in rs for P, _ in q['solids']]; V = np.concatenate(V) if V else np.zeros((1, 3)); lo, hi = (np.array(b['lo'], float)-.6, np.array(b['hi'], float)+.6) if isinstance(b, dict) else (V.min(0), V.max(0)); ws = [(w['outline'], w['level']) for w in r.get('waters') or [] if w.get('outline')]; level = r.get('water')
            s = [np.array(r['arrival'][:3], float)] if r.get('arrival') else []
            return dict(name=n, inside=True, rows=rs, doors=D, start=s or [q['arrival'] for q in D if q['arrival'] is not None][:1], water=wet(level if isinstance(level, (int, float)) else None, ws), earth=None, lo=lo, hi=hi, gone=gone, flats=[(k, np.array(v[:3], float)) for k, v in (r.get('checks') or {}).items() if len(v) > 2])
        yield n, inside


# ---- what is wrong with the ways ----------------------------------------------------------------------------------------------------
SIZES = (1.7, 1.5, 1.3, 1.1, .9, .7)
LEAST = 1.5                                     # m2 of floor worth a word


def spot(p): return '({:.1f}, {:.1f}, {:.1f})'.format(*p)


class Ways:
    """One space looked at: its columns, where the body walks from the way in, and where something thinner gets to."""
    def __init__(self, s):
        self.s = s; self.names = [r['name'] for r in s['rows']]; self.K = Columns([(P, E, i) for i, r in enumerate(s['rows']) for P, E in r['solids']], s['lo'], s['hi'], s['earth'])
        self.W = Stands(self.K, water=s['water']); self.T = Stands(self.K, 1., .2, water=s['water']); self.B = Stands(self.K, least=.65); self.found = []; W, T = self.W, self.T
        self.start = next((i for i in (W.find(p) for p in s['start']) if i >= 0), -1); self.main = W.part == W.part[self.start] if self.start >= 0 else np.zeros(len(W.c), bool)
        k = [T.find(p, .6) for p in s['start']]; k = [i for i in k if i >= 0]; self.thin = np.isin(T.part, T.part[k]) if k else np.zeros(len(T.c), bool); self.tree = cKDTree(W.P[self.main]) if self.main.any() else None
        self.same = self.match(T); self.leaves = {d.get('key') for d in s['doors']}

    def match(self, T):
        """The body's own spot on each spot of something thinner, or -1."""
        W = self.W
        if not len(W.c) or not len(T.c): return np.full(len(T.c), -1)
        pos = np.minimum(np.searchsorted(W.key, T.key-1e-4), len(W.c)-1); return np.where(np.abs(W.key[pos]-T.key) < 2e-4, pos, -1)

    def who(self, run, low=True):
        if run < 0: return 'nothing'
        i = (self.K.under if low else self.K.top)[run]; return 'the ground' if i < 0 else self.names[i]

    def say(self, kind, at, text, cure, size=0.): self.found.append(dict(kind=kind, at=[round(float(v), 2) for v in at], text=text, cure=cure, size=round(float(size), 2)))

    def room_at(self, c, z):
        """How high and how wide a body may be at one spot: (height with its own width, width with its own height, the run in the way)."""
        c, z = np.array([c]), np.array([z]); _, run, _ = self.K.body(c, z); h = next((h for h in np.arange(TALL, .5, -.05) if self.K.body(c, z, h)[0][0]), 0.); w = next((w for w in (.5, .4, .3, .2, .1) if self.K.body(c, z, TALL, w)[0][0]), 0.); return h, w, int(run[0])

    def squeeze(self, c, z):
        """In words: what stops a body at this spot."""
        h, w, run = self.room_at(c, z); who = self.who(run); low = self.K.lo[run]-z if run >= 0 else 0
        if low > .9: return f'{who} hangs {max(low, h):.2f} m over the floor; a body needs {TALL:.2f}', f'lift it, lower the floor, or open what is over it to {TALL:.2f} m', who
        return f'{who} leaves {"no way" if w < .1 else f"a way {w:.1f} m wide"}; a body needs {WIDE:.2f}', 'make the way 0.9 m wide, or move what stands in it', who

    def pinched(self, T=None, want=None, least=LEAST):
        """Floors the body would stand on, that only something thinner gets to: told by what is in the way. `want` names the floors (parts of W) to look for."""
        from scipy.sparse.csgraph import dijkstra
        W = self.W; T = T or self.T; same = self.same if T is self.T else self.match(T)
        if self.tree is None or not len(T.c): return set()
        src = np.flatnonzero(same >= 0); src = src[self.main[same[src]]]
        if not len(src): return set()
        k = np.flatnonzero((same >= 0) & np.isin(T.part, np.unique(T.part[src]))); k = k[~self.main[same[k]]]; part = W.part[same[k]]; n = np.bincount(part) if len(k) else np.zeros(0); big = np.flatnonzero(n*GRID**2 > least); big = big if want is None else np.intersect1d(big, want)
        if not len(big): return set()
        m = len(T.c); free = same >= 0; cost = np.where(free[T.a] & free[T.b], 1., 4.); g = coo_matrix((np.r_[cost, np.full(len(src), 1e-3)], (np.r_[T.a, np.full(len(src), m)], np.r_[T.b, src])), (m+1, m+1)).tocsr(); dist, prev = dijkstra(g, directed=False, indices=m, return_predecessors=True); by = {}
        for q in big:
            i = k[part == q]; i = i[np.argmin(dist[i])]; path = [i]
            while prev[path[-1]] not in (m, -9999): path.append(prev[path[-1]])
            path = np.array(path[::-1]); bad = path[same[path] < 0]; bad = bad if len(bad) else path[:1]; ok, run, gap = self.K.body(T.c[bad], T.z[bad]); j = bad[np.argmin(np.where(run >= 0, gap, 9))]; at = T.P[j]; text, cure, who = self.squeeze(T.c[j], T.z[j]); inn = W.P[W.part == q]
            if who in self.leaves: continue
            e = by.setdefault((who, *np.round(at[:2])), dict(at=at, text=text, cure=cure, area=0., to=inn[np.argmin(np.hypot(*(inn[:, :2]-inn[:, :2].mean(0)).T))])); e['area'] += n[q]*GRID**2
        for e in by.values(): self.say('shut off', e['at'], f"{e['area']:.1f} m2 of floor about {spot(e['to'])} cannot be reached: {e['text']}", e['cure'], e['area'])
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
        W, B, K = self.W, self.B, self.K; all_ = cKDTree(W.P) if len(W.c) else None; thin = cKDTree(self.T.P[self.thin]) if self.thin.any() else None; self.flights = []
        if thin is None: return
        for f in flights(B):
            owner = np.bincount(K.top[B.run[f['spots']]]).argmax(); row = self.s['rows'][owner]; P = B.P[f['spots']]; lo, hi = P[:, 2].min(), P[:, 2].max()
            if row.get('held') or not f['steps'] or len(P) < 60: continue
            touch = lambda k: thin.query(B.P[k]*1., distance_upper_bound=.55)[0].min() < .55
            low, high = touch(f['low']), touch(f['high'])
            if not (low or high): continue                                    # the back of a vault, a cornice: nobody comes near it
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
            mine = np.zeros(len(W.c), bool); mine[near[at.query(W.P[near]*[1, 1, .5])[0] < .12]] = True; rest = W.parts(~mine[W.a] & ~mine[W.b])
            for end, k in (('head', head), ('foot', foot)):
                k = k[np.isin(part[k], both)]; out = k[~mine[k]]; e = f[end]
                if not len(out) or max(np.bincount(rest[out]))*GRID**2 < .25 and not self.door_by(e): self.say('leads nowhere', e, f'{what}: beyond its {end} there is no floor and no door', 'end it on a floor or at a door, or take it away', hi-lo); continue
                best = max(self.level_by(W.P[i]) for i in out[np.argsort(np.hypot(*(W.P[out, :2]-e[:2]).T))[:60:4]])
                if best < .72: self.say('landing', e, f'{what}: the landing at its {end} is too small to turn on', 'a landing is as deep as the flight is wide, 0.9 m at the least', hi-lo)

    def door_by(self, p, r=1.6): return any(np.hypot(*(d['at'][:2]-p[:2])) < r and abs(d['at'][2]-p[2]) < 2.5 for d in self.s['doors'])

    def doors(self):
        W, K = self.W, self.K
        for d in self.s['doors']:
            a = d['arrival']
            if a is None: continue
            i = W.find(a)
            if i < 0:
                k = np.flatnonzero(np.hypot(*(self.B.P[:, :2]-a[:2]).T)+2*np.abs(self.B.P[:, 2]-a[2]) < .5); k = k[np.argsort(np.hypot(*(self.B.P[k, :2]-a[:2]).T))[:1]]
                if len(k): text, cure, _ = self.squeeze(self.B.c[k[0]], self.B.z[k[0]])
                else: text, cure = 'no floor is under it', 'the arrival stands on the floor, its height the floor\'s'
                self.say('door shut in', a, f"who comes through {d['name']} cannot stand where it says: {text}", cure, 9)
            elif not self.main[i]:
                n = (W.part == W.part[i]).sum()*GRID**2; self.say('door cut off', a, f"who comes through {d['name']} gets no farther than {n:.1f} m2: no way joins it to the way in", 'see what is shut off, or a flight that fails, near it; else it wants a stair or a path', 9+n)
            else:                                                             # straight on from the sill: nothing stands in the door's own way
                v = a[:2]-d['at'][:2]; L = np.hypot(*v); v = v/max(L, 1e-6)
                for t in np.arange(.45, L+.01, .1):
                    q = d['at'][:2]+v*t; c = np.rint((q-K.o)/GRID).astype(int); c = np.array([c[0]*K.n[1]+c[1]]); j = np.searchsorted(self.B.key, c*BIG+a[2]+KNEE, 'right')-1
                    if j[0] < 0 or self.B.c[j[0]] != c[0] or abs(self.B.z[j[0]]-a[2]) > .6: continue
                    ok, run, gap = K.body(c, self.B.z[j], TALL, .4)
                    if not ok[0]:
                        who = self.who(run[0])
                        if d.get('key') and who == d['key']: continue
                        text, cure, _ = self.squeeze(c[0], self.B.z[j[0]]); self.say('in the door', [*q, self.B.z[j[0]]], f"the way in by {d['name']} is not clear: {text}", cure, 5); break

    def unseen(self):
        """Rooms alone: a floor in plain sight that no way leads to."""
        W = self.W
        if self.tree is None or not self.s['inside']: return
        thin = np.zeros(len(W.c), bool); t = self.same[self.thin & (self.same >= 0)]; thin[t] = True; k = np.flatnonzero(~self.main & ~thin & np.isfinite(self.K.clear[W.run])); n = np.bincount(W.part[k]) if len(k) else np.zeros(0); lost = []
        for q in np.flatnonzero(n*GRID**2 > 2.5):
            i = k[W.part[k] == q]; P = W.P[i][::max(1, len(i)//40)]+[0, 0, 1.2]; M = W.P[self.main][::max(1, int(self.main.sum())//300)]+[0, 0, 1.6]; A, B = np.repeat(P, len(M), 0), np.tile(M, (len(P), 1)); D = B-A; L = np.linalg.norm(D, axis=1); j = L < 14
            if not j.any(): continue
            free = scene(self.s).run(A[j].astype('f4'), (D[j]/L[j][:, None]).astype('f4'), query='DISTANCE', dists=L[j].astype('f4')) >= L[j]*.999
            if free.sum() > 5: lost.append((q, i))
        told = self.pinched(self.B, [q for q, _ in lost], 2.5) if lost else ()
        for q, i in lost:
            if q not in told: self.say('no way up', W.P[i].mean(0), f'{len(i)*GRID**2:.1f} m2 of floor at {spot(W.P[i].mean(0))} are seen and no way leads to them', 'give it a stair (`rooms.stairs`), a ladder with a clear hatch, or make it no floor', len(i)*GRID**2)

    def zones(self):
        for n, p in self.s['flats']:
            i = self.W.find(p, .8)
            if i >= 0 and not self.main[i]: self.say('spot cut off', p, f'the spot `{n}` of room.json cannot be walked to from the way in', 'see what is shut off near it', 3)


def scene(s):
    if '_scene' not in s:
        from lite.walked import _scene
        T = [t for r in s['rows'] for m, t in r['drawn'] if not soft(m)]; s['_scene'] = _scene(np.concatenate(T))
    return s['_scene']


def soft(name): return any(w in name.lower() for w in SOFT)


def ways(s):
    w = Ways(s)
    if w.start < 0: w.say('no start', s['start'][0] if s['start'] else (0, 0, 0), 'nobody can stand where the visitor arrives', 'put the start or the arrival on a floor with a body\'s room over it', 99)
    w.doors(), w.pinched(), w.stairs(), w.unseen(), w.zones(); return w
