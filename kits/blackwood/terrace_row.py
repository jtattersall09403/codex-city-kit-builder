"""Builders for a complete terrace row, in plan coordinates or on surveyed hosts."""
from dataclasses import replace
from math import hypot
from pathlib import Path
import json
import numpy as np
import shapely as sh
from fabric import frame
from terraceband import divide,Bay,link,GRADE

variants={}

def row(A,plots,knots,*,pitch=.27,wall=8.341,retaining=True,gallery=False,datum=GRADE):
    """Origin at the left rear of the houses, street on negative Y.
    Each plot has a name, a width (three or four 3.2 m bays) and an
    optional style and chimney. Knots are *global within the row*.
    gallery=True opens a casement above each entry. A plot may override
    gallery individually. Supply a continuous deck along that street face.
    datum is the rear paving height relative to the threshold in metres.
    Supply flat paving separately at that level beneath the public passage.
    Set retaining=False when the axes match existing wall stock.
    """
    from terrace_parts import parapet
    from compose import house
    names=[p['name'] for p in plots]
    if len(set(names))!=len(names) or any(not isinstance(n,str) or not n or '/' in n for n in names):
        raise ValueError('each plot requires a unique name')
    if any(set(p)-{'name','width','chimney','style','gallery'} or p['width'] not in (3,4) or
           type(p['width'])!=int or type(p.get('chimney',True))!=bool or
           type(p.get('gallery',False))!=bool for p in plots):
        raise ValueError('expected name, width, optional style, chimney and gallery')
    if type(gallery)!=bool:raise ValueError('gallery must be boolean')
    if type(retaining)!=bool:raise ValueError('retaining must be boolean')
    bays=list(divide([3.2*p['width'] for p in plots],knots,pitch=pitch,wall=wall,datum=datum))
    if retaining:
        # A very short landing chord cannot take a complete terrace pier.
        if any(hypot(c-a,d-b)<1.94 for (a,b),(c,d)in zip(knots,knots[1:])):
            raise ValueError('extend the short end course or supply the wall separately')
        parapet(A,[(x,y,wall)for x,y in knots],ivy=False)
    out=[]
    for t,b in zip(plots,bays):
        n=t['width'];chimney=t.get('chimney',True)
        if chimney:b=replace(b,flue=(n*(1.6-1.012),-1.089))
        root=A.child([b.start+b.width/2,-1.6,0,0],t['name'])
        house(root,bays=[n,1],levels=2,neighbours=(0 if b.edgeL else 2,0 if b.edgeR else 2),
              style=t.get('style',('brick','plaster')),blank=[1,3],chimney=chimney,court=b,
              balcony=[(n//2,1)] if t.get('gallery',gallery) else [])
        variants[b.key]=b.build
        root(b.key,-b.width/2,1.6)
        out.append(b)
    return out

def measure(homes,trace,pitch,datum=GRADE):
    """Ordered hosts and *unscaled* output of terrace.parapet(trace=...)."""
    house=homes[0];R=frame(house['yaw'])
    width=[h['bays'][0]*3.2 for h in homes];L=sum(width)
    origin=house['centre']+R@[-width[0]/2,1.6,0]
    start=0
    for h,w in zip(homes,width):
        local=(h['centre']-origin)@R
        if h['levels']!=2 or h['bays'][1]!=1 or not np.allclose(local,[start+w*.5,-1.6,0],rtol=0,atol=.0001) or abs(h['yaw']-house['yaw'])>.0001:
            raise ValueError('expected a joined two-storey row one bay deep')
        start+=w
    points=[]
    for x,y,z,a,Lchord in trace:
        p=[(np.array([x,y,z])+frame(a)@[j*Lchord/2,0,0]-origin)@R for j in (-1,1)]
        if points and np.linalg.norm(p[0]-points[-1])>.0001:raise ValueError('disconnected retaining run')
        if not points:points.append(p[0])
        points.append(p[1])
    if not points or np.ptp(np.array(points)[:,2])>.001:raise ValueError('missing or stepped retaining run')
    line=sh.LineString([p[:2] for p in points]).simplify(.00001)
    cut=line.intersection(sh.box(0,0,L,20))
    if cut.geom_type!='LineString' or cut.is_empty:raise ValueError('no continuous bearing')
    return [replace(b,flue=(b.width*.168,-1.089))for b in
            divide(width,tuple(cut.coords),wall=float(points[0][-1]),pitch=pitch,datum=datum)],origin,R

def install(lib,at,homes,retaining,plan,obstacles):
    """Fit all full-width bands first. A shared edge may touch its neighbour."""
    bands={}
    for p in plan:
        if p.get('band'):bands.setdefault(p['band'],[]).append(p)
    hosts={h['name']:h for h in homes}
    results=[]
    for name,spec in bands.items():
        row=[hosts[p['house']] for p in spec]
        if len({p['pitch'] for p in spec})>1 or any(p['bays']!=[0,h['bays'][0]] for p,h in zip(spec,row)):
            raise ValueError((name,'inconsistent pitch or partial slot'))
        first=min(p['chords'][0] for p in spec);last=max(p['chords'][1]for p in spec)
        chords={i for p in spec for i in range(p['chords'][0],p['chords'][1]+1)}
        if first<0 or last>=len(retaining) or len(chords)!=last-first+1:raise ValueError((name,'missing seat'))
        if len({p.get('datum',GRADE) for p in spec})!=1:raise ValueError((name,'stepped rear lane'))
        bays,start,R=measure(row,retaining[first:last+1],spec[0]['pitch'],spec[0].get('datum',GRADE))
        for b,h,p in zip(bays,row,spec):
            origin=start+R@[b.start,0,0];a=h['yaw']
            def world(u,v,z=0):return (origin+R@[u,v,z]).tolist()
            pg=sh.Polygon([world(x,y)[:2]for x,y in b.poly().exterior.coords])
            for other,q in obstacles.items():
                if h['name']!=other and pg.intersection(q).area>1e-6:
                    raise ValueError((h['name'],'conflict with',other))
            obstacles[b.key]=pg
            lib[b.key]=b.build
            at(*origin[:2],a,h['name'],origin[2])(b.key)
            results.append(dict(key=b.key,**p,origin=origin.tolist(),yaw=a,coverage=pg.area,front=b.width,
                back=sh.LineString(b.knots).length,depths=[b.y(0),b.y(b.width)],footprint=list(pg.exterior.coords)[:-1],
                passage=True,drain=world(b.outlet-.18,b.y(b.outlet)-1.112,b.datum),lot=b.schedule))
    return results

def attach(h,stock):
    """Reuse the measured lot from the same exterior bake. Never a guessed depth."""
    import backing
    plan=next((p for p in backing.settlement_plan() if p.get('band') and p['house']==h.name),None)
    if plan is None:return h
    survey=json.loads(Path('survey/backing.json').read_text())
    entry=next((q for q in survey if q['house']==h.name),None)
    if not entry or 'lot' not in entry or any(entry.get(k)!=v for k,v in plan.items()):
        raise ValueError((h.name,'regenerate the surveyed exterior before the cell'))
    b=Bay(**entry['lot'])
    if b.key!=entry['key']:raise ValueError((h.name,'stale court geometry'))
    return link(h,b,stock,entry['use'])

def cells(owner,programme,*,stock=None,**parameters):
    """Build the paired interior Houses for the exact same 'terrace-row' plan.

    owner is the full group path in compose's layout. Programme maps each plot
    name to 'ink curing', 'copy drying' or 'binding boards'. The resulting
    House builders and room records are independent of survey or district data.
    """
    import hashlib
    from compose import Group
    if stock is None:import homestead as stock
    if not owner or any(not s for s in owner.split('/')):raise ValueError('supply the full exterior group path')
    slots=[]
    bays=row(Group(slots,owner),**parameters)
    plots=parameters['plots']
    if set(programme)!={p['name']for p in plots}:raise ValueError('one trade for each exterior')
    result={}
    for p,b in zip(plots,bays):
        name=p['name'];role=programme[name]
        if role not in ('copy drying','ink curing','binding boards'):raise ValueError('unknown fitted trade')
        slot=owner+'/'+name;n=p['width']
        key='Court'+hashlib.sha256(slot.encode()).hexdigest()[:12]
        front=list('W'*n);front[n//2]='D'
        upper=list('W'*n)
        if p.get('gallery',parameters.get('gallery',False)):upper[n//2]='C'
        spec=dict(style=p.get('style',['brick','plaster']),
                  walls=[[''.join(front),'S','W'*n,'S'],[''.join(upper),'S','S'*n,'S']],
                  trade='ink' if role=='ink curing' else 'scribe',paving='patina',rank=2,
                  flue=[b.flue[0]-b.width/2,b.flue[1]+1.6] if b.flue else None,
                  functions=['bedroll','work marker'])
        h=stock.House(key,spec)
        h.name=slot
        if h.gallery:
            # Leave a full body radius on each side of the street-side
            # landing between the closed casement and the stair guard.
            a=h.checks['landing0']
            q=h.checks['gallery']=[h.gallery[0],-h.D+.836,a[2]]
            h.routes['gallery']=[a,[a[0],q[1],a[2]],q]
        if not b.flue:h.views.pop('Hearth',None)
        result[slot]=link(h,b,stock,role)
    return result
