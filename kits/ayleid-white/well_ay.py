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


def stair_pier():
    """A shallow impost where the last flight returns across two half piers."""
    m = Mesh()
    profile = bays.shaft(head=False)[:-1]
    profile.extend([(.311,3.21,"flutes"),(.361,3.27,"mould"),(.354,3.31,"mould"),
                    (.389,3.37,"knots"),(.392,3.43,"mould"),(.319,3.46,"plain"),
                    (.318,4.49,"plain"),(.309,4.50,"mould")])
    bays.spun(m,(0,0,0),profile,12,0,math.pi)
    m.solid((0,0,2.25),(.62,.62,4.5))
    return m


def spiral(n=5, seed=0, width=1.65):
    """Keep the walking hull of a wedge, roll the leading edge over a helical string."""
    m = W.spiral_step(n*.15, n, width)
    g = bays.rng(f"well-{seed}")
    r = AP-width
    def pt(a, radius, z):
        return np.array((radius*math.sin(a), AP-radius*math.cos(a), z))

    if n==5:
        # The circular fascia hides the old square-ended risers. Give each
        # block its own bed joint, sloped shoulder and worn overhanging nose.
        for xyz,_,colour,_ in m.parts[WHITE]:
            colour *= .56
        for xyz,_,colour,_ in m.parts[TRIM]:
            colour *= .49
    angles = np.linspace(-HALF, HALF, n+1)
    for i, (a,b) in enumerate(zip(angles, angles[1:])):
        z = (i+1)*.15
        p = np.linspace(pt(a,r,z-.04), pt(a,AP/math.cos(a),z-.04), 13)
        p[1:-1,2] -= g.uniform(0,.014,len(p)-2)
        bloom.bead(m,p,.039,FLOOD,(0,0,1),.83,depth=1.27)
        if n==5:
            # A continuous stone string under the ends. Roll the nose back to
            # meet the tread at the walking level and taper into the next bed.
            course = [(r+.015,-.36),(r-.032,-.345),(r-.058,-.29),
                      (r-.058,-.123),(r-.079,-.11),(r-.089,-.095),
                      (r-.083,-.084),(r-.066,-.077),(r-.082,-.059),
                      (r-.098,-.045),(r-.093,-.023),(r-.066,-.007),(r+.009,-.003)]
            run=np.linspace(a+.0006,b-.0006,8)
            wear=.005*np.sin(np.arange(8)*1.05+2*i)
            for j,((ra,ha),(rb,hb)) in enumerate(zip(course,course[1:])):
                line=np.array([[pt(t,rad+w,z+h+.45*w) for t,w in zip(run,wear)]
                               for rad,h in ((ra,ha),(rb,hb))])
                uv=np.stack(np.broadcast_arrays((run*r)[None,:],line[...,2]),axis=2)/4
                tone=(.23,.44,.6,.35,.84,.48,.28,.53,.73,.82,.68,.59)[j]
                m.grid(FLOOD if j>6 else WHITE,line,uv,tone,back=True)
            for t in (run[0],run[-1]):
                m.poly(TRIM,[pt(t,rad,z+h) for rad,h in course],col=.33)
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
            p.put(f"AyWellClimber{k}",lambda: bloom.hanging(k,2.47,2.2+.39*k),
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
    # Seven pierced returns echo the tall arch. Open the last split
    # around a blue heart and let the side faces of the jewel go cold.
    t=np.linspace(0,1,7)
    for i in range(7):
        a=math.tau*i/7
        for sign in (-1,1):
            q=a+sign*.292*np.sin(math.pi*t)
            r=.101+.159*np.sin(math.pi*.72*t)
            path=np.stack([r*np.cos(q),r*np.sin(q),1.84+.606*t],1)
            bloom.bead(m,path,.016,BRONZE.mat,roots.direction(a),.92,
                       taper=1.15-.75*t**3,n=4)
    W.crystal(m,(0,0,1.91),.92,.199,sides=8)
    from stock import WELK, QUARTZ
    rows=m.parts[WELK]
    for i in (21,19,17,15,13,11,9,7,5,3,1):
        xyz,uv,c,n=rows.pop(i)
        m._put(QUARTZ,xyz,uv,c*[.38,.63,.88],n)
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


def _seam_moss(m, g, patch, out):
    """Wrap clinging moss over the actual facets of a broken edge."""
    from stock import WASH
    from sheets import stains
    a,b,c,d=stains.cells()[g.choice(["moss","moss-2"])]
    uv=np.stack(np.meshgrid(np.linspace(a,c,patch.shape[1]),np.linspace(b,d,len(patch))),2)
    m.grid(WASH,patch+.0015*np.asarray(out),uv,1.86)


def _rift(face,tone,normal,steps,depth):
    """Cut a tapering channel in the actual grid, darkening its sheltered side."""
    for i,(row,col) in enumerate(steps):
        k = (1.-.85*i/len(steps))*(.68+.32*math.sin(i*7.41)**2)
        face[row,col] -= np.asarray(normal)*depth*k
        tone[row,col] *= 1.-.57*k


def _split_cap(m,g,h,seed):
    """Two halves of one fluted cap, sheared through a common ragged section."""
    z,y,u=np.meshgrid(np.linspace(0,1,14),np.linspace(-1,1,13),
                      np.array([0,.058,.16,.27,.38,.48,.55,.61,.68,.75,.82,.92,1.]),
                      indexing='ij')
    seam=(-.135+.226*z-.047*y)*(-1 if seed%2 else 1)+g.uniform(-.028,.028,(*z.shape[:2],1))
    # Cut sections are indexed from the fissure out to each shoulder.
    for s in (-1,1):
        wear=g.random(z.shape)**4
        rim=(abs(y)**10+u**12+(1-u)**12+z**15)
        loss=np.maximum(0,rim-1)*(.014+.046*wear)
        gap=.005+.012*(1-z)+.006*wear
        x=(1-u)*(seam+s*(gap+loss))+s*u*(.369-.046*z-loss)
        # The flutes rake outwards from the narrow root. Roll the high
        # beads back into their bed where the top surface has spalled.
        flute=np.interp(u,[0,.16,.38,.48,.55,.61,.68,.75,.82,1],
                        [0,.004,-.012,-.009,.039,.055,.05,.008,-.009,0])
        Y=y*(.254-.045*z-loss)+y**5*flute
        X=x+s*u**5*np.interp(abs(y),[0,.33,.5,.666,.833,1],[.041,-.012,.003,.044,.032,0])
        Z=-.031+z*(h+.015-.23*x+.058*Y-.041*s)-loss*z
        if seed%2:
            # Only one fluted shoulder survives on the low half of the block.
            Z-=z*(.123*(s>0)+.056*np.cos(8*x+3*Y)+.072*(1-u)**4)
            X+=.059*z*np.sin(7*Y)
        # Three dipping fracture planes intersect at the crest. Keep
        # horizontal shelves where a broad tool mark survives the split.
        chips=bays.rng(f"fracture {seed} {s}")
        a=chips.uniform(-.31,.35,3)
        b=chips.uniform(-.36,.32,3)
        datum=h-.033-.064*s
        limit=np.minimum.reduce([datum+.035*k+a[k]*X+b[k]*Y for k in range(3)])
        limit=np.maximum(limit,h*.52)
        spall=np.maximum(0,Z-limit)
        Z-=spall
        X-=s*spall*.49
        Y*=1.-spall*.65
        p=np.stack([X,Y,Z],3)+g.uniform(-.004,.004,(*z.shape,3))
        # A fault leaves the open seam and forks towards the top and side.
        # Sink the edge into the cheek so a dark cut has its own broken lip.
        side = 0 if s<0 else -1
        crack = [(11,1),(10,2),(10,3),(9,4),(8,4),(7,5),(6,6),(5,6),(4,7)]
        fork = [(9,4),(10,5),(10,6),(11,7),(12,7),(13,8)]
        moss=np.clip(.62-2.95*u+.19*np.sin(8*z+3*y)+.29*wear+.64*(1-z)**4,0,1)
        shade=(.56+.44*z+.36*flute/.055-.34*wear-.19*(1-u)**12)
        shade*=1.-.35*np.clip(spall*11,0,1)
        tone=shade[...,None]*[1.16,1.06,.87]*(1-moss[...,None]*[.63,.51,.83])
        _rift(p[:,side],tone[:,side],(0,s,0),crack,.042)
        _rift(p[:,side],tone[:,side],(0,s,0),fork,.025)
        for axis,index,back,uv in [(1,-1,True,[0,2]),(1,0,False,[0,2]),
                                  (2,-1,False,[1,2]),(2,0,True,[1,2]),
                                  (0,-1,False,[0,1])]:
            q=p.take(index,axis)
            inside=axis==2 and index==0
            c=tone.take(index,axis)*(.41 if inside else 1.)
            if axis==1 and index==side:
                c*=1-np.clip(.18+.24*np.cos(29*q[...,0:1]+17*q[...,2:3])-.65*q[...,2:3],0,.41)*[.83,.54,.97]
            m.grid(FLOOD if axis==0 or inside else WHITE,q,q[...,uv]/4,c,smooth=False,back=back^(s<0))
        # A broken double string and the remains of the arcade carved
        # between the lips. Follow the profile on both faces of the block.
        for j,sign in ((0,-1),(-1,1)):
            outward=np.array([0.,sign,0.])
            cheek=p[:,j]
            for level in (3,9):
                rim=cheek[level,1:]+.004*outward
                relief=bays.band("knots" if level==3 else "mould")
                q=np.stack([cheek[level-1,1:],rim+.013*outward,cheek[level+1,1:]])
                uv=np.stack(np.meshgrid(np.linspace(.04,.29,len(rim)),np.linspace(*relief,3)),2)
                m.grid(TRIM,q,uv,np.broadcast_to(np.array([.36,.96,.48])[:,None,None]*[1.,.92,.74],q.shape),back=s==sign)
            for col in (1,6):
                # A pointed lancet dies into the lower moulding. Sample
                # between the flutes so that the arc follows the cheek.
                from scipy.ndimage import map_coordinates
                t=np.linspace(-1,1,11)
                path=[8.-4.2*abs(t),col+2+2*np.sin(t*math.pi*.5)]
                line=np.stack([map_coordinates(v,path,order=1) for v in cheek.transpose(2,0,1)],1)
                bloom.bead(m,line,.013,WHITE,outward,.87,.56+.52*(1-t*t),4)
        _seam_moss(m,g,p[1:11,-1,:4],(0,1,0))
        _seam_moss(m,g,p[-1,5:,:4],(0,0,1))
        _seam_moss(m,g,p[:8,8:,-1],(s,0,0))



def shiver(seed=0):
    """Mossy spalls of the vault. One large slab splitting along the bed."""
    from processional_ay import _chips
    m=Mesh()
    g=bays.rng(f"spall-{seed}")
    h=.44*g.uniform(.59,1.58)
    m.solid((0,0,h*.36),(.53,.38,h*.72))
    _split_cap(m,g,h,seed)
    for i in range(4):
        a=i*math.pi/2
        f=roots.direction(a)
        roots._wash(bays.m_cover(m),g,np.array([0.,0.,.011])+f*(.316 if i%2 else .39),
                    roots.direction(a+math.pi/2),-f,.48,h*.68)
    for i in range(51):
        a=g.uniform(0,math.tau)
        r=g.uniform(.91,1.16)
        at=roots.direction(a)*[.49*r,.4*r,0]
        d=g.uniform(.043,.112) if i<7 else g.uniform(.006,.049)
        _chips(m,g,at,(d,.68*d,d*g.uniform(.39,1.26)),g.uniform(.66,1.06),n=5,rolled=False)
    return m


def crown(seed):
    """A broken limb rooted in the stone lip, with epiphytes catching the light."""
    m=Mesh()
    g=bays.rng(f"rain-branch-{seed}")
    for i in range(2):
        t=np.linspace(0.,1.,28)
        lean=g.uniform(.48,1.47)
        x=g.uniform(-.81,.81)+t*g.uniform(-1.11,1.16)+.13*np.sin(6*t+seed)
        y=.04+.12*np.sin(t*4+i)+lean*t**1.52
        z=-.19+t*g.uniform(1.41,2.35)-(.18+.28*i)*t**4+.11*np.sin(t*7.5)
        p=np.column_stack([x,y,z])
        bays.root(m,p,g.uniform(.055,.092),.84,7)
        for j in (5,10,14,21,26):
            u=np.linspace(0,1,8)
            side=(-1)**(i+j)
            tip=p[j]+np.column_stack([u*(side*g.uniform(.31,.84)),
                                     .12*np.sin(math.pi*u)+u*g.uniform(-.38,.51),
                                     u*g.uniform(.1,.86)+.06*np.sin(6*u)])
            bays.root(m,tip,.024,.78,5)
            roots._canopy(bays.m_cover(m),g,tip[-1],g.uniform(.56,1.06))
            roots._canopy(bays.m_cover(m),g,p[j],g.uniform(.31,.65))
            roots._ivy(m,g,tip[-1],np.array([0.,1.,0.]),g.uniform(.18,.35),g.uniform(.39,1.29))
        roots._ivy(m,g,p[3],np.array([0.,1.,0.]),.265,g.uniform(.68,1.53))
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
    t=np.linspace(0,1,21)[:,None]
    angle=np.linspace(-HALF,HALF,27)[None,:]
    start=(AP+.52)/np.cos(angle)
    r=start*(1-t)+t*11.8
    x,y=r*np.cos(angle),r*np.sin(angle)
    noise=.024*np.sin(5*x+7*y)+.016*np.cos(11*x-3*y)+g.uniform(-.018,.018,x.shape)
    z=.044+noise-(.049+.026*np.sin(7*y+x))*np.cos(t*math.pi/2)**18-.168*t**7
    z+=.073*np.sin(2*y-1.66*x)*np.sin(2*x+y)*np.sin(t*math.pi)
    z[:,[0,-1]]=.028-.164*t**7-.076*np.cos(t*math.pi/2)**18
    p=np.stack([x,y,z],2)
    # Fold the turf row at mesh stations. A fold inside a panel
    # interpolates across two equal UVs and stretches a single texel.
    arc=np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=2),axis=0)
    arc=np.pad(arc,((1,0),(0,0)))
    v=np.empty_like(x)
    for i in range(0,20,2):
        f=(arc[i:i+3]-arc[i])/(arc[i+2]-arc[i])
        v[i:i+3]=.756+.236*(f if i%4 else 1-f)
    uv=np.stack([y/2.7+.046*np.sin(3*x+y)+seed*.21,v],2)
    tone=g.uniform(.72,1.17,x.shape)*(.78+.17*np.cos(x+4*y)+.11*np.sin(3*x+7*y))
    m.grid(COVER,p,uv,tone[...,None]*[1.14,1.08,.97],True,flip=True)
    for i in range(48):
        j,k=g.integers(1,19),g.integers(1,25)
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
    def bone(p,r=.021,sc=None,n=6):
        bloom.bead(m,np.array([(x,-.074+y,z) for x,z,y in p]),r,WHITE,
                   taper=sc,n=n,tone=np.tile([.97,.84,.59],(len(p),1)))
    # Twenty-one vertebrae, enlarged where the tail meets the hip.
    for j in range(21):
        z=.902+j*.035
        x=.026*math.sin(j*.31)
        m.lathe(WHITE,(x,-.069,0),[(.041,z),(.031,z+.016),(.04,z+.032)],7,.78)
    for q in (-1,1):
        # Half hoops sweep away from the spine, then turn forward to
        # the sternum. The lower three fall short of the breastbone.
        for j in range(10):
            h=1.505-.031*j
            r=.125+.069*math.sin(j*.36)
            end=math.pi-.04-.19*max(0,j-6)
            a=np.linspace(0,end,10)
            fall=(1-np.cos(a))*.5
            path=list(zip(q*r*np.sin(a), h+.018*np.sin(2*a)-(.092+.003*j)*fall,
                          .004+.079*fall))
            bone(path,.0135,1+.16*np.sin(a)-.36*fall,n=4)

        # From acetabulum to iliac crest, a cupped fan with a rolled
        # lip. Each horizontal section has a front and a return.
        wings=[]
        for x,z,width,depth,thick in (
                (.103,.883,.015,.037,.012),(.099,.918,.048,.044,.039),
                (.078,.950,.061,.037,.029),(.082,.987,.078,.032,.016),
                (.092,1.016,.078,.036,.024),(.099,1.024,.069,.037,.012),
                (.101,1.026,.062,.036,0.)):
            t=np.linspace(0,2*math.pi,13)
            u=np.cos(t)
            wings.append(np.column_stack((q*(x+width*u),
                depth-.074+thick*np.sin(t)+.025*u*u,
                z+width*u*.46+.013*(1-u*u))))
        wing=np.array(wings)
        m.grid(WHITE,wing,wing[:,:,[0,2]]/3.2,.86,back=q<0)
        bone([(q*.114,.93,.048),(q*.111,.884,.053),(q*.087,.849,.057),
              (q*.054,.837,.067),(q*.024,.858,.078),(0,.882,.08)],
             .019,[1.6,1.2,1.,.79,.91,1.19])
        bone([(q*.106,.926,.054),(q*.071,.913,.076),(q*.032,.895,.084),
              (0,.88,.08)],.018,[1.42,.82,.91,1.23])
        toe=q*(.18+.047*pose)
        knee=q*(.143-.025*pose)
        bone([(.098*q,.905,.051),(.113*q,.854,.046),(knee,.538,.074),(knee,.481,.076)],
             .031,[1.53,1.,.85,1.42])
        for j in (0,1):
            bone([(knee,.502,.075),(knee+.037*q*j,.429,.065),(toe+.032*q*j,.122,.014),(toe,.091,.022)],
                 .022 if j==0 else .012,[1.68,1.,.93,1.28])
        for i in range(4):
            bone([(toe,.092,.021),(toe+.023*(i-2),.047,.09),
                  (toe+.032*(i-2),.039,.125)],.012)
        shoulder=q*.218
        elbow=q*(.33+pose*.036)
        hand,high=((.06*q,1.37) if pose==0 else
                   (.46*q,1.588) if pose==1 or q>0 else (.23*q,.87))
        bone([(0,1.52,.01),(.13*q,1.56,.036),(shoulder,1.525,.059)])
        bone([(shoulder,1.52,.052),(.236*q,1.469,.061),
              (.76*shoulder+.24*elbow,1.393,.074),
              (.29*shoulder+.71*elbow,1.305,.069),(elbow,1.236,.061),
              (elbow,1.19,.064)],.024,[1.59,1.,1.04,.75,.88,1.34])
        for i in (0,1):
            bone([(elbow,1.19,.07),(.88*elbow+.12*hand+.033*q*i,1.17+.15*(high-1.17),.088),
                  (hand+.017*q*i,high,.127)],.014,[1.55,.92,1.14])
        # Splay from the wrist, swelling at each knuckle. Fold the
        # lowered hand down and bring the opposed thumb to the front.
        sign=1 if high>1 else -1
        def digit(rows,taper):
            bone([(hand+q*x,high+sign*z,y) for x,z,y in rows],.009,taper,n=4)
        for i,length in enumerate((.072,.083,.076,.053)):
            x=(i-1.5)*.021
            curl=.009*i
            digit([(.25*x,.0,.127),(.71*x,.028,.142),(x,.051,.148),
                   (1.22*x,.051+.24*length,.152),(1.47*x,.051+.48*length,.154-curl*.32),
                   (1.69*x,.051+.77*length,.144-curl*.67),
                   (1.78*x,.051+length,.128-curl)],
                  [1.21,.68,1.13,.67,.94,.78,.18])
        digit([(0,0,.127),(.026,.015,.154),(.046,.036,.163),
               (.057,.055,.158),(.058,.068,.141)],[1.45,.91,1.19,.81,.18])
    bone([(0,1.49,.085),(0,1.38,.087),(0,1.209,.089)],.019,[1.66,1.,.71])
    # One limestone skin from the nasal bridge through both hollows to
    # the temples. Horizontal sections in mm, rising toward the outer
    # brow. The cheek flows forward into the long upper jaw.
    sections = [
        # z, half width, rise, depths from midline to temple
        (1585,   0,  0, [-39]*8),
        (1620,  82,  0, [ 25, 24, 22, 19, 15, 10, -5,-39]),
        (1655,  97,  3, [105, 97, 79, 68, 63, 55, 30,-39]),
        (1680, 106,  5, [ 98, 85, 72, 63, 61, 56, 39,-39]),
        (1691, 107, 10, [ 90, 74, 58, 45, 48, 58, 43,-39]),
        (1707, 107, 14, [ 82, 68, 43, 36, 39, 54, 46,-39]),
        (1721, 108, 18, [ 79, 71, 54, 43, 48, 59, 43,-39]),
        (1733, 108, 17, [ 77, 78, 84, 83, 74, 60, 37,-39]),
        (1751, 107, 10, [ 69, 70, 71, 69, 60, 48, 25,-39]),
        (1800,  91,  0, [ 43, 41, 38, 33, 25, 15, -3,-39]),
        (1833,  51,  0, [  5,  4,  2, -1, -5,-12,-21,-39]),
        (1844,   0,  0, [-39]*8)]
    head=[]
    shade=[]
    arc=np.linspace(0,math.pi,7)
    for z,r,rise,depth in sections:
        x=r*np.array([0,.16,.31,.47,.63,.78,.93,1])
        h=z+rise*np.array([0,.08,.21,.46,.79,1,.77,0])
        # Continue clockwise from the nose, keeping the original bed.
        rear=np.column_stack((r*np.cos(arc),-39-.799*r*np.sin(arc),np.full(7,z)))
        face=np.column_stack((x,depth,h))
        head.append(np.vstack((face[:-1],rear,face[-2::-1]*[-1,1,1])))
        # Grade occlusion down the carved walls on the same stone.
        tone=np.full(8,.88)
        if 1680 <= z <= 1733:
            tone[1:6]=np.interp(depth[1:6],[36,49,62,74],[.19,.39,.77,.88])
        shade.append(np.r_[tone[:-1],np.full(7,.88),tone[-2::-1]])
    head=np.array(head)*.001
    run=np.cumsum(np.linalg.norm(np.diff(head[5],axis=0),axis=1))
    meridian=np.linalg.norm(np.diff(head,axis=0),axis=2).cumsum(axis=0)
    v=np.vstack((np.zeros(head.shape[1]),meridian))
    uv=np.stack(np.broadcast_arrays(np.r_[0,run],v),axis=2)/3.2
    m.grid(WHITE,head,uv,shade,back=True)
    for q in (-1,1):
        # Bed the horn root behind the hollow.
        bone([(q*.088,1.68,.056),(q*.062,1.737,.068),(q*.137,1.84,.013),
              (q*.171,1.952,.008)],.04,[.87,1.33,.67,.05])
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
    t=np.linspace(0,1,16)[:,None]
    u=np.linspace(-1,1,33)
    width=.51-.25*t**2
    depth=-.071+.13*t+.206*t**4
    v=np.interp(abs(u),[0.,.12,.25,.54,.77,.85,.94,1.],[.128,.087,.057,.037,.074,.161,.169,.12])
    x=u*width
    y=depth+v
    h=-.03+.798*t+x*.49*np.minimum(1.,t*2)+g.normal(0,.006,x.shape)
    # A diagonal break through the raised spine widens into a V at the crown.
    split=np.array([6,7,7,8,10,10,11,13,14,14,15,17,17,18,19,19])
    gap=abs(np.arange(len(u))-split[:,None])
    cut=np.exp(-gap**2*.91)*t**1.6
    if seed%2:
        h-=t**2*(.15+.29*u+.071*np.cos(7*u))
    # A long fresh cleavage crossed by two chips, with the rolled
    # arris intact at one end. Keep the fracture coherent between samples.
    spall=np.interp(u,[-1,-.74,-.58,-.32,-.23,-.19,.12,.28,.4,.53,.69,.8,1],
                    [.041,.029,.053,.064,.131,.086,.067,.113,.049,.028,.021,.077,.055])
    h-=t**7*(spall+g.uniform(.001,.012,x.shape)+.106*cut)
    face=np.stack([x,y-.105*cut,h],2)
    back=face.copy()
    back[:,:,1]=depth-.212+.04*u*u+.067*cut-.056*np.exp(-((abs(u)-.63)/.106)**2)
    stain=np.clip(.81-1.9*t+.73*cut+.32*np.cos(14*u+4*t)+g.uniform(-.26,.23,x.shape),0,1)
    tone=(g.uniform(.81,1.09,x.shape)-.53*cut)[...,None]*(1-stain[...,None]*[.76,.63,.89])
    for panel,sign in ((face,1),(back,-1)):
        _rift(panel,tone,(0,sign,0),[(11,17),(10,18),(9,19),(9,20),(8,21),(8,22),
                                  (7,23),(6,24),(5,25),(4,25),(3,26)],.045)
        _rift(panel,tone,(0,sign,0),[(8,22),(9,23),(10,24),(10,25),(11,26),(12,26),
                                  (13,27),(14,28),(15,28)],.033)
        _rift(panel,tone,(0,sign,0),[(8,14),(8,13),(7,12),(6,11),(6,10),(5,9),(5,8)],.025)
        # A paired lily rises from the moulding beside the fracture.
        for start in (1,17):
            for wing in (-1,1):
                cols=start+7+wing*np.array([0,2,4,5,5,4,3,2,1,0])
                vine=panel[np.arange(3,13),cols]
                bloom.bead(m,vine,.019,WHITE,(0,sign,0),.8,
                           [.43,.79,.96,.92,.7,.64,.85,1.,.71,.21],4)
        # Surviving arrises at each side of the carving, broken at the tip.
        for col in (5,26):
            bloom.bead(m,panel[2:14,col],.014,TRIM,(0,sign,0),.71,
                       np.array([.6,.9,1,.91,.62,.34,.81,1,1,.77,.3,.09]),5)
    for p,s in ((face,True),(back,False)):
        m.grid(WHITE,p,p[...,[0,2]]/4,tone,back=s)
        _seam_moss(m,g,p[8:,13:21],(0,1 if s else -1,0))
        _seam_moss(m,g,p[:7,24:],(0,1 if s else -1,0))
        bloom.bead(m,p[np.arange(6,16),split[6:]],.002,WHITE,(0,1,0),.43,np.linspace(.13,1.32,10),4)
    crown=np.linspace(face[-1],back[-1],7)
    crown[1:-1,:,2]+=g.uniform(-.009,.006,(5,len(u)))
    crown[1:-1,:,2]-=np.minimum.outer([.025,.046,.043,.023,.005],spall)*.7
    m.grid(FLOOD,crown,(crown[...,:2]+.46*crown[...,2:])/4,tone[-1:,:,:].repeat(7,0)*.73,False,back=True)
    _seam_moss(m,g,crown[:,15:22],(0,0,1))
    for j in (0,-1):
        p=np.stack([face[:,j],back[:,j]])
        m.grid(WHITE,p,p[...,1:]/4,.76,back=j==0)
    for j in (2,23):
        roots._ivy(m,g,face[-1,j],np.array([0.,1.,0.]),.153,g.uniform(.21,.32))
    for i in range(37):
        x=g.uniform(-.74,.74)
        y=g.uniform(.205,.479)
        r=g.uniform(.026,.105) if i<18 else g.uniform(.012,.052)
        _chips(m,g,np.array([x,y,0]),(r,r*.72,r*.81),.81,n=5,rolled=i<4)
    for _ in range(32):
        x,y=g.uniform(-.58,.58),g.uniform(.15,.64)
        r=g.uniform(.004,.027)
        _chips(m,g,np.array([x,y,0]),(r,r*.78,r*.61),g.uniform(.36,1.),n=4)
    m.solid((0.,.017,.21),(.86,.37,.42))
    return m


def drip_edge(seed,span,drop):
    """A thin root mat joins the coping and trails in unequal tassels."""
    m=Mesh()
    g=bays.rng('well-lace-'+str(seed))
    v=np.array([0.,1.,0.])
    for i in range(4+seed%3):
        x=g.uniform(-span*.43,span*.43)
        reach=drop*g.uniform(.46,1.29)
        sway=g.uniform(-.31,.31)
        t=np.linspace(0.,1.,18)
        u=.037*np.cos(16*t+i)+.059*np.sin(t*8+seed)
        path=np.stack([x+sway*t+u,.112+.18*np.sin(2.27*t)+.07*t*t,
                       .052-t*reach],1)
        path[0,1]=-.107
        bays.root(m,path,g.uniform(.011,.021),.89,5)
        for j in (2,6,11,15):
            side=(-1)**(i+j)
            f=np.linspace(0,1,6)
            d=g.uniform(.083,.242)
            twig=path[j]+np.stack([side*d*np.sin(f*1.9),.062*f,
                                    d*(.19*np.sin(f*4)-f*f)],1)
            bays.root(m,twig,.006,.95,4)
            roots._ivy(m,g,twig[-1],v,g.uniform(.066,.161),g.uniform(.11,.45))
        roots._canopy(bays.m_cover(m),g,path[2],g.uniform(.24,.57))
    # The joints between the heavy roots carry finer, free-hanging runners
    # round the ring. They are rooted in the actual inner edge of the rim.
    for i in range(7):
        f=np.linspace(0,1,14)
        if (i+seed*3)%9 in (2,3):
            continue
        x=(i-3)*.326+g.uniform(-.143,.143)
        start=3.78-math.sqrt(3.78**2-x*x)
        arc=x+.047*np.sin(12*f+i)+g.uniform(-.19,.19)*f
        reach=g.uniform(.53,2.21)*(.55,1.37,.83,1.05)[seed%4]
        vine=np.stack([arc,start+.084+.114*np.sin(3*f)+.072*f,
                       .043-reach*f],1)
        vine[0,1]=start-.083
        bays.root(m,vine,.009,.93,4)
        for j in (3,7,11):
            roots._ivy(m,g,vine[j],v,.094,g.uniform(.19,.44))
    return m


def foothold(seed):
    """Roots follow the column foot before turning into the nearest bed joint."""
    m=bloom.tendril(6.,seed)
    g=bays.rng('foot-lock-'+str(seed))
    for i in range(5):
        a=g.uniform(.39,2.79)
        f=roots.direction(a)
        side=roots.direction(a+math.pi/2)
        t=np.linspace(0,1,12)[:,None]
        path=(f*(.27+g.uniform(.63,1.07)*t)+side*.104*np.sin(t*10+i)
              +np.array([0.,0.,1.])*(.83*(1-t)**5+.018-.04*t**8))
        bays.root(m,path,g.uniform(.016,.034),.65,5)
        for j in range(3,10):
            c=path[j]
            v=side*g.uniform(.037,.18)
            roots.lock(bays.m_cover(m),c-v,c+v,f*.17,'moss',N=(0,0,1))
            if j<6:
                roots._ivy(m,g,c,f,.115,max(.041,c[2]-.016))
    return m


def rain_root(reach=2.,height=6.24,seed=0):
    """Hang from the broken coping at (0,reach,height), leaving the last
    drop point at the origin. Bow inwards clear of the turning stair."""
    m=Mesh()
    g=bays.rng(f"drip-{seed}")
    # The last feeder comes to a point over the mouth of its jar.
    t=np.linspace(0,1,49)**1.42
    x=.14*np.sin(9*t)*np.sin(t*math.pi)
    x+=.047*np.sin(t*31+seed)*np.sin(math.pi*t**.61)**2
    y=reach*t**6-.16*np.sin(t*math.pi)**2
    p=np.stack([x,y,height*t],axis=1)
    for j in range(3):
        a=13*t+j*math.tau/3
        d=(.008+.069*t)[:,None]*np.stack([np.cos(a),np.sin(a),0*t],axis=1)
        strand=p+d
        strand[:,2]+=j*.094*(1.-t)**5
        strand[:,0]+=.069*math.sin(seed+j*2.4)*np.sin(23*t)*np.exp(-7*t)
        bloom.bead(m,strand,.061,DARK,normal=(1,0,0),n=6,taper=.012+.988*t**.67,tone=.64)
        for i in (11+j,17+2*j):
            u=np.linspace(0.,1.,11)
            fall=strand[i]+np.outer(.093*np.sin(u*4.8+j)*u,roots.direction(i))
            fall[:,2]-=u*(.27+.18*math.sin(seed+i))
            bloom.bead(m,fall,.016,DARK,normal=(1,0,0),n=5,taper=1.-.97*u,tone=.73)
        roots._ivy(m,g,strand[14+j],roots.direction(j*2.2),.118,.21+.078*j)
    for i in (18,27,36,43):
        roots._ivy(m,g,p[i],np.array([0.,-1.,0.]),.14+.17*t[i],g.uniform(.22,.87))
    return m


def runnel(reach=.8):
    """The tongue of a gallery cornice carries water to the centre of a bowl.
    Origin at outlet. The back at y=reach keys into the wall."""
    m=Mesh()
    for i in (-1,1):
        a=np.linspace(0,1,18)
        y=reach*a
        x=i*(.051+.182*a)
        z=.04+.12*a-.58*a**5
        bloom.bead(m,np.stack([x,y,z],axis=1),.066,WHITE,normal=(1,0,0),taper=.57+1.1*a)
        bloom.folio(m,(x[-1],reach,-.5),(x[0],0.,.06),(0,-1,0),.095,.043,.069)
    for r in (.064,.096):
        m.lathe(BRONZE.mat,(0,0,0),[(r*.86,.0),(r,.027),(r,.05),(r*.73,.069)],16,.76)
    m.lathe(DARK,(0,0,0),[(.05,.004),(.036,.103),(.001,.104)],12,.26)
    return m


def calyx(tier, quarter, seed=4):
    """Two pointed bracts of a stone lotus. A thin hollow behind each raised
    rim doubles inwards. The point returns to its shaft above the groove."""
    from processional_ay import _pitted
    m=Mesh()
    g=bays.rng(f"bract-{seed}-{tier}-{quarter}")
    for blade in range(2):
        a=(2*quarter+blade+tier*.5)*math.pi/4+.09
        f=roots.direction(a)
        side=roots.direction(a+math.pi/2)
        t=np.linspace(0,1,17)[:,None]
        # Pointed throughout the upper third. The outer tablet curls
        # inwards and meets the stem behind the rear set of leaves.
        scale=(1.23 if tier else .661)*g.uniform(.92,1.04)
        w=.366*(.74+.31*np.sin(t*math.pi)-.736*t**2.43)
        u=np.array([0,.047,.098,.176,.34,.55,.71,.79,.84,.89,.95,.989,1.])
        u=np.r_[-u[:0:-1],u]
        depth=np.array([.036,.033,.014,.003,-.014,-.023,-.019,-.007,.018,.039,.044,.022,-.11])
        depth=np.r_[depth[:0:-1],depth]
        z=.216+t*(scale-.04)
        mid=.842+.095*np.sin(math.pi*t)-.12*tier-.019*t-.062*t**13+.061*(1-tier)*t**4
        edge=.012*g.normal(size=(len(t),len(u)))
        damage=np.clip((abs(u)-.78)*5,0.,1.)*(g.random(edge.shape)**7)
        # A recessed vein with a raised, chipped rim. Creep inward for a
        # short distance at the break while retaining the return into stone.
        lip=np.exp(-((abs(u)-.93)/.078)**2)
        bite=g.uniform(.29,.86)
        loss=np.exp(-((t-bite)/.093)**2-((u-g.choice([-1.,1.])*.92)/.22)**2)
        r=mid+(depth*1.63+.029*lip)*np.minimum(1.,w/.145)+.36*edge-.044*damage-.066*loss
        r[:,[0,-1]]=.625
        r[-1]=np.linspace(.615,.707,r.shape[1])
        off=w*u+.037*t*np.sin(4*t+a)
        p=(np.sqrt(np.maximum(.16,r**2-off**2))[...,None]*f+
           off[...,None]*side+(z+.29*edge-.039*damage)[...,None]*(0,0,1))
        # Wrap the grain around the return as it enters the joint.
        arc=np.cumsum(np.linalg.norm(np.diff(p,axis=1),axis=2),axis=1)
        arc=np.pad(arc,((0,0),(1,0)))
        uv=np.stack([(arc-arc[:,12:13])/2.25+.24*blade,(z+.15*edge)/2.25+.27*tier+.13*quarter],2)
        age=np.clip(.54-1.4*t+.36*np.sin(5*u+3*a+t)+g.uniform(-.1,.1,edge.shape),0,1)
        seam=np.exp(-((abs(u)-.69)/.119)**2)
        # Damp follows the hollow and pools behind each break.
        age=np.clip(age*.74+seam*(.46-.27*t)+.58*loss+.19*damage,0,1)
        tone=(.88+5.71*depth-.49*damage-.39*t**13-.17*tier*(1-t))[...,None]*[1.14,1.,.76]
        tone*=1-age[...,None]*[.82,.65,.9]
        # Split the rim in the actual stone, tapering to a hairline.
        if g.random()<.68:
            x0=g.choice([-1.,1.])*u
            line=bite+.23*(x0-.86)+.02*g.normal(size=x0.shape)
            cut=np.exp(-((line-t)/.043)**2)*np.clip(x0+.21,0.,1.)
            p-=.027*cut[...,None]*f
            tone*=1-.68*cut[...,None]
        # Finish the arris with a double quirk. The outer bead rolls
        # into the socket, leaving a dark wedge between successive leaves.
        notch=np.exp(-((abs(u)-.79)/.042)**2)
        bright=np.exp(-((abs(u)-.89)/.057)**2)
        tone*=(1.-.58*notch+.32*bright)[...,None]
        tone*=1-.48*np.exp(-((t-.08)/.066)**2)[...,None]
        p+=(.019*bright-.022*notch)[...,None]*f*np.sin(math.pi*t)[...,None]
        _pitted(m,WHITE,p,uv,tone,g,66,.007,True)
        for j in (3,21):
            # A narrow roll follows the edge down to the heel. Vary its
            # thickness across the same spalls as the larger cut.
            taper=(.77+.21*np.cos(11*t[:,0]+a))*(1.-.86*loss[:,j])
            taper[-2:]=(.58,.09)
            # Carry the roll into the socket instead of terminating
            # above it. Give it the station from the straightest run.
            bend=np.linalg.norm(np.diff(p[:9,j],2,axis=0),axis=1)
            keep=np.arange(len(p))!=1+bend.argmin()
            bloom.bead(m,p[keep,j],.013,WHITE,f,.92,taper[keep],5)
        cover=bays.m_cover(m)
        for j in (6,18):
            for _ in range(g.integers(2,6)):
                c=p[int(g.integers(1,10)),j]-.006*f
                w=side*g.uniform(.015,.043)
                roots.lock(cover,c-w,c+w,f*.033-(0,0,g.uniform(.048,.14)),
                           'beard',bow=.019,N=f,col=1.75)
        # Each clump spans only a few centimetres, on a different level
        # of the arris. Leave worn stone visible between the roots.
        for j in (4,9,15,20):
            for _ in range(g.integers(1,5)):
                c=p[int(g.integers(1,7)),j]-.005*f
                w=side*g.uniform(.014,.047)
                roots.lock(cover,c-w,c+w,f*.018-(0,0,g.uniform(.036,.093)),
                           'moss',bow=.009,N=f,col=g.uniform(.77,1.22))
    return m


def plinth_ring(seed=4):
    """Rolled course beneath the two ranks of bracts. Side cut with weathered reeds."""
    from processional_ay import _pitted
    m=Mesh()
    g=bays.rng(f"low-bed-{seed}")
    a=np.linspace(0,math.tau,113)[None,:]
    r,z=np.array([(.92,-.47),(.98,.06),(1.034,.098),(1.028,.123),(.921,.137),
                  (.923,.15),(1.016,.162),(1.019,.191),(.989,.215),(.69,.229)]).T
    erode=.044*g.random((len(r),a.size))**5
    erode[:,-1]=erode[:,0]
    R=r[:,None]-erode
    p=np.stack([R*np.cos(a),R*np.sin(a),z[:,None]-.32*erode],2)
    uv=np.stack(np.broadcast_arrays(a*.24,z[:,None]/4),2)
    tide=np.clip(1.24-5.6*z[:,None]+.17*np.cos(a*12)+.25*np.cos(a*23)+erode*7,.14,1.)
    tint=(1-tide[...,None]*[.81,.74,.91])*[1.,.91,.75]
    tint*=np.array([.45,.72,1.19,1.27,.32,.39,.81,1.33,1.18,.54])[:,None,None]
    _pitted(m,WHITE,p,uv,tint,g,210,.021,True)
    return m


def lace(seed):
    """Fine vines root in the upper joints and pour down the face of the well."""
    m=Mesh()
    g=bays.rng(f"rain threads {seed}")
    for j in range(13):
        x=g.uniform(-1.26,1.26)
        u=np.array([-x/3.89,math.sqrt(1-(x/3.89)**2),0])
        base=np.array([x,3.89*(1-u[1]),0])
        drop=g.uniform(.53,3.64)*(.84,.63,1.,1.29)[seed]
        t=np.linspace(0.,1.,17)
        arc=.13*np.sin(t*9+j)+.21*t*g.normal()
        path=base+u*(.04+.43*np.sin(t[:,None]*2.04)+.17*t[:,None]**.4)
        path[:,0]+=arc
        path[:,2]-=drop*t
        path[0]=base-.11*u
        path[1]=(path[0]+path[2])*.5+[0.,0.,.11]
        bays.root(m,path,g.uniform(.006,.017),.80,4)
        for i in range(2,16,2):
            if g.random()<.75:
                roots._ivy(m,g,path[i],u,g.uniform(.072,.183),g.uniform(.15,.52))
        if j%2:
            roots._canopy(bays.m_cover(m),g,path[2],g.uniform(.31,.58))
    return m


def jamb_creepers(seed=33):
    """Climb the return between two pointed leaves, with side shoots in the joints."""
    m=bloom.jamb_growth(seed=seed)
    g=bays.rng(f"court arch roots {seed}")
    for sign in (-1,1):
        for i in range(4):
            t=np.linspace(0.,1.,24)
            h=(3.17,2.44,2.95,1.85)[i]+.23*sign
            z=h*(1-t)+.024
            x=sign*(1.018+.081*i+.053*np.cos(t*14+i)-.43*np.maximum(0,z-2.47))
            y=.178+.048*np.sin(10*t+sign*i)+.088*t**6
            y[0]=.06
            p=np.stack([x,y,z],1)
            bays.root(m,p,.014+.003*i,.79,5)
            for j in (3,5,9,12,16,21):
                if g.random()<.24:
                    continue
                roots._ivy(m,g,p[j],np.array([0.,1.,0.]),g.uniform(.076,.22),min(z[j],g.uniform(.23,.64)))
            roots._wash(bays.m_cover(m),g,p[-1],np.array([1.,0.,0.]),np.array([0.,-1.,0.]),.32,.25)
    return m


def grit(seed):
    """Fine shell and marble splinters in the lee of the fallen block."""
    from processional_ay import _chips
    m=Mesh()
    g=bays.rng(f"dust {seed}")
    for i in range(8):
        angle=g.uniform(0,math.tau)
        centre=roots.direction(angle)*g.uniform(.38,.74)
        for j in range(24):
            p=centre+g.normal(0,.12,3)*[1.,1.,0.]
            p[2]=.001
            r=g.uniform(.004,.026) if j else g.uniform(.039,.075)
            _chips(m,g,p,(r,r*g.uniform(.27,.84),r*g.uniform(.16,.65)),g.uniform(.43,1.02),n=4)
    return m


def damp_skirt(seed):
    """Roots cling to the splay at the foot and then run flat into the flag joints."""
    m=Mesh()
    g=bays.rng(f"wet collar {seed}")
    cover=bays.m_cover(m)
    for i in range(7):
        a=g.uniform(.21,math.pi-.21)
        v=roots.direction(a)
        side=roots.direction(a+math.pi/2)
        length=g.uniform(.56,1.44)
        t=np.linspace(0,1,19)
        angle=a+.21*np.sin(t*4+i)+.08*np.cos(t*11)
        z=length*(1-t)**1.54
        r=np.interp(z,[0,.24,.45,.65,1.08,1.44],[.665,.625,.525,.472,.414,.398])
        r*=1+.051*np.cos(angle*12)
        r+=.43*t**9
        p=np.stack([np.cos(angle)*r,np.sin(angle)*r,z+.009],1)
        p[0,:2]*=.82
        p[-1,2]=-.012
        bays.root(m,p,g.uniform(.009,.026),.79,5)
        for j in (4,7,9,10,12,13,14,16):
            w=side*g.uniform(.051,.169)
            roots.lock(cover,p[j]-w,p[j]+w,p[j+2]-p[j]+v*.022,'moss',
                       N=unit(v+[0,0,t[j]]),bow=.037,col=g.uniform(.81,1.11))
        roots._wash(cover,g,p[16],side,-v,.31,.14)
        if i%2:
            roots._ivy(m,g,p[11],v,.177,.21)
    return m
