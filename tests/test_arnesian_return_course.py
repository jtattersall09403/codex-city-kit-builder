"""A second return and the measured market assembly. No maps needed."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'cities/tsonac/workshop/returns'
for directory in ('kits/core','kits/materials','kits/arnesian','review'):
    sys.path.append(str(ROOT/directory))
from clearance import triangles
from fabric import Fabric,frame
import return_course as stock

META=json.loads((ROOT/'kits/materials/scales.json').read_bytes())


class MarketReturn(unittest.TestCase):
    def test_limits(self):
        for build,options in [(stock.apron,dict(rise=.30)),
                              (stock.apron,dict(tread=.20)),
                              (stock.apron,dict(gutter=float('nan'))),
                              (stock.shop,dict(depth=2.82)),
                              (stock.ceiling,dict(centre=2.34,depth=3.44)),
                              (stock.counter_room,dict(depth=6.0)),
                              (stock.passage,dict(depth=float('inf')))]:
            f=Fabric('NoWalls',profile='game')
            with self.assertRaises(ValueError):
                build(f,**options)
            self.assertFalse(f.faces or f.hulls or f.sockets)

    def test_rotated_deeper_return(self):
        centre,depth=2.18,4.05
        angle=np.pi/2
        shift=np.array([3.,4.,1.])
        for level in (0,1):
            f=Fabric('DeepMarket',level,profile='game')
            with f.at(*shift,angle):
                stock.shop(f,centre=centre,depth=depth)
                stock.ceiling(f,centre=centre,depth=depth)
                stock.passage(f,depth=depth)
                stock.counter_room(f,depth=depth)
                stock.apron(f,depth=depth,tread=.52,rise=.125,gutter=.18,seed=62)
            sockets={s[0]:s[1:] for s in f.sockets}
            np.testing.assert_allclose(sockets['screen'],[3-centre,5.08,3.15,0],atol=1.e-7)
            np.testing.assert_allclose(sockets['service'][:3],[3-depth-.66,3.8,1])
            points=np.concatenate(list(f.pack(META).values()))
            self.assertTrue(np.isfinite(points).all())
            # Test untransformed clearance coordinates against rotated packed vertices.
            mesh=((points[:,:3]-shift)@frame(angle)).reshape(-1,3,3)
            for x,contact in [(-.2,False),(.03,True)]:
                hits=triangles(mesh-[x,centre,1.1],np.array([.73,1.45,1.065]))
                self.assertEqual(hits.any(),contact)

    def test_sweeps_and_readback(self):
        r=json.loads((HERE/'report.json').read_bytes())
        self.assertEqual(len(r['pieces']),8)
        for sections in (r['checks'],r['SSE']['tests']):
            for table in sections.values():
                self.assertFalse(any(table['route']['sweeps']))
                self.assertTrue(all(table['route']['controls']))
                self.assertGreater(table['route']['headroomMm'][0],2180)
                for joint in ('pierReturns','lintelBack','footings'):
                    self.assertGreater(table['contacts'][joint]['overlapMm'][0],0)
            for label in ('near','mid'):
                self.assertGreater(sections[label]['contacts']['pullAboveCounterMm'],10)
                for bed in sections[label]['route']['drain']:
                    self.assertGreater(bed['fallMm'],18)
            for bed in sections['collision']['route']['drain']:
                self.assertEqual(bed['depthMm'],[0]*3)
        for index,label in enumerate(('near','mid')):
            actual=sum(r['SSE']['stock'][key][label]['triangles'] for key,*rest in r['layout'])
            self.assertEqual(actual,r['triangles'][index])
        for pair in r['SSE']['stock'].values():
            self.assertLess(pair['near']['hullErrorMm'],.002)

    def test_comparable_frames(self):
        data=json.loads((HERE/'report.json').read_bytes())
        for source in (Path(stock.__file__),HERE/'contact.py',HERE/'fit.py'):
            self.assertEqual(data['sources'][source.name],sha256(source.read_bytes()).hexdigest())
        for name,view in data['renders'].items():
            self.assertEqual(sha256((HERE/(name+'.jpg')).read_bytes()).hexdigest(),view['image'])
            self.assertFalse(view['missing'])
            prefix,kind=name.split('-')
            baseline=data['renders'][prefix+'-near']
            for field in ('view','atlas','width','height','sunDirection'):
                self.assertEqual(view[field],baseline[field])
            self.assertEqual(view['level'],int(kind=='mid'))
            self.assertEqual(view['grey'],kind=='grey')


if __name__=='__main__':
    unittest.main()
