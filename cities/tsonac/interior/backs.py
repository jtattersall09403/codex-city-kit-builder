"""python cities/tsonac/interior/backs.py [--on] [Room...]   Closes every face a walker meets from behind, and writes which to backs.json.

A sheet (a hide, a drape, a basket's side, the inside of a vat) is drawn from both sides, and so is the hidden side of a stone where a joint or a
stair hole lets somebody see it; only the triangles somebody can see get a second side. A real hole (a missing end, a wall with no solid in it) is
mended in its maker, never here: anything over `MOST` square metres on one piece is printed as one to look at first.
Run it after a maker or a room has changed. tests/test_tsonac_rooms.py fails while a room still shows a back.
"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve()
FILE = HERE.with_name('backs.json')
MOST = .5


def close(pieces, rows=None):
    """Give the named triangles of each piece their other side. A piece whose triangles are no longer the ones named is left as it is, and the test says so."""
    rows = json.loads(FILE.read_text()) if rows is None and FILE.exists() else rows or {}
    for key, p in pieces.items():
        if key not in rows or getattr(p, 'closed', False):
            continue
        for m, (n, ids) in rows[key].items():
            q = p.tri.get(m, [])
            if len(q) == n:
                q.extend([(P[::-1], UV[::-1], -N[::-1], C[::-1]) for P, UV, N, C in (q[i] for i in ids)])
        p.closed = True


def look(job):
    from interior.rooms import ROOMS
    from roomcell.facing import behind
    name, k = job
    r = ROOMS[name]()
    out = {}
    for (k, m), v in behind(r, **k).items():
        out[k, m] = dict(v, n=len(r.pieces[k].tri[m]), ids=sorted(v['ids']))
    return name, out


def main(names):
    on = '--on' in names                                 # carry on from the rows there are
    names = [n for n in names if n != '--on']
    from interior.rooms import ROOMS
    names = names or list(ROOMS)
    rows = json.loads(FILE.read_text()) if FILE.exists() and (on or len(names) < len(ROOMS)) else {}      # all rooms: from nothing, so no side stays that nobody needs
    FILE.write_text(json.dumps(rows))
    now = names
    for turn in range(8):                               # a new side can only hide, but a face behind a hole is seen once the hole is told from it
        left, again = 0, []
        drawn = {(k, m): n + len(ids) for k, q in rows.items() for m, (n, ids) in q.items()}      # as the workers see each model all through this pass
        fresh = set()
        with ProcessPoolExecutor(4) as e:
            jobs = [(n, dict(each=10, seed=3 + turn)) for n in now]      # other spots each pass
            for name, got in e.map(look, jobs):
                again += [name] * bool(got)
                for (k, m), v in got.items():
                    n, ids = rows.setdefault(k, {}).get(m, (None, []))
                    if v['n'] != drawn.get((k, m)) and (k, m) not in fresh:      # new, or its maker has changed since: what was named is no longer the same triangle
                        n, ids = v['n'], []
                        fresh.add((k, m))
                    if v['area'] > MOST and not turn:
                        print(f"look first: {name} {k} {m} {v['area']:.2f} m2 at {v['at']} from {v['eye']}")
                    rows[k][m] = [n, sorted(set(ids) | {i for i in v['ids'] if i < n})]
                    left += len(v['ids'])
        FILE.write_text('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(rows[k], separators=(",", ":"))}' for k in sorted(rows)) + '\n}\n')
        print('pass', turn + 1, 'faces met from behind', left, flush=True)
        if not left and now == names:
            break
        now = again or names                             # the rooms that still showed one, then all of them once more
    print(sum(len(i) for q in rows.values() for _, i in q.values()), 'second sides on', len(rows), 'models')


if __name__ == '__main__':
    sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[3] / 'kits/core')]
    main(sys.argv[1:])
