"""Static hulls keep the open well dry above a continuous cell water plane."""
from pathlib import Path
import sys
import json
import unittest
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT = Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','cities/gideon','review'):
    sys.path.insert(0, str(ROOT/path))
from fabric import Fabric
import headroom
import marshboats
import portcraft


def heights(mesh, xy, axis=2, direction=-1):
    start=np.insert(xy,axis,-5*direction,axis=1).astype('f')
    vector=np.zeros_like(start)
    vector[:,axis]=direction
    ray=mesh.run(start,vector,output=1)
    if not (ray['geomID']>=0).all():
        raise AssertionError('Hole in section at '+str(start[ray['geomID']<0][:3]))
    return (ray['tfar']-5.)*direction


class Hull(unittest.TestCase):
    def test_slip_handrail_core(self):
        # The collision core and timber have the same axial end planes.
        # Export only the timber surface in both profiles.
        for lod in (0, 1):
            source, game = [Fabric('Slip', lod, profile=p) for p in ('source', 'game')]
            for f in (source, game):
                marshboats.slip(f)
                self.assertNotIn('iron', set(f.faces))
                self.assertIn('drift', set(f.faces))
            self.assertEqual(game.hulls, source.hulls)
            self.assertEqual(game.sockets, source.sockets)
            bars = [h for h in game.hulls if h[3:5] == [.088, .088]]
            self.assertEqual(len(bars), 2)
            for side, h in zip((-1, 1), bars):
                axis = np.array(h[6:]).reshape(3, 3)[:, 2]
                a, b = np.asarray(h[:3])+np.outer([-.5, .5], axis)*h[5]
                np.testing.assert_allclose(a, [side*1.151, 1.568, .693])
                np.testing.assert_allclose(b, [side*1.151, 5.218, -1.471])

    def test_collision_beam_matches_timber_axes(self):
        for profile in ('source', 'game'):
            for lod in (0, 1):
                cut, core = [Fabric('Trial', lod, profile=profile) for _ in range(2)]
                state = core.r.getstate()
                with cut.at(3, -2, 1, .71), core.at(3, -2, 1, .71):
                    for b in [(1, -3, 2), (0, 0, 1), (0, -2, .01), (0, 0, 0)]:
                        cut.beam('oak', (0, 0, 0), b, .088, .06, hit=True)
                        core.hit_beam((0, 0, 0), b, .088, .06)
                self.assertEqual(len(core.hulls), 3)
                self.assertEqual(cut.hulls, core.hulls)
                self.assertEqual(state, core.r.getstate())
                self.assertFalse(set(core.faces))
                self.assertFalse(core.sockets)

    def test_bound_raft_platform(self):
        path=ROOT/'kits/materials/scales.json'
        meta=json.loads((path if path.exists() else Path('materials/index.json')).read_text())
        # Measure only the wicker platform. Logs cannot conceal a missing seam.
        for profile in ('source','game'):
            for lod in (0,1):
                for n,pitch,width in ((10,.274,1.46),(7,.331,1.23)):
                    with self.subTest(profile=profile,lod=lod,panels=n):
                        f=Fabric('TailRaft',lod,profile=profile)
                        if n==10:
                            marshboats.raft(f)
                            self.assertEqual(len(f.hulls),1)
                            self.assertAlmostEqual(f.hulls[0][2]+f.hulls[0][5]/2,.155)
                        else:
                            marshboats._raft_mat(f,n,pitch,width)
                        stock=f.pack(meta)['wicker']
                        scene=EmbreeScene()
                        geom=TriangleMesh(scene,np.ascontiguousarray(stock[:, :3].reshape(-1,3,3)))
                        seams=pitch*(np.arange(1,n)-n/2)
                        x=np.r_[np.linspace(-n*pitch/2+.01,n*pitch/2-.01,n*40),seams]
                        xx,yy=np.meshgrid(x,np.linspace(-width/2+.003,width/2-.003,267))
                        h=heights(scene,np.column_stack((xx.ravel(),yy.ravel())))
                        self.assertGreaterEqual(h.min(),.100)
                        self.assertAlmostEqual(h.max(),.161,delta=.009)

    def test_dry_well_at_both_levels(self):
        lib={}
        marshboats.register_parts(lib)
        portcraft.register_parts(lib)
        dims={key:portcraft.CRAFT[key][:2] for key in ('Canoe','Wherry','Ferry')}
        dims['Float']=(10.25,1.637)
        path=ROOT/'kits/materials/scales.json'
        meta=json.loads((path if path.exists() else Path('materials/index.json')).read_text())
        for k,(length,width) in dims.items():
            for lod in (0,1):
                with self.subTest(key=k,lod=lod):
                    f=Fabric(k,lod)
                    lib[k](f)
                    m=f.pack(meta,detail='assembly')
                    tri=np.vstack([v[:,:3] for v in m.values()]).reshape(-1,3,3)
                    mesh=EmbreeScene()
                    geometry=TriangleMesh(mesh,tri)
                    # Include the narrowing ends and both inner cheeks. Deck
                    # and cabin are separate pieces, so cannot hide a leak.
                    x,y=np.meshgrid(np.arange(-length/2+.006,length/2,.012),
                                    np.arange(-width*.4,width*.4,.012))
                    select=abs(y)<width*.385*(1-.864*abs(2*x/length)**2.6)-.004
                    h=heights(mesh,np.column_stack((x[select],y[select])))
                    self.assertGreater(h.min(),.100)
                    # The keel and rim retain the original waterline.
                    self.assertAlmostEqual(float(tri[:,:,2].min()),-.337,delta=.006)
                    for sign in (-1,1):
                        side=heights(mesh,np.array([[.018,0.]]),axis=1,direction=-sign)[0]
                        self.assertAlmostEqual(sign*side/width,.425,delta=.012)
                        rim=heights(mesh,np.array([[0.,sign*width*.463]]))[0]
                        self.assertAlmostEqual(float(rim),.361,delta=.009)
                    np.testing.assert_allclose(f.hulls[0][:6],[0,0,-.238,.87*length,width*.688,.161])
                    for s,box in zip((-1,1),f.hulls[1:3]):
                        np.testing.assert_allclose(box[:6],[0,s*width*.407,.064,length*.716,.108,.642])
                    # The rest lie under the sole and the thwarts, for whoever steps aboard (near model only).
                    if lod:self.assertEqual(len(f.hulls),6)
                    for box in f.hulls[6:]:
                        self.assertAlmostEqual(box[5],.4)
                        self.assertLess(box[2]+box[5]/2,.76)
                    floor=f.hulls[3][2]+f.hulls[3][5]/2
                    self.assertAlmostEqual(float(heights(mesh,np.array([[-.1,0.]]))[0]),floor,delta=.013)
                    # Clear the old overhead of the covered ferry by alighting
                    # half a metre forward of centre. Test at the landing
                    # point and through the drop into the well.
                    if k!='Float':
                        u=-.55 if k in ('Ferry','Wherry') else 0.
                        p=np.array([u-.01,0.,floor])
                        q=np.array([u+.01,0.,floor])
                        self.assertIsNone(headroom.test(tri,p,q,bottom=.02))
                        start=np.array([u,-width/2-.83,.468])
                        self.assertIsNone(headroom.test(tri,start,p))
                        self.assertGreater(width*.407-.054,headroom.RADIUS)

if __name__=='__main__':
    unittest.main()
