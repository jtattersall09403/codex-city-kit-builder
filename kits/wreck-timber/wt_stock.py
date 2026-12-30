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
from sheets import cloth, fibre, field, glass, metal, moss, wood  # noqa: E402
from sheets.masonry import lin  # noqa: E402

TAR, SALT, OAK, FIB, SAIL, IRO, GLA, NAME, NET, WEED = 'WtTar', 'WtSalt', 'WtOak', 'WtFibre', 'WtSail', 'WtIron', 'WtGlass', 'WtName', 'WtNet', 'WtWeed'
CLOTH = cloth.Cloth(cells=dict(canvas=((176, 160, 128), (150, 134, 104), 'straight:plain'), red=((128, 54, 36), (44, 34, 30), 'straight:stripe'), blue=((172, 160, 134), (58, 84, 100), 'straight:band'), tarred=((74, 62, 48), (52, 44, 36), 'straight:plain')), fade=.45, dirt=.45, folds=.45)
mesh.TILE.update({TAR: 2., SALT: 2., OAK: 2., FIB: 2., SAIL: 4., IRO: .5, GLA: 1., NAME: 2., NET: 1., WEED: 1.})
_f = 'WreckTimber\\'
LOOKS = {TAR: dict(gloss=55, spec=.5, solid='wood'), SALT: dict(gloss=22, spec=.22, solid='wood'), OAK: dict(gloss=45, spec=.4, solid='wood'), FIB: dict(gloss=16, spec=.2, cutout=True, solid='wood'), SAIL: dict(gloss=12, spec=.12, cutout=True, two=True, solid='cloth'),
         IRO: dict(**metal.LOOK, solid='metal'), GLA: dict(gloss=150, spec=.9, glow=1., solid='wood'), NAME: dict(gloss=30, spec=.3, solid='wood'), NET: dict(gloss=12, spec=.12, cutout=True, two=True, solid='cloth'), WEED: dict(gloss=20, spec=.2, cutout=True, two=True, solid='cloth')}
LOOKS = {k: dict(v, sheet=_f+k) for k, v in LOOKS.items()}
SIZES = {TAR: 1024, SALT: 1024, OAK: 1024, FIB: 1024, SAIL: 1024, IRO: 1024, GLA: 512, NAME: 1024, NET: 512, WEED: 512}

T, S, O = (craft.Stock(k, wood.rows(), 2.) for k in (TAR, SALT, OAK)); F = fibre.stock(FIB); D = wares.dyes(CLOTH, SAIL)
FE, BR = (craft.Stock(IRO, metal.rows(i), .5, k, metal.EDGED) for i, k in ((0, 'iron'), (1, 'bronze'))); G = craft.Stock(GLA, dict(pane=(0, 1)), 1., 'glass')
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
    paint: tuple = (1.25, .52, .40)     # what is left of the paint between her wales


FREE = Set()
KIN = Set(hull=S, trim=S, deck=S, sail='blue', patch='canvas', figure='heron', tone=.95, pitch=.86, paint=(.60, 1.0, 1.30))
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


def net(n=512, seed=3):
    """Knotted fishing net, a metre of it: tarred twine in lozenges of 6 cm, cut out between. The library's mats and canes have no open mesh."""
    y, x = (np.mgrid[0:n, 0:n]+.5)/n; w = field.noise(seed, 2, 6, 1.4, shape=(n, n))*.05; p, q = (x+y)*11+w, (x-y)*11-w; a, b = np.abs((p+.5) % 1-.5), np.abs((q+.5) % 1-.5); line = np.minimum(a, b); knot = np.hypot(a, b); t = .075
    cut = np.clip((t-line)/.02+.5, 0, 1); cut = np.maximum(cut, np.clip((.17-knot)/.03+.5, 0, 1)); h = .003*np.sqrt(np.clip(1-(np.minimum(line, knot*.45)/t)**2, 0, 1)); fine = field.noise(seed+1, 60, 250, .4, shape=(n, n)); c = np.array(lin((116, 98, 70)), 'f4')*(1+.22*fine+.18*field.noise(seed+2, 2, 9, 1.2, shape=(n, n)))[..., None]*(.6+.4*h/.003)[..., None]
    return c.clip(0, 1).astype('f4'), h.astype('f4'), np.full((n, n), .12, 'f4'), 1., cut.astype('f4')


SHEETS = {
    TAR: lambda: wood.timber(wood.Wood(base=(92, 66, 46), grey=.12, smoke=.50, wear=.55, checks=.6, tool='adze', moss=.08, seed=3)),
    SALT: lambda: wood.timber(wood.Wood(base=(150, 128, 102), grey=.72, smoke=.02, wear=.30, checks=.95, knots=6., tool='adze', seed=5)),
    OAK: lambda: wood.timber(wood.Wood(base=(124, 88, 56), grey=.10, smoke=.22, wear=.55, checks=.5, tool='sawn', seed=7)),
    FIB: lambda: fibre.sheet(fibre.Fibre(straw=(158, 134, 92), cane=(140, 116, 80), rope=(132, 108, 74), age=.45)),
    SAIL: lambda: cloth.cloth(CLOTH), IRO: lambda: metal.pair(metal.of(metal.IRON, pits=.45) if hasattr(metal.IRON, 'pits') else metal.IRON, metal.BRONZE),
    GLA: lambda: glass.window(glass.Window(pattern='square', panes=(4, 4), tints=(((104, 128, 104), .5), ((128, 132, 98), .3), ((84, 112, 108), .2)), lead=(52, 40, 30), bar=.016, raised=.010, lamp=(240, 158, 74), dirt=.5), 512),
    NAME: names, NET: net, WEED: lambda: _small(moss.moss(seed=5, low=(40, 48, 28), high=(96, 104, 54), dry=(92, 70, 40)))}


def _small(r): return r


def paint(out, want=()):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for k in want or SHEETS:
        if (out/f'{k}_d.png').exists() and k not in want: continue
        r = SHEETS[k](); glow = r[4] if k == GLA else None; alpha = r[4] if len(r) > 4 and k != GLA else None; field.save(out, k, *r[:4], alpha=alpha, glow=glow); (out/f'{k}.png').write_bytes((out/f'{k}_d.png').read_bytes()); print('painted', k, flush=True)


if __name__ == '__main__':
    import subprocess
    out, want = sys.argv[1], sys.argv[2:]
    if len(want) == 1: paint(out, want)
    else:
        todo = want or [k for k in SHEETS if not (Path(out)/f'{k}_d.png').exists()]; P = [subprocess.Popen([sys.executable, __file__, out, k]) for k in todo[:5]]; [p.wait() for p in P]; P = [subprocess.Popen([sys.executable, __file__, out, k]) for k in todo[5:]]; [p.wait() for p in P]
