"""Seat, tether and reserve an invented warehouse court on real probes."""
from pathlib import Path
from itertools import product
import math, sys, tempfile, unittest
import numpy as np
import shapely as sh

ROOT = Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','cities/gideon','review'):
    sys.path.insert(0,str(ROOT/path))
import ground_dress as gd

def block(w,d,h):
    c=np.array(list(product((-w/2,w/2),(-d/2,d/2),(0,h))))
    quads=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return np.array([c[[a,b,k,a,k,l]] for a,b,k,l in quads]).reshape(-1,3)

def court(angle):
    def loc(u,v,z=1.):return [*gd.offset(3,-6,angle,u,-v),z]
    site=dict(homes=[dict(name='Warehouse',centre=loc(0,1),yaw=angle,bays=[5,2],doors=[[*loc(0,-2.2),angle]])],
              roads={'Passage':[loc(-25,-9.5),loc(25,-9.5)]})
    hall=sh.Polygon([loc(u,v)[:2] for u,v in ((-8,-2.2),(8,-2.2),(8,4.2),(-8,4.2))])
    outline=sh.Polygon([loc(x,y)[:2] for x,y in [(-20,-7),(20,-7),(20,12),(-20,12)]]).difference(hall)
    area=dict(name='Salt court',kind='court',material='setts',centre=loc(-12,-5),geometry=sh.geometry.mapping(outline))
    return site,[area],{},hall,loc

class Stations(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/'court.bin'
        self.programme={'Salt court':dict(use='salt sold from the store',seats=2,tethers=1,pitches=[['salt stall',2.4,1.4]])}

    def solve(self,angle=.37,hall=True,awning=None,arch=None,tower=None):
        site,zones,walks,rect,loc=court(angle)
        plate=np.array([[-40,-40,0],[40,-40,0],[40,40,0],[-40,-40,0],[40,40,0],[-40,40,0.]])
        parts=dict(YardA=plate,Hall=block(16,6.4,4.2),Awning=block(40,19,.1),PassageArch=block(.1,.1,.1),Bastion=block(5,5,10))
        pieces={};offset=0;stream=[]
        for k,v in parts.items():
            data=np.zeros((len(v),8),'<f4');data[:,:3]=v
            pieces[k]={'0':[['wash',offset,len(v)]]};offset+=data.nbytes;stream.append(data)
        np.concatenate(stream).tofile(self.path)
        layout=[['YardA',0,0,1,0,'Plate',1,1,1]]
        if hall:layout.append(['Hall',*loc(0,1),angle,'Warehouse',1,1,1])
        if awning:layout.append(['Awning',*loc(0,2.5,awning),angle,'Warehouse',1,1,1])
        if tower:layout.append(['Bastion',*tower,1.,0,'Curtain',1,1,1])
        if arch:layout.append(['PassageArch',*arch[:2],6.,arch[2],'Covered way',1,1,1])
        r=gd.furnish(dict(layout=layout,pieces=pieces),self.path,site,zones,walks,lambda k:4.,self.programme)
        return r,rect,sh.geometry.shape(zones[0]['geometry']),site

    def test_seated_tethered_and_reserved(self):
        r,rect,area,site=self.solve()
        seats=[f for f in r['fixtures'] if f['key']=='StoneSeat']
        posts=[f for f in r['fixtures'] if f['key']=='RingBitt']
        self.assertEqual((len(seats),len(posts),len(r['reserved']),r['unmet']),(2,1,1,[]))
        door=sh.LineString([site['homes'][0]['doors'][0][:2],gd.offset(*site['homes'][0]['doors'][0][:2],.37,0,3.35)])
        for f in seats:
            # The back bears on the probed wall, not on the surveyed rectangle plus a guess.
            self.assertAlmostEqual(sh.Point(f['pose'][:2]).distance(rect),gd.FURNITURE['StoneSeat']['back'],places=3)
            self.assertAlmostEqual(f['pose'][2],1.,places=5)
            self.assertGreater(sh.Polygon(f['footprint']).distance(door),1.21)
            self.assertTrue(area.covers(sh.Polygon(f['footprint'])))
        self.assertGreaterEqual(sh.Polygon(seats[0]['footprint']).distance(sh.Polygon(seats[1]['footprint'])),6)
        self.assertGreaterEqual(area.boundary.distance(sh.Point(posts[0]['pose'][:2])),gd.FURNITURE['RingBitt']['radius'])
        # The post is set beside the store, never out along a survey line across open paving.
        self.assertLessEqual(sh.Point(posts[0]['pose'][:2]).distance(rect),gd.TETHER)
        pitch=r['reserved'][0]
        self.assertEqual((pitch['role'],pitch['size'],pitch['status']),('salt stall',[2.4,1.4],'reserved'))
        self.assertTrue(area.covers(sh.Polygon(pitch['footprint'])))
        for f in r['fixtures']:
            self.assertGreaterEqual(sh.Polygon(pitch['footprint']).distance(sh.Polygon(f['footprint'])),.6)

    def test_turned_court_keeps_its_slots(self):
        a,*_=self.solve(.37);b,*_=self.solve(-1.9)
        self.assertEqual([(f['slot'],f['key']) for f in a['fixtures']],[(f['slot'],f['key']) for f in b['fixtures']])
        self.assertEqual(a['reserved'][0]['slot'],b['reserved'][0]['slot'])

    def test_arcade_bay_stays_open(self):
        # An arch set where the free draw put the post moves the post out of the bay, both ways through.
        post=next(f for f in self.solve()[0]['fixtures'] if f['key']=='RingBitt')['pose']
        r,*_=self.solve(arch=(*gd.offset(*post[:2],1.1,0,1.5),1.1))
        moved=next(f for f in r['fixtures'] if f['key']=='RingBitt')['pose']
        throat=gd.rectangle(*gd.offset(*post[:2],1.1,0,1.5),1.1,gd.THROAT[0],-gd.THROAT[1],gd.THROAT[1])
        self.assertLess(throat.distance(sh.Point(post[:2])),1e-9)
        self.assertGreaterEqual(throat.distance(sh.Point(moved[:2])),gd.FURNITURE['RingBitt']['radius']-1e-9)

    def test_nothing_stands_inside_a_tower(self):
        # The yard plate runs on under a solid tower that no survey outline excludes.
        post=next(f for f in self.solve()[0]['fixtures'] if f['key']=='RingBitt')['pose']
        r,*_=self.solve(tower=(post[0]+.6,post[1]-.4))
        body=sh.box(post[0]-1.9,post[1]-2.9,post[0]+3.1,post[1]+2.1)
        for f in r['fixtures']+r['reserved']:self.assertFalse(body.intersects(sh.Point(f['pose'][:2])),f['slot'])
        self.assertTrue(any(k[2]=='enclosed' for k in map(tuple,r['rejected'])))

    def test_no_wall_no_seat(self):
        r,*_=self.solve(hall=False)
        self.assertFalse([f for f in r['fixtures'] if f['key']=='StoneSeat'])
        self.assertIn(['Salt court','StoneSeat',2],r['unmet'])

    def test_low_cover_blocks_a_stall(self):
        # A sheet 2 m over the paving leaves a bench usable but no stall head room. At 3 m the stall returns.
        low,*_=self.solve(awning=3.)
        self.assertEqual((len(low['fixtures']),low['reserved'],low['unmet']),(3,[],[['Salt court','salt stall',1]]))
        high,*_=self.solve(awning=4.)
        self.assertEqual(len(high['reserved']),1)

    def test_lamp_on_flat_wall_overhead(self):
        # A lamp hangs on the store wall above head height and displaces no ground stock.
        before,*_=self.solve(-.8)
        self.programme['Salt court']['lights']=1
        r,rect,area,site=self.solve(-.8)
        lamps=[f for f in r['fixtures'] if f['key']=='WallLamp']
        self.assertEqual((len(lamps),r['unmet']),(1,[]))
        self.assertEqual(before['fixtures'],[f for f in r['fixtures'] if f['key']!='WallLamp'])
        self.assertEqual(before['reserved'],r['reserved'])
        spec=gd.FURNITURE['WallLamp']
        self.assertAlmostEqual(sh.Point(lamps[0]['pose'][:2]).distance(rect),spec['back'],places=3)
        self.assertAlmostEqual(lamps[0]['pose'][2],1.+spec['height'],places=5)
        # No wall, no lamp; a sheet across the lantern's reach also refuses it.
        bare,*_=self.solve(-.8,hall=False)
        self.assertIn(['Salt court','WallLamp',1],bare['unmet'])
        covered,*_=self.solve(-.8,awning=4.)
        self.assertIn(['Salt court','WallLamp',1],covered['unmet'])

if __name__=='__main__':unittest.main()
