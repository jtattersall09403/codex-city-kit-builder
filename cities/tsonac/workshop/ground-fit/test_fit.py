"""Run in this folder. All tests use local, unmodified trial inputs."""
from unittest import TestCase, main
from unittest.mock import patch
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import fit


class SiteTrial(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=fit.build()

    def test_rigid_replay(self):
        source=fit.read(fit.HERE/'fit.json')
        self.assertEqual(source['search']['berthPasses'],self.r['search']['berthPasses'])
        for key in ('trial','pin','aligned','adjacent20'):
            a=self.r[key]
            for k,v in a['screen'].items():
                self.assertAlmostEqual(source[key]['screen'][k],v,places=5)
            p=fit.world([[0,0],[104,0],[0,92]],a['transform'])
            np.testing.assert_allclose(np.linalg.norm(p[1:]-p[0],axis=1),[104,92])
        proposal=self.r['trial']
        self.assertEqual(set(proposal['regions']),set(fit.PLACES))
        self.assertAlmostEqual(proposal['screen']['area_m2'],fit.BOUND.area,delta=1)
        self.assertLess(proposal['screen']['cut_m3'],self.r['aligned']['screen']['cut_m3'])
        self.assertGreater(proposal['screen']['support_m3'],self.r['aligned']['screen']['support_m3'])

    def test_berth_controls(self):
        for zone in self.r['trial']['water'].values():
            self.assertGreater(zone['underRaft'],fit.CLEAR)
        self.assertLess(self.r['pin']['water']['XanucStone']['lowDepth'],0)
        self.assertLess(self.r['aligned']['water']['raftExit']['lowDepth'],0)
        # Bilinear saddle with an extremum in the middle of an oblique edge.
        grid=np.zeros_like(fit.Z)
        grid[154,156]=1
        with patch.object(fit,'Z',grid):
            g=fit.sh.Polygon([(0,0),(1,0),(0,1)])
            np.testing.assert_allclose(fit.bed_range(g,(0,0,0)),[0,.25])

    def test_connections_and_risers(self):
        paths=self.r['routes']
        for key in ['343','344']:
            self.assertEqual(paths[key]['risers'],36)
            self.assertLess(paths[key]['maxContinuousGrade'],.18)
            x,y,z=paths[key]['world'][-1]
            self.assertAlmostEqual(float(fit.survey(np.array([[x,y]]))[0]),z)
        for p in paths.values():
            self.assertLess(p['corridorConflict'],1e-7)
            nodes=np.array(p['world'])
            for u,v,leg in zip(nodes,nodes[1:],p['segments']):
                _,xyz=fit.section(u,v,leg)
                np.testing.assert_allclose(xyz[[0,-1]],[u,v])
                self.assertLessEqual(leg['riser'],.18+1e-6)
                self.assertGreater(leg['spare'],-.0001)
        for first,i,second,j in [('343',0,'WestWay',0),('344',0,'BankWalk',-1),
                ('BankWalk',0,'ThornCauseway',-1),('WestWay',-1,'MarketStair',-1),
                ('MarketStair',0,'BankWalk',-3)]:
            np.testing.assert_allclose(paths[first]['world'][i],paths[second]['world'][j])
        np.testing.assert_allclose(paths['QuaySpur']['local'][-1],[45.25,-5,1.5])
        with patch.object(fit,'WIDTH',2.2),self.assertRaises(ValueError):
            fit.check_routes(fit.TRIAL)
        with self.assertRaises(ValueError):
            fit.segment(np.zeros(3),np.array([1,0,2]),'inside')

    def test_links(self):
        joins=self.r['trial']['links']
        self.assertEqual(set(joins),set(fit.D['links']))
        self.assertEqual(sum(bool(v['raiseBearingBy']) for v in joins.values()),5)
        for k,v in joins.items():
            self.assertAlmostEqual(v['minSoffit']-v['street'],fit.D['links'][k]['min_soffit_clear_m'])
            for h in v['hosts']:
                host=fit.PLACES[h]
                self.assertGreaterEqual(host['z']+host['height']+v['raiseBearingBy'].get(h,0)+1e-6,v['minSoffit'])


if __name__=='__main__':
    main()
