""".venv-bpy/bin/python cities/dressing/lineup.py [--part 0/3] [--px 1500] [--spp 14] [word ...]     One picture a shape: its four makes in a row beside a person, in draft/pictures/pieces."""
import argparse

import math
from pathlib import Path
import numpy as np
import look
import shapes as register
from make import K, WORDS, Mesh

ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('word', nargs='*'); ap.add_argument('--part', default='0/1'); ap.add_argument('--px', type=int, default=1200); ap.add_argument('--spp', type=int, default=14); ap.add_argument('--missing', action='store_true'); ap.add_argument('--out', default=str(look.HERE/'draft/pictures/pieces')); a = ap.parse_args()
out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True); i, n = map(int, a.part.split('/')); have = register.load(); words = [w for w in have if not a.word or any(q in w for q in a.word)]
if a.missing: words = [w for w in words if not (out/f"{have[w]['key']}.jpg").exists()]
words = words[i::n]
s = look.stage(.72); s.s.cycles.max_bounces = 2; s.s.cycles.diffuse_bounces = 1; W = Mesh(); W.quad('plain', (-60, 0, 0), (2000, 0, 0), (2000, 0, 6), (-60, 0, 6)); W.quad('boards', (-60, -14, 0), (2000, -14, 0), (2000, 0, 0), (-60, 0, 0)); s.piece('room', W.merged()); s.place('room'); s.piece('figure', look.person().merged())

for j, w in enumerate(words):
    X = 12.*j; t = have[w]; z = t['hang'] or 0.; B = [register.build(w, k, False).m.bounds() for k in WORDS]; lo, hi = np.min([b[0] for b in B], 0), np.max([b[1] for b in B], 0); wide = hi[0]-lo[0]; step = wide+max(.10, min(.32, wide*.45)); y = min(0., -hi[1]-.10) if hi[1] > .012 else 0.
    mate = {'end of shop shelves': 'repeating middle of shop shelves', 'end of book shelves': 'repeating middle of tall book shelves', 'end of low book shelves': 'repeating middle of low book shelves', 'end of reed fence': 'short reed fence'}.get(w); table = .76 if w in ('chart board', 'reading slope') else 0.
    if mate: far = 1. if 'fence' in w else .6; step = far+.30; lo[0] -= far; wide += far                     # an end piece is shown where it stands: at the end of its run
    tall = hi[2]-lo[2]; two = z > .5 and not mate and wide > tall*.9; up = tall+max(.16, tall*.35); at = [((q % 2)*step, (1-q//2)*up) if two else (q*step, 0.) for q in range(4)]; far_x = at[1][0] if two else at[3][0]      # what hangs is shown two by two
    floor = hi[2] < .22 and z < .5 and not table; row = [-.80*(1-q//2) if floor else 0. for q in range(4)]          # what lies on the floor is shown two by two and from above
    if floor: at = [((q % 2)*step, 0.) for q in range(4)]; far_x = at[1][0]
    if two: z = max(1.15-up/2, .75)
    elif z > .5: z = min(z, 1.55-hi[2])                    # beside the figure's shoulder, not over its head
    for (dx, dz), dy_, k in zip(at, row, WORDS):
        look.put(s, w, k, (X+dx, y+dy_, table+(dz+z-t['hang'] if z > .5 else 0.)))
        if mate: look.put(s, mate, k, (X+dx-far/2, y, 0.))
        zt = table+(dz+z if z > .5 else 0.); hung = {'ceiling rail': 'beam', 'hanging rail over': 'beam', 'clothes line': 'posts', 'bunch': 'peg'}; how = next((v for q, v in hung.items() if q in w), None)      # what it hangs from, plain and not part of the kit
        if how:
            k_ = K('poo'); m = Mesh(); h0, h1, top = X+dx+lo[0], X+dx+hi[0], zt+hi[2]
            if how == 'beam': m.box('boards', ((h0+h1)/2, y, top), (h1-h0+.16, .13, .12))
            if how == 'posts':                             # one post at each side of both lines, a peg through every eye
                for s_ in (-1, 1):
                    x_ = X+dx+s_*.790; k_.round([(x_, y-.080+.055, zt+.775), (x_, y-.125, zt+.785)], [.011, .009], 'beam0', 7)
                    if dz == 0: z_ = zt+.92+(up if two else 0); k_.round([(x_, y-.012, 0), (x_+.006, y-.012, z_*.5), (x_, y-.012, z_)], [.036, .033, .030], 'beam1', 9); k_.turned((x_, y-.012, z_), (0, 0, 1), [(0, .030), (.012, .037), (.030, .030), (.040, .004)], 'beam1', 9, 1., (False, False))
            if how == 'peg':                               # a rod on wooden brackets from the wall
                e_ = step/2+.03; k_.round([(X+dx-e_, y, top-.017), (X+dx+e_, y, top-.017)], .0085, 'beam1', 8)
                for s_ in [-1]*int(dx == 0)+[1]: x_ = X+dx+s_*e_; k_.rail((x_, y-.03, top-.034), (x_, .02 if hi[1] < .02 else .02, top-.034), .026, .028); k_.rail((x_, .0, top-.13), (x_, .0, top+.03), .032, .016); k_.turned((x_, y-.03, top-.034), (0, -1, 0), [(0, .016), (.010, .019), (.018, .004)], 'beam1', 7, 1., (False, False))
            m = k_.m if how != 'beam' else m
            s.piece(f'hold{j}{k}', m.merged()); s.place(f'hold{j}{k}')
    if table:                                       # a plain table under what lies on one: not part of the kit
        m = Mesh(); m.box('boards', (X+1.5*step, y+(lo[1]+hi[1])/2, table-.05), (3*step+wide+.3, .74, .05)); [m.box('boards', (X+g*step, y+(lo[1]+hi[1])/2, 0.), (.07, .6, table-.05)) for g in (0, 1, 2, 3)]; s.piece(f'table{j}', m.merged()); s.place(f'table{j}'); z = table
    [s.b.data.objects.remove(o) for o in list(s.b.data.objects) if o.type == 'LIGHT']; e = X+far_x+hi[0]+.40; s.place('figure', (e, min(-.42, (lo[1]+hi[1])/2+y), 0), -.35); z0, z1 = z+lo[2]-.08, z+hi[2]+.10+(up if two else 0.)
    if z > .5: z0 -= .04
    L = X+lo[0]-.10-.18*(hi[1]-lo[1]), e+.34; span = L[1]-L[0]; h = max(z1-z0, span*.30)
    flat = bool(table) or hi[2] < .45
    if z < .5: z0 = -.10; h = max(h, z1-z0)
    elif table: z0 = .52; h = max(span*.30, z1-z0)
    else: z0 = (z0+z1-h)/2
    if floor: z0 = -.02; h = span*.62; e_ = 1
    px = a.px, round(a.px*min(.80, h/span*1.06)); c = np.array(((L[0]+L[1])/2, -.1 if not floor else -.62, z0+h/2 if not floor else .10)); d = max(span, h*px[0]/px[1])*50/36*1.03
    for g, f, v in ((-.3, (1., .88, .72), 60), (.45, (1., .92, .82), 60), (1.1, (.82, .90, 1.), 30)): s.lamp((L[0]+span*g, -2.6, 2.5), f, v*max(.8, span/4), .3)
    d *= .82 if floor else 1.
    eye = c+np.array((-math.sin(.13)*d, -math.cos(.13)*d, .42*d if flat and not floor else .75*d if floor else .15*d if z < .5 else .06*d)); s.shoot(out/f"{t['key']}.jpg", eye, c, 50, px, a.spp, .75)

