"""Shared shell and house geometry, including the buried Ruction stair."""
import sys,unittest,math
from pathlib import Path
import numpy as np
for p in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/p))
from fabric import Fabric,site_plan,frame
import drumrooms as dr

class ArenaHomes(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        import json
        control=json.loads((Path(__file__).resolve().parents[1]/"examples/arena-rooms.json").read_bytes())
        dr.schedule.cache_clear()
        self.addCleanup(dr.schedule.cache_clear)
        self.enterContext(patch.object(dr,"site_plan",lambda k:control if k=="arena.json" else site_plan(k)))
    def test_matched_planes(self):
        rooms=dr.schedule()
        for c in rooms.values():
            ext=Fabric(c.key,1)
            dr.outside(ext,c)
            for framecut in (c,c.foot()):
                self.assertAlmostEqual(framecut.plan.area,sum(dr.sh.Polygon(p).area for p in framecut.cells))
            entries=[v[1:4]for v in ext.sockets if v[0]=='pass']
            self.assertEqual(len(entries),0 if c.use=='forge' else c.levels-c.start)
            if c.open:
                pt=dr.sh.Point(next(v[1:3]for v in ext.sockets if v[0]=='gully'))
                self.assertGreater(c.plan.boundary.distance(pt),.402)
                self.assertTrue(c.plan.contains(pt))
            if c.use=='forge':continue
            import homestead
            h=dr.attach(homestead.House(c.name.split()[-1],site_plan('homestead.json')[c.name.split()[-1]]))
            inner=Fabric(h.shell,1)
            h.build(inner)
            self.assertTrue(np.allclose(entries,[v[1:4]for v in inner.sockets if v[0]=='pass']))
            self.assertEqual(sum(v[0]=='daylight' for v in inner.sockets),sum(row.count('W') for storey in h.spec['walls'] for row in storey)
                -sum(c in 'WG' and h.crossed(j,l) for j,storey in enumerate(h.spec['walls']) for l,c in enumerate(storey[2])))       # none where the stair climbs
    def test_vault(self):
        c=dr.schedule()['Tenement 24']
        angle=site_plan('undercroft.json')['bearing']['arenaSector']*math.pi/18
        center=dr.site_plan('arena.json')['centre'][:2]
        hull=np.array(c.foot().plan.exterior.coords)
        local=(hull@frame(c.pose[3])[:2,:2].T+c.pose[:2]-center)@frame(angle)[:2,:2]
        self.assertLess(local[:,0].max(),-(1.32+.262/2+.19))
        self.assertLess(c.foot().plan.area,c.plan.area)
        # Include the actual bearing post. Its diagonal is wider than half
        # the post and can reach a vault even with a clear cut polygon.
        f=Fabric('VaultSeat',1)
        dr.inside(f,c)
        heel=next(h for h in f.hulls if np.allclose(h[:2],c.foot().back[-1]))
        corners=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*heel[3:5]/2
        corners=corners@np.reshape(heel[6:],(3,3))[:2,:2].T+heel[:2]
        local=(corners@frame(c.pose[3])[:2,:2].T+c.pose[:2]-center)@frame(angle)[:2,:2]
        self.assertLess(local[:,0].max(),-(1.32+.262/2+.035))
    def test_clear_gully(self):
        # The leader collar and shoe must not occupy the player centre.
        for c in dr.schedule().values():
            if not c.open:continue
            for lod in (0,1):
                f=Fabric(c.key,lod,profile='game')
                dr.outside(f,c)
                x,y,z=next(v[1:4] for v in f.sockets if v[0]=='gully')
                seat=dr.sh.Point(x,y)
                self.assertTrue(c.plan.contains(seat.buffer(.402)))
                for mat in ('bronze','iron'):
                    for poly,_,_ in f.faces[mat]:
                        if poly[:,2].max()<z+.10 or poly[:,2].min()>z+128/70:continue
                        outline=dr.sh.MultiPoint(poly[:,:2]).convex_hull
                        if poly[:,2].max()>z+32/70:
                            self.assertGreater(outline.distance(seat),32/70)
                        else:
                            self.assertGreater(outline.distance(seat),.075)
    def test_keep_exits(self):
        for sector in (9,27):
            with self.assertRaises(ValueError):dr.article(lambda *args:None,start=sector)

    def test_unseen_ring(self):
        # Forty sectors, gates at 10 and 30, the drum wall 0.62 m further out: rooms follow the ring's own chords.
        seat=dict(sectors=40,gates=[10,30],wall=13.9)
        y=dr.rings.yard(dict(seating=seat));n,d=y['n'],y['d']
        for kw in (dict(start=3,count=2),dict(start=15,count=3,use='ice',levels=1,bays=(3,2))):
            rows=[];c=dr.article(lambda *a:rows.append(a),seating=seat,**kw)
            back=c.back@frame(c.pose[3])[:2,:2].T+c.pose[:2]
            for (u,v),j in zip(back[1:],c.sectors):
                self.assertAlmostEqual(math.hypot(u,v),(13.31+d)/math.cos(math.pi/n),9)
                self.assertAlmostEqual(math.atan2(u,-v)%math.tau,(j+.5)*math.tau/n,9)
            keys=[r[0] for r in rows]
            self.assertEqual(keys.count('RimArch'),2)
            self.assertEqual(keys.count('RimBack'),n-2-(len(c.sectors) if c.levels==2 else 0))
            # The lit and blank drum faces span the ring's own chord at the bearing.
            light={dr.tag('light',lit,2*(13.31+d)*y['K']) for lit in (True,False)}
            faces=[r[4] for r in rows if r[0] in light]
            self.assertEqual(len(faces),len(c.sectors) if c.levels==2 else 0)
            for a in faces:self.assertAlmostEqual(math.remainder(a*n/math.tau,1),0,9)
        for gate in (10,30):
            with self.assertRaises(ValueError):dr.article(lambda *a:None,start=gate,seating=seat)

if __name__=='__main__':unittest.main()
