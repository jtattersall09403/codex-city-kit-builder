"""Bronze fire basket and the weathered stone beneath the wayside offerings."""
import math
import numpy as np

from vs_stock import ASH, BRZ, METAL, TRIM, Mesh, craft, curve, row, tube
from vs_made import STONE, Z
import vs_green as green


def brazier():
    """The .43 m bowl at Dralas, with open petals above the ash pan."""
    m = Mesh()
    craft.turned(m, (0,0,0), Z,
                 [(0,.303),(.034,.319),(.088,.319),(.101,.291),
                  (.127,.293),(.146,.231),(.19,.231),(.241,.166),
                  (.287,.139),(.324,.148),(.363,.207),(.401,.217)],
                 STONE, "a", 12, (.81,.79,.71))
    craft.turned(m,(0,0,0),Z,[(.165,.228),(.18,.253),(.192,.251),(.209,.221)],
                 BRZ,"strap",24,(1.43,1.16,.72),cap=False)
    # Hammered pan. The pan holds nine centimetres of compacted ash.
    craft.turned(m,(0,0,0),Z,[(.362,.197),(.379,.241),(.409,.221),
                 (.448,.256),(.495,.315),(.546,.354),(.575,.393),(.604,.401),
                 (.621,.38),(.609,.352),(.59,.299),(.574,.291)],
                 BRZ,"plate",24,(1.21,1.38,1.25),cap=False)
    t=np.linspace(0,math.tau,24,endpoint=False)
    bed=np.array([np.c_[r*np.cos(t),r*np.sin(t),z+amp*np.sin(t*7)]
                  for r,z,amp in ((.313,.581,0.),(.373,.607,.008),
                                  (.371,.659,.012),(.35,.68,0.))])
    m.grid(ASH,np.concatenate([bed,bed[:,:1]],1),
           np.stack(np.broadcast_arrays(np.linspace(0,1,25),np.arange(4)[:,None]*.018),2),
           (.21,.17,.15))
    m.poly(ASH,bed[-1],None,.15)
    # The upper and lower rims are rolled over the roots of the cast petals.
    for z,r in ((.592,.403),(.734,.441)):
        craft.turned(m,(0,0,z),Z,[(-.024,r-.024),(-.016,r),(.009,r+.006),
                     (.018,r),(.021,r-.034),(-.014,r-.041),(-.024,r-.024)],
                     BRZ,"strap",32,(2.12,1.82,1.21),cap=False)
    rng=np.random.default_rng(377)
    for j in range(12):
        a=j*math.tau/12
        n=np.array([math.cos(a),math.sin(a),0.])
        tangent=np.cross(Z,n)
        # A leaf of bronze with an open heart. The slots show the fire
        # through to the other side of the basket.
        for sign in (-1,1):
            strand=[n*r+sign*tangent*x+Z*z for z,r,x in
                    ((.593,.394,.001),(.637,.406,.062),(.681,.411,.058),(.735,.423,.002))]
            tube(m,METAL,strand,[.017,.023,.017,.013],6,(1.83,1.68,.93))
        spot=n*.403+Z*.592
        craft.turned(m,spot,n,[(-.021,.034),(.009,.042),(.029,.033),(.04,.011)],
                     BRZ,"plate",7,(2.11,1.73,.94))
        # The hammered ribs widen at the pan's shoulder, with green
        # corrosion in alternate grooves and polished tips at the rim.
        rib=[r*n+z*Z for z,r in ((.378,.228),(.433,.25),(.505,.325),(.559,.364),(.592,.398))]
        tube(m,METAL,rib,[.021,.028,.046,.032,.018],7,
             (.51+rng.random()*.42,1.82,1.36))
        tube(m,METAL,[p+n*q for p,q in zip(rib,(.018,.025,.043,.03,.016))],
             [.005,.011,.016,.013,.006],4,(2.35,1.85,1.33))
        if j%3==1:
            # The forked guard grows out of the collar and turns in over
            # the lip. Its two stems meet at the head of a single rivet.
            path=curve([n*r+Z*z for r,z in
                       ((.225,.171),(.27,.377),(.461,.57),(.468,.761),(.416,.926))],3)
            tube(m,METAL,path,np.linspace(.034,.019,len(path)),7,(1.83,1.44,.96),cap=True)
            for sign in (-1,1):
                tube(m,METAL,[path[5],path[7]+sign*.061*tangent,
                              path[9]+sign*.057*tangent,path[-1]],
                     [.019,.011,.013,.016],5,(.68,1.61,1.32))
            craft.turned(m,path[-1],Z,[(-.032,.018),(-.008,.036),(.012,.033),(.036,.008)],
                         BRZ,"plate",7,(2.1,1.96,1.36))
    m.solid((0,0,.375),(.43*1.4,.43*1.4,.75))
    return m


def sill():
    """Fit the 3.5 m votive recess. All relief is below the offering plane."""
    m=Mesh()
    rng=np.random.default_rng(487)
    # The offering ledge projects to y=-.63. Continue its bearing stone
    # down to the skirt with dark, undercut feet and five unequal blocks.
    craft.member(m,(-1.73,-.237,.544),(1.73,-.237,.544),.698,.157,
                 STONE,"names",arris=.017,col=(.86,.79,.63))
    craft.member(m,(-1.74,-.217,.087),(1.74,-.217,.087),.719,.174,
                 STONE,"rib",arris=.024,col=(.61,.69,.51))
    edges=np.array([-1.727,-1.106,-.381,.446,1.16,1.727])
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        craft.member(m,(a+.003,-.2,.301),(b-.003,-.2,.301),.662,.342,
                     STONE,"a",arris=.019,seed=i,col=(.76,.88,.69))
        # A relief of concentric folded shells between the stone joints.
        c=np.array([.5*(a+b),-.532,.313])
        u=np.linspace(0,math.tau,25)[:,None]
        r=np.array([.024,.071,.101,.127,.146,.153])[None,:]
        d=np.array([.055,.038,.024,.041,.022,-.013])[None,:]
        p=c+np.stack([np.cos(u)*r,-d-.009*np.cos(9*u+15*r),
                      np.sin(u)*r],2)
        uv=np.stack(np.broadcast_arrays(u*.25,row("plain",.06+5.8*r)),2)
        tone=np.array([.77,1.,.64,1.2,.76,.56])[None,:,None]*[.87,.92,.78]
        m.grid(TRIM,p,uv,np.broadcast_to(tone,p.shape),False)
        craft.turned(m,c,(0,-1,0),[(-.013,.04),(.056,.034),(.063,.021)],
                     BRZ,"plate",8,(1.69,1.45,.83))
    # The ragged edge is pecked away at joints. Keep the carved band
    # below the turn of the apron visible between strands of growth.
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        t=np.linspace(0,1,31)
        x=a+.004+(b-a-.008)*t
        loss=rng.uniform(.003,.014,len(t))+.046*np.exp(-((t-rng.random())/.103)**2)
        y=np.array([-.602,-.643,-.649,-.647,-.641,-.608])[:,None]+loss
        z=np.array([.604,.632,.643,.675,.69,.716])[:,None]+loss*.55
        p=np.stack(np.broadcast_arrays(x,y,z),2)
        uv=np.stack([p[...,0]*.5,row("plain",.92-(p[...,2]-.6)*5.41)],2)
        tint=np.array([.54,.86,1.38,.91,.72,.54])[:,None,None]*[.82,.91,.59]
        m.grid(TRIM,p,uv,np.broadcast_to(tint,p.shape))
    for i,x in enumerate(edges[1:-1]):
        m.add(green.fringe(.67,.36+.112*i,68+i),(x,-.617,.759))
        for j in range(4):
            green._runner(m,np.array([x+rng.uniform(-.125,.125),-.595,.738]),
                          rng.uniform(-.16,.16),rng.uniform(.089,.187),
                          rng.uniform(.18,.68),rng)
    return m


def garland():
    """Small scarlet marsh flowers laid round the ends of the offering sill."""
    from vs_overgrowth import _leaf, _spike, _cushion
    from vs_stock import ROPE
    m=Mesh()
    rng=np.random.default_rng(83)
    for sign in (-1,1):
        p=np.array([sign*1.33,-.46,.793])
        _spike(m,rng,p,.78 if sign<0 else .96)
        _cushion(m,rng,p,.213)
        for j in range(5):
            _leaf(m,rng,p,rng.uniform(-1.1,1.1),
                  rng.uniform(.19,.38),rng.uniform(.91,1.85))
        for j in range(3):
            t=np.linspace(0,1,13)
            x=sign*(1.36-.17*j-.28*np.sin(t*2.3+j)+.077*np.sin(9*t+j))
            y=-.51-.19*(1.-np.exp(-22*t))-.033*np.sin(8*t+j)
            z=.803+.072*np.sin(7*t)-t**1.5*rng.uniform(.27,.61)
            stem=np.stack([x,y,z],1)
            tube(m,ROPE.mat,stem,.012-.008*t,4,col=(.57,.81,.21))
            for k in range(2,12):
                _leaf(m,rng,stem[k],(-1)**k*rng.uniform(.76,1.47),
                      rng.uniform(.065,.156),rng.uniform(-.61,.24),False)
    return m
