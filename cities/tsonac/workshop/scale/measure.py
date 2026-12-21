"""Compare unchanged camera correspondences to measured Tsonac size and access controls."""
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq
from shapely.geometry import MultiPoint, Point, LineString, box, shape
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1]
sys.path[:0] = [str(HERE.parent/f) for f in ('roots','intake')]
import tsonac_intake as intake
import survey as roots

# Native pixels, left and right edges of the lowest tread, two standing figures
# [x, top, foot], and a hand-picked skyline envelope [left, top, right].
MARKS = {
    'Discovery': ([736,1044], [[786,423,454],[912,446,478]], [746,219,1044]),
    'East': ([605,905], [[617,473,505],[637,481,515]], [637,251,930]),
    'North': ([647,980], [[699,438,475],[985,405,432]], [653,194,964]),
    'South': ([622,946], [[592,445,475],[804,485,518]], [650,247,952]),
    'West': ([606,896], [[708,422,451],[789,453,487]], [588,202,893]),
}
ADULT = 1.83
EYE = 1.65
RINGS = (6.,6.9,8.,9.)
KEYS = ('Hist','Xanmeer','Door','WestWay','ThornCauseway','Forge','Crane','Quay','Minders','Market')
SQUARE = '05-Hist-Square'


def read(name):
    return intake.read(SITE/name)


def rounded(x):
    return np.round(np.asarray(x,dtype=float),2).tolist()


def rays(camera,size):
    eye,aim,lens = camera
    d = np.subtract(aim,eye,dtype=float)
    d /= np.linalg.norm(d)
    right = np.array([d[1],-d[0],0])
    right /= np.linalg.norm(right)
    f = size[0]*lens/36
    return np.array(eye),np.array([right,-np.cross(right,d),d]),f


def pixels(camera,size,points):
    eye,basis,f = rays(camera,size)
    q = (np.asarray(points)-eye)@basis.T
    if (q[:,2]<=0).any():
        raise ValueError('Outside camera half-space')
    return np.array(size)/2+q[:,:2]/q[:,2,None]*f


def ray_plane(camera,size,pixel,axis,value):
    eye,basis,f = rays(camera,size)
    dx,dy = (np.array(pixel)-np.array(size)/2)/f
    ray = np.array([dx,dy,1])@basis
    t = (value-eye[axis])/ray[axis]
    if t<=0:
        raise ValueError('Plane behind camera')
    return eye+t*ray


def ring(camera,size,radius,n=256):
    angle = np.arange(n)*2*np.pi/n
    pts = np.column_stack((radius*np.cos(angle),radius*np.sin(angle),np.full(n,roots.Z)))
    return pixels(camera,size,pts)


def gauge(camera,size,figure):
    x,top,bottom = figure
    pos = ray_plane(camera,size,[x,bottom],2,roots.Z)
    def rise(h):
        return intake.project(camera,pos+[0,0,h],size)
    def scale(height):
        implied = brentq(lambda h:bottom-rise(h)[1]-height,.01,5.)
        return ADULT/implied
    height = bottom-top
    return dict(mark=figure,clearOfRing=np.linalg.norm(pos[:2]).item()>6.9,footXY=rounded(pos[:2]),onSquare=roots.SQUARE.covers(Point(pos[:2])),
                head=rounded(rise(ADULT)),eye=rounded(rise(EYE)),
                projectedPx=round(bottom-rise(ADULT)[1],2),similarityScale=round(scale(height),3),
                scaleRange=sorted(round(scale(height+i),3) for i in (-3,3)))


def plot_hull(camera,size,plot):
    corners = list(shape(plot['footprint']).exterior.coords)
    corners = [[x,y,plot['z']+h] for x,y in corners for h in (0,plot['height'])]
    return MultiPoint(pixels(camera,size,corners)).convex_hull


def occupied(radius,root):
    """Reuse the stock proxy, planter, seat, prayer setback and active public stations."""
    v = root['metres']
    seat = box(*root['reserves']['seatBox'])
    plant = roots.circle(root['reserves']['pot'],v['plant'])
    centre = roots.circle([0,0],radius)
    prayer = np.array(root['spurs']['prayer']['origin'])+[0,v['outer']-radius]
    access = np.array(root['spurs']['seat']['origin'])
    contents = [centre,plant,seat]
    floor = roots.SQUARE.difference(unary_union(contents))
    spurs = {}
    for k,q in [('prayer',prayer),('seat',access)]:
        end = q+[0,-2*roots.R]
        spurs[k] = bool(floor.covers(LineString([q,end]).buffer(roots.R))
                        and floor.buffer(-1).covers(Point(end)))
    routes = roots.connect(contents+[roots.circle(p,roots.R) for p in (prayer,access)])
    return dict(radiusM=radius,rootSpareMM=round((radius-3*v['going']-v['root'])*1000,1),
                uses=spurs,routeCheck=routes['connected'],blocked=routes['blocked'],
                targets=routes['targets'],coreM2=round(routes['area_m2'],2))


def aerial(key,camera,size,plan,trial,tree):
    edges,figures,canopy = MARKS[key]
    obs = plan['observations'][key]
    marks = {k:dict(seen=obs[k],projected=trial['controls'][k]['predicted']) for k in KEYS if k in obs}
    hist = marks['Hist']
    for point in marks.values():
        point['relativeX'] = [round(point[k][0]-hist[k][0],1) for k in ('seen','projected')]
    widths = [round(float(np.ptp(ring(camera,size,r)[:,0])),1) for r in RINGS]
    target = edges[1]-edges[0]
    radius = brentq(lambda r:np.ptp(ring(camera,size,r)[:,0])-target,3,16)
    near = pixels(camera,size,tree.reshape(-1,3)+plan['points']['Hist'])
    envelope = [near[:,0].min(),near[:,1].min(),near[:,0].max()]
    forge = plot_hull(camera,size,roots.D['plots']['Forge'])
    point = Point(obs['Forge'])
    # Test a no-change alternate reading: full projected workshop volume instead of doorway.
    upper = np.add(plan['points']['Forge'],[0,0,roots.D['plots']['Forge']['height']])
    top = intake.project(camera,upper,size)
    tests = [gauge(camera,size,fig) for fig in figures]
    adjacent = {k:plot_hull(camera,size,roots.D['plots'][k]) for k in ('MasonEast','GamMeeshHouse')}
    # Keep the adjacent plots as separate silhouettes. They cannot certify the forge location.
    for g in tests:
        g['usable'] = g['onSquare'] and g['clearOfRing']
    return dict(size=size,marks=marks,figures=tests,ringSpan=edges,diametersPx=widths,
                radiusForSpanM=round(radius,2),
                figureScaledRadiusM=rounded([radius*g['similarityScale'] for g in tests]),
                canopyMark=canopy,proxyEnvelope=rounded(envelope),
                forgeHull=rounded(forge.exterior.coords),forgeVerticalTop=rounded(top),
                forgeDoorErrorPx=trial['controls']['Forge']['residualPx'],
                forgeHullGapPx=round(forge.distance(point),1),
                adjacent={k:dict(hull=rounded(h.exterior.coords),gap=round(h.distance(point),1)) for k,h in adjacent.items()},
                forgeFacing='front' if camera[0][1]<plan['points']['Forge'][1] else 'rear')


def eye_case(camera,size,plan,tree):
    # Portal and Minders thresholds are compared at the current paving height.
    result = {}
    for name in ('Door','Xanmeer','Minders','Forge'):
        pt = np.array(plan['points'][name])
        if (pt-camera[0]) @ np.subtract(camera[1],camera[0])<=0:
            result[name] = dict(inside=False,behind=True)
            continue
        foot,eye,head = pixels(camera,size,pt+np.array([[0,0,0],[0,0,EYE],[0,0,ADULT]]))
        end = pt if name=='Xanmeer' else pt+[0,0,EYE]
        result[name] = dict(foot=rounded(foot),eye=rounded(eye),head=rounded(head),
                            inside=bool(((foot>=0)&(foot<size)).all()),
                            proxyHits={k:roots.ray(t+plan['points']['Hist'],camera[0],end)
                                       for k,t in tree.items()})
    trace = ring(camera,size,6.9)
    return dict(pose=camera,controls=result,ringLeft=round(trace[:,0].min(),1))


def walking(views,dims,plan,tree):
    def target(camera,size,p):
        pts = np.array([p,np.add(p,[0,0,EYE]),np.add(p,[0,0,ADULT]),np.add(p,[0,0,2.33])])
        q = pixels(camera,size,pts)
        return dict(spanPx=round(q[0,1]-q[2,1],2),heightControlPx=round(q[0,1]-q[3,1],2),
                    fullyFramed=bool(((q>=0)&(q<size)).all()),footEyeHead=rounded(q[:3]))
    results = {}
    for key,art in [('ThornCauseway','01-Thorn-Causeway'),('WestWay','02-Tselan-West-Way'),
                    ('MasonsLane','06-Masons-Lane')]:
        origin = views[key][0]
        z = roots.D['spaces'][key]['z']
        if not math.isclose(origin[2]-z,EYE):
            raise ValueError('Invalid ordinary eye')
        where = plan['points'][key] if key in plan['points'] else [4,18,z]
        results[key] = dict(target=where,size=dims[art],controls=target(views[key],dims[art],where))
    a,b,_ = views['ThornCauseway']
    wide = [a,b,20]
    results['ThornWide'] = dict(pose=wide,target=plan['points']['ThornCauseway'],
        controls=target(wide,dims['01-Thorn-Causeway'],plan['points']['ThornCauseway']))
    eye = views['HistSquare'][0]
    pt = plan['points']['Forge']
    aim = np.add(pt,[0,0,EYE]).tolist()
    camera = [eye,aim,24]
    results['ForgeTurn'] = dict(pose=camera,size=dims[SQUARE],target=pt,
        controls=target(camera,dims[SQUARE],pt),
        proxyHits={k:roots.ray(t+plan['points']['Hist'],eye,aim) for k,t in tree.items()})
    return results


def make():
    plan,views = read('plan.json'),read('views.json')
    root = read('workshop/roots/report.json')
    dims = intake.sources(SITE)
    intake.check_allocation(plan,roots.D)
    reports = intake.measurements(plan,views,dims)
    tree = roots.stock('ThornHist',roots.thorn_water._hist)[0]
    if abs(roots.radius(tree['near']).max()-root['metres']['crown'])>1e-5:
        raise ValueError('Changed Hist gauge')
    air = {k:aerial(k,views[k],dims[k],plan,reports[k],tree['near']) for k in MARKS}
    # Keep the high gate's ground northing, then intersect the painted south ray.
    gate = plan['points']['WestWay']
    hit = ray_plane(views['South'],dims['South'],plan['observations']['South']['WestWay'],1,gate[1])
    # Fixed ordinary eye, two framing choices. No moved streets or threshold heights.
    eye = views['HistSquare'][0]
    if not math.isclose(eye[2]-roots.Z,EYE):
        raise ValueError('Changed eye height')
    cameras = {'Original':views['HistSquare'],'Wide':[eye,[-12,-10.65,10.57],18.35]}
    paths = ['views.json','plan.json','blocks/district.json','workshop/roots/report.json',
             'workshop/intake/references.json','workshop/roots/survey.py','workshop/intake/tsonac_intake.py']
    return dict(inputs={p:sha256((SITE/p).read_bytes()).hexdigest() for p in paths},
        adultM=ADULT,eyeM=EYE,space=[occupied(r,root) for r in RINGS],
        aerial=air,southGateHypothesis=rounded(hit),walking=walking(views,dims,plan,tree),
        civic={k:eye_case(c,dims[SQUARE],plan,tree) for k,c in cameras.items()})


if __name__=='__main__':
    data = make()
    (HERE/'report.json').write_text(json.dumps(data,indent=1,allow_nan=False)+'\n')
