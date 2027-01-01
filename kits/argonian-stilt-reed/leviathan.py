"""The leviathan's head: the form that its mesh and its own picture both come from, so a crack, a pit or a stained socket lies where the bone has it.

`forms` is what the mesh can hold (lips, ridges, swollen roots), `paint` adds what it cannot (sutures, cracks, foramina, pores, flaking, stain).
A point is (s, u): s from the neck (0) to the nose (1), u from the crown (0) by the jaw's edge (1) round under it (WRAP). Both sides wear one half's picture.
The picture is on two sheets, 2 mm to a pixel: SrHeadA the brain-case, SrHeadB the muzzle; they share a hand of bone in the middle. SrSkull has the rest: `wide` and `old`, the same bone for
walls, ribs and joints; `raw`, scraped hide for `beasts.pelt`."""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator

import stock
from stock import V, craft
from sheets import beast, field
from sheets.field import ease, mix

WRAP = 1.17
LONG, ROUND = 8.4, 4.4          # metres that the head's picture covers along s, and across u
HALF = .53          # how much of the head each of its two sheets shows
ROWS = dict(wide=(.002, .558), old=(.562, .798), raw=(.802, .998))
# an opening: s, u, half its length behind and before its middle, half its height, how much it narrows forward, how thick its lip
HOLES = ((.335, .585, .052, .056, .175, .0, 1.5), (.492, .700, .072, .134, .152, .50, 1.25), (.668, .660, .018, .024, .055, .0, .55), (.205, .725, .046, .044, .135, .0, .9), (.850, .490, .064, .078, .150, .50, 1.25))
#   where each tooth stands and how long it is: none like the next, two gone
TEETH = ((.468, .34), (.500, .50), (.538, .30), (.572, .62), (.613, .40), (.645, .54), (.690, .72), (.726, .36), (.768, .56), (.800, .28), (.840, .80), (.880, .46), (.915, .66), (.950, .40))
GONE = (4, 9)
_W = PchipInterpolator([0, .10, .30, .45, .62, .78, .86, .93, 1.], [.34, .46, .50, .44, .30, .205, .175, .195, .17])
_H = PchipInterpolator([0, .10, .30, .45, .62, .78, .88, .95, 1.], [.62, .92, 1., .86, .60, .46, .40, .37, .30])


def ring(s, u, o):
    """1 on an opening's edge, less within it, more outside."""
    x = (s-o[0])/np.where(s < o[0], o[2], o[3])
    return np.hypot(x, (u-o[1])/(o[4]*(1-o[5]*np.clip(x, 0, 1.15))))


def bell(x, w):
    return np.exp(-(x/w)**2)


def roots(s, wide=.0165):
    return np.max([(.55+.6*L)*bell(s-q, wide*(.75+.5*L)) for q, L in TEETH], axis=0)


def forms(s, u):
    """How far the bone stands out of the plain head, in metres."""
    s, u = np.broadcast_arrays(np.asarray(s, float), np.asarray(u, float))
    d = np.zeros(s.shape)
    for o in HOLES:
        r = ring(s, u, o)
        d += o[6]*(.115*bell(r-1.34, .27)-.10*bell(r-1., .15))
    line = np.interp(s, [.40, .55, .75, .97], [.50, .44, .34, .16])          # the ridge from the brow to the nose, the hollow of the cheek under it
    on = np.interp(s, [.38, .46, .62, .80, 1.], [0, .22, .20, .14, .03])
    d += on*bell(u-line, .040)-.75*on*bell(u-line-.105, .055)
    d += .11*bell(u-.885, .05)*np.interp(s, [.26, .36, .55, .62], [0, 1, 1, 0])                    # the cheek bone's lower bar
    d -= .10*bell(u-.80, .055)*np.interp(s, [.56, .66, .80, .90], [0, 1, .8, 0])                   # hollow over the roots
    d += .10*bell(u-.36, .06)*bell(s-.30, .075)+.07*bell(u-.42, .05)*bell(s-.12, .06)               # where muscle pulled on the brain-case
    d -= .07*bell(u-.52, .10)*bell(s-.115, .035)
    d -= .075*bell(u-.17, .055)*np.interp(s, [.10, .20, .38, .46], [0, 1, 1, 0])
    jaw = np.interp(u, [.80, .93, 1.02, WRAP], [0, 1., 1.1, .7])
    d += jaw*np.interp(s, [.38, .50, .97, .99], [0, 1, 1, 0])*(.105*roots(s)-.030)
    d += (.085*bell(u-.965, .045)-.06*bell(u-.875, .035))*np.interp(s, [.05, .14, .38, .50], [0, 1, 1, 0])          # the cheek bone's rolled edge, the groove over it
    d += (.020*np.sin(61*s+4*np.sin(9*u))*np.sin(23*u+9*s)+.016*np.sin(97*s-5*u)*np.sin(41*u))*np.interp(u, [.55, .75, 1.0, 1.1], [0, 1, 1, .3])*np.interp(s, [.45, .6, .97], [0, 1, 1])          # knuckled over the roots
    d += .030*np.sin(9*s+5*u)*np.sin(7*u-4*s)+.012*np.sin(37*s+3*u)*np.sin(19*u+6*s)
    return d


def place(s, t, d=0., l=LONG, w=5.2, h=3.5):
    """The point at s along the head and t across it (its sign the side, its size u), d out of the plain head."""
    u, side = abs(t), 1. if t >= 0 else -1.
    q = min(s, .93)
    W, H = float(_W(s))*w, float(_H(s))*h
    crest = .11*h*math.exp(-(u/.11)**2)*np.interp(s, [0, .35, .66], [1., .45, 0])
    brow = .16*h*math.exp(-((u-.47)/.12)**2-((s-.375)/.08)**2)
    x = l*(q-.42)
    e = 1.
    if s > .93:          # the nose rounds over
        a = (s-.93)/.07*math.pi/2
        x, e = l*(.93-.42)+.62*math.sin(a)*(1-.35*math.cos(min(u, 1.)*math.pi/2)*math.sin(a)), max(math.cos(a), .0)**.55
    b = min(u, 1.)*math.pi/2
    y, z = W*math.sin(b)**.82, H*max(math.cos(b), 0.)**.80
    out = np.array([0., math.sin(b), math.cos(b)])
    if u > 1:            # and the jaw's edge turns under
        r, a = .105, (u-1)/(WRAP-1)*math.pi
        y, z = W-r*(1-math.cos(a)), -r*math.sin(a)
        out = np.array([0., math.cos(a), -math.sin(a)])
    y, z = y+brow*.55+d*out[1], z+crest+brow*.5+d*out[2]
    c = .30*H
    return V(x+(.35*d if s > .93 else 0), side*max(y, 0. if u < .01 else .004)*e, c+(z-c)*e)


def whole(h=2048):
    """The head's picture, twice as wide as it is high: (colour, height in metres, shine), developed."""
    n = 2*h
    px = n/LONG
    c, z, sh = beast.old_bone((h, n), px, seed=5, grain=.35, wrap=False, cracks=22)
    s = np.broadcast_to((np.arange(n)+.5)/n, (h, n))
    u = np.broadcast_to(((np.arange(h)+.5)/h*WRAP)[:, None], (h, n))
    at = lambda s_, u_: (s_*n, u_/WRAP*h)
    g = np.random.default_rng(12)
    # sutures: where the plates of the head meet; then where it has split since
    line, wide = [], []
    for (s0, u0), (s1, u1), w in (((.02, .30), (.27, .40), 3.2), ((.27, .40), (.30, .02), 3.), ((.40, .40), (.44, .02), 3.), ((.44, .30), (.80, .20), 2.6), ((.60, .74), (.585, .98), 3.), ((.70, .56), (.80, .98), 2.8), ((.24, .92), (.44, .93), 3.4), ((.80, .20), (.80, .98), 2.4), ((.13, .60), (.02, .86), 3.), ((.40, .74), (.42, .97), 2.6)):
        a, b = np.array(at(s0, u0)), np.array(at(s1, u1))
        line.append((*a, math.atan2(*(b-a)[::-1]), np.linalg.norm(b-a), w))
    split = [(*at(q, r), a, L*px, w) for q, r, a, L, w in ((.41, .36, 2.6, 1.1, 5.), (.46, .52, -.5, 1.5, 4.6), (.60, .50, .9, .9, 4.), (.63, .95, -1.5, 1.0, 5.), (.30, .10, 1.2, 1.2, 4.4), (.74, .10, .25, 1.6, 4.6), (.10, .20, .4, 1.0, 4.2), (.55, .20, .1, 1.3, 4.), (.93, .75, 2.6, .9, 4.), (.26, .88, .2, .8, 4.6), (.70, .93, -1.9, .6, 4.2), (.84, .62, 2.9, .8, 3.6))]
    line, split = ([(*q[:-1], q[-1]*1.7) for q in Q] for Q in (line, split))
    fs, l1 = beast.fissures((h, n), line, 3, px=px)
    fc, l2 = beast.fissures((h, n), split, 8, px=px)
    z -= .020*fc+.011*fs-.004*(l1+l2)
    dark = .85*fc+.60*fs+.22*(l1+l2)
    # foramina: a row over the roots, more about the nose, a few by the eye
    pits = [(q+g.normal(0, .010), g.normal(.845, .028), g.uniform(.009, .026)) for q in np.linspace(.46, .97, 34)]+[(g.uniform(.76, .97), g.uniform(.30, .92), g.uniform(.007, .019)) for _ in range(60)]+[(g.uniform(.40, .62), g.uniform(.84, .97), g.uniform(.006, .015)) for _ in range(26)]+[(g.uniform(.03, .45), g.uniform(.08, .95), g.uniform(.006, .015)) for _ in range(40)]
    pits += [(g.normal(.775, .034), g.normal(.70, .070), .005+.030*g.random()**3) for _ in range(70)]          # the bone before the nostril is all holes, as coral is
    pits += [(q+g.normal(0, .007), g.uniform(.86, 1.0), g.uniform(.012, .034)) for q, _ in TEETH for _ in range(4)]          # and eaten out over each root
    pits += [(g.uniform(.02, .985), g.uniform(.03, 1.10), g.uniform(.0035, .0085)) for _ in range(330)]+[(g.normal(q, .022), g.normal(r, .03), g.uniform(.005, .014)) for q, r in ((.42, .90), (.60, .80), (.74, .72), (.93, .60), (.95, .85), (.30, .80), (.14, .50), (.66, .92), (.82, .88)) for _ in range(16)]          # and it is worm-eaten all over, here and there in crowds
    for q, r, a in pits:
        x, y = at(q, r)
        k = int(a*px*3.2)+3
        y0, y1, x0, x1 = max(0, int(y)-k), min(h, int(y)+k), max(0, int(x)-k), min(n, int(x)+k)
        if y1 <= y0 or x1 <= x0:
            continue
        Y, X = np.mgrid[y0:y1, x0:x1]
        e = np.hypot((X-x)/1.25, (Y-y)*(ROUND/WRAP*WRAP/h*px))/(a*px)
        b = np.exp(-(e/.85)**4)
        z[y0:y1, x0:x1] -= 1.1*a*b-.25*a*np.exp(-((e-1.35)/.35)**2)
        dark[y0:y1, x0:x1] = np.maximum(dark[y0:y1, x0:x1], (.92 if a > .0075 else .66)*b)
    # the bone runs up from each root in ribs, and radiates from the openings
    N = lambda i_, lo, hi, b, st: field.noise(700+i_, lo, hi, b, stretch=st, shape=(n, n))[:h]
    up = N(1, 30, 420, .8, 9.)
    face = np.interp(u, [.66, .80, 1.0], [0, 1, .5])*np.interp(s, [.38, .56, .97], [0, 1, 1])
    z += .0009*up*face
    dark += .04*ease(-up, .3, 1.6)*face
    broad = N(2, 3, 26, 1.1, 1.)
    rt = roots(s)
    gum = np.interp(u, [.90, .985, 1.04, WRAP], [0, .55, 1., 1.])*np.interp(s, [.37, .54], [.35, 1])
    socket = np.max([np.exp(-(np.hypot((s-q)*LONG, (u-1.075)*1.9)/(.095+.085*L))**4) for q, L in TEETH], axis=0)          # where a tooth goes in: a black ring with a raised rim
    rim = np.max([bell(np.hypot((s-q)*LONG, (u-1.075)*1.9)/(.095+.085*L)-1.35, .22) for q, L in TEETH], axis=0)
    z += .012*rim-.03*socket
    dark += .55*gum*(1-.45*rt)*(.8+.35*broad)+.8*socket
    gap_ = (1-np.clip(rt, 0, 1))*bell(u-.945, .080)*np.interp(s, [.44, .50], [0, 1])*ease(N(7, 12, 260, .8, 7.), -.9, .6)          # black runs down between the roots
    dark += .86*gap_
    c = mix(c, c*np.array([.56, .42, .30], 'f4'), np.clip(.95*gum+.75*rim+.35*np.interp(u, [.62, .95], [0, 1])*ease(broad, -.2, 1.3), 0, 1))
    runs = N(3, 8, 200, .9, 8.)          # rain has run down it
    run = ease(runs, .4, 1.8)*np.interp(u, [.1, .4, .9], [.3, 1, .6])
    c = mix(c, c*np.array([.58, .52, .42], 'f4'), .34*run)
    for o in HOLES:
        r = ring(s, u, o)
        dark = np.maximum(dark, .92*ease(r, 1.07, .92))
        dark += .30*bell(r-1.06, .14)+.18*bell(r-1.9, .35)*ease(broad, -.4, 1.)
        rad = np.sin(np.arctan2((u-o[1])/o[4], (s-o[0])/o[3])*46+3*broad)
        z += .0012*rad*bell(r-1.55, .35)
    crust = ease(N(5, 24, 260, .7, 1.)+.5*broad, .1, 1.5)*np.interp(u, [.80, .93, 1.05], [0, 1., 1.])*np.interp(s, [.02, .30], [.4, 1.])          # what the bog left along its edge
    z += .0060*crust
    c = mix(c, np.array([.12, .085, .045], 'f4')*(1+.35*up)[..., None], .62*crust)
    leaf = N(6, 60, 900, .4, 1.)
    moss = ease(broad+.8*N(4, 14, 320, .9, 1.), .55, 1.7)*np.clip(.25+.8*np.interp(u, [0, .25, .7, 1.], [.9, .35, .25, .9]), 0, 1)
    c = mix(c, np.array([.085, .105, .038], 'f4')*(1+.45*leaf)[..., None], .80*moss)
    z += .0035*moss*leaf
    f = forms(s, u)
    high = field.blur(np.tile(f, (2, 1)).astype('f4'), 68)[:h]
    c = c*(1+np.clip((f-high)*6.5, -.46, .34))[..., None]          # hollows keep their dirt, ridges bleach
    grain, pore = N(8, 60, 1500, .45, 1.), N(9, 500, 2000, .1, 1.)
    pore = ease(pore, 1.1, 2.)*(.35+.65*ease(broad, -.6, .8))
    c = c*((1+.17*grain*(1-.5*moss))*(1-.5*pore))[..., None]          # seen close it is all threads and pores
    z += .0009*grain-.0022*pore
    c = c*np.clip(1-dark, .05, 1.2)[..., None]
    return field.develop(c.clip(0, 1).astype('f4'), (np.nan_to_num(z)*1.9).astype('f4'), (sh*(1-.5*np.clip(dark, 0, 1))).clip(0, 1).astype('f4'), LONG, 'plaster', .7)


def half(front):
    c, z, s = whole()[:3]
    n = c.shape[0]
    k = (np.arange(n)+.5)/n*HALF+(1-HALF if front else 0)
    x = k*c.shape[1]-.5
    a = np.clip(np.floor(x).astype(int), 0, c.shape[1]-2)
    t = (x-a).clip(0, 1)
    pick = lambda q: q[:, a]*(1-(t[:, None] if q.ndim == 3 else t))+q[:, a+1]*(t[:, None] if q.ndim == 3 else t) if q.dtype != np.uint8 else q[:, np.rint(x).astype(int).clip(0, c.shape[1]-1)]
    return pick(c), pick(z), pick(s)


def calm_bone(shape, px, seed=3, base=(176, 158, 124)):
    """Great bone seen as a surface and not as a grain: close and smooth, blotched brown where it was wet, bleached where it was rubbed, eaten into clusters of pits, split by a few long cracks.
    It looks the same whichever way it is laid, so it may be drawn a little either way. (colour, height, shine)"""
    h, w = shape
    k, s = w/px, seed*173
    N = lambda i, lo, hi, b=1.: field.noise(s+i, lo*k, hi*k, b, shape=(w, w))[:h]
    broad, mid, fine, dust = N(1, .5, 4, 1.2), N(2, 3, 26, 1.1), N(3, 25, 220, .8), N(4, 180, 500, .3)
    g = np.random.default_rng(s)
    crack, lip = beast.fissures(shape, [(g.uniform(0, w), g.uniform(0, h), g.uniform(0, 6.3), g.uniform(.15, .7)*px, g.uniform(.0015, .0042)*px+.5) for _ in range(30)], s+9, True, px)
    eaten = ease(N(5, 1.2, 9, 1.1), .35, 1.3)          # where it is pitted, and nowhere else
    pit = ease(N(6, 26, 90, .3), 1.05, 2.0)*eaten
    pore = ease(N(7, 90, 260, .2), 1.3, 2.2)*(.25+.75*eaten)
    z = .006*broad+.0032*mid+.0007*fine-.007*pit-.0025*pore-.010*crack+.0016*lip
    b = (np.array(base, 'f4')/255)**2.2
    c = b*(1+.13*broad+.07*mid+.07*fine+.05*dust)[..., None]
    c = mix(c, b*np.array([.50, .37, .24], 'f4'), .46*ease(-broad*.9-mid*.7+.35*fine, .25, 2.0))
    c = mix(c, b*np.array([1.30, 1.32, 1.34], 'f4'), .30*ease(mid+.5*broad+.3*fine, .7, 2.2))
    c = c*(1-.78*crack-.66*pit-.42*pore-.14*lip)[..., None]
    return c, z, .17+.16*ease(mid-.4*fine, 0, 1.8)


def paint(n=2048):
    C, H, S = np.zeros((n, n, 3), 'f4'), np.zeros((n, n), 'f4'), np.zeros((n, n), 'f4')
    cut = {k: (round(a*n), round(b*n)) for k, (a, b) in ROWS.items()}
    i, j = cut["wide"]
    C[i:j], H[i:j], S[i:j] = calm_bone((j-i, n), n/4.)
    i, j = cut["old"]
    C[i:j], H[i:j], S[i:j] = beast.old_bone((j-i, n), n/4., seed=9, cracks=30, grain=.35)
    i, j = cut["raw"]
    C[i:j], H[i:j], S[i:j] = beast.rawhide((j-i, n), n/4., seed=6)
    H = np.nan_to_num(H)
    return field.develop(C.clip(0, 1).astype('f4'), H.astype('f4'), S.clip(0, 1).astype('f4'), 4., 'plaster', .55)


for k_, f_ in (("SrHeadA", False), ("SrHeadB", True)):
    stock.PAINT[k_] = (lambda f_=f_: half(f_), LONG*HALF)
    stock.SIZE[k_] = 2048
    stock.LOOKS[k_] = dict(gloss=40, spec=.35, solid="wood")
    stock.mesh.TILE[k_] = LONG*HALF
stock.PAINT["SrSkull"] = (paint, 4.)
stock.SIZE["SrSkull"] = 2048
stock.LOOKS["SrSkull"] = dict(gloss=40, spec=.35, solid="wood")
stock.mesh.TILE["SrSkull"] = 4.
#   `old` cut lower for thinner pieces, so that the picture keeps its size round them
OLD = craft.Stock("SrSkull", {**ROWS, "smooth": (.012, .252), "third": (.562, .662), "fifth": (.667, .727), "tenth": (.732, .762)}, 4., "bone")


def sheet(s, u, front):
    """Where a point of the head lies on its picture: the sheet, and (u, v) on it."""
    s, u = np.asarray(s, float), np.asarray(u, float)
    return ("SrHeadB" if front else "SrHeadA"), np.stack([(s-(1-HALF if front else 0))/HALF, 1-(.004+.992*u/WRAP)], -1)


def row(r):
    """The strip of `old` that goes once round a bone of this radius, out and back."""
    half = math.pi*r
    return "old" if half > .8 else "third" if half > .30 else "fifth" if half > .14 else "tenth"


def lit():
    """Scraped hide sewn of many pieces, with a lamp behind it: what the band closed the sockets with."""
    from sheets import hide
    return hide.panels(hide.Hide(base=(176, 128, 84), dark=(84, 46, 28), veins=.7, smoke=.45, lamp=(255, 142, 52), seed=23, sewn=3), (None,)*6, 1024)


stock.PAINT["SrLit"] = (lit, 2.)
stock.LOOKS["SrLit"] = dict(gloss=20, spec=.15, glow=.85)
stock.mesh.TILE["SrLit"] = 2.
