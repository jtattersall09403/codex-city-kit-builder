"""Soot where the fires of a room are: the few pieces near a hearth are copied and darkened by the shared weather, in vertex colour.

`soot(room)` runs once a room is laid. A copied piece is one more model and not one more draw. `most` caps the copies for a fire.
"""
import copy
from math import cos, sin
import numpy as np
from lite.weather import Climate, factor
from .mesh import U

KIND = dict(timber='timber', plaster='plaster', mat='reed', screen='reed', rubble='rough', ashlar='stone')
SKIP = ('sky', 'glass', 'water')


def _split(tri, near, step):
    """Halve long edges until a triangle near the fire is small enough to hold a gradient."""
    out, todo = [], list(tri)
    while todo:
        P, UV, N, C = todo.pop()
        e = np.linalg.norm(P - np.roll(P, -1, 0), axis=1)
        k = int(e.argmax())
        if e[k] <= step or not near(P):
            out.append((P, UV, N, C))
            continue
        a, b, c = k, (k + 1) % 3, (k + 2) % 3
        for q in ((a, None, c), (None, b, c)):
            todo.append(tuple(np.stack([(X[a] + X[b]) / 2 if i is None else X[i] for i in q]) for X in (P, UV, N, C)))
    return out


def soot(room, climate=Climate(damp=.6, foot=0., green=0., runs=0., dust=0., moss=0., bleach=0., soot=.95, patch=0.), most=4, step=.62):
    fires = [(*k['at'][:2], k['at'][2], k.get('soot', 1.25)) for k in room.sockets() if k['role'] == 'fire']
    if not fires:
        return
    dark = []
    for n, (key, x, y, z, a) in enumerate(room.items):
        p = room.pieces[key]
        if not p.tri or any(s['role'] == 'fire' for s in p.sockets):
            continue
        R = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])
        world = lambda q, R=R, o=(x, y, z): q @ R.T + o
        V = world(np.concatenate([np.array([t[0] for t in q]).reshape(-1, 3) for q in p.tri.values()]))
        lo, hi = V.min(0), V.max(0)
        for f, (fx, fy, fz, r) in enumerate(fires):
            at = np.clip((fx, fy, fz + 1.2), lo, hi)
            far = np.hypot(at[0] - fx, at[1] - fy)
            if far < r * 1.1 and hi[2] > fz + .4 and lo[2] < fz + 3.6:
                area = min(hi[0], fx + r) - max(lo[0], fx - r) + min(hi[1], fy + r) - max(lo[1], fy - r)
                dark.append((f, far - .5 * area, n, R))
    left = {f: most for f in range(len(fires))}
    done = {}
    for f, _, n, R in sorted(dark, key=lambda q: q[:3]):
        if left[f] <= 0 or n in done:
            continue
        left[f] -= 1
        done[n] = R
    for n, R in done.items():
        key, x, y, z, a = room.items[n]
        p = copy.copy(room.pieces[key])
        p.key = f'{key}-soot{n}'
        o = np.array((x, y, z))
        p.tri = {}
        near = lambda P: min(np.hypot(*(P.mean(0) @ R.T + o)[:2] - (fx, fy)) for fx, fy, *_ in fires) < 1.9
        for m, q in room.pieces[key].tri.items():
            q = q if m in SKIP or m == 'relief' else _split(q, near, step)
            if m not in SKIP:
                P, N = (np.array([t[i] for t in q]).reshape(-1, 3) @ R.T for i in (0, 2))
                k = factor(P + o, N, climate, KIND.get(m, 'stone'), fires=fires, indoors=True).reshape(-1, 3, 3)
                q = [(t[0], t[1], t[2], np.minimum(t[3] * k[i], 1)) for i, t in enumerate(q)]
            p.tri[m] = q
        room.pieces[p.key] = p
        room.items[n] = (p.key, x, y, z, a)
    used = {i[0] for i in room.items} | {i[0] for i in (getattr(room, 'other', None) or {}).get('put', ())}
    for k in [k for k in room.pieces if k not in used]:
        del room.pieces[k]
