"""Read-only adapter tests. All example forms, rooms and coordinates are synthetic."""
from copy import deepcopy
import hashlib
import json
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter as a

GAME = a.game_modules(os.environ['TSONAC_GAME']) if os.getenv('TSONAC_GAME') else None


def layout():
    if GAME:
        return GAME[0]
    # Exercise the real city-side validator in an isolated checkout. This
    # narrow projection accepts fills only. Use the game for real references.
    return SimpleNamespace(RELATIONS=a.authority.SOLVER_KEYS,
                           to_thing=lambda r: {k:r[k] for k in ('id','fills','users','front')},
                           ref_id=lambda space,key:'test-reference/'+space+'/'+key)


def example(keys):
    assets, things, register = {}, [], {}
    for k in keys:
        req = a.REQUESTS[k]
        record = dict(host=req['host'], role='reserve-'+k, owner='test custody', users=['front'])
        register[k] = record
        name = req['asset']
        assets[name] = deepcopy(a.FURNISHING['assets'][name])
        things.append(dict(id=k, asset=name, fills=record['role'], owner=record['owner'],
                           why=req['why'], users=['front'], front='-y'))
    doc = dict(schema=1, place='tsonac', scope='test only', assets=assets, spaces={'Test':dict(things=things)})
    return dict(manifest=doc, register={'Test':register})


def chest():
    case = example(['crew-chest', 'sleep-QuarryHouse'])
    doc = case['manifest']
    choices = dict(source='Test.esm:001110', owner='test custody', ownerForm='Test.esp:000111',
                   items=[dict(item='Test.esp:000221', count=2)], lock=None)
    batch = dict(space='Test', bindings=[dict(t, ref=layout().ref_id('Test#kit-tsonac-Test', t['id']))
                                       for t in doc['spaces']['Test']['things']])
    ref = dict(id=batch['bindings'][0]['ref'], space='Test', kind='container',
               fk='Test.esp:000401', base='Test.esp:000400', owner=choices['ownerForm'],
               stock_base_from=choices['source'])
    copy = dict(ref=ref['fk'], fk=ref['base'], row=True, items=deepcopy(choices['items']))
    copy['from'] = choices['source']
    return dict(case, obligation=choices, review=dict(place='tsonac', source=a.items.digest(doc),
                spaces=[batch], assets={'chest':dict(base=choices['source'])}),
                plan=dict(place_id='tsonac', refs=[ref], stock=dict(containers=[copy])))


def surface_case(root):
    """Two supports at different rotations. Binary tokens test receipt freshness only."""
    folder = root/'Test'
    atlas = folder/'atlas'
    atlas.mkdir(parents=True)
    city = dict(layout=[], pieces={})
    room = dict(shell='Test', fixedFurnishings=[], checks={})
    handoffs, register, groups, meshes, solved = {}, {}, [], {}, []
    for i, role in enumerate(a.TOPS['MasonEast']):
        name, key = 'Table'+str(i), 'test-'+str(i)
        x = 4*i
        pose = [x,0,0,math.pi/2*i]
        user = [x+1,0,0,pose[3]+math.pi] if i else [x,-1,0,math.pi]
        city['layout'].append([name,*pose,'Test',1,1,1])
        city['pieces'][name] = {}
        room['checks'][key] = user[:3]
        q = [[-1,-.4,1],[1,-.4,1],[1,.4,1],[-1,.4,1]]
        polygon = [[x-y,u,z] for u,y,z in q] if i else deepcopy(q)
        modes = ('0','1','collision')
        surface = dict(id='top', signature='STAT', movingParts=[], fixtureAnimation=None,
                       supportZ=1, roomSupportZ=1, polygons=[q], roomPolygons=[polygon],
                       clearHeightMetres=1, overheadRayRanges={m:dict(samples=10,minClearHeight=1) for m in modes})
        measurement = dict(clearance='clear', floors={m:dict(min=0,max=0,samples=10) for m in modes},
                           assembled={m:dict(topSamples=10,footSamples=10,maxTopDelta=.001,
                                      maxPossibleFootGap=0,triangles=24) for m in modes})
        fixture = dict(id=key, geometry='STAT', pose=pose, user=user,
                       userFacingRoomXYZ=[-1,0,0] if i else [0,1,0], sourceAtlas='0'*64,
                       purpose=role, additionalUseConfirmed=True, fulfills=[dict(role=role)],
                       surface=surface, measurements=measurement, ownerForm=None, actualForm=None)
        register[key] = dict(room='Test',host='MasonEast',role=role,pose=pose,user=user,sourceAtlas='0'*64)
        room['fixedFurnishings'].append(fixture)
        handoffs[key] = fixture
        groups.append(dict(fixture=key,surface='top',things=[dict(id='item'+str(i),asset='book',
                           where=[.5,.5],polygon=0,why='test',owner='test custody')]))
        solved.append(dict(id='item'+str(i),position=[x,0,1.003,pose[3]],result='PLACED'))
    streams = [json.dumps(city).encode(), b'near test', b'mid test']
    for f,data in zip(('city.json','city0.bin','city1.bin'),streams):
        (atlas/f).write_bytes(data)
    room['revision'] = hashlib.sha256(b''.join(streams)).hexdigest()
    a.items.write(folder/'room.json',room)
    a.items.write(root/'index.json',dict(test=room))
    for piece in city['pieces']:
        meshes[piece] = dict(piece=piece, atlas=hashlib.sha256(streams[0]).hexdigest(),
                             mesh=hashlib.sha256(streams[1]).hexdigest(), sha256='3'*64, triangles=24,
                             collisionTriangles=24,maxSupportDeltaMetres=.001)
    req = dict(place='tsonac',room='Test',scope='test only',supports=groups,
               assets={'book':dict(use='take',type='BOOK',words=['book'])})
    return folder, dict(request=req,handoffs=handoffs,register=register,readback=dict(meshes=meshes),
                        locks={'book':dict(measured=dict(size_m=[.2,.1,.05]))},
                        solved=dict(room='Test',verdict='clear',things=solved))


class AdapterChecks(unittest.TestCase):
    def test_schedule(self):
        r = a.survey()
        self.assertEqual(r, a.read(a.HERE/'routing.json'))
        self.assertEqual(r['approvedItemPoses'], 0)
        self.assertEqual(len(r['eligibleSupports']), 7)
        self.assertEqual(len(r['interiorUseAuditCandidates']), 23)
        self.assertTrue({'minder-seat','blessing','forge-and-anvil'} <= set(r['separateUseReview']))
        self.assertTrue(all(t['pose'] is None for t in r['eligibleSupports']))
        self.assertEqual(len(r['servicesOutsidePlacement']), 10)
        self.assertTrue(r['fixtureTrials']['forge']['floorOnly'])
        self.assertIsNone(r['fixtureTrials']['light']['emitter'])
        self.assertIsNone(r['container']['inventory'])
        self.assertFalse(r['factionBanner']['bind'])

    def test_request_projection(self):
        case = example(a.REQUESTS)
        self.assertEqual(len(a.native(case['manifest'],case['register'],layout())),33)

    def test_native_refusals(self):
        for mutate in (
            lambda t,r: t[0].update(asset='grind'),
            lambda t,r: t[0].update(owner='other'),
            lambda t,r: t[0].update(users=[]),
            lambda t,r: t[0].update(pos=[1,2,3]),
            lambda t,r: t[0].update(optional=True),
            lambda t,r: t[0].update(on='room'),
            lambda t,r: r['forge-and-anvil'].update(host='QuayHouse'),
            lambda t,r: t.pop(),
        ):
            case = example(['forge-and-anvil','sharpening','armour'])
            mutate(case['manifest']['spaces']['Test']['things'],case['register']['Test'])
            with self.assertRaises(ValueError):
                a.native(case['manifest'],case['register'],layout())

    def test_container_chain(self):
        self.assertTrue(a.check_stock(chest(),layout()))
        for mutate in (
            lambda c,r,p: r.update(removed=True),
            lambda c,r,p: r.update(owner=None),
            lambda c,r,p: r.update(lock='borrowed'),
            lambda c,r,p: p.update(row=False),
            lambda c,r,p: p.update(items=[]),
            lambda c,r,p: p['items'][0].update(count=True),
            lambda c,r,p: p.update({'from':p['fk']}),
            lambda c,r,p: c['obligation'].update(items=None),
            lambda c,r,p: c['review'].update(source='stale'),
            lambda c,r,p: c['review']['spaces'][0]['bindings'][0].update(ref='changed'),
            lambda c,r,p: c['plan']['refs'].append(dict(id='other',base=r['base'])),
        ):
            case = chest()
            mutate(case,case['plan']['refs'][0],case['plan']['stock']['containers'][0])
            with self.assertRaises(ValueError):
                a.check_stock(case,layout())

    def test_real_native_audit(self):
        if not GAME:
            self.skipTest('set TSONAC_GAME to a checkout with kit_usable')
        solver, _, checks = GAME
        case = chest()
        doc, review, plan, want = (case[x] for x in ('manifest','review','plan','obligation'))
        donor, owner = want['source'], want['ownerForm']
        ref = plan['refs'][0]
        copy = plan['stock']['containers'][0]
        ref.update(name='Test chest')
        copy.update(name=ref['name'])
        bed = 'Test.esm:001111'
        review['status'] = 'geometry only, review before use'
        solved = dict(room='Test',verdict='clear',things=[],left_out=[],overlaps=[],
                      users_blocked=[],unread=[],walking=dict(status='every station reached',stations=2,issues=[]))
        scene = SimpleNamespace(refs={},by_id={},pieces=[])
        catalogue = {}
        raw = {}
        for i,(base,kind,sig,name) in enumerate([(donor,'container','CONT','chest'),
                                                 (bed,'furniture','FURN','bed')]):
            row = review['spaces'][0]['bindings'][i]
            pose = dict(pos=[140*i,0,0],rot=[0,0,0])
            model = name+'.nif'
            scene.refs[row['ref']] = dict(base=base,kind=kind,**pose)
            scene.by_id[row['ref']] = dict(model=model,resolved=True)
            solved['things'].append(dict(id=row['id'],result='PLACED',position=[2*i,0,0,0]))
            if i:
                plan['refs'].append(dict(id=row['ref'],space='Test',kind=kind,base=base,
                                         fk='Test.esp:000403',owner=owner))
            plan['refs'][i].update(pose)
            catalogue[base] = dict(type=sig,model=model,plugin='Test.esm')
            review['assets'][name] = dict(base=base,model=model,
                                          measured=dict(lo_m=[-.5,-.5,0],hi_m=[.5,.5,.9]))
            raw[base] = SimpleNamespace(plugin=SimpleNamespace(name='Test.esm'),
                                       sub=lambda k:None,zstr=lambda k,m=model:m)
        raw[copy['fk']] = SimpleNamespace(sub=lambda key: b'x' if key=='DATA' else None)
        item = want['items'][0]
        policy = {'crew-chest':dict(ownerForm=owner,persistent=False,front='-y',motion='lid',
                                    reset='never',lock=None,contents={item['item']:2}),
                  'sleep-QuarryHouse':dict(ownerForm=owner,persistent=False,markers=[0])}
        # No plugin or motion evidence. Simulate the external readers and
        # exercise the real plan/pose, inventory and contract audit.
        inventory = dict(model='chest.nif',name=ref['name'],respawns=False,items=[(item['item'],2)])
        records = SimpleNamespace(raw=raw,cont=lambda k:inventory,item=lambda k:{},
                     sig=lambda k:{owner:'FACT',donor:'CONT',bed:'FURN'}[k])
        uses = SimpleNamespace(SIT=1,SLEEP=2,container_faults=lambda *a,**kw:[],
                               kit_marker_faults=lambda *a:[])
        def audit():
            return checks.audit(doc,review,solved,'Test',policy,plan,catalogue,records,scene,
                                solver,uses,lambda *args:None)
        case.update(room='Test',policy=policy,report=audit())
        self.assertEqual(len(a.usable(case,solver,checks)),2)
        for change in (lambda c:c['policy']['crew-chest'].update(contents={}),
                       lambda c:c['policy']['sleep-QuarryHouse'].update(markers=[1]),
                       lambda c:c['report']['fixtures']['crew-chest'].update(runtime='passed'),
                       lambda c:c['report']['fixtures'].pop('sleep-QuarryHouse'),
                       lambda c:c['plan']['refs'][0].update(disabled=True)):
            invalid = deepcopy(case)
            change(invalid)
            with self.assertRaises(ValueError):
                a.usable(invalid,solver,checks)
        inventory['respawns'] = True
        with self.assertRaisesRegex(ValueError,'respawn'):
            audit()
        inventory['respawns'] = False
        scene.refs[ref['id']]['pos'] = [.04,0,0]
        with self.assertRaisesRegex(ValueError,'moved'):
            audit()

    def test_real_game_support_gate(self):
        if not GAME:
            self.skipTest('set TSONAC_GAME to the game checkout containing kit_surfaces')
        solver, surfaces, _ = GAME
        with TemporaryDirectory(dir=a.HERE) as td:
            room, valid = surface_case(Path(td))
            manifest, audit = a.fixed(room, valid, surfaces, solver)
            self.assertEqual(len(audit),2)
            self.assertEqual([t['turn'] for t in manifest['spaces']['Test']['things']],[0,90])
            for mutate in (
                lambda r,h,b: h.update(additionalUseConfirmed=False),
                lambda r,h,b: h.update(geometry='FURN'),
                lambda r,h,b: h['pose'].__setitem__(0,7),
                lambda r,h,b: r['supports'][0]['things'][0].update(where=[0,.5]),
                lambda r,h,b: r['supports'][1]['things'][0].update(id='item0'),
                lambda r,h,b: r['supports'][1]['things'][0].update(id='crew-chest'),
                lambda r,h,b: r['assets']['book'].update(type='CONT',use='open'),
                lambda r,h,b: b['readback']['meshes']['Table0'].update(collisionTriangles=0),
                lambda r,h,b: b['readback']['meshes']['Table1'].update(maxSupportDeltaMetres=.003),
                lambda r,h,b: b['solved']['things'].pop(),
                lambda r,h,b: b['solved']['things'][0]['position'].__setitem__(2,1.02),
            ):
                case = deepcopy(valid)
                mutate(case['request'],case['handoffs']['test-0'],case)
                with self.assertRaises(ValueError):
                    a.fixed(room,case,surfaces,solver)
            (room/'atlas/city1.bin').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'revision changed'):
                a.fixed(room,valid,surfaces,solver)


if __name__ == '__main__':
    unittest.main()
