"""Which built piece lies under a pixel. python ts_pick.py View,x,y [...] with x and y from 0 to 1 across and down the picture."""
import json, sys
import numpy as np
import ts_build as B

V = json.loads((B.HERE / 'ts_views.json').read_text())
c = B.city()
rows = [(k, m, a) for k, me in c.mesh.items() if k != 'Leaf' for m, a in me.arrays().items()]
T = np.concatenate([a for _, _, a in rows]).astype(float)
own = np.repeat(np.arange(len(rows)), [len(a) for *_, a in rows])
for q in sys.argv[1:]:
    n, x, y = q.split(','); x, y = float(x), float(y)
    e, t, mm, asp = V[n]; e, t = np.array(e, float), np.array(t, float)
    f = (t - e) / np.linalg.norm(t - e); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = f + r * (x - .5) * 36 / mm + u * (.5 - y) * 36 / asp / mm; d /= np.linalg.norm(d)
    a = T[:, 0, :3]; e1, e2 = T[:, 1, :3] - a, T[:, 2, :3] - a
    h = np.cross(d, e2); det = (e1 * h).sum(1); i = 1 / np.where(abs(det) < 1e-12, 1e9, det)
    s = e - a; U = (s * h).sum(1) * i; Q = np.cross(s, e1); W = (Q @ d) * i; D = (e2 * Q).sum(1) * i
    ok = np.nonzero((U > 0) & (W > 0) & (U + W < 1) & (D > .05))[0]
    print(q, *[(rows[own[j]][0], rows[own[j]][1], round(D[j], 1), (e + d * D[j]).round(2).tolist(), 'n', T[j, 0, 3:6].round(1).tolist()) for j in ok[D[ok].argsort()][:3]], sep='\n   ')
