"""Check the actual construction before the assembled walking survey."""
from pathlib import Path
import sys,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','cities/gideon','review'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric
import records,landmarks,castle

class Records(unittest.TestCase):
    def test_stairs(self):
        parts={};rows=[]
        records.install(parts,lambda *r:rows.append(r))
        self.assertEqual([r[0] for r in rows],['Pronaos','WritFrame','SessionBell'])
        for level in (0,1):
            f=Fabric('Pronaos',level)
            parts['Pronaos'](f)
            steps=f.hulls[:8]
            np.testing.assert_allclose(np.diff([h[2]+h[5]/2 for h in steps]),1.396/8)
            np.testing.assert_allclose(np.diff([h[1] for h in steps]),.35)
            deck=f.hulls[8]
            self.assertAlmostEqual(deck[2]+deck[5]/2,1.396)
            self.assertGreater(deck[1]+deck[4]/2+rows[0][2],rows[1][2])
            feet=sorted((h[0],h[3]) for h in f.hulls[9:] if h[5]<.3)
            self.assertEqual(len(feet),6)
            for (x,w),(y,v) in zip(feet,feet[1:]):
                self.assertGreater(y-x-(w+v)/2,64/70)

    def test_draft_slots(self):
        for count in (6,8,14):
            f=Fabric('Frame',1)
            records.writs(f,boards=count)
            self.assertEqual(len(set(s[0] for s in f.sockets)),6)
            self.assertNotIn('madder',f.faces)
            self.assertTrue(all(abs(s[1])<count*.136/2 and s[2]<-.075 for s in f.sockets))
        with self.assertRaises(ValueError):records.writs(f,boards=3)
        g=Fabric('SessionBell')
        records.bell(g)
        self.assertEqual({s[0] for s in g.sockets},{'sound','pull'})

    def test_layers(self):
        f=Fabric('DucalBase')
        castle.spoiled_base(f)
        self.assertNotIn('ivory',f.faces)
        self.assertIn('iron',f.faces)
        self.assertEqual(f.sockets[0][0],'stripped')
        for short in [True,False]:
            p=Fabric('Stone')
            landmarks.shrine(p,broken=short)
            highest=max(xyz[:,2].max() for xyz,_,_ in p.faces['ivory'])
            self.assertEqual(highest<2,short)
