"""Cut openings, stair rails, covered platforms and quays for vertical ruins."""
import math
import random

import numpy as np
from lite.mesh import Mesh
from fittings import _band
from stones import SLAB, broken, block, course, rot, weather


def iris(w=7.6,r=1.62,d=1.1,n=48):
    """A cylindrical walk-through in a rectangular lintel. Origin at pupil centre."""
    m = Mesh()
    # Keep the four corners in the fan so the head never loses a corner.
    h = r+.41
    a = math.atan2(h,w*.5)
    angles = sorted(set([*np.linspace(0,math.tau,n+1),a,math.pi-a,math.pi+a,math.tau-a]))
    for i,(t,u) in enumerate(zip(angles,angles[1:])):
        def loop(v):
            x,z = math.cos(v),math.sin(v)
            outer = min(w*.5/max(abs(x),1e-5),h/max(abs(z),1e-5))
            return [(k*x,y,k*z) for k,y in ((r,d),(r,0),(r+.09,-.12),(r+.22,-.12),
                    (r+.27,0),(outer,0),(outer,d),(r,d))]
        p,q = loop(t),loop(u)
        for j in range(len(p)-1):
            tint = (.49,.74,.96,.66,.79,.71,.52)[j]*(1+.079*math.sin(i*8.4))
            m.quad(SLAB,p[j],p[j+1],q[j+1],q[j],None,tint)
        m.hull([(x,y,z) for x,_,z in (p[0],p[5],q[5],q[0]) for y in (0,d)])
    for s in (-1,1):
        for k in range(2):
            col = np.array((.98,.37,.19) if k else (.91,.83,.65))
            for j in range(24):
                def span(u):
                    x = w*(u-.5)
                    z = s*(.08+(r+.10)*math.sin(math.pi*u)+k*.15)
                    return np.array((x,-.09,z))
                p,q = span(j/24),span((j+1)/24)
                A = rot(pitch=math.atan2(q[2]-p[2],q[0]-p[0]))
                block(m,(p+q)/2-A[:,2]*.071,(np.linalg.norm(q-p)-.003,.182,.144),
                      A,.018,'k',tone=col)
    return weather(m,damp=.16)


def deck(w=4.,d=3.,thick=.48,seed=4):
    """Supported landing from lower left. Carved edge on all four sides."""
    m = Mesh()
    rng = random.Random(seed)
    for j in range(max(1,round(d/1.18))):
        dy = d/max(1,round(d/1.18))
        course(m,(0,j*dy),(w,j*dy),-thick,thick,0,dy,rng,1.47,.036,'',.003,rough=.035)
    for i,(x,y,L) in enumerate(((0,0,w),(w,0,d),(w,d,w),(0,d,d))):
        A = rot(i*math.pi/2)
        block(m,np.array((x,y,-thick)) + A @ (L/2,0,.02),(L,.103,.105),A,.022,tone=.64)
    m.solid((w/2,d/2,-thick/2),(w,d,thick))
    return weather(m,damp=.23,green=.12)


def rail(L=5.4,rise=0.,h=.84,seed=2):
    """Along x from the low end of the flight. Set y on the inner edge."""
    m = Mesh()
    pitch = math.atan2(rise,L)
    A = rot(pitch=pitch)
    n = max(1,round(L/2.25))
    rng = random.Random(seed)
    # Continuous beds within the open joints, turning down over the stair ends.
    for z in (-.235,h-.16):
        block(m,(L/2,0,rise/2+z),(math.hypot(L,rise)+.04,.234,.36 if z<0 else .128),
              A,.014,tone=.53)
    for i in range(n+1):
        x = L*i/n
        z = rise*i/n
        block(m,(x,0,z-.2),(.31,.34,h+.22),ch=.041)
        broken(m,(x,0,z+h-.014),(.431,.42,.166),R=rng,worn=.083,snaps=2)
        block(m,(x,0,z+h+.12),(.25,.245,.113),ch=.024,R=rng,rough=.16)
        _band(m,'glyph',x-.142,x+.142,z+h-.265,.18,-.173)
    for i in range(n):
        v = (i+.5)/n
        for z in (.008,h-.192):
            for half in (-1,0,1):
                u = v+half/(3*n)
                block(m,(L*u,0,rise*u+z),(math.hypot(L,rise)/n/3+.016,.307,.21),
                      A,rng.uniform(.014,.028),R=rng,rough=.013,tone=rng.uniform(.60,1.03))
        for j in range(1,5):
            x = L*(i+j/5)/n
            block(m,(x,0,x*rise/L+.139),(.14,.175,h-.294),ch=.023)
    m.hull([(x,y,rise*x/L+z) for x in (0,L) for y in (-.135,.135) for z in (-.06,h)])
    return weather(m,damp=.18,green=.15)


def stair(w=2.4,h=3.66,run=5.4,seed=1):
    """Free-standing flight. Its foot is (0,0,0), its head (0,run,h)."""
    m = Mesh()
    n = round(h/.203)
    rise,going = h/n,run/n
    rng = random.Random(seed)
    for i in range(n):
        y,z = going*i,rise*(i+1)
        m.box(SLAB,(0,y+going*.66,-.014),(w-.012,going*.82,z-.064),col=.39)
        joints = [-.5,rng.uniform(-.34,-.09),rng.uniform(.04,.33),.5]
        for l,r in zip(joints,joints[1:]):
            # Split lips, not the bed under them. A spall takes a chunk out
            # of one corner and the polished surface turns down into it.
            a,b = l*w+.006,r*w-.006
            t = rng.uniform(.67,1.1)
            o = rng.random()
            chip = rng.choice([0,1,2,4,5,6])
            loss = rng.uniform(.009,.077)
            rows,tones = [],[]
            for k,f in enumerate((0,.055,.21,.5,.79,.945,1)):
                x = a+(b-a)*f
                joint = k==0 or k==6
                c = loss*max(0,1-abs(k-chip)*.72)
                dip = .021*math.exp(-((x/w)/.24)**2)+rng.uniform(.001,.011)
                top = z-dip-(.018 if joint else 0)
                edge = y+c*.27+rng.uniform(-.004,.005)
                front = top-c*.55
                rows.append([(x,y+going+.017,top),(x,y+.202,top),(x,edge+.056,front),
                             (x,edge+.011,front-.019),(x,edge,front-.043),(x,y,front-.066),
                             (x,y,z-rise-.043)])
                tones.append(np.array([.64,1.,1.13,.92,.78,.68,.41])*t*(.54 if joint else 1.))
            P = np.array(rows).transpose(1,0,2)
            uv = np.stack((P[...,0],P[...,1]+P[...,2]),axis=-1)/1.39+o
            m.grid(SLAB,P,uv,np.array(tones).T,back=True,smooth=True)
            for side in (0,-1):
                end = P[:,side]
                m.poly(SLAB,[tuple(q) for q in (end if side else end[::-1])],None,.41)
        for side in (-1,1):
            x = side*w*.5
            face = [(x,y,-.013),(x,y+going,-.013),(x,y+going,z-.025),(x,y,z-.044)]
            m.quad(SLAB,*(face if side>0 else face[::-1]),None,.64)
    m.quad(SLAB,(w/2,run,0),(-w/2,run,0),(-w/2,run,h), (w/2,run,h),None,.62)
    m.steps = [(0,(i+.5)*going,(i+1)*rise-.3,w,going,.6,0.) for i in range(n)]
    m.hull([(x,y,z) for x in (-w/2,w/2) for y,z in
            ((run+.3,h),(run-going*.5,h),(-going*.5,0),(run+.3,0))])
    return weather(m,damp=.4,green=.22)

def lining(r=1.62,d=1.1,n=22):
    """A second ring of individually cut voussoirs inside an iris."""
    m = Mesh()
    for i in range(n):
        A = rot(pitch=(i+.5)*math.tau/n)
        w = 2*r*math.tan(math.pi/n)-.009
        block(m,A@(0,d/2-.088,r-.045),(w,d+.225,.119),A,.026,
              tone=.77+.17*math.sin(i*1.92),rough=.027,taper=-.065)
        block(m,A@(0,-.151,r+.026),(w+.01,.14,.13),A,.019,
              tone=(.87,.38,.21) if i%3 else (.86,.76,.5),rough=.043)
    return weather(m,damp=.13)


def ribbon(L=4.,seed=1):
    """Red ochre over green, turned back flush with the stone at the ends."""
    m = Mesh()
    rng = random.Random(seed)
    for z,c in ((0,(.24,.62,.51)),(.125,(.92,.32,.16))):
        course(m,(0,0),(L,0),z,.126,.047,.095,rng,1.18,.012,'k',.004,
               tone=c,rough=.025)
    return weather(m,damp=.16)


def revetment(L=4.,h=2.,seed=1,tide=None):
    """At a water edge set tide to the height of the old stain above the foot."""
    if tide is not None and not .27 < tide < h-.04:
        raise ValueError("leave room above and below the tide course")
    m = Mesh()
    rng = random.Random(seed)
    n = max(1,round(h/.54))
    levels = np.linspace(0,h,n+1) if tide is None else (0,tide-.24,tide-.068,tide,h)
    for a,b in zip(levels,levels[1:]):
        # A thin pale bedding seam over the scum. The water shader then
        # has a row of vertices at high water even on a long ashlar.
        tint = .75+.18*rng.random()
        if tide is not None:
            tint = (1.,.93,.72) if b==tide else (.39,.51,.30) if b<tide else .94
        course(m,(0,0),(L,0),a,b-a,.13,.22,rng,1.25,.026,'k',.009,
               rough=.049, tone=tint)
    return weather(m,damp=.36,green=.27)


def bollard(r=.24,h=.84):
    """Grooved tying stone. Centre the line .57*h up the post."""
    m = Mesh()
    profile = [(0,-.25),(1.02,-.25),(1.02,.06),(.93,.13),(.86,.36),
               (.68,.42),(.66,.69),(1.,.75),(1.,.94),(.83,1.),(0,1.)]
    m.lathe(SLAB,(0,0,0),[(a*r,b*h) for a,b in profile],12,.87,smooth=False)
    m.solid((0,0,h*.5),(r*1.66,r*1.66,h))
    return weather(m,damp=.52,green=.29)


def mooring_plinth(w=.94,h=1.,seed=1):
    """Stepped returns protect the cut spiral on each of the four faces."""
    m = Mesh()
    rng = random.Random(seed)
    for z,d,H,t in ((0,1.18,.17,.78),(.14,1.07,.11,.68),(.22,.92,.55,.64),
                    (.74,1.,.09,(.85,.32,.18)),(.81,1.12,.15,.69)):
        block(m,(0,0,h*z),(w*d,w*d,H*h),ch=.041,R=rng,rough=.068,tone=t)
    for s in (-1,1):
        broken(m,(s*.289*w,0,h*.902),(.617*w,1.23*w,.136*h),R=rng,
               tone=.88+s*.132,worn=.092,snaps=3)
    for j in range(4):
        A = rot(j*math.pi/2)
        path = [(-.36,.26),(-.36,.68),(.31,.68),(.31,.31),(-.15,.31),(-.15,.505),(.09,.505)]
        for (x,z),(u,v) in zip(path,path[1:]):
            a = abs(u-x)*w+.087
            b = abs(v-z)*h+.087
            block(m,A@((x+u)*w*.5,-.474*w,min(z,v)*h-.043),
                  (a,.12,b),A,.013,R=rng,rough=.142,tone=(.31,.76,.62) if rng.random()>.3 else (.57,.55,.39))
    m.solid((0,0,.5*h),(w,w,h))
    m.solid((0,0,.93*h),(1.19*w,1.19*w,.17*h))
    return weather(m,damp=.44,green=.39)


def collar_course(w=.9,seed=2):
    m = Mesh()
    rng = random.Random(seed)
    for z,d,h,t in ((0,1.16,.12,.81),(.11,1.06,.18,(.89,.39,.23)),
                    (.28,1.12,.11,(.26,.64,.61)),(.37,1.25,.16,.95)):
        block(m,(0,0,z),(w*d,w*d,h),ch=.025,tone=t,rough=.04,R=rng)
    for i in range(4):
        _band(m,'wave',-.48*w,.48*w,.13,.136,-w*.53-.009,A=rot(i*math.pi/2))
    return weather(m,damp=.17,green=.24)
