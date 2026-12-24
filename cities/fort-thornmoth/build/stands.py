"""The eight stands of the brief, and the pictures of the hand-over. Runs in the Python that has bpy, from the scene kept by scene.py.

    python stands.py Boat Quay ...      # none named: all eight
"""
import argparse, math, pickle, sys
import numpy as np
from kit import *

STANDS = dict(
    Jungle=dict(eye=(-296, -44, 8.6), aim=(-262, -33, 13.6), lens=26), West=dict(eye=(-277.5, -36.2, 11.4), aim=(-264, -34.6, 13.6), lens=20), Court=dict(eye=(-259.5, -43.5, 12.0), aim=(-236, -28, 13.2), lens=19),
    Toll=dict(eye=(-204.5, -47.5, 10.4), aim=(-223, -33, 13.2), lens=24), Rim=dict(eye=(-160, -42, 14.5), aim=(-232, -32, 11.5), lens=34), Boat=dict(eye=(-139, -8, 1.8), aim=(-214, -25, 9.5), lens=30),
    Quay=dict(eye=(-195.6, -13.2, 3.1), aim=(-212, -23.5, 9.2), lens=19), Walk=dict(eye=(-238.5, -53.78, 17.1), aim=(-262, -53.2, 17.0), lens=20))


def show(q, views, out, maps, size=(1400, 860), spp=16, tag='', back=None, bare=False, sun=(36, 146), grey=False):
    from lite.show import Stage
    from lite import fire, plants
    look = {**skins.SKINS, **SKINS}; s = Stage(look, skins.CUTOUT, maps, hard={'reed'}, grey=grey, sky=2.6, sun=sun); s.s.view_settings.look = 'None'
    s.piece('Land', q['land']); s.place('Land'); used = {r[0] for r in q['refs']}; lamp = dict(paneglass='openings', lampglass='openings')
    def piece(k, g): 
        g = {lamp.get(n, n): v for n, v in g.items()} if not any(n in lamp for n in g) or 'openings' not in g else join(g, lamp); g and s.piece(k, g)
    for k in used: piece(k, q['pieces'][k])
    for k, at, yaw, sc, _ in q['refs']:
        if k in s.data: s.place(k, at, yaw, sc)
    for n, g, at, yaw in q.get('held', ()):          # the game's own pieces, as stand-ins
        k = 'Held '+n; k in s.data or piece(k, g); s.place(k, at, yaw)
    if back:
        s.skins = {**skins.SKINS, **look}; b = pickle.loads(open(back, 'rb').read()); s.cutout |= skins.CUTOUT; s.both |= skins.CUTOUT
        for k in {r[0] for r in b['refs']}: piece('T_'+k, b['pieces'][k])
        for k, at, yaw, sc, _ in b['refs']: 'T_'+k in s.data and s.place('T_'+k, at, yaw, sc)
    fire.draw(s.b, [dict(f, id=f.get('id', i)) for i, f in enumerate(q['fires'])], scene=s.s, lit=True); bare or plants.draw(s.b, q['plants'], scene=s.s)
    for v in views: w = dict(STANDS[v]) if isinstance(v, str) else dict(v); name = w.pop('name', v if isinstance(v, str) else 'view'); s.shoot(f'{out}/{name}{tag}.jpg', size=size, spp=spp, exposure=w.pop('exposure', .45), **w)


def join(g, lamp):
    out = {}
    for n, v in g.items(): k = lamp.get(n, n); out[k] = v if k not in out else [np.concatenate([a, b]) for a, b in zip(out[k], v)]
    return out


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('views', nargs='*'); a.add_argument('--out', default=str(WORK/'shots')); a.add_argument('--tag', default=''); a.add_argument('--spp', type=int, default=16); a.add_argument('--size', default='1400x860'); a.add_argument('--bare', action='store_true'); a.add_argument('--grey', action='store_true'); a.add_argument('--back', action='store_true'); a.add_argument('--at', nargs='*', help='name:ex,ey,ez:ax,ay,az:lens'); a = a.parse_args(); Path(a.out).mkdir(parents=True, exist_ok=True)
    more = [dict(name=n, eye=tuple(map(float, e.split(','))), aim=tuple(map(float, m.split(','))), lens=float(l), **({'exposure': float(x[0])} if x else {})) for n, e, m, l, *x in (v.split(':') for v in a.at or [])]
    show(pickle.loads((WORK/'scene.pkl').read_bytes()), (a.views or ([] if more else list(STANDS)))+more, a.out, WORK/'maps', tuple(map(int, a.size.split('x'))), a.spp, a.tag, WORK/'back.pkl' if a.back else None, a.bare, grey=a.grey)
