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
        self.assertEqual(len(rows),244)  # Lane chunks are added when baking the road network.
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
