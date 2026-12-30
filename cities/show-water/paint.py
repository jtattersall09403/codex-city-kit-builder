"""python cities/show-water/paint.py     The sheets this scene wears, into work/show-water/maps, by the library's painters with the settings of the two kits it is built from."""
import importlib.util
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

import kits
import rootkit as rk
import xanlook as look
from sheets import fibre, field, leaf, masonry, metal, moss, stone, trim, wood

MAPS = kits.WORK/'maps'; _s = importlib.util.spec_from_file_location('xan_paint', kits.WORK/'xan/cities/show-xanmeer/paint.py'); xan = importlib.util.module_from_spec(_s); _s.loader.exec_module(xan); bleach = xan.bleach
if not hasattr(stone, 'hide'): _s = importlib.util.spec_from_file_location('sheets.stone_xan', kits.WORK/'xan/extra/stone.py'); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); stone.hide = _m.hide          # that lane's own row, until it lands


def own(n):
    if n in look.STONE: return masonry.stone(look.STONE[n])
    if n in ('XanSlab', 'XanCarve'): c, h, s, m = stone.slab() if n == 'XanSlab' else stone.hide(); return bleach(c, 0., 1)*1.05, h, s, m
    if n == 'XanRock': c, h, s, m = stone.rock(); return bleach(c, .5, 2), h, s, m
    if n == 'XanTrim': c, h, s, m = trim.trim(); return bleach(c, .75, 3), h, s, m
    if n == 'XanPaint': return trim.trim()
    if n == 'XanRelief': c, h, s, m = trim.relief(); return bleach(c*1.2, .8, 4), h, s, m
    if n == 'XanMetal': return metal.pair(*look.METALS)
    if n == 'XanWood': return wood.timber(look.TIMBER)
    if n == 'XanFibre': return fibre.sheet(look.FIBRE)
    if n == 'XanLeaf': return leaf.leaf(look.LEAF)
    if n == 'XanMoss': return moss.moss()


def one(n):
    r = own(n); field.save(MAPS, n, *r[:4], **({'alpha': r[4]} if len(r) > 4 else {})); shutil.move(MAPS/f'{n}_d.png', MAPS/f'{n}.png'); return n


def main(want):
    MAPS.mkdir(parents=True, exist_ok=True); rk.paint([n for n in want if n in rk.LOOKS and not (rk.MAPS/f'{n}_d.png').exists()] or ['none'])
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, [n for n in want if n.startswith('Xan') and not (MAPS/f'{n}.png').exists()]))


if __name__ == '__main__': main(sys.argv[1:] or [k for k in look.LOOKS if k not in ('XanCloth', 'XanGoods', 'XanGlow')])
