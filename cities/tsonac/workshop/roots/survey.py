"""Measure existing stock as clearance gauges. No assets or placements are written."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import sys
from itertools import product

import numpy as np
from shapely.geometry import Point, LineString, box, shape
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1]
ROOT = SITE.parents[1]
sys.path[:0] = [str(ROOT/p) for p in ('kits/core','kits/materials','kits/blackwood',
                'kits/thornmarsh','kits/arnesian','review','targets/skyrim-se','tools')]
from fabric import Fabric
import market_cistern
import thorn_water
import landing
import headroom

def read(path):
    return json.loads(path.read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

D = read(SITE/'blocks/district.json')
VIEWS = read(SITE/'views.json')
META = read(ROOT/'kits/materials/scales.json')
SQUARE = shape(D['spaces']['HistSquare']['footprint'])
Z = D['spaces']['HistSquare']['z']
X,Y,BASE = D['rings']['SleepingHist']
assert (X,Y)==(0,0)
GOING = landing.GOING
RISE = landing.rises(0.)
RUN = 3*GOING
HEAD = 2.33                         # landing and dressed-stone passage gauge
STEP = 1/70                         # one game unit in metres
R = headroom.RADIUS
EYE = VIEWS['HistSquare'][0][2]-Z
LEVELS = ('near','mid','collision')


def collision(hulls):
    corners = np.array(list(product([-.5,.5],repeat=3)))
    faces = np.array([tri for a,b,c,d in ((0,2,6,4),(1,5,7,3),(2,3,7,6),
        (0,4,5,1),(0,1,3,2),(4,6,7,5)) for tri in ((a,b,c),(c,d,a))])
    return np.vstack([(corners*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[faces] for h in hulls])


def stock(key,builder):
    cuts = {}
    for i,name in enumerate(LEVELS[:2]):
        f = Fabric(key,i,profile='game')
        builder(f)
        parts = f.pack(META)
        cuts[name] = np.vstack(list(parts.values()))[:,:3].astype(float).reshape(-1,3,3)
        if not i:
            cuts['collision'] = collision(f.hulls)
            sockets = {s[0]:s[1:4] for s in f.sockets}
    return cuts,sockets


def nif_check(folder,tree):
    import packcheck
    data = {}
    for name,ext in [('near',''),('mid','_lod_0')]:
        path = folder/('ARGGidThornHist'+ext+'.nif')
        parts,phys,_ = packcheck.decode(path)
        v = np.vstack([p['xyz'] for p in parts.values()]).astype(float)/70
        def compare(a,b):
            from scipy.spatial import cKDTree
            a,b = a.reshape(-1,3),b.reshape(-1,3)
            assert a.shape==b.shape
            gap = max(cKDTree(a).query(b)[0].max(),cKDTree(b).query(a)[0].max())
            if gap>1.e-5:
                raise ValueError(('Different stock',gap))
            return dict(corners=len(a),maxNearestCornerGap_m=gap)
        data[name] = dict(file=path.name,sha256=digest(path),visual=compare(v,tree[name]))
        if name=='near':
            data[name]['collision'] = compare(phys/70,tree['collision'])
    return data


def radius(v):
    return np.linalg.norm(v[...,:2],axis=-1)


def ground_band(mesh):
    """Largest xy radius through the occupied height, including buried roots."""
    v = mesh.reshape(-1,3)
    points = [v[v[:,2]<=HEAD]]
    for i in range(3):
        a,b = mesh[:,i],mesh[:,(i+1)%3]
        crosses = (a[:,2]<=HEAD)!=(b[:,2]<=HEAD)
        p = a[crosses]
        d = b[crosses]-p
        points.append(p+d*((HEAD-p[:,2])/d[:,2])[:,None])
    return float(radius(np.vstack(points)).max())


def overhang(mesh,r):
    """Minimum Z beyond a circular footprint. Include edges cut by the circle."""
    v = mesh.reshape(-1,3)
    z = [*v[radius(v)>=r,2]]
    for i in range(3):
        p = mesh[:,i]
        d = mesh[:,(i+1)%3]-p
        a = radius(d)**2
        b = (p[:,:2]*d[:,:2]).sum(1)
        c = radius(p)**2-r*r
        disc = b*b-a*c
        use = (a>1e-16)&(disc>=0)
        for sign in (-1,1):
            t = (-b[use]+sign*np.sqrt(disc[use]))/a[use]
            high = p[use,2]+t*d[use,2]
            z.extend(high[(t>=0)&(t<=1)])
    return float(min(z)) if z else None


def ray(mesh,p,q):
    """Two-sided segment/triangle test, including the endpoints."""
    p,d = np.array(p),np.subtract(q,p)
    a,b,c = mesh.transpose((1,0,2))
    e,g = b-a,c-a
    h = np.cross(d,g)
    det = (e*h).sum(1)
    keep = abs(det)>1.e-10
    h,e,g,det,s = h[keep],e[keep],g[keep],det[keep],p-a[keep]
    t = np.cross(s,e)
    u,v,w = (s*h).sum(1)/det,(t*d).sum(1)/det,(t*g).sum(1)/det
    return int(((u>=0)&(v>=0)&(u+v<=1)&(w>=0)&(w<=1)).sum())


def circle(centre,r):
    # Circumscribed polygons keep the route check on the conservative side.
    return Point(centre).buffer(r/math.cos(math.pi/512),quad_segs=128)


def overview(cuts):
    result = {}
    for name,mesh in cuts.items():
        v = mesh.reshape(-1,3)
        result[name] = dict(triangles=len(mesh),bounds=[v.min(0).tolist(),v.max(0).tolist()],
                            extent=float(radius(v).max()),lowExtent=ground_band(mesh))
    return result


def connect(obstacles):
    floor = unary_union([shape(D['spaces'][k]['footprint']) for k in D['stations']])
    x,y,r = D['rings']['Mud']
    free = floor.difference(unary_union([circle((x,y),r),*obstacles]))
    core = free.buffer(-1)
    targets = dict(D['stations'])
    targets.update({'gate_'+k:v for k,v in D['gates'].items()})
    targets.update({'door_'+k:v['door']['station'] for k,v in D['plots'].items() if v.get('door')})
    blocked = [k for k,v in targets.items() if not core.covers(Point(v))]
    return dict(connected=core.geom_type=='Polygon' and not blocked,targets=len(targets),
                area_m2=core.area,blocked=blocked)


def survey_terrain(ring):
    with np.load(SITE/'terrain/terrain.npz') as d:
        east,north = np.meshgrid(d['east_m'],d['north_m'])
        results = {}
        # Second origin maps the concept quay onto the landing bank test.
        bank = read(HERE.parent/'landing/report.json')['fits']['bank+0.000']['bank']['originEN']
        offset = np.subtract(bank,D['gates']['Quay']).tolist()
        for key,(x,y) in [('pin',(0,0)),('quayOnCutBank',offset)]:
            z = d['z_m'][np.hypot(east-x,north-y)<=ring].astype(float)
            results[key] = dict(originEN=[x,y],samples=len(z),min=float(z.min()),max=float(z.max()),
                                maxCut=max(0.,z.max()-Z),maxFill=max(0.,Z-z.min()))
        return results


def limits(outer,root,crown,branch,plant,seat,pot):
    wall = SQUARE.bounds[3]-pot[1]
    seat_gap = Point(*pot).distance(seat)
    return dict(root=outer-RUN-root,crown=Point(0,0).distance(SQUARE.boundary)-crown,
                branch=branch-HEAD,plantToWall=wall-plant,plantToSeat=seat_gap-plant)


def evaluate(nifs=None):
    tree,_ = stock('ThornHist',thorn_water._hist)
    bench,sockets = stock('Seat',market_cistern.seat)
    pot,_ = stock('Planter',market_cistern.planter)
    all_tree = np.vstack(list(tree.values()))
    all_pot = np.vstack(list(pot.values()))
    all_seat = np.vstack(list(bench.values()))
    root = ground_band(all_tree)
    crown = float(radius(all_tree).max())
    plant = float(radius(all_pot).max())
    minimum = math.ceil((root+RUN)/STEP)*STEP
    # The second case reserves one more existing tread width for adjustment.
    outer = math.ceil((root+RUN+GOING)/STEP)*STEP
    inner = outer-RUN
    seat_xy = (-BASE,SQUARE.bounds[3]-all_seat[:,:,1].max()-STEP)
    seat_mesh = all_seat+[*seat_xy,0]
    seat = box(*seat_mesh[:,:,:2].min((0,1)),*seat_mesh[:,:,:2].max((0,1)))
    pot_xy = (seat.bounds[2]+plant+R,SQUARE.bounds[3]-plant-GOING)
    plant_mesh = all_pot+[*pot_xy,0]
    access = np.add([*seat_xy,0],sockets['seat-access'])[:2]
    setback = abs(sockets['seat-access'][1])
    prayer = np.array([0,-outer-setback])
    target = [0,-outer,RISE]
    eye = [*prayer,EYE]
    cam,aim,_ = VIEWS['HistSquare']
    cam,aim = np.subtract(cam,[0,0,Z]),np.subtract(aim,[0,0,Z])
    lines = dict(blessing=[eye,target],cameraAim=[cam,aim])
    for host in ('Xanmeer','TreeMindersHall'):
        lines[host] = [cam,[*D['plots'][host]['door']['xy'],EYE]]
    plant_body = circle(pot_xy,plant)
    ring = circle((0,0),outer)
    obstacles = [ring,plant_body,seat]
    # A body moves from each use position to the continuous 2 m route.
    public = SQUARE.difference(unary_union(obstacles))
    spurs = {}
    for role,start in [('seat',access),('prayer',prayer)]:
        end = start+[0,-2*R]
        sweep = LineString([start,end]).buffer(R)
        spurs[role] = dict(origin=start.tolist(),end=end.tolist(),
            minFree=public.boundary.distance(LineString([start,end]))-R,
            clear=public.covers(sweep) and public.buffer(-1).covers(Point(end)))
    core = connect(obstacles+[circle(access,R),circle(prayer,R)])
    head = overhang(all_tree,outer)
    head_steps = overhang(all_tree,inner)-3*RISE
    if head_steps<HEAD:
        raise ValueError('Branch clips upper step envelope')
    margin = limits(outer,root,crown,head,plant,seat,pot_xy)
    rays = {}
    full = np.vstack([all_tree,seat_mesh,plant_mesh])
    for k,(p,q) in lines.items():
        rays[k] = dict(eye=list(p),target=list(q),hits=ray(full,p,q),distance=math.dist(p,q))
    # Fail controls use measured increments: one tread, one actor radius,
    # and the radius from centre to the nearest frontage.
    controls = {
        'originalRing':BASE-RUN-root,
        'twoExtraRootGoings':inner-(root+2*GOING),
        'crownPastWall':limits(outer,root,SQUARE.bounds[3]+R,head,plant,seat,pot_xy)['crown'],
        'loweredBranch':overhang(all_tree-[0,0,head-HEAD+RISE],outer)-HEAD,
        'extraFoliage':limits(outer,root,crown,head,plant+R,seat,pot_xy)['plantToWall'],
        'seatOverrun':limits(outer,root,crown,head,plant+2*R,seat,pot_xy)['plantToSeat'],
        'rootAcrossPrayer':prayer[1]*-1-R-(outer+setback),
    }
    # Translate the actual planter across the blessing segment.
    probe = all_pot+[0,prayer[1]+R,0]
    blocker = ray(probe,eye,target)
    if (min(margin.values())<0 or max(controls.values())>=0 or not blocker
        or not all(v['clear'] for v in spurs.values()) or not core['connected']
        or any(r['hits'] for r in rays.values())):
        raise ValueError((margin,controls,blocker,spurs,core,rays))
    core_control = connect([*obstacles,circle(prayer,R),circle(access,R),
        circle(D['stations']['HistSquare'],R)])
    if core_control['connected'] or 'HistSquare' not in core_control['blocked']:
        raise ValueError('Blocked public station missed')
    result = dict(scope='Static proxy survey. Owned KotM Hist, candidate flora and world fit pending.',
        sources={str(p.relative_to(ROOT)):digest(p) for p in [SITE/'blocks/district.json',
        SITE/'views.json',SITE/'terrain/terrain.npz',HERE.parent/'landing/report.json',
        Path(thorn_water.__file__),Path(market_cistern.__file__),Path(landing.__file__)]},
        metres=dict(squareDatum=Z,nominalRing=BASE,minimum=minimum,outer=outer,inner=inner,going=GOING,
                    rise=RISE,root=root,crown=crown,branch=head,stepHeadroom=head_steps,plant=plant,headroom=HEAD),
        stock=dict(ThornHist=overview(tree),seat=overview(bench),planter=overview(pot)),
        reserves=dict(seat=list(seat_xy),pot=list(pot_xy),seatBox=list(seat.bounds)),
        margins=margin,spurs=spurs,routes=core,rays=rays,terrain=survey_terrain(outer),
        negativeMargins=controls,blockedBlessingHits=blocker,blockedRoute=core_control)
    if nifs:
        result['nif']=nif_check(nifs,tree)
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--nif-dir',type=Path)
    cli.add_argument('--out',type=Path,default=HERE/'report.json')
    args=cli.parse_args()
    result=evaluate(args.nif_dir)
    args.out.write_text(json.dumps(result,indent=1,allow_nan=False,default=float)+'\n')
