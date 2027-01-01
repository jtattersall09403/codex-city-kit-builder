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
                     BRZ,"strap",24,(2.12,1.82,1.21),cap=False)
    # A polished fillet traces the upper roll. The patina darkens in
    # its hollows, exposing the scallops against the glow of the coals.
    angle=np.linspace(0.,math.tau,85)
    a=angle[:,None]
    d=np.array([.438,.451,.453,.437])
    h=.737+.011*np.cos(a*12)+np.array([-.009,-.006,.005,.009])
    rim=np.stack([d*np.cos(a),d*np.sin(a),h],2)
    uv=np.stack(np.broadcast_arrays(a*.74,BRZ.v("worn",np.array([.11,.30,.68,.88]))),2)
    tone=np.array([[.46,.77,.51],[2.33,1.88,1.19],[2.67,2.32,1.43],[.61,1.44,1.03]])
    m.grid(METAL,rim,uv,np.broadcast_to(tone,rim.shape),back=True)
    rng=np.random.default_rng(377)
    for j in range(12):
        a=j*math.tau/12
        n=np.array([math.cos(a),math.sin(a),0.])
        tangent=np.cross(Z,n)
        # A leaf of bronze with an open heart. The slots show the fire
        # through to the other side of the basket.
        for sign in (-1,1):
            strand=[n*r+sign*tangent*x+Z*z for z,r,x in
                    ((.593,.394,.001),(.630,.416,.067),(.682,.429,.054),(.735,.423,.002))]
            start=len(m.parts[METAL])
            tube(m,METAL,strand,[.017,.023,.017,.013],5,(2.19,2.09,1.14))
            for _,tex,_,_ in m.parts[METAL][start:]:
                tex[...,1]=BRZ.v("worn",.14+tex[...,1]*.61)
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
        # The broader blocks take a longer whorl. Leave the crest
        # polished and recess the grooves, wearing back one petal.
        whorl=np.cos((7+i%3)*u+17*r)
        loss=np.maximum(0.,np.cos(u-1.7*i))**20
        profile=r*(1+.053*whorl-.128*loss)
        p=c+np.stack([np.cos(u)*profile*(b-a)*1.82,
                      -d-.021*whorl+.017*loss,np.sin(u)*profile],2)
        uv=np.stack(np.broadcast_arrays(u*.25,row("plain",.06+5.8*r)),2)
        tone=np.array([.77,1.,.64,1.2,.76,.56])[None,:,None]*[.87,.92,.78]
        m.grid(TRIM,p,uv,tone*(1.16+.33*whorl)[...,None],False)
        craft.turned(m,c,(0,-1,0),[(-.013,.04),(.056,.034),(.063,.021)],
                     BRZ,"plate",8,(1.69,1.45,.83))
    # The ragged edge is pecked away at joints. Keep the carved band
    # below the turn of the apron visible between strands of growth.
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        t=np.linspace(0,1,34)
        x=a+.005+(b-a-.01)*t
        wear=.012*np.sin(11*t+i)+rng.uniform(.001,.022,len(t))
        for _ in range(4):
            q=(t-rng.random())/rng.uniform(.028,.155)
            wear+=rng.uniform(.019,.053)*np.exp(-q*q)
        wear+=.035*np.exp(-(np.minimum(t,1.-t)/.064)**2)
        wear=np.clip(wear,0,.103)
        # The top edge winds around the stones without raising the
        # level where the loose fruit stands. The roughest hollows expose
        # the original band, particularly at the ends of the wet sill.
        y=np.array([-.591,-.659,-.693,-.701,-.678,-.664,-.614])[:,None]
        y=y+wear*np.array([.17,.36,.51,.83,.73,.45,.31])[:,None]
        z=np.array([.593,.618,.656,.748,.792,.808,.817])[:,None]
        z=z-wear*np.array([.04,.05,.18,.32,.49,.37,.14])[:,None]
        p=np.stack(np.broadcast_arrays(x,y,z),2)
        uv=np.stack([p[...,0]*.52,row("plain",.93-(p[...,2]-.58)*3.65)],2)
        tint=np.array([.44,.73,1.16,.91,1.54,1.26,.81])[:,None,None]*[.89,.94,.74]
        stain=np.clip(.82+6.*wear+.21*np.sin(t*24+i),.65,1.43)
        m.grid(TRIM,p,uv,tint*stain[None,:,None])
    # Growth is heavy where the wet end meets the broken cheek. Leave
    # the face near the fire bare between the worn stones.
    for x,w,drop in ((-1.18,.82,.62),(-.88,.43,.24),(.46,.31,.21),(1.21,.56,.4)):
        m.add(green.fringe(w,drop,int(100+25*x)),(x,-.664,.729))
    for i,x in enumerate((-.96,-.71,-.33,.16,.41,1.29)):
        base=np.array([x,-.678,.729])
        green._runner(m,base,.17*math.sin(i),.156,.21+.054*(i%5),rng)
        for j in range(3):
            green._leaf(m,base,rng.uniform(-1.37,1.37),rng.uniform(.086,.29),.25,rng)
    for x in (-1.37,-1.18,-1.06,-.87,-.44,.46,1.12):
        green._runner(m,np.array([x,-.65,.707]),rng.uniform(-.18,.19),
                      rng.uniform(.098,.19),rng.uniform(.23,.69),rng)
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
        for j in range(3 if sign<0 else 2):
            t=np.linspace(0,1,13)
            x=sign*(1.36-.17*j-.28*np.sin(t*2.3+j)+.077*np.sin(9*t+j))
            y=-.54-.212*(1.-np.exp(-22*t))-.033*np.sin(8*t+j)
            z=.803+.072*np.sin(7*t)-t**1.5*rng.uniform(.27,.61)
            stem=np.stack([x,y,z],1)
            tube(m,ROPE.mat,stem,.012-.008*t,4,col=(.57,.81,.21))
            if j==1 and sign<0:
                _spike(m,rng,stem[6],.52)
            # Tiny flower heads turn out towards the road at different
            # heights. Each cupped petal has a fold down its centre.
            for k in ((6,10) if j==0 else (9,)):
                origin=stem[k]
                out=np.array([.0,-1.,.0])
                for i in range(5):
                    a=i*math.tau/5+rng.uniform(-.23,.23)
                    d=np.array([math.cos(a),0.,math.sin(a)])
                    across=np.cross(out,d)
                    length=rng.uniform(.049,.081)
                    axis=origin+length*np.array([0,.56,1.])[:,None]*d
                    axis+=np.array([0,.034,.041])[:,None]*out
                    wing=length*np.array([.038,.32,.18])[:,None]
                    petal=np.stack([axis-wing*across,axis+.41*wing*out,axis+wing*across],1)
                    uv=np.stack(np.broadcast_arrays(np.array([.3,.33,.38])[:,None],[.21,.24,.28]),2)
                    colour=np.array([[1.14,.074,.035],[2.23,.39,.09],[1.54,.124,.073]])
                    m.grid(ASH,petal,uv,np.broadcast_to(colour,petal.shape),back=True)
                craft.turned(m,origin,out,[(.0,.014),(.032,.019),(.041,.008)],
                             BRZ,"plate",6,col=(2.3,1.47,.51))
            for k in range(2,12):
                _leaf(m,rng,stem[k],(-1)**k*rng.uniform(.76,1.47),
                      rng.uniform(.065,.156),rng.uniform(-.61,.24),False)
    return m


def lip(seed=47):
    """Rosettes in the cracks of the offering stone, below the serving surface."""
    from vs_overgrowth import _leaf
    from vs_stock import BRINE, ROPE
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j,x in enumerate((-1.6,-1.106,-.381,.446,1.16,1.58)):
        # Each hummock at the edge rolls around the damaged corner.
        t,u=np.meshgrid(np.linspace(0,math.pi,10),np.linspace(-1.,1.,14))
        width=rng.uniform(.093,.203)
        depth=rng.uniform(.027,.079,t.shape)*np.sin(t)*(1-u*u)**.71
        # Narrow the tuft into the wet joint at its crown and shoulders.
        taper=np.sin(t)**.62*(1-u*u)**.58
        p=np.stack([x+u*width*(.92+.083*np.cos(7*t+j)),-.593-depth-.092*taper,
                    .692+.074*np.cos(t)*(1-.54*u*u)+.021*np.sin(7*u+j)+.23*depth],2)
        uv=np.stack([u*.32,.56+t*.1],2)
        m.grid(BRINE,p,uv,rng.uniform(.43,1.11,t.shape)[...,None]*[.35,.69,.22])
        for k in range(3):
            t=np.linspace(0,1,9)
            fall=rng.uniform(.17,.43)
            dr=rng.uniform(-.16,.16)
            v=x+dr*t+.061*np.sin(6*t+j+k)
            y=-.618-.136*np.sin(2.27*t+.23)+.197*t**2
            z=.774-fall*t
            q=np.stack([v,y,z],1)
            tube(m,ROPE.mat,q,.009-.005*t,4,(.46,.52,.17))
            for i in (2,3,4,5):
                _leaf(m,rng,q[i],(-1)**(i+k)*rng.uniform(.54,1.55),
                      rng.uniform(.071,.146),rng.uniform(-.7,.09),False)
    return m
