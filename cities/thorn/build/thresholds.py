"""Can every door be seen and used? From three steps off, a man looks at 15 points of each leaf; nothing may be met before the leaf: python thresholds.py [--kept]"""
import sys
import numpy as np
import scene
from lite import faces


def shut(p, stands=(.7, 1.1, 1.6), slack=.10):
    """[(door, share of its lines stopped, {what stops them: lines}, metres short of the leaf)], worst first, for every leaf that masonry, a step or goods hides."""
    T, who = faces.world(p.pieces, p.refs, ()); T = np.asarray(T, float); S = faces._scene(T); out = []
    for name, at, yaw, scale, own in p.refs:
        if '|' not in own or not name.startswith(('Door', 'Gate')) or 'Leaves' in name and not name.startswith(('Door', 'Gate')): continue
        lo, hi = p.pieces[name].bounds(); k = np.broadcast_to(np.asarray(scale, float), 3); lo, hi = lo*k, hi*k; a, n = np.array([np.cos(yaw), np.sin(yaw), 0]), np.array([np.sin(yaw), -np.cos(yaw), 0])
        P = np.array([np.array(at)+a*(lo[0]+(hi[0]-lo[0])*u)+n*(-lo[1])+[0, 0, lo[2]+(hi[2]-lo[2])*v] for u in (.25, .5, .75) for v in (.12, .3, .45, .6, .7)]); stop = {}; bad = 0; short = 0.
        for d in stands:
            E = P+n*(d+.3); L = d+.3; h = S.run(E.astype('f4'), np.tile(-n, (len(E), 1)).astype('f4'), query='INTERSECT', output=True); i = np.flatnonzero(np.asarray(h['tfar']) < L-slack); bad += len(i)
            for j in i: w = p.refs[int(who[h['primID'][j]][0])][0]; stop[w] = stop.get(w, 0)+1; short = max(short, float(L-h['tfar'][j]))
        if bad: out.append((own.split('|')[1], round(bad/45, 2), stop, round(short, 2)))
    return sorted(out, key=lambda r: -r[1])


if __name__ == '__main__':
    p = scene.kept() if '--kept' in sys.argv else scene.assemble(shaded=False); R = shut(p)
    for r in R: print(*r)
    n = sum(r[1] > .2 for r in R); print(sum('|' in r[4] and r[0].startswith(('Door', 'Gate')) for r in p.refs), 'doors;', n, 'hidden behind something')
    raise SystemExit(1 if n else 0)
