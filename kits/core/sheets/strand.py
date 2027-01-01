"""Sheets laid stem by stem: withies woven round stakes, shaggy straw, a loose fringe, and timber burnt to charcoal.

    from sheets import strand
    colour, height, shine, metres, alpha = strand.wattle(strand.Strand(withy=(104, 80, 52)))        # rows withy, under, tuft
    strand.shag(c, h, s, al, fibre look)            # the same straw put into a fibre.sheet's thatch row, whole part and loose ends
    strand.reeds(c, h, s, fibre look's cane)        # and standing reed, stem by stem with knuckles and sheaths, into its reed row
    strand.trodden(c, h)                             # years of feet on its woven row
    colour, height, shine, metres = strand.char(wood.Wood(...))                                     # the rows of wood.timber, burnt

Noise stretched along one way reads as a smear at arm's length: there is no stem in it to follow. Here each stem is a round thing with two ends,
laid over the ones before it, and the light, the relief and the dark between come from that. EVERY STEM RUNS ALONG U.
"""
import math
from dataclasses import dataclass, replace

import numpy as np
from scipy import ndimage as ndi

from . import wood
from .field import blur, develop, ease, mix, noise
from .masonry import lin

METRES = 2.
ROWS = dict(withy=1.0, under=.60, tuft=.40)
of = replace


@dataclass(frozen=True)
class Strand:
    withy: tuple = (116, 90, 58)
    bark: tuple = (78, 60, 42)              # every third withy still wears it
    straw: tuple = (150, 120, 74)
    dark: tuple = (20, 15, 10)              # behind everything
    gap: float = .25                        # a stake every so many metres (it has to divide 2 m evenly)
    rod: tuple = (.0055, .0100)             # half the thickness of a withy, metres
    depth: float = 1.
    seed: int = 1
    stalk: tuple = (1.7, 4.3)               # half a stalk's thickness in `under`, in pixels of a sheet of 2048: about (2.6, 6.6) where the roof is near the eye, or it reads as needles
    stalks: int = 3000                      # and how many of them
    lock: float = 1.                        # how far the sheaves differ, pale against dark
    tuft: tuple = (270, (.14, .43), (2.2, 4.8), (.07, .21))          # a loose fringe: how many stalks, how long, half how thick, and how far from its root it is closed straw with no gap
    seam: float = .62                       # how dark it is between two withies
    packed: tuple = None                    # `under` and `tuft` as combed thatch packed close, seen from a few paces: (layers, (half a stem's thickness, least and most, in pixels), how far stems lean from one another). None: loose straw on the dark
    twig: float = 0.                        # the straw seen from below: 0 fine and even, 1 as thick as a pencil, crossed and tumbled, with black between


def rows():
    y, out = 0., {}
    for k, h in ROWS.items():
        out[k] = ((y+.004)/METRES, (y+h-.004)/METRES)
        y += h
    return out


class Bed:
    """A band of a sheet that stems are laid on. Its size is in pixels; it wraps along U and is cut off across."""
    def __init__(self, tall, n, dark, floor=0.):
        self.C = np.broadcast_to(np.asarray(dark, 'f4'), (tall, n, 3)).copy()
        self.H = np.full((tall, n), floor, 'f4')
        self.A = np.zeros((tall, n), 'f4')
        self.t, self.n = tall, n

    def stem(self, g, x0, line, r, z, col, end=.6, wrap=False, side=.42):
        """side: how light a stem still is at its edge. line: the stem's middle in pixels across, one a pixel along; r: half its thickness in pixels; z: how high its middle lies, a number or one a pixel."""
        L = len(line)
        R = int(np.ceil(r))+1
        x = np.arange(L)
        rad = r*np.clip(np.minimum(x+1., (L-x)*end)/max(r*2, 1), .25, 1)
        at = np.rint(line).astype(int)
        for o in range(-R, R+1):
            y = at+o
            d = (y-line)/rad
            q = np.sqrt(np.clip(1-d*d, 0, 1))
            h = z+q*r
            j = (int(x0)+x) % self.n
            y = y % self.t if wrap else y
            ok = (np.abs(d) < 1) & (y >= 0) & (y < self.t)
            ok[ok] = h[ok] > self.H[y[ok], j[ok]]
            if ok.any():
                k = (side+(1-side)*q[ok])*(1+.10*np.sin(3.1*o+x[ok]*.02+line[0]))
                self.H[y[ok], j[ok]], self.C[y[ok], j[ok]], self.A[y[ok], j[ok]] = h[ok], (np.asarray(col)[ok] if np.ndim(col) == 2 else np.asarray(col))*k[:, None], 1.


def _pale(c, t):
    return c*(1-t)+c.mean()*t


def _wave(g, L, size, step):
    """A slow wander, one value a pixel."""
    k = max(2, int(L/step)+2)
    return np.interp(np.arange(L), np.linspace(0, L, k), g.normal(0, size, k))


def _straw(b, g, look, n, count, long=(.16, .5), r=(.9, 2.4), wild=.16, cell=None, tips=None, vary=.22, lock=1.):
    """Straw over a bed. tips: (x of the root in pixels, longest) for a fringe, whose stems all start together and end where they like."""
    ppm = n/METRES
    base = lin(np.array(look.straw))
    clump = 1.5*noise(int(g.integers(9999)), 5, 34, 1., stretch=.22, shape=(b.t if b.t % 2 == 0 else b.t+1, n))[:b.t]          # sheaves: some stand out pale, some lie back dark
    for i in range(count):
        L = int(g.uniform(*long)*ppm)
        x0 = g.integers(n) if tips is None else tips+int(g.uniform(0, .02)*ppm)
        lean = g.normal(0, .07) if g.random() > wild else g.normal(0, .42)
        y0 = g.uniform(-.02, 1.02)*b.t
        q = np.arange(L)
        lump = float(clump[int(np.clip(y0, 0, b.t-1)), int(x0+L*.4) % n])
        line = y0+lean*q+g.normal(0, .10)*q*q/max(L, 1)+_wave(g, L, .8, 60)
        c = base*np.clip(g.normal(1+.22*lock*lump, vary*(1+.3*(lock-1))), .35, 1.7+2*(vary-.22))*(np.array((1, .93, .78)) if g.random() < .3 else 1)
        c = _pale(c, g.uniform(0, .45))
        b.stem(g, x0, line, g.uniform(*r)*n/2048, (g.uniform(0, 7)+4.*lump+i/count*6)*n/2048, c)


def _packed(b, g, look, n, tips=None):
    """Thatch as it is seen from the room, a few paces off: layer on layer of stems over near black, each later layer lighter, every stem of its own tone and hue (brown, grey, pale straw), round, and
    lying as it fell: most within `lean` of the fall, one in eight across the rest. Sheaves of a few fingers' width lie a little higher or lower, paler or darker. tips: where the roots of a loose end are;
    its stems end where they like in the last hand's width."""
    layers, r, lean = look.packed
    k, ppm, w = n/2048, n/METRES, n//4
    base = lin(np.array(look.straw))
    hues = np.array([(1.08, 1., .84), (1., 1., 1.), (.98, 1., 1.06), (1.08, .88, .66), (1.12, 1.06, .92)])
    even = b.t+b.t % 2
    sheaf = noise(int(g.integers(9999)), 6, 40, .9, stretch=.14, shape=(even, n))[:b.t]
    comb = noise(int(g.integers(9999)), 3, 9, 1.2, stretch=.6, shape=(even, n))[:b.t]          # which way the comb went
    x0, x1 = (0, n) if tips is None else (tips, tips+w-5)
    b.C[:, x0:x1] = base*.05
    for l in range(layers):
        z0, tone = l*2.4*k, (.20, .48, .80, 1.0, 1.12)[min(4, l+5-layers)]
        pitch = 2*np.mean(r)*k*(.95, 1.0, 1.35, 1.9, 2.6)[l]
        for y0 in np.arange(-.05*b.t, 1.05*b.t, pitch):
            x = g.uniform(-.3, 0)*ppm if tips is None else g.uniform(0, (.006, .03, .10, .18, .22)[l])*ppm
            once = True
            while x < n if tips is None else once:
                once = False
                wild = g.random() < .125*(l > 0)
                if tips is None:
                    L = int(g.uniform(.16, .50)*ppm*(.55 if wild else 1))
                else:
                    reach = .385+.045*float(np.clip(comb[int(np.clip(y0, 0, b.t-1)), tips], -1.6, 1.4))+.012*l
                    L = int((reach+min(.035, abs(g.normal(0, .022)))-g.exponential(.03))*ppm-x)
                    if wild:
                        x += g.uniform(0, .5)*L
                        L = int(L*g.uniform(.3, .5))
                    L = min(L, int(w-6*k-x))
                if L > 20:
                    at, y = int(x0+x), y0+g.normal(0, .5*pitch)
                    i = int(np.clip(y, 0, b.t-1)), int(at+L*.4) % n
                    q = np.arange(L)
                    lay = .10*float(comb[i])+g.normal(0, lean) if not wild else g.choice((-1, 1))*math.tan(math.radians(g.uniform(22, 52)))
                    line = y+lay*(q-L*.4)+g.normal(0, .10)*q*(q-L)/L+_wave(g, L, .9*k, 80*k)
                    s = float(np.clip(sheaf[i], -2, 2))
                    c = _pale(base*hues[g.integers(5)], g.uniform(0, .35))*(.9+.2*np.sin(q/L*g.uniform(1, 9)+g.uniform(0, 6)))[:, None]
                    R = g.uniform(*r)*k*(1.1 if wild else 1)
                    b.stem(g, at, line, R, z0+(g.uniform(0, 2.2)+1.8*s+1.5*wild)*k, c*tone*np.clip(g.normal(.92+.16*s, .26), .45, 1.45), side=.34)
                x += L*g.uniform(.86, 1.05)


def _root(g, t, n, cells, reach):
    """Where a fringe still hangs together: solid at its root to a torn line, `reach` metres long at the least and the most, so it stays straw when it is small on the screen."""
    ppm, w = n/METRES, n//cells
    out = np.zeros((t, n), bool)
    for k in range(cells):
        line = np.interp(np.arange(t), np.linspace(0, t, max(4, t//int(.012*ppm))), g.uniform(*reach, max(4, t//int(.012*ppm))))*ppm
        out[:, k*w:k*w+w-4] = np.arange(w-4)[None] < line[:, None]
    return out


def _finish(b, n, look, deep=1., dark=.62):
    """The dark that lies between stems. Height comes back in metres."""
    ppm = n/METRES
    k = n/2048
    low = ease(-(b.H-blur(b.H, 5*k)), -.5*k, 5*k)+.6*ease(-(b.H-blur(b.H, 16*k)), -.5*k, 8*k)
    c = b.C*np.clip(1-dark*low, .10, 1)[..., None]
    return c, b.H/ppm*deep


def wattle(look=Strand(), n=2048):
    """withy: rods in and out of stakes. under: thatch from below, no two stems alike. tuft: four loose fringes, cut out."""
    g = np.random.default_rng(look.seed+41)
    ppm = n/METRES
    C, H, G, A = np.zeros((n, n, 3), 'f4'), np.zeros((n, n), 'f4'), np.full((n, n), .10, 'f4'), np.ones((n, n), 'f4')
    y = 0
    dark = lin(np.array(look.dark))
    for k, tall in ROWS.items():
        t = round(tall*ppm)
        b = Bed(t, n, dark)
        if k == 'withy':
            step = look.gap*ppm
            for s in range(round(METRES/look.gap)):          # the stakes, seen in the chinks
                w = int(.011*ppm)
                a = int((s+.5)*step)
                v = np.sqrt(np.clip(1-(np.arange(-w, w+1)/w)**2, 0, 1))
                b.H[:, a-w:a+w+1] = np.maximum(b.H[:, a-w:a+w+1], v*w*.55)
                b.C[:, a-w:a+w+1] = lin(np.array(look.bark))*(.25+.5*v)[None, :, None]
            v, i = 0., 0
            while v < t:
                r = g.uniform(*look.rod)*ppm
                v += r*.84
                x = np.arange(n)
                over = np.cos(np.pi*(x/step-.5))*(1 if i % 2 else -1)          # before one stake, behind the next
                base = lin(np.array(look.bark if g.random() < .33 else look.withy))*np.clip(g.normal(1, .20), .55, 1.5)
                base = _pale(base, g.uniform(0, .5))
                at = int(g.integers(n))
                while at < 2*n:          # one course is two or three rods, each end laid past the next
                    L = int(g.uniform(.7, 1.5)*ppm)
                    if at+L > 2*n-.25*n:
                        L = 2*n-at+int(.03*ppm)
                    j = (at+np.arange(L)) % n
                    tone = np.clip(1+.10*np.interp(np.arange(L), np.linspace(0, L, 14), g.normal(0, 1, 14)), .6, 1.4)[:, None]
                    taper = r*g.uniform(.82, 1.06)
                    b.stem(g, at, v+_wave(g, L, 1.3*n/2048, 190)+over[j]*1.1*n/2048*(1 if i % 2 else -1), taper, over[j]*.0055*ppm+g.uniform(0, 1.5), base*tone*g.uniform(.85, 1.15))
                    for q in g.uniform(0, L, 5):          # where a twig was cut off
                        e = int(q)
                        ln = np.full(int(3.2*taper), v+g.uniform(-.3, .3)*taper)
                        b.stem(g, at+e, ln, taper*.42, over[j[min(e, L-1)]]*.0055*ppm+taper*.78, base*.55)
                    at += L
                    if at >= n+n:
                        break
                v += r*.86
                i += 1
            c, h = _finish(b, n, look, dark=look.seam)
            G[y:y+t] = .12+.10*ease(h, 0, .02)
        elif k == 'under':
            w = look.twig
            if look.packed:
                _packed(b, g, look, n)
            else:
                _straw(b, g, look, n, round(look.stalks*(1-.66*w)), (.16, .55), (look.stalk[0]+1.5*w, look.stalk[1]+3.6*w), .13+.16*w, vary=.22+.20*w, lock=look.lock)
            c, h = _finish(b, n, look, 1+.8*w, dark=.80 if look.packed else .62)
            if w: low = np.clip((h-np.percentile(h, 4))/max(np.ptp(np.percentile(h, (4, 80))), 1e-6), 0, 1); c = c*(1-w*.78*(1-low)**1.3)[..., None]          # what lies deep lies in the dark
        else:
            w = look.twig
            for q in range(4):
                if look.packed:
                    _packed(b, g, look, n, q*n//4)
                else:
                    _straw(b, g, look, n, round(look.tuft[0]*(1-.5*w)), look.tuft[1], (look.tuft[2][0]+1.2*w, look.tuft[2][1]+2.6*w), .14+.12*w, tips=q*n//4)
            c, h = _finish(b, n, look, dark=.80 if look.packed else .62)
            m = ndi.maximum_filter(b.C, (3, 3, 1))          # colour under the cut edge, or a dark line shows round each stem
            c = np.where(b.A[..., None] > 0, c, m*.7)
            A[y:y+t] = np.maximum(b.A, _root(g, t, n, 4, look.tuft[3]))
            if look.packed:          # a soft edge, or far tips turn to scraps
                A[y:y+t] = np.clip(1.5*blur(A[y:y+t].astype('f4'), .8*n/2048), 0, 1)
        C[y:y+t], H[y:y+t] = c, h
        y += t
    c, h, s = develop(C.clip(0, 1), H, G, METRES, 'fibre', look.depth)
    return c, h, s, METRES, A


FINE = (420, 1.1, 2.7)


def shag(c, h, s, al, straw, seed=1, whole=.60, tall=.62, cells=5, hem=(170, 2.0, 4.2)):
    """Straw laid stem by stem over the thatch row at the head of a fibre.sheet, and five tufts of it over the loose ends below. Same places, same uses.
    hem: how many stems a tuft has, and how thick at the least and the most, in pixels of a sheet of 2048. FINE is as thin as the coat above it: for lite/reed.py."""
    n = c.shape[0]
    ppm = n/METRES
    look, g = Strand(straw=straw), np.random.default_rng(seed+77)
    a, b = round(tall*whole*ppm), round(tall*ppm)
    for lo, hi, loose in ((0, a, False), (a, b, True)):
        level = float(np.median(c[lo:hi].mean(-1)))
        q = Bed(hi-lo, n, lin(np.array(look.dark)))
        if not loose:
            _straw(q, g, look, n, 2400, (.18, .6), (1.3, 3.2), .06)
        else:
            for k in range(cells):
                _straw(q, g, look, n, hem[0], (.09, .345), hem[1:], .10, tips=k*n//cells+int(.004*n))
        cc, hh = _finish(q, n, look)
        if loose:
            cc = np.where(q.A[..., None] > 0, cc, ndi.maximum_filter(q.C, (3, 3, 1))*.7)
            cut = np.zeros_like(q.A)
            for k in range(cells):
                x0, x1 = k*n//cells, (k+1)*n//cells-3
                cut[:, x0:x1] = 1
            al[lo:hi] = np.maximum(q.A, _root(g, hi-lo, n, cells, (.05, .16)))*cut
        cc, hh, _ = develop(cc.clip(0, 1).astype('f4'), hh.astype('f4'), np.full(hh.shape, .1, 'f4'), METRES, 'fibre', 1.)
        c[lo:hi], h[lo:hi] = cc*np.clip(level/max(float(np.median(cc.mean(-1))), 1e-4), .5, 1.6), hh
    return c.clip(0, 1), h, s, al


def reeds(c, h, s, cane, seed=1, at=.62, tall=.36, across=(.0068, .0112), stain=.6, sheath=.35):
    """Standing reed laid stem by stem over the reed row of a fibre.sheet (at: where the row begins, metres): each with its own knuckles, thickness, colour and lean, some split, some still in
    their papery sheath, a few broken off or fallen across the rest, and damp drawn down them in streaks. For walls, screens and linings that are seen from within three metres.
    across: how thick a reed is at the least and the most, metres. Same place, same use."""
    n = c.shape[0]
    ppm, g = n/METRES, np.random.default_rng(seed+91)
    lo, hi = round(at*ppm), round((at+tall)*ppm)
    T, level = hi-lo, float(np.median(c[lo:hi].mean(-1)))
    b, base, X = Bed(T, n, lin(np.array((26, 19, 12)))), lin(np.array(cane)), np.arange(n)

    def coat(L, r, tone):                                       # a reed's colour along its length: knuckles dark with a pale collar, the green gone out of it unevenly
        x, k = np.arange(L), np.ones(L)
        q, joints = g.uniform(0, .25)*ppm, []
        while q < L:
            joints.append(q)
            q += g.uniform(.17, .34)*ppm
        for j in joints:
            k *= 1-.58*np.exp(-((x-j)/(.0026*ppm))**2)
            k *= 1+.24*np.exp(-((x-j-.009*ppm)/(.006*ppm))**2)
        hue = np.array([(1, 1, 1), (1.06, .96, .80), (.90, .98, .78), (.80, .72, .62), (1.12, 1.08, 1.0)])[g.choice(5, p=[.34, .24, .16, .14, .12])]
        k = k*(1+_wave(g, L, .11, .06*ppm)+_wave(g, L, .05, .008*ppm))*tone
        col = base*hue*k[:, None]
        for j in joints:                                        # the sheath: a pale papery leaf that wraps it above a knuckle and ends in a torn edge
            if g.random() < sheath:
                a, e = int(j), int(min(L, j+g.uniform(.04, .15)*ppm))
                col[a:e] = col[a:e]*.35+base*np.array((1.18, 1.12, 1.02))*.72*(1+_wave(g, e-a, .14, .004*ppm))[:, None] if e-a > 4 else col[a:e]
        return col
    y = -.004*ppm
    while y < T+.004*ppm:                                       # the wall itself: reeds side by side, each of two or three lengths that lap
        r = g.uniform(*across)*ppm/2
        x0, left = int(g.integers(n)), n
        tone = np.clip(g.normal(1, .17), .55, 1.5)
        for k in range(int(g.integers(1, 4))):
            L = int(n*g.uniform(.45, .9)) if left == n else left+int(.05*ppm)
            L = min(L, n)
            line = y+r+_wave(g, L, .0016*ppm, .28*ppm)+np.linspace(0, g.normal(0, .0022)*ppm, L)
            b.stem(g, x0, line, r*g.uniform(.88, 1.08), g.uniform(0, .0035)*ppm, coat(L, r, tone*g.uniform(.9, 1.1)))
            x0, left = x0+L-int(.03*ppm), left-L+int(.03*ppm)
            if left <= 0:
                break
        if left > 0:
            line = y+r+_wave(g, left+8, .0016*ppm, .28*ppm)
            b.stem(g, x0, line, r, .001*ppm, coat(left+8, r, tone))
        y += r*2*g.uniform(.84, 1.02)
    for _ in range(26):                                         # thin ones that slipped, broke or fell across
        L = int(g.uniform(.12, .9)*ppm)
        y0 = g.uniform(.02, .98)*T
        line = y0+np.arange(L)*g.normal(0, .035)+_wave(g, L, .002*ppm, .2*ppm)
        b.stem(g, g.integers(n), line, g.uniform(.0014, .0032)*ppm, .0095*ppm, coat(L, 1, g.uniform(.7, 1.25)))
    cc, hh = _finish(b, n, None, 1.)
    k = n/2048
    split = ease(noise(seed+17, 6, 900, .3, stretch=.012, shape=(T+T % 2, n))[:T], 1.25, 1.9)          # hair cracks along them
    run = ease(noise(seed+18, 1.5, 60, .9, stretch=.06, shape=(T+T % 2, n))[:T], .25, 1.9)*stain       # damp, drawn along the reed
    spot = ease(noise(seed+19, 12, 160, .6, stretch=.5, shape=(T+T % 2, n))[:T], 1.2, 2.2)*stain
    cc = cc*(1-.5*split-.0*k)[..., None]*(1-run[..., None]*np.array((.50, .56, .62)))*(1-.45*spot)[..., None]
    cc, hh, _ = develop(cc.clip(0, 1).astype('f4'), hh.astype('f4'), np.full(hh.shape, .12, 'f4'), METRES, 'fibre', 1.)
    c[lo:hi], h[lo:hi] = cc*np.clip(level/max(float(np.median(cc.mean(-1))), 1e-4), .5, 1.6), hh
    return c.clip(0, 1), h, s


def plaited(c, h, s, straw, dye=(), seed=1, at=.98, tall=.44, splint=.0183, turn=12, wear=.5):
    """The woven row of a fibre.sheet laid again splint by splint, over two and under two, the slant turned back every `turn` of them: a herringbone with a body. Each splint is split cane of its own
    width and tone that arches over its two neighbours and dives under the next two, pinched and dark where it goes down, its grain along it, its edges worn pale; a few are split, a few have slipped
    and show the dark. at, tall: where the row is, metres. dye: the colour of those that run across, or none. Use in place of the painted weave; `trodden` over it for a floor of some years."""
    n = c.shape[0]; ppm, g = n/METRES, np.random.default_rng(seed+190); lo, hi = round(at*ppm), round((at+tall)*ppm); T = hi-lo; rows_ = 4*max(1, round(tall/splint/4)); cols = 2*turn*max(1, round(METRES/splint/2/turn)); S = (n, n)
    hair = noise(seed+191, 30, 900, .5, stretch=.03, shape=S)[:T]; hair2 = noise(seed+192, 30, 900, .5, stretch=.03, shape=S).T[:T]; cloud = noise(seed+193, 1, 9, 1.4, shape=S)[:T]; wob = noise(seed+194, 2, 30, 1.2, shape=S)[:T]
    X, Y = np.broadcast_to((np.arange(n)+.5)/n*cols, (T, n)), np.broadcast_to(((np.arange(T)+.5)/T*rows_)[:, None], (T, n)); X, Y = (X+.10*wob) % cols, np.clip(Y+.10*np.roll(wob, 137, 1)*np.clip(np.minimum(Y, rows_-Y), 0, 1), 0, rows_-1e-3)
    i, j = X.astype(int) % cols, Y.astype(int); fu, fv = X % 1, Y % 1; slant = np.where((i//turn) % 2 == 0, 1, -1); k = (slant*i+j) % 4; over = k < 2
    I, J = np.meshgrid(np.arange(cols), np.arange(rows_)); up = (np.where((I//turn) % 2 == 0, I, -I)+J) % 4 < 2          # each float measured whole, the long ones at the turn too
    def runs(a):                                               # along the last axis, closed on itself: where in its run each cell stands, and how long that is
        m = a.shape[1]; b = np.concatenate([a]*3, 1); t = np.zeros(b.shape, int); e = np.zeros(b.shape, int)
        for q in range(1, 3*m): t[:, q] = np.where(b[:, q] & b[:, q-1], t[:, q-1]+1, 0)
        for q in range(3*m-2, -1, -1): e[:, q] = np.where(b[:, q] & b[:, q+1], e[:, q+1]+1, 0)
        return t[:, m:2*m], (t+e+1)[:, m:2*m]
    (ta, la), (tb, lb) = runs(up), (q.T for q in runs(~up.T)); p = np.where(over, (ta[j, i]+fu)/la[j, i], (tb[j, i]+fv)/lb[j, i])          # how far along its float: 0 where it comes up, 1 where it goes down
    who = np.where(over, j, 1000+i); rnd = lambda q, a, b: np.random.default_rng(seed+q).uniform(a, b, 1000+cols)[who]
    wide, off = rnd(1, .80, 1.0), rnd(2, -.07, .07); q = (np.where(over, fv, fu)-.5-off)/(wide*.5)*(1+.10*(1-np.sin(math.pi*p))); on = np.abs(q) < 1
    arch = np.sin(math.pi*np.clip(p, 0, 1))**.75; dome = np.clip(1-np.abs(q)**3.2, 0, 1)**.6; z = np.where(on, .0004+.0046*arch+.0012*dome+.0004*q*rnd(3, -1, 1), -.0012)
    run = np.where(over, hair, hair2); split = (np.abs(q-rnd(4, -.5, .5)) < .07) & (rnd(5, 0, 1) < .10) & on; z = z-.0010*split; base = np.where(over[..., None], lin(straw), lin(dye) if len(dye) else lin(straw)*.86)
    long_ = np.sin(np.where(over, X, Y)*rnd(6, .10, .32)+rnd(7, 0, 6.3)); tone = rnd(8, .72, 1.20)*(1+.10*long_)*(1+.15*run+.06*cloud)*(.12+.70*arch+.26*dome)*np.where(on, 1, .08)*np.where(split, .4, 1)
    worn = ease(noise(seed+195, 2, 16, 1.2, shape=S)[:T], .1, 1.7)*wear; C = base*tone[..., None]; C = mix(C, lin(straw)*.80*tone[..., None], .50*worn); rub = np.clip(arch-.80, 0, .2)*5*dome*on*worn; C = C*(1+.35*rub[..., None]); warm = (rnd(9, -.06, .06))[..., None]*np.array([1., .1, -1.]); C = C*(1+warm)
    c[lo:hi], h[lo:hi], s[lo:hi] = np.clip(C, 0, 1), z, .10+.10*arch*on; return c, h


def trodden(c, h, seed=1, at=.98, tall=.44, strand=.0183, wear=.6):
    """Years of feet and hands on the woven row of a fibre.sheet (at: where it begins, metres; strand: how wide one of its strands is): each strand gets a tone and a grain of its own, the dye
    fades in patches, some strands have snapped and left a dark gap with a splinter beside it, and dirt lies between them. wear: 0 new to 1 worn out. Same place, same use."""
    n = c.shape[0]
    ppm, g = n/METRES, np.random.default_rng(seed+93)
    lo, hi = round(at*ppm), round((at+tall)*ppm)
    T, w = hi-lo, strand*ppm
    q, z, S = c[lo:hi].copy(), h[lo:hi].copy(), (T+T % 2, n)
    u = n/(24*max(1, round(METRES/strand/24)))                  # the weave comes round whole along U, so its strands are a little wider or narrower that way
    i, j = (np.arange(n)/u).astype(int), (np.arange(T)/w).astype(int)
    along = np.repeat(g.normal(1, .13, (j.max()+1, n//97+2)), 97, 1)[:, :n]           # one strand changes its tone every few hands
    up = np.repeat(g.normal(1, .11, (T//71+2, i.max()+1)), 71, 0)[:T]
    hair = noise(seed+21, 30, 900, .3, shape=S)[:T]
    q = q*((along[j]+up[:, i])/2*(1+.09*hair))[..., None]
    fade = ease(noise(seed+22, 1.5, 12, 1.1, shape=S)[:T], -.2, 1.6)*wear*.62                       # where it is walked on, both colours come to one
    mean = q.mean((0, 1))
    q = q*(1-fade[..., None])+(mean*(.55+.6*(q.mean(-1)/q.mean())[..., None]))*fade[..., None]
    dirt = ease(noise(seed+23, 3, 60, .9, shape=S)[:T], .3, 2.)*wear
    q = q*(1-.55*dirt[..., None]*np.array((.85, .95, 1.05)))
    low = ease(-z/(z.std()+1e-9)+z.mean()/(z.std()+1e-9), .2, 1.8)
    q = q*(1-.45*low*wear)[..., None]
    for _ in range(int(46*wear)):                               # snapped strands
        a, b = int(g.integers(i.max()+1)), int(g.integers(1, j.max()))
        k = int(g.integers(1, 4))
        ys, xs = (slice(int(b*w), int((b+1)*w)), slice(int(a*u), int((a+k)*u))) if g.random() < .5 else (slice(int(b*w), int((b+k)*w)), slice(int(a*u), int((a+1)*u)))
        q[ys, xs] *= g.uniform(.22, .45)
        z[ys, xs] -= .0028
    b = Bed(T, n, (0, 0, 0))
    for _ in range(int(60*wear)):                               # and their splinters
        L = int(g.uniform(.015, .07)*ppm)
        b.stem(g, g.integers(n), g.uniform(0, T)+np.arange(L)*g.normal(0, .6), g.uniform(.0006, .0016)*ppm, .003*ppm, mean*g.uniform(.9, 2.))
    on = b.A > 0
    q[on], z[on] = b.C[on], z[on]+.002
    c[lo:hi], h[lo:hi] = q.clip(0, 1), z
    return c, h


def char(look=wood.Wood(base=(66, 48, 36), grey=.05, wear=.3, checks=1., tool='adze', joints=False), n=2048, burnt=.72, ash=.16, seed=3):
    """Burnt timber on the rows of wood.timber: split deep along the grain, cracked across between the splits where the fire stayed, brown wood where the coal has fallen off, ash on the ridges."""
    c, h, s, m = wood.timber(look, n)
    ppm = n/m
    g = np.random.default_rng(seed+500)
    f = lambda k, lo, hi, beta=1.2, **q: noise(seed*1000+k, lo, hi, beta, shape=(n, n), **q)
    warp, fine, big = f(1, 3, 40), f(2, 60, 700, .6), f(3, 2, 9, 1.4, stretch=.35)
    x = np.arange(n)
    for name, (v0, v1) in wood.rows(m).items():
        a, b = round(v0*n), round(v1*n)
        t = b-a
        if name.startswith('end'):
            c[a:b] *= np.array((.42, .38, .36))
            continue
        edge, y = [0], 0          # the splits: long, wandering, some of them gaping
        while y < t:
            y += int(g.uniform(.016, .050)*ppm)
            edge.append(min(y, t))
        E = np.array([np.zeros(n)+e+(0 if e in (0, t) else 1)*(ndi.gaussian_filter1d(g.normal(0, 1, n), 60*n/2048, mode='wrap')*60*n/2048*.9) for e in edge])
        E = np.maximum.accumulate(np.clip(E, 0, t), 0)
        wide = np.array([np.clip(ndi.gaussian_filter1d(g.normal(0, 1, n), 90*n/2048, mode='wrap')*16+.22, .05, 1.5) for _ in edge])*.0032*ppm
        yy = np.arange(t)[:, None]
        lane = (yy[None] >= E[:, None]).sum(0)-1
        lane = np.clip(lane, 0, len(edge)-2)
        up, dn = yy-np.take_along_axis(E, lane, 0), np.take_along_axis(E, lane+1, 0)-yy
        d = np.minimum(up/np.take_along_axis(wide, lane, 0), dn/np.take_along_axis(wide, lane+1, 0))          # in widths of the split
        near = np.minimum(up, dn)
        over = np.full((t, n), 1e3, 'f4')          # and the cracks across a lane, slantwise and bent
        for k in range(len(edge)-1):
            u = 0.
            reach = int(.07*ppm)
            span = max(1., edge[k+1]-edge[k])
            while u < n:
                w, sl, be = g.choice([.3, .55, .9, 1.5])*g.uniform(.7, 1.2)*.0014*ppm, g.normal(0, .35), g.normal(0, .25)*span
                rel = (up/span-.5)
                y0, y1 = max(0, int(E[k].min())), min(t, int(E[k+1].max())+1)
                X = np.arange(int(u)-reach, int(u)+reach)
                j = X % n
                off = X[None]-(u+sl*span*rel[y0:y1][:, j]+be*(rel[y0:y1][:, j]**2-.25))+warp[a+y0:a+y1][:, j]*3.*n/2048
                w_ = np.where(lane[y0:y1][:, j] == k, np.minimum(over[y0:y1][:, j], np.abs(off)/w), over[y0:y1][:, j])
                over[y0:y1, j] = w_
                u += g.uniform(.013, .055)*ppm*(1 if g.random() < .85 else 2.6)
        hot = ease(big[a:b]*.6+fine[a:b]*.05+(burnt-.5)*2.6, -.7, .75)          # how far it has gone to coal
        cr = np.maximum(1-ease(d, .5, 2.0), hot*(1-ease(over, .4, 2.0))*.85)
        belly = np.clip(near/(.010*ppm), 0, 1)**.5*np.clip(over*.0016/.010, 0, 1)**.35
        coal = lin(np.array((33, 29, 28)))*(1+.22*fine[a:b]+.5*(belly-.5))[..., None].clip(.3, 2)
        brown = c[a:b]
        out = mix(brown, coal, .93*hot)
        ridge = hot*ease(belly+.18*fine[a:b]+.25*warp[a:b], .95, 1.5)*ash
        out = mix(out, np.broadcast_to(lin(np.array((124, 120, 116))), out.shape), ridge)
        c[a:b] = out*(1-.90*cr)[..., None]
        h[a:b] = h[a:b]*(1-.5*hot)+(.0042*belly*hot-.0065*cr).astype('f4')
        s[a:b] = s[a:b]*(1-hot)+hot*(.10+.22*belly)*(1-cr)
    return c.clip(0, 1).astype('f4'), h.astype('f4'), s.clip(0, 1).astype('f4'), m
