"""Check the unplaced kitchen assembly against provisional work and support spaces."""
import argparse
from contextlib import chdir
import importlib.util
from itertools import combinations
import json
from math import pi
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
spec=importlib.util.spec_from_file_location('lintel_trial',HERE.parent/'stone/trial.py')
lintel=importlib.util.module_from_spec(spec)
spec.loader.exec_module(lintel)
from clearance import EPS, box, pair, triangles
from fabric import Fabric
import finish
import quay_hearth as stock
import roomkit
import thorn_lens
from roomcheck import geometry
from weathering import Loss, variant

KEY='ArnesianQuayHearth'
fixture=variant(KEY,stock.hearth,[
    Loss('freestone',(-1.189,-1.39,1.19),(1,1,0),(.074,.073,.069),.026,.045,1),
    Loss('freestone',(2.37,-.991,.799),(-1,1,1),(.078,.073,.059),.022,.044,2),
    Loss('basalt',(.965,-1.553,.104),(1,1,0),(.081,.063,.07),.021,.043,3),
],budget=720)
VIEWS={'main':([1.75,-9.15,2.77],[.55,-.81,1.413],55.),
       'prep':([3.46,-3.04,1.364],[1.67,-.84,.697],36.),
       'low':([.008,-1.174,.53],[0,-.772,2.13],25.),
       'rim':([2.438,-3.45,4.637],[.11,-.703,2.32],36.)}


def programme(info):
    """Reuse the Dock Tavern comparison envelopes, with new local poses."""
    site=HERE.parents[1]
    schedule=roomkit.read(site/'authority/furnishing.json')
    req,=[r for r in schedule['requests'] if r['id']=='cook']
    asset=schedule['assets'][req['asset']]
    if (req['host'],req['zone'],req['seq'],req['asset'],asset['type'],asset['use'],asset['keyword'])!=(
           'QuayHouse','kitchen',[15],'pot','FURN','craft','CraftingCookpot'):
        raise ValueError('Check cooking request')
    source=ROOT/'cities/thorn/fit_trial/requirements.json'
    rows=roomkit.read(source)['rooms']['HomeThorn_DockTavern']['slots']
    pot,=[r for r in rows if r['role']=='cooking pot' and r['use']=='craft']
    cook,=[r for r in rows if r['role']=='cook access' and r['use']=='approach']
    reach=round(cook['frame'][1]-pot['frame'][1],4)
    if reach!=1.21 or pot['frame'][0]!=cook['frame'][0]:
        raise ValueError('Review historical worker spacing')
    sockets={s[0]:s[1:] for s in info['sockets']}
    x,y,z,a=sockets['cook']
    u,v,h,_=sockets['prep']
    if (x,y,z,a)!=(0,-.91,0,0) or h!=.91:
        raise ValueError('Review local fixture frame')
    def cell(pos,size):
        return dict(position=pos,extent=size)
    size=cook['extent']
    slots=dict(station=cell(sockets['cook'],pot['extent']),
               cook=cell([x,y-reach,z,pi],size),
               prep=cell([u,v-.936,0,pi],size),
               passage=cell([.6,-3.2,0,0],[4.36,1.08,2.33]))
    for i,j in combinations(slots,2):
        if pair(slots[i],slots[j])>EPS:
            raise ValueError(('Overlapping simultaneous uses',i,j))
    # Exact sweeps of a square, axis-aligned actor along straight segments.
    # The laterally moving cook needs an unoccupied preparation stance.
    sweeps={}
    for name in ('cook','prep'):
        at,to=slots[name]['position'][:2]
        sweeps[name+'EntryExit']=cell([at,(to-3.2)/2,0,0],[size[0],size[1]+3.2+to,2.33])
    sweeps['sidestep']=cell([u/2,y-reach,0,0],[size[0]+u,size[1],2.33])
    for name,sweep in sweeps.items():
        for key in ('station','cook','prep'):
            if key=='station' or (name!='sidestep' and not name.startswith(key)):
                if pair(sweep,slots[key])>EPS:
                    raise ValueError(('Occupied path',name,key))
    return dict(request=req,asset=asset,comparison=thorn_lens.digest(source),
                slots=slots,sweeps=sweeps,localSurface=stock.prep_surface(),
                registered=False,measuredNative=False,bound=False)


def sample(mesh,job):
    def count(slot,delta=(0,0,0)):
        c,r,axes=box(slot)
        return int(triangles((mesh-c-delta)@axes,r-EPS).sum())
    station=job['slots']['station']
    probes={**job['slots'],**job['sweeps']}
    probes['throat']=dict(position=[0,-.79,1.53,0],extent=[.6,.47,1.6])
    surface=job['localSurface']
    lo,hi=np.asarray(surface['polygons'][0]).min(0),np.asarray(surface['polygons'][0]).max(0)
    probes['shelfOverhead']=dict(position=[*(lo+hi)/2,0],extent=[*(hi-lo)[:2],surface['clearHeight']])
    hits={name:count(slot) for name,slot in probes.items()}
    if any(hits.values()):
        raise ValueError(('Occupied reserve',hits))
    # Use independent negative controls for lateral, rear, vertical and
    # approach conflicts. Record the first mm where the station intersects.
    def first(v):
        low,high=0,375
        if not count(station,v*high/1000):
            raise ValueError('Missed displaced appliance')
        while high-low>1:
            mid=(low+high)//2
            if count(station,v*mid/1000):
                high=mid
            else:
                low=mid
        return high
    strikes=[first(np.array(v)) for v in ((-1,0,0),(1,0,0),(0,1,0),(0,0,1))]
    blocked={'passIntoLintel':count(probes['sidestep'],(0,.15,0)),
             'walkIntoShelf':count(probes['prep'],(0,.25,0)),
             'lowerLoad':count(probes['shelfOverhead'],(0,0,-.014)),
             'shiftFlue':count(probes['throat'],(.11,0,0))}
    if min(blocked.values())<=0:
        raise ValueError(('Missed occupied controls',blocked))
    scene=EmbreeScene()
    hold=TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    def bearing(a,b,z,direction,n,m,limit=.1):
        x,y=np.meshgrid(np.linspace(a[0],b[0],n),np.linspace(a[1],b[1],m))
        origins=np.column_stack([x.ravel(),y.ravel(),np.full(x.size,z-direction*.09)]).astype('f')
        rays=np.zeros_like(origins)
        rays[:,2]=direction
        result=scene.run(origins,rays,output=1)
        delta=direction*(result['tfar']-.09)*1000
        if min(result['geomID'])<0 or abs(delta).max()>limit:
            raise ValueError(('Support deviation mm',min(delta),max(delta)))
        if direction>0:
            return dict(rays=x.size,nominalZ=z,withinMm=limit,
                        actualZmm=np.round([float(z*1000+v) for v in (delta.min(),delta.max())],2).tolist())
        return dict(rays=x.size,withinMm=limit)
    # The first trial showed daylight through a narrow join beside the work
    # surface. Test the wall itself from behind, including both arrises and
    # the low pier. Check the returns of the hood from inside the firebox.
    def seal(x,y,z,axis):
        origins=np.column_stack([x,y,z]).astype('f')
        rays=np.zeros_like(origins)
        rays[:,axis]=(-1 if axis==1 else 1)
        misses=scene.run(origins,rays)<0
        if misses.any():
            raise ValueError(('Opening through stock',origins[misses][:5]))
        return len(origins)
    x,z=np.meshgrid(np.arange(1.085,1.264,.002),np.arange(.023,2.11,.006))
    wall=seal(x.ravel(),np.full(x.size,.05),z.ravel(),1)
    x,y=np.meshgrid(np.arange(-.884,.89,.011),np.arange(-1.186,-.253,.011))
    band=(abs(x)>.39)|(abs(y+.79)>.32)
    hood=seal(x[band],y[band],np.full(band.sum(),1.561),2)
    c,r,_=box(station)
    return dict(hits=hits,negativeHits=blocked,firstContactMm=strikes,wallRays=wall,hoodRays=hood,
                pad=bearing(c-r,c+r,0,-1,33,23),top=bearing(lo,hi,lo[2],-1,21,13),
                slabBottom=bearing((-1.16,-1.55),(1.16,-.07),-.155,1,33,23,4),
                pierFoot=bearing((1.31,-.4),(2.31,-.052),-.012,1,21,9,4))


def readback(folder,info,job):
    import export,packcheck
    export.writer=export.writer.resolve()
    export.out=folder
    out={}
    with chdir(folder):
        for d,name in enumerate(('near','mid')):
            data=export.bake(KEY,np.ones(3),d,'tsonac')
            cost=dict(zip(('stem','shapes','vertices','triangles','collision','minUV2','bytes'),data))
            parts,hulls,_=packcheck.decode(folder/(data[0]+'.nif'))
            for mat,offset,n in info[str(d)]:
                rows=export.source(d)[offset//32:offset//32+n]
                np.testing.assert_array_equal(parts[mat]['rgba'][:,:3],export.vertex_rgb(KEY,mat,rows,'tsonac'))
                np.testing.assert_allclose(parts[mat]['xyz']/70,rows[:,:3],rtol=0,atol=1.e-6)
            mesh=np.concatenate([v['xyz'] for v in parts.values()]).reshape(-1,3,3)/70
            out[name]=dict(cost,verifiedCorners=3*len(mesh),clearance=sample(mesh,job))
            if d==0:
                out['collision']=dict(clearance=sample(np.asarray(hulls).reshape(-1,3,3)/70,job))
    return out


def trial(folder,mats,dest):
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1',KEEP_BURIED='0')
    meta=roomkit.read(mats/'index.json')
    city,_=roomkit.bake(folder,{KEY:fixture},[[KEY,0,0,0,0,'QuayHouse',1,1,1]],meta)
    atlas=folder/'atlas'
    info=city['pieces'][KEY]
    job=programme(info)
    report=dict(profile='game',generator=thorn_lens.digest(Path(stock.__file__)),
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
        report['cuts'][label]=dict(triangles=len(mesh),medianTexelsPerMetre=density,
            bounds=np.round(np.array([mesh.min((0,1)),mesh.max((0,1))],float),5).tolist(),
            clearance=sample(mesh,job))
        print(label,len(mesh),report['cuts'][label]['clearance']['firstContactMm'],flush=True)
    delta=np.ptp([v['clearance']['firstContactMm'] for v in report['cuts'].values()],axis=0)
    if max(delta)>5:
        raise ValueError(('Station contacts differ by over 5 mm',delta))
    if os.getenv('NIF_WRITER'):
        report['SSE']=readback(folder,info,job)
        for name,part in report['SSE'].items():
            if part['clearance']!=report['cuts'][name]['clearance']:
                raise ValueError(('NIF clearance changed',name))
    master=Fabric(KEY,profile='source')
    fixture(master)
    report['masterTriangles']=sum(len(rows)//3 for rows in master.pack(meta,detail='master').values())
    for name,view,level,grey in [('near','main',0,False),('grey','main',0,True),('mid','main',1,False),
                                 ('prep','prep',0,False),('low','low',0,False),('rim','rim',0,False)]:
        path=dest/(name+'.jpg')
        pic,log=thorn_lens.render(atlas,VIEWS[view],880,level,grey,mats,6,10,
                                  soiled=not grey,sun_direction=(-.5,-.94,.45))
        if log['missing'] or log['reverse']>.01*log['covered']:
            raise ValueError(log)
        pic.save(path,quality=91,optimize=True,subsampling=0)
        report['renders'][name]=dict(log,image=thorn_lens.digest(path))
        print(name,log['reverse'],flush=True)
    roomkit.write(dest/'report.json',report)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('--out',type=Path,default=HERE/'trial')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=args.out) as tmp:
        trial(Path(tmp).resolve(),args.materials.resolve(),args.out)
