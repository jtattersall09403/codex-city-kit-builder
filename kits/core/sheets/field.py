"""Tileable fields for painting stone, plaster, timber and carved trim. All arrays are float32, row zero at the top."""
import functools, json, subprocess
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
    return ndi.gaussian_filter(a, (s, s) + (0,) * (a.ndim - 2), mode='wrap')


CC0 = json.loads((HERE / 'sources.json').read_text())


@functools.lru_cache(8)
def grain(name, folder=None):
    """Detail of one CC0 surface: (luminance ratio, height deviation), flat at large scale."""
    root = Path(folder or HERE.parents[3] / 'work/cc0')
    out = []
    for kind in 'dh':
        p = root / f'{name}_{kind}.jpg'
        if not p.exists():
            root.mkdir(parents=True, exist_ok=True)
            subprocess.run(['curl', '-sfL', '-m', '120', '-o', str(p), CC0[name][kind]], check=True)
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


def save(folder, name, colour, height_m, shine, metres, alpha=None, glow=None):
    """colour linear 0..1, shine 0..1 becomes the specular amplitude, glow (linear) is what a window gives out."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    def ink(c):
        c = np.clip(c, 0, 1)
        return np.rint(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255).astype('u1')
    rgb = ink(colour)
    if glow is not None:
        Image.fromarray(ink(glow)).save(folder / f'{name}_g.png', compress_level=1)
    if alpha is not None:
        rgb = np.dstack([rgb, np.rint(np.clip(alpha, 0, 1) * 255).astype('u1')])
    Image.fromarray(rgb).save(folder / f'{name}_d.png', compress_level=1)
    n = normal(height_m, metres)
    a = np.rint(np.clip(np.broadcast_to(shine, height_m.shape), 0, 1) * 255)
    Image.fromarray(np.dstack([np.rint((n * .5 + .5) * 255), a]).astype('u1')).save(folder / f'{name}_n.png', compress_level=1)
