"""Paths, and what a scene is: pieces placed on one ground."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/'kits/red-clay-mound'), str(HERE.parents[1]/'kits/core')]
import numpy as np  # noqa: E402
from lite.mesh import Mesh  # noqa: E402

DEG = math.pi/180


class Scene:
    """pieces {key: Mesh}; refs (key, (x, y, z), turn, scale); fires, doors, lamps, waters in the scene's own metres. at: where its middle lies on the one ground."""
    def __init__(self, id, at): self.id, self.at, self.pieces, self.refs, self.fires, self.doors, self.waters, self.lights, self.plants, self.soil = id, np.asarray(at, float), {}, [], [], [], [], [], [], 'RcTrodden'

    def put(self, key, mesh=None, at=(0, 0, 0), yaw=0., scale=1.):
        if mesh is not None and key not in self.pieces: self.pieces[key] = mesh
        self.refs.append((key, tuple(float(v) for v in at), float(yaw), float(scale))); return self

    def grow(self, kind, tall, *at, seed=0):
        """What grows from earth (docs/plant-kit.md): a row each, the game's own plants."""
        from lite.plants import KINDS
        kind = 'leafy' if kind == 'grass' else kind; lo, hi = KINDS[kind]['least'], KINDS[kind]['most']          # stiff marsh leaves stand for the game's own grass
        for x, y, *p in at: g = np.random.default_rng([seed, len(self.plants)]); self.plants.append(dict(kind=kind, at=[round(float(x), 2), round(float(y), 2), round(float(p[0] if p else self.ground(np.float64(x), np.float64(y))), 2)], tall=round(float(np.clip(tall*g.uniform(.8, 1.25), lo, hi)), 2), turn=round(float(g.uniform(0, math.tau)), 3), id=f'{self.id}-{len(self.plants)}'))
        return self

    def yard(self, key, ground, c, rx, ry, turn=0., seed=0, *a, tufts=1., **k):
        """A trodden floor (earth.apron) and the ragged growth along its edge, where feet stop and the marsh begins: never where a way crosses it or a thing stands."""
        import earth
        import clay
        self.put(key, earth.apron(ground, c, rx, ry, turn, seed, *a, **k)); g = np.random.default_rng(seed+900); co, si = math.cos(turn), math.sin(turn); stands = np.array([r[1][:2] for r in self.refs if r[1] != (0., 0., 0.)] or [(1e3, 1e3)])
        for _ in range(int(tufts*math.pi*(rx+ry)*2.4)):
            q, r = g.uniform(0, math.tau), g.normal(1.0, .055); u, v = rx*r*math.cos(q), ry*r*math.sin(q); p = np.array([c[0]+u*co-v*si, c[1]+u*si+v*co])
            if np.hypot(*(stands-p).T).min() < 1.0 or any(clay._line(np.column_stack((np.asarray(L, float)[:, :2], np.zeros(len(L)))), np.array([[*p, 0.]], 'f4'))[0][0] < w/2+.25 for L, w in k.get('ways', ())): continue
            kind = ('grass', 'grass', 'fern', 'reed')[int(g.choice(4, p=(.45, .25, .18, .12)))]; kind = 'grass' if kind == 'reed' else kind; self.grow(kind, .42 if kind == 'grass' else .55, p, seed=seed)
        return self

    def grove(self, r0, r1, n, seed=0, free=(), wet=-1.6, open_=.22, under=2.2, sun=None):
        """The swamp round a scene: trees from r0 to r1 metres out, none in what its views look across, ferns and bushes at their feet."""
        g = np.random.default_rng(seed); V = [(np.asarray(e, float)[:2], np.asarray(t, float)[:2]) for e, t, *_ in self.views.values()]; got = []
        for _ in range(n*30):
            if len(got) >= n: break
            a, r = g.uniform(0, math.tau), math.sqrt(g.uniform(r0*r0, r1*r1)); p = np.array([r*math.cos(a), r*math.sin(a)]); z = float(self.ground(*p.astype(np.float64)))
            if sun is not None and abs((a-math.radians(90-sun)+math.pi) % math.tau-math.pi) < .42: continue
            if z < wet or any(np.hypot(*(p-q)) < 3.4 for q in got) or any(np.hypot(p[0]-x, p[1]-y) < q for x, y, q in free): continue
            if any((lambda d, L: (lambda t, e: -3 < t < L+4 and e < 2.6+max(t, 0)*open_)((p-e_) @ d/L, abs(np.cross(np.r_[d/L, 0], np.r_[p-e_, 0])[2])))(t_-e_, np.hypot(*(t_-e_))) for e_, t_ in V): continue
            got.append(p); self.grow('tree' if g.random() < .72 else 'slim', 13.5, p, seed=seed)
            for _ in range(int(g.poisson(under))): q = p+g.normal(size=2)*1.7; self.ground(*q) > wet+1.0 and self.grow(('fern', 'fern', 'leafy', 'shrub')[int(g.integers(4))], 1.0, q, seed=seed)
        return self

    def meadow(self, r0, r1, n, seed=0, free=(), wet=-.55, kinds=('grass', 'grass', 'grass', 'fern', 'leafy'), tall=.62):
        """Marsh growth between the trees and the trodden ground: tufts in drifts, none where people work."""
        g = np.random.default_rng(seed+500)
        for _ in range(n):
            a, r = g.uniform(0, math.tau), math.sqrt(g.uniform(r0*r0, r1*r1)); p = np.array([r*math.cos(a), r*math.sin(a)])
            if any(np.hypot(p[0]-x, p[1]-y) < q for x, y, q in free): continue
            for _ in range(5):
                q = p+g.normal(size=2)*1.1
                if self.ground(*q) > wet and not any(np.hypot(q[0]-x, q[1]-y) < z for x, y, z in free): self.grow(kinds[int(g.integers(len(kinds)))], tall, q, seed=seed)
        return self

    def site(self, s, *a, **k):
        for key, m in s.finish(*a, **k).items(): self.put(key, m)
        self.fires += s.fires; self.doors += s.doors
        for d in s.doors: self.put(d['key'], None, d['at'], d['yaw'])
        return self

    def part(self, name, seed, tris, make, h=.10, **k):
        """One thing with a body of its own, fine where hands and eyes come near: make(site)."""
        import earth
        s = earth.Site(name, seed, **k); made = make(s); s.made = made; return self.site(s, tris, h=h)

    def small(self, key, m, *places, tint=None):
        """A loose-standing piece, weathered and shaded once, wherever it stands: (x, y, z, turn)."""
        import stock
        from lite import shade, weather
        if key not in self.pieces: weather.apply(m, stock.HOT, stock.KIND, foot=0.); shade.place({'m': m}, [('m', (0, 0, 0), 0., 1.)], reach=2.); self.pieces[key] = m
        import takes          # what lies on it stands beside it as things of their own, each placed
        for x, y, z, a in places:
            self.put(key, None, (x, y, z), a); co, si = math.cos(a), math.sin(a)
            for k_, p, t, s in getattr(m, 'take', ()): self.pieces.setdefault(k_, takes.made(k_)); self.put(k_, None, (x+p[0]*co-p[1]*si, y+p[0]*si+p[1]*co, z+p[2]), a+t, s)
        return self
