"""Seen terrain on a turned coupon: open soil, soil under a canopy and soil inside a pier."""
import json,math,sys,tempfile,unittest
from itertools import product
from pathlib import Path
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(ROOT/part))
from ground_probe import Terrain
import landhits

def tile(x0,x1,y0,y1,z):
    a,b,c,d=(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)
    return np.array([[a,b,c],[a,c,d]],'f')
def solid(x0,x1,y0,y1,z0,z1):
    c=np.array(list(product((x0,x1),(y0,y1),(z0,z1))),'f')
    quads=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    return np.array([[c[a],c[b],c[k]] for a,b,k,l in quads]+[[c[a],c[k],c[l]] for a,b,k,l in quads],'f')[:,::-1]

class LandHits(unittest.TestCase):
    def scene(self,yaw=.7,at=(31,-12,5),canopy=2):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        path=Path(tmp.name)
        groups=dict(Earth=tile(-6,6,-4,4,0),PaveA=tile(-6,-2,-4,4,.047),
                    Canopy=tile(-2,canopy,-4,4,4.5)[:,::-1],Pier=solid(3,5,-1,1,-.5,4))
        layout=[];pieces={}
        with (path/'city0.bin').open('wb') as stream:
            for k,t in groups.items():
                p=np.zeros((len(t)*3,8),'<f4');p[:,:3]=t.reshape(-1,3)
                pieces[k]={'0':[['stone',stream.tell(),len(p)]]}
                p.tofile(stream);layout.append([k,*at,yaw,'test',1,1,1])
        (path/'city.json').write_text(json.dumps(dict(layout=layout,pieces=pieces)))
        c,s=math.cos(yaw),math.sin(yaw)
        def world(u,v):return [at[0]+u*c-v*s,at[1]+u*s+v*c]
        return Terrain(path),world
    def run_domain(self,ring,expect='covered',**extra):
        scene,world=self.scene()
        spec=dict(terrain='Earth',pitch=.1,domains=[dict(name='Coupon',polygon=[world(*p) for p in ring],expect=expect,**extra)])
        return landhits.review(scene,spec,Path('.'))['domains'][0]
    def test_cover_hides_terrain(self):
        r=self.run_domain([(-5.5,-3),(-2.5,-3),(-2.5,3),(-5.5,3)])
        self.assertEqual((r['seen'],r['unintended'],r['clusters']),(0,0,[]))
    def test_skin_screens_without_losing_the_open_strip(self):
        r=self.run_domain([(-5.5,-3),(-.5,-3),(-.5,3),(-5.5,3)],under='Pave')
        self.assertEqual(r['underSkin']+r['seen'],3000)
        self.assertAlmostEqual(r['seen'],900,delta=2)
    def test_canopy_soil_is_seen_from_actor_height_only(self):
        r=self.run_domain([(-1,-3),(1,-3),(1,3),(-1,3)])
        self.assertEqual(r['sky'],0)
        self.assertEqual(r['actor'],r['dry'])
        self.assertEqual(r['unintended'],r['dry'])
        self.assertAlmostEqual(r['clusters'][0]['area'],12,delta=.3)
        self.assertEqual(r['clusters'][0]['above'],{'Canopy':r['dry']})
    def test_soil_inside_masonry_is_not_seen(self):
        r=self.run_domain([(3.2,-.8),(4.8,-.8),(4.8,.8),(3.2,.8)])
        self.assertEqual((r['seen'],r['dry']>200),(0,True))
    def test_open_topped_shell_still_encloses(self):
        # The same pier without a lid or base, under a separate slab, as a wall under its walk.
        scene,world=self.scene(canopy=6)
        k=list(scene.keys).index('Pier')
        mesh=scene.mesh
        def hollow(i):
            t=mesh(i)
            return t if i!=k else np.ascontiguousarray(t[np.ptp(t[:,:,2],axis=1)>.1])
        scene.mesh=hollow
        spec=dict(terrain='Earth',pitch=.1,domains=[dict(name='Shell',polygon=[world(*q) for q in [(3.2,-.8),(4.8,-.8),(4.8,.8),(3.2,.8)]],expect='covered')])
        r=landhits.review(scene,spec,Path('.'))['domains'][0]
        self.assertEqual((r['seen'],r['dry']),(0,256))
    def test_long_wall_under_an_overlapping_walk_still_encloses(self):
        # An open-ended wall run on a grid axis with the walk shell's soffit buried inside it, as a curtain panel.
        # Rays along the run find no end face, so only the two opposite faces enclose the soil.
        scene,world=self.scene(yaw=0.)
        k=list(scene.keys).index('Pier')
        mesh=scene.mesh
        body=solid(-8,12,-.6,.6,-.5,4);body=body[np.ptp(body[:,:,0],axis=1)>.1]
        walk=solid(-8,12,-.9,.9,3,4.5)
        def run(i):
            if i!=k:return mesh(i)
            c,s=1.,0.;t=np.concatenate([body,walk]).astype(float)
            u,v=t[:,:,0].copy(),t[:,:,1].copy()
            t[:,:,0]=31+u*c-v*s;t[:,:,1]=-12+u*s+v*c;t[:,:,2]+=5
            return np.ascontiguousarray(t,'f')
        scene.mesh=run
        spec=dict(terrain='Earth',pitch=.1,domains=[dict(name='Run',polygon=[world(*q) for q in [(3.2,-.4),(4.8,-.4),(4.8,.4),(3.2,.4)]],expect='covered')])
        r=landhits.review(scene,spec,Path('.'))['domains'][0]
        self.assertGreater(r['dry'],100)
        self.assertEqual(r['seen'],0)
    def test_named_soil_and_allowed_box_do_not_fail(self):
        open_ring=[(2.2,2),(5.8,2),(5.8,3.8),(2.2,3.8)]
        r=self.run_domain(open_ring,'soil',layer='loam',grass='none')
        self.assertEqual((r['sky'],r['unintended'],r['layer']),(r['dry'],0,'loam'))
        r=self.run_domain(open_ring)
        self.assertEqual(r['unintended'],r['dry'])
        r=self.run_domain(open_ring,allow=[dict(name='Bed',box=[0,-40,60,20],reason='planting')])
        self.assertEqual((r['unintended'],r['allowed'][0]['seen']),(0,r['dry']))
    def test_wall_footprint_and_spans_from_site_data(self):
        # Two turned, stretched panels and a guard from a plan file; a span cut from a road with no clearance.
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        plans=Path(tmp.name)/'plans';survey=Path(tmp.name)/'survey';plans.mkdir();survey.mkdir()
        (plans/'curtain.json').write_text(json.dumps(dict(wall=dict(piece='Run',face=.8,panel=5.),guards=dict(Post=[3,2]))))
        (survey/'district.json').write_text(json.dumps(dict(roads=dict(way=[[0,-9,0],[0,9,0]]))))
        (survey/'outbound.json').write_text(json.dumps(dict(crossings=dict(Arch=[dict(a=[0,-2,1],b=[0,2,1])]))))
        a=.4;c,s=math.cos(a),math.sin(a)
        scene=type('S',(),{})();scene.layout=[['Run',20+5.5*c*k,5.5*s*k,0,a,'w',1.1,1,1] for k in (0,1)]+[['Post',40,0,0,1.,'w',1,1,1],['Shed',50,0,0,0,'w',1,1,1]]
        spec=dict(domains=[dict(name='Town',polygon=[[-5,-5],[-1,-5],[-1,5],[-5,5]]),
            dict(name='Body',walls='curtain.json'),
            dict(name='Bank',ring=['Town',0,3],outside=['Body']),
            dict(name='Spans',spans=['Arch'],half=1),
            dict(name='Road',roads=['way'],half=.5,outside=[['Spans',0],'Town'],clear=.25)])
        made=landhits.shapes(spec,scene,survey,plans)
        self.assertAlmostEqual(made['Body'].area,2*5.5*1.6+6,delta=1e-6)
        self.assertTrue(made['Body'].contains(sh.Point(20+5.5*c-.8*s*.99,5.5*s+.8*c*.99)))
        self.assertAlmostEqual(made['Spans'].area,8,delta=1e-6)
        self.assertAlmostEqual(made['Road'].area,14,delta=1e-6)
        with self.assertRaises(ValueError):landhits.shapes(spec,scene,survey)
        # A measured base replaces the guard's keep-out size in the wall body.
        (plans/'curtain.json').write_text(json.dumps(dict(wall=dict(piece='Run',face=.8,panel=5.),guards=dict(Post=[3,2]),bases=dict(Post=[2.5,1.5]))))
        self.assertAlmostEqual(landhits.shapes(spec,scene,survey,plans)['Body'].area,2*5.5*1.6+3.75,delta=1e-6)
if __name__=='__main__':unittest.main()
