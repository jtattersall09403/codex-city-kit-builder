"""Check circulation after reserving object volumes. Never exports mock furniture.

From the site root, use python src/room_occupancy.py atlas/rooms --only Shopfloor
or a full survey with --mode collision --output checks.json. Optional
--states compares extra gate, seat and actor conditions. Original check
results stay in the report. An occupied result needs review for seated uses and movable gates.
No inference about actual game animation or final asset bounds.
"""
from pathlib import Path
from itertools import product
import argparse,hashlib,json,tempfile
import numpy as np
from headroom import HEIGHT,RADIUS
import clearance,roomcheck

CUBE=np.array(list(product([-.5,.5],repeat=3)))
FACES=np.array([[a,b,c] for a,b,c,d in [(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1),(0,1,3,2),(4,6,7,5)] for a,b,c in [(a,b,c),(c,d,a)]])

def claims(room,city):
    """Expand the exact reservation parser used by clearance and bearing."""
    markers,paths=roomcheck.programme(room,city)
    solids=[];boxes=[];actors=[]
    for slot in clearance.reservations(room):
        title=slot['id']+'/'+slot['role']
        if slot['kind']=='actor':
            actors.append(title)
            if not any(np.allclose(p,slot['position'][:3],rtol=0,atol=1.e-6) for p in markers.values()):
                markers[title]=slot['position'][:3]
            continue
        origin,half,R=clearance.box(slot)
        solids.append(((CUBE*(2*half))@R.T+origin)[FACES])
        boxes.append((title,half,origin,R))
    seen=intersections(markers,boxes)
    return dict(markers=markers,paths=paths,objects=[it[0] for it in boxes],actors=actors,
                conflicts=seen,solids=np.concatenate(solids).astype('f') if solids else np.zeros((0,3,3),'f'))

def intersections(markers,boxes):
    seen=[]
    for key,p in markers.items():
        for title,half,origin,R in boxes:
            v=(np.array(p)-origin)@R
            if v[2]>=half[2] or v[2]+HEIGHT<=-half[2]:continue
            horizontal=np.maximum(0,abs(v[:2])-half[:2])
            gap=float(np.linalg.norm(horizontal))-RADIUS
            if gap< -1.e-7:seen.append(dict(marker=key,object=title,bodyGap=round(gap,6)))
    return seen

def probe(data,tri,driver,shell,scale=4):
    mesh=np.ascontiguousarray(np.concatenate((tri,data['solids'])),dtype='f')
    scan=roomcheck.validate(mesh,driver,scale,data['markers'],data['paths'],shell)
    return dict(triangles=len(mesh),sha256=hashlib.sha256(mesh).hexdigest(),
                issues=scan['issues'],checks=sum(v['stations'] for v in scan.get('direct',{}).values()),
                reachable=sum(v['reached'] for v in scan.get('routes',{}).values()))

def scenario(room,city,settings):
    """Only explicit movable gates, short seated transitions and secondary actor starts."""
    from copy import deepcopy
    if not isinstance(settings,dict) or set(settings)-{'open','seats','secondary','scale'}:
        raise ValueError('Unknown scenario')
    if type(settings.get('scale',4)) is not int or settings.get('scale',4) not in (4,8):raise ValueError('Use the base or finer grid')
    data=claims(room,city)
    poses=deepcopy(data['markers'])
    paths=deepcopy(data['paths'])
    opened=settings.get('open',[])
    if not isinstance(opened,list) or len(opened)!=len(set(opened)):raise ValueError('Duplicate openings')
    for role in opened:
        if not role.endswith((' door',' gate',' wicket')) or sum(v.endswith('/'+role) for v in data['objects'])!=1:
            raise ValueError('Identify one reserved door, gate or wicket')
    # Preserve all original IDs and actor names. Opening removes only the
    # static blocking proxy, never a fixed piece of the actual wall.
    claims_left=[i for i,v in enumerate(data['objects']) if v.split('/',2)[-1] not in opened]
    data['solids']=data['solids'].reshape(-1,12,3,3)[claims_left].reshape(-1,3,3)
    data['objects']=[data['objects'][i] for i in claims_left]
    for key,p in settings.get('seats',{}).items():
        if key=='arrival' or key not in poses or len(p)!=3 or not np.isfinite(p).all():
            raise ValueError('Invalid seat approach')
        prev=poses[key]
        if (abs(p[2]-prev[2])>.08 or np.linalg.norm(np.subtract(p,prev))>1.35 or
            not any(c['marker']==key and 'seat' in c['object'].casefold() for c in data['conflicts'])):
            raise ValueError('Only approach a measured seat contact')
        for path in paths.values():
            for i in (0,-1):
                if np.allclose(path[i],prev,atol=.001,rtol=0):path[i]=p
        poses[key]=p
    secondary=settings.get('secondary')
    if secondary:
        if set(secondary)!={'origin','markers'} or secondary['origin'] not in poses:
            raise ValueError('Expected a measured secondary origin')
        actor_keys=secondary['markers']
        if secondary['origin'] in actor_keys:raise ValueError('Actor cannot define its own origin')
        if (not actor_keys or len(set(actor_keys))!=len(actor_keys) or
            any(k not in data['actors'] or k not in poses for k in actor_keys)):
            raise ValueError('Expected separate actor stations')
        start=poses[secondary['origin']]
        actors={k:poses.pop(k) for k in actor_keys}
        data['secondary']=dict(markers=dict(arrival=start,**actors),solids=data['solids'],
                              paths={k:[start,v] for k,v in actors.items()})
    witnesses={**poses,**(actors if secondary else {})}
    boxes=[]
    for slot in clearance.reservations(room):
        key=slot['id']+'/'+slot['role']
        if key in data['objects']:
            centre,half,axes=clearance.box(slot)
            boxes.append((key,half,centre,axes))
    data.update(paths=paths,markers=poses,conflicts=intersections(witnesses,boxes))
    return data

def replay(data,tri,driver,shell,scale=4):
    out=probe(data,tri,driver,shell,scale)
    if 'secondary' in data:
        out['secondary']=probe(data['secondary'],tri,driver,shell+'Actors',scale)
    return out

def run(root,only,modes,work,states=None):
    version,driver=roomcheck.recast(work)
    report=dict(schema=1,dimensions=[RADIUS,HEIGHT],kernel=version,rooms={})
    rooms=json.loads((root/'index.json').read_bytes())
    if states and set(states)-{v['shell'] for v in rooms.values()}:raise ValueError('unknown scenario shell')
    for name,r in rooms.items():
        key=r['shell']
        if only and key not in only:continue
        if key in report['rooms'] or key in ('','.','..') or Path(key).name!=key:raise ValueError(key)
        folder=root/key
        if json.loads((folder/'room.json').read_bytes())!=r:raise ValueError('stale room index '+key)
        atlas=folder/'atlas'
        if roomcheck.digest([atlas/f for f in ('city.json','city0.bin','city1.bin')])!=r['revision']:
            raise ValueError('stale geometry '+key)
        city=json.loads((atlas/'city.json').read_bytes())
        data=claims(r,city)
        row=report['rooms'][key]=dict(name=name,revision=r['revision'],slot=r['slot'],
            objects=data['objects'],actors=data['actors'],markers=len(data['markers']),
            conflicts=data['conflicts'],status='no object envelopes')
        if not data['objects']:continue
        row['streams']={m:probe(data,roomcheck.geometry(atlas,city,m),driver,key) for m in modes}
        occupied=bool(row['conflicts']) or any(v['issues'] for v in row['streams'].values())
        row['status']='review' if occupied else 'sampled routes clear'
        if states and key in states:
            config=states[key]
            alternate=scenario(r,city,config)
            row['scenario']=dict(settings=config,conflicts=alternate['conflicts'],streams={m:replay(alternate,roomcheck.geometry(atlas,city,m),
                driver,key,config.get('scale',4)) for m in modes})
    if only and set(only)-set(report['rooms']):raise ValueError('unknown shell')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--only',nargs='+')
    p.add_argument('--mode',nargs='+',choices=('render','collision'),default=['collision','render'])
    p.add_argument('--output',type=Path)
    p.add_argument('--states',type=Path,help='Optional additional occupancy scenarios keyed by shell')
    args=p.parse_args()
    with tempfile.TemporaryDirectory() as work:
        report=run(args.root,args.only,args.mode,Path(work),json.loads(args.states.read_text()) if args.states else None)
    if args.output:args.output.write_text(json.dumps(report,indent=1)+'\n')
    for key,v in report['rooms'].items():
        print(key,v['status'],len(v['objects']),'objects',v['markers'],'stations')
