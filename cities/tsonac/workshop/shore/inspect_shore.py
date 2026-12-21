"""Bake the ground-fit shore assembly. Use the actual packed stock on two beds."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import json
from math import pi
import argparse
import os
import numpy as np
from shapely.geometry import box,LineString,Point
from shapely.ops import unary_union
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path[:0]=[str(HERE.parent/p) for p in ('landing','ground-fit','crane','stone')]
import fit
import trial
import sweep
import landing
import shore_seat
import headroom
from trial import roomkit, thorn_lens, Fabric, EmbreeScene, TriangleMesh
from fabric import frame

DECK='ArnesianShore'
STEPS='ArnesianLanding'
CONTEXTS={'trial':fit.TRIAL,'turn24':(14,-35,24)}
LIMIT=1.20
EDGE=50
HOOK_TOP=7.344
STOCK=fit.read(HERE.parent/'landing/report.json')['fits']['shelf+0.000']
BRINK=np.array(sweep.ORIGIN[:2])
PIVOT=np.array(sweep.PIVOT[:2])


def layout(site):
    bounds=fit.bed_range(box(45.25,-6.8,50,-3.2),site)
    base=shore_seat.seat_depth(bounds[0])
    def sole(x,y):
        return shore_seat.seat_depth(fit.bed_range(box(x-.27,y-.27,x+.27,y+.27),site)[0])
    def apron(f):
        shore_seat.apron(f,sole)
        shore_seat.carver(f,sweep.NORTH,sweep.TOP_END)
    def fitted(f):
        landing.landing(f,bed=base)
        shore_seat.close_beds(f)
    lib={STEPS:fitted,DECK:apron,sweep.KEY:sweep.stock.crane}
    positions=[[STEPS,*sweep.ORIGIN,-pi/2,'Tsonac',1,1,1],
               [DECK,0,0,0,0,'Tsonac',1,1,1],
               [sweep.KEY,*sweep.PIVOT,pi/2,'Tsonac',1,1,1]]
    return lib,positions,base


def placement(arr,xy,site):
    return np.dstack((fit.world(arr[:,:,:2]+xy,site),arr[:,:,2]))


def stream(atlas,city,cut):
    result={}
    for key,x,y,z,a,*_ in city['layout']:
        result[key]=sweep.local_cut(atlas,city,key,cut)@frame(a).T+[x,y,z]
    return result


def crane_clearance():
    load=sweep.envelope(sweep.PIVOT,HOOK_TOP,sweep.reservations())
    # Enclose the entire northern half-turn including both hanging ends.
    # Inflate by the maximum radius even at the higher transit position.
    theta=np.linspace(0,pi,257)
    arc=LineString(PIVOT+load['reach']*np.column_stack([np.cos(theta),np.sin(theta)]))
    error=load['reach']*(1-np.cos(pi/512))
    radius=max(load['radii'])
    obstacle=arc.buffer((radius+error)/np.cos(pi/512),quad_segs=128)
    original=LineString([(44,-5),(44,19),(50,19)])
    revised=LineString([(44,-5),(44,5.7),(40.85,5.7),(40.85,19.32),(53,19.32)])
    occupied=revised.buffer(LIMIT/2,cap_style='flat')
    collision=original.buffer(.90).intersection(obstacle).area
    clearance=occupied.distance(obstacle)
    base=occupied.distance(Point(PIVOT))-3.228
    if not collision or min(clearance,base)<=0 or not unary_union(
            [box(*pad) for pad in shore_seat.PADS]).covers(occupied):
        raise ValueError(('Cargo overlap',collision,clearance,base))
    return dict(originalOverlap_m2=collision,loadClear_m=clearance,
                standClear_m=base,loadRadius=radius,route=list(revised.coords),
                old=list(original.coords),reach=load['reach'],pivot=sweep.PIVOT)


def paths():
    nose=landing.EDGE
    t=landing.GOING
    # Centre of every stone tread and board, followed by open walking legs.
    steps=[landing.REACH+.39,landing.REACH+.08]+[nose-.17+(j+.5)*.187 for j in (3,2,1,0)]
    steps+=[2.8,2.12]+[(i+.5)*t for i in range(4,-1,-1)]+[-.3,-1.19,-1.6]
    board=[(sweep.ORIGIN[0]+y,-5) for y in steps]+[(44,-5)]
    stair=[(44,-5),(44,5.7),(40.85,5.7)]
    stair+=[(40.85,sweep.NORTH+s*(.91+(i+.5)*.34)) for s in (-1,1)
            for i in (list(range(4,-1,-1))+[-1] if s==-1 else [-1]+list(range(5)))]
    stair+=[(40.85,13.2),(40.85,19.32),(53,19.32)]
    front=[(44,5.7),(44,sweep.NORTH)]+[(sweep.TOP_END+(i+.5)*.34,sweep.NORTH)
             for i in range(4,-1,-1)]+[(41.35,sweep.NORTH),(40.85,sweep.NORTH)]
    return dict(board=board,transfer=stair,carver=front)


def dense(path):
    result=[np.asarray(path[0])]
    for a,b in zip(path,path[1:]):
        n=int(np.ceil(np.linalg.norm(np.subtract(b,a))/.2))
        result.extend(np.linspace(a,b,n+1)[1:])
    return np.array(result)


def heights(mesh,points):
    p=np.column_stack([points,np.full(len(points),3.65)])
    return sweep.rays(mesh,p)


def walk(mesh,site):
    # The swept-disc test uses actual world-space triangles and both directions.
    result={}
    placed=placement(mesh,[0,0],site)
    upper=placed[:,:,:2].max(1)
    lower=placed[:,:,:2].min(1)
    for name,stations in paths().items():
        xy=fit.world(dense(stations),site)
        h=heights(placed,xy)
        delta=float(np.max(abs(np.diff(h))))
        if delta>.20 or h.min()<.11:
            raise ValueError(('Step or gap',name,delta,h.min(),np.argmax(abs(np.diff(h))),h.round(3)))
        q=np.column_stack([xy,h])
        for a,b in zip(q,q[1:]):
            use=((upper>np.minimum(a[:2],b[:2])-.46).all(1)&
                 (lower<np.maximum(a[:2],b[:2])+.46).all(1))
            for p,t in ((a,b),(b,a)):
                hit=headroom.test(placed[use],p,t,top=2.33)
                if hit:
                    raise ValueError(('Swept body',name,p,t,hit))
        result[name]=dict(stations=len(xy),maxStep=delta,
                          fromZ=float(h[0]),toZ=float(h[-1]),sweeps=2*(len(q)-1))
    return result


def bearing(mesh,city,site,base):
    sockets=city['pieces'][DECK]['sockets']
    soles=np.array([s[1:4] for s in sockets if s[0]=='sole'])
    # Upward rays record the actual underside after relief and LOD processing.
    points=np.vstack([soles,[[sweep.ORIGIN[0]+landing.PILE_Y,-5+s*1.48,base] for s in (-1,1)],
                      [[x,y,base] for x in (45.5,46.85,48.5,49.7) for y in (-6,-5,-4)]])
    placed=placement(mesh,[0,0],site)
    xy=fit.world(points[:,:2],site)
    bottom=sweep.rays(placed*[1,1,-1],np.c_[xy,-points[:,2]+1])*-1
    terrain=fit.survey(xy)
    embed=terrain-bottom
    if embed.min()<.54 or abs(bottom-points[:,2]).max()>.012:
        raise ValueError(('Pier toe',np.c_[points,embed,bottom][embed<.54],abs(bottom-points[:,2]).max()))
    return dict(piers=len(soles),undersideRays=len(points),minEmbed=float(embed.min()),
                maxEmbed=float(embed.max()),maxBottomError=float(abs(bottom-points[:,2]).max()))


def departure(steps,site):
    # Capture outboard log tips and lowest lashing. Ignore the removable
    # shoe and painters by measuring the part beyond the rubbing staves.
    out=steps[steps[:,:,0].max(1)>EDGE+.10]
    hull=out.reshape(-1,3)
    south,north=hull[:,1].min(),hull[:,1].max()
    # A 30 m straight departure includes the full swept beam. A fixed
    # 4 m strip can clip log ends, so round outwards to 100 mm.
    half=np.ceil(max(-5-south,north+5)*10)/10
    end=hull[:,0].max()+30
    footprint=box(EDGE,-5-half,end,-5+half)
    bottom=fit.bed_range(footprint,site)
    draught=-hull[:,2].min()
    clear=fit.LOW-draught-bottom[1]
    if clear<fit.CLEAR or half>2.1 or not .10<draught<.16:
        raise ValueError(('Departure',half,clear,draught))
    return dict(logLimits=[south,north],swept=footprint.bounds,bed=bottom,
                draught=draught,lowClear=clear,outsideOriginal=max(0.,-7-south,north+3))


def render(atlas,mats):
    views={'deck':([59.,-18.,18.],[45.,3.,1.63],33.),
           'toe':([55.,-10.,-2.6],[46.,-4.,-.04],33.)}
    renders={}
    for k,v,level,grey in [('near','deck',0,False),('grey','deck',0,True),
                           ('mid','deck',1,False),('bed','toe',0,True)]:
        pic,log=thorn_lens.render(atlas,views[v],820,level,grey,mats,4,10,
            sea=0 if v=='deck' else None,soiled=not grey,sun_direction=(.72,.39,.62))
        target=HERE/(k+'.jpg')
        if log['missing'] or log['reverse']>.01*log['covered']:
            raise ValueError(log)
        pic.save(target,quality=90,subsampling=0,optimize=True)
        renders[k]=dict(log,sha256=thorn_lens.digest(target))
    return renders


def check(site,mats,folder):
    lib,positions,base=layout(site)
    city,counts=roomkit.bake(folder,lib,positions,roomkit.read(mats/'index.json'),interior=False)
    atlas=folder/'atlas'
    info=dict(frame=site,triangles=counts,base=base,cuts={})
    for name,level in [('near',0),('mid',1),('collision',None)]:
        print(name,counts,flush=True)
        parts=stream(atlas,city,level)
        mesh=np.vstack(list(parts.values()))
        info['cuts'][name]=dict(bearing=bearing(mesh,city,site,base),
                                 walks=walk(mesh,site),departure=departure(parts[STEPS],site))
    if site==fit.TRIAL:
        info['renders']=render(atlas,mats)
    return info


def run(mats):
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1',KEEP_BURIED='0')
    results=dict(crane=crane_clearance())
    for label,site in CONTEXTS.items():
        with TemporaryDirectory() as tmp:
            results[label]=check(site,mats,Path(tmp))
    (HERE/'report.json').write_text(json.dumps(results,indent=1,default=float)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    run(parser.parse_args().materials.resolve())
