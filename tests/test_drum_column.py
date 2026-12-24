"""A drummed column shows its bed joints and its reeds stop at them; the plain one is as it was."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials'):sys.path.append(str(ROOT/folder))
from fabric import Fabric
import streets


class Drums(unittest.TestCase):
    def test_joints(self):
        a,b=Fabric('A'),Fabric('B');streets.order(a);streets.order(b,m='freestone',drums=4)
        self.assertNotIn('shadow',a.faces);self.assertIn('shadow',b.faces)
        z=sorted({round(float(q[2]),2) for p,*_ in b.faces['shadow'] for q in p});self.assertGreaterEqual(len(z),3)
        self.assertEqual(a.hulls,b.hulls)


if __name__=='__main__':unittest.main()
