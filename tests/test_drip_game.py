"""Closed, chart-safe game drip courses with no source or far change."""
import sys
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits/core'),str(ROOT/'targets/skyrim-se')]
from fabric import Fabric
from uvpack import pack_uv
import dressed_stock


def stock(size=(1.78,.40),profile='game',lod=0,drip=True,exposed=True):
    f=Fabric('Grille',lod,profile=profile)
    f.box('ivory',0,-.057,2.646,*size,.082,.009,True,drip=drip,exposed=exposed)
    return f


class DripGame(unittest.TestCase):
    def test_selective(self):
        with patch.object(dressed_stock,'_trim_cap',side_effect=AssertionError):
            for kws in [dict(profile='source'),dict(lod=1),dict(drip=False),dict(exposed=False)]:
                self.assertTrue(stock(**kws).faces['ivory'])

    def test_whole_game_caps(self):
        for size in ((1.78,.4),(.4,1.78)):
            with self.subTest(size=size):
                with patch.object(dressed_stock,'_trim_cap',return_value=None):
                    before=stock(size)
                after=stock(size)
                self.assertEqual(after.hulls,before.hulls)
                self.assertEqual(after.sockets,before.sockets)
                self.assertEqual(after.r.getstate(),before.r.getstate())
                def vertices(obj):
                    return {tuple(pt) for face,_,_ in obj.faces['ivory'] for pt in face}
                self.assertLess(vertices(after),vertices(before))
                rows=after.pack({'ivory':[2,24,1.146]})['ivory']
                self.assertTrue(np.isfinite(rows).all())
                self.assertLess(len(rows),len(before.pack({'ivory':[2,24,1.146]})['ivory']))
                ids=np.unique(rows[:,:3],axis=0,return_inverse=True)[1].reshape(-1,3)
                a,b=ids.ravel(),np.roll(ids,-1,axis=1).ravel()
                m=a.max()+1
                np.testing.assert_array_equal(np.sort(a*m+b),np.sort(b*m+a))
                self.assertEqual(len(np.unique(a*m+b)),len(a))
                uv=rows[:,6:].copy().reshape(-1,3,2)
                uv[:,:,1]=1-uv[:,:,1]
                self.assertGreater(pack_uv(uv,'cap'),0)

    def test_profiles_and_charts_bound_removed_stations(self):
        trim=dressed_stock._trim_cap
        def inspect(tracks,radius):
            old=[list(track) for track in tracks]
            trim(tracks,radius)
            bound=min(.0014,.135*radius)
            for initial,reduced in zip(old,tracks):
                self.assertEqual(initial[:3],reduced[:3])
                self.assertEqual(initial[-3:],reduced[-3:])
                for lo,hi in zip(reduced,reduced[1:]):
                    for p in initial:
                        if lo[0]<p[0]<hi[0]:
                            t=(p[0]-lo[0])/(hi[0]-lo[0])
                            self.assertLessEqual(np.linalg.norm(np.array(p[1])-
                                (1-t)*np.array(lo[1])-t*np.array(hi[1])),bound+1e-10)
                            for chart in (2,3,4):
                                self.assertLessEqual(abs(p[chart]-(1-t)*lo[chart]-
                                    t*hi[chart]),2*bound+1e-10)
        with patch.object(dressed_stock,'_trim_cap',side_effect=inspect) as check:
            stock()
            check.assert_called_once()
