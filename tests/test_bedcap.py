"""Maintain each settled bed's triangulation and one continuous top register."""
import sys
import os
import unittest
from pathlib import Path
from unittest.mock import patch
for name in ('kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/name))
import numpy as np
from fabric import Fabric
from bedcap import fill
from functools import partial

def bed():
    a=np.arange(32)*np.pi/16
    z=np.random.default_rng(738).uniform(-.021,.031,len(a))
    return [np.stack((w*np.cos(a),d*np.sin(a),v+z),axis=1)
            for w,d,v in [(1.61,.82,-.31),(1.52,.78,.1),(1.35,.60,.15)]]

class TestBedCap(unittest.TestCase):
    @patch.dict(os.environ,{'KEEP_BURIED':'1'})
    def test_top(self):
        rings=bed()
        shift=(.111,-.375)
        def mesh(op):
            f=Fabric('Garden',lod,profile=profile)
            with f.at(3.,-1.,.8,.637):
                op(f,'moss',rings,shift)
            return f.pack({'moss':[2,24,1.276]})['moss']
        for lod in (0,1):
            for profile in ('game','source'):
                with self.subTest(lod=lod,profile=profile):
                    before=mesh(Fabric.loft)
                    after=mesh(fill)
                    np.testing.assert_array_equal(before[:,:6],after[:,:6])
                    softened=mesh(partial(fill,period=2.))
                    np.testing.assert_array_equal(softened[:,:3],after[:,:3])
                    np.testing.assert_array_equal(softened[:,6:],after[:,6:])
                    rest=np.all(before[:,6:]==after[:,6:],axis=1)
                    np.testing.assert_array_equal(softened[rest],after[rest])
                    cap=after[np.any(before[:,6:]!=after[:,6:],axis=1)]
                    self.assertGreater(len(cap),0)
                    if profile=='game':
                        self.assertEqual(len(cap),3*(len(rings[-1])-2))
                        tri=[[0,i-1,i] for i in range(2,len(rings[-1]))]
                        target=rings[-1][tri,:2].reshape(-1,2)/2+shift
                        np.testing.assert_allclose(cap[:,6:],target,atol=1.e-6)
                    _,idx=np.unique(cap[:,:3],axis=0,return_inverse=True)
                    faces=softened[~rest]
                    self.assertGreater(np.count_nonzero(faces[:,3:6]!=cap[:,3:6]),0)
                    order=np.argsort(idx.ravel())
                    same=np.diff(idx.ravel()[order])==0
                    for values in (faces[:,3:6],cap[:,6:]):
                        diff=np.diff(values[order],axis=0)
                        self.assertLess(abs(diff[same]).max(),1.e-6)

    def test_reject(self):
        a=bed()[-1]
        for rings in ([],[a],[a,a[::-1]],[a,a[:-1]],[a,a*np.nan],[a,a*0]):
            f=Fabric('Bed')
            with self.assertRaises(ValueError):fill(f,'moss',rings)
            self.assertFalse(f.faces)

if __name__=='__main__':unittest.main()
