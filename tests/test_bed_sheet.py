"""A through-opening closure must keep both wall charts and the same fan."""
import sys
from pathlib import Path
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se','cities/gideon','review'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric
from stock_trace import TracedFabric


def paired(p):
    # Sort the exact positions within each triangle to group both sides.
    unique,index=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
    ids=index.reshape(-1,3)
    keys,owner,counts=np.unique(np.sort(ids,axis=1),axis=0,return_inverse=True,return_counts=True)
    if not (counts==2).all():
        raise AssertionError(f'{sum(counts!=2)} cuts do not have exactly two faces')
    return np.argsort(owner.ravel()).reshape(-1,2)


class BeddingSheet(unittest.TestCase):
    def test_identical_coverage_and_opposed_normals(self):
        for profile,lod in (('game',0),('game',1),('source',0)):
            for m in ('plaster','ochre','brick','ashlar'):
                for door,flush in ((False,False),(False,True),(True,True)):
                    with self.subTest(profile=profile,lod=lod,m=m,door=door,flush=flush):
                        f=TracedFabric(m+('entry' if door else 'light'),lod)
                        f.profile=profile
                        f.bedding(m,.174,1.5 if door else 1.16,
                                  2.29 if door else 2.45,0 if door else 1.01,flush_ends=flush)
                        rows=f.finish()['rows']
                        self.assertEqual([row['operator'] for row in rows],['bedding'])
                        q=f.pack({m:[3.6]})[m].reshape(-1,3,8)
                        ids=paired(q[:,:,:3])
                        p=q[:,:,:3].astype(float)
                        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
                        self.assertTrue((n[ids[:,0],1]*n[ids[:,1],1]<0).all())
                        self.assertTrue((np.sum(n*q[:,:,3:6].mean(1),axis=1)>0).all())
                        if profile=='game':
                            self.assertEqual(len(q),4 if door else 8)

    def test_plaster_chart_retains_phase_and_both_wall_directions(self):
        for lod in (0,1):
            for key,shift in [('plasterlight',(0,0)),('plasterlightB',(.395,.501))]:
                with self.subTest(lod=lod,key=key):
                    f=Fabric(key,lod,profile='game')
                    f.bedding('plaster',.174,1.16,2.45,1.01,flush_ends=True)
                    # joinery.alternate rephases the whole wall at once.
                    f.faces['plaster']=[(p,q,shift) for p,q,_ in f.faces['plaster']]
                    packed=f.pack({'plaster':[3.6]})['plaster'].reshape(-1,3,8)
                    ids=paired(packed[:,:,:3])
                    self.assertEqual(len(ids),4)
                    for a,b in ids:
                        front,back=sorted((packed[a],packed[b]),key=lambda tri:tri[0,4])
                        flat=front[:,[0,2]]
                        order=np.argmin(np.linalg.norm(front[:,None,:3]-back[None,:,:3],axis=2),axis=1)
                        u,v=(front[:,6:]-shift).T
                        x,z=(back[order,6:]-shift).T
                        np.testing.assert_allclose(u,-x,atol=1.e-7)
                        np.testing.assert_allclose(v,z,atol=1.e-7)
                        np.testing.assert_allclose(abs(u),(.58+.092)/3.6,atol=1.e-7)
                        self.assertGreater(np.corrcoef(u,flat[:,0])[0,1],.999)


if __name__=='__main__':
    unittest.main()
