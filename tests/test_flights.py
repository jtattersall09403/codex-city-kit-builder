"""A fitted turn is specific to the arrival and departure tangents."""
import math,sys,unittest
from pathlib import Path
import numpy as np
for folder in ('kits/core','kits/materials','kits/blackwood','cities/gideon','review'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/folder))
import processional
from fabric import Fabric

def axis(angle,rot=0):
    a,b=[np.array([math.cos(t),math.sin(t)]) for t in (rot,rot+angle)]
    return [[*(-10.6*a),0],[*(-1.6*a),3.9],[0,0,3.9],[*(1.6*b),3.9],[*(12.4*b),8.7]]
def build(line):
    out=[]
    processional.from_plan(lambda *row:out.append(row),line)
    return out

class Fixture(unittest.TestCase):
    def test_wrap(self):
        a=build(axis(.36))
        b=build(axis(.36,-1.75))
        c=build(axis(-.36))
        self.assertEqual(a[-1][0],b[-1][0])
        self.assertNotEqual(a[-1][0],c[-1][0])
        self.assertAlmostEqual(math.cos(b[-1][4]-a[-1][4]+1.75),1.)
        for sample in (a,b,c):
            self.assertEqual(sum(x[0]=='ProcessionLamp' for x in sample),8)
            self.assertEqual(sum(x[0] in ('ProcessionTread','ProcessionBond') for x in sample),55)
            key=sample[-1][0]
            for level in (0,1):
                f=Fabric(key,level)
                processional.variants[key](f)
                self.assertTrue(f.faces and f.hulls)
    def test_invalid(self):
        for change in ((0,2,4),(1,1,3),(2,2,2),(4,0,4)):
            p=axis(.1)
            i,j,v=change
            p[i][j]=v
            with self.assertRaises(ValueError):build(p)
