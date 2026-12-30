"""python kits/red-clay-mound/paint.py OUT [sheet ...]     Every sheet of the kit; one already there is left. About a minute."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import stock
from stock import BANDS, ROWS
from sheets import cloth, fibre, field, glass, goods, leaf, masonry, metal, plaster, wood
P = plaster.Plaster
# beneath='mud': the wall is earth all through. ribs: the strokes of the hand that smoothed it.
CLAYS = {
    'RcRed': P(base=(132, 82, 62), under=(112, 67, 51), washes=(((150, 101, 79), .30), ((110, 66, 51), .30)), beneath='mud', beneathcolour=(112, 54, 38), joint=(78, 40, 30), grain='clay_plaster', relief=.0024, trowel=.55, ribs=.0022, wave=.008, drift=.07, flaked=.014, fallen=.0, thick=.010, mends=.07, cracks=.55, seed=71),
    'RcOchre': P(base=(172, 140, 100), under=(150, 112, 76), washes=(((190, 160, 120), .24), ((166, 126, 84), .20)), beneath='mud', beneathcolour=(132, 96, 62), joint=(92, 66, 44), grain='clay_plaster', relief=.0022, trowel=.45, ribs=.0012, wave=.006, drift=.06, flaked=.014, fallen=.0, thick=.010, mends=.07, cracks=.5, seed=72),
    'RcSlip': P(base=(212, 196, 168), under=(172, 116, 84), washes=(((222, 210, 188), .24), ((190, 164, 132), .18)), beneath='mud', beneathcolour=(166, 130, 100), joint=(120, 88, 66), grain='white_plaster_rough_01', relief=.0016, trowel=.3, brush=.4, wave=.006, drift=.05, flaked=.02, fallen=.002, thick=.006, mends=.05, cracks=.45, seed=73),
    'RcTrodden': P(base=(116, 80, 60), under=(92, 60, 46), washes=(((138, 100, 76), .25), ((94, 62, 48), .25)), beneath='mud', beneathcolour=(92, 56, 42), joint=(64, 40, 32), grain='clay_plaster', relief=.0030, trowel=.1, wave=.010, drift=.08, flaked=.018, fallen=.0, mends=.10, cracks=.8, seed=74),
}


def mud(n=2048):
    """Wet brown mud drawn over by fingers: rows of four strokes, each row at its own slant, worn nearly smooth in places."""
    c, h, s, m = plaster.plaster(P(base=(110, 78, 50), under=(82, 58, 38), washes=(((130, 96, 64), .22), ((88, 62, 42), .22)), beneath='mud', beneathcolour=(70, 52, 38), joint=(50, 38, 30), grain='clay_plaster', relief=.0022, trowel=.15, wave=.010, drift=.14, flaked=.03, fallen=0., cracks=.35, shine=.22, seed=75), n)
    g = np.random.default_rng(75); I = Image.new('L', (n, n), 0); d = ImageDraw.Draw(I); px = n/4.
    for y in np.arange(.12, 4, .30):
        for x in np.arange(g.uniform(0, .3), 4.2, .36):
            a, L, y1 = g.uniform(-.5, .5)+(.9 if g.random() < .15 else 0), g.uniform(.34, .62), y+g.uniform(-.07, .07)
            for f in range(4):
                q = [((x+f*.032*np.cos(a)+t*L*np.sin(a)+.02*np.sin(t*3+f))*px, (y1+f*.012+t*L*np.cos(a)*(1-.06*abs(f-1.5)))*px) for t in np.linspace(0, 1, 9)]
                for ox in (-n, 0, n):
                    for oy in (-n, 0, n): d.line([(u+ox, v+oy) for u, v in q], fill=int(g.uniform(150, 255)), width=max(2, int(.017*px)), joint='curve')
    k = np.asarray(I.filter(ImageFilter.GaussianBlur(.004*px)), 'f4')/255; k *= field.ease(field.noise(76, 2, 9, shape=(n, n)), -.9, .7); rim = np.clip(field.blur(k, 9)-k, 0, 1)
    return c*(1-.42*k+.45*rim)[..., None], h-.009*k+.006*rim, np.clip(s+.10*k, 0, 1), m


def coats(n=1024):
    """A broken edge: coat upon coat, seen as the rings of a cut tree, with straw and shards in them."""
    g = np.random.default_rng(81); y = np.mgrid[0:n, 0:n][0]/n; w = field.noise(82, 2, 14, shape=(n, n)); t = (y+.012*w) % 1; edge = np.sort(g.uniform(0, 1, 26)); i = np.searchsorted(edge, t) % 26; d = np.min([np.abs(t-e) for e in edge], 0)
    pal = np.array([(150, 82, 54), (122, 62, 42), (168, 104, 70), (104, 58, 42), (186, 140, 98), (136, 72, 48)], 'f4')[g.integers(0, 6, 26)]; c = plaster.lin(pal)[i]; f = field.noise(83, 60, 400, .5, shape=(n, n)); mid = field.noise(84, 10, 60, shape=(n, n)); c = c*(1+.14*f+.10*mid)[..., None]; line = np.exp(-(d/.0035)**2)
    h = .010*(np.array(g.uniform(-1, 1, 26))[i])+.004*mid+.0015*f-.010*line; c, h, s = field.develop((c*(1-.5*line[..., None])).clip(0, 1).astype('f4'), h.astype('f4'), np.full((n, n), .08, 'f4'), 2., 'plaster', 1.); return c, h, s, 2.


def band(n=2048):
    """Eight friezes in white, ochre and soot, each half a metre high, painted with a chewed reed over the red wall, and worn off it again."""
    c, h, s, m = plaster.plaster(CLAYS['RcRed'], n); H = n//8; px = n/4.; g = np.random.default_rng(91); M = {k: Image.new('L', (n, n), 0) for k in ('white', 'ochre', 'black')}; D = {k: ImageDraw.Draw(v) for k, v in M.items()}
    def line(k, pts, w): D[k].line([(x*px, y*px) for x, y in pts], fill=255, width=max(2, int(w*px)), joint='curve')
    def poly(k, pts): D[k].polygon([((x+g.normal()*.004)*px, (y+g.normal()*.004)*px) for x, y in pts], fill=255)
    def dot(k, x, y, r, r2=None): D[k].ellipse([(x-r)*px, (y-(r2 or r))*px, (x+r)*px, (y+(r2 or r))*px], fill=255)
    X = np.linspace(-.1, 4.1, 260)
    def rail(y0, k='white', w=.022): [line(k, [(x, y0+v+.004*np.sin(x*math_tau*2+v*30)) for x in X], w) for v in (.035, .465)]
    math_tau = 2*np.pi
    for i, name in enumerate(ROWS):
        y = i*.5
        if name == 'steps':
            rail(y)
            for x in np.arange(0, 4, .5): poly('white', [(x+a, y+b) for a, b in ((.02, .42), (.02, .32), (.10, .32), (.10, .22), (.18, .22), (.18, .10), (.27, .10), (.27, .22), (.35, .22), (.35, .32), (.43, .32), (.43, .42))]); poly('black', [(x+a, y+b) for a, b in ((.13, .42), (.13, .33), (.19, .33), (.19, .25), (.26, .25), (.26, .33), (.32, .33), (.32, .42))])
        if name == 'water': [line(k, [(x, y+v+.030*np.sin(x*math_tau*2+p)) for x in X], w) for v, k, w, p in ((.09, 'ochre', .030, 0), (.18, 'white', .040, .8), (.28, 'white', .026, 1.6), (.37, 'ochre', .034, 2.4), (.44, 'black', .016, 3.))]
        if name == 'teeth':
            rail(y, 'black', .018)
            for x in np.arange(0, 4, .25): poly('white', [(x+.01, y+.08), (x+.24, y+.08), (x+.125, y+.26)]); poly('ochre', [(x-.115, y+.43), (x+.115, y+.43), (x, y+.24)])
        if name == 'hands':
            for x in np.arange(.13, 4, .285):          # an Argonian's: four long fingers, clawed
                q, k = y+.31+g.uniform(-.03, .03), 'white' if g.random() < .7 else 'ochre'; dot(k, x, q, .050, .058); a0 = g.uniform(-.15, .15)
                for a, L in ((-.62, .135), (-.20, .165), (.20, .165), (.95, .12)): e = (x+L*np.sin(a+a0), q-L*np.cos(a+a0)); line(k, [(x, q), e], .024); dot(k, *e, .011)
        if name == 'eels':
            rail(y, 'ochre', .014)
            for x in np.arange(0, 4, .8): L = np.linspace(0, .72, 40); [line('white', [(x+a, y+.25+.10*np.sin(a*math_tau*2.1)) for a in L[j:j+4]], .046*(1-.8*j/40)) for j in range(37)]; dot('white', x+.01, y+.25, .040, .032); dot('black', x+.005, y+.24, .010)
        if name == 'eggs':
            for x in np.arange(.13, 4, .25): dot('ochre' if int(x*4) % 2 else 'white', x, y+.25, .085, .12); dot('black', x, y+.25, .056, .088); dot('white', x, y+.25, .026, .045)
            rail(y, 'black', .014)
        if name == 'roots':
            line('ochre', [(x, y+.08+.014*np.sin(x*math_tau)) for x in X], .046)
            for x in np.arange(.05, 4, .2):
                q = [(x, y+.09)]
                for _ in range(6): q.append((q[-1][0]+g.uniform(-.045, .045), q[-1][1]+g.uniform(.03, .065)))
                line('white' if g.random() < .6 else 'ochre', q, .017); line('white', [q[3], (q[3][0]+g.choice((-.07, .07)), q[3][1]+.09)], .010)
        if name == 'stripes': [line(k, [(x, y+v+.006*np.sin(x*math_tau+v*20)) for x in X], w) for v, k, w in ((.10, 'white', .11), (.215, 'black', .035), (.29, 'ochre', .07), (.40, 'white', .10))]
    wear = field.noise(92, 3, 30, shape=(n, n))+.6*field.noise(93, 60, 500, .5, shape=(n, n))+.8*(h-field.blur(h, 12))/max(h.std(), 1e-6); keep = 1-field.ease(wear, .7, 1.7)*.9; out = c.copy()
    for k, col in (('white', (214, 198, 168)), ('ochre', (206, 146, 66)), ('black', (42, 32, 30))):
        a = np.asarray(M[k].filter(ImageFilter.GaussianBlur(.0022*px)), 'f4')/255*keep*(.90 if k != 'black' else .85); streak = 1+.10*field.noise(94, 30, 500, .5, stretch=7., shape=(n, n)); out = out*(1-a[..., None])+(plaster.lin(col)*(streak*(c.mean(-1)/c.mean())**.45)[..., None])*a[..., None]; h = h+.0009*a
    return out.clip(0, 1), h, s, m


def glazed(n=1024):
    """Glaze that ran down the wall and pooled: pale, so that a place's own colour goes over it."""
    g = lambda k, a, b, **q: field.noise(k, a, b, shape=(n, n), **q); run, big, fine = g(101, 4, 40, stretch=4.), g(102, 2, 10), g(103, 80, 480); craze = np.abs(g(104, 14, 60)); craze = np.exp(-(craze/.05)**2)*.5
    c = plaster.lin((176, 158, 132))*(1+.12*run+.12*big+.03*fine-.30*craze)[..., None]; bare = field.ease(.9*big+.5*run+.10*fine, 1.7, 2.3); c = c*(1-bare[..., None])+plaster.lin((150, 78, 50))*bare[..., None]; h = .004*run+.006*big+.0004*fine-.0006*craze-.003*bare; return *field.develop(c.clip(0, 1).astype('f4'), h.astype('f4'), (.62*(1-.85*bare)).astype('f4'), 3., 'plaster', .7), 3.


def coil(n=2048):
    """Clay laid in fat coils and thumbed together, fired again and again: rings a hand high, orange over purple and grey, where nobody smoothed it."""
    c, h, s, m = plaster.plaster(P(base=(134, 82, 60), under=(104, 62, 54), washes=(((158, 102, 72), .30), ((100, 66, 64), .30)), beneath='mud', beneathcolour=(96, 50, 40), joint=(62, 38, 32), grain='clay_plaster', relief=.0024, trowel=.2, wave=.006, drift=.10, flaked=.02, fallen=0., mends=.03, cracks=.8, seed=78), n)
    y = np.mgrid[0:n, 0:n][0]/n*4; w = .05*field.noise(79, 1, 6, shape=(n, n)); t = ((y+w)/.2) % 1; ring = np.sin(np.pi*t)**.6; thumb = field.noise(80, 24, 60, shape=(n, n))*(1-ring); gap = np.exp(-(np.minimum(t, 1-t)/.06)**2); hold = field.ease(field.noise(81, 2, 7, shape=(n, n)), -1.3, .3)
    return c*(1-(.34*gap+.06*thumb)*hold)[..., None], h+(.016*ring+.004*thumb)*hold, s, m


def carved(n=2048):
    """Dunmer stone with a band of running curls cut in it, a course high, twice in the sheet's height; plain ashlar between."""
    c, h, s, m, *_ = MAKE['RcDunmer'](); I = Image.new('L', (n, n), 0); d = ImageDraw.Draw(I); px = n/4
    for y0 in (.0, 2.):
        d.rectangle([0, y0*px, n, (y0+.62)*px], fill=70)
        for v in (.05, .57): d.line([(0, (y0+v)*px), (n, (y0+v)*px)], fill=255, width=int(.045*px))
        for x in np.arange(0, 4, .5):
            for sg in (1, -1):
                q = [(x+.25*(sg < 0)+.25+sg*.145*np.cos(a)*np.exp(-.16*a)*1.0-sg*.02, y0+.31+sg*.03-sg*.19*np.sin(a)*np.exp(-.16*a)) for a in np.linspace(-.6, 9.5, 44)]; [d.line([((u+o)*px, v*px) for u, v in q], fill=255, width=int(.034*px), joint='curve') for o in (-4, 0, 4)]
    k = np.asarray(I.filter(ImageFilter.GaussianBlur(.006*px)), 'f4')/255; on = np.zeros((n, n), 'f4'); y = np.mgrid[0:n, 0:n][0]/px; on[(y % 2) < .62] = 1.; wear = .55+.45*field.ease(field.noise(85, 4, 40, shape=(n, n)), -1., .8); g = k*on*wear
    flat = c.mean((0, 1)); c = c*(1-on[..., None])+(flat*(.80+.10*field.noise(86, 30, 400, .5, shape=(n, n)))[..., None])*on[..., None]*(.62+.62*g[..., None]); return c.clip(0, 1), h*(1-on)+.022*g*on, s, m


def marks(n=1024):
    """Sixteen stains and prints on nothing: hands, splashes, runs, moss, soot, a fresh patch, a dried crust, a wet slick. Cut out by its alpha."""
    g = np.random.default_rng(97); N = 2048; q = N//4; A = Image.new('L', (N, N), 0); D = ImageDraw.Draw(A); C = np.zeros((N, N, 3), 'f4'); f = lambda k, a, b, e=1.: field.noise(k, a, b, e, shape=(N, N)); rag = f(98, 8, 60)+.6*f(99, 60, 400, .5); alpha = np.zeros((N, N), 'f4')
    col = {'red': (118, 48, 38), 'blue': (62, 74, 92), 'yellow': (172, 130, 60), 'white': (206, 192, 164), 'dark': (54, 42, 36), 'moss': (62, 66, 36), 'moss-2': (78, 78, 46), 'soot': (30, 25, 23), 'patch': (172, 112, 86), 'dry': (150, 112, 82), 'slick': (112, 46, 32)}
    def hand(cx, cy, s, a0):
        D.ellipse([cx-s*.42, cy-s*.40, cx+s*.42, cy+s*.48], fill=255)
        for a, L in ((-.62, 1.15), (-.20, 1.42), (.20, 1.40), (.95, 1.02)): e = cx+s*L*np.sin(a+a0), cy-s*L*np.cos(a+a0); D.line([(cx+s*.2*np.sin(a+a0), cy-s*.2*np.cos(a+a0)), e], fill=255, width=int(s*.24)); r = s*.12; D.ellipse([e[0]-r, e[1]-r, e[0]+r, e[1]+r], fill=255)
    for i, k in enumerate(stock.CELLS):
        x0, y0 = (i % 4)*q, (i//4)*q; kind, _, c = k.partition('-'); C[y0:y0+q, x0:x0+q] = plaster.lin(col.get(k, col.get(c, col.get(kind))))
        if kind == 'hands': [hand(x0+q*u+g.normal()*9, y0+q*v+g.normal()*9, 48*g.uniform(.85, 1.1), g.uniform(-.3, .3)) for u, v in ((.2, .32), (.55, .26), (.84, .36), (.3, .76), (.7, .78))]
        if kind == 'splash':
            for _ in range(46): r = abs(g.normal())*q*.17; a = g.uniform(0, 6.3); s = q*.085*np.exp(-r/(q*.16))*g.uniform(.4, 1.4)+3; cx, cy = x0+q*.5+r*np.cos(a), y0+q*.36+r*.8*np.sin(a); D.ellipse([cx-s, cy-s, cx+s, cy+s], fill=255)
            for _ in range(9): cx = x0+q*.5+g.normal()*q*.12; L = g.uniform(.15, .55)*q; D.line([(cx, y0+q*.36), (cx+g.normal()*3, min(y0+q*.36+L, y0+q-14))], fill=255, width=int(g.uniform(4, 13)))
        if kind == 'run':
            for _ in range(15): cx = x0+g.uniform(.10, .90)*q; D.line([(cx, y0+12), (cx+g.normal()*5, y0+q*g.uniform(.25, .95)-14)], fill=255, width=int(g.uniform(6, 22)))
            for _ in range(60): cx, cy, s = x0+g.uniform(.08, .92)*q, y0+18+g.uniform(0, 26), g.uniform(4, 15); D.ellipse([cx-s, cy-s*.6, cx+s, cy+s*.9], fill=255)
    a = np.asarray(A.filter(ImageFilter.GaussianBlur(2.2)), 'f4')/255
    for i, k in enumerate(stock.CELLS):
        x0, y0 = (i % 4)*q, (i//4)*q; sl = np.s_[y0:y0+q, x0:x0+q]; yy, xx = (np.mgrid[0:q, 0:q]+.5)/q-.5; kind = k.partition('-')[0]; w = rag[sl]
        if kind in ('hands', 'splash', 'run'): alpha[sl] = np.clip(a[sl]*1.3-.16*np.clip(w, -1, 3), 0, 1); continue
        edge = np.maximum(np.abs(xx), np.abs(yy)); round_ = np.hypot(xx, yy); base = dict(moss=.40-round_+.10*w, soot=.40-np.hypot(xx, (yy-.08)*.8)+.06*w, patch=.42-round_*.8-edge*.25+.03*f(100, 3, 9)[sl], dry=.44-round_+.03*w, slick=.43-round_+.05*w)[kind]; alpha[sl] = np.clip(.5+base*9, 0, 1)*(edge < .488)
        if kind == 'dry': cr = np.abs(f(104, 5, 16)[sl]); line = np.exp(-(cr/.09)**2); C[sl] *= (1-.62*line)[..., None]
    C = C*(1+.16*f(101, 6, 60)+.12*f(102, 80, 600, .5))[..., None]; h = .004*alpha+.002*f(103, 20, 300, .6); half = lambda X: np.asarray(X, 'f4').reshape(n, 2, n, 2, -1).mean((1, 3)).squeeze(); return half(C).clip(0, 1), half(h).astype('f4'), np.full((n, n), .12, 'f4'), 2., half(alpha), None


S = masonry.Stone
MAKE = {**{k: (lambda k=k: (*plaster.plaster(CLAYS[k]), None, None)) for k in CLAYS}, 'RcMud': lambda: (*mud(), None, None), 'RcBand': lambda: (*band(), None, None), 'RcCoats': lambda: (*coats(), None, None), 'RcGlaze': lambda: (*glazed(), None, None),
        'RcBrick': lambda: (*masonry.stone(S(base=(142, 84, 56), pale=(176, 116, 80), joint=(96, 64, 48), others=(((120, 68, 48), .3), ((164, 108, 74), .2)), grain='rock_05', high=(.10, .14), long=(.26, .40), gap=.018, deep=.014, proud=.010, corner=.026, crooked=.009, chips=.9, flush=.35, pits=.5, seed=76), 1024), None, None),
        'RcDunmer': lambda: (*masonry.stone(S(base=(92, 84, 80), pale=(132, 122, 112), joint=(48, 44, 42), others=(((108, 92, 80), .22), ((76, 72, 74), .2)), grain='dark_rock', high=(.34, .58), long=(.55, 1.35), split=.12, chips=.7, tool='comb', tooled=.45, vary=.6, deep=.016, proud=.008, corner=.018, gap=.012, moss=.12, stain=.5, belly=.006, seed=77)), None, None),
        'RcWhite': lambda: (*masonry.stone(S(base=(224, 220, 206), pale=(240, 238, 228), joint=(140, 134, 118), others=(((210, 208, 196), .2),), grain='rock_01', high=(.40, .66), long=(.7, 1.5), chips=.6, tool='none', vary=.4, deep=.012, proud=.004, corner=.014, gap=.007, pits=.6, moss=.12, runs=.25, stain=.3, depth=.7, seed=78)), None, None),
        'RcWood': lambda: (*wood.timber(wood.Wood(base=(140, 102, 70), grey=.30, smoke=.04, wear=.5, checks=.8, knots=7., tool='adze', moss=.04, seed=63)), None, None),
        'RcReed': lambda: (*fibre.sheet(fibre.Fibre(straw=(190, 156, 102), cane=(164, 128, 82), rope=(156, 128, 88), dye=(136, 48, 32), age=.30, wet=.10, weave='lozenge', seed=64)), None),
        'RcGoods': lambda: (*goods.goods(stock.WARES), None, None), 'RcCloth': lambda: (*cloth.cloth(stock.CLOTHS), None),
        'RcMetal': lambda: (*metal.pair(metal.of(metal.IRON, rust=.35) if hasattr(metal, 'of') else metal.IRON, metal.BRONZE), None, None),
        'RcGlass': lambda: (lambda c, h, s, m, g: (c, h, s, m, None, g))(*glass.window(glass.Window(pattern='slat', panes=(1, 9), tints=(((150, 104, 60), 1.),), lead=(66, 48, 34), bar=.034, raised=.014, clear=.1, lamp=(236, 140, 62), dirt=.6, seed=65))),
        'RcCoil': lambda: (*coil(), None, None), 'RcCarved': lambda: (*carved(), None, None), 'RcMarks': lambda: marks(), 'RcLeaf': lambda: (*leaf.leaf(stock.GREEN), None) if len(leaf.leaf(stock.GREEN, 64)) == 5 else leaf.leaf(stock.GREEN), 'RcSilk': lambda: silk(), 'RcDye': lambda: vat(), 'RcWater': lambda: spray(), 'RcDay': lambda: day(), 'ground': lambda: ground()}


def day(n=256):
    """What is seen of the sky through a hole in a roof: a soft pale disc."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n-.5; q = np.clip(1.05-(np.hypot(x, y)/.55)**3, .2, 1).astype('f4'); c = q[..., None]*plaster.lin((196, 212, 224)); return c, 0*q, 0*q, 1., None, c*(1+.05*field.noise(9, 2, 9, shape=(n, n)))[..., None]


def spray(n=512):
    """Falling water: long white strings with the dark between them cut out."""
    f = lambda k, a, b, e, s: field.noise(k, a, b, e, stretch=s, shape=(n, n)); w = f(111, 5, 90, 1., 9.)+.6*f(112, 20, 200, .7, 5.); c = plaster.lin((198, 214, 216))*np.clip(.72+.22*w, .3, 1.1)[..., None]; return c.clip(0, 1), (.01*w).astype('f4'), np.full((n, n), .5, 'f4'), 3., field.ease(w, -.75, -.35), None


def silk(n=256):
    """Oiled silk with a flame behind it: brightest at its middle, its weave just seen. Pale: the lantern's colour goes over it."""
    y = np.mgrid[0:n, 0:n][0]/n; w = field.noise(131, 2, 12, shape=(n, n)); f = field.noise(132, 60, 120, .5, stretch=4., shape=(n, n)); c = np.clip(.74+.06*w+.05*f, 0, 1)[..., None]*plaster.lin((250, 236, 214)); return c, (.001*f).astype('f4'), np.full((n, n), .3, 'f4'), 1., None, c*(.55+.45*np.sin(np.pi*np.clip(y, 0, 1)))[..., None]


def vat(n=256):
    """The skin of a dye bath: pale, for the bath's own colour goes over it."""
    w = field.noise(121, 2, 30, shape=(n, n)); return np.clip(.8+.12*w, 0, 1)[..., None]*np.ones(3), (.002*w).astype('f4'), np.full((n, n), .8, 'f4'), 2., None, None


def ground(n=2048):
    """For our pictures alone: red earth and marsh grass, where the game has its own ground."""
    f = lambda k, a, b, e=1.2, **q: field.noise(k, a, b, e, shape=(n, n), **q); big, mid, blade = f(5, 2, 9), f(6, 8, 60), f(7, 20, 700, .55, stretch=2.6)+.8*f(8, 30, 700, .5, stretch=.45); c = np.array((.090, .100, .034), 'f4')*(1+.30*blade+.14*mid)[..., None]; h = .012*blade+.008*mid+.01*big; return *field.develop(c.clip(0, 1).astype('f4'), h.astype('f4'), np.full((n, n), .1, 'f4'), 3., 'plaster', .7), 3., None, None


def one(a):
    out, k = a; r = list(MAKE[k]()); r += [None]*(6-len(r)); c, h, s, m, al, g = r; field.save(out, k, c, h, s, m, alpha=al, glow=g); (Path(out)/f'{k}.png').write_bytes((Path(out)/f'{k}_d.png').read_bytes()); return k


def main(out, want=()):
    todo = [(out, k) for k in MAKE if k in want or not want and not (Path(out)/f'{k}_d.png').exists()]
    with ProcessPoolExecutor(4) as ex:
        for k in ex.map(one, todo): print('painted', k, flush=True)


if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
