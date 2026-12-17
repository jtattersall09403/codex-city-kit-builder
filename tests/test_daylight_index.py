"""Check the optional daylight handoff against a tiny private room and exterior."""
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT=Path(__file__).resolve().parents[1]
for part in ('cities/gideon','kits/core','review','tools'):
    sys.path.insert(0,str(ROOT/part))
try:
    import almanac
    import daylight
    import inspect_city
    import room_review
finally:
    del sys.path[:4]


class DaylightIndex(unittest.TestCase):
    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.atlas=self.root/'atlas'
        self.room=self.atlas/'rooms'/'Cabin'
        (self.room/'atlas').mkdir(parents=True)
        for name in ('city.json','city0.bin','city1.bin'):
            (self.room/'atlas'/name).write_bytes(b'room')
        (self.atlas/'city.json').write_text(json.dumps(dict(
            pieces={'Panel':{'0':[['quarry',0,3]]}},layout=[['Panel',1,0,0,0,'Boat',1,1,1]])))
        (self.atlas/'city0.bin').write_bytes(bytes(96))
        record=dict(shell='Cabin',slot='Boat/entry.1',revision=room_review.revision(self.room))
        (self.atlas/'rooms'/'index.json').write_text(json.dumps({'Ship interior':dict(record,brief='Visitor')}))
        openings=[dict(id=key,role='daylight',position=[1.5,-2,n],state='proposed',
                       handoff={'direction':[.1,.5,0],'note':'Arch above sill'})
                  for n,key in enumerate(('right','left'))]
        self.data=dict(schema=1,instructions=['Check clearance'],totals={'daylight':2},
                       pieces={'Panel':[dict(extent=[1.1,2.0],type='pane')]},
                       exteriorSignature=daylight.exterior_signature(self.atlas),
                       rooms={'Cabin':dict(record,openings=openings,operator='hold')})
        self.source=self.root/'daylight.json'
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE meta(k TEXT PRIMARY KEY,v);
            INSERT INTO meta VALUES('build','build1');
            CREATE TABLE interior_brief(id TEXT PRIMARY KEY,host);
            INSERT INTO interior_brief VALUES('Visitor','vessel/visitor');
            CREATE TABLE interior_trial(brief PRIMARY KEY,shell,slot UNIQUE);
            INSERT INTO interior_trial VALUES('Visitor','Cabin','Boat/entry.1');
        """)

    def index(self):
        self.source.write_text(json.dumps(self.data))
        almanac.index_daylight(self.db,self.source,self.atlas)

    def cli(self,*args):
        raw=gzip.compress(self.db.serialize())
        (self.root/'city.sqlite.gz').write_bytes(raw)
        (self.root/'summary.json').write_text(json.dumps(dict(
            revision='build1',sha256=hashlib.sha256(raw).hexdigest())))
        return json.loads(subprocess.check_output(
            [sys.executable,str(ROOT/'tools/inspect_city.py'),'--index',str(self.root),'--daylight',*args]))

    def test_full_cli_and_stable_room_and_host_join(self):
        self.index()
        self.assertEqual(self.cli(),self.data)
        for key in ('Cabin','Boat/entry.1'):
            self.assertEqual(self.cli(key),self.data['rooms']['Cabin'])
        self.assertEqual(inspect_city.daylight(self.db,host='vessel/visitor'),self.data['rooms'])
        self.assertEqual(inspect_city.daylight(self.db,host='other'),{})
        self.assertEqual(self.db.execute(
            'SELECT id,x,y,z FROM daylight_opening WHERE seq=1').fetchone(),('left',1.5,-2,1))

    def test_no_survey_and_no_glazing(self):
        almanac.index_daylight(self.db,self.source,self.atlas)
        self.assertEqual(self.cli(),dict(available=False,rooms={}))
        self.data.pop('pieces')
        self.data.pop('exteriorSignature')
        self.data['rooms']['Cabin']['openings']=[]
        self.data.pop('totals')
        self.index()
        self.assertEqual(self.cli(),self.data)

    def test_reject_wrong_shell_slot_and_revision(self):
        record=self.data['rooms']['Cabin']
        for field in ('shell','slot','revision'):
            value=record[field]
            record[field]='other'
            with self.assertRaisesRegex(ValueError,'Stale daylight'):self.index()
            record[field]=value
        self.db.execute("UPDATE interior_trial SET slot='other'")
        with self.assertRaisesRegex(ValueError,'Stale daylight'):self.index()
        self.data['rooms'].clear()
        with self.assertRaisesRegex(ValueError,'room set'):self.index()

    def test_binary_changes_reject_unchanged_labels(self):
        mesh=self.atlas/'city0.bin'
        mesh.write_bytes(bytes([1])+bytes(95))
        with self.assertRaisesRegex(ValueError,'exterior signature'):self.index()
        mesh.write_bytes(bytes(96))
        (self.room/'atlas'/'city1.bin').write_bytes(b'stale')
        with self.assertRaisesRegex(ValueError,'Stale daylight room'):self.index()

    def test_reject_inconsistent_totals(self):
        self.data['totals']['states']={'unresolved':2}
        with self.assertRaisesRegex(ValueError,'totals'):self.index()
        self.data['totals']={'rooms':2,'openings':2}
        with self.assertRaisesRegex(ValueError,'totals'):self.index()

    def test_invalid_or_duplicate_openings(self):
        first,second=self.data['rooms']['Cabin']['openings']
        second['id']=first['id']
        with self.assertRaisesRegex(ValueError,'opening'):self.index()
        second['id']=2
        second['position']=[1,2]
        with self.assertRaisesRegex(ValueError,'opening'):self.index()
        second['position']=[1,float('nan'),3]
        with self.assertRaisesRegex(ValueError,'opening'):self.index()
