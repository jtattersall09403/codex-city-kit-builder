"""Repeat the sight and distance checks against the exact folded trial."""
from collections import Counter
import json
import numpy as np
from pathlib import Path
from tempfile import TemporaryDirectory
from merchant_corner import OUT, MATS, section, thorn_lens, roomkit
from screenray import trace


def probe(atlas, view, level):
    results = []
    for n in (4, 10):
        w,h = 4*n,3*n
        points = [[int((x+.5)*1120/w),int((y+.5)*840/h)] for y in range(h) for x in range(w)]
        hits = [q['hit'] for q in trace(atlas, view, points, (1120,840), level) if q['hit']]
        if not hits:
            raise ValueError(view)
        results.append(dict(grid=[w,h], hits=len(hits), close=int(sum(q['distance']<.4 for q in hits)),
                            reverse=sum(q['backface'] for q in hits),
                            firstPieces=Counter(q['piece'] for q in hits)))
    return results


def inspect(root, out):
    original = json.loads((out/'corner.json').read_bytes())
    lib, rows = section(folded=True)
    roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    atlas = root/'atlas'
    if original['corner.jpg']['atlas'] != thorn_lens.digest(atlas/'city.json'):
        raise ValueError('Rebuild changed. Regenerate the main views first.')
    views = dict(corner=original['corner.jpg']['view'], turn=original['turn.jpg']['view'],
                 spout=[[9.6,-15.8,1.36],[8.3,-10.,1.49],30])
    report = {}
    for name,view in views.items():
        for level in ([0,1] if name=='corner' else [0]):
            key = name + ('-far' if level else '')
            info = report[key] = dict(view=view, probes=probe(atlas,view,level))
            print(key, info, flush=True)
            if name=='corner' and not level:
                continue
            for grey in ([True] if name=='turn' else [False,True] if name=='spout' else [False]):
                path = out/(key+('-grey' if grey else '')+'.jpg')
                pic,meta = thorn_lens.render(atlas,view,1120,level,grey,MATS,6,26.,soiled=True,
                                             sun_direction=(.39,-.74,.88))
                if meta['missing']:
                    raise ValueError(meta['missing'])
                pic.save(path,quality=89,optimize=True)
                info[path.name]=dict(meta,image=thorn_lens.digest(path))
    (out/'detail.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        inspect(Path(tmp), OUT/'return')
