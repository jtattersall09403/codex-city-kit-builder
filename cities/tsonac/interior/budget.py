"""Write BUDGET.md from the counts the export measured:  python cities/tsonac/interior/budget.py"""
import json, statistics as S
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    c = json.loads((HERE.parent / 'draft/rooms/counts.json').read_text())
    r, p = c['perRoom'], [v['triangles'] for v in c['pieces'].values()]
    mid = lambda k: f"{int(S.median(q[k] for q in r.values())):,}"
    L = ["# What Tsonac's rooms cost", '', 'Written by `budget.py` from the counts the export measured. A room is counted empty, with its fixed fittings, before it is furnished.', '',
         '**The budgets.** A home may use 15,000 to 40,000 triangles and the Xanmeer 190,000. Nine rooms in ten stay under 1,085 draws. A piece uses 6,000 triangles at most. At most 6 lights may reach a spot; here it is never more than 4.', '',
         f"**Middle room:** {mid('triangles')} triangles and {mid('draws')} draws. **Pieces:** {len(p)} models, middle {int(S.median(p))} triangles, most {max(p):,}.", '',
         '| Room | Triangles | Draws | Placed | Models | Sheets | Texture MB | Lights |', '|---|---|---|---|---|---|---|---|']
    L += [f"| {n} | {q['triangles']:,} | {q['draws']} | {q['placed']} | {q['models']} | {q['sheets']} | {q['textureMB']:.1f} | {q['lights']} |" for n, q in sorted(r.items())]
    L += ['', '## Sheets', '', 'Nine colour and normal pairs serve the whole town: four of 2048 pixels and five of 1024. Four more (basalt, rock, ivory, velothi) are used only under the Xanmeer. Glass, sky and water are flat colours of 64 pixels.', '', '| Sheet | MB |', '|---|---|']
    L += [f'| {k} | {v:.1f} |' for k, v in c['sheets'].items()] + [f"| **All** | **{sum(c['sheets'].values()):.1f}** |", '']
    (HERE / 'BUDGET.md').write_text('\n'.join(L))


if __name__ == '__main__':
    main()
