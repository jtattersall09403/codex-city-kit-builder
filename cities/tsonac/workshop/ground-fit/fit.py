"""Screen rigid fits against the temporary height window. Metres east/north."""
from pathlib import Path
import json,math
import numpy as np
import shapely as sh
from shapely.geometry import shape,Point,LineString,box

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1]
def read(path):return json.loads(path.read_text())
D = read(SITE/'blocks/district.json')
RING = read(HERE.parent/'roots/report.json')['metres']['outer']
SEATS = read(HERE.parent/'landing/report.json')['fits']
Z = np.load(SITE/'terrain/terrain.npz')['z_m'].astype(float)
PLACES = D['plots'] | D['spaces']
GEOM = {k:shape(v['footprint']) for k,v in PLACES.items()}
OUT = {k:shape(v) for k,v in D['outer_reserves'].items()}
BOUND = shape(D['city'])
DRAFT = max(c['draught'] for f in SEATS.values() for c in f['cuts'].values())
CLEAR = .20
LOW = min(f['water'] for f in SEATS.values())
BED = LOW-DRAFT-CLEAR
ROADS = np.genfromtxt(SITE/'terrain/roads.csv',skip_header=1,delimiter=',')


def rotate(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])


def world(xy,fit):
    return np.asarray(xy)@rotate(fit[2])+fit[:2]


def survey(xy):
    x,y = np.moveaxis(xy,-1,0)
    i,j = x+155,155-y
    if i.min()<0 or j.min()<0 or i.max()>=310 or j.max()>=310:
        raise ValueError('Outside terrain slice')
    c,r = i.astype(int),j.astype(int)
    u,v = i-c,j-r
    return ((1-u)*(1-v)*Z[r,c]+u*(1-v)*Z[r,c+1]
            +(1-u)*v*Z[r+1,c]+u*v*Z[r+1,c+1])


def samples(pitch):
    y,x = np.mgrid[-44+pitch/2:48:pitch,-54+pitch/2:50:pitch]
    dest = np.full_like(x,np.nan,dtype=float)
    for k,g in GEOM.items():
        dest[sh.intersects_xy(g,x,y)] = PLACES[k]['z']
    ok = np.isfinite(dest)
    return np.column_stack((x[ok],y[ok])),dest[ok]


def grid(xa,xb,ya,yb,d):
    x,y = np.meshgrid(np.linspace(xa,xb,math.ceil((xb-xa)/d)+1),
                      np.linspace(ya,yb,math.ceil((yb-ya)/d)+1))
    return np.column_stack((x.ravel(),y.ravel()))


def scan():
    local,target = samples(2)
    berths = np.vstack([grid(*[g.bounds[i] for i in (0,2,1,3)],1) for g in OUT.values()])
    origin = grid(-24,36,-63,9,1)
    found = []
    for a in range(-32,37,2):
        r = rotate(a)
        wet = survey(origin[:,None,:]+berths@r).max(1)
        keep = wet<BED
        for chunk in np.array_split(origin[keep],max(1,int(keep.sum()/80))):
            if not len(chunk):continue
            now = survey(chunk[:,None,:]+local@r)
            cut = np.maximum(now-target,0).sum(1)*4
            fill = np.maximum(target-now,0).sum(1)*4
            water = (now<0).sum(1)*4
            for (x,y),u,v,w in zip(chunk,cut,fill,water):
                found.append((int(x),int(y),a,float(u),float(v),int(w)))
    return np.array(found)

TRIAL = (14,-35,22)
CONTROL = (9,-21,0)
WIDTH = 1.80
ROOTS = read(HERE.parent/'roots/report.json')['metres']
RISE,GO = ROOTS['rise'],ROOTS['going']


def bed_range(g,fit):
    """Exact extrema for bilinear patches inside a transformed polygon.

    Interior stationary points of a bilinear patch are saddles. Sample all
    contained grid nodes, then split each boundary at grid intersections.
    The restriction to each straight boundary fragment is quadratic.
    """
    pts = world(g.exterior.coords,fit)
    boundary = sh.Polygon(pts)
    lo = np.floor(pts.min(0)).astype(int)
    hi = np.ceil(pts.max(0)).astype(int)
    xy = grid(lo[0],hi[0],lo[1],hi[1],1)
    inside=xy[sh.intersects_xy(boundary,*xy.T)]
    samples = [survey(inside)] if len(inside) else []
    for p,q in zip(pts,pts[1:]):
        d = q-p
        split = [0,1]
        for j in range(2):
            if abs(d[j])>1e-10:
                ts = (np.arange(lo[j],hi[j]+1)-p[j])/d[j]
                split.extend(ts[(ts>0)&(ts<1)])
        cuts = np.unique(split)
        a,b = p+cuts[:-1,None]*d,p+cuts[1:,None]*d
        u,v,w = survey(a),survey((a+b)/2),survey(b)
        qa = 2*(u+w-2*v)
        qb = w-u-qa
        t = np.divide(-qb,2*qa,out=np.zeros_like(qa),where=abs(qa)>1e-12).clip(0,1)
        samples.extend([u,w,u+t*(qb+t*qa)])
    z = np.concatenate(samples)
    return [float(z.min()),float(z.max())]


def quantities(fit,pitch=.25):
    xy,target=samples(pitch)
    ground=survey(world(xy,fit))
    def volume(sel):
        rel = (ground-target)[sel]
        area=pitch**2
        return dict(area_m2=area*len(rel),wet_m2=area*int((ground[sel]<0).sum()),
                    cut_m3=area*np.maximum(rel,0).sum(),support_m3=area*np.maximum(-rel,0).sum(),
                    deepestCut_m=max(float(rel.max()),0),highestSupport_m=max(float(-rel.min()),0))
    return volume(np.ones(len(xy),bool)),volume(target>=9),xy,target,ground,volume


def check_fit(fit):
    total,high,xy,target,terrain,measure = quantities(fit)
    regions = {}
    for key,g in GEOM.items():
        m=sh.intersects_xy(g,*xy.T)
        regions[key]=dict(z=PLACES[key]['z'],**measure(m))
    zones = dict(OUT,raftHull=box(50.03,-7.10,51.7,-2.90),raftExit=box(50,-7,80,-3),
                 cargoExit=box(50,9,80,15))
    wet = {}
    for k,g in zones.items():
        a,b=bed_range(g,fit)
        wet[k]=dict(zone=g.bounds,bed=[a,b],lowDepth=LOW-b,underRaft=LOW-b-DRAFT)
    base=bed_range(box(45.25,-6.8,50,-3.2),fit)
    ring=bed_range(Point(0,0).buffer(RING/math.cos(math.pi/512),quad_segs=128),fit)
    joins={}
    for k,link in D['links'].items():
        g=shape(link['footprint'])
        crossings=[p for p in D['stations'] if g.intersection(GEOM[p]).area>.01]
        # Reserve the higher endpoint in the two graded through-routes.
        street=max([PLACES[p]['z'] for p in crossings]+
                   ([5.] if k=='LowLintel' else [17.] if k=='PorterLoft' else []))
        abutments=[PLACES[h]['z'] for h in link['hosts']]
        soffit=street+link['min_soffit_clear_m']
        extra={host:round(soffit-PLACES[host]['z']-PLACES[host]['height'],3)
               for host in link['hosts'] if soffit>PLACES[host]['z']+PLACES[host]['height']+1e-6}
        joins[k]=dict(raiseBearingBy=extra,crosses=crossings,street=street,hosts=link['hosts'],abutments=abutments,
                      minSoffit=street+link['min_soffit_clear_m'],hostStep=abs(abutments[1]-abutments[0]))
    return dict(transform=fit,screen=total,above9=high,regions=regions,
                repeatHalfMetre=quantities(fit,.5)[0],water=wet,
                rootBed=ring,stairBed=base,stairBase=math.floor((base[0]-.55)*100)/100,
                links=joins,gates={k:dict(xy=world(v,fit).tolist(),rawZ=float(survey(world([v],fit))[0]),
                        intended=PLACES[k]['z']) for k,v in D['gates'].items()})


def tie(road,seq,fit):
    p = ROADS[(ROADS[:,0]==road)&(ROADS[:,1]==seq),2:][0]
    return [*((p-fit[:2])@rotate(-fit[2])).tolist(),survey(p[None])[0]]


def routes(fit):
    run = 6*6*GO + 5*1.35
    height = 36*RISE
    return {
        '343': [(-30,48,17),(-30,50,17),(-30,50+run,17-height),tie(343,10,fit)],
        '344': [(50,19,1.5),(53,19,1.5),(53,20,1.5),(53,20+run,1.5+height),tie(344,55,fit)],
        'WestWay': [(-30,48,17),(-30,44,17),(-30,39,17),(-30,33,16),(-22,20,12.25),
                    (-14,12,10),(-11,8,10),(-11,0,10),(-11,-10,10)],
        'ThornCauseway': [(9,-10,10),(9,-13,10),(9,-26,5),(12,-34,3.5),(12,-37,3.5),(12,-42,3.5)],
        'BankWalk': [(12,-42,3.5),(12,-37,3.5),(22,-37,3),(34,-31,2),(43,-20,1.5),(44,-12,1.5),
                     (44,-6,1.5),(44,19,1.5),(50,19,1.5)],
        'QuaySpur': [(44,-5,1.5),(45.25,-5,1.5)],
        'MarketStair': [(44,-6,1.5),(40,-6,1.5),(36,-6,2),(34,-6,2),(33.7,-6,2),
                        (26.6,-6,4.5),(26.6,-2.25,4.5),(23.78,-2.25,4.5),
                        (16.25,-2.25,6.3),(16.25,-4.55,6.3),(24.4,-4.55,8),
                        (24.4,-6.85,8),(16.25,-6.85,10),(10,-6.85,10),(9,-10,10),(-11,-10,10)]
    }


def segment(p,q,kind):
    length = np.linalg.norm(q[:2]-p[:2]); dz = q[2]-p[2]
    grade = dz/length
    risers = 0
    # Lay out six-rise runs and 1.35 m rests on both external ties.
    if kind=='approach':
        risers=36
    elif kind=='inside' and abs(grade)>.14:
        risers=math.ceil(abs(dz)/.18)
    landings=(5 if kind=='approach' else max(0,math.ceil(risers/14)-1))
    rest = 1.35*landings
    spare=length-risers*GO-rest
    if spare<-.0001:
        raise ValueError(('Insufficient horizontal run',p,q,spare))
    return dict(run=length,rise=dz,meanGrade=grade,risers=risers,
                riser=abs(dz)/risers if risers else 0.,intermediateRests=landings,
                spare=spare)


def section(p,q,segment,spacing=.10):
    n=segment['risers']
    length=segment['run']
    # Symmetric arrival pads use the extra run. Distribute risers across
    # the available flights. Each intermediate landing is 1.35 m long.
    marks=[]
    if n:
        flights=segment['intermediateRests']+1
        counts=[n//flights+(i<n%flights) for i in range(flights)]
        lead=max(0.,segment['spare']/2)
        for count in counts:
            marks.extend(lead+GO*(np.arange(count)+.5))
            lead+=GO*count+1.35
    stations=np.unique(np.r_[np.linspace(0,length,math.ceil(length/spacing)+1),
                             np.asarray(marks),np.asarray(marks)-.0001])
    xyz=p+(q-p)*(stations/length)[:,None]
    if n:
        xyz[:,2]=p[2]+(q[2]-p[2])*np.searchsorted(marks,stations,side='right')/n
    return stations,xyz


def check_routes(fit):
    paths=routes(fit)
    public=sh.union_all([GEOM[k] for k in D['stations']]).difference(sh.union_all(
        [Point(0,0).buffer(RING,quad_segs=128),Point(34,0).buffer(4.5,quad_segs=128)]))
    public=public.difference(box(45.25,-6.8,50,-3.2))
    results={}
    for key,path in paths.items():
        p=np.asarray(path,float)
        line=LineString(p[:,:2])
        area=line.buffer(WIDTH/2,cap_style='flat')
        external=key.isdigit()
        clash=area.intersection(sh.union_all([BOUND,*OUT.values()])) if external else area.difference(public)
        if clash.area>1.e-6 or not line.is_simple:
            raise ValueError((key,clash.area,clash.bounds))
        legs=[]
        for i,(u,v) in enumerate(zip(p,p[1:])):
            kind = ('approach' if i==len(p)-3 else 'tie') if external else 'inside'
            leg=segment(u,v,kind)
            t=np.linspace(0,1,math.ceil(leg['run']/.2)+1)
            w=u[None]+(v-u)*t[:,None]
            wet=survey(world((w[1:,:2]+w[:-1,:2])/2,fit))
            _,w=section(u,v,leg)
            old=survey(world(w[:,:2],fit))
            leg.update(wetRun=leg['run']*float((wet<0).mean()),
                       maxCut=max(0.,float((old-w[:,2]).max())),
                       maxSupport=max(0.,float((w[:,2]-old).max())))
            legs.append(leg)
        worldpts=np.c_[world(p[:,:2],fit),p[:,2]]
        results[key]=dict(local=p.tolist(),world=worldpts.tolist(),segments=legs,
                          corridorConflict=clash.area,length=line.length,
                          maxContinuousGrade=max(abs(d['meanGrade']) for d in legs if not d['risers']),
                          risers=sum(l['risers'] for l in legs))
    return results


def build():
    candidates=scan()
    aligned=candidates[candidates[:,2]==0]
    north=aligned[np.argmin(aligned[:,3]+aligned[:,4]),:3]
    assert tuple(north)==CONTROL
    t=candidates[(candidates[:,:3]==TRIAL).all(1)][0]
    adjacent=check_fit((14,-35,20))
    report=dict(adjacent20={k:adjacent[k] for k in ('transform','screen','above9','water')},scope='Unregistered local trial. No landscape or district changes.',
                search=dict(berthPasses=len(candidates),aligned=len(aligned),
                chosen=t.tolist(),bestNorthAligned=north.tolist()),
                lowWater=LOW,raftDraught=DRAFT,underRaftAllowance=CLEAR,
                trial=check_fit(TRIAL),aligned=check_fit(CONTROL),pin=check_fit((0,0,0)),
                routes=check_routes(TRIAL))
    for zone in report['trial']['water'].values():
        if zone['underRaft']<CLEAR:raise ValueError(zone)
    return report


if __name__=='__main__':
    result=build()
    def compact(v):
        if isinstance(v,dict):return {k:compact(x) for k,x in v.items()}
        if isinstance(v,(tuple,list)):return [compact(x) for x in v]
        return round(float(v),6) if isinstance(v,float) else v
    (HERE/'fit.json').write_text(json.dumps(compact(result),indent=1,allow_nan=False)+'\n')
