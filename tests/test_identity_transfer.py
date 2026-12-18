"""Historical choices, independently mounted cloth and gameplay slot ownership."""
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
import json, sqlite3, sys, unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for name in ('kits/core','kits/materials','kits/blackwood','cities/gideon',
             'targets/skyrim-argonia','targets/skyrim-se','review'):
    sys.path.append(str(ROOT/name))

import banner_register as cloth
import compose, consolidate, keep_parts, motifs, reservations
from fabric import Fabric


class IdentityTransfer(unittest.TestCase):
    def test_removing_arms_keeps_the_same_gate(self):
        def gate(state):
            return compose.compile_plan(dict(site=[dict(id='West',recipe='ruin-gate',
                       pose=[6.2,8,1.62,29],parameters=dict(armorial=state))]))
        x,y=gate('defaced'),gate('plain')
        self.assertEqual(x[0][1:],y[0][1:])
        self.assertEqual(x[1:],y[1:])
        lib=compose.variants([x[0],y[0]],{})
        self.assertEqual(set(lib),{'DucalGate','DucalPlain'})
        original={}
        keep_parts.register_parts(original,alternate=False)
        self.assertNotIn('DucalPlain',original)
        for lod in (0,1):
            def shape(k):
                f=Fabric(k,lod,profile='game')
                lib[k](f)
                return f
            a,b=(shape(k) for k in ('DucalGate','DucalPlain'))
            self.assertEqual(a.hulls,b.hulls)
            self.assertEqual(a.sockets[1:],b.sockets)
            self.assertEqual(a.sockets[0][0],'hacked-arms')
            self.assertEqual([s[0]for s in b.sockets],['passage'])
            self.assertGreater(len(a.faces['wet']),len(b.faces['wet']))
            # The plain fabric is the identical set of pre-escutcheon cuts.
            for m,faces in b.faces.items():
                self.assertTrue(all(np.array_equal(p,q) for (p,*_),(q,*_)
                                   in zip(faces,a.faces[m][:len(faces)],strict=True)))

    def test_keep_declared_carriers_and_rails(self):
        def exercise(k,role=None,**options):
            piece={'0':[['straw',0,3]],'1':[['straw',0,3]],'hulls':[],
                   'sockets':[[role,0,0,1,0]] if role else []}
            rows=[[k,x,1,0,0,'March',1,1,1]for x in (1,2)]
            lib={k:piece}
            self.assertEqual(consolidate.assemble(rows,lib,[0,0],800,10,**options),[[0],[1]])
            with self.assertRaises(ValueError):
                consolidate.repeated_stock(rows,lib,[0,0],k,[1,0,0],**options)
        for k in ('RimBanner','RimValance','Lily','Shade','MarkDrop'):exercise(k)
        exercise('Independent',separate=['Independent'])
        exercise('Spar','banner')
        exercise('Writ','through-bolt')
        data=dict(records=[dict(exterior={'Sail*':{'March':2}},attachment={'piece':'Eave'})])
        for k in ('SailRed','Eave'):exercise(k,motifs=data)
        with self.assertRaises(ValueError):consolidate.protected({},separate=['Typo'])

    def test_panel_must_match_attribution_if_indexed(self):
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE placement(id TEXT PRIMARY KEY)')
        db.execute("INSERT INTO placement VALUES('bay')")
        city=dict(layout=[['Flag',1,2,3,0,'March',1,1,1]],
                  pieces={'Flag':{'0':[['madder',0,3]],'1':[['madder',0,3]]}})
        history=dict(schema=1,revision='a'*40,repository='fixture',records=[
            dict(id='correct',patron='Custom',period='Present',condition='Full',
                 record='Trial',interpretation='Replacement',sources=[
                    dict(path='ledger',anchor='flag',lines=[1,1])],
                 interiors=[],exterior={'Flag':{'March':1}})])
        motifs.index(db,city,['bay'],data=history)
        with self.assertRaisesRegex(ValueError,'Unattributed'):
            cloth.index(db,city,['bay'],exterior=dict(
                Flag=('test',(0,0,0,0),1,2,'fixture','wrong','madder')))

    def test_proxy_site_ids(self):
        with TemporaryDirectory() as tmp,chdir(tmp):
            Path('atlas').mkdir();Path('survey').mkdir()
            v=np.zeros((3,8),'<f4');v[1,:3]=[1,1,1];v.tofile('atlas/city0.bin')
            city=dict(layout=[['StoneSeat',0,0,0,0,'Way',1,1,1]],
                      pieces={'StoneSeat':{'sockets':[],'0':[['wet',0,3]]}})
            a=reservations.write(city)
            self.assertEqual(a,reservations.generate(city))
            b=reservations.write(city,namespace='south')
            self.assertEqual(b,json.loads(Path('survey/reservations.json').read_text()))
            self.assertEqual(b[0]['id'],reservations.identity('Way/seat.1','south'))
            self.assertNotEqual(a[0]['id'],b[0]['id'])
            self.assertIsNone(b[0]['project_ref_id'])

if __name__=='__main__':unittest.main()
