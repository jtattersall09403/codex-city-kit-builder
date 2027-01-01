"""python cities/show-xanmeer/paint.py [sheet ...]     Every sheet of the xanmeer kits into work/xanmeer/maps, four at once; one whose settings stand is left."""
import hashlib
import inspect
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/'kits/core'), str(ROOT/'kits/xanmeer-stone')]
import xanlook as look                                                         # noqa: E402
from sheets import cloth, embers, fibre, field, glass, goods, leaf, masonry, metal, moss, root, stone, trim, weave, wood      # noqa: E402

OUT = ROOT/'work/xanmeer/maps'
CLOTHS = look.DYES
GREY = np.array([.30, .27, .205], 'f4')


def bleach(c, keep, seed):
    """A painted carving after three thousand years: its colour is left only where the rain has not reached."""
    l = c.mean(-1, keepdims=True)/max(c.mean(), 1e-4); old = GREY*np.clip(.10+.86*l**1.15, .16, 1.5)
    h, w = c.shape[:2]; k = keep*field.ease(field.noise(seed, 2, 24, 1.5, shape=(h, w)), .1, 1.5)
    return field.mix(old, c*1.15, k)


def mossed(q, much, seed):
    """Moss in patches over a carved or dressed sheet: thickest in what lies deep, with a dark damp rim."""
    c, h, s, m = q; n = c.shape[:2]; low = np.clip((np.median(h)-h)/(h.std()+1e-6)*.35+.5, 0, 1); k = field.ease(field.noise(seed, 3, 26, 1.3, shape=n)+.75*field.noise(seed+1, 24, 160, 1.1, shape=n)+.9*(low-.5), 1.5-2.*much, 2.5-2.*much)[..., None]; rim = np.clip(4*k*(1-k), 0, 1)
    g = np.array([.215, .255, .085], 'f4')*np.clip(.7+.45*field.noise(seed+2, 60, 400, .8, shape=n), .35, 1.5)[..., None]; return (c*(1-.28*rim)*(1-k)+g*k).astype('f4'), (h+.004*k[..., 0]).astype('f4'), s, m


def own(name):
    """(colour, height, shine, metres[, alpha][, glow]) of one sheet."""
    if name in look.STONE: return masonry.stone(look.STONE[name])
    if name == 'XanSlab': c, h, s, m = stone.slab(); return mossed((bleach(c, 0., 1)*1.05, h, s, m), .28, 81)
    if name == 'XanDry': c, h, s, m = stone.slab(); return bleach(c, 0., 1)*np.array([1.06, 1.02, .96], 'f4'), h, s, m      # the same slab under a roof, where a fire is kept: no moss
    if name == 'XanCarve': c, h, s, m = stone.hide(scale=(.1333, .1111), block=(1., .6667), worn=.6); return mossed((bleach(c, 0., 1)*1.05, h, s, m), .50, 85)
    if name == 'XanSnake': c, h, s, m = stone.hide(scale=(.1111, .0909), block=(1., 1.), worn=.12); return mossed((bleach(c, 0., 1)*.95, h*1.25, s, m), .20, 87)
    if name == 'XanRock': c, h, s, m = stone.rock(); return bleach(c, .5, 2), h, s, m
    if name == 'XanTrim': c, h, s, m = trim.trim(); return bleach(c, .75, 3), h*1.7, s, m
    if name == 'XanPaint': return trim.trim()
    if name == 'XanRelief': c, h, s, m = trim.relief(); return bleach(c*1.2, .8, 4), h*2.2, s, m
    if name == 'XanMetal': return metal.pair(*look.METALS)
    if name == 'XanWood': return wood.timber(look.TIMBER, n=2048)
    if name == 'XanEmber': return embers.embers()
    if name == 'XanWeave': return weave.weave()
    if name == 'XanRoot': return root.sinew(bark=((30, 26, 20), (80, 69, 54), (126, 112, 90)), moss=.34)
    if name == 'XanFibre': return fibre.sheet(look.FIBRE)
    if name == 'XanCloth': return cloth.cloth(CLOTHS)
    if name == 'XanLeaf': return leaf.leaf(look.LEAF)
    if name == 'XanMoss': return moss.moss()
    if name == 'XanGoods': return goods.goods(look.CLAY)
    if name == 'XanGlow': return glass.window(look.PANE)


def key(name):
    if name in look.CARVED: return hashlib.sha1(b''.join((ROOT/f'kits/xanmeer-ruin/made/{look.CARVED[name]}_{q}.jpg').read_bytes() for q in 'dn')).hexdigest()
    return hashlib.sha1((Path(__file__).read_text()+(inspect.getsource(stone.hide) if name == 'XanCarve' else '')+repr((look.STONE.get(name), look.TIMBER, look.FIBRE, look.METALS, look.LEAF, look.PANE, look.CLAY))).encode()).hexdigest()


def one(name):
    if name in look.CARVED:                 # baked with its sculpt: as it is
        from PIL import Image
        f = ROOT/f'kits/xanmeer-ruin/made/{look.CARVED[name]}'; d, n = (Image.open(f'{f}_{q}.jpg').convert('RGB') for q in 'dn'); d.save(OUT/f'{name}.png', compress_level=1); g = np.asarray(d.convert('L'), 'f4')/255; Image.fromarray(np.dstack([np.asarray(n), np.rint(np.clip(.10+.55*g, 0, 1)*255)]).astype('u1')).save(OUT/f'{name}_n.png', compress_level=1); (OUT/f'{name}.key').write_text(key(name)); return name, g.shape
    r = own(name); kw = {}
    if name in ('XanGlow', 'XanEmber'): kw['glow'] = r[4] if len(r) > 4 else r[-1]
    elif len(r) > 4: kw['alpha'] = r[4]
    field.save(OUT, name, *r[:4], **kw); (OUT/f'{name}_d.png').replace(OUT/f'{name}.png'); (OUT/f'{name}.key').write_text(key(name)); return name, r[0].shape


def main(want=()):
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [n for n in look.LOOKS if n in want or not want and (not (OUT/f'{n}.key').exists() or (OUT/f'{n}.key').read_text() != key(n))]
    with ProcessPoolExecutor(4) as p:
        for r in p.map(one, todo): print(*r, flush=True)


if __name__ == '__main__': main(sys.argv[1:])
