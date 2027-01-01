"""Tileable fields for painting stone, plaster, timber and carved trim. All arrays are float32, row zero at the top."""
import functools, json, os, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

N = 2048
HERE = Path(__file__).parent


def ease(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    if np.ndim(a) == 3 or np.ndim(b) == 3 or np.shape(a) == (3,):
        t = t[..., None]
    return a + (np.asarray(b, 'f4') - a) * t


@functools.lru_cache(24)
def noise(seed, lo=2, hi=64, beta=1.6, stretch=1.0, shape=(N, N)):
    """Band limited 1/f noise, zero mean, unit deviation. lo and hi count waves across the sheet."""
    h, w = shape
    fy = np.fft.fftfreq(h, 1 / h)[:, None] * stretch
    fx = np.fft.rfftfreq(w, 1 / w)[None]
    f = np.sqrt(fx * fx + fy * fy)
    gain = np.where((f >= lo) & (f <= hi), np.maximum(f, 1e-6) ** -beta, 0)
    g = np.random.default_rng(seed)
    spec = gain * np.exp(2j * np.pi * g.random(gain.shape))
    a = np.fft.irfft2(spec, s=shape)
    return ((a - a.mean()) / a.std()).astype('f4')


def blur(a, s):
    if s > 12 and a.ndim == 2:                          # the same bell, a hundred times cheaper when it is wide
        h, w = a.shape
        k = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None] ** 2))
        return np.fft.irfft2(np.fft.rfft2(a) * k, s=a.shape).astype(a.dtype)
    return ndi.gaussian_filter(a, (s, s) + (0,) * (a.ndim - 2), mode='wrap')


CC0 = json.loads((HERE / 'sources.json').read_text())


@functools.lru_cache(8)
def fetched(p, url):
    """The file p, fetched once from url. It comes under a name of this process's own and is opened whole before it takes its place, since several painters want the same scan at once and one that reads another's half file paints checkers."""
    p = Path(p)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True); t = p.with_name(f'.{os.getpid()}-{p.name}')
        try:
            subprocess.run(['curl', '-sfL', '-m', '120', '-o', str(t), url], check=True)
            with Image.open(t) as im: im.load()
            t.replace(p)
        finally: t.unlink(missing_ok=True)
    return p


def grain(name, folder=None):
    """Detail of one CC0 surface: (luminance ratio, height deviation), flat at large scale."""
    root = Path(folder or HERE.parents[3] / 'work/cc0')
    out = []
    for kind in 'dh':
        p = fetched(root / f'{name}_{kind}.jpg', CC0[name][kind])
        a = np.asarray(Image.open(p).convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255
        out.append(a)
    d, h = out
    d = d / np.maximum(blur(d, 60), .02)
    h = h - blur(h, 90)
    return d, h / max(h.std(), 1e-4)


def courses(seed, heights, widths, *, warp=3.0, round_=14, shape=(N, N)):
    """Lay blocks in courses. heights and widths are pixel ranges.

    Returns block index, distance in pixels to the block edge, and the block's local coordinates in -1..1.
    """
    H, W = shape
    g = np.random.default_rng(seed)

    def cut(total, lo, hi):
        n = max(1, round(total / g.uniform(lo, hi) if isinstance(lo, float) else total / ((lo + hi) / 2)))
        v = g.uniform(lo, hi, n)
        e = np.rint(np.concatenate([[0], np.cumsum(v)]) * total / v.sum()).astype(int)
        return e
    ys = cut(H, *heights)
    yy, xx = np.mgrid[0:H, 0:W].astype('f4')
    yy += warp * noise(seed + 1, 6, 60, 1.3, shape=shape)
    xx += warp * noise(seed + 2, 6, 60, 1.3, shape=shape)
    yy %= H
    xx %= W
    row = np.clip(np.searchsorted(ys, yy, side='right') - 1, 0, len(ys) - 2)
    ident = np.zeros(shape, 'i4')
    x0 = np.zeros(shape, 'f4')
    x1 = np.zeros(shape, 'f4')
    count = 0
    for r in range(len(ys) - 1):
        xs = cut(W, *widths)
        shift = g.uniform(0, W)
        m = row == r
        u = (xx[m] - shift) % W
        k = np.clip(np.searchsorted(xs, u, side='right') - 1, 0, len(xs) - 2)
        ident[m] = count + k
        x0[m] = u - xs[k]
        x1[m] = xs[k + 1] - u
        count += len(xs) - 1
    y0 = yy - ys[row]
    y1 = ys[row + 1] - yy
    dx, dy = np.minimum(x0, x1), np.minimum(y0, y1)
    # Rounded corners: distance to a rounded box.
    qx, qy = np.maximum(round_ - dx, 0), np.maximum(round_ - dy, 0)
    d = np.where((qx > 0) & (qy > 0), round_ - np.hypot(qx, qy), np.minimum(dx, dy))
    local = np.stack([(x0 - x1) / (x0 + x1), (y0 - y1) / (y0 + y1)], -1)
    return ident, d.astype('f4'), local.astype('f4'), count


def scatter(ident, count, seed, *layers):
    """Give every block its own cut of the same grain, so no two blocks match."""
    g = np.random.default_rng(seed)
    H, W = ident.shape
    oy, ox = g.integers(0, H, count), g.integers(0, W, count)
    yy, xx = np.mgrid[0:H, 0:W]
    y, x = (yy + oy[ident]) % layers[0].shape[0], (xx + ox[ident]) % layers[0].shape[1]
    return [a[y, x] for a in layers]


def normal(height_m, metres):
    """Tangent normal, OpenGL green, from a tileable height in metres."""
    s = height_m.shape[1] / metres
    dx = (np.roll(height_m, -1, 1) - np.roll(height_m, 1, 1)) * s / 2
    dy = (np.roll(height_m, -1, 0) - np.roll(height_m, 1, 0)) * s / 2
    n = np.stack([-dx, dy, np.ones_like(dx)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def cavity(h, s=6):
    """Bright on edges, dark in hollows, about -1..1."""
    c = h - blur(h, s)
    return np.clip(c / (2.5 * c.std() + 1e-9), -1, 1)


# What Skyrim's own sheets measure, the middle of each kind (78 stone, 47 wood, 9 plaster, 29 roof, 16 thatch and basket):
# contrast (deviation over mean of brightness), relief (mean sideways lean of the normal), and the brightest middle tone to use.
LIKE = dict(stone=(.38, .28, 112), wood=(.39, .26, 95), plaster=(.26, .21, 158), roof=(.39, .29, 105), fibre=(.45, .31, 105))


# Relief by size in 30 of Skyrim's wall sheets: slope of the normals at 40 to 120, 120 to 400 and 400 to 1500 mm. There is no
# parallax and no height map on any of 1,957 wall shapes read, and the walls have 1.5 to 6 triangles a square metre, so
# these slopes ARE the depth a player sees. Painted by eye, ours had half of it at the size of a block and a fifth above.
WALL = ((40, 120, .30), (120, 400, .32), (400, 1500, .19))


# The same for its plastered walls (Solitude and Whiterun, outside and in), 12 to 40 mm first: a coat has its depth finer than a stone has.
COAT = ((12, 40, .22), (40, 120, .15), (120, 400, .08), (400, 1500, .025))


def swell(height_m, metres, depth=1., bands=WALL):
    """Raise a stone sheet's broad relief to Skyrim's, size by size, without touching its grain."""
    h, w = height_m.shape
    f = np.hypot(np.fft.fftfreq(h, 1 / h)[:, None] * w / h, np.fft.rfftfreq(w, 1 / w)[None]) / metres      # waves a metre
    F, gain = np.fft.rfft2(height_m), np.ones((h, w // 2 + 1), 'f4')
    size = 1000 / np.maximum(f, 1e-3)
    for lo, hi, want in bands:
        q = (size >= lo) & (size < hi)
        own = np.fft.irfft2(F * q, s=(h, w))
        slope = float(np.sqrt((np.gradient(own, axis=0) ** 2 + np.gradient(own, axis=1) ** 2).mean()) * w / metres + 1e-9)
        gain[q] = 1 + depth * (np.clip(want / slope, 1, 3.2) - 1)
    from scipy.ndimage import uniform_filter
    return np.fft.irfft2(F * np.where(f < 12, uniform_filter(gain, 5), gain), s=(h, w)).astype('f4')


def develop(colour, height_m, shine, metres, kind, depth=1.):
    """The last step of every painter: bring a sheet to the depth, contrast and level that Skyrim's own sheets have.

    Paint by eye on a bright screen and everything comes out pale and flat: our stone had a third of the game's contrast and
    our wood a third of its relief, which is most of what made whole streets look basic. Hollows darken, high parts lift, the
    relief is raised, a pale sheet comes down to a tone the game's sun does not bleach, and the shine follows the light.
    The hue is the city's and is not touched. depth 0 leaves the sheet as painted; 1 is Skyrim's middle; 1.3 is a rough old place."""
    if not depth:
        return colour, height_m, shine
    want, lean, cap = LIKE[kind]
    if kind in ('stone', 'plaster'):
        height_m = swell(height_m, metres, depth, WALL if kind == 'stone' else COAT)
    h, w = height_m.shape
    px = w / metres / 1000                                      # texels a mm
    def high(mm):
        a = height_m - blur(height_m, max(1., mm * px))
        return a / max(float(a.std()), 1e-9)
    near, far = (1., .10) if kind == 'wood' else (.60, .22)     # in timber the grain is the depth, not the tool's long waves
    hollow = np.clip(near * high(3) + far * high(12) + far * high(45), -2.4, .25 if kind == 'wood' else .7)
    lum = np.maximum(colour @ np.array([.2126, .7152, .0722], 'f4'), 1e-4)
    tone = np.where(lum <= .0031308, lum * 12.92, 1.055 * lum ** (1 / 2.4) - .055)
    mid = float(np.median(tone))
    low = mid * (min(mid, cap / 255) / mid) ** min(depth, 1)
    t = np.log(np.maximum(tone / mid, .05))
    now = float(tone.std() / tone.mean())
    goal = max(now, now + depth * (want - now))
    k, g, most = 0., 1., .05 if kind == 'plaster' else .20      # a flaked patch in plaster is pale, not a pit
    for _ in range(14):                                         # hollows first, then the paint's own contrast
        got = np.exp(g * t + k * hollow)
        if float(got.std() / got.mean()) >= goal:
            break
        k, g = (k + .035, g) if k < most else (min(1.7 * most, k + .015), min(1.3 if kind == 'plaster' else 2., g + .09))        # and a stained wall is stained by its painter, or each mark turns black
    out = np.clip(low * np.exp(g * t + k * hollow), 0, .96)
    lin = np.where(out <= .04045, out / 12.92, ((out + .055) / 1.055) ** 2.4)
    colour = (colour * (lin / lum)[..., None]).clip(0, 1).astype('f4')
    n = normal(height_m, metres)
    lift = np.clip(lean / max(float(np.hypot(n[..., 0], n[..., 1]).mean()), 1e-4), 1, 2.8)
    shine = np.clip(shine * np.clip((out / low) ** 1.4, .15, 2.6) ** min(depth, 1), 0, 1)
    return colour, (height_m * (1 + depth * (lift - 1))).astype('f4'), shine.astype('f4')


def bleed(colour, alpha, solid=.6):
    """What is cut away takes the colour of the nearest leaf or thread: a sheet is read between its points and smaller further off, so what lies under a hole shows along every edge."""
    from scipy.ndimage import distance_transform_edt
    a = np.asarray(alpha)
    if a.max() < solid or a.min() >= solid:
        return colour
    i, j = distance_transform_edt(a < solid, return_distances=False, return_indices=True)
    return np.where((a < solid)[..., None], np.asarray(colour)[i, j], colour)


def save(folder, name, colour, height_m, shine, metres, alpha=None, glow=None, under=True):
    """colour linear 0..1, shine 0..1 becomes the specular amplitude, glow (linear) is what a window gives out. under: what is cut away takes the colour beside it
    (`bleed`); False for a sheet that stands as it was made."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    def ink(c):
        c = np.clip(c, 0, 1)
        return np.rint(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255).astype('u1')
    rgb = ink(colour if alpha is None or not under else bleed(np.asarray(colour), alpha))
    if glow is not None:
        Image.fromarray(ink(glow)).save(folder / f'{name}_g.png', compress_level=1)
    if alpha is not None:
        rgb = np.dstack([rgb, np.rint(np.clip(alpha, 0, 1) * 255).astype('u1')])
    Image.fromarray(rgb).save(folder / f'{name}_d.png', compress_level=1)
    n = normal(height_m, metres)
    a = np.rint(np.clip(np.broadcast_to(shine, height_m.shape), 0, 1) * 255)
    Image.fromarray(np.dstack([np.rint((n * .5 + .5) * 255), a]).astype('u1')).save(folder / f'{name}_n.png', compress_level=1)
