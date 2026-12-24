"""Stretches of country made of the pieces alone: the proof that they join, the pictures in each kit's `use.md`, and its draft.

    python cities/rocks/stretch.py rocks-mesa [view ...] [--big]       pictures in work/rk/shots

`Land` sets pieces end to end from their `ends`, a level on a level, and lays ground to them: the ground is what a place gives.
Every country has the same three stretches, each with what is its own: `edge` (its great cliff), `foot` (a low cliff with the way up,
the hollow and what stands alone before it) and `bank` (water, its banks, what people built to hold them).
"""
import sys
from math import cos, pi, radians, sin
import numpy as np
import kit, parts, scene
from scene import _noise
sys.path.append(str(scene.ROOT / 'tools'))
import handover


def soft(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


class Land:
    def __init__(self, country, seed=4, base=None):
        self.country = country; self.kind = kit.countries.KINDS[country]; self.names = kit.names(country); self.P = {}; self.refs = []; self.levels = []; self.g = np.random.default_rng(seed); self.base = base or (lambda X, Y, d: 0 * X); self.view = []; self.loose = {}

    def need(self, *names):
        new = [n for n in names if n not in self.P]
        if new: self.P.update(kit.pieces(self.country, new))
        return self

    def put(self, k, x, y, z, yaw=0., scale=1.): self.need(k); self.refs.append((k, (float(x), float(y), float(z)), float(yaw), float(scale))); return self

    def line(self, k, x, y, z, yaw):
        """Points along the face of a piece as it stands: x, y, its way out, how high its top is there, how far in the ground behind it may rise."""
        m = self.P[k]; b = m.ends[1]; c, s = cos(yaw), sin(yaw); prof = np.array(m.prof); L = m.length; n = max(6, int(L / .3)); t = np.linspace(0, 1, n); H = np.interp(t * L, prof[:, 0], prof[:, 1]); a = b[2]
        if abs(a) > .01: r = np.hypot(b[0], b[1]) / (2 * abs(sin(a / 2))) * np.sign(a); u, v, h = r * np.sin(t * a), r * (1 - np.cos(t * a)), t * a
        else: u, v, h = t * b[0], t * 0, t * 0
        deep = np.full(n, m.set_back) if hasattr(m, 'set_back') else np.full(n, float(np.clip(getattr(m, 'pit', 0) + .4, 1., 2.2))) if not hasattr(m, 'deep') else 1. + m.deep * soft((1 - np.abs(2 * t - 1)) * 2.2); return np.stack((x + u * c - v * s, y + u * s + v * c, yaw + h, z + H, deep), 1)

    def chain(self, names, x=0., y=0., z=0., yaw=0.):
        """names: piece keys, or numbers (degrees turned at that joint), or (metres,) left open. Gives [(key, x, y, z, yaw)]."""
        self.need(*[k for k in names if isinstance(k, str)]); out, S = [], []; dies = lambda k: k.startswith('Bank') and k[4].isdigit(); was = None
        for k in names:
            if isinstance(k, tuple): x, y = x + k[0] * cos(yaw), y + k[0] * sin(yaw); continue
            if not isinstance(k, str): yaw += radians(k); continue
            if was and (dies(k) or dies(was)): l = DIES + .65 * any(q.endswith('30') for q in (k, was) if dies(q)); x, y = x - l * cos(yaw), y - l * sin(yaw)      # the end of a bank that dies away goes into its neighbour, or a cleft of turf stands open between them
            was = k
            b = self.P[k].ends[1]; c, s = cos(yaw), sin(yaw); e = (.80 if k.endswith('30') else .12) * dies(k) * (len(names) > 1); out.append((k, x - e * s, y + e * c, z, yaw)); S.append(self.line(k, x - e * s, y + e * c, z, yaw));      # and a little behind it, so that its turf comes down inside it
            x, y = x + b[0] * c - b[1] * s, y + b[0] * s + b[1] * c; yaw += b[2]
        self.levels.append(np.concatenate(S)); self.refs += [(k, (a, b, h), t, 1.) for k, a, b, h, t in out]; return out

    def on(self, chain, swap, high, keep=True):
        """The next level: `swap` lists, piece by piece of the chain, what stands on it: a key, None, or [(key, metres along), ...]."""
        self.need(*[n for v in swap for n in ([v] if isinstance(v, str) else [q[0] for q in v or []])]); out, S = [], []
        for (k, x, y, z, yaw), v in zip(chain, swap):
            m = self.P[k]; h = m.ends[1][2] / 2; d = m.up / cos(h); a = yaw + h
            for n, at in ([(v, 0)] if isinstance(v, str) else v or []):
                if getattr(self.P[n], 'wrap', False): r = (n, x - m.up * sin(yaw), y + m.up * cos(yaw), z + high, yaw); out.append(r); continue
                r = (n, x - d * sin(a) + at * cos(yaw), y + d * cos(a) + at * sin(yaw), z + high, yaw); out.append(r)
                if keep: S.append(self.line(*r))
        if S: self.levels.append(np.concatenate(S))
        self.refs += [(k, (a, b, h), t, 1.) for k, a, b, h, t in out]; return out

    def stand(self, n):
        """Where the n-th sample of the first line is: for a camera."""
        return self.levels[0][n]

    def height(self, X, Y):
        """The lie of the land. Where a face dies away the land behind it does not: it comes down past the end in a slope of its own, long where the face was high."""
        from scipy.spatial import cKDTree
        from scipy.ndimage import maximum_filter1d
        X, Y = np.asarray(X, float), np.asarray(Y, float); q = np.stack((X, Y), -1); D = np.full(X.shape, -1e9); best = np.full(X.shape, 1e9); n = _noise(np.stack((X, Y, 0 * X), -1), 31, 9., 3); up = []
        for i, L in enumerate(self.levels):
            r, j = cKDTree(L[:, :2]).query(q); d = -(X - L[j, 0]) * np.sin(L[j, 2]) + (Y - L[j, 1]) * np.cos(L[j, 2]); past = np.abs((X - L[j, 0]) * np.cos(L[j, 2]) + (Y - L[j, 1]) * np.sin(L[j, 2])) * ((j == 0) | (j == len(L) - 1)); d = d + n * 2.2 * soft((past - 1) / 8.)
            full = maximum_filter1d(L[:, 3], 41, mode='nearest'); wide = .5 + 3. * np.clip(full - L[:, 3], 0, 9)[j] + 3. * np.clip(full[j], 0, 9) * soft(past / 5.) * (full[j] > -90); D = np.where(r < best, d, D); best = np.minimum(best, r); up.append((full[j], (d - L[j, 4]) / wide * (1 + .25 * n * (wide > 2)), .14 * soft((d - L[j, 4] - .3 - .2 * n) / .5)))
        f = self.base(X, Y, D)
        for h, k, over in up: f = np.maximum(f, f + (h - .06 + over - f) * soft(k)) if h.max() > -90 else f
        return f + 0 * X, D

    def at(self, x, y): return float(self.height(np.array([[x]]), np.array([[y]]))[0][0, 0])

    def foot(self, k, ref, along, out, turn=None, sink=.05, scale=1.):
        """Before a piece of the chain: metres along it and out from its line, on the ground there."""
        _, x, y, z, yaw = ref; X, Y = x + along * cos(yaw) + out * sin(yaw), y + along * sin(yaw) - out * cos(yaw); return self.put(k, X, Y, self.at(X, Y) - sink, yaw + (self.g.uniform(0, 6.28) if turn is None else turn), scale)

    def spot(self, ref, along, out): _, x, y, z, yaw = ref; return np.array((x + along * cos(yaw) + out * sin(yaw), y + along * sin(yaw) - out * cos(yaw)))

    def shot(self, name, eye, aim, up=1.8, look=0., lens=28, person=None):
        """A picture from `eye` to `aim` (x, y), `up` metres over the ground or water there."""
        self.view.append(dict(name=name, eye=(*eye, max(self.at(*eye), getattr(self, 'water', -99)) + up), aim=(*aim, look), lens=lens, size=(1200, 720), spp=8, man=person)); return self

    def strew(self, refs, out, gap=3.4, share=.8):
        """Small stones along the foot of a chain, thicker in some places than in others."""
        if 'Strew' not in self.names: return self
        for r in refs:
            self.need(r[0]); L = self.P[r[0]].length
            for a in np.arange(gap * .4, L, gap):
                if self.g.random() < share:
                    u, o = a + self.g.uniform(-.8, .8), self.g.uniform(*out); q = [self.at(*self.spot(r, u + i, o + j)) for i, j in ((0, 0), (1.2, 0), (-1.2, 0), (0, .8), (0, -.8))]
                    if max(q) - min(q) > .34: continue      # on a slope it would stand out of the ground
                    self.foot('Strew', r, u, o, r[4] * 0 + self.g.normal(0, .3), sink=.02 + q[0] - min(min(q), q[0]))
        return self

    def tideline(self, refs, gap=1.7, share=.75):
        """Stones washed out along the edge of the water, half in it."""
        if 'Strew' not in self.names: return self
        for r in refs:
            self.need(r[0]); L = self.P[r[0]].length
            for a in np.arange(gap * .4, L, gap):
                if self.g.random() > share: continue
                u = a + self.g.uniform(-.6, .6)
                for o in np.arange(.8, 7., .2):
                    if self.at(*self.spot(r, u, o)) < self.water + .02: self.foot('StrewWet' if 'StrewWet' in self.names else 'Strew', r, u, o - self.g.uniform(-.2, .7), r[4] * 0 + self.g.normal(0, .3), sink=.04, scale=self.g.uniform(.6, 1.)); break
        return self

    def strewn(self, r, n=14):
        """The same round a rock that stands alone."""
        if 'Strew' in self.names:
            for i in range(n): a = i * 6.28 / n + self.g.uniform(-.2, .2); q = r * self.g.uniform(.55, 1.05); x, y = q * cos(a), q * sin(a) * .9; self.put('Strew', x, y, self.at(x, y) - .02, self.g.uniform(0, 6))
        return self

    def ring(self, earth):
        """Round whatever stands alone the turf stops and the ground is trodden, wet or stony: so it stands in the ground and not on it."""
        spots = [(r[1][0], r[1][1], .5 * float(np.max(np.subtract(*self.P[r[0]].bounds()[::-1])[:2])) * r[3]) for r in self.refs if r[0] in self.P and not getattr(self.P[r[0]], 'length', 0) and self.P[r[0]].high > .25]
        def f(X, Y, Z, d):
            c, b = earth(X, Y, Z, d); s = np.array(EARTH[self.country]['soil']); n = _noise(np.stack((X, Y, 0 * X), -1), 27, 1.6, 3)
            b0 = b
            for x, y, r in spots: b = np.maximum(b, 1 - soft((np.hypot(X - x, Y - y) - r * .85 + .5 * n) / .8))
            wet = c.sum(-1, keepdims=True) * 0 + 1 if not hasattr(self, 'water') else (1 - .55 * soft((self.water + .22 + .10 * n - Z) / .16))[..., None]; b = np.maximum(b, 0); k = torn(np.stack((X, Y, 0 * X), -1), b); k = np.where(b > b0, k, 0); return blend(k, s * (1 + .22 * n)[..., None] * wet, c), np.maximum(k, b0)
        self.near = f

    def draw(self, pick=(), big=False, step=.33, earth=None):
        """earth(X, Y, Z, d) -> (colour, share of bare soil)."""
        E = np.concatenate(self.levels); R = np.array([r[1][:2] for r in self.refs]); lo, hi = np.minimum(E[:, :2].min(0), R.min(0)) - 26, np.maximum(E[:, :2].max(0), R.max(0)) + 26; made = {}
        def field(a, b, s, sink=0., hole=None):
            from scipy.ndimage import gaussian_filter
            from scipy.spatial import cKDTree
            away = cKDTree(E[:, :2])                # far from every face no ground is bare for its sake
            X, Y = np.meshgrid(np.arange(a[0], b[0] + s, s), np.arange(a[1], b[1] + s, s)); Z, d = self.height(X, Y); Z = Z - sink; r = away.query(np.stack((X, Y), -1))[0]; col, bare = earth(X, Y, Z, np.where((r > 25) & (np.abs(d) < 20), 20., d)); gy, gx = np.gradient(gaussian_filter(Z, .9 / s), s); fall = np.hypot(gx, gy); k = soft((fall - .85 + .5 * _noise(np.stack((X, Y, Z), -1), 41, 3.1, 3)) / .5) * (s < 5); k = np.where(k > bare, torn(np.stack((X, Y, Z), -1), k), 0.); col = blend(k, np.array(EARTH[self.country]['soil']) * .85, col); bare = np.maximum(k, bare)      # turf does not stay on what is too steep for it
            if hole is None: Z = Z - 1.1 * soft(1 - np.minimum(np.minimum(X - a[0], b[0] - X), np.minimum(Y - a[1], b[1] - Y)) / 16.)      # its rim goes gently down into the far land, or the sky shows between the two
            m = scene.Mesh(); P = np.stack((X, Y, Z), -1); uv = np.stack((X, Y), -1) / 3.; i = np.arange(X.size).reshape(X.shape); T = np.concatenate((np.stack((i[:-1, :-1], i[:-1, 1:], i[1:, 1:]), -1).reshape(-1, 3), np.stack((i[:-1, :-1], i[1:, 1:], i[1:, :-1]), -1).reshape(-1, 3))); p = P.reshape(-1, 3); n = np.zeros_like(p); f = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]); np.add.at(n, T.ravel(), np.repeat(f, 3, 0)); n /= np.linalg.norm(n, axis=1, keepdims=True); k = (bare.reshape(-1)[T].mean(1) > .5) & (s < 5); T, f, k = (T, f, k) if hole is None else (lambda o: (T[o], f[o], k[o]))(~((p[T].mean(1)[:, :2] > hole[0] + 17) & (p[T].mean(1)[:, :2] < hole[1] - 17)).all(1)); u = np.abs(f) / np.linalg.norm(f, axis=1, keepdims=True); steep = u[:, 2] < .72; tuv = uv.reshape(-1, 2)[T]; q = p[T]; tuv[steep] = np.where((u[:, 0] > u[:, 1])[:, None, None], q[..., [1, 2]], q[..., [0, 2]])[steep] / 3.      # a slope takes its sheet from the front
            for mat, q in (('ground', ~k), ('soil', k)):
                if q.any(): m._put(mat, p[T[q]], tuv[q], col.reshape(-1, 3)[T[q]], n[T[q]])
            return m.merged()
        self.ring(earth); earth = self.near; made['g'] = field(lo, hi, step); made['far'] = field(lo - 380, hi + 380, 8., .25, (lo, hi)); refs = [*self.refs, ('g', (0, 0, 0), 0, 1), ('far', (0, 0, 0), 0, 1)]
        if hasattr(self, 'water'): q = scene.Mesh(); a, b = lo - 380, hi + 380; q.quad('water', (a[0], a[1], self.water), (b[0], a[1], self.water), (b[0], b[1], self.water), (a[0], b[1], self.water)); made['w'] = q.merged(); refs.append(('w', (0, 0, 0), 0, 1))
        for k, (q, at, yaw) in self.loose.items(): made[k] = q; refs.append((k, at, yaw, 1))
        K = self.kind; g = np.random.default_rng(5)
        if K.turfed:                                    # the game's grass, for the picture only: on the turf of the pieces, and thinning out over the field behind them
            for k, at, yaw, s in list(refs):
                if k in self.P and getattr(self.P[k], 'turf', None) is not None and not k.startswith('Stack'):
                    if k + ' grass' not in made: made[k + ' grass'] = parts.tufts(K, self.P[k], np.random.default_rng(len(made)))
                    if made[k + ' grass'].count: refs.append((k + ' grass', at, yaw, s))
            L = E[g.integers(0, len(E), 5600)]; o = 1.6 + 16 * g.random(len(L)) ** 1.7; o[2600:] = -3 - 30 * g.random(len(L) - 2600); X = L[:, 0] - np.sin(L[:, 2]) * o + g.normal(0, .5, len(L)); Y = L[:, 1] + np.cos(L[:, 2]) * o + g.normal(0, .5, len(L)); Z, d = self.height(X[None], Y[None]); _, bare = earth(X[None], Y[None], Z, d); ok = (((d[0] > 1.2) & (Z[0] > L[:, 3] - .3) & (L[:, 3] > .8 * np.median(E[:, 3]))) | (d[0] < -2.5)) & (bare[0] < .2) & (Z[0] > getattr(self, 'water', -99) + .3); f = scene.Mesh(); parts.blades(K, f, np.stack((X, Y, Z[0]), 1)[ok], g)
            if f.count: made['grass'] = f; refs.append(('grass', (0, 0, 0), 0, 1))
        views = [dict(v) for v in self.view if not pick or v['name'] in pick]; made['man'] = scene.person()
        for v in views:
            man = v.pop('man')
            if man is not None: refs.append(('man', (*man, self.at(*man)), .6, 1))
            if big: v.update(size=(1500, 900), spp=12)
        scene.draw(f'{self.country}-{views[0]["name"]}', {**self.P, **made}, refs, views, skins={**kit.skins(), 'white': (1., (.72, .76, .76), 10, .3), 'water': (1., EARTH[self.country].get('water', (.012, .016, .010)), 90, .5)}, **EARTH[self.country].get('light', {}))


# what each country's ground is, in a picture: colour of turf and of soil, how much of it lies bare before the face, and the light there
EARTH = {
    'rocks-mesa': dict(turf=(.24, .29, .09), soil=(.84, .75, .60), bare=6.),
    'banks-mud': dict(turf=(.17, .24, .085), soil=(.20, .125, .092), bare=9., wet=.35, water=(.030, .024, .012)),
    'rocks-black-coast': dict(turf=(.20, .24, .12), soil=(.19, .215, .20), bare=14., water=(.010, .026, .026)),
    'banks-river': dict(turf=(.11, .165, .06), soil=(.15, .13, .105), bare=4., water=(.012, .009, .004)),
    'rocks-root-bank': dict(turf=(.062, .095, .03), soil=(.10, .085, .055), bare=5., light=dict(sun=(58, 190))),
    'rocks-red-clay': dict(turf=(.24, .24, .09), soil=(.62, .26, .14), bare=8., water=(.05, .05, .03)),
    'rocks-ridge': dict(turf=(.21, .23, .105), soil=(.40, .39, .35), bare=3.),
}
# what no other country has, and where it stands: stretch -> (piece, which of the chain, metres along, metres out, turn, sunk)
OWN = {
    'banks-mud': dict(bank04=[('Slick', 1, 6, 5.5, .2, .30), ('Drift', 2, 1.4, 1.1, .1, -.05), ('StrandedLow', 3, 5., 2., 0, .1), ('StrandedLow', 0, 6.5, 2.6, 1., .14), ('SlickSmall', -2, 3, 4.5, 1., .24), ('Drift', 1, 1, .9, .1, -.05), ('StrandedLow', -2, 6, 3., 0, .1)], bank08=[('Stranded', 1, 5, 3.4, 1., .1), ('SlickSmall', -2, 4, 4., .4, .25), ('Drift', -2, 1, .8, 0, -.05)], bank15=[('StrandedLow', 1, 2.2, 2.6, 0, .1), ('Stranded', -2, 5, 3.2, 2., .1), ('Slick', 5, 5, 6., 0, .32)]),
    'rocks-black-coast': dict(edge=[('Pillars', 1, 1, 9, .4, .2), ('SeaLedge', 4, 11, 4.5, .1, .25), ('Shingle', 7, 0, .4, 0, .0), ('Arch', 3, 1.5, 4., -1.2, .3)], foot=[('Shingle', 7, 4, .4, 0, 0.), ('Pillars', 0, 1, 8, 0, .1)]),
    'banks-river': dict(bank15=[('PointBar', 5, 4, 4.6, .15, .16), ('PointBarSmall', -2, 4, 3.6, -.2, .14), ('Sod', 1, 3., 1.5, .1, .05), ('Sod', -2, 3, 1.4, .3, .05)], bank08=[('Sod', 1, 6.5, 1.3, -.2, .1), ('Ford', 1, 5, 2., -1.25, .32), ('PointBarSmall', -2, 5, 3.6, .1, .14)]),
    'rocks-red-clay': dict(edge=[('Slump', 4, 6.5, .6, 0, .1), ('Pinnacles', 1, 2, 7, .3, .2)], foot=[('Mound', 0, 1.5, 9, 0, .1), ('Slump', 7, 9, .5, 0, .1), ('ClayArch', 0, 5, 5, .3, .3), ('Pinnacles', 4, 2, 9, 0, .2)]),
    'rocks-root-bank': dict(foot=[('RootArch', 7, 5, 6.5, .5, .1)], landmark=[]),
    'rocks-ridge': dict(foot=[('Tilted', 0, 1, 8, .2, .1)]),
}
SEA = {'rocks-black-coast': ('edge',)}               # stretches that stand in water


def match():
    """What turns the picture's own ground into the colour of the kits' turf, so that no edge shows where a piece ends and the land goes on."""
    from PIL import Image
    from sheets.cliff import ROWS
    g, c = (np.asarray(Image.open(kit.MAPS / f'{k}.png').convert('RGB'), float) / 255 for k in ('ground', 'cover')); p, q = ROWS['turf']; return ((c[int(p * len(c)) + 8:int(q * len(c)) - 8] ** 2.2).mean((0, 1)) / (g ** 2.2).mean((0, 1)))


def torn(P, b): return np.clip(b + .9 * b * (1 - b) * 2 * _noise(P, 24, 1.1, 3), 0, 1)


def blend(b, soil, turf): k = soft((b - .3) / .4)[..., None]; return soil * k + turf * (1 - k)


def earth(country, bare=None, water=None):
    e = dict(EARTH[country]); e['turf'] = np.array(kit.countries.KINDS[country].bank.turf) * match()
    def f(X, Y, Z, d):
        P = np.stack((X, Y, 0 * X), -1); n = _noise(P, 21, 7, 4); m = _noise(P, 22, 26, 3); b = soft((d + (e['bare'] if bare is None else bare) * (1 + .5 * n)) / 2.) * (d < (1.4 if water is not None else 5.)) * soft((1.7 - Z + .5 * n) / 1.)
        if water is not None: b = np.maximum(b, soft((water + e.get('wet', .5) + .15 * n - Z) / .2))
        b = torn(P, b); c = blend(b, np.array(e['soil']) * (1 + .18 * n)[..., None], np.array(e['turf']) * (1 + .22 * n + .22 * m)[..., None])
        if water is not None: q = _noise(P, 28, .9, 2); c = c * ((1 - .25 * soft((water + .30 - Z) / .3)) * (1 - .58 * soft((water + .085 + .035 * q - Z) / .035)) * (1 - .60 * soft((water + .035 + .018 * q - Z) / .02)))[..., None]       # damp to a hand over the water, and wet at it
        return np.clip(c, .02, 2.2), b
    return f


DIES = 1.15        # metres that `Bank4x..` and `Bank8x..` go into what stands beside them
AFLOAT = dict(Slick=.10, SlickSmall=.07, PointBar=.12, PointBarSmall=.08, Ford=.12, Landing=.18, SeaLedge=.45)       # what is set by the water's level: how deep its ground line lies under it


def own(L, c, s, A):
    for k, i, a, o, turn, sink in OWN.get(c, {}).get(s, ()): afloat(L, k, A[i], a, o, turn) if k in AFLOAT and hasattr(L, 'water') else L.foot(k, A[i], a, o, turn, sink)


def afloat(L, k, ref, a, o, turn): x, y = L.spot(ref, a, o); L.put(k, x, y, L.water - AFLOAT[k], ref[4] + turn)


def shore(depth=1.3): return lambda X, Y, d: .1 * _noise(np.stack((X, Y, 0 * X), -1), 6, 9, 3) * soft(-d / 3) - depth * soft((-d - 1.) / 22.) - .02 * np.clip(-d - 20, 0, 60)


rolling = lambda amp=.35, wave=16, seed=6: (lambda X, Y, d: amp * _noise(np.stack((X, Y, 0 * X), -1), seed, wave, 3) * soft((-d - 1.5) / 6) + .012 * np.clip(-d, 0, 60) * -1)


def edge(c):
    """The great cliff, 60 metres and more, two levels and a cap where the country has them."""
    sea = 'edge' in SEA.get(c, ()); L = Land(c, base=shore() if sea else rolling()); K = L.kind
    if sea: L.water = -.12
    A = L.chain(['EndLHigh', 'Run10High', 12, 'Run06High', 'OutHigh', 'Run16High', 'InHigh', 'Run10High' if K.stack else 'Run06High', -14, 'Run10High', 9, 'EndRHigh'])
    top = lambda B, runs: L.on(B, runs, 9.8, keep=False); cap = {'Run10High': [('Cap10', 0)], 'Run06High': [('Cap06', 0)], 'Run16High': [('Cap10', 0), ('Cap06', 10)], 'OutHigh': [('CapOut', 0)], 'InHigh': [('CapIn', 0)], 'Stack10': [('Cap10', 0)], 'Stack06': [('Cap06', 0)], 'Stack16': [('Cap06', 0), ('Cap10', 6)], 'StackOut': [('CapOut', 0)], 'StackIn': [('CapIn', 0)]}
    if K.stack:
        L.need('EndLHigh', 'EndRHigh', 'Run10High'); l = L.P['Run10High'].ends[1][0] - L.P['EndLHigh'].ends[1][0]        # the upper level begins and ends over the last whole runs of the lower
        B = L.on(A, [None, [('EndLHigh', l)], 'Stack06', 'StackOut', 'Stack16', 'StackIn', 'Stack10', [('EndRHigh', 0)], None], 10.)[1:-1]
    else: B = A
    if 'cap' in K.has:
        C = top(B, [cap.get(k[0]) for k in B]); a, z = C[0], C[-1]; L.need('CapEndL', 'CapEndR'); l = L.P['CapEndL'].ends[1][0]; r = L.P[z[0]].ends[1][0]
        l -= 3.; r -= 3.; L.put('CapEndL', a[1] - l * cos(a[4]), a[2] - l * sin(a[4]), a[3] - .12, a[4]); L.put('CapEndR', z[1] + r * cos(z[4]), z[2] + r * sin(z[4]), z[3] - .12, z[4])
    n = [k[0] for k in A]
    if 'foot' in K.has: L.foot('Scree10', A[1], 0, .2, 0); L.foot('Talus', A[4], 1.5, .3, 0); L.foot('Scree06', A[4], 9, .2, 0); L.foot('Fallen', A[6], -1, .5, 0); L.foot('Scree10', A[7], .5, .2, 0); L.foot('Scree06', A[0], 5, .1, 0)
    for k, i, a, o in (('Boulder50A', 4, 5, 8), ('Boulder25A', 4, 1, 6), ('Boulder25B', 4, 11, 5.5), ('Boulder12A', 1, 4, 6), ('Boulder12B', 4, 8, 10), ('Boulder05A', 4, 4, 11), ('Boulder05B', 4, 7, 6), ('Boulder12A', 7, 5, 7), ('Boulder50B', 7, 2, 9), ('Boulder05A', 7, 6, 6), ('Boulder05B', 1, 6, 5), ('Boulder25B', 0, 4, 7), ('Boulder12B', 8, 3, 5)): L.foot(k, A[i], a, o, sink=.12)
    L.strew(A[1:-1], (1.2, 4.)); L.strew(A[1:-1], (3.5, 8.), 6., .6); own(L, c, 'edge', A); mid = L.spot(A[4], 7, 0); n = np.array((sin(A[4][4]), -cos(A[4][4]))); f = np.array((cos(A[4][4]), sin(A[4][4]))); man = L.spot(A[4], 9.5, 7.5); tall = 21 if K.stack else 11
    L.shot(f'{c}-front', mid + n * 50 - f * 4, mid + f * 2, 3., tall * .42, 30, man); L.shot(f'{c}-near', man + n * 9 + f * 3, man - n * 8 - f * 2, 1.8, 3.6, 24, man); L.shot(f'{c}-far', mid + n * 200 - f * 30, mid, 6., tall * .5, 82); return L


def foot(c):
    """A low cliff: the way up it, the shelter under it, its two ends, and what stands alone before it."""
    L = Land(c, seed=7, base=rolling(.3, 13, 9)); K = L.kind; A = L.chain(['EndL', 'Run06', 8, 'StairCliff', -12, 'In', 'Run10', 'Hollow', 'Out', 'Run16', 6, 'EndR']); own(L, c, 'foot', A)
    L.foot('OutcropTall', A[7], 7, 11, sink=.5); L.foot('OutcropMid', A[0], 3, 10, sink=.45); L.foot('OutcropLow', A[2], 13, 7, sink=.3); L.foot('Ledge', A[4], -2, 7, sink=.2); L.foot('Shelf', A[7], 14, 6, sink=.3); L.foot('Talus', A[7], 1, .3, 0); L.foot('Fallen', A[4], 1, .4, 0)
    for k, i, a, o in (('Boulder25B', 2, 9, 6), ('Boulder12A', 5, 2, 6), ('Boulder05A', 5, 5, 7), ('Boulder12B', 7, 3, 7), ('Boulder25A', 0, 5, 5), ('Boulder05B', 2, 1, 7)): L.foot(k, A[i], a, o, sink=.1)
    L.strew(A, (.9, 3.)); L.strew(A, (3., 9.), 5., .5)
    s = A[2]; L.shot(f'{c}-stair', L.spot(s, -2.5, 11), L.spot(s, 4.6, 0), 2.2, 2.4, 24, L.spot(s, 1.4, 2.2)); h = A[5]; [L.foot('Strew', h, a, o, 0, scale=z) for a, o, z in ((3.6, -1.2, 1.), (6.4, -1.6, .8), (5., -2.3, 1.)) if 'Strew' in L.names]; L.shot(f'{c}-hollow', L.spot(h, 6, 14), L.spot(h, 4.6, 0), 1.7, 2., 24, L.spot(h, 5, 2.5)); r = A[7]; L.shot(f'{c}-right', L.spot(r, 12, 25), L.spot(r, 9, 0), 1.9, 2.4, 25, L.spot(r, 9, 4)); l = A[0]; L.shot(f'{c}-left', L.spot(l, 9, 22), L.spot(l, 5, 0), 1.9, 2., 25); return L


def bank(c, tag):
    """Water, and a bank of one height along it: it begins, runs on, turns, is held up and climbed, and dies away."""
    K = kit.countries.KINDS[c]; N = kit.names(c); has = lambda *q: [k + tag for k in q if k + tag in N]; first = [f'Bank8x{tag}']; last = [7, f'Bank4x{tag}']
    L = Land(c, seed=int(tag), base=lambda X, Y, d: -.55 * soft((-d - .2) / 4.) - .02 * np.clip(-d - 4, 0, 60) + .1 * _noise(np.stack((X, Y, 0 * X), -1), 5, 7, 3) * soft(-d / 3) + .07 * _noise(np.stack((X, Y, 0 * X), -1), 15, 1.7, 3) * soft((-d - .2) / 1.) + .1); L.water = .02
    A = L.chain([*first, f'BankOn{tag}', *has('StepsBank'), *has('Wattle'), f'BankIn{tag}', *has('Logs'), -8, f'BankOn{tag}', f'BankOut{tag}', *has('RampBank'), *has('Laid'), f'BankOn{tag}', *last]); n = [k[0] for k in A]
    for k, i, a, o in (('Boulder12A', 1, 3, 2.5), ('Boulder05A', 1, 5, 1.8), ('Boulder05B', len(A) - 2, 3, 1.6), ('Boulder25A', len(A) - 1, 1, 2.6)):
        if k in N: L.foot(k, A[i], a, o, sink=.03 if '05' in k else .12)
    L.strew(A, (1.1, 2.1), 3., .75); L.tideline(A); own(L, c, 'bank' + tag, A)
    if 'Landing' in N and tag == '15': afloat(L, 'Landing', A[n.index('StepsBank15')], .5, 3.9, 0)
    h = float(tag) / 10; i = n.index(f'BankIn{tag}'); q = A[i]; out = 2.4 + 1.2 * h; near = L.spot(A[1], 6, out + 1.5); L.shot(f'{c}-bank{tag}', near, L.spot(q, 1, 0), 1.5 + .2 * h, .25 + .25 * h, 26, L.spot(A[1], 4, -2.6)); r = A[n.index(f'BankOut{tag}')]; e = A[-2]; L.shot(f'{c}-bank{tag}b', L.spot(e, 2, out + 2.5), L.spot(e, -3, 0), 1.5 + .2 * h, .25 + .25 * h, 26, L.spot(e, 3, -2.6))
    if 'cliff' not in K.has and tag == '15': b = L.spot(q, 0, 0); L.shot(f'{c}-far', b + (-25., -198.), b, 7., 1., 115)      # a country without cliffs is seen from afar by its banks
    return L


def slopes(c):
    """The long side of the ridge, that a walker goes up."""
    L = Land(c, seed=15, base=rolling(.3, 13, 9)); A = L.chain(['Slope06', 7, 'Slope10', -5, 'Slope06', 6, 'Slope10']); L.foot('Tilted', A[1], 2, 4.5, .1); L.foot('Boulder25A', A[3], 5, 4); L.foot('Boulder12B', A[0], 2, 3); L.foot('Tilted', A[3], 1, 6, .25)
    L.shot(f'{c}-slopes', L.spot(A[1], -5, 11), L.spot(A[1], 5, -2), 1.9, 2., 24, L.spot(A[1], 3, -3.6)); return L


def falling(high, wide=3.1, at=13.5):
    """White water, for the picture only: the place gives its own."""
    m = scene.Mesh(); g = np.random.default_rng(4); nx, nz = 90, 40; u = np.linspace(0, 1, nz)[:, None]; s = np.linspace(-1, 1, nx)[None]
    for sheet, (w, y0, a, b) in enumerate(((1., 0., .34, .62), (.72, -.16, .5, .85))):       # one sheet behind, one of white threads before it, each spreading and breaking up as it falls
        P0 = np.stack(np.broadcast_arrays(s * 4, u * high * .16, 0 * s + sheet), -1); thread = _noise(np.stack(np.broadcast_arrays(s * 9, u * 1.2, 0 * s + sheet * 7), -1), 5 + sheet, 1.1, 3); x = at + s * wide / 2 * w * (1 + .45 * u ** 1.3) + .06 * thread; z = high * (1 - u) - .22 * u; y = np.where(u < .04, 1.6, .75 - 1.5 * np.sqrt(np.clip(1 - z / high, 0, 1))) + y0 + .09 * thread + .10 * _noise(P0, 9, .8, 2)
        c = np.clip(a + (b - a) * (.5 + .8 * thread) + .12 * u, .22, .95); gone = np.abs(s) ** 6 * .6 + .55 * u * (sheet == 1) + .15 * sheet
        for k in range(nz - 1):
            for i in range(nx - 1):
                if .55 + thread[k, i] < gone[k, i]: continue
                m.quad('white', *[(x[q, r], np.broadcast_to(y, x.shape)[q, r], np.broadcast_to(z, x.shape)[q, r]) for q, r in ((k + 1, i), (k + 1, i + 1), (k, i + 1), (k, i))], col=(c[k, i],) * 3)
    for i in range(170): a, r_ = g.uniform(0, 6.28), 3.2 * g.random() ** .7; s_ = g.uniform(.06, .26); o = np.array((at + cos(a) * r_, -1.5 - abs(sin(a)) * r_ * .8, -.140 + .0004 * i)); q = np.arange(6) * 1.047 + g.uniform(0, 1); e = o + np.stack((np.cos(q) * s_ * g.uniform(.7, 1.6), np.sin(q) * s_ * .6, 0 * q), 1); m.quad('white', *e[[0, 1, 2, 3]], col=(.55, .58, .56)); m.quad('white', *e[[0, 3, 4, 5]], col=(.55, .58, .56))
    return m.merged()


def fall(c):
    """The river comes over the edge. The water is the place's; what stands in the picture for it is never exported."""
    L = Land(c, seed=17, base=lambda X, Y, d: -.9 * soft((-d - .5) / 5.) - .01 * np.clip(-d - 6, 0, 60) + .1); L.water = -.15; A = L.chain(['EndLHigh', 'Run06High', 'Landmark', 'Run06High', 'EndRHigh']); L.foot('Plunge', A[2], 13.5, 1.4, 0, .1); afloat(L, 'Ford', A[2], 11, 15., 0.); afloat(L, 'PointBar', A[2], 25, 9, 2.8); L.loose['falling'] = (falling(10.2), L.refs[2][1], L.refs[2][2]); L.foot('Boulder50B', A[1], 2, 5); L.foot('Boulder25A', A[3], 2, 4); L.foot('Boulder25B', A[2], 5, 4.5); L.foot('Boulder12B', A[2], 8, 6)
    L.shot(f'{c}-fall', L.spot(A[2], 9, 30), L.spot(A[2], 13, 0), 2.2, 5.2, 24, L.spot(A[2], 3.2, 2.5)); return L


def landmark(c):
    if c == 'banks-river': return fall(c)
    L = Land(c, seed=11, base=rolling(.5, 18, 12)); L.levels = [np.array([[x, 400., 0, 0, 1.] for x in (-1., 0, 1.)])]; L.put('Landmark', 0, 0, -.1); m = L.P['Landmark']; h = m.bounds()[1][2]
    for k, x, y in (('Boulder25A', 7.5, -3), ('Boulder12A', 6, -6), ('Boulder50B', -9.5, -1.5), ('Boulder12B', -6.5, -6), ('Boulder05A', 4.5, -7.5), ('Boulder05B', -2, -8.), ('OutcropLow', 12, 4)): L.put(k, x, y, L.at(x, y) - .1, L.g.uniform(0, 6))
    y = m.bounds()[0][1]; L.strewn(h * .55); L.shot(f'{c}-landmark', np.array((h * .35, -h * 1.45)), np.array((0, 0.)), 1.8, h * .46, 26, np.array((-1.5, y - .6))); return L


def study(c):
    """The pieces in the arrangement of the country's study, from the same eye: put beside `studies/`, the test of the kit."""
    water = {'banks-mud': .02, 'rocks-black-coast': -.12, 'banks-river': -.15, 'rocks-red-clay': -.12}.get(c); deep = lambda s, far, h: (lambda X, Y, d: .1 * _noise(np.stack((X, Y, 0 * X), -1), 6, 9, 3) * soft(-d / 3) - h * soft((-d - s) / far))
    L = Land(c, seed=23, base={'banks-mud': deep(1.6, 3.2, .75), 'rocks-black-coast': shore(1.5), 'banks-river': deep(.6, 4., .9), 'rocks-red-clay': deep(8., 5., .8)}.get(c, rolling(.3, 13, 9)))
    if water is not None: L.water = water
    name = f'{c}-study'
    def rocks(*rows):
        for k, x, y in rows: L.put(k, x, y, L.at(x, y) - .12, L.g.uniform(0, 6.28))
    if c == 'rocks-mesa':
        A = L.chain(['Run16', 'StairCliff', 'Hollow', 'Run06', -10, 'Run16'], x=-32.); B = L.chain(['Run10High', 8, 'Run16High', 'OutHigh', 'InHigh', -4, 'Run16High', 'EndRHigh'], x=-34., y=8.5, z=4.9)
        C = L.on(B, [[('Cap10', 0)], [('Cap10', 0), ('Cap06', 10)], [('CapOut', 0)], [('CapIn', 0)], [('Cap10', 0), ('Cap06', 10)], None], 9.8, keep=False); L.need('Cap06', 'CapEndR'); z = C[-1]; r = L.P['Cap06'].ends[1][0] - 3.; L.put('CapEndR', z[1] + r * cos(z[4]), z[2] + r * sin(z[4]), z[3] - .12, z[4]); L.put('Landmark', 15., .5, -.1, .5); L.foot('Talus', A[1], -5, .2, 0); L.foot('Scree06', A[3], -1, .2, 0); L.foot('Fallen', A[2], -1.5, .4, 0); rocks(('Boulder12A', -9, -4), ('Boulder25A', -13, -5), ('Boulder05A', -7, -5.5), ('Boulder05B', 2, -6), ('Boulder12B', 4, -4), ('Boulder25B', 15, -8), ('Boulder05A', -11, -7))
        L.shot(name, (-2., -30.), (-1., 0.), 1.7, 6.2, 26, np.array((-1.5, -5.)))
    elif c == 'banks-mud':
        A = L.chain(['Bank4x15', 'BankOn15', 'Wattle15', 'StepsBank15', 'Wattle15', 'Bank8x15'], x=-12., y=7.5, yaw=radians(-24)); B = L.chain(['Bank8x15', 6, 'BankOn15', -8, 'Bank8x08'], x=-6., y=-7., yaw=radians(84)); afloat(L, 'Landing', A[3], .4, 3.9, 0); afloat(L, 'Slick', B[1], 4, 3.5, .3); afloat(L, 'SlickSmall', A[1], 2, 3.4, .2); L.foot('Stranded', B[1], 2, 3.3, 1.); L.foot('StrandedLow', A[1], 3, 2.4, 2.); L.foot('Drift', A[5], 1, 1.6, 0, -.05); L.foot('Drift', B[2], 1, 2., .2, -.05)
        L.shot(name, (.5, -7.5), (3.6, 4.), 1.9, .4, 23, L.spot(A[3], 1.4, 4.5))
    elif c == 'rocks-black-coast':
        A = L.chain(['EndLHigh', 'Run10High', -14, 'Run16High', -18, 'Run10High', 'Run10High'], x=-2., y=22., yaw=radians(-12)); B = L.chain(['EndL', 'StairCliff', -20, 'Run06'], x=4., y=12., yaw=radians(-24)); L.put('Landmark', -17., 24., -.5); L.put('Arch', -3., 13., -.5, .15); L.foot('Pillars', B[0], 0, 4.); L.foot('Pillars', B[2], 2, 3.2); L.foot('Shingle', B[1], 1, .8, 0); L.foot('Shingle', B[2], 0, 2., 0); afloat(L, 'SeaLedge', B[0], -2, 9.5, .5); afloat(L, 'SeaLedge', B[0], -6, 17., 1.); rocks(('Boulder25A', 9, 1), ('Boulder12A', 6, 1), ('Boulder12B', 11, -4), ('Boulder50A', 15, -2), ('Boulder05A', 8, -5), ('Boulder05B', 5, -3))
        L.shot(name, (2., -20.), (-1.5, 8.), 2., 7.5, 24, L.spot(B[1], 3., 4.5))
    elif c == 'banks-river':
        A = L.chain(['Bank8x30', 'BankOn30', 5, 'Bank4x30', 'BankOut30', 'EndL' if 0 else 'Bank4x30'], x=-14., y=-3., yaw=radians(22)); F = L.chain(['Run10High', 'Landmark', 8, 'Run10High'], x=-12., y=27.); L.foot('Plunge', F[1], 13.5, 1.4, 0, .1); L.loose['falling'] = (falling(10.2), F[1][1:4], F[1][4]); afloat(L, 'Ford', A[1], 2, 5., -.5); afloat(L, 'Ford', A[1], 7., 9., -.6); afloat(L, 'PointBar', A[1], 9, 14., -.5); afloat(L, 'PointBarSmall', A[2], 4, 14, .4); L.foot('Sod', A[1], 5, 1.4, .1); L.foot('Sod', A[2], 1, 1.3, .3); rocks(('Boulder12A', 3, 9), ('Boulder25A', 9, 19), ('Boulder12B', 7, 15), ('Boulder25B', -2, 20), ('Boulder05A', -4, -5), ('Boulder05B', 5, -6))
        L.shot(name, (3., -14.), (.5, 8.), 1.8, 2.4, 26, L.spot(A[1], 4., 3.))
    elif c == 'rocks-root-bank':
        A = L.chain(['Run06', 'Hollow', 'Run06', 10, 'Run06'], x=-2., y=0.); B = L.chain(['Run10'], x=-17.5, y=-2.5, yaw=radians(20)); L.chain(['Run06'], x=-8., y=2.6, yaw=radians(-4)); L.put('RootArch', -4.6, .2, -.1, .1); rocks(('Boulder25A', -11, -7), ('Boulder12A', -8, -8), ('Boulder12B', 1.5, -3), ('Boulder05A', 3, -4), ('Boulder25B', 13, -5), ('Boulder05B', -1, -6)); L.foot('Fallen', A[2], 1, .4, 0)
        L.shot(name, (0., -15.), (.5, 0.), 1.7, 2.5, 24, np.array((-4.6, -1.8)))
    elif c == 'rocks-red-clay':
        A = L.chain(['EndLHigh', 'Run16High', -6, 'Run06High', 'EndRHigh'], x=-38., y=6.); B = L.chain(['EndLHigh', 'Run10High', 'Run16High'], x=4., y=5.); G = L.chain(['Run06', 'StairCliff', 'Run06'], x=-10., y=15.); L.put('ClayArch', .8, 5., -.2); L.foot('Pinnacles', A[2], 1, 4.); L.foot('Slump', A[1], 9, .6, 0); L.foot('Slump', B[1], 3, .5, 0); L.foot('Mound', A[1], 2, 6); L.foot('Scree10', A[1], 11, 2.5, 0); L.foot('Scree06', B[1], 5, .4, 0); rocks(('Boulder12A', -3, -1), ('Boulder25A', 12, -1), ('Boulder05A', 0, -2), ('Boulder05B', 5, 0))
        L.shot(name, (-1., -22.), (-1.5, 6.), 1.9, 4., 26, np.array((1.5, 1.)))
    else:
        A = L.chain(['EndLHigh', 'Run10High', -10, 'Run06High', 'EndRHigh'], x=-26., y=2., yaw=radians(8)); B = L.chain(['Slope06', 6, 'Slope10', -8, 'Slope06'], x=3., y=-2., yaw=radians(-12)); L.put('Landmark', -9., 13., L.at(-9., 13.) - .6); L.foot('Tilted', A[1], 3, 5.); L.foot('Fallen', A[1], 5, .5, 0); L.foot('Talus', A[2], 0, .4, 0); L.foot('Tilted', B[1], 3, 5., .3); rocks(('Boulder25A', -2, -7), ('Boulder12A', 1, -9), ('Boulder50A', -13, -7), ('Boulder05A', -5, -10), ('Boulder12B', 6, -9))
        L.shot(name, (-1., -26.), (-1., 4.), 2.2, 7., 24, np.array((-1.5, -6.)))
    return L


def large(L):
    """The pieces of a stretch that tools/handover.py asks to see: {which: (key, '', x, y, z, half its size)} in units."""
    U = 70.; big = {}
    for i, (k, at, yaw, s) in enumerate(L.refs):
        if k not in L.P: continue
        lo, hi = (np.array(v) for v in L.P[k].bounds()); x, y, z = (lo + hi) / 2 * s; size = float((hi - lo).max()) * s * U
        if size >= handover.BIG: big[i] = (k, '', (at[0] + x * cos(yaw) - y * sin(yaw)) * U, (at[1] + x * sin(yaw) + y * cos(yaw)) * U, (at[2] + z) * U, size / 2)
    return big


def whole(L, c, name):
    """Pictures from further off until every large piece of the stretch stands in one: the lengths side by side as they are used."""
    big = large(L); saw = lambda eye, aim: set(handover.saw(big, [p * 70. for p in eye], [p * 70. for p in aim])); left = set(big).difference(*[saw(v['eye'], v['aim']) for v in L.view])
    E = L.levels[0]; tall = float(E[:, 3].max()); n = 0
    while left and n < 6:
        n += 1; best = None
        for i in range(6, len(E) - 6, 6):
            for out in (9. + tall, 13. + 1.2 * tall, 18. + 1.4 * tall):
                for side in (-.7, -.35, 0, .35, .7):
                    x, y, a = E[i, :3]; o = np.array((sin(a), -cos(a))); f = np.array((cos(a), sin(a))); e = (x, y) + o * out; aim = (x, y) + f * side * out
                    if min(np.hypot(E[:, 0] - e[0], E[:, 1] - e[1])) < .8 * out or any(np.hypot(r[1][0] - e[0], r[1][1] - e[1]) < 5.5 for r in L.refs): continue
                    up = max(L.at(*e), getattr(L, 'water', -99)) + 2.2 + .12 * tall; q = len(left & saw((*e, up), (*aim, .4 * tall))) - .02 * out - .3 * abs(side)
                    if best is None or q > best[0]: best = (q, e, aim, up)
        if best is None or best[0] < .5: break
        _, e, aim, up = best; v = dict(name=f'{c}-{name}w{n}', eye=(*map(float, e), float(up)), aim=(*map(float, aim), .4 * tall), lens=20., size=(1200, 720), spp=8, man=next((w['man'] for w in L.view if w['man'] is not None), None)); L.view.append(v); left -= saw(v['eye'], v['aim'])
    L.unseen = [big[i][0] for i in left]; return L


STRETCH = dict(edge=edge, foot=foot, landmark=landmark, **{f'bank{t}': (lambda c, t=t: bank(c, t)) for t in ('04', '08', '15', '30')}, slopes=slopes, study=study)
OF = dict(bank04=('bank04b',), landmark=('fall',), bank08=('bank08b',), bank15=('bank15b', 'far'), bank30=('bank30b',), edge=('front', 'near', 'far'), foot=('stair', 'hollow', 'right', 'left'))


def lands(c):
    K = kit.countries.KINDS[c]; out = {}
    for k, f in STRETCH.items():
        if (k in ('edge', 'foot') and 'cliff' not in K.has) or (k == 'landmark' and c not in kit.countries.LANDMARK): continue
        if k == 'slopes' and c != 'rocks-ridge': continue
        if k[:4] == 'bank' and f'BankOn{k[4:]}' not in kit.names(c): continue
        out[k] = lambda c, f=f, k=k: whole(f(c), c, k)
    return out



def chosen(c):
    """What is handed over: of each stretch its first picture (and the one from afar), then only such as show a large piece of the kit for the first time.
    {stretch: Land}, each with its pictures and `shown`, the numbers of the pieces that stand in one: the draft holds those, so nothing in it is unseen."""
    S = {k: f(c) for k, f in lands(c).items()}; big = {k: large(L) for k, L in S.items()}; saw = {(k, v['name']): set(handover.saw(big[k], [p * 70. for p in v['eye']], [p * 70. for p in v['aim']])) for k, L in S.items() for v in L.view}
    keep = [(k, v['name']) for k, L in S.items() for i, v in enumerate(L.view) if not i or v['name'].endswith('-far')]; kinds = lambda q: {big[q[0]][i][0] for i in saw[q]}; want = {r[0] for b in big.values() for r in b.values()}.difference(*map(kinds, keep))
    while want:
        q = max(saw, key=lambda q: len(want & kinds(q)))
        if not want & kinds(q): break
        keep.append(q); want -= kinds(q)
    for k, L in S.items(): L.view = [v for v in L.view if (k, v['name']) in keep]; seen = set().union(*[saw[k, v['name']] for v in L.view]); L.shown = [i for i in range(len(L.refs)) if i not in big[k] or i in seen]; L.missing = want
    return S


if __name__ == '__main__':
    a = [v for v in sys.argv[1:] if v[:2] != '--']; c = a[0]
    for k, f in lands(c).items():                   # a stretch by its name draws all its views, a view by its own only that
        L = f(c) if len(a) < 2 or k in a[1:] or any(v in OF.get(k, ()) or v.startswith(k + 'w') for v in a[1:]) else None
        if L and (k in a[1:] or len(a) < 2 or any(v['name'][len(c) + 1:] in a[1:] for v in L.view)): L.draw(() if len(a) < 2 or k in a[1:] else [f'{c}-{v}' for v in a[1:]], '--big' in sys.argv, earth=earth(c, water=getattr(L, 'water', None)))
