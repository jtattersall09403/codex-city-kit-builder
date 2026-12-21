"""Negative controls for the stock comparison and paired depth measures."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for path in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/path))

from fabric import Fabric
from master_trial import difference, verify


class MasterTest(unittest.TestCase):
    def test_silhouette_and_depth(self):
        a=np.array([2.,3.,np.inf,4.])
        b=np.array([np.inf,3.,1.,4.125])
        row=difference(a,b)
        self.assertEqual((row['lost'],row['gained'],row['common']),(1,1,2))
        self.assertEqual(row['overlap'],.5)
        self.assertEqual(row['depthMM'][-1],125.)
        with self.assertRaisesRegex(ValueError,'shared'):
            difference(a,np.full_like(a,np.inf))

    def test_changed_attachment(self):
        f=Fabric('Shelter',0,profile='source')
        original={'hulls':[],'sockets':[]}
        verify(f,{},original,None)
        f.socket('keeper',0,0,0)
        with self.assertRaisesRegex(ValueError,'sockets'):
            verify(f,{},original,None)
        f.hit(0,0,1,1,1,2)
        with self.assertRaisesRegex(ValueError,'hulls'):
            verify(f,{},original,None)

    def test_changed_channel(self):
        f=Fabric('Shelter',0,profile='game')
        original={'hulls':[],'sockets':[]}
        mesh={'wood':np.zeros((3,8),'f')}
        packed={'wood':mesh['wood'].copy().reshape(-1,3,8)}
        verify(f,mesh,original,packed)
        mesh['wood'][1,7]=.5
        with self.assertRaisesRegex(ValueError,'mismatch'):
            verify(f,mesh,original,packed)
        with self.assertRaisesRegex(ValueError,'materials'):
            verify(f,mesh,original,{'timber':packed['wood']})


if __name__=='__main__':
    unittest.main()
