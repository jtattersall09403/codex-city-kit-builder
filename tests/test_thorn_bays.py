"""Probe packed edits in game profile without a terrain or room build."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for path in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/path))

from fabric import Fabric
import house
from bay_change import bed


def window(family,level=0):
    f=Fabric('Tm'+family.title()+'Light',level,profile='game')
    house._bay(f,family,False)
    return {m:t.reshape(-1,3,8) for m,t in f.pack(json.loads(
        (ROOT/'kits/materials/scales.json').read_bytes())).items()}


class WindowBudget(unittest.TestCase):
    def test_wrap_in_wicker(self):
        with patch.object(house,'_reed_bed',return_value=False):
            original=window('reed')
        after=window('reed')
        for m,v in original.items():
            if m!='cord':
                np.testing.assert_array_equal(v,after[m])
        result=bed(original['cord'],after['cord'],after['wicker'])
        # A game binding is one ridged sleeve; its turned rings took 264.
        self.assertEqual([r['triangles'] for r in result['removed']],[48,48])
        self.assertLessEqual(sum(map(len,after.values())),3666)
        # A missing panel must fail even if none of its triangles can cut the bed.
        with self.assertRaisesRegex(ValueError,'surrounding wall'):
            bed(original['cord'],after['cord'],after['wicker'][:0])

    def test_shutters_and_brackets(self):
        for cut in (0,1):
            mesh=window('imperial',cut)
            self.assertLessEqual(sum(map(len,mesh.values())),(4791,572)[cut])
            # Actual intersections along the outward normal at upper and
            # lower leaf ends, cleats and projecting corbels on both sides.
            for sign in (-1,1):
                for m,x,z,depth in [('oak',1.048,1.12,.18),('oak',1.048,2.33,.18),
                                    ('oak',1.048,1.23,.215),('oak',1.048,2.23,.215),
                                    ('freestone',.486,.814,.25)]:
                    triangles=mesh[m][:,:,:3].astype(float)
                    a,b,c=triangles.transpose(1,0,2)
                    matrix=np.stack([b-a,c-a],axis=2)[:,[0,2],:]
                    ok=abs(np.linalg.det(matrix))>1e-10
                    uv=np.linalg.solve(matrix[ok],([sign*x,z]-a[ok][:,[0,2]])[...,None])[...,0]
                    hit=(uv>=-1e-6).all(1)&(uv.sum(1)<=1.000001)
                    y=a[ok,1]+(uv*np.stack([(b-a)[ok,1],(c-a)[ok,1]],axis=1)).sum(1)
                    self.assertTrue(np.any(abs(y[hit]+depth)<.015),(m,sign,z,y[hit]))

    def test_west_rim_amber_grid(self):
        import dres_section
        meta=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        for cut in (0,1):
            default=window('dres',cut)
            self.assertIn('quarry',default)
            outer=Fabric('TmDresLight',cut,profile='game')
            inner=Fabric('HomeThorn_Canal25',cut,profile='game')
            with patch.object(outer,'box',wraps=outer.box) as weather, patch.object(inner,'box',wraps=inner.box) as room:
                house._bay(outer,'dres',False,west_rim=True)
                dres_section.opening(inner,'W',domestic=True)
            def bars(box):
                return [c.args[1:] for c in box.call_args_list if c.args[0]=='oak' and c.args[4] in (.037,1.18)]
            outside,inside=bars(weather),bars(room)
            self.assertEqual(len(outside),6)
            np.testing.assert_allclose([p[0] for p in outside[:5]],[-.388,-.194,0,.194,.388])
            self.assertAlmostEqual(outside[-1][2],2.145)
            np.testing.assert_allclose([(x,.082-y,*p) for x,y,*p in outside],inside)
            for f in (outer,inner):
                self.assertEqual(sum(np.allclose(h[:6],[0,.041,1.73,1.2,.038,1.47]) for h in f.hulls),1)
            packed=outer.pack(meta)
            self.assertIn('amber',packed)
            self.assertNotIn('quarry',packed)
            for mat in ('cedar','iron','bronze'):
                if mat in default:
                    np.testing.assert_array_equal(packed[mat],default[mat].reshape(-1,8))
        for family,door in [('dres',True),('reed',False),('imperial',False)]:
            with self.assertRaises(ValueError):
                house._bay(outer,family,door,west_rim=True)

    def test_dres_iron(self):
        mesh=window('dres')
        self.assertLessEqual(sum(map(len,mesh.values())),3883)
        for s in (-1,1):
            for z in (1.176,2.284):
                v=mesh['iron'][:,:,:3].reshape(-1,3)
                rail=v[(s*v[:,0]>.5)&(abs(v[:,2]-z)<.04)]
                self.assertGreater(np.ptp(rail[:,0]),.59)
                self.assertGreater(np.ptp(rail[:,2]),.05)


if __name__=='__main__':
    unittest.main()
