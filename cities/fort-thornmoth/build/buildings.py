"""The fort's four houses as Thorn's buildings.json has its own: every lot, floor, wall and outside door. It is written from Thorn's plan, where the fort's lots are measured, and the captain's door from the vault, which is ours.

    python buildings.py        cities/fort-thornmoth/buildings.json
"""
import json, math
import numpy as np
from kit import SITE
from records import ANCHOR, U
import plan

NOTE = "The form of cities/thorn/buildings.json, for the fort's four houses, which that file leaves out: the fort has its own session. A building is one or more joined lots; each lot is one mass with its own floors and roof. Walls run counter-clockwise, wall i from a to b with the outside on its right hand; a wall that faces the curtain has the fort's own wall behind it. The lot MothCaptain.gate is the room over the east gate's vault."
ANCHOR3 = np.array([*ANCHOR[:2], 0.])
r = lambda v, n=3: [round(float(x), n)+0. for x in v]


def windows(l, lots):
    """The walls ranges.py cuts windows in: the court's, and a side that is neither the back nor against the other lot."""
    q = np.array(l['poly'], float); k0 = l['doors'][0]['edge']; o = np.array(next(v for v in lots if v['id'] != l['id'])['poly'], float); out = []
    for k in range(4):
        a, c = q[k], q[(k+1) % 4]; party = abs(a[0]-c[0]) < .01 and np.abs(o[:, 0]-a[0]).min() < .01; back = abs(a[1]-c[1]) < .01 and k != k0
        if not party and not back: out.append(k)
    return out


def gate():
    """The captain's own door, from the leaf that hangs outside, and the room behind it moved to where that leaf is: inside, the vault lies nearer the house than the walk between them."""
    d = json.loads((SITE/'draft/rooms/MothCaptain/room.json').read_text()); z = [q for q in d['rooms'] if q['id'].startswith('MothCaptain.gate')]
    D = next(q for q in d['doors'] if q['slot'] == 'MothCaptain.gate.door'); leaf = next(q for q in json.loads((SITE/'draft/interactions.json').read_text()) if q['slot'] == D['slot']); at = (np.array(leaf['pos'])-ANCHOR3)/U; o = at-D['position'][:3]; way = np.array(D['position'][:2])-D['arrival'][:2]; way = way/np.hypot(*way); P = np.array(z[0]['outline'], float)+o[:2]; n = len(P)
    walls = [dict(a=r(P[i]), b=r(P[(i+1) % n]), faces='curtain') for i in range(n)]; out = [np.array([(b-a)[1], -(b-a)[0]])/np.hypot(*(b-a)) for a, b in zip(P, np.roll(P, -1, 0))]; k = int(np.argmax([v@way for v in out])); walls[k]['faces'] = 'FortWalk'
    f = round(float(z[0]['floor']+o[2]), 3)
    return dict(id='MothCaptain.gate', outline=[r(p) for p in P], floor=f, foot=f, storeys=[dict(floor=f, height=z[0]['height'])], eave=round(f+z[0]['height'], 3), roof='flat', doors=[dict(id=D['slot'], wall=k, at=r(at), outward=r(way, 4), width=D['width'], height=D['height'], opens_on='FortWalk')], window_walls=[], walls=walls)


def write():
    B = plan.buildings(); out = []
    for i in ('MothArms', 'MothBarracks', 'MothBond', 'MothCaptain'):
        b = B[i]; lots = []
        for l in b['lots']:
            doors = []
            for d in l['doors']: e = l['edges'][d['edge']]; a, c = np.array(e['a']), np.array(e['b']); u = (c-a)/np.hypot(*(c-a)); doors.append(dict(id=d['id'], wall=d['edge'], at=r([*(a+(c-a)*d['t']), d['sill']]), outward=r((u[1], -u[0]), 4), width=d['width'], height=d['height'], opens_on=d['faces']))
            lots.append(dict(id=l['id'], outline=[r(p) for p in l['poly']], floor=l['floor'], foot=l['base'], storeys=[dict(floor=round(l['floor']+k*l['storey_m'], 3), height=l['storey_m']) for k in range(l['storeys'])], eave=l['eave'], roof=l['roof'], doors=doors, window_walls=windows(l, b['lots']), walls=[dict(a=r(e['a']), b=r(e['b']), faces=e['faces']) for e in l['edges']]))
        if i == 'MothCaptain': lots.append(gate())
        out.append(dict(id=i, role=b['role'], district=b['district'], style=b['style'], kind=b['kind'], use=b['use'], occupants=b['occupants'], operator=b['operator'], player_can_enter=bool(b['enter']), serves=json.loads((SITE/f'draft/rooms/{i}/room.json').read_text())['serves'], lots=lots))
    (SITE/'buildings.json').write_text(json.dumps(dict(schema='thorn-buildings-v1', units='metres east, north, up from water; 70 game units a metre', note=NOTE, buildings=out), indent=1)+'\n'); return out


if __name__ == '__main__':
    import sys; sys.path.append(str(SITE/'interior')); b = write(); print(len(b), 'buildings', sum(len(l['doors']) for v in b for l in v['lots']), 'outside doors')
