"""Check actual overflow experiment receipts; no runtime or visual grade."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
P=Path(__file__).parent
R=P/'results'
read=lambda p:json.loads(p.read_text())
sha=lambda p:sha256(p.read_bytes()).hexdigest()
reports={key:read(R/(key+'.json')) for key in ('coupon','alternate','integrated')}
if (R/'detail.json').exists():reports['detail']=read(R/'detail.json')
for key,j in reports.items():
    for mode,checks in j['streams'].items():
        assert not any(checks[c] for c in ('entryBlocked','shaftBlocked','tailBlocked')), (key,mode)
        assert len(checks['pipeRoutes'])==9
        assert not any(route['blocked'] for route in checks['pipeRoutes']),(key,mode)
        assert all(.05<v<.07 for v in checks['floorDistance_m']+checks['roofDistance_m'])
        depth=checks['rillIntakeDownFirstHit_m']
        assert all(abs(v-(.03 if mode=='collision' else .77))<.02 for v in depth),(key,mode,depth)
    if key!='detail':
        assert .015==j['grade']
        assert j['directFailureRise']>.53
        assert j['maxPipeCrown']< -j['requiredDeckCover']
        assert j['collectorOutlet']<j['endInvert']
        assert j['collectorFloor']<j['collectorOutlet']
        assert all(sha(P/f)==v for f,v in j['sources'].items()),key
    for name,v in j.get('views',{}).items():
        assert sha(R/name)==v['image']
        assert v['atlas']==j['atlas']['city.json']
        assert v['mesh']==j['atlas'][f"city{v['level']}.bin"]
        if v['grey']:continue
        if v['level']==0:
            x=j['views'][name.replace('.jpg','-grey.jpg')]
            for f in ('view','width','height','sunDirection','renderer','atlas','mesh'): assert x[f]==v[f]
old=read(R/'failed-alternate.json')
assert sum(len(p["blocked"]) for p in old["streams"]["collision"]["pipeRoutes"])==9
for name,v in reports['integrated']['walking']['streams'].items():
    assert len(v['userBoxHits'])==4 and not any(v['userBoxHits'].values())
    for s,n in [('occupied',13),('unoccupied',17)]:
        assert v[s]['ok'] and not v[s]['issues'] and v[s]['routeCount']==n
    assert sum(d['blocked'] for d in v['finiteSight'].values())==0
    assert sum(d['rays'] for d in v['finiteSight'].values())==3744
    assert all(d['clear'] and d['supported'] and not d['missing'] and d['stations']==45 for d in v['entranceTwinTracks'].values())
for style in ('carved','original'):
    a,b=(read(R/(f+'-check')/(style+'.json')) for f in ('default','stock'))
    for k in ('atlas','sockets','trianglesNearFar','streams'):assert a[k]==b[k],(style,k)
a,b=(read(R/(f+'-court.json')) for f in ('default','stock'))
for k in ('atlas','collision','counts'):assert a[k]==b[k],k
print('PASS: corrected primary and alternate bore, exact wide trial, default modes unchanged, and available image checks')
