"""Spiral flight, coping and returns for a twelve-sided light well. Metres."""
import math

import numpy as np

import bays
import bloom_ay as bloom
import roots_ay as roots
import works_ay as W
from lite.mesh import Mesh
from stock import DARK, FLOOD, WHITE, TRIM, BRONZE, PAVE, SILVER, unit

AP = W.SIDES_OF[12]
HALF = math.pi / 12


def spiral(n=5, seed=0, width=1.65):
    """Keep the walking hull of a wedge, roll the leading edge over a helical string."""
    m = W.spiral_step(n*.15, n, width)
    g = bays.rng(f"well-{seed}")
    r = AP-width
    def pt(a, radius, z):
        return np.array((radius*math.sin(a), AP-radius*math.cos(a), z))

    angles = np.linspace(-HALF, HALF, n+1)
    for i, (a,b) in enumerate(zip(angles, angles[1:])):
        z = (i+1)*.15
        p = np.linspace(pt(a,r,z-.04), pt(a,AP/math.cos(a),z-.04), 13)
        p[1:-1,2] -= g.uniform(0,.014,len(p)-2)
        bloom.bead(m,p,.039,FLOOD,(0,0,1),.83,depth=1.27)
        for j in range(4):
            p = pt(g.uniform(a,b), r+g.uniform(.05,.29), z+.003)
            roots._fallen(m,g,p,np.array([0,0,1]),g.uniform(.036,.097))
    t = np.linspace(-HALF,HALF,7*n+1)
    z = np.linspace(-.19,n*.15-.19,len(t))
    # Undercut course returns into the wall underneath each tread.
    profile = [(r+.32,0),(r,.0),(r-.04,-.06),(r-.024,-.11),(r+.072,-.166),
               (r+.072,-.29),(r+.12,-.31),(r+.14,-.36),(r+.28,-.36)]
    for j, ((u,h),(v,k)) in enumerate(zip(profile, profile[1:])):
        for i in range(len(t)-1):
            a,b=t[i:i+2]
            p=[pt(a,u,z[i]+h),pt(b,u,z[i+1]+h),pt(b,v,z[i+1]+k),pt(a,v,z[i]+k)]
            bays.toward(m,TRIM if j%2 else WHITE,p,(0,AP,-1),(.42,.53,.37,.74)[j%4])
    for i in range(1,len(t),7):
        a=t[i+2]
        f=np.array([-math.sin(a),math.cos(a),0])
        bloom.folio(m,pt(a,r+.15,z[i]-.35),pt(a,r,z[i]),f,.132,.081,.01,FLOOD,n=5)
    return m


def coping(seed=0):
    """Inner soffit below the cap and wet vegetation returning over it. Facing +Y."""
    m = Mesh()
    g=bays.rng(f"lip-{seed}")
    for a,b in zip(np.linspace(-1.45,1.45,5),np.linspace(-1.45,1.45,5)[1:]):
        for y,z,r,t in [(.178,-.075,.054,.82),(.184,-.294,.078,.71),(.13,-.44,.061,.43)]:
            bloom.bead(m,[[x,y,z] for x in np.linspace(a+.004,b-.004,6)],r,WHITE,tone=t)
        for x in np.linspace(a+.08,b-.08,4):
            bloom.folio(m,(x,.154,-.34),(x,.18,-.04),(0,1,0),.082,.04,.024,TRIM,n=4)
        if g.random()<.73:
            for i in range(3):
                x=g.uniform(a,b)
                roots._ivy(m,g,np.array([x,.227,-.069]),np.array([0.,1.,0.]),g.uniform(.23,.41),g.uniform(.25,1.26))
    cover=bays.m_cover(m)
    for _ in range(6):
        x=g.uniform(-1.39,1.39)
        side=np.array([g.uniform(.05,.34),0,0])
        p=np.array([x,.183,.019])
        roots.lock(cover,p-side,p+side,np.array([0,-g.uniform(.15,.69),0]),'moss',N=(0,0,1))
    for _ in range(13):
        roots._fallen(m,g,np.array([g.uniform(-1.35,1.35),g.uniform(-.53,.12),.004]),
                      np.array([0,0,1]),g.uniform(.042,.108))
    return m


def well(p, z, levels):
    for i in range(12):
        a=i*math.pi/6
        x,y=math.cos(a),math.sin(a)
        k=i%4
        if levels == 1 and i != 4:
            p.put(f"AyCoping{k}", lambda: coping(k), AP*x,AP*y,z+4.52,a+math.pi/2)
        if (levels==1 and i in (5,6,7,8,9)) or (levels==2 and i not in (8,9,10)):
            p.put(f"AyWellVine{k}",lambda: bloom.hanging(k,2.47,2.2+.39*k),
                  (AP-.19)*x,(AP-.19)*y,z+4.5*levels-.09,a+math.pi/2)
        if i not in (3,9) and (i<4 if levels==2 else 4<i<9):
            p.put(f"AyShaftWash{k}",lambda: wash(k),AP*x,AP*y,z,a+math.pi/2)


def wash(seed=0):
    m=Mesh()
    g=bays.rng(f"return-{seed}")
    front=np.array([0.,1.,0.])
    for s in (-1,1):
        for j in range(3):
            x=s*(1.36-j*.103)
            h=g.uniform(.62,2.31)
            t=np.linspace(0,1,17)
            p=np.column_stack((x+.052*np.sin(12*t+j),.04+.09*(1-t)**2,.02+t*h))
            bays.root(m,p,.022+.007*j,.83,5)
            for a in p[2::4]:
                roots._ivy(m,g,a,front,.24,a[2]*.71)
        roots._wash(bays.m_cover(m),g,np.array([s*.91,.067,.008]),
                    np.array([1,0,0]),-front,.98,.62)
    return m


def torch(height=2.83):
    """Seven bronze shoots rise through a skirt of open leaves into the crystal."""
    m=Mesh()
    bays.spun(m,(0,0,0),[(.29,0,"plain"),(.29,.075,"flutes"),(.26,.108,"mould"),
                          (.18,.15,"plain"),(.095,.26,"mould")],24)
    m.lathe(BRONZE.mat,(0,0,0),[(.104,.16),(.068,.55),(.054,1.34),(.086,1.69),
                                  (.124,1.83),(.157,1.91),(.156,1.969)],18,.69)
    for i in range(7):
        a=math.tau*i/7
        t=np.linspace(0,1,24)
        z=t*(2.19+.113*math.sin(3*a))+.09
        r=.061+.161*np.exp(-z*2.84)+.151*np.exp(-((z-2.17)/.284)**2)
        q=a-.65*np.sin(math.pi*t)
        p=np.stack([r*np.cos(q),r*np.sin(q),z],1)
        bloom.bead(m,p,.031,BRONZE.mat,taper=1.13-.47*np.sin(math.pi*t)-.82*t**16,n=6)
        out=np.array([math.cos(a),math.sin(a),0])
        bloom.folio(m,out*.204+(0,0,.093),out*.072+(0,0,.74),out,.081,.04,.042,
                    BRONZE.mat,n=6)
        bloom.folio(m,out*.083+(0,0,1.69),out*.16+(0,0,2.12),out,.076,.045,.04,
                    BRONZE.mat,n=6)
    for z,r in ((.46,.155),(.52,.148),(1.59,.112),(1.66,.127),(1.86,.165)):
        m.lathe(TRIM,(0,0,0),[(r-.031,z-.028),(r,z-.012),(r,z+.012),(r-.031,z+.028)],18,.84)
    W.crystal(m,(0,0,1.91),.92,.199,sides=8)
    m.solid((0,0,1.11),(.33,.33,2.22))
    return Mesh().add(m,scale=height/2.83)


def jamb():
    """Cupped points rise along the shoulders of the doorway to the workshop."""
    m=Mesh()
    bloom.lancet(m,1.79,3.17,.064,r=.083)
    for q in (-1,1):
        for j in range(3):
            x=q*(1.04+.116*j)
            path=np.array([(x,.107,0),(x,.144,.293),(x,.088,1.07),(x,.104,2.14),
                           (x*.97,.102,2.54),(x*.84,.091,2.85),(x*.58,.094,3.17),
                           (x*.27,.132,3.59),(x*.09,.096,3.97),(0,.071,4.22+j*.086)])
            bloom.bead(m,path,.073,WHITE,taper=[1.33,1.1,.83,.91,1.,1.,1.,.76,.51,.12],n=8)
            bloom.folio(m,path[4],(x*1.09,.106,4.38-.19*j),(0,1,0),.087,.079,.097)
            bloom.folio(m,path[5],(x*.83,.106,3.86-.19*j),(0,1,0),.101,.069,.09)
            bloom.folio(m,path[0],(x,.166,.92+.15*j),(0,1,0),.078,.096,.019,FLOOD)
    return m


def shiver(seed=0):
    """Mossy spalls of the vault. One large slab splitting along the bed."""
    from processional_ay import _chips
    m=Mesh()
    g=bays.rng(f"spall-{seed}")
    for j in range(9):
        x,y=g.uniform(-.45,.45,2) if j else (0,0)
        d=.44 if not j else g.uniform(.065,.24)
        h=d*g.uniform(.59,1.58)
        _chips(m,g,np.array([x,y,-.006]),(d,d*.72,h),.91,12)
        if j==0:
            m.solid((0,0,h*.36),(.53,.38,h*.72))
        for i in range(4):
            a=i*math.pi/2
            f=roots.direction(a)
            roots._wash(bays.m_cover(m),g,np.array([x,y,.011])+f*d*.61,
                        roots.direction(a+math.pi/2),-f,d*1.29,h*.98)
        if j<4:
            roots._ivy(m,g,np.array([x,y+.31*d,h*.71]),np.array([0.,1.,0.]),d*.66,h*.63)
    return m


def crown(seed):
    """A broken limb rooted in the stone lip, with epiphytes catching the light."""
    m=Mesh()
    g=bays.rng(f"rain-branch-{seed}")
    for i in range(3):
        t=np.linspace(0,1,18)
        lean=g.uniform(.09,.94)
        x=g.uniform(-.95,.95)+t*g.uniform(-.54,.54)
        y=.12+.18*np.sin(t*4+i)+lean*t**3
        z=-.32+t*g.uniform(1.66,3.6)
        p=np.column_stack([x,y,z])
        bays.root(m,p,g.uniform(.076,.117),.87,7)
        for j in (2,6,12,16):
            roots._canopy(bays.m_cover(m),g,p[j],g.uniform(.46,1.18))
        roots._ivy(m,g,p[3],np.array([0.,1.,0.]),.461,g.uniform(1.,2.36))
    return m


def salt(seed):
    """Mineral fans and hanging roots on the cracked half-buried capitals."""
    m=Mesh()
    g=bays.rng(f"pillar-heath-{seed}")
    for i in range(11):
        a=i*math.tau/11
        f=roots.direction(a)
        down=g.uniform(.36,1.36)
        z=np.linspace(0,-down,9)
        r=np.interp(z,[-1.36,-.62,-.3,0],[.39,.43,.547,.65])
        p=np.column_stack((r*np.cos(a+.09*np.sin(6*z)),r*np.sin(a+.09*np.sin(6*z)),z))
        bays.root(m,p,.023,.81,5)
        if g.random()<.72:
            roots._ivy(m,g,p[1],f,.34,down)
            roots._rosette(bays.m_cover(m),g,p[0],.312)
    return m


def heath(seed=0):
    """Torn turf at the edge of the buried apron. Same station as a well coping bay."""
    from stock import COVER
    from processional_ay import _chips
    m=Mesh()
    g=bays.rng(f"heath{seed}")
    t=np.linspace(0,1,29)[:,None]
    angle=np.linspace(-HALF,HALF,35)[None,:]
    start=(AP+.52)/np.cos(angle)
    r=start*(1-t)+t*11.8
    x,y=r*np.cos(angle),r*np.sin(angle)
    noise=.034*np.sin(5*x+7*y)+.021*np.cos(11*x-3*y)+g.uniform(-.021,.02,x.shape)
    z=.044+noise-.076*np.cos(t*math.pi/2)**18-.168*t**7
    z+=.073*np.sin(2*y-1.66*x)*np.sin(2*x+y)*np.sin(t*math.pi)
    z[:,[0,-1]]=.028-.164*t**7-.076*np.cos(t*math.pi/2)**18
    p=np.stack([x,y,z],2)
    uv=np.stack([y/3,.756+.236*np.abs((t*7)%2-1)+0*x],2)
    tone=g.uniform(.72,1.17,x.shape)*(.78+.17*np.cos(x+4*y)+.11*np.sin(3*x+7*y))
    m.grid(COVER,p,uv,tone[...,None]*[1.14,1.08,.97],True,flip=True)
    for i in range(48):
        j,k=g.integers(1,26),g.integers(1,33)
        at=p[j,k]
        if i<26:
            d=g.uniform(.019,.12)
            _chips(m,g,at-(0,0,.018),(d,d*.61,d*.54),.48,n=5)
        else:
            roots._fallen(m,g,at+(0,0,.014),np.array([0,0,1]),g.uniform(.05,.135))
    return m


def trail(seed=0):
    """Eroded silt between grass hummocks, feathering away on either side."""
    from stock import SILT
    from processional_ay import _chips
    g=bays.rng(f"path-{seed}")
    m=Mesh()
    t=np.linspace(0.,1.,47)[:,None]
    b=np.linspace(-1,1,23)[None,:]
    x=b*(1.16+.26*np.sin(t*16))+.19*np.sin(t*11)
    y=5*t+.072*np.sin(9*x)
    z=.028+.009*np.sin(12*y-4*x)+.012*np.cos(5*x+7*y)-.055*b**4
    z+=g.uniform(-.011,.011,x.shape)-.064*(2*t-1)**12
    p=np.stack([x,y,z],2)
    m.grid(SILT,p,p[:,:,:2]/4,g.uniform(.33,.67,x.shape)[...,None]*[1.,.78,.54],True)
    for j in range(48):
        at=p[g.integers(3,44),g.integers(2,21)]
        d=g.uniform(.011,.073)
        _chips(m,g,at,(d,d*.64,d*.42),.63,n=5)
    return m


def memory(pose=0):
    """A limestone anatomical study cut in relief on a dark niche back.
    It stays on the wall when the silver mounts are stripped. The separate
    posed bodies at the pins are reserved for the place.
    """
    m=Mesh()
    outline=bloom.outline(.66,.60,1.52,-.123,17)
    points=np.vstack((outline,[[-.6,-.123,0],[.6,-.123,0]]))
    m.poly(DARK,points[::-1],points[::-1,::2]/3.2,.57)
    bloom.lancet(m,1.22,2.21,-.106,r=.037)
    def bone(p,r=.021,sc=None,mat=WHITE):
        bloom.bead(m,np.array([(x,-.074+y,z) for x,z,y in p]),r,mat,
                   taper=sc,n=6,tone=np.tile([.97,.84,.59],(len(p),1)))
    # Twenty-one vertebrae, enlarged where the tail meets the hip.
    for j in range(21):
        z=.902+j*.035
        x=.026*math.sin(j*.31)
        m.lathe(WHITE,(x,-.069,0),[(.041,z),(.031,z+.016),(.04,z+.032)],7,.78)
    for q in (-1,1):
        for j in range(10):
            h=1.505-.031*j
            r=.129+.065*math.sin(j*.39)
            bone([(0,h,.003),(.64*q*r,h+.019,.009),(q*r,h-.027,.028),
                  (.86*q*r,h-.074,.061),(.19*q*r,h-.095,.073)],.013,
                 [1.,1.27,1.1,.91,.64])
        for i in range(2):
            bone([(0,.985,.008),(q*.145,1.049,.012),(q*.155,.976,.031),
                  (.084*q,.873,.043),(0,.891,.066)] if i==0 else
                 [(0,.927,.023),(.125*q,.989,.007),(.126*q,.893,.041),(.063*q,.85,.051)],.032)
        toe=q*(.18+.047*pose)
        knee=q*(.143-.025*pose)
        bone([(.098*q,.905,.051),(.113*q,.854,.046),(knee,.538,.074),(knee,.495,.08)],
             .031,[1.53,1.,.85,1.42])
        for j in (0,1):
            bone([(knee,.484,.073),(knee+.037*q*j,.429,.065),(toe+.032*q*j,.122,.014),(toe,.091,.022)],
                 .022 if j==0 else .012,[1.44,1.,.93,1.28])
        for i in range(4):
            bone([(toe,.092,.021),(toe+.023*(i-2),.047,.09),
                  (toe+.032*(i-2),.039,.125)],.012)
        shoulder=q*.218
        elbow=q*(.33+pose*.036)
        hand,high=((.06*q,1.37) if pose==0 else
                   (.46*q,1.588) if pose==1 or q>0 else (.23*q,.87))
        bone([(0,1.52,.01),(.13*q,1.56,.036),(shoulder,1.525,.059)])
        bone([(shoulder,1.52,.052),(.24*q,1.469,.061),(elbow,1.236,.061),
              (elbow,1.19,.064)],.024,[1.59,1.,.88,1.34])
        for i in (0,1):
            bone([(elbow,1.19,.07),(.88*elbow+.12*hand+.033*q*i,1.17+.15*(high-1.17),.088),
                  (hand+.017*q*i,high,.127)],.014,[1.55,.92,1.14])
        for i in range(4):
            bone([(hand,high,.128),(hand+.017*(i-2),high+.044,.14),
                  (hand+.023*(i-2),high+.09,.125)],.009)
    bone([(0,1.49,.085),(0,1.38,.087),(0,1.209,.089)],.019,[1.66,1.,.71])
    # Long jaw and paired brow ridges. The recesses are shadowed stone.
    m.lathe(WHITE,(0,-.02,0),[(.03,1.585),(.082,1.62),(.108,1.745),(.084,1.81),
                              (.036,1.839),(.002,1.844)],14,.88)
    for q in (-1,1):
        bone([(q*.088,1.68,.102),(q*.062,1.737,.068),(q*.137,1.84,.013),
              (q*.171,1.952,.008)],.04,[.87,1.33,.67,.05])
        bone([(q*.096,1.708,.135),(q*.061,1.716,.156),(q*.02,1.693,.146)],.029,mat=DARK)
        bone([(q*.076,1.657,.116),(q*.061,1.628,.212),(0,1.611,.221)],.034)
        bone([(q*.087,1.637,.072),(q*.042,1.561,.192),(0,1.562,.219)],.016)
        for i in range(4):
            bone([(q*.052,1.626,.181-.019*i),(q*.05,1.58,.181-.018*i)],.008,[1.1,.23])
    return m


def scale_fragment(seed=0):
    """The broken end of a projecting stone leaf. Bed the spine in fallen chips."""
    from processional_ay import _chips
    m=Mesh()
    g=bays.rng(f"leaf end-{seed}")
    # The fracture exposes the bottom of the chased groove.
    z=np.array([-.03,.07,.18,.32,.53,.69,.77])
    width=np.array([.51,.51,.488,.46,.39,.32,.26])
    depth=np.array([-.071,-.049,-.036,0,.066,.187,.265])
    u=np.linspace(-1,1,29)
    v=np.interp(abs(u),[0.,.12,.25,.54,.77,.85,.94,1.],[.128,.087,.057,.037,.074,.161,.169,.12])
    x=u*width[:,None]
    y=depth[:,None]+v
    h=z[:,None]+x*.49+g.normal(0,.013,x.shape)
    h[:2]=z[:2,None]
    h[-1]+=g.uniform(-.08,.07,len(u))
    face=np.stack([x,y,h],2)
    back=face.copy()
    back[:,:,1]=depth[:,None]-.212+.04*u*u
    tone=g.uniform(.72,1.12,x.shape)*(1.-np.exp(-np.maximum(0,h)*7)*.35)
    for p,s in ((face,True),(back,False)):
        m.grid(WHITE,p,p[...,[0,2]]/4,tone,back=s)
    for a,b,reverse in [(face[-1],back[-1],True),(face[:,0],back[:,0],True),
                         (face[:,-1],back[:,-1],False)]:
        p=np.stack([a,b])
        m.grid(FLOOD,p,(p[...,1:]+p[...,:1])/4,.68,back=reverse)
    for j in (2,5,19,23):
        roots._ivy(m,g,face[-1,j],np.array([0.,1.,0.]),.206,g.uniform(.23,.51))
    for i in range(29):
        x=g.uniform(-.74,.74)
        y=g.uniform(.205,.479)
        r=g.uniform(.026,.173)
        _chips(m,g,np.array([x,y,0]),(r,r*.72,r*.81),.81,n=7)
    m.solid((0.,.017,.21),(.86,.37,.42))
    return m
