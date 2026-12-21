"""Compare all stock, attachments, UV sampling and delivered meshes for the causeway."""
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

def hulls(old,new):
    if len(old)!=11 or len(new)!=3 or old[0]!=new[0]:
        raise ValueError('Deck core or kerb count')
    for sign,row in zip((-1,1),new[1:]):
        if row[:6]!=[sign*2.99,0,.024,.39,4.,.378] or row[6:]!=old[0][6:]:
            raise ValueError('Coping')
        blocks=[h for h in old[1:] if h[0]==row[0]]
        if sorted(h[1] for h in blocks)!=[-1.6,-.8,0,.8,1.6]:
            raise ValueError('Original joints')
        for h in blocks:
            if h[3:5]!=[.39,.796] or abs(h[2]+h[5]/2-.213)>1e-6 or h[6:]!=row[6:]:
                raise ValueError('Original coping')
    return dict(before=old,after=new)


def hidden(old,new):
    # Culling loses one tiny triangle under the new entry tongue.
    def faces(t):
        return Counter(f[:,:3].tobytes() for f in t)
    a,b=faces(old),faces(new)
    if b-a or (a-b).total()!=1:
        raise ValueError('Changed basalt')
    v=np.frombuffer(next(iter(a-b)),'<f4').reshape(3,3)
    if not (abs(v-[-2.99,-2.,-.078])<[.209,.031,.065]).all():
        raise ValueError('Outside the tongue')
    return v.tolist()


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
        if p['sockets']!=q['sockets'] or (key!='Causeway' and p['hulls']!=q['hulls']):
            raise ValueError(('Attachment',key))
        for cut in (0,1):
            u,v=batch(p,cut,x),batch(q,cut,y)
            changed={m for m in u.keys()|v.keys() if not np.array_equal(u.get(m),v.get(m))}
            if key!='Causeway':
                if changed:raise ValueError(('Unexpected change',key,changed))
                continue
            allowed={'oldstone','basalt'}
            if cut:allowed.update({'damp','iron','patina'})
            if changed!=allowed:
                raise ValueError(('Unexpected batches',cut,changed))
            if not cut:
                report['culled']=hidden(u['basalt'],v['basalt'])
                report['collision']=hulls(p['hulls'],q['hulls'])
            deck=report['pieces'].setdefault(key,dict(placed=counts[key]))
            info=deck[str(cut)]=dict(triangles=[sum(map(len,m.values())) for m in (u,v)],
                                     materials=[len(u),len(v)],charts={})
            for m in sorted(changed):
                path=materials/(substrate(m)+'.png')
                with Image.open(path) as im:
                    size=im.size
                info['charts'][m]=dict(size=size,sheet=digest(path),
                    before=measure(u[m],size) if m in u else None,after=measure(v[m],size) if m in v else None)
    if counts['Causeway']!=12:raise ValueError('Missing deck')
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
              for k in ['Causeway'] for s in ('','_lod_0')}
    if changed.keys()!=expected:raise ValueError(('Unexpected exports',list(changed)))
    report['script']=digest(Path(__file__))
    args.output.write_text(json.dumps(report,sort_keys=True,indent=1,allow_nan=False)+'\n')
