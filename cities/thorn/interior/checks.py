"""Every room against docs/rooms-for-furnishing.md: walks, stairs, headroom, sills, free wall. About 15 s.

    python checks.py [Cell...]
"""
import sys
from multiprocessing import Pool
import numpy as np, shapely as sh
from shapely.geometry import Point
import build
WALK = 1.2, .9               # the clear width asked for, and the least that is let through where a room is too small


def runs(r, c, tall):
    """Free lengths of wall when what is built is taken off (reserved wall counts as free: it is where furniture goes)."""
    out = []; names = {q['wall'] for q in c.reserves}
    for i in range(r.n):
        cut = sorted((a, b) for a, b, k in r.claims[i] if k in ('door', 'link', 'stair', 'well', 'inner') or tall and k in ('window', 'shop')); x = 0.
        for a, b in cut+[(r.length(i), 9e9)]:
            if a-x > .3: out.append((round(a-x, 2), i, x))
            x = max(x, b)
    return out


def job(k):
    c = build.make(build.layout.cells()[k]); bad = []; low = []
    for r in c.rooms:
        n = r.id; F = r.F; hard = sh.union_all(F.block) if F.block else sh.Polygon(); keys = [Point(p) for p in F.keys]
        built = [b for b in F.block]; free = r.floor-hard
        def joined(w):
            g = free.buffer(-w/2+.01); parts = [p for p in sh.get_parts(g)] if not g.is_empty else []
            return bool(parts) and any(all(p.distance(q) < w*.75+.35 for q in keys) for p in parts)
        ok = joined(WALK[0]); low.append((n, 'walk 1.2') if not ok and joined(WALK[1]) else (n, 'walk under .9') if not ok else None)
        for s in r.stairs:
            w = min(np.hypot(*(np.asarray(f[0])-np.asarray(f[6]))) for f in s.flights)
            if w < 1.19: low.append((n, f'stair {w:.2f} wide'))
        T = runs(r, c, True); L = runs(r, c, False); lived = r.poly.area > 14
        if lived and not any(a >= 2.4 for a, *_ in T): bad.append((n, 'no free wall of 2.4', max([a for a, *_ in T], default=0)))
        if lived and sum(a >= 1.4 for a, *_ in T) < 2: bad.append((n, 'no second free wall of 1.4'))
        for i in range(r.n):
            for h in r.holes[i]:
                if h.kind == 'window' and h.h0 < .9: bad.append((n, f'sill {h.h0:.2f}'))
                if h.kind == 'window' and min(h.s-h.w/2, r.length(i)-h.s-h.w/2) < .3 and r.length(i) > 2: bad.append((n, 'window in a corner', round(min(h.s-h.w/2, r.length(i)-h.s-h.w/2), 2)))
        if r.info.get('beam_low', 9) < 2.05: bad.append((n, 'beam', round(r.info['beam_low'], 2)))
        if r.h < 2.6: bad.append((n, 'height', r.h))
    beds = sum(q['role'] in ('berth', 'watch bunk') for q in c.reserves); fires = sum(q['use'] in ('cook', 'bake') and bool(q['fitting']) for q in c.reserves)
    return k, bad, [x for x in low if x], beds, fires


if __name__ == '__main__':
    with Pool(4) as p: R = p.map(job, sys.argv[1:] or list(build.layout.cells()))
    for k, b, l, beds, fires in R:
        if b or l: print(k, *b, *l, sep=' | ')
    L = [x[1].split()[0]+' '+x[1].split()[1] for *_, l, _, _ in [(0, 0, 0, r[2], 0, 0) for r in R] for x in l]
    print({k: L.count(k) for k in sorted(set(L))}, 'faults', sum(len(r[1]) for r in R)); print('homes with no bed:', [r[0] for r in R if not r[3]], 'no fire:', [r[0] for r in R if not r[4]])
