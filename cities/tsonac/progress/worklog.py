"""Remake WORKLOG.md from worklog.json: one row an item, lowest first.   python cities/tsonac/progress/worklog.py ["item" per_cent "what is missing" commit]"""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent
f = H / 'worklog.json'; rows = json.loads(f.read_text())
if len(sys.argv) == 5:
    i, p, w, c = sys.argv[1:]; r = next(r for r in rows if r[1] == i); r[2:] = [int(p), w, c]
    f.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n')
rows.sort(key=lambda r: (r[2], r[0], r[1])); ok = sum(r[2] >= 90 for r in rows)
out = ['# Tsonac exterior: work log', '', 'Per cent is against the 90 level: reads right to a stranger, walkable, lit, furnished, inside the budgets. Marks for looks are judged from pictures, not in the game. Lowest rows are worked first; a row at 90 is left alone.', '',
       f'**{ok} at 90 or over, {len(rows) - ok} under.** Furthest behind: ' + '; '.join(f'{r[1]} ({r[2]})' for r in rows[:3]) + '.', '', '| Kind | Item | % | Missing | Commit |', '|---|---|---|---|---|'] + [f'| {k} | {i} | {p} | {w or "nothing"} | {c} |' for k, i, p, w, c in rows]
(H / 'WORKLOG.md').write_text('\n'.join(out) + '\n'); print(out[4])
