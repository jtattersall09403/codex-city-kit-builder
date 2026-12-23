"""Bake and inspect one Arnesian lintel. Run from the repository root."""
import argparse
from contextlib import chdir
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/p) for p in ('kits/core','kits/materials','kits/blackwood',
             'kits/thornmarsh','kits/arnesian','review','targets/skyrim-se',
             'targets/skyrim-argonia','tools','viewer')]

import stone
import roomkit
import thorn_lens
from weathering import Loss, variant
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from fabric import Fabric
from clearance import triangles
from roomcheck import geometry

KEY='ArnesianFront'
VIEWS={'main':([-1.63,-6.45,1.60],[0,0,1.72],41.),
       'detail':([1.94,-4.95,1.25],[0,-.34,2.58],45.),
       'reverse':([4.42,4.95,1.29],[0,.36,2.16],43.),
       'underside':([.95,-1.87,.92],[.3,-.08,2.66],30.),
       'top':([3.6,-5.6,5.4],[0,0,1.85],41.)}


def fresh(f):
    for sign in (-1,1):
        with f.at(sign*1.38,0,0):
            stone.pier(f,seed=11+sign,reveal=-sign)
    with f.at(0,0,2.418):
        stone.cornice(f)


# Damage belongs to this worn example, outside the shared stock.
fixture=variant(KEY,fresh,[
    Loss('freestone',(.99,-.499,3.361),(0,1,-1),(.119,.084,.093),.036,.038,1),
    Loss('freestone',(-1.57,-.507,3.187),(0,1,1),(.095,.068,.087),.031,.033,4),
    Loss('freestone',(-1.728,-.337,1.338),(1,1,0),(.077,.08,.104),.036,.036,2),
    Loss('ironred',(.28,-.453,2.818),(0,1,1),(.065,.051,.073),.021,.023,9),
])


def bearing_rays(mesh):
    # Sight along the depth of the stack, including both concealed bearings.
    scene=EmbreeScene()
    hold=TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    x,z=np.meshgrid(np.r_[-1.38,-1.23,-1.53,1.38,1.23,1.53],np.arange(.0025,3.32,.001))
    origins=np.column_stack([x.ravel(),np.full(x.size,-2),z.ravel()]).astype('f')
    rays=np.zeros_like(origins)
    rays[:,1]=1
    misses=scene.run(origins,rays)<0
    if misses.any():
        raise ValueError(('Light leaks',int(misses.sum()),origins[misses][:8]))
    return len(origins)


def transfer(folder,city):
    import export,packcheck
    export.writer=export.writer.resolve()
    result=[]
    for d in (0,1):
        export.out=folder
        with chdir(folder):
            data=export.bake(KEY,np.ones(3),d,'tsonac')
        out=dict(zip(('stem','shapes','vertices','triangles','collision','minUV2','bytes'),data))
        parts,_,_=packcheck.decode(folder/(data[0]+'.nif'))
        out['paint']={m:len(np.unique(rows['rgba'][:,:3],axis=0))
                      for m,rows in parts.items() if 'rgba' in rows.dtype.names}
        promoted=city['pieces'][KEY][str(d)]
        if set(out['paint'])!={m for m,_,_ in promoted} or min(out['paint'].values())<2:
            raise ValueError('Missing vertex variation')
        for m,offset,count in promoted:
            rows=export.source(d)[offset//32:offset//32+count]
            expected=export.vertex_rgb(KEY,m,rows,'tsonac')
            np.testing.assert_array_equal(parts[m]['rgba'][:,:3],expected)
            np.testing.assert_allclose(parts[m]['xyz']/70,rows[:,:3],rtol=0,atol=1.e-6)
        out['verifiedCorners']=sum(len(v) for v in parts.values())
        result.append(out)
    return result


def density(rows,size):
    # Median areal density weighted by physical surface area.
    p=rows.reshape(-1,3,8).astype(float)
    a,b=(p[:,1:]-p[:,:1]).transpose(1,0,2)
    area=np.linalg.norm(np.cross(a[:,:3],b[:,:3]),axis=1)
    uv_area=np.abs(a[:,6]*b[:,7]-a[:,7]*b[:,6])
    if np.any(area<=0) or np.any(uv_area<=0):
        raise ValueError('Collapsed chart')
    scale=size*np.sqrt(uv_area/area)
    order=np.argsort(scale)
    weighted=np.cumsum(area[order])
    return round(float(scale[order[np.searchsorted(weighted,weighted[-1]*.5)]]),2)


def check(folder, mats, dest):
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1')
    import finish
    from PIL import Image
    meta=roomkit.read(mats/'index.json')
    city,counts=roomkit.bake(folder,{KEY:fixture},[[KEY,0,0,0,0,'Tsonac',1,1,1]],meta,interior=False)
    atlas=folder/'atlas'
    info=city['pieces'][KEY]
    report=dict(profile='game',triangles=counts,collisionBoxes=len(info['hulls']),
                sockets=info['sockets'],cuts={},renders={})
    if os.getenv('NIF_WRITER'):
        report['SSE']=transfer(folder,city)
    master=Fabric(KEY,profile='source')
    fixture(master)
    parts=master.pack(meta,detail='master')
    report['masterTriangles']=sum(len(v)//3 for v in parts.values())
    for name,level in [('near',0),('mid',1),('collision',None)]:
        if level is None:
            mesh=geometry(atlas,city,'collision')
        else:
            rows=np.fromfile(atlas/f'city{level}.bin','<f4').reshape(-1,8)
            mesh=rows.reshape(-1,3,8)[:,:,:3]
        extent=np.array([1.8,1.6,2.33])
        centre=[0,0,1.166]
        contacts=[int(triangles(mesh-np.add(centre,d),extent/2).sum())
                  for d in ((0,0,0),(.38,0,0),(0,0,.25))]
        if contacts[0] or not all(contacts[1:]):
            raise ValueError((name,contacts))
        costs={} if level is None else {m:n//3 for m,_,n in info[str(level)]}
        report['cuts'][name]=dict(triangles=len(mesh),perMaterial=costs,
                                  clearanceAndControls=contacts,throughRays=bearing_rays(mesh),
                                  bounds=np.array([mesh.min((0,1)),mesh.max((0,1))],float).round(5).tolist())
        if level is not None:
            scale={}
            for m,offset,n in info[str(level)]:
                with Image.open(mats/(finish.substrate(m)+'.png')) as source:
                    scale[m]=density(rows[offset//32:offset//32+n],source.width)
            report['cuts'][name]['medianTexelsPerMetre']=scale
    for name,key,level,grey in [('near','main',0,False),('grey','main',0,True),
                                ('mid','main',1,False),('detail','detail',0,False),
                                ('detail-grey','detail',0,True),('top','top',0,False),
                                ('reverse','reverse',0,False),('underside','underside',0,False)]:
        out=dest/(name+'.jpg')
        pic,log=thorn_lens.render(atlas,VIEWS[key],880,level,grey,mats,6,10,
                                  soiled=not grey,sun_direction=(.65,-.89,.52))
        if log['missing'] or log['reverse']>.01*log['covered']:
            raise ValueError(log)
        pic.save(out,quality=92,optimize=True,subsampling=0)
        report['renders'][name]=dict(log,image=thorn_lens.digest(out))
        print(name,counts,log['reverse'],flush=True)
    (dest/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('--out',type=Path,default=HERE/'revised')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        check(Path(tmp),args.materials,args.out)
