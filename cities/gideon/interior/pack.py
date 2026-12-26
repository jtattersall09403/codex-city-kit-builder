"""Gideon's rooms as the furnish check reads them, taken from a built city (work/Gideon/atlas/rooms).

    python cities/gideon/interior/pack.py work/Gideon OUT [ROOM...]      room.json, solids.json, shell.npz of each room
    python cities/gideon/interior/pack.py --open FOLDER...               shell.npz -> shell.npy, beside it

room.json is the build's own record in the form docs/furnish-while-building.md names: every reserve has an `id`, each bed place is a `berth`,
the door is in `doors`, and `zones` are the clear floors the room's own spots stand on. `uses` starts empty: whoever furnishes the room writes it.
shell.npz is the drawn room to the nearest centimetre, with the material of each triangle. All of it is ours, made by kits/blackwood."""
import json
import re
import sys
from collections import Counter
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'kits/core'))
GRID = .01
BED = re.compile(r'(^|[- ])(beds?|bunks?|berth|bedroll)\b|Bed$|Bedroll$|Mat$|Cot$|Berth$', re.I)
KEEP = ('name', 'operator', 'arrival', 'checks', 'routes', 'views', 'gates', 'lights')


def turn(a):
    c, s = cos(a), sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def shell(atlas):
    """(solids as rows of middle, size, turn; triangles; material of each; the materials' names)"""
    city = json.loads((atlas / 'city.json').read_text())
    v = np.memmap(atlas / 'city0.bin', mode='r', dtype='<f4').reshape(-1, 8)
    solids, tris, mat, names = [], [], [], []
    for key, x, y, z, a, _, *w in city['layout']:
        p, R, w = city['pieces'][key], turn(a), np.array(w, float)
        for h in p['hulls']:
            solids.append(((np.array(h[:3]) * w) @ R.T + (x, y, z), np.abs(np.array(h[3:6]) * w), R @ np.reshape(h[6:], (3, 3))))
        for m, i, k in p['0']:
            t = np.array(v[i // 32:i // 32 + k, :3], float) * w @ R.T + (x, y, z)
            if m not in names:
                names.append(m)
            tris.append(t.reshape(-1, 3, 3))
            mat.append(np.full(len(t) // 3, names.index(m), 'u1'))
    return solids, np.concatenate(tris), np.concatenate(mat), names


def pressed(t, m, grid=GRID):
    """The triangles on a grid, without the ones that close up on it or are drawn twice: (corners, triangles, material)."""
    q = np.round(t / grid).astype('i4')
    ok = np.linalg.norm(np.cross(q[:, 1] - q[:, 0].astype(float), q[:, 2] - q[:, 0].astype(float)), axis=1) > 0
    q, m = q[ok], m[ok]
    v, f = np.unique(q.reshape(-1, 3), axis=0, return_inverse=True)
    f = f.reshape(-1, 3)
    _, i = np.unique(np.sort(f, 1), axis=0, return_index=True)
    return v.astype('i2'), f[i].astype('u4'), m[i]


def zones(world, spots):
    """The clear floors the room's spots stand on: one box to a storey's connected floor."""
    pts = np.array([p[:3] for p in spots], float)
    lo, hi, out = pts[:, :2].min(0) - 6, pts[:, :2].max(0) + 6, []
    n = np.ceil((hi - lo) / .1).astype(int)
    g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 2) * .1 + lo + .05
    levels = []
    for z in sorted(pts[:, 2]):
        if not levels or z - levels[-1] > .25:
            levels.append(z)
    for z in levels:
        down = world.cast(np.column_stack((g, np.full(len(g), z + 1.))), [0, 0, -1])
        up = world.cast(np.column_stack((g, np.full(len(g), z + 1.))), [0, 0, 1])
        ok = (np.abs(down - 1) < .1) & (up > .7) & (up < 25)
        for h in (.3, 1., 1.6):                        # a wall's own foot is no floor
            ok[ok] = ~world.inside(np.column_stack((g[ok], np.full(ok.sum(), z + h))))
        lab, _ = ndi.label(ok.reshape(n))
        done = set()
        for p in pts[np.abs(pts[:, 2] - z) < .25]:
            i = np.argwhere(lab > 0)
            if not len(i):
                break
            d = np.linalg.norm((i + .5) * .1 + lo - p[:2], axis=1)
            k = lab[tuple(i[d.argmin()])]
            if d.min() > .5 or k in done:
                continue
            done.add(k)
            c = np.argwhere(lab == k)
            if len(c) < 60:
                continue
            a, b = c.min(0) * .1 + lo, (c.max(0) + 1) * .1 + lo
            room = np.median(up.reshape(n)[lab == k]) + 1
            out.append(dict(zone=chr(65 + len(out)) if len(out) < 26 else f'A{len(out)}', lo=[*a.round(2).tolist(), round(float(z), 3)], hi=[*b.round(2).tolist(), round(float(z + room), 2)],
                            floor=round(len(c) * .01, 1), headroom=round(float(room), 2)))
    return out


def record(room, world, name):
    out = dict(shell=name, title=room.get('name') or name, slot=room.get('slot'), turns='counter-clockwise seen from above, radians; a turned thing looks along its own +y')
    out.update({k: room[k] for k in KEEP if k in room and k != 'name'})
    t = room['transform']
    out['doors'] = [dict(slot=room.get('slot'), base=room.get('door'), kind='entry', position=t, arrival=room['arrival'])]
    seen, res = Counter(), []
    for q in room.get('reserves') or []:
        i = re.sub(r'([a-z])([A-Z])', r'\1-\2', q['role']).replace(' ', '-').lower()
        seen[i] += 1
        res.append({**q, 'id': i if seen[i] == 1 else f'{i}-{seen[i]}', 'role': 'berth' if BED.search(q['role']) else q['role'], 'was': q['role'], 'built': False})
    out['reserves'] = res
    out['zones'] = zones(world, [room['arrival'], *(room.get('checks') or {}).values(), *(p for r in (room.get('routes') or {}).values() for p in (r[0], r[-1]))])
    out['uses'], out['serves'], out['walls'] = [], [f'room-{name.lower()}'], []
    return out


def pack(work, out, only):
    from furnish.check import write_solids
    from furnish.put import Drawn
    for d in sorted((Path(work) / 'atlas/rooms').iterdir()):
        if not (d / 'room.json').exists() or only and d.name not in only:
            continue
        o = Path(out) / d.name
        o.mkdir(parents=True, exist_ok=True)
        solids, t, m, names = shell(d / 'atlas')
        write_solids(o / 'solids.json', solids)
        rec = record(json.loads((d / 'room.json').read_text()), Drawn(t.astype('f4'), solids), d.name)
        (o / 'room.json').write_text(json.dumps(rec, separators=(',', ':')).replace('},{', '},\n{').replace(',"', ',\n"', 1) + '\n')
        v, f, m = pressed(t, m)
        np.savez_compressed(o / 'shell.npz', v=v, f=f, m=m, names=names)
        print(d.name, len(t), '->', len(f), 'triangles', round((o / 'shell.npz').stat().st_size / 1e6, 2), 'MB', [(z['zone'], z['lo'], z['hi'], z['floor']) for z in rec['zones']], flush=True)


def opened(folder):
    s = np.load(Path(folder) / 'shell.npz')
    return s['v'].astype('f4')[s['f']] * GRID, s['m'], s['names'].tolist()


def windows(folder):
    """Where the room's glass is, for the check that nothing is hung over it: [{at, size [wide, high], yaw}], from its drawn panes."""
    t, m, names = opened(folder)
    t = t[np.isin(np.array(names)[m], ['quarry', 'glaze'])]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    long = np.linalg.norm(n, axis=1)
    n, t = n / np.maximum(long, 1e-9)[:, None], t[long > 2e-3]
    n, out = n[long > 2e-3], []
    yaw = np.round(np.round(np.arctan2(n[:, 0], -n[:, 1]) / (np.pi / 36)) % 36 * np.pi / 36, 4)
    for a in np.unique(yaw[np.abs(n[:, 2]) < .3]):
        q, u = t[(yaw == a) & (np.abs(n[:, 2]) < .3)], np.array([np.cos(a), np.sin(a)])
        w = np.array([-u[1], u[0]])
        while len(q):                                      # one opening at a time: every pane within a hand of it
            lo = hi = None
            take = np.zeros(len(q), bool)
            take[0] = True
            while True:
                p = q[take].reshape(-1, 3)
                p = np.column_stack((p[:, :2] @ u, p[:, :2] @ w, p[:, 2]))
                lo, hi = p.min(0) - .15, p.max(0) + .15
                c = q.mean(1)
                k = np.column_stack((c[:, :2] @ u, c[:, :2] @ w, c[:, 2]))
                more = take | ((k > lo) & (k < hi)).all(1)
                if (more == take).all():
                    break
                take = more
            lo, hi = lo + .15, hi - .15
            if min((hi - lo)[[0, 2]]) > .45:
                c = (lo + hi) / 2
                out.append(dict(at=[round(float(v), 3) for v in (*(u * c[0] + w * c[1]), c[2])], size=[round(float(hi[0] - lo[0]), 3), round(float(hi[2] - lo[2]), 3)], yaw=round(float(a), 4), deep=.5))
            q = q[~take]
    return out


if __name__ == '__main__':
    if sys.argv[1] == '--open':
        for d in sys.argv[2:]:
            np.save(Path(d) / 'shell.npy', opened(d)[0])
    elif sys.argv[1] == '--windows':
        for d in sys.argv[2:]:
            (Path(d) / 'windows.json').write_text('[' + ',\n '.join(json.dumps(w) for w in windows(d)) + ']\n')
    else:
        pack(sys.argv[1], sys.argv[2], set(sys.argv[3:]))
