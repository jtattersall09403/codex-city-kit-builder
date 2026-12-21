"""Turn the measured cistern fixture sockets into a local sample handoff.

No game record IDs are inferred. The final placement must use the exported
transform of the actual fixture, not the merchant trial's temporary location.
"""
import argparse
import json
import hashlib
from pathlib import Path
import numpy as np
from fabric import frame
from cistern_court import Run


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def handoff(probe_path, integrated_path):
    probe, built = read(probe_path), read(integrated_path)
    near, mid = [probe['streams'][k] for k in ('near','mid')]
    assert len(near['outlets']) == len(mid['outlets']) == 2
    water = next(s for s in probe['sockets'] if s[0]=='water-level')
    # Fixture pose is from the original exact layout, whose equality the
    # integrated check asserts before examining actual sample meshes.
    rows = read(Path('cities/thorn/research/Physical/merchant/wide/report.json'))['layout']
    cistern = [r for r in rows if r[0]=='TsonacCistern']
    assert len(cistern)==1
    _,x,y,z,a,_,u,v,w=cistern[0]
    assert (u,v,w)==(1,1,1)
    t=np.array([x,y,z]); M=frame(a)
    def pose(p): return (M@np.asarray(p)+t).round(6).tolist()
    emitters=[]
    for i,(n,m) in enumerate(zip(near['outlets'],mid['outlets']),1):
        assert np.allclose(n['socket'],m['socket'])
        assert not n['blockedSegments'] and not m['blockedSegments']
        assert min(n['waterDepth_m'],m['waterDepth_m'])>.24
        assert min(n['boreDepth_mm']+m['boreDepth_mm'])>200
        sx,sy,sz,yaw=n['socket']
        emitters.append({
          'id':f'Thorn.MerchantCourt.Cistern.Jet{i}',
          'native':None,
          'socketLocal': [sx,sy,sz,yaw],
          'trialWorldPosition':pose([sx,sy,sz]),
          'trialWorldDirection':(M@(-frame(yaw)[:,1])).round(8).tolist(),
          'trialWorldLanding':pose(n['candidateLanding']),
          'boreDepthMin_mm':min(n['boreDepth_mm']+m['boreDepth_mm']),
          'landingDepthMin_m':min(n['waterDepth_m'],m['waterDepth_m']),
          'checkedSegmentsPerCut':60,
          'effect':'candidate visible jet with splash; exact native record and animation unresolved'})
    r=Run();s=np.linspace(0,r.length,10001);p=np.array(r.xy(s,0)).T
    i=np.argmin(np.linalg.norm(p-t[:2],axis=1))
    return {'scope':'measured merchant-court trial, not final district registration or game verification',
        'source':{'probeSha256':sha(probe_path),'integratedSha256':sha(integrated_path),
                  'physicalSource':probe['source'],'sampleAtlas':built['atlasHashes']},
        'fixture':'Thorn.MerchantCourt.Cistern',
        'fixtureSamplePose':[x,y,z,a],
        'waterSurface':{'native':None,'socketLocal':water[1:],
          'trialWorldPosition':pose(water[1:4]),'basinInnerApothem_m':1.726,
          'centralIsland':'exclude actual solid masonry at the water plane; use decoded asset outline; verify surface clips neither island nor coping',
          'note':'level marker measured; shallower and deeper cuts, actual filled surface, shader and runtime behaviour unresolved'},
        'emitters':emitters,
        'rill':{'sampleNearestStation_m':float(s[i]),'sampleNearestXY':p[i].tolist(),
          'sampleNearestCenterDistance_m':float(np.linalg.norm(p[i]-t[:2])),
          'invert_m':float(r.invert(s[i])),'state':'separate drain; no physical connection measured',
          'next':'survey buried gravity overflow pipe from basin to rill side wall, check actual grade and excavation, open and line both ports; preserve all user routes, paving and protected reserves'},
        'runtimeAcceptance':['Resolve local winning records for water surface, jet and splash; bind exact plugin and form keys independently.',
          'Confirm local to final world transform and each emitter axis against the actual rendered lip.',
          'Inspect water level, central pile and rim in daylight and at actual LOD transition.',
          'Test flow appearance, animation, no collision or obstruction of actor access, saving/reloading and final connected drainage.']}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('probe',type=Path);p.add_argument('integrated',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();a.out.write_text(json.dumps(handoff(a.probe,a.integrated),indent=2)+'\n')
