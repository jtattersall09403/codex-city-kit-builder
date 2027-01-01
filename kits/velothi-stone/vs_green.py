"""Hanging growth rooted in the coping and ribs of the silk courts.

VsFibre has five combs of loose ends. Turn them down the wall for the
moss. The centre of the smooth withy row takes the waxy leaves.
"""
import numpy as np

from vs_stock import Mesh, ROPE, unit


def _blade(m, p, uv, colour):
    # Fibre is single sided. Keep the same diagonal and shade the underside.
    m.grid(ROPE.mat, p, uv, colour, back=True)
    m.grid(ROPE.mat, p, uv, colour*.72)


def _leaf(m, root, turn, length, spread, rng, *, wind=False):
    """Broad shoulders fall away from the ridge. A narrow drip tip turns down."""
    out = np.array([np.sin(turn), -np.cos(turn), 0.])
    side = np.array([np.cos(turn), np.sin(turn), 0.])
    up = np.array([0., 0., 1.])
    # Keep the shoulder broad until late in the turn. The two sides curl
    # unequally and the end leans away from the plane of the petiole.
    t = np.array([0., .21, .48, .78, 1.])[:, None]
    if wind:
        t = np.linspace(0,1,12)[:,None]
    roll = rng.uniform(-.54,.54)
    rise = rng.uniform(.17,.76)
    rib = root+length*(out*(t-.38*t*t)+up*(rise*t-.81*t*t)+side*roll*.42*t*t)
    normal = unit(up*(1-.76*t)+out*(1.62*t-rise))
    width = length*spread*np.array([0., .78, 1., rng.uniform(.42,.85), 0.])[:, None]
    if wind:
        width = length*spread*np.sin(t*np.pi)**.78*(1+.12*np.sin(turn+18*t))
        rib += side*.042*t*np.sin(9*t+turn)
    edge = rib-width*normal*(.21+.25*t)
    cross = width*(side+normal*(roll+.39*t))
    p = np.stack([edge-cross, rib, edge+cross], axis=1)
    u = rng.uniform(0., .75)+length*t*.51
    v = ROPE.v('bark', rng.uniform(.44,.56))
    uv = np.stack([u+width*.32, u, u+width*.32], axis=1)
    uv = np.concatenate([uv, v+width[:,None]*np.array([[-.035],[0.],[.035]])], axis=2)
    tone = np.array([.31, .87, 1., .91, .54])[:, None, None]*rng.uniform(.78,1.15)
    if wind:
        tone = np.interp(t[:,0],[0,.21,.48,.78,1.],tone.ravel())[:,None,None]
    tint = rng.uniform(.72,1.18)
    colour = tone*np.array([[.29*tint,.69,.21], [.68*tint,1.17,.45], [.34*tint,.85,.31]])
    _blade(m, p, uv, colour)
    return p


def _runner(m, root, dx, reach, drop, rng):
    """A bending stem with alternating pairs of small round leaves."""
    t=np.linspace(0,1,7)
    phase=rng.uniform(0.,6.28)
    spine=root+np.stack([dx*t+reach*.31*np.sin(phase+8*t),
                         -reach*(1.-np.exp(-7*t))+.016*np.sin(12*t),-drop*t],1)
    w=(1.-.91*t)*min(.012,reach*.103)
    edge=w[:,None]*np.array([1.,.27,0.])
    p=np.stack([spine-edge,spine+edge],1)
    uv=np.stack(np.broadcast_arrays(t[:,None]*drop*.5,ROPE.v('bark',[.3,.7])[None]),2)
    _blade(m,p,uv,np.broadcast_to([.49,.81,.16],p.shape))
    for k in range(1,6):
        sign=(-1)**k
        radius=reach*(1.-.11*k)*rng.uniform(.36,.76)
        v=radius*np.array([sign,-.46,rng.uniform(-.72,.41)])
        e=radius*np.array([.08,-.14,.42])
        leaf=spine[k]+np.array([0*v,.4*v-e,.9*v-.68*e,1.13*v,.87*v+.75*e,.37*v+e])
        uv=np.stack([leaf[:,0]/2,ROPE.v('bark',.5+(leaf[:,2]-spine[k,2])*3)],1)
        c=np.array([.49,.99,.25])*rng.uniform(.61,1.11)
        m.poly(ROPE.mat,leaf,uv,c)
        m.poly(ROPE.mat,leaf[::-1],uv[::-1],c*.74)


def fringe(w=2., drop=2., seed=0, *, wind=False):
    """Seat at y=0, z=0, centred on x. Leaves spill towards -y, moss hangs to -drop."""
    if w <= 0 or drop <= 0:
        raise ValueError("A fringe needs a positive width and drop")
    m = Mesh()
    rng = np.random.default_rng(seed)
    scale = min(1., w/.78, drop/.68)
    # Clumps of unequal length with a few very long locks at one shoulder.
    n = min(15, max(4, round(w*7)))
    x = (np.arange(n)+rng.uniform(.18,.82,n))/n-.5
    focus = rng.uniform(-.27,.27)
    lengths = (.34+.66*np.exp(-((x-focus)/.23)**2))*rng.uniform(.48,1.,n)
    lengths /= max(lengths)
    for i, (a, length) in enumerate(zip(x, lengths)):
        reach = scale*rng.uniform(.08,.25)
        sway = rng.uniform(-.05,.05)*min(drop,3.)
        spine = np.array([[0., .065*scale, 0.], [.03*sway, -reach, -.09*drop*length],
                          [.4*sway, -reach*1.19, -.46*drop*length], [sway, -reach, -drop*length]])
        spine[:,0] += w*a
        twist = rng.uniform(-.96,.96)+np.linspace(0.,rng.uniform(-.8,.8),4)
        breadth = scale*rng.uniform(.06,.118)*np.array([.91,1.,.73,.21])
        side = breadth[:,None]*np.stack([np.cos(twist),np.sin(twist),np.zeros(4)],axis=1)
        p = np.stack([spine-side,spine+side],axis=1)
        u = (i%5)*.2+np.array([.004,.014,.061,.175])
        v = ROPE.v("fringe", [.065,.935])
        uv = np.stack(np.broadcast_arrays(u[:,None],v[None,:]),axis=2)
        shade = rng.uniform(.65,1.)*np.array([.37,.66,.96,.78])[:,None,None]
        colour = shade*np.array([[.55,1.,.23],[.79,.94,.25]])
        if wind:
            # Air coming round the corner lifts single locks out of the
            # mass. Curl the tip and turn it away from the wet wall.
            at = np.linspace(0,3,13)
            def follow(a):
                return np.stack([np.interp(at,np.arange(4),v) for v in a.reshape(4,-1).T],1).reshape(13,*a.shape[1:])
            p, uv, colour = map(follow,(p,uv,colour))
            q = at[:,None]/3
            phase = i*3.81+seed
            p[:,:,0] += q*(.116*np.cos(phase)+.074*np.sin(q*11+phase))
            p[:,:,1] -= q*(.08+.075*np.sin(q*9+phase))
            p[:,:,2] += .065*q*np.sin(q*5+phase+np.array([0,1.4]))
        _blade(m, p, uv, colour)
    # A long trailing strand near the wettest part of each joint. Keep
    # small stone brackets light enough to repeat on a whole wall.
    if w>.53:
        for a in (focus, -.84*focus) if w>1.28 else (focus,):
            _runner(m,np.array([w*a,.045*scale,0.]),scale*rng.uniform(-.25,.25),
                    scale*rng.uniform(.17,.26),drop*rng.uniform(.76,.99),rng)
    count = min(10, max(3, round(w*5)))
    for i in range(count):
        a = (i+rng.uniform(.08,.92))/count-.5
        root = np.array([w*a,.041*scale,rng.uniform(-.049,.034)*scale])
        turn = rng.uniform(-1.22,1.22)
        _leaf(m,root,turn,scale*rng.uniform(.19,.55),rng.uniform(.15,.34),rng,wind=wind)
    return m


def seam(w=1.4,drop=.72,seed=42):
    """Rooted at a break in a ledge. The runners trail to -y."""
    from vs_stock import tube
    m=Mesh()
    rng=np.random.default_rng(seed)
    def shoot(path,r,sides,colour,cap=False):
        # Keep even the small stems off the cutout part of the sheet.
        start=len(m.parts.get(ROPE.mat,[]))
        tube(m,ROPE.mat,path,r,sides,colour,cap=cap)
        for _,uv,_,_ in m.parts[ROPE.mat][start:]:
            uv[...,1]=ROPE.v('bark',.33+.34*uv[...,1])
    root=rng.uniform(-.32,.32)*w
    for j in range(5):
        _runner(m,np.array([rng.uniform(-.44,.44)*w,.053,0.]),
                rng.uniform(-.18,.18),rng.uniform(.125,.235),drop*rng.uniform(.66,1.16),rng)
    for j in range(7):
        t=np.linspace(0,1,9)
        x0=rng.uniform(-w*.44,w*.44)
        x=x0+(root-x0)*.31*t+.067*np.sin(5*t+2*j)
        y=.085-.21*np.sin(t*1.9)-.12*t+.039*np.cos(6*t+j)
        z=.08*np.sin(t*6)-drop*t**1.46*rng.uniform(.3,1.16)
        p=np.stack([x,y,z],1)
        shoot(p,.014*(1.25-t),4,(.33,.59,.14))
        for k in range(1,8,2):
            a=(-1)**(k//2+j)*rng.uniform(.46,1.63)
            _leaf(m,p[k],a,rng.uniform(.076,.26),.33,rng)
    for j in range(13):
        a=rng.uniform(-1.16,1.16)
        stem=np.array([w*rng.uniform(-.48,.48),.026,-.01])
        t=np.linspace(0,1,6)
        x,y=np.sin(a),-np.cos(a)
        rise=rng.uniform(.76,1.24)
        p=stem+rng.uniform(.183,.416)*np.stack([x*t,y*t,rise*t-.53*t*t],1)
        shoot(p,.011*(1.21-t),4,(.52,.97,.23))
        if j in (3,11):
            # A red spike in the taller shoots. Each bract folds against
            # the next and takes its colour from the waxy underside.
            tip=p[-1]
            for b in range(5):
                z=tip+np.array([0.,0.,b*.035])
                shoot([z,z+[(-1)**b*.016,-.012,.043],z+[0,0,.081]],
                     [.012,.032-.002*b,.003],5,(1.94,.17,.08),cap=True)
        for k in range(2,6):
            _leaf(m,p[k],a+(-1)**k*.91,rng.uniform(.101,.21),.29,rng)
    return m
