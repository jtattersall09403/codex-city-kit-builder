"""python cities/show-xanmeer/paint.py [sheet ...]     Every sheet of the xanmeer kits into work/xanmeer/maps, four at once; one whose settings stand is left."""
import hashlib
import inspect
import math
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


def mossed(q, much, seed, runs=.0):
    """Moss over a carved or dressed sheet: thickest in what lies deep, thin and broken at its edge, dull as old felt, with a damp stain round it. runs: how dark the rain has streaked it, down the sheet."""
    c, h, s, m = q; n = c.shape[:2]; low = np.clip((np.median(h)-h)/(h.std()+1e-6)*.35+.5, 0, 1); f = field.noise(seed+2, 60, 400, .8, shape=n); soft = field.noise(seed, 3, 26, 1.3, shape=n)+.75*field.noise(seed+1, 24, 160, 1.1, shape=n)+.9*(low-.5)
    k = (field.ease(soft+.55*f, 1.35-2.*much, 3.1-2.*much)*np.clip(.72+.45*f, .15, 1))[..., None]; damp = field.ease(soft, .6-2.*much, 2.4-2.*much)[..., None]
    if runs: r = field.ease(field.noise(seed+5, 4, 90, 1.1, 9., n)+.5*field.noise(seed+6, 2, 12, 1.6, 2.5, n), -.1, 2.1)[..., None]; c = c*(1-runs*r*np.array([.80, .84, .92], 'f4'))
    g = np.array([.118, .132, .060], 'f4')*np.clip(.85+.55*f+.25*soft, .35, 1.7)[..., None]; return (c*(1-.34*damp*np.array([.9, .8, 1.05], 'f4'))*(1-k)+g*k).astype('f4'), (h+.003*k[..., 0]).astype('f4'), s, m


def coils():
    """One unbroken wrap around the carved body. U follows the spine.
    Larger overlapping plates run along the underside at V = 1/4."""
    c, h, shine, metres = stone.slab()
    v, u = np.indices(h.shape, dtype='f4')/h.shape[0]
    u += .0018*field.noise(68, 2, 34, 1.2)
    v += .0018*field.noise(69, 2, 34, 1.2)
    # Offset alternate rows. Use integral repeat counts along both axes.
    x = u*26
    y = v*24
    def lip(row):
        across = (y+row*.5) % 1-.5
        back = x-row
        d = 1-np.hypot(across/.57, back/1.42)
        return np.where(d > 0, np.clip(d*6, 0, 1)**.65*(.52+.34*back), -1.)
    row = np.floor(x)
    scales = np.maximum(0, np.where(lip(row-1)>=0, lip(row-1), lip(row)))
    belly = np.cos((v-.25)*math.tau)
    edge = field.ease(belly, .76, .87)
    rib = (u*28+.45*belly)%1
    plates = np.clip(np.minimum(rib*7, (1-rib)*11), 0, 1)**.62*(.71+.28*rib)
    raised = scales*(1-edge)+plates*edge
    wear = np.clip(.92+.22*field.noise(71, 2, 16, 1.5), .3, 1.)
    c = bleach(c, 0., 1)*(.96-.59*wear*(1-raised))[..., None]
    return mossed((c, h*1.42+.026*raised*wear, shine, metres), .32, 87)


def own(name):
    """(colour, height, shine, metres[, alpha][, glow]) of one sheet."""
    if name == 'XanFlag': c, h, s, m = masonry.stone(look.STONE[name])[:4]; return c, h*1.45, s, m
    if name in look.STONE: return masonry.stone(look.STONE[name])
    if name == 'XanSlab': c, h, s, m = stone.slab(); return mossed((bleach(c, 0., 1)*1.03, h, s, m), .24, 81, .46)
    if name == 'XanDry': c, h, s, m = stone.slab(); return bleach(c, 0., 1)*np.array([1.06, 1.02, .96], 'f4'), h, s, m      # the same slab under a roof, where a fire is kept: no moss
    if name == 'XanCarve': c, h, s, m = stone.hide(scale=(.1333, .1111), block=(1., .6667), worn=.6); return mossed((bleach(c, 0., 1)*1.05, h, s, m), .46, 85, .35)
    if name == 'XanSnake': return coils()
    if name == 'XanRock': c, h, s, m = stone.rock(); return bleach(c, .5, 2), h, s, m
    if name == 'XanTread':                 # a flag that has been walked on and rained through: pale where feet go, brown and green where damp stands
        c, h, s, m = stone.rock(seed=151, picks=0.); c = bleach(c, .25, 7); l = c.mean(-1, keepdims=True); n = l.shape[:2]; f = field.noise(152, 5, 60, 1.2, shape=n); damp = field.ease(field.noise(153, 3, 30, 1.3, shape=n)+.45*f, -.35, 1.25)[..., None]; c = c*(l/l.mean())**.9*1.10; c = c*(1-damp*np.array([.62, .58, .74], 'f4')); return mossed((c.astype('f4'), h*.75, s, m), .30, 155)
    if name == 'XanCave': c, h, s, m = stone.rock(seed=131, picks=.10); return bleach(c, .35, 6)*np.array([1.04, .98, .86], 'f4'), h*.85, s, m
    if name == 'XanTrim': c, h, s, m = trim.trim(); return bleach(c, .75, 3), h*1.3, s, m
    if name == 'XanPaint': return trim.trim()
    if name == 'XanRelief': c, h, s, m = trim.relief(); return bleach(c*1.2, .8, 4), h*2.2, s, m
    if name == 'XanMetal': return metal.pair(*look.METALS)
    if name == 'XanWood': return wood.timber(look.TIMBER, n=2048)
    if name == 'XanEmber': c, h, s, m, _, g = embers.embers(); return c, h, s, m, g
    if name == 'XanWeave': return weave.weave()
    if name == 'XanRoot': return root.sinew(bark=((30, 26, 20), (80, 69, 54), (126, 112, 90)), moss=.34)
    if name == 'XanFibre': return fibre.sheet(look.FIBRE)
    if name == 'XanCloth': return cloth.cloth(CLOTHS)
    if name == 'XanLeaf': return leaf.leaf(look.LEAF)
    if name == 'XanMoss': return moss.moss()
    if name == 'XanFrond':                 # the same moss where it runs out: full at the head of the sheet, single shoots at its foot
        c, h, s, m = root.cushion(N=1024, metres=.7, seed=149, dark=(22, 25, 11), green=(66, 74, 28), tip=(122, 126, 54), dry=(104, 86, 48)); y = np.linspace(1, 0, len(h), dtype='f4')[:, None]; f = field.noise(150, 6, 40, 1.1, shape=h.shape); a = field.ease(h/h.max()+.22*f, .98-1.25*y, 1.10-1.25*y); return c, h, s, m, a.astype('f4')
    if name == 'XanTurf': return root.cushion(N=1024, metres=.7, seed=147, dark=(22, 25, 11), green=(66, 74, 28), tip=(122, 126, 54), dry=(104, 86, 48))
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
