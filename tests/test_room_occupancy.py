"""The actor and the reserved bed must fit at the same time."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/blackwood','kits/materials','cities/gideon','src'):
    sys.path.append(str(ROOT/sub))
import numpy as np
from fabric import Fabric
import shopfloor

def plan(n=3,screen=True,merchant=True):
    return dict(bays=n,merchant=merchant,screen=screen,flue=[-n*1.6+1.6128,.511],
                rear=['S'+'W'*(n-1),'W'+'S'*(n-2)+'W'],ground='ashlar',upper='ochre')

class TestInteriorUse(unittest.TestCase):
    def test_fitted(self):
        for n in (3,4,5):
            for screen in (True,False):
                for merchant in (True,False):
                    spec=plan(n,screen,merchant)
                    f=Fabric('Workshop',1,profile='game')
                    shopfloor.room(f,**spec)
                    r=shopfloor.record('Fit',dict(shell=f.key,**spec))
                    s={k:p for k,*p in f.sockets}
                    for key in ('trade','keeper','till'):self.assertEqual(merchant,key in s)
                    np.testing.assert_allclose(s['load'],r['transform'])
                    np.testing.assert_allclose(s['arrival'],r['arrival'])
                    self.assertEqual(sum(p[0]=='daylight' for p in f.sockets),3*n)
                    for k,p in r['checks'].items():np.testing.assert_allclose(s[k][:3],p)
                    self.assertEqual(len(r['routes']['stair']),9)
    def test_claims(self):
        try:from room_occupancy import claims
        except ImportError:self.skipTest('Missing roomcheck dependencies')
        spec=plan()
        r=shopfloor.record('Fit',dict(shell='Workshop',**spec))
        q=claims(r,{'layout':[]})
        self.assertEqual(len(q['solids']),36)
        self.assertFalse(q['conflicts'])
        r['checks']['private']=[-3.43,-1.47,3.4]
        issues=claims(r,{'layout':[]})['conflicts']
        self.assertEqual(issues[0]['marker'],'private')
        self.assertTrue(issues[0]['object'].endswith('/bed'))
    def test_unfitted(self):
        for k,v in [('flue',[-2.66,-1.4]),('rear',['WWWW','WSSW']),('bays',4.5)]:
            h=plan(4);h[k]=v
            f=Fabric('Rejected',1)
            with self.assertRaises(ValueError):shopfloor.room(f,**h)
            self.assertFalse(f.faces)
if __name__=='__main__':unittest.main()
