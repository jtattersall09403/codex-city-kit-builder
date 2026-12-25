"""Reopen the survey, test both sides of its segments and check perimeter closure."""
import json,math,hashlib,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import shape

def verify(blocks,out):
    data=json.loads((out/'measure.json').read_text())
    for path,h in data['inputs'].items():
        assert hashlib.sha256((blocks/path).read_bytes()).hexdigest()==h
    d=json.loads((blocks/'district.json').read_text())
    geom={k:shape(v['footprint']) for k,v in {**d['plots'],**d['spaces']}.items()}
    geom.update({'Deck'+k[5:]:shape(v['footprint']) for k,v in d['waterfront']['dwellings'].items()})
    geom['DeckWalk']=shape(d['waterfront']['walk'])
    for v in geom.values():sh.prepare(v)
    checks={}
    for group in ['parties','fronts','publicJunctions']:
        sides=defaultdict(list)
        for r in data[group]:
            x,y=np.asarray(r['line'])
            v=y-x
            m=np.linalg.norm(v)
            assert m>0 and abs(m-r['m'])<1e-6
            # Offset the midpoint of every ≤100 mm interval both ways.
            # Short sliver boundaries need a correspondingly small offset.
            n=math.ceil(m*10)
            centre=x+(np.arange(n)[:,None]+.5)*v/n
            step=v[::-1]*[1,-1]/m*min(.0005,m/200)
            for k in [r['a'],r['b']]:sides[k].append((centre+step,centre-step))
        samples=0
        for k,points in sides.items():
            a=np.vstack([s[0] for s in points])
            b=np.vstack([s[1] for s in points])
            ok=sh.contains_xy(geom[k],*a.T)^sh.contains_xy(geom[k],*b.T)
            assert ok.all(),(group,k,a[~ok][:10])
            samples+=len(a)
        checks[group]=dict(offsetPairs=samples//2,segments=len(data[group]),
            lengthM=round(sum(s['m'] for s in data[group]),6))
    groups=defaultdict(list)
    for r in data['parties']:groups[r['kind']].append(r)
    totals={}
    for k,rows in groups.items():
        totals[k]=dict(count=len(rows),**{n:round(sum(t[n] for t in rows),6) for n in ('m','nominalAreaM2','proxyAreaM2')})
    main=[v for v in data['plots'].values() if v['listedFrontageM']!=None]
    deltas=[v['frontageM']-v['listedFrontageM'] for v in main]
    assert min(deltas)>-.0051
    for k in data['plots']:
        p=data['plots'][k]
        assert abs(p['perimeterM']-sum(p[name] for name in
             ('partyM','curtainM','openBoundaryM','frontageM')))<.00005
        assert abs(sum(s['m'] for s in data['fronts'] if s['a']==k)-p['frontageM'])<1e-5
    gaps={}
    for group in ['fronts','publicJunctions']:
        gaps[group]={}
        for mode in ('level','higher','lower','ungraded'):
            subset=[r for r in data[group] if ('ungraded' if r['dz']==None else 'level' if r['dz']==0 else 'higher' if r['dz']>0 else 'lower')==mode]
            gaps[group][mode]=round(sum(r['m'] for r in subset),6)
    report=dict(sha256=hashlib.sha256((out/'measure.json').read_bytes()).hexdigest(),
                checked=checks,parties=totals,nominalFrontagesM=round(sum(v['listedFrontageM'] for v in main),6),
                measuredFrontagesM=round(sum(v['frontageM'] for v in main),6),
                shortByOver1cm=sum(t>.01 for t in deltas),gradeLengthsM=gaps,
                noLevelEdge=sum(not v['levelFrontageM'] for v in data['plots'].values()))
    print(json.dumps(report,indent=2))
    (out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
