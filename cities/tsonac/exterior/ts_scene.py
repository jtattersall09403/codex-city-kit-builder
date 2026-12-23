"""Build, shade and store the scene the renderer reads. `python ts_scene.py [--land]` (land and jungle are cached)."""
import sys, time, json, pickle
from pathlib import Path
import numpy as np
import ts_build as B
from lean import Mesh, shade, warm
from ts_street import lights, fires
import ts_preview as V

OUT = B.HERE.parents[2] / 'work/ts'


def place_doors(c):
    from lean import axes
    m = Mesh('doors')
    leaf = c.mesh['Leaf']
    for d in c.doors:
        if d.get('double'):
            w, h = d['size']
            m.add(leaf, d['pos'], d['yaw'], (w / 2 / 1.2, 1.4, h / 2.32))
            m.add(leaf, np.array(d['pos']) + axes(d['yaw']) @ (w / 2, 0, 0), d['yaw'], (w / 2 / 1.2, 1.4, h / 2.32))
        else:
            m.add(leaf, d['pos'], d['yaw'])
    return m


def main():
    t0 = time.time()
    c = B.city()
    built = [m for k, m in c.mesh.items() if k != 'Leaf'] + [place_doors(c)]
    stone = V.R.laid(c.rocks)
    cache = OUT / 'nature.pkl'
    if '--land' in sys.argv or not cache.exists():
        V.leaf_maps(OUT / 'maps')
        land = V.terrain(B.land)
        near, kinds, where = V.scene(c, B.land)
        cache.write_bytes(pickle.dumps(([land, *near], kinds, where)))
    nature, kinds, where = pickle.loads(cache.read_bytes())
    print('built', round(time.time() - t0, 1))
    shade(built, np.concatenate((nature[0].arrays()['land'][..., :3], stone.arrays()['rock'][..., :3])))
    lamp, _ = lights(c.lamps)
    warm(built, [l['pos'] for l in lamp])
    out = {}
    for group, ms in (('city', built + [stone]), ('nature', nature)):
        acc = {}
        for m in ms:
            for k, a in m.arrays().items():
                acc.setdefault(k, []).append(a)
        for k, v in acc.items():
            out[group + ':' + k] = np.concatenate(v).astype('f4')
    for i, k in enumerate(kinds):
        for n, a in k.arrays().items():
            out[f'tree{i}:{n}'] = a.astype('f4')
    out['trees'] = where
    np.savez(OUT / 'scene.npz', **out)
    (OUT / 'fires.json').write_text(json.dumps(fires(lamp)))
    (OUT / 'lamps.json').write_text(json.dumps([l['pos'] for l in lamp if l['light']]))          # only what will cast light in the game
    print('scene', round(time.time() - t0, 1), 's; city', sum(len(v) for k, v in out.items() if k[:4] == 'city'), 'tris')


if __name__ == '__main__':
    main()
