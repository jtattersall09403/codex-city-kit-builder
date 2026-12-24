"""Writes progress/WORKLOG.md: every item of the inside with how far it stands against the 90 per cent level. The scores are judgements, kept by hand
in worklog.json: {"item": [score, "what is missing", "commit"]}. A room or a piece nobody has scored takes its kind's line, which says so."""
import json, sys
from pathlib import Path
import furniture
HERE = Path(__file__).resolve().parent; OUT = HERE.parent/'progress/WORKLOG.md'


def main():
    S = json.loads((HERE/'worklog.json').read_text()); rooms = sorted(p.stem for p in (HERE.parent/'rooms').glob('*.json')); done = S['items']; R = []
    for kind, names in (('part', [k[5:] for k in done if k.startswith('part:')]), ('room', rooms), ('made piece', furniture.MADE)):
        for n in names: v, why, at = done.get(f'{"piece" if kind == "made piece" else kind}:{n}', S['else'].get(kind)); R.append((v, kind, n, why, at))
    unknown = [k for k in done if k.split(':', 1)[1] not in {r[2] for r in R}]; assert not unknown, unknown
    R.sort(key=lambda r: (r[0] is None, r[0] or 0, r[1], r[2])); ok = sum((r[0] or 0) >= 90 for r in R); un = sum(r[0] is None for r in R)
    L = ['# Thorn inside: work log', '', f'At 90 or over: **{ok}**. Under 90: **{len(R)-ok-un}**. Not yet marked by a reader: **{un}**. Furthest behind: '+'; '.join(f'{r[2]} ({r[0]})' for r in R[:3])+'.', '',
         'The mark of a room or a made piece is a reader\'s, who has no brief and is shown one picture; the builder\'s own marks do not count. Parts that are checks are scored by the check. Lowest first. `interior/worklog.py` writes this from `interior/worklog.json`.', '', '| Item | Kind | Stands at | Missing | Commit |', '| --- | --- | --- | --- | --- |']
    L += [f'| {n} | {k} | {"not marked" if v is None else v} | {w} | {c} |' for v, k, n, w, c in R]; L += ['', '## Left at 90', '', 'Seen, written down, and not cured now.', '']+[f'- {x}' for x in S.get('left', [])]+['', '## Decided here', '']+[f'- {x}' for x in S.get('decided', [])]; OUT.write_text('\n'.join(L)+'\n'); print(L[2])


if __name__ == '__main__': main()
