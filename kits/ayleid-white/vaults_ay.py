"""Cut limestone passages and listening chambers of the Orma. +Y is forward.
Walls have the room on +Y. The rubbed ridge is at a resting hand, 1.02 m.
"""
import math
import numpy as np

import bays
from lite.mesh import Mesh
from stock import ORT, WORN, slab, sweep

PI = math.pi
R = 1.4
HEAD = 3.20
SPRING = 1.62


def _grid(m, P, u, v, tint, mat=ORT, back=False):
    m.grid(mat,P,np.stack(np.broadcast_arrays(u,v),-1)/3.2,tint,True,back=back)


def face(width=2.8, mode="ridge", radius=0., rise=0., high=HEAD, seed=0, solid=True):
    """One wall, straight or a concave arc whose centre is at (0,radius).
    The two shoulder cuts preserve a continuous polished bead. Mouths are
    bowls cut into the rock, with a radiused lip and a dark, closed throat.
    """
    m = Mesh()
    G = bays.rng(f"orma-wall{seed}{mode}")
    echo = mode in ("echo","niche","hum","bed","fall")
    n = 41 if echo else min(32,max(10,round(width/.22)))
    U = np.linspace(-width/2,width/2,n+1)
    V = np.unique(np.r_[np.linspace(0,high,31 if echo else 15),
                        .87,.92,.98,1.04,1.09,1.15,1.21,1.32,1.37,1.44])
    V = V[V<=high]
    u,v = np.meshgrid(U,V)
    ease = np.minimum(1.,(width/2-np.abs(u))/.31)*np.clip(np.minimum(v,high-v)*4,0.,1.)
    grain = .032*np.sin(3.2*u+v*2)+.029*np.cos(6.7*v+u)+G.uniform(-.023,.023,u.shape)
    y = ease*grain
    tint = .87+.10*np.sin(4*v-u*.72)+G.uniform(-.035,.035,u.shape)
    def map_points(x,depth,z):
        if radius:
            xx = (radius-depth)*np.sin(x/radius)
            yy = radius-(radius-depth)*np.cos(x/radius)
        else:
            xx,yy = x,depth
        return np.stack([xx,yy,z+rise*(.5+x/width)],-1)
    def pocket(cx,cz,a,b,d,p=2):
        q = (np.abs((u-cx)/a)**p+np.abs((v-cz)/b)**p)**(2/p)
        inward = np.sqrt(np.clip(1-q,0,1))
        return d*inward-.047*np.exp(-((q-1.)/.27)**2),1.-.74*inward**2
    if mode=="niche":
        off,c = pocket(0,1.37,.79,.63,.63,4)
        y -= off
        tint *= c
    if mode=="bed":
        off,c = pocket(0,1.09,1.18,.78,.72,4)
        y -= off
        tint *= c
    if mode in ("echo","hum"):
        for i,(t,z,r) in enumerate(((-.36,1.59,.29),(-.155,2.08,.48),(.123,1.82,.53),(.361,2.37,.32))):
            if mode=="hum":
                r *= .73
                z -= .23
            r = min(width*.109,r)
            off,c = pocket(t*width,z,r,r*1.1,r*1.63)
            y -= off
            tint *= c
    if mode=="fall":
        for p in (-.63,-.44,-.37,-.1,.09,.46):
            d = np.exp(-((u-p+.037*np.sin(v*3.2))/.088)**2)
            y -= .105*d*ease
            tint *= 1-.33*d
    if mode not in ("niche","bed","fall","echo","hum","bare"):
        y += ease*(.067*np.exp(-((v-1)/.104)**2)-.105*np.exp(-((v-1.24)/.121)**4))
        tint *= 1-.45*np.exp(-((v-1.24)/.127)**4)
        A = np.linspace(0,-math.tau,11)
        depth = .099+.103*np.cos(A)
        grip = 1.009+.078*np.sin(A)
        X,Z = np.meshgrid(U,grip)
        P = map_points(X,np.broadcast_to(depth[:,None],X.shape),Z)
        _grid(m,P,X,np.broadcast_to(A[:,None]*.101,X.shape),1.,WORN)
        for i in (0,-1):
            m.poly(WORN,P[:-1,i] if i==0 else P[-2::-1,i])
    else:
        # The rounded reveal blends into adjacent courses without a line of sky.
        y[:,0] = y[:,-1] = 0
    P = map_points(u,y,v)
    _grid(m,P,u,v,tint,ORT,True)
    # A ramp meets the curved return tangentially. Its end cap would cut through the curve.
    for i in (() if rise else (0,-1)):
        points = P[:,i]
        deep = map_points(u[:,i],np.full(len(V),-.24),v[:,i])
        G0 = np.stack([points,deep],1)
        _grid(m,G0,np.array([0,.24]),V[:,None],.5,back=i==0)
    # The skirt covers every riser and the recess behind the handrail.
    a = np.linspace(-width/2, width/2, 15 if radius else 2)
    q = np.broadcast_to(a,(2,len(a)))
    for lo,hi,y0 in ((-.28,.2,-.016),(.2,high+.025,-.95 if echo else -.18)):
        G0 = map_points(q,q*0+y0,np.broadcast_to(np.array([lo,hi])[:,None],q.shape))
        _grid(m,G0,q,G0[...,2],.36,back=True)
    if solid:
        count = 9 if radius else max(1,math.ceil(abs(rise)/.24))
        for i in range(count):
            x = width*((i+.5)/count-.5)
            p = map_points(x,-.106,high/2)
            m.solid(p,(width/count+.038,.37,high+abs(rise)/count),x/radius if radius else 0.)
    return m


def drum(radius=4., side=R, lift=1.64):
    """A seamless floor and vault. The square's long corners are arcs."""
    m = Mesh()
    turn = np.linspace(-PI/2,0.,17)
    arc = np.column_stack([side+(radius-side)*np.cos(turn),-side+(radius-side)*np.sin(turn)])
    edge = np.concatenate([arc,np.stack([-arc[:,1],arc[:,0]],1),-arc,np.stack([arc[:,1],-arc[:,0]],1)])
    m.poly(WORN,[(*q,0.) for q in edge],None,.66)
    A = np.linspace(0,PI/2,12)
    loop = np.vstack([edge,edge[0]])
    U = np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(loop,axis=0),axis=1))])
    Q = np.stack([np.column_stack([loop*math.cos(t),np.full(len(loop),HEAD+lift*math.sin(t))]) for t in A])
    _grid(m,Q,U[None],A[:,None]*radius,np.broadcast_to(.85-.38*np.sin(A[:,None]),Q.shape[:2]),back=True)
    slab(m,ORT,-radius,-radius,radius,radius,-.24,-.06,.01,.46)
    m.hull(np.concatenate([np.column_stack([edge,np.full(len(edge),z)]) for z in (-.24,0)]))
    m.solid((0,0,HEAD+lift+.08),(radius*2,radius*2,.16))
    return m


def brow(half=R, high=HEAD):
    m = Mesh()
    a = np.linspace(-PI/2,PI/2,25)
    x = half*np.sin(a)
    z = SPRING+half*np.cos(a)
    Q = np.stack([np.column_stack([x,x*0,h]) for h in (z,x*0+high)])
    _grid(m,Q,Q[...,0],Q[...,2],.88,back=True)
    for p,q in zip(x,x[1:]):
        h = SPRING+math.sqrt(max(0,half**2-((p+q)*.5)**2))
        m.solid(((p+q)*.5,0,(h+high)/2),(q-p,.12,high-h))
    # Behind the chamfer at each side of the arch the stone runs past the joint.
    for sign in (-1,1):
        x = sign*half
        slab(m,ORT,min(x,x+sign*.25),-.24,max(x,x+sign*.25),.003,-.31,SPRING+.12,.008)
    return m


def roof(length, rise=0., half=R, seed=0):
    """Open at both ends. Collision follows the wall heads into the crown."""
    m = Mesh()
    g = bays.rng(f"vault{seed}")
    a = np.linspace(0,PI,25)
    t = np.linspace(0,1,max(5,round(length/.38)))
    u,v = np.meshgrid(a,t)
    r = half+g.uniform(-.056,.056,u.shape)*np.sin(u)*np.sin(v*PI)
    Q = np.stack([r*np.cos(u),length*v,SPRING+r*np.sin(u)+rise*v],-1)
    _grid(m,Q,u*half,v*length,.83)
    count = max(1,round(abs(rise)/.28))
    for i in range(count):
        m.solid((0,length*(i+.5)/count,SPRING+half+.035+rise*(i+.5)/count),(half*2,length/count,.23))
    return m


def flight(length, rise=0., half=R, n=0):
    """Run of worn rounded steps. At high water a swimmer can stand on either end."""
    m = Mesh()
    n = n or (max(1,round(abs(rise)/.15)) if rise else 1)
    t = length/n
    for i in range(n):
        z = rise*(i+(rise<0))/n
        slab(m,ORT,-half,i*t,half,(i+1)*t,z-.27,z,.014,.93)
        m.solid((0,(i+.5)*t,z-.135),(half*2,t,.27))
        if n>1:
            for j in range(2):
                y = (i+.34+j*.33)*t
                slab(m,WORN,-.39,y-.024,.39,y+.024,z-.022,z+.014,.012,.99)
    slab(m,ORT,-half-.09,-.05,half+.09,length+.05,min(rise,0)-.35,min(rise,0)-.09,.01,.45)
    # The high end of a flight meets the room edge before the first tread.
    if rise:
        y = 0 if rise<0 else length
        z = max(rise,0.)
        slab(m,ORT,-half-.095,y-.024,half+.095,y+.024,z-.32,z-.001,.005)
    return m


def warning(count=4):
    """Foot warning. A field of descending convex teeth before the fall."""
    m = Mesh()
    for j in range(count):
        for i in range(8-j):
            m.lathe(WORN,((i-(7-j)/2)*.14,j*.121,0),[(.057,-.014),(.052,.018),(.025,.038),(.004,.044)],8,1.)
    return m


def rings(radii=(.63,.90,1.16,1.37)):
    m = Mesh()
    a = np.linspace(0,math.tau,49)
    for r in radii:
        profile = [(r-.079,-.024),(r-.049,.009),(r,.029),(r+.044,.021),(r+.067,-.015)]
        m.lathe(WORN,(0,0,0),profile[::-1],len(a)-1,.96)
    return m


def track(path, wide=.65, pitch=.125):
    """Bent ribs and their two raised margins. Follow this by foot."""
    path = np.asarray(path,float)
    s = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    t = np.linspace(0,s[-1],max(3,round(s[-1]/pitch)))
    C = np.stack([np.interp(t,s,x) for x in path.T],1)
    tangent = np.gradient(C,axis=0)
    tangent /= np.linalg.norm(tangent,axis=1)[:,None]
    side = np.stack([-tangent[:,1],tangent[:,0]],1)
    m = Mesh()
    for p,n,d in zip(C[1:-1],side[1:-1],tangent[1:-1]):
        Q = np.array([[(*(p+n*k*wide+d*u),z) for k in (-.47,.47)] for u,z in ((-.041,-.009),(-.021,.012),(.013,.016),(.039,-.009))])
        _grid(m,Q,Q[...,0],Q[...,1],.97,WORN,True)
    for sign in (-1,1):
        Q = np.array([np.column_stack([C+side*sign*(wide*.5+u),np.full(len(C),z)]) for u,z in ((-.036,-.016),(-.014,.018),(.023,.019),(.055,-.019))])
        _grid(m,Q,Q[...,0],Q[...,1],.99,WORN,sign==-1)
    return m


def chamber(h,x,y,z,doors,modes,radius=4.,lift=1.64,voices=()):
    """Join four 2.8 m flats with quarters of an oval, open at named bearings."""
    key = f"{round(10*radius)}x{round(100*lift)}"
    h.put("AyOrmaDome"+key,lambda:drum(radius,R,lift),x,y,z)
    for i,side in enumerate("senw"):
        a = i*PI/2
        c,s = math.cos(a),math.sin(a)
        sx,sy = x+radius*s,y-radius*c
        if side in doors:
            h.put("AyOrmaBrow",brow,sx,sy,z,a)
            h.put("AyOrmaSpoke"+key,lambda:track([(0,0),(0,radius-1.47)]),sx,sy,z,a)
        else:
            mode = modes.get(side,"ridge")
            h.put("AyOrmaFlat"+mode.title(),lambda:face(mode=mode),sx,sy,z,a)
        r = radius-R
        mode = "echo" if i in voices else "ridge"
        # Midpoint of this quadrant, and its tangent.
        mid = R+r/math.sqrt(2)
        h.put(f"AyOrmaTurn{round(r*10)}{mode.title()}",lambda:face(r*PI/2,mode,r),
              x+mid*(c+s),y+mid*(s-c),z,a+PI/4)
    h.put("AyOrmaRings",rings,x,y,z)
    # Branch to both sides of the rings where sound changes direction.
    p = [(1.65*math.cos(a),1.65*math.sin(a)) for a in np.linspace(0.,PI/2,11)]
    for i in range(4):
        h.put("AyOrmaRoundWay",lambda:track(p,.43),x,y,z,i*PI/2)


def way(h,key,x,y,z,length,yaw,rise=0.,warning_at=None,mode="ridge"):
    """A straight passage or flight, including its descending tactile guide."""
    c,s = math.cos(yaw),math.sin(yaw)
    def at(u,v):
        return x+c*u-s*v,y+s*u+c*v
    h.put(key+"Roof",lambda:roof(length,rise),x,y,z,yaw)
    h.put(key+"Floor",lambda:flight(length,rise),x,y,z,yaw)
    for q in (-1,1):
        h.put(key+("L" if q<0 else "R"),lambda:face(length,mode if q==-1 else "ridge",rise=q*rise),
              *at(q*R,length/2),z+(rise if q<0 else 0.),yaw+q*PI/2)
    if not rise:
        h.put(key+"Foot",lambda:track([(0,0),(0,length)]),x,y,z,yaw)
    if warning_at is not None:
        h.put("AyOrmaWarning",warning,*at(0,warning_at),z,yaw)


def wet_steps(run=1.5,width=2.4,step=.215,depth=4.6,n=6):
    """Anchor at dry edge with water north. Six treads down from the dry lip."""
    m = Mesh()
    for i in range(n):
        z = -(i+1)*step
        slab(m,ORT,-width/2,i*run/n,width/2,(i+1)*run/n,-depth,z,.016)
        m.solid((0,(i+.5)*run/n,(z-depth)/2),(width,run/n,depth+z))
    return m


def dropstone(width=4., bottom=-2., thick=1.):
    """Both faces carry eroded solution flutes over three old waterlines.

    The two deep thumb hollows and the raised lip tell a swimmer where to
    dive. The narrow waist preserves the underpass and either climb.
    """
    m = Mesh()
    t = thick/2
    Q = np.linspace(-width/2-.11,width/2+.11,39)
    run = np.r_[bottom+.14,-1.64,-1.09,-.78,-.61,-.51,-.44,-.38,-.31,-.26,-.19,-.14,
                -.08,-.03,.07,.13,.19,.29,.41,.55,.71,.89,1.08,1.25,1.49,1.75,2.1,2.5,2.94,3.5,4.0]
    for sign in (-1,1):
        x,v = np.meshgrid(Q,run)
        edge = np.clip((np.abs(x)-.53)/1.47,0,1)
        # Faces around the narrowest point recede at the bottom.
        z = v+np.clip((v-bottom-.14)*2,0,1)*(.043*np.sin(3*x+sign)+.019*np.sin(9*x-v))
        f = x+.08*np.sin(z*2.3+x)*edge
        channelling = .053*np.sin(f*13+sign)+.024*np.sin(f*26)+.018*np.sin(f*41+z)
        rounded = .34*edge**4+.05*np.cos(5*x-z*2.)
        ledges = np.interp(v,[-1.,-.5,-.38,-.26,-.19,-.14,-.08,-.03,.07,.13,.19,.29,.41,.7,2.5,4.],
                         [-.01,.02,.07,.103,.13,.074,.016,.103,.09,.034,-.04,-.02,.09,-.018,.06,0.])
        strength = np.clip((v-bottom-.14)/.49,0,1)
        relief = (channelling*(.28+.72*edge)+rounded+ledges)*strength
        tone = (.70+.19*np.sin(2*z+f*12)+.11*np.sin(36*f))*np.interp(z,[-1.1,-.39,-.22,-.08,.12,.36,.49,2.8],[.4,.47,1.04,.86,1.06,.65,1.,.82])
        for cx,cz,r in ((-.73,.96,.40),(.23,1.45,.44),(.91,.86,.27)):
            rho = ((x-cx)/r)**2+((z-cz)/(r*1.22))**2
            relief += .061*np.exp(-((rho-1.)/.39)**2)-.31*np.sqrt(np.clip(1-rho,0,1))
            tone *= 1.-.83*np.clip(1-rho*.93,0,1)
        y = t+np.clip(relief,-.39,.041+.49*edge)
        G = np.stack([x,y*sign,z],-1)
        _grid(m,G,x,v,tone,back=sign>0)
    G = np.array([np.stack([Q,Q*0+y,Q*0+z],1)
                  for y,z in ((t,bottom+.14),(t-.11,bottom),(.1,bottom-.04),
                              (-t+.11,bottom),(-t,bottom+.14))])
    _grid(m,G,G[...,0],G[...,1],.58)
    m.solid((0,0,(bottom+4.)/2),(width,thick,4.-bottom))
    return m


def flowstone(seed=0, height=2.96):
    """Curtains of wet calcite on either shoulder of a dive, facing +Y."""
    m = Mesh()
    g = bays.rng(f"curtain{seed}")
    # Water polished the upper lip and undercut the lower one.
    x = np.linspace(-2.01,2.01,47)
    ledges = [(-.52,-.12),(-.37,.033),(-.25,.057),(-.19,.082),(-.132,.07),(-.042,-.08)]
    for dx in (-.22,.0):
        Q = []
        for z,y in ledges:
            d = y+(.22+.07*math.cos(7*z))*np.abs(x/2)**3
            Q.append(np.stack([x,d,z+dx+.049*np.sin(3.1*x+seed)+.014*np.sin(11*x-.04)],1))
        P = np.array(Q)
        _grid(m,P,P[...,0],P[...,2]+P[...,1]*.34,1.,WORN,True)
    for side in (-1,1):
        for i in range(8):
            base = side*(.64+i*.176)+g.uniform(-.038,.038)
            bottom = g.uniform(.01,1.42) if i<6 else -.5
            top = height+g.uniform(-.13,.16)
            # Bulbs of successive deposits merge into a flared root.
            z = bottom+(top-bottom)*np.array([0,.038,.11,.21,.24,.27,.46,.57,.58,.61,.79,.88,.94,1.,1.09])
            width = g.uniform(.052,.14)
            q = np.linspace(0,math.tau,9)
            freq = g.uniform(2.,4.)
            P = np.array([np.stack([base+.042*np.sin(freq*b)+width*r*np.cos(q),
                      -.074+.32*(abs(base)/2.)**3+width*r*np.sin(q),q*0+b],1)
                         for r,b in zip((.06,.34,.48,.68,.83,.69,.85,.96,1.13,.97,1.2,1.18,1.46,1.94,2.35),z)])
            P[...,1] += .021*np.cos(3*q+.65*P[...,2])
            tint = g.uniform(.73,1.08)*(.85+.19*np.cos(17*P[...,2]+q[None]*0))
            _grid(m,P,q[None]*.14,P[...,2],tint,WORN)
    return m


def pool(h,x,y,z,level):
    """A six metre flooded reach on the west side of a dry landing."""
    h.put("AyOrmaDeep",lambda:flight(6.,half=2.),x,y,z-4.6,PI/2)
    h.put("AyOrmaSpill",lambda:roof(6.,half=2.),x,y,z,PI/2)
    for i in (-1,1):
        end = x-3+3*i
        h.put("AyOrmaPoolSide",lambda:face(6.,"bare",high=SPRING+4.6),x-3,y+i*2.,z-4.6,PI if i==1 else 0.)
        h.put("AyOrmaPoolEnd",lambda:face(4.,"bare",high=4.6),end,y,z-4.6,i*PI/2)
        h.put("AyOrmaSwim",wet_steps,end,y,z,i*PI/2)
        h.put("AyOrmaCalcite"+str((i+1)//2),lambda:flowstone((i+1)//2),x-3+.5*i,y,z,-i*PI/2)
        # The narrower dry passage is cut out of the larger hall's end.
        h.put("AyOrmaPoolBrow",pool_brow,end,y,z,i*PI/2)
    h.put("AyOrmaTooth",dropstone,x-3,y,z,PI/2)
    h.water.append(dict(what="under the stone tooth",at=[0.,0.,level],
                        outline=[(x-6,y-2),(x,y-2),(x,y+2),(x-6,y+2)]))


def pool_brow(half=2.):
    m = Mesh()
    u = np.linspace(0,PI,25)
    G = np.array([np.stack([r*np.cos(u),u*0,SPRING+r*np.sin(u)],1) for r in (R,half)])
    _grid(m,G,G[...,0],G[...,2],.85,back=True)
    _grid(m,G,G[...,0],G[...,2],.85)
    for sign in (-1,1):
        a,b = sorted((sign*R,sign*half))
        slab(m,ORT,a,-.06,b,.06,0.,SPRING,.012)
        m.solid(((a+b)/2,0,SPRING/2),(half-R,.12,SPRING))
    return m
