"""Bed courses, votive lights and the relief of the crossing."""
import math
import numpy as np
from vs_stock import Mesh, Face, ASH, METAL, TRIM, block, curve, tube, egg, rand
import vs_tower as T


def drum(r=7., base=1.2, h=6.):
    m, R = Mesh(), rand("split bed")
    for i in range(6):
        a = i*.93*math.pi/12
        z = base+(h-base)*math.sin(a)
        radius = r*math.cos(a)
        for x,b in ((radius,z),(radius+.045,z-.206)):
            n = round(x*4)
            for t in np.linspace(.095+.025*i,math.tau-.095-.025*i,n):
                block(m,(x*math.cos(t),x*math.sin(t),b-.14),
                      (x*(math.tau-.21-.05*i)/(n-1)-.018,.44,.175),R,
                      yaw=t+math.pi/2,solid=False)
    return m


def light_house():
    m = Mesh()
    f = Face((-1,0,0),(1,0,0),(-1,0,2),(1,0,2))
    o = egg(1,.14,.94,1.62)
    import vs_relief as D
    D.frame(m,f,o,.224,.187,"web",False)
    R=rand("votive")
    for a,b in zip(o,np.roll(o,-1,0)):
        n=b-a
        d=np.array([n[1],-n[0]])/np.linalg.norm(n)
        up=R.uniform(.067,.113)
        x=.18*a+.82*b+.244*d
        y=.82*a+.18*b+.244*d
        from vs_stock import craft
        craft.member(m,f.at(*y,.043),f.at(*x,.043),.11,up,D.STONE,"a",
                     up=f.out,arris=.014,col=R.uniform(.84,1.12))
    m.poly(METAL,f.at(o[:,0],o[:,1],-.64),o*.1,.14)
    for a,b in zip(o,np.roll(o,-1,0)):
        for d,c in ((1,.46),(1.39,.85)):
            p,q=(v*[d,d]+[1-d,.94*(1-d)] for v in (a,b))
            u=[f.at(*p),f.at(*p,-1.05),f.at(*q,-1.05),f.at(*q)]
            m.quad(TRIM,*(u if d==1 else u[::-1]),None,c)
    block(m,(0,-.04,-.07),(1.45,.89,.22),rand("sill"),solid=False)
    import vs_green as G
    m.add(G.fringe(.84,.47,52),(.377,-.437,.13),scale=.72)
    return m


def spill(h):
    """A split pier retaining the bank, with powder still caught in its steps."""
    from vs_stock import FLOOR
    m=Mesh()
    R=rand("broken courses")
    rng=np.random.default_rng(59)
    def ledge(mat,at,size,**opts):
        # The broken ends overhang the stones below. Close the soffits
        # with the actual four displaced corners of each dressed block.
        start=len(m.parts.get(mat,()))
        block(m,at,size,R,mat=mat,solid=False,**opts)
        corners=[face[0][0,0] for face in m.parts[mat][start:start+4]]
        m.quad(mat,*corners[::-1],None,.64)
    # The ends of the stones step back into the drum. The long tails
    # overlap in the wall, beneath the root, even where a face is gone.
    beds=h*np.array([0,.081,.166,.218,.283,.336,.418,.482,.524,
                     .611,.659,.736,.811,.875,.934,1.])
    ends=[.88,.74,.82,.51,.72,.48,.41,.53,.33,.51,.35,.17,.26,-.02,-.32]
    for j,(low,high,tip) in enumerate(zip(beds,beds[1:],ends)):
        bottom=-1.41-.75*(high/h)**4
        width=.88-.32*(high/h)+R.uniform(-.09,.09)
        cy=.08*math.sin(j*1.79)+.05
        angle=R.uniform(-.11,.11)
        centre=np.array([(bottom+tip)/2,cy,low-.034])
        ledge(FLOOR,centre,(tip-bottom,width,high-low+.034),yaw=angle,col=R.uniform(.76,1.14))
        # A broken second stone binds each ledge to one cheek of the gap.
        side=1 if j%3==1 else -1
        ledge(T.WALL,(tip-.52,cy+side*width*(.39 if side>0 else .52),low-.037),
              (R.uniform(.62,1.08),.31,(high-low)*R.uniform(.54,.99)),
              yaw=R.uniform(-.19,.21),tilt=R.uniform(-.13,.13))
        if j in (1,4,8,11):
            continue
        # Each patch has its own closed footprint within the supporting
        # stone. Its front and side edges die into the knocked upper arris.
        u,v=np.meshgrid(np.linspace(0,1,12),np.linspace(-1,1,11))
        x=(tip-bottom)*.5-.02-.75*u
        y=v*width*.46
        lip=np.minimum.reduce([u*3.,(1-u)*3.,1.-abs(v)])
        ripple=.022*np.sin(12*u+4*v+j)+rng.uniform(-.014,.014,u.shape)
        z=high-.087+lip**.62*(.24+.092*u)+ripple
        cs,sn=math.cos(angle),math.sin(angle)
        pts=np.stack([centre[0]+cs*x-sn*y,cy+sn*x+cs*y,z],2)
        c=.63+.17*lip+ripple*2
        m.grid(ASH,pts,pts[:,:,:2]/2.5,c,True,flip=True)
        for _ in range(6):
            pt=pts[R.randrange(2,9),R.randrange(2,8)]
            r=R.uniform(.026,.109)
            ledge(FLOOR,pt-[0,0,.57*r],(1.48*r,.96*r,r),
                  yaw=R.uniform(-1,1),tilt=R.uniform(-.34,.34))
    # The bank shows in the ragged joint beside the broken pier. Let
    # the fine material die into the wall at both edges. Larger stones
    # push through it at the foot where the spill widens.
    v,u=np.meshgrid(np.linspace(-1.,1.,13),np.linspace(0.,1.,62))
    t=np.linspace(0,1,62)
    outer=np.interp(t,[0,.11,.26,.38,.59,.74,.88,1],
                    [1.46,1.04,.74,.63,.41,.34,.12,-.66])
    axis=.17+.17*np.sin(11*u)+.075*np.sin(27*u)
    wide=.22+.44*(1-u)**3+.082*np.cos(17*u)
    y=axis+v*wide
    x=outer[:,None]-.97*abs(v)**2.6+.057*np.sin(47*u+5*v)
    x+=.036*np.cos(52*u-11*v)+rng.uniform(-.024,.024,x.shape)
    # The steep bank is only visible at breaks in the retaining courses.
    # Tuck the fines back behind each projecting stone.
    for height in beds[2:-1]:
        x-=.153*np.exp(-((u*h-height+.111+.055*v)/.136)**2)
    z=u*h-.085+.058*np.sin(10*y+16*u)
    bed=np.stack([x,y,z],2)
    c=(.56+.16*np.sin(7*v+3*u)-.24*v**2+.105*np.sin(45*u+7*v))[...,None]*[1.,.96,.87]
    m.grid(ASH,bed,bed[:,:,[1,2]]*.58,c)
    return m


def talus(level, seed=43):
    """Fans of crumbled grit, with narrow runs of fines in the paving joints."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    n=806
    a=rng.uniform(-1.38,1.38,n)
    r=rng.uniform(.26,4.66,n)
    x=7.62+r*np.cos(a)
    y=-.16+.67*r*np.sin(a)
    # The paving sheet repeats at four metres. Bias the fines into the
    # course where it repeats and into small pockets beside fallen masonry.
    v=rng.choice([-.72,0.,.72,1.44],360)
    x=np.r_[x,rng.uniform(8.15,12.32,len(v))]
    y=np.r_[y,v+rng.normal(0,.053,len(v))]
    xy=np.c_[x,y]
    xy=xy[(y>-1.28)&(y<1.79)]
    n=len(xy)
    radius=rng.uniform(.009,.089,(n,1))*np.clip(1.36-.21*(xy[:,0:1]-8.),.43,1.)
    angle=rng.uniform(0.,math.tau,(n,1))+np.arange(5)*math.tau/5
    d=radius*rng.uniform(.44,1.55,(n,5))
    q=xy[:,None,:]+np.stack([d*np.cos(angle),d*np.sin(angle)],2)
    rim=np.concatenate([q,(np.maximum(0.,level(q[:,:,0],q[:,:,1])+.012)-.012)[...,None]],2)
    h=np.maximum(0.,level(*xy.T)+.012)
    peak=np.c_[xy,h+radius[:,0]*rng.uniform(.24,.92,n)]
    p=np.stack([rim,np.roll(rim,-1,1),np.broadcast_to(peak[:,None,:],rim.shape)],2).reshape(-1,3,3)
    tint=np.repeat(rng.uniform(.29,.93,(n,1,1)),5,0)*np.array([.92,.85,.78])
    m.tris(ASH,p,p[:,:,:2]/2.5,np.broadcast_to(tint,p.shape))
    return m


def apron(level):
    """The fallen end of the retaining wall, tailing off into shards."""
    from vs_stock import FLOOR
    m=Mesh()
    rng=np.random.default_rng(125)
    def fragment(x,y,w,d,h,angle,tilt):
        # Start with the eight corners of a roughly chamfered block.
        # Fracture one end diagonally and peel a thinner layer off the top.
        a=np.array([[-.86,-1.],[.79,-1.],[1.,-.72],[1.,.74],
                    [.51,1.],[-.84,1.],[-1.,.66],[-1.,-.79]])
        a[2:4,0]-=rng.uniform(.0,.54,2)
        a+=rng.uniform(-.065,.065,a.shape)
        a*=np.array([w,d])*.5
        cs,sn=math.cos(angle),math.sin(angle)
        shift=np.array([[cs,sn],[-sn,cs]])
        base=max(-.012,level(x,y))+.012
        top=base+.64*h+tilt*a[:,1]+h*rng.uniform(-.06,.06,len(a))
        def course(size,z):
            return np.c_[(a*size)@shift+[x,y],z]
        sole=course(.93,np.minimum(-.014+0*top,top-h))
        rim=course(1.,top-h*rng.uniform(.18,.36,len(a)))
        cap=course(rng.uniform(.77,.95,(len(a),1)),top)
        tone=rng.uniform(.77,1.16)
        for lower,upper,c in ((sole,rim,.87),(rim,cap,1.14)):
            for j in range(len(a)):
                m.quad(FLOOR,lower[j-1],lower[j],upper[j],upper[j-1],None,tone*c)
        m.poly(FLOOR,cap,cap[:,:2]/4,tone*1.14)
    pieces=[
        (8.23,-.17,.78,.73,.85,-.24,.5),(8.53,.24,.82,.58,.68,.87,-.37),
        (8.61,-.69,.72,.41,.44,.46,.47),(8.63,.86,.41,.39,.31,-.38,.27),
        (8.97,-.24,.79,.48,.56,-.66,-.51),(9.36,.56,.99,.47,.44,.41,.39),
        (9.53,-.87,.57,.42,.32,-.75,-.35),(10.02,.31,.42,.33,.29,.26,.32),
        (10.28,-.28,.36,.39,.19,.36,.29),(10.67,.82,.26,.19,.15,.81,.19)]
    for x,y,w,d,h,angle,tilt in pieces:
        fragment(x,y,w,d,h,angle,tilt)
        for _ in range(11):
            a=rng.uniform(0,math.tau)
            b=rng.uniform(.45,1.46)
            u=x+b*w*math.cos(a)
            v=y+b*d*math.sin(a)
            if u<8.03 or v< -1.23 or v>1.38:
                continue
            size=rng.uniform(.096,.29)
            fragment(u,v,size,size*rng.uniform(.56,.92),size*rng.uniform(.45,.88),
                     a,rng.uniform(-.55,.55))
    return m


def crossing(w=2.1):
    """The bronze crossing. The first and last masts stand below the peak."""
    from vs_stock import BRZ, craft
    m=Mesh()
    def wire(path,r=.005,c=1.94,sides=6):
        tube(m,METAL,np.asarray(path)*w,r*w,sides,c,True)
    # Hammered belly, turning back into the plaque under both raised rims.
    t=np.linspace(-1,1,25)
    hull=[]
    for breadth,y,z,bend in ((.263,-.004,.079,.041),(.276,-.064,.083,.045),
                             (.318,-.081,.111,.060),(.351,-.072,.144,.077),
                             (.351,-.004,.144,.077)):
        hull.append(np.stack([breadth*t,y+0*t,z+bend*t**4],1))
    hull=np.array(hull)
    uv=np.stack(np.broadcast_arrays(.64*t[None,:],BRZ.v("plate",np.linspace(.06,.94,5))[:,None]),2)
    colour=np.broadcast_to(np.array([.77,1.52,1.74,1.36,.81])[:,None,None],hull.shape)
    m.grid(METAL,hull*w,uv,colour,True)
    for i in (1,3):
        wire(hull[i],.009,2.11)
    for j in range(2,len(t)-2,2):
        wire(hull[1:4,j],.0035,1.85,5)
        craft.turned(m,hull[2,j]*w,(0,-1,0),[(0,.018),(.009,.017),(.016,.006)],
                     BRZ,"plate",7,2.15)
    for side in (-1,1):
        k=0 if side==-1 else -1
        cap=hull[:,k]*w
        m.poly(METAL,cap if side==-1 else cap[::-1],None,1.34)
        wire([(side*x,-.071,z) for x,z in [(.324,.19),(.359,.223),(.38,.254),
                                             (.362,.267),(.35,.245)]],.011,1.98)
    for i in range(2):
        wave=np.stack([.465*t,-.059+0*t,.032+.023*i+.012*np.sin(17*t+2*i)],1)
        wire(wave,.007,1.53)
        for sign in (-1,1):
            strip=np.stack([wave+[0,.059,sign*.005],wave+[0,0,sign*.005]])
            uv=np.stack(np.broadcast_arrays(t[None,:]*1.8,np.array([.32,.39])[:,None]),2)
            m.grid(METAL,strip*w,uv,.81,True,flip=sign>0)
    for j in (-1,0,1):
        centre=j*.172
        head=.366-.068*abs(j)
        wire([(centre,-.058,.124),(centre,-.058,head)],.008,1.66)
        # Stays come right down to the gunwale, leaving the edges of
        # the sails in silhouette.
        for side in (-1,1):
            reach=.145 if side*j==1 else .104
            wire([(centre,-.058,head-.012),(centre+side*reach*.52,-.065,head*.5+.06),
                  (centre+side*reach,-.071,.144+.077*((centre+side*reach)/.351)**4)],.004,2.25,5)
        # Swell the middle of each sail. Its seam lines and rolled hems
        # sit on that surface instead of crossing the space behind it.
        a,b=np.meshgrid(np.linspace(-1,1,13),np.linspace(0,1,7))
        x=centre+a*(.079-.018*b)+.008*b
        y=-.064-(1-a*a)*(.029+.033*np.sin(math.pi*b))-.006*np.cos(3*math.pi*a)
        z=.164+b*(head-.212)+.011*a*a+.008*a*b
        sail=np.stack([x,y,z],2)
        uv=np.stack([x*w/BRZ.metres,BRZ.v("plate",.04+.92*b)],2)
        col=(1.93+.23*a-.32*b+.16*np.sin(3*math.pi*a))[...,None]*np.array([1.,.96,.81])
        m.grid(METAL,sail*w,uv,col,True)
        for edge in (sail[0],sail[-1],sail[:,0],sail[:,-1]):
            wire(edge,.0046,2.25,5)
        for i in (4,8):
            wire(sail[:,i],.0026,1.35,5)
        wire([sail[-1,0],(centre,-.058,head-.013),sail[-1,-1]],.003,2.12,5)
    return m


def tide_ring(r=1.81,n=32):
    """An inlaid stone circle. Two raised bronze lips contain the carved band."""
    from vs_stock import row
    m,R=Mesh(),rand("crossing stones")
    for j in range(n):
        a=np.linspace(j+.018,j+.982,5)*math.tau/n
        for d,k in ((-.15,"rib"),(-.076,"scallop"),(.11,"names")):
            v=d+(.074 if d<-.1 else .186 if d<0 else .078)
            h=R.uniform(.011,.018)
            arc=np.stack((np.cos(a),np.sin(a),0*a),1)
            p=np.stack([arc*(r+q)+[0,0,z] for q,z in
                        ((d,-.006),(d+.006,h),(v-.006,h),(v,-.006))])
            uv=np.stack(np.broadcast_arrays(((a*r)/2)[None],
                        np.array([row(k,t) for t in (.02,.04,.96,.98)])[:,None]),-1)
            m.grid(TRIM,p,uv,R.uniform(.74,1.14),False,flip=True)
    a=np.linspace(0,math.tau,129)
    for d in (-.076,.11):
        tube(m,METAL,np.stack([(r+d)*np.cos(a),(r+d)*np.sin(a),0*a+.015],1),.012,6,1.2)
    return m


def plinth(w=1.08):
    """The two cast panels on a single stone between the feet of a table."""
    m=Mesh()
    block(m,(0,0,.022),(w*1.28,.94,.54),rand("twin ships"),top=1.,solid=True)
    for sign in (-1,1):
        m.add(crossing(w),(0,.414*sign,.09),math.pi if sign==1 else 0.)
    return m


def reach(seed=10):
    """Silt and green shoots along a three-metre joint at the foot of a wall."""
    import vs_green as G
    from vs_stock import FLOOR
    m=Mesh()
    rng=np.random.default_rng(seed)
    R=rand(seed)
    for i in range(13):
        x=rng.uniform(-1.48,1.48)
        y=rng.uniform(-.61,.04)
        for j in range(4):
            size=rng.uniform(.044,.18)
            block(m,(x+rng.uniform(-.21,.21),y+rng.uniform(-.21,.21),-.034),
                  (size,size*R.uniform(.52,1.46),.043+size*.39),R,mat=FLOOR,
                  yaw=R.random()*3,col=R.uniform(.56,1.14),tilt=R.uniform(-.18,.18),solid=False)
        for j in range(5):
            a=rng.uniform(0,math.tau)
            length=rng.uniform(.11,.36)
            root=np.array([x,y,0.])
            t=np.linspace(0,1,6)
            d=np.array([np.cos(a),np.sin(a),0.])
            p=root+length*(d*(t**2)[:,None]+np.array([0,0,1.])*(t*.96-.43*t**2)[:,None])
            tube(m,TRIM,p,.011-.009*t,4,(.44,.83,.19))
            G._leaf(m,p[2],a+math.pi/2,length*.64,.22,rng)
    return m


def stepped_jamb(seed):
    """Fluted posts and paired lotus capitals either side of a tomb mouth."""
    from vs_stock import craft, BRZ, Z
    import vs_relief as D
    m,R=Mesh(),rand(seed)
    for z,b,d,h in [(0,.46,.56,.24),(.23,.4,.475,.115),(.342,.346,.44,.126),
                    (2.79,.368,.47,.134),(2.91,.431,.52,.136),(3.03,.55,.61,.143)]:
        block(m,(0,0,z),(b,d,h),R,solid=False)
    for j in range(6):
        z=.456+j*.39
        block(m,(0,0,z),(.303,.367,.384),R,solid=False)
        for i in range(5):
            a=math.pi*(i+1)/6
            x,y=.161*math.cos(a),-.179*math.sin(a)
            tube(m,TRIM,[(x,y,z),(x,y,z+.387)],.038,7,R.uniform(.83,1.23))
        if j in (0,5):
            craft.turned(m,(0,0,z),Z,[(0,.205),(.035,.219),(.058,.224),
                         (.073,.211),(.114,.199)],BRZ,"strap",18,cap=False)
    f=Face((-.3,-.226,2.54),(.3,-.226,2.54),(-.3,-.226,3.17),(.3,-.226,3.17))
    D.fan(m,f,.30,.018,.038,.311,count=7)
    return m


def trail(seed=84):
    """Roots break the joints at the edge of the walk. Axis X runs down the slope."""
    import vs_root as R
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j in range(7):
        a=np.linspace(0,1,9)
        v=j*.19+.27*np.sin(a*8+j*.54)
        p=np.stack([a*rng.uniform(2.3,4.47),v,.042*(1-a)**7+.024*np.cos(a*17+j)-.14*a**6,
                    (.09-.081*a)*rng.uniform(.29,1.3)],1)
        R._limb(m,rng,p,7,3)
    return m


def capital(r=4.,wall=3.4,seed=1):
    """One corner of the Dralas vault, from the floor up to the cornice."""
    from vs_stock import craft
    import vs_relief as D
    m,R=Mesh(),rand(seed)
    for z,b,d,h in ((0,.61,.62,.28),(.24,.55,.54,.14),(.37,.465,.46,.12),
                    (wall-.59,.431,.45,.157),(wall-.46,.51,.53,.122),
                    (wall-.35,.619,.61,.17),(wall-.2,.73,.68,.126),
                    (wall-.083,.82,.74,.113)):
        block(m,(0,.027,z),(b,d,h),R,solid=False)
    for i in range(5):
        a=(i+1)*math.pi/6
        p=np.array([.207*math.cos(a),-.219*math.sin(a),0.])
        tube(m,TRIM,[p+[0,0,z] for z in (.43,.55,wall-.62,wall-.51)],
             [.039,.044,.044,.039],7)
    f=Face((-.38,-.325,wall-.44),(.38,-.325,wall-.44),
           (-.38,-.325,wall),(.38,-.325,wall))
    D.fan(m,f,.38,.03,.038,.41,9)
    return m


def cornice(r=4.,n=8,seed=3):
    from vs_stock import craft
    import vs_relief as D
    m,R=Mesh(),rand(seed)
    a=r*math.tan(math.pi/n)
    for h,d,b,k in ((-.33,.19,.08,"a"),(-.193,.265,.205,"rib"),
                    (-.057,.326,.076,"a"),(.044,.37,.142,"rib")):
        craft.member(m,(-a,0,h),(a,0,h),d,b,D.STONE,k,arris=.022)
    for i in range(19):
        x=(i-9)*a*.097
        block(m,(x,-.134,-.288),(.093,.092,.169),R,solid=False)
    return m
