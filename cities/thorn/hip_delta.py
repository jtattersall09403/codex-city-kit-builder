"""Compare all stock, attachments, UV sampling and delivered meshes for both hip cuts."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image

from bay_change import exports
from bay_density import measure
from finish import substrate
from finish_fit import pack,batch
from thorn_lens import digest

HIPS={'TmHip32','TmHip53'}
TILE={'smoked','fired'}


def compare(control,current,materials):
    a,x=pack(control)
    b,y=pack(current)
    if any(a[k]!=b[k] for k in ('layout','surfaces')) or a['pieces'].keys()!=b['pieces'].keys():
        raise ValueError('Placement, surface or library change')
    counts=Counter(row[0] for row in a['layout'])
    report=dict(layout=len(a['layout']),keys=len(a['pieces']),pieces={},
                inputs=[[digest(d/p) for p in ('city.json','city0.bin','city1.bin')]
                        for d in (control,current)])
    for key,p in a['pieces'].items():
        q=b['pieces'][key]
        if any(p[n]!=q[n] for n in ('hulls','sockets')):
            raise ValueError(('Attachment',key))
        for cut in (0,1):
            u,v=batch(p,cut,x),batch(q,cut,y)
            changed={m for m in u.keys()|v.keys() if not np.array_equal(u.get(m),v.get(m))}
            if key not in HIPS:
                if changed:raise ValueError(('Unexpected change',key,changed))
                continue
            additions={'cedar','smoked'} if cut else set()
            if v.keys()!=u.keys()|additions or not TILE<=changed or (not cut and changed!=TILE):
                raise ValueError(('Roof materials',key,cut,changed))
            if cut and not np.array_equal(u['oak'][:,:,:6],v['oak'][:,:,:6]):
                raise ValueError('Moved eave beam')
            roof=report['pieces'].setdefault(key,dict(placed=counts[key],boxes=len(p['hulls'])))
            info=roof[str(cut)]=dict(triangles=[sum(map(len,m.values())) for m in (u,v)],
                                     materials=[len(u),len(v)],charts={})
            for m in sorted(changed):
                path=materials/(substrate(m)+'.png')
                with Image.open(path) as im:
                    size=im.size
                info['charts'][m]=dict(size=size,sheet=digest(path),
                    before=measure(u[m],size) if m in u else None,after=measure(v[m],size))
    if report['pieces'].keys()!=HIPS:raise ValueError('Missing hip')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('atlas',nargs=2,type=Path)
    parser.add_argument('materials',type=Path)
    parser.add_argument('stock',nargs=2,type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    report=compare(*args.atlas,args.materials)
    report['exports']=exports(args.stock)
    changed=report['exports']['changed']
    expected={'Exterior/Data/meshes/Argonia/Gideon/ARGGid'+k+s+'.nif'
              for k in HIPS for s in ('','_lod_0')}
    if changed.keys()!=expected:raise ValueError(('Unexpected exports',list(changed)))
    report['script']=digest(Path(__file__))
    args.output.write_text(json.dumps(report,sort_keys=True,indent=1,allow_nan=False)+'\n')
