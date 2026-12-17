"""Run on a kit with grain.cpp and the physical constructors available."""
from pathlib import Path
import sys
import tempfile
from contextlib import chdir,redirect_stdout
from io import StringIO
from argparse import Namespace
import unittest
import json
from unittest.mock import patch

import numpy as np

for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
import stock_pack as sp
import stock_pack_report
import ground_fittings,roofing,pavers
from stock_trace import Fabric

META={m:[1.] for m in ('iron','bronze','fired','smoked','basalt','patina','freestone',
                        'ivory','drift','oak','endgrain','clay','umber','shadow')}


def check(test,key,fn,profile='game',lod=0,zone='exterior'):
    f,digest,total=sp.replay(fn,zone,key,lod,profile,META,{})
    # Compare directly against the production tracer and packer.
    plain=sp.inv.emit(fn,zone,key,lod,profile,META,{},True)
    test.assertEqual((digest,total),plain[1:])
    for scale in ((1.,1.,1.),(.8,1.7,.53)):
        groups,h=sp.scale_mesh(f.packed,scale)
        split=sp.metrics(groups,len(f.parts))
        full=sp.metrics(groups,1,False)
        np.testing.assert_array_equal(split[0].sum(axis=0),full[0][0])
        np.testing.assert_array_equal(split[1].max(axis=0),full[1][0])
        test.assertEqual(split[3],full[3])
        test.assertEqual(sum(split[0][:,0]),total)
    return f


class PackedFamilies(unittest.TestCase):
    def test_shared_edge_first_owner_and_collapse(self):
        face=np.array([[0,0,0,0,0,1,0,0],[.5,0,0,0,0,1,1,0],
                       [0,.5,0,0,0,1,0,1]],dtype='<f4')
        v=np.concatenate([face,face[[2,1,0]],face[[0,0,0]]])
        groups={'iron':(v,np.array([0,1,2],dtype='i4'))}
        a,b,touches,shapes=sp.metrics(groups,3)
        full=sp.metrics(groups,1,False)
        np.testing.assert_array_equal(a.sum(axis=0),full[0][0])
        self.assertEqual(a[:,2].tolist(),[3,0,0])
        self.assertEqual(a[:,5].tolist(),[0,0,1])
        self.assertEqual(sum(touches.values()),3)
        self.assertEqual(shapes,1)
        with patch.object(sp,'CHUNK',2):self.assertEqual(sp.metrics(groups,3)[3],2)

    def test_folding_rivets_and_postburial_recut(self):
        sheet=lambda f:roofing.flashing(f,(0,0,0),(1.2,0,0),(0,-.25,-.1))
        lib={}
        ground_fittings.register(lib)
        for mode in ('source','game'):
            f=check(self,'Fold',sheet,mode)
            self.assertEqual(sum(s['occurrences'] for s in f.parts if s['operator']=='flashing sheet'),3)
            for key in ('RubPost','RubStone'):
                f=check(self,key,lib[key],mode)
                self.assertTrue(f.losses)
                self.assertTrue(all(r['kind']!='facet' for r in f.parts))

    def test_nested_burial_is_never_credited(self):
        def fixture(f):
            f.box('iron',0,0,0,1.,1.,1.)
            f.box('iron',0,0,0,.23,.23,.23)
        f=check(self,'Box',fixture)
        self.assertEqual(sorted(f.active.tolist()),[0,1])
        self.assertEqual(sum(f.buried.values()),f.reduction['buried'])
        self.assertGreaterEqual(sum(f.buried.values()),12)

    def test_paver_order_room_alias_and_scale(self):
        def fixture(f):
            f.box('clay',1,0,.1,.2,.25,.28)
            f.box('fired',2,0,.1,.3,.36,.22)
            pavers.paver(f,'fired',-1.,0,.07,.36,.36,.14)
        for mode in ('source','game'):
            f=check(self,'Floor',fixture,mode,zone='room')
            self.assertEqual(set(f.packed),{'fired'})
            v,ids=f.packed['fired']
            for i,row in enumerate(f.parts):
                centres=v[:,0].reshape(-1,3)[ids==i].mean(1)
                if row['operator']=='box':
                    self.assertTrue(np.all(centres>.5))
                else:self.assertTrue(np.all(centres<-.5))

    def test_weighted_summary_resume_and_invalidation(self):
        with tempfile.TemporaryDirectory() as root,chdir(root),redirect_stdout(StringIO()):
            root=Path(root)
            (root/'materials').mkdir()
            (root/'materials/index.json').write_text(json.dumps(META))
            atlas=root/'atlas'
            atlas.mkdir()
            def build(f):
                if not f.lod:f.box('iron',0.,0.,0.,1.,.4,.25)
            f,digest,total=sp.replay(build,'exterior','Stud',0,'game',META,{})
            packed=f.packed['iron'][0].tobytes()
            (atlas/'city0.bin').write_bytes(packed)
            (atlas/'city1.bin').write_bytes(b'')
            layout=[['Stud',0,0,0,0,'test',sx,1.,1.] for sx in (1.,1.,2.)]
            (atlas/'city.json').write_text(json.dumps(dict(layout=layout,
              pieces={'Stud':{'0':[['iron',0,total*3]],'1':[]}})))
            args=Namespace(db=root/'test.db',atlas=atlas,profile='game',leafcards=False,
                           limit=1,piece=None,lod=None)
            with patch.object(sp.inv,'registry',return_value={'Stud':build}) as generate:
                self.assertEqual(sp.sweep(args),0)
                partial,_=stock_pack_report.build(args.db)
                self.assertEqual(partial['work']['pending'],1)
                self.assertEqual(sp.sweep(args),0)
                self.assertEqual(sp.sweep(args),0)
                self.assertEqual(generate.call_count,2)
            report,families=stock_pack_report.build(args.db)
            self.assertEqual(len(families),1)
            row=families[0]
            self.assertTrue(row['shared'])
            self.assertEqual(row['variants'],2)
            self.assertEqual(row['counts']['faces'],total*3)
            self.assertEqual(row['counts']['boundOperations'],3)
            self.assertEqual(report['placementTotals'][0]['shapeChunks'],3)
            self.assertEqual(report['placementTotals'][1]['empty'],3)
            q,_=stock_pack_report.build(args.db,row['id'])
            self.assertEqual({v['matchedCopies'] for v in q['variants']},{1,2})
            # Recompute placement bindings even when the generator revision changes
            # but raw triangles, scale, kernel and family ownership stay identical.
            prior=args.db
            args.limit=None
            args.reuse=prior
            args.db=root/'new.db'
            with patch.object(sp.inv,'recipe',return_value='next'), \
                 patch.object(sp.inv,'registry',return_value={'Stud':build}), \
                 patch.object(sp,'metrics',side_effect=AssertionError('no new kernel call expected')):
                self.assertEqual(sp.sweep(args),0)
            again,_=stock_pack_report.build(args.db)
            self.assertEqual(sum(r['reusedMeasurements'] for r in again['placementTotals']),4)
            self.assertEqual(again['placementTotals'][0]['matched'],3)

            def changed(f):
                if not f.lod:f.box('iron',0.,0.,0.,1.,.4,.3)
            args.db=root/'altered.db'
            with patch.object(sp.inv,'registry',return_value={'Stud':changed}):
                self.assertEqual(sp.sweep(args),0)
            changed_report,_=stock_pack_report.build(args.db)
            near,far=changed_report['placementTotals']
            self.assertEqual(near['reusedMeasurements'],0)
            self.assertEqual(near['different'],3)
            self.assertEqual(far['reusedMeasurements'],2)

            args.db=prior
            args.reuse=None
            (atlas/'city0.bin').write_bytes(bytes(len(packed)))
            with self.assertRaises(ValueError):sp.sweep(args)

    def test_donor_requires_ordered_ownership_and_scale(self):
        def build(f):
            f.box('iron',0.,0.,0.,1.,.4,.25)
            f.box('iron',2.,0.,0.,1.,.3,.15)
        job=('exterior','Stud',0)
        uses={(1.,1.,1.):{'city':1}}
        inputs=(build,job,'game',META,{},[])
        prior=sp.check_one(*inputs,uses)
        self.assertTrue(sp.check_one(*inputs,uses,prior)['variants'][0]['reused'])
        self.assertFalse(sp.check_one(*inputs,{(1.,2.,1.):{'city':1}},prior)['variants'][0]['reused'])
        f,_,_=sp.replay(build,'exterior','Stud',0,'game',META,{})
        _,ids=f.packed['iron']
        self.assertGreater(len(np.unique(ids)),1)
        ids[0],ids[-1]=ids[-1],ids[0]
        prior['owners']=sp.owner_digest(f)
        fresh=sp.check_one(*inputs,uses,prior)
        self.assertNotEqual(prior['owners'],fresh['owners'])
        self.assertFalse(fresh['variants'][0]['reused'])

    def test_unknown_faces_survive(self):
        def direct(f):
            f.face('iron',[(0,0,0),(1,0,0),(0,1,0)])
        f=check(self,'Unclassified',direct)
        self.assertEqual(f.parts[0]['kind'],'facet')
        with self.assertRaises(ValueError):sp.scale_mesh(f.packed,(1,-1,1))


if __name__=='__main__':
    unittest.main()
