"""Sweep every outbound route of a built district on visual and collision geometry at both distances.
Run from the site folder after a survey: python src/route_walk.py [--out Review/route-walk.json]
Reads survey/outbound.json and the atlas. Each route is walked along its centre, both
flanks and across every landing, in both directions. Terrain counts as collision.
"""
from pathlib import Path
import argparse, json, sys
from itertools import product
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'kits').exists():
    for part in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se','targets/skyrim-argonia'):
        sys.path.append(str(ROOT/part))
import assembly_walk, roadway
from fabric import frame
CUBE=np.array(list(product([-.5,.5],repeat=3)))

def parts(atlas,city,level,mode,zone):
    """Placed triangles within the padded route zone, one owner per placement."""
    v=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    out=[]
    for i,(key,x,y,z,a,g,u,t,w) in enumerate(city['layout']):
        if key=='Water':continue
        piece=city['pieces'][key]
        if mode=='visual' or key=='Land':
            groups=[v[j//32:j//32+n,:3] for _,j,n in piece[str(level)]]
            if not groups:continue
            tri=np.concatenate(groups).reshape(-1,3,3)
        elif piece['hulls']:
            tri=np.concatenate([(CUBE*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[assembly_walk.SIDES] for h in piece['hulls']])
        else:continue
        world=(tri*[u,t,w])@frame(a).T+[x,y,z]
        lo,hi=world[:,:,:2].min(1),world[:,:,:2].max(1)
        keep=sh.intersects(zone,sh.box(lo[:,0],lo[:,1],hi[:,0],hi[:,1]))
        if keep.any():out.append((f'{i}/{g}/{key}',np.ascontiguousarray(world[keep],'f')))
    return out

def run(site,out=None):
    survey=json.loads((site/'survey/outbound.json').read_bytes())
    city=json.loads((site/'atlas/city.json').read_bytes())
    found=[k for group in survey['crossings'].values() for k in group]
    walk=[];lengths={}
    for name,route in survey['routes'].items():
        p=np.asarray(route['stations'],float);line=sh.LineString(p[:,:2])
        mine=[k for k in found if all(line.distance(sh.Point(k[e][:2]))<.05 for e in 'ab')]
        lengths[name]=dict(length=round(float(roadway.chain(p)[-1]),1),crossings=len(mine))
        for flank,points in roadway.walks(p,route['width'],mine,route.get('reach')).items():
            walk.append(dict(id=f'{name}/{flank}',points=points));walk.append(dict(id=f'{name}/{flank}/return',points=points[::-1]))
    routes=list(assembly_walk.segments(walk))
    zone=sh.union_all([sh.LineString(np.asarray(w['points'])[:,:2]).buffer(3.) for w in walk])
    sh.prepare(zone)
    result=dict(routes=lengths,paths=len(walk),lods=[])
    for level in (0,1):
        result['lods'].append({mode:assembly_walk.sweep(parts(site/'atlas',city,level,mode,zone),routes) for mode in ('visual','collision')})
    if out:out.write_text(json.dumps(result,indent=1))
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site',type=Path,default=Path('.'))
    parser.add_argument('--out',type=Path)
    report=run(parser.parse_args().site,parser.parse_args().out)
    for level,streams in enumerate(report['lods']):
        for mode,s in streams.items():
            print(level,mode,s['segments'],'segments',s['columns'],'columns','worst',s['worst'],len(s['failures']),'failures',flush=True)
            for f in s['failures'][:20]:print('  ',f)
    sys.exit(int(any(s['failures'] for level in report['lods'] for s in level.values())))
