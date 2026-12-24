"""Pictures of the rocks. Run by Blender: blender -b -P cities/rocks/look.py -- SCENE.pkl OUT_DIR

A scene is dict(pieces={key: merged}, refs=[(key, at, yaw, scale)], views=[dict(name, eye, aim, lens, size)], maps, skins, cutout, sun).
"""
import pickle, sys
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'kits/core'))
from lite import show


def main(f, out):
    s = pickle.loads(Path(f).read_bytes()); S = show.Stage(s['skins'], cutout=s.get('cutout', ()), maps=s.get('maps'), sun=s.get('sun', (42, 215)), grey=s.get('grey', False))
    for k, m in s['pieces'].items(): S.piece(k, {q: [np.frombuffer(b, 'f4').reshape(n) for n, b in r] for q, r in m.items()})
    for r in s['refs']: S.place(*r)
    for v in s['views']:
        S.shoot(Path(out) / f"{v['name']}.jpg", v['eye'], v['aim'], v.get('lens', 28), v.get('size', (960, 600)), v.get('spp', 10), v.get('exposure', 0.))


if __name__ == '__main__': main(*sys.argv[sys.argv.index('--') + 1:])
