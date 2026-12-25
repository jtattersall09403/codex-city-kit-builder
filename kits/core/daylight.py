"""Build window handoff from packed glazing and room sockets. No game records created.

Coordinates are local metres unless labelled. The cell survey and exterior
anchor are distinct. Study renders never supply TES5 radius, fade or FormIDs.
"""
import argparse, hashlib, json, math, os, tempfile
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

def read(path):
    return json.loads(Path(path).read_text())

def frame(a):
    c,s=math.cos(a), math.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])

def vector(p):
    return np.round(p,6).tolist()

def glass(atlas, *, exterior=False):
    """Read just the pane shapes. Glaze also occurs on water and plumbing."""
    city=read(atlas/'city.json')
    raw=np.memmap(atlas/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
    shapes={}
    for key,part in city['pieces'].items():
        if key in ('Water','WallFont'):continue
        for m,i,n in part['0']:
            # Amber also occurs on gables, spouts and ornaments. Admit
            # window stock only where the host supplies a light datum.
            if m=='amber':
                role='light' if exterior else 'daylight'
                if not any(s[0]==role for s in part.get('sockets',())):continue
            elif m!='quarry' and not (m=='glaze' and (exterior or key.endswith('Cabin'))):continue
            shapes.setdefault(key,{})[m]=raw[i//32:i//32+n,:3].copy()
    return city,shapes

def wings(atlas):
    path=Path(atlas).parent/'survey/blocks.json'
    return sorted((w['name'], sorted(w['hosts'])) for w in read(path)['wings']) if path.exists() else []

def exterior_signature(atlas):
    city,shapes=glass(Path(atlas),exterior=True)
    h=hashlib.sha256(json.dumps(wings(atlas)).encode())
    for k in sorted(shapes):
        for m,v in sorted(shapes[k].items()):
            h.update((k+'/'+m).encode());h.update(v.tobytes())
    for k in sorted(shapes):
        h.update(json.dumps([s for s in city['pieces'][k].get('sockets',()) if s[0]=='screen']).encode())
    for row in city['layout']:
        if row[0] in shapes or row[0] in ('Leaf','Hatch'):
            h.update(json.dumps(row,separators=(',',':')).encode())
    return h.hexdigest()

def components(points):
    """Connected glass triangles across normal and UV seams."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    xyz,ix=np.unique(points,axis=0,return_inverse=True)
    a=ix.ravel();b=np.roll(a.reshape(-1,3),1,axis=1).ravel()
    matrix=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(xyz),)*2)
    count,labels=connected_components(matrix,directed=False)
    for j in range(count):
        yield xyz[labels==j].astype(float)

def lead_strip(xyz):
    """Recognise the two five-point sections of a game quarry lead."""
    # quarries._leads uses a 13 mm rolled strip. Its diagonal bounding
    # box can span most of the window. Use distances in the cut itself,
    # including a margin for the glass finish on either end.
    if len(xyz)!=10:return False
    distance=np.linalg.norm(xyz[:,None]-xyz,axis=2)
    ends=distance[0]<.016
    if ends.sum()!=5:return False
    return all(.010<distance[group][:,group].max()<.016 for group in (ends,~ends))

def plates(shapes):
    result={}
    for key,pieces in shapes.items():
        panes=[]
        for m,v in pieces.items():
            for xyz in components(v):
                low,high=xyz.min(0),xyz.max(0)
                if np.sort(high-low)[1]<.084:continue
                if m=='quarry' and lead_strip(xyz):continue
                panes.append(dict(material=m,center=vector((low+high)/2),extent=vector(high-low)))
        # An unwelded face sheet lying on a larger pane is the same opening.
        def within(a,b):
            return all(abs(u-v)<=(q-p)/2+.003 for u,v,p,q in zip(a['center'],b['center'],a['extent'],b['extent']))
        panes=[a for a in panes if not any(b is not a and np.prod(b['extent'])>np.prod(a['extent']) and within(a,b) for b in panes)]
        if panes:result[key]=sorted(panes,key=lambda r:r['center'])
    return result

def placed(city,parts):
    for key,x,y,z,a,owner,*scale in city['layout']:
        for j,p in enumerate(parts.get(key,[])):
            screen=[s for s in city['pieces'][key].get('sockets',()) if s[0]=='screen' and math.dist(s[1:4],p['center'])<.06]
            facing=a+(screen[0][4] if screen else 0.)
            yield dict(piece=key,pane=j,host=owner,center=vector(frame(a)@(np.array(p['center'])*scale)+[x,y,z]),
                       yaw=facing,material=p['material'],extent=vector(np.array(p['extent'])*scale))

def anchors(city):
    for k,x,y,z,a,group,*scale in city['layout']:
        for j,(role,u,v,h,b) in enumerate(city['pieces'][k].get('sockets',())):
            if role not in ('daylight','well'):continue
            point=frame(a)@(np.array([u,v,h])*scale)+[x,y,z]
            yield k,j,role,point,a+b

def transform(room):
    # A load door in the cell faces the entering actor, opposite the street leaf.
    x,y,z,a=room['exteriorPose'];u,v,h,b=room['transform']
    rot=frame(a+math.pi-b)
    return rot,np.array([x,y,z])-rot@[u,v,h]

def nearest(point,panes):
    return min(((math.dist(point,q['center']),i) for i,q in enumerate(panes)), default=(math.inf,None))

def extra_screens(room,inside):
    # Survey woven screens already present in the shipped geometry. A group
    # receives one diffuse source. No assumption of an open flue or a sky view.
    if room.get('operator')!='reedrooms':return
    high=[q for q in inside if q['extent'][2]<.15 and q['center'][2]>5.]
    for j,q in enumerate(high):
        yield q['piece'],j,'roof-screen',np.array(q['center'])-[0,0,.4],0.
    for j,side in enumerate((-1,1)):
        bank=[q for q in inside if q['extent'][0]<.07 and q['center'][0]*side>1. and q['extent'][2]<.38]
        if len(bank)==4:
            yield bank[0]['piece'],j,'reed-screen',np.mean([q['center'] for q in bank],0)-[side*.25,0,0],side*math.pi/2

def record(room,atlas,outside,shared=()):
    city,shapes=glass(atlas)
    local=plates(shapes)
    inside=list(placed(city,local))
    rot,offset=transform(room)
    host=room['slot'].rsplit('/',1)[0]
    hosts={host,*room.get('galleryHosts',[])}
    hosts.update(name for name,owners in shared if host in owners)
    options=[q for q in outside if q['host'] in hosts]
    entries=[]
    for key,j,role,p,a in (*anchors(city),*extra_screens(room,inside)):
        # Do not infer orientation from the socket yaw for ship windows.
        # Their local +Y points outboard on some parts and along the hull on others.
        normal=frame(a)[:,1]
        dist,i=nearest(p,inside)
        pane=None
        if dist<.72 and role!='well':
            pane=inside[i]
            if room.get('operator')=='hold':
                normal=np.array([-math.copysign(1,p[0]),0.,0.])
            if role=='roof-screen':normal=np.array([0.,0.,-1.])
        marker=f"{room['slot']}/{key}/{role}/{j}/"+",".join(str(round(float(u)*1000)) for u in p)
        row=dict(id=marker,role=role,piece=key,position=vector(p),localSU=vector(p*70),
                 state='review-well' if role=='well' else 'missing-pane',emit=False)
        if role=='daylight':row['socketIndex']=j
        if pane:
            # The left and right panes of a casement/paired light share an axis.
            depth=np.dot(p-np.array(pane['center']),normal)
            axis=p-depth*normal
            projected=rot@axis+offset
            outward=-rot@normal
            ext=[]
            for other in options:
                delta=np.array(other['center'])-projected
                dep=delta@outward
                lateral=np.linalg.norm(delta-dep*outward)
                if abs(dep)>.55 or lateral>.77:continue
                if other['piece']!='Cabin' and (frame(other['yaw'])[:,1]@outward)>-.96:continue
                if other['piece'].startswith('Dormer') or other['piece'].endswith('entry'):continue
                ext.append(dict(**other,depthM=round(float(dep),4),offAxisM=round(float(lateral),4)))
            state='paired' if len(ext)==1 or (len(ext)==2 and ext[0]['piece']==ext[1]['piece'] and ext[0]['piece'] in ('Casement','Paired')) else ('ambiguous' if ext else 'check-exterior')
            if depth<.035 or depth>.68:state='check-facing'
            if role!='daylight':state='review-screen'
            row.update(state=state,pane=pane,axis=vector(axis),inward=vector(normal),
                       intoRoom=vector(p+normal*1.3-[0,0,.51] if role!='roof-screen' else p+normal*1.3),
                       projectedSurveyM=vector(projected),surveyOutward=vector(outward),
                       exteriorCandidates=ext,standOffM=round(float(depth),5))
        entries.append(row)
    if len({p['id'] for p in entries})!=len(entries):raise ValueError((room['shell'],'duplicate opening'))
    return dict(shell=room['shell'],slot=room['slot'],revision=room['revision'],pieces=local,
                openings=entries,cellPolicy='inspect-openings' if entries else 'fixtures-only',
                previewLights=len(room.get('lights',[])))

def decide(result,decisions):
    """Attach reviewed light instructions to unpaired openings. Geometry states stay as surveyed.

    A key is the opening id without its millimetre tail. `at` repeats the reviewed
    local position, so an opening that moved more than 25 mm needs a fresh review.
    """
    rows={p['id'].rsplit('/',1)[0]:p for room in result.values() for p in room['openings']}
    for key,note in decisions.items():
        if (key not in rows or rows[key]['state']=='paired' or set(note)!={'decision','light','basis','at'}
                or note['decision'] not in ('disabled','diffuse','fixture','shaft') or not all(isinstance(note[k],str) and note[k] for k in ('light','basis'))
                or math.dist(note['at'],rows[key]['position'])>.025):
            raise ValueError(('stale or invalid daylight decision',key))
        rows[key]['decision']={k:note[k] for k in ('decision','light','basis')}
    open_=[k for k,p in rows.items() if p['state']!='paired' and 'decision' not in p]
    return dict(decided=dict(Counter(p['decision']['decision'] for p in rows.values() if 'decision' in p)),undecided=len(open_))

def generate(atlas,rooms,decisions=None):
    city,shapes=glass(atlas,exterior=True);local=plates(shapes)
    outside=list(placed(city,local))
    shared=wings(atlas)
    jobs=read(rooms/'index.json')
    result={}
    for job in jobs.values():
        shell=job['shell']
        if shell in result:raise ValueError('duplicate destination '+shell)
        result[shell]=record(job,rooms/shell/'atlas',outside,shared)
    stats=Counter(p['state'] for room in result.values() for p in room['openings'])
    review=decide(result,decisions) if decisions is not None else {}
    return dict(schema=1,exteriorSignature=exterior_signature(atlas),pieces=local,
                instructions=[
                 'Coordinates use metres in local interior space, localSU uses 70 Skyrim units per metre. Apply the cell placement once.',
                 'Match by slot, piece and socket. The face normal points into the room. Projected survey points are door-relative correspondence estimates only.',
                 'Paired means geometrically aligned. Check reveals, party walls, weather, obstructions and light overlap in game before enabling. Hold all other states for manual resolution.',
                 'Window glass needs its own tested emittance material and a separate fixture-linked LIGH. Use a cell template and a deliberate day/night controller. Never copy renderer watts or place a lamp per pane automatically.',
                 'Keep roof vents diffuse and verify well connections before adding any shaft. No sky source in sealed holds. See docs/daylight-skyrim.md.'],
                totals=dict(rooms=len(result),openings=sum(stats.values()),states=dict(stats),**review),rooms=result)

def save(path,payload):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as f:
        json.dump(payload,f,allow_nan=False,indent=1);f.write('\n')
    os.replace(f.name,path)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--atlas',type=Path,default=Path('atlas'))
    cli.add_argument('--rooms',type=Path,default=Path('atlas/rooms'))
    cli.add_argument('--output',type=Path,default=Path('survey/daylight.json'))
    cli.add_argument('--decisions',type=Path,default=Path('plans/daylight-decisions.json'),help='reviewed instructions keyed by opening id')
    args=cli.parse_args()
    report=generate(args.atlas,args.rooms,read(args.decisions) if args.decisions.is_file() else None)
    save(args.output,report);print(report['totals'])
