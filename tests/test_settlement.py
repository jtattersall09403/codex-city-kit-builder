import json, math, sys, unittest
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
for name in ['kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia']:
    sys.path.insert(0,str(root/name))
import settlement, relief, finish, polish
from fabric import Fabric

def plan():
    return json.loads((root/'examples/madderbank.json').read_text())

class Streets(unittest.TestCase):
    def test_independent(self):
        rows, _, data, views = settlement.design(plan())
        self.assertEqual(len(data['houses']),6)
        self.assertEqual(len(views),17)
        for prefix in ('Dormer','Soaker'):
            self.assertEqual(sum(p[0].startswith(prefix) for p in rows),2)
        self.assertEqual(sum(p[0]=='Plinth' for p in rows),
                         sum(math.prod(h['bays']) for h in data['houses'].values()))
        lib=settlement.registry(rows)
        self.assertFalse({p[0] for p in rows}-lib.keys())
        self.assertEqual(sum(p[0]=='Leaf' for p in rows),6)
        self.assertEqual(sum(p[0]=='Stoop' for p in rows),6)

    def test_matching_cells(self):
        import housing
        for raw in (plan(), housing.regression()):
            rows,_,site,_=settlement.design(raw)
            jobs,lib=housing.assemble(rows,site)
            self.assertEqual(set(jobs),set(site['houses']))
            for host,r in jobs.items():
                self.assertIn(r['shell'],lib)
                self.assertEqual(r['slot'],site['houses'][host]['loadSlot'])

    def test_move_and_reverse(self):
        spec=plan()
        spec['datum']=4.28
        street=spec['streets'][0]
        street['axis']=[[173.33,-82.11],[162.34,-121.71]]
        street['width']=7.15
        street['runs'][1]['offset']=2.11
        _,_,site,_=settlement.design(spec)
        for k,h in site['houses'].items():
            a,b=np.array(street['axis'])
            door=np.array(h['door'][:2])
            toe=np.array(h['approach'][:2])
            n=np.array(h['outward'])
            self.assertAlmostEqual(float(n@(b-a)),0)
            self.assertAlmostEqual(float(n@(a-door)),7.15/2+1.38)
            self.assertAlmostEqual(float(n@(toe-door)),.81)
            self.assertAlmostEqual(h['door'][2],4.639)

    def test_invalid(self):
        for bad in ['side','duplicate','crossing','overflow','offset']:
            spec=plan()
            axis=spec['streets'][0]
            run=axis['runs'][0]
            if bad=='side':run['side']=0
            if bad=='duplicate':run['plots'][0]['name']='Factor'
            if bad=='overflow':run['plots'][1]['width']=12
            if bad=='crossing':spec['streets'].append(dict(id='Across',axis=[[0,-34],[0,12]],width=3))
            if bad=='offset':run['offset']=-1
            with self.subTest(case=bad),self.assertRaises(ValueError):
                settlement.design(spec)

class Construction(unittest.TestCase):
    def test_all_materials(self):
        scales=json.loads((root/'kits/materials/scales.json').read_text())
        self.assertFalse(set(scales)-relief.lookup.keys())
        self.assertFalse(set(scales)-finish.profiles.keys())
        for m in scales:
            family=relief.lookup[m]
            self.assertGreater(polish.edge(m,0,.12),0)
            self.assertEqual(len(relief.params[family]),4)
            for r in [.004,.062,.224,1.735]:
                n=polish.circle(r,6,m)
                self.assertLessEqual(2*r*math.sin(math.pi/n),.035)
                self.assertLessEqual(r*(1-math.cos(math.pi/n)),.00072)

    def test_cast_and_turned_stock(self):
        scales=json.loads((root/'kits/materials/scales.json').read_text())
        def cast():
            f=Fabric('Variation')
            f.turn('oak',0,0,[(.05,.065),(.124,.09),(.2,.054)],6)
            f.arch('freestone',.31,.6,.51,.42,.075,.12,7,.244)
            polish.loop(f,'bronze',.2,-.09,.3,.052,.006)
            f.box('iron',0,.18,.24,.1,.027,.306,hit=True)
            return f.pack(scales), f.hulls
        a,h=cast()
        b,_=cast()
        self.assertEqual(len(h),1)
        for mat,p in a.items():
            self.assertTrue(np.isfinite(p).all())
            self.assertTrue(np.array_equal(p,b[mat]))
            self.assertTrue(np.allclose(np.linalg.norm(p[:,3:6],axis=1),1,atol=.0001))
            self.assertGreater(len(p),40)

class SharedFabrication(unittest.TestCase):
    def test_lip_and_bead(self):
        knots=[(0,.032),(.018,.055),(.045,.057),(.075,.041),(.089,.041)]
        for m in ('iron','oak','patina','fired','amber','wicker'):
            curve=polish.cut_profile(knots,m)
            self.assertEqual((curve[0],curve[-1]),(knots[0],knots[-1]))
            self.assertGreater(len(curve),len(knots))
            self.assertTrue(all(a[0] < b[0] for a,b in zip(curve,curve[1:])))
            self.assertLessEqual(max(r for z,r in curve),.057)
            self.assertGreaterEqual(polish.circle(.053,7,m),32)

    def test_swept_bar(self):
        from collections import Counter
        import fittings
        for kind in ('hoop','scroll'):
            f=Fabric('Smith')
            if kind=='hoop':
                fittings.hoop(f,0,.14,.52,.103,.014)
            else:
                fittings.bend(f,'iron',[(0,0,0),(0,.03,.08),(0,.07,.15),(0,.19,.15)],.015)
            # All edges pair with the opposite winding. There must be no cap
            # between links and no gap around a closed bend or a UV split.
            sides=Counter()
            for p,q,_ in f.faces['iron']:
                self.assertTrue(np.isfinite(q).all())
                for a,b in zip(np.roll(p,1,axis=0),p):
                    sides[(tuple(a),tuple(b))]+=1
            for edge,n in sides.items():
                self.assertEqual((n,sides[edge[::-1]]),(1,1))

    def test_wicket(self):
        from fittings import wicket
        for span in (1.21,1.5,2):
            f=Fabric('Gate')
            self.assertEqual(wicket(f,half=span,top=2.25,bottom=1.05,opening=.98,right=.42),
                             (-.49,.49,1.05,2.25))
            for faces in f.faces.values():
                for p,q,_ in faces:
                    self.assertGreaterEqual(np.min(abs(p[:,0])),.47)
                    if np.min(p[:,0])>.45:self.assertGreaterEqual(np.min(p[:,2]),1.469)
        with self.assertRaises(ValueError):
            wicket(Fabric('Short'),half=.56,opening=1.,top=2.,bottom=1.)

class SiteRecords(unittest.TestCase):
    """new-site writes the survey and plan records the generic site checks read, only for subjects it has."""
    def wharf(self):
        # Unseen arrangement: a turned street, a lighter berth, a canoe slip, a landing wherry and a ring.
        return dict(name='Wharfside',datum=1.6,streets=[dict(id='Quay',axis=[[0,0],[26,-6]],width=4.8,
            runs=[dict(id='Front',side=1,depth=2,plots=[dict(name='Chandler',width=3,levels=2),dict(name='Net',width=2,levels=2)])])],
            site=[dict(id='Berth1',recipe='berth',pose=[13,-24,0,0],parameters=dict(craft='lighter')),
                  dict(id='Reeds',recipe='slip',pose=[-14,-26,0,90],parameters=dict(craft='Canoe')),
                  dict(id='Ferry',recipe='landing',pose=[40,-20,0,-30],parameters=dict(craft='Wherry')),
                  dict(id='Ring',recipe='arena',pose=[13,48,1.6,0],parameters=dict(runs=[dict(start=9,uses=['gate']),dict(start=27,uses=['gate'])]))],
            plans={'open-yards':dict(band=dict(widths='x.y'),yards=[])})

    def test_records(self):
        spec=self.wharf()
        rows,_,data,_=settlement.design(spec)
        out=settlement.records(spec,rows,data)
        self.assertEqual(set(out),{'survey/district.json','survey/fleet.json','plans/arena.json','plans/open-yards.json'})
        homes={h['name']:h for h in out['survey/district.json']['homes']}
        self.assertEqual(set(homes),set(data['houses']))
        for k,h in homes.items():
            self.assertEqual(h['doors'],[data['houses'][k]['leaf']])
            self.assertAlmostEqual(h['yaw'],math.radians(data['houses'][k]['yawDegrees']))
        self.assertEqual(out['survey/district.json']['roads']['Quay'],data['streets']['Quay']['axis'])
        boats={b['name']:b for b in out['survey/fleet.json']}
        self.assertEqual(set(boats),{'Berth1','Reeds','Ferry'})
        self.assertEqual((boats['Berth1']['type'],boats['Berth1']['draft']),('lighter',1.53))
        # The canoe lands 5.78 m in from its slip head on the hull's local +Y, at the shoe tread.
        np.testing.assert_allclose(boats['Reeds']['landing'],[-14-(7.236-5.78),-26,.462],atol=1e-9)
        # The wherry is boarded from the last stage tread, 1.48 m out from the stage origin.
        a=math.radians(-30)
        np.testing.assert_allclose(boats['Ferry']['stage'],[40-1.48*math.sin(a),-20+1.48*math.cos(a),.468],atol=1e-9)
        ring=out['plans/arena.json']
        self.assertEqual((ring['centre'],ring['source']),([13,48,1.6],'Ring'))
        self.assertEqual(ring['runs'],spec['site'][3]['parameters']['runs'])

    def test_street_only_site_has_no_water_or_ring(self):
        rows,_,data,_=settlement.design(plan())
        self.assertEqual(set(settlement.records(plan(),rows,data)),{'survey/district.json'})

    def test_vessel_subject(self):
        import tempfile
        sys.path.insert(0,str(root/'review'))
        import site_checks
        with tempfile.TemporaryDirectory() as tmp:
            site=Path(tmp)
            for name,obj in [('atlas/city.json',{}),('survey/catalogue.json',{}),('survey/fleet.json',[dict(name='Berth1')]),
                             ('rooms/index.json',dict(Inn=dict(exterior='Copper/Inn')))]:
                (site/name).parent.mkdir(exist_ok=True);(site/name).write_text(json.dumps(obj))
            rows={n:(argv,missing) for n,argv,missing in site_checks.plan(site)}
            self.assertTrue(rows['moorings'][0])
            self.assertIsNone(rows['vesselfit'][0])
            self.assertEqual(rows['vesselfit'][1],[site_checks.SUBJECTS['vesselfit'][0]])
            (site/'rooms/index.json').write_text(json.dumps(dict(Hold=dict(exterior='Berth1'))))
            self.assertTrue(dict((n,a) for n,a,_ in site_checks.plan(site))['vesselfit'])

if __name__=='__main__':unittest.main()
