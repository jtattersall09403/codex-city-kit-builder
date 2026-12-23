"""Handed masonry, local runoff and service reveal readback."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'cities/tsonac/workshop/return-finish'
for directory in ('kits/core','kits/materials','kits/arnesian','review'):
    sys.path.append(str(ROOT/directory))
from clearance import triangles
from fabric import Fabric,frame
import return_finish as dress
import soil_sources

META=json.loads((ROOT/'kits/materials/scales.json').read_bytes())


class MarketFinish(unittest.TestCase):
    def test_bond_and_seats(self):
        for hand in (-1,1):
            shift=[-2.3,1.9,.47]
            angle=hand*np.pi/2
            previous=None
            for level in (0,1):
                f=Fabric('Side',level,profile='game')
                with f.at(*shift,angle):
                    dress.flank(f,hand=hand)
                self.assertEqual(len(f.hulls),2)
                if level:
                    self.assertEqual(f.hulls,previous)
                previous=f.hulls
                v=f.pack(META)
                self.assertEqual(set(v),{'patina'})
                self.assertTrue(np.isfinite(v['patina']).all())
                mesh=((v['patina'][:,:3]-shift)@frame(angle)).reshape(-1,3,3)
                self.assertGreater(mesh[:,:,2].max(),2.418)
                self.assertLess(mesh[:,:,2].min(),-.28)
                self.assertLess(mesh[:,:,1].min(),-.40)
                self.assertGreater(mesh[:,:,1].max(),.38)
        for value in (0,2,None):
            with self.assertRaises(ValueError):
                dress.flank(Fabric('Side'),hand=value)
            with self.assertRaises(ValueError):
                dress.runoff(value)

    def test_projectors(self):
        sources={name:dress.runoff(hand) for name,hand in [('left',-1),('right',1)]}
        sources['door']=dress.shelter(depth=3.7)
        with TemporaryDirectory() as folder:
            plan=Path(folder)/'soil.json'
            plan.with_name('soil-sources.json').write_text(json.dumps(dict(sources=sources)))
            with patch.dict(os.environ,SOIL_PLAN=str(plan)):
                x=dress.surface.cap_joints(3.6,6)
                points=np.column_stack((x,[-.4]*4,[2.43]*4))
                a,b=[soil_sources.attenuation(k,'patina',points) for k in ('left','right')]
                self.assertTrue((a>1.).all())
                np.testing.assert_allclose(a,b[::-1])
                self.assertTrue((a!=b).all())
                jamb=np.array([[.646,3.56,z] for z in (.04,1.28)])
                low,high=soil_sources.attenuation('door','freestone',jamb)
                self.assertGreater(low,high)
                self.assertEqual(soil_sources.attenuation('door','cedar',jamb),1.)

    def test_deeper_rotated_door(self):
        depth=4.05
        for level in (0,1):
            f=Fabric('Deep',level,profile='game')
            with f.at(1.,2.,0,np.pi):
                dress.ceiling(f,depth=depth,centre=1.97)
            p=np.concatenate(list(f.pack(META).values()))[:,:3]
            mesh=((p-[1.,2.,0])@frame(np.pi)).reshape(-1,3,3)
            for x,blocked in [(-.2,False),(-.34,True),(-.06,True)]:
                hits=triangles(mesh-[x,depth-.18,1.10],np.array([.73,.075,1.075]))
                self.assertEqual(hits.any(),blocked)

    def test_physical_rejections_and_cost(self):
        report=json.loads((HERE/'report.json').read_bytes())
        for check in (report['checks'],report['SSE']['tests']):
            for cut in check.values():
                self.assertFalse(any(cut['route']['sweeps']))
                self.assertTrue(all(cut['route']['controls']))
                self.assertGreater(cut['route']['headroomMm'][0],2230)
        for label in ('near','mid'):
            pair=report['separation'][label]
            self.assertEqual(pair['rejected'],[True,True])
            self.assertGreater(pair['samples'],65000)
            self.assertGreater(pair['differingFieldHalf'],pair['samples']/2)
            self.assertGreater(pair['differingDepth5mm'],pair['samples']/2)
            costs=report['cost']
            self.assertLess(costs['current'][label]['shapes'],costs['previous'][label]['shapes'])
            placed=sum(report['SSE']['stock'][row[0]][label]['triangles'] for row in report['layout'])
            self.assertEqual(costs['current'][label]['triangles'],placed)

    def test_render_evidence(self):
        report=json.loads((HERE/'report.json').read_bytes())
        base=json.loads((HERE.parent/'returns/report.json').read_bytes())
        for path in (Path(dress.__file__),HERE/'check.py',HERE.parent/'returns/report.json'):
            self.assertEqual(report['sources'][path.name],sha256(path.read_bytes()).hexdigest())
        for key,row in report['renders'].items():
            self.assertEqual(row['image'],sha256((HERE/(key+'.jpg')).read_bytes()).hexdigest())
            self.assertFalse(row['missing'])
            if key in base['renders']:
                for field in ('view','level','grey','sunDirection','width','height','ambientSamples'):
                    self.assertEqual(row[field],base['renders'][key][field])
        for label in ('near','mid'):
            pair=report['contrast'][label]
            self.assertEqual(pair['current']['opening'],pair['previous']['opening'])
            for patch_name in ('left','right','head'):
                self.assertGreater(pair['current'][patch_name]['median'],pair['previous'][patch_name]['median'])
            self.assertGreater(pair['current']['difference'],pair['previous']['difference']*1.75)


if __name__=='__main__':
    unittest.main()
