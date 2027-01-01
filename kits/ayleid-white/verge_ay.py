"""Rain-cut kerbs, damp drums and the spoil below the theatre's cheeks."""
import math

import numpy as np

import bays
import roots_ay as roots
import works_ay as W
from lite import cliff
from lite.mesh import Mesh
from sheets import stains
from stock import FLOOD, PAVE, TRIM, WASH, slab, unit

UP = np.array([0.,0.,1.])


def _mark(m, points, cell, col=1.):
    """Follow the facets of the host stone across the joint."""
    u,v,s,t = stains.cells()[cell]
    rows,cols = points.shape[:2]
    uv = np.stack(np.meshgrid(np.linspace(u,s,cols),np.linspace(v,t,rows)),axis=-1)
    m.grid(WASH,points,uv,col)


def _fronds(m,g,p,size,count):
    for i in range(count):
        d=roots.direction(i*2.39+g.uniform(-.41,.41))
        s=size*g.uniform(.53,1.28)
        w=np.cross(UP,d)*s*.45
        reach=(UP*g.uniform(.31,.94)+d*g.uniform(.29,.91))*s
        cliff.card(bays.m_cover(m),p+reach-w,p+reach+w,-reach,
                   g.choice(['fern','fern2','weed2']),col=g.uniform(.9,1.5),bow=s*.23,N=unit(UP+d*.66))


def walk(seed):
    """Five individually settled kerbstones per wedge, jointed over a dark bed."""
    g=bays.rng(f'kerb-{seed}')
    m=Mesh()
    span=math.pi/12
    W.ringband(m,PAVE,15.4,0,17.87,0,-span/2,span/2,5,None,[.73,.52])
    m.solid((16.85,0,-.2),(2.8,36.4*math.tan(span/2),.4))
    m.solid((18.03,0,.1),(.35,36.4*math.tan(span/2),.3))
    slab(m,TRIM,16.95,-.45,17.85,.45,0,.16,.02,.55,row=bays.band('plain'))
    edges=np.linspace(-span/2,span/2,6)
    edges[1:-1]+=g.uniform(-.009,.009,4)
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        d,e=roots.direction(a),roots.direction(b)
        h=g.uniform(.216,.254)
        chip=g.uniform(.016,.09)
        tone=g.uniform(.37,.9)
        # A splayed joint: the stone retreats into the bed under the bruise.
        p=np.array([[18.19*d-.57*UP,18.19*e-.57*UP],
                    [18.2*d+(h-chip)*UP,18.2*e+(h-.032)*UP],
                    [(18.2-chip)*d+h*UP,(18.2-.032)*e+h*UP],
                    [17.85*d+h*UP,17.85*e+h*UP],
                    [17.85*d-.05*UP,17.85*e-.05*UP]])
        along=unit(e-d)
        p[1:4,0]+=along*np.array([.009,chip,.009])[:,None]
        p[1:4,1]-=along*np.array([.006,.024,.006])[:,None]
        for j in range(4):
            m.quad(FLOOD,*p[j],*p[j+1,::-1],col=np.array([.08,.07,.76,.46])*tone if not j else tone)
        for j in (0,1):
            m.poly(FLOOD,p[:,j][::-1 if j else 1],col=.24)
        width=g.uniform(.28,.86)
        patch=p[:3,:1]+(p[:3,1:]-p[:3,:1])*np.array([[0.,width]]).T
        patch[0]=patch[0]*.38+patch[1]*.62
        _mark(m,patch+.005*(e+UP),g.choice(['moss','moss-2']),.63)
        q=p[2,0]
        for j in range(g.integers(1,3)):
            w=g.uniform(.042,.151)*along
            start=q+d*(chip+.011)+along*g.uniform(-.13,.19)
            roots.lock(bays.m_cover(m),start-w,start+w,-UP*g.uniform(.14,.37),'moss',
                       col=g.uniform(.98,1.76),bow=-.037,N=d)
            cliff.card(bays.m_cover(m),start-w,start+w,-d*.29+.009*UP,'moss',col=1.21,N=UP)
        if g.random()<.7:
            _fronds(m,g,18.24*d-.05*UP,g.uniform(.39,.76),4)
    return m


def column(height,seed):
    """Stains run down flutes from the broken drum and pool above the foot."""
    g=bays.rng(f'drum-{height}-{seed}')
    m=W.column(4.5,.30,height,1)
    profile=bays.shaft(4.5,.30)
    if height:
        # The flutes taper. Seat the broken cap on the last intact ring's
        # actual diameter, and continue its normals through the torn lip.
        radii,levels,_=zip(*profile)
        seat=np.interp(height-.1,levels,radii)
        for p,_,_,n in m.parts[TRIM]:
            at=np.isclose(p[...,2],height-.1)
            if at.any():
                direction=unit(p-p[...,2:]*UP)
                p[at]=seat*direction[at]+(height-.1)*UP
                n[at]=unit(direction[at]-.038*UP)
    for rows in m.parts.values():
        for p,_,c,_ in rows:
            x,y,z=p.transpose(2,0,1)
            a=np.arctan2(y,x)
            streak=.51+.31*np.cos(5*a+seed+z*.33)+.19*np.sin(11*a+z)
            wet=np.clip(.77*np.exp(-z/.39)+streak*(.77+.46*np.exp(-abs(z-1.32)*4))
                        +.49*np.exp(-abs(z-(height or 3.82))*3),0,1)
            c*=(1.-wet[...,None]*[.91,.81,.96])*(1.-.26*np.exp(-z[...,None]/.42))
    for i,(lo,hi) in enumerate(zip(profile,profile[1:])):
        if lo[1]>=(height or 3.75)-.12:
            break
        if hi[2]!='flutes' and i!=0:
            continue
        z=min(hi[1],height-.1) if height else hi[1]
        r=lo[0]+(hi[0]-lo[0])*(z-lo[1])/(hi[1]-lo[1])
        for j,cell in enumerate(('moss','moss-2','moss','moss-2')):
            if not height and j in (1,2):
                continue
            a=(np.arange(g.integers(2,4))+3*j+seed-2+i)*math.pi/6
            d=np.stack([np.cos(a),np.sin(a),0*a],1)
            band=np.stack([(lo[0]+.005)*d+lo[1]*UP,(r+.005)*d+z*UP])
            part=g.uniform(.21,.83)
            k=int(g.integers(2))
            band[k]+=part*(band[1-k]-band[k])
            # Alternate long iron runs beneath broken drums with short
            # damp patches protected by the cups of the standing capitals.
            if height:
                cell=("run-red","slick","run-blue","moss-2")[(seed+j+i)%4]
            _mark(m,band,cell,g.uniform(.52,.94))
        # Fine streaks follow individual flutes from the collar down.
        if hi[2]=="flutes" and z-lo[1]>.39:
            for j in range(4):
                a=(j*3+seed+i+np.arange(2))*math.pi/6
                direction=np.stack((np.cos(a),np.sin(a),0*a),1)
                lower=(lo[0]+.003)*direction+lo[1]*UP
                upper=(r+.003)*direction+z*UP
                h=.19+.76*(.5+.5*math.sin(seed+4*j+height+i))
                _mark(m,np.stack((lower*h+upper*(1-h),upper)),
                      "run-blue" if (j+seed)%2 else "run-red",.73)
    for z,r in ((.34,.36),(1.52,.35)):
        a=g.uniform(-.76,.28)+(.87 if height else -.19)*seed
        for j in range(4 if height else 3):
            d=roots.direction(a+g.uniform(-.58,.55))
            w=np.cross(UP,d)*g.uniform(.039,.123)
            p=d*r+UP*z
            roots.lock(bays.m_cover(m),p-w,p+w,-UP*g.uniform(.17,.39)+d*(.16 if z<1 else -.018),
                       'moss',col=g.uniform(1.04,1.78),bow=-.043,N=d)
        _fronds(m,g,roots.direction(a)*r+UP*(z-.015),(.19+.075*seed) if z>1 else .36,4 if height else 3)
    return m


def backing(seed,ledge=False):
    """A broken fringe of overspilling marsh on the outer sill."""
    g=bays.rng(f'wall-{seed}-{ledge}')
    m=W.backfill(depth=1.98,ledge=1.02) if ledge else W.backfill()
    edge=-1.01 if ledge else -1.52
    if ledge:
        # The shallow stringcourse on the back face of the stage screen.
        slab(m,TRIM,-1.5,1.871,1.5,2.03,.43,.63,.03,.66,row=bays.band('knots'),under=True)
        runoff=bays.rng(f'runoff-{seed}')
        for j in range(seed+1):
            x=runoff.uniform(-1.24,1.19)
            w=runoff.uniform(.086,.29)
            top=np.array([x,1.846,1.72])
            width=np.array([w,0.,0.])
            roots.lock(bays.m_cover(m),top-width,top+width,
                       (.051,.096,-runoff.uniform(.25,1.02)),'moss',col=1.22,N=(0,-1,0))
    for rows in m.parts.values():
        for p,_,c,_ in rows:
            x,y,z=p.transpose(2,0,1)
            damp=np.clip(.45+.22*np.sin(x*5+seed)+.29*np.cos(y*3)-z*.24,0,1)
            c*=1.-damp[...,None]*[.83,.69,.94]
    # Let the verge climb both exposed returns beside the sunken passage.
    if not ledge and seed!=1:
        side=-1 if seed==0 else 1
        for j in range(4):
            p=np.array([side*g.uniform(1.19,1.54),g.uniform(-1.29,1.21),.01])
            _mark(m,p+np.array([[[-.59,-.83,0],[.59,-.83,0]],[[-.59,.73,0],[.59,.73,0]]]),
                  'moss',.72)
            _fronds(m,g,p-.046*UP,g.uniform(.36,.85),3)
    for i in range(3):
        x=g.uniform(-1.45,1.45)
        y=edge+g.uniform(-.33,.39)
        s=g.uniform(.53,1.53)
        p=np.array([x,y,.012])
        _mark(m,p+s*np.array([[[-.63,-.6,0],[.65,-.6,0]],[[-.63,.56,0],[.65,.56,0]]]),
              'moss-2' if i else 'moss',1.13)
        _fronds(m,g,p-.056*UP,s*.68,3)
    return m


def seat_end():
    """Keep the dressed braid but spall the exposed noses of the cheek."""
    m=W.seat_end()
    g=bays.rng('cheek')
    for rows in m.parts.values():
        for p,_,c,_ in rows:
            x,y,z=p.transpose(2,0,1)
            t=np.clip((7.84-x)*5.,0.,1.)
            x+=t*np.maximum(0,-y)*(.32+.27*np.cos(x*13+z*24))
    for i in range(1,10):
        p=np.array([.8*i+.088,-.264,.42*(i+1)])
        _mark(m,p+np.array([[[0,0,-.39],[.76,0,-.39]],[[0,0,0],[.76,0,0]]]),
              g.choice(['moss','moss-2']),.7)
        if g.random()<.68:
            _fronds(m,g,p+(.072,.046,-.024),g.uniform(.15,.39),4)
    return m


def spill(seed):
    """Scatter the small flakes in the lee of the original load-bearing rubble."""
    g=bays.rng(f'spill-{seed}')
    m=Mesh()
    m.hulls=W.rubble(seed=seed,mat=FLOOD).hulls
    for hull in m.hulls:
        base,top=hull[:4],hull[4:]
        shoulder=.33*base+.67*top
        cap=top+(top.mean(0)-top)*g.uniform(.1,.52,(4,1))
        for a,b in ((base,shoulder),(shoulder,cap)):
            for i in range(4):
                m.quad(FLOOD,a[i-1],a[i],b[i],b[i-1],col=g.uniform(.28,.59))
        m.quad(FLOOD,*cap,col=.58)
        m.quad(FLOOD,*base[::-1],col=.27)
    for j in range(3):
        centre=g.uniform(-1.1,1.1,2)
        for i in range(6):
            x,y=centre+g.normal(0,.26,2)
            s=g.uniform(.044,.17) if i else .27
            a=g.uniform(0,6.28)+np.arange(5)*math.tau/5
            base=np.stack([x+np.cos(a)*s,y+.64*np.sin(a)*s,a*0-.057],1)
            top=base+g.uniform(.09,.7,(5,1))*([x,y,.0]-base)
            top[:,2]=g.uniform(.21,.78,5)*s-.02
            for k in range(5):
                m.quad(FLOOD,base[k-1],base[k],top[k],top[k-1],col=g.uniform(.17,.47))
            m.poly(FLOOD,top,col=g.uniform(.38,.62))
    return m
