""".venv-bpy/bin/python cities/dressing/lineup.py [--part 0/3] [--px 1500] [--spp 14] [word ...]     One picture a shape: its four makes in a row beside a person, in draft/pictures/pieces."""
import argparse
import math
from pathlib import Path
import numpy as np
import look
import register
from make import WORDS, Mesh

ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('word', nargs='*'); ap.add_argument('--part', default='0/1'); ap.add_argument('--px', type=int, default=1500); ap.add_argument('--spp', type=int, default=14); ap.add_argument('--out', default=str(look.HERE/'draft/pictures/pieces')); a = ap.parse_args()
out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True); i, n = map(int, a.part.split('/')); have = register.load(); words = [w for w in have if not a.word or any(q in w for q in a.word)][i::n]
s = look.stage(.62); W = Mesh(); W.quad('plain', (-60, 0, 0), (2000, 0, 0), (2000, 0, 6), (-60, 0, 6)); W.quad('boards', (-60, -14, 0), (2000, -14, 0), (2000, 0, 0), (-60, 0, 0)); s.piece('room', W.merged()); s.place('room'); s.piece('figure', look.person().merged())
for j, w in enumerate(words):
    X = 12.*j; t = have[w]; z = t['hang'] or 0.; B = [register.build(w, k, False).m.bounds() for k in WORDS]; lo, hi = np.min([b[0] for b in B], 0), np.max([b[1] for b in B], 0); wide = hi[0]-lo[0]; step = wide+max(.10, min(.32, wide*.45)); y = min(0., -hi[1]-.10) if hi[1] > .012 else 0.
    for q, k in enumerate(WORDS): look.put(s, w, k, (X+q*step, y, 0.))
    tall = hi[2]-lo[2]; e = X+3*step+hi[0]+.40; s.place('figure', (e, min(-.42, (lo[1]+hi[1])/2+y), 0), -.35); z0, z1 = z+lo[2]-.10, z+hi[2]+.14; z0 = max(-.06, min(z0, z1-.62)); L = X+lo[0]-.14, e+.34
    span = L[1]-L[0]; h = max(z1-z0, span*.36); px = a.px, round(a.px*min(.78, h/span*1.04)); c = np.array(((L[0]+L[1])/2, -.1, (z0+max(z1, z0+h))/2)); d = max(span, (z1-z0)*px[0]/px[1])*50/36*1.05
    for g, f, v in ((-.3, (1., .88, .72), 60), (.45, (1., .92, .82), 60), (1.1, (.82, .90, 1.), 30)): s.lamp((L[0]+span*g, -2.6, 2.5), f, v*max(.8, span/4), .3)
    eye = c+np.array((-math.sin(.13)*d, -math.cos(.13)*d, .15*d if z < .5 else .04*d)); s.shoot(out/f"{t['key']}.jpg", eye, c, 50, px, a.spp, .75)
