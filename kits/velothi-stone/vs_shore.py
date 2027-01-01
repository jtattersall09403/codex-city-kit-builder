"""Bala Karag. Scoured tower footings and the fishermen's broken approach."""
import math
import numpy as np
from vs_stock import PLANK, BRZ, craft, Mesh, WALL, FLOOR, TRIM, LITTORAL, ROPE, block, rand, tube, curve


def batter(w, level, seed):
    """Mortared setbacks rooted at each storey's corner. Stop short of the central path."""
    m,R=Mesh(),rand(seed)
    half=w/2-.32
    for j in range(level*2+2):
        rise=1.88*j
        face=half-rise*.05
        out=.31+1.84*(1-j/(level*2+2))
        for i in range(3):
            d=out-.16*i
            z=rise+(.0,1.46,1.74)[i]
            h=(1.47,.29,.14)[i]
            for x in (-.79,.79):
                block(m,(face-1.44+x,-face-d*.39,z-1.22),
                     (1.57,d+.8,h),R,mat=WALL if i==0 else TRIM,
                     tilt=0,col=R.uniform(.72,1.06),solid=True)
        if j%2==0:
            block(m,(face-.31,-face-.79*out,rise-1.25),
                  (.62,.54,1.95),R,mat=FLOOR,tilt=0,solid=True)
    return m


def causeway(seed=81):
    """One run of the surviving outer edge, from the first pier forwards."""
    m,R=Mesh(),rand(seed)
    for i in range(19):
        y=1.24*i
        if R.random()<.21:
            continue
        x=R.uniform(-.053,.135)
        crown = R.uniform(.11,.26)
        block(m,(x,y,-.38),(.71,1.19,crown+.32),R,mat=WALL,
              yaw=R.uniform(-.11,.11),tilt=0)
        _flag(m,x,y,.741,1.208,crown,np.random.default_rng(seed+i),rise=.124)
        m.solid((x,y,crown-.04),(.68,1.14,.08))
        if i%4==0:
            for j in range(R.randrange(1,4)):
                block(m,(x,y+.086*j,crown-.013+.26*j),(.61,.69,.27),R,
                      yaw=R.uniform(-.17,.16),tilt=0)
        if i%3:
            from vs_rider import _joint_moss
            _joint_moss(m,np.array([x,y-.56,crown]),.63,.21,seed+i)
            if i%2:
                import vs_green as green
                m.add(green.fringe(.49,.42,seed+i),(x,y-.56,crown-.03))
        for j in range(6):
            size=R.uniform(.05,.21)
            block(m,(x+R.uniform(-.46,.46),y+R.uniform(-.48,.48),-.014),
                  (size,size*.81,size*.58),R,mat=FLOOR,yaw=R.random()*4,solid=False)
    return m


def stumps(seed):
    m,R=Mesh(),rand(seed)
    for j in range(4):
        x,y=R.uniform(-.44,.44),R.uniform(-.49,.49)
        for i in range(R.randrange(3,7)):
            block(m,(x,y,-.92+.422*i),(.81,.9,.44),R,mat=WALL,yaw=.17*j,
                  tilt=0)
    return m


def net(w=2.56,h=1.44):
    """Knotted to a pair of posts in the ruined breakwater."""
    m,R=Mesh(),rand("fowling")
    for side in (-1,1):
        block(m,(side*w/2,0,-.48),(.31,.27,h+.71),R,solid=True)
    def sag(u,v):
        z=h*(1-.73*v)-.345*(1-u*u)
        return np.stack([w*u*.5,-.119-(1-u*u)*(.12+.34*v*v-.063*np.cos(u*12+v)),z],1)
    for u in np.linspace(-1,1,25):
        v=np.linspace(0,1,9)
        tube(m,ROPE.mat,sag(u+v*0,v),.012,4)
    for v in np.linspace(0,1,13):
        u=np.linspace(-1,1,25)
        tube(m,ROPE.mat,sag(u,v+u*0),.029 if v in (0,1) else .012,4)
    for v in np.linspace(0,1,7):
        a=np.linspace(0,math.tau,7)
        for x,y,z in sag(np.linspace(-1,1,13),np.full(13,v)):
            tube(m,ROPE.mat,np.c_[x+.021*np.sin(a),y+.019*np.cos(a),z+.021*np.sin(a)],
                 .009,4,.87)
    # Cork floats along the headrope and heavy bronze rings below.
    for x,y,z in sag(np.linspace(-.875,.875,8),np.zeros(8)):
        m.lathe(PLANK,(x,y,z),[(.018,-.084),(.058,-.05),(.069,.032),(.041,.081),(.009,.095)],7,col=.93)
    for x,y,z in sag(np.linspace(-.96,.96,5),np.ones(5)):
        a=np.linspace(0,math.tau,13)
        tube(m,BRZ.mat,np.c_[x+.056*np.cos(a),y+0*a,z-.044+.056*np.sin(a)],.012,5)
    for sign in (-1,1):
        craft.lashing(m,(sign*w/2,0,h),(0.,0.,1.),.33,.285,4,.019,ROPE)
    return m


def hawser():
    """A wet fowling line flaked down on the paving, tied off at the net."""
    m=Mesh()
    a=np.linspace(0,14*math.pi,169)
    r=.105+.0069*a
    turns=np.stack([r*np.cos(a),.86*r*np.sin(a)+.021*np.cos(3*a),
                    .022+.003*np.cos(5*a)],1)
    lead=curve([turns[-1],(.39,.15,.026),(.22,.26,.048),
                (-.17,.19,.055),(-.54,.32,.029),(-.71,.37,.11)],6)
    tube(m,ROPE.mat,np.vstack([turns,lead[1:]]),.021,7,.82,cap=True)
    return m


def _flag(m, x, y, width, length, level, rng, rise=.072):
    """One flood-rounded stone. Chips take a bite out of both arrises."""
    from vs_stock import BRINE
    t = np.linspace(0,math.tau,25)
    corners = np.stack([np.cos(t),np.sin(t)],1)
    corners /= np.max(abs(corners),axis=1)[:,None]
    corners *= [width/2,length/2]
    # Knock out different corners along the trailing edge. Keep the
    # underside and the visible surface on the same staggered outline.
    corners *= rng.uniform(.944,1.,(len(t),1))
    corners[-1] = corners[0]
    cut = rng.uniform(.012,.043,(len(t),1))
    cut[rng.integers(0,24)] += rng.uniform(.052,.123)
    cut[-1] = cut[0]
    rim = corners-cut*np.sign(np.round(corners,4))
    nick = rng.uniform(.0,.019,len(t))
    nick[-1] = nick[0]
    zero = np.zeros_like(t)
    # Start below the substrate, shoulder broken, top polished by feet.
    p = np.stack([np.c_[corners,zero-rise], np.c_[corners,zero-.041-nick],
                  np.c_[rim,zero-.003-nick*.56], np.c_[rim*.71,nick*.27]])
    p[2,:,2] *= rng.uniform(.31,1.21)
    p[-1,:,:2] = rim*rng.uniform(.81,.96)
    p[-1,:,2] *= .14
    p += [x,y,level]
    u = np.r_[0., np.cumsum(np.linalg.norm(np.diff(corners,axis=0),axis=1))]
    v = np.stack([zero,zero+rise-.041,zero+rise+cut[:,0],zero+rise+.18])
    tint = rng.uniform(.73,1.16)
    m.grid(BRINE,p,np.stack([np.broadcast_to(u,v.shape),v],2)*.51,
           np.broadcast_to(np.array([.29,.54,1.11,.95])[:,None,None],p.shape)*tint)
    m.poly(BRINE,p[-1,:-1],p[-1,:-1,:2]/rng.uniform(2.4,4.1),tint*.95)


def flags(seed):
    """One five-bay length of causeway. The underlying pavement carries collision."""
    import vs_green as green
    m = Mesh()
    rng = np.random.default_rng(seed)
    for j in range(5):
        y = .48+.96*j
        cuts = [-1.87, rng.uniform(-.97,-.18), rng.uniform(.26,1.14), 1.87]
        for a,b in zip(cuts,cuts[1:]):
            _flag(m,(a+b)/2,y,b-a-.018,.944,rng.uniform(.026,.052),rng)
        for x in cuts[1:3]:
            if rng.random() < .42:
                continue
            for k in range(5):
                root = np.array([x,y+.09*k,.014])
                green._leaf(m,root,rng.uniform(0,math.tau),rng.uniform(.116,.34),.14,rng)
    for side in (-1,1):
        for j in range(9):
            y = rng.uniform(.12,4.68)
            x = side*rng.uniform(1.47,1.68)
            for i in range(4):
                green._leaf(m,np.array([x,y,.032]),rng.uniform(0,math.tau),rng.uniform(.21,.49),.13,rng)
    return m


def wrack(seed=61):
    """The remains of the outer pier line. Buckled, scoured by high water."""
    from vs_stock import BRINE, ASH, unit
    m = Mesh()
    rng = np.random.default_rng(seed)
    t = np.linspace(0,math.tau,25)
    xy = np.stack([np.cos(t),np.sin(t)],1)
    xy /= np.max(abs(xy),axis=1)[:,None]**.79
    # The two upper stones have split along the bedding plane.
    top = rng.uniform(.69,1.04)
    edges = [-1.1,-.29,.125,.49,top]
    for j,(base,high) in enumerate(zip(edges,edges[1:])):
        drift = np.array([.022*j,-.009*j])
        radius = .50-.022*j
        r = radius+rng.uniform(-.034,.021,len(t))
        r[-1] = r[0]
        nick = rng.uniform(.012,.063,len(t))
        nick[rng.integers(0,24)] += .083
        nick[-1] = nick[0]
        slope = (.096 if j==3 else .009)*np.sin(t+seed)
        p = np.stack([np.c_[xy*(r-.037)[:,None],base-.014+.012*np.cos(t)],
                      np.c_[xy*r[:,None],base+.031+nick*.48],
                      np.c_[xy*r[:,None],high-nick-.049+slope],
                      np.c_[xy*(r-nick)[:,None],high+slope-.007]])
        p[...,:2] += drift
        u = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p[1],axis=0),axis=1))]
        tone = np.array([.48,.85,1.,.78])[:,None,None]
        tide_uv = np.stack([np.broadcast_to(u,p.shape[:2]),p[...,2]+.72],2)/3.
        m.grid(LITTORAL,p,tide_uv,tone*rng.uniform(.82,1.16)*np.ones_like(p))
        m.poly(BRINE,p[-1,:-1],None,.86)
        m.solid((*drift,(high+base)/2),(1.81*radius,1.81*radius,high-base))
        if j < 1:
            continue
        # Root each colony in a triangle of the actual battered face.
        for k in range(0,24,2):
            a,b,c = p[1,k],p[1,k+1],p[2,k+1]
            u0 = unit(b-a)
            normal = unit(np.cross(u0,c-a))
            v0 = np.cross(normal,u0)
            if rng.random() < (.26 if j==2 else .58):
                continue
            for i in range(rng.integers(2,6)):
                centre = a+rng.uniform(.11,.73)*(b-a)+rng.uniform(.06,.86)*(c-b)
                radius0 = rng.uniform(.009,.042)
                ang = t[::3]
                disk = np.cos(ang[:,None])*u0+np.sin(ang[:,None])*v0
                spread = rng.uniform(.52,1.24,(len(ang),1))*radius0
                spread[-1] = spread[0]
                edge = disk*spread
                sh = centre+np.stack([edge-.017*normal,edge*.62+.008*normal,
                                      edge*.11+.017*normal])
                colour = [[.31,.48,.14],[.81,.87,.64],[1.16,.48,.076]][j-1]
                m.grid(ASH,sh,np.stack([sh@u0,sh@v0],2),np.array(colour)*rng.uniform(.5,1.21))
    return m


def fowling_creel():
    """Fixed receiving basket lashed to the south net post. The split reeds
    alternate over and under the uprights and end in a double bound mouth."""
    m = Mesh()
    n = 22
    def weave(a,h,r):
        rad = .41-.19*h*h+.022*np.sin(4*h)+r
        return np.stack([rad*np.cos(a),.93*rad*np.sin(a),h],1)
    for i in range(n):
        h = np.linspace(.018,.87,15)
        tube(m,PLANK,weave(h*0+i*math.tau/n,h,0),.015,5,.87+.2*(i%3))
    for i,h in enumerate(np.linspace(.047,.83,15)):
        a = np.linspace(0,math.tau,n*3+1)
        p = weave(a,h+0*a,.015*(-1)**i*np.cos(a*n/2))
        tube(m,ROPE.mat,p,.009,4,(1.22,.85,.52))
    for z in (.025,.07,.782,.842,.868):
        a = np.linspace(0,math.tau,37)
        tube(m,ROPE.mat,weave(a,a*0+z,.023),.019,6,(.92,.71,.45))
    a = np.linspace(0,math.tau,24)
    for i in range(9):
        angle = i*math.tau/9
        c = weave(np.array([angle]),np.array([.831]),.023)
        u = np.array([math.cos(angle),math.sin(angle),0.])
        loop = c+.039*np.cos(a[:,None])*u+np.sin(a[:,None])*[0.,0.,.079]
        tube(m,ROPE.mat,loop,.009,4,.85)
    # The basket and the post are one fixture. Two ties hold the neck.
    for y in (-.14,.14):
        tube(m,ROPE.mat,curve([(.21,y,.84),(.46,y,.75),(.63,y,.83),
                               (.74,y,.87),(.79,.0,.86)],5),.019,5,.93)
    craft.lashing(m,(.70,0,.84),(0.,0.,1.),.33,.285,3,.019,ROPE)
    m.solid((0,0,.39),(.72,.68,.78))
    return m


def sea_courses(w,seed):
    """Three courses of battered basalt under a tower, keyed into the foot.
    Origin at the centre of the waterline, with this face towards -y."""
    from vs_stock import ASH, BRINE
    import vs_green as green
    m = Mesh()
    rng = np.random.default_rng(seed)
    for j in range(3):
        mid = j*.46-.085
        offset = .083+.035*(2-j)
        cuts = np.linspace(-w*.5,w*.5,8+j%2)
        cuts[1:-1] += rng.uniform(-.32,.32,len(cuts)-2)
        for k,(left,right) in enumerate(zip(cuts,cuts[1:])):
            out = offset+rng.uniform(.0,.113)
            depth = w/2-mid*.05+out
            # A broken arris at each end. Map the exposed face by distance.
            t = np.linspace(0,1,11)
            x = left+.01+(right-left-.02)*t
            chip = rng.uniform(.013,.041,len(t))
            chip[[0,-1]] += .062
            chip[rng.integers(1,10)] += rng.uniform(.03,.094)
            foot = mid-.218+.018*np.cos(t*7+seed)
            head = mid+.23-.21*chip
            y = -depth+.036*t+.017*np.sin(t*9+k)
            p = np.stack([np.c_[x,y+out+.10,foot],np.c_[x,y+.042,foot],
                          np.c_[x,y,foot+chip],np.c_[x,y+.012,head-chip],
                          np.c_[x,y+chip,head],np.c_[x,y+out+.11,head]])
            u = p[...,0]/3.+seed*.17
            v = np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=2),0)
            v = np.vstack([np.zeros_like(x),v])
            uv = np.stack([u,.24+(p[2,:,2]+v-v[2])/3.],2)
            stain = np.array([[.28,.48,.26],[.61,.78,.52],[.82,.73,.59]])[j]
            m.grid(LITTORAL,p,uv,rng.uniform(.71,1.07,(6,len(t),1))*np.ones_like(p))
            for end in (0,-1):
                face = p[:,end]
                m.poly(BRINE,face[::-1] if end==-1 else face,None,stain*.62)
            if j==1:
                # A chalk tide tracing with a living dark edge. Deliberate
                # gaps at each joint, and no projection onto the arch above.
                a = np.linspace(0,1,22)
                xs = np.interp(a,t,x)
                ys = np.interp(a,t,y)
                h = mid+.083*np.sin(k*4+seed)+.052*np.sin(a*6+seed+k)+rng.uniform(-.018,.019,len(a))
                live = np.clip(.52+.61*np.cos(a*12+seed*j+k)+rng.uniform(-.32,.32,len(a)),0,1)
                ys += .071*(1-live)
                ys[[0,-1]] += .065
                lip = np.stack([np.c_[xs,ys+.037,h-.14],
                                np.c_[xs,ys-.012,h-.061],
                                np.c_[xs,ys-.019,h],
                                np.c_[xs,ys+.048,h+.07]])
                colour = np.array([[.23,.41,.16],[.38,.53,.27],[.98,1.,.78],[.74,.69,.53]])
                m.grid(ASH,lip,lip[...,[0,2]]*.64,colour[:,None,:]*rng.uniform(.46,1.21,(4,len(a),1)))
                for q in np.where(live>.55)[0][::2]:
                    root = lip[2,q]
                    angle = np.linspace(0,math.tau,7)
                    r = rng.uniform(.006,.019)
                    spot = root+[rng.uniform(-.022,.022),0,rng.uniform(-.062,.038)]
                    ring = np.c_[np.cos(angle),angle*0,np.sin(angle)]*r
                    shape = spot+np.stack([ring+[0,.031,0],.63*ring-[0,.008,0],.21*ring-[0,.013,0]])
                    m.grid(ASH,shape,shape[...,[0,2]],rng.uniform(.53,.93),False)
            if j==2 and k%3==seed%3:
                for point in p[4,3:8]:
                    green._leaf(m,point,rng.uniform(-.8,.8),rng.uniform(.27,.68),.13,rng)
    return m


def bank(seed):
    """Split shelves in the line of the old quarry, roots in the clefts."""
    import vs_green as green
    from vs_stock import BRINE
    m = Mesh()
    rng = rand(("quarry",seed))
    for i in range(3):
        x = -.96+.88*i
        h = rng.uniform(.17,.82)
        a = np.linspace(0,math.tau,12)
        radial = np.c_[np.cos(a),np.sin(a),a*0]*[rng.uniform(.61,1.23),rng.uniform(.91,1.72),0]
        radial *= np.array([rng.uniform(.69,1.21) for _ in a])[:,None]
        radial[-1] = radial[0]
        centre = [x,rng.uniform(-.52,.04),0.]
        ring = np.stack([radial*1.39-[0.,.67,2.2],radial*1.14-[0.,.32,.33],
                         radial*.87+[0.,.061,h-.14],radial*.58+[.14,.19,h]])
        ring[...,2] += rng.uniform(-.41,.38)*radial[:,0]+.29*radial[:,1]
        ring += centre
        u = np.r_[0,np.cumsum(np.linalg.norm(np.diff(radial,axis=0),axis=1))]
        m.grid(BRINE,ring,np.stack([np.broadcast_to(u,ring.shape[:2]),ring[...,2]],2)/2.,
               np.broadcast_to(np.array([.28,.52,.71,.84])[:,None,None],ring.shape),False)
        m.poly(BRINE,ring[-1,:-1],None,.83)
        m.hull(ring[:,:-1].reshape(-1,3))
        for j in range(7):
            green._leaf(m,ring[-1,7]+[0,0,-.03],rng.uniform(-1.57,1.57),
                        rng.uniform(.47,1.06),.17,rng)
    return m


def sea_arch(length,seed):
    """The raised procession crosses on the backs of separate arch stones."""
    import vs_tower as tower
    from vs_stock import BRINE, Z
    m = tower.span(length,2.02,seed=seed)
    rng = np.random.default_rng(seed+943)
    # Keep the springing line of the load bearing mesh, inset the joints
    # and carry the keystone all the way up to the deck.
    x = np.linspace(0,length,round(length/.7)+1)
    h = -.42-5*(1-np.sqrt(np.maximum(0,1-abs(x*2/length-1)**2.3)))
    for sign in (-1,1):
        for i in range(1,len(x)-2):
            a,b = x[i:i+2]
            high = -.055 if i!=len(x)//2-1 else -.012
            lo = np.interp([a+.009,b-.009],x,h)+.075
            y = sign*1.139
            front = np.array([[a+.009,y,lo[0]],[b-.009,y,lo[1]],
                              [b-.018,y,high],[a+.018,y,high]])
            if sign>0:
                front = front[::-1]
            centre = front.mean(0)
            bevel = centre+(front-centre)*rng.uniform(.85,.94)
            bevel[:,1] += sign*rng.uniform(.022,.063)
            back = front-[0.,sign*.15,0.]
            loop = np.stack([back,front,bevel])[:,[0,1,2,3,0]]
            u = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(loop[1],axis=0),axis=1))]
            uv = np.stack(np.broadcast_arrays(u[None,:],np.array([0,.15,.21])[:,None]),2)
            m.grid(BRINE,loop,uv*.5,rng.uniform(.54,.92))
            m.poly(BRINE,bevel,bevel[:,[0,2]]*.5,rng.uniform(.61,1.09))
            if i%3==1:
                craft.turned(m,centre+.071*Z*np.sign(high-centre[2]),(0,sign,0),
                             [(.017,.122),(.081,.108),(.089,.082),(.11,.047)],
                             BRZ,"plate",10,1.16)
        for j in range(3):
            block(m,(length-.45,sign*1.25,-.44-.36*j),
                  (1.58-j*.29,.57,.37),rand(seed+32+j),mat=BRINE)
    return m


def returns(w,level,seed):
    """Mottled sloping toes over the square backing of the tower's corner."""
    from vs_stock import BRINE, ASH, Z
    from vs_scarp import _moss
    rng = np.random.default_rng(seed)
    m = Mesh()
    half = w*.5-.32
    # Each face of the buttress is three metres across. Its outboard
    # end is wrapped back to the adjoining face at right angles.
    for j in range(level+1):
        step = 1.88*j
        near = half-.05*step
        depth = near+.4+.89*(2.15-1.84*j/(level*2+2))
        for hand in range(2):
            origin = np.array([near+.13,-depth,step])
            axis = np.array([-1.,0.,0.]) if not hand else np.array([0.,1.,0.])
            n = np.array([0.,-1.,0.]) if not hand else np.array([1.,0.,0.])
            size = 3.12 if not hand else min(2.51,depth-near+.12)
            for i in range(3):
                length = size/3.
                u,v = np.meshgrid(np.linspace(0.,1.,13),np.linspace(0,1,9))
                along = (i+u)*length
                z = -.46+v*1.12 if not j else -1.13+1.74*v
                # An inset foot, chipped edges and a lip left by the tool.
                h = .16-.15*v+.066*np.sin(12*v)+rng.uniform(-.026,.028,u.shape)
                h -= .121*((2*u-1)**8+(2*v-1)**10)
                h[:,[0,-1]] -= .127
                h[[0,-1]] -= .14
                p = origin+axis*along[...,None]+z[...,None]*Z+h[...,None]*n
                damp = np.clip(.85-(z+step)*.8+.21*np.sin(11*along+seed),0,1)
                tint = (1.-damp[...,None]*[.38,.21,.34])*rng.uniform(.59,1.08)
                if j<2:
                    # Carry the lichen over the bevel to the bed, measuring
                    # the actual slope and each curved return in metres.
                    rise = np.cumsum(np.linalg.norm(np.diff(p,axis=0,prepend=p[:1]),axis=2),axis=0)
                    run = np.cumsum(np.linalg.norm(np.diff(p,axis=1,prepend=p[:,:1]),axis=2),axis=1)
                    offset = .13*np.sin(along*8+seed)+.052*np.sin(13*v+2*i)
                    v0 = .24+((.13 if j==0 else 1.44)+rise-rise[4]+offset)/3.
                    uv = np.stack([run/3.+seed*.17+i*.37,v0],2)
                    m.grid(LITTORAL,p,uv,tint,flip=not hand)
                else:
                    m.grid(BRINE,p,np.stack([along,z],2)*.66,tint,flip=not hand)
                if j:
                    continue
                # Each dark tuft is rooted in a joint, never a hovering plane.
                for k in rng.choice([2,4,6,9],rng.integers(1,4),replace=False):
                    _moss(m,rng,p[6,k],n,rng.uniform(.19,.47),rng.uniform(.17,.38))
                for k in range(6):
                    centre = p[rng.integers(4,8),rng.integers(1,12)]
                    angle = np.linspace(0,math.tau,8)
                    r = rng.uniform(.01,.041)*rng.uniform(.51,1.13,(8,1))
                    r[-1] = r[0]
                    disk = r*(np.cos(angle[:,None])*np.cross(Z,n)+np.sin(angle[:,None])*Z)
                    crust = centre+np.stack([disk-.077*n,.61*disk+.013*n,.12*disk+.024*n])
                    m.grid(ASH,crust,np.stack([crust@axis,crust[...,2]],2),
                           rng.uniform(.61,1.12)*np.array([.96,.98,.78]),False)
    return m


def catcher_gate():
    """Torn reveal of the old net house, with the springer left in its wall."""
    import vs_green as green
    import vs_wall as wall
    from vs_scarp import _tangle, _moss
    from vs_stock import BRINE
    m = wall.run(7.4,3.6,"broken",gate=(4,2.2,2.8),seed=24,whole=.28,coping=True)
    rng = np.random.default_rng(211)
    out = np.array([0.,-1.,0.])
    for i,(x,h) in enumerate(((1.02,3.42),(2.27,3.42),(3.37,3.55),(5.15,3.55),(6.45,1.86))):
        start = np.array([x,-.031,h+.17])
        if i in (0,1,4):
            block(m,(x,.36,h+.14),(.63,.81,.26),rand(i),mat=BRINE,yaw=.13*i)
        _moss(m,rng,start,out,.62,.37)
        _tangle(m,rng,start,out,rng.uniform(.69,1.42),.93)
        m.add(green.fringe(.57,.51,12+i),start)
    for x,high in ((.85,3.42),(2.29,3.42),(5.78,2.41),(6.67,1.42)):
        for j in range(int(high/.42)):
            z = j*.42
            w = rng.uniform(.42,.84)
            c = np.array([x,.018*z-.082,z+.32])
            block(m,(x,.018*z+.072,z), (w,.34,.42),rand(j+68),
                  mat=BRINE,yaw=rng.uniform(-.064,.064),solid=False)
            if j%3==1:
                _moss(m,rng,c,out,w*.84,.23)
    return m
