""".venv-bpy/bin/python cities/dressing/look.py OUT.jpg [--make arg,imp] [--px 640] [--spp 40] [--yaw 25] [--near 1.0] word ...

Pictures of pieces on a plain wall and floor, a row for each word and a column for each make. A word may be part of a name. --person: beside a person.
"""
import argparse
import math
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paint                                                      # noqa: E402
from make import WORDS, Mesh                                      # noqa: E402
import shapes as register                                                   # noqa: E402
from lite.inside import Inside                                    # noqa: E402

PLAIN = dict(base=(196, 182, 158), flaked=0., fallen=0., cracks=.15, mends=.01, depth=.6)
LOOKS = {k: (2., None, 30., .3) for k in paint.MAKES.values()}


def room():
    """The sheets of a plain room to show things in: not part of the kit."""
    from sheets import field, plaster, wood
    if not (paint.OUT/'plain_n.png').exists():
        r = plaster.plaster(plaster.Plaster(**PLAIN)) if hasattr(plaster, 'Plaster') else None
        field.save(paint.OUT, 'plain', *r[:4]); (paint.OUT/'plain_d.png').replace(paint.OUT/'plain.png')
        r = wood.timber(wood.Wood(base=(104, 84, 64), grey=.3, depth=.6, seed=77)); field.save(paint.OUT, 'boards', *r[:4]); (paint.OUT/'boards_d.png').replace(paint.OUT/'boards.png')


def person(h=1.83):
    """A figure to measure by, not a piece: smooth, grey, one arm forward."""
    m = Mesh(); s = h/1.83; c = (1., 1., 1.)
    def limb(P, r, sq=1.):
        P = np.asarray(P, float)*s; r = np.asarray(r)*s; A = np.linspace(0, math.tau, 17); G = []
        for i, p in enumerate(P):
            f = P[min(i+1, len(P)-1)]-P[max(i-1, 0)]; f = f/np.linalg.norm(f); x = np.cross(f, (0, 1., 0)); x /= np.linalg.norm(x); y = np.cross(x, f); G.append([p+(x*math.cos(a)+y*math.sin(a)*sq)*r[i] for a in A])
        m.grid('figure', np.array([[P[0]]*17]+G+[[P[-1]]*17]), np.zeros((len(P)+2, 17, 2)), 1., True)
    limb([(0, 0, .86), (0, 0, .92), (0, 0, 1.05), (0, 0, 1.25), (0, 0, 1.42), (0, 0, 1.50), (0, 0, 1.53)], [.05, .165, .145, .175, .185, .09, .055], .62)
    limb([(0, 0, 1.48), (0, 0, 1.58)], [.055, .052]); limb([(0, -.01, 1.55), (0, -.012, 1.60), (0, -.01, 1.69), (0, 0, 1.78), (0, 0, 1.83)], [.03, .066, .083, .066, .005], 1.12)
    for q in (-1, 1):
        limb([(q*.09, 0, .92), (q*.095, 0, .80), (q*.10, .0, .50), (q*.10, .012, .36), (q*.10, .01, .08), (q*.10, 0, .02)], [.05, .092, .062, .058, .038, .04]); limb([(q*.10, .05, .035), (q*.10, -.04, .04), (q*.105, -.16, .025)], [.035, .045, .025], 1.)
    limb([(-.17, 0, 1.44), (-.22, 0, 1.40), (-.255, .01, 1.12), (-.262, -.02, .88), (-.262, -.03, .78)], [.045, .055, .040, .030, .034]); limb([(.17, 0, 1.44), (.22, 0, 1.40), (.255, -.02, 1.13), (.24, -.22, 1.07), (.235, -.31, 1.06)], [.045, .055, .040, .030, .034])
    return m


def stage(ambient=.55, **k):
    paint.main(); room(); skins = {**LOOKS, 'plain': (2., None, 10., .1), 'boards': (2., None, 20., .2), 'figure': (1., (.36, .37, .40), 8., .1), 'blown': (1., (.62, .66, .60), 160., 1.), 'wax': (1., (.86, .80, .64), 40., .3)}
    s = Inside(skins, paint.OUT, (), ambient=ambient, **k); s.both.add('figure'); s.known = set(); return s


def put(s, word, make, at=(0, 0, 0), yaw=0.):
    q = register.build(word, make); n = register.name(word, make); t = register.load()[word]
    if n not in s.known: s.piece(n, q.m.merged()); s.known.add(n)
    s.place(n, (at[0], at[1], at[2]+(t['hang'] or 0)), yaw); return q


def row(out, words, makes, px=640, spp=12, yaw=25, near=1., people=False, lens=50, cols=None):
    from PIL import Image
    s = stage(); W = Mesh()
    W.quad('plain', (-40, .0, 0), (900, .0, 0), (900, .0, 6), (-40, .0, 6)); W.quad('boards', (-40, -9, 0), (900, -9, 0), (900, 0, 0), (-40, 0, 0)); W.quad('plain', (-40, 0, 2.95), (900, 0, 2.95), (900, -9, 2.95), (-40, -9, 2.95)) if 0 else None
    s.piece('room', W.merged()); s.place('room'); s.piece('figure', person().merged()); pics = []; i = 0
    for w in words:
        for k in makes:
            g = register.build(w, k, False).m.bounds()[1][1]; q = put(s, w, k, (i*9., min(0, -g-.12) if g > .012 else 0, 0)); lo, hi = q.m.bounds(); t = register.load()[w]; z = t['hang'] or 0; off = min(0, -hi[1]-.12) if hi[1] > .012 else 0; c = (lo+hi)/2+(i*9., off, z); r = np.linalg.norm(hi-lo)/2; x = i*9.
            if people:
                e = max(.5, hi[0]+.42); s.place('figure', (x+e, -.45, 0), -.5); lo2, hi2 = np.minimum(lo+(0, 0, z), (-.2, 0, 0)), np.maximum(hi+(0, 0, z), (e+.3, 0, 1.86)); c = (lo2+hi2)/2+(x, 0, 0); r = np.linalg.norm((hi2-lo2)*(1, .3, 1))/2
            [s.b.data.objects.remove(o) for o in list(s.b.data.objects) if o.type == 'LIGHT']; s.lamp((x-1.3, -2.1, 2.4), (1., .87, .70), 70, .25); s.lamp((x+1.8, -1.8, 1.9), (.80, .88, 1.), 26, .5)
            d = r*lens/18*1.10*near; a = math.radians(yaw if i % 2 == 0 or cols else yaw); p = Path(out).resolve().with_suffix(f'.{i}.jpg')
            eye = c+np.array([-math.sin(a)*d, -math.cos(a)*d, (.18 if z else .30)*d]); s.shoot(p, eye, c, lens, (px, px), spp, .95); pics.append(Image.open(p).convert('RGB')); p.unlink(); i += 1
    n = cols or len(makes); sheet = Image.new('RGB', (n*px, -(-len(pics)//n)*px))
    for j, p in enumerate(pics): sheet.paste(p, (j % n*px, j//n*px))
    sheet.save(out, quality=90); print(out, [register.build(w, k).m.count for w in words for k in makes])


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__); a.add_argument('out'); a.add_argument('words', nargs='+'); a.add_argument('--make', default='arg,imp,dun,poo'); a.add_argument('--person', action='store_true'); a.add_argument('--cols', type=int)
    for k, v in dict(px=420, spp=8, yaw=25., near=1.).items(): a.add_argument(f'--{k}', type=type(v), default=v)
    a = a.parse_args(); all_ = register.load(); words = [w for w in all_ if any(q == w or q in w for q in a.words)]
    row(a.out, words, a.make.split(','), a.px, a.spp, a.yaw, a.near, a.person, cols=a.cols)
