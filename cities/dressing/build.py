"""python cities/dressing/build.py [--all] [--no-sheets] [--one-make]     Every piece as a game file, with its bases, its sheets and pieces.json. NIFLY names nifly's folder.

A piece is written when its shape stands at 90 in progress/state.json; --all writes the rest too, and so does a
checkout without that work file, where the kit is finished."""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import paint
import shapes as register
from make import WORDS
from lite import dds, nif

HERE = Path(__file__).resolve().parent
FOLDER = 'Argonia\\Dressing'
LOOKS = {k: dict(sheet=k, gloss=30., spec=.35, solid='wood') for k in paint.MAKES.values()}
STAND = .55


def one(q):
    w, k = q; s = register.load()[w]; b = register.build(w, k); m = b.m; n = register.name(w, k); lo, hi = m.bounds()
    row = dict(word=f'{w}, {WORDS[k]}', shape=w, make=WORDS[k], kind=s['kind'], size=[round(float(v), 3) for v in hi-lo], front=s['front'], back='wall' if s['wall'] else 'open', triangles=int(m.count), made=s['tried'], rooms=s['rooms'])
    if s['hang'] is not None: row['hang'] = s['hang']; row['zero'] = 'its lowest part; hang is that part\'s height over the floor'
    if s['stand'] is not False: row['use'] = [dict(side='-y', stand=s['stand'] or [0., round(float(lo[1])-STAND, 2)])]
    if b.tops: row['tops'] = register.heads(b.tops)
    for x in ('fires', 'hooks', 'sit', 'spots', 'joins', 'note'):
        if x in s: row[x] = s[x](b) if callable(s[x]) else s[x]
    if getattr(b, 'spots', None): row['spots'] = b.spots
    return n, dict(path=HERE/'draft/Data/meshes/Argonia/Dressing'/f'{n}.nif', name=n, parts=m.merged(), boxes=m.boxes, hulls=m.hulls), row


def main():
    f = HERE/'progress/state.json'; every = '--all' in sys.argv or not f.exists(); state = {} if every else json.loads(f.read_text())
    todo = [(w, k) for w in register.load() for k in WORDS if every or state.get(w, {}).get(k, [0])[0] >= 90]
    if '--one-make' in sys.argv: todo = [q for i, q in enumerate(todo) if i%len(WORDS) == (i//len(WORDS))%len(WORDS)]             # every shape once, the makes in turn
    with Pool(4) as p: R = p.map(one, todo, 6)
    cost = nif.write([r[1] for r in R], FOLDER, LOOKS); d = HERE/'draft'; B = {}
    for n, r, row in R:
        lo, hi = np.asarray(row_bounds(r['parts'])); B[n] = dict(model=rf'{FOLDER}\{n}.nif', sig='STAT', obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
    (d/'bases.json').write_text(json.dumps(B, indent=1)+'\n')
    (d/'pieces.json').write_text(json.dumps(dict(about='The dressing kit, a row for each piece. Metres; a piece\'s back stands at y = 0 and it looks to -y. tops: flat places as [x0, y0, x1, y1] at height z, with the room over each (head; null where it is open above), what goods may lie there and what fits. use: where a person stands.',
                                             by='cities/dressing', pieces={n: row for n, _, row in R}), separators=(',', ':')).replace('},"ARG', '},\n"ARG')+'\n')
    if '--no-sheets' in sys.argv: print(len(cost), 'models'); return
    paint.main(); t = d/'Data/textures/Argonia/Dressing'; want = [k for k in LOOKS if not (t/f'{k}.dds').exists() or (t/f'{k}.dds').stat().st_mtime < (paint.OUT/f'{k}_d.png').stat().st_mtime]
    if want: print(dds.pack(paint.OUT, t, want))
    print(len(cost), 'models,', sum(v['triangles'] for v in cost.values()), 'triangles')


def row_bounds(parts):
    P = np.concatenate([r[0].reshape(-1, 3) for r in parts.values()]); return P.min(0), P.max(0)


if __name__ == '__main__':
    main()
