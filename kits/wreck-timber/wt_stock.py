"""The sheets of the wreck-timber kit and the two sets its peoples wear.

    python kits/wreck-timber/wt_stock.py OUT [name ...]        paint the sheets into OUT (a sheet already there is left)

FREE is the freebooters' set: tarred hulls, sails tanned red with a black stripe, iron, lamps at a masthead, a veiled woman at the bow.
KIN is the boat families' set: hulls bleached by salt, bare canvas banded in blue, white floats, a heron at the bow.
A third people takes the same parts with a Set of its own: another hull timber, another row of sail, another figurehead.
"""
from dataclasses import dataclass, field as made, replace
from pathlib import Path
import sys
import numpy as np
HERE = Path(__file__).resolve().parent
if str(HERE.parents[0]/'core') not in sys.path: sys.path.insert(0, str(HERE.parents[0]/'core'))
from lite import craft, wares, mesh  # noqa: E402
from sheets import cloth, fibre, field, glass, metal, moss, net, wood  # noqa: E402
from sheets.masonry import lin  # noqa: E402

TAR, SALT, OAK, FIB, SAIL, IRO, GLA, NAME, NET, WEED, DAY, LAMP = 'WtTar', 'WtSalt', 'WtOak', 'WtFibre', 'WtSail', 'WtIron', 'WtGlass', 'WtName', 'WtNet', 'WtWeed', 'WtDay', 'WtLamp'
CLOTH = cloth.Cloth(cells=dict(canvas=((176, 160, 128), (150, 134, 104), 'straight:plain'), red=((128, 54, 36), (44, 34, 30), 'straight:stripe'), blue=((172, 160, 134), (58, 84, 100), 'straight:band'), tarred=((74, 62, 48), (52, 44, 36), 'straight:plain')), fade=.45, dirt=.45, folds=.45)
mesh.TILE.update({TAR: 2., SALT: 2., OAK: 2., FIB: 2., SAIL: 4., IRO: .5, GLA: 1., NAME: 2., NET: 1., WEED: 1., DAY: 1., LAMP: .5})
_f = 'WreckTimber\\'
LOOKS = {TAR: dict(gloss=55, spec=.5, solid='wood'), SALT: dict(gloss=22, spec=.22, solid='wood'), OAK: dict(gloss=45, spec=.4, solid='wood'), FIB: dict(gloss=16, spec=.2, cutout=True, solid='wood'), SAIL: dict(gloss=12, spec=.12, cutout=True, two=True, solid='cloth'),
         IRO: dict(**metal.LOOK, solid='metal'), GLA: dict(gloss=150, spec=.9, glow=1., solid='wood'), DAY: dict(gloss=150, spec=.9, glow=1., solid='wood'), LAMP: dict(gloss=120, spec=.7, glow=1., solid='wood'), NAME: dict(gloss=30, spec=.3, solid='wood'), NET: dict(gloss=12, spec=.12, cutout=True, two=True, solid='cloth'), WEED: dict(gloss=20, spec=.2, cutout=True, two=True, solid='cloth')}
LOOKS = {k: dict(v, sheet=_f+k) for k, v in LOOKS.items()}
SIZES = {TAR: 1024, SALT: 1024, OAK: 1024, FIB: 1024, SAIL: 1024, IRO: 1024, GLA: 512, DAY: 512, LAMP: 512, NAME: 1024, NET: 512, WEED: 512}

T, S, O = (craft.Stock(k, wood.rows(), 2.) for k in (TAR, SALT, OAK)); F = fibre.stock(FIB); D = wares.dyes(CLOTH, SAIL)
FE, BR = (craft.Stock(IRO, metal.rows(i), .5, k, metal.EDGED) for i, k in ((0, 'iron'), (1, 'bronze'))); G, GD, GL = (craft.Stock(k, dict(pane=(0, 1)), 1., 'glass') for k in (GLA, DAY, LAMP))          # a pane with a lamp behind it, and one with the day behind it
NAMES = ("WIDOW'S LUCK", 'SECOND TIDE', 'NINE BELLS', 'SALT SISTER', 'THE OPEN HAND', 'GREY EGRET', 'SENCHAL ROSE', 'LONG PATIENCE')
N = craft.Stock(NAME, {f'name{i}': (i/8+.003, (i+1)/8-.003) for i in range(8)}, 2.)


@dataclass(frozen=True)
class Set:
    hull: object = made(default_factory=lambda: T)            # what the planking is
    trim: object = made(default_factory=lambda: T)            # posts, rails, frames
    deck: object = made(default_factory=lambda: O)
    sail: str = 'red'
    patch: str = 'tarred'
    metal: object = made(default_factory=lambda: FE)
    fibre: object = made(default_factory=lambda: F)
    figure: str = 'veil'
    tone: float = 1.
    pitch: float = .62           # how dark she is below the wale
    paint: tuple = (1.55, .46, .34)     # what is left of the paint between her wales
    glass: object = made(default_factory=lambda: G)          # G is lit from behind by a lamp, GD by the day: a room's own panes take GD
    skin: tuple = ((1., 1., 1.), (1., 1., 1.), (1.1, 1.02, .90), (.80, .78, .78), (.96, .82, .72))          # the many trees of her planking
    lining: tuple = ((.74, .66, .58), (.74, .66, .58), (.86, .74, .60), (.54, .47, .42), (.46, .39, .35), (.62, .60, .58), (.80, .42, .33))          # and of her lining, one in seven with old paint on it


FREE = Set()
KIN = Set(hull=S, trim=S, deck=S, sail='blue', patch='canvas', figure='heron', tone=.95, pitch=.86, paint=(.60, 1.0, 1.30), skin=((1., 1., 1.), (1., 1., 1.), (1.06, 1., .90), (.84, .85, .86), (.92, .82, .70)),
          lining=((.84, .75, .63), (.84, .75, .63), (.78, .71, .63), (.62, .61, .60), (.54, .53, .52), (.52, .45, .40), (.46, .60, .66)))
of = replace


def names(n=1024):
    """Name boards off lost ships: planed board, paint half gone, letters cut in. The library's timber with paint and lettering over it."""
    from PIL import Image, ImageDraw, ImageFont
    table = {f'board{i}': .25 for i in range(8)}; c, h, s, metres = wood.timber(wood.Wood(base=(122, 96, 66), grey=.55, checks=.7, tool='planed', seed=9), n, 2.); f = field.noise; q = n//8
    im = Image.new('L', (n*2, n*2), 0); d = ImageDraw.Draw(im); font = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', z)
    for i, w in enumerate(NAMES):
        z = 230
        while d.textlength(w, font(z)) > n*2*.84: z -= 4
        d.text((n, (i+.5)*q*2), w, fill=255, font=font(z), anchor='mm')
    L = field.blur(np.asarray(im.resize((n, n), Image.LANCZOS), 'f4')/255, .7); y = (np.arange(n) % q)/q; edge = field.ease(np.minimum(y, 1-y), .03, .09)[:, None]
    worn = field.ease(f(41, 6, 60, 1., shape=(n, n))+.8*f(42, 40, 300, .5, shape=(n, n), stretch=.3), .35, .9); grounds = np.array([lin(v) for v in ((52, 60, 62), (112, 46, 34), (44, 66, 78), (66, 74, 54), (40, 36, 34), (132, 104, 58), (96, 40, 44), (58, 62, 70))], 'f4')[np.arange(n)*8//n][:, None]
    paint = np.broadcast_to(grounds, (n, n, 3))*(1+.12*f(43, 3, 30, 1.2, shape=(n, n)))[..., None]; k = (1-worn)*edge*.92; c = field.mix(c, paint, k); c = field.mix(c, np.array(lin((206, 188, 140)), 'f4'), L*(1-.75*worn)); h = h-.004*L-.002*(1-edge)
    return c.clip(0, 1).astype('f4'), h.astype('f4'), s, metres


def caulked(r, seam=.012, nails=True, rust=.55, deep=1.):
    """Ship's plank from the library's timber: tar pressed into the joint along each board, and pairs of iron nails that have bled."""
    c, h, s, metres = r; n = c.shape[0]; px = n/metres; y, x = np.mgrid[:n, :n].astype('f4')/px; e = np.minimum(y % .25, .25-y % .25); on = y < 1.; f = field.noise; edge = (1-field.ease(e+.004*f(61, 8, 200, .8, shape=(n, n)), .002, seam))*on; c = field.mix(c, np.array(lin((30, 23, 18)), 'f4'), .86*edge); h = h-.0035*edge
    if nails:
        for i in range(4):
            for u in (.31+.13*i, 1.31+.13*i):
                for v in (.055, .195):
                    d = np.hypot((x-u+1) % 2-1, y-(i*.25+v)); a = np.arctan2(y-(i*.25+v), x-u); halo = np.exp(-(np.abs((x-u+1) % 2-1)/.055)**1.2-((y-(i*.25+v))/.013)**2)*(1+.4*f(62, 10, 120, 1., shape=(n, n))); c = field.mix(c, np.array(lin((104, 52, 28)), 'f4'), np.clip(rust*halo, 0, .8)); k = 1-field.ease(d, .007, .010); c = field.mix(c, np.array(lin((44, 36, 33)), 'f4'), .92*k); c = field.mix(c, np.array(lin((16, 12, 10)), 'f4'), .7*np.exp(-((d-.0105)/.003)**2)); h = h+.002*k
    if deep != 1.:          # the weather's work: the soft wood gone from between the hard, each board rounded to its joints, streaks run down the grain
        m_ = c.mean((0, 1)); round_ = np.clip(e/.05, 0, 1)**.6*on+(1-on); long = field.blur(f(71, 3, 60, 1.1, shape=(n, n), stretch=.12), 1.); c = m_+(c-m_)*(1+.45*(deep-1)); c = c*(.72+.28*round_)[..., None]*(1+.16*long)[..., None]; h = h*deep-.004*(1-round_)*on
    return c.clip(0, 1).astype('f4'), h.astype('f4'), s, metres


def lamp(n=512):
    """Oiled horn in a lantern's lights, a flame behind it: four cells across, each a pane of `wares.lantern`, its foot at the foot of the sheet's halves."""
    y, x = (np.mgrid[:n, :n].astype('f4')+.5)/n; cx = (x % .25)/.25; cy = ((y-.48) % .5)/.5; f = lambda k, a, b, q=1.: field.noise(k, a, b, q, shape=(n, n)); k = np.floor(x*4)
    sway = .5+.06*np.sin(k*2.1); core = np.exp(-((cx-sway-.02*f(3, 3, 20))/.10)**2-((cy-.66)/.17)**2); halo = np.exp(-((cx-sway)/.42)**2-((cy-.60)/.40)**2); soot = field.ease(.34-cy+.10*f(5, 3, 30), 0., .30); rim = np.minimum.reduce([cx, 1-cx, cy, 1-cy]); edge = 1-field.ease(rim, .0, .10); bars = np.zeros((n, n), 'f4')
    for v in (.36, .70): bars = np.maximum(bars, 1-field.ease(np.abs(cy-v), .010, .018))
    fly = field.ease(f(9, 30, 200, .6), 1.5, 2.2)
    horn = np.array(lin((196, 142, 78)), 'f4')*(1+.14*f(7, 4, 60))[..., None]*(1-.62*soot-.35*edge)[..., None]; c = field.mix(horn, np.array(lin((46, 36, 28)), 'f4'), np.clip(bars+.5*fly, 0, 1)); g = (np.array((1., .50, .16), 'f4')*(.10+.52*halo)[..., None]+np.array((1., .86, .52), 'f4')*(.95*core)[..., None])*((1-.75*soot)*(1-.6*edge)*(1-.96*bars)*(1-.6*fly))[..., None]
    return c.clip(0, 1).astype('f4'), (.004*bars+.0008*f(11, 20, 200)).astype('f4'), np.clip(.5-.3*bars, 0, 1).astype('f4'), .5, g.clip(0, 1).astype('f4')


SHEETS = {
    TAR: lambda: caulked(wood.timber(wood.Wood(base=(92, 66, 46), grey=.12, smoke=.50, wear=.55, checks=.45, tool='sawn', moss=.08, seed=3)), deep=1.18),
    SALT: lambda: caulked(wood.timber(wood.Wood(base=(150, 124, 94), grey=.56, smoke=.02, wear=.30, checks=.95, knots=6., tool='sawn', seed=5)), deep=1.18),
    OAK: lambda: caulked(wood.timber(wood.Wood(base=(116, 90, 64), grey=.24, smoke=.20, wear=.34, checks=.42, tool='sawn', depth=1., seed=7)), deep=1.18),
    FIB: lambda: fibre.sheet(fibre.Fibre(straw=(158, 134, 92), cane=(140, 116, 80), rope=(132, 108, 74), age=.45)),
    SAIL: lambda: cloth.cloth(CLOTH), IRO: lambda: metal.pair(metal.of(metal.IRON, pits=.45) if hasattr(metal.IRON, 'pits') else metal.IRON, metal.BRONZE),
    GLA: lambda: glass.window(glass.Window(pattern='square', panes=(4, 4), tints=(((104, 128, 104), .5), ((128, 132, 98), .3), ((84, 112, 108), .2)), lead=(52, 40, 30), bar=.016, raised=.010, lamp=(240, 158, 74), dirt=.5), 512),
    DAY: lambda: glass.window(glass.Window(pattern='square', panes=(4, 4), tints=(((132, 158, 148), .5), ((150, 160, 138), .3), ((112, 142, 146), .2)), lead=(52, 40, 30), bar=.016, raised=.010, lamp=(150, 196, 184), dirt=.55), 512),
    LAMP: lamp, NAME: names, NET: net.net, WEED: lambda: _small(moss.moss(seed=5, low=(40, 48, 28), high=(96, 104, 54), dry=(92, 70, 40)))}


def _small(r): return r


def paint(out, want=()):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for k in want or SHEETS:
        if (out/f'{k}_d.png').exists() and k not in want: continue
        r = SHEETS[k](); glow = r[4] if k in (GLA, DAY, LAMP) else None; alpha = r[4] if len(r) > 4 and k not in (GLA, DAY, LAMP) else None; field.save(out, k, *r[:4], alpha=alpha, glow=glow); (out/f'{k}.png').write_bytes((out/f'{k}_d.png').read_bytes()); print('painted', k, flush=True)


if __name__ == '__main__':
    import subprocess
    out, want = sys.argv[1], sys.argv[2:]
    if len(want) == 1: paint(out, want)
    else:
        todo = want or [k for k in SHEETS if not (Path(out)/f'{k}_d.png').exists()]; P = [subprocess.Popen([sys.executable, __file__, out, k]) for k in todo[:5]]; [p.wait() for p in P]; P = [subprocess.Popen([sys.executable, __file__, out, k]) for k in todo[5:]]; [p.wait() for p in P]
