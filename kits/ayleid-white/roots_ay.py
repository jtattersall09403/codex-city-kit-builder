"""Roots stranded in radially stepped stone. +X climbs, the first riser starts at r0.

Use patina on the seats before caching the wedge. The broken crowns and
their hanging roots can be placed separately at a cut end or a lost stair.
"""
import math

import numpy as np

import bays
from stock import COVER, FOLIAGE, LEAF, leaf, FLOOD, PAVE, TRIM, SILT, BARK, unit
from lite import cliff, climber
from lite.mesh import Mesh


def direction(a):
    return np.array([math.cos(a), math.sin(a), 0.])


def _rosette(cover, g, at, scale):
    """An epiphytic spray attached at the end of a hanging limb."""
    for i in range(6):
        a = i*2.4 + g.uniform(-.31, .31)
        spread = scale*g.uniform(.7, 1.12)
        d = direction(a)
        half = direction(a + math.pi/2)*spread*.38
        growth = spread*(d*(.41+.102*i) + (0., 0., .77-.137*i))
        tip = at + growth
        cliff.card(cover, tip-half, tip+half, -growth, ('fern', 'fern2')[i % 2],
                   col=g.uniform(1.19, 1.68), bow=spread*.24, N=unit(d*.51+(0, 0, 1.)))


def _canopy(cover,g,at,scale):
    """Drooping ferns rooted in bark, with last year's shorter green beneath."""
    look=climber.Look(cells=leaf.cells(FOLIAGE),leaf=LEAF)
    for i in range(6):
        a=i*2.4+g.uniform(-.31,.31)
        size=scale*g.uniform(.83,1.31)
        side=direction(a+math.pi/2)
        run=direction(a)*(.41+.105*i)
        vertical=np.array([0.,0.,1.])
        blade='palm' if i%3 else 'fern'
        u0,v0,u1,v1=climber._cell(look,blade)
        t=np.array([0.,.32,.67,1.])[:,None]
        span=(.18 if i%3 else .29)*np.array([.32,.92,1.,.71])[:,None]
        mid=at+size*(run*t+vertical*((.82-.243*i)*t+.33*np.sin(math.pi*t)))
        right=size*span*side
        P=np.stack((mid-right,mid+right),1)
        uv=np.stack(np.broadcast_arrays([u0,u1],v1+(v0-v1)*t),2)
        tint=g.uniform(1.22,1.75)*np.array([[.57,.54],[.91,.92],[1.,1.],[.82,.91]])
        if i not in (1,4):
            cover.m.grid(LEAF,P,uv,tint,True,back=True)


def _ivy(m,g,at,out,span,drop):
    """A loose strand turns down from a cupped mat that clings to the root."""
    look=climber.Look(cells=leaf.cells(FOLIAGE),leaf=LEAF,fine=False)
    up=np.array([0.,0.,1.])
    side=np.cross(up,out)
    a,u,n=climber._lean(side,up,out,g.uniform(.16,.42),g.uniform(-.77,.77),.21)
    climber._patch(m,look,climber._cell(look,'mat'),at,a,u,n,span,span*1.32,
                   .062,.92,flip=g.random()<.5,hang=.029)
    t=np.linspace(0.,1.,4)[:,None]
    trail=at+out*(.096*np.sin(2.61*t))+side*g.uniform(-.17,.17)*t-up*drop*t
    climber._trail(m,look,trail,span*.48,side,.93,int(g.integers(2)))


def lock(cover,a,b,down,cell,**how):
    """Neck of a trailing lock joins a narrow stem. Let its ends fray."""
    m=cover.m
    n=len(m.parts.get(COVER,()))
    cliff.card(cover,a,b,down,cell,**how)
    span=(b-a)*.5
    layers=m.parts[COVER][n:]
    for i,(xyz,uv,c,_) in enumerate(layers):
        # Pull the corners in along the tuft's own width and stagger the tips.
        v=uv[...,1]
        across=np.where(uv[...,0]>uv[...,0].mean(),1.,-1.)
        t=(v.max()-v)/max(np.ptp(v),1e-8)
        t=(i+t)/len(layers)
        pull=.85*(1.-t)**3+(.64 if how.get("bow") else .06)*t**3
        xyz-=span*(pull*across)[...,None]
        xyz+=np.asarray(down)*(.13*across*t**3)[...,None]
        c*=(.76+.24*np.sin(math.pi*t))[...,None]


def _wash(cover, g, foot, side, d, length, height):
    """Layer small moss islands along the joint, each returning onto the paving."""
    for i in range(5):
        u=g.uniform(-.41,.41)
        r=min(length*.27,height)*g.uniform(.32,.88)
        centre=foot+side*u*length-d*g.uniform(.016,.069)
        lift=height*(1.-abs(u))*g.uniform(.16,.79)
        top=centre+(0.,0.,lift)-d*g.uniform(.014,.042)
        width=side*r
        lock(cover,top-width,top+width,centre-top,'moss',
                   col=g.uniform(.85,1.49),bow=r*.18,N=unit(-d+(0.,0.,.6)))
        spread=-d*r*g.uniform(.67,1.76)+(0.,0.,.009)
        cliff.card(cover,centre-width,centre+width,spread,'moss',
                   col=g.uniform(.65,1.12),N=(0.,0.,1.))


def patina(m, seed=0, rows=10, r0=7.5, deep=.8, rise=.42, span=math.pi/12):
    """Grow from each separate joint. Omit the lost blocks and their missing treads."""
    g = bays.rng(f"tide-{seed}")
    curl = bays.rng(f"curl-{seed}")
    grit = bays.rng(f"grit-{seed}")
    up = np.array([0.,0.,1.])
    cover = bays.m_cover(m)
    # Lay the shed leaves on the actual sloping treads. Keep the leaf
    # folded down its midrib and let one edge disappear into the grit.
    beds = np.concatenate([p for p,*_ in m.parts[FLOOD]])
    side1,side2 = beds[:,1]-beds[:,0],beds[:,2]-beds[:,0]
    normal = np.cross(side1,side2)
    beds = beds[normal[:,2]>.003]
    for i in range(rows):
        r, z = r0+i*deep, i*rise
        lips = m.seat_lips[i]
        for stone in lips:
            # Work out from the actual nose of the chipped moulding. Several
            # overlapping, skewed patches turn across the chamfer and hang down.
            j = g.choice([1,4,4,4,7])
            if m.seat_aisle and abs(stone[3,j,1]) < m.seat_aisle+.54:
                j = 4
            nose = stone[3,j]
            d = unit(nose-up*nose[2])
            side = np.cross(up,d)
            clearance = abs(nose[1])-m.seat_aisle if m.seat_aisle else 1.
            tone = g.uniform(.81,1.52)
            width = min(.23,(clearance-.09)*.5,np.linalg.norm(stone[3,-1]-stone[3,0])*.31)
            for k in range(int(g.integers(1,4))):
                shift = side*g.uniform(-.84,.84)*width
                w = side*width*g.uniform(.29,1.)+up*g.uniform(-.026,.026)
                lip = shift+stone[4,j]+.016*up
                crest = shift+stone[5,j]+d*g.uniform(.04,.19)
                jaw = shift+nose-.029*d-.034*up
                cliff.card(cover,crest-w,crest+w,jaw-crest,'moss',col=tone,
                           bow=-g.uniform(.026,.058),N=unit(up-d))
                drop = g.uniform(.063,.33)
                lock(cover,lip-w,lip+w,jaw-lip+side*g.uniform(-.061,.061)-drop*up,
                           'beard' if k else 'moss',col=tone*.86,
                           bow=-.036,N=unit(-d+.36*up))
            # Keep thin chips inside the top triangles, including on a sunk joint.
            # Barycentric coordinates follow the actual cuts of the tread grid.
            j = grit.choice([0,7])
            a,b,c = stone[5,j],stone[5,j+1],stone[6,j+1]
            if not m.seat_aisle or min(abs(a[1]),abs(b[1]))>m.seat_aisle+.025:
                for h in range(3):
                    t = .04+.21*h
                    p = a+(b-a)*grit.uniform(.01,.19)+(c-a)*t
                    q = p+(c-a)*grit.uniform(.062,.19)
                    tip = p+(b-a)*grit.uniform(.12,.21)+(c-a)*.032
                    tone_chip = np.array([.93,.86,.75])*grit.uniform(.24,.91)
                    bays.toward(m,PAVE,[p+.002*up,q+.004*up,tip+.012*up],p+up,tone_chip)
            # Silt collects against the riser and spills unevenly onto the bed.
            for k in range(4):
                foot = (r+.036)*d+(0.,0.,z-.021 if i else .021)+side*g.uniform(-width,width)
                w = side*g.uniform(.045,min(.18,clearance-width-.06))+up*g.uniform(-.021,.022)
                top = foot+up*g.uniform(.073,.22)-.022*d
                lock(cover,top-w,top+w,foot-top,'moss',col=tone,N=-d)
                spread = g.uniform(.059,.24)
                joint = 1 if abs(stone[4,1,1])>abs(stone[4,-2,1]) else -2
                if k<2 and (not m.seat_aisle or abs(stone[4,joint,1])>m.seat_aisle+.23):
                    # Tuck moss over the broken arris and down the joint.
                    start = stone[5,joint]+.025*up+side*curl.uniform(-.066,.066)
                    end = stone[3,joint]-.046*d-up*spread
                    cliff.card(cover,start-w,start+w,end-start,'moss',col=tone*1.36,
                               N=unit(up-d))
                else:
                    cliff.card(cover,foot-w,foot+w,-d*spread+.009*up,'moss',col=tone*.9,N=up)
        if not lips:
            continue
        # Copper-coloured shed leaves collect beside spalls and in back eddies.
        scar = lips[g.integers(len(lips))][5,4]
        sector = math.atan2(scar[1],scar[0])
        row=beds[abs(beds[:,:,2].mean(1)-z-rise)<.058]
        if not len(row):
            continue
        for k in range(int(g.integers(10, 18))):
            a = sector+g.uniform(-.031,.031)
            target=direction(a)*(r+deep*(g.uniform(.084,.27) if k%2 else g.uniform(.71,.96)))
            delta=row.mean(1)[:,:2]-target[:2]
            triangle=row[np.argmin(np.sum(delta*delta,axis=1))]
            at=g.dirichlet([2.,2.,2.])@triangle
            u,v=triangle[1:]-triangle[0]
            n=unit(np.cross(u,v))
            turn=g.uniform(0,math.tau)
            half=unit(np.cross(n,direction(turn)))*g.uniform(.05,.118)
            across=np.cross(n,half)*g.uniform(.32,.51)
            colour=np.array([.51,.216,.049])*g.uniform(.58,1.53)
            lift=g.uniform(.011,.028)
            if m.seat_aisle and abs(at[1]) < m.seat_aisle+.12:
                continue
            if k%3:
                # A dry curled tip, one bruised edge and an off-centre midrib.
                half *= curl.uniform(.61,1.)
                across *= curl.uniform(.45,.84)
                colour *= curl.uniform(.53,1.27,3)
                tail=at-half+n*.004
                tip=at+half+n*lift+across*curl.uniform(-.53,.51)
                mid=at+n*.004+half*curl.uniform(-.26,.18)
                for sign in [1.,-1.]:
                    edge=at+sign*across*curl.uniform(.66,1.12)
                    blade=[tail,edge-.43*half+n*lift*curl.uniform(.06,.68),
                           edge+.31*half+n*lift*curl.uniform(.11,1.21),tip]
                    for a,b in zip(blade,blade[1:]):
                        bays.toward(m,PAVE,[mid,a,b],mid+n,colour*curl.uniform(.62,1.3))
            else:
                # Small shards and stems caught amongst the leaves.
                for sign in [1.,-1.]:
                    p=at+sign*.48*across+n*.003
                    tint=[.54,.45,.33] if k%2 else colour*.54
                    bays.toward(m,PAVE,[p-.23*half,p+.09*half+.26*across+n*.006,
                                       p+.19*half],p+n,tint)
    return m


def _heartwood(path):
    # The heartwood bends more slowly than the wisps. Keep both end
    # contacts and ease abrupt changes in curvature before taking normals.
    path = path.copy()
    for _ in range(2 if len(path)>25 else 0):
        path[1:-1] += .21*(path[:-2]+path[2:]-2*path[1:-1])
    return path


def _ease(path):
    # Relax the occasional kink where a lateral curls over a step.
    # Keep both end contacts fixed. Adjacent fronds follow the new path.
    for _ in range(4):
        delta = np.diff(path,axis=0)
        axes = unit(delta)
        bend = 1.-np.sum(axes[1:]*axes[:-1],axis=1)
        strength = np.clip((bend-.077)*1.1,0.,.32)
        path[1:-1] += strength[:,None]*np.diff(delta,axis=0)
    return path


def _root(cover, path, radii, sides, phase, tone):
    return _bark(cover,path,radii,sides,phase,tone,root=True)


def _bark(cover, path, radii, sides, phase, tone, *, root=False):
    """Transport a corrugated skin along the root without flipping its grain at a bend.
    Older skin buckles around the calluses. The young shoots retain
    the longitudinal fibres of the common bark sheet.
    """
    m = cover.m
    path=_heartwood(path)
    steps = np.gradient(path,axis=0)
    tangent = unit(steps)
    guide = np.eye(3)[np.argmin(abs(tangent[0]))]
    frames = []
    for axis in tangent:
        guide = unit(guide-axis*(axis@guide))
        frames.append(guide)
    across = np.asarray(frames)
    out = np.cross(tangent,across)
    g = bays.rng(f"fluting-{phase:.4f}-{len(path)}")
    arcs = np.arange(sides+1)
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    s = length[:,None]
    twist = phase+.18*np.sin(s*1.46+phase)+.19*s
    a = math.tau*arcs[None,:]/sides+twist
    normal = across[:,None]*np.cos(a[...,None])+out[:,None]*np.sin(a[...,None])
    # Swell into asymmetric knuckles. The cambium runs around each old scar.
    grain = 1.+.14*np.sin(2*a+s*1.6)+.09*np.cos(3*a-2.7*s+phase)
    grain += g.normal(0.,.026,grain.shape)
    grain += .132*np.maximum(0.,np.sin(5.17*s+phase)+.4*np.cos(3*a))**2
    grain *= .96+.027*np.sin(7.1*s+.73*phase)
    P = path[:,None]+normal*(np.asarray(radii)[:,None]*grain)[...,None]
    if len(path)>25:
        P[1:-1]+=.16*(P[:-2]+P[2:]-2*P[1:-1])
    P[:,-1]=P[:,0]
    # One turn of the strand sheet. Keep dV/d(angle) positive right
    # round the ring. A fold in this mapping reflects stripes into Vs.
    seam = arcs[None,:]/sides
    v = phase+seam+.026*np.sin(2.1*s+phase)+.011*np.cos(2*a+s*3)
    u = phase+s*g.uniform(.57,.78)+.012*np.sin(a*3+s)
    if max(radii)>.135:
        v += .031*np.sin(2*a-2.4*s)+.016*np.cos(3*s+phase)
        u += .033*np.cos(a-2*s)
    if root:
        # Fine roots carry a narrow strip of the 2.4 m bark sheet. Putting
        # the whole circumference of the trunk on each makes it streak.
        width = min(1., max(.12, 3.7*max(radii)))
        v = phase + (v-phase)*width
        u = phase + (u-phase)*.83
    uv = np.stack((u,v),axis=2)
    shade = tone*np.clip(grain,.55,1.13)**1.21*(.79+.093*np.cos(2*a+s*2))
    lichen = np.clip(.92*np.sin(2*a+1.84*s)+g.normal(0.,.74,a.shape)-.67,0.,1.)
    c = shade[...,None]*([1.13,.87,.74]+lichen[...,None]*[.15,1.12,-.24])
    if root:
        c *= [1.06,.87,.79]
    c[:,-1]=c[:,0]
    m.grid(BARK,P,uv,c,True)
    for j in (0,-1):
        ring = P[j,:-1]
        uv = np.stack([.31+.052*np.cos(a[j,:-1]), .5+.052*np.sin(a[j,:-1])],axis=1)
        if j==0:
            ring,uv = ring[::-1],uv[::-1]
        # A centre fan avoids submillimetre ear slivers in a hair root.
        if radii[j]<.019:
            mid = np.broadcast_to(path[j],ring.shape)
            hub = np.broadcast_to([.31,.5],uv.shape)
            m.tris(BARK,np.stack([mid,ring,np.roll(ring,-1,0)],1),
                   np.stack([hub,uv,np.roll(uv,-1,0)],1),tone*.5)
        else:
            m.poly(BARK,ring,uv,tone*.5)
    return P[:,:-1]


def _scar(m, p, radius, outward, phase):
    """Rolled lip over a lost side shoot. Dark recess inside the new bark."""
    axis=unit(p[2]-p[0])
    n=unit(outward-axis*(axis@outward))
    side=np.cross(n,axis)
    a=np.linspace(0.,math.tau,10)[None,:]
    r=np.array([1.,.82,.57,.36,.26])[:,None]*(1.+.13*np.sin(3*a+phase))
    h=np.array([.34,.93,1.22,1.26,1.06])[:,None]+.055*np.cos(2*a+phase)
    xy=(axis*(r*np.cos(a)*1.16)[...,None]+side*(r*np.sin(a)*.68)[...,None])
    h[[0,-1]]=np.array([[.34],[1.06]])
    rings=p[1]+radius*(xy+n*h[...,None])
    uv=np.stack((phase+.22*r*np.cos(a),.5+.22*r*np.sin(a)),axis=2)
    c=np.broadcast_to(np.array([.37,.74,1.18,.49,.19])[:,None,None]*[1.,.78,.51],rings.shape)
    m.grid(BARK,rings,uv,c,True)
    m.poly(BARK,rings[-1,:-1],uv[-1,:-1],.093)
    m.poly(BARK,rings[0,-2::-1],uv[0,-2::-1],.28)


def crown(seed=0, radius=.67, height=5.85, *, _lines=None):
    """The surviving fork of a torn root stock. Each buttress wraps into one of two limbs."""
    g = bays.rng(f"break-{seed}")
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(7):
        t = np.linspace(0., 1., 22)
        a = i*math.tau/7
        fork = 1 if i<4 else -1
        h = height*g.uniform(.78,1.02)
        theta = a + t*1.66 + .30*np.sin(t*7.2+a)
        ring = radius*(.41 + 1.12*(1-t)**6 + .073*np.cos(17*t+i))
        x = ring*np.cos(theta) + .75*t**2 + .22*np.sin(5*t)
        y = ring*np.sin(theta) + fork*1.31*t**3 + .14*np.sin(8*t)
        z = (h+.45)*t-.87
        path = np.stack([x,y,z],axis=1)
        rr = radius*np.interp(t,[0.,.12,.32,.6,.82,.95,1.],[.23,.48,.393,.361,.27,.16,.021])
        tone = g.uniform(.61,1.02)
        if _lines is not None:
            _lines.append(path)
            g.uniform(.6,1.96,3)
            continue
        _root(cover,path,rr,11,i*.49,tone)
        if i in (1,4):
            j = 8+i
            _scar(m,path[j-1:j+2],rr[j],direction(theta[j]),i)
        # Buttress seams rise into the fork. A smaller strand splits off
        # high, comes clear of the trunk, then fuses back into the flare.
        j = 13+i%4
        u = np.linspace(0.,1.,j)
        a = theta[j:0:-1]+.74*np.sin(u*5.3+i)+.16*np.cos(u*12+i)
        d = np.stack([np.cos(a),np.sin(a),np.zeros_like(a)],axis=1)
        relief = np.sin(math.pi*u)**.48*(.51+.18*np.sin(u*7.6+i))
        strand = path[j:0:-1]+d*(relief*radius)[:,None]
        strand[1:-1] += .26*(strand[2:]+strand[:-2]-2*strand[1:-1])
        _root(cover,strand,radius*(.095+.071*np.sin(u*math.pi)),6,i,.89)
        if i in (1,2,3,4,6):
            # Branch away from the hanging strand and bed in the trunk
            # on the far side of its raised seam.
            unit_arc = np.linspace(0.,1.,10)
            angle = a[4]+unit_arc*(1.6 if i%2 else -1.8)
            side = np.stack([np.cos(angle),np.sin(angle),np.zeros_like(angle)],1)
            twig = _curve(strand[4:-1],10)
            twig += side*(radius*.34*np.sin(math.pi*unit_arc))[:,None]
            twig[-1] = path[2]
            _root(cover,_ease(twig),radius*(.071-.057*unit_arc),4,i+.13,.79)
        for j in (7,13,16):
            d,side = direction(theta[j]), direction(theta[j]+math.pi/2)
            p = path[j]+d*rr[j]*.78
            cliff.card(cover,p-side*.22,p+side*.22,d*.31+(0.,0.,-g.uniform(.6,1.96)),
                       'beard',bow=.14,N=unit(d+(0.,0.,.51)))
    m.solid((0., 0., height*.22), (radius*1.66, radius*1.66, height*.61))
    return m


def _join(seed, height, target):
    """Seat the daughter branch inside the nearest actual whorl of the stock."""
    lines = []
    crown(seed,height=height,_lines=lines)
    pts = np.concatenate(lines)
    return pts[np.argmin(np.linalg.norm(pts-target,axis=1))]


def _curve(points, n):
    """Parameterise by chord length to round a bend before continuing down a wall."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(points)
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return CubicSpline(length,p,bc_type='natural')(np.linspace(0.,length[-1],n))


def _runner(seed, i, deep, rise, rows, width, hand, height):
    """A runner starts at an actual trunk ring and beds in alternate tread joints."""
    phase = i*2.4+.3*seed
    offset=hand*(i/5-.5)
    parent = _join(seed,height,[-.27,offset*.95,1.87+.56*math.sin(phase)])
    g=bays.rng(f"descent-{seed}-{i}")
    # Follow the standing grain before peeling off. The narrow buried
    # end fits entirely inside its parent, even on a thick buttress.
    way = [parent, parent+[-.106,offset*.19,-.49],
           [-.53-.15*math.sin(phase),offset*.84+.14*math.sin(phase),.56]]
    # Curve around the radial nosing itself. A heavy buttress bridges a
    # lost stone, then rolls down a riser to catch the next exposed edge.
    for j in range(2,rows+1):
        u = j/rows
        across = width*(2*i/5-1)*(.21+.53*u)+.36*math.sin(9*u+phase)
        y = hand*(across+g.uniform(-.10,.10))
        x = -j*deep+.39-(1.61+hand*y)**2/(2*(7.5+(rows-j)*deep))
        x += g.uniform(-.11,.08)
        z = (1-j)*rise+.19*(1-u)+g.uniform(.024,.137)
        z += (.21+.14*math.sin(phase))*math.sin(11*u+phase)*math.sin(math.pi*u)
        z += .26*math.exp(-((u-.53-.21*math.cos(phase))/.155)**2)
        way.append([x+.13,y,z])
        way.append([x-.11,y+g.uniform(-.071,.071),z-g.uniform(.068,.219)])
    way.append([way[-1][0]-.08,way[-1][1]+.083*hand,-rows*rise-.15])
    p=_curve(way,48)
    t=np.linspace(0.,1.,len(p))
    p[:,1]+=hand*(.093*np.sin(19*t+phase)+.028*np.cos(32*t-phase))*np.sin(math.pi*t)
    p[:,2]+=.026*np.sin(t*35+phase)*np.sin(math.pi*t)
    p[1:-1]=.54*p[1:-1]+.23*(p[:-2]+p[2:])
    return p


def drift(seed=0,hand=1,height=5.85):
    """Catch the mud and leaf mould banked under the roots between the two open cheeks."""
    m=Mesh()
    g=bays.rng(f"seat-silt-{seed}")
    paths=[_runner(seed,i,.8,.42,8,1.42,hand,height) for i in range(6)]
    x=np.linspace(-6.24,.81,45)
    # A longitudinal rib follows each runner. Earth sits below the bark
    # across the daylight side and returns into the tread on either edge.
    centres=np.stack([np.interp(x,p[::-1,0],p[::-1,1]) for p in paths])
    levels=np.stack([np.interp(x,p[::-1,0],p[::-1,2]) for p in paths])
    extent=np.interp(x,[-6.24,-5.83,-3.,-.6,.81],[.17,1.14,1.46,1.25,.53])
    t=np.linspace(-1.,1.,15)[:,None]
    y=t*extent+.072*np.sin(4*x+6*t)+.08*np.cos(t*2.1-2.63*x)
    zref=np.minimum(.42,(x+.41)*.525)
    zref+=np.interp(x,[-6.24,-5.62,-1.,.81],[-.37,0.,0.,-.46])
    d=np.abs(y[:,None,:]-centres[None,:,:])
    z=np.max(levels[None,:,:]-.27*d-.26*d**2,axis=1)
    z=np.minimum(zref+.168,z)-.114-.53*t**6+g.normal(0,.039,y.shape)
    z[:,0]-=.5
    z[:,-1]-=.72
    shade=np.clip(.87+.21*np.sin(3*x+4*y)-.24*np.cos(6*y-x)+g.normal(0,.11,z.shape),.27,1.)
    v=y/4
    X=np.broadcast_to(x,y.shape)
    m.grid(SILT,np.stack((X,y,z),2),np.stack((X/4,v),2),shade[...,None]*[.54,.63,.28],True)
    cover=bays.m_cover(m)
    for _ in range(16):
        j=g.integers(1,14)
        i=g.integers(4,39)
        at=np.array([x[i],y[j,i],z[j,i]])
        _canopy(cover,g,at,g.uniform(.48,.95))
    return m


def _girth(i, t, thickness=.28):
    """The same running measure locates the outer fibres and old scars."""
    flare = np.interp(t,[0.,.052,.17,.38,1.],[.22,.65,1.01,.96,.91])
    return thickness*(1.21,.82,.56,1.15,.58,1.09)[i]*(1-.96*t)**.68*flare


def runners(seed=0, deep=.8, rise=.42, rows=8, width=1.42, thickness=.28, hand=1, height=5.85):
    g = bays.rng(f"fall-{seed}")
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(6):
        path = _runner(seed,i,deep,rise,rows,width,hand,height)
        phase = i*2.4+.3*seed
        t = np.linspace(0,1,len(path))
        r = _girth(i,t,thickness)
        rings=_root(cover,path,r,9,phase,g.uniform(.73,1.15))
        # Each root carries a foot on the steps it covers. Stop where the
        # taper disappears under a seat, and follow the bends with short hulls.
        for j in range(0,len(path)-4,6):
            end=min(j+6,len(path)-1)
            m.hull(rings[[j,(j+end)//2,end],::2].reshape(-1,3))
    return m


def skirt(seed=0, hand=1, height=5.85):
    """Over the cheek and down its face. World Y=-.26 is the cheek's outboard face,
    1.87 metres out from the trunk. Lay the last twists along the paving joints.
    """
    m = Mesh()
    cover = bays.m_cover(m)
    g = bays.rng(f'piercing{seed}')
    for i in range(6):
        phase = i*1.58
        root = _join(seed,height,[-.08,-.37*hand,1.46+.41*math.cos(phase)])
        # Local z at the outer nose. Alternate fans grip three different treads.
        course = i//2
        lip = -.42*course+.126
        x = -.8*course+(i%2-.5)*.43
        bend = .48*math.sin(phase)
        path = _curve([root,
                       [x*.28,-.72*hand,.72+lip*.31],
                       [x*.68,-1.24*hand,.36+lip*.74],
                       [x,-1.73*hand,lip+.14],
                       [x-.16,-2.02*hand,lip-.14],
                       [x-.29+bend,-1.97*hand,lip-.64],
                       [x-.5+bend,-1.91*hand,-1.92+.13*math.sin(phase)],
                       [x-.8-.31*bend,-1.976*hand,-2.55],
                       [x-1.03+.6*bend,-1.946*hand,-2.99],
                       [x-1.15+bend,-2.13*hand,-3.332],
                       [x-1.39+bend,-(2.54+.29*math.sin(phase))*hand,-3.379],
                       [x-1.79,-(2.95+.44*math.cos(phase))*hand,-3.54]],34)
        t = np.linspace(0.,1.,len(path))
        r = g.uniform(.18,.33)*(1-.98*t)**.77
        path[:,0]+=.079*np.sin(24*t+phase)*np.sin(math.pi*t)
        path[:,1]+=hand*.071*np.sin(t*32+phase)*np.sin(math.pi*t)
        r[:3] *= [.28,.63,.87]
        _root(cover,_ease(path),r,7,phase,.94)
        green=bays.rng(f"rind-{seed}-{i}")
        for k in (7,13,19,25):
            _canopy(cover,green,path[k]-(0.,hand*r[k]*.61,0.),green.uniform(.21,.47))
        # A mat of epiphytes anchors the last forks in the damp crack.
        for k in (28,30):
            at=path[k].copy()
            at[2]=-3.378
            _canopy(cover,green,at,green.uniform(.19,.46))
        _ivy(m,green,path[17]-(0.,hand*r[17]*.87,0.),np.array([0.,-hand,0.]),.41,.69)
        # Fork into the next joint lower down, starting within the parent's core.
        j = 14+i
        base = path[j]
        dx = g.choice([-1.,1.])*.43
        arm = _curve([base,base+(dx,-.11*hand,-.16),
                      [base[0]+dx*1.6,-1.97*hand,-2.82],
                      [base[0]+dx*1.5,-2.07*hand,-3.357],
                      [base[0]+dx*1.16,-2.49*hand,-3.52]],15)
        _root(cover,arm,r[j]*np.linspace(.64,.052,len(arm)),6,phase,.61)
        # A thin feeder turns sideways and vanishes in a cheek joint.
        if i!=4:
            p=path[16]
            fork=_curve([p,p+(dx*.54,-hand*.073,-.27),
                         [p[0]+dx*.86,-1.91*hand,p[2]-.49],
                         [p[0]+dx*1.46,-1.886*hand,p[2]-.63],
                         [p[0]+dx*1.81,-1.76*hand,p[2]-.85]],10)
            _root(cover,fork,np.linspace(.046,.005,10),4,phase,.92)
    return m


def fall(seed=0,hand=1):
    """Roots clasp the wing coping and run down its wall, flattening at the paving."""
    g = bays.rng(f'wing-{seed}')
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(7):
        phase = i*2.4
        y = -(.72,1.07,1.63,3.37,3.61,4.24,5.65)[i]
        side = .16+.48*math.sin(phase)
        reach = g.uniform(1.03,3.22)
        bias = (.59,.72,.13,-.98,-.47,-.36,.18)[i]
        girth = (.39,.16,.12,.21,.34,.11,.17)[i]
        path = _curve([[.58,hand*y,4.16],[.35,hand*(y+.12),4.69],
                       [-.15,hand*(y-.08),4.73],[-.36,hand*(y-.23),4.36],
                       [-.26,hand*(y+side*.6),3.39+.28*side],[-.21,hand*(y+.42*bias),2.52+side*.54],
                       [-.22,hand*(y+bias*.71-side*.29),1.83],[-.21,hand*(y+bias),.87],
                       [-.31,hand*(y+bias),.31],[-.62,hand*(y+bias*.93),.012],
                       [-reach*.74,hand*(y+bias+side*.37),-.014],[-reach,hand*(y+bias+.3*side),-.13]],39)
        t = np.linspace(0,1,len(path))
        path[:,1]+=hand*.124*np.sin(t*26+phase)*np.sin(math.pi*t)
        path[:,0]+=.11*np.sin(t*18-phase)*np.sin(math.pi*t)
        _root(cover,path,girth*(1-.97*t)**.81,9 if i in (0,4) else 6,phase,g.uniform(.73,1.07))
        # Each last fork grips a different paving seam before it disappears.
        shoulder = path[25+i%4]
        y += bias
        split = hand*.58*math.cos(phase)
        foot = _curve([shoulder, shoulder+(-.11,split*.67,-.14),
                       [-.88,hand*y+split,-.001],
                       [-1.2,hand*y+split*1.27,-.019],
                       [-1.53,hand*y+split*1.1,-.115]],13)
        _root(cover,foot,np.linspace(.061,.005,len(foot)),5,phase,.92)
        for j in (7,16,27):
            _canopy(cover,g,path[j]-(girth*.52,0.,0.),g.uniform(.32,.73))
        ivy=bays.rng(f"wing-ivy-{seed}-{i}")
        for j in ivy.choice(np.arange(5,26),2,replace=False):
            at=path[j]-(girth*(1-t[j])*.87,0.,0.)
            _ivy(m,ivy,at,np.array([-1.,0.,0.]),ivy.uniform(.29,.64),ivy.uniform(.64,1.38))
        # Preserve the measured routing of the next limb.
        g.uniform(size=10)
    return m


def ties(seed=0, deep=.8, rise=.42, rows=8, hand=1, height=5.85):
    """Each fine strand leaves a measured station on the runner and rejoins stone."""
    m = Mesh()
    cover = bays.m_cover(m)
    g = bays.rng(f'ties{seed}')
    for i in range(6):
        parent = _heartwood(_runner(seed,i,deep,rise,rows,1.42,hand,height))
        for j in range(4):
            k = 10+j*8+int(g.integers(0,5))
            base = parent[k]
            tip = parent[min(k+int(g.integers(6,12)),len(parent)-2)]
            cross = hand*g.choice([-1,1])*g.uniform(.32,.87)
            # Rise gently over the parent before falling across the tread.
            # Give each fork a different reach, and turn down into the joint.
            reach = tip-base
            lip = base+reach*g.uniform(.36,.72)+[0.,cross*.73,g.uniform(.08,.34)]
            toe = tip+[.04,cross*.91,-.27]
            p = _curve([base,base+reach*.24+[0.,cross*.27,.14],lip,
                        tip+[.15,cross,.06],toe,toe+[.035,-.06*hand,-.63]],18)
            t = np.linspace(0.,1.,len(p))
            p[:,1]+=.074*np.sin(14*t+i)*np.sin(math.pi*t)
            p[1:-1]+=.27*(p[2:]+p[:-2]-2*p[1:-1])
            _root(cover,_ease(p),g.uniform(.052,.113)*(1.-t*.946),5,i+j,.93)
            if j == (i+1)%3:
                # Split low, as a seam opens between neighbouring treads.
                # Bury the little fork beside the same anchored toe.
                start = p[5]
                arm = _curve([start,p[7]+[.08,-cross*.18,-.08],
                              p[10]+[.12,-cross*.59,-.15],
                              p[13]+[-.08,-cross*.54,-.1],p[-1]],11)
                _root(cover,_ease(arm),np.linspace(.048,.005,11),4,i+.33,.98)
    return m


def fibres(seed=0,hand=1,height=5.85):
    """Fine tributaries over the bearing points of a root fan."""
    m=Mesh()
    cover=bays.m_cover(m)
    g=bays.rng(f"fibres-{seed}")
    for i in range(6):
        main=_heartwood(_runner(seed,i,.8,.42,8,1.42,hand,height))
        for k in range(5):
            j=5+7*k+int(g.integers(0,4))
            n=min(j+int(g.integers(7,13)),len(main)-1)
            t=np.linspace(0.,1.,n-j+1)
            # Fine roots cling lengthwise, spiral across the shoulder of
            # the older buttress and disappear back into the crotch.
            radius=_girth(i,np.arange(j,n+1)/(len(main)-1))
            angle=g.uniform(-2.,2.)+t*g.uniform(-3.3,3.3)+.28*np.sin(7*t+i)
            reach=(radius+g.uniform(.04,.16))*np.sin(t*math.pi)**.52
            path=main[j:n+1]+np.stack([.43*np.cos(angle),np.sin(angle),np.cos(angle)],1)*reach[:,None]
            path[1:-1]+=.23*(path[2:]+path[:-2]-2*path[1:-1])
            _root(cover,_ease(path),(1-t*.89)*g.uniform(.035,.082),5,i+j,.96)
            if k%2==0:
                _canopy(cover,g,path[2],g.uniform(.27,.63))
                _ivy(m,g,main[j],direction(-2.6*hand),g.uniform(.22,.57),g.uniform(.29,.63))
            else:
                fork=_curve([path[2],path[3]+(-.04,.08*hand,.06),
                             path[-3]+(-.05,.14*hand,.04),main[n]],8)
                _root(cover,_ease(fork),np.linspace(.033,.005,8),4,j,.91)
    return m


def suckers(seed=0,hand=1,height=5.85):
    """Cord roots trace the tops of the buttresses and carry hanging moss."""
    g=bays.rng(f'suckers-{seed}')
    m=Mesh()
    cover=bays.m_cover(m)
    for i in range(6):
        main=_heartwood(_runner(seed,i,.8,.42,8,1.42,hand,height))
        for k in range(4):
            j=3+k*8+int(g.integers(3))
            n=j+int(g.integers(8,13))
            t=np.linspace(0.,1.,17)
            a=g.uniform(-1.1,.54)+t*g.uniform(-2.43,2.24)+.34*np.sin(9*t+i)
            v=np.stack([.44*np.cos(a),np.sin(a)*hand,.89*np.cos(a)],1)
            p=_curve(main[j:n+1],len(t))
            reach=_girth(i,(j+t*(n-j))/(len(main)-1))
            p+=v*((reach*1.09+.073)*np.sin(math.pi*t)**.45)[:,None]
            p[1:-1]+=.25*(p[:-2]+p[2:]-2*p[1:-1])
            r=g.uniform(.025,.056)*(.96-.81*t+.11*np.sin(t*13))
            _root(cover,_ease(p),r,4,i+2*k,.63)
            for l in range(3,14,2):
                d=unit(p[l+1]-p[l-1])*g.uniform(.07,.17)
                at=p[l]+v[l]*r[l]*.72
                out=unit(v[l]+[0.,-.43*hand,.0])
                down=np.array([-.04,-.096*hand,-g.uniform(.11,.33)])+.064*out
                cliff.card(cover,at-d,at+d,down,'beard' if l%4==1 else 'moss',
                           bow=.042,N=out,col=g.uniform(.97,1.49))
            if k<3:
                _ivy(m,g,p[7],direction(-2.17*hand),g.uniform(.21,.38),g.uniform(.19,.43))
    return m


def sprigs(seed=0,height=5.85):
    """Crooked lateral limbs with hanging locks and smaller twig forks."""
    g = bays.rng(f'snag{seed}')
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(7):
        t = np.linspace(0,1,18)
        hand = -1 if i<3 else 1
        x = .22 + g.uniform(-1.97,1.65)*t**2 + .13*np.sin(11*t)
        y = hand*(.21+t*g.uniform(1.38,2.61)+.14*np.sin(9*t))
        z = height*(.36+i*.016+.35*t+.21*np.sin(t*2.74)) + .13*np.sin(t*14+i)
        path = np.stack((x,y,z),axis=1)
        start = _join(seed,height,path[0])
        path[:5] += (start-path[0])*np.linspace(1.,0.,5)[:,None]
        _root(cover,_ease(path),g.uniform(.12,.24)*(1-.96*t),7,1.6*i,.82)
        for j in (7,10,13,16):
            d = direction(g.uniform(-2.,2.))
            p = path[j]
            tip = p+d*g.uniform(.35,.77)+(0,0,.63)
            limb = _curve([p,p+.27*d+(0,0,.13),tip],5)
            _root(cover,limb,np.linspace(.105*(1.-j/17.),.004,5),4,i,.76)
            span = d*g.uniform(.12,.41)
            cliff.card(cover,p-span,p+span,d*.18+(0.,0.,-g.uniform(.42,1.61)),
                       'beard',bow=.09,N=unit(d+(0,0,.37)))
            _canopy(cover,g,tip,.73)
    return m


def dress(P, Z):
    for i, hand in enumerate((1,-1)):
        a = 0 if hand==1 else math.pi
        x,y = 13.51*hand,1.61
        height = (5.85,4.69)[i]
        P.put(f"AyStormCrown{i}",lambda: crown(i,height=height),x,y,Z+3.36,a)
        P.put(f"AySiltPocket{i}",lambda: drift(i,hand,height),x,y,Z+3.36,a)
        P.put(f"AyRootFibres{i}",lambda: fibres(i,hand,height),x,y,Z+3.36,a)
        P.put(f"AyRootArms{i}",lambda: sprigs(i,height=height),x,y,Z+3.36,a)
        P.put(f"AySuckers{i}",lambda: suckers(i,hand,height),x,y,Z+3.36,a)
        P.put(f"AyRootTies{i}",lambda: ties(i,hand=hand,height=height),x,y,Z+3.36,a)
        P.put(f"AyRootFan{i}",lambda: runners(i,hand=hand,height=height),x,y,Z+3.36,a)
        P.put(f"AyHangingFan{i}",lambda: skirt(i,hand,height=height),x,y,Z+3.36,a)
        P.put(f"AyWingRoots{i}",lambda: fall(i,hand),15.1*hand,0,Z,a)
        # The roots grip the wall. Live plants in the washed-out joints
        # are chosen by the intake from its measured stock.
        g=bays.rng(f"joint-{i}")
        for j in range(8):
            for k in range(3):
                h=g.uniform(.5,.98)
                at=[hand*(7.5+.8*j+.041),.42+k*.66+g.uniform(-.14,.14),Z+.42*j]
                P.plants.append(dict(id=f"steps-{i}-{j}-{k}",kind="fern",at=at,
                    tall=h,wide=h*1.74,fixture="joint",
                    why="The broken seat riser catches earth and water from the buttress."))
        for j in range(8):
            h=g.uniform(.75,1.64)
            P.plants.append(dict(id=f"wing-{i}-{j}",kind="leafy",
                at=[hand*(14.33-g.uniform(0,.73)),-.4-.82*j,Z],tall=h,wide=h*1.26,
                fixture="joint",why="A split between the wall footing and the paving collects silt."))
