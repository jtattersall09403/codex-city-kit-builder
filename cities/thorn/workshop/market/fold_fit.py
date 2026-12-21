"""L1 orientation screen. Prefix workshop PYTHONPATH with cities/thorn:cities/thorn/workshop/market."""
import json, math
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import shape
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from blocks.district import CITY
from plot_fit import plan,terrain,spaces,lots,palace,base,overlaps,xy

network=json.loads(Path('cities/thorn/fields/network.json').read_text())
farm=sh.union_all([sh.box(*p['bounds']) for p in network['plots']]+
    [sh.LineString(np.asarray(p[coords])[:,:2]).buffer(p['width']/2)
     for key,coords in [('paths','xy'),('water','xyz')] for p in network[key]])
protect={k:spaces[k] for k in ('ClaimsStair','FortRoad','Coldbrine','NineCourt','NineWay')}
protect.update(reserve=shape(plan['CardruhnStall']['reserve']),wall=shape(plan['wall']),farm=farm,
               road335=sh.LineString(terrain.source['road335']).buffer(4),
               toll=sh.LineString(terrain.road).buffer(2.9))
hard=sh.union_all(list(protect.values()))
for geom in (CITY,terrain.land,hard):sh.prepare(geom)
eye=np.array([.85,-18.5])
gate=np.array([12.8,1.6])
lower=np.array([-61.,-98.5])
upper_z=plan['plots']['ThornPalace']['z']+plan['plots']['ThornPalace']['height']
theta=math.atan2(*(gate-eye))
def frame(e):
    a=math.atan2(*(lower-e))-theta
    M=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
    def P(x,y):return e+(np.array([x,y])-eye)@M
    def box(x,y,X,Y):return sh.Polygon([P(x,y),P(X,y),P(X,Y),P(x,Y)])
    return a,M,P,box

def pieces(e,fold):
    a,M,p,r=frame(e)
    return dict(hall=r(-8,0,8,9.6),shop=r(-17.6,-6.4 if fold else 0,-8,3.2 if fold else 9.6),
         arch=r(8,0,17.6,3.2),apron=r(-8 if fold else -17.6,-3,17.6,0),
         cistern=sh.Point(p(8.5,-10)).buffer(5.001,quad_segs=64),entry=r(-1.16,-17.92,8.06,-16.32),
         camera=sh.Point(e).buffer(.52))
def search(fold):
    # Half-metre camera grid. Reject contact, even zero-area touch.
    x,y=np.meshgrid(np.arange(-127,-70,.5),np.arange(-145,-98,.5))
    e=np.stack([x.ravel(),y.ravel()],axis=1)
    d=lower-e
    angle=np.arctan2(d[:,0],d[:,1])-theta
    cs,sn=np.cos(angle),np.sin(angle)
    def P(x,y):
        return e+np.column_stack(((x-.85)*cs+(y+18.5)*sn, -(x-.85)*sn+(y+18.5)*cs))
    def box(x,y,X,Y):
        return sh.polygons(np.stack([P(x,y),P(X,y),P(X,Y),P(x,Y)],axis=1))
    c=P(8.5,-10)
    ok=(np.linalg.norm(c-base,axis=1)<32)&(np.linalg.norm(d,axis=1)>30)
    geoms=[box(-8,0,8,9.6),box(-17.6,-6.4 if fold else 0,-8,3.2 if fold else 9.6),
           box(8,0,17.6,3.2),box(-8 if fold else -17.6,-3,17.6,0),
           sh.buffer(sh.points(c),5.001,quad_segs=64),box(-1.16,-17.92,8.06,-16.32),sh.buffer(sh.points(e),.52)]
    floor=np.full(len(e),np.inf)
    for v in geoms:
        floor=np.minimum(floor,sh.bounds(v)[:,1])
        ok &= sh.contains_properly(CITY,v) & ~sh.intersects(hard,v) & sh.contains_properly(terrain.land,v)

    return e[ok],floor[ok]

def screen():
    """Use the unchanged hall, basin and single barrel as hard obstructions."""
    from tempfile import TemporaryDirectory
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    import merchant_corner,roomkit,roomcheck
    lib,rows=merchant_corner.section(folded=True)
    rows=[r for r in rows if r[0] not in ('ThroughFlags','Flight','Landing','Runoff')]
    out={}
    core=dict(layout=[r for r in rows if r[0] not in ('Factor','Shutter')])
    with TemporaryDirectory() as tmp:
        model,_=roomkit.bake(Path(tmp),lib,rows,roomkit.read(Path('work/Thorn/materials/index.json')),interior=False)
        for mode in ['render','collision']:
            tri=roomcheck.geometry(Path(tmp)/'atlas',dict(model,**core),mode)
            scene=EmbreeScene()
            out[mode]=scene,TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
        from scipy.spatial import ConvexHull
        masks=[]
        east=[]
        for mode in ('render','collision'):
            for r in rows:
                samples=roomcheck.geometry(Path(tmp)/'atlas',dict(model,layout=[r]),mode).reshape(-1,3)[:,:2]
                if len(samples):
                    (east if r[0] in ('Factor','Shutter') else masks).append(sh.Polygon(samples[ConvexHull(samples).vertices]))
    return out,sh.union_all(masks),sh.union_all(east)

def ray(e,scenes,target,z,deck):
    angles=np.arctan2(*(lower-e).T)-theta
    cs,sn=np.cos(angles),np.sin(angles)
    d=target-e
    v=np.column_stack([d[:,0]*cs-d[:,1]*sn,d[:,1]*cs+d[:,0]*sn,z-terrain(*e.T)-1.65]).astype('f')
    o=np.column_stack([np.full(len(e),.85),np.full(len(e),-18.5),terrain(*e.T)+1.65-deck]).astype('f')
    hits={}
    for name,(scene,handle) in scenes.items():
        a=scene.run(o,v,output=1)
        hits[name]=np.where(a['geomID']>=0,a['tfar'],np.inf)
    return hits
def run():
    from shapely.affinity import affine_transform
    scenes,mask,east=screen()
    full=0
    result={}
    for f in [False,True]:
        e,y=search(f)
        e=e[y>-115]
        result['folded' if f else 'straight']=len(e)
    retained=[]
    for point in e:
        a,M,p,r=frame(point)
        body=affine_transform(mask,[*M.T.ravel(),*p(0,0)])
        shell=sh.union_all([*pieces(point,True).values(),body])
        if shell.bounds[1]>-115 and CITY.contains_properly(shell) and terrain.land.contains_properly(shell) and hard.disjoint(shell):
            extra=affine_transform(east,[*M.T.ravel(),*p(0,0)])
            full+=int(extra.bounds[1]>-115 and CITY.contains_properly(extra) and terrain.land.contains_properly(extra) and hard.disjoint(extra))
            retained.append((point,shell,extra))
    result['corePhysical']=len(retained)
    result['withEastRow']=full
    if not retained:raise ValueError("No protected placement found")
    e=np.array([q[0] for q in retained])
    z=terrain(*e.T)
    floor=np.full(len(e),999.)
    for f in np.linspace(0,1,181):
        floor=np.minimum(floor,(z+1.65)*(1-f)+2.575*f-terrain(*(e+(lower-e)*f).T))
    low=ray(e,scenes,lower,2.575,z)
    ok=(np.minimum(*low.values())>1)&(floor>0)
    result['firstRiser']=int(sum(ok))
    lift=np.full(len(e),np.inf)
    for dz in np.arange(0,30.01,.5):
        hi=ray(e,scenes,palace,upper_z+dz,z)
        passed=(np.minimum(*hi.values())>1)&ok
        lift[passed]=np.minimum(lift[passed],dz)
    result['bothAtApprovedHeight']=int((lift==0).sum())
    return result,retained,lift,scenes
def blocked(point,t,z):
    line=sh.LineString([point,t])
    eyeZ=float(terrain(*point))+1.65
    def excess(q):
        return round(float(q),3)
    hits={}
    for k,piece in lots.items():
        q=piece.intersection(line)
        if q.is_empty or k=='ThornPalace':continue
        h=sum(plan['plots'][k][j] for j in ['z','height'])
        d=q.distance(sh.Point(point)) if z>eyeZ else line.length-q.distance(sh.Point(t))
        if h>eyeZ+(z-eyeZ)*d/line.length:
            hits[k]=excess(h-eyeZ-(z-eyeZ)*d/line.length)
    return hits
def report():
    result,retained,lift,scenes=run()
    e=np.array([q[0] for q in retained])
    grade=terrain(*e.T)
    trials=[]
    for x in range(-66,-46,2):
        t=np.array([x,-52.])
        ok=np.minimum(*ray(e,scenes,t,31.,grade).values())>1
        for i,(point,shell,extra) in enumerate(retained):
            conflict=blocked(point,t,31)
            cost=sum(overlaps(shell,lots).values())+5*np.linalg.norm(frame(point)[2](8.5,-10)-base)
            trials.append(((not ok[i],len(conflict),lift[i],cost),i,x))
    criteria,i,x=min(trials)
    point,shell,extra=retained[i]
    a,M,p,r=frame(point)
    tower=np.array([x,-52.])
    x0,y0,x1,y1=shell.bounds
    x,y=np.mgrid[x0:x1:.25,y0:y1:.25]
    mask=sh.contains_xy(shell,x,y)
    bed=terrain(x[mask],y[mask])
    result['bedRange_m']=xy([bed.min(),bed.max()])
    result['cutFill_m']=xy([bed.max()-grade[i],grade[i]-bed.min()])
    result['entranceGrade_m']=round(float(terrain(*p(0,0))),3)
    result['rayTerrainGap_m']={}
    for key,target,h in [('stair',lower,2.575),('tower',tower,31.),('liftedPalace',palace,upper_z+lift[i])]:
        t=np.linspace(0,1,501)
        ray_z=(grade[i]+1.65)*(1-t)+h*t
        result['rayTerrainGap_m'][key]=round(float(min(ray_z-terrain(*(point+(target-point)*t[:,None]).T))),3)
    result.update(note='L1 only. Half-metre eye grid x -127 to -70.5, y -145 to -98.5, cistern within 32 m of current centre. Straight and folded count nominal envelopes. Core adds per-instance convex plans from both mesh streams excluding mock stair, eastern screen and temporary paving. Contacts rejected including n <= -115. Dry eye datum from unpinned relief replay, buildings sit on a provisional level deck at eye ground. Rays test core only. Active district conflicts listed separately. Tower targets step 2 m across terrace. Positive excess indicates potential blockage by a full-height plot. No new placements authorised.',
                  bestPalaceExtra_m=float(min(lift)),frontTowerClearOf240=int(sum(not q[0][0] for q in trials)),eye=xy(point),
                  origin=xy(p(0,0)),yaw_deg=round(-math.degrees(a),4),cistern=xy(p(8.5,-10)),deck_m=round(float(grade[i]),3),
                  gaps_m={k:round(float(v.distance(shell)),3) for k,v in protect.items()},southGap_m=round(shell.bounds[1]+115,3),
                  eastRowSouthGap_m=round(extra.bounds[1]+115,3),eastViolations=overlaps(extra,protect),
                  replot_m2=overlaps(shell,lots),replan_m2=overlaps(shell,spaces),
                  lowerLine=blocked(point,lower,2.575),frontTower=[int(tower[0]),-52,31],towerCoreClear=not criteria[0],
                  towerLine=blocked(point,tower,31),palaceExtra_m=float(lift[i]),palaceLine=blocked(point,palace,upper_z+lift[i]))
    print(json.dumps(result,indent=1))
if __name__=='__main__':report()
