"""From staged site sources, inspect the copied and augmented Canal25 room and old bare control."""
from pathlib import Path
from fixed_counter_trial import read, write, geometry
from room_occupancy import claims
from roomcheck import direct, digest, HEIGHT, RADIUS
import triangle_gap
import clearance
import numpy as np
import sys
old, new = [Path(p)/'HomeThorn_Canal25' for p in sys.argv[1:]]
before, room = [read(p/'room.json') for p in (old,new)]
a, b = [read(p/'atlas/city.json') for p in (old,new)]
for p,r in ((old,before),(new,room)):
    assert r['revision']==digest([p/'atlas'/f for f in ['city.json','city0.bin','city1.bin']])
assert a['layout']==b['layout'][:-1] and b['layout'][-1][0]=='DresLedgerCounter'
for k,v in a['pieces'].items(): assert b['pieces'][k]==v
for k,v in a['surfaces'].items(): assert b['surfaces'][k]==v
for lev in '01':
    fn=f'city{lev}.bin'
    assert (new/'atlas'/fn).read_bytes().startswith((old/'atlas'/fn).read_bytes())
kept=['lights','reserves','services','routes','checks','arrival','slot','transform','exteriorPose','programme']
for field in kept: assert before[field]==room[field],field
f=room['fixedFurnishings'][-1]
for key in ['actualForm','owner','ownerForm','user']: assert f[key] is None
assert not f['additionalUseConfirmed'] and not f['fulfills'] and f['surface']['nativeReference'] is None
data=claims(room,b)
assert not data['conflicts']
access=f['approachProbe']['position'][:3]
out=dict(control=before['revision'],trial=room['revision'],preserved=kept,staticOnly=True,streams={},
         sweepRadius=RADIUS,sweepHeight=HEIGHT,objectProxies=data['objects'])
for lev in ('0','1','collision'):
    shell=geometry(new/'atlas',dict(b,layout=b['layout'][:-1]),lev)
    counter=geometry(new/'atlas',dict(b,layout=b['layout'][-1:]),lev)
    # Ignore the intended sunk foot contact with the pavement only.
    obstacle=shell[shell.max(1)[:,2]>.035]
    lo=counter.min((0,1)); hi=counter.max((0,1))
    nearby=obstacle[((obstacle.max(1)>lo-.2)&(obstacle.min(1)<hi+.2)).all(axis=1)]
    assert not clearance.triangles(nearby-(lo+hi)/2,(hi-lo)/2).any()
    gap=triangle_gap.closest(counter,nearby)
    full=np.concatenate([shell,counter,data['solids']])
    lines={key:[data['markers'][key],access] for key in ['arrival','centre','wake']}
    probe=direct(full,lines)
    out['streams'][lev]=dict(minNonfloorGap=gap,standingSweep=probe,exactBounds=[lo.tolist(),hi.tolist()])
write(new.parent/'independent.json',out)
for row in out['streams'].values():
    assert all(v['clear'] and v['supported'] for v in row['standingSweep'].values())
