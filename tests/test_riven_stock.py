"""Closed riven stock, UV charts, and a guarded per-surface normal policy."""
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se'):
    sys.path.insert(0,str(ROOT/path))

from fabric import Fabric
from fracture import head,terminal,drum,sharpen,battered

class FractureStock(unittest.TestCase):
    def packed(self,f):
        return f.pack({'ivory':[2],'freestone':[2],'patina':[2]},detail='assembly')

    def sealed(self,mesh):
        v=np.vstack(list(mesh.values()))
        self.assertTrue(np.isfinite(v).all())
        xyz,idx=np.unique(v[:,:3],axis=0,return_inverse=True)
        idx=idx.reshape(-1,3)
        end=np.roll(idx,-1,axis=1)
        edges=np.stack([idx,end],axis=2).reshape(-1,2)
        self.assertFalse(np.any(edges[:,0]==edges[:,1]))
        _,counts=np.unique(edges,axis=0,return_counts=True)
        self.assertTrue(np.all(counts==1))
        _,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        self.assertTrue(np.all(counts==2))
        self.assertEqual(len(xyz)-len(counts)+len(idx),2)
        return v

    def test_closed(self):
        for game in ('source','game'):
            for lod in (0,1):
                for key,make in [
                    ('fissure',lambda f:drum(f,'ivory','ivory',.698,.41,1.364,.365)),
                    ('wedge',lambda f:terminal(f,'ivory','ivory',-1.55,0,3.58,3.1,.54,.687,.26,.347,side=1,phase=4.516)),
                    ('mirror',lambda f:terminal(f,'patina','patina',1.746,-.388,3.58,3.492,.083,.152,.604,.682,side=-1,phase=2.076)),
                    ('course',lambda f:head(f,'ivory','freestone',.953,.969,.222,phase=1.976)),
                    ('sole',lambda f:battered(f,'ivory',0,0,[(.387,.54),(.495,.54),(.544,.501),(.562,.511),(.622,.403),(.717,.406)],16))]:
                    with self.subTest(key=key,lod=lod,profile=game):
                        f=Fabric(key,lod)
                        f.profile=game
                        make(f)
                        self.sealed(self.packed(f))
                        self.assertFalse(f.hulls or f.sockets)
                        if lod:self.assertFalse(hasattr(f,'shears'))

    def test_sharp_zone(self):
        def make(on):
            f=Fabric('DryCourse')
            head(f,'ivory','ivory',.752,.595,.351,phase=.124)
            f.box('ivory',1.04,0,.241,.312,.219,.27,.051)
            f.box('freestone',0,-1.12,.26,.72,.39,.467,.108)
            if not on:del f.shears
            return self.packed(f)
        hard,base=make(True),make(False)
        np.testing.assert_array_equal(hard['freestone'],base['freestone'])
        x,y=hard['ivory'],base['ivory']
        np.testing.assert_array_equal(x[:,[0,1,2,6,7]],y[:,[0,1,2,6,7]])
        np.testing.assert_array_equal(x[x[:,0]>.728],y[y[:,0]>.728])
        self.assertGreater(np.linalg.norm(x[:,3:6]-y[:,3:6],axis=1).max(),.05)

    def test_fallen_archivolt(self):
        from fracture import archivolt
        from uvpack import pack_uv
        for profile in ('source','game'):
            for free in (-1,0,1):
                for trim,t,d in [(False,.823,.456),(True,.174,.167)]:
                    with self.subTest(profile=profile,free=free,trim=trim):
                        f=Fabric('OldArc4',profile=profile)
                        archivolt(f,'ivory',0,0,0,2.821,t,d,.001,.168,free=free,trim=trim)
                        v=self.sealed(self.packed(f))
                        pack_uv(v[:,6:].copy().reshape(-1,3,2),'arch')
                        a=np.arctan2(v[:,2],v[:,0])
                        # At the free end keep the entire moulding behind
                        # the advance of the wider load-bearing stone.
                        if free:
                            recession=(a.min()-.001 if free<0 else .168-a.max())/.167
                            if trim:self.assertGreater(recession,.37)
                            else:self.assertLess(recession,.365)
                        self.assertFalse(f.hulls or f.sockets)

    def test_fretted_plinth(self):
        from uvpack import pack_uv
        section=[(-.41,.641),(.24,.661),(.31,.653),(.362,.553),(.402,.53)]
        for profile in ('source','game'):
            with self.subTest(profile=profile):
                f=Fabric('SteleFoot',profile=profile)
                battered(f,'patina',0,0,section,14,grade=-.035)
                mesh=f.pack({'patina':[2],'basalt':[2]},detail='assembly')
                fillet=mesh['basalt']
                self.assertLess(fillet[:,2].min(),-.087)
                self.assertGreater(fillet[:,2].max(),0.)
                self.assertLess(np.linalg.norm(fillet[:,:2],axis=1).max(),.665)
                contact=mesh['patina']
                r=np.linalg.norm(contact[abs(contact[:,2]+.035)<.047,:2],axis=1)
                self.assertGreater(np.ptp(r),.02)
                for k,v in mesh.items():pack_uv(v[:,6:].copy().reshape(-1,3,2),k)

    def test_whole_tile_seam(self):
        for profile in ('source','game'):
            f=Fabric('SteleFoot',profile=profile)
            drum(f,'ivory','freestone',.698,.41,1.364,.365,repeat=2.)
            mesh=self.packed(f)
            self.sealed(mesh)
            # Exclude the bearing cap and compare the UVs at both copies
            # of every point on the longitudinal cut modulo tile repeats.
            v=mesh['ivory']
            v=v[v[:,2]>.714]
            _,first,idx=np.unique(v[:,:3],axis=0,return_index=True,return_inverse=True)
            delta=v[:,6:]-v[first[idx.ravel()],6:]
            self.assertGreater(np.abs(delta).max(),.99)
            self.assertLess(np.abs(delta-np.round(delta)).max(),1.e-5)

    def test_seam_and_bed(self):
        for profile in ('source','game'):
            f=Fabric('Back')
            f.profile=profile
            drum(f,'ivory','freestone',.698,.41,1.364,.365)
            v=self.packed(f)['ivory']
            pos,ix,count=np.unique(v[:,:3],axis=0,return_inverse=True,return_counts=True)
            uv=v[ix.ravel().argsort(),6:]
            idx=np.cumsum([0,*count[:-1]])
            splits=(np.maximum.reduceat(uv,idx)-np.minimum.reduceat(uv,idx)).max(1)>1.e-5
            # The sole longitudinal split lies on the back, even where the
            # two fissures run through the forward face. Ignore the foot cap.
            pts=pos[splits & (pos[:,2]>.714)]
            self.assertLessEqual(len(pts),15)
            self.assertTrue((pts[:,:2]<0).all())
            bed=pos[(pos[:,2]<.71)&(np.linalg.norm(pos[:,:2],axis=1)>.4)]
            self.assertGreater(len(bed),20)
            self.assertLess(np.abs(bed[:,2]-.698).max(),.006)

if __name__=='__main__':unittest.main()
