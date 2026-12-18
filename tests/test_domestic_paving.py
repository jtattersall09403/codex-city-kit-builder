"""Fitted flags have one joint system and retain all original seats."""
import unittest,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
 sys.path.insert(0,str(root/path))
from fabric import Fabric
import homestead

def historical(f,W,D,m):
 B=f.box
 B('flags',0,0,-.094,W*2,D*2,.188,hit=True)
 if f.lod:return
 p=.4 if m=='clay' else .5333333333333333
 for j in range(round(D*2/p)):
  for i in range(round(W*2/p)):
   v=f.r.random();x=(i+.5)*p-W;y=(j+.5)*p-D
   if v<.041:
    for a in (-1,1):
     for b in (-1,0,1):
      B('clay' if a*b!=1 else 'umber',x+a*p*.249,y+b*p/3,-.009,p*.5-.007,p/3-.006,.042,.006)
   else:
    tile=m if v>.267 else ('umber' if m=='clay' else 'basalt' if m=='damp' else 'flags')
    B(tile,x,y,f.r.uniform(-.013,-.007),p-.007,p-.007,.044,.007)

class WearingStones(unittest.TestCase):
 def test_match_physical_cuts(self):
  for stone in ('flags','patina','clay','damp'):
   for lod in (0,1):
    a,b=(Fabric('Home20',lod,profile='game')for _ in range(2))
    historical(a,1.6,1.6,stone)
    homestead.paving(b,1.6,1.6,stone)
    self.assertEqual(a.r.getstate(),b.r.getstate())
    self.assertEqual(a.hulls,b.hulls)
    def cuts(f):
     return sorted(p.tobytes()for faces in f.faces.values()for p,q,s in faces)
    self.assertEqual(cuts(a),cuts(b))
    self.assertFalse(b.faces.get('damp'))
    self.assertTrue(all(v[0][:,2].max()<=0 for v in b.faces['flags']))
    if lod:self.assertEqual(set(b.faces),{'flags'})
    elif stone in ('flags','patina'):self.assertTrue(b.faces['freestone'])
    elif stone=='damp':self.assertTrue(b.faces['wet'])
if __name__=='__main__':unittest.main()
