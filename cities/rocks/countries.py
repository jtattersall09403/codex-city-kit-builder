"""The seven countries: how each one's ground breaks, what colours it, what lives on it, and its one great piece."""
from dataclasses import replace
from math import cos, pi, sin
import numpy as np
import scene                                        # noqa: F401
from lite import cliff
from lite.cliff import Country, ease
from lite.rock import _noise
from sheets.cliff import Face
from lite.cliff import boulder, run, stand
from parts import Kind, arch, fan, pillar, put


def lit(info, base=.88, curve=.18, crack=.34, tone=.08): return base + curve * info['curve'] - crack * info['open'] + tone * info['tone']


def rgb(c, *k):
    c = c[..., None] * np.ones(3)
    for col, share in k: c = c * (1 + (np.array(col) - 1) * np.clip(share, 0, 1)[..., None])
    return c


# --- Chixathe Mesa: chalk under a hard cap ---------------------------------------------------------------------------------------
def mesa_tint(P, N, i):
    q = i['own']; streak = ease(.9 * _noise(P * (1, 1, .12), 31, 1.3, 3) + .2) * ease((P[..., 2] - i['edge'] + 4.5) / 4.) * (N[..., 2] < .5) * q
    warm = ease(.5 + .9 * _noise(P * (.4, .4, 1), 32, 3.5, 2)) * q; dust = ease((N[..., 2] - .45) / .3); foot = ease((1.1 - P[..., 2]) / 1.4); shelter = np.clip(i['over'] / .5, 0, 1)
    c = lit(i, .92) + .10 * dust + .05 * foot; return rgb(c, ((.60, .56, .50), .75 * streak), ((1., .90, .72), .55 * warm + .5 * shelter), ((1., .97, .90), foot))



def mesa_cap(P, N, i):
    """The hard cap is another rock: grey-buff, and black where the rain runs off it."""
    c = mesa_tint(P, N, i); wet = ease(.5 + .9 * _noise(P * (1, 1, .2), 34, 1.1, 3)) * (N[..., 2] < .6); return c * np.array((.56, .50, .43)) * (1 - .38 * wet)[..., None]


MESA = Kind('rocks-mesa', 'Mesa', stack=True, crag=dict(setback=.6, block=.26, wear=.08, joints=(.9, 2.4), beds=(.35, 1.2), stagger=.45, proud=.34, crack=(.08, .4), seam=(.07, .13), chip=.26), out=1.0, thick=1.9, cap_tint=mesa_cap, grit=(1.05, .98, .84), tint=mesa_tint,
            cliff=Country('mesa', seed=3, start=.6875, beds=(.4, 2.1), proud=.26, joints=(1., 3.2), setback=.5, block=.19, stagger=.2, crack=(.07, .3), seam=(.06, .1), wear=.05, lean=.045, foot=(.45, .9), turf=(1.15, 1.02, .72)),
            bank=Country('mesa', seed=4, start=.6875, beds=(.28, .8), proud=.24, joints=(.7, 2.), setback=.42, block=.20, stagger=.4, crack=(.07, .34), seam=(.06, .13), wear=.06, rough=(.06, .8), chip=.24, sway=.3, lean=.16, foot=(.5, .5), turf=(1.15, 1.02, .72)),
            cap=Country('mesa', seed=5, start=.6875, beds=(.35, .8), proud=.10, joints=(1.2, 3.), setback=.22, block=.08, stagger=.3, crack=(.07, .3), seam=(.05, .08), wear=.05, lean=.0, foot=(0, 1), chip=.16, sway=.25, slant=.2, top=.08, turf=(1.15, 1.02, .72)),
            talus=dict(worn=.06, sides=6))
MESA_FACE = Face(scans=(('marble_cliff_03', 1.), ('marble_cliff_01', .45)), ramp=((.30, .24, .17), (.66, .60, .48), (.82, .78, .67)), beds=6, bed=.5, metres=8., runs=.25, run=(.24, .19, .13), dust=.35, contrast=.52, hide=((.85, .32, .13), (.172, .90, .075)), seed=4, depth=.35)


def mesa_landmark():
    """The leaning pillar: a column the cliff left behind, 19 m tall, with a piece of the hard cap still on it and a way worn round it."""
    C = replace(MESA.cliff, setback=.22, chip=.2, foot=(.9, 1.6), wear=.13, crack=(.10, .22), rough=(.05, 1.4)); return pillar(C, 377, (5.3, 4.6), 18.6, mesa_tint, sides=7, taper=.12, out=.4, wide=1.4, climb=12., lean=(2.2, -.6), seat=1.6, crown=.16, square=.9, h=.13, tris=5800)


# --- the mud banks: Kotherra, Topal Bay, Althii, the bights ---------------------------------------------------------------------
def mud_tint(P, N, i):
    z = P[..., 2]; wet = ease((.62 - z + .16 * _noise(P, 41, 2.2, 3)) / .4); drift = np.exp(-((z - .62 - .07 * _noise(P * (1, 1, 0), 42, 2., 2)) / .06) ** 2) * (N[..., 2] < .9); weed = ease(.2 + _noise(P, 43, 1.6, 3)) * ease((.35 - z) / .3)
    c = lit(i, .74, .14, .30, .05); return rgb(c, ((.60, .50, .45), wet), ((.62, .56, .46), .7 * drift), ((.60, .72, .42), .45 * weed))


def mud_grow(K, name, m, g):
    """Crabs live in it, and the last flood left its sticks along one line."""
    if name != 'bank' or m.high < .3 or not hasattr(m, 'face'): return
    V, P = m.face; row = V[: m.lip, :, 2]
    for _ in range(int(3 + m.length * .9) if m.length > 3 else 3):
        j = int(g.integers(4, V.shape[1] - 4)); z = g.uniform(.08, min(.7, .8 * m.high)); k = int(np.abs(row[:, j] - z).argmin()); 
        if not 1 < k < m.lip - 1: continue
        n = np.cross(P[k, j + 1] - P[k, j - 1], P[k + 1, j] - P[k - 1, j]); n = n / max(np.linalg.norm(n), 1e-9); n = -n if n[1] > 0 else n; crab(m, P[k, j], n, g.uniform(.035, .06), g)


def crab(m, at, n, r, g):
    """A crab's hole: dark in its middle, its edge worn round and lost in the mud, with the pellets it threw out below."""
    a = np.cross(n, (0, 0, 1.)); a = a if np.linalg.norm(a) > .1 else np.array((1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(n, a); k = 10; t = np.arange(k) * 2 * pi / k + g.uniform(0, 1); w = g.uniform(.82, 1.18, k); q = lambda e, h: at + n * h + (a * np.cos(t)[:, None] + b * np.sin(t)[:, None] * .8) * (e * r * w)[:, None]; o, i = q(1.35, .006), q(.80, .003); mud = np.array((.80, .74, .74))
    def tri(p, c): p, c = (p, c) if np.cross(p[1] - p[0], p[2] - p[0]) @ n > 0 else (p[::-1], c[::-1]); m._put('mud', p[None], p[None][..., [0, 2]] / 5, c[None], np.broadcast_to(n, (1, 3, 3)))
    for j in range(k):
        l = (j + 1) % k; tri(np.array((o[j], o[l], i[l])), np.array((mud * .55, mud * .55, mud * .10))); tri(np.array((o[j], i[l], i[j])), np.array((mud * .55, mud * .10, mud * .10))); tri(np.array((i[j], i[l], at + n * .002)), np.full((3, 3), .025))


def slick(K, seed, w=7., d=5., high=.32):
    """A tongue of mud the tide has just left: smooth, shining, cut by the little channels the water runs off in."""
    g = np.random.default_rng(seed); n = 34; X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, n), np.linspace(-d / 2, d / 2, n)); Q = np.stack((X, Y, 0 * X), -1); r = np.hypot(X / w * 2, Y / d * 2) * (1 + .16 * _noise(Q, seed, 4, 2)); ch = np.abs(_noise(Q * (.6, 1.3, 1), seed + 1, 2.6, 2)); Z = high * (1 - ease(r * 1.02)) ** .8 - .075 * np.exp(-(ch / .07) ** 2) * (r < .9) + .02 * _noise(Q, seed + 2, .7, 2) - .16 * ease((r - .82) / .2); P = np.stack((X, Y, Z), -1).reshape(-1, 3); F = cliff.grid(n, n); F = F[np.linalg.norm(P[F].mean(1)[:, :2] / (w / 2, d / 2), axis=1) < 1.12]; F = F[:, ::-1] if np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]])[2] < 0 else F
    from lite.mesh import Mesh
    v, t = cliff.simplify(P, F, 420); N, u = cliff.normals(v, t, .3); p = v[t]; m = Mesh(); q = np.exp(-(np.abs(_noise(p * (.6, 1.3, 0) + 0, seed + 1, 2.6, 2)) / .07) ** 2); c = np.clip(.62 + .12 * _noise(p, seed + 5, 1.7, 3) - .22 * q, .1, 1)[..., None] * (.80, .74, .74); m._put('mud', p, p[..., :2] / 4.4, c, N)
    for _ in range(11):
        k = int(g.integers(len(P))); r0 = np.hypot(P[k, 0] / w * 2, P[k, 1] / d * 2)
        if r0 < .8: crab(m, P[k], np.array((0, 0, 1.)), g.uniform(.03, .055), g)
    m.hull(np.concatenate((P[::7] * (.9, .9, 1), P[::7] * (.9, .9, 0) - (0, 0, .4)))); m.far = None; m.seat = .15; m.high = high; m.ends = []; return m


def stranded(K, seed, wide=2.6, high=1.5):
    """What is left of a mangrove when the tree has gone: its stilts, still holding their lump of mud."""
    from lite.mesh import Mesh
    from scipy.interpolate import CubicSpline
    g = np.random.default_rng(seed); m = Mesh(); top = np.array((g.normal(0, .1), g.normal(0, .1), high * .62))
    for i in range(11):
        a = i * 2.4 + g.uniform(-.3, .3); r = wide / 2 * g.uniform(.5, 1.1); e = np.array((cos(a) * r, sin(a) * r, -.9)); h = g.uniform(.0, .35); t = np.linspace(0, 1, 6)[:, None]; bow = np.array((cos(a) * r * .55, sin(a) * r * .55, .42 * high * g.uniform(.6, 1.1))); p = (1 - t) ** 2 * (top + (0, 0, h)) + 2 * t * (1 - t) * (bow + (0, 0, .5 * high)) + t ** 2 * e; p[1:-1] += g.normal(0, .035, (4, 3)); s = np.linspace(0, 1, 10); p = CubicSpline(t[:, 0], p)(s); k_ = g.uniform(.7, 1.25); cliff.tube(m, p, (.038 + .050 * (1 - s) ** 1.6 + .05 * np.exp(-s / .09)) * k_, 6, np.linspace(.85, .38, 10), slide=g.uniform(0, 4))
        if g.random() < .6: k = p[5]; b = a + g.uniform(-.9, .9); w = np.linspace(0, 1, 6)[:, None]; q = k + np.array((cos(b), sin(b), 0)) * w * .55 + np.array((0, 0, 1.)) * (.05 * np.sin(pi * w) - (k[2] + .9) * w ** 2); cliff.tube(m, q, np.linspace(.040, .022, 6) * k_, 5, np.linspace(.70, .36, 6), slide=g.uniform(0, 4))
    lean = np.array((g.normal(0, .25), g.normal(0, .25), 1.)); cliff.tube(m, [top - (0, 0, .12), top + lean * .4, top + lean * (high * .5)], (.17, .15, .13), 8, .8, slide=1., cap=True)
    for i in range(10): a = i * .628 + g.uniform(-.2, .2); o = top + lean * (high * .5) + np.array((cos(a) * .085, sin(a) * .085, -.10)); cliff.tube(m, [o, o + lean * g.uniform(.05, .32) ** 1.3 + (cos(a) * .02, sin(a) * .02, .07)], (.050, .018), 4, .95, slide=g.uniform(0, 4))      # it broke, and stands in splinters
    q = boulder(K.bank, seed + 1, 1.5, tris=120, worn=.3, sides=10, square=0, flat=.45, tint=mud_tint, joints=0, beds=False); m.add(q, (0, 0, -.22), 1., 1.)
    m.hull([(x, y, z) for x in (-.3, .3) for y in (-.3, .3) for z in (0, high)]); m.far = None; m.seat = .4; m.high = high; m.ends = []; return m


def drift(K, seed, length=5.):
    """The line the last high water left: sticks, reed stalks and a branch, all lying much one way."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = Mesh()
    for i in range(30):
        x = g.uniform(0, length); y = .22 * np.sin(x * 1.3) + g.normal(0, .13); a = g.normal(0, .42) + (pi if g.random() < .5 else 0); l = g.uniform(.25, 1.1) * (1.9 if i < 3 else 1); r = l * g.uniform(.012, .022) * (1.5 if i < 3 else 1); z = r + g.uniform(0, .07); d = np.array((cos(a), sin(a), g.normal(0, .05))) * l; o = np.array((x, y, z)); cliff.tube(m, [o - d / 2, o + (0, g.normal(0, .04), g.uniform(0, .03)), o + d / 2], (r, r * .9, r * .55), 5 if i < 3 else 4, np.array((.62, .50, .40)) * g.uniform(.45, 1.) * g.choice((.7, 1., 1.25)), slide=g.uniform(0, 4))
    m.far = None; m.seat = .05; m.high = .2; m.ends = []; return m


MUD = Kind('banks-mud', 'Mud', has=('bank', 'made', 'way'), heights=(('04', .4), ('08', .8), ('15', 1.5)), skip=('Laid15',), tint=mud_tint, grit=(.40, .27, .21), rubble='rubble', grow=mud_grow, fringe=.8, roots=(2.6, .9, .032), earth=(.62, .56, .55),
           cliff=Country('mud', seed=11), cap=Country('mud', seed=11), bank=Country('mud', seed=12, start=0.75, beds=(.14, .42), proud=.05, joints=(1.2, 3.4), setback=.06, block=.015, stagger=.9, tilt=.05, crack=(.10, .06), seam=(.05, .03), wear=.13, rough=(.03, 1.4), chip=.0, sway=.55, slant=.6, lean=-.10, foot=(1.15, .34), top=.07, turf=(.62, .78, .48)),
           extra=dict(Slick=slick, SlickSmall=lambda K, s: slick(K, s, 4., 3.2, .22), Stranded=stranded, StrandedLow=lambda K, s: stranded(K, s, 1.9, .9), Drift=drift))
MUD_FACE = Face(scans=(('brown_mud_03', 1.), ('brown_mud', .5)), ramp=((.036, .022, .015), (.150, .092, .063), (.25, .172, .125)), contrast=.42, beds=9, bed=.35, runs=.15, run=(.09, .055, .04), shine=.6, metres=8., seed=11, depth=.26)


# --- the black coast: Hatandros' heads, Skeith ------------------------------------------------------------------------------------
def coast_tint(P, N, i):
    z = P[..., 2]; n = _noise(P, 51, 2.4, 3); wet = ease((1.35 + .35 * n - z) / .35); weed = wet * ease(.55 + .9 * _noise(P, 52, 1.1, 3)) * ease((1.15 + .3 * n - z) / .3); barn = np.exp(-((z - 1.32 - .25 * n) / .20) ** 2) * ease(.35 + _noise(P, 53, .6, 3)); lic = ease(.05 + 1.1 * _noise(P, 54, 2.2, 3)) * ease((z - 3.) / 2.); up = ease((N[..., 2] - .5) / .3)
    c = lit(i, .54, .2, .30, .10) + .05 * up; return rgb(c, ((.90, 1.0, .95), 1 + 0 * z), ((.52, .56, .54), .8 * wet), ((.50, .52, .50), .7 * ease((.45 + .25 * n - z) / .25)), ((.52, .50, .20), .8 * weed), ((1.75, 1.72, 1.58), .55 * barn), ((1.35, 1.22, .74), .40 * lic))


def coast_shape(q, L, high):
    """In one part of each run the rock cooled in columns, and the sea has broken them off at every height."""
    g = np.random.default_rng(q + 7); at = g.uniform(.3, .7) * L; half = min(.30 * L, 3.2); w = .66; tops = g.uniform(-.09, .09, 80); peak = g.uniform(.42, .62) if high > 6 else g.uniform(.5, .7)
    def f(s, z, d):
        x = (s - at) / w + .10 * np.sin(z * .9); i = np.floor(x).astype(int); u = x - i - .5; span = np.abs((i + .5) * w / half); m = span < 1; top = high * (peak * (1 - .55 * span ** 1.5) + tops[i % 80]); up = ease((top - z) / .12 + .5); block = .10 * (np.sin((z + 3 * tops[i % 80]) * 2.1 + i) > .93); return d * (1 - .75 * m * up) + m * up * (.95 - .45 * span + 3. * tops[(i * 7 + 3) % 80] - 1.1 * np.abs(u) ** 2.2 - block)
    return f


def coast_grow(K, name, m, g):
    """Weed hangs from the rock as high as the tide reaches."""
    if not getattr(m, 'face', None) or name not in ('run', 'bank', 'outcrop', 'hollow', 'stack'): return
    V, P = m.face; closed = P is V; n = P.shape[1]; k = np.clip(m.length * 1.5 if hasattr(m, 'length') and not closed else 9, 4, 18); high = min(1.2, .62 * m.high)
    for part, band, size, tone in ((.45, (.5 * high, high), (.45, .95), (.62, .60, .42)), (.7, (.2 * high, .75 * high), (.28, .55), (.50, .62, .36)), (1., (.10, .5 * high), (.16, .34), (.42, .66, .34))): hang(m, P, V[..., 2], g, int(round(k * part)), band, ('weed', 'weed2'), size, closed, col=(.6, 1.), tone=tone)


def torn(m, a, b, down, cell, col, bow, n, g):
    """A patch of what hangs on rock: its cell of the sheet, cut to a ragged crown, high in its middle, that begins in the rock."""
    from sheets.cliff import CELL, ROWS
    p, q = ROWS['cells']; i = CELL.index(cell); u = np.array((.03, g.uniform(.2, .32), g.uniform(.45, .6), g.uniform(.7, .82), .97)); t = np.array((g.uniform(.35, .6), g.uniform(.1, .25), 0., g.uniform(.08, .28), g.uniform(.35, .6))); uv = lambda j, k: ((i + u[j]) / 8, 1 - (p + (q - p) * (.02 + .96 * k))); at = lambda j, k: a + (b - a) * u[j] + down * k + n * (bow * 4 * k * (1 - k) - .10 * (k == t[j])); N = np.broadcast_to(np.array((*(n[:2] * .8), .6)), (4, 3))
    for j in range(4): m.quad('cover', at(j, t[j]), at(j + 1, t[j + 1]), at(j + 1, 1.), at(j, 1.), [uv(j, t[j]), uv(j + 1, t[j + 1]), uv(j + 1, 1.), uv(j, 1.)], col, N)


def hang(m, P, Z, g, count, band, cells, size, closed=False, col=(.8, 1.), row=None, tone=(1., 1., 1.)):
    """Weed, moss and creeper on a face, hung from a point of it: three bent pieces, each at its own depth and slant, never one flat picture.
    What grows from earth, a fern on a ledge, is the place's own: a spot in `grows`."""
    c = P[..., :2].mean((0, 1)); rows, cols = P.shape[:2]
    for _ in range(max(2, round(count * .7))):
        j = int(g.integers(1, cols - 2)); z = g.uniform(*band); k = int(np.abs(Z[:, j] - z).argmin())
        if abs(Z[k, j] - z) > .15 or not 2 < k < rows - 2: continue
        s = g.uniform(*size); e = P[k, min(j + 1, cols - 1)] - P[k, j - 1]; e[2] = 0; l = np.linalg.norm(e); e = e / max(l, 1e-6); n = np.array((e[1], -e[0], 0)); n = n if (n[:2] @ (P[k, j, :2] - c) > 0 if closed else n[1] <= abs(n[0])) else -n; a = P[k, j] + n * .05; low = Z[k, j] - s; q = int(np.abs(Z[:, j] - low).argmin()); down = np.array((0, 0, -s)) + n * float(np.clip((P[q, j] - P[k, j]) @ n, -.1, .5)); t = g.uniform(-.25, .25); w = e * s * .55 + np.array((0, 0, t * s * .3)); x, y = (a - w, a + w)
        if np.cross(y - x, down) @ n < 0: x, y = y, x
        cell = cells[int(g.integers(len(cells)))]; side = y - x
        for i in range(3):
            f = (1., .72, .60)[i]; o = side * (0, -.34, .30)[i] + n * (.0, .07, .11)[i] * s + np.array((0, 0, (.0, -.10, .06)[i] * s)); mid = (x + y) / 2 + o; tilt = n * (0, .12, -.10)[i] * s; torn(m, mid - side * f / 2 + tilt, mid + side * f / 2 - tilt, down * f * g.uniform(.85, 1.1), cell, g.uniform(*col) * np.array(tone), .10 * s, n, g)


def ledge_shelf(K, seed, w=9., d=5.5):
    """The step the sea has cut at the foot of the cliff: flat, cracked, holding pools."""
    m = stand(replace(K.cliff, rough=(.07, 1.3), foot=(.7, .5), notch=(), setback=.12, block=.08, sway=.2, lean=0., tilt=.04, crack=(.08, .14), beds=(.3, .6)), seed, (w / 2, d / 2), .85, sides=8, taper=.05, crown=.03, square=.6, tris=760, tint=K.tint, seat=1.); K.grow(K, 'outcrop', m, np.random.default_rng(seed)); return m


def shingle(K, seed, length=8., out=3.6, high=.7): return fan(K, seed, length, high, out, tris=200, blocks=12, size=(.18, .6), row='pebble')


def pillars(K, seed):
    """Three pillars the sea has almost parted from the land."""
    from lite.mesh import Mesh
    m = Mesh(); g = np.random.default_rng(seed); far = Mesh()
    for i, (x, y, h, r) in enumerate(((0, 0, 6.8, 1.25), (2.5, .5, 5.1, 1.1), (4.6, -.4, 3.2, .95))): q = stand(K.cliff, seed + i, (r, r * .85), h, sides=5, taper=.22, square=.95, crown=.18, tris=430, seat=1.3, tint=K.tint, lean=(g.normal(0, .25), 0)); K.grow(K, 'outcrop', q, g); far.add(q.far, (x, y, 0)); m.add(q, (x, y, 0), 0., 1.)
    m.far = far; m.seat = 1.3; m.high = 6.8; m.ends = []; return m


def coast_landmark():
    """The Grey Tooth: a spire of the black coast, 26 m, with the way the wreckers cut up it."""
    C = replace(COAST.cliff, setback=.5, chip=.34, beds=(1.1, 3.4), proud=.34, block=.34, stagger=.75, foot=(1.4, 1.6), notch=(), wear=.06, crack=(.10, .34), seam=(.07, .22), sway=.4, slant=.7); m = pillar(C, 543, (7.9, 6.5), 26., coast_tint, sides=5, taper=.60, out=.6, wide=1.6, climb=14., lean=(1.9, -.8), rugged=1.2, seat=2., crown=.30, peak=3.4, square=1., h=.13, tris=5800)
    q = stand(C, 547, (3.2, 2.8), 15.5, sides=5, taper=.55, square=1., crown=.45, peak=1.8, tris=2200, seat=2., tint=coast_tint, lean=(1.5, .4)); far = q.far; put(m, q, (8.8, 1.9, 0)); m.far.add(far, (8.8, 1.9, 0)); coast_grow(COAST, 'stack', m, np.random.default_rng(5)); return m


COAST = Kind('rocks-black-coast', 'Coast', tint=coast_tint, rubble='pebble', grit=(.15, .165, .158), crag=dict(setback=.5, block=.34, beds=(.7, 2.2), proud=.26, stagger=.6, joints=(.7, 2.), foot=(.35, .6), sway=.3, crack=(.09, .4), seam=(.06, .16), slant=.5, notch=(), wear=.05), grow=coast_grow, shape=coast_shape, out=.12, fringe=.55, limit=1260, talus=dict(worn=.09, sides=6),
             cliff=Country('coast', seed=21, flow=.8, start=0.703, beds=(1.6, 5.5), proud=.10, joints=(.6, 2.6), setback=.66, block=.20, stagger=.45, tilt=.16, crack=(.09, .42), seam=(.04, .06), wear=.05, rough=(.10, 1.3), slant=1.1, chip=.34, sway=1.15, lean=.07, foot=(1.0, .7), notch=(1.15, .5, .30), top=.16, turf=(.80, .86, .60)),
             bank=Country('coast', seed=22, flow=.8, start=0.703, beds=(.3, .9), proud=.14, joints=(.5, 1.6), setback=.34, block=.20, stagger=.5, tilt=.16, crack=(.07, .3), seam=(.05, .12), wear=.035, rough=(.05, .8), chip=.26, sway=.35, lean=.20, foot=(.35, .4), top=.12, turf=(.80, .86, .60)),
             cap=Country('coast', seed=23, flow=.8, start=0.703, beds=(.4, 1.), proud=.10, joints=(.8, 2.), setback=.30, block=.10, crack=(.08, .3), wear=.05, chip=.2, sway=.3, lean=.05, foot=(0, 1), top=.12, turf=(.80, .86, .60)),
             extra=dict(SeaLedge=ledge_shelf, Shingle=shingle, Pillars=pillars, Arch=lambda K, s: arch(K, s, 8., 7.5, 2.2, 2.6)))
COAST_FACE = Face(scans=(('dark_rock_02', 1.), ('rock_face_03', .5)), ramp=((.020, .024, .022), (.098, .112, .102), (.215, .235, .210)), contrast=.95, beds=4, bed=.4, runs=.3, run=(.05, .055, .05), lichen=(((.26, .25, .17), .16, 9),), shine=.3, metres=8., seed=21, depth=.6)


# --- the rivers: Nha-Enasa, Tulmek, the gorges ------------------------------------------------------------------------------------
def river_tint(P, N, i):
    z = P[..., 2]; n = _noise(P, 61, 2.4, 3); wet = ease((.55 + .25 * n - z) / .4); moss = ease((N[..., 2] - .35 + .4 * n) / .3) * ease((z - .5) / .5); c = lit(i, .95, .18, .32, .08); return rgb(c, ((.48, .48, .48), .85 * wet), ((.70, .95, .40), .55 * moss))


def soil_tint(P, N, i):
    z = P[..., 2]; n = _noise(P, 63, 2.4, 3); wet = ease((.45 + .2 * n - z) / .4); c = lit(i, .94, .14, .30, .12); return rgb(c, ((.50, .46, .43), .85 * wet))


def sod(K, seed):
    """Pieces of the bank the river has undermined: they lie at its foot with their turf still on, tipped as they fell."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = Mesh()
    for i, (x, y, k, a) in enumerate(((0, 0, 1.35, .30), (1.25, -.35, .95, -.35), (.6, -.95, .55, .15), (-.95, -.45, .75, .55), (1.9, -1.05, .42, .25))): put(m, tipped(K, seed + i, k, a), (x, y, .0), g.normal(0, .5))
    m.far = None; m.seat = .5; m.high = .9; m.ends = []; return m


def tipped(K, seed, k, t):
    """One such piece, `k` metres long, turf up, turned over by `t` toward the water."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); q = stand(replace(K.bank, foot=(.1, .4), notch=(), hard=(), flute=0., sway=.1, lean=0., rough=(.07, .8)), seed, (k * .5, k * .36), k * .55, sides=9, taper=.06, square=.4, crown=.42, tris=min(430, int(110 + 230 * k)), tint=K.bank_tint or K.tint, cover=True, seat=.4, tile=K.bank_tile); V, P = q.face; edge = P[int(np.abs(V[:, 0, 2] - k * .40).argmin())] if P.ndim == 3 else None
    from parts import fringe
    fringe(K, q, g, 1.6, deep=.7)
    c, s = cos(t), sin(t); R = np.array(((1, 0, 0), (0, c, -s), (0, s, c)))
    for mat, rows in q.parts.items(): q.parts[mat] = [(p @ R.T, U, C, N @ R.T) for p, U, C, N in rows]
    q.hulls = [h @ R.T for h in q.hulls]; return q


def point_bar(K, seed, w=9., d=5., high=.42):
    """The inside of a bend, where the river lays down what it carried: gravel, long and low, coarse at its head."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); n = 30; X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, n), np.linspace(-d / 2, d / 2, n)); Q = np.stack((X, Y, 0 * X), -1); r = np.hypot(X / w * 2 + .35 * (Y / d * 2) ** 2, Y / d * 2) * (1 + .12 * _noise(Q, seed, 4, 2)); Z = high * (1 - ease(r)) ** .75 + .03 * _noise(Q, seed + 2, .9, 3) - .3 * ease((r - .82) / .25); P = np.stack((X, Y, Z), -1).reshape(-1, 3); F = cliff.grid(n, n); F = F[r.reshape(-1)[F].mean(1) < 1.12]; F = F[:, ::-1] if np.cross(P[F[0, 1]] - P[F[0, 0]], P[F[0, 2]] - P[F[0, 0]])[2] < 0 else F
    v, t = cliff.simplify(P, F, 200); N, _ = cliff.normals(v, t, .3); p = v[t]; m = Mesh(); wet = ease((.13 - p[..., 2]) / .12); cliff.lay(m, 'pebble', p, p[..., 0] + 3, p[..., 1] * 1.05 + 4, np.clip((.86 + .16 * _noise(p, seed + 4, 2.4, 3) - .42 * wet), .1, 1)[..., None] * np.array(K.grit), N)
    for i in range(16):
        k = int(g.integers(len(P))); s = g.uniform(.16, .30) + .42 * max(0, -P[k, 0] / w * 2) * g.random()
        if Z.reshape(-1)[k] > -.02: put(m, boulder(K.cliff, seed * 7 + i, s, tris=int(30 + 40 * s), worn=.32, sides=12, square=0, flat=.55, tint=K.tint, joints=0, beds=False), P[k] - (0, 0, .12 * s), g.uniform(0, 6), hull=s > .4)
    m.hull(np.concatenate((v * (.92, .92, 1), v * (.92, .92, 0) - (0, 0, .5)))[::3]); m.far = None; m.seat = .25; m.high = high; m.ends = []; return m


def ford(K, seed, length=7.):
    """A way over on foot: flat stones the river cannot shift, set a stride apart by whoever lives here."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = Mesh(); x = .0; i = 0
    while x < length:
        s = g.uniform(.85, 1.2); q = boulder(K.cliff, seed + i, s, tris=76, worn=.24, sides=8, square=.7, tip=.03, flat=.42, long=1.2, tint=K.tint, joints=0, beds=False, sink=.35); top = q.top; put(m, q, (x, .28 * np.sin(x * 1.1) + g.normal(0, .08), .30 - top + g.uniform(-.03, .03)), g.uniform(0, 6)); x += s * .5 + .50; i += 1
    for i in range(12): s = g.uniform(.2, .5); put(m, boulder(K.cliff, seed + 50 + i, s, tris=int(26 + 24 * s), worn=.32, sides=12, square=0, flat=.6, tint=K.tint, joints=0, beds=False), (g.uniform(-.3, length), g.choice((-1, 1)) * g.uniform(.7, 1.5), -.12), g.uniform(0, 6), hull=False)
    m.far = None; m.seat = .4; m.high = .3; m.ends = []; return m


def plunge(K, seed):
    """Where the fall comes down: a ring of worn rock round a deep place."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = Mesh()
    for i, (a, r, s) in enumerate(((-.2, 3.1, 1.7), (.5, 3.4, 2.4), (1.15, 3.2, 1.3), (1.7, 3.5, 1.9), (2.35, 3.1, 1.2), (2.9, 3.3, 2.2), (3.45, 3.0, 1.5))): q = boulder(K.cliff, seed + i, s, tris=int(66 * s), worn=.24, sides=9, square=.5, flat=.6, tint=K.tint, tile=K.tile); put(m, q, (cos(a) * r, -sin(a) * r, -.18 * s), g.uniform(0, 6))
    m.far = None; m.seat = .6; m.high = 1.; m.ends = []; return m


def river_landmark():
    """The White Stair: a fall of 10 m over black beds, with the ledge that goes behind the water. The water is the place's to give."""
    C = replace(RIVER.cliff, sway=.5); L, H = 26., 10.4; seed = 641; run_ = L - 6.; b = cliff.layers(C)[0]
    def shape(s, z, d):
        x = (s - L * .52) / 3.6; k = np.clip(np.searchsorted(b, z, 'right') - 1, 0, len(b) - 2); step = b[k]; chute = np.exp(-np.abs(x) ** 2.6); d = d - chute * (1.1 + .10 * step) + chute * .9 * ease(1 - (z - step) / .8) * (z < H - .3)
        t = np.clip((s - 3.) / run_, 0, 1) * H; q = ease((z - t + .12) / .18) * ease((t + 3. - z) / .7) * ease((s - 1.8) / .6) * ease((L - .8 - s) / .6); return d * (1 - q) + q * (np.minimum(d, .2) * .3 - 1.45 - .9 * chute)
    m = run(C, seed, L, H, shape=shape, tris=5800, limit=9000, tint=RIVER.tint, cover=True, back=4.2, h=.14, most=90, solid=.7); m.deep = 2.4; return m


RIVER = Kind('banks-river', 'River', tint=river_tint, bank_tint=soil_tint, rubble='rubble', grit=(.23, .23, .215), grow=None, roots=(2.4, 1.1, .026), out=.3, fringe=1., limit=1180, talus=dict(worn=.22, sides=9, square=.5),
             cliff=Country('river', seed=31, flow=.8, start=0.4375, row=(.32, 1.), beds=(.5, 2.4), proud=.50, joints=(1.6, 4.6), setback=.75, block=.26, stagger=.7, tilt=.12, crack=(.12, .34), seam=(.10, .26), wear=.17, rough=(.10, 1.6), chip=.34, sway=1.2, slant=.9, lean=.12, foot=(.7, .7), top=.14, turf=(.72, .92, .50)),
             bank=Country('river', seed=32, flow=.8, start=0.4375, row=(0., .32), beds=(.12, .42), proud=.11, joints=(.7, 2.2), setback=.14, block=.06, stagger=1., tilt=.05, crack=(.05, .09), seam=(.05, .06), wear=.06, rough=(.045, .8), chip=.12, sway=.6, lean=-.16, foot=(1.05, .40), top=.08, turf=(.72, .92, .50)),
             cap=Country('river', seed=33, flow=.8, start=0.4375, row=(.32, 1.), beds=(.3, .8), proud=.12, joints=(1., 3.), setback=.2, block=.08, wear=.12, chip=.14, sway=.3, lean=0., foot=(0, 1), top=.10, turf=(.72, .92, .50)),
             extra=dict(PointBar=point_bar, PointBarSmall=lambda K, s: point_bar(K, s, 5., 3., .3), Ford=ford, Plunge=plunge, Sod=sod))


def river_sheet():
    """Two grounds on one sheet: above, the silt and gravel a river laid down; below, the black stone it has worn."""
    from sheets.cliff import face
    from sheets.field import N, develop
    k = int(.32 * N); a = face(Face(scans=(('brown_mud_02', 1.), ('excavated_soil_wall', .55)), ramp=((.026, .020, .014), (.098, .076, .054), (.21, .172, .125)), contrast=.8, beds=13, bed=.7, bands=(((.030, .027, .024), .30), ((.165, .140, .105), .14)), runs=.2, run=(.08, .055, .035), shine=.12, metres=8., seed=31), False); b = face(Face(scans=(('rock_face_03', 1.), ('dark_rock_02', .5)), ramp=((.014, .015, .016), (.060, .062, .060), (.150, .155, .145)), contrast=.9, beds=5, bed=.4, runs=.3, run=(.045, .042, .035), shine=.45, metres=8., seed=32, hide=((.56, .76, .10), (.03, .77, .11), (.42, .50, .11))), False)
    c, h, s = (np.concatenate((p[:k], q[k:])) for p, q in zip(a[:3], b[:3])); c, h, s = develop(c.astype('f4'), h.astype('f4'), s.astype('f4'), 8., 'stone', .6); return np.clip(c, 0, 1), h, s, 8.


# --- the root banks: Murkwood, the Arnesian jungle, Blackwood ---------------------------------------------------------------------
def root_tint(P, N, i):
    z = P[..., 2]; n = _noise(P, 71, 2.1, 3); shelf = ease((N[..., 2] - .22 + .45 * n) / .35); drip = ease(.6 * _noise(P * (1, 1, .14), 72, 1.1, 3) + .35) * (N[..., 2] < .5); c = lit(i, .90, .2, .38, .08); return rgb(c, ((.55, .60, .52), .7 * drip), ((.64, .84, .44), .80 * shelf), ((.40, .42, .36), ease((.55 + .35 * n - z) / .4)))


def root_grow(K, name, m, g):
    """The trees above hold the bank together. A few great roots pour over its lip, part as they go down, cross each other, and go to
    ground or into the rock, thick to thin. Ferns and moss sit where water drips."""
    if not getattr(m, 'face', None) or name == 'cap': return
    V, P = m.face
    if name in ('outcrop', 'stack'): hang(m, P, V[..., 2], g, 7, (.5, m.high * .8), ('beard', 'moss'), (.4, .8), True); return
    L = float(np.ptp(V[0, :, 0])); low = min(1., m.high / 5); m.lean = L > 12 or m.high > 6 or name == 'hollow'; mouth = L / 2 if name == 'hollow' else 0.; x = g.uniform(.3, 1.6); left = 0
    while x < L - .3:                               # a tree's roots come over in a cluster, great and small, and then there is bare rock
        big = left == 0; left = int(g.integers(1, 3 if L > 12 and m.high > 6 else 4)) if big else left - 1; r = (g.uniform(.24, .38) if big else g.uniform(.09, .19)) * (.14 + .86 * low) * (1.15 if m.high > 6 else 1.); tone = g.uniform(.72, 1.)
        if name != 'stair' or not 1.4 < x < L - 1.4:
            def goal(at, wide, least=0.):
                d = g.normal(0, wide) * max(m.high, 5. - 1.2 * m.high); e = at + (d if abs(d) > least else least * g.choice((-1, 1)))      # on a low bank a root runs along more than down
                if name == 'hollow' and abs(e - L / 2) < 3.: e = L / 2 + 3. * (1 if e > L / 2 else -1) + g.normal(0, .2)
                if name == 'stair': e = min(max(e, .2), 1.3) if x < L / 2 else max(min(e, L - .2), L - 1.3)
                return min(max(e, .1), L - .1)
            way = root(m, x, None, goal(x, .16), -.35, r, g, shy=mouth, tone=tone)
            if way: shoulder(m, way[3][3], r, g)
            if way and r > .08: toes(m, way, r, g, tone)
            for _ in range(int(g.integers(2, 4 - m.lean)) if big and way else 0):
                k = int(g.integers(4, max(5, int(len(way) * .7)))); q, z, f, at = way[min(k, len(way) - 1)]; root(m, q, (z, at), goal(q, .26, .7), -.35 if g.random() < .6 else g.uniform(.05, .5) * z, f * g.uniform(.4, .62), g, shy=mouth, tone=tone)
            for _ in range(((4 if big else 1) if not m.lean else 1 * big) if way else 0):      # and threads, that hold in the cracks
                q, z, f, at = way[int(g.integers(4, len(way)))]; root(m, q, (z, at), goal(q, .12, .5), z - g.uniform(.6, 1.3), min(.045, f * .4), g, shy=mouth, tone=tone * .85)
        x += g.uniform(.35, .8) * (.45 + .55 * low) if left else g.uniform(2.2, 5.) * (.35 + .65 * low) * ((2.4 if L > 12 else 1.2) if m.high > 6 else 1.)
    hang(m, P, V[..., 2], g, int(3 + L * .7), (.25 * m.high, .92 * m.high), ('beard', 'beard', 'moss'), (.35, .85), False, (.6, .95))


def shoulder(m, at, r, g):
    """Turf that lies over a root where it leaves the ground: a swelling of the sward, torn at its lower edge."""
    n = 11; wide = g.uniform(1.2, 1.6); a = np.arange(n) * 2 * pi / n; h = np.array((-.42, .0, .30, .44)); w = np.array((.94, 1.08, .74, .30)); j = 1 + g.normal(0, .12, (4, n)); s = max(r, .07) * 1.6; V = np.stack([np.stack((np.cos(a) * w[k] * j[k] * s * wide, np.sin(a) * w[k] * j[k] * s, np.full(n, h[k] * s) + (g.normal(0, .16, n) * s if k == 0 else 0)), 1) for k in range(4)]); T = []
    for k in range(3):
        for i in range(n): q = (i + 1) % n; T += [(k, i), (k, q), (k + 1, q), (k, i), (k + 1, q), (k + 1, i)]
    P = np.array([V[t] for t in T]).reshape(-1, 3, 3); top = V[3].mean(0) + (0, 0, .1 * s); P = np.concatenate((P, [(V[3, i], V[3, (i + 1) % n], top) for i in range(n)])); N = P / (wide ** 2, 1., .3); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N += (0, 0, .5); N /= np.linalg.norm(N, axis=-1, keepdims=True); o = np.asarray(at) + (0, .22 * r, .86 * r + .03); k = np.clip(.62 + .5 * P[..., 2:] / s, .3, 1.) * np.array(ROOT_.cliff.turf); cliff.lay(m, 'turf', P + o, P[..., 0] + at[0], P[..., 1] - P[..., 2], np.clip(k, .03, 1), N, move=False)
    for i in range(n):
        if V[0, i, 1] < -.15 * s: q = (i + 1) % n; x, y = V[1, i] * .97 + o, V[1, q] * .97 + o; d = np.array((0, 0, -g.uniform(.12, .20) - .5 * r)); cliff.card(m, x, y, d, row='fringe', col=g.uniform(.6, .85), slide=float(at[0]) + i * .2, N=(0, -.7, .7))


def toes(m, way, r, g, tone):
    """A root spreads where it goes to ground: three or four toes, that run out and under."""
    q = [w for w in way if w[1] > .25][-1]; at = np.array(q[3]); f = q[2]; P = m.face[1]; j = int(np.linalg.norm(P[0, :, :2] - at[:2], axis=1).argmin()); a = P[0, min(j + 6, P.shape[1] - 1)] - P[0, max(j - 6, 0)]; o = np.array((a[1], -a[0], 0)); o /= max(np.linalg.norm(o), 1e-9); e = np.array((-o[1], o[0], 0))
    foot = P[max(0, int(np.abs(P[:, j, 2]).argmin()) - 2):int(np.abs(P[:, j, 2]).argmin()) + 3, max(0, j - 3):j + 4].reshape(-1, 3); far = float((foot @ o).max()) - at @ o
    for t in np.linspace(-1, 1, 3 if r < .2 or m.lean else 4) + g.uniform(-.2, .2):
        d = o * cos(t * 1.1) + e * sin(t * 1.1); l = g.uniform(.6, 1.1) * (.35 + 2.2 * r); b = at + o * max(far, 0); X = np.array([at, at * (.5, .5, 1) + b * (.5, .5, 0) + d * l * .15 - (0, 0, at[2] * .55), (*(b + d * l * .5)[:2], .35 * f), (*(b + d * l + e * g.normal(0, .1))[:2], -.22)]); cliff.tube(m, X, np.array((.75, .72, .5, .2)) * f, 5 - m.lean, _bark(X, g, tone * .75), slide=g.uniform(0, 4))


def root(m, x, start, end, to, r, g, back=1.3, shy=0., tone=None):
    """One root down a face: from under the turf and over the lip at x, or out of another root at start=(z, point); it feels its way
    along the hollows of the rock to height `to` at `end`. Gives its way as [(x, z, thickness, point)]."""
    from scipy.interpolate import CubicSpline
    V, P = m.face; step = float(np.ptp(V[0, :, 0])) / (P.shape[1] - 1); col = lambda q: int(np.clip(round(q / step), 4, P.shape[1] - 5)); j = col(x); top = float(V[m.lip, j, 2]) if start is None else start[0]
    if top < .45 or top - to < .5: return []
    def out(i, k):                                  # its way out there, and how far the rock stands out round it
        a = P[0, min(i + 9, P.shape[1] - 1)] - P[0, max(i - 9, 0)]; o = np.array((a[1], -a[0], 0)); o /= max(np.linalg.norm(o), 1e-9); w = P[max(0, k - 3):k + 4, max(0, i - 2):i + 3].reshape(-1, 3); return o, float((w @ o).max())
    if start is None:
        s = g.uniform(-.15, .15); j0 = col(x + s); k0 = m.lip + int(np.abs(np.linalg.norm(P[m.lip:, j, :2] - P[m.lip, j, :2], axis=1) - back).argmin()); k1 = (m.lip * 2 + k0) // 3; o, far = out(j, m.lip - 2); lip = P[m.lip, j]; pts = [P[k0, j0] - (0, 0, .25 + 1.3 * r), P[k1, col(x + s * .4)] - (0, 0, .20 + 1.2 * r), lip - o * (.35 * r) - (0, 0, .85 * r + .03), lip + o * (far - lip @ o + .22 * r) - (0, 0, 1.5 * r + .12)]; R = [r * .6, r * .9, r * 1.12, r * 1.18]; Q = [x] * 4; H = [top] * 3 + [top - 1.5 * r - .1]
    else: pts, R, Q, H = [start[1]], [r], [x], [top]
    n = int(np.clip((top - to) / (.95 if m.lean else .74), 5, 12)); sway = g.normal(0, .30, 2) * min(1.6, .5 + .35 * (top - to)); q = x; dz = (H[-1] - to) / n; f = r
    for i in range(1, n + 1):
        z = H[3 if start is None else 0] - dz * i; v = i / n; want = x + (end - x) * v + sway[0] * np.sin(pi * v) + sway[1] * np.sin(2 * pi * v); c = q + np.linspace(-.8, .8, 9) * dz; best = []
        for u in c:
            if shy and abs(u - shy) < 2.85 and z < 3.6: u = shy + 2.85 * (1 if u > shy else -1)
            a = col(u); k = int(np.abs(V[: m.lip, a, 2] - z).argmin()); o, far = out(a, k); best.append((far - P[k, a] @ o * 0 - (P[0, a] @ o), a, k, o, far, u))
        mean = np.mean([b[0] for b in best]); b = min(best, key=lambda b: 1.5 * (b[0] - mean) + (.35 + 1.2 * v) * abs(b[5] - want) + g.uniform(0, .30)); _, a, k, o, far, q = b; f = r * (1.05 - .72 * v ** .8) * g.uniform(.88, 1.14); p = P[k, a] + o * (far - P[k, a] @ o) * .9 + o * .25 * f; p[2] = z; pts.append(p); R.append(f); Q.append(q); H.append(z)
    X = np.array(pts); s_ = 4 if start is None else 1; X[s_:-1, :2] = .25 * X[s_ - 1:-2, :2] + .5 * X[s_:-1, :2] + .25 * X[s_ + 1:, :2]; X[-2, :2] = .25 * X[-3, :2] + .5 * X[-2, :2] + .25 * X[-1, :2]; X[s_:-1, :2] += (.5 * (X[s_ - 1:-2, :2] + X[s_ + 1:, :2]) - X[s_:-1, :2]) * .45
    if to > 0: X[-1] -= o * (r * .9)                  # it goes back into the rock
    l = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(X, axis=0), axis=1), .02))]; u = np.linspace(0, l[-1], int(len(X) * .97) + 1); u = np.unique(np.r_[u, (l[2] + l[3]) / 2, l[3]]) if start is None and r > .2 else u; cliff.tube(m, CubicSpline(l, X)(u), np.interp(u, l, R), (7 if r > .2 else 6 if r > .11 else 5 if r > .05 else 3) - (m.lean and r > .05), _bark(CubicSpline(l, X)(u), g, tone), slide=g.uniform(0, 4)); return list(zip(Q, H, R, X))


def _bark(X, g, tone=None):
    """A living root in a wet wood: dark, darker toward its foot, green where the damp stays on it."""
    green = ease((_noise(X, int(g.integers(99)), 1.3, 2) + .12) / .3)[:, None] * .75; return np.linspace(.80, .46, len(X))[:, None] * (tone or g.uniform(.72, 1.)) * (np.array((.92, .84, .74)) * (1 - green) + np.array((.62, .80, .40)) * green)


def root_arch(K, seed, span=4.6, high=3.4):
    """Roots that met over a path and grew into one another. A walker goes under them, and over them who can climb."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = Mesh(); n = 15; t = np.linspace(0, 1, n); legs = []; body = lambda t: np.stack((-np.cos(pi * t) * (span / 2 + .45), .30 * np.sin(pi * t * 2 + 1), np.sin(pi * t) ** .75 * high), 1)
    for i in range(11):
        r = g.uniform(.20, .30) if i < 4 else g.uniform(.07, .15); a = i * 2.4 + g.uniform(-.3, .3); tw = g.uniform(1.5, 4.) * g.choice((-1, 1)); q = (.30 if i < 4 else .46) * (1 + 1.5 * np.abs(np.cos(pi * t)) ** 4); s0, s1 = (0, 1) if i < 5 else sorted((g.uniform(-.0, .3), g.uniform(.6, 1.))); s = s0 + (s1 - s0) * t; c = body(s); b = body(np.clip(s + .02, 0, 1)) - body(np.clip(s - .02, 0, 1)); b /= np.linalg.norm(b, axis=1, keepdims=True); nx = np.stack((-b[:, 2], 0 * t, b[:, 0]), 1); w = a + tw * t; p = c + nx * (np.cos(w) * q)[:, None] + np.array((0, 1., 0)) * (np.sin(w) * q * 1.25)[:, None]
        if s0 == 0: p[0, 2] = -.6
        if s1 == 1 or s1 > .97: p[-1, 2] = -.6
        if i < 5: legs += [(p[0] * (1, 1, 0) + (0, 0, .55), p[2], r), (p[-1] * (1, 1, 0) + (0, 0, .55), p[-3], r)]
        cliff.tube(m, p, r * (1.35 - .5 * np.sin(pi * t)) * np.r_[(1, 1, 1) if s0 == 0 else (.06, .45, .8), np.ones(n - 6), (1, 1, 1) if s1 > .97 else (.8, .45, .06)], 7 if i < 4 else 5, _bark(p, g), slide=g.uniform(0, 4))
    for o, up, r in legs:                           # each leg spreads its own toes, out of its own side
        for _ in range(2 if r > .19 else 1): a = g.uniform(-1.5, 1.5) + (pi if o[0] < 0 else 0); d = np.array((cos(a), sin(a), 0)); l = g.uniform(.7, 1.5); X = np.array((o * (1, 1, .9), o * (1, 1, .45) + d * r * 1.1, o * (1, 1, 0) + d * (r + .45 * l) + (0, 0, .05), o * (1, 1, 0) + d * (r + l) - (0, 0, .25))); cliff.tube(m, X, np.array((.8, .62, .40, .15)) * r, 6, _bark(X, g) * .8, slide=g.uniform(0, 4))
    c = body(np.linspace(.12, .88, 9))
    for q in c: a = g.uniform(-.5, .5); s = g.uniform(.25, .95); d = np.array((cos(a), sin(a), g.uniform(-.3, .3))) * s * .5; y = g.choice((-1, 1)); o = q + (g.normal(0, .25), y * .42, g.uniform(-.1, .2)); x, e = (o - d, o + d) if y < 0 else (o + d, o - d); cliff.card(m, x, e, (0, y * .15, -s), cell=('beard', 'moss')[int(g.integers(2))], col=g.uniform(.6, .95), bow=.05, N=(0, y * .8, .6))
    from scipy.spatial import ConvexHull
    for k in range(8): e = body(np.array((k / 8, k / 8 + .0625, (k + 1) / 8))); p = np.concatenate([e + (x, y, z) for x in (0,) for y in (-.55, .55) for z in (-.45, .45)]); m.hull(p[ConvexHull(p, qhull_options='QJ').vertices])
    m.far = None; m.seat = .6; m.high = high; m.ends = []; return m


def root_landmark():
    """The Held Rock: a crag of 14 m that the jungle has by the throat; its roots are the stair."""
    C = replace(ROOT_.cliff, setback=.28, chip=.2, foot=(1.2, 1.4), wear=.12); m = pillar(C, 743, (5.6, 4.8), 14.5, root_tint, sides=7, taper=.18, out=.4, wide=1.45, climb=10.6, pitch=4.9, seat=1.6, crown=.06, square=.8, h=.13, tris=5800, cover=True); g = np.random.default_rng(8); V = m.face[0]; n = V.shape[1]; Z = V[..., 2]
    from scipy.interpolate import CubicSpline
    L = np.linalg.norm(V[:, :, :2] - V[:, :, :2].mean(1, keepdims=True), axis=-1); lip = int(np.argmax(Z.mean(1) > .93 * Z.mean(1).max()))
    for i in range(13):                             # each comes out from under the turf on its top, goes over the edge and down every step of the rock, touching it, and into the ground
        a = (i + g.uniform(-.3, .3)) / 13 * n; r = g.uniform(.16, .34); w = g.normal(0, .5); j = int(a) % n; k = lip; pts, R = [], []
        for f, dz in ((.50, -.55), (.80, .10)): q = lip + int(np.abs(L[lip:, j] - f * L[lip, j]).argmin()); pts.append(V[q, j] + (0, 0, dz * r)); R.append(r)
        while k > 0 and Z[k, j] > -.35:
            c = V[k, :, :2].mean(0); d = V[k, j, :2] - c; d /= max(np.linalg.norm(d), 1e-6); near = V[max(0, k - 2):k + 3][:, [(j + o) % n for o in (-2, 0, 2)]].reshape(-1, 3); far = float(((near[:, :2] - c) @ d).max()); pts.append(np.array((*(c + d * (far + .30 * r)), Z[k, j] + .30 * r))); R.append(r); r *= .965; w = .6 * w + g.normal(0, .35); a += w * n / 34; went = 0.
            while k > 0 and went < .75: k -= 1; went += float(np.linalg.norm(V[k, j] - V[k + 1, j]))
            j = int(a) % n
        X = np.array(pts); X[3:-1] = .2 * X[2:-2] + .6 * X[3:-1] + .2 * X[4:]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; u = np.linspace(0, l[-1], int(len(X) * 1.5)); v = u / l[-1]; Y = CubicSpline(l, X)(u); Y[-1, 2] = min(Y[-1, 2], -.35)
        cliff.tube(m, Y, np.interp(u, l, R) * (1 - .45 * v) * (1 - .4 * ease((v - .9) / .1)), 7, _bark(Y, g), slide=g.uniform(0, 4))
        for _ in range(2): q = int(g.integers(len(Y) // 3, len(Y) - 3)); s = Y[q]; o = Y[q + 2] - s; e = np.array((-s[1], s[0], 0)) / max(np.linalg.norm(s[:2]), 1e-6) * g.choice((-1, 1)); X = np.array((s, s + .35 * o + .30 * e, s + .8 * o + .55 * e - .25 * r * s / max(np.linalg.norm(s), 1e-6), s + 1.1 * o + .8 * e - s * (.05, .05, 0))); cliff.tube(m, X, np.array((.6, .5, .35, .1)) * r, 4, _bark(X, g), slide=g.uniform(0, 4))
    hang(m, V, Z, g, 26, (1., m.high * .95), ('beard', 'moss'), (.5, 1.1), True, (.6, .95)); return m


ROOT_ = Kind('rocks-root-bank', 'Root', tint=root_tint, rubble='rubble', grit=(.16, .18, .115), grow=root_grow, fringe=1., talus=dict(worn=.16, sides=8, square=.6), limit=1080,
             cliff=Country('root', seed=41, flow=.8, start=0.344, beds=(.5, 1.8), proud=.26, joints=(1.2, 3.6), setback=.42, block=.12, stagger=.6, crack=(.10, .28), seam=(.08, .14), wear=.10, rough=(.07, 1.1), chip=.22, sway=.6, lean=.08, foot=(.8, .8), top=.16, turf=(.46, .62, .42), area=6.5),
             bank=Country('root', seed=42, flow=.8, start=0.344, beds=(.3, .8), proud=.12, joints=(.8, 2.4), setback=.22, block=.06, stagger=.9, crack=(.07, .14), seam=(.06, .07), wear=.11, rough=(.07, .8), chip=.14, sway=.5, lean=.10, foot=(.7, .5), top=.12, turf=(.46, .62, .42)),
             cap=Country('root', seed=43, flow=.8, start=0.344, beds=(.3, .8), proud=.12, joints=(1., 2.6), setback=.24, block=.08, wear=.10, chip=.16, sway=.4, lean=0., foot=(0, 1), top=.12, turf=(.46, .62, .42)), out=.2, extra=dict(RootArch=root_arch))
ROOT_FACE = Face(scans=(('rock_wall_02', 1.), ('mossy_rock', .45)), ramp=((.014, .017, .012), (.082, .090, .066), (.19, .20, .155)), contrast=.95, beds=5, bed=.45, runs=.45, run=(.028, .032, .022), lichen=(((.050, .076, .026), .34, 5), ((.17, .20, .12), .12, 14)), shine=.42, metres=8., seed=41, depth=.7)


# --- red clay: Okuwun-Rahei, the rises of Hatandros Bight, Nushara's mounds ---------------------------------------------------------
def clay_tint(P, N, i):
    z = P[..., 2]; band = np.zeros_like(z)
    for h, thick, _ in CLAY.cliff.hard: band = np.maximum(band, ease((thick / 2 + .10 - np.abs(z - h)) / .14))
    n = _noise(P * (.3, .3, 1), 81, 2.2, 3); wash = ease(.5 + _noise(P * (1, 1, .1), 82, 1., 3)) * (N[..., 2] < .6); c = lit(i, .92, .22, .26, .05); return rgb(c, ((.72, .55, .50), .8 * band * i['own']), ((1.04, .92, .82), .5 * ease(.3 + n)), ((.82, .74, .70), .45 * wash), ((.62, .56, .54), ease((.35 - z) / .4)))


def clay_shape(q, L, high):
    """Rain has cut it: sharp gullies that start near the top, run together and widen as they go down, with knife-edged ribs between."""
    def f(s, z, d):
        t = np.clip(1 - z / high, 0, 1.1); a, b = (np.abs(_noise(np.stack((s + .35 * np.sin(z * .8 + q), 0 * s, z * k), -1), q + i, w, 2)) for i, k, w in ((3, .16, 3.4), (4, .28, 1.25))); return d + ease((high - z) / 1.2) * ((.35 + 1.5 * t) * (2.1 * np.minimum(a, .55) - .55) + (.22 + .40 * t) * (2. * np.minimum(b, .5) - .45))
    return f


def slump(K, seed, w=6.5):
    """A piece of the rise that came away whole and slid: it keeps its turf, tipped back, and has cracked across."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = fan(K, seed, w, 1.0, 3.2, tris=150, blocks=5, size=(.3, .7))
    for i, (x, y, k, a) in enumerate(((1.9, -.9, 2.5, -.34), (4.3, -1.2, 2.0, -.28), (3.2, -2.4, 1.2, .25))): put(m, tipped(K, seed + i, k, a), (x, y, .22), g.normal(0, .35))
    m.seat = .5; m.high = 1.8; return m


def mound(K, seed):
    """A lone mound, low, rounded and gullied, as they stand all over Nushara."""
    m = stand(replace(K.cliff, hard=((1.5, .22, .22),), foot=(1.4, .9)), seed, (3.6, 3.), 3.2, sides=9, taper=.42, crown=.35, square=.25, tris=1100, tint=K.tint, seat=1.); return m


def pinnacles(K, seed):
    """What rain leaves where a harder lump kept the clay under it dry: a few sharp cones, close together."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = Mesh(); far = Mesh()
    for i, (x, y, h, w) in enumerate(((0, 0, 4.6, 1.55), (2.3, .5, 3.3, 1.25), (-1.9, .7, 2.7, 1.1), (1.1, -1.2, 1.9, .85))): q = stand(replace(K.cliff, foot=(.7, .8), hard=((h * .42, .16, .12),), flute=.60, setback=.2, chip=.2, lean=0., sway=.35, rough=(.09, .6)), seed + 11 * i, (w, w * g.uniform(.7, 1.)), h, sides=7, taper=(.72, .60, .66, .5)[i], crown=(.2, .5, .3, .6)[i], square=.25, tris=300, tint=K.tint, seat=1., lean=(g.normal(0, .15), 0)); far.add(q.far, (x, y, 0)); put(m, q, (x, y, 0))
    m.far = far; m.seat = 1.; m.high = 4.6; m.ends = []; return m


def clay_landmark():
    """The Red Chair: what is left of a rise when rain has had the rest: 15 m, a hard red seat at every band."""
    C = replace(CLAY.cliff, foot=(2.2, 2.0), flute=.42, hard=((3.9, .4, .35), (8.3, .4, .35), (12.6, .5, .4)), wear=.10); return pillar(C, 843, (6.0, 5.0), 15., clay_tint, sides=9, taper=.26, out=.25, wide=1.45, climb=10.8, pitch=5., rugged=1., seat=1.8, crown=.05, square=.35, h=.14, tris=5800)


_clay = dict(proud=.06, joints=(3., 7.), setback=.12, crack=(.06, .02), block=.0, stagger=0., slant=.35, chip=.0, seam=(.05, .05), wear=.07)
CLAY = Kind('rocks-red-clay', 'Clay', tint=clay_tint, rubble='rubble', shape=clay_shape, grit=(.52, .215, .135), fringe=.6, talus=dict(worn=.20, sides=7, square=.6), skip=('Laid15',),
            cliff=Country('clay', seed=51, flow=.8, start=0.3125, beds=(.5, 1.7), flute=.62, hard=((1.75, .22, .16), (4.3, .26, .22), (7.4, .30, .24)), lean=.24, foot=(1.5, 1.2), rough=(.06, .8), sway=.8, top=.22, turf=(1.0, .92, .46), **_clay),
            bank=Country('clay', seed=52, flow=.8, start=0.3125, beds=(.3, .8), flute=.50, hard=((.62, .14, .08), (1.35, .16, .12), (2.35, .20, .14)), lean=.20, foot=(.55, .5), rough=(.08, .7), sway=.8, top=.12, turf=(1.0, .92, .46), **{**_clay, 'joints': (.7, 1.6), 'setback': .2}),
            cap=Country('clay', seed=53, flow=.8, start=0.3125, beds=(.3, .6), joints=(2., 4.6), setback=.18, block=.03, crack=(.08, .06), wear=.06, rough=(.05, .8), chip=.16, sway=.4, lean=0., foot=(0, 1), top=.12, turf=(1.0, .92, .46)),
            extra=dict(Slump=slump, Mound=mound, Pinnacles=pinnacles, ClayArch=lambda K, s: arch(K, s, 6., 6., 1.9, 3., cell=2.6, C=replace(K.cliff, proud=.12), cover=True)))
CLAY_FACE = Face(scans=(('excavated_soil_wall', 1.), ('brown_mud', .55)), ramp=((.085, .030, .018), (.265, .105, .060), (.375, .178, .105)), contrast=.52, hide=((.345, .73, .075), (.665, .28, .075), (.09, .55, .075), (.22, .12, .07), (.845, .79, .03)), beds=8, bed=.16, bands=(((.20, .065, .040), .20), ((.31, .155, .095), .10)), runs=.45, run=(.20, .075, .042), dust=.04, shine=.10, metres=8., seed=51, depth=.75)


# --- the grey ridges: Aunike, the Valley of Storms, Aphon --------------------------------------------------------------------------
def ridge_tint(P, N, i):
    n = _noise(P, 91, 2.6, 3); up = ease((N[..., 2] - .3 + .3 * n) / .4); lic = ease(.15 + 1.1 * _noise(P, 92, 1.5, 3)); rust = ease(-.1 + .9 * _noise(P * (.5, .5, 1.2), 93, 2.4, 3)) * i['own']; c = lit(i, .92, .2, .38, .10); return rgb(c, ((1.12, 1.14, .92), .7 * up * lic), ((1.10, .90, .66), .45 * rust), ((.60, .60, .53), .75 * ease((.42 + .16 * n - P[..., 2]) / .5)))


def slope(K, seed, length=10., high=3.6):
    """The long side of a tilted bed: a slab you can walk up, stepped where a sheet of it has gone."""
    C = replace(K.cliff, lean=1.75, dip=0., beds=(.35, 1.), proud=.16, top=.06, joints=(2., 5.), setback=.18, block=.16, stagger=1., crack=(.08, .06), seam=(.05, .04), wear=.09, rough=(.12, .8), foot=(.5, .4), sway=.7, chip=.10, seed=K.cliff.seed + 7); m = run(C, seed, length, high, tris=int(74 * length), tint=K.tint, cover=False, back=2.2, seat=.8, h=.10, solid=.8); m.set_back = 1.75 * high + .6; return m


def tilted(K, seed):
    """Beds on edge breaking through the grass, all leaning one way."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = Mesh(); far = Mesh()
    for i, (x, y, k, dip) in enumerate(((0, .2, 2.9, .62), (1.5, -.3, 3.7, .70), (3.0, .3, 2.7, .58), (4.1, -.4, 1.7, .74), (-1.2, -.5, 1.5, .5))):
        q = boulder(K.cliff, seed + i, k, tris=int(172 * k), tint=K.tint, tile=K.tile, worn=.11, sides=6, flat=.44, long=1.1, joints=0, beds=False, sink=.0, tip=.05, grid=88); c, s = cos(dip), sin(dip); R = np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))
        for p in (q, q.far) if q.far else (q,):
            for mat, rows in p.parts.items(): p.parts[mat] = [(P @ R.T, U, C, N @ R.T) for P, U, C, N in rows]
        q.hulls = [h @ R.T for h in q.hulls]; z = -.24 * k
        if q.far: far.add(q.far, (x, y, z), g.normal(0, .06))
        put(m, q, (x, y, z), g.normal(0, .06))
    m.far = far if far.parts else None; m.seat = .6; m.high = 2.3; m.ends = []; return m


def ridge_landmark():
    """The Listening Stone: the summit rock of a ridge, 13 m, all its beds tipped to the west, and a way up between them."""
    C = replace(RIDGE.cliff, dip=0., setback=.34, chip=.28, foot=(1., 1.2), wear=.06); return pillar(C, 943, (5.8, 4.4), 13.5, ridge_tint, sides=5, taper=.34, out=.7, wide=1.3, pitch=5., climb=10.5, lean=(3.4, .4), seat=1.8, crown=.22, square=1., h=.13, tris=5800)


_ridge = dict(joints=(.8, 2.8), tilt=.10, slant=1.3, chip=.24, wear=.085, turf=(1.02, .98, .62))
RIDGE = Kind('rocks-ridge', 'Ridge', tint=ridge_tint, grit=(.37, .365, .34), fringe=.7, talus=dict(worn=.12, sides=6, flat=.55), small=(1.9, .32, (2.6, 2.6)),
             cliff=Country('ridge', seed=61, flow=.8, start=0.0625, beds=(.35, 1.5), proud=.32, dip=.42, setback=.42, block=.18, stagger=.7, crack=(.08, .30), seam=(.06, .14), rough=(.06, .9), sway=.6, lean=.10, foot=(.7, .8), top=.30, **_ridge),
             bank=Country('ridge', seed=62, flow=.8, start=0.0625, beds=(.2, .6), proud=.14, dip=.22, setback=.2, block=.08, stagger=.8, crack=(.06, .14), seam=(.05, .07), rough=(.05, .7), sway=.4, lean=.30, foot=(.6, .5), top=.12, **{**_ridge, 'slant': .6}),
             cap=Country('ridge', seed=63, flow=.8, start=0.0625, beds=(.25, .7), proud=.14, dip=.16, setback=.24, block=.10, stagger=.6, rough=(.05, .8), sway=.4, lean=0., foot=(0, 1), top=.14, **_ridge),
             extra=dict(Slope06=lambda K, s: slope(K, s, 6.), Slope10=slope, Tilted=tilted))
RIDGE_FACE = Face(scans=(('cliff_side', 1.), ('marble_cliff_05', .45)), ramp=((.095, .092, .082), (.225, .222, .204), (.37, .366, .338)), contrast=.55, beds=7, bed=.5, runs=.25, run=(.10, .095, .08), lichen=(((.42, .43, .33), .26, 10), ((.36, .27, .10), .10, 16), ((.10, .105, .085), .20, 7)), shine=.12, metres=8., seed=61, depth=.5)


KINDS = {k.id: k for k in (MESA, MUD, COAST, RIVER, ROOT_, CLAY, RIDGE)}
SHEETS = dict(mesa=MESA_FACE, mud=MUD_FACE, coast=COAST_FACE, river=river_sheet, root=ROOT_FACE, clay=CLAY_FACE, ridge=RIDGE_FACE)
LANDMARK = {'rocks-mesa': mesa_landmark, 'rocks-black-coast': coast_landmark, 'banks-river': river_landmark, 'rocks-root-bank': root_landmark, 'rocks-red-clay': clay_landmark, 'rocks-ridge': ridge_landmark}
GROWS = {'rocks-mesa': ('dry grass', 'thornbush', 'low shrub'), 'banks-mud': ('reed', 'mangrove seedling', 'marsh grass'), 'rocks-black-coast': ('salt grass', 'sea thrift'), 'banks-river': ('fern', 'reed', 'river grass'), 'rocks-root-bank': ('fern', 'broadleaf', 'moss cushion', 'mushroom'), 'rocks-red-clay': ('dry grass', 'low shrub'), 'rocks-ridge': ('grass tuft', 'scrub', 'low shrub')}
SHINE = dict(mud=.7, coast=.45, river=.45, root=.45)       # wet stone and wet mud
UNDERFOOT = dict(mud='dirt', clay='dirt')
SAY = {}
