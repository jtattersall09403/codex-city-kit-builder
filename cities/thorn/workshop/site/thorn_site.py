"""Build the Thorn survey in metres from the registered game pin. Run via tools/city.py."""
import json
import hashlib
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
    return dict(plan['roads'],Coldbrine=[3,source['road335'][3:44]])


def footprint(b):
    w,d=b['w']*1.6,b['d']*1.6
    edge=1.04 if b["style"]=="reed" else .96
    porch=2.30 if b['style'] in ('palace','temple','dres') else edge
    q=sh.box(-w-edge,-d-porch,w+edge,d+edge)
    if b['id'] in ('GuildGranary','Ulvarys'):
        q=q.union(sh.box(-4.37,d,4.37,d+2.30))
    return translate(rotate(q,b['a'],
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
    fort=plan['fort']
    x,y,r=fort['x'],fort['y'],fort['side']/2
    if r!=20 or fort['id']!='fort-thornmoth':raise ValueError('unsupported fort')
    pad=sh.box(x-r,y-r,x+r,y+r)
    if not land.covers(pad.buffer(2)):raise ValueError('fort on wet ground')
    for b in plan['buildings']:
        q=outlines[b['id']]
        if b.get('place')==fort['id']:
            if not pad.buffer(-2.5).covers(q):raise ValueError('fort edge',b['id'])
        elif pad.intersects(q):raise ValueError('fort overlap',b['id'])
    width,line=paths['Thornmoth']
    if line[:7]!=source['road346'][15:8:-1] or line[-1]!=paths['Salt Way'][1][0]:
        raise ValueError('track detached from road 346 or Salt Way')
    if not land.covers(sh.LineString(line).buffer(width/2+1.38)):
        raise ValueError('wet cartway')
    if not sh.LineString(line).covers(sh.LineString([(x-r,y),(x+r,y)])):
        raise ValueError('toll gates detached')
    for x,y in plan['paddies']:
        if not land.covers(sh.box(x-12,y-8,x+12,y+8)):raise ValueError('wet paddy',x,y)
    result=dict(fort=dict(id=fort['id'],pin=source['road346'][0],centre=[fort['x'],fort['y']],
                          dry_m2=pad.area,bank_m=pad.distance(land.boundary)),plots=len(outlines),roads=list(paths),gates=plan['gates'],
                paddyGroups=len(plan['paddies']),wallWetArea_m2=wall.difference(land).area,
                waterSource=source['water_sha256'],pin=source['anchor_units'],
                scope='XY only. No swept route, sea bed or vertical registration claim.')
    write('Review/parcels.json',result)
    return result


def ground(f,land,field):
    # Reconstruct the survey ground and retain the entire channel under the crossing.
    for poly in sh.get_parts(land.intersection(sh.box(-240,-262,190,110))):
        triangles=[]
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
                    triangles.append(vertices)
        if triangles:
            # Refine all panels uniformly to preserve shared edges at grade changes.
            v=np.array(triangles)
            for _ in range(2):
                a,b,c=v.transpose(1,0,2)
                u,vv,w=(a+b)*.5,(b+c)*.5,(c+a)*.5
                v=np.concatenate([np.stack(tr,axis=1) for tr in
                                  [(a,u,w),(u,b,vv),(w,vv,c),(u,vv,w)]])
            heights=field(v[:,:,0],v[:,:,1])
            for q,h in zip(v,heights):
                f.face('earth',np.column_stack([q,h]),uv=q)
        # Fitted conservative ground rectangles for offline collision tests.
        # In game, LAND carries this surface. Omit these survey hulls on transfer.
        for j in range(max(-262,int(y)),min(110,int(Y))):
            for row in sh.get_parts(poly.intersection(sh.box(-240,j,140,j+1))):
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
                f.face('splash',[(*a,field(*a)),(*b,field(*b)),(*b,-3.8),(*a,-3.8)])


def assemble(plan,source,land):
    import house,thorn_water,grainwall,lanes,fieldwork,high_gable,reedbank,marsh_tree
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
        if b['style'] in ('temple','palace'):
            high_gable.dress(lib,local(b['id'],b['x'],b['y'],b['z'],b['a']),b)
        if b['id'] in ('GuildGranary','Ulvarys'):
            house.warehouse(lib,local(b['id'],b['x'],b['y'],b['z'],b['a']),b['w'],b['d'],b['levels'])
    import watchboat,watchfort,moth_house,moth_yard
    for b in plan['buildings']:
        if b.get('place')==plan['fort']['id']:
            moth_house.dress(lib,local(b['id'],b['x'],b['y'],b['z'],b['a']),b)
    site=plan['fort']
    put=local(site['id'],site['x'],site['y'])
    watchfort.assemble(lib,put)
    watchboat.assemble(lib,put)
    moth_yard.assemble(lib,put)
    import precinct
    precinct.dress(lib,place,local,plan)
    grainwall.curtain(lib,place,plan['curtain'],plan['gates'])
    grainwall.crossing(lib,place,-8,40,-76)
    thorn_water.harbour(lib,local('Thorn wharf',*plan['quay']))
    for i,xy in enumerate(plan['paddies']):
        plot=local('Field'+str(i+1),*xy)
        thorn_water.paddy(lib,plot)
        fieldwork.dress(lib,plot,i)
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
    sys.path.insert(0,str(ROOT/'survey'))
    from terrain.grading import solve
    field=solve(plan,source,land,pinned=os.environ.get('THORN_LAND'))
    reedbank.install(lib,place,plan,land,field)
    marsh_tree.install(lib,place,plan,land,field)
    write('Review/grade.json',field.report)
    lib['Land']=lambda f:ground(f,land,field)
    place('Land',0,0,section='Survey')
    return lib,scene


def registration(root):
    """Keep the surveyed geometry, registration and source inputs together."""
    def digest(path):
        with path.open('rb') as stream:
            return hashlib.file_digest(stream,'sha256').hexdigest()
    paths=[root/key for key in ('survey/plan.json','survey/roads.json',
           'survey/terrain/coast.json','survey/terrain/source.json','survey/terrain/trial.json',
           'survey/terrain/grading.py','materials/index.json','Review/grade.json',
           'atlas/city.json','atlas/city0.bin','atlas/city1.bin')]
    # Include the actual site and both libraries. Camera-only work does not
    # invalidate geometry. Additional studies are independently versioned.
    for name,origin in sorted(load(root/'sources.json').items()):
        if name.endswith('.py') and (origin.startswith(('kits/core/','kits/blackwood/','kits/materials/','kits/thornmarsh/'))
                or name in ('thorn_site.py','precinct.py')) and name not in ('thorn_walks.py','thorn_lens.py','thorn_study.py'):
            paths.append(root/'src'/name)
    return {str(q.relative_to(root)):digest(q) for q in paths}


def verify_survey(root):
    old=load(root/'Review/registration.json')
    current=registration(root)
    stale=[k for k in sorted(set(old)|set(current)) if old.get(k)!=current.get(k)]
    if stale:raise ValueError('Rebuild survey. Changed inputs or packing',stale)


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
    write('survey/fleet.json',[dict(name=name) for name, *_ in __import__('thorn_water').BERTHS])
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
    write('Review/registration.json',registration(ROOT))
    print('Instanced triangles',counts,flush=True)


def main(task):
    os.environ.setdefault('KIT_PROFILE','game')
    if task in ('build','interiors') and not os.environ.get('RECAST') and not (ROOT.parent/'scratch/recast/Recast').is_dir():
        raise SystemExit('Set RECAST to the recastnavigation checkout or use survey for the exterior alone.')
    p,s,land=inputs()
    print(check_plan(p,s,land))
    if task in ('survey','build'):survey(p,s,land)
    if task in ('interiors','review'):verify_survey(ROOT)
    if task in ('interiors','build'):
        from thorn_rooms import generate
        generate(p['buildings'],ROOT,walk=True,workers=int(os.environ.get('ROOM_WORKERS','1')))
        write('atlas/rooms/survey.json',load('Review/registration.json'))
    if task=='review':
        import work,thorn_walks
        if load('atlas/rooms/survey.json')!=load('Review/registration.json'):
            raise ValueError('Interior and exterior surveys differ. Rebuild interiors.')
        work.publish(ROOT)
        if not thorn_walks.check(ROOT):raise SystemExit('Inspect Review/thorn-walks.json')
        import through,stock_count
        write('Review/stock-count.json',stock_count.measure(ROOT))
        if not through.measure(ROOT):raise SystemExit('Inspect Review/through.json')


if __name__=='__main__':
    main(sys.argv[1])
