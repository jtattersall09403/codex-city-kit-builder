import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from test_stock_focus import focus
from stock_followup import collect

class Followup(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        (self.base/'test.json').write_text('{}')
        self.v={5:dict(piece='Arch',zone='room',copies=3,lod=1,geometry='a')}
        self.t=dict(index=5,method='slab',family='f',orbit=0,focus=0,render=0,faces=10,**self.v[5])
        self.note=dict(index=5,family='f',geometry='a',status='local',finding='Behind trim.',evidence='test.json')

    def test_partial_preserves_open(self):
        a=collect([self.t,dict(self.t,orbit=4,family='b'),dict(self.t,family='c')],self.v,[self.note],self.base)
        self.assertEqual(a['counts'],{'local':1,'open':1})
        self.assertEqual(len(a['files']),1)
        self.assertNotIn('accepted',a['rows'][0])

    def test_invalid(self):
        for changes in [dict(index=1),dict(geometry='b'),dict(evidence='../moved'),dict(status='passed'),
                        dict(camera=dict(eye=[0]*3,aim=[0]*3)),dict(finding='')]:
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                collect([self.t],self.v,[dict(self.note,**changes)],self.base)
        with self.assertRaises(ValueError):collect([self.t],self.v,[self.note]*2,self.base)
