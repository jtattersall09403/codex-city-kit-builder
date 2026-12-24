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
from parts import Kind, fan, pillar, put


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


MESA = Kind('rocks-mesa', 'Mesa', stack=True, grit=(1., .95, .84), tint=mesa_tint,
            cliff=Country('mesa', seed=3, beds=(.45, 3.), proud=.2, joints=(1., 3.8), setback=.45, block=.13, stagger=.2, crack=(.07, .3), seam=(.06, .1), wear=.05, lean=.045, foot=(.45, .9), turf=(1.15, 1.02, .72)),
            bank=Country('mesa', seed=4, beds=(.25, .8), proud=.10, joints=(.7, 2.2), setback=.18, block=.08, stagger=.7, crack=(.05, .12), seam=(.05, .08), wear=.09, rough=(.06, .8), chip=.16, sway=.2, lean=.28, foot=(.5, .5), turf=(1.15, 1.02, .72)),
            cap=Country('mesa', seed=5, beds=(.35, .8), proud=.10, joints=(1.2, 3.), setback=.22, block=.08, stagger=.3, crack=(.07, .3), seam=(.05, .08), wear=.05, lean=.0, foot=(0, 1), chip=.16, sway=.25, slant=.2, top=.08, turf=(1.15, 1.02, .72)),
            talus=dict(worn=.06, sides=6))
MESA_FACE = Face(scans=(('marble_cliff_03', 1.), ('marble_cliff_01', .45)), ramp=((.30, .24, .17), (.66, .60, .48), (.82, .78, .67)), beds=6, bed=.5, metres=5., runs=.25, run=(.24, .19, .13), dust=.35, contrast=.52, hide=((.85, .32, .13), (.172, .90, .075)), seed=4, depth=.35)


def mesa_landmark():
    """The leaning pillar: a column the cliff left behind, 19 m tall, with a piece of the hard cap still on it and a way worn round it."""
    C = replace(MESA.cliff, setback=.22, chip=.2, foot=(.9, 1.6), wear=.13, crack=(.10, .22), rough=(.05, 1.4)); return pillar(C, 377, (5.3, 4.6), 18.6, mesa_tint, sides=7, taper=.12, out=.5, lean=(2.2, -.6), seat=1.6, crown=.03, square=.9, h=.13)


# --- the mud banks: Kotherra, Topal Bay, Althii, the bights ---------------------------------------------------------------------
def mud_tint(P, N, i):
    z = P[..., 2]; wet = ease((.55 - z + .16 * _noise(P, 41, 2.2, 3)) / .4); drift = np.exp(-((z - .62 - .07 * _noise(P * (1, 1, 0), 42, 2., 2)) / .06) ** 2) * (N[..., 2] < .9); weed = ease(.2 + _noise(P, 43, 1.6, 3)) * ease((.35 - z) / .3)
    c = lit(i, 1.0, .14, .30, .05); return rgb(c, ((.50, .43, .42), wet), ((.62, .56, .46), .7 * drift), ((.60, .72, .42), .45 * weed))


def mud_grow(K, name, m, g):
    """Crabs live in it, and the last flood left its sticks along one line."""
    if name != 'bank' or m.high < .3 or not hasattr(m, 'face'): return
    V, P = m.face; row = V[: m.lip, :, 2]
    for _ in range(int(3 + m.length * .9) if m.length > 3 else 3):
        j = int(g.integers(4, V.shape[1] - 4)); z = g.uniform(.08, min(.7, .8 * m.high)); k = int(np.abs(row[:, j] - z).argmin()); 
        if not 1 < k < m.lip - 1: continue
        n = np.cross(P[k, j + 1] - P[k, j - 1], P[k + 1, j] - P[k - 1, j]); n = n / max(np.linalg.norm(n), 1e-9); n = -n if n[1] > 0 else n; crab(m, P[k, j], n, g.uniform(.035, .06), g)


def crab(m, at, n, r, g):
    """A crab's hole: a dark pit in a ring of pellets it threw out."""
    a = np.cross(n, (0, 0, 1.)); a /= max(np.linalg.norm(a), 1e-6); b = np.cross(n, a); t = np.arange(7) * 2 * pi / 6; c, s = np.cos(t), np.sin(t); q = lambda k, h: at + n * h + (a * c[:, None] + b * s[:, None]) * k * r; o, e, i = q(2.1, -.01), q(1.3, .028 * g.uniform(.8, 1.4)), q(.75, .004)
    for k in range(6):
        for u, v, col in ((o, e, .78), (e, i, .42)): f = np.array((u[k], u[k + 1], v[k + 1], v[k])); f = f if np.cross(f[1] - f[0], f[2] - f[0]) @ (n + (at + n - f.mean(0)) * 0) > 0 else f[::-1]; m.quad('mud', *f, f[:, [0, 2]] / 3.3, (col * .8, col * .72, col * .70))
    f = [i[0], i[2], i[3], i[5]]; f = np.array(f) if np.cross(f[1] - f[0], f[2] - f[0]) @ n > 0 else np.array(f[::-1]); m.quad('mud', *f, f[:, [0, 2]] / 5, (.05, .04, .04))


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
    g = np.random.default_rng(seed); m = Mesh(); top = np.array((g.normal(0, .1), g.normal(0, .1), high * .62))
    for i in range(11):
        a = i * 2.4 + g.uniform(-.3, .3); r = wide / 2 * g.uniform(.5, 1.1); e = np.array((cos(a) * r, sin(a) * r, -.45)); h = g.uniform(.0, .35); t = np.linspace(0, 1, 6)[:, None]; bow = np.array((cos(a) * r * .55, sin(a) * r * .55, .42 * high * g.uniform(.6, 1.1))); p = (1 - t) ** 2 * (top + (0, 0, h)) + 2 * t * (1 - t) * (bow + (0, 0, .5 * high)) + t ** 2 * e; p[1:-1] += g.normal(0, .035, (4, 3)); cliff.tube(m, p, np.linspace(.085, .035, 6) * g.uniform(.7, 1.25), 6, np.linspace(.85, .38, 6), slide=g.uniform(0, 4))
        if g.random() < .6: k = p[3]; b = a + g.uniform(-.9, .9); q = np.array([k, k + (cos(b) * .22, sin(b) * .22, .02), k + (cos(b) * .40, sin(b) * .40, -k[2] - .4)]); cliff.tube(m, q, (.035, .03, .022), 5, np.linspace(.75, .4, 3), slide=g.uniform(0, 4))
    lean = np.array((g.normal(0, .25), g.normal(0, .25), 1.)); cliff.tube(m, [top - (0, 0, .12), top + lean * .4, top + lean * (high * .55)], (.17, .15, .11), 8, .8, slide=1., cap=True)
    q = boulder(K.bank, seed + 1, 1.5, tris=120, worn=.3, sides=10, square=0, flat=.45, tint=mud_tint, joints=0, beds=False); m.add(q, (0, 0, -.22), 1., 1.)
    m.hull([(x, y, z) for x in (-.3, .3) for y in (-.3, .3) for z in (0, high)]); m.far = None; m.seat = .4; m.high = high; m.ends = []; return m


def drift(K, seed, length=5.):
    """The line the last high water left: sticks, reed stalks and a branch, all lying much one way."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = Mesh()
    for i in range(30):
        x = g.uniform(0, length); y = .22 * np.sin(x * 1.3) + g.normal(0, .13); a = g.normal(0, .42) + (pi if g.random() < .5 else 0); l = g.uniform(.25, 1.1) * (1.9 if i < 3 else 1); r = l * g.uniform(.012, .022) * (1.5 if i < 3 else 1); z = r + g.uniform(0, .07); d = np.array((cos(a), sin(a), g.normal(0, .05))) * l; o = np.array((x, y, z)); cliff.tube(m, [o - d / 2, o + (0, g.normal(0, .04), g.uniform(0, .03)), o + d / 2], (r, r * .9, r * .55), 5 if i < 3 else 4, g.uniform(.55, 1.05), slide=g.uniform(0, 4))
    m.far = None; m.seat = .05; m.high = .2; m.ends = []; return m


MUD = Kind('banks-mud', 'Mud', has=('bank', 'made', 'way'), heights=(('04', .4), ('08', .8), ('15', 1.5)), skip=('Laid15',), tint=mud_tint, grit=(.70, .44, .33), rubble='rubble', grow=mud_grow, fringe=.8,
           cliff=Country('mud', seed=11), cap=Country('mud', seed=11), bank=Country('mud', seed=12, beds=(.14, .42), proud=.035, joints=(.9, 2.6), setback=.10, block=.03, stagger=.9, tilt=.10, crack=(.06, .07), seam=(.05, .03), wear=.12, rough=(.045, .8), chip=.05, sway=.42, slant=.6, lean=.62, foot=(.75, .30), top=.07, turf=(.82, .95, .55)),
           extra=dict(Slick=slick, SlickSmall=lambda K, s: slick(K, s, 4., 3.2, .22), Stranded=stranded, StrandedLow=lambda K, s: stranded(K, s, 1.9, .9), Drift=drift))
MUD_FACE = Face(scans=(('brown_mud_03', 1.), ('brown_mud', .5)), ramp=((.045, .022, .014), (.200, .108, .068), (.36, .225, .155)), contrast=.6, beds=9, bed=.35, runs=.15, run=(.09, .055, .04), shine=.55, metres=4., seed=11, depth=.5)


# --- the black coast: Hatandros' heads, Skeith ------------------------------------------------------------------------------------
def coast_tint(P, N, i):
    z = P[..., 2]; n = _noise(P, 51, 2.4, 3); wet = ease((1.35 + .35 * n - z) / .35); weed = wet * ease(.55 + .9 * _noise(P, 52, 1.1, 3)) * ease((1.15 + .3 * n - z) / .3); barn = np.exp(-((z - 1.32 - .25 * n) / .20) ** 2) * ease(.35 + _noise(P, 53, .6, 3)); lic = ease(.05 + 1.1 * _noise(P, 54, 2.2, 3)) * ease((z - 3.) / 2.); up = ease((N[..., 2] - .5) / .3)
    c = lit(i, .92, .2, .36, .10) + .06 * up; return rgb(c, ((.52, .56, .54), .8 * wet), ((.52, .50, .20), .8 * weed), ((1.75, 1.72, 1.58), .55 * barn), ((1.35, 1.22, .74), .40 * lic))


def coast_grow(K, name, m, g):
    """Weed hangs from the rock as high as the tide reaches."""
    if not getattr(m, 'face', None) or name not in ('run', 'bank', 'outcrop', 'hollow', 'stack'): return
    V, P = m.face; closed = P is V; n = P.shape[1]; hang(m, P, V[..., 2], g, int(np.clip(m.length * 2.2 if hasattr(m, 'length') and not closed else 12, 5, 26)), (.35, 1.15), ('weed', 'weed2'), (.42, .75), closed)


def hang(m, P, Z, g, count, band, cells, size, closed=False, col=(.8, 1.), row=None):
    """Cards on a face, each hung from a point of it and laid along what is below."""
    c = P[..., :2].mean((0, 1)); rows, cols = P.shape[:2]
    for _ in range(count):
        j = int(g.integers(1, cols - 2)); z = g.uniform(*band); k = int(np.abs(Z[:, j] - z).argmin())
        if abs(Z[k, j] - z) > .15 or not 2 < k < rows - 2: continue
        s = g.uniform(*size); e = P[k, min(j + 1, cols - 1)] - P[k, j - 1]; e[2] = 0; l = np.linalg.norm(e); e = e / max(l, 1e-6); n = np.array((e[1], -e[0], 0)); n = n if (n[:2] @ (P[k, j, :2] - c) > 0 if closed else n[1] <= abs(n[0])) else -n; a = P[k, j] + n * .05; low = Z[k, j] - s; q = int(np.abs(Z[:, j] - low).argmin()); down = np.array((0, 0, -s)) + n * float(np.clip((P[q, j] - P[k, j]) @ n, -.1, .5)); t = g.uniform(-.25, .25); w = e * s * .55 + np.array((0, 0, t * s * .3)); x, y = (a - w, a + w)
        if np.cross(y - x, down) @ n < 0: x, y = y, x
        cliff.card(m, x, y, down, cell=cells[int(g.integers(len(cells)))], col=g.uniform(*col), bow=.05, N=(*(n[:2] * .8), .6))


def ledge_shelf(K, seed, w=9., d=5.5):
    """The step the sea has cut at the foot of the cliff: flat, cracked, holding pools."""
    m = stand(replace(K.cliff, rough=(.07, 1.3), foot=(.4, .5), notch=(), setback=.3, sway=.2, lean=0.), seed, (w / 2, d / 2), .85, sides=8, taper=.05, crown=.03, square=.6, tris=760, tint=K.tint, seat=1.); K.grow(K, 'outcrop', m, np.random.default_rng(seed)); return m


def shingle(K, seed, length=8., out=3.6, high=.7): return fan(K, seed, length, high, out, tris=200, blocks=12, size=(.18, .6), row='pebble')


def pillars(K, seed):
    """Three pillars the sea has almost parted from the land."""
    from lite.mesh import Mesh
    m = Mesh(); g = np.random.default_rng(seed); far = Mesh()
    for i, (x, y, h, r) in enumerate(((0, 0, 6.8, 1.25), (2.5, .5, 5.1, 1.1), (4.6, -.4, 3.2, .95))): q = stand(K.cliff, seed + i, (r, r * .85), h, sides=5, taper=.22, square=.95, crown=.18, tris=430, seat=1.3, tint=K.tint, lean=(g.normal(0, .25), 0)); K.grow(K, 'outcrop', q, g); far.add(q.far, (x, y, 0)); m.add(q, (x, y, 0), 0., 1.)
    m.far = far; m.seat = 1.3; m.high = 6.8; m.ends = []; return m


def coast_landmark():
    """The Grey Tooth: a spire of the black coast, 26 m, with the way the wreckers cut up it."""
    C = replace(COAST.cliff, setback=.30, chip=.25, foot=(1.4, 1.6), notch=(), wear=.10, crack=(.10, .3)); m = pillar(C, 543, (6.3, 5.2), 26., coast_tint, sides=5, taper=.40, out=.35, wide=1.25, lean=(1.6, -.8), seat=2., crown=.10, square=1., h=.15, tris=3700); coast_grow(COAST, 'stack', m, np.random.default_rng(5)); return m


COAST = Kind('rocks-black-coast', 'Coast', tint=coast_tint, rubble='pebble', grit=(.40, .44, .43), grow=coast_grow, fringe=.55, limit=1260, talus=dict(worn=.09, sides=6),
             cliff=Country('coast', seed=21, beds=(.9, 3.4), proud=.18, joints=(.7, 2.3), setback=.62, block=.16, stagger=.12, tilt=.09, crack=(.09, .42), seam=(.05, .09), wear=.04, rough=(.07, 1.), slant=.35, chip=.28, sway=.6, lean=.07, foot=(1.0, .7), notch=(1.15, .5, .30), top=.16, turf=(.80, .86, .60)),
             bank=Country('coast', seed=22, beds=(.3, .9), proud=.14, joints=(.5, 1.6), setback=.30, block=.10, stagger=.3, tilt=.1, crack=(.07, .2), wear=.05, rough=(.06, .8), chip=.2, sway=.4, lean=.32, foot=(.7, .5), top=.12, turf=(.80, .86, .60)),
             cap=Country('coast', seed=23, beds=(.4, 1.), proud=.10, joints=(.8, 2.), setback=.30, block=.10, crack=(.08, .3), wear=.05, chip=.2, sway=.3, lean=.05, foot=(0, 1), top=.12, turf=(.80, .86, .60)),
             extra=dict(SeaLedge=ledge_shelf, Shingle=shingle, Pillars=pillars))
COAST_FACE = Face(scans=(('dark_rock_02', 1.), ('rock_face_03', .5)), ramp=((.020, .024, .022), (.098, .112, .102), (.215, .235, .210)), contrast=.95, beds=4, bed=.4, runs=.3, run=(.05, .055, .05), lichen=(((.26, .25, .17), .16, 9),), shine=.3, metres=5., seed=21, depth=.6)


# --- the rivers: Nha-Enasa, Tulmek, the gorges ------------------------------------------------------------------------------------
def river_tint(P, N, i):
    z = P[..., 2]; n = _noise(P, 61, 2.4, 3); wet = ease((.55 + .25 * n - z) / .4); moss = ease((N[..., 2] - .35 + .4 * n) / .3) * ease((z - .5) / .5); c = lit(i, .95, .18, .32, .08); return rgb(c, ((.48, .48, .48), .85 * wet), ((.70, .95, .40), .55 * moss))


def soil_tint(P, N, i):
    z = P[..., 2]; n = _noise(P, 63, 2.4, 3); wet = ease((.45 + .2 * n - z) / .4); c = lit(i, .98, .14, .30, .06); return rgb(c, ((.50, .46, .43), .85 * wet))


def river_grow(K, name, m, g):
    """Rootlets of the turf hang out of a cut bank where the river has taken the soil from under them."""
    if name != 'bank' or m.high < .7: return
    V, P = m.face; L = float(V[0, :, 0].max())
    for _ in range(int(3 + L * .8)):
        j = int(g.integers(3, P.shape[1] - 3)); a = P[m.lip - 2, j]
        if a[2] < .6 * m.high: continue
        l = g.uniform(.35, .75) * min(1.4, m.high); n = np.array((g.normal(0, .12), -1., 0)); p = np.array([a + (0, .1, -.08), a + n * .10 + (0, 0, -.12), a + n * .13 + (g.normal(0, .1), 0, -.5 * l), a + n * .06 + (g.normal(0, .18), 0, -l)]); cliff.tube(m, p, np.array((.030, .028, .02, .010)) * g.uniform(.7, 1.5), 4, .75, slide=g.uniform(0, 4))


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
    """The White Stair: a fall of 12 m over black beds, with the ledge that goes behind the water. The water is the place's to give."""
    C = replace(RIVER.cliff, sway=.5); L, H = 26., 12.; seed = 641; run_ = L - 6.; b = cliff.layers(C)[0]
    def shape(s, z, d):
        x = (s - L * .52) / 3.6; k = np.clip(np.searchsorted(b, z, 'right') - 1, 0, len(b) - 2); step = b[k]; chute = np.exp(-np.abs(x) ** 2.6); d = d - chute * (1.1 + .10 * step) + chute * .9 * ease(1 - (z - step) / .8) * (z < H - .3)
        t = np.clip((s - 3.) / run_, 0, 1) * H; q = ease((z - t + .12) / .18) * ease((t + 3. - z) / .7) * ease((s - 1.8) / .6) * ease((L - .8 - s) / .6); return d * (1 - q) + q * (np.minimum(d, .2) * .3 - 1.45 - .9 * chute)
    m = run(C, seed, L, H, shape=shape, tris=2650, limit=3900, tint=RIVER.tint, cover=True, back=4.2, h=.14, most=90, solid=.7); m.deep = 2.4; RIVER.grow(RIVER, 'fall', m, np.random.default_rng(3)); return m


RIVER = Kind('banks-river', 'River', tint=river_tint, bank_tint=soil_tint, rubble='pebble', grit=(.62, .60, .55), grow=river_grow, fringe=1., limit=1040, talus=dict(worn=.22, sides=9, square=.5),
             cliff=Country('river', seed=31, row=(.5, 1.), beds=(.35, 1.5), proud=.24, joints=(1.4, 4.), setback=.35, block=.10, stagger=.6, crack=(.09, .2), seam=(.08, .12), wear=.13, rough=(.05, 1.4), chip=.18, sway=.5, lean=.10, foot=(.7, .7), top=.14, turf=(.72, .92, .50)),
             bank=Country('river', seed=32, row=(0., .5), beds=(.18, .55), proud=.05, joints=(.8, 2.4), setback=.14, block=.04, stagger=1., tilt=.06, crack=(.05, .09), seam=(.05, .035), wear=.08, rough=(.05, .7), chip=.10, sway=.45, lean=-.05, foot=(.95, .42), top=.08, turf=(.72, .92, .50)),
             cap=Country('river', seed=33, row=(.5, 1.), beds=(.3, .8), proud=.12, joints=(1., 3.), setback=.2, block=.08, wear=.12, chip=.14, sway=.3, lean=0., foot=(0, 1), top=.10, turf=(.72, .92, .50)),
             extra=dict(PointBar=point_bar, PointBarSmall=lambda K, s: point_bar(K, s, 5., 3., .3), Ford=ford, Plunge=plunge))


def river_sheet():
    """Two grounds on one sheet: above, the silt and gravel a river laid down; below, the black stone it has worn."""
    from sheets.cliff import face
    from sheets.field import N, develop
    a = face(Face(scans=(('brown_mud_02', 1.), ('excavated_soil_wall', .55)), ramp=((.050, .036, .022), (.190, .140, .088), (.36, .285, .195)), contrast=.75, beds=11, bed=.7, bands=(((.15, .085, .045), .22), ((.27, .24, .185), .18)), runs=.2, run=(.08, .055, .035), shine=.12, metres=5., seed=31), False); b = face(Face(scans=(('rock_face_03', 1.), ('dark_rock_02', .5)), ramp=((.020, .021, .022), (.088, .090, .088), (.20, .205, .195)), contrast=.95, beds=5, bed=.4, runs=.3, run=(.045, .042, .035), shine=.45, metres=5., seed=32), False)
    c, h, s = (np.concatenate((p[:N // 2], q[:N // 2])) for p, q in zip(a[:3], b[:3])); c, h, s = develop(c.astype('f4'), h.astype('f4'), s.astype('f4'), 5., 'stone', .6); return np.clip(c, 0, 1), h, s, 5.


# --- the root banks: Murkwood, the Arnesian jungle, Blackwood ---------------------------------------------------------------------
def root_tint(P, N, i):
    z = P[..., 2]; n = _noise(P, 71, 2.1, 3); shelf = ease((N[..., 2] - .22 + .45 * n) / .35); drip = ease(.6 * _noise(P * (1, 1, .14), 72, 1.1, 3) + .35) * (N[..., 2] < .5); c = lit(i, .90, .2, .38, .08); return rgb(c, ((.55, .60, .52), .7 * drip), ((.62, 1.25, .34), .85 * shelf), ((.55, .55, .50), ease((.5 - z) / .6)))


def root_grow(K, name, m, g):
    """The trees above hold the bank together: roots come over its lip, part round what stands out, and go to ground. Ferns and moss sit where water drips."""
    if not getattr(m, 'face', None): return
    V, P = m.face
    if name in ('outcrop', 'stack'): hang(m, P, V[..., 2], g, 7, (.5, m.high * .8), ('beard', 'fern'), (.4, .8), True); return
    if name == 'cap': return
    L = float(np.ptp(V[0, :, 0])); down = V[..., 2]; low = min(1., m.high / 5); n = max(2, int(L * (.42 if m.high > 6 else .62))); step = L / (P.shape[1] - 1); X = np.linspace(.5, L - .5, n) + g.uniform(-.35, .35, n)
    for x in X:
        j = float(np.clip(x / step, 2, P.shape[1] - 3)); r = g.uniform(.09, .24) * (.55 + .45 * low) * (1.25 if m.high > 6 else 1.); top = float(down[m.lip, int(j)])
        if top < .5: continue
        for limb in range(1 + int(g.random() < .55)):
            q = j + limb * g.choice((-1, 1)) * 1.; w = g.normal(0, .25) + limb * g.choice((-1, 1)) * .5; pts = [P[min(m.lip + 4, len(P) - 1), int(j)] + (0, .25, -.05), P[m.lip, int(j)] + (0, -.4 * r, .5 * r)]; z = top - .3 * top * limb * .6; R = [r * 1.1, r * 1.05]; f = r * (.72 if limb else 1.)
            while z > -.3:
                z -= g.uniform(.45, .8) * (.5 + .5 * low); w = .55 * w + g.normal(0, .30); q = float(np.clip(q + w * (.5 + .5 * low) * .5 / step, 2, P.shape[1] - 3)); k = int(np.abs(down[:m.lip, int(q)] - z).argmin()); near = P[max(0, k - 3):k + 4, max(0, int(q) - 2):int(q) + 3].reshape(-1, 3); a = P[k, int(q)]; f *= .93; pts.append(np.array((a[0], near[:, 1].min() if m.length == L or abs(m.ends[1][2]) < .01 else a[1], a[2])) + (0, -.35 * f, 0)); R.append(f)
            cliff.tube(m, pts, R, 6 if r > .13 else 5, np.linspace(.95, .55, len(pts)) * g.uniform(.8, 1.05), slide=g.uniform(0, 4))
    hang(m, P, down, g, int(3 + L * .7), (.25 * m.high, .92 * m.high), ('fern', 'fern', 'beard', 'moss'), (.35, .85), False, (.6, .95))


def root_landmark():
    """The Held Rock: a crag of 14 m that the jungle has by the throat; its roots are the stair."""
    C = replace(ROOT_.cliff, setback=.28, chip=.2, foot=(1.2, 1.4), wear=.12); m = pillar(C, 743, (5.6, 4.8), 14.5, root_tint, sides=7, taper=.18, out=.5, wide=1.35, pitch=4.9, seat=1.6, crown=.06, square=.8, h=.13, tris=2700, cover=True); g = np.random.default_rng(8); V = m.face[0]; n = V.shape[1]; Z = V[..., 2]
    for i in range(13):
        a = (i + g.uniform(-.3, .3)) / 13 * n; r = g.uniform(.16, .34); z = m.high * g.uniform(.55, 1.); pts, R = [], []; w = g.normal(0, .5)
        while z > -.4:
            j = int(a) % n; near = [int(a + o) % n for o in (-3, 0, 3)]; k = int(np.abs(Z[:, j] - z).argmin()); p = V[max(0, k - 5):k + 6][:, near].reshape(-1, 3); c = V[k, :, :2].mean(0); d = V[k, j, :2] - c; e = np.linalg.norm(d); d = d / e; out = float(((p[:, :2] - c) @ d).max()); pts.append(np.array((*(c + d * (out + .25 * r)), V[k, j, 2]))); R.append(r); r *= .965; z -= g.uniform(.6, .95); w = .6 * w + g.normal(0, .35); a += w * n / 34
        if len(pts) > 2: cliff.tube(m, pts, R, 6, np.linspace(.95, .55, len(pts)), slide=g.uniform(0, 4))
    hang(m, V, Z, g, 26, (1., m.high * .95), ('fern', 'beard', 'moss', 'fern2'), (.5, 1.1), True, (.6, .95)); return m


ROOT_ = Kind('rocks-root-bank', 'Root', tint=root_tint, rubble='rubble', grit=(.24, .27, .17), grow=root_grow, fringe=1., talus=dict(worn=.16, sides=8, square=.6), limit=1080,
             cliff=Country('root', seed=41, beds=(.5, 1.8), proud=.26, joints=(1.2, 3.6), setback=.42, block=.12, stagger=.6, crack=(.10, .28), seam=(.08, .14), wear=.10, rough=(.07, 1.1), chip=.22, sway=.6, lean=.08, foot=(.8, .8), top=.16, turf=(.50, .74, .36), area=6.5),
             bank=Country('root', seed=42, beds=(.3, .8), proud=.12, joints=(.8, 2.4), setback=.22, block=.06, stagger=.9, crack=(.07, .14), seam=(.06, .07), wear=.11, rough=(.07, .8), chip=.14, sway=.5, lean=.10, foot=(.7, .5), top=.12, turf=(.50, .74, .36)),
             cap=Country('root', seed=43, beds=(.3, .8), proud=.12, joints=(1., 2.6), setback=.24, block=.08, wear=.10, chip=.16, sway=.4, lean=0., foot=(0, 1), top=.12, turf=(.50, .74, .36)))
ROOT_FACE = Face(scans=(('rock_wall_02', 1.), ('mossy_rock', .45)), ramp=((.014, .017, .012), (.082, .090, .066), (.19, .20, .155)), contrast=.95, beds=5, bed=.45, runs=.45, run=(.028, .032, .022), lichen=(((.055, .095, .022), .34, 5), ((.17, .20, .12), .12, 14)), shine=.42, metres=5., seed=41, depth=.7)


# --- red clay: Okuwun-Rahei, the rises of Hatandros Bight, Nushara's mounds ---------------------------------------------------------
def clay_tint(P, N, i):
    z = P[..., 2]; band = np.zeros_like(z)
    for h, thick, _ in CLAY.cliff.hard: band = np.maximum(band, ease((thick / 2 + .10 - np.abs(z - h)) / .14))
    n = _noise(P * (.3, .3, 1), 81, 2.2, 3); wash = ease(.5 + _noise(P * (1, 1, .1), 82, 1., 3)) * (N[..., 2] < .6); c = lit(i, .92, .22, .26, .05); return rgb(c, ((.72, .55, .50), .8 * band * i['own']), ((1.10, .92, .74), .6 * ease(.3 + n)), ((.82, .74, .70), .45 * wash), ((.62, .56, .54), ease((.35 - z) / .4)))


def slump(K, seed, w=6.5):
    """A piece of the rise that came away whole and slid: it keeps its turf, tipped back, and has cracked across."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = fan(K, seed, w, 1.0, 3.2, tris=150, blocks=5, size=(.3, .7))
    for i, (x, y, k, t) in enumerate(((1.9, -.9, 2.5, .34), (4.3, -1.2, 2.0, .28), (3.2, -2.4, 1.2, .2))):
        q = stand(replace(K.bank, foot=(.2, .5), hard=(), sway=.1), seed + i, (k * .5, k * .38), k * .55, sides=5, taper=.14, square=.9, crown=.05, tris=170, tint=K.bank_tint or K.tint, cover=True, seat=.5); c, s = cos(t), sin(t); R = np.array(((1, 0, 0), (0, c, s), (0, -s, c)))
        for mat, rows in q.parts.items(): q.parts[mat] = [(P @ R.T, U, C_, N @ R.T) for P, U, C_, N in rows]
        q.hulls = [h @ R.T for h in q.hulls]; put(m, q, (x, y, .22), g.normal(0, .35))
    m.seat = .5; m.high = 1.8; return m


def mound(K, seed):
    """A lone mound, low, rounded and gullied, as they stand all over Nushara."""
    m = stand(replace(K.cliff, hard=((1.5, .22, .22),), foot=(1.4, .9)), seed, (3.6, 3.), 3.2, sides=9, taper=.42, crown=.35, square=.25, tris=900, tint=K.tint, cover=True, seat=1.); return m


def clay_landmark():
    """The Red Chair: what is left of a rise when rain has had the rest: 15 m, a hard red seat at every band."""
    C = replace(CLAY.cliff, foot=(2.2, 2.0), flute=.42, hard=((3.9, .4, .35), (8.3, .4, .35), (12.6, .5, .4)), wear=.10); return pillar(C, 843, (6.0, 5.0), 15., clay_tint, sides=9, taper=.26, out=.30, wide=1.35, pitch=5., seat=1.8, crown=.05, square=.35, h=.14, tris=3700)


_clay = dict(proud=.05, joints=(1.3, 2.9), setback=.45, block=.0, stagger=0., slant=.35, chip=.0, seam=(.05, .05), wear=.07)
CLAY = Kind('rocks-red-clay', 'Clay', tint=clay_tint, rubble='rubble', grit=(.62, .30, .19), fringe=.6, talus=dict(worn=.20, sides=7, square=.6), skip=('Laid15',),
            cliff=Country('clay', seed=51, beds=(.5, 1.7), flute=.62, hard=((1.75, .26, .20), (4.3, .30, .26), (7.4, .34, .28)), lean=.16, foot=(1.3, 1.1), rough=(.06, .8), sway=.8, top=.22, turf=(1.0, .92, .46), **_clay),
            bank=Country('clay', seed=52, beds=(.3, .8), flute=.26, hard=((1.02, .16, .10),), lean=.26, foot=(.7, .5), rough=(.05, .6), sway=.5, top=.12, turf=(1.0, .92, .46), **{**_clay, 'joints': (.7, 1.6), 'setback': .2}),
            cap=Country('clay', seed=53, beds=(.3, .6), joints=(1., 2.6), setback=.18, block=.07, crack=(.08, .22), wear=.06, rough=(.05, .8), chip=.16, sway=.4, lean=0., foot=(0, 1), top=.12, turf=(1.0, .92, .46)),
            extra=dict(Slump=slump, Mound=mound))
CLAY_FACE = Face(scans=(('excavated_soil_wall', 1.), ('brown_mud', .55)), ramp=((.11, .032, .016), (.40, .150, .075), (.60, .29, .165)), contrast=1.3, beds=10, bed=.65, bands=(((.27, .075, .040), .26), ((.52, .30, .19), .16)), runs=.4, run=(.24, .085, .045), dust=.12, shine=.10, metres=5., seed=51, depth=.55)


# --- the grey ridges: Aunike, the Valley of Storms, Aphon --------------------------------------------------------------------------
def ridge_tint(P, N, i):
    n = _noise(P, 91, 2.6, 3); up = ease((N[..., 2] - .3 + .3 * n) / .4); lic = ease(.15 + 1.1 * _noise(P, 92, 1.5, 3)); rust = ease(-.1 + .9 * _noise(P * (.5, .5, 1.2), 93, 2.4, 3)) * i['own']; c = lit(i, .92, .2, .38, .10); return rgb(c, ((1.12, 1.14, .92), .7 * up * lic), ((1.10, .90, .66), .45 * rust), ((.72, .72, .66), .6 * ease((.6 - P[..., 2]) / .8)))


def slope(K, seed, length=10., high=3.6):
    """The long side of a tilted bed: a slab you can walk up, stepped where a sheet of it has gone."""
    C = replace(K.cliff, lean=1.75, dip=0., beds=(.5, 1.3), proud=.30, joints=(2., 5.), setback=.10, block=.10, crack=(.08, .10), foot=(.5, .4), sway=.5, chip=.05, seed=K.cliff.seed + 7); m = run(C, seed, length, high, tris=int(74 * length), tint=K.tint, cover=False, back=2.2, seat=.8, h=.10, solid=.8); m.set_back = 1.75 * high + .6; return m


def tilted(K, seed):
    """Beds on edge breaking through the grass, all leaning one way."""
    from lite.mesh import Mesh
    g = np.random.default_rng(seed); m = Mesh(); far = Mesh()
    for i, (x, w, h, d) in enumerate(((0, 2.3, 1.5, .5), (1.0, 2.9, 2.3, .6), (2.1, 2.5, 1.7, .5), (3.1, 1.7, .9, .45))):
        q = stand(replace(K.cliff, dip=0., foot=(.1, .5), setback=.14, sway=.12, chip=.12), seed + i, (d * .62, w / 2), h, sides=5, taper=.30, square=1., crown=.25, tris=210, tint=K.tint, seat=.9, lean=(.75 * h, 0)); a = g.normal(0, .06); far.add(q.far, (x, g.normal(0, .3), 0), a); m.add(q, (x, g.normal(0, .3), 0), a, 1.)
    m.far = far; m.seat = .9; m.high = 2.3; m.ends = []; return m


def ridge_landmark():
    """The Listening Stone: the summit rock of a ridge, 13 m, all its beds tipped to the west, and a way up between them."""
    C = replace(RIDGE.cliff, dip=0., setback=.34, chip=.28, foot=(1., 1.2), wear=.06); return pillar(C, 943, (5.8, 4.4), 13.5, ridge_tint, sides=5, taper=.30, out=.45, wide=1.3, pitch=5., lean=(3.2, .4), seat=1.8, crown=.22, square=1., h=.13, tris=3700)


_ridge = dict(joints=(.8, 2.8), tilt=.10, slant=1.3, chip=.24, wear=.045, turf=(1.02, .98, .62))
RIDGE = Kind('rocks-ridge', 'Ridge', tint=ridge_tint, grit=(.44, .43, .39), fringe=.7, talus=dict(worn=.07, sides=5, flat=.5),
             cliff=Country('ridge', seed=61, beds=(.35, 1.5), proud=.30, dip=.30, setback=.42, block=.18, stagger=.7, crack=(.08, .30), seam=(.06, .14), rough=(.06, .9), sway=.6, lean=.10, foot=(.7, .8), top=.30, **_ridge),
             bank=Country('ridge', seed=62, beds=(.2, .6), proud=.14, dip=.22, setback=.2, block=.08, stagger=.8, crack=(.06, .14), seam=(.05, .07), rough=(.05, .7), sway=.4, lean=.30, foot=(.6, .5), top=.12, **{**_ridge, 'slant': .6}),
             cap=Country('ridge', seed=63, beds=(.25, .7), proud=.14, dip=.16, setback=.24, block=.10, stagger=.6, rough=(.05, .8), sway=.4, lean=0., foot=(0, 1), top=.14, **_ridge),
             extra=dict(Slope06=lambda K, s: slope(K, s, 6.), Slope10=slope, Tilted=tilted))
RIDGE_FACE = Face(scans=(('cliff_side', 1.), ('marble_cliff_05', .45)), ramp=((.050, .048, .042), (.215, .212, .195), (.40, .395, .365)), contrast=.85, beds=7, bed=.5, runs=.25, run=(.10, .095, .08), lichen=(((.42, .43, .33), .26, 10), ((.36, .27, .10), .10, 16), ((.10, .105, .085), .20, 7)), shine=.12, metres=5., seed=61, depth=.5)


KINDS = {k.id: k for k in (MESA, MUD, COAST, RIVER, ROOT_, CLAY, RIDGE)}
SHEETS = dict(mesa=MESA_FACE, mud=MUD_FACE, coast=COAST_FACE, river=river_sheet, root=ROOT_FACE, clay=CLAY_FACE, ridge=RIDGE_FACE)
LANDMARK = {'rocks-mesa': mesa_landmark, 'rocks-black-coast': coast_landmark, 'banks-river': river_landmark, 'rocks-root-bank': root_landmark, 'rocks-red-clay': clay_landmark, 'rocks-ridge': ridge_landmark}
GROWS = {'rocks-mesa': ('dry grass', 'thornbush', 'low shrub'), 'banks-mud': ('reed', 'mangrove seedling', 'marsh grass'), 'rocks-black-coast': ('salt grass', 'sea thrift'), 'banks-river': ('fern', 'reed', 'river grass'), 'rocks-root-bank': ('fern', 'broadleaf', 'moss cushion', 'mushroom'), 'rocks-red-clay': ('dry grass', 'low shrub'), 'rocks-ridge': ('grass tuft', 'scrub', 'low shrub')}
SHINE = dict(mud=.7, coast=.45, river=.45, root=.45)       # wet stone and wet mud
UNDERFOOT = dict(mud='dirt', clay='dirt')
SAY = {}
