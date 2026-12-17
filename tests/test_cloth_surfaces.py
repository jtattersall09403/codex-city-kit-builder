"""Keep both sides of the printed cloth joined through relighting and UV export."""
from collections import Counter
from pathlib import Path
import os, random, sys, unittest
from unittest.mock import patch
import numpy as np
from scipy.spatial import cKDTree

for part in ('review','targets/skyrim-se','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
from fabric import Fabric
import carving,fittings,uvpack

META={m:[v] for m,v in dict(brocade=1.,iron=1.,bronze=1.,oak=.91,cedar=.91,
                             endgrain=.368,madder=1.,straw=2.,ivory=2.).items()}

def pairs(v):
    lo=v.min(axis=1);hi=v.max(axis=1)
    cn=(lo+hi)/2;rd=np.linalg.norm(cn-lo,axis=1)
    tree=cKDTree(cn)
    for i,q in enumerate(tree.query_ball_point(cn,rd+max(rd))):
        j=np.array([k for k in q if k>i])
        if len(j):
            j=j[((lo[j]<=hi[i])&(hi[j]>=lo[i])).all(1)]
            if len(j):yield np.stack((np.full(len(j),i),j),axis=1)

def crossing(v,ids=None):
    if ids is None:ids=np.concatenate(list(pairs(v)))
    def test(a,b):
        p,u,w=a[:,0],a[:,1]-a[:,0],a[:,2]-a[:,0]
        n=np.cross(u,w)
        yes=np.zeros(len(a),dtype=bool)
        for k in range(3):
            o,d=b[:,k],b[:,(k+1)%3]-b[:,k]
            det=(d*n).sum(1)
            safe=np.abs(det)>1e-13
            det=np.where(safe,det,1)
            s=((p-o)*n).sum(1)/det
            q=o-p+s[:,None]*d
            i=(d*np.cross(q,w)).sum(1)/det
            j=(d*np.cross(u,q)).sum(1)/det
            yes|=safe&(s>1e-6)&(s<1-1e-6)&(i>1e-6)&(j>1e-6)&(i+j<1-1e-6)
        return yes
    a,b=v[ids[:,0]],v[ids[:,1]]
    return ids[test(a,b)|test(b,a)]


def cloth(key,profile,lod,keep):
    f=Fabric(key,lod,profile=profile)
    if key=='Shade':
        fittings.hood(f)
        mats=['madder','straw']
    else:
        carving.banner(f)
        mats=['brocade']
    with patch.dict(os.environ,{'KEEP_BURIED':str(int(keep))}):
        groups=f.pack(META)
    return np.concatenate([groups[m] for m in mats]).reshape(-1,3,8)


def edges(mesh):
    # Weld at 10 micrometres. Each edge must have one reverse.
    d=Counter()
    for t in np.rint(mesh*1e5).astype(int):
        for i in range(3):
            d[tuple(t[i-1]),tuple(t[i])]+=1
    return d


class Cloth(unittest.TestCase):
    def test_awning_bearing(self):
        # Both transverse rollers seat on the inner cloth. Independent
        # timber relief must never put a piece of the rod through the print.
        for mode in ('game','source'):
            for lod in (0,1):
                with self.subTest(mode=mode,lod=lod):
                    f=Fabric('Shade',lod,profile=mode)
                    fittings.hood(f)
                    with patch.dict(os.environ,{'KEEP_BURIED':'1'}):
                        groups=f.pack(META)
                    v=np.concatenate([groups[m] for m in ('madder','straw')])
                    v=v.reshape(-1,3,8)[:,:,:3].astype(float)
                    lo=v.min(1)
                    hi=v.max(1)
                    for m in ('oak','cedar','iron'):
                        support=groups[m].reshape(-1,3,8)[:,:,:3].astype(float)
                        chunks=[]
                        for first in range(0,len(support),32):
                            w=support[first:first+32]
                            i,j=np.nonzero(((hi[:,None]>=w.min(1))&(lo[:,None]<=w.max(1))).all(2))
                            if len(i):chunks.append(np.stack([i,j+first+len(v)],axis=1))
                        hit=crossing(np.concatenate([v,support]),np.concatenate(chunks)) if chunks else []
                        if m=='iron':
                            self.assertEqual(len(hit),0)
                            continue
                        self.assertGreater(len(hit),0,m)
                        skin=v[hit[:,0]]
                        normal=np.cross(skin[:,1]-skin[:,0],skin[:,2]-skin[:,0])
                        centre=.5*(support.min(axis=(0,1))+support.max(axis=(0,1)))
                        radial=skin.mean(1)-centre
                        self.assertTrue(((radial[:,1:]*normal[:,1:]).sum(1)<0).all(),m)

    def test_complete_skin(self):
        for key in ('Standard','Shade'):
            for profile in ('game','source'):
                for lod in (0,1):
                    with self.subTest(key=key,profile=profile,lod=lod):
                        allv=cloth(key,profile,lod,True)
                        mesh=allv[:,:,:3].astype(float)
                        d=edges(mesh)
                        self.assertTrue(all(n==1 and a!=b and d[b,a]==1
                                            for (a,b),n in d.items()))
                        self.assertFalse(len(crossing(mesh)))
                        uv=allv[:,:,6:].copy()
                        uv[:,:,1]=1-uv[:,:,1]
                        self.assertGreater(uvpack.pack_uv(uv,key),0.)
                        # Burial is allowed to remove only existing triangle edges.
                        if not lod:
                            packed=cloth(key,profile,lod,False)[:,:,:3].astype(float)
                            self.assertFalse(edges(packed)-d)

    def test_original_print_grid_cut_and_header(self):
        for lod,nx,ny in [(0,40,27),(1,12,6)]:
            f=Fabric('Standard',lod,profile='game')
            carving.banner(f)
            grid=f.faces['brocade'][:2*nx*ny:2]
            rng=random.Random('Standard')
            rag=[rng.uniform(0,.24) for i in range(nx+1)]
            self.assertEqual(len(grid),nx*ny)
            for idx,(p,uv,_) in enumerate(grid):
                i,j=divmod(idx,ny)
                corners=[(i,j+1),(i+1,j+1),(i+1,j),(i,j)]
                np.testing.assert_allclose(uv[:,:2],[(r/nx,1-s/ny) for r,s in corners])
                np.testing.assert_array_less(p[:2,2],p[[3,2],2])
                for q,(r,s) in zip(p,corners):
                    if s not in (0,ny):continue
                    u,v=r/nx,s/ny
                    ext=(.42-abs(u-.5))*3.68+rag[r]+.08*np.sin(u*21.8)
                    x=(u-.5)*1.77+.066*np.sin(v*6)*v
                    y=-.036+.037*np.cos(u*29+v*.82)+.022*np.sin(u*49+2*v)+.033*np.cos(u*7-v*3)-.059*v
                    np.testing.assert_allclose(q,(x,y,.12-6.49*v+ext*v**6),atol=1e-12)

    def test_both_levels_keep_woven_stripes(self):
        for mode in ('game','source'):
            f=Fabric('Shade',1,profile=mode)
            fittings.hood(f)
            groups=f.pack(META)
            self.assertEqual(set(groups),{'madder','straw','iron','oak','cedar'})
            self.assertEqual(sum(len(v)//3 for v in groups.values()),1488)
            # Each exterior and lining panel must carry warp coordinates
            # over all five folds and the turned edge to the next panel.
            for m in ('madder','straw'):
                corners={}
                for points,uv,_ in f.faces[m]:
                    # Omit the narrow selvage connecting the two skins.
                    if np.linalg.norm(np.roll(points,1,axis=0)-points,axis=1).min()<.01:
                        continue
                    for p,q in zip(points,uv):
                        self.assertAlmostEqual(q[0],p[0],delta=.002801)
                        stored=corners.setdefault(tuple(p),tuple(q))
                        self.assertAlmostEqual(stored[1],q[1])
                self.assertGreater(len(corners),100)

    def test_scallop_header_and_closed_colour_seams(self):
        f=Fabric('Shade',1,profile='game')
        fittings.hood(f)
        self.assertEqual(f.sockets,[['wall',0,0,0,0]])
        groups=f.pack(META)
        a,b=[cKDTree(groups[m][:,:3]) for m in ('madder','straw')]
        for j in range(1,11):
            x=(j-5.5)*.218
            points=[(x,-.07-v*1.14,-.583*v-.149*np.sin(np.pi*v)+.015)
                    for v in np.linspace(0.,1.,6)]+[(x,-1.222,-.704)]
            self.assertLess(max(a.query(points)[0]),.015)
            np.testing.assert_array_equal(a.data[a.query(points)[1]],b.data[b.query(points)[1]])


if __name__=='__main__':
    unittest.main()
