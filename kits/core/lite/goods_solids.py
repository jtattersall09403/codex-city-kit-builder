"""Finished models whose goods would fall, given solids that carry them; nothing is drawn again and every drawn block stays.

    python kits/core/lite/goods_solids.py <folder of models> <folder to write to> [name or prefix ...] [--every] [--dry]

    python kits/core/lite/goods_solids.py <folder of models> <folder to write to> --at <points.json>

`--at` is for a piece too big to be read whole, a room's shell with its shelves and sills in one model: {model: [[x, y, z], ...]}, the
spots in the model's own metres where goods lie on what is drawn and nothing solid. Only what lies within WINDOW of a spot is read and cured.

Without names it takes each piece whose name says goods lie on it (shelved.carries); a name or prefix takes a piece whatever it is
called. Only a changed model is written. It prints each one with its solids before and after, and at the end what still drops its goods (exit 1).
"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import nif, shelved
WINDOW = .7                                                               # m to each side of a spot


def clip(T, lo, hi):
    """The parts of the triangles inside an upright window."""
    k = (T[:, :, :2].max(1) > lo[:2]).all(1) & (T[:, :, :2].min(1) < hi[:2]).all(1) & (T[:, :, 2].max(1) > lo[2]) & (T[:, :, 2].min(1) < hi[2]); T = T[k]
    whole = (T[:, :, :2] >= lo[:2]).all((1, 2)) & (T[:, :, :2] <= hi[:2]).all((1, 2)); out = [T[whole]]
    for t in T[~whole]:
        P = list(t)
        for a, v, up in ((0, lo[0], 1), (0, hi[0], -1), (1, lo[1], 1), (1, hi[1], -1)):
            Q = []
            for p, q in zip(P, P[1:]+P[:1]):
                d, e = (p[a]-v)*up, (q[a]-v)*up
                if d >= 0: Q.append(p)
                if d*e < 0: Q.append(p+(q-p)*d/(d-e))
            P = Q
            if len(P) < 3: break
        if len(P) > 2: out.append(np.array([(P[0], P[i], P[i+1]) for i in range(1, len(P)-1)]))
    return np.concatenate(out)


def spots(a):
    """One big model cured round the spots its goods lie at."""
    f, to, pts, dry = a
    try: T, B, H, kind = nif.seen(f)
    except RuntimeError as e: return f.stem, None, str(e)
    n, bad, done = len(B)+len(H), [], []
    for p in np.asarray(pts, float):
        if any(np.abs(p[:2]-q[:2]).max() < WINDOW/2 and abs(p[2]-q[2]) < .2 for q in done): continue
        done.append(p); lo, hi = p-[WINDOW, WINDOW, .7], p+[WINDOW, WINDOW, 1.2]; up = np.array([0, 0, 1-p[2]]); W = clip(T, lo, hi)+up; c = np.array([[b[0], b[1], b[2]] for b in B]); r = np.array([np.hypot(b[3], b[4])/2 for b in B])
        k = np.flatnonzero((np.abs(c[:, :2]-p[:2]).max(1) < WINDOW+r) & (np.abs(c[:, 2]-p[2]) < 1.2+np.array([b[5] for b in B])/2)) if len(B) else []; near = [[*(np.array(B[i][:3])+up), *B[i][3:]] for i in k]
        if not len(W): bad.append(f'nothing drawn at {p.round(2).tolist()}'); continue
        new, _ = shelved.shelved(W, near); left = [t for t in shelved.fallen(W, new, []) if t[1][0]-.05 < p[0] < t[1][1]+.05 and t[1][2]-.05 < p[1] < t[1][3]+.05]
        B = [b for i, b in enumerate(B) if i not in set(k)]+[[*(np.array(b[:3])-up), *b[3:]] for b in new]
        if left: bad.append(f'{p.round(2).tolist()}')
    if not dry: nif.resolid([dict(path=f, to=to, solid=kind, boxes=B, hulls=H)])
    return f.stem, (n, len(B)+len(H), len(done)), '; '.join(bad)


def one(a):
    f, to, dry = a
    try: T, B, H, kind = nif.seen(f)
    except RuntimeError as e: return f.stem, None, str(e)
    try:
        was = shelved.fallen(T, B, H)
        if not was: return f.stem, None, ''
        b, h = shelved.shelved(T, B, H); left = shelved.fallen(T, b, h)
        while left:                                                       # a solid that is no upright box and fills the room over a board goes: the boards bear, and stop a walker
            over = [i for i, q in enumerate(h) if any(o > u and shelved.held((*at, z, 1.), [], [q])[1] > .05 for z, at, u, o in left)]
            if not over: break
            b, h = shelved.shelved(T, b, [q for i, q in enumerate(h) if i not in over]); left = shelved.fallen(T, b, h)
    except ValueError as e: return f.stem, None, str(e)
    if not dry: nif.resolid([dict(path=f, to=to, solid=kind, boxes=b, hulls=h)])
    return f.stem, (len(B)+len(H), len(b)+len(h), len(was)), '; '.join(f'{z} m {at}' for z, at, *_ in left)


def main(argv):
    dry = '--dry' in argv; at = json.loads(Path(argv.pop(argv.index('--at')+1)).read_text()) if '--at' in argv else None; src, out, *names = [a for a in argv if not a.startswith('--')]; src, out = Path(src), Path(out); nif.writer()
    fs = [f for f in sorted(src.rglob('*.nif')) if '_lod' not in f.stem.lower() and (any(f.stem.startswith(n) for n in names) if names else shelved.carries(dict(path=f)))]
    if at is not None: fs = [f for f in sorted(src.rglob('*.nif')) if f.stem in at and f.parent.name != 'solids']
    done, before, after, bad = 0, 0, 0, []
    with ProcessPoolExecutor(2) as ex:
        for k, got, left in ex.map(*((one, [(f, out/f.relative_to(src), dry) for f in fs]) if at is None else (spots, [(f, out/f.relative_to(src), at[f.stem], dry) for f in fs])), chunksize=4 if at is None else 1):
            if got: done += 1; before += got[0]; after += got[1]; print(f'{k}: solids {got[0]} to {got[1]}, tops that dropped goods {got[2]}'+(f'; STILL: {left}' if left else ''), flush=True)
            if left: bad.append(k)
            if left and not got: print(f'{k}: {left}', flush=True)
    print(f'{len(fs)} pieces read, {done} changed, their solids {before} to {after}; {len(bad)} still wrong: {", ".join(bad[:30])}'); return 1 if bad else 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
