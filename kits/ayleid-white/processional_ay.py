"""The lapidary's porch. Widths in metres, fittings face +Y."""
import math
import numpy as np

import bays
import works_ay as W
from bloom_ay import bead, folio, outline
from stock import WHITE, TRIM, BRONZE, SILT, DARK, slab, jag
from lite import cliff
from lite.mesh import Mesh


def steps(run=3.,rise=1.5,width=3.,n=10,seed=8):
    """Staggered joints and spalls taken out of the nosings."""
    m=Mesh()
    g=bays.rng(f'nosing{seed}')
    d,h=run/n,rise/n
    for i in range(n):
        y,z=-run/2+i*d,i*h
        seams=[-width/2,*sorted(g.uniform(-width*.32,width*.32,2)),width/2]
        if seams[2]-seams[1]<.25:
            seams.pop(2)
        slab(m,WHITE,-width/2,y+.045,width/2,y+d,z-.02,z+h-.029,.006,.57)
        for x,u in zip(seams,seams[1:]):
            slab(m,WHITE,x+.001,y+.023,u-.001,y+d,z-.016,z+h,.012,.95)
            k=g.integers(13,24)
            a=np.linspace(x+.003,u-.003,k)[None]
            chip=g.uniform(.0,.009,k)*g.choice([.14,1.,1.4],k)
            Y=np.array([.028,-.006,-.017,-.008,.038])[:,None]+chip
            Z=np.array([-.079,-.065,-.039,-.014,0])[:,None]-chip*1.16
            P=np.stack(np.broadcast_arrays(a,Y+y,Z+z+h),2)
            m.grid(WHITE,P,P[...,[0,2]]/4,.87-chip[None]*13.+np.arange(5)[:,None]*.032,True)
        m.solid((0,y+d/2,z+h-.245),(width,d,.49))
    return m


def stump(radius=.306,high=1.94,veins=13,seed=21):
    """Diagonal fault through the fluting. Debris and moss settle at its foot."""
    m=Mesh()
    g=bays.rng('shaft break'+str(seed))
    m.lathe(WHITE,(0,0,0),[(.48,0),(.52,.038),(.508,.101),(.471,.137),(.408,.153),
        (.401,.169),(.448,.188),(.445,.244),(.414,.266),(.349,.287),(.37,.313),(.329,.353)],36,.78)
    a=np.linspace(0,math.tau,veins*5+1)[None]
    scar=high+.39*np.sin(a+.47)+g.uniform(-.105,.094,a.shape)
    scar[:,-1]=scar[:,0]
    f=np.array([0,.1,.31,.79,.88,.92,.967,.986,1.])[:,None]
    z=.332+f*(scar-.332)
    r=radius*(1+.071*np.cos(veins*a)+.057*(1-f)**3)+f**12*g.uniform(-.029,.013,z.shape)
    r[:,-1]=r[:,0]
    p=np.stack((r*np.cos(a),r*np.sin(a),z),2)
    tone=(.85+.15*np.cos(veins*a))*np.interp(f,[0,.14,.9,1],[.41,.91,.93,.68])
    m.grid(WHITE,p,np.stack(np.broadcast_arrays(a/11,z/4),2),tone,True)
    jag(m,WHITE,p[-1,:-1],(0,0,1),g,.19)
    for j in (29,34,41,46,50,55):
        idx=j
        path=[]
        for k in range(len(f)-1,1,-1):
            idx+=int(g.integers(-2,3))
            path.append(p[k,idx]*[1.008,1.008,1.])
        bead(m,path,.007,DARK,n=4,taper=np.linspace(1.4,.23,len(path)))
    for j in range(32):
        t=g.uniform(0,math.tau)
        c=np.array([math.cos(t),math.sin(t),0.])
        d=np.array([-c[1],c[0],0])*g.uniform(.04,.22)
        at=c*.448+[0,0,.235]
        cliff.card(bays.m_cover(m),at-d,at+d,c*.104+[0,0,-.226],'moss',N=c)
    m.solid((0,0,high*.47),(radius*2,radius*2,high*.94))
    return m


def breach(seed=27):
    """From the missing coffer a damp root and its rootlets hang over the drums."""
    m=Mesh()
    g=bays.rng('breach'+str(seed))
    slab(m,DARK,-.53,-.51,.51,.54,.39,.61,.02,.31,True)
    for i in range(32):
        q=i%4
        a,b=g.uniform(-.52,.52),g.uniform(.404,.57)
        bays.block(m,(a if q<2 else b*(-1)**q,b*(-1)**q if q<2 else a,g.uniform(.038,.34)),
                    g,g.uniform(.17,.36),WHITE,g.uniform(.46,.86))
    for i in range(11):
        p=np.array([g.uniform(-.36,.36),g.uniform(-.33,.33),.44])
        path=[p]
        for j in range(int(g.integers(6,14))):
            path.append(path[-1]+g.uniform([-.073,-.046,-.249],[.083,.044,-.061]))
        cliff.tube(bays.m_cover(m),path,np.geomspace(g.uniform(.02,.071),.003,len(path)),5,.88)
        for k in range(2,len(path)-1,2):
            u=path[k]
            strand=[u,u+g.uniform(-.089,.093,3),u+g.uniform(-.19,.19,3)-[0,0,.29],u+[.086,0,-.509]]
            cliff.tube(bays.m_cover(m),strand,[.017,.014,.009,.002],4,.85)
    return m


def braid(r=.32,z=1.71,scale=1.):
    """High pierced plait on a fluted half-column. An upright sconce grows from it."""
    m=Mesh()
    a=np.linspace(0,math.pi,59)
    for q in (-1,1):
        s=r+.019*q*np.cos(8*a)
        bead(m,np.stack((s*np.cos(a),s*np.sin(a),z+.083*q*np.sin(8*a)),1),.022,WHITE,(0,0,1),n=6)
        bead(m,np.stack((r*np.cos(a),r*np.sin(a),z+.129*q+0*a),1),.026,WHITE,(0,0,1),n=6)
    for j in range(8):
        t=math.pi*(.0625+.125*j)
        u=np.array([math.cos(t),math.sin(t),0.])
        folio(m,u*.273+[0,0,3.57],u*.53+[0,0,4.73],u,.157,.049,.172,WHITE,n=8)
        bead(m,[u*.353+[0,0,3.79],u*.569+[0,0,4.22],u*.598+[0,0,4.48],u*.706+[0,0,4.71]],.018,WHITE,n=5)
    for q in (-1,1):
        bead(m,[(0,.267,2.327),(q*.067,.401,2.64),(q*.054,.48,2.93),
                (q*.16,.52,3.15),(q*.188,.529,3.34)],.036,BRONZE.mat,n=7,
                taper=[.5,.92,1.,.73,.12],tone=1.37)
        folio(m,(0,.48,2.91),(q*.219,.56,3.34),(0,1,0),.054,.052,.013,BRONZE.mat,1.22)
    bead(m,[(0,.287,2.355),(0,.446,2.74),(0,.523,3.116)],.029,BRONZE.mat)
    W.crystal(m,(0,.526,3.068),.604,.111)
    return Mesh().add(m,scale=scale)


def scatter(seed=39):
    """Talc, splinters and larger curly pieces from the capital."""
    m=Mesh()
    g=bays.rng(str(seed))
    for i in range(76):
        a,r=g.uniform(0,math.tau),g.uniform(.24,1.43)
        s=g.uniform(.04,.27)*(1.21-.45*r)
        bays.block(m,(r*math.cos(a),r*math.sin(a),s*.144),g,s,WHITE,g.uniform(.56,.88))
    return m


def alcove(w=1.57,d=.42,high=2.86):
    """Split arches over the bench for matching each mounting to a cut crystal."""
    m=Mesh()
    slab(m,WHITE,-w/2,-d/2,w/2,-d/2+.06,0,high,.023,.68)
    for x in (-w*.47,0.,w*.47):
        slab(m,WHITE,x-.047,-d/2,x+.047,d/2,0,high,.015,.83)
    for x in (-w*.235,w*.235):
        for j in range(2):
            a=outline(.47+j*.051,w*.19+j*.036,high-.58,d/2,n=11)
            bead(m,a+(x,0,0),.038-j*.009,WHITE)
    for z in (.14,.52,1.,1.49,1.93,2.29):
        slab(m,WHITE,-w*.51,-d/2,w*.51,d/2+.036,z-.084,z,.011,.86,True)
    # Fluted closed cabinets, their cast butterfly locks integral with the fronts.
    for i,z in enumerate((.14,.52,1.,1.49,1.93)):
        for q in (-1,1):
            if (i,q) in [(2,-1),(3,1),(1,-1)]:
                continue
            x=q*w*.234
            slab(m,TRIM,x-.29,-d*.39,x+.29,d*.43,z,z+.163,.016,.8,row=bays.band('flutes'))
            slab(m,WHITE,x-.299,-d*.41,x+.299,d*.451,z+.163,z+.219,.016,.89)
            for t in (-1,1):
                folio(m,(x,d*.47,z+.061),(x+t*.097,d*.47,z+.191),(0,1,0),.037,.011,.009,BRONZE.mat,n=4)
    return m


def bridge(width=4.94,rise=1.37):
    """Vault arch matching the crowns of the twin stone niches."""
    m=Mesh()
    a=np.linspace(0,math.pi,42)
    for j in range(4):
        r=width*.5+.081*j
        path=np.stack((r*np.cos(a),0*a+j*.048,(rise+.085*j)*np.sin(a)),1)
        bead(m,path,[.055,.034,.077,.046][j],WHITE,n=8)
        for q in (-1,1):
            bead(m,[(q*r,.048*j,-.613),(q*r,.048*j,.0)],.06,WHITE,n=7)
    for q in (-1,1):
        for j in range(5):
            a=.108*j+.188
            folio(m,(q*2.47,-.065,.03),(q*(2.47+.133*j)*math.cos(a),-.024,1.409),
                  (0,-1,0),.091,.068,.021,WHITE,n=7)
    return m


def arcaded_edge(run=3.,rise=1.5):
    """Blind arcades in the cheeks below the staircase lip."""
    m=Mesh()
    for i in range(5):
        x=(i-2)*run/5
        for j in range(3):
            path=outline(.35-.036*j,.297-.045*j,rise-.673,.069-.016*j)
            bead(m,path+(x,0,0),.036-.004*j,WHITE,n=6)
            for q in (-1,1):
                u=x+q*(.297-.045*j)
                bead(m,[(u,.069-.016*j,.21),(u,.069-.016*j,rise-.673)],.036-.004*j,WHITE)
    return m


def tide(w=2.95,seed=0):
    """Copper-rich staining wicked down the high face of the arch."""
    m=Mesh()
    g=bays.rng('runoff'+str(seed))
    for q in (-1,1):
        z=np.linspace(2.01,3.977,27)[:,None]
        x=np.linspace(1.064,w*.5,22)[None,:]
        x=np.maximum(.73,x-.294*(z-2.).clip(0,2.)**3/8)
        y=.0015+0*z
        t=g.uniform(0.,1.,x.shape[1])[None,:]
        v=np.clip((z-2.14-t)*1.74,0.,1.)
        c=np.clip((.794+.195*t)*(1-.59*v**2*g.uniform(.7,1.,x.shape)),.18,1.)
        P=np.stack(np.broadcast_arrays(q*x,y,z),2)
        m.grid(WHITE,P,np.stack(np.broadcast_arrays(q*x/4,z/4),2),
               c[...,None]*np.stack((1.-.49*v,.99-.08*v,1.+.063*v),2),True,back=q>0)
    return m


def fluted_pier(height=4.5,flutes=11):
    """Return at the wall. Narrow channels taper into the lotus calyx."""
    m=Mesh()
    z=np.array([0,.031,.074,.095,.128,.171,.221,.254,.276,.39,.51,.66,1.352,1.45,1.702,
                1.92,2.17,3.38,3.54,3.63,3.68,3.72,3.75,3.81,4.097,4.282,4.5])*height/4.5
    r=np.array([.48,.49,.471,.443,.422,.454,.452,.399,.36,.329,.319,.302,.287,.294,.285,
                .275,.267,.262,.269,.272,.31,.323,.29,.29,.341,.374,.466])
    a=np.linspace(0,math.pi,flutes*6+1)[None,:]
    v=(1+np.cos(a*flutes*2))**1.42
    amp=np.interp(z,[0,.218,.52,3.52,3.62,4.25],[0,0,1,1,0,0])[:,None]
    R=r[:,None]+.012*amp*v
    P=np.stack(np.broadcast_arrays(R*np.cos(a),R*np.sin(a),z[:,None]),2)
    colour=(.781+.083*amp*v)*np.interp(z,[0,.32,.62,3.62,height],[.55,.77,1.,1.,.65])[:,None]
    m.grid(WHITE,P,np.stack(np.broadcast_arrays(a/8,z[:,None]/4),2),colour,True)
    m.solid((0,0,height/2),(.62,.62,height))
    return m
