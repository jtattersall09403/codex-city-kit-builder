# view.py SCENE...: the heaviest view of each scene as lite/cost.py counts it, before any export
import sys; sys.path[:0]=['cities/show-kothringi']
from concurrent.futures import ProcessPoolExecutor
def one(n):
    import numpy as np, scenes, site_
    from lite import cost
    s, = scenes.build([n]); U = 70.; refs = [(r['key'], tuple(np.array(r['at'])*U), r['yaw'], r['scale']) for r in s.refs]; eyes = [tuple(np.array(v[0])*U) for v in s.views.values()]
    c = cost.scene({r[0]: site_.PIECES[r[0]] for r in refs}, refs, [tuple(np.array(f['at'])*U) for f in s.fires if f['kind'] != 'smoke'], eyes)
    st = sorted(((sum(len(p[0]) for p in site_.PIECES[k].parts.get('KoStone', ()))*sum(r[0] == k for r in refs), k) for k in {r[0] for r in refs}), reverse=True)[:12]
    return n, c['view'], list(c['models'].items())[:10], st
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for n, v, m, st in ex.map(one, sys.argv[1:]): print('##', n, {k: v[k] for k in ('triangles', 'built', 'ware', 'draws', 'sheets', 'lights', 'placed')}, '\n  ', m, '\n  stone', st)
