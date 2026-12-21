"""The cargo ladder has separate collision at each tread and an independent hatch."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','review'):
    sys.path.insert(0,str(ROOT/folder))
from fabric import Fabric
import hold


class LoadCompanion(unittest.TestCase):
    def test_default_and_fitted(self):
        for side,y,height in ((-1,-.964,2.107),(1,0.,2.133),(1,.32,2.24),(-1,0.,2.08)):
            for cut in (0,1):
                with self.subTest(side=side,y=y,cut=cut):
                    prior,new=[Fabric('Ladder',cut,profile='game') for _ in range(2)]
                    hold.ladder(prior,1.4,y,height,side)
                    hold.ladder(new,1.4,y,height,side,open_rungs=True)
                    self.assertEqual(prior.sockets,new.sockets)
                    self.assertEqual(len(prior.hulls),4)
                    self.assertEqual(len(new.hulls),20)
                    self.assertTrue(all(h in new.hulls for h in prior.hulls[:-1]))
                    self.assertEqual(prior.faces.keys(),new.faces.keys())
                    for material in prior.faces:
                        for a,b in zip(prior.faces[material],new.faces[material],strict=True):
                            for x,z in zip(a,b,strict=True):
                                np.testing.assert_array_equal(x,z)
                    steps=np.array([h[:6] for h in new.hulls if h[3]==.813])
                    self.assertEqual(len(steps),7)
                    self.assertTrue(np.all(np.diff(steps[:,2])-steps[:-1,5]>.16))
                    foot=side*(.79 if y else .252)
                    np.testing.assert_allclose(steps[:,1],foot+(y+side*.791-foot)*steps[:,2]/height)
                    self.assertEqual(sum(h[3]==.148 for h in new.hulls),4)

    def test_locked_and_public_access(self):
        plans=json.loads((ROOT/'cities/thorn/holds.json').read_bytes())
        ships={r['shell']:r for r in plans.values() if r['door']=='Hatch'}
        self.assertEqual(set(ships),{'QueenHold','PacketHold'})
        self.assertTrue(all(s['openRungs'] for s in ships.values()))
        self.assertEqual(ships['QueenHold']['interaction']['lock'],'Master')
        self.assertNotIn('interaction',ships['PacketHold'])
        self.assertNotEqual(ships['QueenHold']['exterior'],ships['PacketHold']['exterior'])


if __name__=='__main__':
    unittest.main()
