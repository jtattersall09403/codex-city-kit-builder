"""Exercise the portable cloth inventory without a built settlement."""
import json
from math import pi
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','cities/gideon','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/path))

import banner_register as banners


class BannerInventory(unittest.TestCase):
    def database(self,ids=()):
        db=sqlite3.connect(':memory:')
        db.row_factory=sqlite3.Row
        self.addCleanup(db.close)
        db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE placement(id TEXT PRIMARY KEY);
            CREATE TABLE motif_attachment(motif,placement,x,y,z,yaw,details_json);
        """)
        db.executemany('INSERT INTO placement VALUES (?)',[(i,) for i in ids])
        return db

    def test_mount_is_distinct_from_carrier_and_candidate(self):
        ids=['support','used','empty','rail','gate','proposed']
        db=self.database(ids)
        hook=dict(role='Company cloth',status='candidate',test='Check window clearance')
        db.execute("INSERT INTO motif_attachment VALUES ('topal-cog','proposed',4,5,6,1,?)",
                   (json.dumps(hook),))
        def piece(*materials):
            return {'0':[[m,0,3] for m in materials]}
        city=dict(layout=[
            ['RimBack',2,0,0,pi/2,'yard',1,1,1],
            ['RimBanner',2,0,0,pi/2,'arena',1,1,1],
            ['RimBack',2,0,0,0,'yard',1,1,1],
            ['RimValance',2,0,0,0,'draper',1,1,1],
            ['Standard',1,2,3,0,'Quay',.5,.9,2],
            ['ochrelight',0,0,0,0,'Company',1,1,1]],
            pieces=dict(RimBack={'sockets':[['banner',0,-13.624,6.005,0]]},
                        RimBanner=piece('madder'),RimValance=piece('straw','madder'),
                        Standard=piece('brocade'),ochrelight={}))
        banners.index(db,city,ids,None)
        self.assertFalse(db.execute('PRAGMA foreign_key_check').fetchall())
        self.assertEqual([r[0] for r in db.execute("SELECT placement FROM banner WHERE state='reserved'")],['empty'])
        p=db.execute("SELECT * FROM banner WHERE placement='used'").fetchone()
        self.assertAlmostEqual(p['x'],15.624)
        self.assertAlmostEqual(p['y'],0.)
        standard=db.execute("SELECT * FROM banner WHERE placement='gate'").fetchone()
        self.assertAlmostEqual(standard['z'],3.16)
        self.assertAlmostEqual(standard['width'],.885)
        self.assertAlmostEqual(standard['height'],12.98)
        swatches=db.execute("SELECT DISTINCT x FROM banner WHERE placement='rail'").fetchall()
        self.assertEqual(len(swatches),7)
        proposal=db.execute("SELECT * FROM banner WHERE state='candidate'").fetchone()
        self.assertEqual(proposal['motif'],'topal-cog')
        self.assertIsNone(proposal['sx'])
        self.assertEqual(proposal['instruction'],hook['test'])

    def test_real_constructor_replays(self):
        for shell,operator,count in [('Dibellaseum','sanctuary',3),('Retreat','sanctuary',2),
                                     ('Vesting','sanctuary',1),('HearingHall','tribunal',2),
                                     ('RuctionHall','undercroft',6),('Lodge1','reedrooms',2),
                                     ('Outshut1','reedrooms',2),('Archive','tribunal',0)]:
            with self.subTest(shell=shell):
                panels=banners.embedded(shell,operator)
                self.assertEqual(len(panels),count)
                self.assertEqual(len({panel[1] for panel in panels}),count)
                self.assertEqual(panels,banners.embedded(shell,operator))

    def test_interior_pose_and_stale_geometry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            atlas=root/'rooms/HearingHall/atlas'
            atlas.mkdir(parents=True)
            row=dict(shell='HearingHall',operator='tribunal',slot='court/door',revision='abc')
            (root/'rooms/index.json').write_text(json.dumps({'Court':row}))
            data=dict(layout=[['HearingHall',0,1,3,pi/2,'Court',1,1,1]],
                      pieces={'HearingHall':{'0':[['brocade',0,6]]}})
            (atlas/'city.json').write_text(json.dumps(data))
            points=np.zeros((6,8),dtype='<f4')
            for i,part in enumerate(banners.embedded('HearingHall','tribunal')):
                points[i*3,:3]=part[-1]
            points.tofile(atlas/'city0.bin')
            db=self.database()
            banners.index(db,dict(layout=[]),[],{'HearingHall'},atlas=root)
            rows=db.execute('SELECT * FROM banner ORDER BY id').fetchall()
            self.assertEqual(len(rows),2)
            self.assertEqual(rows[0]['attachment'],'embedded')
            self.assertEqual(rows[0]['slot'],'court/door')
            self.assertIsNone(rows[0]['placement'])
            self.assertAlmostEqual(rows[0]['x'],-6.72)
            self.assertAlmostEqual(rows[0]['z'],9.195)
            points[3,0]+=.1
            points.tofile(atlas/'city0.bin')
            with self.assertRaisesRegex(ValueError,'Unverified banner corner'):
                banners.index(self.database(),dict(layout=[]),[],{'HearingHall'},atlas=root)
