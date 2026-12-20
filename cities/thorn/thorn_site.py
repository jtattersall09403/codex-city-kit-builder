"""Build the Thorn survey in metres from the registered game pin. Run via tools/city.py."""
import json
import os
import sys
from math import pi, sin, cos
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate
from shapely.geometry import shape

ROOT = Path.cwd()
read = lambda path: Path(path).read_text(encoding='utf8')
def load(path):
    return json.loads(read(path))
def write(path,data):
    Path(path).write_text(json.dumps(data,indent=1,allow_nan=False)+'\n')


def inputs():
    plan=load('survey/plan.json')
    source=load('survey/terrain/source.json')
    coast=load('survey/terrain/coast.json')
    if source['anchor_units']!=coast['anchor_units']:raise ValueError('terrain anchor mismatch')
    return plan,source,shape(coast['land'])


def routes(plan,source):
    # Keep the original wet endpoint on the survey. Stop paving at the dry landing.
    return dict(plan['roads'],Coldbrine=[3,source['road335'][3:26]])


def footprint(b):
    w,d=b['w']*1.6,b['d']*1.6
    edge=1.04 if b["style"]=="reed" else .96
    porch=2.30 if b['style'] in ('palace','temple','dres') else edge
    return translate(rotate(sh.box(-w-edge,-d-porch,w+edge,d+edge),b['a'],
                            origin=(0,0),use_radians=True),b['x'],b['y'])


def check_plan(plan,source,land):
    outlines={}
    paths=routes(plan,source)
    road=sh.union_all([sh.LineString(pts).buffer(w*.5+1.38) for w,pts in paths.values()])
    wall=sh.LinearRing(plan['curtain']).buffer(1.3)
    if len(set(plan['gates'].values()))!=len(plan['gates']):raise ValueError('gate alias')
    for b in plan['buildings']:
        q=footprint(b)
        k=b['id']
        if k in outlines:raise ValueError('duplicate',k)
        if not land.covers(q):raise ValueError('shore',k)
        if q.intersects(road):raise ValueError('road',k)
        if q.intersects(wall):raise ValueError('wall',k)
        for name,other in outlines.items():
            if q.intersects(other):raise ValueError('plots',k,name)
        outlines[k]=q
    for x,y in plan['paddies']:
        if not land.covers(sh.box(x-12,y-8,x+12,y+8)):raise ValueError('wet paddy',x,y)
    result=dict(plots=len(outlines),roads=list(paths),gates=plan['gates'],
                paddyGroups=len(plan['paddies']),wallWetArea_m2=wall.difference(land).area,
                waterSource=source['water_sha256'],pin=source['anchor_units'],
                scope='XY only. No swept route, sea bed or vertical registration claim.')
    write('Review/parcels.json',result)
    return result


def ground(f,land):
    # Contour model for review. Preserve exact XY and keep the waterfront visible.
    for poly in sh.get_parts(land.intersection(sh.box(-240,-262,190,110))):
        if poly.area<.05:continue
        # Clip to survey tiles before meshing. Keep the work independent of the
        # chosen triangle diagonals, even underneath the middle of a large parcel.
        x,y,X,Y=poly.bounds
        for i in range(int(x//12),int(X//12)+1):
            for j in range(int(y//12),int(Y//12)+1):
                q=poly.intersection(sh.box(12*i,12*j,12*i+12,12*j+12))
                if q.area<.001:continue
                for t in sh.get_parts(sh.constrained_delaunay_triangles(q)):
                    if t.area<.00001:continue
                    vertices=list(sh.orient_polygons(t).exterior.coords)[:3]
                    f.face('earth',[(a,b,-.028) for a,b in vertices],uv=vertices)
        # Fitted conservative ground rectangles for offline collision tests.
        # In game, LAND carries this surface. Omit these survey hulls on transfer.
        for j in range(max(-236,int(y)),min(56,int(Y))):
            for row in sh.get_parts(poly.intersection(sh.box(-206,j,140,j+1))):
                if row.area<.001:continue
                a,b,A,B=row.bounds
                rect=sh.box(a+.001,j+.001,A-.001,j+.999)
                if A-a>.03 and row.covers(rect):
                    f.hit((a+A)/2,j+.5,-.528,A-a,1.,1.)
                else:
                    # Shoreline rows can have partial cells, islands and holes.
                    from math import ceil, floor
                    cols=np.arange(floor(a*2),ceil(A*2))*.5
                    good=sh.covers(row,sh.box(cols,j,cols+.5,j+1))
                    edges=np.flatnonzero(np.diff(np.r_[False,good,False])).reshape(-1,2)
                    for start,end in edges:
                        f.hit(cols[start]+.25*(end-start),j+.5,-.528,.5*(end-start),1.,1.)
        for ring in [poly.exterior,*poly.interiors]:
            for a,b in zip(ring.coords,list(ring.coords)[1:]):
                f.face('splash',[(*a,-.028),(*b,-.028),(*b,-3.8),(*a,-3.8)])


def assemble(plan,source,land):
    import house,thorn_water,grainwall,lanes
    lib={}
    scene=[]
    def place(key,x,y,z=0,a=0,section='Centre'):
        scene.append([key,float(x),float(y),float(z),float(a),section,1,1,1])
    def local(owner,x,y,z=0,a=0):
        def put(key,u,v,h=0,yaw=0,section=None):
            place(key,x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,z+h,a+yaw,section or owner)
        return put
    for b in plan['buildings']:
        house.assemble(lib,local(b['id'],b['x'],b['y'],b['z'],b['a']),b['style'],b['w'],b['d'],b['levels'])
    grainwall.curtain(lib,place,plan['curtain'],plan['gates'])
    grainwall.crossing(lib,place,-8,40,-76)
    thorn_water.harbour(lib,local('Thorn wharf',*plan['quay']))
    for i,xy in enumerate(plan['paddies']):
        thorn_water.paddy(lib,local('Field'+str(i+1),*xy))
    thorn_water.hist(lib,local('Field Hist',*plan['hist']))
    lib['GrainSale']=grainwall.sale
    for name,(x,y,turn) in plan['stations'].items():
        place('GrainSale',x,y,0,turn*pi/2,name)
    paths=routes(plan,source)
    roads={k:[[x,y,0.] for x,y in pts] for k,(w,pts) in paths.items()}
    def grade(x,y):
        pts=sh.points(x,y)
        md=np.minimum.reduce([sh.distance(pts,sh.LineString(line))-w/2 for w,line in paths.values()])
        return md,np.zeros_like(md)
    lanes.install(lib,place,roads,lambda k:paths[k][0],grade,sh.box(-8,-80,40,-72),
                  detailed=lambda x,y:False)
    lib['Land']=lambda f:ground(f,land)
    place('Land',0,0,section='Survey')
    return lib,scene


def survey(plan,source,land):
    import roomkit
    lib,scene=assemble(plan,source,land)
    print('Packing',len(scene),'references',len(lib),'definitions',flush=True)
    import tempfile
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        stage=Path(tmp)
        model,counts=roomkit.bake(stage,lib,scene,load('materials/index.json'),interior=False)
        for name in ('burial.json','atlas/city0.bin','atlas/city1.bin','atlas/city.json'):
            (stage/name).replace(ROOT/name)
    write('survey/catalogue.json',model['pieces'])
    write('atlas/views.json',load('survey/views.json'))
    write('survey/roads.json',routes(plan,source))
    write('survey/layout.json',scene)
    write('survey/claims.json',plan['claims'])
    rows={}
    for k,part in model['pieces'].items():
        uses=[p[5] for p in scene if p[0]==k]
        rows[k]=dict(occurrences=len(uses),users=sorted(set(uses)),hulls=len(part['hulls']),
                     triangles=[sum(t[2]//3 for t in part[i]) for i in ('0','1')])
    if set(lib)!=set(rows):raise ValueError('unused stock',set(lib)-set(rows))
    write('Review/inventory.json',dict(triangles=counts,placements=len(scene),pieces=rows))
    print('Instanced triangles',counts,flush=True)


def main(task):
    os.environ.setdefault('KIT_PROFILE','game')
    p,s,land=inputs()
    print(check_plan(p,s,land))
    if task in ('survey','build'):survey(p,s,land)
    if task in ('interiors','build'):
        from thorn_rooms import generate
        generate(p['buildings'],ROOT,walk=bool(os.environ.get('RECAST')),workers=int(os.environ.get('ROOM_WORKERS','1')))
    if task=='review':
        import work
        work.publish(ROOT)


if __name__=='__main__':
    main(sys.argv[1])
