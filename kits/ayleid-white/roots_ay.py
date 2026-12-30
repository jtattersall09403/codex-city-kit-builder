"""Roots stranded in radially stepped stone. +X climbs, the first riser starts at r0.

Use patina on the seats before caching the wedge. The broken crowns and
their hanging roots can be placed separately at a cut end or a lost stair.
"""
import math

import numpy as np

import bays
from stock import PAVE, TRIM, WHITE, W, unit
from lite import cliff
from lite.mesh import Mesh


def direction(a):
    return np.array([math.cos(a), math.sin(a), 0.])


def _rosette(cover, g, at, scale):
    """A spray from a joint. Bend the outer fronds down past the lip."""
    for i in range(6):
        a = i*2.4 + g.uniform(-.31, .31)
        spread = scale*g.uniform(.7, 1.12)
        d = direction(a)
        half = direction(a + math.pi/2)*spread*.38
        growth = spread*(d*(.16+.115*i) + (0., 0., .89-.106*i))
        tip = at + growth
        cliff.card(cover, tip-half, tip+half, -growth, ('fern', 'fern2')[i % 2],
                   col=g.uniform(.82, 1.21), bow=spread*.18, N=unit(d*.51+(0, 0, 1.)))


def _wash(cover, g, foot, side, d, length, height):
    """One side of a weeping joint. Split the edge into unequal tongues."""
    from sheets.cliff import CELL, ROWS
    t = np.array([0.,.19,.42,.64,.82,1.])
    p,q = ROWS["cells"]
    k = CELL.index("moss")
    edge = g.uniform(.17,1.06,6)*height
    edge[[0,-1]] *= g.uniform(.02,.45)
    edge[g.integers(1,5)] *= .08
    lip = foot+side*(t[:,None]-.5)*length
    lip -= d*g.uniform(0.,.045,(6,1))
    top = lip+(0.,0.,1.)*edge[:,None]-d*edge[:,None]*.23 + side*g.uniform(-.09,.09)
    v = np.stack(np.meshgrid((k+.09+t*.79)/8,1-np.array([p+.01,q-.01])),axis=2)
    cover.grid('cover',np.stack((top,lip)),v,np.array([.85,.45])[:,None]*np.ones((2,6)),True,back=True)
    reach = edge*g.uniform(.22,.81,6)
    toe = lip-d*reach[:,None]+(0.,0.,.009)
    cover.grid('cover',np.stack((lip,toe)),v,np.array([.59,.87])[:,None]*np.ones((2,6)),True)


def patina(m, seed=0, rows=10, r0=7.5, deep=.8, rise=.42, span=math.pi/12):
    """Grow from each separate joint. Omit the lost blocks and their missing treads."""
    g = bays.rng(f"tide-{seed}")
    present = [[] for _ in range(rows)]
    for p, *_ in m.parts.get(TRIM, ()):
        low, high = p[..., 2].min(), p[..., 2].max()
        if abs(high-low-rise*.78) < .001:
            angles = np.arctan2(p[..., 1], p[..., 0])
            present[round(low/rise)].append((angles.min(), angles.max()))
    cover = bays.m_cover(m)
    for i in range(rows):
        r, z = r0+i*deep, i*rise
        for lo, hi in present[i]:
            threaded = g.random()<.64
            for a in [lo, g.uniform(lo,hi)] if threaded else [g.uniform(lo,hi)]:

                if g.random()<.10:
                    continue
                d, side = direction(a), direction(a+math.pi/2)
                foot = d*(r+.024)+(0.,0.,z-.016 if i else .024)
                _wash(cover,g,foot,side,d,g.uniform(.16,.98),g.uniform(.09,.45))
                if g.random()<.34:
                    lip = foot+(0.,0.,rise-.023)-.041*d
                    width = side*g.uniform(.035,.12)
                    cliff.card(cover,lip-width,lip+width,d*.03+(0.,0.,-g.uniform(.09,.37)),
                               'beard',col=g.uniform(.62,.95),N=unit(-d+(0,0,.35)))
            if g.random()<.21:
                _rosette(cover, g, direction(lo)*(r-.071)+(0.,0.,z-.048), g.uniform(.22,.58))
        # Copper-coloured shed leaves collect in back eddies, well below foot height.
        sector = g.uniform(-.36, .36)*span
        for _ in range(int(g.integers(11, 24))):
            a = sector+g.uniform(-.031,.031)
            if not any(lo<a<hi for lo, hi in present[i]):
                continue
            at = direction(a)*(r+deep*g.uniform(.43,.95))
            at[2] = z+rise+g.uniform(-.022, -.006)
            turn = g.uniform(0., 2*math.pi)
            half = direction(turn)*g.uniform(.023, .095)
            across = direction(turn+math.pi/2)*np.linalg.norm(half)*.42
            colour = np.array([.31,.135,.052])*g.uniform(.4,1.4)
            mid = at+(0,0,.008)
            end = at+half+(0,0,.012)
            m.quad(PAVE,at-half,at-across,mid+half*.34,at+across,col=colour)
            m.tris(PAVE,[at-across,end,at+across],[(0.,.01),(.021,.021),(0.,.03)],colour*.74)
    return m


def _bark(cover, path, radii, sides, phase, tone):
    """Transport a corrugated skin along the root without flipping its grain at a bend.
    U follows the sapwood, V folds in the hollow between each pair of ridges.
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
    sides = 14 if sides==9 else 12 if sides==8 else sides
    arcs = np.arange(sides+1)
    curve = phase+.62*np.sin(t*4+phase)+1.15*t
    a = math.tau*arcs[None,:]/sides+curve[:,None]
    normal = across[:,None]*np.cos(a[...,None])+out[:,None]*np.sin(a[...,None])
    ring = np.asarray(radii)*(.97+.061*np.cos(15*t+phase)+.041*np.sin(37*t))
    grain = (.81+.17*np.cos(arcs*math.pi)) * (1.+.083*np.sin(3*a-.86*curve[:,None]))
    P = path[:,None]+normal*(ring[:,None]*grain)[...,None]
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    row = 'beam0' if math.sin(phase)<0 else 'beam1'
    v = W.v(row,.06+.88*(arcs%2))
    u = (phase+length[:,None]+.032*np.sin(a*4))/W.metres
    uv = np.stack(np.broadcast_arrays(u,v),axis=2)
    shade = tone*grain**2.22*(.91+.15*np.cos(7*a+t[:,None]*12))
    c = shade[...,None]*np.array([.87,.97,1.])*(1+.13*np.sin(t[:,None]*18+a))[...,None]
    m.grid(W.mat,P,uv,c,True)
    for j in (0,-1):
        ring = P[j,:-1]
        uv = np.stack([.31+.052*np.cos(a[j,:-1]), W.v('end',.5+.42*np.sin(a[j,:-1]))],axis=1)
        if j==0:
            ring,uv = ring[::-1],uv[::-1]
        m.poly(W.mat,ring,uv,tone*.5)


def crown(seed=0, radius=.67, height=5.85):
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
        _bark(cover,path,rr,9,i*.49,g.uniform(.61,1.02))
        for j in (7,13,16):
            d,side = direction(theta[j]), direction(theta[j]+math.pi/2)
            p = path[j]+d*rr[j]*.78
            cliff.card(cover,p-side*.22,p+side*.22,d*.31+(0.,0.,-g.uniform(.6,1.96)),
                       'beard',bow=.14,N=unit(d+(0.,0.,.51)))
    m.solid((0., 0., height*.22), (radius*1.66, radius*1.66, height*.61))
    return m


def runners(seed=0, deep=.8, rise=.42, rows=8, width=1.42, thickness=.236):
    """Sinusoidal toe roots interlace at different frequencies and split at a broken edge."""
    g = bays.rng(f"fall-{seed}")
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(6):
        t = np.linspace(0,1,25)
        phase = 2.4*i+.3*seed
        x = -t*rows*deep*.953 + .097*np.sin(14*t+phase)*t
        y = width*(2*i/5-1)*(.065+.64*t) + .33*np.sin(11*t+phase)*np.sin(t*math.pi)+.063*np.sin(19*t+i*2)
        z = -t*rows*rise+.126+1.84*(1-t)**13+.105*np.cos(phase+12*t)
        z += .21*np.sin(math.pi*t)**2*(i in (1,4))-.44*t**11
        # Rise to the shoulder of each worn step, then bed down in its mortar line.
        corner = t*rows%1
        z += .34*rise*np.cos((corner-.44)*math.tau)
        path = np.stack([x,y,z], axis=1)
        r = thickness*g.uniform(.86,1.32)*(1-.95*t)**1.21
        _bark(cover,path,r,8,phase,g.uniform(.62,.95))
        j = 6+2*(i%3)
        arm = path[j:j+9].copy()
        arm[:,1] += np.sin(np.linspace(0,2,9))*g.choice([-1,1])*g.uniform(.41,.84)
        arm[:,2] -= np.linspace(.0,1.06,9)
        cliff.tube(cover,arm,r[j]*np.linspace(.62,.06,9),5,.58)
    return m


def skirt(seed=0, hand=1):
    """Buttresses hang from the cut end, spanning the void left by washed-away earth."""
    m = Mesh()
    cover = bays.m_cover(m)
    g = bays.rng(f'piercing{seed}')
    for i in range(7):
        t = np.linspace(0,1,23)
        phase = i*1.58
        x = -(1.62+i*.44)*t + .25*np.sin(t*10+phase)*t
        y = hand*(.18*np.cos(phase)*(1-t)-t*(2.2+.43*(6-i))+.31*t*np.sin(12*t+phase))
        z = (1-t)*(5.31+.4*np.sin(phase))-3.62+.21*np.sin(t*9+phase)
        z += .26*np.sin(t*math.pi)**2*(i%3==0)-.44*np.sin(t*math.pi)
        path = np.stack([x,y,z],axis=1)
        r = g.uniform(.15,.29)*(1-.92*t)**1.14
        _bark(cover,path,r,8,phase,.86)
        # Aerial strands drape from the arch to the floor.
        j = 7+i
        start = path[j]
        fall = np.linspace(0,1,9)
        strand = np.stack([.19*np.sin(fall*5), .08*np.sin(fall*8),(-3.44-start[2])*fall],axis=1)
        cliff.tube(cover,strand+start,np.linspace(.07,.014,9),4,.55)
    return m


def fringe(seed=0, deep=.8, rise=.42, rows=8, width=1.78):
    """Ferns spill out of the wet joints and the cracks between the roots."""
    g = bays.rng(f"fringe-{seed}")
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(rows):
        for j in range(7):
            p = np.array([-i*deep+g.uniform(-.25,.31), width*(1-i*.057)*(j/3-1)+g.uniform(-.25,.25),
                          -i*rise-.034])
            scale = g.uniform(.41,.52 if i in (0,rows-1) else 1.68)
            if i >= 4 and j in (0,1,5,6):
                scale *= .45
                p[1] *= .76
            _rosette(cover,g,p,scale)
            if i in (0,rows-1) or j%2:
                continue
            for k in range(5):
                d = direction(2.4*k+j)
                ax = direction(2.4*k+j+math.pi/2)
                tip = p+scale*(d*.73+(0.,0.,.37))
                w = ax*.37*scale
                cliff.card(cover,tip-w,tip+w,p-tip,'fern2',bow=.28*scale,
                           col=g.uniform(.94,1.23),N=unit(d*.44+(0.,0.,1.)))
    return m


def fall(seed=0,hand=1):
    """Roots down the wing revetment, curling along the pavement towards the stage."""
    g = bays.rng(f'wing-{seed}')
    m = Mesh()
    cover = bays.m_cover(m)
    for i in range(8):
        phase = i*2.4
        t = np.linspace(0,1,20)
        x = .49-.89*np.sin(2.64*t)-.21*np.sin(9*t+phase) - t**6*g.uniform(1.1,4.47)
        y = -hand*(.49+.71*i+.26*np.sin(12*t+phase)+.25*np.sin(6*t+phase))
        z = np.interp(t,[0.,.14,.36,.65,.76,.91,1.],[4.20,4.86,3.98,1.26,.24,.09,-.12])
        z += np.sin(t*18+phase)*.11
        path = np.stack([x,y,z],axis=1)
        _bark(cover,path,.26*(1-.88*t),8,phase,g.uniform(.73,1.07))
        for j in (4,9,12,14):
            p = path[j]-(.12,0,0)
            w = np.array([0.,g.uniform(.21,.51),0.])
            cliff.card(cover,p-w,p+w,(-.16,0.,-g.uniform(.63,1.44)),'beard',
                       bow=.17,N=unit((-1.,0.,.5)))
    return m


def bank(seed=0, hand=1):
    """Dense fronds at the masonry breaks along the foot of the returned wall."""
    m = Mesh()
    cover = bays.m_cover(m)
    g = bays.rng(f'bank-{seed}')
    for i in range(10):
        for j in range(5):
            p = np.array([-g.uniform(.21,1.53+.54*j),-hand*(i*.55+g.uniform(.03,.48)),-.06])
            _rosette(cover,g,p,g.uniform(.47,1.76 if i in (2,3,4,6) else 1.13))
        p = np.array([-.23,-hand*(i*.55+g.uniform(.03,.48)),4.49])
        _rosette(cover,g,p,g.uniform(.69,1.43))
    return m


def _leaf(m, g, at, length, turn, rake):
    """A waxy spear with a sunken vein and occasional splits in the blade."""
    d = direction(turn)
    side = direction(turn+math.pi/2)
    t = np.array([0.,.17,.39,.56,.70,.87,1.])
    rise = rake*t + .31*np.sin(math.pi*t)
    ctr = at + length*(d*(t[:,None]**1.42) + side*.085*np.sin(t[:,None]*5)
                       + (0.,0.,1.)*rise[:,None])
    half = length*g.uniform(.13,.23)*np.array([.031,.18,.82,1.,.96,.63,.013])
    z = unit((0.,0.,1.)-d*rake)
    x = np.array([-1.,-.07,0.,.07,1.])
    camber = np.array([.22,.06,-.03,.06,.32])
    P = ctr[:,None]+half[:,None,None]*(x[:,None]*side+camber[:,None]*z)
    if g.random()<.62:
        j = g.integers(2,6)
        P[j,0] = P[j,0]*.32 + P[j,1]*.68
    P[:,4] += .056*z*np.sin(t[:,None]*10)
    c = np.array([.065,.188,.024])*g.uniform(.55,1.06)
    c = c*np.array([.45,.81,1.,.74,.52])[None,:,None]*(.56+np.sin(t[:,None,None]*2.))
    c[:,2] *= [3.1,1.72,1.45]
    uv = np.stack(np.meshgrid(.28+.073*x,t*.31),axis=2)
    m.grid(WHITE,P,uv,c,True,back=True)
    m.grid(WHITE,P,uv,c*.67,True)


def broadleaf(seed=0,hand=1):
    """Low, wet fans fringe the inscribed ring and climb the skirt."""
    m = Mesh()
    g = bays.rng(f'shield{seed}')
    for j in range(5):
        x = 7.37+.67*j
        y = 1.46+.62*math.sin(5*j+.46)
        z = max(0,math.ceil((math.hypot(x,y)-7.5)/.8))*.42
        at = np.array([x-13.51,hand*(y-1.61),z-3.39])
        for i in range(10):
            length = g.uniform(.44,1.21) if j else g.uniform(.48,.88)
            _leaf(m,g,at,length,2.4*i+j,g.uniform(.13,.98))
    return m


def ties(seed=0, deep=.8, rise=.42, rows=8):
    """Narrow feeder roots double back from the main branches into the joints."""
    m = Mesh()
    cover = bays.m_cover(m)
    g = bays.rng(f'ties{seed}')
    for i in range(16):
        k = i%6
        phase = k*2.4+.3*seed
        t = np.linspace(.16+.037*i,.46+.035*i,16)
        x = -t*rows*deep*.953+.097*np.sin(14*t+phase)*t
        y = 1.42*(2*k/5-1)*(.065+.64*t)+.33*np.sin(11*t+phase)*np.sin(t*math.pi)+.063*np.sin(19*t+k*2)
        z = -t*rows*rise+.126+1.84*(1-t)**13+.105*np.cos(phase+12*t)
        z += .21*np.sin(math.pi*t)**2*(k in (1,4))-.44*t**11
        z += .34*rise*np.cos((t*rows%1-.44)*math.tau)
        u = np.linspace(0,1,len(t))
        y += g.choice([-1,1])*(g.uniform(.47,1.12)*np.sin(4*u)+.16*np.sin(u*11))
        z += g.uniform(.087,.38)*np.sin(u*5)-.38*u**4
        path = np.stack((x,y,z),axis=1)
        _bark(cover,path,g.uniform(.046,.11)*(1-.93*u),7,phase,.94)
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
        _bark(cover,path,g.uniform(.12,.24)*(1-.96*t),8,1.6*i,.82)
        for j in (8,11,14,17):
            d = direction(g.uniform(-2.,2.))
            p = path[j]
            tip = p+d*g.uniform(.35,.77)+(0,0,.63)
            _bark(cover,np.stack((p,p+.41*d+(0,0,.038),tip)),[.069,.047,.014],5,i,.76)
            span = d*g.uniform(.12,.41)
            cliff.card(cover,p-span,p+span,d*.18+(0.,0.,-g.uniform(.42,1.61)),
                       'beard',bow=.09,N=unit(d+(0,0,.37)))
            _rosette(cover,g,tip,.73)
    return m


def dress(P, Z):
    for i, hand in enumerate((1,-1)):
        a = 0 if hand==1 else math.pi
        x,y = 13.51*hand,1.61
        P.put(f"AyStormCrown{i}",lambda: crown(i,height=(5.85,4.69)[i]),x,y,Z+3.36,a)
        P.put(f"AyRootArms{i}",lambda: sprigs(i,height=(5.85,4.69)[i]),x,y,Z+3.36,a)
        P.put(f"AyWetBlade{i}",lambda: broadleaf(i,hand),x,y,Z+3.36,a)
        P.put(f"AyRootTies{i}",lambda: ties(i),x,y,Z+3.36,a)
        P.put(f"AyRootFan{i}",lambda: runners(i),x,y,Z+3.36,a)
        P.put(f"AyRootFerns{i}",lambda: fringe(i),x,y,Z+3.36,a)
        P.put(f"AyHangingFan{i}",lambda: skirt(i,hand),x,y,Z+3.36,a)
        P.put(f"AyWingRoots{i}",lambda: fall(i,hand),15.1*hand,0,Z,a)
        P.put(f"AyWingFerns{i}",lambda: bank(i,hand),15.1*hand,0,Z,a)
