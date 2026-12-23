"""Hand-dressed soffit, rain tracks, and retained surface bearings."""
from pathlib import Path
import json
import os
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/arnesian'):
    sys.path.append(str(ROOT/path))
from fabric import Fabric
import soil_sources
import stone
import surface


class RainCut(unittest.TestCase):
    def test_wet_bed(self):
        for level in (0,1):
            for length,depth in [(1.85,.54),(2.68,.61),(3.60,.75),(4.80,.79)]:
                with self.subTest(level=level,length=length):
                    f=Fabric('RainBeam',level,profile='game')
                    surface.soffit(f,length,depth,.7,.9)
                    rows=np.concatenate([p for group in f.faces.values() for p,_,_ in group])
                    # No panel may cross from the open score into either seat.
                    flat=length/2-.9
                    if flat>.06:
                        for sign in (-1,1):
                            self.assertTrue(np.isclose(rows[:,0],sign*flat).any())
                        behind=rows[(np.abs(rows[:,0])>=flat-1.e-7)&
                                    (np.abs(rows[:,0])<length/2-.01)&
                                    (np.abs(rows[:,1])<.09)&(rows[:,2]<.10)]
                        self.assertGreater(len(behind),0)
                        np.testing.assert_allclose(behind[:,2],0,atol=1.e-7)
                    if length>=2.68:
                        centre=rows[(np.abs(rows[:,0])<.3)&(np.abs(rows[:,1])<.025)]
                        self.assertAlmostEqual(centre[:,2].max(),.043)
                    # All directed triangle boundaries cancel before shared
                    # displacement and removal of internal triangles.
                    balance={}
                    for group in f.faces.values():
                        for p,_,_ in group:
                            for u,v in zip(p,np.roll(p,-1,axis=0)):
                                a,b=tuple(u),tuple(v)
                                self.assertNotEqual(a,b)
                                balance[a,b]=balance.get((a,b),0)+1
                    self.assertTrue(all(n==1 and balance.get((b,a))==1 for (a,b),n in balance.items()))

    def test_joints_in_other_bay(self):
        for seed in (1,12):
            field=surface.runoff(4.22,.69,2.58,seed=seed)
            joints=surface.cap_joints(4.22,seed)
            self.assertEqual(len(field['plumes']),len(joints)+2)
            with TemporaryDirectory() as d:
                path=Path(d)
                (path/'soil-sources.json').write_text(json.dumps({'sources':{'Rain':field}}))
                with patch.dict(os.environ,SOIL_PLAN=str(path/'soil.json')):
                    x=np.array(joints)
                    points=np.column_stack([x,np.full_like(x,-.42),np.full_like(x,3.34)])
                    self.assertGreater(soil_sources.attenuation('Rain','patina',points).min(),3)
                    self.assertEqual(soil_sources.attenuation('Rain','basalt',points),1)
                    self.assertEqual(soil_sources.attenuation('Plain','patina',points),1)
        self.assertNotEqual(surface.cap_joints(4.22,1),surface.cap_joints(4.22,12))

    def test_second_bay(self):
        meta=json.loads((ROOT/'kits/materials/scales.json').read_text())
        for level in (0,1):
            f=Fabric('SecondPatina',level,profile='game')
            with f.at(.95,-1,.51,np.pi/2):
                for sign in (-1,1):
                    with f.at(1.69*sign,0,0):
                        stone.pier(f,.62,.69,2.58,seed=9+sign,weathered=True,reveal=-sign)
                with f.at(0,0,2.58):
                    stone.cornice(f,4.22,.69,seed=12,weathered=True)
            out=f.pack(meta)
            self.assertEqual(set(out),{'freestone','patina','ironred','malachite','basalt'})
            self.assertTrue(np.isfinite(np.concatenate(list(out.values()))).all())
            self.assertEqual(len(f.hulls),17)
            np.testing.assert_allclose([p[1:] for p in f.sockets[:2]],[p[1:] for p in f.sockets[2:]])


if __name__=='__main__':
    unittest.main()
