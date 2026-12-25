"""Pack field stock at both detail levels and test every field against the survey."""
import itertools
from pathlib import Path
import sys
import unittest
import numpy as np
from shapely.geometry import box, LineString
from shapely.affinity import translate

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP):
    sys.path.insert(0,str(ROOT/folder))

import fieldwork
import thorn_site
import thorn_water
from fabric import Fabric, frame


class Fieldwork(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=thorn_site.load(ROOT/'tests/fixtures/thorn-compact.json')
        cls.rows=[]
        cls.points={}
        lib={}
        for i,xy in enumerate(cls.plan['paddies']):
            rows=[]
            fieldwork.dress(lib,lambda k,x,y,z=0,a=0:rows.append((k,x,y,z,a)),i)
            cls.rows.append(rows)
        meta=thorn_site.load(ROOT/'kits/materials/scales.json')
        for key,build in lib.items():
            points=[]
            for lod in (0,1):
                f=Fabric(key,lod,profile='game')
                build(f)
                mesh=np.concatenate(list(f.pack(meta).values()))
                if not np.isfinite(mesh).all():raise ValueError(key,'nonfinite mesh')
                points.append(mesh[:,:3])
                for x,y,z,w,d,h,*basis in f.hulls:
                    corners=np.array(list(itertools.product((-.5,.5),repeat=3)))*[w,d,h]
                    points.append(corners@np.array(basis).reshape(3,3).T+[x,y,z])
            cls.points[key]=np.vstack(points)

    def test_feeder_alignment(self):
        lib={}
        rows=[]
        thorn_water.paddy(lib,lambda k,x,y,z=0,a=0:rows.append((k,x,y,z,a)))
        gate=next(row for row in rows if row[0]=='ThornSluice')
        ditch=Fabric('ThornDitch')
        lib['ThornDitch'](ditch)
        feeder=next(p for p in ditch.sockets if p[0]=='feeder')
        lift=next(row for rows in self.rows for row in rows if row[0]=='ThornLift')
        self.assertEqual(feeder[1],gate[1])
        self.assertEqual(lift[1],gate[1])
        self.assertGreater(lift[2]+self.points['ThornLift'][:,1].min(),gate[2]+.26)
        self.assertLess(self.points['ThornLift'][:,2].min(),feeder[3])

    def test_stock_and_clearances(self):
        source=thorn_site.load(ROOT/'cities/thorn/terrain/source.json')
        roads=[LineString(line).buffer(w/2+1.38)
               for w,line in thorn_site.routes(self.plan,source).values()]
        plots=[thorn_site.footprint(b) for b in self.plan['buildings']]
        self.assertEqual(len(self.rows),6)
        self.assertEqual(sum(row[0]=='ThornLift' for rows in self.rows for row in rows),1)
        for (u,v),rows in zip(self.plan['paddies'],self.rows):
            with self.subTest(field=(u,v)):
                keys=[r[0] for r in rows]
                self.assertEqual(keys.count('ThornStook'),1)
                self.assertEqual(keys.count('ThornRick'),1)
                self.assertGreaterEqual(keys.count('ThornHurdle'),5)
                keep=[box(-11.10,-5.31,-9.74,-4.76),box(.35,-8,1.69,8),
                      box(-10.86,-.52,-9.98,.52)]
                for key,x,y,z,a in rows:
                    pts=self.points[key]@frame(a).T+[x,y,z]
                    xy=pts[:,:2]
                    q=box(*xy.min(0),*xy.max(0))
                    self.assertTrue(box(-12,-8,12,8).covers(q),key)
                    self.assertFalse(any(p.intersects(q) for p in keep),key)
                    keep.append(q)
                    placed=translate(q,u,v)
                    self.assertFalse(any(p.intersects(placed) for p in roads+plots),key)


if __name__=='__main__':
    unittest.main()
