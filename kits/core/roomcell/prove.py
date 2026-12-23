"""Prove a laid room from its own collision: a body can walk from every door to every use, and no spot has too many lights.

The room becomes a block of 10 cm voxels. A surface is walkable where a body 0.6 m wide and 1.85 m tall stands clear; two neighbours
join where the step between them is 0.3 m or less.
"""
from math import ceil, cos, hypot, sin
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from .mesh import U

S = .10
BODY, HEAD, STEP = .30, 1.85, .30
# Reach in metres, strength, colour, whether it may cast shadows. Order is the order they are granted.
LIGHTS = dict(fire=(7.5, 1.6, (1, .53, .22), 1), daylight=(6.5, 1.3, (1, .87, .68), 0), well=(9., 2., (.86, .93, 1), 1), flame=(4.6, .9, (1, .56, .25), 0))
MOST = 5                                               # lights reaching one spot; the game's own rooms stop at six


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
    for i in range(lift + 2, n):                       # a flight's next treads may stand within the body's reach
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


def lights(room):
    """Grant lights in order of worth until a spot would be reached by too many. The rest keep their flame and throw no light."""
    cells = room.spots()
    count = np.zeros(len(cells), int)
    out = []
    ks = [dict(k, kind='well' if k.get('down') else k['role']) for k in room.sockets() if k['role'] in LIGHTS]
    order = dict(fire=0, well=1, daylight=2, flame=3)
    for k in sorted(ks, key=lambda k: (order[k['kind']], k['at'])):
        reach, power, colour, shadow = LIGHTS[k['kind']]
        p = np.array(k['at'])
        hit = np.linalg.norm(cells - p, axis=1) < reach
        if k['kind'] == 'flame' and any(o['kind'] == 'flame' and np.linalg.norm(p - o['at']) < 2.6 for o in out) or (count[hit] >= MOST).any():
            continue
        count += hit
        out.append(dict(kind=k['kind'], at=[round(float(v), 3) for v in p], radius=reach, power=power, colour=colour,
                        shadow=bool(shadow and sum(o['shadow'] for o in out) < 2), yaw=round(k['yaw'], 4)))
    return out, int(count.max()) if len(count) else 0


def prove(room):
    faults = []
    V, lo = volume(room)
    solid = []
    for u in room.uses:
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
        if not near(lab, lo, p, max(.45, s[0] / 2 if u['fill'] else .45)) & home:
            faults.append(f"{u['id']}: cannot be walked to")
    return faults
