"""Quick tileable game maps from height fields: seconds each, no baking from meshes.

A map is made at its game size from metres: height (m) gives the normal, cavity and wear; colour is laid over it.
Everything tiles. Output is <name>.png (sRGB), <name>_n.png (OpenGL-free tangent normal, green down as Skyrim
reads it, specular strength in alpha).
"""
import numpy as np
from scipy import ndimage as nd
from PIL import Image


def noise(n, beta=1.6, seed=0, lo=1, hi=None, aspect=(1, 1)):
    """Tileable spectral noise, unit deviation. lo and hi bound the cycles per tile."""
    r = np.random.default_rng(seed)
    f = np.fft.rfft2(r.standard_normal((n, n)))
    y = np.fft.fftfreq(n)[:, None] * n * aspect[1]
    x = np.fft.rfftfreq(n)[None] * n * aspect[0]
    k = np.hypot(x, y)
    k[0, 0] = 1
    g = k ** (-beta / 1.0)
    g[k < lo] = 0
    if hi:
        g *= np.exp(-(k / hi) ** 2)
    g[0, 0] = 0
    a = np.fft.irfft2(f * g, (n, n))
    return ((a - a.mean()) / a.std()).astype('f4')


def sat(a):
    return np.clip(a, 0, 1)


def step(a, b, x):
    t = sat((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t[..., None]


def blur(a, s):
    return nd.gaussian_filter(a, s, mode='wrap')


def blocks(n, span, courses, lengths, seed, warp=.012, stagger=.45):
    """Coursed stones. Returns per pixel: id, distance to the nearest joint in metres, local u and v in the stone."""
    r = np.random.default_rng(seed)
    c = (np.arange(n) + .5) / n * span
    X, Y = np.meshgrid(c, c)
    wx, wy = noise(n, 1.4, seed + 1, 2, 40) * warp, noise(n, 1.4, seed + 2, 2, 40) * warp
    X, Y = (X + wx) % span, (Y + wy) % span
    hs = np.array(courses, float)
    hs *= span / hs.sum()
    top = np.concatenate(([0], np.cumsum(hs)))
    row = np.clip(np.searchsorted(top, Y, 'right') - 1, 0, len(hs) - 1)
    ident = np.zeros((n, n), 'i4')
    dist = np.zeros((n, n), 'f4')
    U, V = np.zeros((n, n), 'f4'), np.zeros((n, n), 'f4')
    nid = 0
    for i, h in enumerate(hs):
        ls = []
        while sum(ls) < span - lengths[0] * .6:
            ls.append(r.uniform(*lengths))
        ls = np.array(ls) * span / sum(ls)
        off = r.uniform(0, span)
        e = np.concatenate(([0], np.cumsum(ls)))
        m = row == i
        x = (X[m] + off) % span
        j = np.clip(np.searchsorted(e, x, 'right') - 1, 0, len(ls) - 1)
        dx = np.minimum(x - e[j], e[j + 1] - x)
        dy = np.minimum(Y[m] - top[i], top[i + 1] - Y[m])
        # rounded corners
        rr = .03
        qx, qy = np.maximum(rr - dx, 0), np.maximum(rr - dy, 0)
        d = np.where((dx < rr) & (dy < rr), rr - np.hypot(qx, qy), np.minimum(dx, dy))
        dist[m] = d
        ident[m] = nid + j
        U[m], V[m] = (x - e[j]) / ls[j], (Y[m] - top[i]) / h
        nid += len(ls)
    return ident, dist, U, V


def finish(name, out, height, rgb, spec, span, ao=1., strength=1.):
    """height in metres, rgb 0..255, spec 0..1 (scalar or map)."""
    n = len(height)
    px = span / n
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * px) * strength
    gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / (2 * px) * strength
    nn = np.stack((-gx, -gy, np.ones_like(gx)), -1)
    nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    cav = sat(.5 + (height - blur(height, .02 / px)) * 38) * .5 + sat(.5 + (height - blur(height, .08 / px)) * 14) * .5
    rgb = rgb * (1 - ao * (.62 - .9 * cav)[..., None]).clip(.35, 1.22)
    a = np.broadcast_to(np.asarray(spec, 'f4'), height.shape)
    rgba = np.concatenate((nn * .5 + .5, a[..., None]), -1)
    # normals were built with v pointing down the image, which is Skyrim's green-down convention
    Image.fromarray(np.rint(sat(rgba) * 255).astype('u1')).save(out / f'{name}_n.png', compress_level=1)
    Image.fromarray(np.rint(rgb.clip(0, 255)).astype('u1')).save(out / f'{name}.png', compress_level=1)
