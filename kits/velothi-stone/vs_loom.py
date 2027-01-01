"""Virtluush. The long web above the reed path, and the ribs which carry it."""
import math
import numpy as np

from lite import grown
from vs_stock import ASH, DARK, TRIM, SILK, Z, ROPE, Mesh, craft, curve, sweep, tube, unit
from vs_overgrowth import _leaf


def veil(outline,sag,seed,heavy=False,burnt=False):
    """Threads, fold and shredded selvedge use the same tension surface."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    a,b,c,d=np.array(outline,float)
    n=76 if np.linalg.norm(b-a)>10 else 40
    if burnt:
        heavy=False
    u,v=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,17))
    x,y=u[...,None],v[...,None]
    top=a+x*(b-a)
    foot=d+x*(c-d)
    normal=unit(np.cross(b-a,d-a))
    pull=np.sin(math.pi*u)
    phase=rng.uniform(0,math.tau)
    fold=np.sin(31*u+phase+2*v)+.38*np.sin(68*u-3*v)
    fall=sag*pull*(.76+.44*v+.21*np.cos(6*u+phase))
    scallop=(.096+.061*np.cos(23*u+phase))*pull*v**4
    pleat=pull*(.084*fold+.25*sag*np.sin(math.pi*v))
    p=top+y*(foot-top)-(fall+scallop)[...,None]*Z+pleat[...,None]*normal
    # The taut edge ropes carry a smooth catenary even where the
    # spider cloth itself bunches into folds under them.
    for k,left,right,depth in ((0,a,b,.82),(-1,d,c,1.28)):
        r=x[k]
        cord=left+(right-left)*r-Z*sag*depth*(4*r*(1-r))
        q=np.linspace(0.,1.,4)[:,None,None]
        rows=slice(0,4) if k==0 else slice(-1,-5,-1)
        p[rows]+=(1-q)**2*(cord-p[k])
    length=np.linalg.norm(b-a)
    if length>10:
        # The ragged underside has several load points. Bundles pull the
        # edge down and inward, taking the adjacent felt with them.
        draw=np.zeros_like(u)
        for x0,w0,d0 in ((.22,.067,.29),(.51,.083,.51),(.71,.062,.16)):
            draw+=d0*np.exp(-((u-x0)/w0)**2)
        p-=Z*(draw*v**2)[...,None]
    uv=np.stack([u*length/4.8+.13*seed,(.49-.47*v)+(.5 if heavy else 0)],2)
    radius=np.hypot((u-.62)*1.2,v-.55)+.027*np.sin(61*u-23*v)
    # Let the cutout silk carry the little holes. For the burned
    # opening relax the rim toward an ellipse before binding the cut.
    keep=np.ones((16,n),bool)
    if length>10 and heavy:
        # A tear pulls the pale strands round its edge into cords. Trace
        # the actual boundary so that no threads terminate in open air.
        radius=np.minimum.reduce([np.hypot((u-at)*ratio,v-level)+.013*np.sin(31*u-17*v)
                        for at,level,ratio in ((.22,.46,3.5),(.57,.56,2.4),(.83,.38,4.1))])
    if burnt or (length>10 and heavy):
        keep=(radius[:-1,:-1]+radius[1:,:-1]+radius[:-1,1:]+radius[1:,1:])>.86
        cells=np.pad(keep,1,constant_values=True).astype(int)
        around=cells[1:,1:]+cells[:-1,1:]+cells[1:,:-1]+cells[:-1,:-1]
        rim=(around>0)&(around<4)
        for j in range(3):
            # Smooth along the boundary, never across an open cell.
            mask=rim.astype(float)[...,None]
            adjacent=sum(np.roll(mask,shift,axis=axis) for axis in (0,1) for shift in (-1,1))
            total=sum(np.roll(p*mask,shift,axis=axis) for axis in (0,1) for shift in (-1,1))
            p[rim]=((total+p*2)/(adjacent+2))[rim]
    colour=(1.35+.27*fold+.2*np.cos(13*u+phase))
    if burnt:
        colour*=np.clip(6*(radius-.17),.14,1.)
    m.grid(SILK,p,uv,colour)
    m.parts[SILK][-1]=tuple(q[np.repeat(keep.ravel(),2)] for q in m.parts[SILK][-1])
    def spin(path,r):
        tube(m,ASH,path,r,4,(1.56,1.45,1.26))
    # Torn ends curl back to their closest sound crossing. Trace only
    # the actual edges of the surviving web, including the burned tear.
    rim_width=.017 if length>10 else .006
    for i,j in np.argwhere(keep[:,:-1]!=keep[:,1:]):
        spin(p[i:i+2,j+1],rim_width)
    for i,j in np.argwhere(keep[:-1]!=keep[1:]):
        spin(p[i+1,j:j+2],rim_width)
    if length>10:
        # Draw paired edge lines with the same fall as the felt.
        spin(p[0],.014 if heavy else .005)
        if heavy:
            spin(p[-2],.012)
            for j in (0,-1):
                for offset in (8,21,32):
                    a=p[0,j]
                    b=p[-2,offset if not j else -offset]
                    t=np.linspace(0,1,24)[:,None]
                    spin(a+(b-a)*t-.23*Z*np.sin(math.pi*t),.008)
        for start in (0,-1):
            craft.bind(m,p[0,start],unit(p[0,2 if start==0 else -3]-p[0,start]),
                       .037,4,ROPE,rope=.009,sides=6)
        return m
    for k,line in enumerate((p[0],p[-1],p[:,0],p[:,-1])):
        spin(line,.009 if k==0 else .0035)
    for j in rng.choice(np.arange(2,n-1),4,replace=False):
        mask=keep[:,j-1]|keep[:,j]
        starts=np.flatnonzero(mask & ~np.r_[False,mask[:-1]])
        ends=np.flatnonzero(mask & ~np.r_[mask[1:],False])
        for low,high in zip(starts,ends):
            trace=p[low:high+2,j].copy()
            t=np.linspace(0,1,len(trace))[:,None]
            trace+=np.sin(math.pi*t)*(rng.uniform(-.049,.049)*unit(b-a)-.019*Z)
            spin(trace,.003)
    for i in (0,-1):
        for j in (0,-1):
            root=p[i,j]
            direction=unit(p[i,2 if j==0 else -3]-root)
            craft.bind(m,root,direction,.048,4,ROPE,rope=.012,sides=6)
    # The carrying corners narrow into fans of much finer filaments.
    for anchor in (0,-1):
        eye=p[0,anchor]
        t=np.linspace(0,1,17)[:,None]
        for k in range(6):
            b=p[-1,(5+k if anchor==0 else -6-k)]
            spin(eye+t*(b-eye)-rng.uniform(.06,.2)*np.sin(math.pi*t)*Z,.003)
    # Small skeins below the main hem pull between neighbouring knots.
    # Vary their lengths with the spacing and the load on each knot.
    for j in rng.choice(np.arange(3,n-4),2,replace=False):
        t=np.linspace(0,1,13)[:,None]
        width=rng.integers(1,5)
        spin(p[-1,j]+t*(p[-1,j+width]-p[-1,j])-rng.uniform(.023,.071)*np.sin(math.pi*t)*Z,.0025)
    for index in (0,-1):
        # Twist three carrying threads into each end of the header.
        for offset in (2,4,6):
            t=np.linspace(0.,1.,15)[:,None]
            anchor=p[0,index]
            eye=p[offset,offset if index==0 else -1-offset]
            spin((1-t)*anchor+t*eye-.053*Z*np.sin(math.pi*t),.007)
    return m


def rib_shell(index,side):
    """Stepped facing over a surviving rib. Rootlets collect under the drip edges."""
    m=Mesh()
    rng=np.random.default_rng(311+index*9+side)
    broken=(index,side) in ((0,-1),(2,1),(3,-1))
    w,h=5.1,5.56
    q=[(side*(w/2+.45),-.5),(side*(w/2+.25),.4),(side*(w/2+.12),1.6),
       (side*w*.46,h*.52),(side*w*.33,h*.80),(side*w*.12,h*.97),(-side*w*.05,h*1.06)]
    if broken:
        q=q[:3]+[(side*w*.485,h*.42)]
    path=curve([(x,2*index,z) for x,z in q],4)
    tangent=np.gradient(path,axis=0)
    out=unit(np.stack([side*tangent[:,2],np.zeros(len(path)),-side*tangent[:,0]],1))
    t=np.linspace(0,1,len(path))
    width=.6*(1.2-.65*t)
    depth=.62*(1.15-.6*t)
    # Carry one uninterrupted backing under the carved stones. Join
    # the springer and crown on the exact stations of the parent rib.
    front=path+(depth[:,None]-.29)*out
    loss=.47 if broken else 0.
    wear=.021*np.sin(27*t+side*index)+rng.uniform(-.031,.017,len(path))
    wear[rng.integers(2,len(path)-1)]-=.032
    if not broken:
        # Salt has eaten away one edge near the crown. Each arch
        # weathers on a different side of the drip.
        scar=rng.integers(len(path)//2,len(path)-1)
        wear[scar:scar+2]-=(.074,.026)
    sweep(m,TRIM,front-.07*out,width+.047,.199,out,.69,band="plain",fracture=loss)
    for sign in (-1,1):
        side_axis=np.array([0.,sign,0.])
        face=path+side_axis*width[:,None]*.4+(depth[:,None]*.45-.2)*out
        sweep(m,TRIM,face,.36+wear,.135,side_axis,.79,fracture=loss*(1+.3*sign))
    # Carve the unbroken outer arris in one run. Let a few creepers
    # trail round the drip rather than rooting through the relief.
    sweep(m,TRIM,front,width+.065+wear,.193+wear,out,.86+3*wear-.11*np.cos(7*t+index),band=("rib" if broken else "scallop"),fracture=loss*.65)
    # A root runs up from the silt in the wet seam between the outer
    # moulding and the rib. Twigs emerge from this strand, never from ashlar.
    if side<0 or index in (0,2):
        base=path+(.45*depth[:,None]+(.135 if broken else -.044))*out
        base[:,1]-=.4*width+.171
        base+=.076*np.sin(t[:,None]*17+index)*out
        base[:,1]-=.066*(1.+np.sin(19*t+index))
        end=len(base)-1 if broken else rng.integers(12,20)
        vine=curve(base[:end],3)
        grown.root(m,vine,.089,.006,DARK,row="beam1",moss=.61,seed=321+index,flare=.35)
        for j in range(6,len(vine)-3,4):
            centre=vine[j]
            length=rng.uniform(.19,.48)
            u=np.linspace(0,1,7)[:,None]
            branch=centre+length*u*(rng.choice((.11,1.) if broken else (-1.,1.))*.59*out[j//3]
                     -[0.,.44,.18])-length*.49*u*u*Z
            grown.root(m,branch,.024,.004,DARK,row="beam0",moss=.41,seed=98+j)
            for k in (1,2,4,6):
                _leaf(m,rng,branch[k],(-1)**(k//2)*rng.uniform(.47,1.42),
                      rng.uniform(.107,.231),rng.uniform(-.51,.47),False,petiole=True)
    return m


def lock(sign):
    """Battered sockets, hinge pins and a pair of rings on the bronze gate."""
    from vs_stock import METAL,BRZ,FE
    m=Mesh()
    rng=np.random.default_rng(531+sign)
    t=np.linspace(0,math.tau,21)
    for z in (.22,1.,2.24):
        for dz in (-.174,.14):
            craft.turned(m,(0,0,z+dz),Z,[(0,.134),(.008,.165),(.031,.168),(.039,.142)],BRZ,"plate",12)
    for side in (-1,1):
        d=np.array([0.,float(side),0.])
        c=np.array([sign*1.32,side*.087,1.38])
        craft.turned(m,c,d,[(0,.144),(.041,.147),(.048,.131),(.054,.12),(.112,.056)],
                     BRZ,"plate",12)
        tube(m,METAL,c+.109*d+np.stack([.119*np.cos(t),.016*np.sin(t),.119*np.sin(t)-.109],1),
             .022,7,(1.46,.97,.52))
        for z in (1.,2.24):
            for j in range(8):
                x=sign*(.16+.17*j)
                craft.turned(m,[x,side*.097,z],d,[(0,.035),(.029,.032),(.041,.019)],FE,"bar",6)
                if j%2:
                    q=np.linspace(0.,1.,7)
                    path=np.stack([x+.007*np.sin(5*q+j),side*(.068+.03*(1-q)),
                                   z-q*rng.uniform(.1,.27)],1)
                    tube(m,ASH,path,.018*(1.1-q),4,(.23,.58,.46))
    return m


def joints(seed):
    """Trapped chips and wiry shoots in the three cross joints of a path bay."""
    from vs_scarp import _shale
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j in range(3):
        for side in (-1,1):
            c=np.array([side*rng.uniform(.85,1.38),j*2.72/3,.026])
            for k in range(12):
                a=c+[rng.uniform(-.19,.19),rng.uniform(-.018,.018),-.046]
                t=np.linspace(0,1,6)[:,None]
                b=np.array([rng.uniform(-.11,.11),rng.uniform(-.128,.12),0.])
                blade=a+t*t*b+t*Z*rng.uniform(.15,.33)*(1-.43*t)
                tube(m,ASH,blade,.008*(1.15-t[:,0]),3,
                     np.array([.32,.45,.126])*rng.uniform(.68,1.37))
            for k in range(7):
                _shale(m,rng,c+[rng.uniform(-.22,.22),rng.uniform(-.11,.11),0],rng.uniform(.027,.065))
    return m


def watch_stay():
    """A short knee against the watch post carries the chain beyond the silk."""
    from vs_stock import BRZ, DARK
    m=Mesh()
    craft.member(m,(0,.18,.13),(0,-.57,.13),.107,.115,DARK,"beam0",arris=.012)
    craft.member(m,(0,-.13,-.31),(0,-.45,.1),.074,.079,DARK,"beam1",arris=.01)
    for y in (-.485,-.17,.098):
        craft.bind(m,(0,y,.13),(0,1,0),.083,4,ROPE,rope=.012,sides=7)
    craft.turned(m,(0,-.49,.046),Z,[(0,.041),(.029,.058),(.051,.047)],BRZ,"plate",8)
    return m


def watch_cap():
    from vs_tomb import STONE
    m=Mesh()
    for j in range(3):
        y=.08+j*.52
        craft.member(m,(-1.34,y,0),(1.34,y,0),.548,.178,STONE,"a",arris=.023)
    return m


def tie_post():
    from vs_stock import BRZ, FE
    m=Mesh()
    for z in (-.29,-.08,.02):
        for x in (-.174,.174):
            craft.member(m,(x,-.213,z),(x,.213,z),.035,.059,BRZ,"strap",arris=.005)
        for y in (-.19,.19):
            craft.member(m,(-.17,y,z),(.17,y,z),.036,.057,BRZ,"strap",arris=.006)
        craft.turned(m,(0,-.179,z),(0,-1,0),[(0,.071),(.063,.065),(.091,.038)],FE,"plate",9)
    for j in range(4):
        t=np.linspace(0,math.tau,33)
        shape=np.sign(np.cos(t))*np.abs(np.cos(t))**.34
        path=np.stack([.207*shape,.216*np.roll(shape,8),-.216+.028*j+.009*np.cos(t)],1)
        tube(m,ROPE.mat,path,.014,5,(1.25,.89,.46))
    return m


def coping():
    from vs_tomb import STONE
    m=Mesh()
    for j in range(16):
        x=(j-8)*1.25
        craft.member(m,(x,0,0),(x+1.25,0,0),.48,.29,STONE,"rib",arris=.024)
    return m
