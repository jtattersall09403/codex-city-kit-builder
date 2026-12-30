"""Writes cities/tsonac/BUDGET.md from the export's counts and, when given, skyrim-argonia's own reading of the files.

    python ts_table.py [budget.json]      budget.json: python -m tools.kits.budgets kit <ProjectDraft/Data> --json budget.json
"""
import json, sys
from collections import Counter
from pathlib import Path
import numpy as np
C = Path(__file__).resolve().parents[1]
c = json.loads((C / 'draft/counts.json').read_text())
seen = {Path(r['k']).stem: r for r in json.loads(Path(sys.argv[1]).read_text())['rows']} if len(sys.argv) > 1 else {}
P = c['pieces']; h = c['heaviestSquare']
refs = [json.loads(l) for f in (C / 'draft/refs').glob('*.jsonl') for l in f.read_text().splitlines()]
use = Counter(r['base'].split(':')[1] for r in refs)
house = {k: v for k, v in P.items() if not k.startswith(('ARGTsoGround', 'ARGTsoLeaf'))}
sea = lambda k, q: seen.get(k, {}).get(q)
q = lambda v, p: int(np.percentile(v, p))
T = [v['triangles'] for v in P.values()]
out = ['# What Tsonac\'s exterior costs', '', 'Measured on the exported files. Remake with the commands in `draft/handover.md`. The budgets are those of `docs/skyrim-asset-methods.md`.', '',
       '## The whole city', '', '| | Tsonac | Aim | Never over |', '|---|---|---|---|',
       f"| Triangles | {h['triangles']:,} | 700,000 | 1,000,000 |", f"| Draws | {h['draws']} | 2,000 | 2,800 |", f"| Placed things | {h['refs']} | | |", f"| Models | {c['models']} | | |",
       f"| Texture files | {c['textures']}, {c['textureMB']} MB | 90, 340 MB | |", f"| Lights that cast | {c['lamps']['lights']} of {c['lamps']['fittings']} fittings, none with shadow | 24 to 29 | |",
       f"| Lights reaching one lamp | {c['lamps']['mostAtOneSpot']} | 6 | 6 |", f"| Far cuts | {c['lodModels']} models, {c['lodTriangles']:,} triangles ({c['lodTriangles'] / h['triangles']:.2f} of full) | 0.14 | |", '',
       'The city is 100 m by 90 m, so one square of 25 cells holds all of it. Every figure for the heaviest square is therefore the whole city.', '',
       '## Models', '', '| | Tsonac | Aim | Never over |', '|---|---|---|---|', f'| Triangles a model: middle / nine in ten under / most | {q(T, 50):,} / {q(T, 90):,} / {max(T):,} | 5,000 to 15,000 a building | 40,000 |',
       f"| Shapes: middle / most | {q([v['shapes'] for v in P.values()], 50)} / {max(v['shapes'] for v in P.values())} | 9 a building | 15 |"]
if seen:
    px = [r['px_m'] for r in seen.values() if r['px_m']]; co = [r['coll'] for r in seen.values() if r['coll']]
    out += [f'| Texture pixels a metre: one in ten under / middle / nine in ten | {q(px, 10)} / {q(px, 50)} / {q(px, 90)} | 450 to 650 | 950 |', f'| Collision triangles a model: middle / most | {q(co, 50)} / {max(co)} | 400 | 1,500 |']
out += ['', '## Each cell', '', '| Cell | Triangles | Draws | Placed | Collision solids |', '|---|---|---|---|---|'] + [f"| {k} | {v['triangles']:,} | {v['draws']} | {v['refs']} | {v['solids']} |" for k, v in c['cells'].items()]
for title, rows in (('Each building and landmark', house), ('Streets, by quarter cell', {k: v for k, v in P.items() if k.startswith('ARGTsoGround')}), ('Doors', {k: v for k, v in P.items() if k.startswith('ARGTsoLeaf')})):
    out += ['', '## ' + title, '', '| Model | Triangles | A square metre | Shapes | Collision triangles | Far cut | Placed |', '|---|---|---|---|---|---|---|']
    for k, v in sorted(rows.items(), key=lambda t: -t[1]['triangles']):
        a = v['area']
        out.append(f"| {k} | {v['triangles']:,} | {v['triangles'] / a:.1f} | {v['shapes']} | {sea(k, 'coll') or v['solids'] * 12} | {v['lod'] or ''} | {use[k]} |" if a else f"| {k} | {v['triangles']:,} | | {v['shapes']} | {sea(k, 'coll') or v['solids'] * 12} | | {use[k]} |")
(C / 'BUDGET.md').write_text('\n'.join(out) + '\n')
