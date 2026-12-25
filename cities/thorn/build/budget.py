"""Count the place against docs/skyrim-asset-methods.md: pieces, buildings, and the heaviest five by five cells."""
import json, math, sys
from collections import Counter, defaultdict
import numpy as np
import scene, skins

CELL = 58.514286
SMALL = ('Hist',)          # what grows from earth is the game's own: rows in draft/plants.json, not counted here
FAR = 512/70.


def anchor(): return np.array(json.loads((scene.SITE/'plan.json').read_text()).get('origin', [0, 0])[:2], float)


def count(p, green=True):
    rows = {}; use = Counter(r[0] for r in p.refs)
    for k, m in p.pieces.items():
        if k not in use: continue
        q = m.merged(); lo, hi = m.bounds(); d = hi-lo; area = sum(np.linalg.norm(np.cross(v[0][:, 1]-v[0][:, 0], v[0][:, 2]-v[0][:, 0]), axis=1).sum()/2 for v in q.values())
        kind = 'building' if k.startswith(('House_', 'Mark_', 'SaltriceQueen')) else 'plant' if k.startswith(SMALL) else 'goods' if k.startswith('Dress_') else 'ground' if k.startswith(('Pave', 'Paddy', 'Claims', 'Toll', 'South')) else 'piece'
        rows[k] = dict(kind=kind, triangles=m.count, shapes=len(q), size=[round(float(v), 1) for v in d], per_m2=round(m.count/max(area, .01), 1), collision=12*len(m.boxes)+sum(2*(len(h)-2) for h in m.hulls), used=use[k])
    cells = defaultdict(lambda: np.zeros(3, int)); o = anchor(); held = 0
    for r in p.refs:
        if r[0] == 'Hist' or not green and r[0].startswith(SMALL): continue
        c = tuple(int(v) for v in np.floor((np.array(r[1][:2])+o)/CELL)); cells[c] += [rows[r[0]]['triangles'], rows[r[0]]['shapes'], 1]
    best = max(((i, j) for i, j in cells), key=lambda c: sum(cells.get((c[0]+a, c[1]+b), np.zeros(3, int))[0] for a in range(-2, 3) for b in range(-2, 3)))
    tot = sum(cells.get((best[0]+a, best[1]+b), np.zeros(3, int)) for a in range(-2, 3) for b in range(-2, 3)); return rows, dict(centre=best, triangles=int(tot[0]), draws=int(tot[1]), placed=int(tot[2]))


LIMIT = dict(building=(15000, 40000, 9, 15), goods=(15000, 40000, 1, 2),          # a half cell's fixed goods in one model: some twenty sets of 100 to 1,200 triangles, held to a building's limit
              piece=(1500, 6000, 4, 8), plant=(1794, 4000, 2, 5), ground=(1500, 6000, 4, 8))


def table(p, out=None):
    rows, sq = count(p, False); _, full = count(p); lines = ['# Thorn outside, counted', '', 'Made by `build/budget.py`; limits from `docs/skyrim-asset-methods.md`.', '', '| Kind | Models | Triangles, middle | Most | Aim / never over | Shapes, middle | Most | Aim / never over |', '|---|---|---|---|---|---|---|---|']; bad = []
    for k, (a, b, c, d) in LIMIT.items():
        q = [r for r in rows.values() if r['kind'] == k]; t, s = [r['triangles'] for r in q], [r['shapes'] for r in q]; lines.append(f'| {k} | {len(q)} | {int(np.median(t))} | {max(t)} | {a} / {b} | {int(np.median(s))} | {max(s)} | {c} / {d} |')
        bad += [(n, r['triangles'], r['shapes']) for n, r in rows.items() if r['kind'] == k and (r['triangles'] > b or r['shapes'] > d)]
    vis = sum(r['triangles']*r['used'] for r in rows.values()); col = sum(r['collision']*r['used'] for r in rows.values())
    lines += ['', '| Heaviest 25 cells | Buildings, streets and walls | With every plant suggested | Aim | Never over |', '|---|---|---|---|---|', f"| Triangles | {sq['triangles']:,} | {full['triangles']:,} | 700,000 | 1,000,000 |", f"| Draws | {sq['draws']:,} | {full['draws']:,} | 2,000 | 2,800 |", f"| Placed things | {sq['placed']:,} | {full['placed']:,} | 1,200 | 1,650 |", '', f"Models {len(rows)} (under 350), placed {len(p.refs)}, each used {len(p.refs)/len(rows):.1f} times. The whole place is {vis:,} triangles; collision is {col:,}, {col/vis:.2f} of that. Sheets: {len({skins.GLASS.get(m, m) for q in p.pieces.values() for m in q.parts})}.", '', 'Over a limit: '+(', '.join(f'{n} ({t} triangles, {s} shapes)' for n, t, s in bad) or 'none')+'.']
    txt = '\n'.join(lines)+'\n'; (out and open(out, 'w').write(txt)); print(txt); return rows, sq, bad


if __name__ == '__main__': table(scene.one_sided(scene.assemble()), sys.argv[1] if len(sys.argv) > 1 else '../BUDGET.md')
