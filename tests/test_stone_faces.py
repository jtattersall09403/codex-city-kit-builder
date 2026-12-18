"""Regression checks for the phase-isolated single stone selector."""
import random,unittest
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for path in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia','targets/skyrim-se'):
    sys.path.insert(0,str(root/path))
from fabric import Fabric
import settled_flags

class IsolatedFaceTest(unittest.TestCase):
 def test_original_draws_and_dimensions(self):
  for m,expected in [('flags','freestone'),('splash','worn'),('damp','wet'),('patina','patina'),('basalt','basalt'),('ivory','ivory')]:
   for profile in ('source','game'):
    with self.subTest(material=m,profile=profile):
     f,b=Fabric('FloorProbe',profile=profile),Fabric('FloorProbe',profile=profile)
     rng=f.r
     for j in range(6):
      args=(j*.54,1,-.01,.532,.52,.044,.007)
      b.box(m,*args)
      settled_flags.fitted(f,m,(j,2),*args)
     self.assertIs(f.r,rng)
     self.assertEqual(f.r.getstate(),b.r.getstate())
     self.assertEqual(f.hulls,b.hulls)
     self.assertEqual(set(f.faces),{expected})
     self.assertEqual([p.tobytes()for p,q,s in b.faces[m]],[p.tobytes()for p,q,s in f.faces[expected]])
     if m==expected:
      self.assertEqual([s for p,q,s in b.faces[m]],[s for p,q,s in f.faces[m]])
     elif m=='flags':
      self.assertEqual(len({s for p,q,s in f.faces[expected]}),6)
 def test_long_wearing_stone(self):
  args=(0.,0.,.121,.273,1.687,.080,.009)
  for profile in ('source','game'):
   p=Fabric('Paver',profile=profile)
   q=Fabric('Paver',profile=profile)
   r=Fabric('Paver',profile=profile)
   p.box('flags',*args,hit=True)
   settled_flags.fitted(q,'flags',(0,0),*args,hit=True)
   settled_flags.fitted(r,'flags',(0,0),*args,hit=True,as_course=True)
   def xyz(obj,m):
    return [v.tobytes() for v,_,_ in obj.faces[m]]
   self.assertEqual(xyz(p,'flags'),xyz(q,'freestone'))
   self.assertNotEqual(xyz(q,'freestone'),xyz(r,'freestone'))
   self.assertEqual(q.hulls,p.hulls)
   self.assertEqual(q.r.getstate(),p.r.getstate())

 def test_material_defaults_and_failure(self):
  for m in ('flags','splash','damp'):
   self.assertEqual(settled_flags.single(m,worn=True),'worn')
  f=Fabric('FloorProbe')
  rng=f.r
  with self.assertRaises(TypeError):settled_flags.fitted(f,'flags',(2,2),1)
  self.assertIs(f.r,rng)
if __name__=='__main__':unittest.main()
