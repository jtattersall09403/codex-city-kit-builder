"""Wet edge of the Vandrels' road, outer ties and rain hoods of the three skins."""
import math
import numpy as np

from vs_stock import (Mesh, Z, WOOD, BRZ, ROPE, DARK, METAL, CLOTH, DYES,
                      craft, tube, unit)
import vs_wall
from vs_overgrowth import _leaf


def _basalt(m,seed):
    # Old causeway blocks have one weathered face each. Keep the
    # mineral line along the wet edge instead of crossing the lid.
    from vs_stock import BRINE,FLOOR
    rng=np.random.default_rng(seed)
    for p,uv,c,n in m.parts.pop(FLOOR):
        x,y,z=p.transpose(2,0,1)
        top=np.abs(n[...,2])>.61
        u=np.where(top,x*.61,2.44*uv[...,0])+rng.random()
        v=np.where(top,.67+.61*(y-y.mean()),.56+.61*z)
        tone=np.clip(.72+z*4.,.47,1.23)+.087*np.cos(27*x-13*y)
        m.tris(BRINE,p,np.stack([u,v],2),c*tone[...,None]*[.87,.92,1.14],n)
    return m


def verge(seed, count=4, pitch=.91):
    """Short run of independently settled kerbstones. Water lies at local -Y."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for i in range(count):
        x=(i+.5)*pitch
        width=rng.uniform(.27,.346)
        height=rng.uniform(.132,.218)
        vs_wall._spalled(m,(x,0,height-.53),(pitch-.034,width,.53),
                         rng.uniform(-.029,.029),rng.uniform(-.14,.14),
                         rng.uniform(.65,1.13),seed*7+i)
        # Salt moss creeps over the kerb only at the open joint.
        from vs_scarp import _moss
        if rng.random()<.71:
            _moss(m,rng,np.array([x-.39,-width*.48,height-.046]),
                  np.array([0.,-1.,0.]),.43,.29)
            _moss(m,rng,np.array([x+.36,width*.49,height-.027]),
                  np.array([0.,1.,0.]),.38,.183)
        if rng.random()<.76:
            for j in range(5):
                root=np.array([x-pitch*.49,rng.uniform(-.136,.036),height-.05])
                _leaf(m,rng,root,rng.uniform(-1.9,1.9),rng.uniform(.21,.44),
                      rng.uniform(.48,1.91),False)
    return _basalt(m,seed)


def taro(seed):
    """A spreading clump rooted in the ditch. The leaf blades droop over the water."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j in range(12):
        a=j*2.4+rng.uniform(-.4,.4)
        d=np.array([math.sin(a),-math.cos(a),0])
        t=np.linspace(0.,1.,7)[:,None]
        rise=rng.uniform(.69,1.35)
        reach=rng.uniform(.23,.62)
        stem=d*(.08+reach*t**1.6)+Z*(rise*t-.24*t**3-.16)
        tube(m,ROPE.mat,stem,.021-.009*t[:,0],5,(.43,.67,.21))
        _leaf(m,rng,stem[-1],a,rng.uniform(.38,.73),rng.uniform(.11,1.07))
    return m


def hood(width=2.56,reach=1.49,seed=61):
    """An oiled cloth tied high over a porch and pitched between two raking poles."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    w=width/2
    for side in (-1,1):
        x=w*side
        a,b=(x,-reach-.21,-.03),(x,-reach+.015,2.57)
        craft.member(m,a,b,.088,.104,DARK,"board2",arris=.008)
        craft.member(m,(x,-reach-.03,1.62),(side*.81,.14,2.63),.064,.071,WOOD,"board2",arris=.006)
        craft.member(m,(side*.87,.16,2.89),(x,-reach-.12,2.47),.092,.096,DARK,"board2",arris=.006)
        for z in (.071,.23,2.42):
            c=np.array(a)+(np.array(b)-a)*(z/2.57)
            craft.bind(m,c,unit(np.subtract(b,a)),.066,4,ROPE,rope=.013,sides=7)
        craft.turned(m,a,Z,[(0.,.116),(.14,.111),(.18,.083)],BRZ,"plate",10)
    craft.member(m,(-w-.1,-reach,2.46),(w+.1,-reach,2.46),.087,.084,WOOD,"board2",arris=.008)
    craft.member(m,(-.96,.03,2.86),(.96,.03,2.86),.083,.116,DARK,"board2",arris=.007)
    u,t=np.meshgrid(np.linspace(-1.,1.,41),np.r_[np.linspace(0,1,19),1.05,1.14])
    v=np.minimum(t,1.)
    fold=np.sin(28*u+3*v)+.46*np.sin(59*u-6*v)
    x=u*(.91+(w-.91)*v)
    y=.041-(reach+.134)*v-.048*fold*(t>1)
    z=2.93-.407*v-.18*np.sin(math.pi*v)*(1-u*u)
    z+=.049*fold*np.sin(math.pi*v)**.6-.064*(1-u*u)*np.sin(3*u+v)**2
    z-=np.maximum(t-1,0)*(1.21+.44*np.cos(13*u)+rng.random(u.shape)*.63)
    p=np.stack([x,y,z],2)
    uv=np.stack([.129+.114*u,DYES.v("hide",.11+.68*t)],2)
    tint=(.86+.18*fold-.21*t)[...,None]*[1.11,.72,.51]
    m.grid(CLOTH,p,uv,tint,back=True,flip=True)
    for edge in (p[:,0],p[:,-1],p[-1]):
        tube(m,ROPE.mat,edge,.016,5,(1.21,.92,.61))
    for j in (0,1,-2,-1):
        q=p[-3,j]
        tube(m,ROPE.mat,[q,q+[0,-.017,-.093],(np.sign(q[0])*w,-reach,2.38)],.014,5)
    return m


def stitches(r,h,wall,seed=0):
    """Wrap one exterior hoop. Local +Y runs from the crown to the foot."""
    m=Mesh()
    a=np.linspace(0,math.pi/2,10)
    spar=np.stack((a*0,np.maximum(.36,r/math.cos(math.pi/14)*np.cos(a)**.8)+.043*np.cos(a),
                   wall+(h+.043)*np.sin(a)),1)
    rng=np.random.default_rng(seed)
    for j in range(8):
        p,q=spar[j:j+2]
        along=unit(q-p)
        out=np.cross(along,[1.,0.,0.])
        rad=.11-.042*j/9
        for k,u in enumerate(np.linspace(.11,.89,6)):
            c=p+u*(q-p)
            s=np.linspace(-1.,1.,6)[:,None]
            path=c+s*[rad*1.07,0,0]+along*s*(-1)**k*.039+out*rad*(1.15-1.43*s*s)
            tube(m,ROPE.mat,path,.012,4,np.array([1.37,.97,.55])*rng.uniform(.74,1.32))
        if j in (1,3,6):
            for shift in (-.093,.093):
                craft.turned(m,p+shift*along,along,[(-.021,rad),(.0,rad+.026),(.019,rad)],
                             BRZ,"strap",12,1.3,cap=False)
    return m


def threshold():
    """Three steps, worn nearly flush with the path."""
    m=Mesh()
    for i in range(3):
        for j in range(3):
            vs_wall._spalled(m,((j-1)*.714,-.177-.344*i,-.049-.035*i),
                             (.701,.331,.183),.008*(1-j),.035*(j-1),1.16-.11*j,511+3*i+j)
    return m


def flags(seed):
    """Replacement stones laid on the worn bed, leaf shoots rooted in open joints."""
    from vs_scarp import _shale
    rng=np.random.default_rng(seed)
    m=Mesh()
    for i in range(3):
        cuts=[-1.395,rng.uniform(-.81,-.24),rng.uniform(.24,.81),1.395]
        for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
            y=(i+.5)*2.72/3
            vs_wall._spalled(m,((a+b)/2,y,rng.uniform(-.139,-.103)),(b-a-.028,.891,.173),
                             rng.uniform(-.012,.012),rng.uniform(-.052,.044),
                             rng.uniform(.69,1.24),seed*11+3*i+j)
            for k in range(5):
                base=np.array([a,y+rng.uniform(-.42,.42),.019])
                _shale(m,rng,base,rng.uniform(.023,.062))
                if k<2 and rng.random()<.54:
                    _leaf(m,rng,base,rng.uniform(-3.,3.),rng.uniform(.086,.182),
                          rng.uniform(.52,1.29),False)
    return _basalt(m,seed)


def plinth_bay(width,seed):
    """Projecting foot course below one straight bay. Flare at the wet bed."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for i in range(2):
        for j in range(2):
            x=(j-.5)*width*.5
            vs_wall._spalled(m,(x,.018,-.14+i*.436),(width*.5-.013,.46-.15*i,.429),
                             0.,0.,rng.uniform(.72,1.18),seed*4+i*2+j)
    for i in range(9):
        x=rng.uniform(-.28,.28)
        _leaf(m,rng,np.array([x,-.139,.291]),rng.uniform(-1.2,1.2),
              rng.uniform(.11,.31),rng.uniform(-.44,.64),False)
    return m


def hoop(r,h):
    """Worn rim and riveted outer band following the fourteen staves."""
    m=Mesh()
    a=np.linspace(0,math.tau,15)
    d=np.c_[np.cos(a),np.sin(a),0*a]
    for height,radius,thick in ((h*.91,r*1.105,.028),(h,r*1.072,.037)):
        tube(m,METAL,d*radius+Z*height,thick,8,(1.43,1.09,.81))
    for u,v in zip(d,d[1:]):
        n=unit(u+v)
        c=(u+v)*r*.552+Z*h*.91
        craft.turned(m,c,n,[(0,.026),(.038,.026),(.044,.018)],BRZ,"plate",7)
    return m


def hurdle(w=1.62,h=.59,seed=423):
    """Woven reed windbreak fixed across the exposed side of the sorting board."""
    rng=np.random.default_rng(seed)
    m=Mesh()
    posts=np.linspace(-w/2,w/2,11)
    for x in posts:
        tube(m,DARK.mat,[(x,0,-.32),(x,0,h+rng.uniform(.01,.15))],
             [.034,.024],6,rng.uniform(.76,1.24),cap=True)
    for j in range(13):
        t=np.linspace(0.,1.,41)
        q=np.stack([w*(t-.5),(-1)**j*.037*np.cos(10*math.pi*t),
                    h*(j+.65)/13+.016*np.sin(6*t+.24*j)],1)
        tube(m,ROPE.mat,q,.022,4,np.array([1.24,.82,.39])*rng.uniform(.67,1.32))
    for x in posts[::5]:
        craft.bind(m,[x,0,h-.026],Z,.053,4,ROPE,rope=.011,sides=6)
    return m


def seedlings(length=2.91,seed=70):
    """A row of young rice blades. The mature crop uses the field's plant records."""
    from vs_stock import LEAF
    m=Mesh()
    rng=np.random.default_rng(seed)
    for i in range(7):
        c=np.array([rng.uniform(-.033,.033),i*length/7,-.26])
        for j in range(7):
            t=np.linspace(0.,1.,6)[:,None]
            a=j*math.tau/7+rng.uniform(-.39,.39)
            out=np.array([math.sin(a),math.cos(a),0.])
            height=rng.uniform(1.06,1.57)
            axis=c+out*(.046+t**2*rng.uniform(.14,.36))+Z*height*(t-.23*t**5)
            half=.044*(1.-.95*t**3)*np.cross(Z,out)
            q=np.stack([axis-half,axis+half],1)
            uv=np.stack(np.broadcast_arrays(.026+.202*t,[.113,.137]),2)
            tint=np.broadcast_to((.56+t[:,None])*
                  [rng.uniform(.71,1.23),1.11,.42],q.shape)
            m.grid(LEAF,q,uv,tint,back=True)
    return m
