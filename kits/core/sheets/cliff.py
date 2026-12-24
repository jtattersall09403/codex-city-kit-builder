"""The face of a cliff or a bank, painted for a whole country of rock: `face(Face(...))` gives (colour, height, shine, metres).

A scanned rock (CC0, sources.json) gives how the stone breaks, at every size up to a metre; you give its colours from the hollow to the
sunlit edge, and lay over it what the country does to it: beds, water that runs down, lichen, dust, wet. Beds are level and lie along U.
`lay` cuts a sheet into rows for a country whose bank needs more than one ground.
"""
from dataclasses import dataclass
import functools, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from .field import CC0, HERE, N, blur, develop, ease, mix, noise


@functools.lru_cache(16)
def scan(name, wide=420, turned=False):
    """(light, height) of a scanned surface, level only at sizes over `wide` pixels, so its cracks and blocks stay. Light has mean 1, height deviation 1."""
    root = HERE.parents[3] / 'work/cc0'; root.mkdir(parents=True, exist_ok=True); out = []
    for k in 'dh':
        p = root / f'{name}_{k}.jpg'
        if not p.exists():
            subprocess.run(['curl', '-sfL', '-m', '120', '-o', str(p), CC0[name][k]], check=True)
        a = np.asarray(Image.open(p).convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; out.append(a.T if turned else a)
    d, h = out; d = d ** 2.2; d = d / np.maximum(blur(d, wide), .01); h = h - blur(h, wide); return d / d.mean(), h / max(float(h.std()), 1e-4)


@dataclass(frozen=True)
class Face:
    scans: tuple = (('marble_cliff_03', 1.),)       # (name, share): the first is the ground, the rest come in patches
    ramp: tuple = ((.16, .13, .10), (.45, .41, .33), (.66, .62, .52))      # hollow, middle, edge: linear colour
    contrast: float = .8                            # how strongly the scan's own light and dark is kept
    deep: float = .030                              # metres of relief
    beds: int = 5                                   # bed lines across the sheet, 0 for none
    bed: float = .5                                 # how strongly they show
    bands: tuple = ()                               # ((colour, share), ...): beds of another colour
    runs: float = .3                                # water stains drawn down the face
    run: tuple = (.10, .09, .07)
    lichen: tuple = ()                              # ((colour, share, size in waves), ...)
    dust: float = 0.                                # pale dust on what stands out
    shine: float = .10
    metres: float = 3.2
    seed: int = 1
    depth: float = 1.
    turned: bool = False
    fine: float = .45                               # how much of the scan is laid over it again at half its size, turned round: near by, what breaks it is small
    hide: tuple = ()                                # (x, y, radius) as shares of the sheet: marks to lose


<<<<<<< HEAD
def keen(L):
    """How much fine light and dark lies round each place, 1 where it is what the sheet mostly has."""
    q = blur(np.abs(L - blur(L, 5)), 45); return q / np.median(q)


def dull(L):
    """0..1: the places that fall well short of the rest. Its edge follows them and is narrow: across a wide one two pictures show through each other, and a torn one draws puddles."""
    return 1 - ease(keen(L), .54, .70)


def mended(L, H):
    """Where the scan itself is blank or out of focus, the same stone from elsewhere on it lies over the place: from where most of what comes is sharp."""
    for i in range(3):
        k = dull(L); q = np.minimum(keen(L), 1.); at = [(int(y * N), int(x * N)) for y in (.13, .27, .41, .55, .69, .83) for x in (.17, .33, .5, .67, .83)]
        if k.mean() < .002: break
        best = max(at, key=lambda o: float((k[::8, ::8] * np.roll(q, o, (0, 1))[::8, ::8]).sum())); L, H = (mix(v, np.roll(v, best, (0, 1)), k) for v in (L, H))
    return L, H
=======
def dull(L):
    """0..1: how far each place falls short of the fine light and dark the rest of the sheet has."""
    q = blur(np.abs(L - blur(L, 5)), 45); q = q / np.median(q); return 1 - ease(q, .45, .72)
>>>>>>> origin/main


def face(F, finish=True):
    s = F.seed; L, H = scan(F.scans[0][0], turned=F.turned)
    for i, (n, share) in enumerate(F.scans[1:]):
        a, b = scan(n); k = ease(noise(s + 30 + i, 2, 9, 1.4) + .8 * (H - b) * .3, 1.2 - 2.4 * share, 1.7 - 2.4 * share); L, H = mix(L, a, k), mix(H, b, k)
    if F.fine:                                      # a sheet 8 m wide is a scan drawn large; this gives back what is seen from a step away
        a, b = (np.tile(np.asarray(Image.fromarray(v[::-1, ::-1].copy()).resize((N // 2,) * 2, Image.BOX)), (2, 2)) for v in (L, H)); L, H = L * np.clip(a, .2, 3) ** F.fine, H + .5 * F.fine * b; L = L / L.mean()
    for x, yy, r in F.hide:                         # a mark that would show at every repeat goes under another scan
        a, b = scan((F.scans + F.scans)[1][0]); Y, X = np.mgrid[0:N, 0:N].astype('f4') / N; k = 1 - ease(np.hypot(X - x, Y - yy) + .02 * noise(s + 40, 3, 30), r * .8, r * 1.1); L, H = mix(L, a, k), mix(H, b, k)
<<<<<<< HEAD
    L, H = mended(L, H)
=======
    for dx, dy in ((.41, .27), (.63, .55)):         # where the scan itself is blank or out of focus, the same stone from elsewhere on it lies over the place
        k = dull(L); L, H = (mix(v, np.roll(v, (int(dy * N), int(dx * N)), (0, 1)), k) for v in (L, H))
>>>>>>> origin/main
    h = F.deep * .32 * H; y = np.mgrid[0:N, 0:N][0].astype('f4') / N; tone = np.zeros((N, N), 'f4')
    lines = np.zeros((N, N), 'f4'); which = np.zeros((N, N), int)
    if F.beds:                                      # each bed a little proud, its joint a wandering dark line that comes and goes
        g = np.random.default_rng(s + 50); w = g.uniform(.5, 1.6, F.beds); at = np.r_[0, np.cumsum(w)] / w.sum(); yy = np.mod(y + .006 * noise(s + 51, 1, 6, 1.8, .5) + .0007 * noise(s + 52, 10, 40, 1.4), 1)
        which = np.clip(np.searchsorted(at, yy, 'right') - 1, 0, F.beds - 1); d = np.minimum(yy - at[which], at[which + 1] - yy) * F.metres; lines = np.exp(-(d / .010) ** 1.2) * ease(noise(s + 53, 2, 10, 1.3), -.4, 1.)
        h = h + F.bed * .035 * (g.uniform(-1, 1, F.beds)[which] * ease(d, 0, .05) - 1.1 * lines); tone = g.uniform(-1, 1, F.beds)[which] * .16 * F.bed
    lum = L ** F.contrast * (1 + tone + .10 * noise(s + 3, 2, 10, 1.5)) * (1 - .6 * F.bed * lines); q = lum / np.median(lum)
    lo, mid, hi = (np.array(c, 'f4') for c in F.ramp); c = np.where((q < 1)[..., None], mix(lo, mid, ease(q, .15, 1.05)), mix(mid, hi, ease(q, .95, 1.9)))
    c = c * (np.clip(q, .3, 2)[..., None] ** .35)
    for i, (col, share) in enumerate(F.bands):
        g = np.random.default_rng(s + 60 + i); pick = ease(g.random(max(F.beds, 1))[which] + .10 * noise(s + 61 + i, 2, 30, 1.2), 1 - share - .05, 1 - share + .05); c = mix(c, np.array(col, 'f4') * np.clip(q, .4, 1.7)[..., None], .85 * pick)
    if F.runs:
        r = ease(noise(s + 5, 3, 90, .9, .10) + .5 * noise(s + 6, 2, 8, 1.4), .5, 2.4); c = mix(c, np.array(F.run, 'f4') * np.clip(q, .5, 1.6)[..., None], F.runs * r)
    if F.dust:
        c = mix(c, hi * 1.06, F.dust * ease(H + .5 * noise(s + 8, 3, 40), .2, 1.8))
    for i, (col, share, size) in enumerate(F.lichen):
        k = ease(noise(s + 70 + i, size, size * 14, 1.1) + .35 * np.clip(H, -2, 2), 2.2 - 3.4 * share, 2.7 - 3.4 * share); c = mix(c, np.array(col, 'f4') * np.clip(q, .6, 1.5)[..., None], .8 * k); h = h + .0012 * k
    sh = np.full((N, N), F.shine, 'f4')
    if finish:
        c, h, sh = develop(c.astype('f4'), h.astype('f4'), sh, F.metres, 'stone', F.depth)
    return np.clip(c, 0, 1).astype('f4'), h.astype('f4'), sh, F.metres


# The sheet every country shares: rows from the top, as shares of its height, 4 m along U. lite/cliff.py lays them.
ROWS = dict(turf=(0, .25), rubble=(.254, .44), pebble=(.444, .60), fringe=(.606, .72), cells=(.725, .85), bark=(.856, .92), wattle=(.926, 1.))
CELL = ('fern', 'fern2', 'tuft', 'weed', 'weed2', 'beard', 'moss', 'end')
COVER = 4.


def _hang(w, h, seed, blades, roots, green):
    """Turf hanging over an edge: a torn mat, blades bent down over it, and rootlets below. (colour, alpha, height), four times too large and brought down."""
    from PIL import ImageDraw
    k = 3; g = np.random.default_rng(seed); W, H = w * k, h * k; col, cut, up = Image.new('RGB', (W, H), (52, 40, 26)), Image.new('L', (W, H), 0), Image.new('L', (W, H), 0); dc, da, du = map(ImageDraw.Draw, (col, cut, up))
    x = np.arange(0, W + 24, 24); y = H * (.17 + .07 * np.sin(x * 2 * np.pi * 3 / W + 1) + .05 * np.sin(x * 2 * np.pi * 11 / W) + g.uniform(0, .05, len(x))); y[-1] = y[0]
    da.polygon([(0, -2), *zip(x.tolist(), y.tolist()), (W, -2)], fill=255)
    def stroke(x0, y0, dx, dy, wide, c, z):
        t = np.linspace(0, 1, 9); px = x0 + dx * t ** 1.6; py = y0 + dy * t; q = wide * (1 - t ** 1.5) + 1.2; L = np.r_[np.stack((px - q, py), 1), np.stack((px + q, py), 1)[::-1]]
        for o in (-W, 0, W):
            pts = [(float(a + o), float(b)) for a, b in L]
            if max(p[0] for p in pts) > 0 and min(p[0] for p in pts) < W: dc.polygon(pts, fill=c); da.polygon(pts, fill=255); du.polygon(pts, fill=z)
    for i in range(roots):
        s = g.uniform(.4, 1); stroke(g.uniform(0, W), H * .12, g.normal(0, .10) * H, H * g.uniform(.25, .85), g.uniform(2, 5.5), tuple(int(v * s) for v in (118, 92, 62)), int(90 * s))
    for i in np.argsort(g.random(blades)):
        s = .45 + .65 * i / blades; dry = g.random() < .16; c = np.array((150, 128, 70) if dry else green) * s * g.uniform(.8, 1.2, 3); stroke(g.uniform(0, W), g.uniform(-.05, .10) * H, g.normal(0, .16) * H, H * g.uniform(.2, .62), g.uniform(4, 9), tuple(int(min(255, v)) for v in c), int(120 + 135 * i / blades))
    r = lambda im: np.asarray(im.resize((w, h), Image.BOX), 'f4') / 255
    a = r(cut); c = r(col); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), a, r(up)


def _grain(w, h, seed):
    """0..1: lines that run along U, each a crack that opens and closes, over a fainter grain; it meets itself at both ends."""
    g = np.random.default_rng(seed); Y, X = np.mgrid[0:h, 0:w].astype('f4'); u = X / w * 2 * np.pi; out = np.full((h, w), .72, 'f4'); drift = 3.5 * np.sin(u * 2 + 1) + 2. * np.sin(u * 5 + Y * .02)
    for i in range(190):
        y, a, l, d, s = g.uniform(0, h), g.uniform(0, 2 * np.pi), g.uniform(.02, .16), g.uniform(.12, .6), g.uniform(.7, 2.); k = np.exp(-((1 - np.cos(u - a)) / l ** 2) * .5); yy = Y + drift - y; r = np.abs(yy); j = slice(max(0, int(y - 16)), int(y + 17)); out[j] -= (d * k * np.exp(-(r / s) ** 2))[j]
    fine = noise(seed + 1, 60, 200, 1.1, .02)[:h, :w] if w == N else 0
    return np.clip(out + .10 * fine, 0, 1)


def _weed(n, seed):
    from PIL import ImageDraw
    k = 4; g = np.random.default_rng(seed); W = n * k; col, cut, up = Image.new('RGB', (W, W), (40, 36, 14)), Image.new('L', (W, W), 0), Image.new('L', (W, W), 0); dc, da, du = map(ImageDraw.Draw, (col, cut, up))
    for i in range(46):
        x, y = W * g.uniform(.16, .84), W * g.uniform(-.02, .12); s = .4 + .7 * i / 46; c = tuple(int(v * s) for v in ((112, 92, 30) if g.random() < .6 else (74, 84, 30))); a = np.pi / 2 + g.normal(0, .2); w = W * g.uniform(.012, .024)
        for j in range(int(g.integers(9, 20))):
            a += g.normal(0, .16) + .10 * (np.pi / 2 - a); x2, y2 = x + np.cos(a) * W * .045, y + np.sin(a) * W * .045
            if y2 > W * .97 or not .03 * W < x2 < .97 * W: break
            dc.line((x, y, x2, y2), c, int(w * 2)); da.line((x, y, x2, y2), 255, int(w * 2)); du.line((x, y, x2, y2), int(70 + 180 * s), int(w))
            if j % 4 == 3: q = w * 1.5; dc.ellipse((x2 - q, y2 - q, x2 + q, y2 + q), c); da.ellipse((x2 - q, y2 - q, x2 + q, y2 + q), 255); du.ellipse((x2 - q * .6, y2 - q * .6, x2 + q * .6, y2 + q * .6), int(min(255, 110 + 180 * s)))
            x, y = x2, y2
    r = lambda im: np.asarray(im.resize((n, n), Image.BOX), 'f4') / 255
    c = r(col); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), r(cut), r(up)


def cover(seed=1, grass=((.018, .023, .008), (.082, .100, .032), (.185, .200, .082))):
    """(colour, height, shine, metres, alpha) of the shared sheet."""
    from . import leaf
    c, h, a, sh = np.zeros((N, N, 3), 'f4'), np.zeros((N, N), 'f4'), np.ones((N, N), 'f4'), np.full((N, N), .08, 'f4'); row = {k: (round(p * N), round(q * N)) for k, (p, q) in ROWS.items()}
    def ground(name, scan_, ramp, deep, contrast=.8, shine=.08, zoom=1, turned=False, at=0):
        p, q = row[name]; L, H = scan(scan_, turned=turned)
        if zoom > 1: L, H = (np.tile(np.asarray(Image.fromarray(v).resize((N // zoom,) * 2, Image.BOX)), (zoom, zoom)) for v in (L, H))
        F = Face(scans=((scan_, 1.),)); lum = L ** contrast * (1 + .12 * noise(seed + at, 3, 14, 1.4)); z = lum / np.median(lum); lo, mid, hi = (np.array(v, 'f4') for v in ramp); k = np.where((z < 1)[..., None], mix(lo, mid, ease(z, .1, 1.05)), mix(mid, hi, ease(z, .95, 2.1)))
        c[p:q], h[p:q], sh[p:q] = k[at:at + q - p], (deep * .32 * H)[at:at + q - p], shine
    ground('turf', 'leafy_grass', grass, .014, 1., .05, 2)
    ground('rubble', 'rocks_ground_09', ((.32, .305, .28), (.74, .725, .69), (.88, .87, .84)), .10, .9, at=300)
    ground('pebble', 'ganges_river_pebbles', ((.14, .135, .125), (.52, .51, .49), (.78, .77, .75)), .10, .9, .25, at=200)
    ground('bark', 'bark_brown_01', ((.050, .040, .030), (.150, .124, .094), (.27, .235, .19)), .012, .42, .12, 1, True, at=500)
    p, q = row['bark']; grain = _grain(N, q - p, seed + 60); c[p:q] *= (.62 + .76 * grain)[..., None]; h[p:q] = .35 * h[p:q] + .004 * grain          # weathered wood: long cracks that run with the pole
    p, q = row['fringe']; k, al, up = _hang(N, q - p, seed + 5, 1500, 420, (118, 130, 66)); c[p:q], a[p:q], h[p:q] = k, al, .02 * up
    p, q = row['cells']; n = N // 8; fern, fh, _, _, fa = leaf.leaf(leaf.Leaf(low=(28, 40, 14), high=(104, 124, 48), plants=('fern', 'grass', 'beard', 'broad', 'mat', 'mat2', 'ivy', 'bush'), seed=seed + 2)); C8 = leaf.cells(leaf.Leaf(plants=('fern', 'grass', 'beard', 'broad', 'mat', 'mat2', 'ivy', 'bush')))
    M = fern.shape[0]
    def put(i, k, al, up):
        y = p; x = i * n; k, al, up = (np.asarray(Image.fromarray(np.asarray(v[..., j] if v.ndim == 3 else v, 'f4')).resize((n, q - p), Image.BOX)) if True else 0 for v, j in ((k, 0), (al, 0), (up, 0))) if False else (k, al, up); c[y:q, x:x + n], a[y:q, x:x + n], h[y:q, x:x + n] = k, al, up
    size = lambda v: np.asarray(Image.fromarray(v.astype('f4')).resize((n, q - p), Image.BOX))
    for i, name in enumerate(('fern', 'broad', 'grass', None, None, 'beard', 'mat', None)):
        if name:
            u0, v0, u1, v1 = C8[name]; b = np.s_[round(v0 * M):round(v1 * M), round(u0 * M):round(u1 * M)]; put(i, np.stack([size(fern[b][..., j]) for j in range(3)], -1), size(fa[b]), size(fh[b]))
    for i in (3, 4):
        k, al, up = _weed(n, seed + 20 + i); put(i, k[:q - p], al[:q - p], .02 * up[:q - p])
    Y, X = np.mgrid[0:q - p, 0:n].astype('f4'); dx, dy = X - n * .47, Y - (q - p) * .54; r = np.hypot(X - n / 2, Y - (q - p) / 2) / (n / 2); wob = noise(seed + 9, 3, 12)[:q - p, :n]; r2 = np.hypot(dx, dy) / (n / 2) * (1 + .09 * wob); ring = .5 + .5 * np.sin(r2 ** .7 * 46 + 1.6 * noise(seed + 10, 6, 40)[:q - p, :n]); ang = np.arctan2(dy, dx); split = np.zeros_like(r); g = np.random.default_rng(seed + 11)
    for a_, l, w in zip(g.uniform(-np.pi, np.pi, 9), g.uniform(.35, .95, 9), g.uniform(.015, .05, 9)): split = np.maximum(split, np.exp(-(np.angle(np.exp(1j * (ang - a_ - .10 * wob))) * np.maximum(r2, .05) / (w * np.clip(1.1 - np.abs(r2 - .55) / l, .02, 1))) ** 2) * (np.abs(r2 - .55) < l) * (.4 + .6 * (l > .6)))
    put(7, np.array((.165, .125, .085), 'f4') * ((.74 + .20 * ring * (.5 + .5 * ease(wob, -1, 1))) * (1 - .8 * split) * (1 - .62 * ease(r, .74, .84)) * (.85 + .15 * wob))[..., None], np.ones_like(r), .002 * ring - .006 * split)
    p, q = row['wattle']; Y, X = np.mgrid[0:q - p, 0:N].astype('f4'); rods = 9; i = (Y * rods / (q - p)).astype(int); f = Y * rods / (q - p) - i; step = N / 20; ph = X / step * np.pi + (i % 2) * np.pi; out = np.sqrt(np.maximum(1 - (2 * f - 1) ** 2, 0)); wave = np.cos(ph); g = np.random.default_rng(seed + 3)
    Lb = scan('bark_brown_01', turned=True)[0][100:100 + q - p]; k = np.array((.150, .120, .082), 'f4') * (g.uniform(.6, 1.25, rods)[np.minimum(i, rods - 1)] * (.25 + .75 * out) * (.72 + .28 * wave) * Lb ** .6)[..., None]; c[p:q], h[p:q] = k, .020 * out + .018 * wave
    ks = sorted(row.values())                       # no dark line between rows: each runs on to the next
    for (p0, q0), (p1, _) in zip(ks[:-1], ks[1:]):
        m = (q0 + p1) // 2; c[q0:m], h[q0:m], a[q0:m] = c[q0 - 1], h[q0 - 1], a[q0 - 1]; c[m:p1], h[m:p1], a[m:p1] = c[p1], h[p1], a[p1]
    keep = a.copy(); d, hh, sh = develop(c, h, sh, COVER, 'stone', .35); solid = (keep > .999)[..., None]; c = np.where(solid & (np.arange(N)[:, None, None] < row['fringe'][0]) | (np.arange(N)[:, None, None] >= row['bark'][0]), d, c)
    return c.astype('f4'), h.astype('f4'), sh.astype('f4'), COVER, keep
