"""Gemin's flooded sill. All bearings are from the cleft, +Y downstream."""
import math

import numpy as np

import bays
from lite import cliff
from lite.mesh import Mesh
from stock import ORT, sweep, unit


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


def _spill(m,g,base,out,size,drop,low=False):
    """A moss mat wraps the arris and divides into fine curling streamers."""
    from stock import COVER, LEAF, FOLIAGE, leaf
    from lite import climber
    from sheets.cliff import CELL, ROWS
    look=climber.Look(cells=leaf.cells(FOLIAGE),leaf=LEAF,fine=False)
    up=np.array([0.,0.,1.])
    side=np.cross(up,out)
    v0,v1=ROWS["cells"]
    cover=bays.m_cover(m)
    crown=base+.022*out+.015*up
    for k in (-1,0,1):
        # Roots enter the face beneath the cushion, and creep up
        # over the rough stone before gravity turns them down.
        root=crown+side*(k*.26*size)
        w=g.uniform(.29,.49)*size
        fall=g.uniform(.07,.15)
        if low:
            # In the splash zone the smaller cushions split round the break.
            # A broad mat bridging this seam would hang flat across the slot.
            corner=root-.05*out+.038*k*up
            for j in (-1,1):
                centre=corner+.41*w*j*side+.012*j*up
                cross=.18*w*side+.008*j*up
                cliff.card(cover,centre-cross,centre+cross,
                           (.056+.014*k)*out-fall*(.43+.19*j)*up-.018*j*side,
                           "moss",bow=.009,col=.54,N=out)
        else:
            # The oval pads overlap at different heights. The cupped rim
            # sinks into the rock, leaving a broken silhouette at the lip.
            tilt=.45*math.sin(19*size+3*k+fall*41)
            a=side*math.cos(tilt)+up*math.sin(tilt)
            u=up*math.cos(tilt)-side*math.sin(tilt)
            centre=root+.041*out-(.33+.23*k)*fall*up
            climber._patch(m,look,climber._cell(look,"mat"),centre,a,u,out,
                           1.73*w,fall+.76*w,.086,.74,flip=k<0,hang=.017)
    phase=g.uniform(0,math.tau)
    for i in range(5):
        x=(i-2+g.uniform(-.36,.36))*.16*size
        length=drop*(1.-abs(x)/size)*g.uniform(.42,1.27)
        drift=g.uniform(-.13,.13)+x*.76
        # Keep narrow locks independent even at a short, crowded lip.
        leafy = i in (1,3) or low
        width=min(.068,.23*length,size*g.uniform(.14,.27))*(1. if leafy else .46)
        if low:
            # Tuck short new growth against the damp joint. Long bare strips
            # would hang across the air gap between the two stone ledges.
            width*=.71
            drift*=.37
            length*=.75
        seq=np.array([0.,.125,.32,.55,.78,1.])[:,None]
        root0=crown+x*side
        path=root0+out*(.066*np.sin(seq*2.37)+.014*np.sin(seq*6.1))
        sway=.011*np.sin(5*seq+phase+i) if low else min(.082,length*.12)*np.sin((7+i)*seq+phase+i)
        path+=side*(drift*seq+sway*seq)
        path-=up*(length*seq)
        path[0]-=.033*out
        angle=phase+i+seq*(2.6+.85*i)
        radius=width*np.array([.11,.82,.91,.48,.32,.014])[:,None]
        edge=radius*(side*(.74+.23*np.cos(angle))+out*.46*np.sin(angle))
        edge+=up*radius*.51*np.cos(angle*1.77)
        p=np.stack([path-edge,path+edge],1)
        u=CELL.index("beard")
        uv=np.stack(np.broadcast_arrays((u+np.array([.034,.966]))/8,
                                         1.-v0-(v1-v0)*(.018+.96*seq)),2)
        c=g.uniform(.56,.96)*np.array([[.32,.33],[.74,.89],[.79,.72],[.93,.83],[.79,.93],[.6,.74]])
        if leafy:
            a,b,d,e=climber._cell(look,"trails",(i//2)%2)
            uv=np.stack(np.broadcast_arrays([d,a] if i==1 else [a,d],b+(e-b)*seq),2)
        m.grid(LEAF if leafy else COVER,p,uv,c)
        if i%2:
            k=g.integers(1,4)
            a=path[k]
            # A shorter pendant shoot turns away from its parent.
            turn=(i-2)*width*1.4*side
            fork=np.array([a,path[k+1]+turn+.018*out,path[k+2]+.68*turn])
            climber._trail(m,look,fork,width*.71,side,.81,i//2)


def _veil(m,p,g,number,drop):
    """Short mats beneath the horizontal fracture, on damp patches only."""
    if not len(p):
        return
    for i in range(0,number,5):
        _spill(m,g,p[i%len(p)],np.array([0.,1.,0.]),g.uniform(.11,.22),
               g.uniform(.34,.79)*drop)


def _break_gloss(part, amount):
    """Retain some of each facet's normal on a smoothly weathered surface."""
    p,_,_,n=part
    face=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    face/=np.linalg.norm(face,axis=1,keepdims=True)
    n+=amount*(face[:,None]-n)
    n/=np.linalg.norm(n,axis=2,keepdims=True)


def _fold_return(p,colour,sign,n):
    """Flute the long passage return and chip the exposed east shoulders."""
    if n==0:
        edge,count=0,3
    elif sign>0 and n>=9:
        edge,count=2,1
    else:
        return p,colour
    # Let the new arrises run with the bed. Keep the two existing edges
    # fixed so the hollows and ivy on the nose keep their original seats.
    i=np.arange(len(p))[:,None]
    j=np.arange(1,count+1)[None,:]
    phase=.89*i+2.4*j+1.74*n
    f=(j+.14*np.sin(phase))/(count+1)
    a,b=p[:,edge],p[:,edge+1]
    q=a[:,None]+f[:,:,None]*(b-a)[:,None]
    wear=.5+.5*np.cos(phase+.65*np.sin(i*1.61))
    q[:,:,2]+=.032*np.sin(1.3*phase)
    if n==0:
        relief=.104*wear+.015+.034*np.sin(j*2.8)
        if sign<0:
            # Shallow the flutes as the west overhang turns under.
            # Deep cuts here fold back on themselves when seen from below.
            relief*=1-.75*np.clip((a[:,2:3]-4.55)/.68,0.,1.)
        q[:,:,0]+=sign*relief
    else:
        q[:,:,0]-=sign*(.014+.024*wear)
        q[:,:,1]+=.012+.029*wear
    c=colour[:,edge:edge+1]*(1-f)+colour[:,edge+1:edge+2]*f
    c*=.78+.35*(1-wear if n==0 else wear)
    return (np.concatenate((p[:,:edge+1],q,p[:,edge+1:]),axis=1),
            np.concatenate((colour[:,:edge+1],c,colour[:,edge+1:]),axis=1))


def _sheltered(m,cheek=None):
    """Inside the rift the slate is dry. Use the dull, finely bedded face
    instead of the reflective marsh stone. Keep the same measured grain."""
    from stock import SLATE
    kept=[]
    for index,row in enumerate(m.parts[ORT]):
        p,uv,c,n=row
        # Carry the seam to a real arris. Splitting by proximity used to
        # expose diagonal steps between wet and dry on the leaning bed.
        if cheek is None:
            # Keep the three hooked returns dry, including both end cuts.
            mask=np.full(len(p),index<9)
        else:
            mask=np.zeros(len(p),bool)
            if index==0:
                mask.reshape(cheek.shape[0],-1,2)[:,:cheek.shape[1]]=True
        if mask.any():
            q=p[mask]
            # Dark joints run across the vertical cleavage at a dip.
            level=q[...,2]+.37*q[...,1]+.17*q[...,0]
            seam=.77+.19*np.sin(13*level+.54*np.cos(4*level))
            m.tris(SLATE,q,uv[mask],c[mask]*seam[...,None]*1.93,n[mask])
        if not mask.all():
            kept.append(tuple(a[~mask] for a in row))
    m.parts[ORT]=kept


def cleft_weather(skin, sign, seed, chips=49, trails=6, clearance=.94):
    """Scales breaking from a roofed stone face. Supply the actual rock
    mesh in passage coordinates. Leave the centre open above the walker."""
    from stock import SLATE,unit
    m,g=Mesh(),bays.rng(f"rift flakes {sign} {seed}")
    p=np.concatenate([t for mat in (SLATE,ORT) for t,*_ in skin.parts[mat]])
    x,y,z=p.mean(1).T
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    area=np.linalg.norm(n,axis=1)
    n=unit(n)
    # Weight the outward arrises where rain beads on the cut.
    score=np.maximum(n[:,1],-sign*n[:,0]*.62)*area
    good=(score>0)&(y>1.6)&(z>.4)&(z<6.2)&(abs(x)>clearance+.13)&(abs(x)<2.18)
    idx=np.flatnonzero(good)
    if not len(idx):
        return m
    order=g.choice(idx,min(len(idx),chips),replace=False,p=score[idx]/score[idx].sum())
    left=trails
    for j,i in enumerate(order):
        at=g.dirichlet([2,2,2])@p[i]
        if abs(at[0])<clearance+.1:
            continue
        normal=n[i]
        up=unit([.13*sign,.08,1.])
        side=unit(np.cross(up,normal))
        across=unit(np.cross(normal,side))
        turn=g.uniform(-.62,.62)
        cut=side*math.cos(turn)+across*math.sin(turn)
        vein=np.cross(normal,cut)
        # The bottom vertex is behind the bearing triangle. The thin
        # elliptical break carries the same grain all the way to its tip.
        r=g.uniform(.021,.082)
        t=np.arange(6)*math.pi/3+g.uniform(-.18,.18,6)
        edge=at+r*(np.cos(t[:,None])*cut*.67+np.sin(t[:,None])*vein*1.39+
                   g.uniform(-.32,.24,(6,1))*normal)
        points=np.vstack((edge,at+r*(normal*.59+vein*.31),at-r*normal))
        k=np.arange(6)
        faces=np.vstack([np.stack([k,(k+1)%6,k*0+6],1),
                         np.stack([(k+1)%6,k,k*0+7],1)])
        q=points[faces]
        c=np.r_[g.uniform(.29,.62,6),.8,.09]
        m.tris(SLATE,q,q@np.stack([cut,vein],1)/3.2,c[faces,None]*[.83,.89,.93])
        if left and normal[1]>.42 and at[1]>4.03 and abs(at[0])>clearance+.36:
            out=unit([normal[0],normal[1],0.])
            _spill(m,g,at,out,g.uniform(.18,.34),g.uniform(.41,.93))
            left-=1
        elif j%3==0:
            for d in (-1,1):
                tip=(normal*.52+d*.72*cut-.86*vein)*r
                cliff.card(bays.m_cover(m),at-.43*r*cut,at+.43*r*cut,
                           tip,"moss",bow=.09*r,col=.62,N=normal)
    return m


def _cleft_grain(p,sign):
    """Turn the beds across the inner cleavage without changing their scale."""
    a=.15
    c,s=math.cos(a),math.sin(a)
    return p[...,1:]@np.array([[c,s],[-s,c]])/3.2 + sign*.29


def fold(sign,band,pits=False):
    """Splinters of a tipped-up seam, hooked back into the face at both ends."""
    import roots_ay as roots
    g=bays.rng(f"upright cleavage {sign} {band}")
    m=Mesh()
    anchors=[]
    for j in range(6):
        n=j+6*band
        x0=1.27+.178*n
        height=(8.28 if sign>0 else 7.82)-.087*n+g.uniform(-.47,.21)
        width=g.uniform(.112,.211)
        length=g.uniform(.17,.59)
        slant=g.uniform(.112,.221)
        t=np.linspace(0.,1.,34)
        z=height*t-.31*(1.-t)
        x=x0-z*(.169+slant*(n/18)*t)+.055*np.sin(8*t+n)
        x=np.maximum(x,1.085-.162*z+width)
        y=4.32-1.59*t**3+.15*np.sin(n*2.48+3*t)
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
        if n==0:
            # The exposed ridge has no pocks. Round the rain cuts into
            # the nose, tapering off before the fixed passage return.
            lip=V[:,2:6]
            lip[1:-1]+=np.array([.21,.34,.28,.16])*(lip[:-2]+lip[2:]-2*lip[1:-1])
            if sign<0:
                # Turn the high return into the bearing slab at the crown.
                seat=np.clip((z-4.55)/.68,0.,1.)
                V[:,0]-=.51*seat
                U[:,0]+=.26*seat
        p=np.stack([sign*U,V,Z],2)
        grain=(.68+.18*np.cos(13*U+Z*1.21)+.086*np.sin(53*U+Z*7))
        colour=np.clip(grain+.38*d-.46*(t[:,None]<.11),.14,.89)*(.38+.19*np.cos(13*U+Z*2))
        nose=p[:,3]
        p,colour=_fold_return(p,colour,sign,n)
        # Wrap the grain across the crest without switching projection at
        # every chipped facet. Average the girth to keep the seams upright.
        arc=np.linalg.norm(np.diff(p,axis=1),axis=2).mean(axis=0)
        u=np.broadcast_to(x0+.84*np.r_[0,arc.cumsum()],p.shape[:2])
        m.grid(ORT,p,np.stack([u,p[:,:,2]],2)/3.2,
               colour,smooth=True,back=sign>0)
        if n<3:
            # The hooked return is one fracture plane. Keep a single
            # mineral seam across the flutes, even at their arrises.
            faces,uv,_,_=m.parts[ORT][-1]
            span=4 if n==0 else 1
            side=faces.reshape(len(p)-1,p.shape[1]-1,2,3,3)
            grain=uv.reshape(len(p)-1,p.shape[1]-1,2,3,2)
            grain[:,:span]=_cleft_grain(side[:,:span],sign)
            if n==0:
                # Keep each side of the sharp crest on one plane.
                grain[:,5]=side[:,5,...,1:]/3.2
                grain[:,6]=side[:,6][...,[0,2]]/3.2
        # Leave the rain cuts legible across the long, rounded seam.
        _break_gloss(m.parts[ORT][-1],.21)
        for i in (0,-1):
            m.poly(ORT,p[i,::sign if i==0 else -sign],col=.46)
        anchors.append(nose)
        for k in g.integers(3,32,3):
            a=nose[k]
            if abs(a[0])<1.12 or a[2]<.25:
                continue
            roots._ivy(m,g,a,np.array([0.,1.,0.]),g.uniform(.094,.25),g.uniform(.19,.58))
    if pits:
        return pocks(sign,band,anchors)
    # Reproject only undercuts where the average arc would compress
    # the grain, and the caps whose cut crosses the long grain.
    for tri,uv,_,_ in m.parts[ORT]:
        normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        a,b=np.moveaxis(3.2*(uv[:,1:]-uv[:,:1]),1,0)
        area=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
        scale=np.linalg.norm(normal,axis=1)
        stretch=(area<.62*scale)|(area>scale)
        if band==0:
            # A sheared UV triangle can keep its area while crushing
            # pores along one axis. Limit both principal stretches here.
            jac=np.linalg.pinv(tri[:,1:]-tri[:,:1])@(uv[:,1:]-uv[:,:1])*3.2
            major,minor=np.linalg.svd(jac,compute_uv=False).T
            stretch|=(minor<.57)|(major>1.001)
        face=np.abs(normal).argmax(1)
        for axis,coords in enumerate(((1,2),(0,2),(0,1))):
            mask=stretch&(face==axis)
            uv[mask]=tri[mask][:,:,coords]/3.2
    if band==0:
        _sheltered(m)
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
        # Short return faces break the parallel walls inside the cleft.
        inner=np.clip((-sign*x-.84)/.16,0.,1.)
        if i%10==0:  # Keep the surveyed collision points fixed.
            inner[::5]=0.
        a+=inner*(.092*np.sin(8*y+1.3*h)+.055*np.cos(17*y-2.4*h))
        b = 1.88+(2.68-.9*f**2)*y*r+cut-.21*h/high
        z = h+.13*x+g.uniform(-.058,.058,n)-f**5*(.53*y+.46*sign*x)
        # Blunt the exposed crown. Pull its lip back into the upper bed.
        a=a*(1.-.21*f**18)+.12*f**18
        b=b-(.17+.29*y)*f**15
        z=z-.36*f**16*(1.-sign*x)
        rings.append(np.stack((sign*a,b,z),axis=1))
        shadow = np.clip((a-.7)*.23+(b-2.6)*.49,.085,.52)
        tones.append(shadow*np.clip(.88+cut+g.uniform(-.15,.25,n),.28,1.14))
    p = np.array(rings)
    # Work the passage wall between its surveyed shoulders. Uneven spacing
    # of the outside chips used to fold the rock back over itself here.
    # Retain the untouched survey for the hull and the hanging growth.
    start=20 if sign>0 else -6
    bed=np.roll(p,-start,axis=1)
    tint=np.roll(np.array(tones),-start,axis=1)
    steps=17
    f=np.linspace(0,1,steps+1)[None,:,None]
    cheek=bed[:,:1]*(1-f)+bed[:,12:13]*f
    y,h=cheek[:,:,1],cheek[:,:,2]
    taper=np.sin(math.pi*f[0,:,0])**.65
    y+=taper*(.044*np.sin(7*y+2*h)+.026*np.sin(14*y-4*h))
    flute=np.sin(9*y+1.45*h+.53*np.sin(4*h+sign)+1.6*sign)
    seam=np.cos(16*y-3*h+sign)
    cheek[:,:,0]+=sign*taper*(-.117+.083*flute+.047*seam+.029*np.cos(13*h+3*y))
    h+=taper*.036*np.sin(11*y+3*h)
    colour=np.array([np.interp(12*f[0,:,0],np.arange(13),row[:13]) for row in tint])
    # Chips follow individual seams instead of continuing through the
    # full height of the exposed wall. Keep both shoulder seats fixed.
    chip=bays.rng(f"passage chips {sign}").uniform(-.074,.084,y.shape)
    cheek[:,:,0]+=sign*taper*chip
    colour*=1-taper*(.09+.32*flute+.105*seam+2.1*chip)
    _skin(m,np.concatenate((cheek,bed[:,13:]),axis=1),
          np.concatenate((colour,tint[:,13:]),axis=1),True)
    # Keep the weathering on the outer walls as surveyed.
    amount=np.full((len(p)-1,n+steps-12,2),.29 if sign<0 else .44)
    amount[:,:steps]=.16
    _break_gloss(m.parts[ORT][0],amount.reshape(-1,1,1))
    m.hull(p[::10,::5].reshape(-1,3))
    for i,j in [(38,12),(33,7),(23,16),(19,11),(12,5),(8,21)]:
        _veil(m,p[i,j:j+3][abs(p[i,j:j+3,0])>1.58],g,5,g.uniform(.6,2.25))
    rock_grain(m)
    faces,uv,_,_=m.parts[ORT][0]
    inner=faces.reshape(len(p)-1,n+steps-12,2,3,3)[:,:steps]
    grain=uv.reshape(len(p)-1,n+steps-12,2,3,2)[:,:steps]
    a,b,c=np.moveaxis(inner,-2,0)
    normal=np.cross(b-a,c-a)
    wall=np.abs(normal[...,0])>.58*np.linalg.norm(normal,axis=-1)
    grain[wall]=_cleft_grain(inner[wall],sign)
    _sheltered(m,inner)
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
    if lip=="wash":
        return water_lip(p,seed,high)
    if lip=="roots":
        return hanging(p,seed,high)
    if lip=="fringe":
        return fringe(p,seed,high)
    if lip=="top":
        return shale(p,seed,high)
    if lip=="edge":
        return overhang(p,seed,high)
    _skin(m,p,np.array(tones))
    m.hull(p[[0,2,11,14],::3].reshape(-1,3))
    for i in (11,6):
        j = g.integers(4,11)
        _veil(m,p[i,j:j+5],g,11,g.uniform(.65,1.36)*min(high,1.4))
    return rock_grain(m)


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
    # Keep the fore and aft contacts on the hull through the full step.
    m.hull(np.vstack((p[0,::4],p[2,::2],p[5,::2],p[7,::4])))
    shift = g.random(2)
    if not seat:
        # Split the shoulder into scoured pockets with smaller chips on their lips.
        def split(a):
            return np.stack((a,.5*(a+np.roll(a,-1,axis=1))),axis=2).reshape(len(a),-1,3)

        n *= 2
        p, tones = split(p), split(tones)
        wet = np.interp(np.arange(n)/2,np.arange(n//2),wet,period=n//2)
        # Broken shelves project above a submerged undercut. Narrow joints
        # run up through both courses, fading at the inner edge of the tread.
        scar = g.random(n)**5
        scar = np.minimum(1.,scar+.29*np.roll(scar,1)+.12*np.roll(scar,-1))
        p[0,1::2,:2] *= g.uniform(.99,1.01,(n//2,1))
        axis = p[2,:,:2]/1.01
        bed = g.uniform(-.035,.035,n)
        rough = g.random(n)**2
        layers = [(1.01,.00,.05,.00,2), (.91,.24,.09,.07,3),
                  (.97,.44,.13,.14,4), (.93,.58,.16,.21,4),
                  (.97,.80,.15,.29,5), (.91,.89,.17,.30,5),
                  (.79,.98,.14,.23,6), (.70,1.,.062,.00,7)]
        p = np.concatenate((p[:2],p[[k for *_,k in layers]]))
        tones = np.concatenate((tones[:2],tones[[k for *_,k in layers]]))
        for row,(radius,z,loss,drop,k) in enumerate(layers,2):
            chip = .7*scar+.3*rough
            radial = radius-loss*scar+g.uniform(-.026,.026,n)
            if row<9:
                radial += bed
                z = z-drop*chip+g.uniform(-.075,.01,n)
                if row>2:
                    z = np.maximum(z,p[row-1,:,2]/height+.027)
                tones[row] *= (1-.72*scar)[:,None]*(1-wet[:,None]*(.48,.24,.66))
            p[row,:,:2] = axis*radial[:,None]
            p[row,:,2] = z*height
    # Follow the rolled edge in both directions so the grain keeps its scale.
    rim = np.concatenate((p,p[:,:1]),axis=1)
    u = np.linalg.norm(np.diff(rim,axis=1),axis=2).mean(axis=0)
    v = np.linalg.norm(np.diff(rim,axis=0),axis=2)
    U,V = np.broadcast_arrays(np.r_[0,u.cumsum()],np.vstack((np.zeros(n+1),v.cumsum(axis=0))))
    uv = shift+np.stack((U,V),axis=2)/3.2
    colors = np.concatenate((tones,tones[:,:1]),axis=1)
    # Keep sharp breaks at the projecting beds.
    for a,b in (((0,8),) if seat else ((0,5),(4,7),(6,10))):
        m.grid(ORT,rim[a:b],uv[a:b],colors[a:b])
    m.poly(ORT,p[0,::-1],col=.25)
    m.poly(ORT,p[-1],shift+p[-1,:,:2]/3.2,tones[-1])
    if not seat:
        # Continuous low mats along the seam, taller sprays gathered above
        # the wettest fractures. Each tuft bends around two neighbouring beds.
        c = bays.m_cover(m)
        def tuft(i,k,size,angle):
            d = p[k,i]*[1.,1.,0.]
            d /= np.linalg.norm(d)
            t = np.array([-d[1],d[0],0.])
            slope = p[k+1,i]-p[k-1,i]
            slope /= np.linalg.norm(slope)
            normal = np.cross(t,slope)
            a = p[k,i]+normal*.005
            e = (math.cos(angle)*t+math.sin(angle)*slope)*size*g.uniform(.31,.56)
            v = (math.sin(angle)*t-math.cos(angle)*slope)*size
            cliff.card(c,a-e-v*.5,a+e-v*.5,v,"moss",col=g.uniform(.21,.41),
                       bow=size*.11,N=normal)

        for i in range(n):
            tuft(i,4 if wet[i]<.4 else 6,g.uniform(.086,.142)*(.82+wet[i]*.5),g.uniform(-1.3,1.3))
        weight = wet**2*(.35+scar)+.02
        for root in g.choice(n,17,replace=False,p=weight/weight.sum()):
            size = g.uniform(.11,.18)
            for j in range(7):
                i = (root+round(g.normal(0,.22*j)))%n
                tuft(i,g.integers(4,9),size*(1-.084*j),g.uniform(-1.4,1.4))
        return rock_grain(m)
    # Tufts follow the damp patches and curl back over the shoulder.
    c = bays.m_cover(m)
    for i in np.flatnonzero(wet>g.uniform(.05,.91,n)):
        d = np.array([x[i],y[i],0.])
        e = np.array([-y[i],x[i],0.])*g.uniform(.037,.081)
        a = p[4,i]+d*.017+[0,0,g.uniform(.001,.029)]
        cliff.card(c,a-e,a+e,.034*d-(0,0,.128),"moss",col=.38,N=.8*d+(0,0,.6))
        cliff.card(c,a+e,a-e,p[g.integers(5,7),i]-a,"moss",col=.35,bow=.013,N=(0,0,1))
    return m


def ribs(sign, start, end, *, chips=40, lichen=20):
    """Three worn guides, with paired raised bands abreast of each stone."""
    m = Mesh()
    grit = Mesh()
    c = bays.m_cover(m)
    g = bays.rng(f"guide {sign} {start}")
    wear = bays.rng(f"cord flakes {sign} {start}")
    azimuth = np.arange(10)*math.tau/10
    ring = np.column_stack((.067*np.cos(azimuth),.09*np.sin(azimuth)))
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
        scale = 1.+.08*np.sin(17*y+phase)+.24*rise-.11*(np.sin(33*y+phase)**14)
        tone = .245+.07*np.sin(4*y+phase)+.068*np.cos(17*y)+.09*rise
        # Keep the section at each join and the underside of the guide.
        # A split takes one shoulder low, with smaller losses at its edges.
        path = np.column_stack((sign*x,y,z))
        rib = sweep(Mesh(),ORT,path,ring,smooth=True,scale=scale)
        active = (y>4.6)&(y>start+.21)&(y<end-.21)
        if sign>0:
            active &= abs(y-10.56)>1.08
        cut = np.zeros_like(rib[:,:,0])
        for k in np.flatnonzero(active):
            cut[k,1:5] = g.uniform(.003,.075,4)
            j = g.integers(1,5)
            cut[k,j] += g.uniform(.04,.31)
            cut[k,j-1] += g.uniform(.02,.11)
            cut[k,j+1] += g.uniform(.02,.11)
        cut[(sign*rib[:,:,0]).min(1)<.85] = 0.
        rib -= cut[:,:,None]*(rib-path[:,None])
        # Break the regular collars on exposed shoulders only. Damp follows
        # seams lengthwise, with independent losses on either side of a band.
        shoulder = (cut>0)&(ring[:,1]>.01)
        wear_depth = wear.uniform(-.038,.095,cut.shape)+rise[:,None]*wear.uniform(0,.17,cut.shape)
        rib -= (shoulder*wear_depth)[:,:,None]*(rib-path[:,None])
        rib[:,:,1] += shoulder*wear.uniform(-.013,.013,cut.shape)
        stain = .25+.043*np.sin(5*y[:,None]+3*azimuth+phase)+wear.uniform(-.059,.059,cut.shape)
        colours = np.where(shoulder,stain,tone[:,None])*(1.-1.37*cut)
        rim = np.concatenate((rib,rib[:,:1]),1)
        skin = Mesh()
        # Unroll each guide as a single worn strip. Changing projection
        # triangle by triangle leaves a visible sawtooth on the shoulders.
        u = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        v = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(rim,axis=1),axis=2).mean(0))]
        grain = np.stack(np.broadcast_arrays(u[:,None],v[None,:]),axis=2)/3.2
        skin.grid(ORT,rim,grain,
                  np.column_stack((colours,colours[:,0]))[:,:,None]*(1.,.94,.66),back=True)
        p,uv,tint,norm = skin.merged()[ORT]
        # Sink a sharp flake inside the larger exposed faces. Leave the
        # perimeter intact to keep a seamless join to the smooth skin.
        d,t = p[:,1]-p[:,0],p[:,2]-p[:,0]
        normal = np.cross(d,t)
        area = np.linalg.norm(normal,axis=1)
        eligible = (normal[:,2]>.18*area)&((sign*p[:,:,0]).min(1)>.95)&(area>.002)
        eligible &= (p[:,:,1].min(1)>max(4.6,start+.21))&(p[:,:,1].max(1)<end-.21)
        if sign>0:
            eligible &= (abs(p[:,:,1]-10.56)>1.08).all(1)
        rows = np.flatnonzero(active&(sign*rib[:,:,0]>.93).all(1))
        weight = cut[rows].max(1)/tone[rows]
        pockets = g.choice(rows,min(16,len(rows)),replace=False,p=weight/weight.sum()) if len(rows) else rows
        # Keep every face bearing grit intact.
        for k in pockets:
            eligible &= ~(p==rib[k,cut[k].argmax()]).all(2).any(1)
        ids = np.flatnonzero(eligible)
        split = np.zeros(len(p),bool)
        if len(ids):
            ids = wear.choice(ids,min(chips,len(ids)),replace=False,p=area[ids]/area[ids].sum())
            split[ids] = True
        m.tris(ORT,p[~split],uv[~split],tint[~split],norm[~split])
        for q,k in enumerate(ids):
            n = normal[k]/area[k]
            w = .19+.43*wear.dirichlet([2,2,2])
            anchor = w@p[k]
            depth = wear.uniform(.005,.015)
            pit = anchor-depth*n
            triangles = np.stack((p[k],np.roll(p[k],-1,0),np.tile(pit,(3,1))),1)
            shade = np.stack((tint[k],np.roll(tint[k],-1,0),np.tile(.52*(w@tint[k]),(3,1))),1)
            # Preserve the surrounding normals at a chip's rim.
            normals = np.stack((norm[k],np.roll(norm[k],-1,0),np.tile(n,(3,1))),1)
            grain = np.stack((uv[k],np.roll(uv[k],-1,0),np.tile(w@uv[k],(3,1))),1)
            m.tris(ORT,triangles,grain,shade,normals)
            if q<lichen:
                across = d[k]/np.linalg.norm(d[k])
                length = wear.uniform(.033,.076)
                e = across*length*wear.uniform(.23,.51)
                v = length*np.cross(n,across)+n*(depth+.011)
                root = pit-.04*v
                cliff.card(c,root-e,root+e,v,"moss",col=wear.uniform(.55,.94),N=n)
        for k in (0,-1):
            m.poly(ORT,rib[k] if k else rib[k,::-1],col=tone[k]*.78)

        # Broken crusts follow the pockets along the wet edge. Root each
        # tuft and flake on a face of the chipped stone.
        for k in pockets:
            j = cut[k].argmax()
            side = 1 if j<3 else -1
            a = rib[k,j]
            d = rib[k,j+side]-a
            t = rib[k-side,j]-a
            n = np.cross(d,t)
            n /= np.linalg.norm(n)
            along = t/np.linalg.norm(t)
            across = np.cross(n,along)
            for q in range(3):
                anchor = a+g.dirichlet([2,1,1])[1:]@np.array([d,t])
                size = g.uniform(.025,.055)
                angle = g.uniform(-1.45,1.45)
                e = size*.48*(math.cos(angle)*along+math.sin(angle)*across)
                v = size*(math.cos(angle)*across-math.sin(angle)*along+.24*n)
                root = anchor-.37*v
                cliff.card(c,root-e,root+e,v,"moss" if q else "weed2",
                           col=g.uniform(.31,.64),bow=-.17*size,N=n)
                if q:
                    _ford_grit(grit,g,*anchor,g.uniform(.009,.022),False)
    # Keep strip coordinates at the flake seams. Limit only faces where
    # a crushed edge or deep cut would otherwise distort the grain.
    for p,uv,_,_ in m.parts[ORT]:
        physical=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
        area=np.abs(np.linalg.det(3.2*(uv[:,1:]-uv[:,:1])))
        ratio=area/physical
        bad=(ratio<.58)|(ratio>1.)
        if bad.any():
            center=uv[bad].mean(1,keepdims=True)
            scale=np.sqrt(np.clip(ratio[bad],.58,1.)/ratio[bad])
            uv[bad]=center+(uv[bad]-center)*scale[:,None,None]
    return m.add(rock_grain(grit))


def recess():
    """Rock at the end of the cleft absorbs the last of the sky."""
    m = Mesh()
    m.box(ORT,(0,-.51,-.6),(3.8,.5,6.91),col=.008,skip="n")
    # The toe of the ridge rises through the recess beside the threshold.
    # Two broken haunches wrap past it and shelter the mouth of the joint.
    # Leave the unlit plug, its centre line and activation surface in place.
    g=bays.rng("rift at the ford")
    x,z=np.meshgrid(np.linspace(-1.9,1.9,36),np.linspace(-.6,6.31,37))
    fade=np.clip(9*np.minimum(1.9-abs(x),np.minimum(z+.6,6.31-z)),0.,1.)
    x+=fade*g.uniform(-.024,.024,x.shape)
    z+=fade*g.uniform(-.048,.048,z.shape)
    joint=x+.098*np.sin(2*z)+.059*np.sin(5*z)
    fold=x+.21*z+.061*np.sin(4*z+x)+.038*np.sin(8*z)
    lip=z-.32*x+.035*np.cos(12*x)
    bed=.5+.27*np.sin(17*fold)+.13*np.cos(33*fold+2*z)
    bed+=.1*np.sin(17*lip)
    split=np.clip((abs(joint)-.096)/.38,0.,1.)
    # Frame the dark doorway with broken overlapping stone on each
    # shoulder. The central split stays clear for the activation ray.
    shoulder=np.clip((abs(joint)-.15)/.64,0.,1.)
    y=-.26+fade*split*(.31+.43*bed)
    y+=fade*shoulder*(.26+.18*np.sin(7*lip+.34*np.cos(x*7)))
    # Keep both cheeks behind the activation strip up to lintel height.
    reveal=np.clip((abs(x)-.78)/.37,0.,1.)
    y-=np.maximum(y-.37,0.)*(1.-reveal)*np.clip((3.12-z)/.46,0.,1.)
    # Above the plug the rift narrows into an unbroken lintel.
    y+=fade*(1-split)*np.clip(z-2.84,0.,1.)*(.25+.28*bed)
    p=np.stack((x,y,z),2)
    tone=.008+fade*(.11+.74*bed**2)*split
    m.grid(ORT,p,p[:,:,(0,2)]/3.2,tone,back=True)
    _break_gloss(m.parts[ORT][-1],.53)
    rock_grain(m)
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
                q = r*s*g.uniform(.9,1.1,8)
                rings.append(np.stack((a+x*q,b+aspect*y*q,h+r*z+slope*x*q),axis=1))
            tone = np.array([.25,.38,.52,.67])[:,None,None]*g.uniform(.6,1.22)
            _pebble(m,np.array(rings),tone*g.uniform(.8,1.1,(4,8,1))*(1.,.93,.79))
    rock_grain(m)
    if sign<0:
        _washout(m,soil)
    return m


def _washout(m,soil):
    """Fine slate bedding exposed beneath the west bank. Keep its high
    points beneath the old roots and let the rim run back into the hill."""
    g=bays.rng("washed earth above the western step")
    x,y=np.meshgrid(np.linspace(-7.66,-4.06,17),np.linspace(4.10,6.02,16))
    x+=g.uniform(-.037,.037,x.shape)
    y+=g.uniform(-.034,.034,y.shape)
    h=np.vectorize(soil)(x,y)
    z=h+g.uniform(.026,.068,x.shape)
    z[[0,-1]]-=.18
    z[:,[0,-1]]-=.18
    stone=np.stack((x,y,z),2)
    # One bedding plane crosses the steep hillside. Keep the grain
    # continuous across the joints in the land below it.
    from stock import FLOOD
    from stock import unit
    across=unit(np.array([1.,0.,-.31]))
    down=unit(np.cross(np.array([.31,.76,1.]),across))
    m.grid(FLOOD,stone,np.stack((stone@across,stone@down),2)/3.2,
           g.uniform(.27,.52,h.shape)[...,None]*[.86,.89,.66])
    for k in range(28):
        a,b,c=stone[g.integers(2,14),g.integers(2,15)]
        _ford_grit(m,g,a,b,c,g.uniform(.018,.078),k%4==0)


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
    # Peeling laminae under the warden's seat. Keep the tested spur landing
    # exposed, with a dry area on the top for the warden and the list.
    import roots_ay as roots
    cover=bays.m_cover(m)
    for j in range(48):
        a,b=p[-1,j],p[-1,(j+1)%48]
        if a[0]<-2.3 and max(a[1],b[1])>-.09 and min(a[1],b[1])<2.27:
            continue
        out=roots.direction(math.tau*(j+.5)/48)
        t=np.linspace(-.19,1.16,8)[:,None]
        line=a+(b-a)*t
        reach=g.uniform(.09,.42)*np.sin(np.linspace(.22,2.89,8))[:,None]**.39
        edge=line+out*(reach+g.uniform(-.078,.034,t.shape))
        top=g.uniform(-.042,.023,t.shape)*np.array([0.,0.,1.])
        plate=np.array([line-.21*out-[0,0,.33],edge-.07*out-[0,0,.22],
                        edge+top-[0,0,.062],edge-.078*out+top,
                        line-.24*out+top-[0,0,.019]])
        uv=np.stack((plate[...,0]+.6*plate[...,2],plate[...,1]-.88*plate[...,2]),2)
        m.grid(ORT,plate,uv/3.2,np.array([.19,.31,.44,.62,.42])[:,None]*g.uniform(.63,1.16,plate.shape[:2]),False)
        for k in (0,-1):
            m.poly(ORT,plate[::1 if k==0 else -1,k],col=.42)
        if j%4!=0:
            roots._ivy(m,g,plate[3,4],out,g.uniform(.16,.37),g.uniform(.18,.41))
        if j%3==0:
            roots._rosette(cover,g,plate[3,3],g.uniform(.26,.52))
    return rock_grain(m)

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
        for j in range(4,14):
            if i==2 and high<1.:
                continue
            a,b=p[i,j:j+2]
            if i==2 and j%3==0:
                continue
            s=np.linspace(-.17,1.15,9)[:,None]
            line=a+(b-a)*s
            out=roots.direction((j+.5)*math.tau/36)
            up=np.array([0.,0.,min(high,.92)])
            reach=g.uniform(.12,.36)*np.sin(np.linspace(.16,2.97,9))[:,None]**.35
            edge=line+out*(reach+g.uniform(-.09,.06,s.shape))+up*g.uniform(-.051,.047,s.shape)
            thick=up*g.uniform(.126,.239,s.shape)
            if seed==17:
                # The water undercuts the tips faster than the shoulder.
                end=np.abs(np.linspace(-1.,1.,len(s)))[:,None]**3
                edge[1:-1]=.25*edge[:-2]+.5*edge[1:-1]+.25*edge[2:]
                edge-=.104*end*out+.041*end*up
                thick*=1.-.57*end
            # Return the underside into the bearing course. Deep diagonal
            # fins leave knife edges where two rows cross on a steep face.
            heel=edge-out*.075-thick
            if seed==17:
                heel-=out*(.029+.046*end)
            plate=np.array([line-out*.28-thick*1.38,heel,
                            edge,edge-out*.061+thick*.21,line-out*.35+up*.095])
            uv=np.stack([plate[...,0]-.57*plate[...,1],plate[...,2]-.63*plate[...,1]],2)
            tint=g.uniform(.71,1.05,plate.shape[:2])*np.array([.16,.32,.68,.71,.33])[:,None]
            m.grid(FLOOD if j%4==1 else ORT,plate,uv/3.2,tint,smooth=seed==17)
            for k in (0,-1):
                m.poly(ORT,plate[::1 if k==0 else -1,k],col=.34)
            anchor=edge[g.integers(2,7)]
            if g.random()<.17:
                roots._canopy(cover,g,anchor,g.uniform(.13,.36))
            if i>2 and g.random()<.78:
                size=g.uniform(.16,.32)
                drop=g.uniform(.19,1.37)*min(high,1.3)
                if seed==1:
                    # Keep fine tips above the next bed, allowing the tilt
                    # and the length variation of the longest strand.
                    drop=min(drop,max(.11,(anchor[2]+.55)*.75))
                _spill(m,g,anchor,out,size,drop,low=seed==17)
    return _shelf_grain(m,seed in (1,8,15,17))


def _shelf_grain(m,unfold):
    from stock import FLOOD
    rock_grain(m)
    if unfold:
        # Unfold the sloping waterline facets about their first edge so
        # that the grain stays the same size across the folded ridge.
        for mat in (ORT,FLOOD):
            for p,uv,_,_ in m.parts.get(mat,()):
                edge=p[:,1]-p[:,0]
                a=edge/np.linalg.norm(edge,axis=1)[:,None]
                b=np.cross(np.cross(a,p[:,2]-p[:,0]),a)
                b/=np.linalg.norm(b,axis=1)[:,None]
                u=uv[:,1]-uv[:,0]
                u/=np.linalg.norm(u,axis=1)[:,None]
                v=np.stack([-u[:,1],u[:,0]],1)
                v*=np.sign((v*(uv[:,2]-uv[:,0])).sum(1))[:,None]
                frame=a[:,:,None]*u[:,None]+b[:,:,None]*v[:,None]
                uv[:]=uv[:,:1]+(p-p[:,:1])@frame/3.2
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
        for k in (4,11):
            at=path[k]
            roots._canopy(cover,g,at,g.uniform(.28,.63))
            roots._rosette(cover,g,at,g.uniform(.19,.43))

    return m


def pocks(sign,band,anchors):
    """Rain pits in crusted mineral runs. The throat of each hole darkens inward."""
    import roots_ay as roots
    g=bays.rng(f"pitting {sign} {band}")
    m=Mesh()
    a=np.linspace(0.,math.tau,15)
    for j,line in enumerate(anchors):
        for k in g.choice(np.arange(6,29),2,replace=False):
            # A pit needs stone around its whole rim. Leave the narrow
            # innermost splinter bare where it meets the open passage.
            if band==0 and j==0:
                continue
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
    return rock_grain(m)


def hanging(p,seed,high):
    """Branching strands of unequal ages follow the water over a ledge."""
    import roots_ay as roots
    m=Mesh()
    cover=bays.m_cover(m)
    g=bays.rng(f"runlets {seed}")
    for i in range(7):
        j=int(g.integers(3,16))
        start=p[g.choice([6,11,11,12]),j]
        out=roots.direction(j*math.tau/36)
        side=roots.direction(j*math.tau/36+math.pi/2)
        up=np.array([0.,0.,1.])
        phase=g.uniform(.1,6.)
        size=g.uniform(.019,.079)
        drop=g.uniform(.29,1.75)*min(1.65,high)
        if seed==1:
            # The sloping lower ledge crosses beneath this bed. The longest
            # roots end in the gap, with a little room for their side shoots.
            drop=min(drop,max(.076,start[2]+.55))
        t=np.linspace(0,1,17)
        over=.24-.48*np.exp(-t*19)+.068*np.sin(t*11+phase)
        drift=.157*np.sin(t*7+phase)+t*g.uniform(-.42,.42)
        line=start+np.outer(over,out)+np.outer(drift,side)+np.outer(.182*np.sin(9*t)*np.exp(-6*t)-t*drop,up)
        line[0]=start-.26*out
        roots._root(cover,line,size*(1.-t*.96),6,phase,.74)
        for k in sorted(g.choice(range(3,13),3,replace=False)):
            u=np.linspace(0,1,9)
            lean=g.uniform(-.29,.29)
            path=line[k]+np.outer(u*lean+.048*np.sin(9*u),side)+np.outer(.046*np.sin(u*7),out)
            fall=g.uniform(.13,.62)
            if seed==1:
                fall=min(fall,max(.043,line[k,2]+.645))
            path-=np.outer(u*fall,up)
            roots._root(cover,path,(1.-u*.9)*min(.018,size*.49),4,k,.86)
            if k%3==0:
                roots._ivy(m,g,path[2],out,g.uniform(.06,.159),g.uniform(.18,.43))
            else:
                a=path[3]
                roots.lock(cover,a-.046*side,a+.046*side,path[-1]-a,"beard",bow=.028,N=out,col=.81)
        if i%2==0:
            roots._fronds(cover,g,line[2],g.uniform(.24,.59))
    return m


def shale(p,seed,high):
    """Splits in the crown expose smaller, overlapping scales above the large beds."""
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    cover=bays.m_cover(m)
    g=bays.rng(f"fractured shingle {seed}")
    # Leave the nearly horizontal crown of the low shelf intact. Keep
    # the splitting at its lower edge where the water cuts beneath it.
    for i in ((12,) if seed==15 else (12,14)):
        for j in range(5,14):
            a,b=p[i,j:j+2]
            out=roots.direction((j+.5)*math.tau/36)
            up=np.array([0.,0.,min(.98,high)])
            # Follow the slope of this particular triangle, including beds
            # dipping out over the water. Deep heels key back into the bank.
            s=np.linspace(-.13,1.23,8)[:,None]
            hinge=a+(b-a)*s
            split=g.uniform(-.12,.06,s.shape)
            reach=g.uniform(.13,.36)*np.sin(np.linspace(.16,2.97,len(s)))[:,None]**.45
            edge=hinge+out*(reach+split)+up*g.uniform(-.078,.047,s.shape)
            thick=up*g.uniform(.126,.226,s.shape)
            if seed==15:
                edge+=.059*out+.033*up
                thick*=1.37
            bed=np.array([hinge-.25*out-.31*up,edge-.052*out-thick*.82,
                          edge,edge-.105*out+thick*.27,hinge-.43*out+up*.037,hinge-.72*out-.39*up])
            uv=np.stack((bed[...,0]+.39*bed[...,1],bed[...,1]-.81*bed[...,2]),2)
            tint=g.uniform(.63,1.11,bed.shape[:2])*np.array([.15,.28,.54,.57,.37,.18])[:,None]
            m.grid(FLOOD if (j+i)%3!=1 else ORT,bed,uv/3.2,tint,smooth=False)
            for k in (0,-1):
                m.poly(ORT,bed[::1 if k==0 else -1,k],col=.32)
            anchor=edge[g.integers(2,6)]
            if g.random()<.52:
                _spill(m,g,anchor,out,g.uniform(.12,.26),g.uniform(.19,.62))
            if g.random()<.13:
                roots._rosette(cover,g,anchor,g.uniform(.21,.46))
    return rock_grain(m)


def _pebble(m,p,tone):
    """Roll the highlights continuously across the shoulder and crown."""
    # Close the last ring at a single rounded summit. Grid welds the
    # coincident apex normals. The buried base stays on its own plane.
    top = p[-1].mean(0)
    top[2] += .11*np.linalg.norm(p[-1]-top,axis=1).mean()
    rim = np.concatenate((p,np.broadcast_to(top,p[:1].shape)))
    colour = np.concatenate((tone,tone[-1:]))
    rim = np.concatenate((rim,rim[:,:1]),axis=1)
    m.grid(ORT,rim,rim[:,:,:2]/3.2,np.concatenate((colour,colour[:,:1]),axis=1))
    m.poly(ORT,p[0,::-1],col=.42)


def _ford_grit(m,g,x,y,z,r,moss,rounded=True):
    """A chip with a round shoulder and a tuft caught under its lee edge."""
    if r<.031:
        # A buried point holds the flake in steep mud. Spend the facets
        # around its shoulder, where it catches the light.
        angle = math.tau*np.arange(5)/5+g.uniform(0,math.tau)
        q = g.uniform(.72,1.22,5)
        edge = np.stack((q*np.cos(angle),q*np.sin(angle)*g.uniform(.5,1.1),
                         g.uniform(-.22,.28,5)),1)
        v = np.vstack((edge,[.18,-.14,g.uniform(.46,.94)],[0,0,-1.25]))
        i = np.arange(5)
        t = np.vstack((np.stack((i,(i+1)%5,i*0+5),1),
                       np.stack(((i+1)%5,i,i*0+6),1)))
        tri = (v*r+(x,y,z))[t]
        tint = g.uniform(.19,.74)*np.array([1.,.84,.63])
        m.tris(ORT,tri,tri[:,:,:2]/3.2,tint*(.69+.36*v[t,2,None]),unit(v[t]) if rounded else None)
        return
    u,v = _outline(6,2.17)
    q = r*g.uniform(.87,1.12,6)
    a = u*q
    b = v*q*g.uniform(.64,1.39)
    skew = g.uniform(-.28,.28)
    tilt = g.uniform(-.25,.25)
    p = np.array([np.column_stack((x+t*(a+b*skew),y+t*b,z+h*r+tilt*a))
                  for t,h in ((.77,-1.45),(1.,.23),(.56,.73))])
    tone = np.array([.18,.47,.69])[:,None,None]*g.uniform(.42,1.04)
    _pebble(m,p,tone*g.uniform(.8,1.11,(3,6,1))*(1.,.91,.73))
    if moss:
        cover = bays.m_cover(m)
        # Short fans rooted at the actual shoulder. Let one spray bend
        # down around it and the other rise obliquely out of the crack.
        for i in g.choice(len(u),3,replace=False):
            d = unit(p[1,i]-[x,y,p[1,i,2]])
            e = np.array([-d[1],d[0],tilt+skew])*r*g.uniform(.21,.46)
            k = p[1,i]-.09*r*d
            tip = r*(g.uniform(.24,.41)*d-(0,0,g.uniform(.39,.82)))
            cliff.card(cover,k-e,k+e,tip,"moss",bow=.14*r,
                       col=g.uniform(.47,.83),N=unit(d+(0,0,.46)))
            shoot = r*(.26*d+(0,0,.59+tilt))+.64*e
            cliff.card(cover,k+e*.64,k-e*.64,shoot,"weed2",
                       col=.53,N=unit(d+(0,0,.68)))


def _ford_toe(soil,sign,band,fine=False):
    """Undercut earth, with loose fans of gravel below each washed-out notch."""
    from stock import SILT
    m = Mesh()
    g = bays.rng(f"shoal {sign} {band}")
    # The east bank is interrupted by the spur leading to the warden.
    limits = ((6.,11.),(11.,16.)) if sign<0 else ((6.,9.46),(11.66,16.))
    lo,hi = limits[band]
    n = 64
    ys = np.linspace(lo,hi,n)
    rim = []
    tone = []
    for y in ys:
        # Follow the drawn bank, stopping short of the outermost cord.
        outer = 1.592+.14*np.sin(.94*y+.3)+.11*np.cos(.62*y)
        bank = next((a for a in np.arange(1.8,3.16,.05) if soil(sign*a,y)>0.),3.16)
        foot = max(outer+.072,bank-.18+.107*np.sin(6.1*y)+g.uniform(-.094,.085))
        row = []
        for dx,h in ((-.07,-.24),(0.,.008),(.088,.084),(.22,.105),(.47,.046),(.68,-.2)):
            x = sign*(foot+dx+g.uniform(-.028,.028))
            z = max(soil(x,y),-.054)+h+g.uniform(-.033,.032)
            row.append((x,y,z))
        rim.append(row)
        tone.append(g.uniform(.4,1.39,6)*(.16,.27,.49,.58,.51,.22))
    p = np.array(rim)
    p[[0,-1],:,2] -= .26
    if fine:
        # Barycentric points on the actual sloping triangles, so that
        # even a 12 mm flake picks up the shore under its centre.
        for k in range(3,n-4):
            for i in (1,1,2,2,2,3,3,3):
                a,b,c=p[k,i],p[k+1,i],p[k+1,i+1]
                if g.random()<.5:
                    b=p[k,i+1]
                x,y,z=g.dirichlet([1,1,1])@np.array([a,b,c])
                _ford_grit(m,g,x,y,z,g.uniform(.009,.030),False)
        return rock_grain(m)
    colours = np.array(tone)[...,None]*(.227,.179,.097)
    m.grid(SILT,p,p[:,:,:2]/4,colours,back=sign<0)
    for j in range(18):
        k = int(4+(n-8)*(j+g.random())/18)
        for i in range(6):
            b = int(np.clip(k+g.integers(-2,3),3,n-4))
            t = g.uniform(1.4,3.8)
            a = int(t)
            x,y,z = p[b,a]+(t-a)*(p[b,a+1]-p[b,a])
            r = g.uniform(.068,.144) if i==0 else g.uniform(.019,.066)
            _ford_grit(m,g,x,y,z,r,(j+i)%3==0)
    # A ragged fringe hangs from the lip above the washed grain.
    c = bays.m_cover(m)
    for b in g.choice(np.arange(2,n-2),42,replace=False):
        i = g.choice([2,3])
        a = p[b,i]-(0,0,.009)
        for j in range(3):
            angle = g.uniform(-1.45,1.45)
            d = np.array([-sign*math.cos(angle),math.sin(angle),0])
            # Narrow, twisted sprays break up the lip. The wide blade
            # bends down the bank, its neighbour turns up into the light.
            e = np.array([-d[1],d[0],.58*math.sin(3*angle)])*g.uniform(.022,.052)
            tip = d*g.uniform(.035,.072)-(0,0,g.uniform(.041,.093))
            cliff.card(c,a-e,a+e,tip,"moss",bow=g.uniform(.021,.036),
                       col=g.uniform(.43,.77),N=unit(d+(0,0,.58)))
            shoot = .43*tip+.62*e+(0,0,g.uniform(.082,.134))
            cliff.card(c,a-e*.67,a+e*.67,shoot,
                       "weed2" if j else "tuft",col=.64,N=unit(d+(0,0,1)))
    return rock_grain(m)


def _cord_silt(sign):
    """Short bars of mud and grit accumulate between adjacent stone cords."""
    from stock import SILT
    m = Mesh()
    g = bays.rng(f"caught in the guides {sign}")
    for i in (0,1):
        for j in range(10):
            y = 6.43+j*1.012+g.uniform(-.19,.22)
            if sign>0 and abs(y-10.56)<1.31:
                continue
            half = g.uniform(.18,.39)
            ys = np.linspace(y-half,y+half,9)
            x = 1.17+.211*(i+.5)+.14*np.sin(.94*ys+.3)+.11*np.cos(.62*ys)
            w = np.sin(np.linspace(0,math.pi,9))
            mid = g.uniform(.041,.078)*w+g.uniform(-.018,.014,9)
            x += g.uniform(-.021,.021,9)
            p = np.array([np.column_stack((sign*(x+a),ys,z))
                          for a,z in ((-.093,mid-.164),(-.05,mid-.014),(0.,mid),
                                      (.054,mid-.011),(.091,mid-.164))]).transpose(1,0,2)
            p[[0,-1],:,2] -= .17
            m.grid(SILT,p,p[:,:,:2]/4,g.uniform(.037,.17,p.shape[:2])[...,None]*(1.,.81,.51),back=sign<0)
            for q,k in enumerate(g.choice(np.arange(1,8),3 if j%4==3 else 4,replace=False)):
                _ford_grit(m,g,sign*x[k],ys[k],mid[k],
                           g.uniform(.032,.062),q==0)
                a,b = p[k,2],p[k,g.choice([1,3])]
                _ford_grit(m,g,*(a*.21+b*.79),g.uniform(.012,.03),False)
    return rock_grain(m)


def dress_ford(P,soil):
    """The low banks and deposits are visual dressing, clear of the spur."""
    for sign,side in ((-1,"West"),(1,"East")):
        for band in (0,1):
            P.put(f"AyGeminGrit{side}{band}",lambda s=sign,b=band: _ford_toe(soil,s,b,True),0,0)
            P.put(f"AyGeminShoal{side}{band}",lambda s=sign,b=band: _ford_toe(soil,s,b),0,0)
        P.put(f"AyGeminSilt{side}",lambda s=sign: _cord_silt(s),0,0)


def rock_grain(m):
    """Preserve scale on steep returns and undercuts, where projecting the
    whole bed from one side would stretch the grain down a thin edge."""
    from stock import FLOOD
    for mat in (ORT,FLOOD):
        for p,uv,_,_ in m.parts.get(mat,()):
            normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            dominant=np.abs(normal).argmax(1)
            for axis,coords in ((0,(1,2)),(1,(0,2)),(2,(0,1))):
                mask=dominant==axis
                uv[mask]=p[mask][:,:,coords]/3.2
    return m


def outcrop(sign,foot=False):
    """Broken blocks pin the crest and fill the deep joint at the bluff end."""
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"broken outcrop {sign} {foot}")
    cover=bays.m_cover(m)
    x,y=_outline(12,3.4)
    for j in range(21):
        if foot:
            q=j%7
            anchor=np.array([sign*(12.76+.156*q),2.03+q*.69,2.74+j//7*1.87-.21*q])
            size=g.uniform(1.34,1.76)
        else:
            anchor=np.array([sign*(.04+.229*(j%7)),2.04+j//7*.53,8.92-.24*(j%7)-j//7*.17])
            size=g.uniform(.43,.78)
            if sign<0:
                anchor[2]-=.23
        rings=[]
        for h,t in ((-1.46,.69),(-.73,.95),(-.28,1.),(.11,.91),(.49,.72),(.59,.45)):
            r=size*t*g.uniform(.87,1.14,len(x))
            p=np.stack((x*r-.31*sign*h*size,y*r,h*size-.26*sign*x*r+g.uniform(-.15,.11,len(x))*size),1)
            rings.append(p+anchor)
        p=np.array(rings)
        tone=g.uniform(.58,1.16,p.shape[:2])*np.array([.14,.18,.25,.37,.46,.38])[:,None]
        _skin(m,p,tone)
        if j%3==0:
            roots._ivy(m,g,p[4,3],np.array([0.,1.,0.]),size*.37,size*1.22)
        if j%4==0:
            # The bluff is a much larger boulder. Tuck the root ball
            # into its shoulder so the first transparent leaflet clears it.
            seat=.77*p[4,2]+.23*anchor if foot else p[4,2]
            roots._canopy(cover,g,seat,size*(.44 if foot else .77))
    return rock_grain(m)


def fringe(p,seed,high):
    """Forked root hairs trail from thin horizontal seams of moss."""
    import roots_ay as roots
    g=bays.rng(f"fork hairs {seed}")
    m=Mesh()
    cover=bays.m_cover(m)
    for j in range(5,14):
        out=roots.direction((j+.5)*math.tau/36)
        side=roots.direction((j+.5)*math.tau/36+math.pi/2)
        a,b=p[11,j:j+2]
        # Follow the rolled edge. Sink both ends in the rock.
        t=np.linspace(0.,1.,8)
        edge=a+np.outer(t,b-a)+np.outer(.17*np.sin(math.pi*t)-.073,out)
        edge[:,2]+=.035*np.sin(8*t+j)
        roots._root(cover,edge,g.uniform(.028,.074,len(t)),5,j,.72)
        for k in (2,5):
            start=edge[k]
            h=g.uniform(.17,.93)*min(1.32,high)
            run=g.uniform(-.31,.31)
            line=start+np.outer(.19*np.sin(2.3*t)+.04*np.sin(9*t),out)
            line+=np.outer(t*run+.046*np.sin(8*t),side)
            line[:,2]-=t*h
            roots._root(cover,line,g.uniform(.011,.026)*(1.-.88*t),4,k,.71)
            if k==5:
                roots._rosette(cover,g,start,g.uniform(.17,.37))
            u=np.linspace(0.,1.,6)
            fork=line[3]+np.outer(.067*np.sin(4*u),out)+np.outer(-run*.48*u,side)
            fork[:,2]-=h*u*g.uniform(.25,.83)
            roots._root(cover,fork,.014*(1.-.82*u),3,k,.68)
            if seed==1 and k==2:
                # Bring the branching seam out onto the ledge above the
                # lower fork, carrying small ferns at the first exposed node.
                tuft=bays.rng(f"joint-{seed}-{j}")
                roots._rosette(cover,tuft,line[2]+.045*out,.176)
                for dx in (-1,1):
                    end=line[2]+.121*dx*side-.072*out+.083*np.array([0.,0.,1.])
                    stem=np.array([line[3],line[2]+.064*dx*side+.044*out,end])
                    roots._root(cover,stem,np.array([.006,.014,.019]),4,k,.68)
            for q in (1,3,5):
                e=side*g.uniform(.017,.055)
                roots.lock(cover,line[q]-e,line[q]+e,line[q+2]-line[q],
                           "beard",bow=.042,N=out,col=.83)
    return m


def water_lip(p,seed,high):
    """Weathering runs around the low end of the bed, transverse to the face.
    Thin fractured scales shelter cushions of moss and laps of trailing roots."""
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"wave-cut {seed}")
    spray=bays.rng(f"spray {seed}")
    cover=bays.m_cover(m)
    up=np.array([0.,0.,1.])
    runners=[]
    thickness=[]
    for j in range(-6,5):
        out=roots.direction((j+.5)*math.tau/36)
        tangent=roots.direction((j+.5)*math.tau/36+math.pi/2)
        for n,i in enumerate((6,11,13)):
            a,b=p[i,j],p[i,j+1]
            t=np.linspace(-.13,1.09,8)[:,None]
            line=a+t*(b-a)
            run=g.uniform(.05,.21)*np.sin(np.linspace(.12,3.06,8))[:,None]**.61
            reach=run+g.uniform(-.021,.033,t.shape)
            height=g.uniform(.048,.081,t.shape)
            lip=line+out*reach+up*g.uniform(-.012,.012,t.shape)
            heel=lip-height*up-.028*out
            if seed==17:
                # Round the exposed ends down into the seam. Stagger
                # the bevels so the nose tapers into a thin broken flake.
                end=np.abs(np.linspace(-1.,1.,len(t)))[:,None]**3
                lip[1:-1]=.2*lip[:-2]+.6*lip[1:-1]+.2*lip[2:]
                lip-=end*(.055*out+.023*up)
                heel=lip-height*(1.-.56*end)*up-spray.uniform(.031,.074,t.shape)*out
            r=np.array([line-out*.23-.12*up,heel,lip,
                        lip-out*.039+.019*up,line-.17*out+.023*up,line-.29*out-.11*up])
            if seed==17:
                r[3]=lip-spray.uniform(.019,.052,t.shape)*out+spray.uniform(.007,.022,t.shape)*up
            tint=g.uniform(.67,1.04,r.shape[:2])*np.array([.12,.21,.48,.56,.41,.18])[:,None]
            m.grid(ORT if n==0 else FLOOD,r,r[...,:2]/3.2,tint,smooth=seed==17)
            for k in (0,-1):
                m.poly(ORT,r[::1 if k==0 else -1,k],col=.32)
            # A broken crust on the shoulder. Include the fines that
            # collect at the heel of the tallest projecting flakes.
            for k in g.choice(np.arange(1,7),2,replace=False):
                chip=r[3,k]
                _ford_grit(m,g,*chip,g.uniform(.012,.028),False,rounded=False)
                if g.random()<.64:
                    a=chip+.004*up
                    w=tangent*g.uniform(.021,.046)
                    cliff.card(cover,a-w,a+w,.044*out+.017*up,"moss",
                               bow=.016,N=up,col=.57)
            if g.random()<.73:
                k=g.integers(2,6)
                anchor=lip[k]
                roots._ivy(m,g,anchor,out,g.uniform(.09,.22),g.uniform(.094,.27))
                for q in range(4):
                    a=lip[np.clip(k+q-2,1,6)]
                    w=tangent*g.uniform(.016,.067)
                    d=out*.037-up*g.uniform(.037,.18)
                    # Turn the free ends off the lip into the runnel.
                    skew=.23*(q-1.5)*w
                    if seed==17:
                        # Broad rooted cushions wrap the rim. Split some
                        # into shorter leafy falls rather than pinched locks.
                        base=a-.021*out+.009*up
                        w+=up*spray.uniform(-.013,.013)
                        d+=out*.024+tangent*spray.uniform(-.051,.051)
                        cell=spray.choice(("moss","beard","moss","moss","beard"))
                        cliff.card(cover,base-w,base+w,d,cell,bow=.022,N=out,col=spray.uniform(.43,.71))
                        continue
                    roots.lock(cover,a-w-.14*d,a+w+.14*d,d+skew,"beard",bow=.016,col=.68,N=out)
            if i==11:
                # A continuous runner folds over the successive shelves.
                # Its smaller forks find the cracks below the wet edge.
                u=np.linspace(0.,1.,8,endpoint=False)
                run=a+np.outer(u,b-a)
                run+=np.outer(.115+.038*np.sin(4*(j+u)),out)
                run+=np.outer(.062+.042*np.sin(6*(j+u)),up)
                runners.extend(run)
                thickness.extend(g.uniform(.012,.023,8))
    path=np.array(runners)
    path[[0,-1]]*=.92
    path[[0,-1],2]-=.115
    thickness=np.array(thickness)
    thickness[[0,-1]]=.001
    for _ in range(4):
        path=roots._heartwood(path)
    roots._root(cover,path,thickness,5,seed,.52)
    t=np.linspace(0.,1.,5)
    for k in range(4,len(path),12):
        v=path[k+1]-path[k-1]
        fork=path[k]+np.outer(t,v*.68)+np.outer(.041*np.sin(t*4),roots.direction((k/8-6)*math.tau/36))
        fork-=np.outer(.149*t**1.48,up)
        roots._root(cover,fork,.011*(1.-.97*t),3,k,.53)
    return _shelf_grain(m,seed==17)


def _shade_crown(m,g,at,size,facing,n):
    """Long fronds fold down either side of a curved, twisting midrib."""
    import roots_ay as roots
    from lite import climber
    from stock import FOLIAGE, LEAF, leaf
    look=climber.Look(cells=leaf.cells(FOLIAGE),leaf=LEAF)
    u,v,w,h=climber._cell(look,"palm")
    t=np.linspace(0.,1.,15)[:,None]
    uv=np.stack(np.broadcast_arrays([u,(u+w)/2,w],h+(v-h)*t),2)
    up=np.array([0.,0.,1.])
    for i in range(n):
        age=i/(n-1)
        a=facing+1.37*math.sin(2.4*i+.79)+g.uniform(-.17,.17)
        d=roots.direction(a)
        right=roots.direction(a+math.pi/2)
        length=size*(.53+.61*math.sin(2.16*age))*g.uniform(.86,1.17)
        slope=g.uniform(1.32,1.57)-.87*age
        bend=.95+1.46*age+g.uniform(-.18,.21)
        theta=slope-bend*t
        mid=at+(length/bend)*(d*(math.sin(slope)-np.sin(theta))
                             +up*(np.cos(theta)-math.cos(slope)))
        mid+=right*length*g.uniform(-.16,.16)*t**2
        normal=up*np.cos(theta)-d*np.sin(theta)
        roll=g.uniform(-.73,.73)*t+g.uniform(-.39,.39)
        width=length*g.uniform(.16,.24)*(.41+.66*np.sin(math.pi*t**.75))
        side=width*(right*np.cos(roll)+normal*np.sin(roll))
        fold=width*g.uniform(.27,.53)*(normal*np.cos(roll)-right*np.sin(roll))
        blade=np.stack((mid-side-fold,mid,mid+side-fold),1)
        tint=g.uniform(1.48,2.14)*(.48+.56*np.sin(t*2.42))*[.85,1.,.89]
        m.grid(LEAF,blade,uv,tint,back=True)
        # Retain the rooted end, arch and tip, including the midrib and
        # full UV island. Decimating across blades would join their edges.
        m.distant.grid(LEAF,blade[::7],uv[::7],tint[::7],back=True)


def shade_ferns(soil,sign,band):
    """Crowns in the exposed seams of the tilted beds above the wet roots."""
    m=Mesh()
    m.distant=Mesh()
    g=bays.rng(f"ledge crowns {sign} {band}")
    seats={
        # Root the lower west crowns in the exposed lips either side of the step.
        (-1,0): (
            (-2.87,5.54,1.81,.71,.16,7),(-3.23,6.34,1.95,1.29,.06,11),
            (-3.32,6.69,1.91,.55,.63,6),(-4.82,6.69,2.19,.96,2.69,8),
            (-5.64,6.74,2.25,.72,1.65,6),(-2.90,6.96,1.51,.58,.47,7)),
        (-1,1): (
            (-3.25,4.53,3.57,.72,1.12,7),(-4.5,5.07,3.89,1.19,1.21,9),
            (-5.76,4.98,4.44,.61,1.52,6),(-7.16,4.96,4.31,1.01,1.27,7),
            (-8.41,5.61,4.48,.84,1.02,7),(-9.06,6.32,3.59,1.26,1.43,9)),
        (1,0): (
            (3.58,4.25,1.49,.74,2.11,7),(4.32,4.48,1.37,1.16,1.93,10),
            (5.72,4.64,1.11,.78,1.89,7),(6.24,4.97,1.03,.51,2.24,5),
            (3.54,5.34,.72,.65,2.14,6))}
    for x,y,z,size,a,n in seats[sign,band]:
        if z>soil(x,y):
            at=np.array([x,y,z])-.039*np.array([-.74*sign,.68,.32])
            _shade_crown(m,g,at,size,a,n)
    return m


def seam_roots(beds, seed, shoots=9, reach=1.34, min_height=3.65):
    """Fine branching roots in the rain cracks of a steep rock face.

    Use the face meshes in place coordinates, joint running up Z, rain
    coming from +Y. Each shoot starts on a forward triangle of a bed.
    """
    import roots_ay as roots
    from stock import SLATE,ORT
    m,g=Mesh(),bays.rng(f"split fern {seed}")
    cover=bays.m_cover(m)
    p=np.concatenate([q for bed in beds for mat in (SLATE,ORT)
                      for q,*_ in bed.parts.get(mat,())])
    a=p.mean(1)
    x,y,z=a.T
    ok=(z>min_height)&(y>3.13)&(abs(x)>.57)&(abs(x)<3.51)
    choices=np.flatnonzero(ok)
    out=np.array([0.,1.,0.])
    for j in range(shoots):
        if not len(choices):
            break
        target=g.choice(choices)
        d=np.linalg.norm((a[:,[0,2]]-a[target,[0,2]])*[1.,.49],axis=1)
        group=choices[d[choices]<.19]
        i=group[y[group].argmax()]
        root=a[i]
        choices=choices[d[choices]>.48]
        height=min(reach*g.uniform(.45,1.06),(root[2]-2.99)/1.34)
        sign=g.choice([-1,1])
        t=np.linspace(0.,1.,12)
        path=root+np.stack([sign*(.23*t+.054*np.sin(7*t)),
                            .19*(1.-np.exp(-16*t))+.082*np.sin(3*t),
                            .091*np.sin(8*t)*np.exp(-7*t)-height*t],1)
        path[0]-=.043*out
        roots._root(cover,path,.026*(1.-.91*t),5,j,.61)
        _spill(m,g,root,out,g.uniform(.19,.36),height*.87)
        for k in (2,5,7):
            u=np.linspace(0.,1.,6)
            drift=sign*(.22 if k==5 else -.19)
            tip=path[k]+np.stack([drift*u+.023*np.sin(6*u),
                                   .076*np.sin(4*u),-height*u*g.uniform(.29,.65)],1)
            roots._root(cover,tip,.011*(1.-.94*u),3,k,.77)
            if k==5:
                roots._ivy(m,g,tip[1],out,.114,height*.38)
            else:
                r=np.array([.053,0.,0.])
                roots.lock(cover,tip[2]-r,tip[2]+r,tip[-1]-tip[2],
                           "beard",bow=.026,N=out,col=.82)
    return m
