"""Exercise the public planner on an invented court, without a baked district."""
from pathlib import Path
import math, sys, tempfile, unittest
import numpy as np
import shapely as sh

ROOT = Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','cities/gideon','review'):
    sys.path.insert(0,str(ROOT/path))
import ground_dress as gd
from ground_fittings import KIT

def court(angle=0):
    def loc(u,v):
        return [*gd.offset(3,-6,angle,u,-v),1.]
    site=dict(homes=[dict(name='Warehouse',centre=loc(0,1),yaw=angle,
              bays=[5,2],doors=[[*loc(0,-2.2),angle]])],
              roads={'Passage':[loc(-25,-8),loc(25,-8)]})
    outline=sh.Polygon([loc(x,y)[:2] for x,y in [(-24,-16),(24,-16),(24,18),(-24,18)]])
    area=dict(name='Fish court',kind='yard',material='damp',centre=loc(-12,15),geometry=sh.geometry.mapping(outline))
    walks={'Slip':[loc(-13,-16),loc(-13,18)]}
    return site,[area],walks

class Ground(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'plate.bin'
        data=np.zeros((6,8),dtype='<f4')
        data[:,:2]=np.array([[-40,-40],[40,-40],[40,40],[-40,-40],[40,40],[-40,40]])
        data.tofile(self.path)
        self.scene=dict(layout=[['YardA',0,0,1,0,'Plate',1,1,1]],pieces={'YardA':{'0':[['wash',0,6]]}})

    def solve(self,angle=0,kit=KIT,seed=129):
        return gd.plan(self.scene,self.path,*court(angle),lambda k:4.,kit,seed=seed)['placements']

    def test_clearance(self):
        rows=self.solve()
        self.assertGreater(len(rows),10)
        site,zones,walks=court()
        excluded=list(gd.exclusions(site,zones,[],walks,lambda k:4.))
        self.assertIn('walk/Slip',[name for name,_,_ in excluded])
        self.assertIn('entrance/Warehouse/0',[name for name,_,_ in excluded])
        for i,r in enumerate(rows):
            self.assertAlmostEqual(r['pose'][2],1.,places=5)
            self.assertEqual(r['support'],[0])
            for name,shape,margin in excluded:
                self.assertGreater(sh.Point(r['pose'][:2]).distance(shape)-r['radius'],margin,name)
            for s in rows[:i]:
                self.assertGreaterEqual(math.dist(r['pose'][:2],s['pose'][:2]),10 if s['key']==r['key'] else 4.4)
            self.assertEqual(KIT[r['key']]['kind']=='guard',r['context']=='corner')

    def test_frame_and_order(self):
        rows=self.solve()
        self.assertEqual(rows,self.solve(kit=dict(reversed(list(KIT.items())))))
        self.assertNotEqual(rows,self.solve(seed=130))
        turn=.61
        rotated=self.solve(turn)
        self.assertEqual([(r['slot'],r['key']) for r in rows],[(r['slot'],r['key']) for r in rotated])
        for a,b in zip(rows,rotated):
            x,y,_,theta=a['pose']
            np.testing.assert_allclose(b['pose'][:2],gd.offset(3,-6,turn,x-3,-6-y),atol=1e-7)
            self.assertAlmostEqual(math.cos(b['pose'][3]-theta-turn),1.)

    def test_intervening_layer_and_excess_grade(self):
        self.scene['layout'].append(['Bench',0,0,1.01,0,'Bench',1,1,1])
        self.scene['pieces']['Bench']=self.scene['pieces']['YardA']
        self.assertEqual(self.solve(),[])
        self.scene['layout'].pop()
        data=np.fromfile(self.path,dtype='<f4').reshape(-1,8)
        data[:,2]=data[:,1]*.16
        data.tofile(self.path)
        self.assertEqual(self.solve(),[])

    def test_bevel_seam(self):
        # A broad flat sample divided at a real tile joint cannot be bedded
        # as a single slab. Continuous computational chunks may meet there.
        def split(scene,path,points):
            return np.ones(len(points)), np.arange(len(points))%2
        for floor,accept in [('Apron',False),('LaneA',True)]:
            scene=dict(layout=[[floor,i,0,0,0,'Plate',1,1,1] for i in (0,1)])
            rows=gd.plan(scene,None,*court(),lambda k:4.,KIT,trace=split)['placements']
            self.assertEqual(bool(rows),accept)

    def test_isolated_yard(self):
        site,zones,walks=court()
        rows=gd.plan(self.scene,self.path,dict(homes=[],roads={}),zones,{},lambda k:4.,KIT)['placements']
        self.assertTrue(rows)
        self.assertEqual({r['context'] for r in rows},{'edge'})
        self.assertFalse(any(KIT[r['key']]['kind']=='guard' for r in rows))

if __name__=='__main__':unittest.main()
