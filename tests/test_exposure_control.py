"""One neutral baseline, repeatable placement controls, continuous ground colour."""
import json, os, sys, unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'kits/materials'))
import finish,soiling,finish_choice

class Deposits(unittest.TestCase):
 def setUp(self):
  self.plan=ROOT/'cities/gideon/soil.json'
  env=patch.dict(os.environ,SOIL_PLAN=str(self.plan))
  env.start()
  self.addCleanup(env.stop)

 def sample(self,material='freestone',key=None,locale='quay',x=0,strength=1):
  xyz=np.zeros((100,3),'f')
  xyz[:,0]=x
  xyz[:,1]=np.linspace(-1,1,len(xyz))
  xyz[:,2]=np.linspace(0,3,len(xyz))
  norm=np.zeros_like(xyz)
  norm[:,0]=1
  return soiling.rgb(material,xyz,norm,(xyz.min(0),xyz.max(0)),locale,strength,key=key)

 def test_full_coverage(self):
  self.assertEqual(set(soiling.MATERIALS),set(finish.profiles) | set(finish.STAINS))
  for m in soiling.MATERIALS:
   a=self.sample(m)
   self.assertTrue(np.isfinite(a).all())
   self.assertGreater(a.min(),0)
   self.assertLess(a.max(),1)
   self.assertTrue(np.all(self.sample(m,strength=0)==1))
   self.assertTrue(np.all(self.sample(m,locale='clean')==1))
   self.assertTrue(np.all(self.sample(m,strength=2)<=a))

 def test_locale_and_bed(self):
  self.assertEqual(soiling.resolve('Water','Bank'),'quay')
  self.assertEqual(soiling.resolve('Water','Water'),'clean')
  self.assertLess(self.sample().mean(),self.sample(locale='civic').mean())
  self.assertLess(self.sample()[:12].mean(),self.sample(key='plasterlight')[:12].mean())

 def test_seams(self):
  for left,right,d in [('LaneW1S1','LaneE0S1',12),('YardW1N0','YardE0N0',9.5),('Bank','Bank',2.4)]:
   np.testing.assert_allclose(self.sample(key=left,x=d),self.sample(key=right,x=-d),atol=1e-5)

 def test_material_only(self):
  with TemporaryDirectory() as tmp:
   p=Path(tmp)/'soil.json'
   conf=json.loads(self.plan.read_bytes())
   conf['materials']={'oak':[0,0]}
   p.write_text(json.dumps(conf))
   stone=self.sample()
   with patch.dict(os.environ,SOIL_PLAN=str(p)):
    np.testing.assert_array_equal(stone,self.sample())
    np.testing.assert_array_equal(self.sample('oak'),np.ones_like(stone))

 def test_opt_in(self):
  source={'oak':object(),'endgrain':object(),'iron':object()}
  self.assertIs(source,finish_choice.apply('Davit',source,{}))
  chosen=finish_choice.validate({'weatheredOakWithEnds':['A']})
  cooked=finish_choice.apply('A',source,chosen)
  for before,after in [('oak','greyoak'),('endgrain','greycross'),('iron','iron')]:
   self.assertIs(source[before],cooked[after])
  with self.assertRaises(ValueError):
   finish_choice.validate({'weatheredOak':['A'],'weatheredOakWithEnds':['A']})
