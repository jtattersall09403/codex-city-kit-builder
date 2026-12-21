"""Check both cuts of the four pitched reed sections against the control."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image
from bay_change import exports
from bay_density import measure
from finish import substrate
from finish_fit import batch,pack
from thorn_lens import digest

KEYS={'TmSheaf'+d+s for d in ('2','3') for s in ('Run','Stop')}


def compare(old,new,materials):
    a,x=pack(old)
    b,y=pack(new)
    if a['layout']!=b['layout'] or a['surfaces']!=b['surfaces'] or a['pieces'].keys()!=b['pieces'].keys():
        raise ValueError('Site layout, surface library or stock changed')
    shots=Counter(r[0] for r in a['layout'])
    report=dict(keys=len(a['pieces']),placements=len(a['layout']),pieces={},
                sources=[[digest(d/name) for name in ('city.json','city0.bin','city1.bin')] for d in (old,new)])
    for key,p in a['pieces'].items():
        q=b['pieces'][key]
        if any(p[k]!=q[k] for k in ('hulls','sockets')):
            raise ValueError(('Attachment changed',key))
        for level in (0,1):
            u,v=batch(p,level,x),batch(q,level,y)
            if u.keys()!=v.keys():
                raise ValueError(('Material set',key))
            changed=sorted(m for m in u if not np.array_equal(u[m],v[m]))
            if not changed:
                continue
            if key not in KEYS or set(changed)-{'rush','straw','drift','cord','endgrain'}:
                raise ValueError(('Unexpected edit',key,changed))
            row=report['pieces'].setdefault(key,dict(count=shots[key],boxes=len(p['hulls'])))
            entry=row[str(level)]=dict(triangles=[sum(map(len,z.values())) for z in (u,v)],
                                       materials=len(u),charts={})
            for m in changed:
                file=materials/(substrate(m)+'.png')
                with Image.open(file) as image:
                    size=image.size
                entry['charts'][m]=dict(size=size,sheet=digest(file),
                                        old=measure(u[m],size),new=measure(v[m],size))
    if report['pieces'].keys()!=KEYS or any(set(r)!={'0','1','count','boxes'} for r in report['pieces'].values()):
        raise ValueError('Missing roof variant')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('atlas',nargs=2,type=Path)
    parser.add_argument('materials',type=Path)
    parser.add_argument('export',nargs=2,type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    result=compare(*args.atlas,args.materials)
    result['exports']=exports(args.export)
    names={Path(k).name for k in result['exports']['changed']}
    if names!={'ARGGid'+k+s+'.nif' for k in KEYS for s in ('','_lod_0')} or len(result['exports']['changed'])!=8:
        raise ValueError(('Unexpected export changes',names))
    result['script']=digest(Path(__file__))
    args.out.write_text(json.dumps(result,sort_keys=True,indent=1,allow_nan=False)+'\n')
