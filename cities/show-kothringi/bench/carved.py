# carved.py FOLDER OUT.jpg NAME[:yaw] ...   carvings of ko_sculpt.py in a row, in a plain light
import os, sys; os.environ.setdefault('QUICK', '2'); sys.path[:0] = ['kits/kothringi-stone', 'kits/core']
from pathlib import Path
import numpy as np
from PIL import Image
import ko_sculpt as S
from lite.mesh import Mesh
from lite.show import Stage
d, out, *names = sys.argv[1:]; S.MADE = Path(d).resolve(); maps = Path('work/scratch/cvmaps').resolve(); maps.mkdir(exist_ok=True)
for p in S.MADE.glob('*_[dn].jpg'):
    im = Image.open(p); im.save(maps/f"{p.stem[:-2] if p.stem.endswith('_d') else p.stem}.png")
K = {k: (1, (.5, .5, .5), 20, .15) for k in ('KoCaptain', 'KoFigures', 'KoCapital', 'floor')}
T = Stage(K, maps=maps, sun=(38, 215), sky=.8); x = 0
for i, n in enumerate(names):
    n, _, y = n.partition(':'); m = Mesh(); S.put(m, n, yaw=float(y or 0)); lo, hi = m.bounds(); T.piece(f'p{i}', m.merged()); T.place(f'p{i}', (x-lo[0], 0, 0)); x += hi[0]-lo[0]+.15
m = Mesh(); m.quad('floor', (-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0), None, .5); T.piece('f', m.merged()); T.place('f')
E = os.environ.get('EYE'); h = max(P.max() for P in [m.bounds()[1][2:] for m in [Mesh()]] or [1]) if 0 else float(os.environ.get('HIGH', .9))
T.shoot(Path(out), tuple(map(float, E.split(','))) if E else (x/2-.3, -x*.9-1.4*h, h*1.2), tuple(map(float, os.environ['LOOK'].split(','))) if E else (x/2, 0, h*.5), 34, (1600, 800), 4, 0.)
