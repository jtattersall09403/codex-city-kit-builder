"""Source plumes and cross-district paving must agree across modular joins."""
import json,os,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'kits/materials'))
import soil_sources, soiling, soil_beds

class Layer(unittest.TestCase):
 def setUp(self):
  self.plan=ROOT/'cities/gideon/soil.json'
  env=patch.dict(os.environ, SOIL_PLAN=str(self.plan))
  env.start()
  self.addCleanup(env.stop)

 def test_hood(self):
  at=soil_sources.attenuation
  p=[[-3.58,-.50,1.71],[-3.58,-.50,3.426],[-3.1875,.511,3.426],[.2,1.,3.426]]
  np.testing.assert_allclose(at('SmithyShop','brick',p),[1.15,.48,1.25,.48],atol=1e-6)
  self.assertEqual(at('SmithyShop','amber',p),1.)
  self.assertEqual(at('Grille','brick',p),1.)
  with TemporaryDirectory() as tmp,patch.dict(os.environ,SOIL_PLAN=str(Path(tmp)/'soil.json')):
   self.assertEqual(at('SmithyShop','brick',p),1.)
   (Path(tmp)/'soil-sources.json').write_text(json.dumps(dict(sources={'SmithyShop':dict(base=.4,exclude=[],plumes=[[[0,0,0,1,1,1,.25]]*2])})))
   with self.assertRaises(ValueError):at('SmithyShop','brick',p)

 def test_district_seam(self):
  for left,right,d in [('LaneW1S1','LaneE0S1',12),('YardW1N0','YardE0N0',9.5)]:
   self.assertAlmostEqual(soil_beds.origin(right)[0]-soil_beds.origin(left)[0],2*d)
   def side(key,x):
    xyz=np.zeros((70,3),'f');xyz[:,0]=x;xyz[:,1]=np.linspace(-d,d,len(xyz))
    normals=np.zeros_like(xyz);normals[:,2]=1
    return soiling.rgb('flags',xyz,normals,(xyz.min(0),xyz.max(0)),'paving',key=key)
   np.testing.assert_allclose(side(left,d),side(right,-d),atol=1e-6)

 def test_profiles(self):
  d=soiling.config()
  self.assertGreater(len(d['marks']),0)
  x,y=np.array([[-75,13],[800,1000]],dtype='f').T
  fields=soiling.pavement(d,x,y)
  np.testing.assert_allclose(fields[1],d['profiles']['paving'],atol=1e-6)
  self.assertGreater(fields[0,0],fields[1,0])
  np.testing.assert_allclose(soiling.pavement(dict(d,marks=d['marks']*2),x,y),fields,atol=1e-6)
