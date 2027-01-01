"""python kits/red-clay-mound/paint.py OUT [sheet ...]     Every sheet of the kit; one already there is left. About a minute."""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import stock
from stock import BANDS, ROWS
from sheets import strand, cliff, cloth, fibre, field, glass, goods, leaf, masonry, metal, plaster, stains, wood
P = plaster.Plaster
# beneath='mud': the wall is earth all through. ribs: the strokes of the hand that smoothed it.
CLAYS = {
    'RcRed': P(base=(150, 91, 67), under=(126, 74, 55), washes=(((168, 111, 85), .30), ((126, 74, 56), .30)), beneath='mud', beneathcolour=(112, 54, 38), joint=(78, 40, 30), grain='clay_plaster', relief=.0024, trowel=.55, ribs=.0022, wave=.008, drift=.07, flaked=.006, fallen=.0, thick=.010, mends=.07, cracks=.22, seed=71),
    'RcOchre': P(base=(166, 124, 80), under=(142, 98, 62), washes=(((184, 146, 100), .24), ((150, 106, 66), .24)), beneath='mud', beneathcolour=(132, 96, 62), joint=(92, 66, 44), grain='clay_plaster', relief=.0022, trowel=.15, ribs=.0012, wave=.006, drift=.06, flaked=.008, fallen=.0, thick=.010, mends=.07, cracks=.25, seed=72),
    'RcSlip': P(base=(212, 182, 138), under=(178, 118, 80), washes=(((224, 200, 160), .24), ((190, 152, 108), .24)), beneath='mud', beneathcolour=(166, 130, 100), joint=(120, 88, 66), grain='white_plaster_rough_01', relief=.0016, trowel=.3, brush=.4, wave=.006, drift=.05, flaked=.02, fallen=.002, thick=.006, mends=.05, cracks=.25, seed=73),
    'RcTrodden': P(base=(116, 80, 60), under=(92, 60, 46), washes=(((138, 100, 76), .25), ((94, 62, 48), .25)), beneath='mud', beneathcolour=(92, 56, 42), joint=(64, 40, 32), grain='clay_plaster', relief=.0030, trowel=.1, wave=.010, drift=.08, flaked=.008, fallen=.0, mends=.10, cracks=.45, seed=74),
}


SWEPT = dict(RcRed=(.0016, 1.), RcOchre=(.0016, 1.), RcSlip=(.0013, .8), RcTrodden=(.0014, 1.3), RcCoil=(.0020, .9))          # how deep the hands went, and how wide


UNDER = dict(RcRed=(124, 72, 52), RcOchre=(138, 98, 66), RcSlip=(164, 126, 90), RcTrodden=(86, 58, 44), RcCoil=(100, 60, 46))          # what shows where the coat is off
SPALLS = dict(RcRed=5, RcOchre=5, RcSlip=6, RcTrodden=0, RcCoil=3)


def swept(c, h, s, seed, deep=.005, wide=1., n=2048, metres=4., spalls=0, under=(110, 70, 50)):
    """Clay put on by hand: arm-long sweeps laid one over the last, each with the ridge its edge left and the lines of four fingers in it, thumbed dents, and straw in the skin.
    The light catches these from across a room; cracks alone look stamped on."""
    g = np.random.default_rng(seed); px = n/metres; H = np.zeros((n, n), 'f4'); lean = field.noise(seed+1, 1, 4, shape=(n, n))
    for i in range(int(420/wide**2)):
        x, y = g.uniform(0, n, 2); a = .9*float(lean[int(y), int(x)])+g.uniform(-.45, .45)+(math.pi/2 if g.random() < .22 else 0); L, w, R = g.uniform(.45, 1.15)*wide*px, g.uniform(.09, .19)*wide*px, g.uniform(.7, 2.4)*wide*px*g.choice((-1, 1)); d = np.array([np.cos(a), np.sin(a)]); C = np.array([x, y])+np.array([-d[1], d[0]])*R; r = int(L/2+w); X, Y = np.meshgrid(np.arange(int(x)-r, int(x)+r), np.arange(int(y)-r, int(y)+r)); q = np.stack((X-C[0], Y-C[1]), -1).astype('f4'); D = np.hypot(q[..., 0], q[..., 1]); u = (D-abs(R))/(w/2)
        t = np.arctan2(q[..., 1], q[..., 0])-np.arctan2(y-C[1], x-C[0]); t = ((t+np.pi) % (2*np.pi)-np.pi)*abs(R)/(L/2); hold = (np.abs(u) < 1.15) & (np.abs(t) < 1); m = np.clip((1.15-np.abs(u))/.3, 0, 1)*np.clip((1-np.abs(t))/.35, 0, 1)*hold; P = -.55*(1-u*u).clip(0)+.75*np.exp(-((np.abs(u)-.98)/.13)**2)*(1+.5*np.sin(t*5+i))+.16*np.sin(u*(11+i % 5)+.6*np.sin(t*3+i))+.25*g.uniform(-1, 1); I, J = Y % n, X % n; H[I, J] = H[I, J]*(1-.85*m)+P*.85*m
    for _ in range(int(150/wide)):          # a thumb, a knuckle, a stone that fell out
        x, y, r = *g.uniform(0, n, 2), g.uniform(.012, .035)*px; k = int(r*2.4)+1; X, Y = np.meshgrid(np.arange(int(x)-k, int(x)+k), np.arange(int(y)-k, int(y)+k)); q = np.hypot(X-x, (Y-y)*g.uniform(.8, 1.4))/r; H[Y % n, X % n] += (-.9*np.exp(-(q/.75)**4)+.35*np.exp(-((q-1.15)/.25)**2))*g.uniform(.4, 1)
    I = Image.new('L', (n, n), 0); d = ImageDraw.Draw(I)
    for _ in range(int(900)): x, y, a, L = *g.uniform(0, n, 2), g.uniform(0, math.pi), g.uniform(.012, .055)*px; [d.line([(x+o, y+v), (x+o+L*np.cos(a), y+v+L*np.sin(a))], fill=int(g.uniform(110, 255)), width=1 if g.random() < .6 else 2) for o in (-n, 0, n) for v in (-n, 0, n) if -60 < x+o < n+60 and -60 < y+v < n+60]
    dab = field.noise(seed+7, 9, 26, 1., shape=(n, n)); dab = np.sign(dab)*np.abs(dab)**.8; tone = H+.18*dab; H = H+1.15*dab          # pats of clay the size of a palm: for the light to find, never a colour
    straw = np.asarray(I.filter(ImageFilter.GaussianBlur(.6)), 'f4')/255; H = field.blur(H, 1.5); tone = field.blur(tone, 1.5); low = np.clip((tone-field.blur(tone, 40))*.8, -1.2, .45); c = c*(1+.24*low)[..., None]*(1+.05*np.clip(tone, -2, 1.2))[..., None]; c = c*(1-.55*straw[..., None])+plaster.lin((206, 176, 120))*(.55*straw*(c.mean(-1)/c.mean()))[..., None]
    if spalls:          # where a hand's breadth of the coat has come away: a dark broken lip, the rough earth of the wall in it, thin flakes loose about it
        F = field.noise(seed+11, 3, 34, 1.1, shape=(n, n)); G_ = field.noise(seed+12, 9, 420, 1.15, shape=(n, n)); Y, X = np.mgrid[0:n, 0:n]; Q = np.full((n, n), 9., 'f4')
        for _ in range(spalls): x, y, r, k = *g.uniform(0, n, 2), g.uniform(.06, .17)*px, g.uniform(.6, 1.5); Q = np.minimum(Q, np.hypot(((X-x+n/2) % n-n/2)*k, ((Y-y+n/2) % n-n/2)/k)/r)
        Q = Q+.42*F+.07*G_; gone, thin = field.ease(1-Q, -.02, .05), field.ease(1.38-Q, -.02, .05)*(1-field.ease(1-Q, -.02, .05)); lip = np.exp(-((Q-1.03)/.05)**2); rim = np.exp(-((Q-.93)/.07)**2)*(Q < 1); c = c*(1+.10*thin+.16*lip)[..., None]; c = c*(1-gone[..., None])+(plaster.lin(under)*(1.12+.16*np.clip(G_, -1.2, 1.5)+.12*F).clip(.7, 1.6)[..., None])*gone[..., None]; c = c*(1-.55*rim)[..., None]; H = H+(-2.6*gone-.45*thin+.35*lip+.5*gone*G_)
    return c.clip(0, 1).astype('f4'), (h+deep*H+.0012*straw).astype('f4'), s



CRACKED = dict(RcRed=(.46, .42), RcOchre=(.46, .42), RcSlip=(.46, .36), RcTrodden=(.36, .7), RcCoil=(.42, .55))          # how far apart the cracks run, and how much of the wall they cross


def cracked(c, h, seed, cell=.4, full=.5, n=2048, metres=4., under=(110, 70, 50)):
    """A thick coat that has dried on its wall: it swells and dips by the palm, is pitted where grit and straw fell out, and has parted along long broken cracks that gape in places and
    close to a hair in others, each with its lips curled up a little. Broad and soft first, fine and sharp second: that is what an eye reads as solid."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); N = lambda k, a, b, e=1.: field.noise(seed*7+k, a, b, e, shape=(n, n)); px = n/metres
    lump = field.blur(N(1, 5, 15), 6); lump /= lump.std(); dent = field.blur(N(2, 18, 46), 3); dent /= dent.std(); grit = N(3, 140, 700); fine = N(4, 60, 240)
    k = max(3, round(metres/cell)); I, J = np.meshgrid(np.arange(k), np.arange(k)); Q = (np.stack((I.ravel(), J.ravel()), 1)+.5+g.uniform(-.46, .46, (k*k, 2)))*metres/k; tree = cKDTree(Q, boxsize=metres)
    Y, X = np.mgrid[0:n, 0:n].astype('f4')/px; wx, wy = (.060*N(5+i, 2, 7)+.0065*N(7+i, 14, 50)+.0022*N(9+i, 60, 260) for i in (0, 1)); d = tree.query(np.stack(((X+wx) % metres, (Y+wy) % metres), -1).reshape(-1, 2), 2, workers=-1)[0]; e = ((d[:, 1]-d[:, 0])/2).reshape(n, n).astype('f4')
    here = N(11, 2, 9)+.35*N(12, 10, 40); level = np.quantile(here, 1-full); gape = np.clip((here-level)/1.1, 0, 1)**.8*(1+.35*N(13, 12, 60)); wide = .0005+.0050*gape.clip(0, 1.3); on = here > level
    cut = np.where(on, np.clip(1-e/wide, 0, 1), 0.); lip = np.where(on, np.exp(-((e-wide-.010)/.011)**2)*gape, 0.); foot = np.where(on, np.exp(-(e/(.012+.03*gape))**2), 0.)
    pit = np.zeros((n, n), 'f4')
    for _ in range(620):
        x, y, r = *g.uniform(0, n, 2), g.choice((.004, .007, .013), p=(.55, .35, .10))*px*g.uniform(.7, 1.3); m = int(r*2.2)+2; A, B = np.meshgrid(np.arange(int(x)-m, int(x)+m), np.arange(int(y)-m, int(y)+m)); q = np.hypot(A-x, (B-y)*g.uniform(.7, 1.5))/r; pit[B % n, A % n] = np.maximum(pit[B % n, A % n], np.exp(-q**3)*g.uniform(.5, 1))
    h = h+.0050*lump+.0022*dent+.00055*grit+.0006*fine-.0085*np.sqrt(cut)+.0024*lip-.0035*pit; tone = 1+.045*np.clip(dent, -2, 2)+.05*np.clip(lump, -2, 2)+.045*grit*.8+.05*fine*.6; c = c*tone[..., None]*(1+.10*lip-.16*foot-.30*pit)[..., None]; dark = np.clip(cut*1.6, 0, 1)*.88; return (c*(1-dark[..., None])+plaster.lin(under)*.22*dark[..., None]).clip(0, 1).astype('f4'), h.astype('f4')


EDGED = 'RcTrodden', 'RcSlip', 'RcOchre', 'RcGlaze', 'RcRed', 'RcCoil', 'RcRed', 'RcCoil'          # uppermost first; glaze ends in long drips


def edges(n=2048):
    """The crumbled ends of four coats, a strip each: whole along its upper side, ragged below, with flakes that hold on by themselves. A wall's colours meet by these."""
    H8 = n//8; C, H, S, A = np.zeros((n//2, n, 3), 'f4'), np.zeros((n//2, n), 'f4'), np.zeros((n//2, n), 'f4'), np.zeros((n//2, n), 'f4'); H8 = n//16; v = (np.arange(H8)/H8)[:, None]
    for i, k in enumerate(EDGED):
        c, h, s = (np.repeat(np.repeat(np.asarray(a), 2, 0), 2, 1) if np.ndim(a) else a for a in glazed(n//2)[:3]) if k == 'RcGlaze' else plaster.plaster(COILS if k == 'RcCoil' else CLAYS[k], n)[:3]; y = slice(300, 300+H8); f = lambda q, a, b, e=1.: field.noise(500+10*i+q, a, b, e, shape=(n, n))[y]          # noqa: B023
        far = np.clip(.60+.10*f(1, 2, 14)[:1]+.045*f(2, 14, 60)[:1]+.022*f(3, 60, 260)[:1], .36, .90); far = np.clip(.40+.10*f(1, 3, 12)[:1]+.42*np.maximum(f(2, 26, 60)[:1], 0)**1.3, .2, .95) if k == 'RcGlaze' else far; near = np.clip(.13+.05*f(7, 4, 30)[:1]+.04*f(8, 30, 200)[:1], .02, .22); d = far-v+.035*f(4, 20, 120)+.018*f(5, 90, 420); flake = (f(6, 40, 160) > 2.3+1.6*np.clip(v-far, 0, 1)) & (v < far+.12) & (v < .95); a = np.where((d > 0) | flake, 1., 0.)*(v < .97)*(v > near+.03*f(9, 60, 300)); lip = np.exp(-(np.maximum(d, 0)/.05)**2); C[i*H8:(i+1)*H8] = c[y]*(1+.18*lip-.10*np.exp(-((d-.13)/.05)**2))[..., None]; H[i*H8:(i+1)*H8] = h[y]*.6-.010*np.exp(-(np.maximum(d, 0)/.035)**2); S[i*H8:(i+1)*H8] = s[y] if np.ndim(s) == 2 else s; A[i*H8:(i+1)*H8] = a
    half = lambda a: (a[:, ::2]+a[:, 1::2])/2          # square, as a sheet must be
    return half(C).clip(0, 1), half(H), half(S), 4., (half(A) > .4).astype('f4'), None


def bank(n=2048):
    """Mud that stands in the weather: parted by cracks, channelled by the rain from above to below, with root ends, grit and small stones left standing out of it."""
    c, h, s, m = plaster.plaster(P(base=(124, 88, 64), under=(92, 62, 46), washes=(((146, 108, 80), .26), ((98, 68, 50), .26)), beneath='mud', beneathcolour=(86, 58, 42), joint=(56, 38, 28), grain='clay_plaster', relief=.0034, trowel=.0, wave=.016, drift=.14, flaked=.0, fallen=0., cracks=.2, shine=.15, seed=77), n)
    f = lambda k, a, b, e=1.: field.noise(770+k, a, b, e, shape=(n, n)); y, x = (np.mgrid[0:n, 0:n]/n*4).astype('f4'); w = x+.10*f(1, 2, 8)+.02*f(2, 10, 40); run = np.zeros((n, n), 'f4'); g = np.random.default_rng(78)
    for q in range(34): at = g.uniform(0, 4); half = g.uniform(.012, .045); d = np.abs((w-at+2) % 4-2)/half; run = np.maximum(run, np.exp(-d**2)*np.clip(.5+.9*f(3+q % 5, 2, 6), 0, 1.2)*g.uniform(.5, 1))
    clod = np.maximum(f(9, 14, 50)-.4, 0); c = c*(1-.38*run+.10*np.clip(clod, 0, 1.5))[..., None]; h = h-.016*run+.009*clod; c, h = cracked(c, h.astype('f4'), 779, .40, .60, n, under=(84, 56, 40)); I = Image.new('L', (n, n), 0); d = ImageDraw.Draw(I); px = n/4
    for _ in range(46):          # root ends
        a, b, L, t = *g.uniform(0, n, 2), g.uniform(.05, .26)*px, g.uniform(.6, 2.5); q = [(a+L*k*math.cos(t)+.02*px*math.sin(k*7+t*5), b+L*k*math.sin(t)) for k in np.linspace(0, 1, 8)]; [d.line([(u+i, v+j) for u, v in q], fill=255, width=int(g.uniform(2, 6))) for i in (-n, 0, n) for j in (-n, 0, n)]
    for _ in range(190): a, b, r = *g.uniform(0, n, 2), g.choice((.006, .011, .020), p=(.6, .3, .1))*px; d.ellipse([a-r, b-r*.8, a+r, b+r*.8], fill=150)
    k = np.asarray(I.filter(ImageFilter.GaussianBlur(1.4)), 'f4')/255; c = c*(1-k[..., None])+plaster.lin((134, 110, 84))*(1+.3*f(12, 40, 200))[..., None]*k[..., None]; h = h+.008*k; return c.clip(0, 1).astype('f4'), h.astype('f4'), s, m


def rugs(n=1024):
    """Two knotted rugs side by side, each half a sheet wide and a whole one long: borders about a field, stepped medallions down its middle, hooks and stars between, every step a knot. Worn along the middle, faded in bars where one dye lot ran out."""
    k, H, W = 4, n//4, n//8; out = []
    for i, (field_, dark, light, warm, cool) in enumerate((((128, 34, 26), (44, 24, 22), (206, 176, 128), (186, 112, 44), (44, 62, 74)), ((66, 42, 34), (32, 22, 20), (196, 164, 118), (142, 44, 30), (86, 92, 70)))):
        I = Image.new('RGB', (W, H), field_); d = ImageDraw.Draw(I)
        for a, col in ((0, dark), (3, warm), (5, dark), (7, light), (8, cool if i else field_), (21, light), (22, dark), (24, warm), (25, field_)): d.rectangle([a, a, W-1-a, H-1-a], fill=col)
        def star(x, y, r, c1, c2):
            for j in range(r, 0, -1): d.polygon([(x-j, y), (x, y-j), (x+j, y), (x, y+j)], fill=c1 if (j//2) % 2 else c2)
        for s in np.arange(14.5, H-10, 12.3): [star(int(x), int(s), 5, light if int(s) % 3 else warm, dark) for x in (14, W-15)]
        for s in np.arange(27, W-24, 12.3): [star(int(s), int(y), 5, light if int(s) % 3 else warm, dark) for y in (14, H-15)]
        m = W//2; L = np.linspace(58, H-59, 4)
        for q, y in enumerate(L):
            y = int(y)
            for r, col in ((31, dark), (29, light), (28, warm if q % 2 else cool), (21, dark), (20, field_), (13, light), (12, dark), (8, warm), (4, light)): d.polygon([(m-r*.95, y), (m-r*.55, y-r*.62), (m, y-r), (m+r*.55, y-r*.62), (m+r*.95, y), (m+r*.55, y+r*.62), (m, y+r), (m-r*.55, y+r*.62)], fill=col)
            for sg in (-1, 1):          # hooks that stand off each medallion
                for t_ in (-14, 0, 14): x = m+sg*(33-abs(t_)//3); d.line([(x, y+t_), (x+sg*4, y+t_), (x+sg*4, y+t_-3), (x+sg*2, y+t_-3)], fill=light if t_ else warm)
        for y in ((L[:-1]+L[1:])/2).astype(int): [star(int(x), int(y), 6, warm, dark) for x in (m-24, m+24)]; star(m, int(y), 4, light, cool)
        a = np.asarray(I, 'f4'); a = np.where((np.arange(W) < m)[None, :, None], a, a[:, ::-1]); out.append(a)
    a = np.repeat(np.repeat(np.concatenate(out, 1), k, 0), k, 1); c = plaster.lin(a/255*255); f = lambda q, u, v, e=1.: field.noise(660+q, u, v, e, shape=(n, n)); y, x = np.mgrid[0:n, 0:n].astype('f4'); u = (x % (n/2))/(n/2); bars = 1+.10*f(1, 2, 14)[:, :1]; worn = np.exp(-((u-.5)/.20)**2)*np.clip(.6+.7*f(2, 2, 9), 0, 1.3); knot = np.abs(np.sin(x*math.pi/k))*(.55+.45*np.abs(np.sin(y*math.pi/k))); pile = .82+.30*knot+.10*f(3, 60, 400)
    c = c*(bars*pile)[..., None]; c = c*(1-.34*worn[..., None])+plaster.lin((150, 122, 92))*(.34*worn*pile)[..., None]; dirt = field.ease(f(4, 2, 8), .7, 1.6)*.35; c = c*(1-dirt[..., None]); return c.clip(0, 1).astype('f4'), (.0022*knot*(1-.6*worn)+.0007*f(5, 80, 400)).astype('f4'), 0*x, 2., None, None


def fret(n=512):
    """A panel of pierced wood: rings that pass over and under one another, a rosette in each, cut through; for a screen."""
    c, h, s, m = wood.timber(wood.Wood(base=(112, 74, 48), grey=.10, smoke=.25, wear=.4, checks=.2, knots=1., tool='planed', seed=64))[:4]; c, h = (np.concatenate([a[n:n+n//2, :n], a[n:n+n//2, n:2*n]]) for a in (c, h)); y, x = np.mgrid[0:n, 0:n].astype('f4')/n*4; best = np.full((n, n), 9., 'f4'); up = np.zeros((n, n), 'f4')
    for o in (0, .5):
        X, Y = (x+o) % 1-.5, (y+o) % 1-.5; r = np.hypot(X, Y); a = np.arctan2(Y, X)
        for d, lift in ((np.abs(r-.46), .5+.5*np.sin(a*4+o*6)), (np.abs(r-.17-.055*np.cos(a*8 if o else a*4)), .5), (np.where(r < .46, np.abs(np.sin(a*2+math.pi/4))*r+(r < .20)*.2, 9.), .3)): q = d < best; best = np.where(q, d, best); up = np.where(q, lift, up)
    edge = np.minimum.reduce([x, 4-x, y, 4-y]); best = np.minimum(best, np.maximum(edge-.02, 0)); wide = .052; on = (best < wide).astype('f4'); round_ = np.sqrt(np.clip(1-(best/wide)**2, 0, 1)); c = c*(.55+.55*round_)[..., None]; return c.clip(0, 1).astype('f4'), (h*.4+.007*round_+.003*up*on).astype('f4'), 0*x, .5, on, None


def mud(n=2048):
    """Wet brown mud drawn over by fingers: rows of four strokes, each row at its own slant, worn nearly smooth in places."""
    c, h, s, m = plaster.plaster(P(base=(114, 82, 57), under=(84, 60, 43), washes=(((136, 100, 70), .24), ((90, 64, 46), .24)), beneath='mud', beneathcolour=(70, 52, 38), joint=(50, 38, 30), grain='clay_plaster', relief=.0022, trowel=.15, wave=.010, drift=.14, flaked=.03, fallen=0., cracks=.35, shine=.22, seed=75), n)
    g = np.random.default_rng(75); I = Image.new('L', (n, n), 0); d = ImageDraw.Draw(I); px = n/4.
    for y in np.arange(.12, 4, .30):
        for x in np.arange(g.uniform(0, .3), 4.2, .36):
            a, L, y1 = g.uniform(-.5, .5)+(.9 if g.random() < .15 else 0), g.uniform(.34, .62), y+g.uniform(-.07, .07)
            for f in range(4):
                q = [((x+f*.032*np.cos(a)+t*L*np.sin(a)+.02*np.sin(t*3+f))*px, (y1+f*.012+t*L*np.cos(a)*(1-.06*abs(f-1.5)))*px) for t in np.linspace(0, 1, 9)]
                for ox in (-n, 0, n):
                    for oy in (-n, 0, n): d.line([(u+ox, v+oy) for u, v in q], fill=int(g.uniform(150, 255)), width=max(2, int(.017*px)), joint='curve')
    k = np.asarray(I.filter(ImageFilter.GaussianBlur(.004*px)), 'f4')/255; k *= field.ease(field.noise(76, 2, 9, shape=(n, n)), -.9, .7); rim = np.clip(field.blur(k, 9)-k, 0, 1)
    c, h = cracked((c*(1-.36*k+.34*rim)[..., None]).astype('f4'), (h-.0085*k+.0055*rim).astype('f4'), 761, .46, .32, n, under=(66, 46, 34)); return c, h, np.clip(s+.10*k, 0, 1), m


def coats(n=1024):
    """A broken edge: coat upon coat, seen as the rings of a cut tree, with straw and shards in them."""
    g = np.random.default_rng(81); y = np.mgrid[0:n, 0:n][0]/n; w = field.noise(82, 2, 14, shape=(n, n)); t = (y+.012*w) % 1; edge = np.sort(g.uniform(0, 1, 26)); i = np.searchsorted(edge, t) % 26; d = np.min([np.abs(t-e) for e in edge], 0)
    pal = np.array([(150, 82, 54), (122, 62, 42), (168, 104, 70), (104, 58, 42), (186, 140, 98), (136, 72, 48)], 'f4')[g.integers(0, 6, 26)]; c = plaster.lin(pal)[i]; f = field.noise(83, 60, 400, .5, shape=(n, n)); mid = field.noise(84, 10, 60, shape=(n, n)); c = c*(1+.14*f+.10*mid)[..., None]; line = np.exp(-(d/.0035)**2)
    h = .010*(np.array(g.uniform(-1, 1, 26))[i])+.004*mid+.0015*f-.010*line; c, h, s = field.develop((c*(1-.5*line[..., None])).clip(0, 1).astype('f4'), h.astype('f4'), np.full((n, n), .08, 'f4'), 2., 'plaster', 1.); return c, h, s, 2.


def band(n=2048):
    """Eight friezes in white, ochre and soot, each half a metre high, painted with a chewed reed over the red wall, and worn off it again."""
    c, h, s, m = plaster.plaster(CLAYS['RcRed'], n); c, h, s = swept(c, h, s, 300+sorted(SWEPT).index('RcRed'), *SWEPT['RcRed'], n, spalls=2, under=UNDER['RcRed']); c, h = cracked(c, h, 541, *CRACKED['RcRed'], n, under=UNDER['RcRed']); H = n//8; px = n/4.; g = np.random.default_rng(91); M = {k: Image.new('L', (n, n), 0) for k in ('white', 'ochre', 'black')}; D = {k: ImageDraw.Draw(v) for k, v in M.items()}
    def line(k, pts, w): D[k].line([(x*px, y*px) for x, y in pts], fill=255, width=max(2, int(w*px)), joint='curve')
    def poly(k, pts): D[k].polygon([((x+g.normal()*.004)*px, (y+g.normal()*.004)*px) for x, y in pts], fill=255)
    def dot(k, x, y, r, r2=None): D[k].ellipse([(x-r)*px, (y-(r2 or r))*px, (x+r)*px, (y+(r2 or r))*px], fill=255)
    X = np.linspace(-.1, 4.1, 260)
    def rail(y0, k='white', w=.032): [line(k, [(x, y0+v+.004*np.sin(x*math_tau*2+v*30)) for x in X], w) for v in (.062, .452)]
    math_tau = 2*np.pi
    for i, name in enumerate(ROWS):
        y = i*.5
        if name == 'steps':
            rail(y); [line('ochre', [(x, y+v+.004*np.sin(x*math_tau)) for x in X], .018) for v in (.030, .482)]
            for x in np.arange(0, 4, .5):
                if round(x*2) % 2 == 0: poly('white', [(x+a, y+b) for a, b in ((.02, .42), (.02, .32), (.10, .32), (.10, .22), (.18, .22), (.18, .10), (.27, .10), (.27, .22), (.35, .22), (.35, .32), (.43, .32), (.43, .42))]); poly('black', [(x+a, y+b) for a, b in ((.13, .42), (.13, .33), (.19, .33), (.19, .25), (.26, .25), (.26, .33), (.32, .33), (.32, .42))])
                else: T = np.linspace(0, 1, 40); q = [(x+.25+(.03+.14*t)*np.cos(-2.2+t*9.6), y+.24+(.03+.14*t)*np.sin(-2.2+t*9.6)) for t in T]; [line('white', q[n:n+3], .020+.026*T[n]) for n in range(37)]; line('white', [q[-1], (x+.44, y+.40), (x+.50, y+.42)], .040); dot('ochre', x+.25, y+.24, .022, .022)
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
    c = plaster.lin((176, 158, 132))*(1+.12*run+.12*big+.03*fine-.30*craze)[..., None]; bare = field.ease(.9*big+.5*run+.10*fine, 1.7, 2.3); c = c*(1-bare[..., None])+plaster.lin((150, 78, 50))*bare[..., None]; h = .002*run+.003*big-.0003*craze-.001*bare; return *field.develop(c.clip(0, 1).astype('f4'), h.astype('f4'), (.62*(1-.85*bare)).astype('f4'), 3., 'plaster', .7), 3.


COILS = P(base=(134, 82, 60), under=(104, 62, 54), washes=(((158, 102, 72), .30), ((100, 66, 64), .30)), beneath='mud', beneathcolour=(96, 50, 40), joint=(62, 38, 32), grain='clay_plaster', relief=.0024, trowel=.2, wave=.006, drift=.10, flaked=.02, fallen=0., mends=.03, cracks=.35, seed=78)          # a kiln's wall: orange over purple and grey, where nobody smoothed it
S = masonry.Stone
BLOCKS = S(base=(92, 84, 80), pale=(132, 122, 112), joint=(48, 44, 42), others=(((108, 92, 80), .22), ((76, 72, 74), .2)), grain='dark_rock', high=(.34, .58), long=(.55, 1.35), split=.12, chips=.7, tool='comb', tooled=.45, vary=.6, deep=.016, proud=.008, corner=.018, gap=.012, moss=.12, stain=.5, belly=.006, seed=77)
MAKE = {**{k: (lambda k=k: (*plaster.plaster(CLAYS[k]), None, None)) for k in CLAYS}, 'RcMud': lambda: (*mud(), None, None), 'RcRug': lambda: rugs(), 'RcFret': lambda: fret(), 'RcStraw': lambda: (*strand.wattle(strand.Strand(withy=(112, 84, 54))), None), 'RcChar': lambda: (*strand.char(), None, None), 'RcBank': lambda: (*bank(), None, None), 'RcBand': lambda: (*band(), None, None), 'RcCoats': lambda: (*coats(), None, None), 'RcGlaze': lambda: (*glazed(), None, None),
        'RcBrick': lambda: (*masonry.stone(S(base=(142, 84, 56), pale=(176, 116, 80), joint=(96, 64, 48), others=(((120, 68, 48), .3), ((164, 108, 74), .2)), grain='rock_05', high=(.10, .14), long=(.26, .40), gap=.018, deep=.014, proud=.010, corner=.026, crooked=.009, chips=.9, flush=.35, pits=.5, seed=76), 1024), None, None),
        'RcRock': lambda: (*(lambda r: r if len(r) == 4 else (*r, 8.))(cliff.face(cliff.Face(ramp=((.080, .042, .030), (.30, .155, .098), (.50, .30, .20)), beds=6, bed=.7, runs=.35, lichen=(((.30, .34, .20), .12, 5.),), deep=.035))), None, None),
        'RcDunmer': lambda: (*masonry.stone(BLOCKS), None, None),
        'RcWhite': lambda: (*masonry.stone(S(base=(224, 220, 206), pale=(240, 238, 228), joint=(140, 134, 118), others=(((210, 208, 196), .2),), grain='rock_01', high=(.40, .66), long=(.7, 1.5), chips=.6, tool='none', vary=.4, deep=.012, proud=.004, corner=.014, gap=.007, pits=.6, moss=.12, runs=.25, stain=.3, depth=.7, seed=78)), None, None),
        'RcWood': lambda: (*wood.timber(wood.Wood(base=(140, 102, 70), grey=.30, smoke=.04, wear=.5, checks=1., knots=8., tool='planed', moss=.05, seed=63)), None, None),
        'RcReed': lambda: (*fibre.sheet(fibre.Fibre(straw=(190, 156, 102), cane=(164, 128, 82), rope=(156, 128, 88), dye=(136, 48, 32), age=.30, wet=.10, weave='lozenge', seed=64)), None),
        'RcGoods': lambda: (*goods.goods(stock.WARES), None, None), 'RcCloth': lambda: (*cloth.cloth(stock.CLOTHS), None),
        'RcMetal': lambda: (*metal.pair(metal.of(metal.IRON, rust=.35) if hasattr(metal, 'of') else metal.IRON, metal.BRONZE), None, None),
        'RcGlass': lambda: (lambda c, h, s, m, g: (c, h, s, m, None, g))(*glass.window(glass.Window(pattern='slat', panes=(1, 9), tints=(((150, 104, 60), 1.),), lead=(66, 48, 34), bar=.034, raised=.014, clear=.1, lamp=(236, 140, 62), dirt=.6, seed=65))),
        'RcCoil': lambda: (*plaster.plaster(COILS), None, None), 'RcEdges': lambda: edges(), 'RcCarved': lambda: (*masonry.curled(BLOCKS), None, None), 'RcMarks': lambda: (*stains.stains(), None), 'RcLeaf': lambda: (*leaf.leaf(stock.GREEN), None) if len(leaf.leaf(stock.GREEN, 64)) == 5 else leaf.leaf(stock.GREEN), 'RcSilk': lambda: (lambda c, h, s, m, g: (c, h, s, m, None, g))(*glass.silk()), 'RcDye': lambda: vat(), 'RcWater': lambda: spray(), 'RcDay': lambda: day(), 'RcView': lambda: view(), 'ground': lambda: ground()}


def view(n=512):
    """What is seen through a window that looks over the lake: pale sky, a far wood in the haze, a near one, the water with the wood's shade on it."""
    v = 1-(np.mgrid[0:n, 0:n][0]+.5)/n; f = lambda k, a, b: field.noise(800+k, a, b, 1., shape=(n, n)); L = lambda q: plaster.lin(q)[None, None]; sky = np.clip((v-.45)/.55, 0, 1)[..., None]; c = L((214, 219, 214))*(1-sky)+L((168, 190, 206))*sky; c = c*(1+.05*f(1, 2, 7))[..., None]
    for k, top, rough, col in ((2, .53, .018, (150, 166, 158)), (3, .47, .032, (96, 116, 96)), (4, .41, .050, (48, 64, 42))): line = top+rough*(.8*np.abs(np.sin(np.arange(n)/n*math.pi*(9+4*k)+2*f(k, 3, 12)[0]))[None]**.5+.55*f(k, 4, 20)[:1]+.10*f(k+5, 60, 200)[:1]-.5); on = field.ease(line-v, -.004, .006); c = c*(1-on[..., None])+L(col)*(1+.22*f(k+9, 30, 150))[..., None]*on[..., None]
    w = field.ease(.30-v, -.004, .004); deep = np.clip((.30-v)/.30, 0, 1); wave = f(20, 6, 40)[:, :1]*.10+.06*f(21, 20, 90); lake = L((70, 86, 70))*(1-deep)[..., None]+L((150, 164, 162))*deep[..., None]; c = c*(1-w[..., None])+lake*(1+wave)[..., None]*w[..., None]; c = c.clip(0, 1).astype('f4'); return c*.5, 0*v.astype('f4'), 0*v.astype('f4'), 1., None, c


def day(n=256):
    """What is seen of the sky through a hole in a roof: a soft pale disc."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n-.5; q = np.clip(1.05-(np.hypot(x, y)/.55)**3, .2, 1).astype('f4'); c = q[..., None]*plaster.lin((196, 212, 224)); return c, 0*q, 0*q, 1., None, c*(1+.05*field.noise(9, 2, 9, shape=(n, n)))[..., None]


def spray(n=512):
    """Falling water: long white strings with the dark between them cut out."""
    f = lambda k, a, b, e, s: field.noise(k, a, b, e, stretch=s, shape=(n, n)); w = f(111, 5, 90, 1., 9.)+.6*f(112, 20, 200, .7, 5.); c = plaster.lin((198, 214, 216))*np.clip(.72+.22*w, .3, 1.1)[..., None]; return c.clip(0, 1), (.01*w).astype('f4'), np.full((n, n), .5, 'f4'), 3., field.ease(w, -.75, -.35), None


def vat(n=256):
    """The skin of a dye bath: pale, for the bath's own colour goes over it."""
    w = field.noise(121, 2, 30, shape=(n, n)); return np.clip(.8+.12*w, 0, 1)[..., None]*np.ones(3), (.002*w).astype('f4'), np.full((n, n), .8, 'f4'), 2., None, None


def ground(n=2048):
    """For our pictures alone: red earth and marsh grass, where the game has its own ground."""
    f = lambda k, a, b, e=1.2, **q: field.noise(k, a, b, e, shape=(n, n), **q); big, mid, blade = f(5, 2, 9), f(6, 8, 60), f(7, 20, 700, .55, stretch=2.6)+.8*f(8, 30, 700, .5, stretch=.45); c = np.array((.090, .100, .034), 'f4')*(1+.30*blade+.14*mid)[..., None]; h = .012*blade+.008*mid+.01*big; return *field.develop(c.clip(0, 1).astype('f4'), h.astype('f4'), np.full((n, n), .1, 'f4'), 3., 'plaster', .7), 3., None, None


def one(a):
    out, k = a; r = list(MAKE[k]()); r += [None]*(6-len(r)); c, h, s, m, al, g = r
    if k in SWEPT: c, h, s = swept(c, h, s, 300+sorted(SWEPT).index(k), *SWEPT[k], len(c), spalls=SPALLS[k], under=UNDER[k]); c, h = cracked(c, h, 500+sorted(SWEPT).index(k), *CRACKED[k], len(c), under=UNDER[k])
    if k == 'RcCoil':          # a kiln is raised coil on coil, and inside nobody smooths them quite away
        n = len(c); y = np.arange(n)[:, None]/n*4; w = y+.022*field.noise(931, 2, 7, shape=(n, n))+.006*field.noise(932, 8, 30, shape=(n, n)); q = (w/(4/34)) % 1; full = np.clip(.62+.45*field.noise(933, 2, 8, shape=(n, n)), .12, 1); r_ = (4*q*(1-q))**.55; h = (h+.0095*full*r_).astype('f4'); c = (c*(1-.42*full*np.exp(-(np.minimum(q, 1-q)/.10)**2)+.06*full*(r_-.7))[..., None]).clip(0, 1).astype('f4')
    field.save(out, k, c, h, s, m, alpha=al, glow=g); (Path(out)/f'{k}.png').write_bytes((Path(out)/f'{k}_d.png').read_bytes()); return k


def main(out, want=()):
    todo = [(out, k) for k in MAKE if k in want or not want and not (Path(out)/f'{k}_d.png').exists()]
    with ProcessPoolExecutor(4) as ex:
        for k in ex.map(one, todo): print('painted', k, flush=True)


if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
