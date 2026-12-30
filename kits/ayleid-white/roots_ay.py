"""Roots stranded in radially stepped stone. +X climbs, the first riser starts at r0.

Use patina on the seats before caching the wedge. The broken crowns and
their hanging roots can be placed separately at a cut end or a lost stair.
"""
import math

import numpy as np

import bays
from stock import FOLIAGE, LEAF, leaf, FLOOD, PAVE, TRIM, SILT, BARK, unit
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
        growth = spread*(d*(.16+.115*i) + (0., 0., .89-.106*i))
        tip = at + growth
        cliff.card(cover, tip-half, tip+half, -growth, ('fern', 'fern2')[i % 2],
                   col=g.uniform(.82, 1.21), bow=spread*.18, N=unit(d*.51+(0, 0, 1.)))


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


def _wash(cover, g, foot, side, d, length, height):
    """Layer small moss islands along the joint, each returning onto the paving."""
    for i in range(5):
        u=g.uniform(-.41,.41)
        r=min(length*.27,height)*g.uniform(.32,.88)
        centre=foot+side*u*length-d*g.uniform(.016,.069)
        lift=height*(1.-abs(u))*g.uniform(.16,.79)
        top=centre+(0.,0.,lift)-d*g.uniform(.014,.042)
        width=side*r
        cliff.card(cover,top-width,top+width,centre-top,'moss',
                   col=g.uniform(.85,1.49),bow=r*.18,N=unit(-d+(0.,0.,.6)))
        spread=-d*r*g.uniform(.67,1.76)+(0.,0.,.009)
        cliff.card(cover,centre-width,centre+width,spread,'moss',
                   col=g.uniform(.65,1.12),N=(0.,0.,1.))


def patina(m, seed=0, rows=10, r0=7.5, deep=.8, rise=.42, span=math.pi/12):
    """Grow from each separate joint. Omit the lost blocks and their missing treads."""
    g = bays.rng(f"tide-{seed}")
    present = [[] for _ in range(rows)]
    for p, *_ in m.parts.get(TRIM, [])+m.parts.get(FLOOD, []):
        low, high = p[..., 2].min(), p[..., 2].max()
        if abs(high-low-rise*.78) < .001:
            angles = np.arctan2(p[..., 1], p[..., 0])
            present[round(low/rise)].append((angles.min(), angles.max()))
    cover = bays.m_cover(m)
    # Lay the shed leaves on the actual sloping treads. Keep the leaf
    # folded down its midrib and let one edge disappear into the grit.
    beds = np.concatenate([p for p,*_ in m.parts[FLOOD]])
    side1,side2 = beds[:,1]-beds[:,0],beds[:,2]-beds[:,0]
    normal = np.cross(side1,side2)
    beds = beds[normal[:,2]>.003]
    for i in range(rows):
        r, z = r0+i*deep, i*rise
        for lo, hi in present[i]:
            threaded = g.random()<.64
            for a in [lo, g.uniform(lo,hi)] if threaded else [g.uniform(lo,hi)]:

                if g.random()<.10:
                    continue
                d, side = direction(a), direction(a+math.pi/2)
                foot = d*(r+.024)+(0.,0.,z-.016 if i else .024)
                _wash(cover,g,foot,side,d,g.uniform(.16,.98),g.uniform(.071,.32))
                if g.random()<.34:
                    lip = foot+(0.,0.,rise-.023)-.041*d
                    width = side*g.uniform(.032,.073)
                    cliff.card(cover,lip-width,lip+width,d*.03+(0.,0.,-g.uniform(.09,.37)),
                               'beard',col=g.uniform(.62,.95),N=unit(-d+(0,0,.35)))
            if g.random()<.21:
                # Pendant locks attached by their tops to the chipped projecting lip.
                d,side = direction(lo),direction(lo+math.pi/2)
                p = d*(r+.053)+(0.,0.,z+rise-.056)
                w = side*g.uniform(.047,.17)
                cliff.card(cover,p-w,p+w,-d*.117+(0.,0.,-.32),'beard',bow=.041,
                           N=unit(-d+(0,0,.31)))
        # Copper-coloured shed leaves collect in back eddies, well below foot height.
        sector = g.uniform(-.36, .36)*span
        row=beds[abs(beds[:,:,2].mean(1)-z-rise)<.058]
        if not len(row):
            continue
        for _ in range(int(g.integers(5, 12))):
            a = sector+g.uniform(-.031,.031)
            target=direction(a)*(r+deep*g.uniform(.43,.92))
            delta=row.mean(1)[:,:2]-target[:2]
            triangle=row[np.argmin(np.sum(delta*delta,axis=1))]
            at=g.dirichlet([2.,2.,2.])@triangle
            u,v=triangle[1:]-triangle[0]
            n=unit(np.cross(u,v))
            turn=g.uniform(0,math.tau)
            half=unit(np.cross(n,direction(turn)))*g.uniform(.05,.118)
            across=np.cross(n,half)*g.uniform(.32,.51)
            colour=np.array([.31,.135,.052])*g.uniform(.51,1.34)
            tip,tail=at+half+n*.007,at-half+n*.003
            mid=at+n*.008
            for sign,tint in [(1.,.82),(-1.,1.13)]:
                edge=at+sign*across+n*.002
                corners=[edge,tail,mid,tip]
                m.quad(PAVE,*(corners if sign>0 else corners[::-1]),col=colour*tint)
    return m


def _bark(cover, path, radii, sides, phase, tone):
    """Transport a corrugated skin along the root without flipping its grain at a bend.
    U follows the sapwood, V runs around the stem. The ridges meet across the seam even on an odd-sided twig.
    """
    m = cover.m
    t = np.linspace(0,1,len(path))
    steps = np.gradient(path,axis=0)
    tangent = unit(steps)
    guide = np.eye(3)[np.argmin(abs(tangent[0]))]
    frames = []
    for axis in tangent:
        guide = unit(guide-axis*(axis@guide))
        frames.append(guide)
    across = np.asarray(frames)
    out = np.cross(tangent,across)
    sides = 12 if sides==9 else 10 if sides==8 else sides
    arcs = np.arange(sides+1)
    curve = phase+.62*np.sin(t*4+phase)+1.15*t
    a = math.tau*arcs[None,:]/sides+curve[:,None]
    normal = across[:,None]*np.cos(a[...,None])+out[:,None]*np.sin(a[...,None])
    ring = np.asarray(radii)*(.97+.049*np.cos(15*t+phase)+.024*np.sin(37*t))
    grain = (.934+.063*np.cos(arcs*math.tau*(sides//2)/sides)) * (1.+.083*np.sin(3*a-.86*curve[:,None]))
    P = path[:,None]+normal*(ring[:,None]*grain)[...,None]
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    P[:,-1]=P[:,0]
    v = phase+.083*np.sin(t[:,None]*5.1+phase)+arcs[None,:]/sides
    u = (phase+length[:,None]+.014*np.sin(a*4))/2.4
    uv = np.stack((u,v),axis=2)
    shade = tone*grain**1.35*(1.09+.19*np.cos(7*a+t[:,None]*12))
    lichen=np.clip(np.cos(phase+t[:,None]*21+a)+.44*np.sin(3*a)-.45,0.,1.)
    c = shade[...,None]*([1.05,.98,.91]+lichen[...,None]*[-.19,.23,-.32])
    m.grid(BARK,P,uv,c,True)
    for j in (0,-1):
        ring = P[j,:-1]
        uv = np.stack([.31+.052*np.cos(a[j,:-1]), .5+.052*np.sin(a[j,:-1])],axis=1)
        if j==0:
            ring,uv = ring[::-1],uv[::-1]
        m.poly(BARK,ring,uv,tone*.5)


def crown(seed=0, radius=.67, height=5.85, *, _lines=None):
    """The surviving fork of a torn root stock. Each buttress wraps into one of two limbs."""
    g = bays.rng(f"break-{seed}")
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(7):
        t = np.linspace(0., 1., 20)
        a = i*math.tau/7
        fork = 1 if i<4 else -1
        h = height*g.uniform(.78,1.02)
        theta = a + t*1.66 + .30*np.sin(t*7.2+a)
        ring = radius*(.41 + 1.46*(1-t)**7 + .073*np.cos(17*t+i))
        x = ring*np.cos(theta) + .75*t**2 + .22*np.sin(5*t)
        y = ring*np.sin(theta) + fork*1.31*t**3 + .14*np.sin(8*t)
        z = h*t-.42
        path = np.stack([x,y,z],axis=1)
        rr = radius*np.interp(t,[0.,.12,.32,.6,.82,.95,1.],[.53,.49,.42,.39,.31,.26,.17])
        tone = g.uniform(.61,1.02)
        if _lines is not None:
            _lines.append(path)
            g.uniform(.6,1.96,3)
            continue
        _bark(cover,path,rr,9,i*.49,tone)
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
    run = rows*deep
    parent = _join(seed,height,[-.24,hand*.25*math.cos(phase),1.17+.27*math.sin(phase)])
    way = [parent, [-.31, hand*.27*math.cos(phase), .46]]
    for j in range(1,rows):
        u = j/rows
        across = width*(2*i/5-1)*(.21+.47*u)+.34*math.sin(7*u+phase)
        y = hand*across
        # A tread's nose is half a seat depth ahead of its centre.
        x = -j*deep+.39+.051*math.sin(phase+j*.84)
        z = (1-j)*rise+.174*(1-u)+.047*math.cos(phase+1.62*j)+.055
        way.append([x,y,z])
        way.append([x-.217,y+.043*math.cos(j+phase),z-.105])
    # Pass the final lip and spread along the inscribed sill.
    way.extend([[-run+.42,way[-1][1]*.96,-(rows-1)*rise+.057],
                [-run+.26,way[-1][1]*.92,-rows*rise+.19],
                [-run+.17,way[-1][1]*.90,-rows*rise-.15]])
    p=_curve(way,45)
    # Break the even fan into two buttresses and a thinner inner knot.
    t=np.linspace(0.,1.,len(p))
    p[:,1]+=hand*(.174*np.sin(13*t+phase)+.26*math.cos(phase)*np.sin(t*6))*np.sin(math.pi*t)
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
        _rosette(cover,g,at,g.uniform(.48,.95))
    return m


def runners(seed=0, deep=.8, rise=.42, rows=8, width=1.42, thickness=.28, hand=1, height=5.85):
    g = bays.rng(f"fall-{seed}")
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(6):
        path = _runner(seed,i,deep,rise,rows,width,hand,height)
        phase = i*2.4+.3*seed
        t = np.linspace(0,1,len(path))
        r = thickness*g.uniform(.84,1.26)*(1-.97*t)**.84
        _bark(cover,path,r,7,phase,g.uniform(.81,1.14))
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
                       [x-.8-bend,-1.976*hand,-2.55],
                       [x-1.03+bend,-1.946*hand,-2.99],
                       [x-1.15+bend,-2.13*hand,-3.332],
                       [x-1.39+bend,-(2.54+.29*math.sin(phase))*hand,-3.379],
                       [x-1.79,-(2.95+.44*math.cos(phase))*hand,-3.54]],34)
        t = np.linspace(0.,1.,len(path))
        r = g.uniform(.22,.32)*(1-.98*t)**.87
        _bark(cover,path,r,7,phase,.94)
        green=bays.rng(f"rind-{seed}-{i}")
        for k in (7,13,19,25):
            _rosette(cover,green,path[k]-(0.,hand*r[k]*.61,0.),green.uniform(.21,.47))
        # A mat of epiphytes anchors the last forks in the damp crack.
        for k in (28,30):
            at=path[k].copy()
            at[2]=-3.378
            _rosette(cover,green,at,green.uniform(.19,.46))
        _ivy(m,green,path[17]-(0.,hand*r[17]*.87,0.),np.array([0.,-hand,0.]),.41,.69)
        # Fork into the next joint lower down, starting within the parent's core.
        j = 14+i
        base = path[j]
        dx = g.choice([-1.,1.])*.43
        arm = _curve([base,base+(dx,-.11*hand,-.16),
                      [base[0]+dx*1.6,-1.97*hand,-2.82],
                      [base[0]+dx*1.5,-2.07*hand,-3.357],
                      [base[0]+dx*1.16,-2.49*hand,-3.52]],15)
        _bark(cover,arm,r[j]*np.linspace(.64,.052,len(arm)),6,phase,.61)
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
        _bark(cover,path,girth*(1-.97*t)**.81,8 if i in (0,4) else 6,phase,g.uniform(.73,1.07))
        # Each last fork grips a different paving seam before it disappears.
        shoulder = path[25+i%4]
        y += bias
        split = hand*.58*math.cos(phase)
        foot = _curve([shoulder, shoulder+(-.11,split*.67,-.14),
                       [-.88,hand*y+split,-.001],
                       [-1.2,hand*y+split*1.27,-.019],
                       [-1.53,hand*y+split*1.1,-.115]],13)
        _bark(cover,foot,np.linspace(.061,.005,len(foot)),6,phase,.92)
        for j in (7,16,27):
            _rosette(cover,g,path[j]-(girth*.52,0.,0.),g.uniform(.32,.73))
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
        parent = _runner(seed,i,deep,rise,rows,1.42,hand,height)
        for j in range(3):
            k = 7+j*11+i%4
            base = parent[k]
            tip = parent[min(k+9,len(parent)-1)]
            cross = hand*g.choice([-.42,.42])
            p = _curve([base,base+(-.24,cross*.56,.025),
                        (base+tip)*.5+(.08,cross,.045),
                        tip+(.31,cross*.74,.09),
                        tip+(.17,cross*.24,-.76)],19)
            _bark(cover,p,g.uniform(.052,.107)*np.linspace(1.,.059,len(p)),5,i+j,.88)
    return m


def fibres(seed=0,hand=1,height=5.85):
    """Fine tributaries over the bearing points of a root fan."""
    m=Mesh()
    cover=bays.m_cover(m)
    g=bays.rng(f"fibres-{seed}")
    for i in range(6):
        main=_runner(seed,i,.8,.42,8,1.42,hand,height)
        for j in (6,15,26,32):
            n=min(j+9,44)
            t=np.linspace(0.,1.,n-j+1)
            side=g.choice([-1,1])
            delta=side*g.uniform(.19,.47)*np.sin(t*math.pi)
            path=main[j:n+1]+np.stack([.034*np.sin(7*t),delta,.09*np.sin(t*5)],1)
            path[-1]=main[n]
            _bark(cover,path,(1-t*.87)*g.uniform(.036,.074),5,i+j,.96)
            # The fern takes root at the crotch, not on a detached card.
            if g.random()<.78:
                _rosette(cover,g,path[2],g.uniform(.27,.63))
            _ivy(m,g,main[j],direction(-2.6*hand),g.uniform(.22,.57),g.uniform(.29,.63))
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
        _bark(cover,path,g.uniform(.12,.24)*(1-.96*t),8,1.6*i,.82)
        for j in (7,10,13,16):
            d = direction(g.uniform(-2.,2.))
            p = path[j]
            tip = p+d*g.uniform(.35,.77)+(0,0,.63)
            limb = _curve([p,p+.27*d+(0,0,.13),tip],5)
            _bark(cover,limb,np.linspace(.105*(1.-j/17.),.004,5),5,i,.76)
            span = d*g.uniform(.12,.41)
            cliff.card(cover,p-span,p+span,d*.18+(0.,0.,-g.uniform(.42,1.61)),
                       'beard',bow=.09,N=unit(d+(0,0,.37)))
            _rosette(cover,g,tip,.73)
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
