"""Record selected clean working renders with their actual camera and room.

Usage from repository root: python cities/show-ayleid/evidence.py theatre 2 3 4 8 9
Numbers are one-based scene views. The artist selects after looking at the renders.
"""
import argparse
import json
from pathlib import Path
import shutil
import sys

import ground

ROOT = ground.HERE.parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import handover


def add(name, indices):
    scenes = json.loads((ground.HERE/'scenes.json').read_text())['scenes']
    s = next(r for r in scenes if r['id'] == name)
    for i in indices:
        v = s['views'][i-1]
        slug = v['name'].replace(' ', '-')
        source = ground.HERE/'draft'/'look'/name/(slug+'.jpg')
        path = ground.HERE/'review'/f'{name}-{slug}.jpg'
        path.parent.mkdir(exist_ok=True)
        shutil.copyfile(source, path)
        args = ['add','show-ayleid','--picture',str(path.relative_to(ROOT)),'--what',v['name']]
        if 'room' in v:
            kind = json.loads((ground.HERE/'draft'/'rooms'/v['room']/'furnish.json').read_text())['kind']
            args.extend(['--room',v['room'],'--kind',kind])
        else:
            args.append('--origin=0,0')
            for key in ('eye', 'look'):
                args.append('--'+key+'='+','.join(str(a) for a in v[key]))
        if handover.main(args):
            raise SystemExit(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", choices=ground.AT)
    parser.add_argument("views", nargs="+", type=int)
    args = parser.parse_args()
    add(args.scene, args.views)
