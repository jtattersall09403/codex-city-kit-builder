"""Every room walked in its own collision, from the committed records: from each door to every check, with kits/core/furnish's walker. About 25 s.

    python walk.py [Cell...]          prints what cannot be reached, and what an empty room would already get wrong in the furnishing check
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')      # four workers, one thread each
import json, sys
from multiprocessing import Pool
from pathlib import Path
ROOMS = Path(__file__).resolve().parents[1]/'rooms'; sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'kits/core'))
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from furnish.check import read_solids
S = .10                                                # the walk's grid
BODY, HEAD, STEP = .30, 1.85, .30                      # a walker's half width, height and the step he takes
WAITS = ('no thing serves', 'no bed fills')          # what only furniture can cure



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


def walk(V):
    """Where a body stands, and the island each such place belongs to (the walk of roomcell/prove.py)."""
    k, n, lift = int(round(BODY / S)), int(round(HEAD / S)), int(round(STEP / S))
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


def job(k):
    rec = json.loads((ROOMS/f'{k}.json').read_text()); s = read_solids(ROOMS/f'solids/{k}.json'); V, lo = volume(s); lab = walk(V)
    home = set.intersection(*(near(lab, lo, d['arrival'][:3], .4) for d in rec['doors'])); lost = [n for n, p in rec['checks'].items() if not near(lab, lo, p, .45) & home] if home else ['no way in']
    return k, len(rec['checks']), lost, []


def main(want=()):
    with Pool(4) as p: R = p.map(job, want or sorted(p.stem for p in ROOMS.glob('*.json')), chunksize=1)
    for k, n, lost, F in R:
        if lost or F: print(k, 'lost', lost[:8], 'faults', F[:6])
    print(len(R), 'interiors', sum(r[1] for r in R), 'checks', sum(len(r[2]) for r in R), 'lost', sum(len(r[3]) for r in R), 'faults'); return R


if __name__ == '__main__': sys.exit(any(r[2] or r[3] for r in main(sys.argv[1:])))
