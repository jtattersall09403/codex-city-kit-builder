"""Virtluush. The long web above the reed path, and the ribs which carry it."""
import math
import numpy as np

from vs_stock import ASH, TRIM, SILK, Z, ROPE, Mesh, craft, curve, sweep, tube, unit
from vs_scarp import _moss
from vs_overgrowth import _leaf, _cushion


def veil(outline,sag,seed,heavy=False,burnt=False):
    """Threads, fold and shredded selvedge use the same tension surface."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    a,b,c,d=np.array(outline,float)
    n=40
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
    length=np.linalg.norm(b-a)
    uv=np.stack([u*length/4.8+.13*seed,(.49-.47*v)+(.5 if heavy else 0)],2)
    radius=np.hypot((u-.62)*1.2,v-.55)+.027*np.sin(61*u-23*v)
    # Tear on cell boundaries so the thread ends meet the actual cut.
    keep=np.ones((16,n),bool)
    for j in range(14 if length>6 else 6):
        s,t=rng.uniform(.12,.88,2)
        keep&=np.hypot(u[:-1,:-1]-s,.46*(v[:-1,:-1]-t))>rng.uniform(.033,.083)
    if burnt:
        keep&=radius[:-1,:-1]>.205
    colour=(1.35+.27*fold+.2*np.cos(13*u+phase))
    if burnt:
        colour*=np.clip(6*(radius-.17),.14,1.)
    m.grid(SILK,p,uv,colour)
    m.parts[SILK][-1]=tuple(q[np.repeat(keep.ravel(),2)] for q in m.parts[SILK][-1])
    def spin(path,r):
        tube(m,ASH,path,r,4,(1.56,1.45,1.26))
    # Torn ends curl back to their closest sound crossing. Trace only
    # the actual edges of the surviving web, including the burned tear.
    for i,j in np.argwhere(keep[:,:-1]!=keep[:,1:]):
        spin(p[i:i+2,j+1],.006)
    for i,j in np.argwhere(keep[:-1]!=keep[1:]):
        spin(p[i+1,j:j+2],.006)
    for k,line in enumerate((p[0],p[-1],p[:,0],p[:,-1])):
        spin(line,.014 if k==0 else .009)
    for j in range(2,n,3):
        mask=keep[:,j-1]|keep[:,j]
        starts=np.flatnonzero(mask & ~np.r_[False,mask[:-1]])
        ends=np.flatnonzero(mask & ~np.r_[mask[1:],False])
        for low,high in zip(starts,ends):
            spin(p[low:high+2,j],.005)
    for i in (0,-1):
        for j in (0,-1):
            root=p[i,j]
            direction=unit(p[i,2 if j==0 else -3]-root)
            craft.bind(m,root,direction,.048,4,ROPE,rope=.012,sides=6)
    for j in rng.choice(np.arange(3,n-2),7,replace=False):
        t=np.linspace(0,1,7)[:,None]
        spin(p[-1,j]+t*(p[-1,j+2]-p[-1,j])-.13*np.sin(math.pi*t)*Z,.006)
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
    for j in range(0,len(path)-1,3):
        sl=slice(j,j+4)
        axis=path[sl]+(depth[sl,None]-.29)*out[sl]
        axis[0]+=.013*unit(tangent[j])
        axis[-1]-=.013*unit(tangent[j+3])
        sweep(m,TRIM,axis,width[sl]+rng.uniform(.03,.1,4),rng.uniform(.127,.219,4),out[sl],
              rng.uniform(.56,1.03),band="scallop")
        for sign in (-1,1):
            face=axis+np.array([0.,sign,0.])*width[sl,None]*.47-.22*out[sl]
            sweep(m,TRIM,face,.29,.085,np.array([0.,sign,0.]),rng.uniform(.59,1.05))
        base=axis[1]+[0.,-width[j+1]*.5,0.]
        _cushion(m,rng,base,rng.uniform(.17,.28))
        _moss(m,rng,base,np.array([0.,-1.,0.]),.46,rng.uniform(.12,.43))
        for k in range(3):
            _leaf(m,rng,base,rng.uniform(-.94,.94),rng.uniform(.14,.35),rng.uniform(-.75,.36),False)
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
