"""Expanded district only. The current L1 output is a scale model and room briefs."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tempfile
import numpy as np

def read(path):
    return json.loads(path.read_bytes())

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def plan(site):
    p=read(site/'plan.json')
    if p.get('schema')!='thorn-district-v1' or p.get('district')!='blocks/district.json' or set(p)&{'buildings','fort','curtain','roads','paddies'}:
        raise ValueError('Expected expanded district only')
    d=read(site/p['district'])
    if d!=read(site/'blocks/blueprint.json'):
        raise ValueError('Inconsistent district')
    ref=d['composition']['reference']
    if p['reference']!=ref['commit'] or digest(site/'concepts/overview.png')!=ref['sha256']:
        raise ValueError('Incorrect overview')
    fort=d['composition']['fort']
    if fort['centre']!=[-245,-35] or abs(fort['datum']-720/70)>.001:
        raise ValueError('Fort must occupy the surveyed western hill')
    groups={}
    for name,row in d['plots'].items():
        if name!='GatePier':
            groups.setdefault(row['role'],[]).append(name)
    portals=read(site/p['programme'])['portals']
    if len(groups)!=48 or len(d['spaces'])!=51 or len(d['plots'])!=64:
        raise ValueError('Reconcile district programme')
    rooms={}
    for r in portals:
        name=r['host']
        if name=='GatePier':continue
        if name in rooms or set(groups.get(name,[]))!=set(r['plotParts']):
            raise ValueError(('Unmatched or duplicate portal',name))
        rooms[name]=dict(parts=groups.get(name,[]),status='new section required')
    if set(groups)-set(rooms):raise ValueError('Missing interior programme')
    return dict(schema=p['schema'],district=digest(site/p['district']),fort=fort['centre'],
                cityHosts=len(groups),publicSpaces=len(d['spaces']),roomBriefs=rooms,
                scope='L1 survey only. No constructed rooms, collision or game placements.')

def main(task):
    site=Path(os.environ['CITY_SITE'])
    for name in ('plan.json','views.json'):
        if digest(Path('survey')/name)!=digest(site/name):raise ValueError('Refresh staged '+name)
    brief=plan(site)
    out=Path('Review/District')
    out.mkdir(exist_ok=True)
    print(brief['scope'],brief['cityHosts'],'city hosts, fort',brief['fort'],flush=True)
    if task=='plan':
        print(json.dumps(brief,indent=1))
        return
    if task=='interiors':
        (out/'programme.json').write_text(json.dumps(brief,indent=2)+'\n')
        print('Programme only. Interior construction remains open.')
        return
    import expanded
    xyz,rgb,report=expanded.stream(site,field_cuts=True)
    report.update(programme=brief,driver=digest(Path(__file__)),views=digest(site/'views.json'))
    if task=='review':
        if read(out/'report.json')!=json.loads(json.dumps(report)):
            raise ValueError('Changed inputs or model. Rebuild the expanded survey.')
        with np.load(out/'district-stream.npz',allow_pickle=False) as saved:
            for name,arr in [('xyz',xyz),('rgb',rgb)]:
                if not np.array_equal(saved[name],arr):raise ValueError('Stale '+name)
        print('Fresh district replay matches the saved triangles and colours')
        return
    if task not in ('survey','build'):raise ValueError(task)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage=Path(tmp)
        np.savez(stage/'district-stream.npz',xyz=xyz,rgb=rgb)
        for name,data in [('programme',brief),('report',report)]:
            (stage/(name+'.json')).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
        for name in ('district-stream.npz','programme.json','report.json'):
            (stage/name).replace(out/name)
    print(report['mesh'])

if __name__=='__main__':
    main(sys.argv[1])
