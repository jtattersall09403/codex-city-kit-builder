"""Opt-in stock profile LOD: no SDK, trained renderer or game required."""
import json
from pathlib import Path
import sys, tempfile, unittest
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'targets/skyrim-se'))
import objectlod, pack, profilelod
from test_pack import box

def cuboid(c,s):
    r=box(s).astype(float)
    r[:,:3]+=c
    return r

def project(parts,axis):
    q=np.concatenate([v[:,:3].reshape(-1,3,3) for v in parts.values()])[:,:,[i for i in range(3) if i!=axis]]
    return unary_union([Polygon(t) for t in q if Polygon(t).area>1e-9])

def test_geometry():
    return {'ashlar':np.concatenate([cuboid((x,0,1.5),(1,1,3)) for x in (-1.5,1.5)]+[
               cuboid((0,0,3.5),(4,1,1)),
               cuboid((-1.5,0,4.35),(.55,.55,.7)),cuboid((1.5,0,4.35),(.55,.55,.7))]),
            'splash':np.concatenate([cuboid((x,0,.5),(1,.95,1)) for x in (-1.5,1.5)])}

class ProfileLOD(unittest.TestCase):
    def setUp(self):
        self.spec={'axis':1,'crown':4.,'stone':['ashlar'],'merges':{},'occlude':{'ashlar':['splash']}}
        self.parts=test_geometry()

    def test_openings_and_material_priority(self):
        g=profilelod.profile_massing(self.parts,.04,self.spec)
        a,b=project(self.parts,1),project(g,1)
        self.assertGreater(a.intersection(b).area/a.union(b).area,.99)
        self.assertAlmostEqual(project({'ashlar':g['ashlar']},1).intersection(project({'splash':g['splash']},1)).area,0.)
        self.assertGreater(len(g['splash']),0)
        self.assertTrue(all(np.isfinite(v).all() and v[:,6:].min()>=-1e-8 and v[:,6:].max()<=1+1e-8 for v in g.values()))

    def test_policy_explicit_and_rotation_scale(self):
        p=[];rows=[];off=0
        for m,v in self.parts.items():
            p.append([m,off,len(v)]);rows.append(v);off+=32*len(v)
        lib={'Gate':{'1':p},'MovingBar':{'1':p}}
        stock=objectlod.Stock({'pieces':lib},[None,np.concatenate(rows).astype('<f4')])
        before=stock.mass('Gate',(1.,1.,1.),[6,3])
        stock.configure({'profiles':{'Gate':self.spec},'exclude':['MovingBar']})
        row=['MovingBar',0,0,0,0,'test',1,1,1]
        self.assertFalse(objectlod.qualifies(stock,row,0))
        g=stock.mass('Gate',(1.,1.,2.),[6,3])
        h=stock.mass('Gate',(1.,1.,2.),[6,3],turn=np.pi/2)
        self.assertTrue(np.allclose(np.concatenate([v[:,:3] for v in h.values()]),np.concatenate([v[:,:3]@objectlod.rotation(np.pi/2).T for v in g.values()])))
        stock.configure(objectlod.DEFAULT)
        after=stock.mass('Gate',(1.,1.,1.),[6,3])
        self.assertTrue(before.keys()==after.keys() and all(np.array_equal(before[m],after[m]) for m in before))
        self.assertTrue(objectlod.qualifies(stock,row,0))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'pack.json';p.write_text(json.dumps({'lod':{'profiles':{'Gate':self.spec},'exclude':['MovingBar']}}))
            policy=pack.policy(p)['lod'];self.assertEqual(policy['profiles']['Gate'],self.spec)
            self.assertEqual(policy['exclude'],['MovingBar'])
            self.assertNotIn('profiles',pack.DEFAULT['lod'])

    def test_shared_depth_reduces_side_overfill(self):
        pieces={'ashlar':np.concatenate([cuboid((0,0,.5),(2,2,1)),cuboid((0,0,2),(2,1,2)),cuboid((-.65,0,3.3),(.4,.6,.6)),cuboid((.65,0,3.3),(.4,.6,.6))]),
                'splash':cuboid((0,0,.5),(2,1.9,1))}
        spec={'axis':1,'crown':3.,'stone':['ashlar'],'merges':{},'occlude':{'ashlar':['splash']}}
        a=profilelod.profile_massing(pieces,.04,spec)
        b=profilelod.profile_massing(pieces,.04,{**spec,'side':['ashlar','splash']})
        orig=project(pieces,0);A=project(a,0);B=project(b,0)
        old=orig.intersection(A).area/orig.union(A).area;new=orig.intersection(B).area/orig.union(B).area
        self.assertGreater(new,.95)
        self.assertGreater(new,old)
        self.assertGreater(project(b,1).intersection(project(pieces,1)).area/project(b,1).union(project(pieces,1)).area,.99)
        self.assertTrue(all(np.isfinite(v).all() and v[:,6:].min()>=-1e-8 and v[:,6:].max()<=1+1e-8 for v in b.values()))

    def test_explicit_per_level_caps_preserve_other_stock(self):
        v=np.concatenate(list(self.parts.values())).astype('<f4')
        lib={k:{'1':[['ashlar',0,len(v)]]} for k in ('Gate','Other')}
        stock=objectlod.Stock({'pieces':lib},[None,v])
        rows=[[k,10*i,0,0,0,'test',1,1,1] for i,k in enumerate(lib)]
        pol={**objectlod.DEFAULT,'smallUnits':0,'profiles':{'Gate':self.spec},'profileCaps':{'8':{'Gate':1}}}
        levels,_=objectlod.blocks(stock,rows,[8192,8192],pol)
        self.assertEqual(levels[0]['choice']['Gate'],levels[0]['choice']['Other'])
        self.assertEqual(levels[1]['choice']['Gate'],[12,1])
        self.assertEqual(levels[1]['choice']['Other'],[12,3])
        with self.assertRaises(ValueError):stock.configure({**pol,'profileCaps':{'8':{'Other':1}}})
        with self.assertRaises(ValueError):stock.configure({**pol,'profileCaps':{'8':{'Gate':-1}}})
        with self.assertRaises(ValueError):stock.configure({**pol,'profileCaps':{'16':{'Gate':1}}})
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'pack.json';p.write_text(json.dumps({'lod':{'profileCaps':{'8':{'Gate':1}}}}))
            self.assertEqual(pack.policy(p)['lod']['profileCaps'],{'8':{'Gate':1}})
            self.assertNotIn('profileCaps',pack.DEFAULT['lod'])

    def test_reject_bad_profiles(self):
        for patch in ({'axis':2},{'crown':float('nan')},{'axis':'1'},{'merges':{'a':'b','b':'c'}},{'occlude':{'ashlar':['ashlar']}},{'parapet':5.},{'side':['ashlar','ashlar']},{'sideSolo':[[]]}):
            with self.assertRaises(ValueError):profilelod.validate({**self.spec,**patch})

if __name__=='__main__':unittest.main()
