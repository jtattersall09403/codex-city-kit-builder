"""Writes progress/WORKLOG-ROOMS.md: every item of the inside with how far it stands against the 90 per cent level. The scores are judgements, kept by hand
in worklog.json: {"item": [score, "what is missing", "commit"]}. A room or a piece nobody has scored takes its kind's line, which says so."""
import json, sys
from pathlib import Path
import full, furniture
HERE = Path(__file__).resolve().parent; OUT = HERE.parent/'progress/WORKLOG-ROOMS.md'


def marks():
    """Each room's mark from what the cold reader said of its picture (draft/seen.json): good, or cured once and then read basic, is at the level."""
    out = {}
    for r in json.loads((HERE.parent/'draft/seen.json').read_text()):
        if not r.get('room') or 'progress/rooms/' not in r['picture']: continue
        v = {'good': 92, 'basic': 90 if r.get('was') or r.get('meant') else 80, 'broken': 60}.get(r.get('read')); says = (r.get('says') or '').split('. ', 1)[-1]
        out[r['room']] = (v, says.replace('|', '/')[:220]+('...' if len(says) > 220 else '') if v else 'its new picture is not read yet', 'cured once' if r.get('was') else 'first reading')
    return out


def main():
    S = json.loads((HERE/'worklog.json').read_text()); rooms = sorted(p.stem for p in (HERE.parent/'rooms').glob('*.json')); done = S['items']; R = []; seen = marks(); F = json.loads((HERE/'full.json').read_text()); M = {k: full.MIDDLE[full.kind(k)] for k in rooms}; to = {k: [min(1, F[k][i]/M[k][2*i]) for i in (0, 1)] for k in rooms}
    owed = [[t, round(100*sum(to[k][i] for k in rooms)/len(rooms)) if v is None else v, w if v is not None else f'{sum(to[k][i] > .97 for k in rooms)} of {len(rooms)} rooms there; '+w] for t, v, w, i in [(*o, 'walls' in o[0]) for o in S.get('owed', [])]]
    for kind, names in (('part', [k[5:] for k in done if k.startswith('part:')]), ('room', rooms), ('made piece', furniture.MADE)):
        for n in names:
            v, why, at = done.get(f'{"piece" if kind == "made piece" else kind}:{n}', S['else'].get(kind))
            if kind == 'made piece': continue          # a reader sees them where they stand: they have no mark of their own
            if kind == 'room': v, why, at = seen.get(n, (None, 'its new picture is not read yet', ''))
            R.append((v, kind, n, why, at))
    unknown = [k for k in done if k.split(':', 1)[1] not in {r[2] for r in R}]; assert not unknown, unknown
    R.sort(key=lambda r: (r[0] is None, r[0] or 0, r[1], r[2])); ok = sum((r[0] or 0) >= 90 for r in R); un = sum(r[0] is None for r in R)
    L = ['# Thorn inside: work log', '', f'At 90 or over: {ok} of {len(R)}'+(f' ({un} not yet read)' if un else ''), '', 'Furthest behind: '+'; '.join(f'{r[2]} ({r[0]})' for r in R[:5])+'.', '',
         'The mark of a room is a reader\'s, who has no brief and is shown one picture; the builder\'s own marks do not count. Parts that are checks are scored by the check. Good stands at 92; basic at 80, and at 90 once it is cured and what is left is taste; broken at 60. Lowest first. `interior/worklog.py` writes this from `draft/seen.json` and `interior/worklog.json`.', '', '| Item | Kind | Stands at | Missing | Commit |', '| --- | --- | --- | --- | --- |']; T = L.pop(), L.pop(); L[6:6] = ['## The rules that bind this work', '']+[f'- {x}' for x in S.get('rules', [])]+['', '## Owed', '', '| Item | Per cent | Missing |', '| --- | --- | --- |']+[f'| {a} | {b} | {c} |' for a, b, c in owed]+['', '## Every item', '']; L += T[::-1]
    L += [f'| {n} | {k} | {"not marked" if v is None else v} | {w} | {c} |' for v, k, n, w, c in R]; L += ['', '## How full each room is', '', 'Floor covered and walls used, each beside the middle of its kind (docs/rooms-for-furnishing.md), from `interior/full.py`. Furthest first.', '', '| Room | Kind | Floor | Walls | Per cent |', '| --- | --- | --- | --- | --- |']+[f'| {k} | {full.kind(k)} | {F[k][0]:.0%} of {M[k][0]:.0%} | {F[k][1]:.0%} of {M[k][2]:.0%} | {min(to[k]):.0%} |' for k in sorted(rooms, key=lambda k: min(to[k]))]; L += ['', '## Left at 90', '', 'Seen, written down, and not cured now.', '']+[f'- {x}' for x in S.get('left', [])]+['', '## Decided here', '']+[f'- {x}' for x in S.get('decided', [])]; OUT.write_text('\n'.join(L)+'\n'); print(L[2])


if __name__ == '__main__': main()
