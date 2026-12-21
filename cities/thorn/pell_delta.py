"""Compare all stock, attachments, UV sampling and delivered meshes for the two fort fittings."""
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

from mesh_audit import packcheck
from pell_check import CENTRES,face,cast,compare as masks

FITTINGS={'MothPell':2,'TmMothArmsJamb':1}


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
        if p['sockets']!=q['sockets'] or (key not in FITTINGS and p['hulls']!=q['hulls']):
            raise ValueError(('Attachment',key))
        for cut in (0,1):
            u,v=batch(p,cut,x),batch(q,cut,y)
            changed={m for m in u.keys()|v.keys() if not np.array_equal(u.get(m),v.get(m))}
            if key not in FITTINGS:
                if changed:raise ValueError(('Unexpected change',key,changed))
                continue
            if v.keys()!=u.keys() or not {'iron','bronze'}<=changed:
                raise ValueError(('Unexpected materials',key,cut,changed))
            if key=='TmMothArmsJamb' and changed!={'iron','bronze'}:
                raise ValueError('Changed jamb substrate')
            fitting=report['pieces'].setdefault(key,dict(placed=counts[key],
                    boxes=[len(p['hulls']),len(q['hulls'])]))
            info=fitting[str(cut)]=dict(triangles=[sum(map(len,m.values())) for m in (u,v)],
                                     materials=[len(u),len(v)],charts={})
            for m in sorted(changed):
                path=materials/(substrate(m)+'.png')
                with Image.open(path) as im:
                    size=im.size
                info['charts'][m]=dict(size=size,sheet=digest(path),
                    before=measure(u[m],size) if m in u else None,after=measure(v[m],size))
    if {k:counts[k] for k in FITTINGS}!=FITTINGS:raise ValueError('Changed fittings')
    return report


def decoded(root):
    """Run the metal grid directly on the SSE readback at authored unit scale."""
    site=packcheck.Site(root/'Exterior')
    u,v=np.meshgrid(np.arange(-399.5,400),np.arange(-449.5,450))
    uv=u.ravel(),v.ravel()
    result={}
    for key,(x,z,*_) in CENTRES.items():
        stem='ARGGid'+key
        refs=[r for r in site.refs.values() if r['mesh']==stem]
        if len(refs)!=FITTINGS[key] or any(r['scale']!=1 for r in refs):
            raise ValueError(('Unexpected scale or quantity',key))
        record=result[key]={}
        frames=[]
        for cut,suffix in [('near',''),('far','_lod_0')]:
            file=site.root/(stem+suffix+'.nif')
            parts,hulls,_=packcheck.decode(file)
            if cut=='near':
                collision=cast(hulls/70,x+uv[0]/1000,z+uv[1]/1000)[0]
            batches={m:t['xyz'].reshape(-1,3,3)/70 for m,t in parts.items()}
            row,frame=face(batches,uv,collision,key)
            record[cut]=dict(row,mesh=digest(file))
            frames.append(frame)
        record['change']=masks(*frames)
    return result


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
              for k in FITTINGS for s in ('','_lod_0')}
    if changed.keys()!=expected:raise ValueError(('Unexpected exports',list(changed)))
    report['decoded']=[decoded(p) for p in args.stock]
    report['script']=digest(Path(__file__))
    args.output.write_text(json.dumps(report,sort_keys=True,indent=1,allow_nan=False)+'\n')
