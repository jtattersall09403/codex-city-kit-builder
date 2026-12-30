"""Record selected clean working renders with their actual camera and room.

Usage from repository root: python cities/show-ayleid/evidence.py theatre 2 3 4 8 9
Numbers are one-based scene views. The artist selects after looking at the renders.
"""
import argparse
import itertools
import json
from pathlib import Path
import shutil
import sys

import ground

ROOT = ground.HERE.parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import handover


def coverage(scene, draft):
    """Find camera combinations that contain the whole exterior at handover distance."""
    parts = {k:q for k,q in handover.big(draft).items() if q[1] == scene['id']}
    if not parts:
        raise ValueError(f"No large pieces in {draft} for {scene['id']}")
    views = {i:set(handover.saw(parts, *[[x*handover.UNITS for x in v[key]] for key in ('eye','look')]))
             for i,v in enumerate(scene['views'],1) if not v.get('room')}
    for count in range(1,len(views)+1):
        sets = [group for group in itertools.combinations(views,count)
                if not set(parts)-set.union(*(views[i] for i in group))]
        if sets:
            print("Exterior covered by", sets)
            return
    print("Still outside all views", [parts[i] for i in set(parts)-set.union(*views.values())])


def add(name, indices, trial=False, keep=False):
    scenes = json.loads((ground.HERE/'scenes.json').read_text())['scenes']
    s = next(r for r in scenes if r['id'] == name)
    if not indices:
        return coverage(s, ROOT/'work/scratch/ayleid-trial/draft' if trial else ground.HERE/'draft')
    if trial:
        raise ValueError("Record cameras only from the assembled show.")
    for i in indices:
        v = s['views'][i-1]
        slug = v['name'].replace(' ', '-')
        source = ground.HERE/'draft'/'look'/name/(slug+'.jpg')
        path = ground.HERE/'review'/f'{name}-{slug}.jpg'
        path.parent.mkdir(exist_ok=True)
        if keep or not path.exists():
            shutil.copyfile(source, path)
        if keep:
            print(path.relative_to(ROOT))
            continue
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
    parser.add_argument("views", nargs="*", type=int)
    parser.add_argument("--trial", action="store_true", help="measure coverage on the last single-scene export")
    parser.add_argument("--keep", action="store_true", help="copy selected renders for registration after final assembly")
    parser.add_argument("--register", action="store_true", help="register this scene's previously selected renders")
    args = parser.parse_args()
    if args.register:
        s = next(r for r in json.loads((ground.HERE/'scenes.json').read_text())['scenes'] if r['id']==args.scene)
        args.views = [i for i,v in enumerate(s['views'],1)
                      if (ground.HERE/'review'/(args.scene+'-'+v['name'].replace(' ','-')+'.jpg')).is_file()]
        if not args.views:
            parser.error("No selected pictures")
    add(args.scene, args.views, args.trial, args.keep)
