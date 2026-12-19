"""An arena and a swinging leaf of another site, from data alone."""
import sys,math,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for p in ('kits/core','kits/materials','kits/blackwood','cities/gideon','targets/skyrim-se','review','tests'):
    sys.path.insert(0,str(ROOT/p))
import numpy as np
import rings,landmarks,reservations,seat_reach
from fabric import Fabric
from test_arena_seams import walk

def reach(plan,lod=0):
    """Bake the arena of a plan with its podium rails and run the review's seat reach on the hull walk."""
    seat=rings.seating(plan);n,gates=seat['n'],seat['gates']
    f=Fabric('Arena',lod);landmarks.arena_piece(plan)(f)
    for i in range(n):
        if i in gates or i in rings.railless(n,gates,seat['stairs']):continue
        with f.at(a=math.tau*i/n):rings.guard(f,seat['inner']+.11,n)
    bank,seen,row,sector=walk(f,n,seat['rows'],seat['inner'],seat['outer'],gates)
    # Kept walk cells stand in for navmesh spans, the sand component for each gate's hub.
    m=row.shape[0]//2;c=(np.arange(-m,m+1)+.5)*16/70;X,Y=np.meshgrid(c,c,indexing='ij')
    top=np.zeros(X.shape)
    for h in f.hulls:
        b=np.array(h[:6]);A=np.array(h[6:]).reshape(3,3)[:2,:2]
        u=(X-b[0])*A[0,0]+(Y-b[1])*A[1,0];v=(X-b[0])*A[0,1]+(Y-b[1])*A[1,1]
        top=np.where((abs(u)<=b[3]/2)&(abs(v)<=b[4]/2),np.maximum(top,b[2]+b[5]/2),top)
    keep=(bank|seen).ravel()
    v=np.column_stack([X.ravel(),Y.ravel(),top.ravel()])[keep];cl=seen.ravel()[keep].astype(int)
    mid=(seat['inner']+seat['outer'])/2
    hubs=[int(np.argmin(np.hypot(v[:,0]-mid*math.sin(math.tau*g/n),v[:,1]+mid*math.cos(math.tau*g/n)))) for g in gates]
    assert all(cl[h] for h in hubs)
    return f,seat_reach.table(v,cl,(0,0,0),n=n,rows=seat['rows'],inner=seat['inner'],outer=seat['outer'],gates=gates,hubs=hubs)

class ArenaSpec(unittest.TestCase):
    # Thirty sectors, stairs on the other hand, three rows on a smaller podium, no service stair.
    PLAN=dict(seating=dict(sectors=30,gates=[4,19],hand=-1,rows=3,inner=7.,tread=1.,rise=.36,wall=10.5,service=None))
    def test_unseen_ring_bakes_and_every_row_is_reached(self):
        seat=rings.seating(self.PLAN)
        self.assertEqual((seat['stairs'],seat['outer']),((2,17),10.))
        far=Fabric('Arena',1);landmarks.arena_piece(self.PLAN)(far);self.assertTrue(far.faces and far.hulls)
        f,t=reach(self.PLAN)
        # The drum wall stands at its own radius.
        p=np.concatenate([np.asarray(q) for q,*_ in f.faces['brick']]);r=np.hypot(p[:,0],p[:,1])
        self.assertLess(abs(r.min()-(10.5-.27)),.1);self.assertLess(r.max(),10.5+.27+.2)
        self.assertEqual(len(t),2*3)
        for x in t:
            # Every sector of every row joins each gate; only stray kerb cells of the walk may drop out.
            self.assertEqual(x['sectors'],x['of'],x)
            self.assertGreaterEqual(x['joined'],x['spans']-(4 if x['row']==0 else 0),x)

    def test_unseen_yard_ring(self):
        # The same 30-sector arena with its yard: stalls, drum dressing, rails, pennons and an open wicket.
        import arena_parts
        y=rings.yard(self.PLAN);n,d=y['n'],y['d']
        lib={};landmarks.install(lib);rings.register(lib,y);lib['Arena']=landmarks.arena_piece(self.PLAN)
        rows=[];A=lambda *a:rows.append(a)
        runs=[dict(start=2,uses=['shop','bench','gate','draper']),dict(start=19,uses=['gate']),dict(start=10,uses=['cellar','bench'])]
        arena_parts.court(A,runs,y=y)
        used={(r['start']+i)%n for r in runs for i in range(len(r['uses']))}
        rings.screens(A,lib,[[14,13.5,'open']],used,y)
        keys=[r[0] for r in rows]
        self.assertEqual(keys.count('RimBack'),n-2)
        self.assertEqual(keys.count('RimRail'),n-len(rings.railless(n,y['gates'],y['stairs'])))
        self.assertEqual(keys.count('RimWalk')+keys.count('RimLanding'),7)
        for k,x,yy,*rest in (r for r in rows if len(r)>=5):
            if k in ('RimRail','RimBase','RimBack','RimGrill'):self.assertAlmostEqual(math.remainder(rest[1]*n/math.tau,1),0,9)
            if k.endswith('Party'):self.assertAlmostEqual(math.hypot(x,yy),(16.4+d)/math.cos(math.pi/n),6)
        for k in sorted({k for k in keys if k.startswith(('Rim','Wicket')) or k=='Arena'}):
            f=Fabric(k,1);lib[k](f);self.assertTrue(f.faces,k)
        # Neighbouring walks and roofs meet on the sector line; the drum dressing spans its chord.
        for k in ('RimWalk','RimRoof'):
            f=Fabric(k,1);lib[k](f)
            p=np.concatenate([np.asarray(q) for v in f.faces.values() for q,*_ in v])
            self.assertLess(abs(np.arctan2(p[:,0],-p[:,1])).max(),math.pi/n+.01,k)
            self.assertGreater(abs(np.arctan2(p[:,0],-p[:,1])).max(),math.pi/n-.03,k)
        f=Fabric('RimBack',1);lib['RimBack'](f)
        p=np.concatenate([np.asarray(q) for v in f.faces.values() for q,*_ in v])
        g=Fabric('RimBack',1);rings.drum(g)
        q=np.concatenate([np.asarray(r) for v in g.faces.values() for r,*_ in v])
        for e in (np.min,np.max):self.assertAlmostEqual(e(-p[:,1]),e(-q[:,1])+d,6)
        u=rings.chord(y,13.28);self.assertLess(u,1);self.assertAlmostEqual(abs(p[:,0]).max(),(abs(q[:,0]).max()-.198)*u+.198,2)
        # The wicket leaves hang on the screen's swing sockets and are found as swing doors.
        city=dict(layout=[[k,x,yy,0.,a,'Ring',1,1,1] for k,x,yy,_,a,*_ in rows[1:] if k.startswith(('RimScreen','WicketLeaf'))],pieces={})
        for k,*_ in city['layout']:
            f=Fabric(k,0);lib[k](f);city['pieces'][k]=dict(sockets=f.sockets)
        self.assertEqual(sorted(reservations.swings(city).values(),key=str),[dict(hand='left',arc=90),dict(hand='right',arc=90)])

    def test_stalls_fit_a_narrower_sector(self):
        # Forty sectors with the wall 0.62 m out: the stall posts close in with the party walls by the
        # ring's spread, the work reserve stays; 48 sectors on Gideon's wall is too tight and says why.
        y=rings.yard(dict(seating=dict(sectors=40,gates=[10,30],wall=13.9)))
        lib={};rings.register(lib,y);base={};rings.register(base)
        def extent(build):
            f=Fabric('Stall',1);build(f)
            return abs(np.concatenate([np.asarray(q) for v in f.faces.values() for q,*_ in v])[:,0]).max(),f.sockets
        e=rings.spread(y,16.424);self.assertLess(e,0)
        for k in ('RimStall','RimArch','RimSmithBay','RimClothBay'):
            (a,s),(b,t)=extent(base[k]),extent(lib[k])
            self.assertAlmostEqual(b,a+e,9);self.assertEqual(s,t)
        self.assertEqual(extent(lib['RimCellar']),extent(base['RimCellar']))
        rows=[];rings.stalls(lambda *a:rows.append(a),start=2,uses=['cellar','bench','forge','draper'],y=y)
        lamps=[r for r in rows if r[0]=='WallLamp']
        for k,x,yy,*_ in lamps:
            r=math.hypot(x,yy);self.assertTrue(any(abs(r-math.hypot(1.274+rings.spread(y,q),q+y['d']))<1e-9 for q in (15.417,16.051)))
        tight=rings.yard(dict(seating=dict(sectors=48,gates=[12,36])))
        for job in ('bench','gate','cellar'):
            with self.assertRaisesRegex(ValueError,'at most 39 sectors'):rings.stalls(lambda *a:None,start=12 if job=='gate' else 2,uses=[job],y=tight)
        rings.fit(rings.yard(dict(seating=dict(sectors=39,gates=[9,29]))),'cellar')
        with self.assertRaisesRegex(ValueError,'least 16.70 m out'):rings.fit(tight,'forge')
        rings.fit(rings.yard(dict(seating=dict(sectors=48,gates=[12,36],wall=16.71))),'forge')

class SwingFrame(unittest.TestCase):
    def city(self,strike,open_yaw,a=.7,at=(12.,-3.,1.5)):
        # A new frame with one hinge and a strike jamb, turned and moved; its leaf hangs on the hinge, open.
        c,s=math.cos(a),math.sin(a);x,y,z=at
        return dict(layout=[['Postern',x,y,z,a+open_yaw,'Yard',1,1,1],['PosternFrame',x,y,z,a,'Yard',1,1,1],
                            ['Lamp',x+4,y,z,0.,'Yard',1,1,1]],
                    pieces=dict(PosternFrame=dict(sockets=[['swing',0.,0.,0.,open_yaw],['strike',strike,0.,0.,0.]]),
                                Postern=dict(sockets=[]),Lamp=dict(sockets=[])))
    def test_hand_and_arc_from_sockets(self):
        for strike,yaw,hand,arc in ((1.2,0.,'left',90),(1.2,math.radians(-20),'left',110),(-1.2,0.,'right',90)):
            city=self.city(strike,yaw)
            self.assertEqual(reservations.swings(city),{0:dict(hand=hand,arc=arc)})
            roles=reservations.door_roles(city)
            self.assertEqual((roles['Postern'],'Lamp' in roles,'PosternFrame' in roles),('swing',False,False))
            meta=reservations.swing(reservations.swings(city)[0],[1,2,3],.5)
            self.assertEqual((meta['hand'],meta['swingDegrees'],meta['load'],meta['default']),(hand,arc,False,'open'))
            self.assertAlmostEqual(meta['closedYaw'],.5+(1 if hand=='left' else -1)*math.radians(arc))
        # A leaf off the hinge pose, or a hinge with nothing to close across, is not a swing door.
        city=self.city(1.2,0.);city['layout'][0][4]+=.1
        self.assertEqual(reservations.swings(city),{})
        city=self.city(1.2,0.);city['pieces']['PosternFrame']['sockets'].pop()
        with self.assertRaises(ValueError):reservations.swings(city)

    def test_transfer_slots_follow_the_layout(self):
        # refit_transfer checks each registered reference against door_roles(city): a new leaf the
        # piece-name table does not know is registered as a door, exactly as the layout hangs it.
        import site_export
        city=self.city(1.2,0.)
        _,refs,_=site_export.placement_data(city,'Trial0',np.zeros(3))
        roles=reservations.door_roles(city)
        self.assertEqual([(r['piece'],r['slot'],r['type']) for r in refs],
                         [(k,roles.get(k),'DOOR' if roles.get(k) else 'STAT') for k,*_ in city['layout']])
        self.assertIsNone(reservations.DOORS.get('Postern'))
        source=(ROOT/'tools/refit_transfer.py').read_text()
        self.assertNotIn('reservations.DOORS',source)

if __name__=='__main__':unittest.main()
