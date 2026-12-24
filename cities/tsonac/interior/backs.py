"""python cities/tsonac/interior/backs.py [Room...] [--write]   Every face of a room somebody can see from behind, by model and material, by the one shared check.

The eyes stand on every cell of every floor, at a walker's, a croucher's and a jumper's height, and on the stairs. Nothing may be found: the game does not draw a back. A missing side of a wall or a stair
is mended where it is made (kit.py). --write, run last and over every room, gives each face that is left its other side, in closed.json.
"""
import copy, json, sys
from collections import Counter
from math import cos, sin
from pathlib import Path
import numpy as np

SEEDS = 12                                              # --write looks so many times, each from other eyes at other spots of every face

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[3] / 'kits/core'), str(HERE.parents[1])]


def world(room):
    """All of a room's triangles in the room's metres, and whose each is."""
    T, who = [], []
    for key, x, y, z, a in room.items:
        c, s = cos(a), sin(a)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
        for m, q in room.pieces[key].tri.items():
            T.append(np.array([t[0] for t in q]) @ R.T + (x, y, z))
            who += [(key, m, (x, y, z), i) for i in range(len(q))]
    return np.concatenate(T), who


def eyes(room, T):
    """Standing eyes clear of the building, .2 m from any solid. One that meets a tenth of all it sees from behind stands inside something."""
    from roomcell.prove import S, volume
    V, lo = volume(room)
    p = room.spots()
    p = p[1::2]                                            # the 1.5 m row; the other is at the feet
    out = []
    for dz in (.15, -.5, .5):
        for dx, dy in ((0, 0), (.25, .25), (-.25, .25), (.25, -.25), (-.25, -.25)):
            out.append(p + (dx, dy, dz))
    for r in room.routes.values():
        for a, b in zip(r, r[1:]):
            out.append(np.linspace(a, b, 7) + (0, 0, 1.65))
    p = np.concatenate(out)
    k = ((p - lo) / S).astype(int)
    n = max(1, round(.2 / S))
    ok = [not V[tuple(slice(max(0, c - n), c + n + 1) for c in q)].any() and all(0 <= c < m for c, m in zip(q, V.shape)) for q in k]
    p = p[np.array(ok)]
    from lite.faces import _dirs, _scene
    D = _dirs(160)
    o, d = np.repeat(p, len(D), 0).astype('f4'), np.tile(D, (len(p), 1)).astype('f4')
    h = _scene(T).run(o, d)
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    return p[((h >= 0) & ((N[np.maximum(h, 0)] * d).sum(1) > 0)).reshape(len(p), -1).mean(1) < .1]


def found(room, items=None, each=None, seeds=(3,)):
    """[(area, model, material, a point on it, the eye)], the largest first."""
    from lite.faces import backs
    if items is not None:
        room = copy.copy(room)
        room.items = items
    T, who = world(room)
    E = eyes(room, T)
    out, each = {}, {} if each is None else each
    hit = {}
    for k in seeds:                                        # what one look finds is given its other side before the next
        hit |= backs(np.concatenate([T, T[list(hit)][:, ::-1]]) if hit else T, E, seed=k, **({} if len(seeds) == 1 else dict(each=16)))
    for t, e in hit.items():
        a = np.linalg.norm(np.cross(T[t, 1] - T[t, 0], T[t, 2] - T[t, 0])) / 2
        k = who[t][:3]
        each.setdefault(who[t][0], {}).setdefault(who[t][1], set()).add(who[t][3])
        q = out.setdefault(k, [0, None, None, 0])
        q[0] += a
        q[3] += 1
        if q[1] is None or a > q[2][0]:
            q[1], q[2] = T[t].mean(0), (a, E[e])
    return sorted(((round(a, 3), n, *k, np.round(at, 2).tolist(), np.round(w[1], 2).tolist()) for k, (a, at, w, n) in out.items()), key=lambda q: -q[0])


def save(f, each):
    old = json.loads(f.read_text()) if f.exists() else {}
    for k, v in each.items():
        for m, q in v.items():
            old.setdefault(k, {})[m] = sorted({*old.get(k, {}).get(m, ()), *q})
    f.write_text('{' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in sorted(old.items())) + '}\n')


def main(names):
    from interior import rooms
    ROOMS, write = rooms.ROOMS, '--write' in names
    names = [n for n in names if n != '--write']
    total, each = Counter(), {}
    for n in names or ROOMS:
        for go in range(2 if write else 1):                 # the second pass looks at the room as the first left it
            got_all = 0
            r = ROOMS[n]()
            fresh = {}
            sets = [('', None)]
            if hasattr(r, 'other'):
                sets.append(('+other', [i for i in r.items if i[0].split('-')[0] not in r.other['gone']] + r.other['put']))
            for tag, items in sets:
                got = found(r, items, fresh, seeds=range(3, 3 + SEEDS) if write and not go else (3,))
                got_all += len(got)
                print(n + tag, f'pass {go + 1}', len(got), 'placings', round(sum(q[0] for q in got), 2), 'm2', flush=True)
                for q in got[:40] :
                    print('   ', *q)
                for q in got if go == 0 else []:
                    total[q[2], q[3]] += q[0]
            for k, v in fresh.items():
                for m, q in v.items():
                    each.setdefault(k, {}).setdefault(m, set()).update(q)
            if write:
                save(rooms.CLOSED, each)
            if not got_all:
                break
    print('--- by model')
    for (k, m), a in total.most_common():
        print(round(a, 2), k, m)
    return total


if __name__ == '__main__':
    sys.exit(bool(main(sys.argv[1:])))
