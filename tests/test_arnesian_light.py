"""Packed response checks without a local game install or generated maps."""
from pathlib import Path
import json
import importlib.util
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/'cities/tsonac/workshop/light'
spec = importlib.util.spec_from_file_location("stone_response",HERE/"sweep.py")
sweep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sweep)
from light_response import axes,balance,brightness,wash,register,islands


class Lighting(unittest.TestCase):
    def test_linear_and_repeat(self):
        rgba = np.zeros((2,2,4),'u1')
        rgba[:,0] = 255
        uv = np.array([[0,.25],[1,.25],[-.75,-.75],[.75,.75]])
        field = sweep.sample(rgba,uv,True)
        np.testing.assert_allclose(field[:,0],[.5,.5,1,0])
        one = np.full((1,1,4),255,'u1')
        fields = sweep.trilinear(([rgba,one],[rgba,one]),uv,np.array([.5,0,1,.25]))
        np.testing.assert_allclose(fields[:,0],[.75,.5,1,.25])
        np.testing.assert_allclose(fields[:,6],fields[:,0])

    def test_frame(self):
        p = np.array([[0,0,0],[1,0,0],[0,1,0]],float)
        uv = p[:,:2]
        a,b = [np.tile(d,(3,1)) for d in p[1:]]
        self.assertEqual(axes(p,uv,a,b),[[1,1],[1,1]])
        self.assertEqual(axes(p,-uv,-a,-b),[[1,1],[1,1]])
        for args in [(uv,b,a),(uv,a,-b),(uv*0,a,b)]:
            with self.assertRaises(ValueError):
                axes(p,*args)

    def test_vertex_trials(self):
        p = np.array([[0,0,0],[1,0,0],[0,0,1]])
        positions = np.concatenate((p,2*p[::-1]))
        colours = np.repeat([[60]*3,[180]*3],3,axis=0).astype('u1')
        self.assertAlmostEqual(brightness(positions,colours),156,places=4)
        self.assertAlmostEqual(brightness(positions,colours,front=True),60,places=4)
        spec = {k:(p,colours[:3]) for k in ('patina','ironred','malachite')}
        other = {k:(p,colours[3:]) for k in spec}
        self.assertEqual(balance(other,spec)['patina'],1.08)
        self.assertEqual(balance(spec,other)['ironred'],.92)
        np.testing.assert_equal(wash(colours,'basalt',{},oxide=1.2),colours)
        trial = wash(colours,'ironred',{},oxide=(1.,1.5,1.2))
        np.testing.assert_equal(trial[-1],[180,255,216])
        self.assertEqual(colours[-1,1],180)
        with self.assertRaises(ValueError):
            wash(colours,'ironred',{},oxide=np.nan)

    def test_register_fixture(self):
        p = np.array([[0,0,0],[1,0,0],[0,1,0],[0,1,0],[1,0,0],[1,1,0]],'f')
        uv = p[:,:2].copy()*.25
        self.assertEqual(len(set(islands(p,uv))),1)
        split = uv.copy()
        split[3:] += .25
        self.assertEqual(len(set(islands(p,split))),2)
        trial,stats = register((p,uv),(p,uv+.125))
        self.assertEqual(stats['moved'],1)
        np.testing.assert_allclose(trial,uv,atol=1e-5)
        _,stats = register((p,uv),(p+[0,0,.08],uv+.125))
        self.assertEqual(stats['moved'],0)

    def test_changed_input(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/'test'
            p.write_bytes(b'a')
            reference = sweep.digest(p)
            self.assertEqual(sweep.verified(p,reference),p)
            p.write_bytes(b'b')
            with self.assertRaises(ValueError):
                sweep.verified(p,reference)

    def test_registered_outputs(self):
        report = json.loads((HERE/'report.json').read_bytes())
        for name,r in report['renders'].items():
            self.assertEqual(r['view'],report['cameras']['detail']['view'])
            self.assertEqual(sweep.digest(HERE/(name+'.jpg')),r['image'])
            self.assertEqual(r['renderer'],sweep.digest(HERE/'sweep.py'))
        for key,entry in report['cameras'].items():
            for cut,filehash in entry['baseline'].items():
                self.assertEqual(sweep.digest(HERE.parent/'patina'/f'{key}-{cut}.jpg'),filehash)
            self.assertLess(entry['within20mm'],entry['shared'])
            for variant in ('packed','balanced','oxide','warm','registered'):
                self.assertEqual(sum(v[0] for v in entry[variant]['switch'].values()),16384)
            for key2 in ('patina','malachite'):
                self.assertLess(entry['registeredDrift'][key2]['texelP50P95'][0],
                                entry['drift'][key2]['texelP50P95'][0])
                self.assertLess(entry['registered']['switch'][key2][2],entry['packed']['switch'][key2][2])
            self.assertGreater(entry['registered']['near'][1][5],0)
        detail = report['cameras']['detail']
        for cut in ('nearMips','midMips'):
            for name in ('weathered','original'):
                rows = detail[cut][name]
                self.assertEqual([r[0] for r in rows],list(range(12)))
                self.assertTrue(all(r[2]>0 and r[3]>0 for r in rows))


if __name__=='__main__':
    unittest.main()
