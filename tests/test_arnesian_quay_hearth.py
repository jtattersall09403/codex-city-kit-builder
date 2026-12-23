"""Exercise kitchen geometry on both game cuts with the shared site checks."""
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'cities/tsonac/workshop/hearth'
spec=importlib.util.spec_from_file_location('hearth_trial',HERE/'trial.py')
trial=importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)
from clearance import triangles, EPS
from fabric import Fabric, frame
from roomcheck import geometry
import quay_hearth

META=json.loads((ROOT/'kits/materials/scales.json').read_bytes())


class Hearth(unittest.TestCase):
    def test_limits(self):
        for clear in (1.799,2.101,np.nan,np.inf):
            f=Fabric('Invalid')
            with self.assertRaises(ValueError):
                quay_hearth.hearth(f,clear)
            self.assertFalse(f.faces or f.sockets or f.hulls)
            with self.assertRaises(ValueError):
                quay_hearth.prep_surface(clear)

    def test_physical_trial(self):
        measurements=[]
        for level in (0,1):
            f=Fabric(trial.KEY,level,profile='game')
            trial.fixture(f)
            parts=f.pack(META)
            mesh=np.vstack(list(parts.values()))[:,:3].reshape(-1,3,3)
            self.assertTrue(np.isfinite(mesh).all())
            self.assertLess(len(mesh),(8000,1400)[level])
            self.assertTrue({'fired','smoked','iron','ironred','malachite'}<=parts.keys())
            info=dict(sockets=f.sockets,hulls=f.hulls)
            if not level:
                base=info
                job=trial.programme(info)
                city=dict(layout=[[trial.KEY,0,0,0,0,'QuayHouse',1,1,1]],pieces={trial.KEY:info})
                # The collision path opens the visual stream too. Keep the
                # packed stream in memory for the unit pass.
                with patch('roomcheck.np.memmap',return_value=np.vstack(list(parts.values()))):
                    collision=geometry(HERE,city,'collision')
                self.assertEqual(len(collision),40*12)
                measurements.append(trial.sample(collision,job))
            self.assertEqual(info,base)
            measurements.append(trial.sample(mesh,job))
        self.assertLessEqual(max(np.ptp([m['firstContactMm'] for m in measurements],axis=0)),5)
        for check in measurements:
            self.assertFalse(any(check['hits'].values()))
            self.assertTrue(all(check['negativeHits'].values()))
            self.assertLess(max(check['pierFoot']['actualZmm']),0)
        for key,pos in (('cook',[.9,-.91,0,0]),('prep',[0,-1.1,0,0])):
            with self.assertRaises(ValueError):
                trial.programme(dict(sockets=[[name,*(pos if name==key else p)]
                                            for name,*p in base['sockets']]))

    def test_rotated_variants(self):
        for width in (1.8,2.1):
            for level in (0,1):
                f=Fabric('RotatedKitchen',level,profile='game')
                with f.at(2,3,0,np.pi/2):
                    quay_hearth.hearth(f,width,seed=44,painted=False)
                parts=f.pack(META)
                self.assertTrue({'malachite','ironred'}.isdisjoint(parts))
                self.assertEqual([s[0] for s in f.sockets],['cook','flue','prep'])
                np.testing.assert_allclose(f.sockets[0][1:],[2.91,3,0,np.pi/2])
                np.testing.assert_allclose(f.sockets[-1][1:],[2.635,3.9+width/2,.91,np.pi/2])
                mesh=((np.vstack(list(parts.values()))[:,:3]-[2,3,0])@frame(np.pi/2)).reshape(-1,3,3)
                def contact(x):
                    return triangles(mesh-[x,-.91,.765],np.array([.78,.55,.765])-EPS).any()
                self.assertFalse(contact(0))
                self.assertTrue(contact(-.34))
                self.assertTrue(contact(.34))
                top=np.asarray(quay_hearth.prep_surface(width)['polygons'][0])
                c=top.mean(0)
                r=(top.max(0)-top.min(0))/2
                self.assertFalse(triangles(mesh-c-[0,0,.32],r+[0,0,.32]-EPS).any())
                contact_faces=triangles(mesh-c,r+[0,0,.0001])
                self.assertTrue(contact_faces.any())
                np.testing.assert_allclose(mesh[contact_faces,:,2],.91,atol=1.e-6)


if __name__=='__main__':
    unittest.main()
