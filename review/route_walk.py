"""Sweep every outbound route of a built district on visual and collision geometry at both distances.
Run from the site folder after a survey: python src/route_walk.py [--out Review/route-walk.json]
Reads survey/outbound.json and the atlas. Each route is walked along its centre, both
flanks and across every landing, in both directions. Terrain counts as collision.
Each walled route also has both shoulder edges sampled every 0.5 m against the terrain
just beyond them. An edge more than the 377 mm skirt above it needs a wall, except at a
seat or where another surveyed road meets it.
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
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
SKIRT=.377;RAISE=.114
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

def edges(survey,land,roads={}):
    """Unwalled shoulder edges standing above the ground beyond them, per route side."""
    scene=EmbreeScene();TriangleMesh(scene,np.ascontiguousarray(land,'f'));top=float(land[...,2].max())+1
    found=[k for group in survey['crossings'].values() for k in group];out={}
    for name,walls in survey.get('walls',{}).items():
        route=survey['routes'][name];p=np.asarray(route['stations'],float);w=route['width']
        others=[np.asarray(q)[:,:2] for k,q in {**roads,**{k:r['stations'] for k,r in survey['routes'].items()}}.items() if k!=name]
        blocked=sh.union_all([roadway.footprint(k,w/2+2.4).buffer(3.6) for k in found]+[sh.LineString(q).buffer(4.6) for q in others])
        s=np.arange(0,roadway.chain(p)[-1],.5);q,n=roadway.along(p,s)
        for side in (-1,1):
            e=q[:,:2]+side*(w/2+roadway.SHOULDER)*n;ok=~sh.intersects_xy(blocked,*e.T)
            probe=np.column_stack((e+side*.05*n,np.full(len(e),top)))
            hit=scene.run(probe.astype('f'),np.tile([0,0,-1],(len(e),1)).astype('f'),output=1)
            exposure=q[:,2]+RAISE-np.where(hit['geomID']>=0,top-hit['tfar'],-np.inf)
            cover=np.zeros(len(s),bool)
            for wall in walls:
                if wall['side']==side:cover|=(s>=wall['start']-.1)&(s<=wall['end']+.1)
            free=ok&~cover;bad=free&(exposure>SKIRT)
            out[f'{name} {side:+d}']=dict(samples=int(ok.sum()),walled=int((cover&ok).sum()),open=int(bad.sum()),
                worst=round(float(exposure[free].max()),3) if free.any() else 0.,first=[round(float(v),1) for v in s[bad][:8]])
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
    if survey.get('walls'):
        land=[t for k,t in parts(site/'atlas',city,0,'visual',zone.buffer(8)) if k.endswith('/Land')]
        roads=json.loads((site/'survey/district.json').read_bytes()).get('roads',{}) if (site/'survey/district.json').exists() else {}
        result['edges']=edges(survey,np.concatenate(land),roads) if land else {}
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
    for side,e in report.get('edges',{}).items():print('edge',side,e)
    sys.exit(int(any(s['failures'] for level in report['lods'] for s in level.values()) or any(e['open'] for e in report.get('edges',{}).values())))
