"""Exercise occupied paths on both decoded streams, including the stair-foot turn."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from grille_trial import digest


def shift(room,x,offset):
    """Move all four downstairs bunks out, move only the rear pair south."""
    changed=deepcopy(room)
    for index in range(1,5):
        role='watch bunk '+str(index)
        bed=next(r for r in changed['reserves'] if r['role']==role)
        sign=-1 if index<3 else 1
        actor=next(r for r in changed['reserves'] if r['role']==role+' access')
        rear=index%2==0
        bed['position'][0:2]=[x*sign,-.55-offset if rear else -2.45]
        step=(-.93 if rear else .956) if offset==0 else (-.91 if rear else .91)
        for p in (actor['position'],changed['checks'][role+' access']):
            p[0:2]=[x*sign,bed['position'][1]+step]
    return changed


def inspect(room,model,geometry,driver,trace=False):
    import roomcheck,room_occupancy
    gates=room.get('programme',{}).get('locks',{})
    pose=room if not gates else dict(room,reserves=[r for r in room['reserves'] if r['role'] not in gates])
    data=room_occupancy.claims(pose,model)
    row=dict(objects=len(data['objects']),conflicts=data['conflicts'],revision=room['revision'])
    for mode,mesh in geometry.items():
        scan=roomcheck.validate(np.concatenate([mesh,data['solids']]),driver,4,
                                data['markers'],data['paths'],room['shell'])
        row[mode]=dict(ok=scan['ok'],issues=scan['issues'],stations=len(scan['routes']))
        if trace:
            row[mode]['foot']=scan['routes']['foot0']['path']
    return row


def run(root,out):
    import packcheck,roomcheck
    from mesh_audit import placed
    from grille_trial import locks
    result=dict(script=digest(Path(__file__)),cases=[],rooms={})
    with TemporaryDirectory() as tmp:
        result['recast'],driver=roomcheck.recast(Path(tmp))
        for directory in sorted(root.iterdir()):
            if not directory.is_dir() or directory.name=='Exterior':
                continue
            room=roomcheck.read((directory/'atlas').resolve().parent/'room.json')
            if 'foot0' not in room.get('checks',{}) and directory.name not in ('PacketHold','QueenHold'):
                continue
            city=roomcheck.read(directory/'atlas/city.json')
            site=packcheck.Site(directory)
            geometry={k:placed(site,k) for k in ('render','collision')}
            if directory.name=='HomeThorn_MothBarracks':
                for x,offset in [(3.15,0.),(3.35,0.),(3.35,.08)]:
                    trial=shift(room,x,offset)
                    row=inspect(trial,city,geometry,driver,True)
                    row.update(x=x,rearOffset=offset,asBuilt=room==trial)
                    if row['objects']!=9 or row['asBuilt']!=(offset==.08):
                        raise ValueError('Unexpected lower bunk layout')
                    result['cases'].append(row)
            if directory.name=='HomeThorn_MothBond':
                result['locks']=locks(directory,geometry)
            row=inspect(room,city,geometry,driver)
            result['rooms'][directory.name]=row
            print(directory.name,row['render']['issues'],row['collision']['issues'],flush=True)
    if not result['cases'] or not result.get('locks'):
        raise ValueError('Missing fort')
    out.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
    failures=[k for k,v in result['rooms'].items() if v['conflicts'] or
              any(not v[m]['ok'] for m in ('render','collision'))]
    if failures:
        raise ValueError(('Review occupied routes',failures))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    run(**vars(cli.parse_args()))
