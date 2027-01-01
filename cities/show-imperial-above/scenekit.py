"""A scene of the show: its ground and buildings outside, its rooms inside, what each room's furnishing check needs, its pictures and its game files."""
import json, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
for p in (ROOT/'tools', ROOT/'kits/core', ROOT/'kits/imperial-workings', ROOT/'kits/imperial-above'):
    while str(p) in sys.path: sys.path.remove(str(p))
    sys.path.insert(0, str(p))
import looks, view                                                             # noqa: E402,F401
import types                                                                            # noqa: E402
dig = types.ModuleType('dig'); dig.__file__ = str(ROOT/'kits/imperial-workings/dig.py'); sys.modules['dig'] = dig; exec(compile((ROOT/'kits/imperial-workings/dig.py').read_text().replace("'ARGWrk", "'ARGIa"), dig.__file__, 'exec'), dig.__dict__)          # the workings' space, with this kit's own names on its models: one name is one model in the game
import dress as _dress, stone as _stone                                                   # noqa: E402
_c = types.SimpleNamespace(**{k: getattr(_dress.craft, k) for k in dir(_dress.craft) if not k.startswith('__')}); _pin = _dress.craft.pin
_c.pin = lambda m, a, b, r, stock, row, sides=6, **k: (_stone.rod(m, a, b, r, stock, row, sides), _pin(m, a, b, r, stock, row, sides, **k))[1]; _dress.craft = _c          # a peg is seen whole
from dig import Dig                                                                     # noqa: E402
from furnish import check as fc                                                         # noqa: E402
from lite import craft, fire                                                            # noqa: E402,F401
from lite.mesh import Mesh                                                              # noqa: E402
D = HERE/'draft'; TABLE_ = json.loads((ROOT/'kits/core/furnish/table.json').read_text())['pieces']; HELD = json.loads((ROOT/'kits/core/furnish/held.json').read_text())['things']


def near(U):
    """The same texture read from its first repeat: a model keeps its coordinates in half precision, and ten repeats along a wall the steps are four texels wide, which smears a thin side."""
    S = U.shape; q = U.reshape(-1, 3, 2); return (q-np.floor(q.min(1, keepdims=True))).reshape(S)


def finer(m):
    """Dressed stone, earth and sand carry their sheet twice as fine as it is painted: a stone at arm's length is sharp."""
    if m is not None and not getattr(m, 'fine_', False):
        for n in ('iwdress', 'iwearth', 'iwsand'):
            if n in m.parts: m.parts[n] = [(P, near(np.asarray(U, float)*2.), C, N) for P, U, C, N in m.parts[n]]
        for n in ('iwstone', 'iwbrick', 'iwflag', 'iwrock', 'iwwood', 'iwrose', 'iwlime', 'iwslate', 'iwtile', 'iwbark'):
            if n in m.parts: m.parts[n] = [(P, near(U) if np.asarray(U).size and np.abs(U).max() > 2 else U, C, N) for P, U, C, N in m.parts[n]]
        m.fine_ = True
    return m


class Space(Dig):
    """A room, or a yard: a Dig that also says what its parts are called and who is there."""
    def __init__(self, name, title, kind, whose, gives, outside=False): super().__init__(name); self.title, self.kind, self.whose, self.gives, self.outside = title, kind, whose, gives, outside; self.zones = []; self.things = []; self.free = []; self.people = []; self.world = None; self.ambient = (.078, .072, .060); self.fog = None; self.bounds = None
    def put(self, maker, *a, **k):
        m = super().put(maker, *a, **k)
        for old, new in (('iwchalk', 'iwdress'), ('iwtrod', 'iwflag')):                # the workings' chalk is their own: here it is our cut stone
            if old in m.parts: m.parts[new] = [*m.parts.get(new, []), *m.parts.pop(old)]
        return finer(m)
    def own(self, name, m, *a, **k): return super().own(name, finer(m), *a, **k)
    def zone(self, letter, lo, hi, use='', way='s', slab=3.5):
        """way: the side it is come into from."""
        self.zones.append(dict(zone=letter, way=way, lo=[round(float(v), 3) for v in lo], hi=[round(float(v), 3) for v in hi], use=use)); self.slabs = {**getattr(self, 'slabs', {}), letter: slab}          # slab: how far the land runs on past the zone; None: it stands on something built
    def door(self, id, at, faces, to, leaf=None, kind='entry'):
        """at: the middle of the sill; faces: the way someone who comes in looks, degrees clockwise from north."""
        a = math.radians(faces); x, y, z = at; self.doors.append(dict(slot=id, kind=kind, to=to, position=[x, y, z, round(-a, 4)], arrival=[round(x+math.sin(a)*1.0, 3), round(y+math.cos(a)*1.0, 3), z, round(-a, 4)], leaf=leaf))
    def add(self, id, piece, role, why, must=False, **k): self.things.append(dict(id=id, piece=piece, role=role, put=k.pop('put'), why=why, **({'must': True} if must else {}), **k))
    def goods(self, id, put, items, why, owner, goods='household', amount='some', **k): self.things.append(dict(id=id, role='goods', put=put, goods=goods, owner=owner, amount=amount, items=[held(i) for i in items], why=why, **k))
    def leave(self, id, at, why, **k): self.free.append(dict(id=id, at=at, why=why, **k))
    def reserve(self, id, role, at, turn, size): self.reserves.append(dict(id=id, role=role, position=[*map(float, at), float(turn)], extent=list(map(float, size))))

    def stand(self, id, piece, at, turn, role, why, on=None, items=None, goods='household', owner=None, lift=0., **k):
        """A held piece on a spot kept for it, at `at`, its back turned `turn` from the north. items: what lies on it."""
        w, dd, h = TABLE_[piece]['size'] if 'size' in TABLE_[piece] else (1., .6, .8); self.reserve('at-'+id, 'spot', (at[0], at[1], (at[2] if len(at) > 2 else 0.)+.010), turn+math.pi, (w+.02, dd+.02, .02)); self.add(id, piece, role, why, True, put={'fills': 'at-'+id}, **({'owner': owner, 'contents': k.pop('contents', 'household'), 'lock': k.pop('lock', 0)} if role == 'container' else {}), **k)
        if items and TABLE_[piece].get('tops'): self.goods(id+'-on', {'on': id}, items, 'among them '+', '.join(i.split('#')[0].replace('food ', '') for i in items[:4]), owner or self.whose, goods, 'full')

    def shelf(self, id, at, yaw, items, wide=1.2, high=1.45, owner=None, why='what is wanted often, within reach', boards=1, goods='household'):
        """A made plank on a wall with held things on it. at: the wall behind it, at the floor."""
        import dress
        self.put(dress.shelf, at, yaw, wide=wide, high=high, boards=boards, seed=len(self.refs) % 3, section='fixed'); c, s = math.cos(yaw), math.sin(yaw); n = max(1, len(items)//boards)
        for b in range(boards): i = f'{id}-{b}'; h = high+.42*b; self.reserve(i, 'top', (at[0]+.14*s, at[1]-.14*c, at[2]), yaw, (wide-.06, .24, h)); I_ = items[b*n:(b+1)*n]; self.goods(i+'-on', {'on': i}, I_, 'among them '+', '.join(q.split('#')[0].replace('food ', '') for q in I_[:4]), owner or self.whose, goods, 'full')

    def solids(self):
        """Every solid as (middle, size, turn): a convex block is cut in slices, each in its own box."""
        rows = []; g = np.random.default_rng(1)
        if self.outside: rows += [(np.array([(z['lo'][0]+z['hi'][0])/2, (z['lo'][1]+z['hi'][1])/2, z['lo'][2]-.2]), np.array([z['hi'][0]-z['lo'][0]+2*self.slabs[z['zone']], z['hi'][1]-z['lo'][1]+2*self.slabs[z['zone']], .4]), np.eye(3)) for z in self.zones if self.slabs[z['zone']] is not None]     # the ground, which is the land's own
        for r in self.refs:
            m = self.pieces_(r['key']); c, s = math.cos(r['yaw']), math.sin(r['yaw']); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); k = r['scale']
            for x, y, z, w, d, h, t in m.boxes: a = t+r['yaw']; q, e = math.cos(a), math.sin(a); rows.append((R @ (np.array([x, y, z])*k)+r['at'], np.array([w, d, h])*k, np.array([[q, -e, 0], [e, q, 0], [0, 0, 1.]])))
            for h in m.hulls:
                H = np.asarray(h, float)*k; X = g.dirichlet(np.full(len(H), .35), 500) @ H; X = np.concatenate((X, H)); e = np.ptp(X, axis=0); i = int(e.argmax()); n = max(1, min(7, int(e[i]/.35)))
                for a, b in zip(np.linspace(X[:, i].min(), X[:, i].max(), n+1), np.linspace(X[:, i].min(), X[:, i].max(), n+1)[1:]):
                    q = X[(X[:, i] >= a-1e-6) & (X[:, i] <= b+1e-6)]
                    if len(q) > 2: lo, hi = q.min(0), q.max(0); rows.append((R @ ((lo+hi)/2)+r['at'], np.maximum(hi-lo, .02), R))
        return rows

    def pieces_(self, k):
        import dig; return dig.KEEP[k]

    def shell(self):
        out = []
        for r in self.refs:
            c, s = math.cos(r['yaw']), math.sin(r['yaw']); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
            for P, *_ in self.pieces_(r['key']).merged().values(): out.append(P.reshape(-1, 3)*r['scale'] @ R.T+r['at'])
        return np.concatenate(out).reshape(-1, 3, 3).astype('f4')

    def dim(self, why, *ids):
        """Fires and lamps that burn but throw no light of their own: another stands within 8.4 m and lights the place for both."""
        for f in self.fires:
            if f['id'] in ids: f.update(light=False, why=why)

    def record(self):
        lo, hi = np.min([z['lo'] for z in self.zones], 0), np.max([z['hi'] for z in self.zones], 0)
        if self.bounds: lo, hi = np.minimum(lo, self.bounds[0]), np.maximum(hi, self.bounds[1])
        q = dict(shell=None, title=self.title, slot=self.name, whose=self.whose, about='Imperial Above show. Metres; x east, y north; a turn is counter-clockwise from above.', arrival=self.doors[0]['arrival'] if self.doors else [*lo[:2], lo[2], 0.], bounds=dict(lo=lo.tolist(), hi=hi.tolist()), headroom=round(float(min(z['hi'][2]-z['lo'][2] for z in self.zones)), 2), outside=self.outside,
                 refs=[dict(id=r['id'], key=r['key'], pos=[round(v, 4) for v in r['at']], turn=round(r['yaw'], 5), section=r['section'], **({'scale': r['scale']} if r['scale'] != 1. else {})) for r in self.refs], doors=self.doors, zones=self.zones, reserves=self.reserves, fires=self.fires, lights=self.lights, plants=self.plants, pools=self.water, **({'water': self.water[0]['z']} if self.water and not self.outside else {}), people=self.people, gives=self.gives)
        q['refs'] = [] if self.outside else [dict(r, mesh=r['key'], position=r['pos'], yaw=r['turn']) for r in q['refs']]          # a yard's pieces are in refs.jsonl
        if not self.outside: q['ambient'] = dict(sides=list(self.ambient)); q.update(fog=self.fog) if self.fog else None
        if self.world is not None: q['world'] = self.world; q['turn'] = 0
        return q

    def write(self, reason=None):
        """The three files of a space, and the furnishing worked out: what does not fit is moved or left out (sets.settle). Prints every fault that stays."""
        import sets
        if self.outside:                                                  # outdoors a lamp throws light only where no other does within 8.4 m; the rest burn and do not
            lit = []
            for f in sorted((f for f in self.fires if f.get('light')), key=lambda f: f['kind'] not in ('hearth', 'brazier')):
                if any(math.dist(f['at'], q) < 8.5 for q in lit): f.update(light=False, why='another stands within 8.4 m and lights the place for both')
                else: lit.append(f['at'])
        d = D/('outdoors' if self.outside else 'rooms')/self.name; d.mkdir(parents=True, exist_ok=True); rec = self.record(); (d/'room.json').write_text(json.dumps(rec, separators=(',', ':'))); fc.write_solids(d/'solids.json', self.solids()); W_ = fc.read_solids(d/'solids.json'); np.save(d/'shell.npy', self.shell()); keep = {}
        def check():
            f = dict(room=self.name, kind=self.kind, whose=self.whose, things=json.loads(json.dumps(self.things)), left_free=self.free); keep['f'] = f; F, keep['room'] = fc.check(rec, f, W_); return F
        import hashlib, pickle
        mark = hashlib.sha1(json.dumps([rec, self.things, self.free, self.kind, reason], sort_keys=True).encode()+(d/'solids.json').read_bytes()+Path(sets.__file__).read_bytes()).hexdigest()[:16]; done = ROOT/'work/imperial-above/settled'/f'{self.name}-{mark}.pkl'; done.parent.mkdir(parents=True, exist_ok=True)       # worked out once for each state of the room
        if done.exists(): self.things[:], self.free[:] = pickle.loads(done.read_bytes()); faults = check()
        else:
            from concurrent.futures import ProcessPoolExecutor
            from multiprocessing import get_context
            with ProcessPoolExecutor(4, get_context('fork')) as ex: parts = list(ex.map(part, [(self.name, self.kind, self.whose, rec, z, self.things, self.free, str(d/'solids.json'), reason) for z in self.zones]))
            mine = {t['id'] for t, _ in [(t, 0) for q in parts for t in q[0]]}; every = {t['id'] for q in parts for t in q[2]}; self.things[:] = [t for q in parts for t in q[0]]+[t for t in self.things if t['id'] not in every]; self.free[:] = [*self.free, *[r for q in parts for r in q[1] if r not in self.free]]
            faults = sets.settle(self, check, rounds=2, drop=True, **({'reason': reason} if reason else {})); done.write_bytes(pickle.dumps((self.things, self.free)))
        f, room = keep['f'], keep['room']; f['table'] = fc.table()['digest']; (d/'furnish.json').write_text(json.dumps(f, separators=(',', ':'))); n, least, most = fc.fullness(room, self.kind if self.kind in fc.FULL else 'home')
        print(f'{self.name}: {len(self.refs)} pieces, {sum(self.pieces_(r["key"]).count for r in self.refs)} triangles, {len(self.things)} rows, {n:.0f} things stand (wanted {least:.0f} to {most:.0f}), {len(faults)} faults'); [print('   ', i, w[:170]) for i, w in faults[:40]]; return faults


def part(a):
    """One zone of a space settled by itself, with only what is built near it: (rows, reasons, the rows it was given)."""
    import copy, sets
    name, kind, whose, rec, z, things, free, solids, reason = a; p = f"zone:{z['zone']}"; lo, hi = np.array(z['lo'])-[1.6, 1.6, .6], np.array(z['hi'])+[1.6, 1.6, .8]; near = lambda q: bool((np.asarray(q[:3]) > lo).all() and (np.asarray(q[:3]) < hi).all())
    own = {t['id'] for t in things if p in map(str, t['put'].values())}
    for _ in range(3): own |= {t['id'] for t in things if t['put'].get('on') in own or t['put'].get('at') in own}
    T = [copy.deepcopy(t) for t in things if t['id'] in own]; given = list(T)
    if not T: return [], [], []
    R = dict(rec, zones=[z], reserves=[q for q in rec['reserves'] if near(q['position'])], fires=[q for q in rec['fires'] if near(q['at'])], lights=[q for q in rec['lights'] if near(q['at'])], doors=[q for q in rec['doors'] if near(q['position'])], people=[])
    if not R['doors']:
        w_ = z.get('way', 's'); c = [(z['lo'][k]+z['hi'][k])/2 for k in (0, 1)]; dx, dy, a = dict(n=(0, 1, math.pi), s=(0, -1, 0.), e=(1, 0, math.pi/2), w=(-1, 0, -math.pi/2))[w_]; e = [c[k]+(dx, dy)[k]*((z['hi'][k]-z['lo'][k])/2+.1) for k in (0, 1)]; R['doors'] = [dict(slot='way', position=[*e, z['lo'][2], a], arrival=[e[0]-dx, e[1]-dy, z['lo'][2], a])]; R['arrival'] = R['doors'][0]['arrival']
    W = [q for q in fc.read_solids(solids) if ((np.asarray(q[0])+np.abs(q[2]) @ np.asarray(q[1])/2 > lo) & (np.asarray(q[0])-np.abs(q[2]) @ np.asarray(q[1])/2 < hi)).all()]
    import hashlib, pickle                                               # a zone settled once stays so while nothing near it has changed
    from pathlib import Path as P_
    mark = hashlib.sha1((json.dumps([kind, R, T, [q for q in free if p == q['at']], reason], sort_keys=True, default=str)+repr([(np.round(q[0], 3).tolist(), np.round(q[1], 3).tolist(), np.round(q[2], 3).tolist()) for q in W])).encode()+P_(sets.__file__).read_bytes()).hexdigest()[:16]; done = ROOT/'work/imperial-above/zones'/f"{name}-{z['zone']}-{mark}.pkl"; done.parent.mkdir(parents=True, exist_ok=True)
    if done.exists(): return pickle.loads(done.read_bytes())
    class S: pass
    s = S(); s.zones = [z]; s.things = T; s.free = [copy.deepcopy(q) for q in free if p == q['at']]; n = len(s.free)
    def check(): return fc.check(R, dict(room=name, kind=kind, whose=whose, things=json.loads(json.dumps(s.things)), left_free=s.free), W)[0]
    try: sets.settle(s, check, **({'reason': reason} if reason else {}))
    except Exception as e: print(name, p, type(e).__name__, e, flush=True)
    done.write_bytes(pickle.dumps((s.things, s.free[n:], given))); return s.things, s.free[n:], given


NAMES = {}
for _i, _t in HELD.items(): NAMES.setdefault(_t['name'], []).append(_i)
TITLES = {}
for _l in (ROOT/'kits/core/furnish/books.jsonl').read_text(encoding='utf-8').splitlines(): _b = json.loads(_l); TITLES.setdefault(_b['title'], _b['id'])
# what soldiers, clerks, miners and outlaws in the south of Black Marsh would have by them; a room that wants a book of its own names it
SHELF = ('Brief History of the Empire, v1', 'Argonian Account, Book 1', 'Improved Emperor\'s Guide to Black Marsh I', 'The Pig Children', 'Beggar Prince', 'A History of Lilmoth', 'Brief History of the Empire, v2', 'The Seasons of Argonia', 'Rhymes and Chimes', 'Thief of Virtue', 'The Blackwater War Volume I', 'Improved Emperor\'s Guide to Black Marsh II', 'Argonian Account, Book 3', 'Varieties of Faith in the Empire')
_n = [0]
def held(w):
    if w == 'book': _n[0] += 1; return TITLES[SHELF[(_n[0]-1) % len(SHELF)]]
    return TITLES[w[5:]] if w.startswith('book:') else named(w)
def named(w):
    """A held thing's id by its name; `name#2` is the second of that name."""
    if ':' in w: return w
    n, _, k = w.partition('#'); return NAMES[n][int(k or 1)-1]
