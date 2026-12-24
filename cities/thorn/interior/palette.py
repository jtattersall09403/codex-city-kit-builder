"""The room sheets of Thorn: one colour and one normal picture a material, 2048 square, 512 pixels a metre.

Photographed CC0 surfaces (Poly Haven, listed in SOURCE) give grain and wear; the colours, the inlays and
every carved or painted pattern are drawn here. Normals point +V up. Normal alpha holds the shine.
Run: python palette.py [name ...]   About two seconds a sheet; a sheet is redrawn only when its recipe changes.
"""
import hashlib, inspect, io, math, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, zoom, map_coordinates

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MAPS = ROOT/'work/thorn-interior/maps'
RAW = ROOT/'work/thorn-interior/cc0'
N = 2048
LICENCE = 'CC0 1.0, polyhaven.com'

# sheet: (metres a repeat, preview colour, gloss, specular strength)
SKINS = dict(
    lime=(4., (.72, .63, .49), 14, .12), block=(4., (.60, .49, .35), 22, .2),
    dressed=(4., (.52, .43, .31), 30, .3), basalt=(4., (.17, .17, .16), 42, .45), rubble=(4., (.30, .29, .27), 20, .2),
    flag=(4., (.36, .29, .21), 48, .5), redtile=(3., (.35, .17, .09), 45, .45),
    trim=(4., (.45, .37, .26), 34, .35), boards=(2., (.20, .125, .07), 32, .32),
    beam=(2., (.13, .078, .04), 24, .25), weave=(2., (.42, .28, .13), 16, .15), reeds=(2., (.36, .24, .11), 18, .18),
    dome=(1., (.03, .05, .16), 40, .4),
    joiner=(2., (.12, .06, .032), 46, .42), cloth=(2., (.25, .05, .04), 8, .05),
    glass=(1., (.9, .5, .15), 40, .4), lampglass=(1., (.9, .5, .15), 40, .4), bronze=(2., (.30, .17, .06), 60, .8))
CUTOUT = set()
# One sheet serves several uses by its shade in vertex colour: name -> (sheet, tint, UV scale).
ALIAS = dict(deck=('boards', (1., 1., 1.), 1.), ochre=('lime', (.72, .52, .31), 1.), clay=('lime', (.52, .29, .18), .75), thatch=('reeds', (.82, .80, .74), 1.), paving=('dressed', (.86, .84, .80), 1.))
# The timber sheets are near neutral, and a vertex colour gives each wood its own colour: one sheet, many woods. (beams, boards on walls, boards walked on)
NEUTRAL = (1., 1.75, 2.9); HONEY = tuple(1/v for v in NEUTRAL); OAK, GREY, TAR, RED, PALE, SCRUB = (.80, .52, .36), (.78, .76, .76), (.36, .24, .17), (.72, .34, .20), (1., .80, .62), (.95, .82, .72)
WOODS = [(HONEY, HONEY, HONEY), (TAR, OAK, SCRUB), (GREY, GREY, SCRUB), (TAR, RED, OAK), (PALE, HONEY, PALE), (OAK, RED, OAK)]
WALLWOOD = .88               # boards on walls, doors and furniture are darker than boards walked on

SOURCE = dict(lime='grey_plaster_03 yellow_plaster_02', block='grey_plaster_03 beige_wall_002',
              dressed='', basalt='', rubble='', flag='stone_pathway',
              redtile='brown_floor_tiles', trim='grey_plaster_03 rough_wood', 
              weave='bamboo_wall_02', reeds='bamboo_wall', 
              dome='grey_plaster_03', glass='', lampglass='', boards='', beam='', joiner='', cloth='', bronze='rusty_metal_02')

# Strips of the trim sheet, bottom to top: (metres tall). TRIM[name] -> (v0, v1, metres).
STRIPS = [('fret', .40), ('inlay', .30), ('teal', .25), ('wine', .40), ('bluetile', .40), ('mould', .30), ('carved', .30), ('gilt', .10),
          ('voussoir', .35), ('nosing', .20), ('glyph', .50), ('strap', .15), ('lash', .15), ('plain', .20)]
TRIM = {}; _v = 0.
for _k, _h in STRIPS: TRIM[_k] = (_v/4, (_v+_h)/4, _h); _v += _h
# The joiner's sheet, 2 metres square, bottom to top. Strips run the whole width; the panels stand four abreast over them.
JOIN = {}; _v = 0.
for _k, _h in (('jplain', .50), ('jfret', .16), ('jteal', .10), ('jstep', .12), ('jlash', .10), ('jstrap', .08), ('jdrawer', .24)): JOIN[_k] = (_v/2, (_v+_h)/2, _h); _v += _h
PANEL = {k: (i/4, .65, (i+1)/4, 1.) for i, k in enumerate(('arch', 'twin', 'lattice', 'square'))}          # .5 wide, .7 high
CLOTH = dict(rug=(0, .5, 1, 1), hanging=(0, 0, .325, .5), stripe=(.325, 0, .625, .5), wine=(.625, 0, .75, .5), ochre=(.75, 0, .875, .5), linen=(.875, 0, 1, .5))
# Cells of the lit window sheet (u0, v0, u1, v1).
GLOW = dict(amber=(0, 0, .5, .5), lattice=(.5, 0, 1, .5), grille=(0, .5, .5, 1), louvre=(.5, .5, 1, 1))


def lin(a): a = np.asarray(a, 'f4'); return np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a*12.92, 1.055*a**(1/2.4)-.055)


def fetch(asset):
    RAW.mkdir(parents=True, exist_ok=True)
    for kind in ('diff', 'nor_gl', 'arm'):
        p = RAW/f'{asset}_{kind}.jpg'
        if p.exists(): continue
        u = f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/{asset}/{asset}_{kind}_2k.jpg'
        q = urllib.request.Request(u, headers={'User-Agent': 'texture-fetch'}); d = urllib.request.urlopen(q, timeout=120).read(); Image.open(io.BytesIO(d)).verify(); p.write_bytes(d)


def photo(asset, turn=0):
    """Linear colour, normal xy, roughness, occlusion of a CC0 photograph."""
    r = lambda k: np.rot90(np.asarray(Image.open(RAW/f'{asset}_{k}.jpg').convert('RGB').resize((N, N), Image.LANCZOS), 'f4')/255, turn)
    c, n, a = lin(r('diff')), r('nor_gl')[..., :2]*2-1, r('arm')
    for _ in range(turn % 4): n = np.stack([-n[..., 1], n[..., 0]], -1)
    return c, n, a[..., 1], a[..., 0]


def recolour(c, to, chroma=.35, contrast=1., flat=0):
    """The photograph's light and dark in our colour. flat evens out slow drift so repeats do not show."""
    l = c.mean(-1); base = gaussian_filter(l, flat, mode='wrap') if flat else l.mean()
    k = np.clip(l/np.maximum(base, .01), .5, 2.)**contrast; tone = (c/np.maximum(l[..., None], .01)); tone = tone/tone.mean((0, 1)); tone = 1+(tone-1)*chroma
    return np.asarray(to)*k[..., None]*tone


def noise(seed, cells, octaves=4):
    """Tiling fractal noise in -1..1."""
    r = np.random.default_rng(seed); out = np.zeros((N, N), 'f4'); a = 1.
    for o in range(octaves):
        n = min(cells*2**o, N); g = r.standard_normal((n, n)); g = np.pad(g, 2, 'wrap'); t = (np.arange(N)+.5)*n/N+1.5
        y, x = np.meshgrid(t, t, indexing='ij'); out += a*map_coordinates(g, [y, x], order=3 if n < 256 else 1, prefilter=n < 256); a *= .55
    return out/np.abs(out).max()


def slopes(h, metres, period=4.):
    """Normal xy of a height field in metres. Rows run top to bottom."""
    k = N/period*metres; dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))/2*k; dy = (np.roll(h, 1, 0)-np.roll(h, -1, 0))/2*k
    return np.stack([-dx, -dy], -1)


def cavity(h, r=6): return h-gaussian_filter(h, r, mode='wrap')


def save(name, c, n, shine):
    z = 1/np.sqrt(1+(n**2).sum(-1)); v = np.stack([n[..., 0]*z, n[..., 1]*z, z], -1)
    Image.fromarray((srgb(c)*255+.5).astype('u1')).save(MAPS/(name+'.png'), compress_level=1)
    Image.fromarray(np.dstack(((v*.5+.5)*255+.5, np.broadcast_to(np.clip(shine, 0, 1), (N, N))*255)).astype('u1')).save(MAPS/(name+'_n.png'), compress_level=1)


def tan(n): return n/np.sqrt(np.maximum(1-(n**2).sum(-1, keepdims=True), .05))


# ---------------------------------------------------------------- plain surfaces
def wash(col, crack=.8, seed=1, base='grey_plaster_03', patch=(.40, .30, .19)):
    c, n, r, _ = photo(base); q, m, *_ = photo('yellow_plaster_02'); d = q.mean(-1); d = d/gaussian_filter(d, 24, mode='wrap'); cr = np.clip((.80-d)*4, 0, 1)
    keep = np.clip(noise(seed, 3, 3)*3-.2, 0, 1); cr = cr*keep; c = recolour(c, col, .3, 1.1, 200)
    worn = np.clip(noise(seed+1, 4, 6)*5-1.9, 0, 1); drift = 1+.10*noise(seed+2, 2, 5)
    c = c*drift[..., None]; c = c*(1-worn[..., None])+np.asarray(patch)*(1+.25*noise(seed+3, 64, 3))[..., None]*worn[..., None]; c = c*(1-.62*crack*cr[..., None])
    n = tan(n)*.9+slopes(-gaussian_filter(worn, 1.5, mode='wrap'), .004)+slopes(-gaussian_filter(cr, 1, mode='wrap'), .003)*crack
    return c, n, .30-.15*r-.1*worn


def even(c, low=.80, blur=1.2):
    """Lifts the few dark marks of a photograph, which an eye would find again four metres on."""
    g = gaussian_filter(c.mean(-1)/c.mean(), blur, mode='wrap'); return c*(np.maximum(g, low+.25*(g-low))/np.maximum(g, 1e-3))[..., None]


def lime():
    """Limewash brushed over lime plaster, from the shared recipe. Stains are not in it: they have a place, so walls() lays them in vertex colour."""
    timber(); from sheets import plaster
    c, h, s, m = plaster.plaster(plaster.Plaster(depth=.27, under=(196, 172, 138), flaked=0, fallen=0, mends=0., runs=0, damp=0, cracks=0., trowel=.35, brush=.12, wave=.004, drift=.05, relief=.0006, grain='white_plaster_rough_01', seed=4))
    low = gaussian_filter(c.mean(-1), 90, mode='wrap'); c = c*(c.mean()/low)[..., None]**.5; c = even(c)
    return c*np.array((.72, .625, .48))/c.mean((0, 1)), slopes(h, 1., m), s*2.2


def ochre(): return wash((.50, .30, .125), .9, 11, 'patterned_clay_plaster', (.55, .44, .29))


def block():
    # Large smooth stones with thin pale joints, each hollowed a little at its face: indoor masonry, unweathered.
    c, n, r, _ = photo('grey_plaster_03'); e, m, *_ = photo('beige_wall_002'); h, ids, D = courses([(v, 1.6) for v in (.72, .60, .70, .64, .74, .60)], 23, .01, jitter=.5); R = np.random.default_rng(23)
    tone = R.uniform(.91, 1.07, ids.max()+1)[ids]; hue = R.uniform(-.05, .05, ids.max()+1)[ids]; h = np.clip((D+noise(27, 40, 4)*.004)/.011-.3, 0, 1); chip = np.clip(noise(28, 20, 5)*4-2.5+np.clip(1-D/.05, 0, 1)*1.7, 0, 1); h = h*(1-.5*chip); pad = np.clip((D-.05)/.03, 0, 1)
    q = recolour(c, (.60, .49, .345), .3, .9, 200)*recolour(e, (1, 1, 1), .15, .35, 60)*tone[..., None]*(1+hue[..., None]*np.array([1, 0, -1.]))*(1+.07*noise(29, 3, 5))[..., None]; q *= (.62+.38*np.clip(h*1.2, 0, 1))[..., None]
    return q, tan(n)*.6+tan(m)*.3+slopes(gaussian_filter(h, 1.4, mode='wrap'), .008)-slopes(gaussian_filter(pad, 2, mode='wrap'), .003), .46-.15*r-.2*(1-h)


def courses(rows, seed, joint=.012, period=4., jitter=.35):
    """Masonry: (height 0..1, stone id, distance to the joint in metres), rows [(height m, mean length m)]."""
    r = np.random.default_rng(seed); y = (np.arange(N)+.5)/N*period; x = y.copy(); h = np.zeros((N, N), 'f4'); ids = np.zeros((N, N), int); D = np.zeros((N, N), 'f4'); top = 0; k = 0
    for ht, ln in rows:
        a = (y >= top) & (y < top+ht); m = max(2, round(period/ln)); cut = np.sort((np.arange(m)+r.uniform(-jitter, jitter, m)/2+r.random())*period/m % period)
        j = np.searchsorted(cut, x) % m; lo, hi = cut[j-1], cut[j]; dx = np.minimum((x-lo) % period, (hi-x) % period); dy = np.minimum(y[a]-top, top+ht-y[a])
        D[a] = np.minimum(dx[None], dy[:, None]); ids[a] = k+j; k += m; top += ht
    h = np.clip(D/joint-.35, 0, 1); return h, ids, D


def dressed():
    """Thorn's warm cut stone, from the shared recipe: fine joints, faces combed on the slant, a little difference from block to block."""
    timber(); from sheets import masonry
    c, h, s, m = masonry.stone(masonry.Stone(base=(190, 172, 142), pale=(212, 198, 170), joint=(158, 140, 112), depth=.42, others=(((178, 156, 122), .3),), grain='rock_01', high=(.34, .52), long=(.6, 1.3), gap=.007, deep=.005, proud=.003, tilt=.0015, rough=.0018, corner=.012, crooked=.004, tool='none', chips=.45, pits=.5, vary=.75, flush=.45, seed=5), N)
    c = np.clip(c, .004, 1); return c*np.array((.475, .39, .277))/c.mean((0, 1)), slopes(h, 1., m)[..., :2], s


def basalt():
    """The old city's dark stone, from the shared recipe: long blocks dressed with a stone hammer, one kind of stone, damp in the joints."""
    timber(); from sheets import masonry
    c, h, s, m = masonry.stone(masonry.Stone(base=(92, 92, 88), pale=(128, 126, 118), joint=(74, 71, 64), depth=.6, flush=.35, others=(((98, 92, 82), .15),), grain='rock_08', high=(.48, .70), long=(.8, 1.7), gap=.009, deep=.012, proud=.004, rough=.0022, corner=.04, tool='peck', chips=.6, moss=.12, vary=.5, runs=.15, seed=15), N)
    c = np.clip(c, .004, 1); return c*np.array((.150, .150, .140))/c.mean((0, 1)), slopes(h, 1., m)[..., :2], s


def rubble():
    """The keep's walls: field stone in lime mortar, from the shared recipe, warmed and quietened."""
    timber(); from sheets import stone
    c, h, s, m = stone.rubble(311); c = np.clip(c, .004, 1); c = c.mean((0, 1))*(c/c.mean((0, 1)))**.75; return c*np.array((.30, .27, .225))/c.mean((0, 1)), slopes(h, 1., m), s


def flag():
    """Worn irregular flags; small teal glazed stones let in where flags meet."""
    c, n, r, ao = photo('stone_pathway'); q = recolour(c, (.34, .265, .18), .45, .95, 260); d = tan(n)*.85; s = .55-.35*r; R = np.random.default_rng(4)
    y, x = np.mgrid[0:N, 0:N].astype('f4'); h = np.zeros((N, N), 'f4')
    for i in range(4):
        for j in range(4):
            cx, cy = (i+.5+(j % 2)*.5+R.uniform(-.12, .12))*N/4, (j+.5+R.uniform(-.12, .12))*N/4; a = R.uniform(-.25, .25); u, v = (x-cx+N/2) % N-N/2, (y-cy+N/2) % N-N/2
            u, v = u*math.cos(a)+v*math.sin(a), v*math.cos(a)-u*math.sin(a); k = 30*R.uniform(.85, 1.2)-(np.abs(u)*.75+np.abs(v)); h = np.maximum(h, np.clip(k/5, -1, 1))*1.
            m = np.clip(k/3, 0, 1)[..., None]; rim = (np.clip((k+7)/3, 0, 1)*(1-np.clip(k/3, 0, 1)))[..., None]
            t = np.array([.025, .15, .135])*R.uniform(.8, 1.35)*(1+.35*noise(33, 64, 3))[..., None]; q = q*(1-m)*(1-.7*rim)+t*m; d = d*(1-.8*m); s = s*(1-m[..., 0])+.95*m[..., 0]
    return q, d+slopes(gaussian_filter(np.clip(h, 0, 1), 1.5, mode='wrap'), .004), s


def redtile():
    c, n, r, ao = photo('brown_floor_tiles'); return recolour(c, (.31, .15, .075), .5, 1.15, 0)*(1+.2*noise(41, 5, 5))[..., None], tan(n), .6-.4*r


def timber(**look):
    """The shared timber (kits/core/sheets/wood.py) in Thorn's own colour: warm, oiled, adzed, darkened by lamp smoke."""
    core = str(Path(__file__).resolve().parents[3]/'kits/core'); sys.path[:0] = [] if core in sys.path else [core]
    from sheets import wood
    return wood, wood.Wood(base=(134, 98, 66), grey=.03, smoke=.06, wear=.5, checks=.5, knots=3.5, rings=118., tool='adze', seed=7, **look)
def grain(q, turn, lift=1.):
    c, h, s = q; low = gaussian_filter(c.mean(-1), 70, mode='wrap'); c = c*(c.mean()/low)[..., None]**.65*np.array((1.22, 1.12, 1.02)); c = c.mean((0, 1))*(c/c.mean((0, 1)))**.78          # big patches flattened, so no mark repeats
    if turn: c, h, s = c.transpose(1, 0, 2)[::-1], h.T[::-1], s.T[::-1]
    return c, slopes(h, lift, 2.), s
def pale(q): return (np.clip(q[0]*np.array((1., 1.75, 2.9)), 0, 1), *q[1:])
def boards():
    """Eight boards side by side, each from its own place in the log, grain up the sheet."""
    wood, look = timber(); return pale(grain(wood.timber(look, N, 2., {f'board{i}': .25 for i in range(8)})[:3], True))
def beam(): wood, look = timber(); c, h, s = wood.log(look, N, 2.); return pale(grain((np.clip(c/255, .004, 1)**2.2, h, s), False, .0016))
def weave(): c, n, r, ao = photo('bamboo_wall_02'); return recolour(c, (.40, .26, .115), .5, 1.1, 300)*(.6+.4*ao)[..., None]*(1+.18*noise(61, 4, 5))[..., None], tan(n)*1.1, .3-.15*r
def reeds(): c, n, r, ao = photo('bamboo_wall'); return recolour(c, (.34, .225, .10), .5, 1.05, 300)*(.55+.45*ao)[..., None], tan(n)*1.1, .3-.15*r
def thatch(): c, n, r, ao = photo('thatch_roof_angled'); return recolour(c, (.27, .18, .075), .2, 1.0, 200)*(.5+.5*ao)[..., None], tan(n)*1.1, .12
def clay():
    c, n, r, _ = photo('clay_floor_001'); s = np.clip(noise(71, 3, 5)*2, -1, 1); return recolour(c, (.37, .175, .085), .3, 1.6, 200)*(1+.22*s)[..., None], tan(n)*1.3+slopes(noise(72, 20, 5), .006, 3.), .22-.1*r


def bronze():
    """Lamps, grilles and hinges: the shared hammered bronze, darkened by lamp smoke, bright where it is handled, no green indoors."""
    timber(); from sheets import metal
    c, h, g, m = metal.metal(metal.of(metal.BRONZE, base=(124, 84, 44), rub=.42, skinned=.5, seed=6), N, 2.); return c, slopes(h, 1., m), g


def dome():
    """One rib-to-rib panel of the night vault: dark blue, gilt lines and constellations. v runs from spring to crown."""
    c, n, *_ = photo('grey_plaster_03'); S = 4; img = Image.new('L', (N, N), 0)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img); P = lambda u, v: (u*N, (1-v)*N); R = np.random.default_rng(12)
    def line(pts, w): d.line([P(*p) for p in pts], fill=255, width=w, joint='curve')
    t = np.linspace(0, 1, 60)
    for m in (0, 1):      # two stacked pointed fields, and a star road up the middle
        for s in (-1, 1): line([(.5+s*(.44-.12*m)*(1-q**1.8), .03+.33*m+.42*q) for q in t], 9 if m == 0 else 6)
    line([(.5, .40), (.5, .97)], 5)
    for v, r in ((.45, .05), (.56, .034), (.66, .05), (.76, .03), (.86, .022)):
        for g, w in ((r, 7), (r*.62, 4)): d.ellipse([*P(.5-g*2, v+g*.6), *P(.5+g*2, v-g*.6)], outline=255, width=w)
    for s in (-1, 1): line([(.5+s*(.06+.40*q), .97-.62*q-.12*math.sin(q*3.1)) for q in t], 4); line([(.5+s*(.47), .02+.9*q) for q in t], 5)
    pts = R.uniform([.08, .06], [.92, .95], (70, 2))
    for u, v in pts:
        r = R.choice([5, 7, 9, 15], p=[.4, .35, .2, .05]); x, y = P(u, v); w = r*.28
        for a in np.arange(0, math.tau, math.pi/2): d.polygon([(x+math.cos(a)*r*1.6, y+math.sin(a)*r), (x+math.cos(a+1.57)*w, y+math.sin(a+1.57)*w), (x-math.cos(a+1.57)*w, y-math.sin(a+1.57)*w)], fill=255)
    g = np.asarray(img, 'f4')/255; wear = np.clip(1.25-np.clip(noise(91, 20, 5)*2.6-.2, 0, 1), 0, 1); g = gaussian_filter(g, .8)*wear
    q = recolour(c, (.018, .032, .090), .2, 1.6, 200)*(1+.35*noise(92, 4, 6))[..., None]; pale = np.clip(noise(93, 5, 6)*4-2.2, 0, 1)[..., None]*.5; q = q*(1-pale)+np.array([.12, .13, .17])*pale
    q = q*(1-g[..., None])+np.array([.62, .37, .095])*g[..., None]; return q, tan(n)*.7+slopes(g, .0015, 3.), .25+.7*g


# ---------------------------------------------------------------- the drawn trims
def key(w, h, unit, kind='fret'):
    """Step-fret and meander as a height strip, periodic in x. unit is one figure's width in pixels."""
    k = max(1, round(w/unit)); u = w/k; g = 10                                    # a figure is ten cells wide, eight high
    if kind == 'fret':
        art = ['..........', '#########.', '#.......#.', '#.####..#.', '#.#..#..#.', '#.#.....#.', '#.#######.', '#........#'][::-1]
    elif kind == 'step':
        art = ['....##....', '...####...', '..##..##..', '.##.##.##.', '##.####.##', '#.##..##.#', '.##....##.', '##########'][::-1]
    else:
        art = ['##########', '#........#', '#.######.#', '#.#....#.#', '#.#.##.#.#', '#.#.#..#.#', '#.#.####.#', '..#.......'][::-1]
    a = np.array([[c == '#' for c in r] for r in art], 'f4'); x = (np.arange(w)/u % 1*g).astype(int); y = np.clip((np.arange(h)/h*len(art)).astype(int), 0, len(art)-1); return a[y][:, x]


def trim():
    """The strip sheet. Built bottom to top, then flipped, so v runs up."""
    c, n, *_ = photo('grey_plaster_03'); w, m, *_ = photo('rough_wood', 1); st = even(recolour(c, (1, 1, 1), .25, 1.2, 150), .84, 2.); wd = recolour(w, (1, 1, 1), .3, 1.1, 120)
    C = np.zeros((N, N, 3), 'f4'); H = np.zeros((N, N), 'f4'); S = np.full((N, N), .35, 'f4'); D = np.zeros((N, N, 2), 'f4'); grit = noise(101, 90, 4); slow = noise(102, 6, 5); nn, mm = tan(n), tan(m)
    lime, dark, teal, wine, blue, gold, wood = map(np.array, ((.50, .41, .29), (.085, .085, .08), (.035, .17, .15), (.24, .045, .035), (.020, .045, .13), (.62, .37, .095), (.15, .085, .042)))
    def put(name, hgt, col, shine=.35, mat=st, nor=None, amp=1.):
        a, b, _ = TRIM[name]; y0, y1 = round(a*N), round(b*N); s = slice(y0, y1); H[s] = hgt*amp; C[s] = np.broadcast_to(col, (y1-y0, N, 3))*mat[s]*(1+.14*slow[s]+.07*grit[s])[..., None]; S[s] = shine; D[s] = (nn if nor is None else nor)[s]*.6
    def size(name): a, b, _ = TRIM[name]; h = round(b*N)-round(a*N); return h, np.arange(h)[:, None]/h
    mix = lambda t, a, b: a*(1-t[..., None])+b*t[..., None]
    soft = lambda a, r=2.: gaussian_filter(a, (r, r), mode=('nearest', 'wrap'))
    border = lambda h, y, e: ((y < e) | (y > 1-e)).astype('f4')*np.ones((1, N))
    # fret: a carved stone band, the field sunk between two fillets
    h, y = size('fret'); in_ = (y > .2) & (y < .8); f = np.zeros((h, N), 'f4'); q = key(N, int(in_.sum()), 170); f[in_[:, 0]] = q; e = border(h, y, .13); g = soft(np.maximum(f, e), 2.2); put('fret', g, mix(np.clip(g*1.3-.1, 0, 1), lime*.42, lime), .35)
    # inlay: dark step pattern let into pale stone, flush
    h, y = size('inlay'); f = np.zeros((h, N), 'f4'); in_ = (y > .16) & (y < .84); f[in_[:, 0]] = key(N, int(in_.sum()), 128, 'meander'); g = soft(1-f, 1.2); e = border(h, y, .05); put('inlay', .12*g+.1*e, mix(np.maximum(1-f, 0)*(1-e), dark*1.0, lime*.62), .55)
    h, y = size('teal'); f = np.zeros((h, N), 'f4'); in_ = (y > .18) & (y < .82); f[in_[:, 0]] = key(N, int(in_.sum()), 100); e = border(h, y, .10); g = soft(np.maximum(f, e), 1.8); put('teal', g, mix(g, teal*.35, teal*1.25), .6)
    h, y = size('wine'); f = np.zeros((h, N), 'f4'); in_ = (y > .16) & (y < .84); f[in_[:, 0]] = key(N, int(in_.sum()), 160, 'step'); e = border(h, y, .08); g = np.maximum(f*.9, 0); wear = np.clip(noise(103, 30, 5)[:h]*3-1.1, 0, 1); k = mix(g, wine, lime*1.05); k = mix(e, k, wine*1.3); k = mix(wear, k, lime*.8); put('wine', .15*soft(g, 1), k, .3)
    # bluetile: glazed squares with a gilt vine
    h, y = size('bluetile'); x = np.arange(N)[None]/N*4; t = .1; gx, gy = np.minimum(x % t, t-x % t), np.minimum(y*.4 % t, t-y*.4 % t); j = np.clip(np.minimum(gx, gy)/.004-.3, 0, 1); R = np.random.default_rng(5); tone = R.uniform(.55, 1.6, (4, 40))[np.minimum((y*4).astype(int), 3), (x/t).astype(int) % 40]
    v = .5+.26*np.sin(x*math.tau/.8); vine = np.clip(1-np.abs(y-v)/.022, 0, 1); 
    for s in (-1, 1): cx = (x+.2*(s+1)) % .8-.4; r = np.hypot(cx/.4, (y-(.5+s*.17))*1.0); vine = np.maximum(vine, np.clip(1-np.abs(r-.13)/.02, 0, 1)); vine = np.maximum(vine, np.clip((.05-r)/.01, 0, 1))
    e = border(h, y, .07); k = blue*tone[..., None]*(.25+.75*j[..., None]); k = mix(np.clip(np.maximum(vine*1.5, e), 0, 1), k, gold); put('bluetile', .3*j+.5*vine+.6*e, k, .9)
    h, y = size('mould'); p = np.interp(y, [0, .08, .10, .3, .5, .56, .6, .78, .84, .88, 1], [.2, .2, .55, 1, .62, .55, .15, .5, .8, 1, 1])*np.ones((1, N)); jt = np.clip(np.minimum(x % 1., 1-x % 1.)/.006, 0, 1); g = p*(.75+.25*jt); put('mould', g, mix(np.clip(p*.8+.2, 0, 1)*(.6+.4*jt), lime*.45, lime*1.05), .35, amp=2.2)
    h, y = size('carved'); f = np.zeros((h, N), 'f4'); in_ = (y > .2) & (y < .8); f[in_[:, 0]] = key(N, int(in_.sum()), 128, 'step'); e = border(h, y, .12); g = soft(np.maximum(f, e), 1.1); put('carved', g, mix(g, wood*.30, wood*1.45), .35, wd, mm, 1.3)
    h, y = size('gilt'); p = np.sqrt(np.clip(1-(2*y-1)**2, 0, 1))*np.ones((1, N)); wear = np.clip(noise(104, 40, 5)[:h]*3-1.3, 0, 1); put('gilt', p, mix(wear, gold*np.ones((h, N, 1)), lime*.5), .95)
    # voussoir: arch stones end to end
    h, y = size('voussoir'); R = np.random.default_rng(8); k = 13; cut = np.sort((np.arange(k)+R.uniform(-.12, .12, k))*4/k % 4); i = np.searchsorted(cut, x[0]) % k; dx = np.minimum((x[0]-cut[i-1]) % 4, (cut[i]-x[0]) % 4); d = np.minimum(dx[None], np.minimum(y, 1-y)*.35+.004); g = np.clip(d/.012-.2, 0, 1); tone = R.uniform(.82, 1.12, k)[i][None, :, None]; put('voussoir', g, mix(g, lime*.68, lime)*tone, .35)
    h, y = size('nosing'); R = np.random.default_rng(9); k = 6; cut = np.sort((np.arange(k)+R.uniform(-.2, .2, k))*4/k % 4); i = np.searchsorted(cut, x[0]) % k; dx = np.minimum((x[0]-cut[i-1]) % 4, (cut[i]-x[0]) % 4); g = np.clip(dx[None]/.010, 0, 1)*np.interp(y, [0, .72, .76, .94, 1], [.6, .6, 1, 1, .7]); wear = np.interp(y, [0, .7, .9, 1], [.55, .72, 1.05, 1.15]); put('nosing', g, lime*(wear*(.5+.5*np.clip(dx/.01, 0, 1))[None])[..., None], .45)
    # glyph: Tsonac stones, squares within squares and a waterline, teal in the cuts
    h, y = size('glyph'); X = x % .5-.25; Y = (y-.5)*.5; r = np.maximum(np.abs(X), np.abs(Y)); cut = np.maximum.reduce([np.clip(1-np.abs(r-v)/.010, 0, 1) for v in (.19, .125, .06)]); alt = ((x/.5).astype(int) % 2 == 1); wave = np.clip(1-np.abs(Y-.05*np.sign(np.sin(x*math.tau/.125)))/.012, 0, 1)*(r < .16); wave2 = np.clip(1-np.abs(Y+.09)/.01, 0, 1)*(r < .16); cut2 = np.maximum.reduce([np.clip(1-np.abs(r-.19)/.010, 0, 1), wave, wave2]); cut = np.where(alt, cut2, cut); jt = np.clip(np.minimum(x % .5, .5-x % .5)/.008, 0, 1); g = jt*(1-.8*cut); put('glyph', g, mix(cut*np.clip(noise(105, 14, 4)[:h]+.65, 0, 1), dark*1.3*np.ones((h, N, 1))*(.4+.6*jt[..., None]), teal*1.1), .55, amp=1.2)
    h, y = size('strap'); X = (x % .25)-.125; riv = np.sqrt(np.clip(1-(X**2+((y-.5)*.15)**2)/.018**2, 0, 1)); e = border(h, y, .1); g = np.maximum(riv, .4*e); put('strap', g, mix(np.clip(g, 0, 1), np.array([.12, .075, .035]), np.array([.36, .21, .075])), .8)
    h, y = size('lash'); s = (y*3.5+x*4) % 1; g = np.sqrt(np.clip(1-(2*s-1)**2, 0, 1)); st2 = np.sin((x*90-y*14)*math.tau/3)*.15; put('lash', g+st2, mix(np.clip(g, 0, 1), np.array([.06, .042, .02]), np.array([.30, .215, .11])), .1)
    h, y = size('plain'); put('plain', np.ones((h, N)), lime*np.ones((h, N, 1)), .3)
    H = soft(H, .8); C *= (1-.35*np.clip(-cavity(H, 7)*1.5, 0, 1)+.25*np.clip(cavity(H, 5), 0, 1))[..., None]; dx = (np.roll(H, -1, 1)-np.roll(H, 1, 1))/2; dy = np.zeros_like(H); dy[1:-1] = (H[2:]-H[:-2])/2; k = .012*N/4; nrm = np.stack([-dx*k, -dy*k], -1)+D
    return C[::-1], nrm[::-1], S[::-1]


def joiner():
    """Thorn's furniture wood: the shared log, oiled dark, with the joiner's carving, teal inlay, bronze straps, cord and drawer fronts cut into it."""
    from PIL import ImageDraw
    c, n, s = beam(); c = c.transpose(0, 1, 2); l = c.mean(-1); C = np.array((.112, .044, .022))*(np.clip(l/l.mean(), .45, 2.2)**.85)[..., None]; D = n*.55; S = np.full((N, N), .52, 'f4')
    if np.abs(np.diff(l, axis=1)).mean() > np.abs(np.diff(l, axis=0)).mean(): C = C.transpose(1, 0, 2)[::-1]; D = np.stack([-D[..., 1].T[::-1], D[..., 0].T[::-1]], -1)          # grain lies along the strips
    C, D = C[::-1].copy(), D[::-1].copy()*np.array([1, 1.]); H = np.zeros((N, N), 'f4'); teal, gold, brass, cord = map(np.array, ((.03, .19, .165), (.50, .30, .085), (.20, .105, .040), (.26, .18, .09))); wear = np.clip(noise(201, 30, 5)*3-1.2, 0, 1)
    rows = lambda k: slice(round(JOIN[k][0]*N), round(JOIN[k][1]*N)); soft = lambda a, r=1.6: gaussian_filter(a, (r, r), mode=('nearest', 'wrap'))
    def lay(where, g, col=None, m=None, shine=None, sunk=.45):
        H[where] = g; k = np.clip(g, 0, 1)[..., None]; C[where] = C[where]*(sunk+(1.12-sunk)*k)
        if col is not None: m = np.clip(m, 0, 1)[..., None]; C[where] = C[where]*(1-m)+col*m*(.75+.35*k)
        if shine is not None: S[where] = np.where(m[..., 0] > .5, shine, S[where])
    def band(k, art, unit, e, inn): a = rows(k); h = a.stop-a.start; y = np.arange(h)[:, None]/h; i = ((y > inn) & (y < 1-inn))[:, 0]; f = np.zeros((h, N), 'f4'); f[i] = key(N, int(i.sum()), unit, art); b = ((y < e) | (y > 1-e))*np.ones((1, N), 'f4'); return a, y, f, b
    a, y, f, b = band('jfret', 'fret', 128, .10, .18); lay(a, soft(np.maximum(f, b)))
    a, y, f, b = band('jteal', 'fret', 80, .12, .2); m = (1-np.maximum(f, b))*((y > .12) & (y < .88)); lay(a, soft(.35+.65*np.maximum(f, b), 1.), teal*(1+.3*noise(202, 60, 3)[a])[..., None], soft(m, .8), .95, .9)
    a, y, f, b = band('jstep', 'step', 102, .10, .16); lay(a, soft(np.maximum(f, b)))
    a = rows('jlash'); h = a.stop-a.start; y = np.arange(h)[:, None]/h; x = np.arange(N)[None]/N; t = (y*5+x*8) % 1; g = np.sqrt(np.clip(1-(2*t-1)**2, 0, 1))+.12*np.sin((x*180-y*20)*math.tau); lay(a, g, cord*(1+.25*noise(203, 90, 3)[a])[..., None], np.ones((h, N)), .1, .3)
    a = rows('jstrap'); h = a.stop-a.start; y = np.arange(h)[:, None]/h; X = (x*2 % .125)-.0625; riv = np.sqrt(np.clip(1-(X**2+((y-.5)*.08)**2)/.011**2, 0, 1)); g = np.maximum(.35+.25*((y < .1) | (y > .9)), .4+.6*riv); lay(a, g*np.ones((h, N)), brass*(1-.45*wear[a])[..., None], np.ones((h, N)), .92, .6)
    a = rows('jdrawer'); h = a.stop-a.start; y = np.arange(h)[:, None]/h*.24; X = (x*2) % .25; d = np.minimum(np.minimum(X, .25-X), np.minimum(y, .24-y)); g = np.interp(d, [0, .008, .011, .030, .036, .05], [.35, .35, 0, .8, .8, 1.]); r = np.hypot(X-.125, y-.105); ring = np.clip(1-np.abs(r-.024)/.0055, 0, 1); knob = np.clip(1-np.hypot(X-.125, y-.133)/.012, 0, 1)**.5; pull = np.maximum(ring, knob); lay(a, np.maximum(g, pull*1.4), brass, pull*3, .95, .4)
    for name, (u0, v0, u1, v1) in PANEL.items():
        w, h = round((u1-u0)*N), N-round(v0*N); q = 2; im = Image.new('F', (w*q, h*q), 1.); d = ImageDraw.Draw(im); col = Image.new('L', (w*q, h*q), 0); cd = ImageDraw.Draw(col); px = lambda x, y: (x/.5*w*q, y/.7*h*q)
        def shape(P, v, on=d): on.polygon([px(*p) for p in P], fill=v)
        def pointed(cx, y0, hw, top): t = np.linspace(0, 1, 14); spr = y0+(top-y0)*.52; R = [(cx+hw*(1-t_**1.9), spr+(top-spr)*t_) for t_ in t]; return [(cx-hw, y0), (cx+hw, y0)]+R+[(2*cx-x_, y_) for x_, y_ in R[::-1]]
        if name in ('arch', 'twin'):
            shape([(.03, .03), (.47, .03), (.47, .67), (.03, .67)], .55)
            for cx, hw in (((.25, .165),) if name == 'arch' else ((.145, .092), (.355, .092))): shape(pointed(cx, .06, hw+.022, .62), 1.); shape(pointed(cx, .075, hw, .59), .12); shape(pointed(cx, .10, hw-.022, .55), .5)
            if name == 'arch':
                for s_ in (-1, 1):
                    for i in range(4): e = .25+s_*(.205-.0*i); shape([(e-s_*.0, .64-i*.034), (e-s_*(.115-.03*i), .64-i*.034), (e-s_*(.115-.03*i), .618-i*.034), (e, .618-i*.034)], .95)
                shape([(.25, .30), (.285, .345), (.25, .39), (.215, .345)], .95); shape([(.25, .31), (.276, .345), (.25, .38), (.224, .345)], 255, cd)
        elif name == 'lattice':
            shape([(.03, .03), (.47, .03), (.47, .67), (.03, .67)], 0.)
            for i in range(-12, 24):
                for s_ in (-1, 1): x0 = i*.07; d.line([px(x0, .03), px(x0+s_*.64*.62, .67)], fill=.8, width=round(.013/.5*w*q))
            d.rectangle([*px(0, 0), *px(.5, .03)], fill=1.); d.rectangle([*px(0, .67), *px(.5, .7)], fill=1.); d.rectangle([*px(0, 0), *px(.03, .7)], fill=1.); d.rectangle([*px(.47, 0), *px(.5, .7)], fill=1.)
        else:
            for i, v in enumerate((.35, .95, .3, 1., .35, .9)): e = .03+.034*i; g_ = .02*i; shape([(e+g_, e), (.5-e-g_, e), (.5-e-g_, e+g_), (.5-e, e+g_), (.5-e, .7-e-g_), (.5-e-g_, .7-e-g_), (.5-e-g_, .7-e), (e+g_, .7-e), (e+g_, .7-e-g_), (e, .7-e-g_), (e, e+g_), (e+g_, e+g_)], v)
            shape([(.25, .30), (.285, .35), (.25, .40), (.215, .35)], 255, cd)
        g = np.asarray(im.resize((w, h), Image.BOX)); m = np.asarray(col.resize((w, h), Image.BOX), 'f4')/255; at = (slice(N-h, N), slice(round(u0*N), round(u0*N)+w)); lay(at, gaussian_filter(g, 1.6), teal, m, .95, .12 if name == 'lattice' else .4)
    C *= (1-.4*np.clip(-cavity(H, 8)*1.4, 0, 1)+.45*np.clip(cavity(H, 5), 0, 1)*(1+wear))[..., None]
    n = D+slopes(H[::-1], .0045, 2.)[::-1]*np.array([1, 1.]); return np.clip(C, 0, 1)[::-1], n[::-1], S[::-1]


def cloth():
    """Thorn's weaving: a rug with a step-fret border, a wall hanging, a striped blanket, and plain wine, ochre and undyed cloth."""
    wine, ochre, teal, pale, dark = map(np.array, ((.115, .019, .022), (.30, .150, .042), (.022, .082, .080), (.40, .32, .21), (.036, .016, .016))); C = np.zeros((N, N, 3), 'f4'); y, x = np.mgrid[0:N, 0:N].astype('f4')/N*2
    def region(k): u0, v0, u1, v1 = CLOTH[k]; return slice(round(v0*N), round(v1*N)), slice(round(u0*N), round(u1*N))
    def put(k, art): a = region(k); h, w = a[0].stop-a[0].start, a[1].stop-a[1].start; v, u = np.mgrid[0:h, 0:w].astype('f4')/N*2; C[a] = art(u, v, w/N*2, h/N*2)
    def frame(u, v, W, H, body, lines):
        out = body.copy(); d = np.minimum(np.minimum(u, W-u), np.minimum(v, H-v)); along = np.where(np.minimum(u, W-u) < np.minimum(v, H-v), v, u)
        for d0, d1, ground, figure, kind in lines:
            m = (d >= d0) & (d < d1); out[m] = ground
            if kind:
                art = key(1000, 80, 100, kind); un = (d1-d0)*1.25; i = np.clip(((d-d0)/(d1-d0)*80).astype(int), 0, 79); j = ((along/un % 1)*100).astype(int); f = art[i, j] > 0; out[m & f] = figure
        return out
    def lozenges(u, v, cu, cv, r, cols, st=.028):
        out = np.full(u.shape+(3,), -1., 'f4'); q = (np.floor(np.abs(u-cu)/st)+np.floor(np.abs(v-cv)/st))*st
        for i, k in enumerate(cols): out[q < r*(1-i/len(cols))] = k
        return out
    def over(a, b): m = b[..., :1] >= 0; return np.where(m, b, a)
    def rug(u, v, W, H):
        b = np.broadcast_to(wine, u.shape+(3,)).copy(); b[(np.floor(u/.05)+np.floor(v/.05)) % 7 == 0] = wine*1.35
        for i, cu in enumerate((.42, 1., 1.58)): b = over(b, lozenges(u, v, cu, .5, .30 if i == 1 else .24, (ochre, dark, teal*1.3, wine*1.5, pale) if i == 1 else (teal*1.2, dark, ochre, wine, pale)))
        for cu in (.71, 1.29):
            for cv in (.24, .76): b = over(b, lozenges(u, v, cu, cv, .09, (ochre*.9, wine*.7)))
        return frame(u, v, W, H, b, ((0, .03, dark, None, None), (.03, .13, ochre, wine*.8, 'fret'), (.13, .15, dark, None, None), (.15, .18, teal, None, None)))
    def hanging(u, v, W, H):
        b = np.broadcast_to(wine*.9, u.shape+(3,)).copy(); b = over(b, lozenges(u, v, W/2, .56, .27, (ochre, dark, wine*1.4, teal*1.2, pale), .022)); b = over(b, lozenges(u, v, W/2, .20, .10, (teal, ochre), .022)); b = over(b, lozenges(u, v, W/2, .86, .09, (teal, ochre), .022)); return frame(u, v, W, H, b, ((0, .02, dark, None, None), (.02, .10, dark*1.2, ochre, 'fret'), (.10, .115, ochre, None, None)))
    def stripe(u, v, W, H):
        b = np.broadcast_to(wine*1.05, u.shape+(3,)).copy()
        for a0, a1, k in ((.06, .10, ochre), (.105, .115, pale), (.20, .36, ochre*.85), (.44, .46, teal*1.2), (.47, .49, pale), (.50, .52, teal*1.2), (.62, .78, ochre*.85), (.86, .87, pale), (.88, .93, ochre)): b[(v >= a0) & (v < a1)] = k
        z = (np.abs((u/.05) % 1-.5)*.05*1.6); 
        for v0 in (.28, .70): b[np.abs(v-v0-z+.02) < .010] = wine; b[np.abs(v-v0-z-.02) < .008] = dark
        return b
    put('rug', rug); put('hanging', hanging); put('stripe', stripe)
    for k, q in (('wine', wine), ('ochre', ochre), ('linen', pale)): put(k, lambda u, v, W, H, q=q: np.broadcast_to(q*1.05, u.shape+(3,)).copy())
    a, b = x/.0085, y/.0085; over_ = (np.floor(a)+np.floor(b)) % 2; warp, weft = np.sqrt(np.clip(1-(2*(a % 1)-1)**2, 0, 1)), np.sqrt(np.clip(1-(2*(b % 1)-1)**2, 0, 1)); H = np.where(over_ > 0, warp, weft); slub = noise(211, 50, 4); fade = np.clip(noise(212, 4, 5)*2, -1, 1); worn = np.clip(noise(213, 10, 6)*3-1.4, 0, 1)
    C = gaussian_filter(C, (1.3, 1.3, 0)); C = C*(.62+.42*H+.12*slub+.16*fade)[..., None]; C = C*(1-.25*worn[..., None])+.25*worn[..., None]*C.mean(-1, keepdims=True)*np.array((1.3, 1.1, .85))
    H = H+.8*noise(214, 24, 4); return np.clip(C, 0, 1)[::-1], slopes(H[::-1], .0012, 2.), np.full((N, N), .06, 'f4')


def glass(name='glass', tone=(1., 1., 1.)):
    """Windows as seen from inside by day: warm glass and light behind bars."""
    y, x = np.mgrid[0:N, 0:N].astype('f4'); u, v = x/N*2 % 1, y/N*2 % 1; cx, cy = x < N/2, y >= N/2; out = np.zeros((N, N, 3), 'f4'); H = np.zeros((N, N), 'f4'); sky = np.clip(.75+.35*(1-v)+.35*noise(111, 5, 4), .3, 1.4)
    def lat(k, w, aspect=1.6): a, b = (u*k+v*k*aspect) % 1, (u*k-v*k*aspect) % 1; return np.clip((w-np.minimum(np.minimum(a, 1-a), np.minimum(b, 1-b)))/.03, 0, 1), np.floor(u*k+v*k*aspect)*7+np.floor(u*k-v*k*aspect)*13
    b1, i1 = lat(5, .06); R = np.random.default_rng(2); t = R.uniform(.55, 1.25, 97)[(i1.astype(int)) % 97]; amber = np.array([1., .50, .12])*(sky*t)[..., None]
    b2, _ = lat(7, .16); day = np.array([1., .86, .62])*sky[..., None]
    g = np.minimum(np.abs((u*4) % 1-.5), np.abs((v*6) % 1-.5)); b3 = np.clip((.07-g)/.02, 0, 1); gl = np.array([.95, .74, .42])*(sky*(1+.25*noise(112, 40, 3)))[..., None]
    s = (v*11) % 1; b4 = np.clip((.70-s)/.05, 0, 1); lv = np.array([1., .83, .55])*sky[..., None]
    for q, bar, col, tone in (((cx & cy), b1, amber, (.05, .035, .02)), ((~cx & cy), b2, day, (.10, .065, .03)), ((cx & ~cy), b3, gl, (.05, .032, .02)), ((~cx & ~cy), b4, lv, (.15, .095, .045))):
        out[q] = (col*(1-bar[..., None])+np.array(tone)*bar[..., None])[q]; H[q] = bar[q]
    out *= np.array(tone, 'f4'); Image.fromarray((srgb(np.clip(out*(H < .5)[..., None], 0, 1))*255).astype('u1')).save(MAPS/f'{name}_g.png', compress_level=1)
    return np.clip(out*.6, 0, 1), slopes(gaussian_filter(H, 1.5), .012, 2.), .5


def lampglass():
    """The panes of our lamps. A sheet of their own, as windows have: the game gives lamp glass and window glass each its own glow."""
    return glass('lampglass', (1., .93, .82))


def build(names=None, force=False):
    MAPS.mkdir(parents=True, exist_ok=True); G = globals(); names = names or list(SKINS)
    need = sorted({a for k in names for a in SOURCE[k].split()})
    with ThreadPoolExecutor(6) as p: list(p.map(fetch, need))
    shared = ''.join(inspect.getsource(G[f]) for f in ('recolour', 'noise', 'slopes', 'even', 'save', 'wash', 'courses', 'key', 'photo'))+str(STRIPS); todo = []
    for k in names:
        h = hashlib.sha1((shared+inspect.getsource(G[k])+(inspect.getsource(timber)+inspect.getsource(grain)+inspect.getsource(pale)+(Path(__file__).resolve().parents[3]/'kits/core/sheets/wood.py').read_text() if k in ('boards', 'beam') else inspect.getsource(timber)+''.join((Path(__file__).resolve().parents[3]/f'kits/core/sheets/{x}.py').read_text() for x in ('field', dict(rubble='stone', lime='masonry', dressed='masonry', basalt='masonry', bronze='metal')[k])) if k in ('lime', 'rubble', 'dressed', 'basalt', 'bronze') else '')).encode()).hexdigest(); p = MAPS/(k+'.key')
        if force or not p.exists() or p.read_text() != h: todo.append((k, h))
    from multiprocessing import Pool
    with Pool(3) as p: p.map(_one, todo)
    return [k for k, _ in todo]


def _one(a):
    k, h = a; save(k, *globals()[k]()); (MAPS/(k+'.key')).write_text(h); print('sheet', k, flush=True)


if __name__ == '__main__':
    build(sys.argv[1:] or None)
