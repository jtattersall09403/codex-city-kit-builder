"""One review scene of a city as the explorer's files. tools/explore.py calls it; docs/explorer.md says what it needs.

Everything is metres about the scene's own origin, z up. A space (the outside, or one room) is one gzipped block:
corners (16-bit positions about a mesh's centre, 8-bit normals and colours, float UV), faces, instances, solids, the light volume
and the land; scene.json says where each lies.
"""
import functools, gzip, io, json, math, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
for p in (HERE, ROOT/'kits/core'):
    if str(p) not in sys.path: sys.path.insert(0, str(p))
import goods, props                                                       # noqa: E402
from lite import fire, readback, water as falling                                          # noqa: E402

U = 70.
MOST = 24_000_000                                                         # no file is larger
CHUNK = 24.                                                               # metres: what is not repeated is merged by sheet in squares of this
FLICKER = dict(hearth=.22, brazier=.24, cook=.20, forge=.16, coals=.07, candle=.10, lantern=.05, torch=.24)
STRENGTH = dict(hearth=20., brazier=15., cook=8., forge=20., coals=6., candle=5.2, lantern=8.6, torch=12.)     # candela at a metre, for our tone curve


def say(*a): print('  ', *a, flush=True)
def load(p, empty=None): return json.loads(p.read_text()) if p.is_file() else ([] if empty is None else empty)


def turn(a, at=(0, 0, 0), s=1.):
    c, d = math.cos(a), math.sin(a); M = np.eye(4); M[:3, :3] = np.array([[c, -d, 0], [d, c, 0], [0, 0, 1.]])@np.diag(np.broadcast_to(np.asarray(s, float), 3)); M[:3, 3] = at; return M


def move(M, P): return P@M[:3, :3].T+M[:3, 3]


class City:
    """What an export holds, read once: models, placements, doors, land, water."""
    def __init__(self, name, folder=None):
        self.name = name; self.at = Path(folder) if folder else ROOT/'cities'/name; self.draft = d = self.at/'draft'; self.wrong = []
        if not d.is_dir(): raise SystemExit(f'{d} is not there: build the export first (its models go in draft/Data), or `python tools/export.py take {name} <commit>`')
        self.data = d/'Data'; self.files = {}
        for p in self.data.rglob('*.nif'): self.files.setdefault(p.stem.lower(), p) if 'LOD' not in p.relative_to(self.data).parts else self.files.setdefault('far:'+p.stem.lower().replace('_lod_0', ''), p)
        if not self.files: raise SystemExit(f'no model under {self.data}: the made files are not on this machine. `python tools/export.py take {name} <commit>` brings an export back')
        self.pictures = {p.relative_to(self.data).as_posix().lower().removeprefix('textures/').removesuffix('.dds').replace('/', '\\'): p for p in self.data.rglob('*.dds')}
        self.bases = {**load(d/'bases.json', {}), **load(d/'rooms/bases.json', {})}
        r = d/'refs.jsonl'; self.refs = [json.loads(x) for x in r.read_text().splitlines() if x.strip()] if r.is_file() else [json.loads(x) for q in sorted((d/'refs').glob('*.jsonl')) for x in q.read_text().splitlines() if x.strip()]
        self.anchor = self._anchor(); self.doors = load(d/'interactions.json'); self.doors = self.doors if isinstance(self.doors, list) else self.doors.get('rows', self.doors.get('doors', []))
        self.shapes = functools.lru_cache(None)(self._shapes); self.solid = functools.lru_cache(None)(self._solid)

    def _anchor(self):
        """Where the city's own metres begin, in world units: said in counts.json or scenes.json, or worked out from a row that gives both."""
        a = load(self.at/'scenes.json', {}).get('anchor') or load(self.draft/'counts.json', {}).get('anchor')
        if a: return np.array([*a, 0.][:3], float) if len(a) < 3 else np.array(a, float)
        rows = load(self.draft/'spots.json'); rows = rows if isinstance(rows, list) else rows.get('spots', [])
        for r in rows+load(self.draft/'held.json'):
            m = r.get('metres'); p = r.get('at') or r.get('pos')
            if m and p and len(m) == 3: return np.array([p[0]-m[0]*U, p[1]-m[1]*U, 0.])
        m = load(self.at/'kit.json', {}); w = m.get('world') or m.get('anchor')
        if w: return np.array([*w[:2], 0.], float)
        P = np.array([r['pos'][:2] for r in self.refs] or [[0, 0]], float)/U
        if np.abs(np.median(P, 0)).max() < 1200: return np.zeros(3)                      # a show of scenes, whose metres begin at the world's own nought
        self.wrong.append('no anchor: neither draft/counts.json ("anchor": [x, y] in world units) nor a spot with `metres` says where the metres of scenes.json begin; taken as 0, 0'); return np.zeros(3)

    def metres(self, p): return (np.asarray(p, float)-self.anchor)/U

    def file(self, key):
        b = self.bases.get(key); k = Path((b or {}).get('model', key).replace('\\', '/')).stem.lower(); return self.files.get(k) or self.files.get(str(key).lower())

    def _shapes(self, key, far=False):
        p = (self.files.get('far:'+str(key).lower()) if far else None) or self.file(key)
        if p is None: self.wrong.append(f'{key}: placed, but no model of that name is in draft/Data'); return []
        return readback.dressed(p)

    def mine(self):
        """The loose things that the city's kits made themselves (kits/<kit>/items.json), by the id a room's goods give."""
        out = {}
        for f in [self.at/'items.json', *sorted((self.at.parents[1]/'kits').glob('*/items.json'))]:
            for q in load(f, []):
                stem = Path(str(q.get('model') or '').replace('\\', '/')).stem
                if self.file(stem): out[f"{f.parent.name}:{q['id']}"] = dict(name=q['name'].lower(), kind=q.get('kind', 'misc'), size=q['size'], stem=stem.lower(), shapes=lambda stem=stem: self.shapes(stem))
        return out

    def _solid(self, key): p = self.file(key); return readback.model(p)['solid'] if p else np.zeros((0, 3, 3))


# ---- one space ------------------------------------------------------------------------------------------------------------------
class Space:
    def __init__(self, name): self.name, self.parts, self.walls, self.lights, self.fires, self.extra = name, [], [], [], [], {}

    def add(self, key, shapes, M, solid=None, hide=False):
        if shapes: self.parts.append((key, shapes, M))
        if solid is not None and len(solid): self.walls.append(move(M, solid.reshape(-1, 3)).reshape(-1, 3, 3))

    def triangles(self, skip=()):
        """Every opaque face with its colour, for the light: ([n,3,3], [n,3])."""
        T, C = [], []
        for key, S, M in self.parts:
            for s in S:
                if s['cut'] is None and s['glow'] == 0. or s['cut'] is not None and key.startswith('plant:tree'): T.append(move(M, s['P'])[s['I']]); C.append(s['C'][s['I']].mean(1))
        return (np.concatenate(T).astype('f4'), np.concatenate(C)) if T else (np.zeros((0, 3, 3), 'f4'), np.zeros((0, 3)))


def under_pots(space):
    """A flame ends at what hangs over it, a pot above all: its height is brought down to the lowest thing over its middle that stands clear of the wood
    and is as broad as a pot."""
    F = [f for f in space.fires if f['kind'] not in ('candle', 'lantern', 'torch', 'smoke', 'brazier', 'coals') and f['high'] > .2]
    for f in F:
        at = np.array(f['at'], float); r = .1; over = [9.]*5
        for key, S, M in space.parts:
            for s in S:
                if 'charred' in key or re.search(r'wood|char|\\effects\\', s['sheet']): continue       # the wood of the fire itself
                P = move(M, s['P']); lo, hi = P.min(0), P.max(0)
                if (lo[:2] > at[:2]+r).any() or (hi[:2] < at[:2]-r).any() or lo[2] > at[2]+f['high'] or hi[2] < at[2]+.15: continue
                T = P[s['I']]; a, e, g = T[:, 0], T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; d = e[:, 0]*g[:, 1]-e[:, 1]*g[:, 0]; ok = np.abs(d) > 1e-9; a, e, g, d = a[ok], e[ok], g[ok], d[ok]
                for n, (x, y) in enumerate(((0, 0), (r, 0), (-r, 0), (0, r), (0, -r))):
                    q = at[:2]+(x, y)-a[:, :2]; u = (q[:, 0]*g[:, 1]-q[:, 1]*g[:, 0])/d; v = (e[:, 0]*q[:, 1]-e[:, 1]*q[:, 0])/d; z = (a[:, 2]+u*e[:, 2]+v*g[:, 2])[(u >= 0) & (v >= 0) & (u+v <= 1)]-at[2]; z = z[z > .15]
                    if len(z): over[n] = min(over[n], float(z.min()))
        if max(over) >= f['high']: continue
        f['high'] = round(max(.15, min(over)), 3)
        for n, (key, S, M) in enumerate(space.parts):                                   # and the wood lies lower, under the pot
            if not any('\\effects\\' in s['sheet'] for s in S) or np.hypot(*(M[:2, 3]-at[:2])) > .3: continue
            top = max(float(move(M, s['P'])[:, 2].max()) for s in S)-at[2]
            if top > min(over)-.02: space.parts[n] = (key, S, np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, (min(over)-.02)/top, at[2]*(1-(min(over)-.02)/top)], [0, 0, 0, 1.]])@M)


def mirrored(M): return np.linalg.det(M[:3, :3]) < 0


def pack(space, mats):
    """The space's bytes and its rows. mats: {what a shape is drawn with: its number}, shared by the whole scene."""
    buf = io.BytesIO(); rows = []; tris = 0
    def put(a): o = buf.tell(); a = np.ascontiguousarray(a); buf.write(a.tobytes()); buf.write(b'\0'*(-buf.tell() % 4)); return o
    def mat(s): k = (s['sheet'], s['cut'] is not None, bool(s['two'] or s['cut'] is not None), bool(s['glow'] and s.get('glowing')), round(s['gloss']), round(s['spec'], 2), bool(s.get('clear'))); return mats.setdefault(k, len(mats))
    def mesh(m, P, UV, N, C, I, inst=None):
        nonlocal tris
        lo, hi = P.min(0), P.max(0); c = (lo+hi)/2; s = float(max((hi-lo).max()/2, 1e-3)); n = len(P)
        V = np.zeros(n, [('p', '<i2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('u', '<f4', 2)]); V['p'][:, :3] = np.rint((P-c)/s*32767); V['n'][:, :3] = np.rint(np.clip(N, -1, 1)*127); V['c'][:, :3] = np.rint(np.clip(C, 0, 1)*255); V['c'][:, 3] = 255; V['u'] = UV
        big = n > 65535; r = dict(m=m, c=[round(float(v), 4) for v in c], s=round(s, 6), v=put(V), nv=n, i=put(I.astype('<u4' if big else '<u2')), ni=int(I.size), w=int(big)); tris += len(I)*(len(inst) if inst is not None else 1)
        if inst is not None: r['x'] = put(np.asarray(inst)[:, :3].astype('<f4')); r['nx'] = len(inst)
        rows.append(r)
    by = {}
    for key, S, M in space.parts: by.setdefault(key, (S, []))[1].append(M)
    loose = {}
    for key, (S, Ms) in by.items():
        n = sum(len(s['I']) for s in S)
        if len(Ms) >= 4 and (n*len(Ms) > 9000 or key.startswith('plant:')) and not any(mirrored(M) for M in Ms):
            for s in S: mesh(mat(s), s['P'], s['UV'], s['N'], s['C'], s['I'], Ms)
            continue
        for M in Ms:
            R = np.linalg.inv(M[:3, :3]).T
            for s in S:
                P = move(M, s['P']); N = s['N']@R.T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); I = s['I'][:, ::-1] if mirrored(M) else s['I']; c = np.floor((P.min(0)+P.max(0))[:2]/2/CHUNK).astype(int)
                loose.setdefault((mat(s), *c), []).append((P, s['UV'], N, s['C'], I))
    for (m, *_), L in loose.items():
        o = np.cumsum([0]+[len(q[0]) for q in L]); mesh(m, *(np.concatenate([q[j] for q in L]) for j in range(4)), np.concatenate([q[4]+a for q, a in zip(L, o)]))
    under_pots(space); out = dict(name=space.name, meshes=rows, triangles=tris, lights=space.lights, fires=space.fires, **space.extra)
    if space.walls:
        W = np.concatenate(space.walls); a = np.linalg.norm(np.cross(W[:, 1]-W[:, 0], W[:, 2]-W[:, 0]), axis=1); W = W[a > 1e-5]; P, I = np.unique(np.round(W.reshape(-1, 3), 3), axis=0, return_inverse=True); out['solid'] = dict(v=put(P.astype('<f4')), nv=len(P), i=put(I.ravel().astype('<u4')), ni=int(I.size))
    if out.get('land') and out['land'].get('foot'): out['land']['foot']['at'] = put(out['land']['foot']['at'])
    for k in ('volume', 'land'):
        if k in out and out[k]:
            for q, a in list(out[k].items()):
                if isinstance(a, np.ndarray): out[k][q] = put(a)
    return gzip.compress(buf.getvalue(), 6, mtime=0), out


# ---- light ------------------------------------------------------------------------------------------------------------------------
def falls(d, reach): return np.clip(1-(d/reach)**4, 0, 1)**2/np.maximum(d*d, .09)


def ball(n): k = np.arange(n)+.5; z = 1-2*k/n; r = np.sqrt(1-z*z); a = k*2.399963; return np.stack([r*np.cos(a), r*np.sin(a), z], 1).astype('f4')


def volume(space, lo, hi, step, sky, most=52000, rays=40):
    """What light reaches each point of a lattice by way of the walls: red, green, blue of the fires, and the day in the last. For the
    outside the last is how much of the sky is open there. Light straight from a lamp is the page's own work, with its shadow."""
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    T, C = space.triangles(); lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    while np.prod(np.ceil((hi-lo)/step)+1) > most: step *= 1.08
    n = (np.ceil((hi-lo)/step)+1).astype(int); X, Y, Zs = (lo[i]+np.arange(n[i])*step for i in range(3)); G = np.stack(np.meshgrid(Zs, Y, X, indexing='ij')[::-1], -1).reshape(-1, 3).astype('f4')
    if not len(T): return None
    S = EmbreeScene(); TriangleMesh(S, T); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); E = np.zeros((len(G), 4)); D = ball(rays); L = [q for q in space.lights]; opened = np.zeros(len(G)); shut = np.zeros(len(G))
    for d in D:
        w = np.broadcast_to(d, G.shape).astype('f4').copy(); q = S.run(G, w, output=1, dists=np.full(len(G), 60., 'f4')); f = q['primID']; hit = f >= 0; t = q['tfar']
        shut += hit & (np.einsum('ij,j->i', N[f], d) > 0) & (t < .4)                                  # a point inside a wall sees backs close by
        if sky: opened += np.where(hit, 0., 1.)*(d[2] > 0)*2; opened += np.where(hit & (d[2] <= 0), .0, 0.)
        k = np.flatnonzero(hit)
        if not len(k) or not L: continue
        P = G[k]+d*t[k, None]; m = N[f[k]]; m = np.where((m@d)[:, None] > 0, -m, m); P = (P+m*.02).astype('f4'); alb = np.clip(C[f[k]], .05, 1)*.42
        for l in L:
            v = np.asarray(l['at'], 'f4')-P; r = np.linalg.norm(v, axis=1); u = v/np.maximum(r, 1e-4)[:, None]; cos = np.einsum('ij,ij->i', u, m); on = np.flatnonzero((cos > 0) & (r < l['reach']))
            if not len(on): continue
            seen = S.run(P[on], u[on].astype('f4'), query='DISTANCE', dists=np.maximum(r[on]-.30, .01).astype('f4')) >= np.maximum(r[on]-.301, .009); on = on[seen]
            e = (cos[on]*falls(r[on], l['reach'])*l['strength'])[:, None]*alb[on]
            if l['kind'] == 'day': E[k[on], 3] += e.mean(1)
            else: E[k[on], :3] += e*np.asarray(l['colour'])
    E /= rays; E[:, :3] *= .85; E[:, 3] *= 1.15                                                            # the bounces after the first
    if sky: E[:, 3] = opened/rays
    bad = (shut/rays > .30).reshape(n[::-1]); E = E.reshape(*n[::-1], 4)
    for _ in range(3):                                                                                       # points inside a wall take what their neighbours have
        if not bad.any(): break
        w = (~bad).astype(float); a = sum(np.roll(E*w[..., None], s, x) for s in (-1, 1) for x in range(3)); c = sum(np.roll(w, s, x) for s in (-1, 1) for x in range(3)); ok = bad & (c > 0); E[ok] = a[ok]/c[ok][:, None]; bad = bad & ~ok
    top = float(max(np.quantile(E[..., :3], .999), .05)); day = 1. if sky else float(max(np.quantile(E[..., 3], .999), .02)); q = E/[top, top, top, day]
    return dict(lo=lo.round(3).tolist(), step=round(step, 4), n=n.tolist(), top=[round(top, 4), round(day, 4)], at=np.rint(np.sqrt(np.clip(q, 0, 1))*255).astype('u1'))


def lamps(rows, metres, outside, fires):
    """The lights of a space from its fires and its `lights`."""
    out = []
    for q in fire.lights([f for f in fires if f.get('kind') in fire.KINDS], 1., outside):
        k = q['kind']; f = next(f for f in fires if f['id'] == q['fire']); s = STRENGTH.get(k, 8.)*(min(1.6, max(.45, fire.size(f))) if f.get('width') else 1.); c = np.array(q['colour'])**.75; out.append(dict(at=metres(q['at']), colour=(c/c.max()).round(3).tolist(), reach=round(q['radius']*1.9, 2), strength=round(s*(1.7 if outside and k in ('lantern', 'hearth', 'torch') else 1.), 2), flicker=FLICKER.get(k, .1), kind='fire', shadow=q['shadow']))
    for r in rows:
        p = r.get('at') or r.get('pos') or r.get('position')
        if not p: continue
        day = bool(re.search('day|sun|sky|window|moon', str(r.get('kind', ''))+str(r.get('fixture', '')), re.I)); reach = float(r.get('radius') or r.get('reach') or 4.); c = np.array(r.get('colour') or r.get('color') or (1, .9, .7), float); s = r.get('strength'); s = float(s)*reach*1.5 if s is not None else min(16., float(r['watts'])*.3) if r.get('watts') else reach*1.5
        out.append(dict(at=metres(p[:3]), colour=(c/max(c.max(), 1e-3)).round(3).tolist(), reach=round(reach*1.6, 2), strength=round(max(.5, min(s, 40.)), 2), flicker=0., kind='day' if day else 'glow', shadow=bool(r.get('shadow'))))
    return out


def flames(fires, metres):
    out = []
    for f in fires:
        if f.get('kind') not in fire.KINDS or f['kind'] in ('shut',): continue
        k = f['kind']; h = fire.high(f) if k not in ('lantern', 'smoke') and (f.get('width') or 'bed' not in fire.flame(f)) else 0.; out.append(dict(kind=k, at=metres(f['at']), width=round(float(f.get('width') or .06), 2), high=round(h, 3), out=f.get('out')))
    return out


# ---- the land -------------------------------------------------------------------------------------------------------------------
def land(city, centre, radius, scene):
    """The ground round the scene on a lattice of its own: heights, how green it is, and the water's level."""
    from scipy.interpolate import RegularGridInterpolator
    from scipy.ndimage import gaussian_filter, uniform_filter
    d = city.draft; f = next((p for p in (d/'land.npz', d/'LAND.npz') if p.is_file()), None); H = load(d/'heights.json', {})
    if H: x = H['x0']+np.arange(len(H['z'][0]))*H['step']; y = H['y0']+np.arange(len(H['z']))*H['step']; z = np.array(H['z'], float)
    elif f:
        q = np.load(f); key = next((k for k in ('z', 'height', 'heights') if k in q.files), None)
        if key is None: city.wrong.append(f'{f.name} has no `z` or `height`: no land is drawn'); return None
        x, y, z = q['x'].astype(float), q['y'].astype(float), q[key].astype(float); world = np.abs(x).max() > 5000
        if world: x, y, z = (x-city.anchor[0])/U, (y-city.anchor[1])/U, (z-city.anchor[2])/U
        z = z if z.shape == (len(y), len(x)) else z.T
    else: city.wrong.append('no draft/land.npz: the scene has no ground'); return None
    R = min(radius*2.6+40, 260.); step = max(.8, R*2/230); n = int(2*R/step)+1; X, Y = centre[0]-R+np.arange(n)*step, centre[1]-R+np.arange(n)*step
    P = np.stack(np.meshgrid(np.clip(Y, y[0], y[-1]), np.clip(X, x[0], x[-1]), indexing='ij'), -1); Z = RegularGridInterpolator((y, x), z)(P)
    off = np.maximum(np.maximum(y[0]-Y, Y-y[-1]), 0)[:, None]+np.maximum(np.maximum(x[0]-X, X-x[-1]), 0)[None]; rng = np.random.default_rng(3); bumps = gaussian_filter(rng.normal(size=Z.shape), 9)*30; Z = Z+np.minimum(off/40, 1)*bumps*1.2
    g = np.hypot(*np.gradient(Z, step)); green = np.clip(1.25-g*1.3, 0, 1)
    return dict(x=X, y=Y, z=Z, green=green, step=step, given=off == 0)


def outlines(city, scene, L, centre, R):
    """Every sheet of water in reach: ponds by their outlines, and the marsh's own level."""
    out = []; W = load(city.draft/'water.json'); W = W if isinstance(W, list) else W.get('waters') or W.get('rows') or []
    for w in W:
        o = w.get('outline'); 
        if not o or w.get('type') == 'sap' or w.get('kind') in ('puddle', 'basin'): continue
        P = city.metres([[*p[:2], w.get('level', w['at'][2] if w.get('at') else 0.)] for p in o]); 
        if np.linalg.norm(P[:, :2]-centre, axis=1).min() < R: out.append(dict(outline=P[:, :2], z=float(P[0, 2]), kind=str(w.get('kind') or 'pool'), what=str(w.get('what', ''))[:200], colour=w.get('tint') or (None if isinstance(w.get('colour'), str) else w.get('colour'))))
    level = scene.get('water', None)
    if level is None and not W and L is not None and (L['z'] < -.25).mean() > .02: level = 0.
    if level is not None: q = R*1.02; c = centre; out.append(dict(outline=np.array([(c[0]-q, c[1]-q), (c[0]+q, c[1]-q), (c[0]+q, c[1]+q), (c[0]-q, c[1]+q)]), z=float(level), kind='marsh', what='', colour=None))
    return out


def ground(space, L, waters, centre, radius, roads, sow):
    """The land's own arrays, wetter by the water, worn bare by the doors and under what is built; and the grass that grows on it."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    X, Y, Z, st = L['x'], L['y'], L['z'], L['step']; n = len(X); built = np.zeros((n, n), bool); T, _ = space.triangles()
    own = np.concatenate([move(M, s['P'])[s['I']] for k, S, M in space.parts for s in S if not k.startswith(('plant:', 'far:'))] or [np.zeros((0, 3, 3))]); c = np.concatenate([own.mean(1), own.reshape(-1, 3), (own+np.roll(own, 1, 1)).reshape(-1, 3)/2]) if len(own) else np.zeros((0, 3))
    i = np.rint((c[:, :2]-[X[0], Y[0]])/st).astype(int); ok = ((i >= 0) & (i < n)).all(1); i, c = i[ok], c[ok]; low = np.abs(c[:, 2]-Z[i[:, 1], i[:, 0]]) < .55; built[i[low, 1], i[low, 0]] = True
    far = distance_transform_edt(~built)*st if built.any() else np.full((n, n), 99.); level = np.full((n, n), -99.); bare = np.zeros((n, n), bool)
    from shapely import contains_xy, Polygon
    for w in waters: gx, gy = np.meshgrid(X, Y); near = contains_xy(Polygon(w['outline']).buffer(6 if w['kind'] != 'marsh' else 0), gx, gy); level[near] = np.maximum(level[near], w['z']); bare = bare | near if re.search('salt|brine|pan', w['what']+w['kind']) else bare
    for p in roads: far = np.minimum(far, np.hypot(X[None]-p[0], Y[:, None]-p[1])*.7)
    rng = np.random.default_rng(5); mott = gaussian_filter(rng.normal(size=(n, n)), 3); mott /= mott.std(); green = L['green']*np.clip((far-.7-.35*mott)/1.7, 0, 1)*np.clip((Z-level-.12+.10*mott)/.5, 0, 1); wet = np.clip(1-(Z-level-.05)/.55, 0, 1)
    L['green'], L['wet'], L['level'] = green, wet, np.where(bare, -99., level)          # no reed grows by a salt pan
    sow(); return dict(x0=round(float(X[0]), 3), y0=round(float(Y[0]), 3), step=round(float(st), 5), n=n, z=Z.astype('<f4'), paint=np.stack([np.rint(green*255), np.rint(wet*255)], -1).astype('u1'), foot=foot(space, L, radius))


def foot(space, L, radius, n=1024):
    """Where things stand on the ground: a picture of the shade at their feet, a hand's breadth fine, about the scene's middle."""
    from scipy.ndimage import gaussian_filter, map_coordinates
    half = min(radius*1.1, 70.); A = np.zeros((n, n), 'f4'); G = np.zeros((n, n), 'f4'); rng = np.random.default_rng(1)
    for key, S, M in space.parts:
        if key.startswith('far:'): continue
        if key.startswith('plant:grass'):
            q = ((M[:2, 3]+half)/(2*half)*n).astype(int)
            if ((q >= 0) & (q < n)).all(): G[q[1], q[0]] += 1.
            continue
        for s in S:
            T = move(M, s['P'])[s['I']]; T = T[(np.abs(T[:, 0, :2]) < half+3).all(1)]
            if not len(T): continue
            g = map_coordinates(L['z'], [(T[:, :, 1].mean(1)-L['y'][0])/L['step'], (T[:, :, 0].mean(1)-L['x'][0])/L['step']], order=1, mode='nearest'); z0, z1 = T[..., 2].min(1)-g, T[..., 2].max(1)-g; nz = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); nz = np.abs(nz[:, 2])/np.maximum(np.linalg.norm(nz, axis=1), 1e-9); T = T[(z0 < .22) & (z1 > .10) & ((nz < .8) | (z0 > .06))]       # what rises from the ground, and what lies just over it; not a floor laid in it
            if not len(T): continue
            a = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; k = np.minimum(np.ceil(a*90).astype(int)+1, 4000); i = np.repeat(np.arange(len(T)), k); u, v = rng.random(len(i)), rng.random(len(i)); f = u+v > 1; u[f], v[f] = 1-u[f], 1-v[f]; P = T[i, 0]+(T[i, 1]-T[i, 0])*u[:, None]+(T[i, 2]-T[i, 0])*v[:, None]; q = ((P[:, :2]+half)/(2*half)*n).astype(int); ok = ((q >= 0) & (q < n)).all(1); A[q[ok, 1], q[ok, 0]] = .45 if key.startswith('plant:') else 1.
    px = n/(2*half); B = np.clip(gaussian_filter(A, .07*px)*.8+gaussian_filter(A, .24*px)*.7, 0, 1); C = np.clip(gaussian_filter(G, .20*px)*(px*px*.30), 0, 1); return dict(half=half, n=n, at=np.rint(np.stack([B, C], -1)*255).astype('u1'))


def scatter(shop, space, L, centre, radius, seed=11):
    """Grass and reeds: tufts where the ground is green, reeds along the water's edge. Thick near the scene, thin beyond."""
    rng = np.random.default_rng(seed); R = min(radius*1.25, 75.); n = int(min(60000, math.pi*R*R*6)); a = rng.random(n)*math.tau; r = R*np.sqrt(rng.random(n)); x, y = centre[0]+r*np.cos(a), centre[1]+r*np.sin(a); i = ((x-L['x'][0])/L['step']); j = ((y-L['y'][0])/L['step']); i0, j0 = np.clip(i.astype(int), 0, len(L['x'])-2), np.clip(j.astype(int), 0, len(L['y'])-2); u, v = i-i0, j-j0
    at = lambda A: A[j0, i0]*(1-u)*(1-v)+A[j0, i0+1]*u*(1-v)+A[j0+1, i0]*(1-u)*v+A[j0+1, i0+1]*u*v
    z, g, w = at(L['z']), at(L['green']), at(L['z'])-at(L['level']); q = rng.random(n); grass = q < g*.95*np.clip(1.25*(1-(r/R)**2), 0, 1); reeds = ~grass & (w > -.60) & (w < .16) & (q < .06) & (at(L['level']) > -50)
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    own = [move(M, s['P'])[s['I']] for key, G, M in space.parts if not key.startswith(('plant:', 'far:')) for s in G]
    if own:                                                                       # nothing grows up through a deck, a boat or a floor
        E = EmbreeScene(); TriangleMesh(E, np.concatenate(own).astype('f4')); clear = E.run(np.stack([x, y, z-.3], 1).astype('f4'), np.tile(np.array([0, 0, 1], 'f4'), (n, 1)), query='DISTANCE', dists=np.full(n, 5., 'f4')) >= 4.99; grass &= clear; reeds &= clear
    low = grass & (g > .75) & (rng.random(n) < .012); grass &= ~low
    for e in np.flatnonzero(low)[:160]: key, M = shop.plant(dict(kind=('fern', 'leafy', 'shrub')[int(e) % 3], tall=float(rng.uniform(.28, .62)), id=str(int(e) % 4))); space.add(key, shop.made[key], turn(rng.random()*math.tau, (x[e], y[e], z[e]))@M)
    for k, on, lo, hi in (('grass', grass, .09, .42), ('reed', reeds, 1.0, 1.9)):
        for e in np.flatnonzero(on)[:26000 if k == 'grass' else 700]: key, M = shop.plant(dict(kind=k, tall=float(lo+(hi-lo)*rng.random()**2.2), id=str(int(e) % 4))); space.add(key, shop.made[key], turn(rng.random()*math.tau, (x[e], y[e], z[e]))@M)


# ---- the scene -----------------------------------------------------------------------------------------------------------------
def wicks(shop, space, n0):
    """A candle laid as a loose thing burns, with no light of its own beyond its glow."""
    for key, S, M in space.parts[n0:]:
        if key.startswith('held:') and shop.library.candle(key): lo, hi = props.box(S); space.fires.append(dict(kind='candle', at=(M@[*(lo+hi)[:2]/2, hi[2]-.012, 1])[:3].round(3).tolist(), width=.06, high=.16, out=None))
        if key.startswith('prop:candle:'): space.fires.append(dict(kind='candle', at=(M@[0, 0, .112, 1])[:3].round(3).tolist(), width=.06, high=round(.16*float(np.linalg.norm(M[:3, 2])), 3), out=None))


def furnish(city, shop, space, folder, record, M0, metres):
    """Held furniture as our props, and the loose things on it."""
    n0 = len(space.parts); F = load(folder/'furnish.json', {}); things = F.get('things', []); own = {k.lower() for k in ([r.get('mesh') or r.get('key') for r in record.get('refs') or []]+[r['key'] for r in city.refs]) if k}
    stood = {}
    for n, r in enumerate(things):
        if r.get('role') == 'goods' or not r.get('pose') or not r.get('piece'): continue
        *p, a = r['pose']; M = M0@turn(a, p); stood[r['id']] = (r, M); form = str(r.get('form', '')); head, _, key = form.partition(':')
        if not re.search(r'\.es[pml]$', head, re.I) and head != 'ware' and key:                           # the kit's own: its model is placed already, or lies in the export
            if any(k == key.lower() or k.endswith(key.lower()) for k in own): continue
            f = next((k for k in city.files if k.endswith(key.lower())), None)
            if f: space.add(f, city.shapes(f), M, city.solid(f)); continue
        k, f = shop.piece(r['piece'], n)
        if k is None: city.wrong.append(f"{folder.name}: {r['id']}: `{r['piece']}` is no word of the table, and is left out"); continue
        lo, hi = props.box(shop.made[k]); solid = None; e = np.abs(f[:3, :3]@(hi-lo))
        if e[2] > .25 and min(e[:2]) > .10 and p[2] < 90 and shop.table[r['piece']].get('kind') not in ('hung', 'over', 'rug', 'small'): solid = cube(lo, hi); 
        space.add(k, shop.made[k], M@f, None); 
        if solid is not None: space.walls.append(move(M@f, solid.reshape(-1, 3)).reshape(-1, 3, 3))
    top = {r['id']: r for r in record.get('reserves') or []}; n = goods.lay(shop, space, things, stood, top, M0, city.wrong, folder.name)
    for h in record.get('held') or []:
        p = h.get('at') or h.get('position'); 
        if p: n += goods.one(shop, space, h.get('want') or h.get('thing') or h.get('id'), h.get('item') or h.get('form'), M0@turn(float(h.get('turn') or 0.), p[:3]))
    wicks(shop, space, n0); return n


def logs(shop, space, fires, metres):
    """The wood on a hearth: the game's own flame brings its logs, so here ours lie under it."""
    for n, f in enumerate(fires):
        if f.get('kind') == 'hearth' and not f.get('own_logs') and shop.library and (k := shop.library.key('piece', 'hearth logs')): s = float(f.get('width') or 1.37)/1.37; shop.made.setdefault(k, shop.library.shapes(k)); space.add(k, shop.made[k], turn(f.get('yaw') or 0., metres(f['at']))@np.diag((s, s, s, 1.))); continue          # the bed of the flame's own model is 1.37 m wide
        if f.get('kind') == 'hearth' and not f.get('own_logs'): k = shop.draw('charred', n); w = float(f.get('width') or 1.)*.72; space.add(k, shop.made[k], turn(n*1.3, metres(f['at']))@shop.fit(k, (w, w*.7, w*.26)))


def cube(lo, hi): from scipy.spatial import ConvexHull; P = np.array([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); return P[ConvexHull(P).simplices]


def moved(S):
    """A row whose metres begin at `at`, said in the city's metres."""
    a = S.get('at')
    if not a: return S
    go = lambda p: [p[0]+a[0], p[1]+a[1], *p[2:]]; return dict(S, centre=go(S['centre']), start=go(S['start']), views=[v if v.get('room') else dict(v, eye=go(v['eye']), look=go(v['look'])) for v in S['views']])


def scene(city, S, out, shop=None):
    """Packs one row of scenes.json. Returns its scene.json."""
    S = moved(S)
    out = Path(out)/S['id']; out.mkdir(parents=True, exist_ok=True); [p.unlink() for p in out.glob('*.bin')]; d = city.draft; centre = np.array(S['centre'][:2], float); radius = float(S['radius']); O = np.array([*centre, 0.]); make = S.get('props') or guess(city, S); shop = props.Shop(make); shop.mine = city.mine(); mats = {}
    local = lambda p: (np.asarray(p, float)-O).round(3).tolist(); world = lambda p: (city.metres(p)-O).round(3).tolist()
    W = Space('world'); reach = {}; seen = 0
    for r in city.refs:
        p = city.metres(r['pos']); key = r['key']; b = city.bases.get(key, {}).get('obnd'); s = float(r.get('scale') or 1.); half = np.linalg.norm(np.array(b[3:5])-b[:2])/2/U*s if b else 3.; mid = (turn(-float(r.get('turn') or 0.))[:3, :3]@(np.array([*(np.array(b[:2])+b[3:5])/2, 0.])/U*s))[:2] if b else 0.; away = np.linalg.norm(p[:2]+mid-centre)
        if away-min(half, 14.) > radius*2.4: continue
        far = away-min(half, 14.) > radius; M = turn(-float(r.get('turn') or 0.), p-O, s); G = city.shapes(key, far); W.add(('far:' if far else '')+key, G, M, None if far else city.solid(key)); seen += not far
    if not seen: city.wrong.append(f"{S['id']}: nothing placed stands within {radius:g} m of {S['centre']}: is `centre` in the city's metres from its anchor {city.anchor[:2].tolist()}?")
    near = lambda p, m=1.: np.linalg.norm(np.asarray(p)[:2]) < radius*m
    fires = [f for f in load(d/'fires.json') if near(world(f['at']), 1.1)]; W.fires = flames(fires, world); m = lambda p: world(np.asarray(p)*U if np.abs(p[0]) < 1e4 and np.abs(city.anchor[0]) > 1e4 else p); FL = [{**f, 'at': list(city.metres(f['at'])), **({'light_at': list(city.metres(f['light_at']))} if f.get('light_at') else {})} for f in fires]
    logs(shop, W, fires, world); extra = load(d/'lights.json'); extra = extra if isinstance(extra, list) else extra.get('lights', []); W.lights = lamps([], local, True, FL)+[q for q in lamps(extra, world, True, []) if near(q['at'], 1.1)]
    plants = load(d/'plants.json')
    for q in plants:
        if near(world(q['at']), 1.8): k, M = shop.plant(q); T = turn(float(q.get('turn') or 0.), world(q['at'])); W.add(k, shop.made[k], T@M); trunk(W, q, T)
    for q in load(d/'reservations.json'):
        if q.get('role') == 'hist' and q.get('at') and near(world(q['at']), 1.8): h = q.get('height') or q.get('tall') or (q.get('size') or [0, 0, 22])[-1]; h = h/U if h > 200 else h; k, M = shop.plant(dict(kind='hist', tall=h)); W.add(k, shop.made[k], turn(0., world(q['at']))@M); trunk(W, dict(kind='hist', tall=h), turn(0., world(q['at'])))
    things = 0
    for f in sorted((d/'outdoors').glob('*/room.json')):
        rec = load(f, {}); w = rec.get('world') or rec.get('origin')
        if w is None: q = next((q for q in load(d/'spaces.json', {}).get('spaces', []) if q['id'] == f.parent.name), None); o = q and q.get('outline'); w = [*np.mean(o, 0)[:2], q.get('ground', 0.)] if o else None
        if w is None: city.wrong.append(f'outdoors/{f.parent.name}/room.json has no `world`: its furniture has no place'); continue
        p = np.array(world(w)) if rec.get('world') or w is not rec.get('origin') else np.array(local(w))         # world: the game's units; origin: metres
        if near(p, 1.15): things += furnish(city, shop, W, f.parent, rec, turn(float(rec.get('turn') or 0.), p), world)
    for h in load(d/'held.json'):
        p = h.get('pos') or h.get('at')
        if p and near(world(p)): things += goods.one(shop, W, h.get('want') or h.get('id'), h.get('item'), turn(-float((h.get('rot') or [0, 0, 0])[2]), world(p)))
    L = land(city, centre, radius, S); waters = outlines(city, S, L, centre, 240.); doors = []
    if L is not None: L['x'] = L['x']-O[0]; L['y'] = L['y']-O[1]
    for w in waters: w['outline'] = w['outline']-O[:2]
    rooms, taken = [], {}
    for name in S.get('rooms') or []:
        q, n = room(city, shop, name, S); things += n
        if q is not None: rooms.append(q); taken[name] = q
    join(city, W, taken, world, near, S)
    if L is not None: roads = [q['arrive'][:2] for q in W.extra['doors']]; W.extra['land'] = ground(W, L, waters, (0, 0), radius, roads, lambda: scatter(shop, W, L, (0., 0.), radius))
    W.extra['water'] = [water(w) for w in waters]; M = load(d/'moving_water.json', {}).get('rows') or []; M = [dict(r, at=world(r['at']), turn=-r['turn'], **({'level': world([*r['at'][:2], r['level']])[2]} if r.get('level') is not None else {})) for r in M if near(world(r['at']), 1.3)]
    slow = [dict(q, **({'enters': world([*q['enters'][:2], q['level']])[:2]} if q.get('enters') else {}), outline=[world([*p[:2], q['level']])[:2] for p in q['outline']], level=world([*q['outline'][0][:2], q['level']])[2]) for q in (load(d/'water.json') if isinstance(load(d/'water.json'), list) else load(d/'water.json').get('rows') or []) if (q.get('type') == 'sap' or q.get('kind') in ('puddle', 'basin')) and near(world([*q['outline'][0][:2], 0]), 1.3)]
    if M or slow: W.extra['moving'] = falling.drawn(M, slow)
    z = [move(M, s['P'])[:, 2] for k, G, M in W.parts if not k.startswith(('far:', 'plant:')) for s in G]; z0, z1 = (min(a.min() for a in z), max(a.max() for a in z)) if z else (0., 10.)
    with ThreadPoolExecutor(4) as ex:
        light = lambda q: q.extra.__setitem__('volume', volume(q, q.extra['lo'], q.extra['hi'], .34, False)) if q.parts else None; jobs = [ex.submit(light, q) for q in rooms]
        G = Space('w'); G.parts, G.lights = list(W.parts), W.lights
        if L is not None: G.parts.append(('land', [lattice(L)], np.eye(4)))
        W.extra['volume'] = volume(G, (-radius, -radius, max(z0, -4.)-.2), (radius, radius, min(z1, max(z0, -4.)+24.)), 1.1, True, 70000, 48); [j.result() for j in jobs]
    blocks = [pack(q, mats) for q in (W, *rooms)]; (out/'world.bin').write_bytes(blocks[0][0]); head = dict(blocks[0][1], file='world.bin', at=0, bytes=len(blocks[0][0])); R = []; n, buf = 0, b''; names = []
    for b, r in blocks[1:]:
        if len(buf)+len(b) > MOST: (out/f'rooms{n or ""}.bin').write_bytes(buf); n += 1; buf = b''
        r.update(file=f'rooms{n or ""}.bin', at=len(buf), bytes=len(b)); buf += b; R.append(r)
    if buf: (out/f'rooms{n or ""}.bin').write_bytes(buf)
    used = sum(p.stat().st_size for p in out.glob('*.bin')); files = len(list(out.glob('*.bin')))+1; pics = sheets(city, mats, out, 29_000_000-used, 5-files, make, shop.library)
    views = [dict(name=v.get('name') or f'view {i+1}', room=v.get('room'), eye=(v['eye'] if v.get('room') else local(v['eye'])), look=(v['look'] if v.get('room') else local(v['look'])), lens=v.get('lens', 28), hour=v.get('hour')) for i, v in enumerate(S.get('views') or [])]
    for v in views:
        if v['room'] and v['room'] not in taken: city.wrong.append(f"{S['id']}: the view `{v['name']}` is in {v['room']}, which is not in `rooms`")
    views = [v for v in views if not v['room'] or v['room'] in taken]
    st = S.get('start') or [0, 0, 0, 0]; J = dict(id=S['id'], city=city.name, title=S.get('title', S['id']), line=S.get('line', ''), hour=S.get('hour', 'day'), radius=radius, start=[*local([*st[:2], st[2] if len(st) > 3 else 0.]), st[-1]], origin=O.tolist(), materials=[dict(sheet=k[0], cut=k[1], two=k[2], glow=k[3], gloss=k[4], spec=k[5], **({'clear': True} if k[6] else {})) for k in mats], held=dict(real=shop.real, plain=shop.plain) if shop.library else None, sheets=pics, world=head, rooms={r['name']: r for r in R}, views=views)
    (out/'scene.json').write_text(json.dumps(J, separators=(',', ':'))); size = sum(p.stat().st_size for p in out.iterdir())
    say(f"{S['id']}: {len(list(out.iterdir()))} files, {size/1e6:.1f} MB; outside {head['triangles']:,} triangles in {len(head['meshes'])} draws, {len(W.lights)} lights; rooms {', '.join(f'{r['name']} {r['triangles']:,}/{len(r['meshes'])}' for r in R) or 'none'}; {things} loose things, {len(W.extra['doors'])} doors outside")
    if size > 30e6 and not shop.library: city.wrong.append(f"{S['id']}: {size/1e6:.0f} MB, over the 30 a scene may hold")
    if shop.library: say(f"{S['id']}: {sum(shop.real.values())} held things as their own models, {sum(shop.plain.values())} as plain blocks" + ''.join(f'\n      a plain block: {k} x{v}: {shop.library.missing.get(k) or "not in the library"}' for k, v in sorted(shop.plain.items())))
    for k, v in sorted(shop.unknown.items()): say(f'no prop of its own: {k}: drawn as {v}')
    return J


def guess(city, S):
    w = json.dumps([S.get('peoples'), city.name]).lower(); return 'dun' if re.search(r'dunmer|velothi|\bthorn\b|dres', w) else 'imp' if re.search('imperial|fort|ayleid|cyrod|gideon', w) else 'poo' if re.search('wreck|bandit|squat|pirate|cold', w) else 'arg'


def trunk(W, q, T):
    r = dict(tree=.026, slim=.02, tallpalm=.02, banana=.03, hist=.06).get(q['kind'])
    if r: h = float(q.get('tall') or 5.); r *= h; W.walls.append(move(T, cube((-r, -r, -.5), (r, r, min(h*.5, 6.))).reshape(-1, 3)).reshape(-1, 3, 3))


def lattice(L):
    z = L['z'][::2, ::2]; h, w = z.shape; x, y = np.meshgrid(L['x'][::2], L['y'][::2]); i = np.arange(h*w).reshape(h, w); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); P = np.stack([x, y, z], -1).reshape(-1, 3); return dict(P=P, I=q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3), C=np.tile([.42, .40, .28], (len(P), 1)), cut=None, glow=0.)


def water(w):
    import mapbox_earcut as earcut
    P = np.asarray(w['outline'], float); P = P[:-1] if np.allclose(P[0], P[-1]) else P; c = w['colour'] or ([.10, .13, .09] if w['kind'] == 'marsh' else [.42, .56, .44] if re.search('green|brine|salt', w['what']) and not re.search('no colour', w['what']) else [.30, .40, .36] if 'no colour' in w['what'] else [.12, .16, .12])
    return dict(z=round(w['z'], 3), kind=w['kind'], colour=c, v=P.round(2).ravel().tolist(), i=[int(i) for i in earcut.triangulate_float64(P[:, :2], np.array([len(P)], 'u4'))])


def unit(rec):
    """What a room's rows are written in: metres, or the game's units as the outside's are. The room's own bounds say which. In the game's
    units a turn is clockwise too, as in refs.jsonl."""
    b = rec.get('bounds'); P = np.array([r['position'][:3] for r in rec.get('refs') or [] if r.get('position')], float)
    if not b or not len(P): return 1.
    return U if np.abs(P).max() > 2.5*np.abs([b['lo'], b['hi']]).max()+12 else 1.                 # a piece may stand out of the bounds, never several rooms' length away


def room(city, shop, name, S):
    f = city.draft/'rooms'/name; rec = load(f/'room.json', {})
    if not rec: city.wrong.append(f"{S['id']}: rooms/{name}/room.json is not there"); return None, 0
    R = Space(name); shop.standing = {str(r.get('mesh')).lower() for r in rec.get('refs') or []}; each = unit(rec); same = lambda p: np.round(np.asarray(p, float), 3).tolist()
    for r in rec.get('refs') or []:
        if not r.get('mesh'): continue
        R.add(r['mesh'], city.shapes(r['mesh']), turn(float(r.get('yaw') or 0.)*(1 if each == 1 else -1), np.array(r['position'][:3], float)/each, float(r.get('scale') or 1.)), city.solid(r['mesh']))
    R.fires = flames(rec.get('fires') or [], same); R.lights = lamps([q for q in rec.get('lights') or [] if q.get('kind') not in fire.KINDS], same, False, rec.get('fires') or [])
    if not any(q['kind'] == 'day' for q in R.lights):
        for w in (rec.get('windows') or [])[:6]: y = float(w.get('yaw') or 0.); n = np.array([math.sin(y), -math.cos(y)]); m = np.mean([rec['bounds']['lo'][:2], rec['bounds']['hi'][:2]], 0)-w['at'][:2]; n = n if n@m > 0 else -n; R.lights.append(dict(at=same([*(np.array(w['at'][:2])+n*.45), w['at'][2]]), colour=[.80, .90, 1.], reach=6., strength=6., flicker=0., kind='day', shadow=False))
    logs(shop, R, rec.get('fires') or [], same)
    if not R.lights and not rec.get('visitor_light'): city.wrong.append(f"{S['id']}: {name} has no light of any kind (`fires`, `lights`, `windows`): a visitor sees it by a lamp in the hand; where that is meant, `visitor_light` in its room.json")
    for q in rec.get('plants') or []: k, M = shop.plant(q); R.add(k, shop.made[k], turn(float(q.get('turn') or 0.), q['at'])@M)
    n = furnish(city, shop, R, f, rec, np.eye(4), same)
    if not R.parts: city.wrong.append(f'rooms/{name}: no model is placed in it (`refs` of room.json is empty)'); return None, 0
    P = np.concatenate([move(M, s['P']) for _, G, M in R.parts for s in G]); lo, hi = P.min(0), P.max(0); b = rec.get('bounds')
    if b: lo, hi = np.maximum(lo, np.array(b['lo'])-.4), np.minimum(hi, np.array(b['hi'])+.4)
    R.extra.update(lo=lo.round(2).tolist(), hi=hi.round(2).tolist(), title=rec.get('title') or '', turn=rec.get('turn') or 0, ambient=rec.get('ambient'), fog=rec.get('fog'), arrival=rec.get('arrival')); R.rec = rec; R.extra['doors'] = []
    if rec.get('water') is not None: w = float(rec['water']); q = [(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])]; R.extra['water'] = [water(dict(outline=q, z=w, kind='cave', what='', colour=[.08, .12, .12]))]
    pools = [w for w in rec.get('waters') or [] if len(w.get('outline') or []) > 2]
    if pools: R.extra['water'] = [water(dict(outline=[p[:2] for p in w['outline']], z=float(w.get('level', w['outline'][0][-1])), kind='cave', what=str(w.get('what', '')), colour=w.get('colour') or [.10, .16, .15])) for w in pools]
    for q in [q for q in rec.get('still_water') or [] if q.get('type') != 'sap' and 'low' not in q and q.get('kind') not in ('puddle', 'basin')]: R.extra['water'] = (R.extra.get('water') or [])+[water(dict(outline=q['outline'], z=float(q['level']), kind='cave' if q['deep'] > 1.2 else 'pool', what='', colour=q.get('tint') or [.08, .12, .12]))] if q.get('how') != 'cell' or rec.get('water') is None else R.extra['water']
    if rec.get('moving_water') or rec.get('still_water'): R.extra['moving'] = falling.drawn(rec.get('moving_water') or [], rec.get('still_water') or [])
    return R, n


def clear_of(d):
    """One who comes through a door has it behind him: a record that says no turn, or another's sign, is set right by where he comes to stand."""
    v = np.array(d['arrive'][:2])-d['at'][:2]
    if np.linalg.norm(v) > .3 and np.dot((-math.sin(d['face']), math.cos(d['face'])), v/np.linalg.norm(v)) < .2: d['face'] = round(math.atan2(-v[0], v[1]), 4)
    return d


def join(city, W, rooms, world, near, S):
    """Each way in, matched to its inside by slot or by partner, both ways. A door is where it stands, the way through, and where one comes to."""
    out = {}; W.extra['doors'] = []; ids = lambda r: {str(v) for v in (r.get('slot'), r.get('id')) if v}
    for r in city.doors:
        p = r.get('pos') or r.get('position') or r.get('at')
        if p and near(world(p), 1.2) and not r.get('room'): out[len(out)] = r
    lone = []
    for name, R in rooms.items():
        for d in R.rec.get('doors') or []:
            if d.get('kind') == 'swing' or d.get('kind') == 'way in': continue
            pos = d['position']; arr = d.get('arrival') or R.rec.get('arrival'); here = dict(at=np.round(pos[:3], 3).tolist(), arrive=np.round(arr[:3], 3).tolist(), face=round(float(arr[3] if len(arr) > 3 else 0.), 4), wide=(d.get('width') or (d.get('clear') or [1.2])[0]), high=(d.get('height') or (d.get('clear') or [0, 2.2])[1]), slot=d['slot'])
            o = next((r for r in out.values() if ids(r) & {d['slot'], d.get('partner')} or r.get('partner') == d['slot']), None)
            other = o is None and next(((n2, d2) for n2, R2 in rooms.items() if n2 != name for d2 in R2.rec.get('doors') or [] if d2.get('slot') in (d['slot'], d.get('partner')) or d2.get('partner') == d['slot']), None)
            if o is not None:
                p = np.array(world(o.get('pos') or o.get('position') or o['at'])); a = o.get('arrival'); t = -float(o.get('turn') or 0.); title = S.get('names', {}).get(name) or R.extra['title'] or spaced(name)
                if a: a = np.array(world(a[:3])); f = -float(o.get('facing') if o.get('facing') is not None else o.get('turn') or 0.)
                else:                                                          # one steps out the other way from the way one came in
                    into = np.array(arr[:2])-pos[:2]; y = np.array((-math.sin(float(pos[3]) if len(pos) > 3 else 0.), math.cos(float(pos[3]) if len(pos) > 3 else 0.))); into = into if np.linalg.norm(into) > .1 else y; g = R.rec.get('yaw') or R.rec.get('turn') or 0.; v = -(turn(float(g))[:2, :2]@into); v /= np.linalg.norm(v); q = np.array((-math.sin(t), math.cos(t))); v = q if abs(q@v) > .7 and q@v > 0 else -q if abs(q@v) > .7 else v; a = p+np.array((*v*1.15, 0.)); f = math.atan2(-v[0], v[1])
                W.extra['doors'].append(dict(at=p.round(3).tolist(), arrive=np.round(a, 3).tolist(), face=round(f, 4), wide=here['wide'], high=here['high'], slot=d['slot'], to=name, name=title)); R.extra['doors'].append(dict(here, to='world', name=S.get('title', 'outside')))
            elif other: R.extra['doors'].append(dict(here, to=other[0], name=S.get('names', {}).get(other[0]) or rooms[other[0]].extra['title'] or spaced(other[0]), theirs=other[1]['slot']))
            else: lone.append(f"{name}: {d['slot']}")
    for q in [*W.extra['doors'], *(q for R in rooms.values() for q in R.extra['doors'])]: clear_of(q)
    for q in lone: say(f'leads out of the scene, so it stays shut: {q}')
    for n, R in rooms.items():
        if not R.extra['doors']: city.wrong.append(f"{S['id']}: no door of {n} is joined to the outside or to another room: its slot must be in draft/interactions.json, as `slot` or `partner`")
        del R.rec


def spaced(n): return re.sub('(?<=[a-z])(?=[A-Z])', ' ', n)


# ---- sheets --------------------------------------------------------------------------------------------------------------------
def dds(p, least=1024):
    from PIL import Image
    im = Image.open(p); im.load(); im = im.convert('RGBA') if im.mode != 'RGBA' else im
    while max(im.size) > least: im = im.resize((im.width//2, im.height//2), Image.BOX)
    return np.asarray(im)


def sheets(city, mats, out, room_, files, make, lib=None):
    """Every sheet the scene wears, colour and normal, in one or two packs: as large as the room left allows. The normal's blue is how
    rough the face is; the page works the third direction out."""
    from PIL import Image
    own = props.sheets(make); own['explorer\\plain'] = (np.full((4, 4, 4), (150, 146, 138, 255), 'u1'), np.full((4, 4, 4), (128, 128, 255, 60), 'u1')); held = lib.sheets if lib else {}; names = sorted({k[0] for k in mats}); glow = {k[0] for k in mats if k[3]}; cut = {k[0] for k in mats if k[1] or k[6]}; lost = [n for n in names if n not in own and n not in held and n not in city.pictures]
    for n in lost: city.wrong.append(f'the sheet {n}.dds is not in draft/Data/textures: drawn plain')
    def one(a):
        n, size, q = a; got = {}
        if n in own: c, m = own[n]; c, m = (np.asarray(Image.fromarray(x).resize((min(size, x.shape[1]), min(size, x.shape[1])*x.shape[0]//x.shape[1]), Image.BOX)) for x in (c, m))
        elif n in held: c = lib.picture(n, 'c', size); m = lib.picture(n, 'n', size); m = np.full((4, 4, 4), (128, 128, 255, 60), 'u1') if m is None else m
        else: c = dds(city.pictures[n], size); p = city.pictures.get(n+'_n'); m = dds(p, size) if p else np.full((4, 4, 4), (128, 128, 255, 60), 'u1')
        b = io.BytesIO(); Image.fromarray(c if n in cut else c[..., :3]).save(b, 'WEBP', quality=q, method=4, alpha_quality=80); got['c'] = b.getvalue()
        rough = 255-m[..., 3]*.62; b = io.BytesIO(); Image.fromarray(np.dstack((m[..., :2], rough.astype('u1')))).save(b, 'JPEG', quality=q, subsampling=0); got['n'] = b.getvalue()
        if n in glow and n+'_g' in city.pictures: b = io.BytesIO(); Image.fromarray(dds(city.pictures[n+'_g'], 512)[..., :3]).save(b, 'WEBP', quality=80); got['g'] = b.getvalue()
        if n in glow and n in held and (g := lib.picture(n, 'g', 512)) is not None: b = io.BytesIO(); Image.fromarray(g[..., :3]).save(b, 'WEBP', quality=80); got['g'] = b.getvalue()
        return n, got
    for size, q in ((2048, 84),) if lib else ((2048, 84), (1024, 84), (1024, 74), (1024, 62), (512, 82), (512, 66)):      # with the real pieces a scene takes more files and no lower quality
        with ThreadPoolExecutor(4) as ex: P = dict(ex.map(one, [(n, size, q) for n in names if n not in lost]))
        if sum(len(b) for g in P.values() for b in g.values()) < min(room_, MOST*max(1, files)): break
    rows = {}; k = 0; buf = b''; name = lambda: f'sheets{k or ""}.bin'
    for n, g in P.items():
        rows[n] = {}
        for w, b in g.items():
            if len(buf)+len(b) > MOST: (out/name()).write_bytes(buf); k += 1; buf = b''
            rows[n][w] = [name(), len(buf), len(b), 'image/jpeg' if w == 'n' else 'image/webp']; buf += b
    (out/name()).write_bytes(buf); return rows
