"""Scraped hide, bone and shell on one sheet, and hide panels painted with figures that glow when a lamp stands behind them.

    from sheets import hide
    colour, height, shine, metres = hide.hide(hide.Hide(base=(196, 170, 128)))
    H = hide.stock('MyHide')                               # rows hide, bone, horn, shell for lite/cover.py `skin`, `scales`, lite/craft.py
    colour, height, shine, metres, None, glow = hide.panels(hide.Hide(...), figures=('leviathan', 'heron', 'boat', 'fish', 'tree', None))

    colour, height, shine, metres, None, glow = hide.laced()      # plain amber hide sewn on withies, no figure: a small window, a lamp

Natural hide and scale sewn in bands, and beams of bone, are `sheets/beast.py`. The hide is pale on purpose: a painted plane is the model's own vertex colour over it, so a people that paints in every colour needs one sheet.
'hide' and 'bone' run along U. 'shell' holds five shells side by side, hinge at the top.
"""
import math
from dataclasses import dataclass
import numpy as np
from PIL import Image, ImageDraw
from . import field
from .field import develop, ease, mix, noise
from .masonry import lin

METRES = 2.
ROWS = dict(hide=1.10, bone=.34, horn=.16, shell=.40)
CELLS = 5


@dataclass(frozen=True)
class Hide:
    base: tuple = (204, 180, 140)       # the scraped side
    dark: tuple = (112, 78, 48)         # where it is thick, smoked or wet
    bone: tuple = (196, 184, 152)
    horn: tuple = (74, 58, 44)
    shell: tuple = ((226, 218, 200), (206, 190, 170), (188, 178, 172))
    veins: float = .5
    smoke: float = .3
    paint: tuple = (44, 30, 24)         # what the figures are drawn with
    lamp: tuple = (255, 168, 78)        # the light that comes through
    seed: int = 1
    power: float = 1.                   # `panels` only: how bright the lamp behind them is
    tall: float = 1.                    # `panels` only: how many times taller the wall's panel is than the sheet's: hides, seams and stitches are laid that much shorter, so that they stand true on it
    stitch: float = 1.                  # with laced: how large its cord and its lips are drawn. A panel that is a metre and a half wide wants .4, or its stitches are as long as a hand
    laced: bool = False                 # `panels` only, with sewn: a few great hides, thick dark ones among thin pale ones, drawn together with cord over raised lips; those behind a figure are the thin ones
    sewn: float = 0.                    # `panels` only: how many hides are sewn into the height of one panel, 0 for one hide a panel


def rows():
    y, out = 0., {}
    for k, h in ROWS.items():
        out[k] = ((y+.004)/METRES, (y+h-.004)/METRES)
        y += h
    return out


def stock(mat):
    from lite import craft
    return craft.Stock(mat, rows(), METRES, 'fibre')


def _skin(look, n, shape):
    """Colour and height of scraped hide: cloudy, thin and thick, with veins, old scars and pores."""
    s = look.seed*1000+300
    f = lambda k, lo, hi, b=1.4, **q: noise(s+k, lo, hi, b, shape=shape, **q)
    big, mid, fine = f(1, 1, 6), f(2, 5, 40), f(3, 60, min(shape)//2, .4)
    v = 0.
    for k, (lo, hi, w) in enumerate(((2, 9, 1.), (5, 22, .6))):
        q = f(10+k, lo, hi, 1.6)
        v = np.maximum(v, w*(1-ease(np.abs(q), .0, .055)))
    scar = 1-ease(np.abs(f(20, 1, 7, 1.7)+1.1), 0, .02)
    thick = ease(big+.4*mid, -.3, 1.8)
    c = mix(np.broadcast_to(lin(look.base), (*shape, 3)), lin(look.dark), np.clip(.10+.62*thick*look.smoke*2+.34*look.veins*v, 0, .9))
    c = c*(1+.10*mid+.05*fine)[..., None]
    h = .0010*mid+.0006*fine+.0014*v-.0012*scar+.002*big
    return c, h, thick, v


def hide(look=Hide(), n=1024):
    s = look.seed*1000+300
    r = np.random.default_rng(s)
    C, H, G = np.zeros((n, n, 3), 'f4'), np.zeros((n, n), 'f4'), np.full((n, n), .16, 'f4')
    for k, (a, b) in rows().items():
        t = slice(max(0, round(a*n)-2), min(n, round(b*n)+2))
        m = t.stop-t.start
        if k == 'hide':
            c, h, thick, v = _skin(look, n, (n, n))
            # laid as leather lies: folds that cross one another, lit on one lip; the knife's strokes; hair left in patches; rings where it was wet
            q = lambda k, lo, hi, b=1.4, **w: noise(s+k, lo, hi, b, shape=(n, n), **w)
            wx, wy = 14*q(60, 2, 20), 14*q(61, 2, 20)
            yy, xx = np.mgrid[:n, :n]
            warp = lambda a: a[(yy+wy*n/1024).astype(int) % n, (xx+wx*n/1024).astype(int) % n]
            bill = lambda k, lo, hi, b, e: 1-np.minimum(1, np.abs(warp(q(k, lo, hi, b, stretch=e)))/1.1)**.62          # crumpled: broad cushions between sharp folds
            fold = 1.0*bill(62, 3, 9, 1.4, .7)*ease(q(66, 1, 5, 1.2), -.7, .8)+.62*bill(63, 8, 26, 1.3, 1.5)*ease(q(67, 1, 7, 1.2), -.5, .9)+.34*bill(64, 26, 80, 1.1, .8)
            soft = field.blur(fold, n/500); lip = soft-np.roll(soft, (round(n/220), round(n/340)), (0, 1)); crease = np.clip(soft-.62, 0, 1)*1.1
            knife = q(70, 20, 300, .7, stretch=9.)*ease(q(71, 1, 6, 1.2), .1, 1.2)
            hair = ease(q(72, 30, 400, .5, stretch=.12), .5, 1.9)*ease(q(73, 1, 9, 1.3), .7, 1.5)
            wet = q(74, 1, 7, 1.5); ring = np.exp(-((wet-.75)/.07)**2)+.45*ease(wet, .75, .95)
            c = c*(1+np.clip(1.15*lip, -.42, .42)+.03*knife)[..., None]
            c = mix(c, lin(look.dark)*.55, (.52*crease+.45*hair+.26*ring*(1-.5*look.smoke)).clip(0, .85))
            h = h-.0052*soft+.0002*knife+.0014*hair
            C[t], H[t] = c[t], h[t]
            G[t] = .16+.10*(1-thick[t])
        elif k in ('bone', 'horn'):
            g = noise(s+40+len(k), 1, 200, .6, stretch=.05, shape=(n, n))[t]
            z = noise(s+44+len(k), 2, 20, 1.4, shape=(n, n))[t]
            crack = 1-ease(np.abs(noise(s+47+len(k), 1, 14, 1.2, stretch=.06, shape=(n, n))[t]), .0, .03)
            pit = ease(noise(s+49, 60, 400, .3, shape=(n, n))[t], 1.7, 2.6)
            base = lin(getattr(look, k))
            c = np.broadcast_to(base, (m, n, 3))*(1+(.12 if k != 'bone' else .045)*g+.16*z-.50*crack-(.35 if k != 'bone' else .55)*pit)[..., None]
            C[t] = mix(c, lin(look.dark), np.clip(.20*ease(z, .2, 2), 0, 1))
            H[t] = (.0012 if k != 'bone' else .0004)*g+.002*z-.0030*crack-.0020*pit
            G[t] = .22
            if k == 'bone':                                 # it splits along its length as it dries, and is stained in the splits and where it was held
                split = np.exp(-(noise(s+80, 1, 40, 1.1, stretch=.035, shape=(n, n))[t]/.085)**2)*ease(noise(s+81, 1, 9, 1.2, stretch=.4, shape=(n, n))[t], -.2, .9)
                old = ease(noise(s+82, 1, 12, 1.4, stretch=.5, shape=(n, n))[t], .1, 1.6)
                C[t] = mix(C[t], lin(look.dark)*.5, (.72*split+.34*old).clip(0, .85)); H[t] -= .0028*split
        else:
            y, x = np.mgrid[:m, :n].astype('f4')
            y, w = y/m, n/CELLS
            i = np.minimum((x/w).astype(int), CELLS-1)
            u = x/w-i-.5
            d = np.hypot(u*1.02, (y-.04)*.98)/.98          # from the hinge
            an = np.arctan2(u, y+.10)
            ribs = np.cos(an*(34+4*(i % 3)))
            rings = np.sin(d*(46+9*(i % 2))+noise(s+60, 2, 12, 1.2, shape=(n, n))[t]*1.4)
            tone = np.array([lin(q) for q in look.shell])[i % len(look.shell)]
            band = .5+.5*np.sin(d*17+i*1.9)
            fan = an*(34+4*(i % 3))/math.tau; one = np.modf(np.abs(np.sin(np.floor(fan+.5)*12.9898+i*7.1))*43758.5)[0]; old = noise(s+62, 2, 14, 1.3, shape=(n, n))[t]; grow = np.exp(-((np.modf(d*6.3+.10*old+i*.37)[0]-.5)/.05)**2)*ease(old, -.6, .9)          # each rib its own tone, a few years' dark growth lines, no plaid
            C[t] = tone*(.84+.17*ribs+.13*(one-.5)+.020*rings-.20*grow-.10*ease(old, .4, 2.)-.45*ease(d, .86, 1.02)-.30*(1-ease(d, .02, .20)))[..., None]*np.stack([1+.05*band, 1+.01*band-.05*grow, 1-.05*band-.10*grow], -1)
            H[t] = .0045*ribs*ease(d, .05, .5)-.0012*grow+.0002*rings+.006*(1-d*d)
            G[t] = .34
    return *develop(C.clip(0, 1), H, G.clip(0, 1), METRES, 'plaster', 1.), METRES


# ---------------------------------------------------------------- figures
def _p(*q): return [(float(x), float(y)) for x, y in q]


def _band(xy, r):
    """The outline of a stroke along points with a radius at each."""
    P, r = np.asarray(xy, float), np.asarray(r, float)
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)+1e-9
    q = np.stack([-d[:, 1], d[:, 0]], 1)*r[:, None]
    return [tuple(p) for p in np.r_[P+q, (P-q)[::-1]]]


def figure(name, w, h, k=2):
    """A mask, h by w, of a painted figure in flat brushed shapes. Points are shares of the panel's width, y down."""
    im = Image.new('L', (w*k, h*k), 0)
    d = ImageDraw.Draw(im)
    X, top = w*k, h*k/2
    pt = lambda q: [(X*(.5+x), top+X*y) for x, y in q]
    fill = lambda q, v=255: d.polygon(pt(q), fill=v)
    dot = lambda x, y, r, v=255: d.ellipse([*pt([(x-r, y-r)])[0], *pt([(x+r, y+r)])[0]], fill=v)
    t = np.linspace(0, 1, 60)
    if name == 'leviathan':
        P = np.stack([.33*np.sin(t*math.tau*1.12+.5)*(1-.25*t), -.56+1.10*t], 1)
        fill(_band(P, .085*np.sin(np.clip(t*.93+.07, 0, 1)*math.pi)**.55+.006))
        for i in range(6, 54, 4):
            a, b = P[i], P[i+1]
            q = unit2(b-a)
            s = np.array([-q[1], q[0]])
            for e in (-1, 1):
                fill([a+s*e*.07, a+s*e*.135+q*.03, b+s*e*.07+q*.03])
        c = P[1]
        fill([c+(-.02, -.06), c+(.16, -.05), c+(.25, .01), c+(.17, .02), c+(.24, .05), c+(.05, .08), c+(-.08, .04)])
        dot(*(c+(.06, -.01)), .014, 0)
        for i in range(8, 52, 3):
            dot(*P[i], .014, 0)
    elif name == 'heron':
        n = np.stack([-.02+.17*np.sin(t*4.4+.3), -.50+.62*t], 1)
        fill(_band(n, .020+.052*t**2.2)); fill([(-.10, .02), (.12, .02), (.10, .20), (-.16, .22)])          # its breast, so that the neck runs into the body
        fill(_band(np.stack([.03-.36*t, .10+.26*t+.10*np.sin(t*3)], 1), .115*np.sin(np.clip(t*.86+.12, 0, 1)*math.pi)**.7+.01))
        c = n[0]
        fill([c+(-.05, -.02), c+(.05, -.03), c+(.36, .055), c+(.04, .035), c+(-.04, .03)])
        fill([c+(-.03, -.025), c+(-.26, -.085), c+(-.05, .015)])
        dot(*(c+(.02, -.004)), .011, 0)
        for x0, x1 in ((-.04, .06), (-.10, -.16)):
            fill(_band([(x0, .26), (x0-.02, .44), (x1, .60)], [.013, .010, .010]))
            for a in (-.09, 0, .08):
                fill(_band([(x1, .595), (x1+a, .635)], [.010, .004]))
        for y in (.17, .22, .27):
            fill(_band([(-.26, y+.10), (-.04, y-.05)], [.006, .012]), 0)
    elif name == 'boat':
        fill(_band(np.stack([-.44+.88*t, .16+.20*np.sin(t*math.pi)-.26*np.abs(2*t-1)**5], 1), .022+.062*np.sin(t*math.pi)**.6))
        fill(_band([(.0, .28), (.02, -.44)], [.016, .010]))
        fill([(.045, -.40), (.34, -.02), (.05, .12)])
        fill([(-.01, -.34), (-.26, .02), (-.02, .10)])
        for y in (-.22, -.08):
            fill(_band([(.05, y), (.30, y+.10)], [.007, .007]), 0)
        dot(-.24, .10, .034)
        fill([(-.29, .28), (-.27, .13), (-.20, .13), (-.18, .28)])
        for y in (.46, .53, .60):
            fill(_band(np.stack([-.42+.84*t, y+.018*np.sin(t*26+y*40)], 1), .010+.004*np.sin(t*9)))
    elif name == 'fish':
        for cx, cy, s, e in ((-.03, -.36, .78, 1), (.06, .02, 1., -1), (-.05, .40, .72, 1)):
            q = lambda a: [(cx+e*x*s, cy+y*s) for x, y in a]
            fill(_band(q(np.stack([-.30+.56*t, 0*t], 1)), s*.125*np.sin(np.clip(t*.92+.05, 0, 1)*math.pi)**.75+.004))
            fill(q([(-.24, 0), (-.41, -.12), (-.35, 0), (-.41, .12)]))
            fill(q([(-.04, -.10), (.02, -.19), (.12, -.09)]))
            fill(q([(-.06, .10), (-.02, .17), (.06, .10)]))
            dot(*q([(.19, -.025)])[0], .017*s, 0)
            for x in (-.14, -.06, .02, .10):
                fill(_band(q([(x, -.09), (x+.028, 0), (x, .09)]), [.004, .008*s, .004]), 0)
    elif name == 'tree':
        for a, l in ((-.34, .30), (-.18, .40), (0, .46), (.17, .42), (.33, .30)):
            fill(_band([(a*.12, .16), (a*.5, -.14), (a*1.15, -.14-l*.8)], [.055, .030, .010]))
            for j in range(9):
                q = .35+.075*j
                x, y = a*(.3+.9*q), .05-(.20+l*.8)*q
                for e in (-1, 1):
                    fill([(x, y), (x+e*.10, y-.055), (x+e*.05, y+.022)])
        for a in (-.40, -.24, -.08, .09, .25, .41):
            fill(_band([(a*.12, .12), (a*.55, .34), (a, .52+.05*math.cos(a*9))], [.045, .022, .007]))
        fill(_band(np.stack([-.44+.88*t, .60+.012*np.sin(t*30)], 1), .010+0*t))
    return np.asarray(im.resize((w, h), Image.LANCZOS), 'f4')/255.


def unit2(v): return v/max(np.hypot(*v), 1e-9)


def panels(look=Hide(), figures=('leviathan', 'heron', 'boat', 'fish', 'tree', None), n=2048, high=1.5, across=3, drawn=None):
    """Panels, `across` to a row (six in two rows, or four in one for a tall wall seen near), each `high` times as tall as it is wide. drawn: how many times taller than wide its figures are drawn, where the wall's panel is
    far taller than they should be: 1. as they are, 1.4 a little drawn up; None fills the panel with them. The hide's veins and seams stand dark against the lamp."""
    N = round(n*max(1., look.tall))                         # made at the wall's own shape, and brought down to the sheet's at the end
    c, h, thick, v = _skin(look, n, (N, n))
    M = np.zeros((N, n), 'f4')
    wob = noise(look.seed+905, 6, 60, 1., shape=(N, n))
    down = len(figures)//across; w, t = n/across, N//down
    for i, f in enumerate(figures):
        x0, x1, y0 = round(i % across*w), round((i % across+1)*w), i//across*t
        if f:
            a = figure(f, x1-x0, round((x1-x0)*high) if drawn is None else round(t/drawn))
            a = np.asarray(Image.fromarray((a*255).astype('u1')).resize((x1-x0, t), Image.BILINEAR), 'f4')/255
            M[y0:y0+t, x0:x1] = a
    yy, xx = np.mgrid[:N, :n]
    M = M[(yy+(4*wob)).astype(int).clip(0, N-1), (xx+4*np.roll(wob, 300, 1)).astype(int).clip(0, n-1)]
    dry = ease(noise(look.seed+907, 20, 260, .7, shape=(N, n)), .9, 2.4)*.45
    M = M*(1-dry)
    seam = rim = np.zeros((N, n), 'f4'); each = np.ones((N, n), 'f4')
    if look.laced: c, h, thick, seam, rim, each = _laced_hides(look, c, h, thick, N, n, figures, across)
    elif look.sewn:                                           # pieces of many hides: thick at their edges, a dark seam with its stitches between them
        from scipy.spatial import cKDTree
        g = np.random.default_rng(look.seed+31); wx, wy = 26*noise(look.seed+911, 3, 30, 1.3, shape=(N, n)), 26*noise(look.seed+912, 3, 30, 1.3, shape=(N, n))
        k = max(1, round(look.sewn)); Q = np.array([((i+.5*(j % 2)+g.uniform(.15, .85))*w/1.5, (j+g.uniform(.2, .8))*t/k) for i in range(-1, 6) for j in range(-1, 2*k+1)])
        d, i = cKDTree(Q).query(np.stack([(xx+wx).ravel(), (yy+wy).ravel()], 1), 2); far = ((d[:, 1]-d[:, 0])/2).reshape(N, n).astype('f4'); i0 = i[:, 0].reshape(N, n)
        seam, rim, each = np.exp(-(far/4.6)**2), np.exp(-far/34.), g.uniform(.34, 1.12, len(Q)).astype('f4')[i0]
        i1 = i[:, 1].reshape(N, n); way = Q[i1]-Q[i0]; way /= np.linalg.norm(way, axis=-1, keepdims=True)+1e-9; way *= np.where(i0 < i1, 1, -1)[..., None]
        run = ((-(yy+wy)*way[..., 0]+(xx+wx)*way[..., 1])/44.)                      # how far along its seam: a stitch every 44 dots, across it, both hides drawn in at each
        near = np.abs(run % 1-.5); thread = ((near < .13) & (far < 27)).astype('f4'); hole = np.exp(-((far-27)/5.)**2)*(near < .18); pull = np.exp(-far/40.)*np.cos(run*math.tau)
        pale = ease(noise(look.seed+913, 2, 14, 1.3, shape=(N, n)), .3, 1.6)*.5; stain = ease(noise(look.seed+914, 3, 22, 1.5, shape=(N, n)), .2, 1.7)
        crease = np.exp(-(noise(look.seed+915, 3, 26, 1.4, shape=(N, n))/.045)**2)*ease(noise(look.seed+916, 2, 9, 1.2, shape=(N, n)), .0, 1.)
        c = mix(c, lin(look.dark), (.60*rim+.40*(1.1-each)+.50*stain+.22*crease+.10*pull*(pull > 0)).clip(0, .85)); c = c*(1+.35*pale)[..., None]
        h = h+.0022*rim-.003*seam+.0045*thread+.0016*pull-.0022*crease; seam = np.maximum(seam*(1-thread), .9*hole)
        rim = np.maximum(rim, .80*thread); thick = thick+.62*stain+.40*crease+.16*pull-.22*pale; c = mix(c, lin((128, 98, 60)), .8*thread)
    c = mix(c, lin(look.paint), M*.93)
    c = mix(c, lin(look.paint), .8*seam)
    through = (1.05-.62*thick-.34*v+.10*noise(look.seed+909, 3, 30, 1.2, shape=(N, n))).clip(.10, 1.2)*(1-.93*M)*(1-.90*seam)*(1-.60*rim)*each
    y = (np.arange(N) % t)/t
    glow = lin(look.lamp)*(through*((.55, .30)[look.sewn > 0]+(.45, .78)[look.sewn > 0]*np.sin(math.pi*(.12+.80*y))**(1., 1.4)[look.sewn > 0])[:, None])[..., None]
    glow = look.power*glow*np.stack([np.ones_like(through), .72+.28*through.clip(0, 1), .45+.55*through.clip(0, 1)], -1)
    if N != n:
        down = lambda a: np.stack([np.asarray(Image.fromarray(a[..., k].astype('f4')).resize((n, n), Image.BOX), 'f4') for k in range(a.shape[-1])], -1)
        c, glow = down(c), down(glow); h, M = (down(a[..., None])[..., 0] for a in (h, M))
    q = develop(c.clip(0, 1), h+.0008*M, np.full((n, n), .2, 'f4'), 2., 'plaster', .8)
    return *q, 2., None, glow.clip(0, 1).astype('f4')


def _laced_hides(look, c, h, thick, N, n, figures, across=3):
    """What `panels` sews when its look is `laced`: look.sewn hides to the height of a panel."""
    from scipy.spatial import cKDTree
    f = lambda k, lo, hi, b=1.3: noise(look.seed+930+k, lo, hi, b, shape=(N, n))
    yy, xx = np.mgrid[:N, :n]; w, t = n/across, N//(len(figures)//across); g = np.random.default_rng(look.seed+33); k = max(1, round(look.sewn)); Q, pale = [], []
    for p in range(len(figures)):
        for j in range(k):
            for i in range(2 if (j+p) % 2 else 1): Q.append(((p % across+((i+.5)/2 if (j+p) % 2 else .5)+g.uniform(-.13, .13))*w, (p//across+(j+.5+g.uniform(-.20, .20))/k)*t)); pale.append(g.uniform(.92, 1.18) if figures[p] and g.random() < .84 else g.uniform(.12, .32) if g.random() < (.74 if look.stitch == 1. else .9) else .9)
    Q, pale = np.array(Q), np.array(pale, 'f4'); panel = (np.minimum(xx//w, across-1).astype(int)+across*np.minimum(yy//t, len(figures)//across-1)).ravel(); wx, wy = 20*f(1, 3, 22), 20*f(2, 3, 22); d = np.empty((N*n, 2), 'f4'); i = np.empty((N*n, 2), int); at = np.stack([(xx+wx).ravel(), (yy+wy).ravel()], 1)
    own = np.array([int(min(x//w, across-1))+across*int(min(y//t, len(figures)//across-1)) for x, y in Q])
    for p in range(len(figures)): o = np.flatnonzero(own == p); s = panel == p; a, b = cKDTree(Q[o]).query(at[s], 2); d[s] = a; i[s] = o[b]
    far = ((d[:, 1]-d[:, 0])/2).reshape(N, n); i0, i1 = (i[:, q].reshape(N, n) for q in (0, 1)); u = n/2048*look.stitch; way = Q[i1]-Q[i0]; way /= np.linalg.norm(way, axis=-1, keepdims=True)+1e-9; side = np.where(i0 < i1, 1., -1.); way *= side[..., None]; run = (-(yy+wy)*way[..., 0]+(xx+wx)*way[..., 1])/(56.*u); s_ = far*side/u          # along the seam and, signed, across it
    slip = np.abs((run-s_/70.) % 1-.5); cord = (1-ease(slip, .15, .21))*(1-ease(far/u, 29, 33)); hole = np.exp(-((far/u-33)/6.)**2)*(1-ease(slip, .16, .30)); lip = np.exp(-((far/u-14)/11.)**2); gap = np.exp(-(far/u/4.5)**2); pull = np.exp(-far/u/46.)*(.5-slip)*2
    each = pale[i0]; skin = 1-each.clip(0, 1); wr = f(3, 20, 150, .9); wr = np.exp(-(wr/.16)**2)*ease(f(4, 2, 10), -.4, 1.); pore = ease(f(5, 150, 700, .3), .8, 2.2); stain = ease(f(6, 3, 24, 1.4), .1, 1.8); grain = f(7, 30, 500, .7)
    c = mix(c, lin(look.dark), (.62*skin+.38*lip+.34*stain+.30*wr+.25*pore+.16*pull).clip(0, .92))*(1+.10*grain+.20*pull)[..., None]; c = mix(c, lin((168, 132, 84)), .94*cord*(1-.35*np.abs(2*slip/.17-.0).clip(0, 1)))
    h = h+.0055*lip-.0060*gap*(1-cord)+.0070*cord*(1-(slip/.2).clip(0, 1)**2)+.0022*pull-.0016*wr-.0008*pore+.0005*grain; thick = thick*.8+.55*stain+.50*wr+.45*pore-.30*pull-.12*grain
    return c, h, thick, np.maximum(gap*(1-cord), .85*hole), np.maximum(.95*lip, .97*cord), each


def laced(N=1024, seed=81, seams=True, stain=0.):
    """Scraped hide sewn on withies with the light behind it: amber, thick at its seams, veined.
    seams=False where the seams are made (`drape.seam`): painted ones beside them read as a blurred double. stain: 1 for old hide, clouded from honey to
    brown, its veins dark, forked, coming and going."""
    lin_ = lambda *c: ((np.array(c, 'f4')/255+.055)/1.055)**2.4
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")/N
    cloud, vein = noise(seed, 1, 14, 1.5, shape=(N, N)), abs(noise(seed+1, 2, 40, 1.5, shape=(N, N)))
    v = np.clip(1-vein*3.4, 0, 1)**1.6
    seam = np.exp(-((((xx*2+.02*np.sin(yy*19)) % 1)-.5)/.030)**2)
    stitch = seam*(np.sin(yy*2*math.pi*22) > .1)
    if not seams: seam, stitch = seam*0, stitch*0
    fine = noise(seed+2, 40, 400, .6, shape=(N, N))
    k = np.clip(.68+.11*cloud-.20*v-.42*seam, .04, 1)
    if stain:
        s_ = (N, N); wide, mid = noise(seed+5, 1, 4, 1.3, shape=s_), noise(seed+6, 3, 18, 1.5, shape=s_); here = np.clip(.5+.55*noise(seed+7, 1, 9, 1.3, shape=s_), 0, 1)
        line = lambda q, lo, hi, w: np.clip(1-abs(noise(seed+q, lo, hi, 1.7, shape=s_))*w, 0, 1); thick, thin, halo = line(1, 2, 40, 9.)**1.2*here, line(8, 5, 90, 8.)**1.4*here**2, line(1, 2, 40, 2.2)**2*here
        k = k*(1-stain)+stain*np.clip(.66+.115*wide+.100*mid-.12*halo-.40*np.maximum(thick, .7*thin)-.42*seam, .03, 1)
    C = mix(lin_(74, 48, 26), lin_(186, 128, 66), k)*(1+.07*fine)[..., None]
    C = mix(C, lin_(52, 38, 26), stitch*.85)
    G = mix(lin_(64, 22, 5)*(1-stain)+lin_(84, 28, 4)*stain, lin_(246, 158, 58)*(1-stain)+lin_(232, 128, 36)*stain, k**1.4)*(.25+.85*k)[..., None]*(1-.8*stitch)[..., None]
    h = (.0016*v+.0040*stitch+.0016*seam+.0002*fine+.0011*cloud).astype("f4")
    return np.clip(C, 0, 1).astype("f4"), h, np.full((N, N), .24, "f4"), 1., None, G.astype("f4")
