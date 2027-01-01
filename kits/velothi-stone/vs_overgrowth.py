"""Growth rooted in the joints at Dralas. Local -Y faces the walker.

The low joint of a retaining wall takes foot(). Seat cascade() at the
outer arris of a course. Both draw their own bent leaves at close range.
The ribs on each blade follow one quarter row of the leaf sheet.
"""
import math
import numpy as np

from vs_stock import ASH, LEAF, Mesh, ROPE, Z, unit
from lite import strand
import vs_root


def _leaf(m, rng, base, a, length, lift, broad=True, *, petiole=False):
    front = np.array([math.sin(a), -math.cos(a), 0.])
    cross = np.array([math.cos(a), math.sin(a), 0.])
    t = np.linspace(0., 1., 7 if broad else 5)[:, None]
    spread = rng.uniform(.245,.341)
    twist = rng.uniform(-.49,.49)
    t0 = rng.uniform(.46,.86)
    axis = base + length*(front*t + Z*(lift*t-t0*t**2) + cross*twist*.39*t**2)
    up = unit(Z-front*(lift-2*t0*t))
    width = length*spread*(.035+np.sin(t*math.pi)**.68)*(1.11-.53*t)
    # A folded ridge with uneven shoulders and a curled, tapering drip tip.
    v = np.linspace(-1, 1, 5 if broad else 3)[None,:,None]
    rib = t[:,0]
    roll = twist*(.18+rib[:,None])
    p = axis[:,None]+width[:,None]*(v*cross+up[:,None]*(roll[:,None]*v-.34*abs(v)+.17*v**2))
    age = rng.uniform(.55,1.55)
    tile = int(age*47)%16
    uv = np.stack(np.broadcast_arrays((tile%4+.04+.92*t)/4,
                   1-(tile//4+.5+.44*v[...,0])/4),2)
    colour = np.array([age,1.,.74])*rng.uniform(.81,1.32)
    c = colour*(.59+.62*np.sin(.35+2.53*t[:,None]))*(1.17-.36*abs(v))
    m.grid(LEAF,p,uv,c,back=True)
    if petiole:
        strand.wand(m,axis[:3],[.007,.005,.002],ROPE,"bark",4,(.69,.78,.24))
    if broad:
        strand.wand(m,axis+.001*up,[.004,.003,.0009],ROPE,'bark',4,(.69,.78,.24))


def _spike(m,rng,base,scale):
    # Overlapping red bracts curl around the end of the stalk.
    bend = np.array([rng.uniform(-.48,.48),-.29,1.])
    line = base+np.linspace(0.,.52,7)[:,None]*bend*scale
    strand.wand(m,line,[.013,.008],ROPE,'bark',5,(.52,.73,.17))
    for j in range(12):
        a = j*2.4
        d = np.array([math.sin(a),math.cos(a),0.])
        c = base+(.19+.026*j)*bend*scale
        run = (.081-.004*j)*scale*d
        path = np.stack([c,c+run*.47+.041*Z*scale,c+run+.114*Z*scale])
        tone = [.76+.02*j,.023+.006*j,.025]
        strand.wand(m,path,scale*np.array([.009,.033-.001*j,.001]),ROPE,'bark',5,tone)


def _cushion(m,rng,anchor,radius):
    # Each hump enters the joint at both ends, with a lumpy exposed front.
    a,b = np.meshgrid(np.linspace(-1,1,13),np.linspace(-.3,math.pi+.28,8))
    r = np.sqrt(1.06-a*a)*rng.uniform(.69,1.24,a.shape)
    p = anchor+radius*np.stack([a,-.34*np.sin(b)*r,.19*np.cos(b)*r+.042*np.sin(6*a)],2)
    uv = np.stack([a,b*.38],2)*radius*1.7
    tint = (.51+.34*r+.35*np.cos(b))[...,None]*[.121,.206,.033]
    m.grid(ASH,p,uv,tint,back=True)


def _spray(m,rng,root,scale):
    t = np.linspace(0.,1.,7)[:,None]
    d = np.array([rng.uniform(-.21,.21),-.19,rng.uniform(.232,.46)])
    p = root+scale*(t*d+.081*t*(1-t)*Z)
    strand.wand(m,p,[.021,.008],ROPE,'bark',5,(.53,.77,.24))
    for i in range(1,7):
        a = (-1)**i*rng.uniform(.42,1.51)
        _leaf(m,rng,p[i],a,scale*rng.uniform(.26,.49),.43+.132*i)


def foot(w=1.45,h=1.2,seed=0):
    """A pair of braided roots at a wall foot. Seat at the lowest bed joint."""
    m = Mesh()
    rng = np.random.default_rng(seed)
    for sign in (-1,1):
        x = w*sign
        reach = h*(.94 if sign>0 else rng.uniform(.56,.79))
        bend = rng.uniform(.115,.221)
        nodes = [(x*.44,.084,reach,.049),(x*.25,-.077,reach*.78,.074),
                 (x*bend,-.157,reach*.56,.063),(x*.07,-.112,reach*.36,.054),
                 (-x*.17,-.231,reach*.11,.049),(-x*.36,-.324,.059,.024),
                 (-x*.48,-.247,-.031,.012)]
        nodes = [(a,b,c,r*min(.87,w*.6,h*.71)) for a,b,c,r in nodes]
        vs_root._limb(m,rng,nodes)
        for k in (1,2,3):
            a,b,z,r = nodes[k]
            vs_root._limb(m,rng,[(a,b,z,r*.69),(a+.087*sign,b-.06,z*.77,.031),
                                 (a+.17*sign,b-.104,z*.41,.018),
                                 (a+.21*sign,.054,z*.28,.006)],5,2)
        base = np.array(nodes[2][:3])
        _spray(m,rng,base,min(h,1.18)*.72)
        _spike(m,rng,base,min(h,1.25)*rng.uniform(.51,.86))
        _cushion(m,rng,[x*.25,0.,reach*.78],.153*w)
        _cushion(m,rng,[x*.17,0.,h*.086],.27*w)
        for i in range(3):
            base = np.array(nodes[i+3][:3])
            for k in range(4):
                _leaf(m,rng,base,rng.uniform(-1.5,1.5),rng.uniform(.109,.244),.77+.18*k,False)
    return m


def cascade(w=1.4,drop=1.5,seed=0):
    """Clinging mats and red spikes trailing over the projecting courses."""
    m = Mesh()
    rng = np.random.default_rng(seed)
    for sign in (-1,1):
        x = sign*w*rng.uniform(.17,.33)
        c = np.array([x,-.084,rng.uniform(-.022,.029)])
        _cushion(m,rng,c,.27*w)
        _spray(m,rng,c,rng.uniform(.77,1.12))
        _spike(m,rng,c,rng.uniform(.59,1.04))
    _cushion(m,rng,[.03,-.017,-.027],.19*w)
    for j in range(7):
        x = w*(j-3)*.135
        t = np.linspace(0,1,14)
        reach = drop*(1. if j==2 else rng.uniform(.26,.94))
        swing = rng.uniform(-.31,.31)
        curve = t*(1.-t)
        a = x+t*swing+.24*curve*np.sin(9*t+j)
        b = .084-.28*(1.-np.exp(-11*t))+.09*np.sin(5*t+j)
        z = -.026+.059*np.sin(5*t)-reach*t**1.45
        p = np.stack([a,b,z],1)
        strand.wand(m,p,[.023,.014,.009,.002],ROPE,'bark',4,(.49,.71,.14))
        for k in range(2,13,2):
            _leaf(m,rng,p[k],(-1)**(k//2+j)*rng.uniform(.42,1.36),
                  rng.uniform(.142,.298)*(1.-.47*t[k]),rng.uniform(-.31,.73),False)
        if j%2:
            q = p[5:10]+np.stack([np.linspace(0,swing*.75,5),np.linspace(0,-.092,5),np.zeros(5)],1)
            strand.wand(m,q,[.012,.006,.002],ROPE,'bark',4,(.73,.55,.26))
    return m


def locks(w,drop,seed):
    """Short clumps of trailers along the repeated courses of the split mound."""
    from lite import climber
    from sheets import leaf
    from vs_stock import IVY, Face, DARK
    import vs_sheets
    m=Mesh()
    look=climber.Look(cells=leaf.cells(vs_sheets.IVY),leaf=IVY,stem=DARK.mat,
                      full=.74,flower=.027 if seed%5==0 else 0.,size=.89,deep=.87,fine=False)
    face=Face((-w/2,0.,-1.3),(w/2,0.,-1.3),(-w/2,0.,0.),(w/2,0.,0.))
    climber.spill(m,face,.01,w-.01,look,drop=drop,over=.049,seed=seed)
    # Pull the mat into fans against the sloping ledge. Use world
    # positions within the clump so adjoining triangles stay sewn.
    for parts in m.parts.values():
        for p,_,c,_ in parts:
            x=p[...,0]
            fall=np.maximum(-p[...,2],0.)
            ripple=np.sin(6*x+seed)+.54*np.cos(13*x-2*seed)
            p[...,2]-=.34*fall*ripple
            p[...,1]-=.089*fall*np.sin(7*x+seed)
            c*=np.clip(.92+.24*ripple,.51,1.26)[...,None]
    # Let one runner fall clear of each bank of leaves.
    rng=np.random.default_rng(seed)
    t=np.linspace(0.,1.,12)
    line=np.stack([w*.22*np.sin(seed+3*t),.096-.31*np.sin(2*t)-.07*np.sin(7*t),
                   -.035-drop*t*rng.uniform(1.18,1.74)],1)
    strand.wand(m,line,[.024,.012,.004],ROPE,"bark",5,(.83,.74,.51))
    for j in (3,4,6,7,9,10):
        _leaf(m,rng,line[j],(-1)**j*.94,rng.uniform(.12,.32),rng.uniform(-.13,.71),False)
    return m
