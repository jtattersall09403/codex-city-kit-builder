"""Measure the static forge bay against provisional station and approach boxes."""
import argparse
from contextlib import chdir
import importlib.util
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
spec=importlib.util.spec_from_file_location('lintel_trial', HERE.parent/'stone/trial.py')
lintel=importlib.util.module_from_spec(spec)
spec.loader.exec_module(lintel)
from clearance import triangles, EPS, pair
from fabric import Fabric
import finish
import forge
import roomkit
import thorn_lens
from roomcheck import geometry
from weathering import Loss, variant

KEY='ArnesianForge'
VIEWS={
    'main': ([-1.73,-12.9,4.32],[0,-1.03,1.53],65.),
    'high': ([2.66,-4.14,5.79],[0,-.93,1.48],27.),
    'low': ([1.03,-4.24,.89],[0,-1.05,2.01],30.),
    'shoe': ([-2.32,-3.54,1.67],[-1.31,-1.53,.528],48.),
}
# Surface losses on a single workshop specimen. Keep the bearing floor intact.
fixture=variant(KEY,forge.surround,[
    Loss('freestone',(-1.536,-1.318,.721),(1,1,0),(.084,.094,.061),.028,.048,2),
    Loss('freestone',(1.088,-1.428,2.05),(1,1,-1),(.089,.088,.074),.032,.054,3),
    Loss('freestone',(-.552,-1.442,2.354),(0,1,1),(.091,.084,.063),.027,.042,4),
    Loss('basalt',(-1.556,-1.323,.096),(1,1,0),(.084,.095,.083),.029,.046,5),
    Loss('ironred',(-1.145,-1.429,2.29),(0,1,-1),(.069,.05,.041),.017,.033,8),
])


def programme(info):
    """Borrow only the comparison extents. All poses belong to this trial."""
    load=lambda path: json.loads(path.read_text())
    town=HERE.parents[1]
    req=load(town/'authority/furnishing.json')
    job=next(x for x in req['requests'] if x['id']=='forge-and-anvil')
    asset=req['assets'][job['asset']]
    if (job['host'],job['seq'],asset['type'],asset['use'],asset['keyword'])!=(
            'Forge',[3,4],'FURN','craft','CraftingSmithingForge'):
        raise ValueError('Check native function and station')
    stock=load(HERE.parent/'stock-audit/inventory.json')
    size=np.array(stock['provisional_gideon_extents_mm']['Forge'])/1000
    slots=load(ROOT/'cities/thorn/fit_trial/requirements.json')['rooms']['HomeThorn_WestForge']['slots']
    worker=next(r for r in slots if r['role']=='smith access')['extent']
    socket=next(s for s in info['sockets'] if s[0]=='forge')
    slots={'station':dict(position=socket[1:],extent=size.tolist()),
           'smith':dict(position=[-.51,-2.756,0,0],extent=worker),
           'learner':dict(position=[.51,-2.756,0,0],extent=worker),
           'passage':dict(position=[0,-3.804,0,0],extent=[3.5,1.08,2.33])}
    for k,a in slots.items():
        for j,b in slots.items():
            if k<j and pair(a,b)>EPS:
                raise ValueError(('overlapping reserves',k,j))
    return dict(request=job['id'],seq=job['seq'],asset=asset,slots=slots,measured=False,bound=False)


def sample(mesh,job):
    slots=job['slots']
    def hits(slot,dx=0,dy=0):
        x,y,z,_=slot['position']
        r=np.array(slot['extent'])*.5
        return int(triangles(mesh-[x+dx,y+dy,z+r[2]],r-EPS).sum())

    clear={k:hits(slot) for k,slot in slots.items()}
    reserve=slots['station']
    clear['formerConflict']=hits(reserve,dy=.223)
    strikes=[hits(reserve,dx=dx,dy=dy) for dx,dy in ((-.27,.223),(.27,.223),(0,.78))]
    if any(clear.values()) or not all(strikes):
        raise ValueError(('Reserve or controls',clear,strikes))

    # Find first entry to within 1 mm over the formerly failing 223 mm depth.
    def first(dx,dy):
        lo,hi=0,780 if not dx else 270
        while hi-lo>1:
            mid=(lo+hi)//2
            if hits(reserve,dx*mid/1000,dy*mid/1000 if not dx else .223):
                hi=mid
            else:
                lo=mid
        return hi

    scene=EmbreeScene()
    hold=TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    x,y,z,_=reserve['position']
    w,d,h=reserve['extent']
    xx,yy=np.meshgrid(np.linspace(x-w/2,x+w/2,21),np.linspace(y-d/2,y+d/2+.223,19))
    pos=np.column_stack([xx.ravel(),yy.ravel(),np.full(xx.size,.1)]).astype('f')
    down=np.zeros_like(pos)
    down[:,2]=-1
    result=scene.run(pos,down,output=1)
    offsets=(result['tfar']-.1)*1000
    if min(result['geomID'])<0 or offsets.max()>.1 or offsets.min()<-.1:
        raise ValueError(('Pad support',offsets.min(),offsets.max()))
    return dict(hits=clear,strikes=strikes,firstHitMm=[first(-1,0),first(1,0),first(0,1)],
                padRays=len(pos),padBelowDatumMm=np.round([float(offsets.min()),float(offsets.max())],3).tolist())


def readback(folder,info,job):
    """Decode the actual collision and both visual meshes separately."""
    import export, packcheck
    export.writer=export.writer.resolve()
    export.out=folder
    result={}
    with chdir(folder):
        for level,label in enumerate(('near','mid')):
            data=export.bake(KEY,np.ones(3),level,'tsonac')
            cost=dict(zip(('stem','shapes','vertices','triangles','collision','minUV2','bytes'),data))
            parts,hulls,_=packcheck.decode(folder/(data[0]+'.nif'))
            for m,offset,n in info[str(level)]:
                rows=export.source(level)[offset//32:offset//32+n]
                np.testing.assert_array_equal(parts[m]['rgba'][:,:3],export.vertex_rgb(KEY,m,rows,'tsonac'))
                np.testing.assert_allclose(parts[m]['xyz']/70,rows[:,:3],rtol=0,atol=1.e-6)
            mesh=np.concatenate([p['xyz'] for p in parts.values()]).reshape(-1,3,3)/70
            result[label]=dict(cost,verifiedCorners=3*len(mesh),clearance=sample(mesh,job))
            if level==0:
                result['collision']=sample(np.asarray(hulls).reshape(-1,3,3)/70,job)
    return result


def trial(folder,mats,dest):
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1',KEEP_BURIED='0')
    meta=roomkit.read(mats/'index.json')
    city,counts=roomkit.bake(folder,{KEY:fixture},[[KEY,0,0,0,0,'Tsonac',1,1,1]],meta,interior=False)
    atlas=folder/'atlas'
    info=city['pieces'][KEY]
    job=programme(info)
    report=dict(profile='game',generator=thorn_lens.digest(Path(forge.__file__)),
                sockets=info['sockets'],boxes=len(info['hulls']),provisional=job,cuts={},renders={})
    for label,level in [('near',0),('mid',1),('collision',None)]:
        density={}
        if level is None:
            mesh=geometry(atlas,city,'collision')
        else:
            rows=np.fromfile(atlas/f'city{level}.bin','<f4').reshape(-1,8)
            for m,offset,n in info[str(level)]:
                with Image.open(mats/(finish.substrate(m)+'.png')) as pic:
                    density[m]=lintel.density(rows[offset//32:offset//32+n],pic.width)
            mesh=rows[:,:3].reshape(-1,3,3)
            if triangles(mesh-[0,-1.238,2.1],np.array([.53,.241,.19])).any():
                raise ValueError('Broken arch or hanging lining')
            if triangles(mesh-[0,-.433,2.21],np.array([.17,.023,1.42])).any():
                raise ValueError('Blocked throat')
        report['cuts'][label]=dict(triangles=len(mesh),medianTexelsPerMetre=density,
            bounds=np.round(np.array([mesh.min((0,1)),mesh.max((0,1))],float),5).tolist(),
            clearance=sample(mesh,job))
        print(label,len(mesh),report['cuts'][label]['clearance']['firstHitMm'],flush=True)
    contacts=np.array([p['clearance']['firstHitMm'] for p in report['cuts'].values()])
    if np.max(np.ptp(contacts,axis=0))>5:
        raise ValueError(('Visual and collision differ by over 5 mm',contacts))
    if os.getenv('NIF_WRITER'):
        report['SSE']=readback(folder,info,job)
        for name,part in report['SSE'].items():
            packed=part if name=='collision' else part['clearance']
            if packed!=report['cuts'][name]['clearance']:
                raise ValueError(('NIF clearance changed',name))
    master=Fabric(KEY,profile='source')
    fixture(master)
    report['masterTriangles']=sum(len(rows)//3 for rows in master.pack(meta,detail='master').values())
    for name,view,level,grey in [('near','main',0,False),('grey','main',0,True),('mid','main',1,False),
                                 ('high','high',0,False),('low','low',0,False),
                                 ('shoe','shoe',0,False),('shoe-grey','shoe',0,True)]:
        path=dest/(name+'.jpg')
        pic,log=thorn_lens.render(atlas,VIEWS[view],852,level,grey,mats,6,10,
                                  soiled=not grey,sun_direction=(-.67,-.94,.55))
        if log['missing'] or log['reverse']>.01*log['covered']:
            raise ValueError(log)
        pic.save(path,quality=91,optimize=True,subsampling=0)
        report['renders'][name]=dict(log,image=thorn_lens.digest(path))
        print(name,counts,log['reverse'],flush=True)
    (dest/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('--out',type=Path,default=HERE/'trial')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        trial(Path(tmp),args.materials.resolve(),args.out)
