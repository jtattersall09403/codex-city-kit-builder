"""Write cities/tsonac/buildings.json from the plan and the built doors and windows."""
import json
import numpy as np
import ts_build as B
import ts_plan as T
import ts_points
from ts_plan import U, STOREY

DISTRICT = dict(dream='The dream quarter, south of the pyramid', council='The council quarter, west and north-west', masons="The masons' terraces, north of the square",
                hill='The hill row under the Tselan gate', quay='The quay and the cart yard', market='The lower market and the Thorn gate')
r3 = lambda v: [round(float(x), 3) for x in v]


def wall_of(rect, p):
    x0, y0, x1, y1 = rect
    return min((('S', abs(p[1] - y0)), ('E', abs(p[0] - x1)), ('N', abs(p[1] - y1)), ('W', abs(p[0] - x0))), key=lambda t: t[1])[0]


SIDE_OF_YAW = lambda yaw: {0: 'S', 1: 'E', 2: 'N', 3: 'W'}[round(yaw / (np.pi / 2)) % 4]


def main():
    c = B.city()
    out = []
    v = dict(T.BUILD)
    v['Xanmeer'] = dict(rect=(-27, T.PYR['y'] / U - 9, -11.2, T.PYR['y'] / U + 9), floor=T.S, roof=B.SUMMIT, title='Xanmeer', use='Seat of the council of elders; open shrine on the summit',
                        who='The council of elders', district='council', enter=True, storeys=1, up=[], sides={k: dict(k='wall') for k in 'SENW'}, flue=None)
    for k, b in v.items():
        r = T.m2(b['rect'])
        d = {s: b['sides'][s].get('d', 0) * U if b['sides'][s]['k'] in B.OPEN else 0 for s in 'SENW'}
        body = (r[0] + d['W'], r[1] + d['S'], r[2] - d['E'], r[3] - d['N'])
        doors = []
        for q in (q for q in c.doors if q['name'] == k):
            w, h = q.get('size', B.K.DOOR)
            s = SIDE_OF_YAW(q['yaw'])
            a = np.array((np.cos(q['yaw']), np.sin(q['yaw'])))
            leaf = q['size'][0] if q.get('double') else B.K.LEAF[0]
            mid = np.array(q['pos'][:2]) + a * leaf / 2
            doors.append(dict(id=f'Tsonac/{k}.{len(doors) + 1}', hinge='left seen from outside' if not q.get('double') else 'both sides', wall=s, centre=r3((*mid, q['sill'])), clear_width=round(w, 2), clear_height=round(h, 2), leaves=2 if q.get('double') else 1, yaw=round(float(q['yaw']), 4)))
        wins = []
        for w in (w for w in c.windows if w['building'] == k):
            z = w['pos'][2]
            wins.append(dict(wall=SIDE_OF_YAW(w['yaw']), centre=r3(w['pos'][:2]), width=w['size'][0], sill=round(z, 3), head=round(z + w['size'][1], 3), arched=bool(w.get('arched')), upper=z > b['roof']))
        storeys = [dict(level=0, floor=round(b['floor'], 3), roof=round(b['roof'], 3), outline=[r3(p) for p in ((body[0], body[1]), (body[2], body[1]), (body[2], body[3]), (body[0], body[3]))])] if k != 'Xanmeer' else [dict(level=0, floor=round(T.S + 4 * T.RISE, 3), roof=round(B.SUMMIT, 3), note='solid from outside; the hall inside is free of the outer tiers')]
        for i, u in enumerate(b['up']):
            q = T.m2(u)
            storeys.append(dict(level=1 + i, floor=round(b['roof'], 3), roof=round(b['roof'] + u[4], 3), outline=[r3(p) for p in ((q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3]))]))
        out.append(dict(id=k, title=b['title'], district=b['district'], use=b['use'], who=b['who'], player_can_enter=b['enter'], serves=ts_points.BUILDINGS.get(k, []),
                        footprint=[r3(p) for p in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))], clear_inside=[round(body[2] - body[0] - 1.2, 2), round(body[3] - body[1] - 1.2, 2)],
                        fronts={s: b['sides'][s]['k'] for s in 'SENW'}, storeys=storeys, roof_storey_is_a_room=b['storeys'] == 2, doors=doors, windows=wins,
                        chimney=r3((b['flue'][0] * U, b['flue'][1] * U)) if b['flue'] else None))
    data = dict(
        city='tsonac', units='metres; x east, y north, z above the inlet; origin at the sleeping Hist',
        world_anchor=dict(x=127017, y=145408, units_per_metre=70, water_z=0), grid=dict(plan_unit=round(U, 5), storey=round(STOREY, 5), riser=round(T.RISE, 5), wall_thickness=.6),
        door=dict(clear=[*B.K.DOOR], leaf=[*B.K.LEAF], rule='one leaf for the whole city; the Xanmeer has a pair; each leaf is part of its building'),
        districts=DISTRICT, buildings=out,
        links=[dict(id=k, hosts=t['hosts'], rect=r3(T.m2(t['rect'])), underside=round(t['z0'], 3), top=round(t['z1'], 3), windows=[dict(wall=SIDE_OF_YAW(w['yaw']), centre=r3(w['pos'][:2]), width=w['size'][0], sill=round(w['pos'][2], 3), head=round(w['pos'][2] + w['size'][1], 3)) for w in c.windows if w['building'] == 'Link_' + k],
                    note='a room over the lane, reached from the upper room of the first host') for k, t in T.LINKS.items()],
        streets={k: [dict(rect=r3(T.m2(q)), z=round(q[4], 3)) for q in rs] for k, rs in T.FLATS.items()},
        stairs=[dict(street=s[0], rect=r3(T.m2(s[1:5])), uphill=s[5], foot=round(s[6], 3), head=round(s[7], 3)) for s in T.STAIRS],
        materials=[dict(name=n, metres=m, pixels=px, use=u) for n, m, px, u in (
            ('wall', 4, 2048, 'coursed grey-tan ashlar: every wall'), ('metal', 1, 512, 'black iron and bronze: straps, pins, hooks'), ('months', 5.6, 2048, 'sixteen carved signs: the twelve months of the summit calendar, heron, fern, a watching face, a knot'), ('wallwet', 4, 2048, 'the same stone damp and mossy: quay, retaining walls near water'),
            ('trim', 4, 2048, 'painted serpent frieze, fret, fillets, dressed stone, stair strip, coping'), ('carve', 8, 2048, 'portal field, gate lintel, pier panels, medallions'),
            ('flags', 4, 2048, 'worn wet paving: streets and porches'), ('roof', 4, 1024, 'rubbed roof slabs'), ('rock', 4, 2048, 'the hill in the ground: boulders, crags, sawn faces'), ('soil', 3, 1024, 'leaf mould: beds, planters, root rings'),
            ('wood', 2, 1024, 'boards, beams, rope, log ends, woven reed'), ('vine', 2, 1024, 'hanging growth, cut out'), ('cloth', 1.5, 512, 'awnings, red and green stripe'), ('lantern', .3, 128, 'the panes of every lantern and nothing else, lit from inside'), ('hide', 1.7, 1024, 'two scraped skins, cut out'), ('glow', 1, 256, 'lit reed lattice'))],
        pieces=['wall face with openings', 'stone reveal', 'plinth course', 'painted crown (fillet, frieze, cornice)', 'coping and corner posts', 'raised roof course', 'battered pier', 'painted beam', 'arch with voussoirs',
                'door surround and leaf', 'window surround and lattice', 'arched lattice', 'stair flight', 'stair cheek', 'retaining wall and guard', 'kerb', 'planter', 'shop counter and shelves', 'awning', 'ceiling beams', 'chimney',
                'hanging growth', 'buttress fin', 'pyramid portal', 'serpent head', 'Hist ring', 'root ring', 'mud ring', 'water stairs', 'mooring post', 'landing raft', 'quarry crane', 'road gate', 'bridge room', 'boulder', 'crag', 'sawn quarry face'])
    p = B.HERE.parent / 'buildings.json'
    p.write_text(json.dumps(data, indent=1))
    print(len(out), 'buildings', sum(len(b['doors']) for b in out), 'doors', sum(len(b['windows']) for b in out), 'windows', p.stat().st_size // 1024, 'KB')
    for b in out:
        print(b['id'], b['clear_inside'], [d['wall'] for d in b['doors']], len(b['windows']))


if __name__ == '__main__':
    main()
