"""The furnishing sets of the three xanmeer kits, as groups a room calls: kits/<kit>/furnish.json.

    from groups import group
    ROOMS['Home']['things'] += group('xanmeer-stone', 'dried food', over='zone:A', x=.3, y=.5)

A group is rows in the words of docs/furnish-while-building.md. "$name" is put in from the call or from the group's own `with`; ["$name", 0.1]
is that and a tenth more. `pre` parts two calls of one group in one room. Shares along a wall are written for a wall of 8 m: say
`long`, the metres of yours, where it is much shorter or longer.
"""
import json
from functools import lru_cache
from pathlib import Path

KITS = Path(__file__).resolve().parents[1]


@lru_cache(None)
def book(kit): return json.loads((KITS/kit/'furnish.json').read_text())


def _put(v, a):
    if isinstance(v, str) and v.startswith('$'): return a[v[1:]]
    if isinstance(v, list) and len(v) == 2 and v[0] == '$along': return round(min(.99, max(.01, a['along']+v[1]*8/a.get('long', 8))), 3)
    if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0].startswith('$') and isinstance(v[1], (int, float)): return round(a[v[0][1:]]+v[1], 3)
    if isinstance(v, dict): return {_put(k, a): _put(q, a) for k, q in v.items()}
    return [_put(q, a) for q in v] if isinstance(v, list) else v


def group(kit, name, pre='', skip=(), **a):
    g = book(kit)['groups'][name]; a = {**g.get('with', {}), **a}; out = []
    for r in g['rows']:
        if r['id'] in skip: continue
        q = _put(r, a); q['id'] = pre+q['id']; q['why'] = a.get('why_'+r['id'], q['why']); out.append(q)
    return out
