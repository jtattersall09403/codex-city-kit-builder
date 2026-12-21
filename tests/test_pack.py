"""Automatic packing stage on a small quay the city never builds. No SDK, project or city needed."""
from itertools import product
from pathlib import Path
import json,os,subprocess,sys,tempfile,types,unittest
from unittest.mock import patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/materials','review','targets/skyrim-se'):
    sys.path.append(str(ROOT/folder))
import consolidate,pack

def box(size):
    # Twelve triangles with eight floats a corner, as the atlas stores them.
    c=np.array(list(product((-.5,.5),repeat=3)))*size
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    tri=[c[i] for a,b,d,e in faces for i in (a,b,d,a,d,e)]
    return np.hstack([tri,np.tile([0,0,1,0,0],(36,1))]).astype('<f4')

def site(folder,rows,sockets=None):
    stock={'Bollard':('basalt',[.4,.4,1]),'Kerb':('stone',[2,.3,.3]),'Plank':('oak',[2,.3,.1]),
           'Leaf':('oak',[1,.1,2]),'WallLamp':('iron',[.2,.2,.4])}
    pieces={};data=[b'',b'']
    for name,(material,size) in stock.items():
        pieces[name]={'hulls':[[0,0,0,*size,1,0,0,0,1,0,0,0,1]],'sockets':(sockets or {}).get(name,[])}
        for level in (0,1):
            pieces[name][str(level)]=[[material,len(data[level]),36]]
            data[level]+=box(size).tobytes()
    for part in ('atlas','survey','Review'):(folder/part).mkdir(parents=True)
    (folder/'atlas/city.json').write_text(json.dumps(dict(pieces=pieces,layout=rows,surfaces={})))
    for level in (0,1):(folder/f'atlas/city{level}.bin').write_bytes(data[level])
    return folder

def quay(angle=.3):
    # A skewed run of kerbs and planks that crosses a cell edge, with a door and a lamp on it.
    c,s=np.cos(angle),np.sin(angle)
    rows=[[k,float(54+i*c*2.1),float(3+i*s*2.1),0,angle,'Quay',1,1,1] for i in range(6) for k in ('Kerb','Plank')]
    rows+=[['Leaf',55,3.4,0,angle,'Quay',1,1,1],['WallLamp',55.5,3.6,2,angle,'Quay',1,1,1],
           ['Bollard',56,2,0,0,'Quay',1,1,1],['Bollard',57,2,0,0,'Quay',1,1,1]]
    return rows

class Packing(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=site(Path(self.temp.name)/'site',quay(),{'WallLamp':[['light',0,-.3,0,0]]})
        self.addCleanup(self.temp.cleanup)

    def survey(self,**changes):
        policy=pack.policy(self.root/'plans/pack.json')
        policy.update(changes)
        return pack.survey(self.root,[0,0],policy)

    def test_default_policy_and_overrides(self):
        self.assertEqual(pack.policy(self.root/'plans/pack.json'),pack.DEFAULT)
        (self.root/'plans').mkdir()
        (self.root/'plans/pack.json').write_text(json.dumps(dict(span=4,view=dict(shapes=[0,0]))))
        policy=pack.policy(self.root/'plans/pack.json')
        self.assertEqual((policy['span'],policy['limit'],policy['view']),
                         (4,pack.DEFAULT['limit'],dict(pack.DEFAULT['view'],shapes=[0,0])))
        (self.root/'plans/pack.json').write_text('{"spam": 1}')
        with self.assertRaisesRegex(ValueError,'Unknown'):pack.policy(self.root/'plans/pack.json')

    def test_grouping_is_deterministic_and_safe(self):
        _,groups,views,_,result=self.survey()
        self.assertEqual(groups,self.survey()[1])
        merged=[g for g in groups if len(g)>1]
        self.assertTrue(merged and not result['fails'],result['fails'])
        rows=quay()
        self.assertEqual(sorted(i for g in groups for i in g),list(range(len(rows))))
        for g in merged:
            self.assertFalse({rows[i][0] for i in g}&{'Leaf','WallLamp'})
            # 4096 units is 58.51 m, so the run crosses the edge between its second and third pair.
            self.assertEqual(len({consolidate.cell(rows[i],[0,0]) for i in g}),1)
        self.assertGreater(len({consolidate.cell(r,[0,0]) for r in rows}),1)
        self.assertLess(result['packed']['nearShapes'],result['modular']['nearShapes'])
        self.assertEqual(result['packed']['nearTriangles'],result['modular']['nearTriangles'])
        self.assertEqual(len(views),2)
        kept=self.survey(separate=['Kerb'])[1]
        self.assertFalse(any(rows[i][0]=='Kerb' for g in kept if len(g)>1 for i in g))

    def test_worse_camera_splits_the_group(self):
        # Two bollards share one mesh. A camera that sees only the first would draw the pair.
        (self.root/'survey/views.json').write_text(json.dumps({'One':[[56,0,.5],[56,2,.5],200]}))
        loose=self.survey(view=dict(shapes=[9,99],triangles=[9,10**9],floor=0))
        self.assertIn([14,15],loose[1])
        self.assertGreater(loose[4]['cameras']['packed'][0][0],loose[4]['cameras']['modular'][0][0])
        strict=self.survey(view=dict(shapes=[0,0],triangles=[0,0],floor=0))
        self.assertNotIn([14,15],strict[1])
        self.assertEqual((strict[4]['groups']['split']['views'],strict[4]['cameras']['worse'],strict[4]['fails']),(1,0,[]))

    def test_lamps_split_a_crowded_merge(self):
        rows=quay()+[['WallLamp',55.6+.1*i,2.3,.5,0,'Quay',1,1,1] for i in range(5)]
        root=site(Path(self.temp.name)/'lit',rows,{'WallLamp':[['light',0,-.3,0,0]]})
        policy=pack.policy(root/'plans/pack.json')
        # Reach the first bollard only. Its neighbour stays dark until the two share a shape.
        policy['lights'].update(radius=.75*70,limit=4)
        _,groups,_,_,result=pack.survey(root,[0,0],policy)
        self.assertNotIn([14,15],groups)
        self.assertEqual(result['groups']['split']['lights'],1)
        self.assertEqual((result['lights']['count'],result['lights']['modularShapesOver'],result['lights']['packedShapesOver']),(6,6,6))
        self.assertEqual(result['fails'],[])

    def test_budget_regression_fails(self):
        result=self.survey()[4]
        record=dict(nearShapes=result['metrics']['nearShapes'],references=result['metrics']['references']-2)
        self.assertEqual(self.survey(budget=dict(nearShapes=record['nearShapes']))[4]['fails'],[])
        fails=self.survey(budget=record)[4]['fails']
        self.assertEqual(len(fails),1)
        self.assertIn('budget references',fails[0])

    def stage(self,check):
        calls=[]
        def exporter(folder):calls.append(folder)
        fake=types.SimpleNamespace(run=check)
        old=os.getcwd();os.chdir(self.root)
        self.addCleanup(os.chdir,old)
        (self.root/'survey/placements.json').write_text('[]')
        (self.root/'survey/reservations.json').write_text('[]')
        (self.root/'Review/readback.csv').write_text('mesh\n')
        (self.root/'Data/meshes/Argonia/Gideon').mkdir(parents=True,exist_ok=True)
        out=Path(tempfile.mkdtemp(dir=self.temp.name))/'packed'
        def export(folder):
            exporter(folder)
            for name in ('survey/placements.json','survey/reservations.json','Review/readback.csv','Review/packcheck.json'):
                (folder/name).write_text('packed')
            (folder/'Data/meshes/Argonia/Gideon').mkdir(parents=True)
        with patch.dict(sys.modules,packcheck=fake):
            return pack.stage(out,[0,0],pack.policy(),adopt=True,exporter=export),calls

    def test_mesh_folder_follows_namespace(self):
        self.assertEqual(pack.mesh_folder('gideon'),Path('Data/meshes/Argonia/Gideon'))
        self.assertEqual(pack.mesh_folder('fenward'),Path('Data/meshes/Argonia/Fenward'))

    def test_readback_failure_stops_before_adoption(self):
        def differs(out,cameras,root=None):raise AssertionError(('positionMaxUnits',3.5,0,[0,2]))
        before=(self.root/'atlas/city.json').read_bytes()
        with self.assertRaisesRegex(SystemExit,'PACK FAILED: readback differs'):self.stage(differs)
        self.assertEqual((self.root/'atlas/city.json').read_bytes(),before)
        self.assertEqual((self.root/'survey/placements.json').read_text(),'[]')
        self.assertFalse((self.root/'modular').exists())
        def lost(out,cameras,root=None):
            return dict(before=dict(boxes=17,sockets=1,triangles0=1,triangles1=1),after=dict(boxes=16,sockets=1,triangles0=1,triangles1=1),verified={},units='')
        with self.assertRaisesRegex(SystemExit,'PACK FAILED: boxes changed'):self.stage(lost)
        self.assertFalse((self.root/'modular').exists())

    def test_verified_pack_is_adopted(self):
        def same(out,cameras,root=None):
            counts=dict(boxes=17,sockets=1,triangles0=1,triangles1=1)
            return dict(before=counts,after=counts,verified=dict(positionMaxUnits=0.),units='')
        result,calls=self.stage(same)
        self.assertEqual(len(calls),1)
        city=json.loads((self.root/'atlas/city.json').read_text())
        self.assertTrue(any(p.get('mergedStatic') for p in city['pieces'].values()))
        self.assertEqual(len(city['layout']),result['packed']['references'])
        self.assertEqual((self.root/'survey/placements.json').read_text(),'packed')
        self.assertEqual((self.root/'modular/survey/placements.json').read_text(),'[]')
        groups=json.loads((self.root/'survey/groups.json').read_text())
        self.assertEqual(sorted(i for g in groups for i in g),list(range(len(quay()))))
        self.assertEqual(json.loads((self.root/'Review/pack.json').read_text())['readback']['verified'],dict(positionMaxUnits=0.))

def town():
    # Two halls, a tower and a shrunken hall on a kerbed street the city never builds.
    rows=[['Hall',20,10,0,.2,'Town',1,1,1],['Hall',34,12,0,1.1,'Town',1,1,1],['Tower',45,30,0,0,'Town',1,1,1],
          ['Hall',30,30,0,0,'Town',.3,.3,.3],['Hall',70,10,0,0,'Town',1,1.5,1]]
    rows+=[['Kerb',float(10+2.1*i),2,0,0,'Town',1,1,1] for i in range(8)]
    return rows

def big(folder,rows):
    folder=site(folder,rows)
    city=json.loads((folder/'atlas/city.json').read_text())
    data=[bytearray((folder/f'atlas/city{l}.bin').read_bytes()) for l in (0,1)]
    for name,size in {'Hall':[12,8,9],'Tower':[5,5,20]}.items():
        city['pieces'][name]={'hulls':[[0,0,0,*size,1,0,0,0,1,0,0,0,1]],'sockets':[]}
        for level in (0,1):
            corners=box(size);corners[:,2]+=size[2]/2
            city['pieces'][name][str(level)]=[['plaster',len(data[level]),18],['brick',len(data[level])+18*32,18]]
            data[level]+=corners.tobytes()
    (folder/'atlas/city.json').write_text(json.dumps(city))
    for level in (0,1):(folder/f'atlas/city{level}.bin').write_bytes(bytes(data[level]))
    return folder

class ObjectLod(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=big(Path(self.temp.name)/'town',town())

    def survey(self,**changes):
        policy=pack.policy(self.root/'plans/pack.json')
        for key,value in changes.items():policy[key].update(value)
        return pack.survey(self.root,[0,0],policy)

    def test_massing_keeps_bounds_and_drops_the_base(self):
        import objectlod
        corners=box([12,8,9]).astype(float)
        mass=objectlod.massing({'plaster':corners},12)
        points=np.concatenate([v[:,:3] for v in mass.values()])
        np.testing.assert_allclose(points.min(0),[-6,-4,-4.5],atol=1e-3)
        np.testing.assert_allclose(points.max(0),[6,4,4.5],atol=1e-3)
        self.assertEqual(objectlod.count(mass),10)
        uv=np.concatenate([v[:,6:8] for v in mass.values()])
        self.assertTrue((uv>=-1e-6).all() and (uv<=1+1e-6).all())

    def test_large_stock_is_massed_within_budget_by_default(self):
        _,_,_,_,result=self.survey()
        lod=result['objectLod']
        # Four rows reach 512 units. The kerbs and the hall at 0.3 do not.
        self.assertEqual(lod['candidates'],4)
        self.assertEqual([l['level'] for l in lod['levels']],[4,8])
        self.assertTrue(all(l['fits'] for l in lod['levels']))
        self.assertEqual(result['metrics']['lod4BlockTriangles'],lod['levels'][0]['worst'])
        self.assertEqual(result['metrics']['lod8BlockTriangles'],lod['levels'][1]['worst'])
        self.assertEqual(result['fails'],[])
        self.assertEqual(self.survey()[4]['objectLod'],lod)

    def test_site_override_and_budget_failure(self):
        (self.root/'plans').mkdir()
        (self.root/'plans/pack.json').write_text(json.dumps(dict(lod=dict(smallUnits=100))))
        self.assertEqual(self.survey()[4]['objectLod']['candidates'],13)
        fails=self.survey(lod=dict(blockTriangles=[20,30],massing=[[[0,0]],[[0,0]]]))[4]['fails']
        self.assertTrue(any('LOD4 block' in f for f in fails),fails)
        result=self.survey()[4]
        fails=self.survey(budget=dict(lod4BlockTriangles=result['metrics']['lod4BlockTriangles']//2))[4]['fails']
        self.assertTrue(any('lod4BlockTriangles' in f for f in fails),fails)

    @unittest.skipUnless(os.environ.get('NIF_WRITER'),'needs the nifly writer')
    def test_staged_models_read_back(self):
        import objectlod
        site,groups,_,_,result=self.survey()
        packed=json.loads((self.root/'atlas/city.json').read_text())
        packed['layout']=[site.rows[g[0]] for g in groups]
        self.assertTrue(all(len(g)==1 for g in groups if site.rows[g[0]][0] in ('Hall','Tower')))
        lod=objectlod.stage(site.stock,site.rows,groups,packed,result['objectLod']['levels'],512,
                            Path(self.temp.name)/'LOD',Path(os.environ['NIF_WRITER']))
        # The halls at 1 share one model. The stretched hall bakes its own.
        self.assertEqual((lod['models'],lod['files']),(3,6))
        for entry in lod['meshes']:
            for level in entry['levels']:
                back=objectlod.read(Path(self.temp.name)/'LOD'/level['file'])
                self.assertTrue(0<=back['uv'][0] and back['uv'][1]<=1)

    @unittest.skipUnless(os.environ.get('NIF_WRITER'),'needs the nifly writer')
    def test_merged_model_is_massed_in_its_own_frame(self):
        import objectlod
        site=pack.Site(self.root,[0,0])
        rows=site.rows
        # The two full-size halls at different yaws share one packed model in the first hall's frame.
        groups=[[0,1]]+[[i] for i in range(2,len(rows))]
        packed=json.loads((self.root/'atlas/city.json').read_text())
        centre=np.mean([rows[0][1:4],rows[1][1:4]],axis=0).tolist()
        packed['pieces']['FixedHalls']={'0':[],'1':[],'hulls':[],'sockets':[],'mergedStatic':True}
        packed['layout']=[['FixedHalls',*centre,rows[0][4],'Town',1,1,1]]+[rows[g[0]] for g in groups[1:]]
        levels,use=objectlod.blocks(site.stock,rows,site.anchor,pack.DEFAULT['lod'],groups)
        self.assertEqual(len(use),4)
        lod=objectlod.stage(site.stock,rows,groups,packed,levels,512,Path(self.temp.name)/'LOD',Path(os.environ['NIF_WRITER']))
        self.assertEqual(lod['models'],3)
        merged=next(e for e in lod['meshes'] if e['mesh']=='ARGGidFixedHalls')
        self.assertEqual((merged['members'],merged['kept']),(2,2))
        # What the blocks counted is what was written: every model here has one placement.
        self.assertEqual(sum(levels[0]['blocks'].values()),lod['triangles']['4'])

    @unittest.skipUnless(os.environ.get('NIF_WRITER'),'needs the nifly writer')
    def test_site_export_writes_the_tier(self):
        # A new site with no policy file gets its LOD tier from the export itself, named after its own meshes.
        import export,objectlod,site_export
        root=big(Path(self.temp.name)/'halls',town()[:5])
        lod=Path(self.temp.name)/'bundle/LOD'
        out=site_export.pack_exterior(root,dict(refs=[]),Path(self.temp.name)/'bundle/Data/meshes/Argonia/Gideon',
                                      Path(os.environ['NIF_WRITER']),'bay',[0,0,0],[],lod=lod)
        staged=json.loads((lod/'lod.json').read_text())
        self.assertEqual({k:v for k,v in staged.items() if k!='meshes'},out['objectLod'])
        self.assertEqual((staged['models'],staged['files']),(3,6))
        prefix=site_export.mesh_prefix('bay')
        names={prefix+r['mesh'] for r in export.plan(model=json.loads((root/'atlas/city.json').read_text()))[1]}
        for entry in staged['meshes']:
            self.assertIn(entry['mesh'],names)
            for level in entry['levels']:
                self.assertTrue(level['file'].startswith(entry['mesh']+'_lod_'))
                back=objectlod.read(lod/'meshes/Argonia/Gideon'/level['file'])
                self.assertEqual(back['triangles'],level['triangles'])

class Lamps(unittest.TestCase):
    def test_fitted_emitter_roles(self):
        with tempfile.TemporaryDirectory() as temp:
            rows=[['WallLamp',0,0,0,0,'Gate',1,1,1],
                  ['Bollard',1,2,3,np.pi/2,'Quay',2,3,1]]
            root=site(Path(temp)/'court',rows,{'WallLamp':[['light',0,0,0,0]],
                      'Bollard':[['wick',1,0,0,0],['wick',0,1,0,0],['light',0,0,0,0]]})
            policy=root/'pack.json'
            policy.write_text(json.dumps(dict(separate=['Bollard'],
                lights=dict(roles={'WallLamp':None,'Bollard':'wick'}))))
            rules=pack.policy(policy)
            scene=pack.Site(root)
            np.testing.assert_allclose(pack.lamps(scene,pack.DEFAULT['lights']),[[0,0,0]])
            result=pack.survey(root,[0,0],rules)[4]
            lamps=result['lights']['proposals']
            self.assertEqual([(p['row'],p['piece']) for p in lamps],[(1,'Bollard')]*2)
            np.testing.assert_allclose([p['position'] for p in lamps],[[70,280,210],[-140,140,210]])
            self.assertEqual(scene.lib['Bollard']['sockets'][0][0],'wick')
            rules['separate']=[]
            with self.assertRaisesRegex(ValueError,'separate'):
                pack.plan(scene,rules,{})
            for bad in ({'Bollard':'wrong'},{'Absent':None},{'WallLamp':''},[]):
                with self.assertRaises(ValueError):
                    pack.lamps(scene,dict(rules['lights'],roles=bad))


    def test_radius_proposals_relieve_crowded_shapes(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        rows=[['Kerb',float(10+2.1*i),2,0,0,'Quay',1,1,1] for i in range(6)]
        rows+=[['WallLamp',float(10+.9*i),3.5,.5,0,'Quay',1,1,1] for i in range(8)]
        root=site(Path(temp.name)/'lamps',rows,{'WallLamp':[['light',0,0,0,0]]})
        policy=pack.policy(root/'plans/pack.json')
        policy['lights'].update(radius=6*70,floor=1.6*70,limit=3,shadows=2)
        _,_,_,_,result=pack.survey(root,[0,0],policy)
        lights=result['lights']
        self.assertGreater(lights['planningShapesOver'],0)
        self.assertLess(lights['modularShapesOver'],lights['planningShapesOver'])
        self.assertLessEqual(lights['packedShapesOver'],lights['modularShapesOver'])
        radius=np.array([p['radiusUnits'] for p in lights['proposals']])
        self.assertEqual(len(radius),8)
        self.assertTrue(((radius>=1.6*70-.1)&(radius<=6*70)).all())
        self.assertGreater(lights['shortened'],0)
        points=np.array([p['position'] for p in lights['proposals']])
        cast=np.array([p['shadow'] for p in lights['proposals']])
        reached=(np.linalg.norm(points[:,None]-points[None],axis=2)<=radius[None,:])&cast[None,:]
        self.assertLessEqual(reached.sum(1).max(),2)
        self.assertTrue(cast.any())
        self.assertEqual(result['lights'],pack.survey(root,[0,0],policy)[4]['lights'])
        pack.save(result,[],dict(before=np.zeros((0,2)),after=np.zeros((0,2))),root/'Review')
        saved=json.loads((root/'Review/lamps.json').read_text())
        self.assertEqual(saved['lamps'],lights['proposals'])
        self.assertNotIn('proposals',json.loads((root/'Review/pack.json').read_text())['lights'])

def pave(folder,rows,side=20,steps=40):
    # One flat paving part, side metres square in steps by steps quads, with UVs a metre a tile.
    folder=site(folder,rows,{'WallLamp':[['light',0,0,0,0]]})
    city=json.loads((folder/'atlas/city.json').read_text())
    g=np.linspace(-side/2,side/2,steps+1);x,y=np.meshgrid(g,g,indexing='ij')
    q=[(i,j) for i in range(steps) for j in range(steps)]
    corner=lambda i,j:[x[i,j],y[i,j],0,0,0,1,x[i,j],y[i,j]]
    tri=np.array([corner(*c) for i,j in q for c in ((i,j),(i+1,j),(i+1,j+1),(i,j),(i+1,j+1),(i,j+1))],'<f4')
    data=[bytearray((folder/f'atlas/city{l}.bin').read_bytes()) for l in (0,1)]
    city['pieces']['Pave']={'hulls':[[0,0,0,side,side,.2,1,0,0,0,1,0,0,0,1]],'sockets':[]}
    for level in (0,1):
        city['pieces']['Pave'][str(level)]=[['setts',len(data[level]),len(tri)]]
        data[level]+=tri.tobytes()
    (folder/'atlas/city.json').write_text(json.dumps(city))
    for level in (0,1):(folder/f'atlas/city{level}.bin').write_bytes(bytes(data[level]))
    return folder

class Cuts(unittest.TestCase):
    # A square of paving with a pair of lamps in each corner, an arrangement the city never builds.
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        pairs=[(30+sx*a,30+sy*b) for sx in (-1,1) for sy in (-1,1) for a,b in ((7,7),(8,6))]
        rows=[['Pave',30,30,0,0,'Yard',1,1,1]]+[['WallLamp',float(x),float(y),.5,0,'Yard',1,1,1] for x,y in pairs]
        self.root=pave(Path(self.temp.name)/'yard',rows)

    def survey(self,**lights):
        policy=pack.policy(self.root/'plans/pack.json')
        policy['lights'].update(dict(radius=10*70,floor=4*70,limit=3),**lights)
        return pack.survey(self.root,[0,0],policy)

    def test_crowded_ground_is_cut_along_lamp_reach(self):
        site,groups,_,_,result=self.survey()
        lights=result['lights']
        self.assertGreater(lights['uncutShapesOver'],0)
        self.assertEqual((lights['modularShapesOver'],lights['packedShapesOver']),(0,0))
        self.assertIn('Pave',lights['cuts'])
        self.assertGreater(lights['cutShapes'],0)
        self.assertEqual(result['fails'],[])
        # The cut costs exactly the extra shapes the cells make, and no triangle is added.
        self.assertEqual(result['packed']['nearShapes']-result['modular']['nearShapes'],lights['cutShapes'])
        self.assertEqual(result['packed']['nearTriangles'],result['modular']['nearTriangles'])
        # Opt out keeps every part whole and reports the crowding.
        kept=self.survey(cut=[])[4]['lights']
        self.assertEqual((kept['cuts'],kept['cutShapes']),({},0))
        self.assertEqual(kept['packedShapesOver'],lights['uncutShapesOver'])

    def test_cut_keeps_every_triangle_and_written_seams(self):
        site,groups,_,_,result=self.survey()
        out=Path(self.temp.name)/'out'
        policy=pack.policy(self.root/'plans/pack.json')
        consolidate.run(out,[0,0],policy['limit'],policy['span'],groups=groups,source=self.root,cuts=site.cuts)
        city=json.loads((out/'atlas/city.json').read_text())
        piece=city['pieces']['Pave']
        self.assertTrue(piece['cut'])
        (m,start,n),=piece['0']
        runs=piece['seams']['0'][m]
        self.assertEqual(sum(runs),n)
        self.assertEqual(len(consolidate.chunks(n,runs,True)),len(runs))
        self.assertEqual(len(runs),lights_cells:=site.cuts['Pave'][m]**2)
        written=np.fromfile(out/'atlas/city0.bin','<f4').reshape(-1,8)[start//32:start//32+n]
        source=np.fromfile(self.root/'atlas/city0.bin','<f4').reshape(-1,8)
        _,s0,_=json.loads((self.root/'atlas/city.json').read_text())['pieces']['Pave']['0'][0]
        tris=lambda a:sorted(map(bytes,np.ascontiguousarray(a).reshape(-1,24)))
        self.assertEqual(tris(written),tris(source[s0//32:s0//32+n]))
        # Each run is one cell: its triangles sit in one quarter of the square for a grid of two.
        pos=0
        for size in runs:
            c=written[pos:pos+size,:2].reshape(-1,3,2).mean(1);pos+=size
            self.assertTrue(((c.max(0)-c.min(0))<=20/site.cuts['Pave'][m]+1e-3).all())

    def test_mid_cut_opt_in_keeps_near_and_every_mid_triangle(self):
        baseline=self.survey()[4]
        self.assertNotIn('midCuts',baseline['lights'])
        site,groups,_,_,result=self.survey(midCut=[4,3,2])
        lights=result['lights']
        self.assertEqual(lights['midCuts'],{'Pave':{'setts':2}})
        self.assertEqual((lights['midShapesOver'],lights['midCutShapes']),(0,3))
        for key in ('proposals','cuts','cutShapes'):
            self.assertEqual(lights[key],baseline['lights'][key])
        for key in ('nearShapes','nearTriangles','distantTriangles'):
            self.assertEqual(result['packed'][key],baseline['packed'][key])
        self.assertEqual(result['fails'],[])
        out=Path(self.temp.name)/'both'
        policy=pack.policy(self.root/'plans/pack.json')
        consolidate.run(out,[0,0],policy['limit'],policy['span'],groups=groups,
                        source=self.root,cuts=site.cuts,mid_cuts=site.mid_cuts)
        def read(root):
            piece=json.loads((root/'atlas/city.json').read_text())['pieces']['Pave']
            (material,offset,n),=piece['1']
            data=np.fromfile(root/'atlas/city1.bin','<f4',offset=offset,count=n*8)
            return sorted(map(bytes,data.reshape(-1,24))),piece
        tris,piece=read(out)
        self.assertEqual(tris,read(self.root)[0])
        runs=piece['seams']['1']['setts']
        self.assertEqual((len(runs),sum(runs)),(4,3*len(tris)))

    def test_mid_grid_with_a_crowded_centre_fails_closed(self):
        # The middle of a 3x3 cut still picks up lamps from all four corners.
        result=self.survey(midCut=[3])[4]
        self.assertEqual(result['lights']['midCuts'],{})
        self.assertEqual(result['lights']['midShapesOver'],1)
        self.assertIn('mid shapes exceed the light limit',result['fails'])

    def test_bad_mid_grid_is_refused(self):
        for invalid in ([1],[2.5],True):
            with self.assertRaisesRegex(ValueError,'midCut'):
                self.survey(midCut=invalid)

    def test_cut_order_keeps_tangent_seams_whole(self):
        # A part whose UVs flip at x=0 keeps both sides of the welded seam in one cell.
        tri=np.array([[0,0,0,0,0,1,0,0],[1,0,0,0,0,1,1,0],[0,1,0,0,0,1,0,1],
                      [0,0,0,0,0,1,0,0],[0,1,0,0,0,1,0,1],[-1,0,0,0,0,1,1,0],
                      [5,5,0,0,0,1,0,0],[6,5,0,0,0,1,1,0],[5,6,0,0,0,1,0,1]],'<f4')
        order,runs=consolidate.cut_order(tri,2)
        self.assertEqual(sorted(order.tolist()),[0,1,2])
        self.assertEqual(sum(runs),9)
        self.assertEqual(len(runs),2)
        self.assertEqual(sorted(order[:2].tolist()),[0,1])

class Seams(unittest.TestCase):
    def test_shapes_break_between_members(self):
        # A 70,000-corner member is cut where its own mesh is cut, 60,000 corners from its start.
        self.assertEqual(consolidate.chunks(145000,[50000,20000,70000,5000]),
                         [(0,50000),(50000,70000),(70000,130000),(130000,145000)])
        self.assertEqual(consolidate.chunks(130000),[(0,60000),(60000,120000),(120000,130000)])
        with self.assertRaisesRegex(ValueError,'Seams'):consolidate.chunks(10,[4,5])

    def test_members_weld_apart(self):
        import export
        # Two members share one corner exactly. Each keeps its own vertex and so its own tangent.
        tri=np.array([[0,0,0,0,0,1,0,0],[1,0,0,0,0,1,1,0],[0,1,0,0,0,1,0,1]],'<f4')
        rows=np.vstack([tri,tri+np.array([0,1,0,0,0,0,0,1],'<f4')])
        self.assertEqual(len(np.unique(export.weld_key(rows),axis=0)),5)
        keyed=export.weld_key(rows,np.repeat([0,1],3))
        self.assertEqual((keyed.dtype,len(np.unique(keyed,axis=0))),(np.dtype('<f4'),6))

    def test_written_seams_match_costs(self):
        with tempfile.TemporaryDirectory() as temp:
            root=site(Path(temp)/'site',quay(1.1))
            policy=pack.policy(root/'plans/pack.json')
            _,groups,_,_,result=pack.survey(root,[0,0],policy)
            consolidate.run(Path(temp)/'out',[0,0],policy['limit'],policy['span'],groups=groups,source=root)
            city=json.loads((Path(temp)/'out/atlas/city.json').read_text())
            merged=[p for p in city['pieces'].values() if p.get('mergedStatic')]
            self.assertTrue(merged)
            for piece in merged:
                for level in '01':
                    self.assertEqual({m:n for m,_,n in piece[level]},{m:sum(s) for m,s in piece['seams'][level].items()})
            self.assertEqual(consolidate.costs(city['layout'],city['pieces'])['shapes0'],result['packed']['nearShapes'])

class Transfer(unittest.TestCase):
    def run_transfer(self,**env):
        with tempfile.TemporaryDirectory() as temp:
            work=Path(temp)/'city';tools=Path(temp)/'bin'
            for folder in (work/'Data/textures',work/'src',tools,Path(temp)/'scratch'):folder.mkdir(parents=True)
            log=Path(temp)/'log'
            # Stand-in interpreter: record each call and leave the folders the next step moves.
            (tools/'python').write_text('#!/bin/bash\necho "$@" >> "$LOG"\n'
                'case "$1" in -c) echo 7 9;; src/pack.py) mkdir -p "$2/Data/meshes";; src/export.py) mkdir -p "$MESH_OUT";; esac\n')
            (tools/'python').chmod(0o755)
            (work/'src/project.sh').write_text('echo "Project variant in /nowhere"; echo "project PACK=${PACK:-1}" >> "$LOG"\n')
            subprocess.run(['bash',str(ROOT/'targets/skyrim-se/transfer.sh')],cwd=work,check=True,capture_output=True,
                           env=dict(os.environ,PATH=f'{tools}:{os.environ["PATH"]}',LOG=str(log),**env))
            return log.read_text().splitlines()

    def test_packs_by_default_and_opts_out(self):
        lines=self.run_transfer()
        stage=[l for l in lines if l.startswith('src/pack.py')]
        self.assertEqual(len(stage),1)
        self.assertRegex(stage[0],r'/packed --anchor 7 9 --meshes \S+/Data/meshes/Argonia/Gideon$')
        self.assertLess(lines.index(stage[0]),lines.index('project PACK=1'))
        self.assertRegex(lines[-1],r'^src/publish.py \S+/Data /nowhere --source \S+/packed$')
        lines=self.run_transfer(PACK='0')
        self.assertFalse([l for l in lines if 'pack.py' in l])
        self.assertIn('project PACK=0',lines)
        self.assertRegex(lines[-1],r'--source \.$')

    def test_city_flag(self):
        command=[sys.executable,str(ROOT/'tools/city.py')]
        self.assertIn('--modular',subprocess.run(command+['--help'],capture_output=True,text=True).stdout)
        refused=subprocess.run(command+['prepare','--modular'],capture_output=True,text=True)
        self.assertEqual(refused.returncode,2)
        self.assertIn('--modular requires transfer',refused.stderr)
        source=(ROOT/'tools/city.py').read_text()
        self.assertIn("PACK='0' if args.modular else '1'",source)
        self.assertIn("'src/pack.py'),'--check'",source)
        self.assertIn('python src/pack.py --check',(ROOT/'review/review.sh').read_text())

if __name__=='__main__':
    unittest.main()
