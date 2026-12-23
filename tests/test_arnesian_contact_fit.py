"""Opt-in local hull replacements and the recorded two-cut SE check."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'cities/tsonac/workshop/contact-fit'
for directory in ('kits/core','kits/materials','kits/arnesian'):
    sys.path.append(str(ROOT/directory))
import contact_fit
from fabric import Fabric,frame
import stone

META=json.loads((ROOT/'kits/materials/scales.json').read_bytes())


class ContactFit(unittest.TestCase):
    def test_other_spans_and_local_axes(self):
        shift=np.array([4.3,-5.,.7])
        turn=np.pi/2
        for build,count,options in [(stone.pier,7,dict(width=.59,height=2.76)),
                                    (stone.cornice,9,dict(length=4.2,depth=.69)),
                                    (stone.cornice,3,dict(length=1.85,depth=.54))]:
            for level in (0,1):
                original,local,placed=[Fabric('Test',level,profile='game') for _ in range(3)]
                options.update(seed=81,wear=.81,weathered=True)
                build(original,**options)
                fitted=contact_fit.fitted(build)
                fitted(local,**options)
                self.assertEqual(local.sockets,original.sockets)
                self.assertEqual(len(local.hulls),count)
                self.assertEqual(local.r.getstate(),original.r.getstate())
                a,b=original.pack(META),local.pack(META)
                self.assertEqual(a.keys(),b.keys())
                for key in a:
                    np.testing.assert_array_equal(a[key],b[key])
                placed.hit(0,0,0,3,1,2)
                placed.socket('host',0,0,0)
                prefix=placed.hulls[0].copy()
                with placed.at(*shift,turn):
                    fitted(placed,**options)
                self.assertEqual(placed.hulls[0],prefix)
                self.assertEqual(len(placed.hulls),count+1)
                for src,dst in zip(local.hulls,placed.hulls[1:]):
                    np.testing.assert_allclose(frame(turn)@src[:3]+shift,dst[:3])
                    np.testing.assert_allclose(src[3:6],dst[3:6])
                    np.testing.assert_allclose(frame(turn),np.reshape(dst[6:],(3,3)),atol=1.e-8)
                    self.assertGreater(min(dst[3:6]),0)

    def test_unrecognised_signature(self):
        for piece in (stone.pier,stone.cornice,lambda f:f.hit(0,0,0,1,1,1)):
            with self.assertRaises(ValueError):
                contact_fit.fitted(piece)(Fabric('Control',profile='game'))

    def test_verified_cuts(self):
        r=json.loads((HERE/'report.json').read_bytes())
        for source in [Path(contact_fit.__file__),Path(stone.__file__),HERE/'audit.py',
                       HERE.parent/'budget/weathered.json',HERE.parent/'patina/probe.py']:
            self.assertEqual(r['inputs'][source.name],sha256(source.read_bytes()).hexdigest())
        a,b=r['before'],r['after']
        self.assertEqual((a['boxes'],b['boxes']),(17,23))
        self.assertLess(b['cornerErrorMm'],.002)
        self.assertEqual(a['sockets'],b['sockets'])
        self.assertEqual(a['cuts']['mid'],b['cuts']['mid'])
        for k in ('packed','corners','triangles','shapes'):
            self.assertEqual(a['cuts']['near'][k],b['cuts']['near'][k])
        self.assertNotEqual(a['cuts']['near']['bound'],b['cuts']['near']['bound'])
        self.assertLess(b['cuts']['near']['bytes']-a['cuts']['near']['bytes'],1024)

    def test_depth_and_controls(self):
        r=json.loads((HERE/'report.json').read_bytes())
        self.assertGreater(r['after']['checks']['removedShaftMisses'],0)
        self.assertGreater(r['after']['checks']['removedStripLateMm'],100)
        for kind in ('packed','SSE'):
            a,b=[r[stage]['checks'][kind] for stage in ('before','after')]
            self.assertEqual(a['cameras']['main']['ahead100mm'],1528)
            self.assertEqual(a['cameras']['main']['byBox']['14'],1368)
            self.assertLess(b['cameras']['main']['ahead100mm'],130)
            self.assertLess(b['head']['meanAbsMm'],4)
            self.assertLess(b['head']['lateMm'],15)
            self.assertEqual(b['bearingRays'],19908)
            self.assertEqual(b['clearanceAndControls'][0],0)
            self.assertTrue(all(b['clearanceAndControls'][1:]))
            self.assertFalse(any(b['market']['route']['sweeps']))
            self.assertTrue(all(b['market']['route']['controls']))
            for joint in b['market']['contacts'].values():
                self.assertGreater(joint['overlapMm'][0],0)
            for key,old in a['cameras'].items():
                new=b['cameras'][key]
                for x,y in [('ahead100mm','behind100mm'),('onlyNear','onlyOther')]:
                    self.assertLess(new[x]+new[y],old[x]+old[y])


if __name__=='__main__':
    unittest.main()
