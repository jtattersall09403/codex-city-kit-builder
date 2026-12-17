"""Keep game bindings closed and the original braid chart on every surviving cut."""
import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'kits/core'),str(ROOT/'targets/skyrim-se')]
from fabric import Fabric
import polish
from uvpack import pack_uv


def wrap(radius,profile='game',m='cord',lod=0):
    f=Fabric('Sample',lod,profile=profile)
    cuts=[(.76,radius),(.772,radius+.011),(.795,radius+.009),(.806,radius)]
    with f.at(.112,-.835,.579,axes=np.diag([1.,.783,1.])):
        f.turn(m,.71,-.5,cuts,9,.31)
    return f


class CordGame(TestCase):
    def test_chart_and_contacts(self):
        for radius in (.062,.168,.195,.356):
            with self.subTest(radius=radius):
                with patch.object(polish,'_binding_strips',return_value=False):
                    old=wrap(radius)
                new=wrap(radius)
                def vertices(obj):
                    return {tuple((*p,*uv)) for ring,chart,_ in obj.faces['cord']
                            for p,uv in zip(ring,chart)}
                initial,after=vertices(old),vertices(new)
                self.assertLess(after,initial)
                for side in (min,max):
                    z=side(p[2] for p in initial)
                    self.assertEqual({p for p in initial if p[2]==z},
                                     {p for p in after if p[2]==z})
                crest=max(initial,key=lambda p:p[0])[2]
                self.assertEqual({p for p in initial if p[2]==crest},
                                 {p for p in after if p[2]==crest})
                self.assertEqual(old.r.getstate(),new.r.getstate())
                self.assertEqual(old.hulls,new.hulls)
                rows=new.pack({'cord':[1.]})['cord']
                self.assertTrue(np.isfinite(rows).all())
                ids=np.unique(rows[:,:3],axis=0,return_inverse=True)[1].reshape(-1,3)
                a,b=ids.ravel(),np.roll(ids,-1,axis=1).ravel()
                n=a.max()+1
                np.testing.assert_array_equal(np.sort(a*n+b),np.sort(b*n+a))
                self.assertEqual(len(np.unique(a*n+b)),len(a))
                uv=rows[:,6:].copy().reshape(-1,3,2)
                uv[:,:,1]=1-uv[:,:,1]
                self.assertGreater(pack_uv(uv,'wrap'),0)

    def test_no_substitution(self):
        with patch.object(polish,'_binding_strips',side_effect=AssertionError):
            self.assertTrue(wrap(.168,profile='source').faces['cord'])
            self.assertTrue(wrap(.168,lod=1).faces['cord'])
            self.assertTrue(wrap(.168,m='iron').faces['iron'])

    def test_reject_rebates_and_open_seats(self):
        for radii in ([.16,.17,.15,.18,.19,.17,.16],
                      [.16,.17,.18,.19,.18,.17,.15]):
            profile=[(i*.01,r) for i,r in enumerate(radii)]
            self.assertFalse(polish._binding_strips(None,profile,[[]]*len(profile)))
