"""Compare clean SSE files with the registered Thorn atlases and walk decoded rooms."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile

import numpy as np
import export
import packcheck
import roomcheck
import site_export
import sse_readback
from fabric import frame
from thorn_lens import digest
from tools.navmesh import nif
from uvpack import area2


def compare(rows,verts,scale):
    """Writer preserves index order. Bound drift in game units and check handedness."""
    if len(rows)!=len(verts) or not len(rows):
        raise ValueError('Index count')
    distance=np.linalg.norm(rows[:,:3]*scale*70-verts['xyz'],axis=1)
    if not np.isfinite(distance).all() or distance.max()>.002:
        raise ValueError(('Position',distance.max()))
    a=rows[:,6:].astype(float)
    b=verts['uv'].astype(float)
    a[:,1]=1-a[:,1]
    if not (area2(a.reshape(-1,3,2))*area2(b.reshape(-1,3,2))>0).all():
        raise ValueError('Chart winding')
    d=a-b
    normal=rows[:,3:6]/scale
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    error=abs(normal-(verts['normal']/127.5-1))
    if not np.isfinite(error).all() or error.max()>.009:
        raise ValueError(('Normal',error.max()))
    return dict(position=float(distance.max()),normal=float(error.max()),
                repeat=float(abs(d-np.rint(d)).max()))


def scan(directory,data):
    site=packcheck.Site(directory)
    totals=site.report()
    read=sse_readback.scan(directory,data=data)
    model=roomcheck.read(directory/'atlas/city.json')
    variants,refs=export.plan(model=model)
    if list(site.refs.values())!=refs:
        raise ValueError('Placement drift')
    nifs={}
    errors=Counter()
    layers=Counter()
    for level,suffix in enumerate(('','_lod_0')):
        summary=read['levels'][('near','far')[level]]
        count=summary['totals']
        if summary['noFile'] or count['references']!=len(refs):
            raise ValueError(('Coverage',summary['noFile']))
        expected=[totals['triangles'+str(level)],totals['shapes'+str(level)],
                  0 if level else 12*totals['boxes']]
        if [count[k] for k in ('renderTris','shapeBatches','collisionTris')]!=expected:
            raise ValueError(('Counts',expected,count))
        stream=np.memmap(directory/'atlas'/f'city{level}.bin','<f4','r').reshape(-1,8)
        for stem,(key,scale,_) in variants.items():
            piece=site.lib[key]
            path=site.root/(stem+suffix+'.nif')
            parts,hulls,ids=packcheck.decode(path)
            layers.update(map(int,ids))
            if set(ids)-nif.SOLID_LAYERS:
                raise ValueError(('Layer',key))
            error=site_export.error([] if level else piece['hulls'],hulls,scale)
            factor=max((r['scale'] for r in refs if r['mesh']==stem),default=1)
            if error*factor>.05:
                raise ValueError(('Collision',key,error))
            errors['collision']=max(errors['collision'],float(error*factor))
            if set(parts)!={m for m,_,_ in piece[str(level)]}:
                raise ValueError(('Materials',key))
            for m,start,n in piece[str(level)]:
                rows=stream[start//32:start//32+n]
                delta=compare(rows,parts[m],scale)
                for k,v in delta.items():
                    errors[k]=max(errors[k],v)
            nifs[path.name]=digest(path)
    if set(nifs)!={p.name for p in site.root.glob('*.nif')}:
        raise ValueError('Unexpected files')
    return dict(atlas=digest(directory/'atlas/city.json'),files=nifs,
                errors=dict(errors),layers=dict(layers),doors=sum(r['type']=='DOOR' for r in refs),
                placements=digest(directory/'survey/placements.json'),
                levels={k:dict(**s['totals'],signature=s['sha256PlacementsAndNifDigests'])
                        for k,s in read['levels'].items()}),read


def placed(site,mode):
    out=[]
    for ref in site.refs.values():
        parts,boxes,_=packcheck.decode(site.root/(ref['mesh']+'.nif'))
        if mode=='render':
            t=np.concatenate([v['xyz'] for v in parts.values()]).reshape(-1,3,3)
        else:
            t=boxes
        out.append(((t@frame(-ref['yaw']).T)*ref['scale']+ref['position'])/70)
    return np.ascontiguousarray(np.concatenate(out),'f')


def walk(d,driver):
    room=roomcheck.read(d.joinpath('atlas').resolve().parent/'room.json')
    city=roomcheck.read(d/'atlas/city.json')
    targets,lines=roomcheck.programme(room,city)
    site=packcheck.Site(d)
    stats={}
    for mode in ('collision','render'):
        result=roomcheck.validate(placed(site,mode),driver,4,targets,lines,room['shell'])
        stats[mode]=dict(issues=result['issues'],spans=result['spans'],ok=result['ok'],
                         maxError=max(t['error'] for t in result['routes'].values()))
    return dict(stations=len(targets),lines=len(lines),revision=room['revision'],streams=stats)


def run(root,data,out):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    out.mkdir(parents=True,exist_ok=False)
    scopes={}
    textures={}
    walks={}
    with tempfile.TemporaryDirectory() as tmp:
        version,driver=roomcheck.recast(Path(tmp))
        for d in sorted(root.iterdir()):
            row,detail=scan(d,data)
            scopes[d.name]=row
            for path in detail['textureIndex']:
                if path not in textures:
                    textures[path]=digest(data/path)
            if d.name!='Exterior':
                walks[d.name]=walk(d,driver)
            else:
                detail.pop('scope')
                detail.pop('textureRoot')
                roomcheck.save(out/'outside.json',detail)
            packcheck.decode.cache_clear()
            print(d.name,row['errors'],flush=True)
    index=roomcheck.read((root/'Exterior/atlas').resolve()/'rooms/index.json')
    if {r['shell'] for r in index.values()}!=set(walks):
        raise ValueError('Incomplete rooms')
    modules=[nif,packcheck,export,roomcheck,sse_readback,site_export]
    receipt={Path(m.__file__).name:digest(Path(m.__file__)) for m in modules}
    receipt['driver']=digest(Path(__file__))
    roomcheck.save(out/'meshes.json',dict(sources=receipt,scopes=scopes,textures=textures))
    roomcheck.save(out/'walk.json',dict(recast=version,rooms=walks))
    if not all(s['ok'] for room in walks.values() for s in room['streams'].values()):
        raise ValueError('Inspect decoded route failures')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('root','data','out'):
        cli.add_argument(arg,type=Path)
    args=cli.parse_args()
    run(args.root,args.data,args.out)
