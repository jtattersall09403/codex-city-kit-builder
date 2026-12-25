"""Can the player see out of a room? Rays from where people stand, passing through the backs of surfaces as the game
draws them. A ray that ends in nothing is a hole; what it last passed through, or the spot it left by, is named.

    python leaks.py [Cell...]            about 15 s for all
"""
import sys
from collections import Counter
from multiprocessing import Pool
import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
import build
from lite.show import stand_apart
RAYS = 5000; g = np.random.default_rng(1); D = g.normal(size=(RAYS, 3)); D = (D/np.linalg.norm(D, axis=1)[:, None]).astype('f4')
TWO = build.palette.CUTOUT


def job(k):
    c = build.make(build.layout.cells()[k]); T = []; own = []; two = []
    for q in c.refs:
        a = q['yaw']; R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        for mat, (P, *_) in c.pieces[q['piece']].merged().items():
            t = (np.asarray(P).reshape(-1, 3)@R.T*q['scale']+q['at']).reshape(-1, 3, 3); T.append(t); own += [q['piece'].split(k.replace('.', '_'))[-1].strip('_')+':'+mat]*len(t); two += [mat in TWO]*len(t)
    T = stand_apart(np.concatenate(T)).reshape(-1, 3, 3).astype('f4'); own = np.array(own); two = np.array(two); s = rs.EmbreeScene(); TriangleMesh(s, T); G = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); G /= np.maximum(np.linalg.norm(G, axis=1), 1e-12)[:, None]; bad = Counter(); spot = {}; total = 0; worst = 0
    for r in c.rooms:
        P = [np.append(p-c.origin[:2], r.z-c.origin[2]+1.6) for p in r.F.keys][:5]
        for e in P:
            o = np.repeat(e[None].astype('f4'), RAYS, 0); live = np.arange(RAYS); last = np.array(['nothing']*RAYS, object); n = 0
            for _ in range(8):
                h = s.run(o[live], D[live]); out = live[h < 0]
                for i in out: key = (r.id.split('.', 1)[1], last[i]); bad[key] += 1; spot.setdefault(key, []).append((o[i], D[i]))
                n += len(out); live = live[h >= 0]; h = h[h >= 0]; back = ((G[h]*D[live]).sum(1) > 0) & ~two[h]; live, h = live[back], h[back]
                if not len(live): break
                t = ((T[h, 0]-o[live])*G[h]).sum(1)/(D[live]*G[h]).sum(1); o[live] = o[live]+D[live]*(t+1e-3)[:, None]; last[live] = own[h]
            total += RAYS; worst = max(worst, n/RAYS)
    out = []
    for key, n in bad.most_common(6): a, d = spot[key][0]; m = np.mean([x[0] for x in spot[key]], 0); out.append((*key, n, np.round(m, 1).tolist(), np.round(np.mean([x[1] for x in spot[key]], 0), 1).tolist()))
    return k, sum(bad.values())/max(total, 1), worst, out


if __name__ == '__main__':
    A = Counter(); clean = 0
    with Pool(4) as p:
        for k, f, w, o in p.imap(job, sys.argv[1:] or list(build.layout.cells())):
            clean += f == 0
            if sys.argv[1:] or f > .0004: print(f'{k:20s} {f:.2%} worst {w:.1%}', *o[:3 if not sys.argv[1:] else 6], sep='\n      ')
            for r, n, m, *_ in o: A[n] += m
    print('clean', clean, A.most_common(25))
