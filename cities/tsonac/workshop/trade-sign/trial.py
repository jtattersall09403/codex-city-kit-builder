"""Test the wall irons with dimension gauges. Only the two kit fittings export."""
import argparse
from functools import partial
from importlib.util import spec_from_file_location, module_from_spec
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from PIL import Image
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
# The previous test already contains the SSE reopening, corner and UV checks.
spec=spec_from_file_location('rib_trial',HERE.parent/'undercroft/trial.py')
stock=module_from_spec(spec)
spec.loader.exec_module(stock)
sys.path.insert(0,str(HERE))
import roomkit, pack
import thorn_lens as lens
import trade_sign
import gauge
from gauge import C, TOP, SIGN, LAMP, LAMP_HEIGHT
from clearance import triangles
from roomcheck import geometry
from soil_render import Coats

LIB={'ReedSocket':partial(trade_sign.receiver,carrier=C),'ReedLamp':trade_sign.oil_lamp,
     'DiscGauge':gauge.disc,'ArmGauge':gauge.carrier,'WallGauge':gauge.backing}
LAYOUT=[[key,x,0,z,0,'Tsonac',1,1,1] for key,x,z in (
    ('ReedSocket',SIGN,TOP),('ReedLamp',LAMP,LAMP_HEIGHT),('DiscGauge',SIGN,TOP),
    ('ArmGauge',SIGN,TOP),('WallGauge',0,0))]
MAIN=([2.15,-2.66,2.03],[-.221,-.60,2.545],55.)
BACK=([-2.53,-2.62,1.68],[-.04,-.607,2.59],43.)
DETAIL=([.219,-1.02,2.58],[-.59,-.208,2.899],52.)


def night(atlas,root):
    """Diagnostic wick, diffuse light with an unshadowed source core. No bloom."""
    eye,aim,focal=MAIN
    eye,aim=np.array(eye,'f'),np.array(aim,'f')
    model=json.loads((atlas/'city.json').read_text())
    coats=Coats(model)
    scene,objects,tags,report=lens.scene_at(atlas,0,eye,aim,focal,10,coats=coats)
    rays=lens.camera(eye,aim,focal,880,660)
    hits=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    keep=hits['geomID']>=0
    rgb=np.empty((int(keep.sum()),3),'f')
    groups,uv,density,face,N,T,B,reverse=lens.pixels(tags,hits,keep,rays,coats=coats,multipliers=rgb)
    time=hits['tfar'][keep]
    point=wick(model)[0].astype('f')
    report.update(view=MAIN,width=880,height=660,level=0,grey=False,covered=int(keep.sum()),
                  reverse=reverse,materials={},missing=[],wick=point.tolist(),coreRadius=.234,
                  renderer=lens.digest(Path(__file__)))
    pigment=lens.surface(root,groups,uv,time*density*36/(880*focal),N,T,B,report,pigment=False)*rgb
    xyz=eye+rays[keep]*time[:,None]+face*.00031
    to=point-xyz
    distance=np.linalg.norm(to,axis=1)
    direction=to/distance[:,None]
    hit=scene.run(np.ascontiguousarray(xyz),np.ascontiguousarray(direction),output=1)
    lit=(hit['geomID']<0)|(hit['tfar']>=distance-.234)
    power=np.maximum(0,(N*direction).sum(1))*lit/(.105+distance**2)
    field=pigment*([.061,.095,.167]+power[:,None]*[2.03,1.05,.349])
    glazing=np.array([tag[4]=='ReedLamp' and tag[0]=='amber' for tag in tags])[hits['geomID'][keep]]
    field[glazing]+=([1.35,.53,.101]*np.sqrt(pigment[glazing]))
    report['panePixels']=int(glazing.sum())
    if not glazing.any():
        raise ValueError('Wick occluded')
    pixels=np.zeros((len(keep),3),'f')
    pixels[:]=[.013,.027,.067]
    pixels[keep]=field
    return Image.fromarray((np.clip(pixels.reshape(660,880,3),0,1)**(1/2.2)*255+.5).astype('u1')),report


def wick(city):
    site=SimpleNamespace(rows=city['layout'],lib=city['pieces'])
    points=[np.array(row[1:4])+xyz for i,row,xyz in pack.lamp_sockets(site,pack.DEFAULT['lights'])]
    if len(points)!=1:
        raise ValueError(points)
    return points


def draw(atlas,mats,out):
    log={}
    for name,pose,cut,grey in [('near',MAIN,0,False),('mid',MAIN,1,False),
                               ('grey',MAIN,0,True),('night',MAIN,0,False),
                               ('reverse',BACK,0,False),('fixing',DETAIL,0,False)]:
        if name=='night':
            pic,report=night(atlas,mats)
        else:
            pic,report=lens.render(atlas,pose,880,cut,grey,mats,6,10,soiled=not grey,
                       sun_direction=(-.72 if name=='reverse' else .76,-.69,.56))
        path=out/(name+'.jpg')
        pic.save(path,quality=91 if name in ("near","mid","grey") else 82,optimize=True,subsampling=0)
        log[name]=dict(report,image=lens.digest(path))
        if report['missing'] or report['reverse']>.001*report['covered']:
            raise ValueError(report)
        print(name,report['reverse'],report['covered'],flush=True)
    return log


def bound(mesh):
    xyz=mesh.reshape(-1,3)
    return np.array([xyz.min(0),xyz.max(0)])


def occupancy(mesh):
    # 1.8 m clear route beside the stall, then shift the prism into the lamp.
    radii=np.array([1.5,.9,1.167])
    crossings=[int(triangles(mesh-[0,y,1.168],radii).sum()) for y in (-2.30,-1.17)]
    if crossings[0] or not crossings[1]:
        raise ValueError(('verge',crossings))
    return crossings


def sight(mesh):
    scene=EmbreeScene()
    objects=[TriangleMesh(scene,np.ascontiguousarray(data,'f')) for data in mesh.values()]
    # Cast to central targets on the painted drop, dark rim and base.
    targets=np.array([SIGN,C.centre[1],C.centre[2]+TOP])+np.array(
        [[0,0,.09],[0,.114,-.059],[0,-.114,-.059],[0,0,-.133]])
    visible=[]
    for offset in (-20,-4,4,20):
        eye=np.array([SIGN+offset,-2,1.65])
        pts=targets+[np.sign(offset)*(C.thickness+.004),0,0]
        dirs=lens.unit(pts-eye)
        hits=scene.run(np.tile(eye,(len(pts),1)).astype('f'),dirs.astype('f'),output=1)
        seen=int((hits['geomID']==list(mesh).index('DiscGauge')).sum())
        if seen!=len(pts):
            raise ValueError(('occluded',offset,hits['geomID']))
        visible.append(seen)
    return visible


def measure(atlas,city,cut):
    rows=np.fromfile(atlas/f'city{cut}.bin','<f4').reshape(-1,8)
    meshes={}
    materials={}
    for key,x,y,z,*rest in city['layout']:
        mats={mat:rows[i//32:i//32+n,:3].astype(float)+[x,y,z]
              for mat,i,n in city['pieces'][key][str(cut)]}
        materials[key]=mats
        meshes[key]=np.concatenate(list(mats.values())).reshape(-1,3,3)
    socket=meshes['ReedSocket']
    wall=meshes['WallGauge']
    arm=materials['ArmGauge']
    # Beam end points from the actual packed endgrain triangles.
    end=arm['endgrain']
    pts=np.unique(end[end[:,1]>end[:,1].max()-.005],axis=0)
    embed=1-stock.cast(socket,pts-[0,1,0],(0,1,0))
    if len(pts)<4 or min(embed)<.03:
        raise ValueError(('seat',len(pts),embed))
    pins=[]
    for key,x,z in [('ReedSocket',SIGN,TOP),('ReedLamp',LAMP,LAMP_HEIGHT)]:
        coords=[[x+a,b,z+c] for tag,a,b,c,_ in city['pieces'][key]['sockets'] if tag=='peg']
        front=stock.cast(wall,np.asarray(coords)-[0,1,0],(0,1,0))-1
        tip=1-stock.cast(meshes[key],np.asarray(coords)+[0,1,0],(0,-1,0))
        pins.extend(tip-front)
    if len(pins)!=7 or min(pins)<.10:
        raise ValueError(('pins',pins))
    # Confirm that both tie ends enter the beam and enter the solid rim.
    grips=[]
    disc=meshes['DiscGauge']
    for hand in (-1,1):
        y=C.centre[1]+.22*hand
        line=arm['cord']
        cord=line[np.abs(line[:,1]-y)<.035]
        root=np.array([[SIGN,y,TOP]])
        underside=TOP-.50+stock.cast(meshes_for_beam(arm),root-[0,0,.50],(0,0,1))[0]
        chord=TOP-stock.cast(disc,root+[[.009,0,0]],(0,0,-1))[0]
        grips.append([max(cord[:,2])-underside,chord-min(cord[:,2])])
    if np.min(grips)<.004:
        raise ValueError(('tie',grips))
    # Rigid transverse sweep at the upper tie line. Native sign is static.
    p=np.array([SIGN,0,TOP-C.height])
    lows=[]
    for angle in range(-15,16):
        a=np.deg2rad(angle)
        c,s=np.cos(a),np.sin(a)
        swept=(disc-p)@np.array([[c,0,-s],[0,1,0],[s,0,c]])+p
        low,high=bound(swept)
        lows.append(low[2])
        if (high[0]>=bound(meshes['ReedLamp'])[0,0] or high[1]>=min(arm['ivory'][:,1])
                or high[2]>=min(arm['cedar'][:,2]) or low[1]<=-1.4):
            raise ValueError(('swing',angle,low,high))
    if min(lows)<=135/70 or min(lows)-.16>=135/70:
        raise ValueError(('headroom',min(lows)))
    return dict(beamEndRays=len(pts),minBeamEmbedMM=round(float(min(embed)*1000),2),
                pinSeatMM=(1000*np.asarray(pins,float)).round(2).tolist(),
                tieGripMM=(1000*np.asarray(grips,float)).round(2).tolist(),
                minSweepMetres=round(float(min(lows)),4),worstDegree=int(np.argmin(lows))-15,
                lowerControlMetres=round(float(min(lows)-.16),4),
                route=occupancy(np.concatenate(list(meshes.values()))),
                visibleDiscRays=sight(meshes),
                bounds={k:bound(v).round(5).tolist() for k,v in meshes.items()})


def meshes_for_beam(arm):
    return np.concatenate([arm['cedar'],arm['endgrain']]).reshape(-1,3,3)


def repeated(folder,city,log,level):
    import packcheck
    pitch=3.2
    shifts=np.arange(6)[:,None]*np.array([[pitch,0,0]])
    points=wick(city)[0]+shifts
    boxes=[]
    totals=dict(references=12,shapes=0,triangles=0,boxes=0,collisionTriangles=0)
    for name,x,y,z,*rest in city['layout'][:2]:
        row=log['pieces'][name][level]
        groups,boxes_nif,_=packcheck.decode(folder/(row['stem']+'.nif'))
        for shape in groups.values():
            bb=bound(shape['xyz']/70)+[x,y,z]
            boxes.extend(bb+step for step in shifts)
        expected=log['pieces'][name]['boxes'] if level=='near' else 0
        if len(boxes_nif)!=expected*12:
            raise ValueError('Unexpected reopened collision count')
        totals['boxes']+=6*expected
        totals['collisionTriangles']+=6*len(boxes_nif)
        totals['shapes']+=6*len(groups)
        totals['triangles']+=6*row['triangles']
    settings=pack.DEFAULT['lights']
    checks={}
    for key in ('radius','floor'):
        radius=settings[key]
        counts=[len(pack.reach(points,lo,hi,radius/70)) for lo,hi in boxes]
        checks[key]=dict(units=radius,peak=max(counts),overLimit=sum(n>settings['limit'] for n in counts))
    if not checks['radius']['overLimit'] or checks['floor']['overLimit']:
        raise ValueError(('light stress',checks))
    return dict(pitch=pitch,limit=settings['limit'],totals=totals,reach=checks)


def build(folder,mats,out):
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1')
    meta=roomkit.read(mats/'index.json')
    city,counts=roomkit.bake(folder,LIB,LAYOUT,meta)
    atlas=folder/'atlas'
    log=dict(layout=LAYOUT,triangles=counts,gauge=vars(C),pieces={},
             generator=lens.digest(Path(trade_sign.__file__)),fixture=lens.digest(Path(gauge.__file__)))
    log['routeCollision']=occupancy(geometry(atlas,city,'collision'))
    log['checks']={key:measure(atlas,city,cut) for cut,key in enumerate(('near','mid'))}
    for key in ('ReedSocket','ReedLamp'):
        info=city['pieces'][key]
        item=log['pieces'][key]=dict(boxes=len(info['hulls']),sockets=info['sockets'])
        if os.getenv('NIF_WRITER'):
            for cut,level in enumerate(('near','mid')):
                item[level]=stock.transfer(folder,info,key,cut,mats.resolve())
    if os.getenv('NIF_WRITER'):
        log['sixPairs']={key:repeated(folder,city,log,key) for key in ('near','mid')}
    log['renders']=draw(atlas,mats,out)
    (out/'report.json').write_text(json.dumps(log,indent=1)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=args.out) as tmp:
        build(Path(tmp).resolve(),args.materials,args.out)
