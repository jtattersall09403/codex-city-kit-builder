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
    hide: tuple = ()                                # (x, y, radius) as shares of the sheet: marks to lose


def face(F, finish=True):
    s = F.seed; L, H = scan(F.scans[0][0], turned=F.turned)
    for i, (n, share) in enumerate(F.scans[1:]):
        a, b = scan(n); k = ease(noise(s + 30 + i, 2, 9, 1.4) + .8 * (H - b) * .3, 1.2 - 2.4 * share, 1.7 - 2.4 * share); L, H = mix(L, a, k), mix(H, b, k)
    for x, yy, r in F.hide:                         # a mark that would show at every repeat goes under another scan
        a, b = scan((F.scans + F.scans)[1][0]); Y, X = np.mgrid[0:N, 0:N].astype('f4') / N; k = 1 - ease(np.hypot(X - x, Y - yy) + .02 * noise(s + 40, 3, 30), r * .8, r * 1.1); L, H = mix(L, a, k), mix(H, b, k)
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
