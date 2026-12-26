import math,sys,unittest
from pathlib import Path
import numpy as np
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/p) for p in ('kits/core','cities/gideon')]
from fabric import Fabric
import coats
def bay(f):
 f.face('ochre',[(-1.6,0,0),(1.6,0,0),(1.6,0,3.4),(-1.6,0,3.4)],(.1,.2));f.face('oak',[(0,0,0),(1,0,0),(1,0,1)]);f.hit(0,0,1.7,3.2,.3,3.4)
class Coats(unittest.TestCase):
 def test_a_coat_moves_the_marks_and_nothing_else(self):
  lib={'ochrelight':bay};coats.install(lib,[]);self.assertEqual(sorted(lib),['ochrelight','ochrelightCoat2','ochrelightCoat3'])
  made=[]
  for k in sorted(lib):f=Fabric(k,0);lib[k](f);made.append(f)
  for f in made[1:]:
   self.assertEqual(f.key,'ochrelight');self.assertEqual(f.hulls,made[0].hulls)
   for m in ('ochre','oak'):np.testing.assert_array_equal(f.faces[m][0][0],made[0].faces[m][0][0])
   self.assertEqual(f.faces['oak'][0][2],made[0].faces['oak'][0][2])
  self.assertEqual(len({f.faces['ochre'][0][2] for f in made}),3)
 def test_touching_bays_differ_and_places_stay(self):
  rows=[('ochrelight',3.2*i,0.,3.4*j,0.,'Shop',1,1,1) for i in range(7) for j in range(3)]+[('ochreentry',0.,-9.,0.,0.,'Shop',1,1,1)]
  was=list(rows);lib={'ochrelight':bay};coats.install(lib,rows)
  self.assertEqual([r[1:] for r in rows],[r[1:] for r in was]);self.assertEqual(rows[-1],was[-1])
  for i,a in enumerate(rows[:-1]):
   for b in rows[:i]:
    if math.dist(a[1:4],b[1:4])<3.45:self.assertNotEqual(a[0],b[0],(a,b))
if __name__=='__main__':unittest.main()
