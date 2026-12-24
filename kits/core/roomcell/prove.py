"""Prove a laid room from its own collision: a body can walk from every door to every use, and no spot has too many lights.

The room becomes a block of 10 cm voxels. A surface is walkable where a body 0.6 m wide and 1.85 m tall stands clear; two neighbours
join where the step between them is 0.3 m or less.
"""
from math import ceil, cos, hypot, sin
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from lite import fire as Fire
from .mesh import U

S = .10
BODY, HEAD, STEP = .30, 1.85, .30
# Reach in metres, strength, colour, whether it may cast shadows. A fire's reach and colour are the game's own (lite/fire.py).
LIGHTS = dict(cold=(5.5, 1.2, (.42, .74, 1), 0), fire=(6.5, 1.6, (1, .53, .22), 1), daylight=(4.8, 1.3, (1, .87, .68), 0), well=(6.4, 2., (.86, .93, 1), 1), flame=(3.7, 1., (1, .56, .25), 0))
MOST = 5                                               # lights reaching one spot; the game stops at six and the furnishing keeps one


def boxes(room):
    for key, x, y, z, a in room.items:
        c, s = cos(a), sin(a)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        for at, size, r in room.pieces[key].boxes:
            yield R @ at + (x, y, z), np.array(size), R @ r


def volume(room, extra=()):
    B = [*boxes(room), *extra]
    lo = np.min([c - np.abs(r) @ s / 2 for c, s, r in B], 0) - .3
    hi = np.max([c + np.abs(r) @ s / 2 for c, s, r in B], 0) + .3
    n = np.ceil((hi - lo) / S).astype(int) + 1
    V = np.zeros(n, bool)
    for c, s, r in B:
        h = np.abs(r) @ s / 2
        a = np.maximum(np.floor((c - h - lo) / S).astype(int), 0)
        b = np.minimum(np.ceil((c + h - lo) / S).astype(int) + 1, n)
        g = np.stack(np.meshgrid(*(np.arange(p, q) for p, q in zip(a, b)), indexing='ij'), -1) * S + lo + S / 2
        q = np.abs((g - c) @ r)
        V[tuple(slice(p, k) for p, k in zip(a, b))] |= (q <= s / 2 + (.02, .02, 1e-6)).all(-1)
    return V, lo


def walk(V):
    """Walkable surfaces and the island each belongs to."""
    k = int(round(BODY / S))
    y, x = np.mgrid[-k:k + 1, -k:k + 1]
    disc = (x * x + y * y <= k * k)[:, :, None]
    fat = ndi.binary_dilation(V, disc)
    n = int(round(HEAD / S))
    lift = int(round(STEP / S))
    top = np.zeros_like(V)
    top[:, :, 1:] = V[:, :, :-1] & ~V[:, :, 1:]
    clear = np.ones_like(V)
    for i in range(k + 2, n):                          # a flight's next treads may stand within the body's reach: they rise as they run
        q = np.ones_like(V)
        q[:, :, :-i] = ~fat[:, :, i:]
        clear &= q
    ok = top & clear
    ident = np.full(V.shape, -1)
    ident[ok] = np.arange(ok.sum())
    I, J = [], []
    for ax in (0, 1):
        for dz in range(-lift, lift + 1):
            a = [slice(None)] * 3
            b = [slice(None)] * 3
            a[ax], b[ax] = slice(0, -1), slice(1, None)
            if dz > 0:
                a[2], b[2] = slice(0, -dz), slice(dz, None)
            elif dz < 0:
                a[2], b[2] = slice(-dz, None), slice(0, dz)
            p, q = ident[tuple(a)], ident[tuple(b)]
            m = (p >= 0) & (q >= 0)
            I.append(p[m])
            J.append(q[m])
    N = int(ok.sum())
    I, J = np.concatenate(I), np.concatenate(J)
    _, lab = connected_components(coo_matrix((np.ones(len(I)), (I, J)), shape=(N, N)), directed=False)
    out = np.full(V.shape, -1)
    out[ok] = lab
    return out


def near(lab, lo, p, r=.75, up=.45):
    """Islands with a standing place near a point."""
    c = ((np.asarray(p) - lo) / S)
    k, h = int(ceil(r / S)), int(ceil(up / S))
    a = np.maximum(np.round(c - (k, k, h)).astype(int), 0)
    b = np.round(c + (k, k, h)).astype(int) + 1
    w = lab[a[0]:b[0], a[1]:b[1], a[2]:b[2]]
    return set(np.unique(w[w >= 0]).tolist())


def fires(room):
    """Every fire of the room as a row of docs/fire-kit.md, before it is known which of them give light.

    A fixture's `fire` or `flame` socket says kind and width; `bed` is how far behind and above it the coals or the wick lie. Where a socket has a
    `mouth`, its light stands at the socket itself, before the recess the flame burns in."""
    out, n = [], {}
    for k in room.sockets():
        if k['role'] not in ('fire', 'flame'):
            continue
        b, (x, y, z), w = k.get('bed', (0, 0)), k['at'], k.get('fire', 'candle')
        n[w] = n.get(w, 0) + 1
        r = dict(id=f'{w}-{n[w]}', kind=w, at=[round(float(v), 3) for v in (x - sin(k['yaw']) * b[0], y + cos(k['yaw']) * b[0], z + b[1])])
        if k.get('width'):
            r['width'] = k['width']
        r['light'] = True
        if k.get('mouth'):
            r['light_at'] = [round(float(v), 3) for v in k['at']]
        out.append(dict(r, fixture=k['piece']))
    return out


def lit(room):
    """(the room's fires with `light` settled, its other lights, the most that reach one spot)"""
    L, most = lights(room)
    on, rows = {l['fire']: l for l in L if 'fire' in l}, fires(room)
    for r in rows:
        if r['id'] not in on:
            r['light'], r['why'] = False, 'its neighbours light this place, up to the most lights one spot may have'
            r.pop('light_at', None)
        elif on[r['id']]['shadow']:
            r['shadow'] = True
    return rows, [l for l in L if 'fire' not in l], most


def lights(room, most=None):
    """Grant fires first, then the light that shows most of what is still dim, until a spot would be reached by too many. The rest keep their flame and throw no light."""
    cells = room.spots()
    count = np.zeros(len(cells), int)
    out = []
    ks = [dict(k, kind='well' if k.get('down') else k['role']) for k in room.sockets() if k['role'] in LIGHTS and k['role'] not in ('fire', 'flame')]
    ks += [dict(kind='flame' if q['kind'] == 'candle' else 'fire', fire=q['fire'], at=q['at'], yaw=0., reach=q['radius'], colour=q['colour']) for q in Fire.lights(fires(room))]
    for k in ks:                                       # a window of an upper floor lights that floor and does not use up a place below it
        if k['kind'] == 'daylight' and k['at'][2] > 3.66:
            k.setdefault('reach', 3.9)
    order = dict(fire=0, cold=0, well=.2, flame=1, daylight=3)      # what a person lives by after dark comes first
    rank = {}                                          # the first window or roof well of a floor comes before its lamps
    for k in sorted(ks, key=lambda k: (-k.get('w', 1), k['at'])):
        f = k['kind'] in ('well', 'daylight'), round(k['at'][2] / 3.66 - .3)
        rank[id(k)] = .5 if k['kind'] == 'daylight' and f not in rank else order[k['kind']]
        rank[f] = 1
    left = sorted(ks, key=lambda k: (rank[id(k)], k['at']))
    far = lambda k: np.linalg.norm(cells - np.array(k['at']), axis=1) / k.get('reach', LIGHTS[k['kind']][0])
    away = {id(k): far(k) for k in left}
    dim = np.ones(len(cells), bool)
    used = [np.array(a['at']) + (0, 0, 1) for a in room.areas if not a['use'].startswith('store')]
    near_ = lambda k: {i for i, a in enumerate(used) if np.linalg.norm(a - k['at']) < k.get('reach', 4.55)} if k['kind'] in ('fire', 'flame', 'cold') else set()
    lamp = {id(k): near_(k) for k in left}
    want = set(range(len(used)))
    while left:                                        # fires, then a flame for each part used after dark, then whatever shows most that is still dim
        k = left.pop(0) if rank[id(left[0])] < 1 else left.pop(max(range(len(left)), key=lambda i: (len(want & lamp[id(left[i])]), (dim & (away[id(left[i])] < .8)).sum(), -i)))
        reach, power, colour, shadow = LIGHTS[k['kind']]
        reach = k.get('reach', reach)
        p = np.array(k['at'])
        hit = away[id(k)] < 1
        if k['kind'] == 'flame' and any(o['kind'] == 'flame' and np.linalg.norm(p - o['at']) < 2.6 for o in out):
            continue
        if (count[hit] >= MOST).any():
            continue
        count += hit
        dim &= away[id(k)] >= .8
        want -= lamp[id(k)]
        out.append(dict(kind=k['kind'], at=[round(float(v), 3) for v in p], radius=reach, power=power, colour=k.get('colour', colour), **(dict(fire=k['fire']) if 'fire' in k else {}),
                        shadow=bool(shadow and sum(o['shadow'] for o in out) < 2), yaw=round(k['yaw'], 4)))
    return out, int(count.max()) if len(count) else 0


def prove(room):
    faults = []
    V, lo = volume(room)
    solid = []
    for u in room.uses:
        if 'wake' in u:                                # a built bunk: its own frame stands round it
            continue
        c, s, yaw = np.array(u['position'][:3]), u['extent'], u['position'][3]
        R = np.array([[cos(yaw), -sin(yaw), 0], [sin(yaw), cos(yaw), 0], [0, 0, 1]])
        # Nothing of ours may stand in the space, a hand's breadth inside its edge.
        q = np.array([(a, b, h) for a in np.linspace(-.5, .5, max(3, int(s[0] / .12))) for b in np.linspace(-.5, .5, max(3, int(s[1] / .12))) for h in (.3, .6, .9, 1.2) if h < s[2]])
        if len(q):
            q = q * (max(s[0] - .16, .02), max(s[1] - .16, .02), 1)
            k = ((q @ R.T + c - lo) / S).astype(int)
            k = np.clip(k, 0, np.array(V.shape) - 1)
            hit = V[k[:, 0], k[:, 1], k[:, 2]].mean()
            if hit > .02:
                faults.append(f"{u['id']}: {hit:.0%} of its space is taken by the building")
        if u['fill']:
            solid.append((c + (0, 0, min(s[2], 1.) / 2 + .05), np.array([s[0], s[1], min(s[2], 1.)]), R))
    W, lo = volume(room, solid)
    lab = walk(W)
    doors = [k for k in room.sockets() if k['role'] == 'door']
    if not doors:
        faults.append('no door')
        return faults
    home = None
    for d in doors:
        p = np.array(d['at']) + (sin(d['yaw']) * 1.2, -cos(d['yaw']) * 1.2, 0)
        n = near(lab, lo, p, .4)
        home = n if home is None else home & n
    if not home:
        faults.append('the doors do not join')
        return faults
    for u in room.uses:
        c, s, yaw = u['position'][:3], u['extent'], u['position'][3]
        out = s[1] / 2 + .35 if u['fill'] else 0
        p = (c[0] + sin(yaw) * out, c[1] - cos(yaw) * out, c[2])
        if not near(lab, lo, u.get('wake', p), max(.45, s[0] / 2 if u['fill'] else .45)) & home:
            faults.append(f"{u['id']}: cannot be walked to")
    return faults


# ---- made to be furnished: docs/rooms-for-furnishing.md

def runs(room, V, lo, dx=0, dy=0, zz=0):
    """Free wall by floor: runs a piece of furniture can stand along, and runs clear to 2.05. (level, side, length, tall, corner)."""
    from .plan import RUN, START, STEP as OUT
    feat = {}
    for (i, j, d), (what, _, n, kw) in room.feat.items():
        for k in range(n):
            feat[i + RUN[d][0] * k, j + RUN[d][1] * k, d] = (what, kw, k, n)
    line = {}
    for (i, j, d), k in room.edges.items():
        if k[0] == 'rise':
            continue
        for side in ((i, j, d), (i + OUT[d][0], j + OUT[d][1], {'n': 's', 's': 'n', 'e': 'w', 'w': 'e'}[d])) if k[0] == 'in' else ((i, j, d),):
            line[side] = k[0]
    out = []
    seen = set()
    M = 9
    for s in sorted(line, key=lambda s: (s[2], s[0] * RUN[s[2]][0] + s[1] * RUN[s[2]][1])):
        if s in seen:
            continue
        i, j, d = s
        while (i - RUN[d][0], j - RUN[d][1], d) in line and line[i - RUN[d][0], j - RUN[d][1], d] == line[s]:
            i, j = i - RUN[d][0], j - RUN[d][1]
        low, tall = [], []
        while (i, j, d) in line and (i, j, d) not in seen:
            seen.add((i, j, d))
            z = room.level(i, j)
            f = feat.get((i, j, d))
            if f is None:
                m = {'n': 's', 's': 'n', 'e': 'w', 'w': 'e'}[d]
                f = feat.get((i + OUT[d][0], j + OUT[d][1], m)) if line[i, j, d] == 'in' else None
            for q in range(M):
                t = (q + .5) / M
                x = (i + START[d][0] + RUN[d][0] * t) * U
                y = (j + START[d][1] + RUN[d][1] * t) * U
                face = .16 if line[i, j, d] == 'in' else 0
                a = b = True
                if f:
                    what, kw, k, n = f
                    if what in ('door', 'opening'):
                        a = b = False
                    elif what == 'niche':
                        b = False
                        a = 'lamp' in str(room.feat) and f[3] == 1
                    elif what == 'light':
                        u = abs((k + t) - n / 2) * U
                        b = u > kw.get('w', .5) / 2 + .11
                        a = b or kw.get('z0', 1.3) >= .9
                for o in (.22, .34, .5):
                    px, py = x - OUT[d][0] * (o + face), y - OUT[d][1] * (o + face)
                    for h in (.3, .6, .9, 1.3, 1.7, 1.95):
                        v = ((np.array([px + dx, py + dy, z + zz + h]) - lo) / S).astype(int)
                        if V[tuple(np.clip(v, 0, np.array(V.shape) - 1))]:
                            b = False
                            a &= h > 1.2
                low.append(a)
                tall.append(b)
            i, j = i + RUN[d][0], j + RUN[d][1]
        for name, w in (('low', low), ('tall', tall)):
            p = 0
            while p < len(w):
                if not w[p]:
                    p += 1
                    continue
                e = p
                while e < len(w) and w[e]:
                    e += 1
                L = (e - p) * U / M
                if L >= .6:
                    out.append((round(zz + z, 2), d, round(L, 2), name == 'tall', p == 0 or e == len(w)))
                p = e
    return out


def standards(room):
    """What of the furnishing page this room does not meet."""
    faults = []
    V, lo = volume(room)
    parts = [(room, 0, 0, 0), *((r, dx * U, dy * U, z) for r, dx, dy, z in room.above)]
    R = []
    for r, dx, dy, z in parts:
        q = runs(r, V, lo, dx, dy, z)
        R += q
        n = max([x[2] for x in q], default=0)
        two = sorted((x[2] for x in q), reverse=True)
        if n < 2.4 or len(two) < 2 or two[1] < 1.4 or not any(x[4] and x[2] >= 1.2 for x in q):
            faults.append(f'floor {z:.1f}: free walls only {two[:3]}')
    for key, x, y, z, a in room.items:
        if key.startswith('Beam'):
            f = max((room_z for room_z in (0, *(p[3] for p in parts)) if room_z < z), default=0)
            if z - f < 2.6:
                faults.append(f'beam at {z - f:.2f}')
    # Ways 1.2 wide, taken at 1.0 so that a voxel's rounding does not fail a true one.
    global BODY
    keep, BODY = BODY, .50
    lab = walk(V)
    BODY = keep
    door = next(k for k in room.sockets() if k['role'] == 'door')
    home = near(lab, lo, np.array(door['at']) + (sin(door['yaw']) * 1.4, -cos(door['yaw']) * 1.4, 0), .5)
    for a in room.areas:
        if not near(lab, lo, a['at'], max(.6, min(a['size']) / 2), .3) & home:
            faults.append(f"{a['use']}: no way 1.2 wide")
    L, most = lights(room)
    for a in room.areas:
        if a['use'].startswith('store'):                # a store is not lived in after dark
            continue
        if not any(np.linalg.norm(np.array(l['at']) - a['at'] - (0, 0, 1)) < 4.6 for l in L if l['kind'] in ('fire', 'flame', 'cold')):
            faults.append(f"{a['use']}: no lamp or hearth after dark")
    return faults, R
