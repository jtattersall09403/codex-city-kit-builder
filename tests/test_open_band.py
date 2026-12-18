"""Every open piece of a retaining band belongs to a named yard."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'review'))
import shapely as sh
from open_band import measure

class TestBand(unittest.TestCase):
    # Unseen arrangement: a 9.6 m wall on a 30 degree bearing, one house, one lane, two zones.
    def case(self,yards):
        import math
        a=math.radians(30);c,s=math.cos(a),math.sin(a)
        layout=[['Wall',u*c,u*s,4.,a,'Hill',1.] for u in (-3.2,0,3.2)]
        n=(s,-c)
        at=lambda u,v:(u*c+v*n[0],u*s+v*n[1])
        homes=[dict(name='House',centre=[*at(-3.2,4.),0],bays=[1,1],yaw=a)]
        roads={'Lane':[[*at(-6,7.5),0],[*at(6,7.5),0]]}
        zones={'Upper':sh.Polygon([at(-6,0),at(0,0),at(0,9),at(-6,9)]),'Lower':sh.Polygon([at(0,0),at(6,0),at(6,9),at(0,9)])}
        band=dict(wall=['Wall'],top=4.,reach=6.,face=.5,margin=.5)
        return measure(band,yards,layout,homes,[],[],roads,zones,lambda k:2.)
    def test_named(self):
        q=lambda u,v:[round(x,3) for x in (u*.866+v*.5,u*.5-v*.866)]
        out=self.case([dict(name='Drying yard',kind='drying yard',zone='Upper',purpose='airing',points=[q(-.4,2.)]),
                       dict(name='Drain court',kind='drain court',zone='Lower',purpose='fall',points=[q(3.,3.)])])
        self.assertEqual(out['unnamedM2'],0)
        self.assertEqual(out['namedYards'],2)
        self.assertAlmostEqual(out['namedYardM2']+out['zoneMarginM2'],out['openM2'],places=1)
        out=self.case([dict(name='Drain court',kind='drain court',zone='Lower',purpose='fall',points=[q(3.,3.)])])
        self.assertGreater(out['unnamedM2'],1)
    def test_refused(self):
        with self.assertRaises(ValueError):self.case([dict(name='Stray',kind='light yard',zone='Lower',purpose='light',points=[[50,50]])])
        with self.assertRaises(ValueError):self.case([dict(name='Upper',kind='light yard',zone='Upper',purpose='light',points=[])])
        with self.assertRaises(ValueError):self.case([dict(name='Bare',kind='light yard',zone='Upper',purpose='',points=[])])

if __name__=='__main__':unittest.main()
