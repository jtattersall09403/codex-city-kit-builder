"""Remake WORKLOG.md from worklog.json: one row an item, lowest first.   python cities/tsonac/progress/worklog.py ["item" per_cent "what is missing" commit whose]

whose: reader (somebody with no brief, shown one picture), measured (a check gives it) or own (the builder's mark, which does not count towards 90)."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent
f = H / 'worklog.json'; rows = json.loads(f.read_text())
if len(sys.argv) == 6:
    i, p, w, c, o = sys.argv[1:]; r = next(r for r in rows if r[1] == i); r[2:] = [int(p), w, c, o]
    f.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n')
rows.sort(key=lambda r: (r[2], r[0], r[1])); ok = sum(r[2] >= 90 and r[5] != 'own' for r in rows); mine = sum(r[2] >= 90 and r[5] == 'own' for r in rows)
out = ['# Tsonac exterior: work log', '', 'Per cent is against the 90 level: reads right to a stranger, walkable, lit, furnished, inside the budgets. Marks for looks are judged from pictures, not in the game. A mark counts only when a reader with no brief gave it from one picture against a finished street in a released game, or a check measured it; marks by the builder are named as such. From 24 December the bar for a space is the lead’s own sitting: level with Skyrim’s rooms marked by the same reader at the same time. The reader marks here come from other sittings, so they show which row to work on first and nothing more. Lowest rows are worked first; a row at 90 is left alone.', '',
       f'**{ok} at 90 or over, {len(rows) - ok - mine} under, {mine} at 90 by the builder’s own mark only.** Furthest behind: ' + '; '.join(f'{r[1]} ({r[2]})' for r in rows[:3]) + '.', '', '| Kind | Item | % | Whose mark | Missing | Commit |', '|---|---|---|---|---|---|'] + [f'| {k} | {i} | {p} | {o} | {w or "nothing"} | {c} |' for k, i, p, w, c, o in rows]
(H / 'WORKLOG.md').write_text('\n'.join(out) + '\n'); print(out[4])
