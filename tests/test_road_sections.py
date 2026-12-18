"""Direct sweeps on actual game solids, compact collision and both visual LODs."""
import itertools, json, math, sys, unittest
from pathlib import Path
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','cities/gideon','review'):
    sys.path.append(str(ROOT/path))
import blocks, compose, lanes, paving, roomcheck, terrace_parts
from fabric import Fabric, frame
scale=ROOT/'kits/materials/scales.json'
meta=json.loads((scale if scale.exists() else Path('materials/index.json')).read_text())
cube=np.array(list(itertools.product([-.5,.5],repeat=3)))
sides=[(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1),(0,1,3,2),(4,6,7,5)]
faces=np.array([v for a,b,c,d in sides for v in [(a,b,c),(c,d,a)]])

def geometry(lib,rows):
    streams=[[],[],[]]
    for k in dict.fromkeys(row[0] for row in rows):
        for lod in (0,1):
            f=Fabric(k,lod,profile='game')
            lib[k](f)
            packed=f.pack(meta)
            tri=np.vstack([a[:,:3] for a in packed.values()]).reshape(-1,3,3)
            for key,x,y,z,yaw,_,*scale in rows:
                if k!=key:continue
                def apply(v):return (v*scale)@frame(yaw).T+[x,y,z]
                streams[lod].append(apply(tri))
                if lod==0:
                    for h in f.hulls:
                        box=cube*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3]
                        streams[2].append(apply(box[faces]))
    return [np.concatenate(s).astype('f') for s in streams]

def rays(t,p,d):
    scene=roomcheck.EmbreeScene()
    mesh=roomcheck.TriangleMesh(scene,t)
    hit=scene.run(np.asarray(p,'f'),np.tile(d,(len(p),1)).astype('f'),output=1)
    return np.where(hit['geomID']>=0,hit['tfar'],np.inf)

class Roads(unittest.TestCase):
    def check_paths(self,streams,lines):
        R=frame(math.radians(34));origin=[0,0,1.45]
        routes={f'{i}/{j}':(np.asarray(line)[::j]@R.T+origin).tolist()
                for i,line in enumerate(lines) for j in (1,-1)}
        for lod,t in enumerate(streams):
            info=roomcheck.direct((t@R.T+origin).astype('f'),routes)
            for key,q in info.items():
                self.assertTrue(q['clear'] and q['supported'],(lod,key,q))

    def test_horizontal_landings(self):
        lib={};terrace_parts.register(lib)
        up=[];down=[]
        terrace_parts.flight(compose.Group(up),[0,0,0],[0,12,2.4])
        terrace_parts.flight(compose.Group(down),[0,12,2.4],[0,0,0])
        self.assertEqual(up,down)
        self.check_paths(geometry(lib,up),[[[x,0,0],[x,2.5,0],[x,9.5,2.4],[x,12,2.4]]
                                           for x in (0.,1.25)])
        for end in ([0,0,1],[0,4,1],[0,10,0],[0,12,9]):
            with self.assertRaises(ValueError):
                terrace_parts.flight(compose.Group([]),[0,0,0],end)

    def test_clipped_gradient(self):
        lib={};rows=[]
        roads={'A':[[0.,-8.,-.96],[0.,0.,0.],[0.,8.,0.]]}
        def grade(x,y):return abs(x)-2.3,.12*np.minimum(y,0)
        lanes.install(lib,lambda *a:rows.append([*a,1,1,1]),roads,lambda k:4.6,
                      grade,sh.box(-6.,1.23,6.,5.77),flat=('A',),chunk=5.8,
                      breaks=[[(-5,0),(5,0)]])
        for t in geometry(lib,rows):
            probe=[[0,y,.5] for y in (-.1,0,.1,1.2,1.3,5.7,5.8)]
            z=.5-rays(t,probe,[0,0,-1])
            np.testing.assert_allclose(z[[0,1,2,3,6]],[-.012,0,0,0,0],atol=.004)
            self.assertTrue(np.isinf(z[4:6]).all())

    def test_piers_and_drainage(self):
        lib={'Causeway':paving.causeway};blocks.register(lib)
        for arch,r in ((True,3.2),(False,2.)):
            rows=[];compose.bridge(compose.Group(rows),1,arch)
            t=geometry(lib,rows)
            self.check_paths(t,[[[x,-r-1.42,0],[x,r+1.42,0]] for x in (0.,1.7,-1.7)])
            for level in t[:2]:
                for side in (-1,1):
                    if arch:
                        impost=[[x,side*y,-3.41] for x in (-3.215,3.215) for y in (2.55,2.9)]
                        self.assertLess(rays(level,impost,[0,0,1]).max(),.375)
                        probes=[[2.56*side,y+.05,-.001] for y in (-1.6,1.6)]
                        z=.1-rays(level,[[side*j*.486,.41,.1] for j in range(6)],[0,0,-1])
                        self.assertTrue((np.diff(z)<0).all(),z)
                    else:
                        probes=[[2.606*side,y,-.12] for y in (-.98,-.77,-.62)]
                    self.assertTrue(np.isinf(rays(level,probes,[side,0,0])).all())
            if arch:
                probes=[[1.,a,-3.41] for a in np.linspace(-2.40,2.40,100)]
                near,far,collision=[rays(level,probes,[0,0,1]) for level in t]
                self.assertLess(near.max(),2.18)
                np.testing.assert_allclose(far,near,atol=.03)
                np.testing.assert_allclose(collision,near,atol=.025)
if __name__=='__main__':unittest.main()
