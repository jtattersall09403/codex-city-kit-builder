"""Half-turn clearance and working path for the static cargo section."""
import json
from math import hypot, pi, radians, sin
from pathlib import Path

import numpy as np

from clearance import triangles
from fabric import frame
from roomcheck import geometry
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import landing
import quay_crane as stock

HERE=Path(__file__).resolve().parent
TOWN=HERE.parents[1]
KEY='ArnesianCrane'
PIVOT=(48.3,12.5,1.5)
BRINK=(50,-5,0)
ORIGIN=(BRINK[0]-landing.EDGE,BRINK[1],0)
TOP_END=41.695
LEVEL=1.5
BLOCKS=json.loads((TOWN/'blocks/district.json').read_text())
STAIR=json.loads((HERE.parent/'landing/report.json').read_text())['fits']['shelf+0.000']
DOOR=BLOCKS['plots']['CarversYard']['door']
NORTH=DOOR['xy'][1]
BLOCK=(1.20,.84,.72)
SWAY=5.
FLOAT=.17


def reservations():
    """Keep the actual landing volumes, then continue at 1.2 m to the cutter."""
    np.testing.assert_allclose(BLOCKS['gates']['Quay'],[49,BRINK[1]])
    np.testing.assert_allclose(BLOCKS['stations']['Cargo'],[45,NORTH])
    np.testing.assert_allclose(DOOR['xy'],[40,NORTH])
    np.testing.assert_allclose(DOOR['station'],[41.35,NORTH])
    np.testing.assert_allclose(BLOCKS['plots']['CarversYard']['z'],2.5)
    for zone,box in [('Quay',(40,-14,50,6)),('Cargo',(40,6,50,20))]:
        record=BLOCKS['spaces'][zone]
        corners=np.array(record['footprint']['coordinates'][0])
        np.testing.assert_allclose(np.r_[corners.min(0),corners.max(0)],box)
        np.testing.assert_allclose(record['z'],LEVEL)
    x0,y0,_=ORIGIN
    boxes={k:[x0+y,y0-x,z,d,w,h] for k,(x,y,z,w,d,h) in STAIR['reservations'].items()}
    if boxes['aboard'][4]!=1.2 or boxes['stair0'][4]!=1.8:
        raise ValueError('Landing route changed')
    boxes['gate']=[44.325,-5,1.516,1.85,1.20,2.33]
    boxes['walk']=[44,(NORTH-5)/2,1.516,1.20,NORTH+6.20,2.33]
    boxes['market']=[44.50,NORTH,1.516,2.20,1.20,2.33]
    for j in range(6):
        a=40 if j==0 else TOP_END+(j-1)*.34
        b=TOP_END+j*.34
        boxes[f'carver{j}']=[(a+b)/2,NORTH,2.516-j/6,b-a-.01,1.20,2.33]
    return boxes


def envelope(pivot,top,landing,*,sway=SWAY,width=BLOCK[0]):
    # Pessimistically use the highest point in the packed frame and the bottom
    # of each horizontal stone. Radius is valid at every yaw and stone bearing.
    x,y,z=pivot
    reach=stock.REACH
    carry=FLOAT+stock.CARRY-stock.PICK
    def radius(bottom):
        return hypot(width,BLOCK[1])/2+(top+z-bottom)*sin(radians(sway))
    pickup,air,deposit=map(radius,(FLOAT,carry,z))
    worst=max(pickup,air,deposit)
    margins=dict(
        wateredPickup=x+reach-pickup-BRINK[0],
        dryDeposit=BRINK[0]-(x-reach+deposit),
        carverFront=x-reach-worst-40,
        waterStair=x-reach-worst-40,
        northLimit=20-y-reach-worst,
        passengerQuay=y-worst-6,
        publicRoute=y-worst-max(b[1]+b[4]/2 for b in landing.values()),
        buyerStation=x-reach-worst-(DOOR['station'][0]+.60),
        carriedFloor=carry-z)
    if min(margins.values())<=0:
        raise ValueError(('Unsafe cargo envelope',margins))
    return dict(margins=margins,block=BLOCK,deflectionDegrees=sway,
                pickup=[x+reach,y,FLOAT],raisedBottom=carry,deposit=[x-reach,y,z],
                reach=reach,radii=[pickup,air,deposit],
                drops=[stock.PICK,stock.CARRY,stock.PICK+z-FLOAT])


def swept_frame(local,boxes):
    # The fixed steps may also be rotated for this conservative bound. Keep
    # complete triangles together so a long brace cannot cross the partition.
    a,b=-local[:,:,1],local[:,:,0]
    r=np.hypot(a,b)
    far=r.max(1)>3.25
    x,y,_=PIVOT
    def distance(box):
        cx,cy,_,w,d,_=box
        return hypot(max(0,abs(x-cx)-w/2),max(0,abs(y-cy)-d/2))
    # Y(theta)=a sin(theta)+b cos(theta), theta in [0,pi]. Lower bound
    # occurs at an endpoint or where the vertex points due south.
    south=y+np.min(np.where(a<0,-r,-abs(b))[far])
    close=r[~far].max()
    gap=min(distance(box) for box in boxes.values())-close
    outer=south-max(box[1]+box[4]/2 for box in boxes.values())
    if min(gap,outer,x-r.max()-40,20-y-r.max(),y-r.max()-6)<=0:
        raise ValueError(('Swept crane',gap,outer))
    return dict(innerRadius=close,innerGap=gap,armGap=outer,reachWithFittings=r.max())


def contact(mesh,box):
    x,y,z,w,d,h=box
    return int(triangles(mesh-[x,y,z+h/2],np.array([w,d,h])/2).sum())


def local_cut(atlas,city,key,level):
    if level is None:
        model=dict(city,layout=[[key,0,0,0,0,'Tsonac',1,1,1]])
        return geometry(atlas,model,'collision').astype(float)
    rows=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    return np.concatenate([rows[offset//32:offset//32+n,:3] for _,offset,n in
                           city['pieces'][key][str(level)]]).reshape(-1,3,3).astype(float)


def rays(mesh,origins):
    scene=EmbreeScene()
    hold=TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    points=np.asarray(origins,'f')
    down=np.tile(np.array([0,0,-1],'f'),(len(points),1))
    hit=scene.run(points,down,output=1)
    if min(hit['geomID'])<0:
        raise ValueError('Unsupported tread or missed hook')
    return points[:,2]-hit['tfar']


def check(atlas,city,info):
    boxes=reservations()
    x,y,z=PIVOT
    poses={s[0]:s[1:4] for s in info['sockets']}
    _,u,h=poses['hook']
    np.testing.assert_allclose([u,h],[-stock.REACH,stock.SEAT+stock.REST-.855])
    sling=poses['sling'][2]+stock.PICK-stock.REST+z-FLOAT-BLOCK[2]
    old=json.loads((TOWN/'plan.json').read_text())['points']['Crane']
    checks={}
    for name,d in [('near',0),('mid',1),('collision',None)]:
        parts={k:local_cut(atlas,city,k,d) for k in city['pieces']}
        crane=parts[KEY]
        world=np.concatenate([parts[k]@frame(angle).T+[a,b,c]
                              for k,a,b,c,angle,*_ in city['layout']])
        contacts={k:n for k,box in boxes.items() if (n:=contact(world,box))}
        # Deliberately displace the boarding lane, route and cargo pickup.
        controls=dict(post=contact(world,[ORIGIN[0]+landing.PILE_Y,-6.48,.57,.76,.42,4.6]),
                      route=contact(world,[x,y,z+.016,1.20,1.20,2.33]),
                      hook=contact(world,[x-u,y,z+h-.08,.20,.10,.16]),
                      handle=contact(crane,[1.162,.341,2.289-.10,.16,.13,.2]))
        for s in (-1,1):
            stand=[s*1.895,s*.341,.496,.916,.916,2.33]
            if contact(crane,stand):
                raise ValueError(('Blocked crank stand',s))
        if contacts or not all(controls.values()):
            raise ValueError((name,contacts,controls))
        origins=[]
        for k,(a,b,c,w,depth,_) in boxes.items():
            if k=='pole':
                continue
            for off in (-.38,0,.38):
                origins.append([a+(off if k=='walk' else 0),b+(0 if k=='walk' else off),c+.25])
        floor=rays(world,origins)
        target=np.array(origins)[:,2]-.266
        deviation=float(np.max(abs(target-floor)))
        if deviation>.065:
            raise ValueError(('Floor mismatch',name,deviation))
        curl=crane.reshape(-1,3)
        curl=curl[(abs(curl[:,1]-u)<.5)&(curl[:,2]<h+.44)]
        bottom=curl[:,2].min()
        eye=np.hypot(curl[:,0],curl[:,1]-u).max()
        hook=dict(bottom=bottom,radius=eye,socketOverBottom=h-bottom)
        if d is not None:
            saddle=float(rays(crane,[[0,u,h+.15]])[0])
            hook['slingSeatMm']=(poses['sling'][2]-saddle)*1000
            if not 24<hook['slingSeatMm']<38:
                raise ValueError(('Sling seat',hook))
        bound=swept_frame(crane,boxes)
        checks[name]=dict(triangles=len(crane),bounds=[crane.min((0,1)).tolist(),crane.max((0,1)).tolist()],
                          routeHits=contacts,controls=controls,hook=hook,frame=bound,
                          treadRays=len(floor),maxDatumError=deviation)
    if np.ptp([v['hook']['bottom'] for v in checks.values()])>.01:
        raise ValueError('Hook mismatch')
    top=max(v['bounds'][1][2] for v in checks.values())
    sweep=envelope(PIVOT,top,boxes)
    sweep['standClearance']=stock.REACH-sweep['radii'][1]-max(v['frame']['innerRadius'] for v in checks.values())
    if sweep['standClearance']<.045:
        raise ValueError('Loaded turn too close to steps')
    return dict(placement=dict(pivot=PIVOT,landing=ORIGIN,coping=BRINK,survey=old,
                               surveyHookProjection=old[0]+stock.REACH-BRINK[0]),
                cargo=sweep,slingVertical=sling,route=boxes,cuts=checks)
