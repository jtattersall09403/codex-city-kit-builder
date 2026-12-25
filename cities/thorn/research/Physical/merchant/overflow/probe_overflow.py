"""Measure actual staged overflow prototype, before gameplay or site use."""
import argparse,functools,json
from pathlib import Path
from tempfile import TemporaryDirectory
from math import pi
import numpy as np
import roomkit,roomcheck
from cistern_probe import triangles,scene,hits,digest
from thorn_lens import render
import market_overflow as o
import cistern_court as cc

MATS=Path('work/Thorn/materials')
def seg(S,pts):
    p=np.array(pts)
    # each segment tested at original endpoints, so no skipped thin edge
    a,b=p[:-1],p[1:];d=b-a;n=np.linalg.norm(d,axis=1);mask=n>1e-7
    out=hits(S,a[mask],d[mask]/n[mask,None])
    blocked=np.flatnonzero(out<n[mask]-1e-4)
    return [dict(i=int(i),from_=a[mask][i].round(5).tolist(),to=b[mask][i].round(5).tolist(),hit=float(out[i])) for i in blocked]
def world(plan,x,y,z):return [*plan.world([x,y]),z]

def measure(tri,plan,mode):
    S,m=scene(tri)
    # Between bars (no collision bars; screen is too small for actors).
    entry=[world(plan,o.PX+.015,-1.745,.418),world(plan,o.PX+.015,-2.24,.418)]
    drop=[entry[-1],world(plan,o.PX+.015,-2.24,o.START_INVERT+.06),world(plan,o.PX,-2.24,o.START_INVERT+.06),[*plan.start,o.START_INVERT+.06]]
    dist,dirs,N=o._align(plan.route)
    # Measured pipe path segmented with actual mitred offsets.
    routes=[]
    for v in (-.04,0,.04):
        for h in (.04,.06,.08):
            pipe=[[*tuple(P+n*v),o.START_INVERT-o.GRADE*d+h] for P,n,d in zip(plan.route,N,dist)]
            routes.append(dict(across=v,height=h,blocked=seg(S,pipe)))
    C=plan.target;A=plan.route[-2];u=(C-A)/np.linalg.norm(C-A)
    end=[*plan.route[-1],plan.end_invert+.06]
    tail=[end,[*C,plan.end_invert+.06],[*C,o.SUMP_OUT+.06],[*(C+u*.32),o.SUMP_OUT+.06]]
    along=(dist[:-1]+dist[1:])/2;mid=(plan.route[:-1]+plan.route[1:])/2
    P=np.column_stack((mid,o.START_INVERT-o.GRADE*along+.06))
    floors=hits(S,P,[0.,0.,-1.]);roofs=hits(S,P,[0.,0.,1.])
    R=cc.Run();s=plan.station
    # Choose centre gap between bars, offset in a 10mm pattern.
    top=np.array([[*R.xy(s+d,0),.03] for d in (-.006,0,.006)])
    depth=hits(S,top,[0,0,-1.])
    return dict(mode=mode,entryBlocked=seg(S,entry),shaftBlocked=seg(S,drop),pipeRoutes=routes,tailBlocked=seg(S,tail),
                floorDistance_m=np.minimum(floors,2).round(4).tolist(),roofDistance_m=np.minimum(roofs,2).round(4).tolist(),
                rillIntakeDownFirstHit_m=np.minimum(depth,2).round(4).tolist(),triangles=len(tri))

def factory(plan,*,integrated):
    if integrated:
        import widen_build as w
        lib,rows,endpoints,recipe,_=w.construction(weathered=True)
        assert np.allclose([plan.x,plan.y,plan.a],[8.8,-10.2,0])
        check=json.loads(Path('cities/thorn/research/Physical/merchant/wide/report.json').read_text())
        assert json.loads(json.dumps(rows))==check['layout']
    else:
        lib={};rows=[['Runoff',0,0,0,0,'Street surfaces',1,1,1],
                     ['TsonacCistern',plan.x,plan.y,0,plan.a,'Tsonac market',1,1,1]]
        recipe=None
    lib.update(TsonacCistern=o.fixture,Runoff=functools.partial(o.court,plan=plan))
    return lib,rows,recipe

def build(path,out,plan,integrated,images):
    lib,rows,recipe=factory(plan,integrated=integrated)
    city,counts=roomkit.bake(path,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    atlas=path/'atlas'
    all_sockets=[]
    from fabric import frame
    for key,x,y,z,a,*_ in city['layout']:
        if key not in ('Runoff','TsonacCistern','TsonacSeat'):continue
        for role,u,v,w,b in city['pieces'][key]['sockets']:
            all_sockets.append([role,*(frame(a)@[u,v,w]+[x,y,z]),a+b])
    streams={}
    for mode,tri in (('near',triangles(atlas,city,0)),('mid',triangles(atlas,city,1)),('collision',roomcheck.geometry(atlas,city,'collision'))):
        streams[mode]=measure(tri,plan,mode)
    report=dict(scope='Dry conditional gravity connector; native water and downstream discharge unbound',
        pose=[plan.x,plan.y,plan.a],route=plan.route.tolist(),length=plan.length,grade=o.GRADE,
        sourceInvert=o.START_INVERT,endInvert=plan.end_invert,collectorOutlet=o.SUMP_OUT,collectorFloor=o.SUMP_FLOOR,
        rillStation=plan.station,rillInvert=cc.Run().invert(plan.station),
        directFailureRise=cc.Run().invert(plan.station)-plan.end_invert,
        maxPipeCrown=o.START_INVERT+o.PIPE_H+o.T,requiredDeckCover=.3,
        sockets=all_sockets,counts=counts,streams=streams,
        sources={f:digest(Path(__file__).with_name(f)) for f in ('market_overflow.py','cistern_court.py','market_cistern.py','probe_overflow.py')},
        atlas={k:digest(atlas/k) for k in ('city.json','city0.bin','city1.bin')})
    name='integrated' if integrated else 'alternate' if plan.x!=8.8 else 'coupon'
    if integrated:
        import widen_build as w
        report['walking']=w.checks(path,city,recipe)
    (out/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(name,json.dumps(streams,indent=1),flush=True)
    if images:
        # Close visible rear intake and grate. Ground-level real geometry,
        # no disabled paving/hidden components used in physical evidence.
        C=plan.target;X,Y=plan.x,plan.y
        views={'rear':[[X-3.6,Y+4.3,2.0],[X-.52,Y+1.9,.55],35],
               'grate':[[C[0]-.95,C[1]-.60,1.5],[*C,-.01],28]}
        report['views']={}
        for key,view in views.items():
            for lod,grey in [(0,False),(0,True),(1,False)]:
                img,meta=render(atlas,view,1120,lod,grey,MATS,5,10,soiled=True)
                filename=name+'-'+key+('-mid' if lod else '-grey' if grey else '')+'.jpg'
                img.save(out/filename,quality=90,optimize=True)
                report['views'][filename]=dict(meta,image=digest(out/filename))
        (out/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--integrated',action='store_true');p.add_argument('--alternate',action='store_true');p.add_argument('--images',action='store_true');a=p.parse_args()
    a.out.mkdir(exist_ok=True)
    plan=o.Plan(9.4,-10.6) if a.alternate else o.Plan()
    with TemporaryDirectory() as d:build(Path(d),a.out,plan,a.integrated,a.images)
