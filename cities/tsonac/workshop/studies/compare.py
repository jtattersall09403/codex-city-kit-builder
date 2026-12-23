"""Rebuild Tsonac's native study crops with the workshop correspondence tool."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT/'skills/derive-architecture-kit/scripts'))
import correspondence as pairs


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_camera(directory, logs, names):
    for index, key in enumerate(names):
        path = directory/(key+'.jpg')
        meta = logs[key]
        require(meta['image'] == digest(path), f"Changed still {path}")
        require((meta['level'],meta['grey']) == ((0,False),(0,True),(1,False))[index],
                f"Wrong cut or pass for {path}")
        with Image.open(path) as picture:
            require(picture.size == (meta['width'],meta['height']), f"Wrong dimensions for {path}")
        for field in ('atlas','placed','view','sunDirection','width','height') + (() if index==2 else ('mesh',)):
            require(meta[field] == logs[names[0]][field], f"Mismatch in {field} for {path}")


def main(name, output, verify_only=False):
    source = HERE/(name+'.png')
    for line in (HERE/(name+'.sha256')).read_text().splitlines():
        sha, path = line.split('  ',1)
        require(digest(ROOT/path)==sha, f"Changed study input {path}")
    plan = json.loads((HERE/(name+'.json')).read_text(), object_pairs_hook=pairs.unique)
    require(digest(source)==plan['source'], 'Changed study')
    folder = HERE.parent/plan['folder']
    report = json.loads((folder/'report.json').read_text())
    for field in plan.get('keys',[]):
        report = report[field]
    logs = report['renders']
    modes = ('near','grey','mid')
    for cam, names in plan['cameras'].items():
        require(len(names)==3, cam+' needs three passes')
        check_camera(folder,logs,names)
        for key in names:
            require(plan['images'][key]==logs[key]['image'], 'Retest changed frame '+key)
    require(set(plan['cells'])==set(pairs.CELLS), 'Assign every study cell once')
    for i, mode in enumerate(modes):
        matches = {}
        for cell,(feature,cam,rect,note) in plan['cells'].items():
            k = plan['cameras'][cam][i]
            log = logs[k]
            w,h = log['width'],log['height']
            x,y,dx,dy = rect
            require(0<=x<x+dx<=w and 0<=y<y+dy<=h, 'Out of bounds '+cell)
            matches[cell] = dict(feature=feature, image=str(folder/(k+'.jpg')),
                                 rect=[x/w,y/h,dx/w,dy/h], note=note,
                                 measurements={'framePx':rect}, missing=cell in plan.get('missing',[]))
        encoded = json.dumps(matches,indent=1).encode()
        pairs.parse(encoded)
        if not verify_only:
            output.mkdir(exist_ok=True,parents=True)
            assignments = output/(mode+'.json')
            assignments.write_bytes(encoded)
            pairs.run(source, assignments, output/mode)
            pairs.verify(output/mode)
    print(name, '12 cells, 3 passes', 'checked' if verify_only else 'rebuilt')


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('study')
    ap.add_argument('destination',type=Path, nargs='?')
    ap.add_argument('--check',action='store_true')
    args = ap.parse_args()
    if not args.destination and not args.check:
        ap.error('Specify a fresh scratch destination or --check')
    main(args.study,args.destination,args.check)

