"""Cargo linings stay inside the flat strakes of their own built hull."""
import json,sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for part in ('kits/core','kits/blackwood','review'):sys.path.insert(0,str(ROOT/part))
from fabric import Fabric
import boats,hold
from vesselfit import proud

def triangles(f):
 return np.array([[p[0],p[i],p[i+1]] for faces in f.faces.values() for p,*_ in faces for i in range(1,len(p)-1)],dtype=float)

def pair(spec):
 hull=Fabric('Hull',0);boats.hull(hull,spec['length'],spec['beam'],spec['draft'],spec['freeboard'])
 room=Fabric('Hold',0);hold.cargo(room,spec)
 lining=triangles(room).reshape(-1,3)+[0,0,spec['freeboard']-spec['transform'][2]]
 return triangles(hull),lining

class HoldFit(unittest.TestCase):
 def test_site_holds(self):
  plans=json.loads((ROOT/'cities/gideon/holds.json').read_text())
  for name in ('Soulrest hold','Salt hold'):
   with self.subTest(name):
    skin,lining=pair(plans[name])
    cells,worst,_,_,least=proud(skin,lining,True)
    self.assertEqual(cells,0,worst)
    # Plank and frame stand inside the skin, not on it. Packing moves a face by a few millimetres.
    self.assertGreater(least,.02)
 def test_unseen_section(self):
  # A deeper, narrower hull with the generic rise, off-centre hatch and other frame pitch.
  spec=dict(kind='cargo',length=15.1,beam=4.3,draft=1.12,freeboard=1.21,mast=-1.31,pitch=.93,
            transform=[1.52,.31,2.1,0],arrival=[1.52,-.2,.03,0])
  skin,lining=pair(spec)
  cells,worst,_,_,least=proud(skin,lining,True)
  self.assertEqual(cells,0,worst);self.assertGreater(least,.02)
  # The old smooth section minus a plank is caught. Widen every station by 90 mm.
  wide=lining.copy();wide[:,1]+=np.sign(wide[:,1])*.09*(np.abs(wide[:,1])>.8)
  self.assertGreater(proud(skin,wide)[0],0)
  self.assertEqual(boats.skin(15.1,4.3,1.12,1.21)(40,0),0)

if __name__=='__main__':unittest.main()
