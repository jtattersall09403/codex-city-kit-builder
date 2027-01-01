# loose.py SCENE PIECE...: what of a model touches nothing else of it: sheet, box, gap. Its own metres
import sys; sys.path[:0] = ['cities/show-kothringi']
import numpy as np, scenes, site_
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
scenes.build([sys.argv[1]])
for key in sys.argv[2:]:
    m = site_.PIECES[key]; mats = [(k, P) for k, v in m.parts.items() for P, *_ in v]; T = np.concatenate([P for _, P in mats]); who = np.repeat(np.arange(len(mats)), [len(P) for _, P in mats])
    V, I = np.unique(np.round(T.reshape(-1, 3), 3), axis=0, return_inverse=True); I = I.reshape(-1, 3); n, c = connected_components(coo_matrix((np.ones(len(I)*2), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), shape=(len(V),)*2), directed=False); own = c[I[:, 0]]
    w = np.array([(a, b, 1-a-b) for a in np.linspace(0, 1, 6) for b in np.linspace(0, 1, 6) if a+b <= 1.001]); D = np.einsum('kj,njd->nkd', w, T); pts = D.reshape(-1, 3); po = np.repeat(own, len(w)); size = np.bincount(own, minlength=n); big = own == size.argmax()
    # grow from the largest part through all that touches
    tree = cKDTree(pts); reach = {int(size.argmax())}; todo = [int(size.argmax())]; by = np.argsort(po, kind='stable'); cut = np.searchsorted(po[by], np.arange(n+1))
    while todo:
        q = pts[by[cut[todo[-1]]:cut[todo[-1]+1]]]; todo.pop(); near = tree.query_ball_point(q, .07); hit = np.unique(po[np.unique(np.concatenate([np.array(r, int) for r in near]))]) if len(q) else []
        for h in hit:
            if int(h) not in reach: reach.add(int(h)); todo.append(int(h))
    out = [i for i in range(n) if i not in reach and size[i]]
    print(key, len(out), 'parts touch nothing')
    for i in sorted(out, key=lambda i: -size[i])[:12]: P = T[own == i].reshape(-1, 3); print('  ', mats[who[np.flatnonzero(own == i)[0]]][0], size[i], 'from', P.min(0).round(2), 'to', P.max(0).round(2))
