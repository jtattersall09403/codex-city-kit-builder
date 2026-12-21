"""Check Thorn door revisions in the exterior atlas and every clean SSE scope."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from PIL import Image

from bay_change import exports
from bay_density import measure
from door_check import sample,compare,joints
from finish import substrate
from finish_fit import pack,batch
from mesh_audit import packcheck
from pell_bearing import insertion
from pell_check import cast,mm
from thorn_lens import digest

ALLOWED={
    ('Leaf',1):{'bronze','iron','oak','endgrain'},
    ('TmImperialEntry',0):{'iron'},
    ('TmImperialEntry',1):{'freestone','iron'},
}
MESH=Path('Data/meshes/Argonia/Gideon')


def stock(control,current,materials):
    a,x=pack(control)
    b,y=pack(current)
    counts=Counter(r[0] for r in a['layout'])
    if a['pieces'].keys()!=b['pieces'].keys() or any(a[k]!=b[k] for k in ('layout','surfaces')):
        raise ValueError('Changed keys, placement or surfaces')
    report=dict(inputs=[[digest(d/p) for p in ('city.json','city0.bin','city1.bin')]
                        for d in (control,current)],layout=len(a['layout']),keys=len(a['pieces']),pieces={})
    for key,p in a['pieces'].items():
        q=b['pieces'][key]
        if any(p[n]!=q[n] for n in ('hulls','sockets')):
            raise ValueError(('Changed bearing',key))
        for level in (0,1):
            u,v=batch(p,level,x),batch(q,level,y)
            changed={m for m in u.keys()|v.keys() if not np.array_equal(u.get(m),v.get(m))}
            if changed!=ALLOWED.get((key,level),set()):
                raise ValueError((key,level,changed))
            if key not in ('Leaf','TmImperialEntry'):continue
            info=report['pieces'].setdefault(key,dict(placed=counts[key],boxes=len(p['hulls'])))
            row=info[str(level)]=dict(triangles=[sum(map(len,t.values())) for t in (u,v)],
                                      materials=[len(u),len(v)],charts={})
            for material in sorted(changed):
                path=materials/(substrate(material)+'.png')
                with Image.open(path) as im:
                    size=im.size
                row['charts'][material]=dict(size=size,sheet=digest(path),
                    before=measure(u[material],size) if material in u else None,
                    after=measure(v[material],size))
    return report


def fanlight(parts):
    """Sample exposed iron over glass only. Ignore bars behind the arch and lintel."""
    if 'iron' not in parts:return dict(visible=0)
    u,v=np.meshgrid(np.arange(-749.5,750),np.arange(2290.5,2770))
    x=u.ravel()/1000
    z=v.ravel()/1000
    y={m:cast(t,x,z)[0] for m,t in parts.items()}
    visible=(y['iron']<np.minimum.reduce([d for m,d in y.items() if m!='iron']))
    use=visible&np.isfinite(y['quarry'])
    h=insertion(parts['iron'],parts['quarry'],x[use],z[use])
    # Check a short centre run on each of the ten bars, above the
    # head of the door. Bevel pixels alone cannot establish bearing.
    bars=[]
    for direction in (-1,1):
        for offset in range(-2,3):
            height=np.arange(166,179)/1000
            axis=offset*.231+direction*height/1.03
            seat=insertion(parts['iron'],parts['quarry'],axis,2.29+height)
            bars.append(dict(positive=int((seat>0).sum()),samples=len(height),
                             depthMM=mm(seat[np.isfinite(seat)])))
    return dict(visible=int(visible.sum()),overGlass=int(use.sum()),bars=bars,
                positive=int((h>0).sum()),sharedDepthMM=mm(h[np.isfinite(h)]))


def decoded(root):
    """Prove every interior copy has the same two meshes as the exterior."""
    outside=root/'Exterior'
    result=dict(leaf={},fanlight={},shared=[])
    frames=[]
    for name,suffix in [('near',''),('far','_lod_0')]:
        for key in ('Leaf','TmImperialEntry'):
            file=outside/MESH/('ARGGid'+key+suffix+'.nif')
            parts,hulls,_=packcheck.decode(file)
            pieces={k:t['xyz'].reshape(-1,3,3)/70 for k,t in parts.items()}
            if key=='Leaf':
                if name=='near':collision=hulls/70
                row,frame=sample(pieces,collision)
                result['leaf'][name]=dict(row,jointsMM=joints(pieces),mesh=digest(file))
                frames.append(frame)
            else:
                result['fanlight'][name]=dict(fanlight(pieces),mesh=digest(file))
    result['leaf']['change']=compare(*frames)
    for d in sorted(root.iterdir()):
        if d==outside:continue
        files=[d/MESH/('ARGGidLeaf'+s+'.nif') for s in ('','_lod_0')]
        if not any(p.exists() for p in files):continue
        for name,path in zip(('near','far'),files):
            if digest(path)!=result['leaf'][name]['mesh']:
                raise ValueError(('Door differs from outside',d,name))
        result['shared'].append(d.name)
    if len(result['shared'])!=50:raise ValueError('Expected 49 buildings and one cabin')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('atlas',nargs=2,type=Path)
    parser.add_argument('materials',type=Path)
    parser.add_argument('stock',nargs=2,type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    report=stock(*args.atlas,args.materials)
    report['decoded']=[decoded(p) for p in args.stock]
    prior,current=report['decoded']
    if prior['shared']!=current['shared']:raise ValueError('Changed allocation')
    report['exports']=exports(args.stock)
    expected={str(Path(d)/MESH/'ARGGidLeaf_lod_0.nif') for d in ['Exterior',*current['shared']]}
    expected.update(str(Path('Exterior')/MESH/('ARGGidTmImperialEntry'+s+'.nif')) for s in ('','_lod_0'))
    if report['exports']['changed'].keys()!=expected:
        raise ValueError('Unexpected changed meshes')
    report['script']=digest(Path(__file__))
    args.output.write_text(json.dumps(report,sort_keys=True,indent=1,allow_nan=False)+'\n')
