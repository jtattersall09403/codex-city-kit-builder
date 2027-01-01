"""The Vandrels' dry room. Fittings are part of the house, loose goods remain independent."""
import math
import numpy as np
from vs_stock import (Mesh, Z, ASH, CLOTH, DYES, ROPE, METAL, BRZ, DARK, WOOD, craft,
                      tube, unit)


def seams(r,h,wall=1.1,n=14):
    """One bent hoop bound to the skin, in local +y. Strap ends turn onto the spar."""
    m=Mesh()
    a=np.linspace(0,math.pi/2,10)
    spar=np.stack((a*0,np.maximum(.36,r/math.cos(math.pi/n)*np.cos(a)**.8)-.043*np.cos(a),
                   wall+(h-.043)*np.sin(a)),1)
    for j in range(8):
        p,q=spar[j:j+2]
        along=unit(q-p)
        out=np.cross(along,[1.,0.,0.])
        radius=.108-.042*j/9
        t=np.linspace(.04,.96,13)[:,None]
        # Diagonal sinew stitches are caught beneath the longitudinal welt.
        for side in (-1,1):
            path=p+t*(q-p)+[side*.064,0,0]-out*radius*.78
            tube(m,ROPE.mat,path,.009,4,(1.38,.96,.57))
        for k,u in enumerate(np.linspace(.12,.88,5)):
            c=p+u*(q-p)
            direction=(-1)**k
            path=[c+[s*.094,0,0]+along*(s*.037*direction)-out*radius*(1.025-.57*s*s)
                  for s in (-1,-.55,0,.55,1)]
            tube(m,ROPE.mat,path,.011,4,(1.51,1.15,.79))
        if j in (1,3,6):
            for shift in (-.09,.09):
                craft.turned(m,p+shift*along,along,[(-.017,radius),(.0,radius+.023),(.018,radius)],
                             BRZ,"strap",12,1.3,cap=False)
    return m


def tester(seed,wide=1.15,high=1.97):
    """A low hood above the head of a bed, carried on two pegs and a bent ash bow."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for side in (-1,1):
        x=side*wide*.5
        craft.turned(m,(x,.95,0),Z,[(0,.079),(.18,.081),(.21,.051),(.82,.047),
                     (.89,.065),(.92,.052),(high,.055),(high+.13,.031)],DARK,"beam0",9)
        for level in (.16,.84,high-.084):
            craft.turned(m,(x,.95,level),Z,[(0,.075),(.016,.081),(.048,.078),(.068,.061)],
                         BRZ,"strap",10,1.27)
        craft.member(m,(x,.95,high-.32),(x,.46,high-.041),.05,.045,WOOD,"beam0",arris=.005)
        craft.member(m,(x,1.012,high),(x,.25,high),.071,.077,DARK,"beam0",arris=.011)
    u=np.linspace(-1,1,33)
    for y in (.283,.947):
        tube(m,WOOD.mat,np.c_[u*wide/2,u*0+y,high+.146*(1-u*u)],.039,7,.75)
    u,v=np.meshgrid(u,np.linspace(0,1,19))
    x=u*wide*.5
    y=.953-.67*v
    z=high+.146*(1-u*u)+.026-.076*np.sin(v*math.pi)+.012*np.cos(31*u+v)
    uv=np.stack([.483+.45*u,DYES.v("red",.06+.44*v)],2)
    tint=(.63+.08*np.sin(u*17+v*4)+.05*rng.random(u.shape))[...,None]*[1.,.76,.71]
    p=np.stack((x,y,z),2)
    m.grid(CLOTH,p,uv,tint)
    m.grid(CLOTH,p+.004*Z,uv,tint,flip=True)
    u,v=np.meshgrid(u[0],np.linspace(0,1,13))
    fold=np.sin(31*u+1.14*np.sin(v*5+3*u))
    y=.266-.031*v*(1+fold)
    z=high+.146*(1-u*u)+.026-v*(.18+.05*np.sin(11*u+seed)+.029*fold)
    curtain=np.stack([u*wide*.5,y,z],2)
    uv=np.stack([.201+.19*u,DYES.v("red",.32+.19*v)],2)
    m.grid(CLOTH,curtain,uv,(.77+.2*fold-.19*v)[...,None]*[1.,.84,.75],flip=True)
    tube(m,METAL,curtain[-1],.006,4,1.1)
    for i,a in enumerate(curtain[-1]):
        b=a+[.019*math.sin(i),-.012,-rng.uniform(.038,.111)]
        tube(m,ROPE.mat,[a,(a+b)*.5+[.004,-.01,0],b],[.006,.005,.002],4,(1.51,.96,.51))
    return m


def rim(width,depth):
    """Braided rushes pinned around a replaceable centre mat."""
    m=Mesh()
    for side in (-1,1):
        for w,d,turn in ((width,depth,0),(depth,width,1)):
            t=np.linspace(-.5,.5,49)
            s=t*(w+.003)
            for i in range(3):
                phase=t*math.tau*10+i*math.tau/3
                v=side*(d/2+.031+.014*np.cos(phase))
                p=np.c_[s,v,.028+.006*np.sin(phase)]
                if turn:
                    p=p[:,[1,0,2]]
                tube(m,ASH,p,.014,6,[(1.42,.92,.49),(.76,.36,.23),(1.25,.74,.48)][i])
            for k in range(0,49,8):
                a=p[k]
                craft.turned(m,a-Z*.019,Z,[(0,.011),(.029,.017),(.033,.008)],BRZ,"plate",5)
    return m


def tripod():
    """Three ash-dark iron legs braced against the stone bowl. Leave the cooking station open."""
    m=Mesh()
    for i in range(3):
        angle=math.tau*i/3+math.pi*.5
        n=np.array([math.cos(angle),math.sin(angle),0])
        c=n*.698+Z*.52
        tip=n*.037+Z*1.76
        axis=unit(tip-c)
        craft.turned(m,c,axis,[(0,.048),(.132,.049),(.173,.032),(1.27,.024),(1.48,.046),(1.54,.018)],
                     BRZ,"bar",10,.62)
        for length in (.086,.17,1.25,1.39):
            craft.turned(m,c+length*axis,axis,[(0,.047),(.014,.057),(.036,.051)],BRZ,"plate",10,1.28)
    craft.turned(m,Z*1.73,Z,[(0,.065),(.056,.096),(.105,.095),(.143,.038)],BRZ,"plate",11)
    craft.chain(m,[(.052,.047,1.75),(.082,.047,1.345)],BRZ,"bar",link=.088,bar=.009)
    return m


def clinker(seed=72):
    """Coal chips embedded in the hearth lining around the live centre."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for i in range(126):
        a=rng.uniform(0,math.tau)
        c=rng.uniform(.286,.495)*np.array([math.cos(a),math.sin(a),0])+Z*.426
        b=np.linspace(0,math.tau,7)+a
        extent=rng.uniform(.024,.079)
        ring=extent*np.stack([np.cos(b),.77*np.sin(b),b*0],1)
        volume=np.stack([ring-.011*Z,ring*.9+Z*.51*extent,ring*.21+Z*extent])+c
        m.grid(ASH,volume,volume[...,:2]*3.,rng.uniform(.09,.49),False)
    return m


def backcloth(seed):
    """A gathered head cloth keeps condensation off the pillow."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    u,v=np.meshgrid(np.linspace(-.5,.5,48),np.linspace(0,1,28))
    crease=np.sin(35*u+.71*np.cos(v*6+seed))+ .39*np.cos(69*u+4*v)
    x=1.09*u+.021*v*np.sin(28*u+seed)
    y=.959+.059*v-.044*crease
    z=1.971+.132*(1-4*u*u)-v*(1.01+.13*(1-4*u*u)+.054*np.sin(u*12+seed))
    p=np.stack((x,y,z),2)
    uv=np.stack((u+.5,DYES.v("red",.04+.496*v)),2)
    tint=(.56+.116*crease+.07*rng.random(v.shape))[...,None]*[1.,.76,.92]
    m.grid(CLOTH,p,uv,tint,flip=True)
    for edge in (p[:,-1],p[:,0],p[-1]):
        tube(m,ROPE.mat,edge,.009,5,(1.48,.91,.52))
    for i in range(0,48,4):
        x,y,z=p[0,i]
        tube(m,ROPE.mat,[p[1,i],[x,y-.03,z+.057],[x,1.012,z+.055],[x,1.018,z-.063],p[1,i]],.009,5,1.34)
    for a in p[-1]:
        tube(m,ROPE.mat,[a,a+[0,-.009,-.031],a+[.011,0,-rng.uniform(.042,.093)]],.004,4,1.27)
    return m


def warping_rack(w=1.72):
    """Rolls of dyed warp rest on a separate frame above the working loom."""
    m=Mesh()
    for s in (-1,1):
        x=s*.5*w
        craft.turned(m,(x,0,0),Z,[(0,.081),(.16,.081),(.19,.052),(1.91,.046),
                     (2.08,.071),(2.38,.056),(2.44,.078),(2.52,.029)],DARK,"beam0",9)
        for z in (1.06,2.19,2.35):
            craft.turned(m,(x,0,z),Z,[(0,.081),(.022,.09),(.048,.08)],BRZ,"plate",10)
    axis=np.array([1.,0,0])
    craft.turned(m,(-w*.5-.17,0,2.29),axis,[(0,.027),(.05,.048),(w+.26,.049),(w+.32,.029)],WOOD,"board0",12)
    for i in range(7):
        x=-.669+i*.222
        c=np.array([x,0,2.29])
        craft.turned(m,c,axis,[(-.103,.116),(-.092,.129),(-.086,.069),(.086,.069),
                     (.094,.129),(.103,.116)],BRZ,"plate",12,.93)
        t=np.linspace(0,math.tau*7,69)
        p=c+np.stack([np.linspace(-.076,.076,len(t)),.089*np.cos(t),.089*np.sin(t)],1)
        tube(m,ASH,p,.014,6,[(1.36,.65,.42),(1.31,1.06,.67),(.56,.92,.87)][i%3])
    return m


def hook():
    """S-hook suspended above the measured cooking station."""
    m=Mesh()
    # Two closed links in different planes share a turned pin.
    a=np.linspace(0,math.tau,25)
    for z,side in ((1.357,False),(1.275,True)):
        loop=np.c_[.051*np.cos(a),0*a,z+.073*np.sin(a)]
        tube(m,METAL,(loop[:,[1,0,2]] if side else loop)+[.082,.047,0],.013,7,1.16)
    arc=np.linspace(0,math.pi,33)
    bail=np.c_[.274*np.cos(arc),0*arc,1.097+.164*np.sin(arc)]
    bail[:,1]=.053*np.sin(arc)
    tube(m,METAL,bail,.022,8,1.47)
    tube(m,METAL,bail*[1,-1,1],.022,8,1.47)
    for j in (12,20):
        craft.turned(m,bail[j]+[0,.024,0],(0,-1,0),
                     [(0,.023),(.148,.023),(.158,.033)],BRZ,"strap",8)
    # The pot stands on a wrought grate above the fuel. Keep the
    # lifting chain behind the centre of that bearing surface.
    for y in (-.181,0.,.181):
        craft.member(m,(-.717,y,.568),(.717,y,.568),.039,.044,BRZ,"bar",arris=.005)
    for x in (-.205,.205):
        craft.member(m,(x,-.66,.567),(x,.66,.567),.043,.041,BRZ,"bar",arris=.006)
    for side in (-1,1):
        craft.turned(m,[side*.173,0,1.095],[side,0,0],
                     [(0,.037),(.104,.041),(.122,.052),(.137,.034)],BRZ,"plate",10)
    # Rolled lip of the fire pan and short pitched stitches of bronze.
    t=np.linspace(0,math.tau,49)
    for r,z in ((.692,.577),(.736,.563)):
        tube(m,METAL,np.c_[r*np.cos(t),r*np.sin(t),0*t+z],.016,6,1.41)
    for i in range(36):
        a=math.tau*i/36
        n=np.array([math.cos(a),math.sin(a),0.])
        craft.turned(m,n*.69+Z*.567,Z,[(0,.019),(.032,.023),(.039,.013)],BRZ,"plate",6,1.17)
    return m


def rice_band():
    """Low relief in bronze between the two rings of the fire pan."""
    m=Mesh()
    for i in range(12):
        t=np.linspace(0,1,16)
        a=(t+i)*math.pi/6
        for side in (-1,1):
            wave=np.sin(t*math.pi)*side
            r=.655+.056*wave
            p=np.stack([r*np.cos(a),r*np.sin(a),.489+.052*wave],1)
            tube(m,METAL,p,.012,5,1.29)
        a=(i+.5)*math.pi/6
        radial=np.array([math.cos(a),math.sin(a),0])
        craft.turned(m,radial*.606+.487*Z,radial,
                     [(0,.034),(.072,.033),(.087,.024),(.095,.01)],BRZ,"plate",9,1.28)
    return m


def hem(r,h,wall,level,n=14,*,gather=None):
    """Rolled overlap pulled to the hoops. Local +y, centred on the panel."""
    m=Mesh()
    angle=math.pi/n
    u=math.pi*level/18
    t=np.linspace(-angle,angle,41)
    radial=np.stack([np.sin(t),np.cos(t),t*0],1)
    k=np.maximum(.36,r/math.cos(angle)*math.cos(u)**.8)
    # Sit the roll against the inside of the slightly slack hide.
    line=radial*(k-.065-.116*math.sin(2*u)*np.cos(t*n/2))[:,None]
    line[:,2]=wall+h*math.sin(u)-.036-.018*np.cos(t*n/2)
    if gather is not None:
        rng=np.random.default_rng(gather+13*level)
        droop=(.5+.5*np.cos(t*n))*rng.uniform(.034,.092)
        line[:,2]-=droop*(1+.44*np.sin(41*t+gather))
        line-=radial*droop[:,None]*.46
    # Turn the thick, puckered overlap back into both skins. Carry
    # the return past the fullest possible sag, including the rib ends.
    v=np.linspace(-1,1,7)[:,None]
    fold=.014*np.cos(20*n*t)[None,:]*(1-v*v)
    lip=line[None]+(.147*v*v+fold)[...,None]*radial[None]+(.035+.116*v)[...,None]*Z
    if gather is not None:
        lip+=radial[None]*(.103*v*v)[...,None]
        for j in rng.choice(np.arange(3,37,2),4,replace=False):
            a=np.linspace(0.,1.,12)
            tail=line[j]+np.c_[.019*np.sin(8*a),-.071*np.sin(4*a),-a*rng.uniform(.128,.326)]
            tube(m,ASH,tail,.009-.006*a,4,(1.23,.82,.42))
    uv=np.stack(np.broadcast_arrays((t/angle+1)*.41,DYES.v("hide",.42+.15*v)),2)
    m.grid(CLOTH,lip,uv,(.77+fold*8)[...,None]*[1.19,.94,.72],flip=True)
    m.grid(CLOTH,lip+.002*radial[None],uv,.76)
    tube(m,ASH,line,.021,6,(.72,.53,.34))
    tube(m,ASH,line+Z*.061,.011,5,(1.06,.86,.61))
    for j,p in enumerate(line[1::2]):
        f=radial[1+2*j]
        across=np.cross(f,Z)
        for side in (-1,1):
            t=np.linspace(-1,1,6)[:,None]
            path=p+(.032+.079*t)*Z+(.022*t*side)*across+(.155*t*t-.034)*f
            tube(m,ASH,path,.007,4,(1.38,.93,.53) if j%5 else (.81,.47,.38))
    return m


def warp():
    """Tension cords leaving the seven supply reels behind the loom."""
    m=Mesh()
    for i in range(7):
        x=-.669+i*.222
        for j in range(5):
            t=np.linspace(0.,1.,11)
            x0=x+.025*(j-2)
            path=np.c_[x0*(1-.13*t),-.091-.127*t-.033*np.sin(t*math.pi),2.298-.384*t]
            tube(m,ROPE.mat,path,.004,4,[(1.54,.68,.42),(1.25,1.04,.66),(.59,.97,.87)][i%3])
    # Pin the lower ends into a comb mortised into both posts.
    craft.member(m,(-.86,-.22,1.915),(.86,-.22,1.915),.058,.057,DARK,"beam0",arris=.007)
    for side in (-1,1):
        craft.member(m,(side*.86,0,1.915),(side*.86,-.22,1.915),.065,.059,WOOD,"beam0",arris=.008)
    return m


def hoops(r,h):
    """Wide chased copper bands on the fourteen flats of a jelly vat."""
    m=Mesh()
    for j in range(14):
        a=j*math.tau/14
        b=(j+1)*math.tau/14
        p=np.array([math.cos(a),math.sin(a),0])
        q=np.array([math.cos(b),math.sin(b),0])
        n=unit(p+q)
        x=r*1.06
        craft.member(m,p*x+h*Z,q*x+h*Z,r*.089,.036,WOOD,"beam1",arris=.009,seed=j)
        # Each stave meets the next in a dark, rounded bead.
        tube(m,DARK.mat,[r*p,r*1.1*p+h*Z],.011,5,.51)
        for z in (.16,.72*h):
            s=r*(1+.1*z/h)+.008
            start=s*p+z*Z
            stop=s*q+z*Z
            craft.member(m,start,stop,.033,.091,BRZ,"strap",arris=.009,seed=j)
            for u in (.15,.85):
                c=start+(stop-start)*u
                craft.turned(m,c,n,[(0,.029),(.024,.026),(.032,.016)],BRZ,"plate",7,1.41)
    return m


def vat_ropes(r,h):
    """Two doubled hauling loops through pinned bronze eyes in the top hoop."""
    m=Mesh()
    for k in (0,7):
        ends=[]
        for j in (k-2,k):
            t=(j+.5)*math.tau/14
            n=np.array([math.cos(t),math.sin(t),0])
            c=r*1.072*math.cos(math.pi/14)*n+Z*h*.72
            craft.turned(m,c,n,[(0,.061),(.055,.059),(.072,.036)],BRZ,"plate",10)
            a=np.linspace(0,math.tau,18)
            p=c+.094*n+.061*(np.cos(a)[:,None]*n+np.sin(a)[:,None]*Z)
            tube(m,METAL,p,.014,6,1.24)
            ends.append(c+.095*n-.04*Z)
        for j in range(2):
            t=np.linspace(0,1,22)[:,None]
            sag=np.sin(t*math.pi)
            path=ends[0]*(1-t)+ends[1]*t+sag*((.126+.033*j)*unit((ends[0]+ends[1])*[1,1,0])-(.33+.067*j)*Z)
            craft.rope(m,path,.023,ROPE,sides=5,tail=False)
    return m


def spill(r,h,seed):
    """Lime splashes along stave joints, then thinner streaks on the paving."""
    from vs_tide import bloom
    m=Mesh()
    rng=np.random.default_rng(seed)
    for i in range(14):
        a=(i+.5)*math.tau/14
        n=np.array([math.cos(a),math.sin(a),0])
        u=np.cross(Z,n)
        p=r*math.cos(math.pi/14)*n
        if rng.random()>.27:
            line=p+np.linspace(-.139,.139,5)[:,None]*u+Z*.044
            bloom(m,line,n,seed*14+i,.027)
        radius=rng.uniform(.032,.18)
        a=np.linspace(0,math.tau,19)
        edge=np.c_[np.cos(a),np.sin(a),a*0]*radius*rng.uniform(.45,1.13,(19,1))
        edge[-1]=edge[0]
        c=p+n*.073+Z*.002
        patch=np.stack([c+.01*edge,c+.71*edge+.002*Z,c+edge-.004*Z])
        m.grid(ASH,patch,patch[...,:2]*1.9,(.52,.53,.43),False,flip=True)
    return m


def crystals(r,h,seed):
    """A granular tide around the vat. Windrows form against the stave ends."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    # A continuous chalk ring bonds the separate granular deposits.
    angle,t=np.meshgrid(np.linspace(0,math.tau,181),np.linspace(0,1,7))
    radius=r*(.942+.137*t)+.024*np.sin(14*angle+.7)+.013*np.cos(39*angle)
    z=.056-.081*t**2+.019*np.cos(20*angle)*np.sin(math.pi*t)
    p=np.stack([radius*np.cos(angle),radius*np.sin(angle),z],2)
    m.grid(ASH,p,p[...,:2]*2.,[.82,.76,.64],flip=True)
    for j in range(14):
        a=(j+.5)*math.tau/14
        n=np.array([math.cos(a),math.sin(a),0])
        along=np.cross(Z,n)
        x=r*math.cos(math.pi/14)
        u,t=np.meshgrid(np.linspace(-1,1,15),np.linspace(0,1,8))
        width=r*math.sin(math.pi/14)+.017
        rise=rng.uniform(.027,.075)
        radius=rng.uniform(.103,.247)
        spread=.54+.46*(1-u*u)**.58
        z=rise*(1-t)**1.65*spread+rng.uniform(-.008,.016,t.shape)-.013*t**6+.008*np.sin(u*29+11*t)
        p=(x-.038+t*radius*spread*(1-.37*abs(u)**5))[...,None]*n+u[...,None]*width*along+(z-.1*abs(u)**9)[...,None]*Z
        tone=rng.uniform(.62,1.24,t.shape)[...,None]*[.94,.89,.78]
        m.grid(ASH,p,p[...,:2]*1.5,tone,flip=True)
        # Small masses project from the actual sloping plank face.
        # Catch grains around the foot and the lower and upper hoops.
        for level in (.072,.16,.72*h):
            count=84
            v=rng.uniform(-width*.94,width*.94,(count,1))
            # Crystallisation collects along the wet undersides of the
            # bands and trails down the few joints where liquor escapes.
            z=level+rng.normal(-.026,.028,(count,1))
            if level==.072:
                z[:36]=rng.uniform(.052,.34,(36,1))
                v[:36]=width*.74*(-1)**j+rng.normal(0,.015,(36,1))
                z[36:]=rng.uniform(.036,.091,(count-36,1))
            radius=x*(1+.1*z/h)
            cover=np.where(abs(z-.16)<.044,.024,np.where(abs(z-.72*h)<.044,.024,.001))
            foot=(radius+cover)*n+z*Z+v*along
            size=rng.uniform(.004,.019,(count,1))
            theta=np.arange(4)*math.pi/2+rng.uniform(0.,1.7,(count,1))
            chips=(np.cos(theta)[...,None]*along+np.sin(theta)[...,None]*Z)
            base=foot[:,None]+size[...,None]*chips-.011*n
            tip=np.broadcast_to((foot+n*size*.83)[:,None],base.shape)
            tri=np.stack([base,np.roll(base,-1,1),tip],2)
            tone=rng.uniform(.9,1.67,(count,1,1,1))*[.99,.96,.79]
            m.tris(ASH,tri,tri[...,:2]*3.,np.broadcast_to(tone,tri.shape))
        a=rng.uniform(-width,width,(61,1))
        b=rng.exponential(.074,(61,1))
        p=n*(x+.023+b)+a*along
        theta=np.arange(5)*math.tau/5+rng.uniform(0.,1.,a.shape)
        s=rng.uniform(.003,.016,a.shape)
        base=p[:,None]+s[...,None]*np.stack([np.cos(theta),np.sin(theta),theta*0-.17],2)
        # The crushed grains lie at different angles on the flags.
        top=p+s*(rng.uniform(.22,.89,a.shape)*Z+rng.uniform(-.69,.69,a.shape)*along)
        tip=np.broadcast_to(top[:,None],base.shape)
        tri=np.stack([base,np.roll(base,-1,1),tip],2)
        m.tris(ASH,tri,tri[...,:2]*1.8,np.broadcast_to(rng.uniform(.57,1.38,(len(p),1,1,1)),tri.shape))
    return m


def stave_tops(r,h,seed):
    """Individual lip pieces with a swollen outside corner and a dark soaked inner rim."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j in range(14):
        a=j*math.tau/14
        n=np.array([math.cos(a),math.sin(a),0])
        b=a+math.tau/14
        d=np.array([math.cos(b),math.sin(b),0])
        p=r*1.064*n+h*Z
        q=r*1.064*d+h*Z
        for k in range(3):
            t=k/3
            off=rng.uniform(.021,.051)
            craft.member(m,p+(t+.005)*(q-p)+off*Z,p+(t+.329)*(q-p)+off*Z,
                         .081,.069,WOOD,"board2",arris=.012,seed=j+k,col=rng.uniform(.67,1.16))
            c=p+t*(q-p)
            tube(m,DARK.mat,[c-.01*Z,c+.021*Z,c+.032*Z+.022*unit(d+n)],.006,4,.38)
    return m


def draw_edge(length,depth,height):
    """Removable workshop fitting bolted below the lip. The top stays clear for goods."""
    m=Mesh()
    y=-depth*.5
    w=length*.435
    z=height-.072
    craft.member(m,(-w,y,z),(w,y,z),.083,.112,DARK,"beam1",arris=.015)
    # The knife has scored the jaw in short, overlapping strokes.
    rng=np.random.default_rng(43)
    for j in range(57):
        a=rng.normal(0.,w*.34)
        if abs(a)>w-.064:
            continue
        t=np.linspace(-1,1,6)
        v=np.c_[a+rng.uniform(-.044,.032)*t,y-.042+t*0,z+rng.uniform(-.014,.014)+t*.026]
        tube(m,ASH,v,.001+.003*(1-t*t),3,(.91,.63,.36) if j%3 else (.21,.12,.06))
    for side in (-1,1):
        for x in (side*w*.46,side*w*.94):
            craft.member(m,(x,y-.033,z+.037),(x,y-.033,z-.174),.081,.069,BRZ,"strap",arris=.009)
            craft.member(m,(x,y-.033,z-.147),(x,y+.126,z-.147),.066,.054,BRZ,"plate",arris=.007)
            for dh in (-.108,.008):
                craft.turned(m,(x,y-.05,z+dh),(0,-1,0),[(0,.028),(.034,.023),(.049,.012)],BRZ,"plate",8)
        # The abrasion guard is stitched to the rail and buckled at both ends.
        u,t=np.meshgrid(np.linspace(-1,1,26),np.linspace(0,1,13))
        x=w*side*.64+.139*u
        v=y-.064-.037*t*np.sin(11*u+4*t)+.112*t**4
        h=z+.039-.226*t-.049*t*np.cos(5*u+1)
        p=np.stack([x,v,h],2)
        uv=np.stack([.125+.078*u,DYES.v("hide",.06+.81*t)],2)
        m.grid(CLOTH,p,uv,[1.17,.64,.46],back=True)
        tube(m,ROPE.mat,p[-1],.008,4,.69)
        for j in range(1,24,3):
            a,b=p[1,j],p[2,j+1]
            tube(m,ROPE.mat,[a,(a+b)*.5-[0,.015,0],b],.004,4,1.21)
    return m


def smoke_ring():
    """Two hoops hold the spark net at the throat of the farmhouse."""
    m=Mesh()
    a=np.linspace(0,math.tau,49)
    for z,r in ((-.209,.495),(-.164,.531),(-.131,.538),(-.202,.369)):
        tube(m,METAL,np.c_[r*np.cos(a),r*np.sin(a),a*0+z],.023,6,(1.31,.91,.62))
    for i in range(14):
        t=math.pi/2+(2*i+1)*math.pi/14
        n=np.array([math.cos(t),math.sin(t),0])
        c=.516*n-.161*Z
        craft.member(m,c-.144*n,c+.138*n+.064*Z,.139,.074,BRZ,"strap",arris=.011)
        craft.turned(m,c,-Z,[(0,.043),(.062,.049),(.086,.021)],BRZ,"plate",10)
    for j in range(-6,7):
        x=.052*j
        d=math.sqrt(.381**2-x*x)
        for sign in (-1,1):
            line=np.array([[x,-d,-.168],[x,0,-.186],[x,d,-.168]])
            tube(m,METAL,line if sign>0 else line[:,[1,0,2]],.006,4,.53)
    return m


def hung_spools():
    """A row of strong dyed warp ends fixed to the loom's upper tension beam."""
    m=Mesh()
    for j in range(6):
        x=.258*(j-2.5)
        for k in range(6):
            t=np.linspace(0,1,23)
            z=1.916-t*(.43+.082*np.sin(3*j)+.007*k)
            p=np.c_[x+.016*k+.018*np.sin(11*t+j),-.22-.059*np.sin(math.pi*t),z]
            tube(m,ROPE.mat,p,.009,4,[(1.44,.44,.22),(.83,.56,.19),(.65,.87,.69)][j%3])
    return m


def stove_foot():
    """Two courses of broken paving, staggered under the lip of the fire pan."""
    from vs_wall import _spalled
    m=Mesh()
    for j,(r,z) in enumerate(((.617,.001),(.586,.212))):
        for i in range(14):
            a=math.tau*(i+j*.5)/14
            p=r*np.array([math.cos(a),math.sin(a),0.])+Z*z
            _spalled(m,p,(2*r*math.tan(math.pi/14),.228,.218),a+math.pi/2,0.,
                     np.array([.79,.69,.58])*(.94+.11*math.sin(i*4+j)),582+i+j*14)
    return m


def scraping_legs(width,depth,height):
    """A splayed bolt-on trestle takes the pull at the jaw. Keep clear of the worktop."""
    m=Mesh()
    for side in (-1,1):
        x=side*width*.342
        # Tie the jaw directly to the trestle beneath the removable top.
        craft.member(m,(x,-depth*.5,height-.085),(x,-depth*.31,height-.085),
                     .102,.091,WOOD,"beam1",arris=.012)
        for end in (-1,1):
            p=np.array([x*1.09,end*depth*.449,.006])
            q=np.array([x,end*depth*.31,height-.05])
            axis=unit(q-p)
            craft.turned(m,p,axis,[(0,.069),(.033,.081),(.105,.074),(.154,.056),
                         (.21,.054),(height-.18,.046),(height-.106,.077),(height-.036,.073)],
                         DARK,"beam1",10)
            for t in (.063,height-.17):
                craft.turned(m,p+t*axis,axis,[(-.019,.074),(-.013,.081),(.016,.083),(.022,.071)],
                             BRZ,"strap",10)
            a=p+.29*axis
            b=np.array([x*.5,end*depth*.347,height-.096])
            craft.member(m,a,b,.075,.066,WOOD,"beam0",arris=.011)
            craft.bind(m,a,axis,.067,4,ROPE,rope=.012,sides=8)
            craft.turned(m,a+[0,-.074,0],(0.,1.,0.),[(0,.023),(.018,.036),(.026,.029),(.146,.02)],BRZ,"plate",9)
        craft.member(m,(x*1.067,-depth*.387,.198),(x*1.067,depth*.387,.198),
                     .092,.076,WOOD,"beam1",arris=.013)
    craft.member(m,(-width*.38,0,.202),(width*.38,0,.202),.093,.081,DARK,"beam0",arris=.015)
    return m


def thongs(length,depth,height):
    """Lengths of lacing fastened around the scraping rail, with uneven folded ends."""
    m=Mesh()
    rng=np.random.default_rng(471)
    for j in range(9):
        side=(-1)**j
        x=side*(length*.225+.044*(j//2))
        t=np.linspace(0,1,25)
        bow=rng.uniform(.23,.54)*np.sin(math.pi*t)**.81
        spread=.017+.009*np.sin(3*t+j)
        v=np.linspace(-1.,1.,5)[:,None]
        angle=.49+j*.51+1.73*np.sin(math.pi*t)
        X=x+.063*np.sin(t*6+j)+spread*v*np.cos(angle)
        Y=-depth*.5-.024-.145*np.sin(math.pi*t)+spread*v*np.sin(angle)
        H=height-.058-bow-.026*v*v-.029*t
        p=np.stack(np.broadcast_arrays(X,Y,H),2)
        uv=np.stack(np.broadcast_arrays(t*.59,.53+v*.035),2)
        tint=np.array([.81,.42,.19])*rng.uniform(.61,1.19)
        m.grid(ASH,p,uv,tint,back=True)
        m.grid(ASH,p+Z*.002,uv,tint*.73)
        tube(m,ASH,p[0],.004,4,tint*.64)
    return m
