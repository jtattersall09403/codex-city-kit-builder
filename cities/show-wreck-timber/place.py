"""The ground of the show, and what a scene and a room are: rows of models, doors, fires and lights, written the way the game's side reads them.

Kit metres everywhere, the sea at z = 0, the shore running along x with the land to the north. A model's turn is counter-clockwise here and is written
clockwise in refs.jsonl, as Skyrim turns. Scenes stand SPACING apart along the shore.
"""
import contextlib, importlib, io, json, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/'kits/wreck-timber'), str(ROOT/'kits/core')]
from lite import craft, fire, hull  # noqa: E402
from lite.mesh import Mesh, TILE  # noqa: E402
import wt_stock  # noqa: E402
check = importlib.import_module('furnish.check')
DRAFT, U, PRE, FOLDER, SPACING = HERE/'draft', 70., 'ARGWt', 'WreckTimber', 180.
TILE['WtSand'] = 3.; LOOKS = {**wt_stock.LOOKS, 'WtSand': dict(gloss=18, spec=.12, solid='dirt', sheet=f'{FOLDER}\\WtSand')}
PIECES = json.loads((ROOT/'kits/core/furnish/table.json').read_text())['pieces']
HELD = json.loads((ROOT/'kits/core/furnish/held.json').read_text())['things']
r3 = lambda q: [round(float(v), 3) for v in q]
MODELS, SCENES, ROOMS = {}, {}, {}          # {key: (Mesh, options)}


def noise(x, y, seed=0):
    g = np.random.default_rng(seed); out = 0.
    for i, f in enumerate((.05, .11, .23, .5)):
        for _ in range(3): a, p = g.uniform(0, 6.28, 2); out = out+.55**i*np.sin(f*(x*math.cos(a)+y*math.sin(a))*6.28*.5+p)
    return out/3.


class Scene:
    def __init__(s, n, name, shore=-6., slope=.075):
        s.n, s.name, s.o, s.shore, s.slope = n, name, np.array([n*SPACING, 0.]), shore, slope; s.rows, s.doors, s.fires, s.spaces, s.plants, s.pads, s.lights, s.solid_extra = [], [], [], [], [], [], [], []; SCENES[name] = s
    def ground(s, x, y):
        """The sand here, in the scene's own metres. pads: (x, y, radius, height, blend) are levelled places, holes and heaps."""
        x, y = np.asarray(x, float), np.asarray(y, float); d = y-s.shore+2.5*np.sin(x*.045+s.n)+1.2*np.sin(x*.13+2*s.n); z = np.where(d > 0, 2.6*(1-np.exp(-d*s.slope/2.6)), -5.*(1-np.exp(d*s.slope*1.5/5.))); z = z+np.clip(d/14, 0, 1)*.30*noise(x, y, 3+s.n)+np.clip((d-34)/20, 0, 1)*(3.2+1.6*noise(x*.6, y*.6, 9+s.n))
        for px, py, r, h, b in s.pads: k = np.clip((np.hypot(x-px, y-py)-r)/b, 0, 1); k = k*k*(3-2*k); z = z*k+h*(1-k)
        return z
    def z(s, x, y): return float(s.ground(x, y))
    def put(s, key, m=None, at=(0, 0, 0), yaw=0., what='', big=False, sig='STAT', kind=None):
        if m is not None: MODELS[key] = (m, dict(big=big, sig=sig, kind=kind))
        at = (at[0], at[1], s.z(*at)) if len(at) == 2 else at; s.rows.append(dict(key=key, at=np.array(at, float), yaw=float(yaw), what=what or key)); return s.rows[-1]
    def door(s, slot, key, at, yaw, room, what, out=1.3, w=1.1):
        """A leaf hung at `at`, shut along its own +x, its outside to its own -y."""
        c, q = math.cos(yaw), math.sin(yaw); at = np.array(at, float); mid = at+[c*w/2, q*w/2, 0]; a = mid+[q*out, -c*out, 0]; s.rows.append(dict(key=key, at=at, yaw=yaw, what=what, slot=slot, door=dict(room=room, mid=mid, arrival=a, facing=yaw+math.pi))); return a
    def space(s, id, title, whose, about, box, way, kind='works', use='yard', why='the way through'):
        """An outdoor space furnished as a room is: box (x0, y0, x1, y1), way: where one walks in and which way one looks. Returns the Room to lay things in, in the space's own metres."""
        x0, y0, x1, y1 = box; cx, cy = (x0+x1)/2, (y0+y1)/2; z = s.z(cx, cy); R = Room(id, s.name, title, about, whose, kind, 'the people of the place'); ROOMS.pop(id); R.out = (s, cx, cy, z, use); R.zone('A', (x0-cx, y0-cy, 0), (x1-cx, y1-cy, 3.4), 3.); R.arrival = [*r3((way[0]-cx, way[1]-cy, s.z(*way[:2])-z)), round(way[2], 4)]; R.doors = [dict(slot='the way in', kind='way in', position=R.arrival, arrival=R.arrival)]; R.free('open', 'zone:A', why); s.spaces.append(R); return R
    def lit(s, fires, at, yaw=0., id='lamp', fixture='built in', scale=1.):
        c, q = math.cos(yaw), math.sin(yaw)
        for i, f in enumerate(fires): p = np.array(f['at'])*scale; s.fires.append(dict(f, id=f'{s.name}/{id}-{i+1}', at=np.array([p[0]*c-p[1]*q, p[0]*q+p[1]*c, p[2]])+np.array(at, float), fixture=fixture))
    def fire(s, id, kind, at, **k): s.fires.append(dict(id=f'{s.name}/{id}', kind=kind, at=np.array(at, float), light=k.pop('light', kind != 'smoke'), fixture=k.pop('fixture', 'built in'), **k))
    def plant(s, id, kind, x, y, tall, **k): s.plants.append(dict(id=f'{s.name}/{id}', kind=kind, at=np.array([x, y, s.z(x, y)]), tall=tall, **k))
    def wood(s, seed, box, n=26, tall=(7., 12.), keep=(), kinds=('tree', 'tree', 'tree', 'tallpalm', 'slim')):
        """The swamp behind: n trees over box (x0, y0, x1, y1), no two within 3.6 m, and under them fern, broad leaves and bush. keep: (x, y, radius) left open."""
        g = np.random.default_rng(seed); P_, k = [], 0; free = lambda x, y, r: all(math.hypot(x-a, y-b) > r+c for a, b, c in keep) and s.z(x, y) > .5 and all(math.hypot(x-a, y-b) > r for a, b in P_)
        for _ in range(n*30):
            if k == n: break
            x, y = g.uniform(box[0], box[2]), g.uniform(box[1], box[3])
            if free(x, y, 3.6): P_.append((x, y)); q = kinds[int(g.integers(len(kinds)))]; s.plant(f'wood-{seed}-{k}', q, x, y, round(float(g.uniform(*tall)*(1.15 if q == 'tallpalm' else .85 if q == 'slim' else 1)), 1), turn=round(float(g.uniform(0, 6.2)), 2)); k += 1
        k = 0
        for _ in range(n*40):
            if k == n*2: break
            x, y = g.uniform(box[0], box[2]), box[1]-2.5+(box[3]-box[1])*g.random()**1.8
            if free(x, y, 1.1): P_.append((x, y)); q = ('fern', 'leafy', 'shrub', 'fern', 'palm')[int(g.integers(5))]; lo, hi = dict(fern=(.7, 1.3), leafy=(.9, 2.), shrub=(.9, 2.1), palm=(1.4, 2.6))[q]; s.plant(f'under-{seed}-{k}', q, x, y, round(float(g.uniform(lo, hi)), 2), turn=round(float(g.uniform(0, 6.2)), 2)); k += 1
    def tideline(s, xs, h=.22, lo=-14., hi=8.):
        """Points (x, y) along the shore where the sand stands h over the sea."""
        out = []
        for x in xs:
            Y = np.arange(lo, hi, .1); z = s.ground(np.full(len(Y), float(x)), Y); k = np.flatnonzero((z[:-1] < h) & (z[1:] >= h)); out.append((float(x), float(Y[k[0]]))) if len(k) else None
        return out
    def wracked(s, xs, h=.30, seed=3, w=.9, stuff=1.):
        """The tide's line along the shore in lengths of eight metres, each a model of its own."""
        from wt_dress import wrack
        T_ = s.tideline(xs, h); runs = [[T_[0]]]
        for p, q in zip(T_, T_[1:]): (runs.append([q]) if abs(q[1]-p[1]) > 3.4 or q[0]-p[0] > 4 else runs[-1].append(q)) if len(runs[-1]) < 5 and abs(q[1]-p[1]) <= 3.4 else runs.append([p, q] if abs(q[1]-p[1]) <= 3.4 else [q])
        for i, q in enumerate(q for q in runs if len(q) > 1):
            o = np.mean(q, 0); z = s.z(*o); s.put(f'Wrack{s.n}{i}', wrack(lambda x, y: s.z(x+o[0], y+o[1])-z, [np.array(p)-o for p in q], seed+i, w, stuff), (*o, z), what="the tide's own line of weed and sticks")
    def world(s, p): return [round((p[0]+s.o[0])*U, 1), round((p[1]+s.o[1])*U, 1), round(p[2]*U, 1)]


def spin(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def boxed(m, at=(0, 0, 0), a=0., least=.3):
    """A mesh's collision as boxes for the furnishing check: a slanted hull becomes a row of upright slices."""
    R, at, out = spin(a), np.asarray(at, float), [(tuple(spin(a) @ np.array(b[:3])+at), tuple(b[3:6]), spin(b[6]+a)) for b in m.boxes]
    for h in m.hulls:
        h = np.asarray(h, float); size = np.ptp(h, 0); climb = [abs(np.dot(h[:, i]-h[:, i].mean(), h[:, 2]-h[:, 2].mean()))/max(size[i], 1e-6) for i in (0, 1)]; k = int(climb[1] > climb[0] if max(climb) > .01 else size[1] > size[0]); n = max(1, math.ceil(size[k]/least)) if min(size[:2]) > .1 and size[2] > .2 else 1; E = np.linspace(h[:, k].min(), h[:, k].max(), n+1)
        from scipy.spatial import ConvexHull
        try: eq = ConvexHull(h).equations
        except Exception: continue
        for lo, hi in zip(E, E[1:]):
            c = (lo+hi)/2; q = [p+(r-p)*(c-p[k])/(r[k]-p[k]) for i, p in enumerate(h) for r in h[i+1:] if (p[k]-c)*(r[k]-c) < 0]
            if not q: continue
            q0, q1 = np.min(q, 0), np.max(q, 0); q0[k], q1[k] = lo, hi; j = 1-k
            for z0, z1 in [(q0[2]+(q1[2]-q0[2])*i/w, q0[2]+(q1[2]-q0[2])*(i+1)/w) for w in (max(1, math.ceil((q1[2]-q0[2])/.35)),) for i in range(w)]:          # in height too, so a round side is not a block
                z = (z0+z1)/2; A = [(e[j], -(e[k]*c+e[2]*z+e[3])) for e in eq]; hi_ = min([v/a_ for a_, v in A if a_ > 1e-6], default=q1[j]); lo_ = max([v/a_ for a_, v in A if a_ < -1e-6], default=q0[j])
                if hi_-lo_ < .01: continue
                b0, b1 = np.empty(3), np.empty(3); b0[k], b1[k], b0[j], b1[j], b0[2], b1[2] = lo, hi, lo_, hi_, z0, z1; out.append((tuple(R @ ((b0+b1)/2)+at), tuple(b1-b0), R))
    return out


def held(name):
    ids = [k for k, v in HELD.items() if v['name'] == name]
    if not ids: raise KeyError(name)
    return min(ids, key=lambda k: (not k.startswith('Skyrim.esm'), k))


class Room:
    """A room in its own metres. models: rows of (key, mesh, at, yaw). things: furnish.json's rows."""
    def __init__(s, name, scene, title, about, whose, kind='home', by='', **k):
        s.name, s.scene, s.title, s.about, s.whose, s.kind, s.by = name, scene, title, about, whose, kind, by; s.models, s.doors, s.res, s.fires, s.lights, s.zones, s.things, s.left, s.people, s.views, s.plants, s.gives, s.serves = [], [], [], [], [], [], [], [], [], {}, [], None, []; s.k = k; ROOMS[name] = s; s.arrival = None; s.floor = 0.
    def put(s, key, m=None, at=(0, 0, 0), yaw=0., big=False, sig='STAT', kind=None, slot=None):
        if m is not None: MODELS[key] = (m, dict(big=big, sig=sig, kind=kind))
        s.models.append((key, np.array(at, float), float(yaw), slot))
    def door(s, slot, key, at, yaw, partner, says, inn=1.35, w=1.1, floor=None):
        """at, yaw as outside: the leaf's outside is its own -y, so the room is on its +y."""
        c, q = math.cos(yaw), math.sin(yaw); at = np.array(at, float); mid = at+[c*w/2, q*w/2, 0]; a = mid+[-q*inn, c*inn, 0]
        if floor is not None: a[2] = floor
        turn = yaw; s.put(key, None, at, yaw, slot=slot); face = yaw; s.doors.append(dict(slot=slot, base=PRE+key, kind='entry', leaves=1, partner=partner, position=[*r3(mid), round(turn, 4)], arrival=[*r3(a), round(face, 4)], clear=[1.05, 2.0], says=says)); s.arrival = s.arrival or [*r3(a), round(face, 4)]
    def spot(s, id, role, at, yaw, size, built=False):          # yaw: as a model turned with its front to its own -y; the record says the way it looks along +y
        s.res.append(dict(id=id, role=role, position=[*r3(at), round((float(yaw)+2*math.pi) % math.tau-math.pi, 4)], extent=list(size), built=built))
        if role == 'top': q = s.res[-1]; q.update(position=[*q['position'][:2], round(q['position'][2]-.03, 3), q['position'][3]], extent=[size[0], size[1], .03], head=round(float(size[2]), 3))          # what is built, up to its top: `at` is that top, size[2] the free height over it
    def fire(s, id, kind, at, **k): s.fires.append(dict(id=id, kind=kind, at=r3(at), light=k.pop('light', kind not in ('smoke', 'shut')), fixture=k.pop('fixture', 'built in'), **k))
    def lit(s, fires, at, yaw=0., id='lamp', scale=1.):
        for i, f in enumerate(fires): s.fires.append(dict(f, id=f'{id}-{i+1}', at=r3(spin(yaw) @ (np.array(f['at'])*scale)+np.array(at, float)), fixture='built in'))
    def day(s, id, at, radius=5., strength=.8, colour=(.86, .94, .90)): s.lights.append(dict(kind='daylight', id=id, at=r3(at), radius=radius, strength=strength, colour=list(colour), shadow=False, fixture='the day in the window'))
    def zone(s, z, lo, hi, head=2.4): s.zones.append(dict(zone=z, lo=r3(lo), hi=r3(hi), floor=round((hi[0]-lo[0])*(hi[1]-lo[1]), 1), headroom=head))
    def it(s, id, piece, role, why, **k): put = {a: k.pop(a) for a in list(k) if a in ('against', 'corner', 'fills', 'at', 'on', 'hung', 'over', 'middle', 'in', 'along', 'beside', 'to', 'gap', 'side', 'faces', 'slide', 'where', 'board', 'turn', 'height', 'foot', 'head', 'back')}; put = {('in' if a == 'in' else a): v for a, v in put.items()}; s.things.append(dict(id=id, piece=piece, role=role, put=put, **{'user' if role not in ('container',) else 'owner': k.pop('who', s.whose)}, **k, why=why))
    def lay(s, id, piece, x, y, yaw=0., why='', role='store', z=None, size=None, slack=.03, **k):
        """A held piece on a spot of its own: its real size is reserved for it, and the row fills it."""
        d = size or PIECES[piece]['size']; s.spot(f'at-{id}', 'berth' if role == 'bed' else 'chest' if role == 'container' else 'store', (x, y, s.floor if z is None else z), yaw, (d[0]+slack, d[1]+slack, d[2]+slack)); s.it(id, piece, role, why, fills=f'at-{id}', **k)
    def goods(s, id, kind, items, why, amount='full', owner=None, wide=None, **put): s.things.append(dict(id=id, role='goods', put={k.rstrip('_'): v for k, v in put.items()}, **({'wide': wide} if wide else {}), goods=kind, owner=owner or s.whose, amount=amount, items=[held(n) for n in items.split('|')], why=why))
    def free(s, id, at, why, wall=None): s.left.append(dict(id=id, at=at, **({'wall': wall} if wall else {}), why=why))
    def level(s, x, y, r=.45):
        """The floor there: the highest top of anything low that is built, or the ground."""
        S, cx, cy, z, _ = s.out; g = max(S.z(cx+x+u, cy+y+v) for u in (-r, 0, r) for v in (-r, 0, r))-z; return g+.01
    def set(s, id, piece, x, y, yaw=0., why='', role='store', z=None, **k):
        """A thing out of doors on the sand, or at z on what is built."""
        d = PIECES[piece]['size']; s.lay(id, piece, x, y, yaw, why, role, z=s.level(x, y, min(.5, max(d[:2])/2)) if z is None else z, slack=0., **k)
    def larder(s, key, P, a, b, what='fish|leaf|garlic|flower|fish|leaf', seed=0):
        """A line from a to b, each end on an iron, with what is drying hung along it: every bunch a thing of its own that is harvested."""
        from wt_dress import eye, hung_fish, hung_herbs
        import lite.craft as craft
        a, b = np.array(a, float), np.array(b, float); m = Mesh(); d = (b-a)/np.linalg.norm(b-a); p, q = eye(m, a, (0, 0, -1), s=1.1), eye(m, b, (0, 0, -1), s=1.1); l = np.array(craft.sag(p, q, .10, 14)); craft.rope(m, list(l), .012, P.fibre, sides=5, tail=False); s.put(key, m); W = what.split('|'); g = np.random.default_rng(seed)
        for i, w in enumerate(W): t = (i+.5)/len(W)*(len(l)-1); j = int(t); c = l[j]+(l[min(j+1, len(l)-1)]-l[j])*(t-j); k = 'Hung'+w.title(); s.put(k, None if k in MODELS else hung_fish(P) if w == 'fish' else hung_herbs(P, w), c, float(g.uniform(0, 6.28)))
    def books(s, id, titles, on, why, kind='household'):
        """Real books, by title: ids of kits/core/furnish/books.jsonl."""
        s.things.append(dict(id=id, role='goods', put=dict(on=on), goods=kind, owner=s.whose, amount='full', items=[f'{q}' for q in titles], why=why))
    def shelves(s, key, P, back, x0, x1, hs, side, z, stock, kind='household', deep=.36, seed=0, turn=None, amount='full', **k):
        """Shelves let in between two ribs, and what lies on each board: stock is a row a board, (items, why)."""
        from wt_dress import sideshelf
        m, tops = sideshelf(P, back, x0, x1, hs, side, deep, z, seed=seed, **k); s.put(key, m)
        for i, ((x, y, h, a, size), (items, why)) in enumerate(zip(tops, stock)): items = '|'.join([items]*(2 if amount == 'full' and items.count('|') < 7 else 1)); s.spot(f'{key}-{i}', 'top', (x, y, h), a, size, True); s.goods(f'{key}-g{i}', kind, items, why, amount, on=f'{key}-{i}')
    def fill(s, zone, items, keep=(), clear=.55, wall=True):
        """Stores for the free floor along what is built: each (piece, why) goes to the first free place its own outline fits, clear of ways, doors, beds, seats and chests. keep: (x, y, radius) left open."""
        s.wants = getattr(s, 'wants', None) or []; s.wants += [(zone, k, why, wall, clear, keep) for k, why in items]
    def filled(s, solids):
        W = getattr(s, 'wants', None)
        if not W: return
        s.wants = None; C = .1; lay0 = len(s.things); by = {}
        for zone, k, why, wall, clear, keep in W: by.setdefault(zone, []).append((k, why, wall, clear, keep))
        B = np.array([[*c, *d, math.atan2(R[1][0], R[0][0])] for c, d, R in solids]); n = 0
        for zone, items in by.items():
            z_ = next(q for q in s.zones if q['zone'] == zone); lo, hi = np.array(z_['lo']), np.array(z_['hi']); X, Y = np.meshgrid(np.arange(lo[0], hi[0], C)+C/2, np.arange(lo[1], hi[1], C)+C/2, indexing='ij'); P = np.stack([X, Y], -1); out = hasattr(s, 'out'); floor = np.full(X.shape, -9.); body = np.zeros(X.shape, bool)
            if out: S, cx, cy, z0, _ = s.out; floor = S.ground(cx+X, cy+Y)-z0
            for x, y, z, w, d, h, a in B:
                if abs(x-(lo[0]+hi[0])/2) > (hi[0]-lo[0])/2+max(w, d) or abs(y-(lo[1]+hi[1])/2) > (hi[1]-lo[1])/2+max(w, d): continue
                u, v = X-x, Y-y; c, q = math.cos(a), math.sin(a); hit = (np.abs(u*c+v*q) < w/2+.02) & (np.abs(-u*q+v*c) < d/2+.02); t = z+h/2
                if out and h == .3 and w == .4: continue
                if lo[2]-.6 < t < lo[2]+.12: floor[hit] = np.maximum(floor[hit], t)
                elif t > lo[2]+.12 and z-h/2 < lo[2]+1.25: body |= hit
            from scipy import ndimage as nd
            base = lo[2] if not out else None; bad = body | ((np.abs(floor-base) > .06) if not out else (floor < -8)); near = nd.distance_transform_edt(~body)*C; busy = bad.copy()
            for d in s.doors: p = np.array(d['arrival'][:2]); q = np.array(d['position'][:2]); busy |= np.hypot(X-p[0], Y-p[1]) < 1.0; busy |= np.hypot(X-q[0], Y-q[1]) < 1.35
            for r in s.res:
                if abs(r['position'][2]-lo[2]) > 1.3: continue
                x, y, _, a = r['position']; w, d = r['extent'][:2]; u, v = X-x, Y-y; c, q = math.cos(a), math.sin(a); al, ac = u*c+v*q, -u*q+v*c; busy |= (np.abs(al) < w/2+.05) & (np.abs(ac) < d/2+.05)
                front = 1.0 if r['role'] in ('chest', 'berth', 'hearth', 'top', 'table') or 'seat' in r['id'] else .5; busy |= (np.abs(al) < max(w/2, .46)+.03) & (ac > 0) & (ac < d/2+front)
                if r['role'] == 'berth': busy |= (np.abs(al) < w/2+.95) & (np.abs(ac) < d/2+.1)
                if any(t.get('role') in ('seat', 'table') and (t['put'].get('fills') == r['id']) for t in s.things): busy |= (np.abs(al) < w/2+.62) & (np.abs(ac) < d/2+.62)
            for i, (k, why, wall, clear, keep) in enumerate(items):
                p = PIECES[k]; w, d, h = p['size']; r = p.get('middle', [0, 0]); best = None; blocked = busy.copy()
                for x, y, rr in keep: blocked |= np.hypot(X-x, Y-y) < rr
                gy, gx = np.gradient(near)[1], np.gradient(near)[0]; D_ = nd.distance_transform_edt(~blocked)*C; cand = np.argwhere(D_ > min(w, d)/2+.02); g = np.random.default_rng([len(s.name), i, len(items)]); score = np.array([abs(near[a, b]-d/2-.10)*(3 if wall else .3)+.25*g.random() for a, b in cand]) if len(cand) else []
                for j in np.argsort(score)[:400]:
                    a, b = cand[j]; x, y = X[a, b], Y[a, b]; t = math.atan2(gy[a, b], gx[a, b])-math.pi/2+math.pi if near[a, b] < 1.2 else g.uniform(0, 6.28); t = round(t/(math.pi/8))*math.pi/8 if out or True else t; u, v = X-x, Y-y; c, q = math.cos(t), math.sin(t); foot = (np.abs(u*c+v*q) < w/2+.04) & (np.abs(-u*q+v*c) < d/2+.04)
                    if foot.sum()*C*C < .8*w*d or (blocked & foot).any(): continue
                    if out and np.ptp(floor[foot]) > .16: continue
                    best = x, y, t, foot; break
                if best is None: continue
                x, y, t, foot = best; zz = lo[2] if not out else float(floor[foot].max())+.01; s.lay(f"{zone.lower()}f{getattr(s, 'tries', 0)}{n}", k, float(x), float(y), float(t), why, z=zz, slack=0.); n += 1; busy |= nd.binary_dilation(foot, iterations=1)
    def solids_out(s):
        S, cx, cy, z, _ = s.out; lo, hi = np.array(s.zones[0]['lo']), np.array(s.zones[0]['hi']); B = []
        for r in S.rows:
            if 'door' in r: continue
            for c, d, R in boxed(MODELS[r['key']][0], r['at']-[cx, cy, z], r['yaw']):
                m = max(d[:2])/2+1.2
                if lo[0]-m < c[0] < hi[0]+m and lo[1]-m < c[1] < hi[1]+m and -1.5 < c[2] < 3.6: B.append((c, d, R))
        for u in np.arange(lo[0]-1.2, hi[0]+1.3, .4):
            for v in np.arange(lo[1]-1.2, hi[1]+1.3, .4): B.append(((float(u), float(v), S.z(cx+u, cy+v)-z-.15), (.4, .4, .3), np.eye(3)))
        return B
    def solids(s): return s.solids_out() if hasattr(s, 'out') else [b for k, at, yaw, slot in s.models if not slot for b in boxed(MODELS[k][0], at, yaw)]
    def write(s, say=True):
        s.filled(s.solids()); text = s.once()
        for _ in range(3):          # a store that does not fit where it was asked for goes to the nearest free place instead, or is left out
            bad = {q.split(':')[0] for q in text.split('\n') if any(w in q for w in ('the building is in it', 'no level floor', ' into ', 'stands in the way')) and '(no fault)' not in q} & {t['id'] for t in s.things if t['role'] == 'store'}
            if not bad: break
            gone = [t for t in s.things if t['id'] in bad]; s.things = [t for t in s.things if t['id'] not in bad]; ids = {t['put'].get('fills') for t in gone}; at = {r['id']: r['position'] for r in s.res}; s.res = [r for r in s.res if r['id'] not in ids]; s.tries = getattr(s, 'tries', 0)+1
            for t in gone:
                p = at.get(t['put'].get('fills'), [0, 0, 0]); zone = min(s.zones, key=lambda q: abs(q['lo'][2]-p[2])*9+max(0, q['lo'][0]-p[0], p[0]-q['hi'][0]))['zone']; s.fill(zone, [(t['piece'], t['why'])]) if s.tries < 3 else None
            s.filled(s.solids()); text = s.once()
        import re          # a store that shuts a way goes: the nearest to whoever cannot get by, one at a time
        full = s.things, s.res, text; count = lambda q: sum('nobody' in v or "door's leaf" in v for v in q.split('\n'))
        for _ in range(7):
            bad = [q.split(':')[0] for q in text.split('\n') if 'nobody' in q or "door's leaf" in q]; stores = [t for t in s.things if re.fullmatch(r'[a-z]f\d+', t['id'])]; at = {r['id']: np.array(r['position'][:3]) for r in s.res}; where = {t['id']: at.get(t['put'].get('fills')) for t in s.things}; bad = [where[b] for b in bad if where.get(b) is not None]
            if not bad or not stores: break
            t = min(stores, key=lambda t: min(np.linalg.norm((where[t['id']]-b)*[1, 1, 3]) for b in bad)); s.things = [q for q in s.things if q is not t]; s.res = [r for r in s.res if r['id'] != t['put'].get('fills')]; new = s.once()
            text = new
        if count(text) >= count(full[2]): s.things, s.res, text = full; s.once()
        if say: print('==', s.name); print('\n'.join(q[:260] for q in text.split('\n')[:26]))
    def once(s):
        o = getattr(s, 'out', None); f = DRAFT/('outdoors' if o else 'rooms')/s.name; f.mkdir(parents=True, exist_ok=True); B = [np.array([s.zones[0]['lo'], s.zones[0]['hi']])] if o else [np.array(MODELS[k][0].bounds())+at for k, at, _, _ in s.models]; lo, hi = np.min([b[0] for b in B], 0), np.max([b[1] for b in B], 0)
        refs = [dict(id=f'{s.scene}/{s.name}/{i}-{k}', mesh=PRE+k, type='DOOR' if slot else 'STAT', slot=slot, position=r3(at), yaw=round(yaw, 4), scale=1., section=f'{s.scene}/{s.name}') for i, (k, at, yaw, slot) in enumerate(s.models)]
        L = fire.lights(s.fires); rec = dict(shell=s.name, slot=f'{s.scene}/{s.name}', title=s.title, turn=0, about=s.about, built=dict(by=s.by, holder=s.whose), gives=s.gives, operator=s.whose, arrival=s.arrival, doors=s.doors, bounds=dict(lo=r3(lo), hi=r3(hi)), zones=s.zones, checks={}, routes={}, views=s.views, uses=[], serves=s.serves, reserves=s.res, spots=[], held=[], walls=[], windows=[], plants=s.plants, fires=s.fires, lights=s.lights, people=s.people, faults=[], refs=refs, **s.k)
        if o: rec.update(outdoors=True, world=o[0].world((o[1], o[2], o[3]))); [rec.pop(k, None) for k in ('refs', 'slot')]
        (f/'room.json').write_text(json.dumps(rec, indent=1)+'\n'); check.write_solids(f/'solids.json', s.solids()); (f/'furnish.json').write_text(json.dumps(dict(room=s.name, kind=s.kind, about=s.about, whose=s.whose, things=s.things, left_free=s.left, **({'fixed': {PRE+k_: 'harvested where it hangs: kind harvest in kits/wreck-timber/items.json' for k_ in ('HungFish', 'HungLeaf', 'HungFlower', 'HungGarlic')}} if any(q[0].startswith('Hung') and q[0] != 'HungLamp' for q in s.models) else {})), indent=1)+'\n')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try: check.main([str(f), '--plan', str(DRAFT/'maps'/f'plan-{s.name}.png')])
            except SystemExit as e: print(e)
        return out.getvalue().rstrip()


def sand_sheet():
    from sheets import sand
    return sand.sand()


def rock_sheet():
    """The shore's own dark stone, the library's cliff in Skeith's grey."""
    from sheets import cliff
    return cliff.face(cliff.Face(ramp=((.060, .060, .057), (.105, .102, .095), (.145, .140, .128)), contrast=.4, beds=3, bed=.35, runs=.35, dust=.1, shine=.14, seed=4))
TILE['WtRock'] = 3.2; LOOKS['WtRock'] = dict(gloss=30, spec=.25, solid='stone', sheet=f'{FOLDER}\\WtRock')


def coast():
    from lite.cliff import Country
    return Country('WtRock', seed=21, beds=(1.2, 3.5), proud=.12, joints=(.8, 2.6), setback=.5, block=.18, stagger=.4, tilt=.14, crack=(.08, .35), seam=(.04, .06), wear=.06, lean=.07, foot=(.8, .7))
def kept(f, *a, **k):
    """A stone once cut is kept beside the sheets, since cutting one takes seconds."""
    import copy, hashlib, pickle
    n = DRAFT/'maps'/f"stone-{hashlib.sha1(repr((f.__name__, a, sorted(k.items()))).encode()).hexdigest()[:12]}.pkl"
    if not n.exists(): n.parent.mkdir(parents=True, exist_ok=True); m = f(*a, **k); q = Mesh(); q.parts, q.boxes, q.hulls = m.parts, m.boxes, m.hulls; n.write_bytes(pickle.dumps(q))
    return pickle.loads(n.read_bytes())
def rock(seed, size, **k):
    from lite import cliff
    return kept(cliff.boulder, coast(), seed, size, **k)
def stack(seed, half, high, **k):
    from lite import cliff
    return kept(cliff.stand, coast(), seed, half, high, tris=k.pop('tris', 900), limit=k.pop('limit', 1400), **k)


def firepit(r=.55, seed=0):
    """A ring of beach stones with driftwood across it: the flame is the game's own."""
    from wt_fit import SALTW, works
    m = Mesh(); g = np.random.default_rng(seed)
    for a in np.arange(9)*math.tau/9: m.add(rock(int(g.integers(99)), g.uniform(.26, .38), tris=60), (r*math.cos(a), r*math.sin(a), -.02), g.uniform(0, 6))
    for i, a in enumerate((.3, 1.4, 2.5)): d = np.array([math.cos(a), math.sin(a), 0]); works.pole(m, -d*r*.75+[0, 0, .07+.05*i], d*r*.8+[0, 0, .10+.05*i], .055, SALTW, seed=i, col=.35)
    m.boxes, m.hulls = [], []; m.solid((0, 0, .1), (2*r, 2*r, .25)); return m
