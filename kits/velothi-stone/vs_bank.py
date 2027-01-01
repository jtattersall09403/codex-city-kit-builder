"""The lee of the tombs in the street below Dralas. Distances measured from the south door."""
from vs_stock import (ASH, BRZ, DARK, FLOOR, LAMP, METAL, TRIM, Mesh, block, craft, curve,
                      math, np, noise2, rand, row, sweep, tube)
import vs_green as G
import vs_tomb as B


def level(x,y):
    """A high dry bar under the robbers, long slips at the tombs, then soft mud."""
    bed = 1.15*np.clip((15.-y)/11,0,1)
    def smooth(t):
        t = np.clip(t,0,1)
        return t*t*(3.-2*t)
    def lip(x0,y0,width,rise):
        reach = np.exp(-((x-x0)/width)**2)
        return rise*reach*smooth((y-y0+.38)/.85)*smooth((y0+3.8-y)/1.42)
    foot = smooth((y-3.15)/1.04)*smooth((14.6-y)/2.4)
    west = np.exp(-((x+2.93+.33*np.sin(.88*y))/.99)**2)
    east = np.exp(-((x-2.86+.29*np.sin(1.3*y))/1.19)**2)
    ridges = .76*west*(1.-.85*np.exp(-((y-10.52)/1.62)**2))+.72*east
    # Each crest spills farther down one flank than the other. The middle
    # of the road loses height more gradually than the face of a bank.
    crests = .047*np.sin(2.72*x+1.58*y)+.034*np.sin(5.46*x-1.43*y)
    for start,height,turn in ((4.32,.17,.32),(6.2,.29,-.42),(9.17,.19,.51),(11.61,.13,-.16)):
        a = y-start+x*turn+.14*np.sin(2.6*x+start)
        crests += height*np.exp(-(a/np.where(a>0,.94,.37))**2)
    cracks = .038*noise2(3*x,3*y,62)+.014*np.cos(x*13+3*y)
    surface = bed+smooth((y-3.61)/.61)*(foot*(ridges+crests+cracks)+lip(-2.65,3.59,.98,.34)+lip(2.47,3.24,1.01,.43))
    # The family cleared the inside of the opened tomb. Drop the buried
    # floor through the side walls before it comes up to the goods at 1.77.
    outside = np.maximum(abs(x+2.58)-.58,abs(y-5.)-1.17)
    return np.minimum(surface,1.52+1.57*np.maximum(0.,outside))


def scree(seed, y0, y1, count):
    """Scattered broken concretions collect in hollows, with an occasional dead twig."""
    m = Mesh()
    rng = np.random.default_rng(seed)
    y = rng.uniform(y0,y1,count)
    x = rng.choice([-1,1],count)*(1.86+.48*np.sin(y*1.52)+rng.normal(0,.55,count))
    ground = level(x,y)
    for i,(u,v,h) in enumerate(zip(x,y,ground)):
        if abs(u)>4.15 or h<.41 or (abs(u+2.58)<.66 and abs(v-5.)<1.23):
            continue
        r = .023+.116*rng.random()**3
        if v<3.16:
            # Keep the pick and the two sacks clear of the larger fragments.
            r *= .63
            if abs(u)<1.24 or (u<0 and abs(v-2.25)<.23 and u>-2.36):
                continue
        a = np.arange(6)*math.tau/5
        edge = np.c_[np.cos(a),np.sin(a)]*rng.uniform(.68,1.3,(6,2))
        edge[-1] = edge[0]
        p = np.array([np.c_[edge*w,np.full(6,z)] for w,z in ((.94,-.65),(1.,.21),(.53,.75))])
        p = p*r+[u,v,h-r*.1]
        m.grid(FLOOR,p,np.stack(np.broadcast_arrays(a[None]*r/4,p[:,:,2]/4),2),rng.uniform(.44,.92),False)
        m.poly(FLOOR,p[-1,:-1],None,.84)
        if i%23==0 and v>3.8:
            twig = np.array([[u,v,h-.11],[u+.06,v+.12,h+.034],[u+.18,v+.19,h+.049],[u+.24,v+.32,h-.14]])
            tube(m,DARK.mat,twig,[.018,.017,.012,.008],5,.52)
    return m


def reveal():
    """Fractured stones still bonded to the sides of the one breach. Local +x faces the aisle."""
    m = Mesh()
    R = rand("breach")
    # Masonry with an irregular intrados, each broken arris stepped out from the wall.
    angles = np.linspace(-.72,math.pi+.72,18)
    for i,(a,b) in enumerate(zip(angles,angles[1:])):
        deep = R.uniform(.23,.44)
        r = R.uniform(.83,.97)
        def point(t,d,k):
            return np.array([d,k*math.cos(t),1.14+k*1.29*math.sin(t)])
        profile = [(-.35,r-.07),(.04,r-.03),(deep-.062,r),(deep,r+.067),
                   (deep-.035,1.18),(.06,1.26),(-.21,1.26)]
        p = np.array([[point(t,d,k) for d,k in profile] for t in (a+.005,b-.005)])
        for j in range(len(profile)-1):
            q = p[:,j:j+2]
            m.grid(FLOOR,q,q[:,:,1:]/1.54+q[:,:,:1]/1.86+i*.26,R.uniform(.66,1.08),False)
        for j,d in ((0,-1),(1,1)):
            m.poly(FLOOR,p[j,::d],None,.72)
    # Low courses protrude through the fallen ash. The roots split them apart.
    for side in (-1,1):
        for j in range(3):
            block(m,(.17,side*(.86+j*.095),.52+.15*j),(.68-j*.072,.73,.18),R,solid=False)
    for i,(depth,y,z,drop) in enumerate([(.27,-.55,2.38,.48),(.3,.76,2.08,.82),
                           (.22,-.99,1.65,.42),(.21,.23,2.49,.59),(-.53,.32,1.93,.94),
                           (.41,.95,.95,.42)]):
        m.add(G.fringe(.45,drop,116+i),(depth,y,z),math.pi/2)
    return m


def shade():
    """Layers of leaves in the recess behind the roots, lit through the broken roof."""
    m = Mesh()
    rng = np.random.default_rng(56)
    for i in range(66):
        p = np.array([rng.uniform(-1.22,-.48),rng.uniform(-.86,.86),rng.uniform(.46,1.93)])
        # Feed each leaf from a runner climbing out of the broken reveal.
        side = 1 if p[1]>0 else -1
        joint = np.array([-.16,side*.96,1.12+.29*math.sin(i)])
        elbow = .65*p+.35*joint+[0.,.03*side,-.11]
        tube(m,G.ROPE.mat,[joint,elbow,p],[.017,.013,.006],4,(.46,.67,.28))
        G._leaf(m,p,rng.uniform(.31,2.83),rng.uniform(.37,.8),rng.uniform(.19,.37),rng,wind=True)
    return m


def vault_key():
    """Link the two cut ends of the vault rib beneath the central channel."""
    m = Mesh()
    for i in range(8):
        x=(i-3.5)*.48
        z=6.68-.082*x*x
        sweep(m,TRIM,[(x-.24,0,z+.039*x),(x+.24,0,z-.039*x)],
              .41,.64 if i in (3,4) else .47,(0,0,-1),.92+.064*(i%3),band="rib")
    return m


def star_screen():
    """Raised lead ribs around the two open faces. Centred on the flame."""
    m = Mesh()
    for side in (-1,1):
        for i in range(8):
            a=i*math.pi/4
            e=np.array([math.cos(a),0.,math.sin(a)])
            t=np.array([-e[2],0.,e[0]])
            base=e*.17+[0,.125*side,0]
            tip=e*(.51 if i%2==0 else .412)
            tube(m,METAL,[base+t*.059,.55*base+.45*tip,base-t*.059],.009,5,1.25)
            p=e*.094+[0,.183*side,0]
            tube(m,METAL,[base-.052*t,p,base+.052*t],.008,6,1.29)
        # Four petals in the central pane, bent out to follow the glass.
        for j in range(4):
            a=math.pi*.5*j
            u=np.array([math.cos(a),0.,math.sin(a)])
            v=np.array([-u[2],0.,u[0]])
            eye=np.array([0.,.183*side,0.])
            t=np.linspace(0,1,9)[:,None]
            path=eye+u*(.094-.084*np.sin(math.pi*t))+v*.022*np.sin(math.tau*t)
            path[:,1:2]+=.018*side*np.sin(math.pi*t)
            tube(m,METAL,path,.005,4,1.11)
        t=np.linspace(0,math.tau,25)
        tube(m,METAL,np.stack([.094*np.cos(t),np.full_like(t,.183*side),.094*np.sin(t)],1),.009,5,1.25)
    return m


def burial(angle,seed,sign):
    """Each end has its own chased boss and a bronze scroll supporting a ruby cage."""
    h = 1.61+.1*(seed%3)
    m = B.leaning(angle,dressed=True,lantern=-sign,seed=seed,h=h,w=1.32,open_=seed==0,sunk=.72)
    q = Mesh()
    u = -sign
    z = h*.72
    # Scroll rising out of the lamp's original anchor, returning in a tight curl.
    x = 1.43*u
    c = np.array([x,-.34,z-.28])
    arc = curve([(1.15*u,-.34,z-.025),(1.29*u,-.34,z+.177),(1.43*u,-.34,z+.16),
                 (1.51*u,-.34,z+.097),(1.48*u,-.34,z+.026),(1.43*u,-.34,z+.042),
                 (1.448*u,-.34,z+.086)],4)
    tube(q,METAL,arc,np.linspace(.029,.012,len(arc)),7,1.13)
    for i in range(6):
        t = (i+.5)*math.tau/6
        radius = np.array([math.cos(t),math.sin(t),0])
        side = np.array([-radius[1],radius[0],0])
        tube(q,METAL,[c+.091*radius+[0,0,-.141],c+.122*radius+.061*side,
                     c+.103*radius+[0,0,.118],c+.122*radius-.061*side,
                     c+.091*radius+[0,0,-.141]],.009,5,1.21)
    t = np.linspace(0,math.tau,13)
    for level,r in ((-.081,.116),(.018,.135),(.103,.116)):
        tube(q,METAL,c+np.stack((r*np.cos(t),r*np.sin(t),t*0+level),1),.011,5,1.34)
    # Use a separate badge above the lintel only where the lid survives.
    if seed:
        zc = z+.147
        centre = np.array([1.28*u,.02,zc])
        craft.turned(q,centre-[u*.195,0,0],(u,0,0),
                     [(0,.178),(.22,.178),(.246,.152),(.267,.16),(.274,.126),
                      (.264,.103),(.264,.066),(.295,.042),(.298,.023)],BRZ,"plate",16)
        for a in np.linspace(0,math.tau,9+seed%3)[:-1]:
            r = np.array([0,math.cos(a),math.sin(a)])
            tube(q,METAL,[centre+[.08*u,0,0]+r*.045,centre+[.082*u,0,0]+r*.118],.012,5,1.35)
        for side in (-1,1):
            for j in range(5):
                t = j*.39-.78
                craft.turned(q,(t,.682*side,z+.022),(0,side,0),
                             [(0,.031),(.062,.032),(.079,.019)],BRZ,"plate",7)
    clasps(q,z,seed)
    s,c = math.sin(angle),math.cos(angle)
    rot=np.array([[1,0,0],[0,c,-s],[0,s,c]])
    for k,(p,uv,col,n) in q.merged().items():
        m.tris(k,p@rot.T,uv,col,n@rot.T)
    # A small light deep in ruby glass, with dark flecks in each pane.
    m.parts[LAMP] = [(p,uv*2.35,col*[.48,.39,.56],n) for p,uv,col,n in m.parts[LAMP]]
    return m


def grains(seed=79):
    """Fan-shaped deposits, thin in the centre where the street is worn."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    n=1120
    y=rng.uniform(.7,6.3,n)
    x=rng.choice([-1,1],n)*rng.normal(1.33,.48,n)
    use=(abs(x)<1.83)&(abs(x)>.26)&((y>3.27)|(abs(x)<1.46))
    x,y=x[use],y[use]
    n=len(x)
    a=np.arange(5)*math.tau/5+rng.uniform(-1,1,(n,1))
    size=rng.uniform(.006,.031,(n,1))
    edge=np.stack([x[:,None]+size*np.cos(a),y[:,None]+.74*size*np.sin(a)],2)
    h=level(x,y)
    foot=np.concatenate([edge,np.broadcast_to((h-.003)[:,None,None],(n,5,1))],2)
    crown=np.stack([x,y,h+.38*size[:,0]],1)
    p=np.stack([foot,np.roll(foot,-1,1),np.broadcast_to(crown[:,None],foot.shape)],2).reshape(-1,3,3)
    col=np.repeat(rng.uniform(.43,1.07,(n,1,1)),5,0)*np.array([.84,.76,.68])
    m.tris(ASH,p,p[...,:2]/2.5,np.broadcast_to(col,p.shape))
    return m


def drying_boards(w=1.97, depth=1.83, seed=16):
    """Pegged duckboard at the south gate. Goods stand on the plane z=.082."""
    from vs_stock import WOOD
    m=Mesh()
    rng=np.random.default_rng(seed)
    n=round(depth/.203)
    for k in (-1,1):
        x=k*(w/2-.18)
        craft.member(m,(x,-depth/2,.011),(x,depth/2,.011),.14,.071,DARK,"beam0",arris=.013)
    for j in range(n):
        y=depth*((j+.5)/n-.5)
        x0=-w/2-rng.uniform(.01,.072)
        x1=w/2+rng.uniform(.01,.072)
        craft.member(m,(x0,y,.063),(x1,y,.063),depth/n-.006,.038,WOOD,
                     "board0",arris=.006,seed=seed+j,col=rng.uniform(.54,.93))
        for side in (-1,1):
            x=side*(w/2-.18)
            craft.turned(m,(x,y,.078),(0,0,1),[(0,.012),(.005,.015),(.008,.01)],BRZ,"plate",6)
    m.solid((0,0,.032),(w,depth,.10))
    return m


def packing_frame(w, depth, height, seed):
    """Pegged travelling trestle. The central boards lift out for carrying."""
    from vs_stock import WOOD, CLOTH, DYES, ROPE
    m=Mesh()
    rng=np.random.default_rng(seed)
    for side in (-1,1):
        x=side*(w/2-.103)
        for y in (-depth/2+.089,depth/2-.089):
            craft.member(m,(x,y,.003),(x*.88,y,height-.052),.079,.086,DARK,"beam0",arris=.009)
        craft.member(m,(x*.88,-depth/2,height-.093),(x*.88,depth/2,height-.093),.096,.087,WOOD,"beam0",arris=.009)
        craft.member(m,(-w/2+.053,side*(depth/2-.088),.14),(w/2-.053,side*(depth/2-.088),.14),
                     .059,.067,DARK,"beam0",arris=.009)
    for i in range(5):
        y=depth*((i+.5)/5-.5)
        craft.member(m,(-w/2,y,height-.026),(w/2,y,height-.026),depth/5-.003,.052,WOOD,
                     "board0",arris=.005,seed=seed+i,col=rng.uniform(.71,.98))
        for x in (-w/2+.134,w/2-.134):
            craft.turned(m,(x,y,height-.013),(0,0,1),[(0,.012),(.014,.019),(.019,.008)],BRZ,"strap",7)
    m.solid((0,0,height*.5),(w,depth,height))
    # Short strips of worn madder silk are held by brass studs on the
    # outside rail. They leave the working surface free for the finds.
    u,v=np.meshgrid(np.linspace(-.5,.5,47),np.linspace(0,1,22))
    fall=(height-.061)*(.84-.16*np.sin(u*11)+.054*np.cos(u*47))
    crease=np.sin(u*39+.74*np.sin(v*6+u*8))+.42*np.sin(68*u-v*5)
    y=-depth*.5-.009-(.046*crease+.071)*v
    x=w*(u*.78+.07)+.039*v*np.sin(8*u-v*2)
    z=height-.024-v*fall
    p=np.stack([x,y,z],2)
    uv=np.stack([.18+.47*u,DYES.v("red",.073+.68*v)],2)
    m.grid(CLOTH,p,uv,(.74+.14*crease-.26*v)[...,None]*[.89,.69,.81],True,flip=True)
    for j in range(0,47,5):
        craft.turned(m,p[0,j]+[0,.025,0],(0,-1,0),[(0,.008),(.027,.017),(.039,.011)],BRZ,"plate",7)
    for j,a in enumerate(p[-1]):
        b=a+[.007*math.sin(j),-.009,-rng.uniform(.023,.068)]
        tube(m,ROPE.mat,[a,(a+b)*.5+[.004,-.007,0],b],.004,3,col=(1.24,.77,.31))
    return m


def alluvium(seed, low, high):
    """Fine lips of powder and little washed stones beside the tread."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for i in range(17):
        sign=1 if i%2 else -1
        cx=sign*rng.uniform(.61,1.39)
        cy=rng.uniform(low,high)
        u,v=np.meshgrid(np.linspace(-1,1,15),np.linspace(-1,1,8))
        x=cx+u*rng.uniform(.34,.79)
        y=cy+v*rng.uniform(.096,.26)+sign*.21*u+.067*np.sin(2.95*u+i)
        thick=rng.uniform(.075,.129)*(1-u*u)*np.maximum(0,1-abs(v+.27))**1.35
        h=level(x,y)+thick-.017
        p=np.stack((x,y,h),2)
        m.grid(ASH,p,p[:,:,:2]/2.5,(.82+.12*v+.13*np.cos(6*u+i))[...,None]*[.96,.94,.93])
        for j in range(7):
            col=rng.uniform(.44,.84)
            a=p[4,rng.integers(2,13)].copy()
            r=rng.uniform(.018,.047)
            t=np.linspace(.0,math.tau,6)
            stone=np.stack((np.cos(t),np.sin(t),t*0),1)*r
            stone=np.stack([stone+[0,0,-.006],stone*.73+[.003,0,r*.51],stone*.13+[.007,0,r*.79]])+a
            m.grid(ASH,stone,stone[:,:,:2]/2.5,col,False)
    return m


def bloom(seed, sign):
    """Flood salts at the seam below the straps and on the stepped plinth."""
    from vs_island import _efflorescence
    m=Mesh()
    rng=rand(("traces",seed,sign))
    z=(1.61+.1*(seed%3))*.72
    for side in (-1,1):
        for h,x,y,d in ((z-.115,1.162,.618,.37),(.136,1.37,.832,.17)):
            _efflorescence(m,[[-x,side*y,h],[x,side*y,h]],np.array([0,side,0]),rng,d,True)
    return m


def clasps(m, z, seed):
    """The end of each strap turns across the corner under a riveted petal."""
    rng=rand(("clasps",seed))
    for i in (-1,1):
        for j in (-1,1):
            t=np.linspace(0,math.pi/2,10)
            for h in (z-.052,z+.026):
                curve=np.stack([i*(1.235+.094*np.cos(t)),j*(.651+.096*np.sin(t)),h+0*t],1)
                tube(m,METAL,curve,.041,7,rng.uniform(.85,1.34))
            x=1.09*i
            for k in (-1,1):
                t=np.linspace(0,1,13)
                path=np.stack([x+k*.082*np.sin(math.pi*t),j*(.747-.124*t**.4),z-.055-.254*t],1)
                tube(m,METAL,path,.014,5,rng.uniform(.92,1.38))
            craft.turned(m,(x,.713*j,z-.019),(0,j,0),
                         [(0,.085),(.041,.087),(.054,.049),(.083,.029)],BRZ,"plate",10,col=1.28)


def sill_wash(seed,side):
    """Mud and bits of the stair swept against the landing's two shoulders."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    u,v=np.meshgrid(np.linspace(-1,1,31),np.linspace(0,1,21))
    x=side*(.99+.29*u)
    y=23.88-v*(.91+.27*np.sin(3*u+side))
    h=np.maximum(0.,1-u*u)*(.14+.061*np.sin(11*v+8*u)+.032*np.sin(17*u-4*v))
    z=.671+h*(1-v)**1.7+.012*np.sin(24*u+17*v)
    p=np.stack([x,y,z],2)
    m.grid(ASH,p,p[...,:2]*.64,(.47+.27*v)[...,None]*[.63,.52,.4],flip=side==1)
    for i in range(25):
        at=p[rng.integers(1,14),rng.integers(3,28)]
        r=rng.uniform(.017,.067)
        block(m,at,(r,r*.84,r*.72),rand((seed,i)),yaw=i,solid=False)
    return m
