"""Radial ownership across independently composed stalls."""
import sys,unittest,math
from pathlib import Path
for p in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/p))
import rings,arena_parts

def run(i,*jobs,shared=()):
    return dict(start=i,uses=jobs,shared=shared)

def partitions(runs):
    rows=[]
    arena_parts.court(lambda *a:rows.append(a),runs)
    result={}
    for key,*pose in rows:
        if key not in ('RimParty','RimHighParty','RimGateParty'):continue
        x,y,z,a,scale=pose
        j=round(a*18/math.pi+.5)%36
        assert j not in result,(j,key,result.get(j))
        result[j]=(key,round(x,7),round(y,7),round(z,7),scale)
    return result

class Radials(unittest.TestCase):
    def test_adjacency_and_gate_priority(self):
        seq=['bench','shop','gate','trough','cellar','bench']
        expected=partitions([run(7,*seq),run(27,'gate')])
        self.assertEqual([expected[i][0] for i in range(8,13)],
            ['RimHighParty','RimGateParty','RimGateParty','RimHighParty','RimHighParty'])
        for i in range(1,len(seq)):
            for left,right in [((),()),((1,),()),((),(-1,))]:
                rows=[run(7,*seq[:i],shared=left),run(7+i,*seq[i:],shared=right),run(27,'gate')]
                self.assertEqual(partitions(rows),expected)
                self.assertEqual(partitions(rows[::-1]),expected)
    def test_closed_circuit_and_wrap(self):
        jobs=['bench']*36
        jobs[0]='shop'
        jobs[9]=jobs[27]='gate'
        expected=partitions([run(0,*jobs)])
        self.assertEqual(len(expected),36)
        self.assertEqual(expected[0][0],'RimHighParty')
        self.assertEqual(partitions([run(i,j) for i,j in enumerate(jobs)]),expected)
        self.assertEqual(partitions([run(35,*([jobs[-1]]+jobs[:7])),run(7,*jobs[7:-1])]),expected)
    def test_external_ownership_and_overlap(self):
        gates=[run(9,'gate'),run(27,'gate')]
        self.assertNotIn(1,partitions(gates+[run(0,'bench',shared=(1,)),run(1,'shop',shared=(-1,))]))
        with self.assertRaises(ValueError):partitions(gates+[run(35,'bench','shop'),run(0,'shop')])
    def test_unjoined_compatibility(self):
        runs=[run(24,'cellar','bench','forge','gate','draper','trough'),
              run(4,'shop','bench',shared=(1,)),run(8,'bench','gate',shared=(-1,))]
        def build(rows):
            output=[]
            for r in rows:rings.stalls(lambda *a:output.append(a),**r)
            return output
        self.assertEqual(build(rings.scheduled(runs)),build(runs))

if __name__=='__main__':unittest.main()

class Screens(unittest.TestCase):
    def test_slot_screen(self):
        import numpy as np
        from fabric import Fabric
        for reach in (15.9,17.43):
            f=Fabric('s',0);rings.screen(f,reach)
            p=np.concatenate([np.asarray(q) for rows in f.faces.values() for q,*_ in rows])
            self.assertAlmostEqual(-p[:,1].min(),reach+.25,2)
            self.assertLess(-p[:,1].max(),13.61)
            self.assertLess(abs(p[:,0]+1.147).max(),.24)
            x,y,z,w,d,h=f.hulls[0][:6]
            self.assertAlmostEqual(w,reach+.25-13.6,6)
            self.assertGreater(z+h/2,2.8)
            self.assertGreater(sum(len(q) for q,*_ in f.faces['iron']),40)
        lib={};rows=[]
        rings.screens(lambda *a:rows.append(a),lib,[[14,15.9],[20,17.43]],used={3,4})
        self.assertEqual([round(r[4]*18/math.pi) for r in rows],[14,20])
        self.assertEqual(sorted(lib),['RimScreen15900','RimScreen17430'])
        for bad in ([[9,16]],[[28,16]],[[4,16]],[[5,16]]):
            with self.assertRaises(ValueError):rings.screens(lambda *a:0,{},bad,used={3,4})
        for reach in (15.1,18.0):
            with self.assertRaises(ValueError):rings.screen(Fabric('s',0),reach)
    def test_open_wicket_passes_the_standard_body(self):
        # Unseen reach and sector, both faces. The standard body is 0.914 m wide and 1.83 m tall.
        import numpy as np
        from fabric import Fabric
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'targets/skyrim-se'))
        import reservations
        reach,sector=16.9,14
        L=reach+.25-13.6;c=L/2
        for side,state in ((-1,'open'),(1,'open+')):
            f=Fabric('o',0);rings.screen(f,reach,True,side)
            # Collision: two piers and a head; 1.7 m clear to the 1.95 m springing.
            boxes=sorted((-h[1]-13.6-h[3]/2,-h[1]-13.6+h[3]/2,h[2]-h[5]/2) for h in f.hulls)
            self.assertEqual(len(boxes),3)
            piers=[q for q in boxes if q[2]<0];head=[q for q in boxes if q[2]>0][0]
            self.assertAlmostEqual(piers[1][0]-piers[0][1],1.7,6)
            self.assertGreaterEqual(head[2],1.95+.85-1e-6)
            # Nothing of the screen enters the body sweep through the opening.
            for m,rows in f.faces.items():
                for q,*_ in rows:
                    q=np.asarray(q,float);u,x,z=-q[:,1]-13.6,q[:,0]+1.147,q[:,2]
                    self.assertFalse(((abs(u-c)<.457+.05)&(z>.02)&(z<1.88)&(abs(x)<.45)).all(),m)
            iron=np.concatenate([np.asarray(q) for q,*_ in f.faces['iron']])
            self.assertLess(np.ptp(iron[:,2]),1.6)  # pintles only: the leaves are not in the screen
            sockets=[k for k in f.sockets if k[0]=='swing']
            self.assertEqual(len(sockets),2)
            lib={};rows=[]
            rings.screens(lambda *a:rows.append(a),lib,[[sector,reach,state]],used={3,4})
            self.assertEqual(len(rows),3)
            # The swing terms come from the screen's sockets, not from the leaf names.
            city=dict(layout=[[k,u,v,0.,a,'Ring',1,1,1] for k,u,v,_,a in rows],
                      pieces={k:dict(sockets=[]) for k,*_ in rows[1:]})
            city['pieces'][rows[0][0]]=dict(sockets=sockets)
            hung=reservations.swings(city)
            self.assertEqual(sorted(hung),[1,2])
            self.assertEqual({rows[j][0]:hung[j]['hand'] for j in hung},{'WicketLeafL':'left','WicketLeafR':'right'})
            self.assertEqual(reservations.door_roles(city)['WicketLeafL'],'swing')
            t=sector*math.pi/18
            ca,sa_=math.cos(t),math.sin(t)
            for j,((key,u,v,w,yaw),(name,sx,sy,sz,sa)) in enumerate(zip(rows[1:],sockets),1):
                self.assertAlmostEqual(u,sx*ca-sy*sa_,6);self.assertAlmostEqual(v,sx*sa_+sy*ca,6)
                self.assertAlmostEqual(math.remainder(yaw-(sa+t),math.tau),0,6)
                g=Fabric(key,0);lib[key](g)
                self.assertEqual(len(g.hulls),1)  # its collision travels with it
                pts=np.concatenate([np.asarray(q) for r_ in g.faces.values() for q,*_ in r_])
                def screen_local(xy,yaw_):
                    # Leaf points placed at (u, v, yaw_), then back into the screen's own (along, across) frame.
                    cy,sy_=math.cos(yaw_),math.sin(yaw_)
                    X=u+xy[:,0]*cy-xy[:,1]*sy_;Y=v+xy[:,0]*sy_+xy[:,1]*cy
                    qx=X*ca+Y*sa_+1.147;qy=-X*sa_+Y*ca+13.6
                    return -qy,qx
                lu,lx=screen_local(pts[:,:2],yaw)
                # Open: standing at right angles on the chosen face, clear of the body sweep.
                self.assertTrue((side*lx>=.17).all())
                self.assertTrue((abs(lu-c)>=.85-.05).all())
                # Closed: a quarter turn brings the leaf from its jamb to the centre line in the reveal.
                meta=reservations.swing(hung[j],[0,0,0],yaw)
                self.assertEqual((meta['load'],meta['default'],meta['swingDegrees']),(False,'open',90))
                lu2,lx2=screen_local(pts[:,:2],meta['closedYaw'])
                self.assertTrue((abs(lu2-c)<=.85+.05).all())
                self.assertTrue((abs(abs(lx2)-.245)<.06).all())
                self.assertLess(pts[:,2].max(),1.95)
        with self.assertRaises(ValueError):rings.screens(lambda *a:0,{},[[14,15.9,'ajar']])

def walk(f,n,rows,inner,outer,gates,cell=16/70,climb=4,step=8/70):
    """Recast-style reach on hull tops: 0.457 m climb, ledges dropped, two cells eroded from every break."""
    import numpy as np
    m=int(outer/cell)+3;c=(np.arange(-m,m+1)+.5)*cell;X,Y=np.meshgrid(c,c,indexing='ij')
    top=np.full(X.shape,.021);R=np.hypot(X,Y)
    for h in f.hulls:
        b=np.array(h[:6]);A=np.array(h[6:]).reshape(3,3)[:2,:2]
        u=(X-b[0])*A[0,0]+(Y-b[1])*A[1,0];v=(X-b[0])*A[0,1]+(Y-b[1])*A[1,1]
        # Recast fills every cell a hull touches, so thin rails and kerbs block a full cell or two.
        eu=cell/2*(abs(A[0,0])+abs(A[1,0]));ev=cell/2*(abs(A[0,1])+abs(A[1,1]))
        top=np.where((abs(u)<=b[3]/2+eu)&(abs(v)<=b[4]/2+ev),np.maximum(top,b[2]+b[5]/2),top)
    q=np.ceil(top/step).astype(int);ok=R<outer+.05;big=10**6
    def side(a,ax,d):
        out=np.full(a.shape,big if a.dtype!=bool else False,a.dtype);sl=[slice(None)]*2;sr=[slice(None)]*2
        sl[ax]=slice(1,None) if d>0 else slice(0,-1);sr[ax]=slice(0,-1) if d>0 else slice(1,None)
        out[tuple(sr)]=a[tuple(sl)];return out
    sides=[(ax,d) for ax in (0,1) for d in (1,-1)]
    # Ledge filter: a cell with a drop beyond the climb, or reachable neighbours more than a climb apart, is lost.
    lo=q.copy();hi=q.copy();ledge=~ok
    for ax,d in sides:
        nq=side(q,ax,d);no=side(ok,ax,d);ledge|=~no|(nq-q<-climb)
        near=no&(abs(nq-q)<=climb);lo=np.where(near,np.minimum(lo,nq),lo);hi=np.where(near,np.maximum(hi,nq),hi)
    ok=ok&~ledge&(hi-lo<=climb)
    edge=np.zeros_like(ok);links=[]
    for ax in (0,1):
        sl=[slice(None)]*2;sr=[slice(None)]*2;sl[ax]=slice(0,-1);sr[ax]=slice(1,None);sl=tuple(sl);sr=tuple(sr)
        l=ok[sl]&ok[sr]&(abs(q[sl]-q[sr])<=climb);links.append((ax,l));edge[sl]|=~l;edge[sr]|=~l
    near=edge.copy()
    for dx in (-1,0,1):
        for dy in (-1,0,1):near|=np.roll(np.roll(edge,dx,0),dy,1)
    keep=ok&~near
    seen=np.zeros_like(keep);seen[m,m]=keep[m,m];assert keep[m,m]
    while True:
        grow=seen.copy()
        for ax,l in links:
            sl=[slice(None)]*2;sr=[slice(None)]*2;sl[ax]=slice(0,-1);sr[ax]=slice(1,None)
            both=l&keep[tuple(sl)]&keep[tuple(sr)]
            grow[tuple(sr)]|=seen[tuple(sl)]&both;grow[tuple(sl)]|=seen[tuple(sr)]&both
        if (grow==seen).all():break
        seen=grow
    depth=(outer-inner)/rows
    row=np.floor((R-inner)/depth).astype(int);sector=np.round(np.arctan2(X,-Y)*n/math.tau).astype(int)%n
    bank=keep&(row>=0)&(row<rows)&~np.isin(sector,gates)
    return bank,seen,row,sector

class Seating(unittest.TestCase):
    def test_rows_and_stairs_passable(self):
        import numpy as np
        from fabric import Fabric
        for n,rows,inner,outer,gates,service in ((36,5,8.25,12.88,(9,27),(24,rings.SERVICE)),
                                                 (30,6,6.4,12.1,(4,19),None),(40,4,9.0,12.8,(0,13,27),None)):
            f=Fabric('ring',0);rail=inner+.11
            for i in range(n):
                if i in gates:continue
                with f.at(a=math.tau*i/n):
                    rings.terrace(f,i,n=n,rows=rows,inner=inner,outer=outer,gates=gates,width=1.3,service=service)
                    if i not in rings.railless(n,gates,[g+2 for g in gates]):rings.guard(f,rail)
            bank,seen,row,sector=walk(f,n,rows,inner,outer,gates)
            # Every row keeps standing room after erosion and all of it joins the sand; only a stray cell
            # of the benchless walk on the kerbed flank before a gate may be cut off.
            far=np.isin(sector,[(g-1)%n for g in gates])&(row==0)
            self.assertTrue((seen[bank&~far]).all(),(n,rows));self.assertLessEqual(int((bank&far&~seen).sum()),len(gates))
            for j in range(rows):
                held={int(k) for k in sector[bank&(row==j)]}
                self.assertGreaterEqual(len(held),n-len(gates)-(0 if j else 2*len(gates)),(n,j))
            # No rise on a stair sector exceeds half a row.
            tops=sorted({round(h[2]+h[5]/2,4) for h in f.hulls if abs(h[5]-.185)<1e-9})
            self.assertEqual(len(tops),rows-1)
        # The earlier bank, six 0.77 m rows behind a rail on the second step with no stair, stays unreachable.
        f=Fabric('ring',0)
        for i in range(36):
            if i in (9,27):continue
            with f.at(a=math.tau*i/36):
                side=1 if i in (10,28) else -1 if i in (8,26) else 0
                for j in range(6):
                    r=8.6355+j*.771;cut=max(0,1.105-r*.085)*abs(side)
                    f.box('oldstone',side*cut/2,-r,.161+j*.185,r*.177-cut,.781,.633+j*.37,.012,True)
                if not any((i-g)%36 in (1,35) for g in (9,27)):rings.guard(f,8.957)
        bank,seen,row,sector=walk(f,36,6,8.25,12.88,(9,27))
        self.assertFalse(seen[bank&(row>1)].any())
        # A stair sector narrower than the asked width, or on a gate flank, is refused.
        for bad in (dict(n=30,inner=6.4,outer=12.1,gates=(4,19)),dict(stairs=(10,))):
            with self.assertRaises(ValueError):rings.terrace(Fabric('x',0),bad.get('gates',(9,))[0]+2 if 'n' in bad else 10,service=None,**bad)
        for bad in (dict(rows=6),dict(rise=.45),dict(rows=1)):
            with self.assertRaises(ValueError):rings.terrace(Fabric('x',0),3,**bad)
    def test_service_soffit(self):
        import numpy as np
        from fabric import Fabric
        # Rows over the west service stair never dip below the old soffit and stay 0.2 m thick.
        f=Fabric('ring',0);rings.terrace(f,24)
        for x,y,z,w,d,h,*_ in f.hulls:
            r=-y
            for a,b,low in rings.SERVICE:
                if a<r<=b and d>.1:self.assertGreaterEqual(z-h/2,low-1e-6);self.assertGreaterEqual(h,.2)

class SeatData(unittest.TestCase):
    def test_plan_terms(self):
        # The site plan carries the Gideon terms; a bare plan takes the kit defaults.
        self.assertEqual(rings.seating(),dict(n=36,rows=5,inner=8.25,outer=12.88,rise=.37,first=.4775,gates=(9,27),stairs=(11,29),
                                              width=1.4,aisle=2.21,service=(24,rings.SERVICE),wall=13.28))
        self.assertEqual(rings.seating({}),rings.seating())
        seat=rings.seating(dict(seating=dict(rows=4,gates=[3,20],stairs=[6,23,30],service=None)))
        self.assertEqual((seat['rows'],seat['stairs'],seat['service']),(4,(6,23,30),None))
        self.assertEqual(rings.railless(36,seat['gates'],seat['stairs']),{2,3,4,19,20,21,6,23,30})
        with self.assertRaises(ValueError):rings.seating(dict(seating=dict(tiers=3)))
        self.assertEqual(rings.seating(dict(seating=dict(hand=-1,rows=4,tread=1.)))['stairs'],(7,25))
        self.assertEqual(rings.seating(dict(seating=dict(rows=4,tread=1.)))['outer'],12.25)
        for bad in (dict(outer=12,tread=1),dict(hand=0),dict(wall=12),dict(gates=[36])):
            with self.assertRaises(ValueError):rings.seating(dict(seating=bad))
    def test_stairs_from_data(self):
        import numpy as np
        from fabric import Fabric
        # An unseen ring: 32 sectors, four rows, three gates, stairs set apart from the gates.
        n,rows,inner,outer,gates,stairs=32,4,8.6,12.4,(2,13,24),(7,18,29)
        f=Fabric('ring',0)
        for i in range(n):
            if i in gates:continue
            with f.at(a=math.tau*i/n):
                rings.terrace(f,i,n=n,rows=rows,inner=inner,outer=outer,gates=gates,stairs=stairs,service=None)
                if i not in rings.railless(n,gates,stairs):rings.guard(f,inner+.11)
        bank,seen,row,sector=walk(f,n,rows,inner,outer,gates)
        far=np.isin(sector,[(g+d)%n for g in gates for d in (-1,1)])&(row==0)
        self.assertTrue(seen[bank&~far].all())
        for j in range(1,rows):self.assertEqual(len({int(k) for k in sector[seen&bank&(row==j)]}),n-len(gates))
class SeatReach(unittest.TestCase):
    def test_rows_per_gate(self):
        import numpy as np
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'review'));import seat_reach
        # A synthetic 24-sector, three-row ring about another centre: one span per sector and row, plus a hub in each gate.
        n,rows,inner,outer,gates,c=24,3,6.,9.,(5,17),(40.,-12.,7.)
        pts=[];cl=[]
        for i in range(n):
            a=math.tau*i/n
            for j in range(rows):
                r=inner+j+.5;pts.append((c[0]+r*math.sin(a),c[1]-r*math.cos(a),c[2]+(0 if i in gates else .5+.37*j)));cl.append(0)
        v=np.array(pts);cl=np.array(cl);hubs=[g*rows+1 for g in gates]
        t=seat_reach.table(v,cl,c,n=n,rows=rows,inner=inner,outer=outer,gates=gates,hubs=hubs)
        self.assertEqual(len(t),len(gates)*rows);self.assertTrue(all(x['reached'] and x['sectors']==n-2 for x in t))
        # Cut the top row of one sector off, then one whole gate: each is reported against the right gate and row.
        cl[8*rows+2]=1;t=seat_reach.table(v,cl,c,n=n,rows=rows,inner=inner,outer=outer,gates=gates,hubs=hubs)
        self.assertEqual([(x['gate'],x['row']) for x in t if not x['reached']],[(5,2),(17,2)])
        cl[8*rows+2]=0;cl[hubs[1]]=2;t=seat_reach.table(v,cl,c,n=n,rows=rows,inner=inner,outer=outer,gates=gates,hubs=hubs)
        self.assertEqual([(x['gate'],x['row']) for x in t if not x['reached']],[(17,0),(17,1),(17,2)])
