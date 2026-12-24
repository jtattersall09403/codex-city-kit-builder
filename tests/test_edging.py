import sys,unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'kits/core'))
from fabric import Fabric
import edging
def slab(m,x0,x1,z,skirt=False):
 def build(f):
  f.face(m,[(x0,0,z),(x1,0,z),(x1,4,z),(x0,4,z)])
  if skirt:
   for a,b in ((0,2),(2,4)):f.face('basalt',[(x1,a,z),(x1,a,z-.377),(x1,b,z-.377),(x1,b,z)])
 return build
class Edging(unittest.TestCase):
 def lay(self,**pieces):
  lib={k:b for k,b in pieces.items()};out=[];n=edging.install(lib,lambda *a:out.append(a),[(k,0,0,0) for k in pieces]);return n,out,lib
 def test_an_edge_over_a_lower_yard_is_dressed(self):
  n,out,lib=self.lay(LaneE0N0=slab('wash',0,3,1.,True),YardE0N0=slab('setts',3,8,.8))
  self.assertAlmostEqual(n,4,2);self.assertEqual(len(out),1)
  f=Fabric(out[0][0],0);lib[out[0][0]](f);p=np.concatenate([q[0] for q in f.faces['patina']])+out[0][1:4]
  self.assertLess(p[:,2].max(),1.03);self.assertLess(p[:,2].min(),.8);self.assertGreater(p[:,0].min(),2.7)
  up=[np.cross(q[1]-q[0],q[2]-q[0])[2] for q,*_ in f.faces['patina'][::5]];self.assertGreater(min(up),0)
 def test_a_yard_kept_as_raw_vertices_counts(self):
  def yard(f):
   t=np.zeros((6,8),'f');t[:,:3]=[(3,0,.5),(8,0,.5),(8,4,.5),(3,0,.5),(8,4,.5),(3,4,.5)];t[:,5]=1;f.raw['wash']=t
  self.assertAlmostEqual(self.lay(LaneE0N0=slab('wash',0,3,1.,True),YardE0N0=yard)[0],4,2)
 def test_a_falling_edge_is_dressed(self):
  def lane(f):
   f.face('wash',[(0,0,1),(3,0,1),(3,1,1.17),(0,1,1.17)]);f.face('basalt',[(3,0,1),(3,0,.623),(3,1,.793),(3,1,1.17)])
  self.assertAlmostEqual(self.lay(LaneE0N0=lane,YardE0N0=slab('setts',3,8,.7))[0],1.014,2)
 def test_level_ground_and_a_carriageway_are_left_alone(self):
  self.assertEqual(self.lay(LaneE0N0=slab('wash',0,3,1.,True),YardE0N0=slab('setts',3,8,.98))[1],[])
  def road(f):
   slab('setts',3,8,.8)(f);f.face('patina',[(2.8,0,1.01),(3.05,0,1.01),(3.05,4,1.01),(2.8,4,1.01)])
  self.assertEqual(self.lay(LaneE0N0=slab('wash',0,3,1.,True),LaneE1N0=road)[1],[])
 def test_an_edge_is_dressed_from_where_its_kerb_stops(self):
  for a,b in ((0,3),(1,4)):
   def road(f):
    slab('setts',3,8,.8)(f);f.face('patina',[(2.8,a,1.01),(3.05,a,1.01),(3.05,b,1.01),(2.8,b,1.01)])
    f.face('basalt',[(3.05,0,.83),(3.4,0,.83),(3.4,4,.83),(3.05,4,.83)])      # the gutter's own stones are no kerb
   n,out,lib=self.lay(LaneE0N0=slab('wash',0,3,1.,True),LaneE1N0=road);self.assertAlmostEqual(n,1.,1)
   f=Fabric(out[0][0],0);lib[out[0][0]](f);y=np.concatenate([q[0] for q in f.faces['patina']])[:,1]+out[0][2]
   if a==0:self.assertGreater(y.min(),2.95)
   else:self.assertLess(y.max(),1.05)
 def test_a_steep_edge_is_found_however_its_panel_is_cut(self):
  # Falls half a metre in one: the far top is nearer to the near foot than to the near top.
  c=[(3,0,1.),(3,1,.5),(3,1,.123),(3,0,.623)];got=[]
  for turn in range(4):
   for ring in (c,c[::-1]):
    q=ring[turn:]+ring[:turn]
    def lane(f,q=q):f.face('wash',[(0,0,1),(3,0,1),(3,1,.5),(0,1,.5)]);f.face('basalt',q)
    def yard(f):f.face('setts',[(3,0,.7),(8,0,.7),(8,1,.2),(3,1,.2)])
    got.append(round(self.lay(LaneE0N0=lane,YardE0N0=yard)[0],3))
  self.assertEqual(set(got),{1.118})
 def test_a_sliver_gets_no_empty_piece(self):
  def lane(f):
   f.face('wash',[(0,0,1),(3,0,1),(3,.025,1),(0,.025,1)]);f.face('basalt',[(3,0,1),(3,0,.623),(3,.025,.623),(3,.025,1)])
  n,out,_=self.lay(LaneE0N0=lane,YardE0N0=slab('setts',3,8,.7));self.assertEqual((n,out),(0,[]))
if __name__=='__main__':unittest.main()
