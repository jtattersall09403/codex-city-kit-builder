"""Wet edge of the Vandrels' road, outer ties and rain hoods of the three skins."""
import math
import numpy as np

from vs_stock import (ASH, Mesh, Z, WOOD, BRZ, ROPE, DARK, METAL, CLOTH, DYES,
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


def verge(seed, count=4, pitch=.91, *, rushes=False):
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
        # Strands of water weed are trapped in the open bed between
        # stones. Anchor each strand separately within the joint.
        if rushes:
            root=np.array([x-pitch*.5,-width*.41,height-.081])
            t=np.linspace(0.,1.,8)
            for j in range(rng.integers(3,8)):
                reach=rng.uniform(.118,.31)
                d=np.array([rng.uniform(-.116,.116),rng.uniform(-.22,-.086),0.])
                stem=root+np.outer(t**2,d)+np.outer(t*(1-.32*t),Z*reach)
                tube(m,ASH,stem,.003+.011*(1-t),5,(.33,.49,.12))
                _leaf(m,rng,stem[4],rng.uniform(-1.32,1.32),rng.uniform(.107,.25),
                      rng.uniform(.25,1.26),True)
            continue
        if rng.random()<.61:
            t=np.linspace(0.,1.,8)
            for k in range(rng.integers(2,5)):
                a=np.array([x-pitch*.5,rng.uniform(-.16,-.05),height-.121])
                curl=t*rng.uniform(2.1,4.1)
                run=rng.uniform(.066,.153)*(1-np.cos(curl))
                q=a+np.stack([rng.uniform(-.62,.62)*run,-run,
                              .114*t+rng.uniform(.13,.26)*np.sin(curl)],1)
                tube(m,ASH,q,.003+.014*(1-t*t),4,
                     np.array([.58,.67,.21])*rng.uniform(.68,1.28))
        if rng.random()<.87:
            for j in range(rng.integers(3,6)):
                root=np.array([x-pitch*.5,-width*.46,height-.025])
                _leaf(m,rng,root,rng.uniform(-1.19,1.19),rng.uniform(.24,.56),
                      rng.uniform(.61,1.54),True,petiole=True)
    return _basalt(m,seed)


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
    z=2.93-.407*v-.405*np.sin(math.pi*v)*(1-u*u)
    z+=.049*fold*np.sin(math.pi*v)**.6-.064*(1-u*u)*np.sin(3*u+v)**2
    z-=np.maximum(t-1,0)*(1.54+.61*np.cos(13*u)+rng.random(u.shape)*.19)
    p=np.stack([x,y,z],2)
    uv=np.stack([.129+.114*u,DYES.v("hide",.22+.46*t)],2)
    tint=(.86+.18*fold-.21*t)[...,None]*[1.11,.72,.51]
    m.grid(CLOTH,p,uv,tint,back=True,flip=True)
    for edge in (p[:,0],p[:,-1],p[-1]):
        tube(m,ASH,edge,.022,6,(1.21,.92,.61))
    for j in range(1,40):
        t=np.linspace(0,1,6)
        fall=rng.uniform(.041,.143)
        line=p[-1,j]+np.stack([-.042*t+.013*np.sin(6*t),
                                .031*np.sin(4*t),-fall*t],1)
        tube(m,ASH,line,.009-.006*t,4,(1.26,.83,.48))
    for j in (0,1,-2,-1):
        q=p[-3,j]
        tube(m,ASH,[q,q+[0,-.017,-.093],(np.sign(q[0])*w,-reach,2.38)],.014,5)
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
        for k,u in enumerate(np.linspace(.14,.86,4)):
            c=p+u*(q-p)
            s=np.linspace(-1.,1.,5)[:,None]
            # The hoop is tapered. Seat the returns below the face but
            # carry the full span outside the widest part of the spar.
            path=c+s*[rad*.94,0,0]+along*s*(-1)**k*.036+out*rad*(1.34-1.28*s**4)
            tube(m,ASH,path,.012,4,np.array([1.37,.97,.55])*rng.uniform(.74,1.32))
        if j in (1,3,6):
            for shift in (-.093,.093):
                craft.turned(m,p+shift*along,along,[(-.021,rad),(.0,rad+.026),(.019,rad)],
                             BRZ,"strap",9,1.3,cap=False)
    return m


def threshold():
    """Three steps, worn nearly flush with the path."""
    m=Mesh()
    for i in range(3):
        for j in range(3):
            vs_wall._spalled(m,((j-1)*.714,-.177-.344*i,-.049-.035*i),
                             (.701,.331,.183),.008*(1-j),.035*(j-1),1.16-.11*j,511+3*i+j)
    return m


def _split(m,a,b,y,rng):
    """Two weathered halves of one flag, following the same jagged fault."""
    from vs_stock import FLOOR
    u=np.linspace(0.,1.,8)
    line=np.c_[a+(b-a)*(.32+.38*u+rng.uniform(-.097,.097,8)),y+.874*(u-.5)]
    from vs_scarp import _shale
    for k in (1,2,4,6):
        _shale(m,rng,np.r_[line[k],.043],rng.uniform(.028,.066))
    for side,x in ((-1,a+.016),(1,b-.016)):
        lip=line+[side*.012,0]
        rim=np.vstack([[x,y-.437],lip,[x,y+.437]])
        if side>0:
            rim=rim[::-1]
        centre=rim.mean(0)
        p=np.broadcast_to(rim,(4,*rim.shape)).copy()
        loss=rng.uniform(.01,.064,(len(rim),1))
        p+=(centre-rim)*loss*np.array([0.,.1,.76,1.49])[:,None,None]
        h=rng.uniform(.055,.094)
        rise=h+(rim[:,1]-y)*rng.uniform(-.051,.049)
        z=rise-loss.T*np.array([0.,1.26,.53,.07])[:,None]
        z[0]=-.081
        q=np.dstack([p,z])
        closed=np.r_[0:len(rim),0]
        path=q[:,closed]
        dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(rim[closed],axis=0),axis=1))]
        uv=np.stack(np.broadcast_arrays(dist/4,path[...,2]),2)
        shade=np.ones_like(path)*np.array([.38,.57,1.24,.94])[:,None,None]
        m.grid(FLOOR,path,uv,shade,False)
        m.poly(FLOOR,q[-1],p[-1]/2,rng.uniform(.78,1.15))
        m.hull(np.vstack([q[0],q[-1]]))


def flags(seed):
    """Replacement stones laid on the worn bed, leaf shoots rooted in open joints."""
    from vs_scarp import _shale
    rng=np.random.default_rng(seed)
    m=Mesh()
    for i in range(3):
        cuts=[-1.395,rng.uniform(-.81,-.24),rng.uniform(.24,.81),1.395]
        for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
            y=(i+.5)*2.72/3
            if (j+i+seed)%3==1:
                _split(m,a,b,y,rng)
            else:
                vs_wall._spalled(m,((a+b)/2,y,rng.uniform(-.151,-.085)),(b-a-.028,.891,.173),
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
        tube(m,ASH,q,.022,4,np.array([1.24,.82,.39])*rng.uniform(.67,1.32))
    for x in posts[::5]:
        craft.bind(m,[x,0,h-.026],Z,.053,4,ROPE,rope=.011,sides=6)
    return m


def welts(r,h,wall,index):
    """An overlapping join following the actual bent skin, caught down with sinew."""
    from vs_hide import _canopy
    from vs_stock import rand
    G=_canopy(Mesh(),r,h,wall,14,False,rand(("netch",r,h,0)))
    m=Mesh()
    for j in range(14):
        k=(1,3,6)[index]
        if j==0 and k<3:
            continue
        a,b=G[k:k+2,6*j:6*j+7]
        pull=np.sin(np.linspace(0.,math.pi,7))*(.026+.018*math.sin(17*j+r))
        p=a-pull[:,None]*unit(b-a)
        out=unit(np.cross(np.gradient(p,axis=0),b-a))
        # A doubled lap with compressed edges casts a shadow on the
        # panel beneath. Carry each end into its bound rib.
        along=unit(b-a)
        v=np.linspace(-1,1,5)[:,None,None]
        lip=p+.067*v*along+(.028-.057*v*v)*out
        uv=np.stack(np.broadcast_arrays(np.linspace(.1,.82,7),.52+.11*v[...,0]),2)
        m.grid(ASH,lip,uv,(.71,.36,.14))
        tube(m,DARK.mat,p+.027*out,.019,5,(1.34,.85,.41))
        for i in range(6):
            n=out[i]
            along=unit(b[i]-a[i])
            for s in (.21,.69):
                c=(1-s)*p[i]+s*p[i+1]
                d=.107*along+(.042 if s<.5 else -.042)*unit(p[i+1]-p[i])
                v=np.linspace(-1,1,5)[:,None]
                tube(m,ASH,c+d*v+n*(.046-.179*v*v),
                     .014,3,(1.38,.96,.53))
    return m


def cistern(r,h,seed):
    """Salvaged stone tanks with replaceable stave linings and a bronze rim."""
    from vs_scarp import _moss
    m=Mesh()
    rng=np.random.default_rng(seed)
    # Keep the two mouth rings clear of the dipping rope and let the
    # lining stand proud of the chipped coping. Bed the foot in paving.
    for j in range(3):
        z=-.04+j*(h-.082)/3
        rise=(h-.082)/3
        mid=r*(1+.1*(z+.5*rise)/h)+.007
        for i in range(12):
            a=math.tau*(i+.5*j)/12
            n=np.array([math.cos(a),math.sin(a),0.])
            p=mid*n+Z*z
            width=2*mid*math.tan(math.pi/12)
            vs_wall._spalled(m,p,(width-.009,.158,rise-.002),a+math.pi/2,
                             rng.uniform(-.035,.035),rng.uniform(.73,1.12),seed+i+j*12)
            if j==0 and i%3==0:
                _moss(m,rng,p+.078*n+.088*Z,n,.26,.15)
    return _basalt(m,seed)


def paddy_mark(seed):
    """A split cane at the head of a transplanted row with a dyed flood mark."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    tip=np.array([rng.uniform(-.091,.091),.027,rng.uniform(1.31,1.53)])
    craft.member(m,-.25*Z,tip,.058,.042,WOOD,"board0",arris=.005)
    for t in (.62,.72,.94):
        tube(m,ASH,[tip*t,tip*t+.042*Z],.039,7,(1.49,.42,.25))
    for j in (-1,1):
        a=tip+.016*j*Z
        tube(m,ASH,[a-.08*Z,a,a+[j*.056,0,.103]],[.017,.016,.004],5)
    return m


def granary_course(seed=81):
    """Drip course under the barn eaves, leaving the vent slots open."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j in range(11):
        x=(j-5)*.714
        vs_wall._spalled(m,(x,0,rng.uniform(-.013,.007)),(.708,.32,.238),
                         rng.uniform(-.013,.013),rng.uniform(-.038,.038),
                         rng.uniform(.83,1.09),seed*41+j)
    return _basalt(m,seed)


def renewals(r,h,wall,seed):
    """Small mends set between the hip and shoulder of each weathered dome."""
    from vs_hide import _canopy
    from vs_stock import rand
    G=_canopy(Mesh(),r,h,wall,14,False,rand(("netch",r,h,0)))
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j in range(1,14):
        if j%4==seed%4:
            continue
        k=rng.choice((0,1,1,2,3))
        i=j*6+rng.choice((0,4))
        # Interpolate over two widths, following the centre crease.
        a,b=G[k:k+2,i:i+3]
        n=unit(np.cross(a[2]-a[0],b[1]-a[1]))
        t=np.linspace(0,math.tau,17)
        rad=rng.uniform(.71,1.,len(t))
        rad[-1]=rad[0]
        u=1+rad*np.cos(t)*rng.uniform(.56,.97)
        v=.5+rad*np.sin(t+.23*np.cos(j))*rng.uniform(.21,.48)
        col=np.minimum(1,u.astype(int))
        f=(u-col)[:,None]
        edge=(1-v[:,None])*(a[col]*(1-f)+a[col+1]*f)+v[:,None]*(b[col]*(1-f)+b[col+1]*f)
        centre=(a[1]+b[1])*.5
        ring=np.stack([centre+.03*(edge-centre)+.042*n,
                       centre+.72*(edge-centre)+.038*n,
                       edge+.022*n,centre+1.045*(edge-centre)-.028*n])
        ring[1]+=rng.uniform(-.012,.012,(len(t),1))*n
        ring[:,-1]=ring[:,0]
        # Project the whole patch once. Reusing the rim UV on the inner
        # rings collapsed every radial strip into a single line.
        axes=np.stack([unit(a[2]-a[0]),unit(b[1]-a[1])],1)
        uv=(ring-centre)@axes*.71+rng.random(2)
        tint=np.array([1.,.56,.24])*rng.uniform(.66,1.12)
        m.grid(ASH,ring,uv,tint,flip=True)
        m.poly(ASH,ring[0,:-1],uv[0,:-1],tint)
        for p in edge[:-1:2]:
            d=unit(p-centre)*.076
            q=np.linspace(-1,1,5)[:,None]
            tube(m,ASH,p+q*d+n*(.037-.107*q*q),
                 .009,4,(1.24,.95,.61))
    return m


def bed_edge(seed):
    """Low osierwork that keeps the nursery mud from washing out."""
    rng=np.random.default_rng(seed)
    m=Mesh()
    t=np.linspace(0.,1.,9)
    slope=(-.41,-.14)[seed]
    for u in t[::2]:
        a=np.array([0.,2.68*u,slope*u])
        tube(m,DARK.mat,[a-.34*Z,a+Z*rng.uniform(.39,.54)],
             [.039,.027],5,(1.13,.83,.57),cap=True)
    for i in range(4):
        path=np.stack([(-1)**i*.055*np.cos(4*math.pi*t),2.68*t,
                       slope*t+.217+.064*i+.025*np.sin(t*8+i*.2)],1)
        tube(m,ASH,path,.034,4,(1.18,.81,.43))
    return m

def lantern_sleeve():
    """Short hammered sleeves seated on the cast post, rivets on alternate faces."""
    m=Mesh()
    for j,(a,b,r,s) in enumerate(((.321,.421,.17,.153),(.421,.65,.108,.096),
                                 (.65,.94,.096,.089),(.94,1.24,.089,.076),
                                 (1.24,1.34,.103,.092),(1.34,1.75,.078,.072),
                                 (1.75,2.18,.072,.068),(2.18,2.634,.068,.057))):
        craft.turned(m,Z*a,Z,[(0.,r),(.014,r+.008),(.027,r),(b-a,s)],
                     BRZ,"plate" if j%2 else "strap",10,.88+.17*(j%3))
        for k in range(4):
            u=(k+.5*(j%2))*math.pi/2
            n=np.array([math.cos(u),math.sin(u),0])
            craft.turned(m,Z*(a+.043)+n*(r-.025),n,
                         [(0,.014),(.028,.016),(.037,.008)],BRZ,"plate",6,1.34)
    return m
