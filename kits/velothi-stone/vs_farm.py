"""A slab barn from within, and the sleeping stage over a calf pen.

The plan leaves the middle of the barn free for the threshing. In the
round shed the first step sits just off the left side of the porch.
"""
import math
import numpy as np

import vs_tower as T
import vs_wall as W
from vs_stock import (BRZ, DARK, FLOOR, HIDE, METAL, ROPE, TRIM, WALL, WOOD,
                      Face, Mesh, Polygon, craft, damp, egg, faced, parts)
from lite import cover, rooms, works

LEVEL = 2.4


def _beam(m, a, b, w=.17, h=.19, seed=0):
    craft.member(m, a, b, w, h, DARK, f"beam{seed%2}", arris=.012, seed=seed)


def barn_room(w=8., d=8., h=4.2, rise=1.5, seed=1):
    """The matching inside of hide.barn. The door sits at y=-d/2."""
    a, b = w/2-.42, d/2-.42
    corners = np.array([(a, -b), (-a, -b), (-a, b), (a, b)])
    m = W.paving(corners[::-1], seed=seed, gone=0, kerb=False, cell=1.2)
    for i, p in enumerate(corners):
        q = corners[(i+1)%4]
        f = Face((*p, 0), (*q, 0), (*p, h), (*q, h))
        holes = []
        if not i:
            o = egg(a, 0, *T.DOOR)
            holes.append(o)
            parts.opening(m, f, o, .47, WALL, backmat=METAL, rect=lambda uv: uv*.02+.3)
            m.parts[METAL][-1] = tuple(v*.1 if k == 2 else v for k,v in enumerate(m.parts[METAL][-1]))
            T.surround(m, f, o, .24, .08, "rib")
            m.quad(FLOOR, (-.83,-b-.5,0), (.83,-b-.5,0), (.83,-b,0), (-.83,-b,0))
            m.solid((0,-b-.25,-.15),(1.66,.5,.30))
            m.solid((0,-b-.58,1.4),(1.7,.25,2.8))
            for side in (-1, 1):
                m.solid((side*(a+.8)/2,-b-.2,h/2),(a-.8,.4,h))
        else:
            # The same three cuts as the outside. The splayed cheeks catch
            # the light from the strip of hide stretched across the opening.
            for j in (-1, 0, 1):
                s = f.L/2+j*(f.L+.84)*.3
                corners2 = np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
                base = np.array([s, h-.65])
                o = base+corners2*[.32,.46]
                holes.append(o)
                outside = base+corners2*[.16,.35]
                A = f.at(*o.T)
                B = f.at(*outside.T, -.36)
                for k in range(4):
                    m.quad(WALL,A[k-1],A[k],B[k],B[k-1],None,.91)
                m.poly(HIDE,B, outside/3, .95)
            m.solid(f.at(f.L/2,h/2,-.2),(f.L,.4,h),f.yaw())
        faced(m, f, WALL, holes=holes, cuts=(.24,.78,1.3), tint=damp(0,1.4), turn=i*.26)
        # Seat the timbers on high stone shoulders clear of rising damp.
        x,y = p-np.sign(p)*.165
        m.box(WALL, (x,y,-.03), (.37,.37,2.46), col=.81)
        m.box(WALL, (x,y,2.43), (.445,.445,.15))
        m.solid((x,y,1.29),(.4,.4,2.58))
        _beam(m,(x,y,2.56),(x,y,h),.23,.23,i)
        _beam(m,(*p,h-.124),(*q,h-.124),.24,.18,i)
    # Hips meet at the same short ridge as the roof outside.
    tip = b-.85*a
    ridge = np.array([(0,-tip,h+rise),(0,tip,h+rise)])
    _beam(m,*(p-[0,0,.13] for p in ridge),.23,.23)
    for i,p in enumerate(corners):
        q = corners[(i+1)%4]
        e, f = (ridge[int(t[1]>0)] for t in (p,q))
        poly = [( *p,h), (*q,h), f]
        if not np.array_equal(e,f):
            poly.append(e)
        m.poly(FLOOR, poly, None, .85)
        _beam(m,(*p,h-.158),e-[0,0,.158],.19,.24,i)
    for j,y in enumerate((-b+.16, -b*.36, b*.36, b-.16)):
        z = h-1.09
        _beam(m,(-a-.03,y,z),(a+.03,y,z),.21,.27,j)
        peak = h+rise*min(1,(b-abs(y))/(b-tip))-.09
        _beam(m,(0,y,z),(0,y,peak),.17,.18,j)
        for side in (-1,1):
            x = side*(a-.16)
            if j in (1,2):
                _beam(m,(x,y,0),(x,y,h),.22,.22,j)
                m.solid((x,y,h/2),(.22,.22,h))
            _beam(m,(x,y,z-.78),(x-side*.78,y,z),.15,.16,j)
            _beam(m,(side*a,y,h-.1),(0,y,peak),.18,.18,j)
            _beam(m,(0,y,z+.24),(side*a*.43,y,h+(peak-h)*.57-.1),.10,.12,j)
        for x in (-a+.35,0,a-.35):
            craft.hoop(m,(x,y,z),(1,0,0),.21,.27,.12,BRZ,"strap")
            for dz in (-.07,.07):
                craft.pin(m,(x,y-.117,z+dz),(x,y+.117,z+dz),.016,BRZ,"bar")
    return m


def loft(seed=1):
    """A timber stage, 5 by 3.1 m with a 1.28 m wide open flight up its left."""
    z = LEVEL
    m = Mesh()
    lo, hi, front, back = -2.92, 2.08, -.24, 2.86
    p = np.array([lo, front-3.25])
    q = np.array([lo, front])
    width = 1.28
    shift = np.array([width,0])
    flight = (p+shift, q+shift, 0., .25, 13, z/13, p, q, np.array([0.,1.]))
    stair = rooms.Stair([], [flight], None, None, p, q, 0, z, width, [])
    run = works.stairs(stair, WOOD, risers=False, rail=.79, seed=seed, thick=.067)
    # Open treads stop at the actual board underside. Keep the same nosing
    # as the visible boards, which project slightly beyond the riser line.
    for box in run.boxes:
        box[2] += (box[5]-.067)/2
        box[5] = .067
        box[1] -= .014
        box[3] += .036
    m.add(run)
    # Match the two inclined strings and the handrail carried by the newels.
    # A tread solid alone leaves the high arris of each string unsupported.
    axis = np.array([0.,3.25,z])
    slope = axis/np.linalg.norm(axis)
    up = np.array([0.,-slope[2],slope[1]])
    for off in (.020,width-.006):
        base = np.array([lo+off,p[1],z/13*.45])
        m.hull([base+length+up*v+[u,0,0] for length in (-slope*.02,axis)
                for u in (-.021,.021) for v in (-.15,.15)])
    m.hull([(lo+width-.03+dx,y,h+dz) for dx in (-.031,.031)
            for y,h in ((p[1]-.02,z/26+.76),(front+.02,z+z/26+.76)) for dz in (-.04,.04)])
    # Rawhide wraps grip the pitched rail where hands pull up the flight.
    for i in (3,6,9,12):
        c = (lo+width-.03,p[1]-.02+i*.25,z/26+.76+i*z/13)
        craft.lashing(m,c,slope,.068,.081,5,.011,ROPE)
    for i in range(13):
        y = p[1]+i*.25
        for x in (lo+.115,lo+width-.115):
            h = (i+1)*z/13
            craft.pin(m,(x,y+.069,h-.018),(x,y+.069,h+.003),.016,BRZ,"bar")
    # Broad boards bear on cross members, with knee braces under the landing.
    corners = [(lo,front),(hi,front),(hi,back),(lo,back)]
    cover.boards_over(m,Polygon(corners),(1,0),z,WOOD,.215,.08,.97,(0,0),seed=seed)
    m.solid(((lo+hi)/2,(front+back)/2,z-.04),(hi-lo,back-front,.08))
    for x in np.linspace(lo+.1,hi-.1,5):
        _beam(m,(x,front,z-.19),(x,back,z-.19),.17,.22)
    for y in (front+.1,back-.1):
        _beam(m,(lo-.03,y,z-.16),(hi+.03,y,z-.16),.19,.17)
        for side,x in ((1,lo+.1),(-1,hi-.1)):
            _beam(m,(x,y,-.1),(x,y,z+.9),.18,.18)
            m.solid((x,y,(z+.9)/2),(.18,.18,z+.9))
            _beam(m,(x,y,z-.8),(x+side*.64,y,z-.19),.135,.14)
            for off in (.18,.27):
                craft.turned(m,(x,y,off),(0,0,1),[(-.029,.119),(.0,.139),(.029,.12)],
                             BRZ,"strap",12,1.3,cap=False)
            for off in (-.36,.71):
                craft.lashing(m,(x,y,z+off),(0,0,1),.18,.18,3,.018,ROPE)
    for start,end in [((lo+.1,front+.1),(lo+.1,back-.1)),
                      ((hi-.1,front+.1),(hi-.1,back-.1)),
                      ((lo+.1,back-.1),(hi-.1,back-.1)),
                      ((lo+width,front+.1),(hi-.1,front+.1))]:
        for t in (.42,.76):
            _beam(m,(*start,z+t),(*end,z+t),.06,.072)
        a,b = np.array(start),np.array(end)
        for c in np.linspace(a,b,round(math.dist(a,b)/1.18)+1)[1:-1]:
            _beam(m,(*c,z-.03),(*c,z+.84),.085,.085)
            craft.lashing(m,(*c,z+.68),(0,0,1),.085,.085,2,.012,ROPE)
        m.solid((*((a+b)/2),z+.398),(*(abs(a-b)+.06),.796))
    return m


def calf_pen(length=3.8, width=1.92):
    """Timber folds, tied over to keep a floating calf down. Gate faces -y.
    The held reed fences have no head hoops, gate straps or integral manger.
    """
    m = Mesh()
    half = width/2
    for y in np.linspace(0.,length,round(length/1.35)+1):
        for x in (-half, half):
            _beam(m,(x,y,-.04),(x,y,1.08),.109,.109)
            craft.lashing(m,(x,y,.89),(0,0,1),.116,.116,2,.016,ROPE)
        arch = [(half*math.cos(t),y,1.+.55*math.sin(t)) for t in np.linspace(0,math.pi,19)]
        craft.bent(m,arch,.08,.078,DARK,"beam0",up=(1,0,0),arris=.009)
    for x in (-half,half):
        for z in (.27,.6,.96):
            _beam(m,(x,-.06,z),(x,length+.06,z),.072,.091)
        m.solid((x,length/2,.52),(.13,length,1.04))
    for z in (.27,.6,.96):
        _beam(m,(-half,length,z),(half,length,z),.072,.091)
    for y in (0.,length):
        m.solid((0,y,.52),(width,.14,1.04))
    # A latched gate below the first bow.
    for j,x in enumerate(np.linspace(-half+.15,half-.15,9)):
        craft.member(m,(x,0,.14),(x,0,.98+.035*math.cos(x*6)),(width-.12)/9-.006,.058,
                     WOOD,f"board{j%4}",up=(0,1,0),arris=.007)
    for x in (-half,half):
        craft.lashing(m,(x,0,1.035),(0,0,1),.118,.118,4,.018,ROPE)
    for z in (.29,.82):
        craft.member(m,(-half,-.05,z),(half-.09,-.05,z),.047,.09,BRZ,"strap",arris=.005)
        for x in (-.73,-.30,.30,.73):
            craft.pin(m,(x,-.075,z),(x,.03,z),.014,BRZ,"bar")
    return m


def manger():
    """Low salt trough, pegged at each end. Length along y."""
    m = Mesh()
    for y in (-.55,.55):
        _beam(m,(-.32,y,.11),(.32,y,.11),.13,.22)
        m.solid((0,y,.11),(.64,.13,.22))
    for x in (-.115,.115):
        craft.member(m,(x,-.77,.24),(x,.77,.24),.23,.055,WOOD,"board1",arris=.007)
    for x in (-.24,.24):
        craft.member(m,(x,-.78,.35),(x,.78,.35),.06,.265,DARK,"beam1")
    for y in (-.74,.74):
        craft.member(m,(-.21,y,.365),(.21,y,.365),.06,.22,WOOD,"board0")
    for x in (-.24,.24):
        for y in (-.68,.68):
            craft.lashing(m,(x,y,.352),(0,1,0),.065,.27,4,.012,ROPE)
        craft.pin(m,(x,-.78,.34),(x,-.805,.34),.021,BRZ,"bar")
    m.solid((0,0,.235),(.54,1.56,.47))
    return m


def calf_light():
    """Thin stretched gut over the round light, held between two pegged hoops."""
    m = Mesh()
    c = np.array([0.,4.66,1.85])
    normal = np.array([0.,-1.,0.])
    craft.turned(m,c,normal,[(-.033,.696),(.008,.696)],BRZ,"plate",32,.6)
    a = np.linspace(0.,math.tau,33)
    edge = np.stack([np.cos(a),a*0,np.sin(a)],1)
    m.poly(HIDE,c+.013*normal+edge[:-1]*.64,[.29,.42]+edge[:-1,::2]*.058,(2.3,2.11,1.72))
    craft.turned(m,c,normal,[(-.385,.716),(.022,.735),(.068,.702),(.078,.654),
                 (.043,.601),(.01,.59),(-.385,.615)],DARK,"beam1",32,1.33,cap=False)
    craft.turned(m,c,normal,[(.064,.71),(.081,.697),(.081,.673),(.067,.663)],
                 BRZ,"strap",32,1.4,cap=False)
    for u in edge[:-1:2]:
        p = c+.687*u
        craft.pin(m,p+normal*.074,p+normal*.102,.018,BRZ,"bar")
    for side in (-1,1):
        _beam(m,(side*.5,4.66,1.13),(side*.5,5.02,1.13),.14,.125)
        _beam(m,(side*.5,4.74,1.12),(side*.5,4.74,1.47),.115,.18)
    return m


def chaff(seed=9):
    """Broken stalks collect along the sides of the trough, a few in the aisle."""
    m = Mesh()
    rng = np.random.default_rng(seed)
    for i in range(155):
        side = (-1)**i
        x = side*(.26+min(1.32,rng.exponential(.31)))
        y = rng.uniform(-.91,.91)
        a = rng.uniform(0,math.tau)
        u = np.array([math.cos(a),math.sin(a),0])
        v = np.cross([0,0,1],u)
        p = np.array([x,y,.0025+rng.uniform(0,.005)])
        w = rng.uniform(.002,.007)*v
        d = rng.uniform(.031,.134)*u
        m.quad(WOOD.mat,p-d-w*.27,p+d-w,p+d+w*.57,p-d+w*.11,
               [(0,0),(.2,0),(.2,.025),(0,.025)],(rng.uniform(.84,1.38),.86,.55))
    return m


def barn_dado(length=7.16,door=False,seed=55):
    """High water mark on two courses of dressed stone with a projecting drip."""
    from vs_stock import BRINE, TRIM, row
    m=Mesh()
    rng=np.random.default_rng(seed)
    for lo,hi in ([(-length/2,-.985),(.985,length/2)] if door else [(-length/2,length/2)]):
        for k,(bottom,top,depth) in enumerate(((-.031,.34,.112),(.34,.73,.085),(.731,.837,.145))):
            joints=np.linspace(lo,hi,round((hi-lo)/.96)+1)
            joints[1:-1]+=rng.uniform(-.167,.167,len(joints)-2)
            for a,b in zip(joints,joints[1:]):
                u=np.linspace(0,1,17)
                x=a+.005+(b-a-.01)*u
                y=np.array([.04,-depth+.032,-depth,-depth,-depth+.023,.03])[:,None]
                z=np.array([bottom,bottom+.005,bottom+.029,top-.028,top-.005,top])[:,None]
                wear=rng.uniform(.001,.021,len(x))+.026*np.cos(21*x)**16
                y=y+wear*np.array([0.,.51,.48,.83,.66,0])[:,None]
                z=z+wear*np.array([0.,.1,.26,-.23,-.12,0])[:,None]
                q=np.stack(np.broadcast_arrays(x,y,z),2)
                if k==2:
                    uv=np.stack(np.broadcast_arrays(x/2,row("plain",np.linspace(.95,.05,6)[:,None])),2)
                    m.grid(TRIM,q,uv,[.73,.68,.57])
                else:
                    uv=np.stack(np.broadcast_arrays(.52*x,.25+(z-.27)*.68),2)
                    wet=np.clip(z+.53+.14*np.sin(9*x+seed)+.11*np.cos(37*x),.36,1.43)
                    m.grid(BRINE,q,uv,wet[...,None]*[.91,.98,1.14])
                for edge in (q[:,0],q[:,-1]):
                    m.poly(WALL,edge,None,.53)
    return m


def barn_pier(seed):
    """Bonded corner blocks, broad capital and an iron shoe under the post."""
    from vs_crook import _basalt
    rng=np.random.default_rng(seed)
    m=Mesh()
    for j in range(8):
        w=(.58,.53,.49,.51,.47,.48,.54,.64)[j]
        W._spalled(m,(0.,0.,j*.319-.014),(w,w,.333),rng.uniform(-.022,.022),0,
                   rng.uniform(.81,1.18),seed*9+j)
    _basalt(m,seed)
    for z in (.18,2.39,2.62):
        width=.235 if z>2.6 else .57
        craft.hoop(m,(0,0,z),(0,0,1),width,width,.084,BRZ,"strap")
    return m


def vent(seed):
    """Splayed stone jambs with a projecting sill below the hide vent."""
    from vs_crook import _basalt
    m=Mesh()
    for j,(z,width,depth) in enumerate(((-.61,1.04,.46),(-.494,.93,.33),(.463,.97,.34))):
        W._spalled(m,(0,0,z),(width,depth,.119),0.,0.,.94,seed+j)
    for side in (-1,1):
        for j in range(3):
            W._spalled(m,(side*.381,.008,-.43+.296*j),(.161,.245,.295),0,0,1.,seed+5+j+side)
    return _basalt(m,seed)


def tie_shoes(span=7.16,seed=8):
    """Straps round a tie, cheek plates on both feet of its braces."""
    m=Mesh()
    for x in (-span/2+.35,0.,span/2-.35):
        for d in (-.067,.067):
            craft.hoop(m,(x+d,0.,0.),(1,0,0),.249,.306,.026,BRZ,"bar")
        for y in (-.134,.134):
            for dz in (-.068,.068):
                craft.turned(m,(x,y,dz),(0,np.sign(y),0),[(0,.033),(.029,.034),(.037,.022)],
                             BRZ,"plate",8,1.31)
    for s in (-1,1):
        x=s*(span/2-.16)
        for k in (.16,.63):
            p=np.array([x-s*k,0,k-.78])
            craft.hoop(m,p,(-s,0,1),.182,.196,.096,BRZ,"strap")
            craft.pin(m,p-[0,.112,0],p+[0,.112,0],.025,BRZ,"plate")
        for y in (-.102,.102):
            craft.member(m,(x,y,-.59),(x-s*.59,y,0),.035,.041,DARK,"board2",arris=.006)
    return m


def brace_saddle(peak,width=3.58):
    """Tusk-tenoned seats on either side of the central king post."""
    m=Mesh()
    for s in (-1,1):
        start=np.array([0.,0.,.24])
        end=np.array([s*width*.43,0.,4.2+(peak-4.2)*.57-.1-3.11])
        brace=end-start
        for y in (-.074,.074):
            craft.member(m,(0,y,.14),(s*.64,y,.14),.109,.167,DARK,"beam1",arris=.017)
            craft.member(m,(s*.086,y,.12),(s*.086,y,.59),.126,.121,WOOD,"beam1",arris=.016)
            craft.member(m,(s*.165,y,.205),start+.31*brace+[0,y,0],
                         .107,.127,WOOD,"beam0",arris=.011)
            slope=np.array([s*.29,0.,(4.10-peak)*.29/width])
            q=end+[0,y,.014]
            craft.member(m,q-slope,q+slope,.121,.161,DARK,"beam1",arris=.015)
            craft.member(m,q-.236*brace,q,.103,.127,WOOD,"beam1",arris=.014)
        for p in (start+brace*.19,end-.124*brace):
            craft.hoop(m,p,brace,.312,.173,.06,BRZ,"strap")
            craft.pin(m,p-[0,.19,0],p+[0,.19,0],.026,BRZ,"plate")
        for dx in (.16,.47):
            craft.pin(m,(s*dx,-.168,.14),(s*dx,.168,.14),.026,BRZ,"bar")
    return m


def ceiling(a=3.58,b=3.58,h=4.2,rise=1.5,seed=9):
    """Four pitches of staggered stone, with a chipped return into every joint."""
    from vs_stock import BRINE,Z
    m=Mesh()
    rng=np.random.default_rng(seed)
    tip=b-.85*a
    for face in range(4):
        s=(-1)**face
        for j in range(6):
            count=max(1,round((1-(j+.5)/6)*8)+(1 if face<2 else 0))
            cuts=np.linspace(0,1,count+1)
            cuts[1:-1]+=rng.uniform(-.16,.16,count-1)/count
            for k in range(count):
                # Each ring runs clockwise when seen from above.
                lo,hi=cuts[k]+.008/count,cuts[k+1]-.008/count
                top,bottom=(j+.983)/6,(j+.014)/6
                edges=np.array([[lo,bottom],[hi,bottom],[hi,top],[lo,top]])
                t=np.linspace(0,1,5,endpoint=False)[:,None,None]
                u,v=((1-t)*edges+t*np.roll(edges,-1,axis=0)).transpose(2,1,0).reshape(2,-1)
                if face<2:
                    x=s*a*(1-v)
                    y=(u*2-1)*(b*(1-v)+tip*v)
                else:
                    x=(u*2-1)*a*(1-v)
                    y=s*(b*(1-v)+tip*v)
                z=h+rise*v-rng.uniform(.009,.058)+rng.uniform(-.012,.012,len(v))
                p=np.stack([x,y,z],1)
                if np.cross(p[5]-p[0],p[10]-p[0])[2]>0:
                    p=p[::-1]
                loss=rng.uniform(.026,.117,len(p))
                loss[rng.integers(len(p))]=.22
                inset=(p.mean(0)-p)*loss[:,None]
                rim=np.array([p+inset-Z*.036,p+inset*.31-Z*.022,p,p+Z*.213])
                loop=np.r_[0:len(p),0]
                uv=np.stack(np.broadcast_arrays(np.arange(len(loop))*.05,
                           np.array([.78,.73,.68,.44])[:,None]),2)
                m.grid(BRINE,rim[:,loop],uv,np.repeat(np.array([1.28,.96,.71,.47])[:,None],len(loop),1),flip=True)
                lid=rim[0]
                centre=lid.mean(0)-Z*.006
                tris=np.stack([lid,np.roll(lid,-1,0),np.broadcast_to(centre,lid.shape)],1)
                m.tris(BRINE,tris,tris[...,:2]*.48+rng.random(2),rng.uniform(.79,1.31))
    return m


def worn_floor(seed):
    """Two wheel tracks, shallower and wider where carts stop to unload."""
    from vs_stock import noise2
    m=Mesh()
    rng=np.random.default_rng(seed)
    from vs_scarp import _shale
    edges=np.linspace(-3.55,3.55,7)
    edges[1:-1]+=rng.uniform(-.171,.171,5)
    for j,(south,north) in enumerate(zip(edges,edges[1:])):
        cuts=np.linspace(-3.55,3.55,7)
        cuts[1:-1]+=rng.uniform(-.32,.32,5)
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            # Concentrate samples in the short bevel around the worn centre.
            t=.5+.5*np.sin(np.linspace(-math.pi/2,math.pi/2,22))
            x,y=np.meshgrid(a+.006+t*(b-a-.012),south+.006+t*(north-south-.012))
            x+=.024*np.sin(y*4.2+j)+.006*np.sin(y*19)
            y+=.019*np.sin(3*x)+.014*np.sin(x*6.3)
            dx=np.minimum(x-x[:,:1],x[:,-1:]-x)
            dy=np.minimum(y-y[:1],y[-1:]-y)
            rim=np.minimum(dx,dy)
            d=abs(x-.125*np.sin(y+.7))-.535
            track=np.exp(-(d/(.128+.047*np.sin(.41*y+.91)))**2)
            lip=np.exp(-((abs(d)-.158)/.059)**2)
            grit=noise2(x*18,y*18,33)
            worn=noise2(3*x,3*y,42)
            fracture=np.exp(-((dx+dy)/rng.uniform(.087,.22))**2)
            # Fractures run inward from a single edge. Keep the middle
            # of each flag level and constrain the bevel to a few cm.
            crack=dx+.18*dy+.057*grit-.17
            split=np.exp(-(crack/.032)**2)*np.clip(.92-2.1*dy,0,1)
            pits=np.clip((-grit-.31)*2.6,0.,1.)*(1-track)*rng.uniform(.16,1.15)
            chip=np.clip(1-rim/(.032+.014*worn),0.,1.)
            z=rng.uniform(.042,.065)-chip*(.061+.032*grit)-fracture*.041
            z+=.0015*grit+.002*worn-.012*track-.024*split-.013*pits
            q=np.stack([x,y,z],2)
            # Sample bare basalt in metres. The sloping salt band stays
            # below the exposed face. Vary direction between adjacent flags.
            from vs_stock import BRINE
            u,v=(x,y) if (i+j)%2 else (y,-x)
            scale=min(.49,.58/max(np.ptp(u),np.ptp(v)))
            uv=np.stack([u*scale+rng.random(),.58+(v-v.mean())*scale],2)
            colour=np.clip(.95+.21*worn-.29*track+.13*lip-.43*split+.083*grit-.52*chip-.26*pits,.13,1.41)
            m.grid(BRINE,q,uv,colour[...,None]*[.69,.68,.73],False)
            for row in range(2,17,3):
                for col in np.flatnonzero(lip[row]>.62):
                    origin=q[row,col].copy()
                    origin[2]-=.006
                    _shale(m,rng,origin,rng.uniform(.014,.031))
            for k in range(7):
                origin=q[rng.integers(1,4),rng.integers(1,5)].copy()
                origin[2]=.007
                _shale(m,rng,origin,rng.uniform(.019,.051))
    return m


def bolt_trim():
    """Swaged collars, drop finial and a second scroll behind the lantern hook."""
    from vs_stock import Z,tube
    m=Mesh()
    for h,r in ((-.803,.093),(-.393,.102)):
        craft.turned(m,(0,-.76,h),Z,[(-.019,r),(.004,r+.026),(.028,r+.017),
                     (.045,r*.74)],BRZ,"plate",16,1.29)
    craft.turned(m,(0,-.76,-.81),-Z,[(0,.05),(.036,.071),(.08,.034),(.11,.009)],
                 BRZ,"bar",12)
    for side in (-1,1):
        t=np.linspace(0,math.tau*1.36,26)
        r=np.linspace(.019,.148,len(t))
        p=np.c_[t*0+side*.032,-.158+r*np.cos(t),-.324+r*np.sin(t)]
        tube(m,METAL,np.vstack([p,[0,-.216,-.506]]),.016,6,1.39)
    return m


def seasoning(seed):
    """Wandering checks in both faces of a tie, with small oak pins at the braces."""
    from vs_stock import tube
    m=Mesh()
    rng=np.random.default_rng(seed)
    for side in (-1,1):
        for j in range(19):
            t=np.linspace(0.,1.,11)
            x=rng.uniform(-3.34,2.19)+t*rng.uniform(.24,1.06)
            z=rng.uniform(-.091,.092)+.009*np.sin(t*6+j)+rng.uniform(-.004,.004,len(t))
            p=np.c_[x,t*0+side*.105,z]
            tube(m,DARK.mat,p,.002+.006*np.sin(math.pi*t),4,.21)
            if j%3==0:
                root=p[4]
                tube(m,DARK.mat,[root,root+[.071,0,.016],root+[.148,0,.023]],[.005,.004,.001],4,.31)
        for x in (-2.84,-2.71,-.19,.19,2.71,2.84):
            craft.turned(m,(x,side*.093,0),(0,side,0),[(0,.036),(.042,.034),(.049,.026)],
                         WOOD,"end",8,.79)
    return m


def barn_lip():
    from vs_stock import BRINE
    m=Mesh()
    x,y=np.meshgrid(np.linspace(-.83,.83,81),np.linspace(-.12,.225,17))
    d=abs(x+.031)-.535
    wear=np.exp(-(d/.102)**2)
    z=.102-.042*wear-.094*((y-.052)/.173)**6+.008*np.sin(31*x)+.004*np.cos(57*x+y*9)
    p=np.stack([x,y,z],2)
    col=(.78-.5*wear)[...,None]*[.79,.84,.87]
    m.grid(BRINE,p,p[...,:2]*.51+[0,.72],col,True)
    return m


def corbels(span=7.16):
    """Shouldered oak seats carry the outer end of each diagonal under the tie."""
    m=Mesh()
    for sign in (-1,1):
        x=sign*(span*.5-.16)
        for y in (-.078,.078):
            craft.member(m,(x-sign*.08,y,-.119),(x-sign*1.09,y,-.119),
                         .131,.143,DARK,"beam1",arris=.017)
            craft.member(m,(x,y,-.953),(x,y,-.195),.139,.195,WOOD,"beam0",arris=.019)
            craft.member(m,(x-sign*.071,y,-.689),(x-sign*.692,y,-.082),
                         .098,.168,WOOD,"beam0",arris=.013)
        for a,b in ((.126,-.126),(.21,-.57),(.626,-.146),(.974,-.12)):
            c=np.array([x-sign*a,0,b])
            craft.hoop(m,c,(1,0,0) if b>-.3 else (-sign,0,1),.314,.197,.052,BRZ,"strap")
            craft.pin(m,c-[0,.182,0],c+[0,.182,0],.028,BRZ,"plate")
    return m


def calf_sill(seed=43):
    """Independent wedge stones and a bearing shelf around the pegged round light."""
    from vs_stock import BRINE,Z,tube
    rng=np.random.default_rng(seed)
    m=Mesh()
    c=np.array([0.,4.66,1.85])
    for i in range(18):
        a=np.linspace(i+.019,i+.981,6)*math.tau/18
        out=np.stack([np.cos(a),a*0,np.sin(a)],1)
        r=np.array([.713,.718,.749,.881,.925,.931])[:,None]+rng.uniform(-.014,.014,(6,6))
        depth=np.array([.21,-.034,-.081,-.069,-.027,.35])[:,None]+rng.uniform(-.017,.017,r.shape)
        p=c+r[...,None]*out+depth[...,None]*[0,1,0]
        uv=np.stack([.63*p[...,0],.62+.48*(p[...,2]-p[...,2].mean())],2)
        m.grid(BRINE,p,uv,rng.uniform(.76,1.44),back=True)
        for edge in (p[:,0],p[:,-1]):
            m.poly(WALL,edge,None,.51)
    for x in (-.36,.36):
        W._spalled(m,(x,4.739,.846),(.712,.68,.203),0,0,1.17,seed+round(10*x))
    for r in (.608,.65):
        a=np.linspace(0,math.tau,46)
        tube(m,METAL,c+np.stack([r*np.cos(a),a*0-.068,r*np.sin(a)],1),.019,6,1.45)
    return m


def crown_socket():
    """A double rolled collar and a pinned shoe at the end of every spar."""
    from vs_stock import Z,tube
    m=Mesh()
    for r,z in ((.524,-.168),(.553,-.106),(.424,-.211),(.374,-.204)):
        t=np.linspace(0,math.tau,49)
        tube(m,METAL,np.c_[r*np.cos(t),r*np.sin(t),t*0+z],.024,6,(1.31,1.04,.69))
    # The chain is pinned beneath a crossbar spanning the smoke hole.
    craft.member(m,(-.514,0,-.188),(.514,0,-.188),.104,.092,BRZ,"strap",arris=.013)
    craft.turned(m,-.161*Z,-Z,[(0,.082),(.06,.11),(.107,.085),(.129,.046)],BRZ,"plate",12)
    for j in range(14):
        a=math.pi/2+(2*j+1)*math.pi/14
        n=np.array([math.cos(a),math.sin(a),0])
        p=.61*n-.101*Z
        craft.member(m,p-.116*n,p+.132*n,.146,.126,BRZ,"strap",arris=.014)
        craft.turned(m,p,-Z,[(0,.059),(.107,.072),(.125,.084),(.159,.062),(.184,.037),(.194,.011)],BRZ,"plate",9,1.36)
    return m


def bedding(seed):
    """Broken rushes tangled round the runners, leaving the salt within reach."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for i in range(630):
        side=(-1)**i
        x=side*(.27+rng.exponential(.139))
        y=rng.uniform(-.93,.93)
        inside=i<360
        if inside:
            # Pile fodder at both ends of the trough. Keep the middle
            # clear for the salt. A stalk can turn over only above the lip.
            x=rng.uniform(-.131,.131)
            y=side*rng.uniform(.409,.654)
        a=rng.uniform(-1.12,1.12)
        u=np.array([math.sin(a),math.cos(a),0])
        v=np.array([math.cos(a),-math.sin(a),0])
        t=np.linspace(-1.,1.,11)[:,None]
        if inside:
            p=[x,y,.268]+u*t*rng.uniform(.051,.141)
            p[:,0]=np.clip(p[:,0],-.18,.18)
            p[:,1]=side*np.clip(side*p[:,1],.339,.679)
            p[:,2]+=rng.uniform(.11,.254)*(1-t[:,0]**2)
            p+=v*.013*np.sin(t*5)
        else:
            p=[x,y,.003]+u*t*rng.uniform(.046,.186)+v*t*t*rng.uniform(-.044,.044)
            p[:,2]+=rng.uniform(.004,.036)*np.sin(math.pi*(t[:,0]+1)/2)**rng.uniform(.7,3.)-.002
            p[:,2]+=rng.uniform(-.005,.005)*np.sin(6*t[:,0])
        width=rng.uniform(.002,.006)*v*(1-.83*t*t)
        q=np.stack([p-width,p+width],1)
        uv=np.stack(np.broadcast_arrays([.1,.146],.52+.32*t),2)
        m.grid(DARK.mat,q,uv,np.array([2.24,1.93,1.07])*rng.uniform(.63,1.38),back=True)
    return m


def rail_ends():
    """Loose whipping ends below the front rail. Copper protects the tread corners."""
    from vs_stock import Z,tube
    m=Mesh()
    rng=np.random.default_rng(66)
    for x in (-2.82,1.98):
        for h in (2.04,3.11):
            t=np.linspace(0.,1.,17)
            for s in (-1,1):
                p=np.c_[x+.063*s+.031*np.sin(t*5),-.24-.049*np.sin(4*t),h-.21*t]
                tube(m,ROPE.mat,p,.016-.009*t,5,(1.26,.87,.52))
                for k in range(4):
                    tip=p[-1]+np.c_[t*rng.uniform(-.05,.05),.02*np.sin(t*6+k),-t*rng.uniform(.03,.12)]
                    tube(m,ROPE.mat,tip,.004-.003*t,3)
    for i in range(13):
        y=-3.49+i*.25
        z=(i+1)*LEVEL/13
        for x in (-2.77,-1.79):
            craft.member(m,(x-.071,y,z-.023),(x+.071,y,z-.023),.041,.049,
                         BRZ,"strap",arris=.005)
    return m


def tread_guards(seed=433):
    """Split oak nosings worn through in the middle of the run."""
    from vs_stock import Z,tube
    m=Mesh()
    rng=np.random.default_rng(seed)
    for i in range(13):
        c=np.array([-2.28,-3.49+i*.25,(i+1)*LEVEL/13])
        x=np.linspace(-.592,.592,39)
        wear=np.exp(-((x-rng.uniform(-.14,.14))/.238)**2)
        lip=.05-.037*wear+rng.uniform(-.005,.005,len(x))
        for j in rng.integers(1,38,4):
            lip[j]*=.55
        y,z=np.array([[.018,-.06],[-.74,-.06],[-1.,-.049],[-1.,-.019],[-.64,-.004],[.47,-.003]]).T
        p=c+np.stack(np.broadcast_arrays(x,lip*y[:,None]-.015,z[:,None]-.018*wear),2)
        uv=np.stack(np.broadcast_arrays(x*.68,WOOD.v("board"+str(i%4),np.linspace(.16,.77,6)[:,None])),2)
        tone=(.74+.39*wear+rng.uniform(-.08,.08,p.shape[:2]))[...,None]*[1.,.89,.71]
        m.grid(WOOD.mat,p,uv,tone)
        # Exposed end-grain splits along the length of each tread.
        for j in range(4):
            k=rng.integers(1,30)
            sliver=p[2,k:k+7]+Z*rng.uniform(.004,.018)-[0,.001,0]
            tube(m,DARK.mat,sliver,np.linspace(.004,.001,len(sliver)),3,.38)
    return m


def newel_ends(seed=872):
    """Square shoulders below split caps and lashings on the four posts."""
    from vs_stock import Z,tube
    m=Mesh()
    rng=np.random.default_rng(seed)
    for x in (-2.82,1.98):
        for y in (-.14,2.76):
            c=np.array([x,y,LEVEL+.9])
            craft.turned(m,c,Z,[(-.088,.131),(-.057,.142),(-.036,.127),
                         (.01,.123),(.043,.096),(.055,.069)],DARK,"beam1",8)
            craft.turned(m,c,Z,[(-.061,.141),(-.041,.143),(-.032,.122)],BRZ,"strap",9)
            for i in range(8):
                a=i*math.pi/4
                u=np.array([math.cos(a),math.sin(a),0])
                tube(m,DARK.mat,[c+.048*Z+.071*u,c+.04*Z+.09*u,
                                 c+rng.uniform(.048,.102)*Z+.094*u],[.014,.012,.002],4,.67)
            for j in range(7):
                t=np.linspace(0,1,11)
                p=c+np.c_[rng.uniform(-.07,.07)+.041*np.sin(5*t+j),
                          -.105-.061*np.sin(4*t),-.165-t*rng.uniform(.08,.32)]
                tube(m,ROPE.mat,p,.007-.005*t,4,(1.49,.97,.59))
    return m


def fodder(seed):
    """Split rim guards with a fringe of hay trapped under the two end bindings."""
    from vs_stock import Z,tube,ASH
    m=Mesh()
    rng=np.random.default_rng(seed)
    for side in (-1,1):
        x=.238*side
        for i in range(5):
            y=-.777+.31*i
            craft.member(m,(x,y,.486),(x,y+.306,.486+rng.uniform(-.01,.012)),
                         .074,.046,WOOD,"beam1",arris=.01,seed=i)
        for y in (-.66,.66):
            craft.bind(m,(x,y,.48),(0.,1.,0.),.047,3,ROPE,rope=.009,sides=7)
        # Only the end pockets hold chaff. Keep the measured salt area clear.
        for j in range(142):
            a=rng.uniform(-.19,.19)
            start=np.array([a,side*rng.uniform(.43,.69),.258])
            t=np.linspace(0,1,7)
            end=np.array([rng.uniform(-.214,.214),side*rng.uniform(.34,.73),rng.uniform(.31,.461)])
            path=start+(end-start)*t[:,None]+np.sin(math.pi*t[:,None])*rng.uniform(.021,.156)*Z
            tube(m,ASH,path,.004-.003*t,3,np.array([1.31,.83,.31])*rng.uniform(.59,1.27))
    return m


def calf_lock(seed=74):
    """Two strap hinges, a pegged drop latch and the ends of the gate lashings."""
    from vs_stock import Z,tube,ASH
    rng=np.random.default_rng(seed)
    m=Mesh()
    for z in (.29,.82):
        for x in (-.95,.95):
            c=np.array([x,-.083,z])
            craft.turned(m,c,Z,[(-.118,.023),(-.102,.038),(-.085,.028),(.077,.029),
                         (.084,.045),(.131,.043),(.147,.012)],BRZ,"plate",9)
            for dz in (-.058,.0,.053):
                craft.turned(m,c+dz*Z,Z,[(-.024,.037),(-.018,.042),(.016,.041),(.023,.037)],
                             BRZ,"strap",9)
                dx=-np.sign(x)*(.21 if dz==0 else .047)
                craft.member(m,c+dz*Z,c+dz*Z+[dx,0,0],.035,.047,BRZ,"plate",arris=.004)
        for x in (-.79,-.61,.61,.79):
            craft.turned(m,(x,-.064,z),(0,-1,0),[(0,.037),(.021,.036),(.025,.024),
                         (.031,.026),(.047,.011)],BRZ,"plate",7)
    craft.member(m,(.68,-.104,.76),(.89,-.104,.93),.045,.058,DARK,"beam0",arris=.009)
    for side in (-1,1):
        for k in range(3):
            t=np.linspace(0.,1.,13)
            a=rng.uniform(-.07,.07)
            centre=np.array([side*.959+a,-.078,1.014])
            strand=centre+np.c_[.026*np.sin(8*t+k),-.073*np.sin(3*t),-t*rng.uniform(.121,.36)]
            tube(m,ASH,strand,.014-.006*t,5,(.97,.67,.34))
            for j in range(5):
                w=strand[-1]+np.c_[t*rng.uniform(-.042,.042),.012*np.sin(j+6*t),-t*rng.uniform(.04,.11)]
                tube(m,ASH,w,.004-.003*t,3,(1.13,.77,.39))
    return m


def landing_joints():
    """A shoe on each knee brace and two bolted cheeks retain the upper beam."""
    from vs_stock import Z
    m=Mesh()
    for x,side in ((-2.82,1),(1.98,-1)):
        for y in (-.14,2.76):
            base=np.array([x,y,LEVEL-.8])
            axis=np.array([side*.64,0.,.61])
            for f in (.235,.754):
                c=base+axis*f
                # Lay the cord directly against the square, easing each corner.
                from vs_stock import ASH,tube,unit
                u=unit(axis)
                yaxis=np.array([0.,1.,0.])
                v=np.cross(u,yaxis)
                theta=np.linspace(0.,8*math.pi,81)
                a,b=np.cos(theta),np.sin(theta)
                radius=.083/(a**8+b**8)**.125
                path=c+np.linspace(-.059,.059,len(a))[:,None]*u+radius[:,None]*(a[:,None]*yaxis+b[:,None]*v)
                path[0]-=.024*yaxis
                path[-1]-=.022*yaxis
                tube(m,ASH,path,.016,7,(.85,.59,.29))
                for k in range(3):
                    t=np.linspace(0,1,9)
                    end=path[10]+np.c_[.018*np.sin(k+t*5),-.019*np.sin(2*t+k),-.084*t]
                    tube(m,ASH,end,.004-.003*t,3,(1.14,.83,.37))
            for t in (-1,1):
                p=base+[0,t*.102,0]
                craft.member(m,p,p+Z*.79,.047,.149,BRZ,"strap",arris=.009,up=(0,1,0))
                craft.member(m,p+.59*Z,p+[side*.46,0,.59],.05,.103,BRZ,"strap",arris=.008)
                for dx,z in ((0,.043),(0,.246),(0,.594),(.22,.59),(.41,.59)):
                    craft.turned(m,p+[side*dx,0,z],(0,t,0),
                                 [(0,.037),(.035,.039),(.042,.023),(.056,.018)],BRZ,"plate",8)
    return m


def watch_rail():
    """Split uprights clamped to the back rail. The lantern clears the drying cloth."""
    from vs_stock import Z,tube,CLOTH,DYES
    m=Mesh()
    for x in (-1.99,.91):
        _beam(m,(x,2.72,LEVEL),(x,2.72,4.36),.087,.079)
        for z in (LEVEL+.41,LEVEL+.77,4.23):
            craft.bind(m,(x,2.72,z),Z,.067,4,ROPE,rope=.013,sides=7)
    _beam(m,(-2.09,2.72,4.24),(1.01,2.72,4.24),.077,.075)
    _beam(m,(-1.28,2.79,4.24),(-1.28,2.12,4.24),.063,.064)
    craft.turned(m,(-1.28,2.19,4.16),Z,[(0,.038),(.046,.051),(.122,.028)],BRZ,"plate",9)
    for i,(x,w,d) in enumerate(((-.51,.73,.91),(.31,.64,.64))):
        u=np.linspace(-1,1,39)
        v=np.r_[np.linspace(-1,-.07,11),np.linspace(-.06,.06,9),np.linspace(.07,1,17)]
        U,V=np.meshgrid(u,v)
        gather=np.sin(19*U+V*1.63+i)+.31*np.cos(27*U-3*V)
        X=x+w*.5*U+.029*V*V*np.sin(7*V+i)
        Y=2.72-.062*np.tanh(36*V)-V*V*(.026*gather+.051)*np.sign(V)
        H=4.302-np.maximum(abs(V)-.048,0)*np.where(V>0,d,.47)+.017*abs(V)*gather
        p=np.stack([X,Y,H],2)
        uv=np.stack([.33+.19*U,DYES.v(("red","ash")[i],(.30+.175*V) if i==0 else .53+.28*V)],2)
        col=(.83+.14*gather-.12*V)[...,None]*[1.12,.84,.61]
        m.grid(CLOTH,p,uv,col)
        tube(m,ROPE.mat,p[-1],.009,4,(1.38,.78,.36))
        for j,c in enumerate(p[-1,::2]):
            tube(m,ROPE.mat,[c,c-.035*Z,c-.061*Z+[.006,.009,.017*math.sin(j)]],
                 [.007,.006,.003],4,(1.3,.92,.56))
    return m


def stringer_repairs(seed=48):
    """Split string held by copper dogs. Bind only the rubbed handholds between posts."""
    from vs_stock import ASH,tube,unit
    m=Mesh()
    rng=np.random.default_rng(seed)
    delta=np.array([0.,3.25,LEVEL])
    x=np.array([1.,0.,0.])
    u=unit(delta)
    v=np.cross(x,u)
    origin=np.array([-1.646,-3.49,.45*LEVEL/13])
    # A stepped check along the lower part of the grain, held closed
    # by the straps. The surface of the string lies .021 beyond its axis.
    for j in range(8):
        t=np.linspace(.024+j*.103,.143+j*.103,17)
        offset=rng.uniform(-.097,.091)+rng.uniform(-.007,.007,len(t))
        p=origin+.023*x+t[:,None]*delta+offset[:,None]*v
        tube(m,ASH,p,.001+.005*np.sin(math.pi*np.linspace(0,1,len(t))),4,(.12,.064,.035))
    for j in (1,3,7,11):
        c=origin+(j+.19)*delta/13
        craft.member(m,c+.026*x-.139*v,c+.026*x+.139*v,.062,.018,BRZ,"strap",up=x,arris=.004)
        for side in (-1,1):
            p=c+side*.109*v
            craft.turned(m,p,x,[(0,.023),(.039,.026),(.046,.017),(.056,.008)],BRZ,"plate",7)
    for j in (1,4,7,10):
        c=np.array([-1.67,-3.51,LEVEL/26+.76])+np.array([0,3.29,LEVEL])*(j+.45)/13
        for k in range(3):
            phi=np.linspace(0,math.tau*6,61)+k*math.tau/3
            q=c+np.linspace(-.154,.154,len(phi))[:,None]*u+.046*(np.sin(phi)[:,None]*v+np.cos(phi)[:,None]*x)
            tube(m,ASH,q,.009,5,(.81,.49,.21) if k!=1 else (.44,.22,.12))
        for side in (-1,1):
            craft.turned(m,c+side*.15*u,u,[(-.013,.048),(-.009,.062),(.012,.059),(.019,.043)],
                         BRZ,"plate",10)
    return m


def hood_stones(seed=73):
    """A second arch takes the shoulder load above the round calf-shed windows."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    for i in range(11):
        a=(i+.5)*math.pi/11
        centre=np.array([.951*math.cos(a),4.696,1.85+.951*math.sin(a)])
        # Lay a chipped block on its end, tangent to the ring.
        part=Mesh()
        W._spalled(part,(0,0,-.109),(.257,.392,.212),.0,rng.uniform(-.041,.041),
                   rng.uniform(.76,1.12),seed*7+i)
        rot=np.array([[math.sin(a),0,-math.cos(a)],[0,1.,0],[math.cos(a),0,math.sin(a)]])
        for sheet,rows in part.parts.items():
            for p,uv,c,n in rows:
                m.tris(sheet,centre+p@rot,uv,c,n@rot)
    return m


def window_pier(seed):
    """Splayed supports from the window seat to the first hide hoop."""
    from vs_stock import Z,tube
    from vs_crook import _basalt
    m=Mesh()
    rng=np.random.default_rng(seed)
    for j in range(8):
        w=(.45,.385,.33,.277,.232,.257,.319,.374)[j]
        W._spalled(m,(0.,4.879,j*.314-.019),(w,.529,.321),
                   rng.uniform(-.052,.052),0.,rng.uniform(.86,1.18),seed*9+j)
    _basalt(m,seed)
    for z in (.23,2.32,2.41):
        craft.hoop(m,(0,4.879,z),Z,.396,.55,.042,BRZ,"strap")
    # Copper shoe reaches up behind the spar.
    craft.member(m,(0,4.89,2.46),(0,4.81,2.804),.18,.211,DARK,"beam0",arris=.024)
    for z in (2.53,2.64):
        craft.turned(m,(0,4.77,z),(0,-1,0),[(-.061,.046),(.046,.032),(.066,.016)],BRZ,"plate",8)
    # A nail and a metal washer catch the ends in front of the blocks.
    for z in (2.395,2.43):
        craft.member(m,(-.148,4.55,z),(.148,4.55,z),.225,.041,BRZ,"strap",arris=.006)
    # Ends left when the sinew is renewed.
    for j in range(4):
        t=np.linspace(0,1,13)
        x=rng.uniform(-.096,.096)
        p=np.c_[x+.026*np.sin(8*t+j),4.486-.079*np.sin(3*t),2.41-t*rng.uniform(.24,.57)]
        tube(m,ROPE.mat,p,.014-.01*t,5,(1.22,.87,.48))
    return m


def watch_throw():
    """Striped guard cloth folded over the front rail to protect its edge."""
    from vs_stock import CLOTH,DYES,tube
    m=Mesh()
    u,v=np.meshgrid(np.linspace(-1,1,45),np.linspace(-1,1,39))
    wave=np.sin(14*u+1.4*v)+.36*np.cos(25*u-4*v)
    p=np.stack([.342+.584*u+.037*v*wave,-.14-.072*np.tanh(v*16)-.044*wave*v*v,
                LEVEL+.835-.641*abs(v)+.041*np.sin(u*9)*v*v+.038*wave*v],2)
    uv=np.stack([.5+.41*u,DYES.v("dark",.51+.445*v)],2)
    m.grid(CLOTH,p,uv,(1.21+.27*wave)[...,None]*[1.4,1.14,.73])
    tube(m,ROPE.mat,p[-1],.012,5,(1.36,.91,.57))
    for j,c in enumerate(p[-1]):
        tube(m,ROPE.mat,[c,c+[0,-.012,-.04],c+[.014,-.022,-.092+.031*math.cos(j)]],
             [.008,.007,.002],4,(1.31,.96,.63))
    return m


def sill_skirt(seed):
    """Gathered protective hem below each skin at the stone bearing."""
    from vs_stock import ASH,Z,tube
    m=Mesh()
    rng=np.random.default_rng(seed)
    u,v=np.meshgrid(np.linspace(-1,1,57),np.linspace(0,1,12))
    scallop=np.abs(np.sin(math.pi*(u+1)*2))**.72
    ripple=np.sin(36*u+3*v)*.023+.017*np.sin(19*u-3*v)
    x=u*1.114
    y=4.983-.093*np.sin(math.pi*v)+ripple+.064*v**5
    z=1.385-v*(.246+.131*scallop+.052*np.sin(9*u+seed)+ripple)
    p=np.stack([x,y,z],2)
    uv=np.stack([u*.61,v*.131],2)
    tint=(.82+3*ripple-.36*v)[...,None]*[.86,.51,.26]
    m.grid(ASH,p,uv,tint,flip=True)
    tube(m,ASH,p[-1],.015,5,(.79,.53,.33))
    for j in (1,14,28,42,55):
        c=p[-1,j]
        for side in (-1,1):
            t=np.linspace(0,1,11)
            q=c+np.c_[side*.027*np.sin(7*t+j),-.125*np.sin(2*t),-t*rng.uniform(.101,.256)]
            tube(m,ASH,q,.013-.009*t,5,(1.36,.94,.51))
        craft.turned(m,c+[0,.04,0],(0,-1,0),[(0,.037),(.057,.04),(.078,.017)],BRZ,"plate",8)
    return m
