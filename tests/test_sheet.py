"""Coincident sheets need one geometric fan and one colour chart."""
from collections import Counter
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se','review'):
    sys.path.append(str(ROOT/sub))
from fabric import Fabric


def triangles(rows,reverse=False):
    def oriented(a,b,c):
        return min((a,b,c),(b,c,a),(c,a,b))
    return Counter(oriented(*(tuple(r) for r in tri[::(-1 if reverse else 1),[0,1,2,6,7]])) for tri in rows)


class Sheet(unittest.TestCase):
    p=[(-.08,-.021,1.),(.24,.012,1.03),(.28,.058,1.18),(.12,.076,1.37),(-.06,-.05,1.29)]
    uv=[(.08,.19),(.68,.11),(.77,.35),(.54,.76),(.15,.62)]

    def make(self,m,uv,both,profile,level=0):
        f=Fabric('Sample',level,profile=profile)
        with f.at(.143,.137,.83,1.182):
            # Unrelated rows and a culled fan exercise the packer's grouping.
            f.face(m,[self.p[0]]*len(self.p))
            (f.sheet if both else f.face)(m,self.p,(.217,.309),uv)
        return f.pack({m:[1.17]})[m].reshape(-1,3,8)

    def test_keep_front_and_registered_back(self):
        for m,uv in [('moss',None),('madder',self.uv),('brocade',self.uv),('signpaint',self.uv)]:
            for level in (0,1):
                with self.subTest(m=m,level=level):
                    front=self.make(m,uv,False,'game',level)
                    sheet=self.make(m,uv,True,'game',level)
                    self.assertEqual(len(sheet),6)
                    self.assertTrue(np.isfinite(sheet).all())
                    np.testing.assert_array_equal(front[:,:,[0,1,2,6,7]],sheet[:3,:,[0,1,2,6,7]])
                    back=sheet[3:][::-1][:,[0,2,1]]
                    np.testing.assert_array_equal(front[:,:,[0,1,2,6,7]],back[:,:,[0,1,2,6,7]])
                    self.assertTrue(((sheet[:3,:,3:6]*back[:,:,3:6]).sum(axis=2)<-.99).all())
                    if m in ('signpaint','brocade'):
                        np.testing.assert_array_equal(front[:,:,6:],np.asarray(uv,np.float32)[[[0,1,2],[0,2,3],[0,3,4]]])
                    # A deliberately asymmetric swatch checks actual texture lookup.
                    def sample(rows):
                        uv=(rows[:,:,6:]*np.array([.63,.25,.12])[None,:,None]).sum(axis=1)
                        u,v=np.floor(uv*233).astype(int).T%233
                        return np.stack([u,v,(u*31+v)%233],axis=1)
                    colors=sample(front)
                    self.assertGreater(len(np.unique(colors,axis=0)),1)
                    np.testing.assert_array_equal(colors,sample(back))

    def test_source_resampling(self):
        for m,uv in [('moss',None),('brocade',self.uv)]:
            with self.subTest(m=m):
                sheet=self.make(m,uv,True,'source')
                self.assertGreater(len(sheet),6)
                self.assertEqual(sum((triangles(sheet)-triangles(sheet,True)).values()),0)

    def test_tracing_retains_named_panel(self):
        from stock_trace import TracedFabric
        from stock_surfaces import PANELS
        from unittest.mock import patch
        def flag(f):
            f.sheet('madder',self.p,uv=self.uv)
        f=TracedFabric('Panel')
        rule=('dyed test panel','pin','test','',lambda a:())
        with patch.dict(PANELS,{__name__.split('.')[-1]+'.'+flag.__qualname__:rule}):
            flag(f)
        self.assertEqual(len(f.faces['madder']),2)
        self.assertEqual([r['operator'] for r in f.finish()['rows']],['dyed test panel'])

    def test_bad_chart_never_leaves_a_single_side(self):
        f=Fabric('Panel')
        for p,uv in [(self.p[:2],None),(self.p,self.uv[:3]),(self.p,[(0,np.nan)]*5)]:
            with self.assertRaises(ValueError):
                f.sheet('moss',p,uv=uv)
        self.assertNotIn('moss',f.faces)


if __name__=='__main__':
    unittest.main()
