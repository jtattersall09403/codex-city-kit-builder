"""Independent rice atlas; optional real native sheets and compiled SSE NIF writer."""
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import hashlib
import os
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','targets/skyrim-se','review','kits/blackwood'):
    sys.path.append(str(ROOT/folder))
import finish, leaf_transfer, relief, soiling

class RiceMaterial(unittest.TestCase):
    def test_default_and_independent_atlas_selection(self):
        tables=finish.profiles,relief.lookup,soiling.MATERIALS
        initial=[dict(t) for t in tables]
        for leaf,rice in (('0','0'),('1','0'),('0','1'),('1','1')):
            wanted={k for k,on in [('leafcards',leaf),('ricecards',rice)] if on=='1'}
            with patch.dict(os.environ,KIT_PROFILE='game',KIT_LEAFCARDS=leaf,KIT_RICECARDS=rice):
                with leaf_transfer.construction({'leaf':[1.]}) as meta:
                    self.assertEqual(set(meta)&set(leaf_transfer.KEYS),wanted)
                    self.assertEqual(leaf_transfer.requested_keys(),wanted)
                    self.assertEqual(leaf_transfer.active(dict(surfaces=meta,pieces={})),wanted)
                    for table in tables:self.assertEqual(set(table)&set(leaf_transfer.KEYS),wanted)
                    with leaf_transfer.bindings(False):
                        self.assertTrue(all(not set(t)&set(leaf_transfer.KEYS) for t in tables))
                    self.assertTrue(all(set(t)&set(leaf_transfer.KEYS)==wanted for t in tables))
            self.assertEqual(initial,list(tables))
        with patch.dict(os.environ,KIT_PROFILE='source',KIT_LEAFCARDS='0',KIT_RICECARDS='1'):
            with self.assertRaises(ValueError):leaf_transfer.requested_keys()
        self.assertRaises(ValueError,leaf_transfer.active,
            dict(surfaces={'leafcards':[1.]},pieces={'A':{'0':[['ricecards',0,3]]}}))
        self.assertRaises(ValueError,leaf_transfer.active,dict(surfaces={'ricecards':[2.]},pieces={}))

    def test_raw_uv_and_no_collapse(self):
        from fabric import Fabric
        from leafcards import sprig
        meta={'leaf':[1.]}
        with leaf_transfer.bindings(True):
            f=Fabric('LegacyLeaf',0);sprig(f,(0,0,0),(0,.02,1),.36,tile=2)
            old=f.pack({**meta,'leafcards':[1.]})
        with leaf_transfer.bindings(leaf_transfer.KEYS):
            for lod in (0,1):
                f=Fabric('LegacyLeaf',lod)
                sprig(f,(0,0,0),(0,.02,1),.36,tile=2)
                sprig(f,(1,0,0),(1,.02,1),.36,tile=3,material='ricecards')
                packed=f.pack({**meta,'leafcards':[1.],'ricecards':[1.]})
                self.assertEqual(set(packed),set(leaf_transfer.KEYS))
                if not lod:np.testing.assert_array_equal(old['leafcards'],packed['leafcards'])
                self.assertTrue((packed['ricecards'][:,6:8]>=0).all())
                self.assertTrue((packed['ricecards'][:,6:8]<=1).all())
                self.assertTrue((packed['ricecards'][:,6]>=.5).all())
                self.assertTrue((packed['ricecards'][:,7]<=.5).all())
                self.assertEqual(f.hulls,[])

    def test_ray_uses_card_specific_alpha(self):
        import stock_lens as lens
        def plane(y):
            return np.float32([[-1,y,-1,0,-1,0,.25,.5],[1,y,-1,0,-1,0,.25,.5],[0,y,1,0,-1,0,.25,.5]])
        data=np.array([plane(0),plane(.01),plane(.02)])
        scene=lens.EmbreeScene()
        mesh=lens.TriangleMesh(scene,np.ascontiguousarray(data[:,:,:3]))
        marked=np.array([True,True,False]);groups=np.array([0,1,2])
        for a,b,want in [(0,255,1),(255,0,0),(0,0,2)]:
            masks={0:np.full((2,2,1),a,dtype='u1'),1:np.full((2,2,1),b,dtype='u1')}
            stats={}
            hit=lens._through(scene,np.float32([[0,-.1,0]]),np.float32([[0,1,0]]),data,
                              data[:,1:]-data[:,:1],marked,masks,stats,groups)
            self.assertEqual(hit['primID'][0],want)

    @unittest.skipUnless(os.getenv('RICE_NIF_WRITER'),'requires compiled SSE writer')
    def test_mixed_actual_nif_near_mid_and_legacy(self):
        import export,packcheck
        from fabric import Fabric
        from leafcards import sprig
        writer=Path(os.environ['RICE_NIF_WRITER']).resolve()
        with TemporaryDirectory() as td,chdir(td),leaf_transfer.bindings(leaf_transfer.KEYS):
            local=Path(td)
            meta={'leaf':[1.],'leafcards':[1.],'ricecards':[1.]}
            model=dict(pieces={},surfaces=meta)
            data=[]
            for lod in (0,1):
                buffers=[]
                for key in ('OldLeaf','MixedCrop'):
                    f=Fabric(key,lod);sprig(f,(0,0,0),(0,.03,.7),.24,tile=1)
                    if key=='MixedCrop':
                        sprig(f,(1,0,0),(1,.03,.7),.24,tile=3,material='ricecards')
                        f.face('leaf',[(0,0,0),(.05,0,0),(.05,0,.1)])
                    packed=f.pack(meta)
                    info=model['pieces'].setdefault(key,dict(hulls=f.hulls,sockets=f.sockets))
                    groups=info[str(lod)]=[]
                    for m,values in packed.items():
                        groups.append([m,sum(v.nbytes for v in buffers),len(values)])
                        buffers.append(values)
                data.append(np.concatenate(buffers))
            for lod in (0,1):
                for key in model['pieces']:
                    a=export.bake(key,np.ones(3),lod,bundle=(model,data.__getitem__,local,writer))
                    path=local/(a[0]+'.nif');actual,coll,_=packcheck.decode(path)
                    expected={m:n for m,_,n in model['pieces'][key][str(lod)]}
                    self.assertEqual({m:len(v) for m,v in actual.items()},expected)
                    self.assertEqual(len(coll),0)
                    for m in set(actual)&set(leaf_transfer.KEYS):
                        self.assertTrue(((actual[m]['uv']>=0)&(actual[m]['uv']<=1)).all())
                    if key=='OldLeaf' and os.getenv('OLD_NIF_WRITER'):
                        old=local/'old';old.mkdir(exist_ok=True)
                        row=export.bake(key,np.ones(3),lod,bundle=(model,data.__getitem__,old,Path(os.environ['OLD_NIF_WRITER'])))
                        self.assertEqual(path.read_bytes(),(old/(row[0]+'.nif')).read_bytes())

    @unittest.skipUnless(os.getenv('RICE_NATIVE_ROOT'),'requires actual paired sheets')
    def test_real_native_coverage_and_distinct_keys(self):
        import surface_bake
        root=Path(os.environ['RICE_NATIVE_ROOT']).resolve()
        with chdir(root):
            with leaf_transfer.mask('leafcards') as a,leaf_transfer.mask('ricecards') as b:
                self.assertNotEqual(hashlib.sha256(a.tobytes()).hexdigest(),hashlib.sha256(b.tobytes()).hexdigest())
            self.assertEqual(surface_bake.verify(['ricecards'])['dds'],2)
            r=leaf_transfer.validate_dds(root/'Data/textures/Argonia/Gideon','ricecards')
            self.assertEqual(r['changedAlphaTestTexels'],0)
            self.assertTrue(all(r['coveredTexels'][:-2]))

if __name__=='__main__':unittest.main()
