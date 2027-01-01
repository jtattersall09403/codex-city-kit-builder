"""Who lives in each space and what they own: the furniture by what it stands by, and the loose things by their names in the game's own list.

goods.json holds the rows. A room's `extra` is what else they own, put wherever the wall is free (kits/red-clay-mound/freewall.py), by the number of the hollow it stands in."""
import json

from base import HERE

_H = json.loads((HERE.parents[1]/'kits/core/furnish/held.json').read_text())['things']


def ids(*names):
    """The ids of held things by name; a name may ask for its nth with a number after it: 'pot 2'."""
    out = []
    for n in names:
        w, k = (n.rsplit(' ', 1)[0], int(n.rsplit(' ', 1)[1])) if n[-1].isdigit() else (n, 0); got = sorted(i for i, r in _H.items() if r['name'] == w)
        if not got: raise KeyError(f'{w} is not in held.json')
        out.append(got[k % len(got)])
    return out


SERVE = dict(bed='sleep', table='food', station='work')
def it(id, piece, role, user, why, must=False, serves=None, **put): return dict(id=id, piece=piece, role=role, put=put, user=user, why=why, **({'must': True} if must else {}), **({'serves': [serves or SERVE[role]]} if serves or role in SERVE else {}))
def box(id, piece, contents, owner, why, lock=0, **put): return dict(id=id, piece=piece, role='container', put=put, owner=owner, contents=contents, lock=lock, why=why)
def lay(id, on, kind, owner, amount, why, *names): return dict(id=id, role='goods', put={'on': on}, goods=kind, owner=owner, amount=amount, why=why, items=ids(*names))
def along(id, wall, zone, at, wide, kind, owner, amount, why, *names, hung=None): return dict(id=id, role='goods', put={'hung' if hung else 'against': wall, 'in': zone, 'along': at, **({'height': hung} if hung else {})}, wide=wide, goods=kind, owner=owner, amount=amount, why=why, items=ids(*names))
def give(kind, what, at, new=False): return dict(kind=kind, what=what, new=new, at=[at])


_D = json.loads((HERE/'goods.json').read_text()); ROOMS, YARDS = _D['rooms'], _D['yards']
for _r in ROOMS.values(): _r['extra'] = {int(k): v for k, v in (_r.get('extra') or {}).items()}
