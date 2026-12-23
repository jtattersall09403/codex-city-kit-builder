import json
from pathlib import Path
import re
from struct import unpack
import unittest
from xml.etree import ElementTree

import numpy as np

import measure as m
import overlay


class TestScale(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = m.make()

    def test_no_relabelling(self):
        old = m.read('plan.json')['observations']
        for name,trial in self.report['aerial'].items():
            for k,mark in trial['marks'].items():
                self.assertEqual(old[name][k],mark['seen'])
            actual,predicted = trial['marks']['WestWay']['relativeX']
            self.assertEqual(actual*predicted<0,name=='South')

    def test_camera_inverse(self):
        for k,d in self.report['aerial'].items():
            pose = m.read('views.json')[k]
            for g in d['figures']:
                foot = g['mark'][::2]
                xyz = m.ray_plane(pose,d['size'],foot,2,m.roots.Z)
                np.testing.assert_allclose(m.intake.project(pose,xyz,d['size']),foot,atol=1.e-9)
            for mark in d['marks'].values():
                pt = m.ray_plane(pose,d['size'],mark['projected'],2,m.roots.Z)
                np.testing.assert_allclose(m.pixels(pose,d['size'],[pt])[0],mark['projected'],atol=1.e-9)

    def test_radius_options(self):
        checks = self.report['space']
        self.assertLess(checks[0]['rootSpareMM'],0)
        for item in checks[1:]:
            self.assertGreater(item['rootSpareMM'],0)
            self.assertTrue(item['routeCheck'] and all(item['uses'].values()))
            self.assertEqual(item['targets'],60)
        self.assertTrue(all(x['diametersPx']==sorted(x['diametersPx']) for x in self.report['aerial'].values()))

    def test_eye_constraints(self):
        for c in self.report['civic'].values():
            self.assertAlmostEqual(c['pose'][0][2]-m.roots.Z,m.EYE)
            for k in ('Door','Minders','Xanmeer'):
                self.assertFalse(any(c['controls'][k]['proxyHits'].values()))
            self.assertTrue(c['controls']['Forge']['behind'])
        walk = self.report['walking']
        self.assertFalse(walk['ThornCauseway']['controls']['fullyFramed'])
        self.assertTrue(walk['ThornWide']['controls']['fullyFramed'])
        self.assertFalse(any(walk['ForgeTurn']['proxyHits'].values()))

    def test_overlays(self):
        data = json.loads((m.HERE/'report.json').read_bytes())
        self.assertEqual(data,self.report)
        page = (m.HERE/'index.html').read_text()
        self.assertEqual(page,overlay.render(data))
        panels = re.findall(r'<img src="([^"]+)"[^>]*>(<svg.*?</svg>)',page,re.S)
        self.assertEqual(len(panels),7)
        for src,vectors in panels:
            with (m.HERE/src).open('rb') as file:
                w,h = unpack('>II',file.read(24)[16:24])
            svg = ElementTree.fromstring(vectors)
            self.assertEqual(svg.attrib['viewBox'],f'0 0 {w} {h}')


if __name__=='__main__':
    unittest.main()
