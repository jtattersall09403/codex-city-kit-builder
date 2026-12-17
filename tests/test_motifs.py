"""Reassigning ownership requires a design decision, even when the same kit fits."""
from pathlib import Path
import json
import sys
import unittest
import tempfile
import copy

ROOT=Path(__file__).resolve().parents[1]
for path in ['cities/gideon','tools','kits/blackwood','kits/core','targets/skyrim-se','review']:
    sys.path.append(str(ROOT/path))

import inspect_city
import motifs
from fabric import Fabric
import southcellar

class History(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((ROOT/'cities/gideon/motifs.json').read_text())
        self.db=inspect_city.connect(inspect_city.INDEX)
        self.addCleanup(self.db.close)
        self.rows=[list(row) for row in self.db.execute(
            'select piece,x,y,z,yaw,section,sx,sy,sz from placement order by ordinal')]
        self.rooms={r[0] for r in self.db.execute('select shell from interior_trial')}

    def test_readback(self):
        bound,rooms,hooks=motifs.bind(self.data,dict(layout=self.rows),self.rooms)
        report=inspect_city.motifs(self.db)
        self.assertEqual(set(rooms),set(report))
        self.assertEqual(len(bound),sum(len(m['placements']) for m in report.values()))
        self.assertEqual(report['watch-akatosh']['rooms'][0]['shell'],'WatchCellar')
        self.assertEqual(report['vanin-erasure']['placements'][0]['piece'],'DucalGate')
        banner=report['topal-cog']['attachments'][0]
        self.assertEqual(banner['reference'],'ArgoniaOwn.esp:00D011')
        self.assertEqual(banner['status'],'candidate')
        self.assertEqual(hooks['topal-cog'][1],[banner[n] for n in ('x','y','z','yaw')])
        self.assertEqual(list(inspect_city.report(self.db,'Company')['motifs']),['topal-cog'])

    def test_fail_closed(self):
        def run():motifs.bind(self.data,dict(layout=self.rows),self.rooms)
        sign=next(r for r in self.rows if r[0]=='MarkSail')
        sign[5]='Soulrest coaster'
        with self.assertRaises(ValueError):run()
        sign[5]='Company'
        self.rows.append(copy.copy(sign))
        with self.assertRaises(ValueError):run()
        self.rows.pop()
        self.rows.remove(sign)
        with self.assertRaises(ValueError):run()
        self.rows.append(sign)
        run()
        self.rooms.remove('WatchCellar')
        with self.assertRaises(ValueError):run()

    def test_dossier_boundary(self):
        sample=self.data['records'][0]['sources'][0]
        with tempfile.TemporaryDirectory() as folder:
            sample.update(path='../outside',lines=[1,1])
            with self.assertRaises(ValueError):motifs.bind(self.data,dict(layout=self.rows),project=folder)
            sample['path']='example'
            (Path(folder)/'example').write_text('unrelated text')
            with self.assertRaises(ValueError):motifs.bind(self.data,dict(layout=self.rows),project=folder)

    def test_blank_niche(self):
        f=Fabric('GenericNiche',0)
        southcellar.niche(f)
        self.assertFalse(f.sockets)
        with self.assertRaises(ValueError):southcellar.niche(f,'whichever-dragon')
        self.assertEqual(southcellar.PLAN['motif'],'watch-akatosh')
