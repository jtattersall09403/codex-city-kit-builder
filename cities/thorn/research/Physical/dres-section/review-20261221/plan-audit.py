"""Read-only Thorn plan screen. Run from workshop root with its pinned requirements."""
from pathlib import Path
from hashlib import sha256, sha1
import math, sys, json, itertools
from collections import Counter
import numpy as np
import shapely as sh
from shapely.geometry import shape
from shapely.affinity import rotate
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
root=Path('cities/thorn').resolve()
sys.path[:0]=[str(root),str(root/'blocks')]
from terrain.revision.relief import Relief
from district import CITY,ISLAND,BRIDGE
import massing
def data(file):
    return json.loads((root/file).read_bytes())
D=data('blocks/district.json')
P={b['id']:b for b in data('plan.json')['buildings']}
C=D['composition']
assert (root/'blocks/district.json').read_bytes()==(root/'blocks/blueprint.json').read_bytes()
im=(root/'concepts/overview.png').read_bytes()
assert sha256(im).hexdigest()==C['reference']['sha256']=='bd4af5a04994cadda92fc991abfbcf04f7515ff9fadc53df4ace2af876db5f39'
assert sha1(f'blob {len(im)}\0'.encode()+im).hexdigest()==C['reference']['gitBlob']=='09c9da059e08bb101722ef9d52effb0b3e96e0f4'
for f in ('concepts/overview.png','blocks/district.json','blocks/blueprint.json','blocks/massing.png','blocks/massing.py','blocks/district.py','terrain/revision/relief.py','terrain/trial.json','plan.json','research/Physical/L1-01/Indoor/DresLedgerShelf/compact/Riana-room.json'):
    print(f,sha256((root/f).read_bytes()).hexdigest())
plots,spaces=({n:shape(v['footprint']) for n,v in D[k].items()} for k in ('plots','spaces'))
ground=[*plots.values(),*spaces.values(),shape(D['wall'])]
urban=sh.union_all(ground)
domain=sh.union_all([CITY,ISLAND,BRIDGE])
print('ground area, residual, beyond, overlap, m²',urban.area,domain.difference(urban).area,urban.difference(domain).area,sum(g.area for g in ground)-urban.area)
assert domain.symmetric_difference(urban).area<1e-5
assert abs(sum(g.area for g in ground)-urban.area)<1e-5
roles={v['role'] for v in D['plots'].values()}-{'GatePier'}
city_ids={name for name in P if not name.startswith('Moth')}
print('city roles retained, missing, additional',len(roles & city_ids),sorted(city_ids-roles),sorted(roles-city_ids))
fit=Counter()
for name in sorted(roles & city_ids):
    old=P[name]
    a,b,x,y=1.6*old['w'],1.6*old['d'],old['x'],old['y']
    plate=rotate(sh.box(x-a,y-b,x+a,y+b),old['a'],use_radians=True)
    foot=sh.union_all([plots[k] for k,row in D['plots'].items() if row['role']==name])
    fit['full' if foot.covers(plate) else 'partial' if plate.intersection(foot).area>1e-6 else 'none']+=1
print('compact plan plate coverage by current role including returns',fit)
r=Relief()
print('trial pinned?',r.info['pinned'])
def extrema(foot):
    # Clip each of both triangulations to the footprint. Linear extrema occur at the resulting vertices.
    x1,y1,x2,y2=foot.bounds
    ii, jj=np.meshgrid(np.where((r.east[:-1]<=x2)&(r.east[1:]>=x1))[0],np.where((r.north[:-1]>=y1)&(r.north[1:]<=y2))[0])
    ii=ii.ravel()[:,None]+[0,1,1,0]
    jj=jj.ravel()[:,None]+[0,0,1,1]
    xyz=np.stack([r.east[ii],r.north[jj],r.z[jj,ii]/70],axis=-1)
    results=[]
    for cut in (((0,1,2),(2,3,0)),((0,1,3),(1,2,3))):
        tri=xyz[:,cut,:].reshape(-1,3,3)
        clip=sh.intersection(sh.polygons(tri[:,:,:2]),foot)
        assert abs(sh.area(clip).sum()-foot.area)<1e-6
        xy,ix=sh.get_coordinates(clip,return_index=True)
        plane=tri.copy()
        plane[:,:,2]=1
        coef=np.linalg.solve(plane,tri[:,:,2,None])[:,:,0]
        z=(np.c_[xy,np.ones(len(ix))]*coef[ix]).sum(axis=1)
        results.append((float(z.min()),float(z.max())))
    return min(v[0] for v in results),max(v[1] for v in results)
def heights(name,foot,z):
    low,high=extrema(foot)
    print(f'{name:20} {foot.area:7.2f} {z:6.3f} {low:7.3f} {high:7.3f} {z-high:+7.3f} {z-low:+7.3f}')
    return low,high
print('parcel area, datum, min ground, max ground, min datum-ground, max datum-ground (m², m)')
classes=Counter()
for name,foot in plots.items():
    z=D['plots'][name]['z']
    lo,hi=heights(name,foot,z)
    classes['terrain above datum throughout' if lo>z+.001 else 'terrain below throughout' if hi<z-.001 else 'partial exceedance' if hi>z+.001 else 'touches']+=1
print('plot grade screening at 1 mm tolerance',classes)
for name in ['Hearing','Market','CourtEast','StepsEast','ShrineCourt','WestRim','WestPost','WaterGate','Bridge','Arrival','FortRoad']:
    heights(name,spaces[name],D['spaces'][name]['z'])
for name,foot,z in [('fort',shape(C['fort']['footprint']),C['fort']['datum']),('hall',shape(C['waterfrontHall']['footprint']),2.4),('stele',shape(C['marketStele']['footprint']),2.4),('deck',shape(D['waterfront']['deck']),2.4),('curtain top',shape(D['wall']),9.34)]:
    heights(name,foot,z)
print('plot, legacy style, nominal width/depth, parcel, max inscribed diameter ±.002m, plan overlap at original pose, declared matching-z frontage except ClaimsStair')
for name,foot in plots.items():
    row=D['plots'][name]
    if row['style']!='dres' or name!=row['role']:continue
    old=P[name]
    a,b,x,y=1.6*old['w'],1.6*old['d'],old['x'],old['y']
    plate=rotate(sh.box(x-a,y-b,x+a,y+b),old['a'],use_radians=True)
    dia=sh.maximum_inscribed_circle(foot,tolerance=.001).length*2
    edges=[]
    for key,s in spaces.items():
        if key=='ClaimsStair' or D['spaces'][key]['z']!=row['z']:continue
        contact=sh.intersection(foot.boundary,s.boundary,grid_size=.000001)
        if contact.length>.001:edges.append(f'{key} {contact.length:.2f}')
    print(f"{name:14} {old['style']:5} {2*a:4.1f} {2*b:4.1f} {foot.area:7.2f} {dia:7.3f} {plate.intersection(foot).area:6.2f} {', '.join(edges) or '—'}")
# Canal25 inset test, aligned parallel with WestRim, local +Y into parcel.
p=plots['Canal25']
edge=sh.intersection(p.boundary,spaces['WestRim'].boundary,grid_size=.000001)
x,y=edge.centroid.coords[0]
angle=math.atan(.15)
for w,d in ((9.6,6.4),(10.2,7.0)):
    pose=rotate(sh.box(x-w/2,y+.05,x+w/2,y+.05+d),angle,origin=(x,y),use_radians=True)
    print('Canal25 proxy',w,d,'origin',pose.centroid,'yaw_rad',angle,'margin',pose.distance(p.boundary),'excess m²',pose.difference(p).area,'remainder m²',p.difference(pose).area)
    assert p.covers(pose)
print('Canal25 actual party and curtain edge lengths',plots['Canal25'].intersection(plots['Canal25Return1']).length,plots['Canal25'].intersection(shape(D['wall'])).length)
print('Riana room datum and clearance obligations')
room=data('research/Physical/L1-01/Indoor/DresLedgerShelf/compact/Riana-room.json')
print('leaf, exterior leaf, controls',room['transform'],room['exteriorPose'],list(room['checks']))
for name in ['Canal25','Riana']:
    for key,space in spaces.items():
        seg=sh.intersection(plots[name].boundary,space.boundary,grid_size=.000001)
        if seg.length>.01:
            print(name,key,round(seg.length,3),'parcel, declared space z',D['plots'][name]['z'],D['spaces'][key]['z'],'midpoint',seg.centroid,'ground',round(float(r(*seg.centroid.coords[0])),4))
print('fort gate ground vs massing road top +1.99 m',float(r(*C['fort']['east'])))
# Rebuild proxy in memory, record just the marker stone and its 12 planted trees.
stele=[]
oldrect=massing.rect
oldtree=massing.tree
def marked(*a,**kw):
    if '554e40' in a:stele.append(len(massing.faces))
    oldrect(*a,**kw)
    if '554e40' in a:stele.append(len(massing.faces))
def trees(*a,**kw):
    oldtree(*a,**kw)
    if 2<=len(stele)<14:stele.append(len(massing.faces))
massing.rect=marked
massing.tree=trees
massing.build(D)
assert len(stele)==14
geom=np.asarray(massing.faces,dtype='f')
scene=EmbreeScene()
mesh=TriangleMesh(scene,geom)
target=EmbreeScene()
isolated=TriangleMesh(target,geom[stele[0]:stele[-1]])
print('proxy faces, stele stone, planting',len(geom),stele[1]-stele[0],stele[-1]-stele[1])
def projection(k):
    forward=np.array([k,1.,-.79])
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1])
    right/=np.linalg.norm(right)
    up=np.cross(right,forward)
    centre=np.array([-53,-94,11])
    def xy(pt):
        return np.array([1170,730])+2340/270*((np.asarray(pt)-centre)@np.array([right,-up]).T)
    st=xy([*C['marketStele']['centre'],10.3])
    rise=xy([-61,-98.5,2.575])
    if k==-.32:
        for item in C['palace']['tiers']+C['palace']['pylons']+C['shrine']['crowns']:
            g=shape(item['footprint'])
            v=sh.get_coordinates(g)
            pts=xy(np.c_[v,np.full(len(v),item['floor'])])*1800/2340
            print('projected span px',item.get('name',item.get('host')),np.round(np.ptp(pts[:,0]),2))

    verts=xy(geom[stele[0]:stele[-1]].reshape(-1,3))
    x,y=np.floor(verts.min(0)).astype(int)
    X,Y=np.ceil(verts.max(0)).astype(int)
    yy,xx=np.mgrid[y:Y+1,x:X+1]
    origin=centre-400*forward+270/2340*((xx.ravel()[:,None]-1170)*right+(730-yy.ravel()[:,None])*up)
    dirs=np.tile(forward,(len(origin),1)).astype('f')
    hit=scene.run(origin.astype('f'),dirs,output=1)['primID']
    solo=target.run(origin.astype('f'),dirs,output=1)['primID']
    print(f'view x={k:+.2f} marker top, first rise (px at 1800 wide)',np.round(st*1800/2340,1),np.round(rise*1800/2340,1),'dx',round((st[0]-rise[0])*1800/2340,1),'visible/isolated pixels at 2340 wide: stone',sum((hit>=stele[0])&(hit<stele[1])),sum((solo>=0)&(solo<stele[1]-stele[0])),'with planting',sum((hit>=stele[0])&(hit<stele[-1])),sum(solo>=0))
for k in [-.32,0,.2,.4]:projection(k)
# Optional generated atlas witnesses. Convexity makes testing every transformed vertex
# against all half spaces sufficient to certify containment, even for long edges.
def matrix(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def read_room(folder):
    print('atlas',folder.name)
    atlas=folder/'atlas'
    source=json.loads((atlas/'city.json').read_bytes())
    name=folder.name.removeprefix('HomeThorn_')
    p=plots[name]
    assert name in ('Canal25','Riana') and abs(p.convex_hull.area-p.area)<1e-6
    side='WestRim' if name=='Canal25' else 'Hearing'
    yaw=math.atan(.15) if name=='Canal25' else math.pi
    centre=sh.intersection(p.boundary,spaces[side].boundary,grid_size=.000001).centroid.coords[0]
    localdepth=P[name]['d']*1.6
    shift=np.asarray(centre)+(matrix(yaw)@[0,localdepth+.05,0])[:2]
    ring=np.asarray(sh.orient_polygons(p).exterior.coords)
    edges=np.diff(ring,axis=0)
    normals=edges[:,::-1]*[-1,1]/np.linalg.norm(edges,axis=1)[:,None]
    for f in ('city.json','city0.bin','city1.bin'):
        print(f,sha256((atlas/f).read_bytes()).hexdigest())
    for k in ('0','1','collision'):
        if k!='collision':src=np.memmap(atlas/f'city{k}.bin',dtype='<f4',mode='r').reshape(-1,8)
        points=[]
        for model,x,y,z,a,role,*scale in source['layout']:
            piece=source['pieces'][model]
            if k=='collision':
                cube=np.asarray(list(itertools.product([-.5,.5],repeat=3)))
                parts=[cube*box[3:6]@np.asarray(box[6:]).reshape(3,3).T+box[:3] for box in piece['hulls']]
            else:parts=[src[i//32:i//32+n,:3] for mat,i,n in piece[k]]
            if parts:points.append(np.concatenate(parts)*scale@matrix(a).T+[x,y,z])
        vertices=np.concatenate(points)
        xy=(vertices@matrix(yaw).T)[:,:2]+shift
        support=xy@normals.T-(ring[:-1]*normals).sum(axis=1)
        print(name,k,'vertices',len(vertices),'local min/max',vertices.min(0).round(5),vertices.max(0).round(5),'minimum edge margins m',support.min(0).round(5),'outside >0.1 mm',int((support.min(1)<-.0001).sum()))
for folder in sys.argv[1:]:read_room(Path(folder))
