"""A place made of kit pieces: what stands where, its doors, fires, lights and plants. The scenes and rooms are filled in these; build.py writes them, look.py draws them."""
import hashlib
import inspect
import math
import os
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(p) for p in (ROOT/'kits/core', ROOT/'kits/xanmeer-stone', ROOT/'kits/xanmeer-ruin', ROOT/'kits/drowned-xanmeer', HERE)]
import xanlook as look                                                 # noqa: E402,F401
import carved                                               # noqa: E402
import fittings                                             # noqa: E402
import inside                                               # noqa: E402
import outside                                              # noqa: E402
from lite.mesh import Mesh                                  # noqa: E402
import halls                                                # noqa: E402,F401
import relics                                               # noqa: E402,F401
import ruins                                                # noqa: E402,F401
from drowned import drown                                   # noqa: E402
from stones import U                                        # noqa: E402,F401

MADE = {}                      # every piece asked for so far, by its key
STORE, STAMP = ROOT/'work/xanmeer/pieces', {}       # made pieces are remembered until their file changes


CALLS = dict(stones=(), outside=('stones',), inside=('stones', 'outside'), fittings=('stones',), halls=('stones', 'inside'), ruins=('stones', 'outside'), relics=('stones', 'fittings'), carved=('stones',), drowned=('stones', 'inside'))


def stamp(src):
    """What a piece's file and the kit files it calls hold now: a made piece is thrown away when any of them changes."""
    src = Path(src); more = [ROOT/'kits/xanmeer-stone'/f'{n}.py' for n in CALLS.get(src.stem, ('stones', 'outside', 'inside', 'fittings'))]
    if src.stem in ('marks', 'engines', 'hydraulics'): more.append(ROOT/'kits/xanmeer-ruin/pictures.py')
    if src.stem in ('marks','hydraulics'): more.append(ROOT/'kits/xanmeer-ruin/engines.py')
    if src.stem in ('carved', 'ruins', 'relics', 'fittings', 'lamp'): more += [ROOT/'kits/xanmeer-ruin/carved.py', *sorted((ROOT/'kits/xanmeer-ruin/made').glob('*.npz'))]
    more += [ROOT/'kits/core/lite'/f'{n}.py' for n in ('mesh', 'craft', 'drape', 'cover', 'hearth', 'wares', 'basketry', 'works', 'hollow', 'grown', 'climber')]      # the shared hands it is made with
    return hashlib.sha1(b''.join(q.read_bytes() for q in dict.fromkeys((src, *more)))).hexdigest()[:10]


def piece(f, kw, wet=None, tide=.35, dry=False):
    """The piece and its key: one for each set of arguments, and one for each height the water stands at on it."""
    s = f'{f.__name__}{sorted(kw.items())!r}{None if wet is None else round(wet, 2)}{"dry" if dry else ""}'; k = ''.join(w.capitalize() for w in f.__name__.split('_'))+hashlib.sha1(s.encode()).hexdigest()[:4].upper()
    if 'lay' in kw: k += hashlib.sha1(s.encode()).hexdigest()[4:7].upper()      # so many floors that four signs are too few to tell them apart
    if k not in MADE:
        src = inspect.getsourcefile(f); src not in STAMP and STAMP.update({src: stamp(src)}); box = STORE/f'{k}-{STAMP[src]}.pkl'
        if box.exists(): m = pickle.loads(box.read_bytes())
        else:
            m = f(**kw)
            if wet is not None: drown(m, wet, tide)
            if dry and 'XanSlab' in m.parts: m.parts['XanDry'] = m.parts.pop('XanSlab')
            if dry: m.parts.pop('XanMoss', None)
            STORE.mkdir(parents=True, exist_ok=True); box.with_suffix(f'.{os.getpid()}').write_bytes(pickle.dumps(m)); box.with_suffix(f'.{os.getpid()}').replace(box)
        m.said = s; MADE[k] = m
    assert MADE[k].said == s, k
    return k, MADE[k]


class Place:
    def __init__(self, name, water=None, sky=False):
        self.name, self.water, self.sky = name, water, sky; self.refs, self.doors, self.fires, self.lights, self.plants, self.waters = [], [], [], [], [], []; self.moving, self.falling = [], []; self.zones, self.uses, self.reserves, self.info, self.spots = [], [], [], {}, []; self.sill = True; self.lived = False      # lived: a room with a fire kept in it, whose stone is dry

    def put(self, f, at=(0, 0, 0), yaw=0., fire=True, tag=None, dry=False, as_=None, role='top', **kw):
        """Stands a piece. Where the water of the place reaches it, it is the drowned one."""
        if f is outside.paving and abs(yaw) < 1e-6: kw.setdefault('lay', (round(float(at[0]) % 4, 2), round(float(at[1]) % 4, 2)))      # floors that meet share one net of joints
        at = np.asarray(at, float); wet = None if self.water is None or dry or at[2] > self.water+.6 else self.water-at[2]; k, m = piece(f, kw, wet, dry=getattr(self, 'lived', False)); self.refs.append((k, tuple(np.round(at, 4)), float(yaw), 1., tag or self.name))
        if getattr(m, 'fire', None) and fire:
            kind, p, w = m.fire; c, s = math.cos(yaw), math.sin(yaw); self.fires.append(dict(id=f'{self.name}-fire-{len(self.fires)+1}', kind=kind, at=[round(float(v), 3) for v in (at[0]+c*p[0]-s*p[1], at[1]+s*p[0]+c*p[1], at[2]+p[2])], width=round(w, 2), light=True, fixture=k)); self.reserves.append(dict(id=f'light-{len(self.fires)}', role='light', position=[*self.fires[-1]['at'], round((yaw+math.pi) % math.tau, 4)], extent=[round(w, 2), round(w, 2), .4], built=True))
        if as_: self.reserve(as_, at, yaw, m, role)
        return m

    def item(self, kind, at, yaw=0., k=1.):
        """One of the kit's own small things, standing where it is put: a player takes it (kits/xanmeer-ruin/items.json)."""
        self.put(carved.little, at, yaw, kind=kind, k=k, tag=f'item:xanmeer-ruin:{kind}')

    def stepped(self, id, at, yaw, w):
        """An offering shelf of two steps, with a place for goods on each: the upper `id`, the lower `id`-low."""
        self.put(relics.offering_shelf, at, yaw, w=w); c, s = math.cos(yaw), math.sin(yaw)
        for n, y, z in ((id, -.18, .84), (id+'-low', -.54, .42)): self.reserve(n, (at[0]-s*y, at[1]+c*y, at[2]), yaw, extent=[w-.08, .33, z])

    def reserve(self, id, at, yaw, m=None, role='top', extent=None):
        """Something built that goods lie on, or a spot kept for one thing. Its front is its own -y."""
        c, s = math.cos(yaw), math.sin(yaw)
        if getattr(m, 'berth', None): bx, by, bz, bl, bd = m.berth; extent = [bl, bd, 1.2]; at = (at[0]+c*bx-s*by, at[1]+s*bx+c*by, at[2]+bz)
        elif m is not None: P = np.concatenate([r[0].reshape(-1, 3) for q in m.parts.values() for r in q]); lo, hi = P.min(0), P.max(0); mid = (lo+hi)/2; extent = [*(hi-lo)[:2], getattr(m, 'top', hi[2])]; at = (at[0]+c*mid[0]-s*mid[1], at[1]+s*mid[0]+c*mid[1], at[2])
        if m is not None and getattr(m, 'boards', None) and id == 'shelf-1' and extent[1] > .40: return self.two_rows(id, at, yaw, extent[0], m.boards)
        for i, z in enumerate(getattr(m, 'boards', ())[:-1]): self.reserves.append(dict(id=f'{id}-low{i}', role=role, position=[*np.round(at, 3).tolist(), round((yaw+math.pi) % math.tau, 4)], extent=np.round([*extent[:2], z], 3).tolist(), built=True))      # a row of goods for each board under the top one
        self.reserves.append(dict(id=id, role=role, position=[*np.round(at, 3).tolist(), round((yaw+math.pi) % math.tau, 4)], extent=np.round(extent, 3).tolist(), built=role == 'top'))

    def two_rows(self, id, at, yaw, w, boards, tops=None):
        """A deep shelf takes two rows of goods: the tall at the back (`id`), the small before them (`id`f), on every board."""
        c, s = math.cos(yaw), math.sin(yaw); n = len(boards)
        for i, z in enumerate(boards):
            for q, y, d in (('', .095, .24), ('f', -.125, .18)): self.reserves.append(dict(id=(id if i == n-1 else f'{id}-low{i}')+q, role='top', position=[*np.round((at[0]-s*y, at[1]+c*y, at[2]), 3).tolist(), round((yaw+math.pi) % math.tau, 4)], extent=np.round([(tops or w) if i == n-1 else w, d, z], 3).tolist(), built=True))

    def zone(self, name, lo, hi, high=3.): self.zones.append(dict(zone=name, lo=[round(float(v), 3) for v in lo], hi=[*[round(float(v), 3) for v in hi[:2]], round(lo[2]+high, 3)], headroom=high))

    def use(self, name, at, size, *serves): self.uses.append(dict(use=name, at=[round(float(v), 3) for v in at], size=list(size), serves=list(serves)))

    def wall(self, a, b, z=0., h=3.66, **kw):
        """An inner wall from a to b, looking to the right of the way it runs."""
        d = np.subtract(b, a); L = float(np.hypot(*d)); y = math.atan2(d[1], d[0]); u = d/L; n = np.array([-u[1], u[0]])
        for x, sill, w, hh, deep, *_ in kw.get('niches', ()): self.reserve(f'niche-{sum(r["id"].startswith("niche") for r in self.reserves)+1}', (*(np.array(a)+u*x+n*deep/2), z+sill-.10), y, extent=[w-.08, deep-.06, .10])
        return self.put(inside.wall, (*a, z), y, L=round(L, 4), h=h, **kw)

    def chamber(self, *a, at=(0, 0), **kw):
        for key, f, args, p, yaw in inside.chamber(*a, **kw): self.wall((p[0]+at[0], p[1]+at[1]), (p[0]+at[0]+math.cos(yaw)*args['L'], p[1]+at[1]+math.sin(yaw)*args['L']), p[2], **{k: v for k, v in args.items() if k != 'L'}) if f is inside.wall else self.put(f, (p[0]+at[0], p[1]+at[1], p[2]), yaw, **args)

    def door(self, slot, at, yaw, says, base='Leaf', kind='entry', clear=(1.24, 2.36), arrival=1.25, opens=0., leaf=outside.leaf):
        """A door in a wall that looks along yaw (its front, -y, is the side it is seen from). Its leaf hangs in the wall."""
        c, s = math.cos(yaw), math.sin(yaw); out = np.array([s, -c]); w = outside.LEAF[0]; h = np.array(at[:2])-np.array([c, s])*w/2-out*.30
        self.doors.append(dict(slot=slot, base=base, kind=kind, leaves=1, at=[float(v) for v in at], yaw=yaw, says=says, clear=list(clear), hinge=[*np.round(h, 4).tolist(), at[2]+.02], arrival=[*np.round(np.array(at[:2])+out*arrival, 3).tolist(), at[2]], opens=opens))
        k, _ = piece(leaf, {}); self.doors[-1]["model"] = k; self.refs.append((k, (*np.round(h, 4).tolist(), at[2]+.02), yaw+opens, 1., 'door:'+slot)); self.put(outside.paving, (*(np.array(at[:2])-np.array([c, s])*.80-out*.55), at[2]-.006), yaw, w=1.6, d=.62, seed=3) if at[2] > -50 and self.sill else None

    @property
    def pieces(self): return {k: MADE[k] for k in {r[0] for r in self.refs}}

    def solids(self):
        """(middle, size, turn) of everything that stops a foot, for the furnishing check: boxes, treads, and a box about each small convex solid."""
        out = []
        for k, at, yaw, _, tag in self.refs:
            if tag.startswith('door:'): continue
            m = MADE[k]; c, s = math.cos(yaw), math.sin(yaw); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); steps = getattr(m, 'steps', None)
            for b in [*m.boxes, *(steps or [])]: a = b[6]; Q = R @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); out.append((R @ np.array(b[:3])+at, b[3:6], Q))
            if steps is None:
                for h in m.hulls: lo, hi = np.min(h, 0), np.max(h, 0); out.append((R @ ((lo+hi)/2)+at, hi-lo, R))
        return out

    def top(self, x, y, below=99.):
        """How high the highest stone under (x, y) is: where a thing laid there comes to rest."""
        T = self.triangles(('XanLeaf', 'XanMoss', 'XanFibre')); a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]); ok = abs(d) > 1e-9; a, b, c, d = a[ok], b[ok], c[ok], d[ok]
        u = ((b[:, 1]-c[:, 1])*(x-c[:, 0])+(c[:, 0]-b[:, 0])*(y-c[:, 1]))/d; v = ((c[:, 1]-a[:, 1])*(x-c[:, 0])+(a[:, 0]-c[:, 0])*(y-c[:, 1]))/d; k = (u >= 0) & (v >= 0) & (u+v <= 1); z = u*a[:, 2]+v*b[:, 2]+(1-u-v)*c[:, 2]; z = z[k & (z < below)]; return float(z.max()) if len(z) else 0.

    def hook(self, x, y, top):
        """The plate and chain of a lamp whose ring is at `top`: as long as the ceiling over it asks."""
        T = self.triangles(); a, b, c = T[:, 0], T[:, 1], T[:, 2]; e = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]); k = abs(e) > 1e-9; a, b, c, e = a[k], b[k], c[k], e[k]; u = ((b[:, 1]-c[:, 1])*(x-c[:, 0])+(c[:, 0]-b[:, 0])*(y-c[:, 1]))/e; v = ((c[:, 1]-a[:, 1])*(x-c[:, 0])+(a[:, 0]-c[:, 0])*(y-c[:, 1]))/e; k = (u >= 0) & (v >= 0) & (u+v <= 1); z = (u*a[:, 2]+v*b[:, 2]+(1-u-v)*c[:, 2])[k]; z = z[z > top+.01]
        if len(z): import fittings; self.put(fittings.lamp_hook, (x, y, round(top, 3)), 0., L=round(float(z.min())-top+.004, 3))

    def heap(self, x, y, w, d, n, big=.9, seed=1, below=99., way=(), slack=.3):
        """Fallen blocks, each laid on what lies under it at that spot, the largest first: none hangs. below: nothing above this height bears one; way: points that stay clear for feet."""
        r = np.random.default_rng(seed); under = self.triangles(('XanLeaf', 'XanMoss', 'XanFibre', 'XanRoot'))
        def drop(px, py, T):
            a, b, c = T[:, 0], T[:, 1], T[:, 2]; e = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]); k = abs(e) > 1e-9; a, b, c, e = a[k], b[k], c[k], e[k]; u = ((b[:, 1]-c[:, 1])*(px-c[:, 0])+(c[:, 0]-b[:, 0])*(py-c[:, 1]))/e; v = ((c[:, 1]-a[:, 1])*(px-c[:, 0])+(a[:, 0]-c[:, 0])*(py-c[:, 1]))/e; k = (u >= 0) & (v >= 0) & (u+v <= 1); z = (u*a[:, 2]+v*b[:, 2]+(1-u-v)*c[:, 2])[k]; z = z[z < below]; return float(z.max()) if len(z) else None
        for i in range(n):
            s = big*(1.05-.6*i/max(n-1, 1)); a, q = r.uniform(0, math.tau), r.random()**.6; px, py = x+q*w/2*math.cos(a), y+q*d/2*math.sin(a); Z = [z for z in (drop(px+ox*s, py+oy*s, under) for ox, oy in ((0, 0), (.3, 0), (-.3, 0), (0, .25), (0, -.25))) if z is not None]
            if len(Z) < 4 or max(Z)-min(Z) > slack*s+.05 or any(math.hypot(px-wx, py-wy) < .75+.7*s for wx, wy in way): continue
            self.put(ruins.fallen, (px, py, round(float(np.median(Z)), 3)), float(r.uniform(0, math.tau)), size=round(s, 2), seed=int(r.integers(1, 7))); k, at, yaw = self.refs[-1][:3]; c, s_ = math.cos(yaw), math.sin(yaw); M = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]]); under = np.concatenate([under, *[row[0].reshape(-1, 3, 3) @ M.T+at for rows in MADE[k].parts.values() for row in rows]])

    def triangles(self, skip=()):
        T = []
        for k, at, yaw, _, tag in self.refs:
            c, s = math.cos(yaw), math.sin(yaw); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); T += [r[0].reshape(-1, 3) @ R.T+at for mat, rows in MADE[k].parts.items() if mat not in skip for r in rows]
        return np.concatenate(T).reshape(-1, 3, 3)


def seam(P, a, b, z, n=4, seed=1, tall=(.45, .8), kinds=('fern', 'fern', 'leafy'), off=.0):
    """What has seeded itself in the joint at the foot of a wall, in clumps, from a to b."""
    from lite.plants import KINDS
    r = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); c = np.sort(r.uniform(0, 1, max(1, n//2)))
    for i in range(n):
        t = np.clip(c[i % len(c)]+r.normal(0, .03), .01, .99); k = kinds[r.integers(len(kinds))]; q = KINDS[k]['least']; most = 1.45/KINDS[k]['spread']; p = a+(b-a)*t; P.plants.append(dict(id=f'{P.name}-seam-{len(P.plants)+1}', kind=k, at=[round(p[0], 2), round(p[1]+r.uniform(-.06, .06), 2), round(z, 2)], tall=round(max(q, min(most, r.uniform(*tall))), 2), wide=.9, fixture='joint', why='it seeded itself where the paving meets the wall'))


def jungle(P, land, lo, hi, keep, wet=.3, tries=1500, seed=5, trees=.34, belt=6.):
    """The forest round a place: high trees, palms and bananas in a belt, broad leaves and ferns under them. keep(x, y) gives metres from what must stay clear; under 0 nothing grows, and no tree nearer than `belt`."""
    r = np.random.default_rng(seed); T = []
    for _ in range(tries):
        x, y = r.uniform(lo[0], hi[0]), r.uniform(lo[1], hi[1]); g = float(land(np.array(x), np.array(y))); d = keep(x, y)
        if g < wet or d < 0: continue
        big = d > belt and r.random() < trees; k = r.choice(['tree', 'tree', 'tree', 'tallpalm', 'banana']) if big else r.choice(['fern', 'fern', 'leafy', 'leafy', 'shrub', 'palm', 'flowering'], p=[.24, .16, .2, .14, .12, .1, .04])
        if big:
            if any((x-a)**2+(y-b)**2 < (3.3 if k != 'tree' else 4.2)**2 for a, b in T): continue
            T.append((x, y))
        q = dict(tree=(9.5, 13), tallpalm=(9, 16), banana=(4.4, 6.5), fern=(.6, 1.3), leafy=(.9, 2.1), shrub=(.8, 2.0), palm=(1.4, 2.6), flowering=(.8, 1.8))[k]; P.plants.append(dict(id=f'{P.name}-plant-{len(P.plants)+1}', kind=str(k), at=[round(x, 2), round(y, 2), round(g-.05, 2)], tall=round(r.uniform(*q), 2)))


def runs(n):
    """n modules as runs of 4, 3, 2 and 1."""
    out = []
    while n > 0: k = 4 if n >= 4 and n != 5 and n != 6 else min(3, n); out.append(k); n -= k
    return out


def pyramid(P, sizes, z0, h=2.44, who='old', state='worn', broken=(), at=(0, 0), seed=1, band='fret', top=True, skip=()):
    """Square steps one on another, each (wide, deep) in modules, the lowest standing on z0. broken: (step, side, run) that have fallen in; sides 0 front, 1 right, 2 back, 3 left. Returns the height of the top."""
    for t, (w, d) in enumerate(sizes):
        z = z0+t*h; mark = band[t % len(band)] if isinstance(band, tuple) else band; nxt = sizes[t+1] if t+1 < len(sizes) else None
        for s in range(4):
            a, n = s*math.pi/2, (w if s % 2 == 0 else d); half = (d if s % 2 == 0 else w)/2; c, q = math.cos(a), math.sin(a); X = lambda x, y: (at[0]+(c*x-q*y)*U, at[1]+(q*x+c*y)*U)
            P.put(outside.tier, (*X(n/2-1, -half), z), a, L=round(U, 4), h=h, corner='out', who=who, state=state, band=mark, seed=1+(s+t) % 2); x = -n/2+1
            deep = half-(nxt[1] if s % 2 == 0 else nxt[0])/2 if nxt else 0
            for i, r in enumerate(runs(n-2)):
                fell = (t, s, i) in broken; p = (*X(x, -half), z)
                if (t, s, i) in skip: pass
                elif fell: P.put(ruins.breach, p, a, L=round(r*U, 4), h=h, who=who, seed=1+(i+s) % 3)
                else: P.put(outside.tier, p, a, L=round(r*U, 4), h=h, who=who, state=state, band=mark, seed=1+(i+s+t) % 2)
                if deep: o = 1.75/U if fell else .18; P.put(outside.paving, (*X(x, -half+o), z+h-.02), a, w=round(r*U, 4), d=round((deep+.12-o)*U, 4), seed=1+i % 2)
                if deep and not fell: P.put(outside.paving, (*X(x, -half+.03), z+h-.10), a, w=round(r*U, 4), d=.9, seed=2)      # under the joint of coping and floor
                x += r
            if deep: P.put(outside.paving, (*X(n/2-1, -half+.18), z+h-.02), a, w=round(.86*U, 4), d=round((deep+.12-.18)*U, 4), seed=3); P.put(outside.paving, (*X(-n/2+.14, -half+.18), z+h-.022), a, w=round(.86*U, 4), d=round((deep-.06)*U, 4), seed=4)
    if top: w, d = sizes[-1]; P.put(outside.paving, (at[0]-(w/2-.18)*U, at[1]-(d/2-.18)*U, z0+len(sizes)*h-.02), 0., w=round((w-.36)*U, 4), d=round((d-.36)*U, 4))
    return z0+len(sizes)*h


def ground(f, lo, hi, step=1.5):
    """The land as a skin for the pictures, and as heights for the intake: f(x, y) gives metres."""
    X, Y = np.meshgrid(np.arange(lo[0], hi[0]+.1, step), np.arange(lo[1], hi[1]+.1, step)); Z = f(X, Y); m = Mesh(); from stones import noise
    P = np.stack([X, Y, Z], -1); wet = np.clip((Z+.1)/.8, 0, 1)[..., None]; C = (np.array([.42, .40, .27])*(1-wet)+np.array([.50, .60, .26])*wet)*(1+.22*noise(P, .8).reshape(X.shape)[..., None]+.12*noise(P, 3.1).reshape(X.shape)[..., None]); m.grid('ground', P, np.stack([X/4, Y/4], -1), np.clip(C, 0, 1)); return m
