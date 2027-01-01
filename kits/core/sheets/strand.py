"""Sheets laid stem by stem: withies woven round stakes, shaggy straw, a loose fringe, and timber burnt to charcoal.

    from sheets import strand
    colour, height, shine, metres, alpha = strand.wattle(strand.Strand(withy=(104, 80, 52)))        # rows withy, under, tuft
    strand.shag(c, h, s, al, fibre look)            # the same straw put into a fibre.sheet's thatch row, whole part and loose ends
    colour, height, shine, metres = strand.char(wood.Wood(...))                                     # the rows of wood.timber, burnt

Noise stretched along one way reads as a smear at arm's length: there is no stem in it to follow. Here each stem is a round thing with two ends,
laid over the ones before it, and the light, the relief and the dark between come from that. EVERY STEM RUNS ALONG U.
"""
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


def _straw(b, g, look, n, count, long=(.16, .5), r=(.9, 2.4), wild=.16, cell=None, tips=None, lock=1.):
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
        c = base*np.clip(g.normal(1+.22*lock*lump, .22*(1+.3*(lock-1))), .35, 1.7)*(np.array((1, .93, .78)) if g.random() < .3 else 1)
        c = _pale(c, g.uniform(0, .45))
        b.stem(g, x0, line, g.uniform(*r)*n/2048, (g.uniform(0, 7)+4.*lump+i/count*6)*n/2048, c)


def _packed(b, g, look, n, tips=None):
    """Thatch combed and packed: layer on layer of fine stems side by side, all but parallel, the lowest already closed, so that what lies between two stems is the next one, a little darker. Sheaves of
    a few fingers' width differ a little in tone and lie a little higher or lower. tips: where the roots of a loose end are; its stems end where they like in the last hand's width."""
    layers, r, lean = look.packed
    k, ppm = n/2048, n/METRES
    base = lin(np.array(look.straw))
    even = b.t+b.t % 2
    sheaf = noise(int(g.integers(9999)), 6, 46, .9, stretch=.10, shape=(even, n))[:b.t]
    comb = noise(int(g.integers(9999)), 2, 9, 1.4, stretch=.5, shape=(even, n))[:b.t]          # which way the comb went
    b.C[:] = base*.55
    for l in range(layers):
        z0, tone = l*2.2*k, .74+.26*(l+1)/layers
        pitch = 2*np.mean(r)*k*(.80 if l < 2 else 1.15)
        for y0 in np.arange(-.04*b.t, 1.04*b.t, pitch):
            x = g.uniform(-.3, 0)*ppm if tips is None else g.uniform(0, (.006, .03, .12, .2)[min(l, 3)])*ppm
            once = True
            while x < n if tips is None else once:
                once = False
                if tips is None:
                    L = int(g.uniform(.22, .55)*ppm)
                else:
                    reach = .385+.045*float(np.clip(comb[int(np.clip(y0, 0, b.t-1)), tips], -1.6, 1.4))+.012*l
                    L = int((reach+min(.035, abs(g.normal(0, .022)))-g.exponential(.022))*ppm-x)
                    L = min(L, int(n//4-5*k-x))
                if L > 20:
                    at, y = int(x if tips is None else tips+x), y0+g.normal(0, .4*pitch)
                    i = int(np.clip(y, 0, b.t-1)), int(at+L*.4) % n
                    q = np.arange(L)
                    wild = 3. if g.random() < .03*(l == layers-1) else 1.
                    line = y+(.07*float(comb[i])+g.normal(0, lean)*wild)*(q-L*.4)+g.normal(0, .025)*q*q/L+_wave(g, L, .5*k, 70*k)
                    s = float(np.clip(sheaf[i], -2, 2))
                    c = _pale(base*(np.array((1, .94, .82)) if g.random() < .3 else 1), g.uniform(0, .25))
                    b.stem(g, at, line, g.uniform(*r)*k, z0+(g.uniform(0, 1.6)+1.5*s)*k, c*tone*np.clip(g.normal(1+.13*s, .10), .6, 1.45), side=.66)
                x += L*g.uniform(.86, .99)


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
            if look.packed:
                _packed(b, g, look, n)
            else:
                _straw(b, g, look, n, look.stalks, (.16, .55), look.stalk, .13, lock=look.lock)
            c, h = _finish(b, n, look, dark=.34 if look.packed else .62)
        else:
            for q in range(4):
                if look.packed:
                    _packed(b, g, look, n, q*n//4)
                else:
                    _straw(b, g, look, n, look.tuft[0], look.tuft[1], look.tuft[2], .14, tips=q*n//4)
            c, h = _finish(b, n, look, dark=.34 if look.packed else .62)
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
