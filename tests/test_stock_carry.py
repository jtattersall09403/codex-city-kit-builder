import test_stock_followup,unittest
from stock_carry import match,sha

class Carry(unittest.TestCase):
    def setUp(self):
        test_stock_followup.Followup.setUp(self)
        self.prior=dict(source={'game.db':'A'},files={'test.json':sha(self.base/'test.json')},rows=[
            dict(self.t,**{k:v for k,v in self.note.items() if k!='index'},index=9)])
        self.delta=dict(before=dict(sha256='A'),variants=dict(reusable=[['room','Arch',1,[1,1,1],9,5]]))

    def collect(self):
        return list(match(self.prior,self.delta,[self.t],self.base))

    def test_ordinal(self):
        r,=self.collect()
        self.assertEqual((r['index'],r['origin']['index']),(5,9))
        for s in ('open','room','host','connected'):
            self.prior['rows'][0]['status']=s
            self.assertFalse(self.collect())

    def test_different(self):
        self.delta['variants']['reusable']=[]
        self.assertFalse(self.collect())

    def test_changed(self):
        (self.base/'test.json').write_text('new')
        with self.assertRaises(ValueError):self.collect()
