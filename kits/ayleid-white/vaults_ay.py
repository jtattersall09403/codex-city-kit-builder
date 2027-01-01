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


def _grip_grain(part):
    """Lay distorted facets flat, keeping the local grain angle and centre."""
    p,uv,_,_ = part
    # The principal directions of the UV map in the facet plane give
    # orthogonal axes even on a folded or nearly horizontal return.
    edges = np.diff(p,axis=1)
    axes,scale,_ = np.linalg.svd(edges,full_matrices=False)
    flat = axes*scale[:,None,:]
    chart = np.linalg.solve(flat,np.diff(uv,axis=1))
    u,s,v = np.linalg.svd(chart)
    bad = s[:,1]<.64
    if not bad.any():
        return
    projected = flat[bad] @ u[bad] @ v[bad]
    points = np.concatenate([np.zeros_like(projected[:,:1]),np.cumsum(projected,axis=1)],axis=1)
    uv[bad] = points+(uv[bad]-points).mean(axis=1,keepdims=True)


def face(width=2.8, mode="ridge", radius=0., rise=0., high=HEAD, seed=0, solid=True):
    """One wall, straight or a concave arc whose centre is at (0,radius).
    The thumb cut and the rubbed bead share a continuous profile. Above
    them the mouths of the listening bowls roll into blind stone throats.
    """
    from processional_ay import _pitted
    m = Mesh()
    G = bays.rng(f"orma-wall{seed}{mode}")
    turn = bool(radius) and mode in ("echo","hum")
    pocket = mode in ("echo","hum","niche","bed")
    rail = turn or not (pocket or mode in ("bare","fall"))
    if pocket:
        steps = 8 if turn else (34 if mode=="niche" else 16)
        cells = width*(np.array([0,.402,.518,.865,1])-.5) if turn else np.array([-width/2,width/2])
        U = np.concatenate([np.linspace(l,r,steps,endpoint=False)
                            for l,r in zip(cells,cells[1:])]+[cells[-1:]])
    else:
        n = min(52 if rail and not radius and not rise else 55,max(12,round(width/.084)))
        U = np.linspace(-width/2,width/2,n+1)
    phase = G.uniform(0,math.tau)
    def map_points(x,depth,z):
        if radius:
            xx = (radius-depth)*np.sin(x/radius)
            yy = radius-(radius-depth)*np.cos(x/radius)
        else:
            xx,yy = x,depth
        return np.stack([xx,yy,z+rise*(.5+x/width)],-1)

    # Elongated scallops of softer rock follow the bedding through each cut.
    def stone(x,z):
        f = x+.056*np.sin(2.9*z+x+phase)+.027*np.cos(5*x-4*z)
        vein = .64*np.cos(11*f+phase)+.35*np.sin(23*f+z)+.21*np.cos(34*f-2*z)
        grain = .049*np.cos(3.7*x+2*z)+.039*np.sin(6*z-2*x)+.065*vein
        ease = np.clip((width/2-np.abs(x))/.26,0,1)*np.clip(np.minimum(z,high-z)*4,0,1)
        tone = (.81+.115*vein+.086*np.sin(4*z-x*.72))*np.interp(z,[0,.23,1.9,high],[.56,1,1,.74])
        if mode in ("ridge","niche"):
            # Short mineral runs cross the bedding in bunches. The wet
            # channels erode first, leaving a hard high edge to one side.
            trail = x+.023*np.sin(3*x+4*z+phase)+.008*np.sin(12*z+7*x)
            run = np.maximum(0,np.sin(trail*28+phase)+.5*np.sin(trail*41))**2
            wet = np.clip(.48+.36*np.cos(2*x-2*z)+.28*np.sin(9*x+z),0,1)
            grain -= .034*run*wet
            tone *= 1-.33*run*wet
        if radius or mode in ("echo","hum","niche","fall"):
            # The wall and vault have different relief but one spring line.
            tone += (.68-tone)*np.clip(1-(high-z)/.18,0,1)
        return grain*ease,tone

    if rail:
        # Shoulder, polished crown and undercut are one skin. The rail can
        # never separate from the rock, even on a curved or rising flight.
        profile = np.array([
            (0,.04,.56),(.17,.012,.93),(.35,-.015,1),(.54,.008,1),
            (.73,-.01,.96),(.825,-.032,.76),(.887,-.045,.47),
            (.924,-.002,.54),(.938,.098,.71),(.955,.166,.88),
            (.987,.197,1.),(1.023,.202,1.),(1.059,.178,1.),
            (1.081,.116,1.),(1.095,.046,.92),(1.116,.006,.89),
            (1.18,-.018,.79),(1.30,-.033,.75),(1.39,-.056,.67),
            (1.445,-.103,.39),(1.482,-.134,.27),(1.535,-.116,.48),
            (1.56,-.04,.85),(1.585,.018,1.),(1.65,.027,1.)])
        V = profile[:17,0] if turn else np.r_[profile[:,0],np.linspace(1.78,high,16)]
    elif pocket:
        V = np.array([0.,.06,.12])
    else:
        V = np.linspace(0,high,43)
    V = V[V<=high]
    u,v = np.meshgrid(U,V)
    y,tint = stone(u,v)
    z = v.copy()
    if rail:
        reach = np.clip((width/2-np.abs(u))/.21,0,1)
        hand = np.clip((.177-np.abs(v-1.016))/.097,0,1)
        shoulder = np.clip((.37-np.abs(v-1.45))/.23,0,1)
        y *= (1-hand)**2*(1-.64*shoulder)
        cut = np.interp(v,profile[:,0],profile[:,1],right=0)
        y += cut*np.where(cut>0, np.maximum(reach,hand), reach)
        z += reach*hand*(.013*np.sin(3.6*u)+.005*np.sin(11*u))
        z += reach*shoulder*(.018*np.sin(u*3+phase)+.009*np.sin(u*7))
        tint = (tint*(1-hand)+hand)*np.interp(v,profile[:,0],profile[:,2])
        # Rubbed lobes on the high edge, separated by narrow losses.
        palm = np.exp(-((v-1.026)/.068)**4)*reach
        chip = np.maximum(0,np.cos(17*u-9*v)+.62*np.cos(27*u+phase)-.54)
        wear = .48+.32*np.sin(6*u-4*v)+.20*np.sin(11*u+phase)
        y += palm*(.023*np.sin(7*u+phase)-.024*chip+.006*np.sin(26*u+8*v))
        z += palm*((v-1.016)*(.21-.37*wear)-.01*chip)
        tint *= 1-palm*(.12+.26*wear+.28*chip)
        if not turn:
            # Mineral fingers overhang the upper cut, then taper to a point.
            lip = np.exp(-((v-1.56)/.089)**2)*reach
            crust = np.maximum(0,.54*np.cos(13*u+phase)+.44*np.sin(23*u)+.42)
            loss = np.maximum(0,np.sin(27*u+3*v)-.57)
            # Wear rounds off the overhang. Keep a slope through the
            # groove instead of folding the last course back on itself.
            y += lip*(.029*crust-.039*loss)
            z -= lip*(.015*crust+.012*loss)
            tint *= 1-lip*(.34*crust+.73*loss)
        if radius or rise:
            # Carry the return into the rock before a crossing ramp or a
            # listening hollow. Ease the end at both shoulders of the bead.
            end = np.clip((width/2-np.abs(u))/.46,0,1)
            y *= end*end*(3-2*end)
            z[8:14] += (1-end[8:14])*.92*(1.016-z[8:14])
            tint += (1-end)*hand*(stone(u,v)[1]-tint)
        if turn:
            z[-1] = V[-1]
            y[-1],tint[-1] = stone(U,V[-1])
    if mode=="fall":
        for p in (-.63,-.44,-.37,-.1,.09,.46):
            d = np.exp(-((u-p+.037*np.sin(v*3.2))/.088)**2)
            y -= .105*d*np.clip(np.minimum(v,high-v)*4,0,1)
            tint *= 1-.33*d
    P = map_points(u,y,z)
    # Measure the texture over the entire arc of the grip.
    if rail:
        arc = np.r_[0.,np.cumsum(np.hypot(np.diff(cut[:,0]),np.diff(V)))]
        run = np.broadcast_to(arc[:,None],u.shape)
        _grid(m,P[:9],u[:9],run[:9],tint[:9],ORT,True)
        # The smoother crown carries a finer grain along its length.
        uv = np.stack([u*2.4,run*2.8+.029*np.sin(10*u)],-1)/3.2
        _pitted(m,WORN,P[13:7:-1],uv[13:7:-1],tint[13:7:-1],G,
                min(43,round(11*width)),.011,True)
        if not (radius or rise):
            # Continue the bead around the nosing of the jamb. The last
            # quadrant rolls flush with the end of the wall.
            for i,sign in ((0,-1),(-1,1)):
                a = np.linspace(0,PI/2,7)[None,:]
                r = y[7:17,i,None]
                X = sign*(width/2+.83*r*np.sin(a))
                Y = r*np.cos(a)
                Z = z[7:17,i,None]+0*a
                Q = map_points(X,Y,Z)
                _grid(m,Q,sign*(width/2+a*.17)*2.4,arc[7:17,None]*2.8+.029*np.sin(10*X),
                      np.broadcast_to(tint[7:17,i,None],Z.shape),WORN,sign>0)
                m.poly(ORT,Q[:,-1] if sign>0 else Q[::-1,-1],col=.49)
        if turn:
            _grid(m,P[13:],u[13:],run[13:],tint[13:],ORT,True)
        else:
            # Unroll the actual eroded section down to the palm rest.
            length = np.linalg.norm(np.diff(P[13:],axis=0),axis=2)
            path = np.vstack((np.zeros_like(U),np.cumsum(length,axis=0)))
            # Blend with the mean run to limit shear between scallops.
            # A fine diagonal grain crosses both lips of the groove.
            path = .5*path+.5*path.mean(axis=1,keepdims=True)
            uv = np.stack([u[13:],path],-1) @ [[1.38,-.37],[.37,1.38]]
            if radius:
                # Unroll onto the same circumferential chart as the dome.
                uv[...,0] = 1.25*(u[13:]/width+.5)
                uv[...,1] = 1+(path-path[-1])/3.2
            # The lip is polished all the way through its return.
            _grid(m,P[13:16],u[13:16]*2.4,run[13:16]*2.8+.029*np.sin(10*u[13:16]),
                  tint[13:16],WORN,True)
            weights = .03+np.exp(-((v[16:,1:]-1.57)/.105)**2)
            _pitted(m,ORT,P[:14:-1],uv[:1:-1],tint[:14:-1],G,29,.016,True,weights[::-1])
    elif mode=="fall":
        _grid(m,P,3.2*(1.25+.75*(u/width+.5)),v,tint,ORT,True)
    else:
        _grid(m,P,u,v,tint,ORT,True)

    if rail and not (turn or radius):
        # Restrict the correction to the carved wall above the bead.
        for part in m.parts[ORT][-2:]:
            _grip_grain(part)
    if pocket:
        # Each rectangle turns into a ring of precisely the same perimeter
        # vertex count. Neighbouring cells therefore meet edge for edge.
        if turn:
            # Fractional heights and radii, measured above the bead.
            mouths = [(.53,.875),(.245,.80),(.43,.875),(.69,.81)]
        else:
            mouths = [(.49,.79)]
        lo = V[-1]
        for i,(centre,size) in enumerate(mouths):
            l,r = cells[i:i+2]
            cx,cz = (l+r)/2,lo+(high-lo)*centre
            a = min(.5*(r-l),cz-lo,high-cz)*size
            b = a*(1.01 if turn else 1.07)
            depth = min(.87,1.58*a)
            if mode=="bed":
                cz,a,b,depth = 1.09,1.18,.78,.72
            elif mode=="niche":
                cz,a,b,depth = 1.37,.79,.63,.63
            corners = np.array([(r,lo),(r,high),(l,high),(l,lo),(r,lo)])
            edge = np.linspace(corners[:-1],corners[1:],steps,endpoint=False,axis=1).reshape(-1,2)
            ex,ez = np.vstack([edge,edge[0]]).T
            angle = np.linspace(-PI/4,7*PI/4,len(ex))
            rays = np.unwrap(np.arctan2(ez-cz,ex-cx))
            angle = .32*angle+.68*rays
            rough = 1+.024*np.sin(3*angle+i)+.013*np.cos(7*angle+phase)
            if mode=="niche":
                # Individual flakes missing from the arch's mineral crust.
                spall = np.maximum(0,np.sin(19*angle)+.65*np.cos(31*angle)-.46)
                rough += .046*spall
            dx,dz = np.cos(angle),np.sin(angle)
            if not turn:
                # Deep arch over the sounding bars, squarer at its foot.
                power = 4. if mode=="bed" else 3.1-.72*dz
                rough /= (abs(dx)**power+abs(dz)**power)**(1/power)
            dx,dz = dx*a*rough,dz*b*rough
            scale = min(1,a/.56)
            rings = []
            for mix in (0.,.28,.55,.8):
                x = ex+mix*(cx+dx*1.09-ex)
                h = ez+mix*(cz+dz*1.09-ez)
                d,c = stone(x,h)
                rings.append((x,d,h,c))
            # Radiused outer lip, steep reveal and concave back. Shadows
            # deepen towards the crown and the far end of the bore.
            for rad,offset,shade in ((1.09,0,.91),(1.046,.03,1),(1.014,.04,1),
                                     (.975,.02,.96),(.942,-.033,.96),(.919,-.13,.94),
                                     (.87,-.31,.78),(.78,-.56,.37),(.65,-.79,.125),
                                     (.49,-.93,.045),(.27,-.99,.024),(0,-1,.02)):
                x,h = cx+dx*rad,cz+dz*rad
                d,c = stone(x,h)
                d = d*min(1.,rad**4)+offset*(scale if offset>0 else depth)
                c = c*shade*(1-np.clip(-offset*6,0,1)*.76*np.sin(angle)*min(1.,rad*2))
                if mode=="niche":
                    loss = spall*np.exp(-((rad-1.)/.075)**2)
                    d -= .054*loss
                    c *= 1-.41*loss
                rings.append((x,d,h,c))
            X,D,H,C = np.array(rings).transpose(1,0,2)
            Q = map_points(X,D,H)
            # Two repeats per quadrant, shared with the vault spring.
            along = (X/width+.5)*1.25 if radius else 1.25+.75*(X/width+.5)
            if mode=="niche":
                uv = np.stack([along,H/3.2],-1)
                _pitted(m,ORT,Q[6::-1],uv[6::-1],C[6::-1],G,103,.021,True)
            else:
                _grid(m,Q[:7],3.2*along[:7],H[:7],C[:7],back=True)
            dist = np.vstack([D[6]*0,np.cumsum(np.linalg.norm(np.diff(Q[6:],axis=0),axis=2),axis=0)])
            _grid(m,Q[6:10],angle[None]*3.2/math.tau,dist[:4],C[6:10],WORN,back=True)
            _grid(m,Q[9:13],angle[None]*3.2/math.tau,dist[3:7],C[9:13],back=True)
            _grid(m,Q[12:],X[12:],H[12:],C[12:],back=True)
    # Curved returns already meet their neighbours on the wall plane.
    # A full end cap there would cut across the groove in a crossing ramp.
    for i in (() if rise or radius else (0,-1)):
        points = P[:,i].copy()
        if rail:
            points[7:17,1] = 0
        deep = map_points(u[:,i],np.full(len(V),-.24),v[:,i])
        G0 = np.stack([points,deep],1)
        _grid(m,G0,np.array([0,.24]),V[:,None],.5,back=i!=0)
    # The skirt covers every riser and the recess behind the handrail.
    a = np.linspace(-width/2, width/2, 15 if radius else 2)
    q = np.broadcast_to(a,(2,len(a)))
    for lo,hi,y0 in ((-.28,.2,-.1),(.2,high+.025,-.95 if pocket or mode=="fall" else -.37)):
        # Keep the backing clear of the cut on a crossing passage.
        x = q*(1-.57/width) if radius else q
        G0 = map_points(x,q*0+y0,np.broadcast_to(np.array([lo,hi])[:,None],q.shape))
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
    A = np.linspace(0,PI/2,20)
    loop = np.vstack([edge,edge[0]])
    # Divide the broad flats for the same relief as the tighter turns.
    loop = np.vstack([np.linspace(p,q,12,endpoint=False) if np.linalg.norm(q-p)>1. else p
                      for p,q in zip(loop,loop[1:])]+[loop[0]])
    Q = np.stack([np.column_stack([loop*math.cos(t),np.full(len(loop),HEAD+lift*math.sin(t))]) for t in A])
    x,y = Q[...,0],Q[...,1]
    vein = .59*np.sin(3.5*x+2*y)+.49*np.sin(5*y-2*x)+.28*np.cos(9*x+y)
    shell = np.sin(A[:,None])
    Q[...,2] += .132*vein*shell**.6
    tone = (.81+.12*vein)*(.99-.49*shell)
    tone[0] = .68
    # Unroll from the same boundary as the wall. Each quarter includes
    # the arc and the flat that follows it. Wrap only at a full repeat.
    quarter = (len(loop)-1)//4
    along = np.interp(np.arange(quarter+1),[0,len(turn)-1,quarter],[0,1.25,2.])
    u = np.r_[np.concatenate([along[:-1]+2*i for i in range(4)]),8.]
    v = HEAD+np.r_[0.,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=2).mean(axis=1))]
    _grid(m,Q,u*3.2,v[:,None],tone,back=True)
    slab(m,ORT,-radius,-radius,radius,radius,-.24,-.06,.01,.46)
    m.hull(np.concatenate([np.column_stack([edge,np.full(len(edge),z)]) for z in (-.24,0)]))
    m.solid((0,0,HEAD+lift+.08),(radius*2,radius*2,.16))
    return m


def brow(half=R, high=HEAD):
    m = Mesh()
    # Continue the tunnel's last ring into a soft arris on the chamber side.
    a,t = np.meshgrid(np.linspace(-PI/2,PI/2,37),np.linspace(0,1,13))
    spring = SPRING+half*np.cos(a)
    shoulder = np.sin(t*PI)**.61*np.cos(a)**.52
    relief = .09+.034*np.sin(9*a+4*t)+.016*np.cos(18*a-7*t)
    Q = np.stack([half*np.sin(a),relief*shoulder,spring+(high-spring)*t],-1)
    _grid(m,Q,3.2*(1.25+.75*(Q[...,0]/(2*half)+.5)),Q[...,2]+Q[...,1],
          .81+.12*shoulder-.13*t**6,back=True)
    x = half*np.sin(np.linspace(-PI/2,PI/2,25))
    for p,q in zip(x,x[1:]):
        h = SPRING+math.sqrt(max(0,half**2-((p+q)*.5)**2))
        m.solid(((p+q)*.5,0,(h+high)/2),(q-p,.12,high-h))
    return m


def roof(length, rise=0., half=R, seed=0):
    """Open at both ends. Collision follows the wall heads into the crown."""
    m = Mesh()
    g = bays.rng(f"vault{seed}")
    a = np.linspace(0,PI,37)
    t = np.linspace(0,1,min(63,max(7,round(length/.13))))
    u,v = np.meshgrid(a,t)
    # Continuous channels arch over the passage from one shoulder to the other.
    bed = length*v+.066*np.sin(6*u+3*v)+.039*np.cos(14*u+length*v)
    flute = np.sin(11*bed)+.47*np.cos(19*bed-2*u)
    relief = .046*flute+.058*np.sin(5*u+length*v)+g.uniform(-.022,.022,u.shape)
    r = half+relief*np.sin(u)**.45*np.sin(v*PI)**.55
    Q = np.stack([r*np.cos(u),length*v,SPRING+r*np.sin(u)+rise*v],-1)
    _grid(m,Q,u*half,v*length,(.86-.106*flute)*(1-.24*np.sin(u)))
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
    """Broad, hand-worn rings taper gradually into the bed of the chamber."""
    m=Mesh()
    a=np.linspace(0.,math.tau,81)
    for i,r in enumerate(radii):
        d=np.array([-.101,-.084,-.052,-.014,.021,.052,.071,.089])[:,None]
        h=np.array([-.024,-.001,.018,.026,.028,.021,.009,-.017])[:,None]
        # A foot crossing at either end wears the upper ridge down.
        wear=(.38*np.cos(2*a)**12+.14*np.sin(a*13+i)*np.cos(7*a-i))
        size=r+d+.004*np.sin(11*a+i)+.0023*np.cos(23*a)
        p=np.stack([size*np.cos(a),size*np.sin(a),h-np.maximum(h,0.)*wear],2)
        colour=np.array([.37,.56,.73,.98,1.04,.89,.69,.44])[:,None]*(1.-.13*wear)
        _grid(m,p,r*a,d,colour,WORN,True)
    return m


def track(path, wide=.65, pitch=.125):
    """Rounded cross-ridges and twin margins, with shallow wear underfoot."""
    path=np.asarray(path,float)
    s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    t=np.linspace(0,s[-1],max(3,round(s[-1]/pitch)))
    C=np.stack([np.interp(t,s,x) for x in path.T],1)
    tangent=np.gradient(C,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    side=np.stack([-tangent[:,1],tangent[:,0]],1)
    m=Mesh()
    g=bays.rng(f"rib wear {wide} {s[-1]}")
    for p,n,d in zip(C[1:-1],side[1:-1],tangent[1:-1]):
        cross=np.linspace(-1,1,7)[None,:]
        roll=np.array([-.049,-.036,-.019,.004,.022,.039,.049])[:,None]
        profile=np.array([-.009,.006,.017,.022,.019,.004,-.012])[:,None]
        scar=np.exp(-((cross-g.uniform(-.54,.54))/.26)**2)*g.uniform(.001,.009)
        z=profile-.014*cross**8-scar
        u=roll+.006*np.cos(3*cross)+g.uniform(-.002,.002,z.shape)
        v=cross*(wide*.5-.012)
        q=np.stack([p[0]+n[0]*v+d[0]*u,p[1]+n[1]*v+d[1]*u,z],2)
        _grid(m,q,q[...,0],q[...,1],np.clip(.55+18*z,.19,1.),WORN,True)
    for sign in (-1,1):
        Q=np.array([np.column_stack([C+side*sign*(wide*.5+u),np.full(len(C),z)]) for u,z in
                   ((-.049,-.018),(-.028,.011),(-.012,.026),(.014,.031),(.035,.023),(.056,-.019))])
        _grid(m,Q,Q[...,0],Q[...,1],.69+9*Q[...,2],WORN,sign==-1)
    return m


WAY_RADIUS=1.74
WAY_WIDTH=.422


def fork(radius):
    """A bell mouth on the spoke. Each cross bar bows around the outer kerb
    before the smooth apron between the two paths. No overlapping ribs."""
    rim=WAY_RADIUS+WAY_WIDTH/2+.056
    length=radius-rim-.054
    m=track([(0.,0.),(0.,length)],pitch=.112)
    for faces in m.parts.values():
        for p,uv,_,_ in faces:
            x,y,z=np.moveaxis(p,-1,0)
            f=np.clip(1-(length-y)/.81,0.,1.)
            # Both margins roll out towards the transverse path. Ease the
            # raised edge into the floor, leaving a smooth crescent beyond.
            scale=1.+f**3*.88
            x*=scale
            y+=f*f*(rim-np.sqrt(rim**2-x*x))
            z-=.036*f**16
            uv[...,:]=p[...,:2]/3.2
    # Join the new normals at every shared edge in this carved strip.
    result=Mesh()
    for material,(p,uv,tint,_) in m.merged().items():
        _,idx=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
        tri=idx.reshape(-1,3)
        norm=np.zeros((idx.max()+1,3))
        normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        for corner in tri.T:
            np.add.at(norm,corner,normal)
        norm/=np.maximum(1.e-10,np.linalg.norm(norm,axis=1)[:,None])
        result.tris(material,p,uv,tint,norm[tri])
    return result


def bend():
    """One quadrant. A half-pitch at each joint makes the rhythm continuous."""
    m=Mesh()
    g=bays.rng("Orma circular track")
    for i in range(23):
        v=np.linspace(-1.,1.,8)[None,:]
        t=np.array([-.49,-.37,-.21,-.031,.21,.38,.49])[:,None]
        a=(i+.5+t+.034*np.cos(v*3+i))*PI/46
        r=WAY_RADIUS+v*(WAY_WIDTH*.5-.018)
        z=np.array([-.014,.004,.018,.024,.021,.006,-.013])[:,None]-.012*v**8
        z-=g.uniform(.002,.011)*np.exp(-((v-g.uniform(-.5,.5))/.26)**2)
        p=np.stack([r*np.cos(a),r*np.sin(a),z],2)
        _grid(m,p,p[...,0],p[...,1],np.clip(.51+19*z,.19,1.),WORN)
    a=np.linspace(0.,PI/2,81)
    for side in (-1,1):
        r=WAY_RADIUS+side*(WAY_WIDTH/2+np.array([-.041,-.021,0,.015,.034,.056])[:,None])
        z=np.array([-.014,.012,.025,.031,.018,-.017])[:,None]*(.89+.095*np.cos(56*a)+.03*np.sin(28*a))
        p=np.stack([r*np.cos(a),r*np.sin(a),z],2)
        _grid(m,p,p[...,0],p[...,1],.59+11*z,WORN,side>0)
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
            h.put("AyOrmaSpoke"+key,lambda:fork(radius),sx,sy,z,a)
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
    for i in range(4):
        h.put("AyOrmaRoundWay",bend,x,y,z,i*PI/2)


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


def _tooth_shoulder(x):
    return np.clip((np.abs(x)-.53)/1.47,0,1)


def _tooth_limit(edge):
    return .041+.49*edge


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
        edge = _tooth_shoulder(x)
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
        y = t+np.clip(relief,-.39,_tooth_limit(edge))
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
            # Keep the hanging part ahead of even the highest flute.
            # Only the flared root turns back into the stone tooth.
            front = _tooth_limit(_tooth_shoulder(base))+.037
            P = np.array([np.stack([base+.042*np.sin(freq*b)+width*r*np.cos(q),
                      front+width*r*np.sin(q),q*0+b],1)
                         for r,b in zip((.06,.34,.48,.68,.83,.69,.85,.96,1.13,.97,1.2,1.18,1.46,1.94,2.35),z)])
            P[...,1] += .021*np.cos(3*q+.65*P[...,2])
            P[-4:,:,1] -= np.array([.05,.2,.64,1.])[:,None]*(front+.46)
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
