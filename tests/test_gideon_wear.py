"""The arena wall's extra pieces and the lodges' goods: nothing doubled on a bay, nothing outside its corner of a deck."""
from pathlib import Path
import os,sys,unittest
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','cities/gideon'):sys.path.append(str(ROOT/folder))
from fabric import Fabric
import numpy as np
import drumwear,dressing,lodgewares


class Wear(unittest.TestCase):
    def test_one_piece_a_bay(self):
        bays=[b for v in drumwear.BAYS.values() for b in v];self.assertEqual(len(bays),len(set(bays)))
        self.assertFalse(set(bays)&{90,270})            # the two gates
    def test_wall_pieces_sit_on_the_face(self):
        for build in (drumwear.blind,drumwear.spout,drumwear.tie):
            f=Fabric(build.__name__);build(f);y=np.concatenate([p for v in f.faces.values() for p,*_ in v])[:,1]
            self.assertGreater(y.max(),drumwear.FACE-.001);self.assertGreater(y.min(),drumwear.FACE-.6)
    def test_goods_keep_to_their_corner(self):
        for k,build in lodgewares.STOCK.items():
            f=Fabric(k);build(f);p=np.concatenate([p for v in f.faces.values() for p,*_ in v])
            self.assertLess(np.abs(p[:,:2]).max(),.85,k);self.assertGreater(p[:,2].min(),-.02,k)
    def test_no_bare_ivory_outdoors(self):
        lib=dict(A=lambda f:f.box('ivory',0,0,0,1,1,1,.01));dressing.install(lib)
        out,room=Fabric('A',profile='game'),Fabric('A',profile='source');lib['A'](out);lib['A'](room)
        self.assertNotIn('ivory',out.faces);self.assertTrue(out.faces['freestone']);self.assertIn('ivory',room.faces)
    def test_neighbours_differ(self):
        out=[];lodgewares.install({},lambda *a:out.append(a),[(i*20.,0,0,0) for i in range(9)])
        pairs=[tuple(r[0] for r in out[i:i+2]) for i in range(0,18,2)]
        for a in pairs:self.assertNotEqual(a[0],a[1])
        for a,b in zip(pairs,pairs[1:]):self.assertNotEqual(a,b)


if __name__=='__main__':unittest.main()
