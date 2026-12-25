"""Run from workshop root, passing the HomeThorn_Canal25 room folder as argument."""
import itertools,json,math,sys
from pathlib import Path
from hashlib import sha256
import numpy as np
import shapely as sh
from shapely.geometry import shape
folder=Path(sys.argv[1])
atlas=folder/'atlas'
district=Path('cities/thorn/blocks/district.json')
for f in [district,folder/'room.json',atlas/'city.json',atlas/'city0.bin',atlas/'city1.bin']:
    print(f.name,sha256(f.read_bytes()).hexdigest())
assert district.read_bytes()==district.with_name('blueprint.json').read_bytes()
D=json.loads(district.read_bytes())
A=json.loads((atlas/'city.json').read_bytes())
M=json.loads((folder/'room.json').read_bytes())
print('legacy exterior',M['exteriorPose'])
print('reserve roles',[r['role'] for r in M['reserves']])
print('walls',M['programme']['walls'])
plots=D['plots']
target=[n for n in plots if plots[n]['role']=='Canal25']
P={n:shape(r['footprint']) for n,r in plots.items()}
S={n:shape(r['footprint']) for n,r in D['spaces'].items()}
wall=shape(D['wall'])
def common(a,b):
    return sh.intersection(a.boundary,b.boundary,grid_size=1e-7)
for n in target:
    p=P[n]
    print(n,round(p.area,4),'m2','z',plots[n]['z'],'height',plots[n]['height'])
    print('edges',[(k,round(common(p,g).length,4)) for k,g in {**P,**S,'wall':wall}.items() if k!=n and common(p,g).length>.01])
    print('across',[(k,round(p.distance(g),4),plots[k]['z'],plots[k]['height']) for k,g in P.items() if k not in target and p.distance(g)<4])
print('sum area, remainder',round(sum(P[n].area for n in target),4),round(sum(P[n].area for n in target)-9.6*6.4,4))
for a,b,x in [('Canal25','Canal25Return1',-117),('Canal25Return1','Canal25Return2',-106)]:
    slope=sum(.061*abs(P[k].centroid.x-x)/plots[k]['height'] for k in [a,b])
    print('joint',x,'width at +3.4,+6.8,+7',np.round(slope*np.array([3.4,6.8,7]),5))
def rot(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def read(k):
    if k!='hulls':
        src=np.memmap(atlas/f'city{k}.bin',dtype='<f4',mode='r').reshape(-1,8)
    points=[]
    for model,x,y,z,a,role,*scale in A['layout']:
        piece=A['pieces'][model]
        if k=='hulls':
            cube=np.asarray(list(itertools.product([-.5,.5],repeat=3)))
            parts=[cube*box[3:6]@np.asarray(box[6:]).reshape(3,3).T+box[:3] for box in piece[k]]
        else:
            parts=[src[i//32:i//32+n,:3] for mat,i,n in piece[k]]
        if parts:points.append(np.concatenate(parts)*scale@rot(a).T+[x,y,z])
    return np.concatenate(points)
p=P['Canal25']
assert abs(p.convex_hull.area-p.area)<1e-6
mid=np.asarray(common(p,S['WestRim']).centroid.coords[0])
yaw=math.atan(.15)
R=rot(yaw)[:2,:2]
print('frontage midpoint and yaw',mid,yaw)
ring=np.asarray(sh.orient_polygons(p).exterior.coords)
edges=np.diff(ring,axis=0)
normals=edges[:,::-1]*[-1,1]/np.linalg.norm(edges,axis=1)[:,None]
print('edge midpoints in output order',((ring[:-1]+ring[1:])/2).round(3).tolist())
base=(ring[:-1]*normals).sum(axis=1)
slopes=(np.array(p.centroid.coords[0])@normals.T-base)*.061/plots['Canal25']['height']
def margins(xy,z):
    return xy@normals.T-base-np.maximum(z,0)[:,None]*slopes
V={k:read(k) for k in ['0','1','hulls']}
for k,v in V.items():print('local',k,len(v),'rows',v.min(0).round(5),v.max(0).round(5))
for dx,dy in [(0,.05),(.4,.6),(.65,2.25)]:
    origin=mid+R@[dx,dy+3.2]
    print('shift',dx,dy,'centre',origin.round(6))
    for k,v in V.items():
        m=margins(v[:,:2]@R.T+origin,v[:,2])
        print(k,'edge minima',m.min(0).round(5),'outside >0.1mm',sum(m.min(1)<-.0001))
    for level in [3.4,6.8]:
        c=np.array(list(itertools.product([-4.8,4.8],[-3.2,3.2])))
        print('nominal corners',level,margins(c@R.T+origin,np.full(4,level)).min(0).round(5))
    print('threshold to edge',round(dy-.383,4))
    if dy==2.25:
        for key,x,y,z,a in A['pieces'][M['shell']]['sockets']:
            if key in ('arrival','load'):print(key,(origin+R@[x,y]).round(5),7+z)
            if key=='daylight':
                normal=R@[math.sin(a),-math.cos(a)]
                proj=normals@normal
                m=margins(origin+R@[x,y],np.array([z]))[0]
                print('daylight',round(x,3),round(y,3),'to tapered perimeter',round(np.min(m[proj<0]/-proj[proj<0]),4))
        # Prospective stair in Return1. Keep west of bend at x=-111.267.
        # Coordinates measured from same host frontage midpoint and direction.
        def test(label,x1,x2,t1,t2,g):
            c=np.array(list(itertools.product([x1,x2],[t1,t2])))
            q=sh.MultiPoint(c@R.T+mid).convex_hull
            print(label,'inside',g.covers(q),'clearance',round(q.distance(g.boundary),5),'outside',round(q.difference(g).area,6),'bounds',np.round(q.bounds,4))
        test('stair',7.55,11.35,.25,7.05,P['Canal25Return1'])
        test('gallery',-.3,9.45,.25,1.85,p.union(P['Canal25Return1']))
        test('door landing',-.30,1.60,.25,2.25,p)
        print('two flights, 13 rises each, rise',round((7-D['spaces']['WestRim']['z'])/26,5),'total run per leg',12*.3)
