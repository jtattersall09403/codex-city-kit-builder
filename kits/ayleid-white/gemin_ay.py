"""Gemin's flooded sill. All bearings are from the cleft, +Y downstream."""
import math

import numpy as np

import bays
from lite import cliff
from lite.mesh import Mesh
from stock import ORT, sweep


def dark():
    """An unlit passage, recessed into a taller pocket of black rock."""
    m = Mesh()
    m.box(ORT,(0,-.09,-.08),(1.80,.18,3.38),col=.003)
    m.solid((0,-.09,1.61),(1.80,.18,3.38))
    return m


def _outline(n, power):
    a = np.arange(n)*math.tau/n
    x, y = np.cos(a), np.sin(a)
    r = (abs(x)**power+abs(y)**power)**(-1/power)
    return x*r, y*r


def _skin(m, points, tone, upright=False):
    """Wrap the wet beds around the edge, joining the first and last normals."""
    p = np.concatenate((points,points[:,:1]),axis=1)
    u = np.cumsum(np.linalg.norm(np.diff(p,axis=1),axis=2).mean(axis=0))
    U, V = np.broadcast_arrays(np.r_[0,u],p[:,:,2])
    uv = np.stack((V,U) if upright else (U,V),axis=2)/3.2
    m.grid(ORT, p, uv, np.concatenate((tone,tone[:,:1]),axis=1))
    m.poly(ORT,points[0,::-1],col=.42)
    m.poly(ORT,points[-1],col=tone[-1])


def _veil(m,p,g,number,drop):
    """Fine beards of moss hooked over the leading arris of a bed."""
    import roots_ay as roots
    cover=bays.m_cover(m)
    for i in range(number if len(p) else 0):
        a=p[i%len(p)]
        w=g.uniform(.041,.175)
        h=drop*g.uniform(.26,1.)
        anchor=a+[g.uniform(-.061,.061),-.044,.011]
        side=np.array([w,.012,0.])
        roots.lock(cover,anchor-side,anchor+side,[g.uniform(-.12,.12),.15,-h],
                   "beard",bow=.062,N=(0,.97,.18),col=1.08)
        if i%3==0:
            roots._rosette(cover,g,anchor,g.uniform(.16,.43))


def fold(sign,band,pits=False):
    """Splinters of a tipped-up seam, hooked back into the face at both ends."""
    import roots_ay as roots
    from stock import FLOOD
    g=bays.rng(f"upright cleavage {sign} {band}")
    m=Mesh()
    anchors=[]
    for j in range(6):
        n=j+6*band
        x0=1.27+.178*n
        height=(8.85 if sign>0 else 8.52)-.084*n+g.uniform(-.47,.21)
        width=g.uniform(.112,.211)
        length=g.uniform(.17,.59)
        slant=g.uniform(.112,.221)
        t=np.linspace(0.,1.,34)
        z=height*t-.31*(1.-t)
        x=x0-z*(.169+slant*(n/18)*t)+.055*np.sin(8*t+n)
        x=np.maximum(x,1.085-.162*z+width)
        y=4.32-1.02*t**2+.15*np.sin(n*2.48+3*t)
        # Mineral lines continue across local breakage instead of turning
        # up around the chips. Water darkens the backs of the splits.
        offsets=np.array([[-1.,-.93],[-.91,.16],[-.61,.66],[-.23,.87],
                          [.48,.72],[.83,.47],[1.,.09],[.9,-.97]])
        d=g.uniform(-.094,.041,(len(t),8))
        d[:,(0,7)]-=.55
        d[[0,-1]]-=.51
        d[g.integers(4,30,4),2:6]-=g.uniform(.076,.33,(4,1))
        U=x[:,None]+offsets[:,0]*width+g.uniform(-.026,.026,d.shape)
        V=y[:,None]+offsets[:,1]*length+d
        Z=z[:,None]+g.uniform(-.06,.06,d.shape)+.092*offsets[:,0]
        p=np.stack([sign*U,V,Z],2)
        grain=(.68+.18*np.cos(13*U+Z*1.21)+.086*np.sin(53*U+Z*7))
        colour=np.clip(grain+.38*d-.46*(t[:,None]<.11),.14,.89)*(.38+.19*np.cos(13*U+Z*2))
        m.grid(FLOOD if j%3==0 else ORT,p,np.stack([U+.67*V,.67*Z],2)/3.2,
               colour,smooth=True,back=sign>0)
        for i in (0,-1):
            m.poly(ORT,p[i,::sign if i==0 else -sign],col=.46)
        anchors.append(p[:,3])
        for k in g.integers(3,32,3):
            a=p[k,3]
            if abs(a[0])<1.12 or a[2]<.25:
                continue
            roots._ivy(m,g,a,np.array([0.,1.,0.]),g.uniform(.094,.25),g.uniform(.19,.58))
    if pits:
        return pocks(sign,band,anchors)
    return m


def slab(sign=1, high=9.4):
    """A single bed tipped on end. Its innermost edge leans over the path."""
    m, g = Mesh(), bays.rng(f"lean {sign}")
    n = 52
    x,y = _outline(n,5)
    cut = g.uniform(-.22,.12,n)
    cut[[5,8,12,15,19]] -= .27
    rings, tones = [], []
    for i,h in enumerate(np.linspace(-.78,high,41)):
        f = i/40.
        r = 1.+g.uniform(-.044,.044,n)+.032*np.sin(i*.9+7*x)
        a = (1.22-.167*h)+1.72*(1-.45*f**3)*(1+sign*x*r)
        b = 1.88+(2.68-.9*f**2)*y*r+cut-.21*h/high
        z = h+.13*x+g.uniform(-.058,.058,n)-f**5*(.53*y+.46*sign*x)
        rings.append(np.stack((sign*a,b,z),axis=1))
        shadow = np.clip((a-.7)*.23+(b-2.6)*.49,.085,.52)
        tones.append(shadow*np.clip(.88+cut+g.uniform(-.15,.25,n),.28,1.14))
    p = np.array(rings)
    _skin(m,p,np.array(tones),True)
    m.hull(p[::10,::5].reshape(-1,3))
    for i,j in [(38,12),(33,7),(23,16),(19,11),(12,5),(8,21)]:
        _veil(m,p[i,j:j+3][abs(p[i,j:j+3,0])>1.58],g,5,g.uniform(.6,2.25))
    return m


def strata(seed=0, wide=3., deep=2., high=1.3, tilt=.12, lip=False):
    """Weathered beds run out into little shelves undercut by the rain."""
    m, g = Mesh(), bays.rng(f"seams {seed}")
    n = 36
    x,y = _outline(n,3.5)
    profile = ((-.94,.76),(-.68,.95),(-.51,.98),(-.33,.94),(-.21,.82),
               (-.16,.94),(.01,1.),(.16,.97),(.24,.88),(.4,.87),(.45,1.),
               (.59,1.02),(.81,.94),(.92,.92),(1.,.72),(1.07,.56))
    rings, tones = [], []
    groove = g.uniform(-.085,.044,n)
    for h,r in profile:
        t = r+groove+g.uniform(-.052,.052,n)
        a,b = wide*x*t,deep*y*t
        z = high*(h+.066*np.sin(a*2.4+seed)+g.uniform(-.038,.038,n))+a*tilt
        rings.append(np.stack((a,b,z),axis=1))
        tones.append((r-.74)*1.73+g.uniform(.13,.38,n) if h<.94 else g.uniform(.43,.72,n))
    p = np.array(rings)
    _skin(m,p,np.array(tones))
    m.hull(p[[0,2,11,14],::3].reshape(-1,3))
    if lip:
        return overhang(p,seed,high)
    if high>1.1:
        for j in range(6,14):
            # Each vine begins inside its own ledge and hooks over the lip.
            k = p[11,j]
            s = g.uniform(0,6.)
            t = np.linspace(.01,1,12)
            stem = k+np.stack((.083*np.sin(7*t+s),.18+.096*np.cos(7*t+s),
                               -t*high*g.uniform(.62,2.19)),axis=1)
            bays.root(m,np.vstack((k-(0,.33,.05),k+(0,.04,.09),stem)),g.uniform(.021,.056))
    for i in (11,6):
        j = g.integers(4,11)
        _veil(m,p[i,j:j+5],g,11,g.uniform(.65,1.36)*min(high,1.4))
    return m


def roundstone(seed=1, width=.88, depth=.79, height=.14, seat=False):
    """A level footfall worn through the moss at the centre of each stone."""
    m, g = Mesh(), bays.rng(f"tread {seed}")
    n = 40
    x,y = _outline(n,3.8 if seat else g.uniform(2.,2.7))
    phase = g.uniform(0,math.tau)
    cut = .055*np.sin(5*x+4*y+phase)+g.uniform(-.042,.038,n)
    cut[g.choice(n,5,replace=False)] -= .088
    wet = np.clip(.44+.42*np.cos(7*x-3*y+phase)-2*cut,0,1)
    rings, tones = [], []
    # A darker, scoured seam below the lip. Keep the flat centre at height.
    for z,r,value in ((-.55,.8,.24),(-.07,1.,.28),(0.,1.01,.34),
                      (.25*height,.94,.22),(.53*height,.96,.23),
                      (.83*height,.89,.32),(.95*height,.77,.48),(height,.70,.59)):
        t = r+(cut+g.uniform(-.021,.021,n))*(.20+.8*abs(x))
        q = z+g.uniform(-.010,.010,n) if z<.9*height else z+0*x
        rings.append(np.stack((width*x*t,depth*y*t,q),axis=1))
        moss = wet*np.clip(1.5-1.6*z/height,0,1)
        tint = (1.,.92,.78)-moss[:,None]*(.23,.06,.55)
        tones.append(tint*value*g.uniform(.8,1.12,(n,1)))
    p, tones = np.array(rings), np.array(tones)
    # Follow the rolled edge in both directions so the grain keeps its scale.
    rim = np.concatenate((p,p[:,:1]),axis=1)
    u = np.linalg.norm(np.diff(rim,axis=1),axis=2).mean(axis=0)
    v = np.linalg.norm(np.diff(rim,axis=0),axis=2)
    U,V = np.broadcast_arrays(np.r_[0,u.cumsum()],np.vstack((np.zeros(n+1),v.cumsum(axis=0))))
    shift = g.random(2)
    m.grid(ORT,rim,shift+np.stack((U,V),axis=2)/3.2,np.concatenate((tones,tones[:,:1]),axis=1))
    m.poly(ORT,p[0,::-1],col=.25)
    m.poly(ORT,p[-1],shift+p[-1,:,:2]/3.2,tones[-1])
    # Keep the fore and aft contacts on the hull through the full step.
    m.hull(np.vstack((p[0,::4],p[2,::2],p[5,::2],p[7,::4])))
    # Tufts follow the damp patches and curl back over the shoulder.
    c = bays.m_cover(m)
    for i in np.flatnonzero(wet>g.uniform(.05,.91,n)):
        d = np.array([x[i],y[i],0.])
        e = np.array([-y[i],x[i],0.])*g.uniform(.037,.081)
        a = p[4,i]+d*.017+[0,0,g.uniform(.001,.029)]
        cliff.card(c,a-e,a+e,.034*d-(0,0,.128),"moss",col=.38,N=.8*d+(0,0,.6))
        cliff.card(c,a+e,a-e,p[g.integers(5,7),i]-a,"moss",col=.35,bow=.013,N=(0,0,1))
    return m


def ribs(sign, start, end):
    """Three worn guides, with paired raised bands abreast of each stone."""
    m = Mesh()
    c = bays.m_cover(m)
    g = bays.rng(f"guide {sign} {start}")
    a = np.arange(10)*math.tau/10
    ring = np.column_stack((.067*np.cos(a),.09*np.sin(a)))
    for i in range(3):
        # Sample the same wave at the join of the two reaches.
        marks = np.arange(2,13)*1.32+.08*(i-1)
        bands = (marks[:,None]+np.array([-.126,-.074,0,.074,.126])).ravel()
        y = np.linspace(start,end,49)[1:-1]
        y = y[np.min(abs(y[:,None]-bands),axis=1)>.048]
        y = np.sort(np.r_[start-.008,y,bands[(bands>start+.03)&(bands<end-.03)],end+.008])
        beat = np.min(abs(y[:,None]-marks),axis=1)
        rise = np.maximum(0,1-abs(beat-.074)/.052)
        phase = i*2.1+sign
        x = (1.17+.211*i+.14*np.sin(.94*y+.3)+.11*np.cos(.62*y))*np.clip((y-1.)/4.,.33,1.)
        x += .008*np.sin(13*y+phase)
        z = -.018+.016*np.sin(2*y+.33*i)-.076*np.clip(4.-y,0,1)+.007*np.cos(15*y+phase)
        scale = 1.+.08*np.sin(17*y+phase)+.24*rise
        tone = .245+.07*np.sin(4*y+phase)+.068*np.cos(17*y)+.09*rise
        rib = sweep(m,ORT,np.column_stack((sign*x,y,z)),ring,uv0=start+i,smooth=True,
                    caps=(True,True),col=tone[:,None]*(1.,.94,.66),scale=scale)
        for k in np.flatnonzero((tone<.235)&(y>4.)):
            j = g.choice([1,4])
            e = np.array([0,g.uniform(.04,.105),0])
            d = np.array([.037 if j==1 else -.037,0,-.084])
            a0 = rib[k,j]
            cliff.card(c,a0-e,a0+e,d,"moss",col=.42,N=(0,0,1))
    return m


def recess():
    """Rock at the end of the cleft absorbs the last of the sky."""
    m = Mesh()
    m.box(ORT,(0,-.51,-.6),(3.8,.5,6.91),col=.008)
    m.solid((0,-.51,2.855),(3.8,.5,6.91))
    return m


def shingle(soil, sign, centre=10., seed=9):
    """Small heaps of sorted stones left on the inside of the bend."""
    m, g = Mesh(), bays.rng(f"shingle {sign} {seed}")
    x, y = _outline(8,2.3)
    for _ in range(9):
        cx = g.uniform(1.95,2.97)
        cy = centre+g.uniform(-2.45,2.45)
        for j in range(8):
            a = sign*max(1.77,cx+g.normal(0,.23))
            b = cy+g.normal(0,.31)
            if sign>0 and abs(b-10.56)<.8:
                continue
            r = g.uniform(.13,.26) if j<2 else g.uniform(.044,.146)
            h = max(-.12,soil(a,b))
            slope, aspect = g.uniform(-.3,.3), g.uniform(.51,1.14)
            rings = []
            for z,s in [(-1.86,.77),(.08,1.),(.53,.79),(.72,.43)]:
                q = r*s*g.uniform(.85,1.14,8)
                rings.append(np.stack((a+x*q,b+aspect*y*q,h+r*z+slope*x*q),axis=1))
            tone = np.array([.25,.38,.52,.67])[:,None,None]*g.uniform(.6,1.22)
            _skin(m,np.array(rings),tone*g.uniform(.8,1.1,(4,8,1))*(1.,.93,.79))
    return m


def waterside(P,soil):
    """A crown of trees beyond the marsh, low foliage by the clearings."""
    from lite.plants import KINDS
    g = bays.rng("Gemin marsh")
    for i in range(887):
        if i<415:
            x,y = g.uniform(-32.,34.),g.uniform(-25.,33.)
            if abs(x)<11 and -8<y<20 or 9<x<16 and 5<y<16:
                continue
            kind = ("slim","tree","banana","tree","shrub","tallpalm","leafy")[i%7]
            if 4.<x<21. and -9.<y<12. and i%5:
                kind = "fern"
        elif i>=825:
            x,y = (-1 if i%2 else 1)*g.uniform(2.32,3.54),g.uniform(4.5,14.)
            if x>0 and 9.5<y<11.6:
                continue
            kind = "fern"
        else:
            x,y = g.uniform(-16.,17.),g.uniform(-6.,19.)
            if abs(x)<2.35 or 3.2<x<10.5 and 6.25<y<12.9:
                continue
            kind = ("fern","leafy","fern","shrub","fern")[i%5]
        z = soil(x,y)
        if z < .012:
            continue
        limits = KINDS[kind]
        h = round(g.uniform(limits['least'],limits['most'])*(.69 if i>=415 else 1.),2)
        h = max(h,limits['least'])
        P.plants.append(dict(id=f"bank-{i}",kind=kind,at=[x,y,z],tall=h,
                             wide=round(h*limits["spread"],2)))

def apron(width=6.2,depth=6.):
    """The exposed top bed under the warden's rest. Datum is the dry top."""
    m, g = Mesh(), bays.rng("ring bank")
    x,y = _outline(48,9.)
    rings, tones = [], []
    for z,r in ((-.55,1.),(-.19,1.05),(-.036,1.),(0.,.97)):
        t = r+g.uniform(-.013,.016,48)
        rings.append(np.stack((width*x*t/2,depth*y*t/2,z+0*x),axis=1))
        tones.append(g.uniform(.76,1.08,48))
    p = np.array(rings)
    _skin(m,p,np.array(tones))
    m.hull(p[[0,3],::2].reshape(-1,3))
    return m

def cap():
    """The inner seam of an overhanging bed at the apex of the cleft."""
    m = strata(21,1.65,1.6,1.47,.04)
    m.shade(lambda p,n: np.clip(.006+.32*(p[:,2]-.49),.006,.55))
    return m


def overhang(p,seed,high):
    """Thin plates detach under a wet joint. Small ferns take the exposed lip."""
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    cover=bays.m_cover(m)
    g=bays.rng(f"parting {seed}")
    for i in (2,6,11):
        for j in range(3,15):
            a,b=p[i,j:j+2]
            if i==2 and j%3==0:
                continue
            s=np.linspace(-.17,1.15,9)[:,None]
            line=a+(b-a)*s
            out=roots.direction((j+.5)*math.tau/36)
            up=np.array([0.,0.,min(high,.92)])
            reach=g.uniform(.12,.36)*np.sin(np.linspace(.16,2.97,9))[:,None]**.35
            edge=line+out*(reach+g.uniform(-.09,.06,s.shape))+up*g.uniform(-.051,.047,s.shape)
            thick=up*g.uniform(.053,.172,s.shape)
            plate=np.array([line-out*.41-thick*2.1,edge-out*.066-thick,
                            edge,edge-out*.061+thick*.21,line-out*.52+up*.146])
            uv=np.stack([plate[...,0]-.57*plate[...,1],plate[...,2]-.63*plate[...,1]],2)
            tint=g.uniform(.71,1.05,plate.shape[:2])*np.array([.16,.32,.68,.71,.33])[:,None]
            m.grid(FLOOD if j%4==1 else ORT,plate,uv/3.2,tint,smooth=False)
            for k in (0,-1):
                m.poly(ORT,plate[::1 if k==0 else -1,k],col=.34)
            anchor=edge[g.integers(2,7)]
            if g.random()<.36:
                roots._canopy(cover,g,anchor,g.uniform(.18,.58))
            if i>2:
                roots._ivy(m,g,anchor,out,g.uniform(.14,.35),g.uniform(.28,1.21)*min(high,1.3))
                _veil(m,edge[3:6],g,3,g.uniform(.4,1.5)*min(high,1.3))
    return m


def water_roots(soil,sign,band):
    """Run from the thin earth above high water down to the first wet gravel."""
    import roots_ay as roots
    m=Mesh()
    cover=bays.m_cover(m)
    g=bays.rng(f"marsh runners {sign} {band}")
    for j in range(9):
        t=np.linspace(0.,1.,17)
        y0=4.1+2.6*band+.29*j
        x0=g.uniform(3.73,6.11)
        x1=g.uniform(1.89,2.62)
        x=sign*(x0+(x1-x0)*t+.16*np.sin(7*t+j))
        y=y0+g.uniform(.64,2.37)*t+.23*np.sin(9*t+j)
        if sign>0:
            # Keep off the crossing stones and out of the warden's space.
            if y0<10.56:
                y=np.minimum(y,9.43)
            if np.any((abs(y-10.56)<1.) | ((x>3.88)&(y>6.4)&(y<12.68))):
                continue
        r=g.uniform(.058,.14)*(1.-.87*t)
        z=np.array([soil(a,b) for a,b in zip(x,y)])+.071*np.sin(13*t+j)
        z[[0,-1]]-=.28
        path=np.stack([x,y,z],1)
        roots._root(cover,path,r,6,j,.72)
        for k in (3,7,13):
            at=path[k]
            roots._canopy(cover,g,at,g.uniform(.28,.63))
            roots._rosette(cover,g,at,g.uniform(.19,.43))
            if k==7:
                roots._fronds(cover,g,at,g.uniform(.69,1.12))
    return m


def pocks(sign,band,anchors):
    """Rain pits in crusted mineral runs. The throat of each hole darkens inward."""
    import roots_ay as roots
    g=bays.rng(f"pitting {sign} {band}")
    m=Mesh()
    a=np.linspace(0.,math.tau,15)
    for j,line in enumerate(anchors):
        for k in g.choice(np.arange(6,29),2,replace=False):
            at=line[k]
            h=g.uniform(.046,.156)
            r=g.uniform(.49,.91)*h
            c=1.+g.uniform(-.12,.14,len(a))
            c[-1]=c[0]
            z=h*np.sin(a)*c
            x=r*np.cos(a)*c-sign*.23*z
            # Sink the rim back into the seam all around the lip.
            rows=[]
            for d,t in [(-.155,1.73),(.012,1.28),(.042,.97),(.047,.76),(.029,.61),(.005,.49)]:
                rows.append(at+np.stack([t*x,0*x+d+.008*np.sin(3*a+j),t*z],1))
            p=np.array(rows)
            tone=np.array([.19,.22,.26,.23,.126,.054])[:,None]*(1.+.25*np.sin(a))
            m.grid(ORT,p,np.stack((p[...,0]-.6*p[...,1],p[...,2]),2)/3.2,tone,back=True)
            m.poly(ORT,p[-1,-2::-1],col=.033)
            if k%3==0 and abs(at[0])>1.3:
                roots._ivy(m,g,p[3,4],np.array([0.,1.,0.]),g.uniform(.11,.3),h*4.)
    return m
