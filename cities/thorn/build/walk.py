"""Walk the place on its own collision: from the gates to every door. Seconds.

Floor is the first solid under eye height at each quarter metre; a step may rise 0.45 m (32 units) and the body is
0.7 m wide and 1.8 m tall. Run: walk.py [out.json] ; exits 1 when a door is not reached.
"""
import json, math, sys, time
from collections import deque
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import scene, plan, skins, uses
from lite import collide

H = .25; STEP = .457; DROP = 1.2; TALL = 1.75; R = .32


def solids(p, skip=()):
    T = []; memo = {}
    for name, at, yaw, sc, own in p.refs:
        m = p.pieces[name]
        if name.startswith(('Door', 'Gate')) and 'Leaves' in name or name.startswith('Door') or not (m.boxes or m.hulls): continue
        if name not in memo: memo[name] = np.concatenate(collide.surface(m.boxes, m.hulls))
        c, s = math.cos(yaw), math.sin(yaw); T.append(memo[name]*np.broadcast_to(sc, 3) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])+at)
    return np.concatenate(T)


def run(p, out=None):
    t = time.time(); S = EmbreeScene(); T = solids(p); land = scene.landmesh().merged()['land'][0]; TriangleMesh(S, np.concatenate([T, land]).astype('f4'))
    x = np.arange(-275, 88, H); y = np.arange(-200, -5, H); X, Y = np.meshgrid(x, y); z0 = plan.street_level(X, Y); n = X.size
    z0 = np.where((X > 58) & (Y > -100) & (Y < -40), 2.45, z0); z0 = np.where((X > -219.9) & (X < -165), np.maximum(scene.height(X, Y), 0), z0); ray = lambda O, D, d: S.run(O.astype('f4'), np.broadcast_to(np.asarray(D, 'f4'), O.shape).astype('f4').copy(), query='DISTANCE', dists=np.full(len(O), d, 'f4'))
    O = np.column_stack((X.ravel(), Y.ravel(), z0.ravel()+1.6)); d = ray(O, (0, 0, -1), 6.); Z = np.where(d < 5.9, O[:, 2]-d, -99.); ok = Z > -.25; F = np.column_stack((X.ravel(), Y.ravel(), Z))
    ok &= ray(F+[0, 0, .05], (0, 0, 1), TALL) > TALL-.06
    for h in (.55, 1.2):
        for a in np.arange(8)*math.pi/4: ok &= ray(F+[0, 0, h], (math.cos(a), math.sin(a), 0), R) > R-.01
    Z = Z.reshape(X.shape); ok = ok.reshape(X.shape); seen = np.zeros(X.shape, bool); at = lambda q: (int(round((q[1]-y[0])/H)), int(round((q[0]-x[0])/H)))
    q = deque()
    for s in [(-77, -176), (-181, -66), (50, -84)][:2]:
        i, j = at(s); a, b = np.nonzero(ok[i-8:i+9, j-8:j+9])
        if len(a): q.append((i-8+a[0], j-8+b[0])); seen[q[-1]] = True
    while q:
        i, j = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = i+a, j+b
            if 0 <= u < X.shape[0] and 0 <= v < X.shape[1] and ok[u, v] and not seen[u, v] and -DROP < Z[u, v]-Z[i, j] < STEP: seen[u, v] = True; q.append((u, v))
    rows = []
    for name, pos, yaw, sc, own in p.refs:
        if '|' not in own or not name.startswith(('Door', 'Gate')): continue
        o = np.array([math.sin(yaw), -math.cos(yaw)]); best = None
        for g in np.arange(.5, 1.75, .125):
            i, j = at(np.array(pos[:2])+o*g)
            if 0 <= i < X.shape[0] and 0 <= j < X.shape[1] and seen[i, j] and -1. < Z[i, j]-pos[2] < .5: best = (round(float(g), 2), round(float(pos[2]-Z[i, j]), 2)); break
        i, j = at(np.array(pos[:2])+o*1.0); rows.append(dict(door=own.split('|')[1], at=[round(v, 2) for v in pos], reached=best is not None, stand=best, ground=round(float(Z[i, j]), 2), open=bool(ok[i, j])))
    bad = [r for r in rows if not r['reached']]; d = scene.district(); from shapely.geometry import shape; import shapely as sh; spaces = {}
    for k, s in d['spaces'].items(): m = sh.contains_xy(shape(s['footprint']).buffer(-.6), X, Y); spaces[k] = round(float((seen & m).sum()/max(m.sum(), 1)), 2)
    print(len(rows), 'doors', len(rows)-len(bad), 'reached;', 'collision triangles', len(T), ';', round(time.time()-t, 1), 's'); [print('  not reached', r['door'], r['at'], 'ground', r['ground'], 'clear' if r['open'] else 'blocked') for r in bad]; print('spaces under half reached', {k: v for k, v in spaces.items() if v < .5})
    want = uses.spots(p, scene.height, lambda q: list(map(float, q)), lambda a: a); lost = []
    for w in want:
        if w['kind'] in ('thing', 'mooring', 'road', 'sit', 'harvest'): continue
        i, j = at(w['metres']); a = seen[max(i-2, 0):i+3, max(j-2, 0):j+3]
        if not a.size or not a.any(): lost.append((w['id'], w['metres'], round(float(Z[i, j]), 2) if 0 <= i < X.shape[0] and 0 <= j < X.shape[1] else None))
    print(len(want), 'spots; not reached:', lost)
    if out: json.dump(dict(doors=rows, spaces=spaces), open(out, 'w'), indent=1)
    return x, y, Z, ok, seen, bad


if __name__ == '__main__':
    r = run(scene.assemble(shaded=False), sys.argv[1] if len(sys.argv) > 1 else None)
    from PIL import Image; x, y, Z, ok, seen, bad = r; I = np.zeros((*Z.shape, 3), 'u1'); I[..., 2] = np.clip(Z*7+40, 0, 255); I[ok] = [150, 60, 60]; I[seen] = [90, 190, 110]
    for b in bad: i, j = int((b['at'][1]-y[0])/H), int((b['at'][0]-x[0])/H); I[max(i-4, 0):i+5, max(j-4, 0):j+5] = [255, 230, 0]
    Image.fromarray(I[::-1]).save('../../../work/Thorn/walk.png'); sys.exit(bool(bad))
