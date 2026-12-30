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
    """A slumped seam against the exposed bed. Only the centre reaches the crown."""
    m=Mesh()
    rng=np.random.default_rng(59)
    z=np.linspace(0,1,69)[:,None]
    a=np.linspace(-1,1,21)[None,:]
    grit=rng.normal(0,.018,(len(z),21))
    toe=np.exp(-3.7*z)
    width=.19+.78*toe+.069*np.sin(z*12)+.26*np.maximum(z-.68,0)
    trace=.063*np.sin(16*z)+.09*z+.108*np.sin(z*27)*toe
    y=a*width+trace+grit
    x=(.28+.67*toe+.12*np.cos(23*z)+.048*np.sin(13*y+z*15)
       -(.42+.66*toe)*abs(a)**1.41+grit*1.42-1.11*z**7)
    p=np.stack([x,y,z*h+grit],-1)
    c=(.69+.21*(1-abs(a))+.08*np.sin(y*16-z*8)+grit*3)
    m.grid(ASH,p,p[...,1:]/1.73,np.repeat(c[...,None],3,axis=-1))
    # Fragments of the jamb caught as the powder settled.
    R=rand("talus")
    for j in range(116):
        i=R.randrange(1,17)
        b=R.choice([4,5,6,14,15,16])
        w=R.uniform(.032,.132)
        block(m,p[i,b]-[.036,0,.023],(w,w*1.23,.81*w),R,yaw=R.uniform(-1,1),
              col=R.uniform(.48,.92),tilt=R.uniform(-.51,.51),solid=False)
    return m


def crossing(w=2.1):
    """Repoussé insert. Origin at the middle of the bottom of the plate."""
    m=Mesh()
    def line(coords,r=.013,c=1.96,y=-.065):
        tube(m,METAL,np.array([(x,y,z) for x,z in coords])*w,r*w,7,c,True)
    t=np.linspace(-1,1,21)
    for i in range(3):
        line(zip(t*(.27+.044*i),.092+i*.021+(.034+.016*i)*t**4),.012,1.51)
    for s in (-1,1):
        x=s*.358
        line([(x,.206),(s*.39,.244),(s*.37,.254),(s*.362,.232)])
    for i in range(2):
        line(zip(.465*t,.033+.02*i+.012*np.sin(17*t+2*i)),.008,1.55,-.046)
    for j in (-1,0,1):
        a=j*.175
        h=.36-.063*abs(j)
        line([(a,.133),(a,h)],.008)
        line([(a-.109,.143),(a,h-.02),(a+.098,.14)],.004)
        for i in range(5):
            z=.162+i*(h-.189)/5
            b=.079-.006*i
            p=np.stack([a+t*b,-.066-.027*(1-t*t),z+.008*t*t],1)*w
            q=p+[0,0,(h-.189)*w/5]
            m.grid(METAL,np.stack([p,q]),np.stack(np.broadcast_arrays(.4+t[None]*.09,np.array([.72,.74])[:,None]),-1),
                   (1.24,2.17,1.82),True)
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
