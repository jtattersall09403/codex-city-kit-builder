"""QUICK=1 .venv-bpy/bin/python kits/imperial-above/look.py "stone.tower()" "stone.gatehouse()" ...     Each piece alone on mud, from its south-west and close: work/imperial-above/look.jpg. For the maker."""
import os, sys
os.environ.setdefault('QUICK', '1')
import numpy as np
import looks                                                                          # noqa: F401
from lite.show import Stage
from lite.mesh import Mesh
from PIL import Image


def main(a):
    import importlib; ns = {n: importlib.import_module(n) for n in ('stone', 'watch', 'light', 'villa', 'home', 'growth', 'tower', 'dress') if (looks.ROOT/f'kits/imperial-above/{n}.py').exists() or (looks.ROOT/f'kits/imperial-workings/{n}.py').exists()}
    ns['Mesh'] = Mesh; out = looks.ROOT/'work/imperial-above'; s = Stage(looks.skins(), looks.CUT, looks.MAPS, sun=(40, 215), sky=.9); g = Mesh(); g.grid('iwearth', [[(x, y, 0) for x in (-400, 400)] for y in (-60, 60)], [[(x/4.2, y/4.2) for x in (-400, 400)] for y in (-60, 60)], .9); s.piece('_g', g.merged()); s.place('_g'); pics = []
    for i, e in enumerate(a):
        e, _, view = e.partition('@'); m = eval(e, ns); lo, hi = m.bounds(); print(e[:60], m.count, 'triangles', np.round(hi-lo, 1).tolist()); k = f'p{i}'; s.piece(k, m.merged()); x = (i-len(a)/2)*60; s.place(k, (x, 0, 0)); c = (lo+hi)/2; r = float(np.linalg.norm(hi-lo)); az, el, far = (list(map(float, view.split(','))) if view else (-60, .25, 1.05)); d = np.array([np.cos(np.radians(az)), np.sin(np.radians(az)), el])
        aim = c+[x, 0, 0]; f = str(out/f'look{i}.jpg'); s.shoot(f, tuple(aim+d*r*far), tuple(aim), 32, (1000, 800), 8, 0.); pics.append(Image.open(f))
    n = min(3, len(pics)); W = Image.new('RGB', (1000*n, 800*((len(pics)+n-1)//n))); [W.paste(p, (i % n*1000, i//n*800)) for i, p in enumerate(pics)]; W.save(out/'look.jpg', quality=88)


if __name__ == '__main__': main(sys.argv[1:])
