"""Physical street trial in local metres. No district or runtime transforms."""
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import math
import os
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

import merchant_row, market_cistern, cistern_court, court_arch, civic_stair
import dres_bay, streets, market_walk, roomkit, roomcheck, thorn_lens, clearance
from fabric import frame
from market_sample import MATS, HERE

OUT = HERE/'research/Physical/merchant'
EYE = [.85,-18.5,1.65]
VIEWS = {'corner':[EYE,[5.8,-.1,4.38],18],
         'water':[[9.6,-15.8,1.36],[7.9,-9.9,1.4],20],
         'back':[[17.2,12.2,3.05],[8,-1,2.36],21]}


def ramp(d,z):
    return [20.8+d*math.sin(.47),21+d*math.cos(.47),z]


def paving(f):
    # Three strips meet the covered run flush with the court. Leave the
    # upstream side of the channel clear for its inlet.
    f.box('flags',0,4.8,-.14,9.6,9.6,.28,0,True)
    f.box('flags',5.1,13.55,-.14,19.8,7.9,.28,0,True)
    # Square apron mitred into the skewed foot of the first flight.
    a,b=ramp(0,0)[:2]
    u,v=math.cos(.47)*4.8,math.sin(.47)*4.8
    outline=[(-4.8,17.5),(15.,17.5),(15.,b-v),(a+u-12.8,b-v),(a-u-12.8,b+v),(-4.8,b+v)]
    # Constant-height rectangular strips for collision. End flush at the step.
    for poly in ([outline[0],outline[1],outline[2],(-4.8,b-v)],
                 [(-4.8,b-v),outline[3],outline[4],outline[5]]):
        f.loft('flags',[[(x,y,z) for x,y in poly] for z in (-.28,0)])
    f.hit(5.1,(17.5+b-v)/2,-.14,19.8,b-v-17.5,.28)
    with f.at(a-12.8,b,0,-.47):
        f.hit(0,-2.9,-.154,9.6,5.8,.28)
    f.hit((-4.8+a-u-12.8)/2,b,-.14,a-u-8,2*v,.28)


def section(*, folded=False):
    lib,rows = merchant_row.section(right=False)
    lib.update(TilePass=court_arch.vault, CourtEntry=partial(court_arch.vault,deep=False),
               Runoff=cistern_court.court, TsonacCistern=market_cistern.cistern,
               Planter=market_cistern.planter, TsonacSeat=market_cistern.seat, ThroughFlags=paving, Flight=civic_stair.flight,
               Landing=civic_stair.landing, Counter=market_walk.stall, Factor=dres_bay.factor, Shutter=partial(streets.leaf,detailed=True))
    def add(name,x,y,z=0,angle=0,tag='TileArch'):
        rows.append([name,x,y,z,angle,tag,1,1,1])
    add('TilePass',12.8,0)
    add('ThroughFlags',12.8,0,tag='Paving')
    add('CourtEntry',3.45,-17.92)
    add('Runoff',0,0,tag='Street surfaces')
    add('TsonacCistern',8.5,-10,tag='Tsonac market')
    add('TsonacSeat',4.52,-11.7,0,1.97,'Tsonac market')
    add('TsonacSeat',11.18,-13.91,0,-2.63,'Tsonac market')
    for x,y in ((-1.26,-15.69),(-6.3,-2.17),(2.38,-2.15),(7.93,-2.12),
                (5.97,-8.62),(10.83,-8.18),(16.3,-6.35),(16.55,-12.8)):
        add('Planter',x,y,tag='Tsonac market')
    for y in (-3.2,-9.6,-16.):
        add('Factor',18.5,y,0,-math.pi/2,'Dres merchants')
        add('Shutter',18.955,y,0,-math.pi/2,'Dres merchants')
    for i in range(2):
        add('Flight',*ramp(9.4*i,4.2*i),-.47,tag='Dres ascent')
        add('Landing',*ramp(7.8+9.4*i,4.2*(i+1)),-.47,tag='Dres ascent')
    for x in (-9.6,-6.4,3.2,6.4):
        add('Counter',x,-1.15)
    if folded:
        rows = turn_shop(lib,rows)
    return lib,rows


def turn_shop(lib,rows):
    """Turn the western shop inwards. Omit the walk over the inside corner."""
    import house
    from math import pi
    def retain(row):
        key,x,y,z,a,group,*_=row
        if group=='TileShopWest' or group=='TileArch' and key.startswith('TmFold'):
            return False
        if x<0 and key in ('Counter','Planter') and y>-8:
            return False
        return not (key=='TmWalk' and x< -5)
    out=list(filter(retain,rows))
    lib['TilePass']=partial(court_arch.vault,single=True)
    for x in (9.6,12.8,16.):
        end=x==16.
        key='ArchStop' if end else 'ArchRun'
        lib[key]=partial(house._roof,depth=1,reed=False,end=end)
        out.append([key,x,1.6,6.8,0,'TileArch',1,1,1])
    def west(key,x,y,z=0,a=0):
        # +X faces into the square. A full bay bears against the hall wall.
        if x>3. and (key=='TmWalk' or key.endswith('Light') and y< -4.7):
            return
        # The hall canopy post blocks a direct approach to the middle bay.
        # Put the door and its leaf together on the outer bay, and trade
        # beneath the middle awning at the inside of the bend.
        if key in ('TmDresEntry','Leaf'):
            x=-3.2
        elif key=='TmDresLight' and y< -4.7 and x< -3.:
            x=0.
        out.append([key,-12.8-y,-1.6+x,z,a+pi/2,'TileShopWest',1,1,1])
    house.assemble(lib,west,'dres',3,3,1)
    west('Counter',0.,-5.92)
    west('Planter',-5.39,-7.25)
    return out


def users(model):
    pts,angles={},{}
    for name,x,y,z,a,*_ in model['layout']:
        if name not in ('TsonacCistern','TsonacSeat'):
            continue
        for role,u,v,w,b in model['pieces'][name]['sockets']:
            p=frame(a)@[u,v,w]+[x,y,z]
            if role=='water-out':
                # Keep the lip and the moving water in front of the user.
                p=np.array([8.5,-10.,0])+frame(a+b)@[0,-2.94,0]
            elif role!='seat-access':
                continue
            key=role+str(len(pts))
            pts[key]=p.tolist()
            angles[key]=a+b
    assert len(pts)==4
    return pts,angles


def visibility(tri):
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    results={}
    for name,dst in dict(gable=[0,-1.73,9.1],cistern=[7.9,-10.6,1.68],
                         climb=ramp(3.9,2.28),crest=ramp(17.8,8.52)).items():
        direction=np.subtract(dst,EYE)
        length=np.linalg.norm(direction)
        d=np.array([direction/length],'f')
        h=scene.run(np.array([EYE],'f'),d,output=1)
        hit=float(h['tfar'][0]) if h['geomID'][0]>=0 else None
        results[name]=dict(target=dst,firstHit=None if hit is None else (EYE+d[0]*hit).round(3).tolist(),
                           clearToWithinHalfMetre=bool(hit is None or hit>=length-.5))
    return results


def check(atlas,model,tmp,folded=False):
    people,angles=users(model)
    stations={'arrival':EYE[:2]+[0.],'hall':[0,-.92,0],'shop':[-12.8,-.92,0],
              'underpass':[12.8,5,0],'upper':ramp(17.9,8.4),**people}
    lines={'arch':[[12.8,-3,0],[12.8,10,0],ramp(-.6,0)],
           'fronts':[[-13,-3.25,0],[12.8,-3.25,0]],
           'approach':[stations['arrival'],[.85,-5,0],[0,-3,0],stations['hall']],
           'climb':[ramp(-.6,0),ramp(0,0),ramp(7.8,4.2),ramp(9.4,4.2),
                    ramp(17.2,8.4),stations['upper']]}
    if folded:
        stations.update(shop=[-7.08,-4.8,0], underpass=[12.8,1.6,0])
        lines['fronts'][0]=[-5.,-3.25,0]
        lines['shop']=[[-3.6,-3.25,0],[-3.6,-4.8,0],stations['shop']]
    token,driver=roomcheck.recast(tmp)
    result=dict(recast=token,stations=stations,userYaw=angles,lines=lines)
    for mode in ('collision','render'):
        tri=roomcheck.geometry(atlas,model,mode)
        blocked=[]
        for key,p in people.items():
            if clearance.triangles((tri-p-[0,0,.946])@frame(angles[key]),np.array([.467,.467,.918])).any():
                blocked.append(key)
        r=roomcheck.validate(tri,driver,4,stations,lines,'MerchantCorner')
        result[mode]=dict(triangles=len(tri),blocked=blocked,visibility=visibility(tri),
                          **{k:r[k] for k in ('ok','issues','corridors','direct','spans')})
        print(mode,len(tri),blocked,r['issues'],result[mode]['visibility'],flush=True)
    return result


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--preview',type=Path,help='Write a fast colour proof only')
    ap.add_argument('--folded',action='store_true',help='Test the one-bay arch and turned shop')
    args=ap.parse_args()
    out=args.preview or (OUT/'return' if args.folded else OUT)
    out.mkdir(exist_ok=True,parents=True)
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(HERE/'soil.json'))
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        lib,rows=section(folded=args.folded)
        model,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
        atlas=root/'atlas'
        report=dict(trianglesNearFar=counts,layout=rows)
        print(counts,flush=True)
        if not args.preview: report['tests']=check(atlas,model,root,args.folded)
        views=['corner','corner-grey','water','back']
        if args.folded:
            views=['corner','corner-grey','turn']
            VIEWS['turn']=[[8.,-14.2,6.1],[-4.9,-1.8,2.6],21]
        for name in (['corner'] if args.preview else views):
            path=out/(name+'.jpg')
            pic,meta=thorn_lens.render(atlas,VIEWS[name.split('-')[0]],800 if args.preview else 1120,
                    int(name=='back'),name.endswith('grey'),MATS,3 if args.preview else 6,26.,
                    soiled=True,sun_direction=(.39,-.74,.88))
            if meta['missing']: raise ValueError(meta['missing'])
            pic.save(path,quality=89,optimize=True)
            meta['image']=thorn_lens.digest(path)
            report[path.name]=meta
            print(path,flush=True)
        if args.preview:return
        (out/'corner.json').write_text(json.dumps(report,indent=1)+'\n')
        for stream in ('render','collision'):
            r=report['tests'][stream]
            if r['blocked'] or not r['ok'] or not all(v['clearToWithinHalfMetre'] for v in r['visibility'].values()): raise ValueError('See corner.json')


if __name__=='__main__':
    main()
