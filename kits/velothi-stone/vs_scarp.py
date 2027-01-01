"""Wash from the broken copings of the ash street.

Use the foot and heading of the wall itself. Its street face is local
-Y, with eighteen millimetres of batter per metre of height. The
exposed returns face down the stair, towards the approaching walker.
"""
import math

import numpy as np

from vs_stock import ASH, BRINE, FLOOR, Mesh, ROPE, Z, curve
from lite import strand
from vs_overgrowth import _leaf


def _shale(m, rng, centre, r):
    """A shallow wedge with a bright fresh break and a dark buried edge."""
    a = np.arange(5)*math.tau/5+rng.uniform(-.29,.29,5)
    phi = rng.uniform(-math.pi, math.pi)
    x = np.array([math.cos(phi), math.sin(phi), 0.])
    y = np.cross(Z,x)
    depth = rng.uniform(.32,.83)
    fan = np.cos(a[:,None])*x + depth*np.sin(a[:,None])*y
    bottom = centre + r*(fan-.34*Z)
    top = centre + r*(fan*rng.uniform(.54,.91,(5,1)) + Z*(
        rng.uniform(.28,.64)+.23*np.cos(a[:,None])+rng.uniform(-.08,.08,(5,1))))
    tone = rng.uniform(.69,1.21)*np.array([.92,.95,.82])
    for j in range(5):
        m.quad(FLOOR,bottom[j-1],bottom[j],top[j],top[j-1],None,
               tone*np.array([.37,.49,1.17,1.09])[:,None])
    m.poly(FLOOR,top,None,tone)


def _moss(m, rng, centre, out, length, drop):
    """Wet pile hanging from a slumped mortar bed, straggling at the foot."""
    along = np.cross(Z,out)
    u,v = np.meshgrid(np.linspace(-1.,1.,12),np.linspace(0.,1.,7))
    tuft = rng.uniform(.39,1.21,u.shape)
    lip = (1-u*u)**.51
    h = drop*(.19-v*lip*rng.uniform(.53,1.38,(1,u.shape[1])))
    swell = .14*lip*tuft*np.sin(math.pi*v)**.68-.019
    p = centre+u[...,None]*along*length*.5 + h[...,None]*Z + swell[...,None]*out
    uv = np.stack([u*length,h*2.4],2)
    tone = rng.uniform(.7,1.45)*np.array([.207,.338,.055])
    colour = tone*((1.08-.66*v)*(.48+.79*tuft))[...,None]
    m.grid(ASH,p,uv,colour,back=True)


def _round_bends(nodes):
    """Ease changes in direction before sweeping. Keep both buried ends fixed."""
    p = nodes.copy()
    p[1:-1] = (nodes[:-2]+4*nodes[1:-1]+nodes[2:])/6
    return p


def _tangle(m,rng,base,out,fall,scale):
    """One tap root, forked at the lip, with thinner feelers threading back."""
    along = np.cross(Z,out)
    swing = rng.uniform(-.36,.36)
    p = np.array([[-.23,-.31,-.03],[-.17,-.19,.071],[-.08,-.034,.064],
                  [0.,.085,-.012],[.043,.118,-.139],[.066,.095,-.235],
                  [.055+swing*.32,.063,-.43*fall],[swing*.84,.019,-.64*fall],
                  [swing,.057,-.81*fall],[swing*.78,-.126,-fall]])
    p[:,0] += rng.uniform(-.035,.035,len(p))
    stem = base + p[:,0,None]*along + p[:,1,None]*out + p[:,2,None]*Z
    stem = _round_bends(stem)
    strand.wand(m,curve(stem,2),scale*np.array([.046,.058,.035,.018,.005]),ROPE,
                'bark',5,(1.19,.94,.67))
    for k in (0,1,3):
        s = 1 if k==1 else -1
        branch = stem[2+k:7+k].copy()
        branch += s*np.array([0.,.065,.079,.168,.26])[:,None]*along
        branch += np.array([0.,.036,.052,-.018,-.171])[:,None]*out
        branch[1:,2] += rng.uniform(-.06,.06,4)
        branch = _round_bends(branch)
        strand.wand(m,curve(branch,2),scale*np.array([.022,.014,.003]),ROPE,'bark',
                    4,(1.04,.87,.55))
        for j in (1,2,3):
            a = math.atan2(out[0],-out[1])+s*rng.uniform(.22,1.48)
            _leaf(m,rng,branch[j],a,rng.uniform(.128,.293)*scale,
                  rng.uniform(.21,1.43),False)


def bank(seed, reverse=False):
    """Moss, roots and spalls for a 7.1 m stepped wall with 1.12 m returns."""
    m = Mesh()
    rng = np.random.default_rng(seed)
    sign = -1 if reverse else 1
    end = np.array([sign,0.,0.])
    front = np.array([0.,-1.,0.])

    def point(x,y,z):
        return np.array([7.1-x if reverse else x, y+.018*z, z])

    for j,(lo,hi,h) in enumerate(((0.,1.,4.56),(1.,2.3,3.9),(2.3,3.8,2.89),
                                  (3.8,5.25,1.91),(5.25,7.1,.86))):
        # Wall returns stand almost square to the viewer at the ship door.
        # Vary the number of strands visible from there by letting one
        # of the larger roots turn the corner down the street face.
        x = hi - rng.uniform(.23,.49)
        if j==4:
            x -= .52
        y = rng.uniform(.31,.68)
        _moss(m,rng,point(hi,.53,h-.035),end,rng.uniform(.83,1.12),.46)
        _moss(m,rng,point(x-.078 if j else .736,0,h-.057),front,.78 if j else .47,.38)
        overhang = .065 if hi-lo<1.32 else .0325
        if j in (2,4):
            _tangle(m,rng,point(x,-.097,h+.188),front,1.25 if j==2 else .68,.9)
        else:
            _tangle(m,rng,point(hi+overhang,y,h+.188),end,
                    .596 if j==0 else rng.uniform(.78,.94),1.12)
        for i in range(7):
            x = rng.uniform(lo+.14 if j else .54,hi-.13)
            r = rng.uniform(.024,.104)
            _shale(m,rng,point(x,rng.uniform(.05,.98),h+.183),r)
    # The paving narrows at the foot of the bank. Stay on the laid slabs
    # and clear of the household goods farther up towards the gate.
    for k in range(48):
        x = rng.uniform(4.72,6.78 if reverse else 5.54)
        # The left edge recedes .17 m per metre beyond the fourth course.
        y = rng.uniform(-.78,-.19-.172*(x-4.72)) if reverse else rng.uniform(-1.37,-.98)
        _shale(m,rng,point(x,y,.379),rng.uniform(.024,.136))
    return m


def _foot_moss(m, rng, pile, end, front):
    """Find the outside of the fallen masonry where it cuts the paving."""
    triangles = pile.merged()[FLOOR][0]
    a = triangles.reshape(-1,3)
    b = np.roll(triangles,-1,axis=1).reshape(-1,3)
    hit = (a[:,2] < .379) & (b[:,2] >= .379)
    a,b = a[hit],b[hit]
    seam = a+(b-a)*((.379-a[:,2:3])/(b[:,2:3]-a[:,2:3]))
    # The raised path ends short of the back of the rubble. Keep the
    # windfall on the street side, clear of the sloping verge.
    seam = seam[seam[:,1] < -.98]
    pockets = []
    for angle in (-1.22,-.84,-.35,.08,.52,1.08):
        out = math.cos(angle)*front+math.sin(angle)*end
        along = np.cross(Z,out)
        # Take a short stretch either side of the projecting corner.
        corner = seam[np.argmax(seam@out)]
        nearby = np.linalg.norm(seam-corner,axis=1) < .14
        if not nearby.all():
            seam = seam[~nearby]
        span = rng.uniform(.136,.266)
        u,v = np.meshgrid(np.linspace(-1.,1.,6),np.linspace(0.,1.,5))
        tuft = rng.uniform(.62,1.34,u.shape)
        lip = (1-.94*u*u)**.56
        height = (1-v)**1.7*.123*tuft*lip-.017
        reach = -.096*(1-v)**4+.143*v*lip*tuft
        p = corner+span*u[...,None]*along+reach[...,None]*out+height[...,None]*Z
        tint = (tuft*(.56+.72*np.sin(math.pi*v)))[...,None]*[.47,.91,.165]
        m.grid(BRINE,p,np.stack([u*span,.47+v*.26],2),tint,back=True)
        pockets.append((corner,out,along))
    return pockets


def tangle(seed, reverse=False, roots=False):
    """Return roots, leaf fans and windfall at the two lowest steps of bank()."""
    from vs_wall import fall
    from vs_stock import LEAF

    m=Mesh()
    rng=np.random.default_rng(seed)
    sign=-1 if reverse else 1
    end=np.array([sign,0.,0.])
    front=np.array([0.,-1.,0.])

    def point(x,y,z):
        return np.array([7.1-x if reverse else x,y,z])

    # Grow directly from the broken arrises of the two different piles.
    # Carry their top triangles into this bank's frame before taking
    # samples, so even the steepest fragments retain their lichen.
    pile=Mesh().add(fall(.9,9,10+int(reverse),spalled=True),
                    point(5.86,-.16*(4.35 if reverse else 3.71),.29),
                    .83-math.pi if reverse else 0.)
    lids=[p for p,*_ in pile.parts[FLOOR] if len(p)==24]
    for lid in lids[:4]:
        k=np.argmax((lid[:,0]-lid[:,2])@(end+.53*front))
        rim=lid[(k+np.arange(-3,4))%len(lid),0]
        centre=lid[k,2]
        t=np.linspace(0,1,6)
        ribs=rng.uniform(.45,1.12,(len(rim),1))
        d=np.cross(Z,np.gradient(rim,axis=0))
        d/=np.linalg.norm(d,axis=1,keepdims=True)
        profile=np.array([-.012,.019,.042,.035,.024,-.032])
        drape=np.array([0.,0.,-.007,-.042,-.077,-.148])
        # The lip turns from the broken top down onto the battered face.
        skin=rim[:,None]+(rim-centre)[:,None]*np.array([-.49,-.23,-.07,.024,.036,.01])[None,:,None]
        skin+=ribs[...,None]*(Z*drape[:,None]-d[:,None]*profile[:,None])
        skin[:,0,2]-=.021
        skin[:,1,2]+=.018
        uv=np.stack(np.broadcast_arrays(np.linspace(0,.38,7)[:,None],t*.34),2)
        col=(ribs*rng.uniform(.42,1.56,skin.shape[:2]))[...,None]*[.234,.392,.079]
        m.grid(ASH,skin,uv,col)
        for j in (1,3,5):
            _leaf(m,rng,skin[j,2],sign*rng.uniform(.38,1.41),
                  rng.uniform(.085,.22),rng.uniform(.18,1.22),False)

    # Keep the root above the pile until its last bend. Sample the
    # outlines of the same tilted stone lids that carry the lichen.
    rubble = pile.merged()[FLOOR][0]
    A,B,C=rubble.transpose(1,0,2)
    e,f=B-A,C-A
    det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
    ids=det>1e-6
    e,f,det,A=e[ids],f[ids],det[ids],A[ids]
    def grip(line):
        for i,p in enumerate(line):
            d=p-A
            u=(d[:,0]*f[:,1]-d[:,1]*f[:,0])/det
            v=(d[:,1]*e[:,0]-d[:,0]*e[:,1])/det
            mask=(u>=0)&(v>=0)&(u+v<=1)
            surface=(A[:,2]+e[:,2]*u+f[:,2]*v)[mask].max(initial=.38)
            if i==len(line)-1:
                p[2]=.252
            elif i==len(line)-2:
                p[2]=surface+.009
            else:
                p[2]=max(p[2],surface+.013)
        return line

    bark=Mesh()
    # Twigs curl along the top surface of each fractured slab. Follow
    # the triangle fans so that a tilted stone carries its own litter.
    for lid in lids[:4]:
        for tri in lid[::3]:
            a,b,c=tri
            origin=.44*a+.29*b+.27*c
            _shale(m,rng,origin,rng.uniform(.017,.052))
            _leaf(m,rng,origin,rng.uniform(-2.,2.),rng.uniform(.093,.18),
                  rng.uniform(.16,.53),False)
    # A long root runs down from each level and crosses another on the
    # rubble. The thin forks burrow into the paving beyond the fallen blocks.
    for j,(x,h) in enumerate(((4.87,2.092),(6.49,1.042))):
        dx=rng.uniform(-.17,.17)
        foot=5.53 if not reverse else 5.84
        # The lowest step projects farther than its retaining wall.
        # Take one mature buttress over the rubble and let the second
        # cling to the narrow return behind it.
        y=(-1.36 if not reverse else -1.14)-.37*(1-j)
        path=np.array([point(x-.26,.31,h-.051),point(x-.18,.14,h+.077),
                       point(x,-.088,h+.108),point(x+dx,-.27,h+.065),
                       point(x+.17,-.39,.72*h+.21),point(x+.26,-.55,.58*h+.24),
                       point(.46*x+.54*foot,y*.71,1.067-.27*j),point(foot+.23*j,y,.749-.14*j),
                       point(foot+.19-.49*j,y-.31,.451),point(foot-.21+.57*j,y-.52,.333)])
        path=_round_bends(path)
        path[7:]+=front*.38
        grip(path[5:])
        from vs_root import _limb
        _limb(bark,rng,np.c_[path,[.109,.114,.099,.083,.108,.079,.092,.067,.028,.006]],9,4)
        for k in range(4):
            a=path[2:10].copy()
            t=np.linspace(0,1,len(a))[:,None]
            phi=(7.8+.83*k)*t+math.pi*k/2
            a+=np.sin(t*math.pi)*(.21*np.cos(phi)*end+.117*np.sin(phi)*front)
            a+=t*t*(k-1.5)*.224*end
            # The forks cross on the broken step. The ends curve round
            # the surviving arris and vanish below the walking surface.
            a[-3]+=(.06+.09*j)*front+(k-1.5)*.05*end
            a[-2]+=.09*math.sin(k*4.)*end+(.054+.029*k)*front
            a[-1,2]=.17
            a[-1]+=(k-1.5)*.21*end
            a[-2]+=.16*math.cos(k*5)*front+.22*math.sin(k*5)*end
            a[2:6,0]+=rng.uniform(-.068,.061,4)
            a=_round_bends(a)
            grip(a[3:])
            _limb(bark,rng,np.c_[a,[.031,.037,.045,.031,.021,.018,.011,.003]],6,3)
            # The low toes carry trapped flecks of bark and rotting
            # leaves just above the exposed seam.
            deposits=np.random.default_rng(seed+61*j+k)
            for q in range(2):
                node=a[4+q]+deposits.uniform(-.021,.021,3)
                _leaf(bark,deposits,node,(-1)**q*deposits.uniform(.8,1.57),
                      deposits.uniform(.059,.137),deposits.uniform(-.12,.73),False)
            for node in a[1:5]:
                _leaf(m,rng,node,rng.uniform(-1.64,1.77),rng.uniform(.13,.37),
                      rng.uniform(.37,1.14),False)
        # Mature leaves shade the small, folded shoots at the crown.
        root=path[2+j]
        axis=np.linspace(0.,1.,9)[:,None]
        stem=root+axis*(Z*rng.uniform(.51,.89)+front*rng.uniform(.28,.63))
        stem+=.086*np.sin(5*axis)*end
        strand.wand(m,stem,[.043,.028,.008],ROPE,'bark',6,(.71,1.38,.26))
        for k,node in enumerate(stem[2:]):
            a=sign*(-1)**k*rng.uniform(.4,1.73)
            _leaf(m,rng,node,a,rng.uniform(.33,.66),.48+.126*k,k<4)
        for k in range(10):
            _leaf(m,rng,root,rng.uniform(-1.67,1.67),rng.uniform(.146,.36),
                  rng.uniform(.52,1.55),False)
        _moss(m,rng,point(x,-.078,h-.025),front,.63,.29)
        # Hair roots break off the wet waist and pass into the floor
        # at a different angle to the hook of the main stem.
        toes=np.random.default_rng(seed*15+j)
        for i in range(4):
            start=path[6+i%2]
            lateral=(.27+.12*i)*(-1)**i
            root=np.stack([start,start+.18*front+.13*lateral*end-.071*Z,
                           start+.23*front+.58*lateral*end-.195*Z,
                           start+.315*front+lateral*end,
                           start+.44*front+1.22*lateral*end])
            root[-2:,2]=[.392,.202]
            # The last turn follows the wet flags before going under.
            root[2]+=.11*math.sin(7*i+j)*front
            root[1:]+=front*.19
            grip(root)
            for hand in (-1,1):
                t=np.linspace(0.,1.,6)[:,None]
                twig=(1-t)*root[2]+t*root[4]+.16*hand*np.sin(t*4.5)*end
                twig+=.043*np.sin(t*11)*front+.055*np.sin(t*6)*Z
                grip(twig)
                _limb(bark,toes,np.c_[twig,.014-.012*t],4,1)
            _limb(bark,toes,np.c_[root,[.046,.038,.026,.012,.003]],5,3)

    if roots:
        return bark

    # The longest shoot finds daylight in the seam between two voussoirs.
    # A pointed red flower stands only on the southern bank.
    c=max(lids[:4], key=lambda q:q[0,2,2])[0,2]
    height=.76 if reverse else .51
    for i in range(3):
        t=np.linspace(0.,1.,7)[:,None]
        shoot=c+height*t*(Z+.48*front)+(i-1)*end*(.33*t+.22*t**2)
        shoot+=.085*np.sin(4*t)*front
        strand.wand(m,shoot,[.028,.014,.005],ROPE,'bark',5,(.61,1.12,.26))
        for k in range(1,7):
            a=sign*(-1)**k*rng.uniform(.12,1.54)
            _leaf(m,rng,shoot[k],a,rng.uniform(.27,.53),.19+.17*k,k in (2,4))
    if reverse:
        from vs_overgrowth import _spike
        _spike(m,rng,shoot[5],.74)

    # Faded leaf skeletons crease and curl among chips of the old steps.
    pockets = _foot_moss(m,rng,pile,end,front)
    for i,(corner,out,along) in enumerate(pockets):
        for j in range(3):
            base=corner+along*rng.uniform(-.11,.11)+.009*out
            _leaf(m,rng,base,math.atan2(out[0],-out[1])+rng.uniform(-1.,1.),
                  rng.uniform(.089,.224),rng.uniform(.44,1.35),False)
    for i in range(24):
        corner,out,along=pockets[i%len(pockets)]
        base=corner+out*rng.uniform(.035,.18)+along*rng.uniform(-.14,.14)
        _shale(m,rng,base,rng.uniform(.024,.087))
        a=rng.uniform(-1.46,1.46)
        u=math.cos(a)*out+math.sin(a)*along
        v=np.cross(Z,u)
        d=rng.uniform(.09,.23)
        t=np.linspace(0,1,5)[:,None]
        axis=base+d*t*u+Z*(.006+.014*np.cos(t*5+i)+.026*t**3)
        edge=d*(.024+.22*np.sin(t*math.pi)**.69)
        p=np.stack([axis+edge*(v-.18*Z),axis,axis-edge*(v+.23*Z)],1)
        uv=np.stack(np.broadcast_arrays(.011+.228*t,[.96,.875,.79]),2)
        m.grid(LEAF,p,uv,rng.uniform(.58,1.26)*np.array([1.66,.58,.24]))
    return m


def ivy(seed, reverse=False):
    """Trailing growth seated on the five unequal runs of the stepped cheek."""
    from lite import climber
    from sheets import leaf
    from vs_stock import IVY, Face, DARK
    import vs_sheets

    m=Mesh()
    look=climber.Look(cells=leaf.cells(vs_sheets.IVY),leaf=IVY,stem=DARK.mat,
                      full=1.13,flower=.24,size=.86,deep=1.12)
    for i,(x,end,h) in enumerate(((0,1,4.56),(1,2.3,3.9),(2.3,3.8,2.89),
                                  (3.8,5.25,1.91),(5.25,7.1,.86))):
        if reverse:
            x,end=7.1-end,7.1-x
        a=h*.018
        f=Face((x,0.,0.),(end,0.,0.),(x,a,h+.08),(end,a,h+.08))
        climber.spill(m,f,.01,end-x-.01,look,drop=min(1.63,h-.29),
                      over=.104,seed=seed+i)
    return m


def threshold():
    """Windblown leaf litter and broken scale along the protected ends of the door."""
    from vs_stock import LEAF
    m=Mesh()
    rng=np.random.default_rng(223)
    for side in (-1,1):
        for j in range(47):
            along=rng.uniform(.04,2.01)
            x=side*rng.uniform(.72,1.26)+rng.normal(0.,.11+.14*along)
            base=np.array([x,-along,-.007])
            _shale(m,rng,base,rng.uniform(.019,.074))
            if j%3==0:
                continue
            a=rng.uniform(-math.pi,math.pi)
            front=np.array([math.cos(a),math.sin(a),0.])
            cross=np.cross(Z,front)
            size=rng.uniform(.09,.224)
            u=np.linspace(0.,1.,6)[:,None]
            width=size*.21*np.sin(.05+u*3.)**.73
            centre=base+front*size*u+.011*Z+size*Z*(.14*(1-u)**3+.11*u**5)
            p=np.stack([centre+width*(cross-.36*Z),centre,centre-width*(cross+.29*Z)],1)
            uv=np.stack(np.broadcast_arrays(.011+.228*u,[.977,.875,.773]),2)
            m.grid(LEAF,p,uv,rng.uniform(.67,1.41)*np.array([1.45,.51,.22]))
    return m


def worn_step(seed=913):
    """The old sill cracked into short flags where the processions turn."""
    from vs_wall import _spalled
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j,edges in enumerate(([-1.13,-.41,.23,1.09],[-1.19,-.78,.11,.77,1.19],
                              [-1.04,-.23,.47,1.08])):
        for k,(a,b) in enumerate(zip(edges,edges[1:])):
            y=-.115-j*.372
            lift=.033+.029*abs(a+b)/2+.007*math.sin(2*k+j)
            _spalled(m,((a+b)/2,y,lift-.16),(b-a-.013,.361,.16),
                     .013*math.sin(a+j),.052*math.sin(k+3*j),
                     rng.uniform(.71,1.09),seed+5*j+k)
            if k:
                for i in range(7):
                    _shale(m,rng,np.array([a,y+rng.uniform(-.16,.16),.014]),
                           rng.uniform(.013,.059))
    return m
