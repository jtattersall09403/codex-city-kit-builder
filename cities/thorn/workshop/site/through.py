"""One exterior graph from the toll approach through the town to the far wharf."""
from pathlib import Path
import os
import subprocess
import json
import roomcheck

def measure(root):
    root=Path(root)
    survey=root/'survey'
    checks=root/'Review'
    record=roomcheck.read(checks/'thorn-walks.json')
    paths=[root/'atlas/city.json',root/'atlas/city0.bin',survey/'roads.json',survey/'plan.json']
    if record['sources']!=roomcheck.digest(paths):
        raise ValueError('Stale sweep manifest')
    # Keep the grid anchored to the site even when a calling shell overrides Gideon.
    os.environ['REACH_BOUNDS']='-246 -12 -35 132 46 270'
    water=roomcheck.read(checks/'grade.json')['waterLocal_m']
    os.environ['REACH_DRY_MIN']=str(water+.10)
    os.environ['KIT_BINARY_CACHE']=str(checks.resolve()/'bin')
    subprocess.run(['bash','src/recast.sh'],check=True)
    import navigate
    result={}
    for stream in ('collision','render'):
        navigate.run(stream=='render',walks=record['lines'],anchor='Thornmoth')
        nav=roomcheck.read(checks/f'nav-{stream}.json')
        direct=roomcheck.read(checks/f'direct-{stream}.json')
        if not nav or not direct:raise ValueError('Empty navigation result')
        result[stream]=dict(destinations=len(nav),localSegments=len(direct),
            unreachable={k:v['error'] for k,v in nav.items() if not v['passable']},
            interrupted={k:v['worstOffset'] for k,v in direct.items() if not v['continuous']},
            maxOffset=max(v['error'] for v in nav.values()),
            maxLocalOffset=max(v['worstOffset'] for v in direct.values()),
            sample={key:{k:v for k,v in row.items() if k!='path'} for key,row in nav.items()
              if key in ('Thornmoth turn 0','Bridge turn 1','Quay turn 1','fort/river turn 10',
                        'door/ThornPalace turn 1','door/MothBond turn 2','Queen turn 3','Packet turn 3')})
    roomcheck.save(checks/'through.json',dict(origin='Thornmoth turn 0',sources=record['sources'],
        bounds=os.environ['REACH_BOUNDS'],dryMin=water+.10, streams=result))
    return all(not v['unreachable'] and not v['interrupted'] for v in result.values())

if __name__=='__main__':
    if not measure(Path.cwd()):raise SystemExit('Inspect Review/through.json')
