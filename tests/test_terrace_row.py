"""Site-independent contract for continuous terrace housing. PYTHONPATH=src."""
import sys
from pathlib import Path
for name in ("kits/core","kits/materials","kits/blackwood","cities/gideon","targets/skyrim-argonia"):
    sys.path.append(str(Path(__file__).resolve().parents[1]/name))
import json,math,unittest
from collections import Counter
import numpy as np
import shapely as sh
from shapely.affinity import translate
from fabric import frame,Fabric
from terraceband import divide
import terrace_row
import compose

class TerraceRow(unittest.TestCase):
    plots=[dict(name='West',width=3),dict(name='Middle',width=4,style=['ashlar','ochre'],chimney=False),dict(name='East',width=3)]
    knots=[[0,2.76],[3.1,2.76],[12,3.94],[24.31,5.24],[32,5.51]]
    pitch=.31
    def plan(self,pose=(0,0,0,0),**kw):
        opts=dict(plots=self.plots,knots=self.knots,pitch=self.pitch)
        return compose.compile_plan({'site':[dict(id='court',recipe='terrace-row',parameters={**opts,**kw},pose=pose)]})
    def test_coverage(self):
        bays=list(divide([9.6,12.8,9.6],self.knots,pitch=self.pitch))
        self.assertEqual([len(b.knots)for b in bays],[3,3,3])
        q=[translate(b.poly(),b.start)for b in bays]
        whole=sh.Polygon([(0,0),(32,0),*reversed(self.knots)])
        self.assertLess(sh.union_all(q).symmetric_difference(whole).area,1.e-7)
        self.assertAlmostEqual(sum(p.area for p in q),whole.area)
        self.assertAlmostEqual(whole.area,136.20765)
    def test_fittings(self):
        original=self.plan()
        codes=Counter(r[0]for r in original)
        self.assertEqual((codes['Leaf'],codes['Party'],codes['Chimney'],codes['Plinth']),(3,4,2,10))
        self.assertFalse(any(k.startswith(('Pan','Firebreak','LeanTo'))for k in codes))
        from terrace_parts import BAYS
        self.assertEqual(sum(codes[k] for k in BAYS),codes['Rail'])
        self.assertGreater(codes['Terrace'],0)
        self.assertFalse(any(r[0] in BAYS for r in self.plan(retaining=False)))
        custom={k for k in codes if k.startswith('BackCourt')}
        self.assertEqual(len(custom),3)
        extras=compose.variants(original,set(codes)-custom)
        for yaw in [17,90,156,274]:
            p=[-74,12.01,31.4];rot=frame(math.radians(yaw))
            turned=self.plan([*p,yaw])
            self.assertEqual(len(turned),len(original))
            for a,b in zip(original,turned):
                self.assertEqual((a[0],a[5:]),(b[0],b[5:]))
                np.testing.assert_allclose(rot@a[1:4]+p,b[1:4],atol=1.e-7,rtol=0)
                self.assertAlmostEqual(a[4]+math.radians(yaw),b[4])
        for k in custom:
            crest=None
            for lod in (1,0):
                f=Fabric(k,lod,profile='game');extras[k](f)
                count=Counter(v[0]for v in f.sockets)
                self.assertEqual((count['highSeat'],count['drain']),(1,1))
                self.assertEqual(count['wallBearing'],count['houseBearing'])
                self.assertEqual(count['flue'],int(count['houseBearing']==3))
                self.assertTrue(np.isfinite(f.hulls).all() and np.min(np.array(f.hulls)[:,3:6])>0)
                self.assertTrue(all(np.isfinite(p).all()for shapes in f.faces.values()for p,*_ in shapes))
                if crest is None:crest=f.sockets
                self.assertEqual(crest,f.sockets)
    def test_reject(self):
        for kw in [dict(plots=[]),dict(plots=[self.plots[0]]*3),dict(plots=[dict(name='N',width=5)]),
                   dict(pitch=.6),dict(wall=7),dict(knots=[[0,2.88],[12,2.87],[32,4.1]]),
                   dict(knots=[[0,2.7],[2,4.2],[32,4.3]]),dict(knots=[[0,2.7],[31,4.3]]),
                   dict(knots=[[0,2.7],[32,8.71]]),dict(knots=[[0,2.7],[32,float('nan')]])]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):self.plan(**kw)
    def test_cells(self):
        import roomset
        args=dict(plots=self.plots,knots=self.knots,pitch=self.pitch)
        programme={'West':'ink curing','Middle':'copy drying','East':'binding boards'}
        cells=terrace_row.cells('court',programme,**args)
        site={'layout':self.plan([33,-7,12,147])}
        self.assertEqual(len(cells),len({h.shell for h in cells.values()}))
        for slot,h in cells.items():
            entry=roomset.exterior(site,h.room())
            self.assertEqual(entry['slot'],slot+'/entry.1')
            self.assertAlmostEqual(h.checks['pass'][2],3.434)
            self.assertEqual(h.routes['through'][-1],h.checks['rearEnd'])
            self.assertTrue(all(abs(p[2]-3.4)<.001 for p in h.routes['through'][-8:]))
            f=Fabric(h.shell,1,profile='game');h.build(f)
            self.assertEqual(sum(v[0]=='flue' for v in f.sockets),int(h.n==3))
            if h.n==4:self.assertEqual(h.routes['through'][1][1],h.checks['landing0'][1])
        with self.assertRaises(ValueError):terrace_row.cells('court',{},**args)
    def test_existing_house(self):
        rows=[]
        compose.house(compose.Group(rows),bays=(3,1),neighbours=(0,0))
        count=Counter(v[0]for v in rows)
        self.assertEqual([count[k] for k in ('Leaf','Pan1','Firebreak1')],[1,3,2])

if __name__=='__main__':unittest.main()
