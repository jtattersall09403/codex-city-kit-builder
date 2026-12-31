"""Bala Karag. Scoured tower footings and the fishermen's broken approach."""
import math
import numpy as np
from vs_stock import PLANK, BRZ, craft, Mesh, WALL, FLOOR, TRIM, ROPE, block, rand, tube, curve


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
        block(m,(x,y,-.38),(.71,1.19,R.uniform(.44,.64)),R,mat=WALL,
              yaw=R.uniform(-.11,.11),tilt=0)
        if i%4==0:
            for j in range(R.randrange(1,4)):
                block(m,(x,y+.086*j,.136+.26*j),(.61,.69,.27),R,
                      yaw=R.uniform(-.17,.16),tilt=0)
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


def wrack(seed=61):
    """Pale clumps fixed to the pier stones, orange above the tide mark."""
    from vs_tide import bloom, crust
    from vs_stock import ASH
    rng=np.random.default_rng(seed)
    m=Mesh()
    # A detached end of the outer row of quay piers. Its crawl of weed
    # follows each joint around the corner, submerged at one shoulder.
    for j in range(5):
        base=-1.1+j*.41
        block(m,(0.,0.,base),(.92,.92,.416),rand(seed+j),mat=WALL,tilt=0.)
    for j in range(4):
        a=math.pi/2*j
        n=np.array([math.cos(a),math.sin(a),0])
        t=np.cross([0.,0.,1.],n)
        u=np.linspace(-.438,.438,31)
        z=.29+.084*np.sin(7*u+j)+.052*np.sin(21*u+seed)+rng.uniform(-.035,.035,len(u))
        line=.46*n+u[:,None]*t+z[:,None]*[0.,0.,1.]
        crust(m,line,n,rand(seed+23+j),.26,True)
        bloom(m,line[::5],n,seed+j,.083)
        for k in rng.choice(len(u),6,replace=False):
            root=line[k]+[0.,0.,.36]
            angle=np.linspace(0.,math.tau,10)
            edge=(np.sin(angle)[:,None]*[0.,0.,1.]+np.cos(angle)[:,None]*t)
            radius=rng.uniform(.018,.072)*rng.uniform(.75,1.25,(10,1))
            radius[-1]=radius[0]
            p=np.stack([root+radius*edge-n*.024,root+radius*edge*.81+n*.021,
                        root+radius*edge*.16+n*.027])
            m.grid(ASH,p,np.stack([p@t,p[...,2]],2),
                   np.broadcast_to(np.array([[.52,.29,.09],[1.32,.78,.17],[.87,.41,.08]])[:,None,:],p.shape))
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
