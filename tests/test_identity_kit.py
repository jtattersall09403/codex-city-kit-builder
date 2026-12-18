"""A local mark, historic attribution and gameplay slot have separate owners."""
import json, sqlite3, tempfile, unittest, sys
from math import pi, sqrt
from pathlib import Path

import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','cities/gideon',
             'targets/skyrim-se','targets/skyrim-argonia','review'):
    sys.path.append(str(ROOT/path))
import banner_register as cloth
import compose, services, heraldry, reservations, stage, motifs, signfit, tribunal
from fabric import Fabric

class Identity(unittest.TestCase):
    def test_service_owner(self):
        def street(marks):
            return compose.compile_plan(dict(site=[
                dict(id='Market',recipe='row',pose=[4,5,1,25],parameters=dict(depth=2,plots=[
                    dict(name='Salt',width=3,levels=2,shop=dict(service='salt',marks=marks,board='round')),
                    dict(name='Tea',width=3,levels=2,shop=dict(service='tavern',board='bound'))]))]))
        local={'salt':'MarkScales','private':None}
        original=street(local)
        changed=street(dict(local,salt='MarkDrop'))
        self.assertEqual([(p[0],q[0])for p,q in zip(original,changed) if p!=q],[('MarkScales','MarkDrop')])
        self.assertEqual([p[1:]for p in original],[p[1:]for p in changed])
        self.assertEqual([p for p in original if p[5]=='Market/Tea'],[p for p in changed if p[5]=='Market/Tea'])
        offers=[dict(seq=i,give_kind_id=k)for i,k in enumerate(['salt','salt','private','fence'])]
        sites,choices=services.survey(original,offers,{1:'Market/Salt'},marks=local)
        self.assertEqual(len(sites),2)
        self.assertEqual([p['policy']for p in choices],['no separate advertisement','placed','hidden','hidden'])
        for hosts in ({1:'Market/Tea'},{2:'Market/Salt'},{4:'Market/Salt'}):
            with self.assertRaises(ValueError):services.survey(original,offers,hosts,marks=local)
        with self.assertRaises(ValueError):street({})
        with self.assertRaises(ValueError):street(dict(salt='Leaf'))
        with self.assertRaises(ValueError):street(dict(salt='MarkTopal'))
        with self.assertRaises(ValueError):services.survey(original+[
            next(p for p in original if p[0]=='Medallion')],offers,{},marks=local)

    def test_custom_gate(self):
        def gate(cut='Standard'):
            return compose.compile_plan(dict(site=[dict(id='Pass',recipe='gate',parameters=dict(standard=cut))]))
        bare=gate(None)
        self.assertEqual([r for r in gate() if r[0]!='Standard'],bare)
        self.assertEqual([r for r in gate('PassCloth') if r[0]!='PassCloth'],bare)
        self.assertEqual(sum(r[0]=='PassCloth' for r in gate('PassCloth')),2)

    def test_independent_role(self):
        city=dict(layout=[['Leaf',0,0,0,0,'Dock',1,1,1]])
        ref=dict(type='DOOR',mesh='ARGGidLeaf',slot='entry',position=[0,0,0],yaw=0,scale=1,section='Dock')
        def place(namespace,record):
            return stage.draft(city,[record],[record],lambda _:np.zeros(3),4096,
                               lambda _:dict(lo=[0]*3,hi=[1]*3),namespace=namespace)[2][0]
        a=place('north',ref)
        self.assertEqual(a['id'],reservations.identity('Dock/entry.1','north'))
        self.assertNotEqual(a['id'],place('south',ref)['id'])
        self.assertNotEqual(a['id'],reservations.identity('Dock/strongbox.1','north'))
        with self.assertRaises(ValueError):place('north',dict(ref,slot=None,type='STAT'))

    def test_seal_witness_both_cuts(self):
        _,_,_,_,_,_,m,corner=cloth.embedded('HearingHall','tribunal')[0]
        for lod in (0,1):
            f=Fabric('Seal',lod);tribunal.seal(f)
            self.assertTrue(any(np.allclose(p,[ -.4795,.002,.097]) for pts,*_ in f.faces[m]for p in pts))
        self.assertAlmostEqual(corner[2],6.221,places=4)

    def test_new_patron_independent_of_standard(self):
        ids=['mast','panel']
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('create table placement(id text primary key)')
        db.executemany('insert into placement values(?)',[(i,)for i in ids])
        pos=[2,3,4,.5,'Salt',2,1,1]
        rail=[0.,0.,1.,pi/4]
        city=dict(layout=[['Bridge',*pos],['Cloth',*pos]],
                  pieces=dict(Bridge=dict(sockets=[['banner',*rail]]),Cloth={'0':[['straw',0,3]]}))
        row=dict(id='salt',patron='Guild',period='Present',record='fixture',interpretation='sample',
                 condition='new',sources=[dict(path='story',lines=[1,1],anchor='trade')],
                 exterior={'Cloth':{'Salt':1}},interiors=[])
        spec=dict(records=[row],schema=1,revision='a'*40,repository='independent')
        motifs.index(db,city,ids,data=spec)
        cloth.index(db,city,ids,exterior={'Cloth':('test banner',rail,1.,2.,'fixture','salt','straw')})
        rows=db.execute('select motif,width,state from banner').fetchall()
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0][::2],('salt','installed'))
        self.assertAlmostEqual(rows[0][1],sqrt(2.5))

    def test_foreign_support(self):
        with tempfile.TemporaryDirectory() as td:
            atlas=Path(td)
            points=np.zeros((6,8),dtype='<f4')
            points[:,:3]=[[-.17,0,.06],[.17,0,.06],[.17,0,-.06],[-.17,0,.06],[.17,0,-.06],[-.17,0,-.06]]
            points.tofile(atlas/'city0.bin')
            from fittings import blade_arm
            f=Fabric('Sign');blade_arm(f)
            mount=[0,0,0,0,'Shop',1,1,1]
            city=dict(pieces={'GuildBoard':{'0':[],'sockets':f.sockets},'MarkSail':{'0':[]},
                              'Beam':{'0':[['oak',0,6]]}},layout=[
                    ['GuildBoard',*mount],['MarkSail',*mount],['Beam',0,0,0,0,'Pier',1,1,1]])
            (atlas/'city.json').write_text(json.dumps(city))
            self.assertFalse(signfit.measure(atlas,owners={})[0]['ok'])
            self.assertTrue(signfit.measure(atlas,owners={'Shop':'Pier'})[0]['ok'])
