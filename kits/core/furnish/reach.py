"""Whether a person can come to everything in a furnished room and use it: the room walked with its furniture standing, in its own collision.

The plan check (check.py) holds each way to 61 cm on the plan. This walks the solid room instead, so it also finds a bed on a ledge nobody climbs, a chest
behind a rail, and a jar that shuts the one gap between two tables.

    u = Used(room_record, read_solids('solids.json')); lost, by = u.culprit(things)

`things`: the furniture as put.Thing, in the order it was placed. `lost`: the ids of beds, seats, tables, chests and stations that nobody can walk to on the
floor they stand on. `by`: the one thing to move first. Move it and ask again. A fitter asks after every round and moves `by` to its next place.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
S = .10                                                # the walk's grid
BODY, HEAD, STEP = .30, 1.85, .30                      # a walker's half width, height and the step he takes


def volume(boxes):
    lo = np.min([np.asarray(c) - np.abs(r) @ np.asarray(s) / 2 for c, s, r in boxes], 0) - .3
    hi = np.max([np.asarray(c) + np.abs(r) @ np.asarray(s) / 2 for c, s, r in boxes], 0) + .3
    V = np.zeros(np.ceil((hi - lo) / S).astype(int) + 1, bool)
    n = np.array(V.shape)
    for c, s, r in boxes:
        c, s = np.asarray(c, float), np.asarray(s, float)
        h = np.abs(r) @ s / 2
        a, b = np.maximum(np.floor((c - h - lo) / S).astype(int), 0), np.minimum(np.ceil((c + h - lo) / S).astype(int) + 1, n)
        g = np.stack(np.meshgrid(*(np.arange(p, q) for p, q in zip(a, b)), indexing='ij'), -1) * S + lo + S / 2
        V[tuple(slice(p, k) for p, k in zip(a, b))] |= (np.abs((g - c) @ r) <= s / 2 + (.02, .02, 1e-6)).all(-1)
    return V, lo


def walk(V, body=BODY):
    """Where a body stands, and the island each such place belongs to (the walk of roomcell/prove.py)."""
    k, n, lift = int(round(body / S)), int(round(HEAD / S)), int(round(STEP / S))
    y, x = np.mgrid[-k:k + 1, -k:k + 1]
    fat = ndi.binary_dilation(V, (x * x + y * y <= k * k)[:, :, None])
    top = np.zeros_like(V)
    top[:, :, 1:] = V[:, :, :-1] & ~V[:, :, 1:]
    clear = np.ones_like(V)
    for i in range(k + 2, n):
        q = np.ones_like(V)
        q[:, :, :-i] = ~fat[:, :, i:]
        clear &= q
    ok = top & clear
    ident = np.full(V.shape, -1)
    ident[ok] = np.arange(ok.sum())
    I, J = [], []
    for ax in (0, 1):
        for dz in range(-lift, lift + 1):
            a, b = [slice(None)] * 3, [slice(None)] * 3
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


def near(lab, lo, p, r=.5, up=.45):
    c = (np.asarray(p, float) - lo) / S
    k, h = int(np.ceil(r / S)), int(np.ceil(up / S))
    a, b = np.maximum(np.round(c - (k, k, h)).astype(int), 0), np.round(c + (k, k, h)).astype(int) + 1
    w = lab[a[0]:b[0], a[1]:b[1], a[2]:b[2]]
    return set(np.unique(w[w >= 0]).tolist())


def fill(V, lo, things):
    """The furniture made solid in the same grid: each band of its outline. What lies flat is walked over."""
    from shapely import contains_xy
    from shapely.geometry import Polygon
    for t in things:
        for a, b, outs in t.layers():
            if t.piece['kind'] == 'rug' or b-t.pose[2] < .06: continue
            z = slice(max(int((a-lo[2])/S), 0), int(np.ceil((b-lo[2])/S)))
            for o in outs:
                g = Polygon(o).buffer(0); p, q = (np.array(g.bounds).reshape(2, 2)-lo[:2])/S; i, j = np.arange(max(int(p[0]), 0), min(int(q[0])+2, V.shape[0])), np.arange(max(int(p[1]), 0), min(int(q[1])+2, V.shape[1])); X, Y = np.meshgrid(i, j, indexing='ij'); m = contains_xy(g, (X+.5)*S+lo[0], (Y+.5)*S+lo[1]); V[X[m], Y[m], z] = True


class Used:
    """Whether someone who comes in can walk to every bed, seat and work place of a room and stand there on its own floor. A gap of half a metre to 60 cm passes
    here, by the grid; the check's own ways hold every one to 61 cm on the plan."""
    def __init__(self, rec, solids): self.V, self.lo = volume(solids); self.doors = [d['arrival'][:3] for d in rec['doors']]

    def asked(self, things):
        T = {t.row['id']: t for t in things}; out = []
        for i, t in T.items():
            E = t.piece.get('enter') or t.piece.get('use')
            if not E or t.on in T or t.piece['kind'] in ('hung', 'over', 'small') or 'hung' in t.row['put'] or t.piece['kind'] == 'shelf' and t.pose[2]-min(o.pose[2] for o in T.values()) > .5 and 'height' in t.row['put']: continue
            if 'enter' not in t.piece and any(o.row['put'].get('at') == i and o.row.get('role') == 'seat' for o in things): continue          # used from its seats, each asked for itself
            out.append(t)
        return out

    def lost(self, ask, things):
        V = self.V.copy(); fill(V, self.lo, things); lab = walk(V, .25); home = set.intersection(*(near(lab, self.lo, d, .4) for d in self.doors))
        return [t.row['id'] for t in ask if not any(near(lab, self.lo, [*t.world(e['stand']), t.pose[2]], .32, .25) & home for e in t.piece.get('enter') or t.piece['use'])]

    def culprit(self, things):
        """(what is lost, the thing to move): the first of the things, in the order they were placed, that shuts somebody out; what can be reached in no
        empty room is itself the one to move."""
        ask = self.asked(things); bad = self.lost(ask, things)
        if not bad: return [], None
        ask = [t for t in ask if t.row['id'] in bad]; alone = self.lost(ask, [])
        if alone: return bad, alone[-1]
        a, b = 0, len(things)          # the first a shut nothing, the first b do
        while b-a > 1:
            c = (a+b)//2
            if self.lost(ask, things[:c]): b = c
            else: a = c
        return bad, things[b-1].row['id']
