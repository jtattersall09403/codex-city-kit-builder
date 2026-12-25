"""Riana constrained placement hypotheses. Run at workshop root with Shapely 2.2.
No room generation, scene writes or score. Arguments: optional game checkout.
"""
from pathlib import Path
from hashlib import sha256
import json, sys
import shapely as sh
from shapely.affinity import rotate, translate, scale
from shapely.geometry import shape

def read(path):
    data=path.read_bytes()
    print(sha256(data).hexdigest(),path)
    return json.loads(data)

root=Path('cities/thorn')
indoor=root/'research/Physical/L1-01/Indoor'
D=read(root/'blocks/district.json')
R=D['plots']['Riana']
assert R['z']==19.2 and R['height']==8 and R['style']=='dres' and not R['joins']
assert 'Riana' not in D['composition']['merchantTrial']['setbackRectangles']
A=next(v for v in read(root/'authority/assignments.json')['records'] if v['id']=='Riana')
assert all(A[x] is None for x in ('owner','operator','occupants')) and not A['services']
N=read(root/'integration/native-inventory.json')
assert {i['id'] for i in N['references'] if i['target']['host']=='Riana'}=={'legacy.riana.records-chest','legacy.riana.private-container'}
assert any(i['host']=='Riana' and i['intendedRoom']=='HomeThorn_Riana' and not i['nativePairs'] for i in N['portals'])
assert any(i['host']=='Riana' and i['fixture']=='DresReadingCounter-1' for i in N['measuredFixedSurfaces'])
desk=read(indoor/'DresCounter/Riana-room.json')
shelf=read(indoor/'DresLedgerShelf/contact-20261221/rooms/index.json')['HomeThorn_Riana']
controls=[read(indoor/p) for p in ('DresCounter/occupied.json','DresLedgerShelf/contact-20261221/rooms/occupied.json')]
stations=set()
for c in controls:
    assert len(c['HomeThorn_Ulvarys']['stations'])==15 and len(c['HomeThorn_Riana']['stations'])==9
    stations.update(c['HomeThorn_Riana']['stations'])
assert len(stations)==10
for file in ('kits/blackwood/shopfloor.py','kits/thornmarsh/house.py','kits/thornmarsh/thorn_rooms.py','cities/thorn/blocks/massing.py'):
    print(sha256(Path(file).read_bytes()).hexdigest(),file)
source=Path('kits/blackwood/shopfloor.py').read_text()
for constant in ("d=0.25;run=9*d;end=4.119","'foot',-.646,-1.006,0,pi/2","'landing',3.301,0,1.7","'loft',-.646,1.006,3.4,-pi/2"):
    assert constant in source
if len(sys.argv)>1:
    g=Path(sys.argv[1])
    db=g/'newworld/story/data/db'
    for name,seq in (('place_give',11),('place_give',12),('place_note','look'),('building_style',None)):
        path=db/(name+'.jsonl')
        lines=path.read_bytes()
        field='seq' if name=='place_give' else 'aspect_id'
        rows=[json.loads(s) for s in lines.splitlines() if b'"thorn"' in s]
        row,=[v for v in rows if v.get('place_id')=='thorn' and v.get(field)==seq]
        assert ('Conclave of the One' if name=='place_give' else 'Conclave of Riana') in str(row)
        print(name,seq,sha256(json.dumps(row,sort_keys=True).encode()).hexdigest())
    card=(g/'story/design/quests/lines/house-cardruhn.md').read_text()
    assert 'arcane enchanter of the Conclave of the One in Thorn' in card
    questfiles=sorted((g/'story/design/quests').rglob('*.md'))
    assert questfiles
    import re
    refs=[str(p.relative_to(g)) for p in questfiles if re.search(rb'\briana\b',p.read_bytes(),re.I)]
    print('quest markdown checked',len(questfiles),'direct Riana mentions',refs)
    assert not refs

foot=shape(R['footprint'])
north=foot.boundary.intersection(shape(D['spaces']['Hearing']['footprint']).boundary)
assert abs(north.length-8.57103311439562)<1e-6
ex,ny=north.centroid.coords[0]
def local(g):
    return translate(scale(g,-1,-1,origin=(0,0)),ex,ny)
outer=local(foot)
hearing=local(shape(D['spaces']['Hearing']['footprint']))
assert outer.bounds[1]==0 and abs(outer.bounds[3]-8.3)<1e-6
def inside(height,m):
    # Keep the existing homothetic proxy, plus a conservative 50 mm at north.
    k=1-height*.061/8
    g=scale(outer,k,k,origin='centroid').buffer(-m,join_style='mitre')
    return g.intersection(sh.box(-10,g.bounds[1]+.05,10,10))
def pack(obj):
    bs=[v['bounds'] for v in obj['measurements']['assembled'].values()]
    return (sh.box(min(v[0][0] for v in bs), min(v[0][1] for v in bs),
                   max(v[1][0] for v in bs), max(v[1][1] for v in bs)),
            max(v[1][2] for v in bs)+obj['pose'][2])
def xf(g,x,t,degrees):
    return translate(rotate(g,degrees,origin=(0,0)),x,t)
def box(x,t,w,d):
    return sh.box(x-w/2,t-d/2,x+w/2,t+d/2)

reserves={v['role']:v for v in shelf['reserves']}
counter=desk['fixedFurnishings'][0]
ledger=shelf['fixedFurnishings'][0]
assert counter['fulfills'][0]==reserves['reading desk']
dmesh,dz=pack(counter)
smesh,sz=pack(ledger)
half=.458
assert all(v['extent']==[2*half,2*half,1.846] for v in shelf['reserves'] if v['role'].endswith('access'))
door=.45
load=door+.103
threshold=box(0,door-.035,1.747,.696)
assert outer.covers(threshold)
print('EN origin',ex,ny,'threshold north t',round(threshold.bounds[1],4),'door t',load,'arrival t',door+1.172)
assert hearing.covers(sh.box(-.75,load-2.25,.75,0))
print('Hearing outside test band',load-2.25,'to 0, width 1.5')
assert .05-.035-.696/2 < 0
# Assumed closed leaf 1.48 m x .084 m, centreline hinge at x=-.74.
# Test a hypothetical inward 45 degree sweep vs the arrival centre.
rad=1.48
swing=sh.LineString([(-rad/2,load),(-rad/2+rad/2**.5,load+rad/2**.5)]).buffer(.042)
arrival=box(0,door+1.172,.916,.916)
assert swing.intersects(arrival)
print('45 degree hypothetical inward swing overlaps arrival box m2',round(swing.intersection(arrival).area,5))
# Existing caps only, bounded at upper and lower north wall, not full shutters.
for z,hw in ((3.4,1.1305),(6.8,.9735)):
    active=inside(z,.50)
    line=active.intersection(sh.LineString([(-10,active.bounds[1]),(10,active.bounds[1])]))
    front=[(-2.4-.9735,-2.4+.9735),(-hw,hw),(2.4-.9735,2.4+.9735)]
    gaps=[front[0][0]-line.bounds[0],front[1][0]-front[0][1],front[2][0]-front[1][1],line.bounds[2]-front[2][1]]
    assert min(gaps)>0
    print('cap intervals at z',z,'left/joints/right margins',list(map(lambda g: round(g,4),gaps)))
assert not threshold.intersects(sh.box(-10,-1,10,.05))
landing=[(-.646,-1.006,0),(0,-1.006,.085),(2.25,-1.006,1.615),
         (3.301,-1.006,1.7),(3.301,0,1.7),(3.301,1.006,1.7),
         (2.25,1.006,1.785),(0,1.006,3.315),(-.646,1.006,3.4)]
# Conservative planning allowances, not back-calculated mesh bounds.
stair=sh.box(-.125,-2.18,4.16,2.18)
def occupied(name,x,t):
    obj=reserves[name]
    w,d,h=obj['extent']
    return (box(x,t,w,d),obj['position'][2]+h)

def test(case,X,T,angle,sx,st,sa,m,verbose):
    def localstep(u,v,h):
        return ((X-v,T+u,h) if angle==90 else (X+u,T+v,h))
    path=[localstep(*a) for a in landing]
    foot,top=path[0][:2],path[-1][:2]
    bridge=xf(stair,X,T,angle)
    desk_x=-2.609 if case=='D' else -2.30
    dx=1.24
    chest_x=2.958 if case=='D' else (2.875 if case=='C2' else 2.30)
    counter_t=dx+counter['pose'][1]-reserves['reading desk']['position'][1]
    sx_user=sx+(.760 if sa==90 else -.760)
    points={
        'arrival':(0,door+1.172),'centre':(0,2.48),
        'reader access':(desk_x,dx+1.21),'counter reading edge access':(desk_x,counter_t+.884),
        'visitor access':(chest_x,1.18+1.09),'trial ledger shelf access':(sx_user,st),
        'foot0':foot,'landing0':top,'loft':(0,1.46),'archive access':(-2.30,1.26+1.095)}
    assert set(points)==stations
    lower={'desk':(xf(dmesh,desk_x,counter_t,180),dz),'shelf':(xf(smesh,sx,st,sa),sz),
           'records chest':occupied('records chest',chest_x,1.18)}
    upper={'private container':occupied('private container',-2.30,1.26)}
    db,dh=occupied('reading desk',desk_x,dx)
    assert db.covers(lower['desk'][0])
    obstructions=[lower,upper]
    core=inside(6.8,m)
    margin=lambda allowed,g: (allowed.boundary.distance(g) if allowed.covers(g) else -g.difference(allowed).area)
    measurements={'stair envelope at full 6.8':margin(core,bridge),
                  'desk prior reserve':margin(inside(dh,m),db)}
    for j,items in enumerate(obstructions):
        for label,(g,h) in items.items():
            measurements[label]=margin(inside(h,m),g)
            measurements[label+' vs stair']=g.distance(bridge)
            for label2,(other,_) in items.items():
                if label2!=label:measurements[label+' vs '+label2]=g.distance(other)
    # Door interaction path through the assumed open bore only.
    approach=sh.box(-half,load-2.25-half,half,door+1.172+half)
    measurements['open door vs frame']=.70-half
    for label,(g,_) in lower.items():measurements['open door vs '+label]=approach.distance(g)
    routes=[
        ['arrival','centre'],['centre',(desk_x,2.48),'reader access','counter reading edge access'],
        ['centre',(chest_x,2.48),'visitor access'],
        ['centre',(foot[0],2.48),'foot0'],['centre',(sx_user,2.48),'trial ledger shelf access'],
        ['landing0',(top[0],2.48),(0,2.48),'loft'],
        ['loft',(0,2.355),'archive access']]
    if case=='D':
        routes[4]=['centre',(-1.665,2.48),(-1.665,3.45),(sx_user,3.45),'trial ledger shelf access']
    seen=set()
    sweeps={}
    # Clearance of the route turning across the mid landing, screened against
    # nominal core, divider and rails. Individual risers, headroom and guards
    # still require mesh tests. Include above-floor approach and return.
    walk=sh.LineString([(x,t) for x,t,z in path]).buffer(half,cap_style='square',join_style='mitre')
    mechanisms=[sh.box(-.125,-.120,2.365,.120),
                sh.box(-.09,1.90,4.16,2.18),sh.box(-.09,-2.18,4.16,-1.90)]
    measurements['rise full shell']=margin(inside(5.255,m),walk)
    measurements['rise turn rear']=4.119-3.301-half
    for label,(g,_) in lower.items():measurements['rise vs '+label]=walk.distance(g)
    for label,(g,_) in upper.items():measurements['rise vs '+label]=walk.distance(g)
    for i,obstacle in enumerate(mechanisms):
        measurements['rise divider/rail '+str(i)]=walk.distance(xf(obstacle,X,T,angle))
    details=[]
    for i,route in enumerate(routes):
        j=int(i>=5)
        seen.update(x for x in route if isinstance(x,str))
        a=[points.get(x,x) for x in route]
        # All segments axis-aligned. Include endpoint squares even at reversals.
        sweep=sh.union_all([sh.box(min(x,u)-half,min(t,v)-half,max(x,u)+half,max(t,v)+half)
                           for (x,t),(u,v) in zip(a,a[1:])])
        sweeps[i]=sweep
        allowed=inside(5.255 if j else 1.878,m)
        checks={'wall':margin(allowed,sweep),'stair':sweep.distance(bridge)}
        for label,(g,h) in obstructions[j].items():checks[label]=sweep.distance(g)
        nearest=min(checks,key=checks.get)
        measurements['route '+str(i)]=checks[nearest]
        details.append((i,[tuple(round(v,4) for v in pt) for pt in a],nearest,round(checks[nearest],4)))
    assert seen==stations
    simultaneous=sweeps[4].intersects(box(*foot,2*half,2*half))
    assert simultaneous == (case not in ('C','C2','D'))
    exposure=sweeps[4].intersection(box(*foot,2*half,2*half)).area
    busy={}
    conflicts={}
    for role in ['reader access','counter reading edge access','visitor access','trial ledger shelf access']:
        zone=box(*points[role],2*half,2*half)
        if zone.intersects(sweeps[3]):busy[role]=round(zone.intersection(sweeps[3]).area,5)
        if role!='trial ledger shelf access' and zone.intersects(sweeps[4]):conflicts[role]=round(zone.intersection(sweeps[4]).area,5)
    if case in ('C2','D'):assert not busy
    if case=='D':
        assert not conflicts
        print('D shelf route margin to both desk users',round(min(sweeps[4].distance(box(*points[k],2*half,2*half)) for k in ['reader access','counter reading edge access']),5))
        print('D visitor route overlap if stair foot occupied',round(sweeps[2].intersection(box(*foot,2*half,2*half)).area,5))
        print('D stair route margin to occupied visitor',round(sweeps[3].distance(box(*points['visitor access'],2*half,2*half)),5))
        print('D unallocated upper m2 after conservative stair rectangle, before any furniture',round(inside(3.4,m).difference(bridge).area,4))
    if verbose:
        print('actors blocking approach to shelf',conflicts)
        print('actors blocking approach to stair',busy)
        print('shelf approach vs occupied stair foot overlap m2',round(exposure,5))
        print('case',case,'wall',m,'operator origin/t/rotation',X,T,angle,'stair projection',tuple(round(v,4) for v in bridge.bounds))
        if case=='D':
            print('floor path checks at half-width .458 m')
            for row in details:print(row)
            print('route rise0',[(round(x,4),round(y,4),z) for x,y,z in path])
        print('selected margin m', {k:round(v,5) for k,v in measurements.items() if k in ('stair envelope at full 6.8','desk prior reserve','shelf','records chest','private container','rise turn rear','rise divider/rail 0','rise divider/rail 1','rise divider/rail 2')})
    if min(measurements.values())<=0:
        print(case,'m',m,'failed containment (negative outside area m²) or touch/overlap (zero)',{k:round(v,5) for k,v in measurements.items() if v<=0})
    return min(measurements.values())>0
assert not test('first A',-.20,3.35,90,3.40,4.40,-90,.50,False)
for params in [('A',-.06,3.285,90,3.40,4.40,-90),('B',-.90,5.25,0,-2.40,5.25,90),('C',.90,3.285,90,-2.63,4.15,90),('C2',.90,3.285,90,-2.63,4.15,90),('D',.998,3.31,90,-2.63,4.15,90)]:
    for m in (.38,.50):
        ok=test(*params,m,m==.50)
        print('screen',params[0],m,ok)
        assert ok
