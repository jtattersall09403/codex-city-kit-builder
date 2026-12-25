"""Detached replay-registered eastern stilt row; no game LAND change.
Origin world(-13,-91), finished deck global elevation 2.4.
All geometry transforms explicit; this fixture has no quest, shell approval or full bridge.
"""
from pathlib import Path
from functools import partial
from math import cos,sin,pi
from tempfile import TemporaryDirectory
from random import Random
import argparse,hashlib,json,os,sys
import numpy as np
from shapely.geometry import box,shape,LineString
from shapely.ops import unary_union

REPO=Path(os.environ.get('THORN_REPO','.')).resolve()
CITY=REPO/'cities/thorn';sys.path.insert(0,str(CITY))
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','review','viewer','tests','targets/skyrim-se'):
    sys.path.append(str(REPO/folder))
os.environ.setdefault('KIT_PROFILE','game')
assert os.environ['KIT_PROFILE']=='game'
from terrain.revision.relief import Relief
from fabric import Fabric,frame
from reed_stilt import build,stations,RADIUS,EMBED
from stilt_links import landing,gate,support_stations
from test_reed_stilt import stream,cast,FACES,CUBE
import headroom,roomkit,thorn_lens,house,thatching

MATS=Path(os.environ['REED_MATS'])
META=roomkit.read(MATS/'index.json')
SITE=Relief();ORIGIN=np.array([-13.,-91.]);DECK=2.4;WATER=-2.4
PLAN=roomkit.read(CITY/'blocks/district.json')
W=8.5;RUN=6.5;GROSS=2.6
# The earliest study uses both spans near the gate; the northern pair
# is a held-back orientation/context. Retain all four physical modules.
NAMES=('Canal17','Canal18','Canal23','Canal16')
VIEWS={
 'shore':[[-4.,-3.6,1.64],[2.2,3.6,.75],47.],
 'entry':[[-7.9,-3.05,1.65],[1.05,-1.5,.35],43.],
 'joint':[[1.36,-1.1,1.52],[2.03,8,1.02],39.],
 'door':[[.94,1.3,1.33],[2.8,2.425,1.16],45.],
 'reverse':[[.94,13.55,1.53],[1.66,5.,.86],41.],
 'southbank':[[-4.0,1.1,-.7],[1.0,2.6,.68],42.],
 'bank':[[12,-4,-1.03],[3.5,4.6,1.22],42.],
 'northern':[[1.2,29.,1.52],[1.8,15.5,.86],36.],
 'aerial':[[-16,-15,16],[3.,10.,.1],44.],
}
def native_bounds(x,y,r):
    X,Y=ORIGIN+[x,y]
    i0=np.searchsorted(SITE.east,X-r,side='right')-1
    i1=np.searchsorted(SITE.east,X+r,side='left')
    j0=np.searchsorted(-SITE.north,-Y-r,side='right')-1
    j1=np.searchsorted(-SITE.north,-Y+r,side='left')
    z=SITE.z[j0:j1+1,i0:i1+1]/70-DECK
    return z
def pile_survey(points,x,y,a):
    result=[]
    c,s=cos(a),sin(a)
    for u,v in points:
        X,Y=x+c*u-s*v,y+s*u+c*v
        z=native_bounds(X,Y,RADIUS)
        result.append({'local':[u,v],'scene':[X,Y],'world':(ORIGIN+[X,Y]).tolist(),
                       'low':float(z.min()),'high':float(z.max()),'corners':z.tolist(),
                       'bottom':float(z.min()-EMBED)})
    return result

def mud(f):
    X,Y=ORIGIN
    ix=np.where((SITE.east>=X-22)&(SITE.east<=X+24))[0]
    jy=np.where((SITE.north>=Y-20)&(SITE.north<=Y+47))[0]
    for j in jy[:-1]:
        for i in ix[:-1]:
            p=[(SITE.east[a]-X,SITE.north[b]-Y,SITE.z[b,a]/70-DECK)
              for a,b in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)]]
            for q in ((0,1,2),(0,2,3)):f.face('earth',[p[k] for k in q])

def party(f):
    """Actual adjoining wall return; interior fixture context only."""
    f.box('wicker',0,0,1.68,5.4,.28,3.36,hit=True)
    for h in (.13,.35,3.26): f.box('drift',0,0,h,5.4,.31,.20,.012)
    for x in np.linspace(-2.63,2.63,5):f.box('drift',x,0,1.7,.19,.25,3.4,.01,True)
    for s in (-1,1):f.beam('drift',(0,0,.25),(s*2.61,0,2.95),.152,.144,.01,True)

def eave_context(f):
    # A shallow enclosed reed eave geometry for path inspection, not a
    # finished roof shell. Reuse actual reed dressing operator with the
    # envelope's approved shallow 1.0 m rise over 5.4 m depth.
    width=6.5;run=2.91;h=.76
    for sign in (-1,1):
        # Local x cross span, y longitudinal; eaves bear on existing wall
        # plates 2.7 m from centre.
        def point(u,v,lift):return sign*v,u,3.40+h*(1-v/run)+lift
        p=[point(-width/2,0,0),point(width/2,0,0),point(width/2,run,0),point(-width/2,run,0)]
        if sign==1:p=p[::-1]
        f.loft('rush',[[(*v[:2],v[2]+z) for v in p] for z in (-.15,0)],wrap=False)
        for y in (-2.65,-1.33,0,1.33,2.65):
            f.beam('drift',(0,y,4.01),(sign*2.89,y,3.30),.13,.16,.01,True)
        f.beam('drift',(sign*2.70,-width/2,3.37),(sign*2.70,width/2,3.37),.16,.20,.01,True)
        f.beam('drift',(sign*2.91,-width/2,3.29),(sign*2.91,width/2,3.29),.14,.16,.01)
        thatching._straight(f,point,width,0,run,5,Random('StiltEave'+str(sign)),outshut=True,returned=True)
    f.beam('drift',(0,-width/2,4.14),(0,width/2,4.14),.15,.17,.012,True)

def fixture():
    lib={'Bed':mud,'ReedDoor':partial(house._bay,family='reed',door=True),
         'ReedWall':partial(house._bay,family='reed',door=False),
         'ReedParty':party,'ReedEaveProof':eave_context}
    rows=[['Bed',0,0,0,0,'Land fixture',1,1,1]]
    studies={}
    def add(k,x,y,a=0.,section='Reed bank row',sc=(1,1,1)):
        rows.append([k,x,y,0,a,section,*sc])
    rectangles=[]
    for i,n in enumerate(NAMES):
        p=shape(PLAN['waterfront']['dwellings'][n]['footprint'])
        lo,bot,hi,top=p.bounds
        assert (lo,hi)==(-10.4,-5.) and abs(top-bot-RUN)<1.e-7
        assert PLAN['waterfront']['dwellings'][n]['z']==DECK
        y=(bot+top)/2-ORIGIN[1];x=W/2
        key='ReedStilt'+n
        measured=pile_survey(stations(W,RUN,GROSS),x,y,0)
        lib[key]=partial(build,width=W,length=RUN,walk=GROSS,beds=[v['low'] for v in measured],water=WATER)
        add(key,x,y)
        studies[key]=dict(x=x,y=y,a=0,stations=measured)
        rectangles.append(box(0,y-RUN/2,W,y+RUN/2))
        # Two continuous 3.25 m framed bays with a real open door bore in the
        # west front. Identical east windows. Scale in wall's axial X only.
        for j,yy in enumerate((y-RUN*.25,y+RUN*.25)):
            add('ReedDoor' if j==0 else 'ReedWall',2.6,yy,-pi/2,n,(RUN/6.4,1.,1.))
            add('ReedWall',8.0,yy,pi/2,n,(RUN/6.4,1.,1.))
        # One shared party wall at each boundary, preserving house ownership.
        add('ReedParty',5.3,y-RUN/2,0,n)
        if i==len(NAMES)-1:add('ReedParty',5.3,y+RUN/2,0,n)
        add('ReedEaveProof',5.3,y,0,n)
    def link(key,x,y,w,l,a,guards,n):
        measured=pile_survey(support_stations(w,l,n),x,y,a)
        lib[key]=partial(landing,width=w,length=l,beds=[v['low'] for v in measured],water=WATER,guards=guards,rows=n)
        add(key,x,y,a)
        studies[key]=dict(x=x,y=y,a=a,stations=measured)
    link('ReedStiltSouthLink',W/2,.4,W,.8,0,('west',),4)
    link('ReedStiltNorthLink',W/2,28.4,W,3.2,0,('west','east','north'),4)
    link('ReedStiltBridgeHead',W/2,-3.,6.,W,-pi/2,('east',),3)
    rectangles.extend((box(0,0,W,.8),box(0,26.8,W,30)))
    assert unary_union(rectangles).symmetric_difference(box(0,0,W,30)).area<1.e-7
    # Full named gate platform ending exactly at west bridge boundary.
    low=native_bounds(-3,-3,3.);low=float(low.min())
    lib['ReedShoreGate']=partial(gate,width=6.,length=6.,lowest=low)
    add('ReedShoreGate',-3.,-3.,0,'Reed bank row')
    studies['ReedShoreGate']=dict(x=-3.,y=-3.,a=0,lowest=low,bottom=low-.36)
    # A 15m² continuous shore-yard apron sits wholly inside the measured
    # WeighYard reservation, giving the gate route a real raised approach.
    assert PLAN['spaces']['WaterGate']['z']==PLAN['spaces']['WeighYard']['z']==DECK
    assert shape(PLAN['spaces']['WeighYard']['footprint']).covers(box(-21.5,-97,-19,-91))
    low=float(native_bounds(-7.25,-3,3.).min())
    lib['ReedShoreApron']=partial(gate,width=2.5,length=6.,lowest=low,guards=False)
    add('ReedShoreApron',-7.25,-3.,0,'Reed bank row')
    studies['ReedShoreApron']=dict(x=-7.25,y=-3.,a=0,lowest=low,bottom=low-.36)
    return lib,rows,studies

def geometries(lib,rows,lod):
    cache={};combined=[[],[]];ind={}
    for k,x,y,z,a,g,u,t,w in rows:
        if k=='Bed':continue
        if k not in cache:cache[k]=stream(lib[k],lod,k)
        M=np.diag([u,t,w])@frame(a).T;local=[]
        for i,v in enumerate(cache[k]):
            v=v@M+[x,y,z]
            combined[i].append(v);local.append(v)
        if k.startswith(('ReedStilt','ReedShoreGate','ReedShoreApron')):ind[k]=local
    return [np.concatenate(v) for v in combined],ind

def path_report(m,segments):
    rec=[]
    for a,b in segments:
        p,q=np.array(a,float),np.array(b,float)
        hit=headroom.test(m,p,q)
        low=headroom.test(m,p,q,bottom=.065,top=headroom.HEIGHT+.2)
        # Measure the actual floor along the path separately. The standing
        # test assumes nominal plan grade, while this samples surface steps.
        n=max(1,int(np.ceil(np.linalg.norm(q-p)/.015)))
        probes=np.linspace(p,q,n+1);probes[:,2]+=.32
        h=cast(m,probes,[0,0,-1])
        rec.append({'a':a,'b':b,'collision':hit,'lowBodyAndHeadMarginCollision':low,
                    'floorSamples':len(h),'maxSampleStep_m':float(abs(np.diff(h)).max()),
                    'floorRange_m':[float(h.min()),float(h.max())]})
    return rec

def measure(lib,rows,survey):
    routes={
      'outerTrack':[[[-8.0,-2.43,0],[.945,-2.43,0]],[[.945,-2.43,0],[.945,29.,0]]],
      'innerTrack':[[[-8.0,-3.62,0],[1.875,-3.62,0]],[[1.875,-3.62,0],[1.875,29.,0]]],
    }
    for i,n in enumerate(NAMES):
        v=.8+1.625+i*RUN
        routes[n+'Entry']=[[[1.875,v,.04],[4.05,v,.04]]]
    polys=[LineString([seg[0][:2] for seg in routes[n]]+[routes[n][-1][1][:2]]) for n in ('outerTrack','innerTrack')]
    separation=polys[0].distance(polys[1])
    assert separation>=2*headroom.RADIUS
    output={}
    for lod in (0,1):
        streams,ind=geometries(lib,rows,lod)
        out=output[str(lod)]={}
        for m,name in zip(streams,('render','collision')):
            result=out[name]={}
            result['tracks']={n:path_report(m,v) for n,v in routes.items()}
            blocked={n:[p for p in r if p['collision'] or p['lowBodyAndHeadMarginCollision']] for n,r in result['tracks'].items() if any(p['collision'] or p['lowBodyAndHeadMarginCollision'] for p in r)}
            assert not blocked,(lod,name,blocked)
            assert max(p['maxSampleStep_m'] for r in result['tracks'].values() for p in r)<=.05
            result['laneCentreSeparation_m']=separation
            result['laneBodyDiameter_m']=2*headroom.RADIUS
            # Measure actual tread sampled separately from headroom. Includes
            # both tracks and gate/deck/bridge junctions; no LAND context
            # hidden under possible deck holes.
            probes=[]
            for x in (.945,1.875):
                probes.extend((x,y,.32) for y in np.linspace(-2.8,28.9,1281))
            for y in (-3.62,-2.43):
                probes.extend((x,y,.32) for x in np.linspace(-8.,1.875,401))
            # Exact seams, native resolution cross strip and at gate joint.
            stations_y=[0,.8,7.3,13.8,20.3,26.8]
            probes.extend((x,y+d,.32) for y in stations_y for x in np.linspace(.93,1.94,51) for d in np.linspace(-.012,.012,25))
            probes.extend((edge+x,-3.62+y,.32) for edge in (-6.,0.) for x in np.linspace(-.012,.012,25) for y in np.linspace(-.48,.48,31))
            for i,n in enumerate(NAMES):
                v=.8+1.625+i*RUN
                probes.extend((x,y,.32) for x in np.linspace(1.875,4.03,61) for y in np.linspace(v-.59,v+.59,25))
            h=cast(m,np.array(probes),[0,0,-1])
            result['tread']={'rays':len(h),'misses':int((~np.isfinite(h)).sum()),'min_m':float(h.min()),'max_m':float(h.max())}
            assert np.isfinite(h).all()
            # thresholds top 36.5mm; <45mm overall deviation expected.
            assert h.min()>=-.030 and h.max()<=.050,(lod,name,result['tread'])
            # Native floor extents and low bed embed for each independent base.
            embeds={}
            for key,t in ind.items():
                arr=t[0 if name=='render' else 1]
                v=survey[key]
                if 'stations' in v:
                    errs=[]
                    for p in v['stations']:
                        x,y=p['scene'];bottom=cast(arr,[(x,y,p['bottom']-.4)],[0,0,1])[0]
                        errs.append(float(p['low']-bottom))
                    embeds[key]=[min(errs),max(errs)]
                    assert min(errs)>=.42 and max(errs)<=.48,(lod,name,key,errs)
                else:
                    bottom=cast(arr,[(v['x'],v['y'],v['bottom']-.4)],[0,0,1])[0]
                    embeds[key]=float(v['lowest']-bottom)
                    assert .34<=embeds[key]<=.38
            result['embed_m']=embeds
    return output

def render(out,*,only=False,views=None):
    out.mkdir(parents=True,exist_ok=True)
    lib,rows,survey=fixture()
    report={'scope':'Detached four-unit fitted stilt row, partial first bridge head, raised authored gate. Terrain replay only; no deployment, full bridge, runtime or shell approval.',
            'planSha256':hashlib.sha256((CITY/'blocks/district.json').read_bytes()).hexdigest(),
            'origin':ORIGIN.tolist()+[DECK],'terrain':SITE.info,'survey':survey,'measurements':measure(lib,rows,survey),'views':{}}
    (out/'measure.json').write_text(json.dumps(report,indent=1)+'\n')
    if only:return
    with TemporaryDirectory() as work:
        d=Path(work);_,counts=roomkit.bake(d,lib,rows,META,interior=False)
        report['counts']=counts
        for name,view in VIEWS.items():
            if views and name not in views:continue
            passes=[('near',0,False),('grey',0,True),('mid',1,False)] if name in ('shore','joint','reverse','northern','entry') else [('near',0,False),('grey',0,True)]
            for tag,lev,grey in passes:
                img,r=thorn_lens.render(d/'atlas',view,1200 if name in ('shore','joint','reverse','bank','northern','aerial','entry') else 960,lev,grey,MATS,3,20.,sea=WATER,soiled=not grey,sun_direction=(-.67,-.45,.88))
                path=out/f'{name}-{tag}.jpg';img.save(path,quality=94,subsampling=0);r['sha256']=thorn_lens.digest(path)
                report['views'][path.name]=r
    (out/'receipt.json').write_text(json.dumps(report,indent=1)+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True);parser.add_argument('--measure-only',action='store_true');parser.add_argument('--view',action='append',choices=VIEWS)
    a=parser.parse_args();render(a.out,only=a.measure_only,views=a.view)
