"""Tomb fittings of Bala Karag. Loose ashes, books, horn and gifts use held rows.
The smaller bronzes here are integral to the grave fronts and tomb furniture.
"""
import math
import numpy as np
import vs_green as green
import vs_hall as hall
import vs_made as made
import vs_mound as mound
import vs_relief as relief
import vs_tomb as tomb
from vs_stock import (Mesh, Face, ROPE, WALL, FLOOR, ASH, TRIM, METAL, CLOTH, BRZ, DYES,
                      Z, craft, egg, rand, row, tube, unit)

FRONT = np.array([0.,-1.,0.])


def _wave(m, a, b, height, gauge=.014):
    """Two opposed combs joined end to end."""
    t = np.linspace(0,1,19)[:,None]
    path = a+(b-a)*t
    for sign in (-1,1):
        y = height*np.sin(math.pi*t)*(.72+.26*np.cos(3*math.pi*t))
        tube(m,METAL,path+Z*sign*y,gauge,4,1.32)


def _floor(m, a):
    # Two narrow courses bound the worn paving. Stop before the stairs.
    for i in range(2):
        t = a-.43-i*.14
        q = np.array([[-t,-t,.004],[t,-t,.004],[t,a-1.46,.004],[-t,a-1.46,.004]])
        for j in range(4):
            craft.member(m,q[j-1],q[j],.094 if i else .036,.015,
                         made.STONE if i else BRZ,"rib" if i else "bar",arris=.003)


def chamber(w, sides, seed, loft=False):
    a = w/2
    m = hall.tower_room(w,sides,seed=seed,up=not loft,down=loft,carved=True)
    R = rand(("island",seed))
    if loft:
        points = np.linspace(-a+1.1,a-.95,6)
        for x,y in zip(points,points[1:]):
            _wave(m,np.array([x,a-1.36,.69]),np.array([y,a-1.36,.69]),.145)
        return m
    _floor(m,a)
    run = w-1.65
    posts = []
    for j in range(18):
        p = np.array([.75-a+run*(j+.5)/18,a-1.12,4*(j+1)/18])
        if j<15 and j%3==0:
            craft.turned(m,p,Z,[(.03,.075),(.11,.072),(.16,.042),(.69,.046),
                               (.76,.058),(.924,.06),(.964,.092),(1.016,.064),(1.04,.018)],
                         BRZ,"plate",9)
            for z in (.11,.168,.656,.785,.93):
                craft.turned(m,p+Z*z,Z,[(-.017,.053),(0,.081),(.016,.059)],BRZ,"strap",10,1.42,cap=False)
            if sides=="dupu":
                for radius,alt in ((.06,.71),(.071,.94)):
                    t=np.linspace(0,math.tau,23)
                    q=p+np.c_[np.cos(t)*radius,np.sin(t)*radius,alt+.023*np.sin(3*t)]
                    tube(m,METAL,q,.008,5,(.76,.92,.81))
            posts.append(p)
        if j>1:
            t = np.linspace(-.103,.103,8)
            line = p+np.c_[t,0*t-.050,0*t-.079]
            _efflorescence(m,line,FRONT,R,R.uniform(.116,.195),True)
    for p,q in zip(posts,posts[1:]):
        _wave(m,p+.45*Z,q+.45*Z,.237,.021)
        mid = (p+q)/2+.45*Z
        craft.member(m,mid-.18*Z,mid+.18*Z,.025,.029,BRZ,"bar",arris=0.)
        craft.turned(m,mid,FRONT,[(0,.045),(.05,.038)],BRZ,"plate",8)
    # A damp skirting beneath the blind panels and stair string.
    for i in (-1,1):
        line = np.c_[i*(a-.028)*np.ones(94),np.linspace(-a+.18,a-.22,94),np.full(94,.081)]
        _efflorescence(m,line,np.array([-i,0,0]),R,.24)
    for y in (-a,a):
        ranges = ((.10,a-.24),) if y<0 else ((-a+.23,a-.23),)
        for l,h in ranges:
            craft.member(m,(l,y*.988,.122),(h,y*.988,.122),.122,.24,
                         made.STONE,"rib",arris=.021)
            line=np.c_[np.linspace(l,h,63),np.full(63,y*.988-math.copysign(.058,y)),np.full(63,.084)]
            _efflorescence(m,line,FRONT*np.sign(y),R,.23)
    for j in range(3):
        m.add(green.fringe(.54,.236,seed+j),(-a+.82+j*.42,a-1.145,.21),tint=(.66,.73,.48))
    for side in (-1,1):
        for j in range(2):
            m.add(green.fringe(.36,.19,seed+j+2),(side*(a-.04),-.44+j*.39,.165),-side*math.pi/2,tint=(.56,.76,.47))
    if sides=="dgwu":
        m.add(octant(),(a,a/2,0),-math.pi/2)
    return m


def _urn_relief(m, x, h, r, seed):
    """Studded bronze urn forms cast onto one long anchored backing plate."""
    c = np.array([x,.734,1.459])
    p = [(0,.7),(.067,.74),(.094,.56),(.24,.76),(.56,1),(.69,.92),(.74,.77),
         (.78,.86),(.81,.7),(.89,.45),(.91,.12),(.97,.22),(1,.09)]
    craft.turned(m,c,Z,[(v*h,b*r) for v,b in p],BRZ,"plate",12,col=(.84,.98,.89))
    for v,b in ((.066,.70),(.656,.96),(.773,.86)):
        craft.turned(m,c+v*h*Z,Z,[(-.013,b*r),(0,b*r+.018),(.013,b*r)],BRZ,
                     "strap",12,1.42,cap=False)
    a = np.linspace(-math.pi,0,22)
    for sign in (-1,1):
        z = (.556+sign*.046*np.sin(6*a+seed))*h
        path = np.c_[(r+.007)*np.cos(a),(r+.007)*np.sin(a),z]+c
        tube(m,METAL,path,.012,4,1.4)
    craft.member(m,c+Z*h*.48,c+Z*h*.48+[0,.24,0],.081,.084,BRZ,"plate",arris=0.)


def _orrery(m, x, z, r):
    """Armillary shrine fixed to its granite foot. A bead on the ecliptic."""
    at = np.array([x,.715,z])
    craft.turned(m,at,Z,[(0,.176),(.055,.17),(.08,.083),(.18,.047),(.22,.075)],BRZ,"plate",10)
    c = at+Z*(.20+r)
    t = np.linspace(0,math.tau,29)[:,None]
    for i,b in enumerate(((1,0,0),(.56,.83,0),(0,1,0),(-.64,.77,0),(1,0,0))):
        v = np.array([0,.94,.34]) if i==4 else Z
        ring = c+r*(np.cos(t)*v+np.sin(t)*b)
        tube(m,METAL,ring,.009 if i!=4 else .014,5,1.44)
        if i==4:
            # Riveted quarter marks and short subdivisions on the ecliptic.
            for j,point in enumerate(ring[:-1:2]):
                n=unit(point-c)
                gauge=.014 if j%2 else .023
                craft.turned(m,point-.008*n,n,[(0,gauge),(.015,gauge),(.022,.005)],
                             BRZ,"plate",6,col=1.67,cap=False)
    for dz,radius in ((.061,.139),(.107,.083),(.164,.066)):
        tube(m,METAL,at+Z*dz+radius*np.c_[np.sin(t),np.cos(t),0*t],.008,4,1.67)
    craft.turned(m,c-Z*r,Z,[(0,.018),(2*r+.046,.018)],BRZ,"bar",6)
    craft.turned(m,c-.08*Z,Z,[(0,.016),(.042,.07),(.087,.086),(.126,.069),(.16,.022)],BRZ,"plate",9)
    craft.member(m,c,c+[0,.27,0],.043,.04,BRZ,"bar",arris=0.)


def tier(seed=1, navigator=False, memorials=None, washed=False):
    """Local origin at the opening, +y into the stone, -y into the chamber."""
    m,R = Mesh(),rand(("shelf",seed))
    for i,z in enumerate((.28,1.46)):
        craft.member(m,(-1.114,-.049,z-.085),(1.114,-.049,z-.085),.187,.17,
                     made.STONE,"names" if i else "rib",arris=.021,seed=seed)
        line = np.c_[np.linspace(-1.09,1.09,47),np.full(47,-.143),np.full(47,z-.072)]
        if not washed:
            _efflorescence(m,line,FRONT,R,.104,True)
    for s in (-1,1):
        for j in range(3):
            x = s*(1.026+j*.014)
            craft.member(m,(x,.05,1.257-j*.071),(x,-.122+j*.044,1.257-j*.071),
                         .174-j*.04,.09,made.STONE,"rib",arris=.012)
        m.add(green.fringe(.24,.246,seed+s+3,wind=True),(s*.83,-.11,.236))
    craft.member(m,(-.863,.944,1.58),(.863,.944,1.58),.086,.208,
                 made.STONE,"names",arris=.016)
    if navigator:
        _orrery(m,0,1.46,.204)
        _urn_relief(m,.567,.54,.136,seed)
        # A remnant of the last sail knotted into the moulding.
        for k in range(9):
            x = -.79+k*.056
            for s in (-1,1):
                pts = [[x+s*(j%2)*.028+.023*math.sin(j*.61),-.167+.027*math.cos(j),1.378-j*.052]
                       for j in range(9+(k%3))]
                tube(m,METAL,pts,.006,3,1.15)
                for j in range(2,len(pts),4):
                    craft.turned(m,pts[j],FRONT,[(-.008,.011),(.012,.014)],BRZ,"strap",5,1.19)
            tube(m,METAL,[pts[-1],np.array(pts[-1])+[-.018,-.02,-.06],
                          np.array(pts[-1])+[.023,-.003,-R.uniform(.08,.164)]],.005,3,1.1)
    else:
        if memorials is not None:
            for j,(x,h,r) in enumerate(memorials):
                _urn_relief(m,x,h,r,seed+j)
            return m
        _urn_relief(m,0,.935,.214,seed)
        for side in (-1,1):
            _urn_relief(m,.558*side,R.uniform(.48,.7),.164,seed+side)
    return m


def basin(r=1.02,h=.44,seed=24):
    m=tomb.ash_pit(r,h,warm=False)
    R=rand(("ash",seed))
    # Salt and chipped lips at the eight real faces of the octagonal basin.
    d = math.cos(math.pi/8)
    for i in range(8):
        a=i*math.pi/4
        f=np.array([math.sin(a),-math.cos(a),0.])
        u=np.cross(Z,f)
        t=np.linspace(-.426,.426,21)[:,None]
        _efflorescence(m,t*u+f*((r+.12)*d)+Z*.068,f,R,.075)
        # Bare patches between branching trails from the top rim.
        from vs_tide import bloom
        bloom(m,t[::3]*u+f*((r+.12)*d)+Z*.04,f,seed*11+i,.027)
        _efflorescence(m,t*.89*u+f*((r+.09)*d)+Z*(h-.022),f,R,.044,True)
        p=t*u+f*((r+.044)*d)+Z*(h-.02)
        p[:,2]+=[R.uniform(-.011,.009) for _ in p]
        tube(m,TRIM,p,.035,6,R.uniform(.74,1.05))
        if i%2==0:
            off=f*((r+.03)*d)+Z*.247
            craft.member(m,off-u*.35,off+u*.35,.131,.201,BRZ,"plate",arris=.014)
            origin=off+.074*f
            for z in (-.081,.083):
                craft.member(m,origin-u*.325+z*Z,origin+u*.325+z*Z,.021,.019,BRZ,"strap",arris=.004,col=1.51)
            for s in (-1,1):
                _wave(m,origin,origin+s*.324*u,.076,.016)
            for angle in np.linspace(-.78,.78,5):
                v=Z*math.cos(angle)+u*math.sin(angle)
                tube(m,METAL,[origin-.066*Z,origin+.082*v],.012,5,1.26)
        # Wet chips pointing into the basin, interrupted by narrow
        # bronze cramps tying adjacent sections of the rim together.
        for j in (-1,1):
            v=u*j*.31
            craft.member(m,f*.728+v+Z*h,f*1.019+v+Z*h,.036,.019,BRZ,"strap",arris=.003)
            for rr in (.781,.963):
                craft.turned(m,rr*f+v+Z*h,Z,[(0,.016),(.016,.013),(.021,.009)],BRZ,"plate",7)
    # Broad flaky chips, bedded in the slope on at least one side.
    # Blunt tops lean towards the centre. No repeated cone tip.
    for _ in range(308):
        angle=R.uniform(0,math.tau)
        t=.654*math.sqrt(R.random())
        xy=t*np.array([math.cos(angle),math.sin(angle)])
        arc=np.arange(5)*math.tau/5+R.uniform(0,6.28)
        rim=np.c_[np.cos(arc),np.sin(arc)]*[R.uniform(.012,.054),R.uniform(.011,.046)]
        rim*=np.array([R.uniform(.73,1.21) for _ in rim])[:,None]
        def layer(corners):
            a=np.arctan2(corners[:,1],corners[:,0])
            radial=np.linalg.norm(corners,axis=1)*np.cos((a+math.pi/8)%(math.pi/4)-math.pi/8)/d
            return np.interp(radial,[.01,r*.3,r*.62,r-.28],[h+.02,h-.03,h-.13,h-.2])
        foot=np.c_[xy+rim,layer(xy+rim)-.012]
        head=xy+rim*R.uniform(.61,.94)+R.uniform(-.01,.01)
        top=np.c_[head,layer(head)+[R.uniform(.002,.021) for _ in rim]]
        c=R.uniform(.27,.84)
        m.poly(ASH,top,top[:,:2]/.38,c)
        sides=np.stack([foot,top])[:,[0,1,2,3,4,0]]
        m.grid(ASH,sides,sides[:,:,:2]/.38,c*.86,False)
    return m


def _star(m,c,r,normal=FRONT):
    u = np.array([1.,0.,0.])
    v = np.cross(normal,u)
    for i in range(8):
        a=i*math.pi/4
        d = math.cos(a)*u+math.sin(a)*v
        t = np.cross(normal,d)
        end=c+d*r*(1 if not i%2 else .72)
        high=c+normal*.057
        for s in (-1,1):
            q = [high,end,c+t*s*r*.148+d*r*.24]
            if s<0:
                q.reverse()
            m.tris(METAL,q,[(.22,.13),(.42,.14),(.25,.18)],1.5 if s>0 else .94)
    craft.turned(m,c,normal,[(0,r*.26),(.032,r*.24),(.072,r*.105)],BRZ,"plate",12)


def chart(w=2.28):
    """Tide table with a raised cradle for the actual horn and two round stands."""
    m,R=Mesh(),rand("navigator")
    for h,width,depth,rise,band in ((.09,w+.33,1.09,.18,"rib"),(.47,w-.15,.77,.62,"names"),
                                     (.784,w,.86,.136,"rib"),(.9,w+.19,.97,.16,"a")):
        craft.member(m,(-width/2,-.46,h),(width/2,-.46,h),depth,rise,made.STONE,band,arris=.028)
        # Return the profile down both cheeks of the altar. A bronze
        # nail closes each corner of the two broad mouldings.
        for side in (-1,1):
            x=side*(width/2-.009)
            craft.member(m,(x,-.46-depth/2,h),(x,-.46+depth/2,h),
                         .061,rise,made.STONE,band,arris=.014)
            if rise>.14:
                for y in (-.46-depth/2+.072,-.46+depth/2-.072):
                    craft.turned(m,(x,y,h),(side,0,0),[(0,.052),(.041,.047),(.054,.028)],BRZ,"plate",9)
    m.solid((0,-.46,.49),(w+.19,.97,.98))
    for x in (-.94,0,.94):
        craft.member(m,(x,-.87,.137),(x,-.87,.816),.137,.121,made.STONE,"rib",arris=.018)
    for s in (-1,1):
        _wave(m,np.array([s*.07,-.875,.48]),np.array([s*.90,-.875,.48]),.234,.033)
    for y,z,reach in ((-.945,.911,.094),(-1.005,.056,.084)):
        _efflorescence(m,np.c_[np.linspace(-w/2,w/2,57),np.full(57,y),np.full(57,z)],FRONT,R,reach,z>.5)
    # Keep the writing on the raised border. Set the ship into the dark field.
    f=Face((-w/2,-.012,.98),(w/2,-.012,.98),(-w/2,-.012,2.69),(w/2,-.012,2.69))
    o=egg(w/2,0,w*.84,1.535,foot=.982,n=7)
    face=f.at(*o.T)
    back=f.at(*o.T,-.172)
    m.poly(FLOOR,face,o/3,.81)
    m.poly(WALL,back[::-1],None,.68)
    for j in range(len(o)):
        m.quad(WALL,face[j-1],back[j-1],back[j],face[j])
    relief.frame(m,f,o,.1,.067,"names",True)
    m.solid((0,.076,1.72),(1.96,.17,1.53))
    # A cast backplate joins the sail and ropes to the stele.
    craft.member(m,(-.846,-.042,1.51),(.846,-.042,1.51),.084,.688,made.STONE,"a",arris=.023)
    m.add(mound.crossing(1.66),(0,-.011,1.194))
    # Cast ripples crowd the keel, then turn up under the two ends.
    for i in range(3):
        t=np.linspace(-1.,1.,45)
        crest=.036*np.cos(17*t-1.38*i)*(.52+.48*t*t)
        path=np.c_[.82*t,-.088-.018*i+.002*np.cos(5*t),1.207+.043*i+.067*t*t+crest]
        path[[0,-1],1]=-.081
        tube(m,METAL,path,.0115,6,1.14+.13*i)
    _star(m,np.array([0,-.013,2.164]),.298)
    for s in (-1,1):
        for j in range(3):
            t=np.linspace(0,1,14)
            path=np.c_[s*(.294+.36*t),-.036+0*t,2.114-j*.056+.086*np.sin(6*t+1.1*j)]
            tube(m,METAL,path,.014,5,1.34)
        craft.member(m,(s*.817,-.081,1.192),(s*.817,-.081,1.823),.038,.041,BRZ,"strap",arris=.006)
    for z in (1.194,1.829):
        craft.member(m,(-.82,-.081,z),(.82,-.081,z),.042,.036,BRZ,"strap",arris=.005)
    for s in (-1,1):
        c = np.array([.85*s,-.45,.98])
        craft.turned(m,c,Z,[(0,.196),(.035,.218),(.061,.127),(.104,.142),(.211,.346),(.23,.352)],
                     BRZ,"plate",16)
        m.solid(c+Z*.115,(.47,.47,.23))
    for z,width,depth,rise,stock,band in ((1.01,.842,.563,.068,BRZ,"plate"),
                                          (1.096,.74,.471,.122,made.STONE,"rib"),
                                          (1.178,.928,.684,.046,BRZ,"strap")):
        craft.member(m,(-width/2,-.45,z),(width/2,-.45,z),depth,rise,stock,band,arris=.009)
    m.solid((0,-.45,1.09),(.928,.684,.221))
    _wave(m,np.array([-.34,-.701,1.095]),np.array([.34,-.701,1.095]),.061,.011)
    return m


def seat(length=1.36):
    """A fringed cushion lashed over one end of the worn seat."""
    m=made.bench(length)
    x=np.linspace(.08,.585,25)
    y=np.array([.268,.249,.17,-.206,-.265])
    z=np.array([.215,.461,.461,.465,.464])
    t=np.linspace(0,1,len(y))[:,None]
    folds=np.sin(41*x+2*t+1.2*np.sin(18*x-2*t))*(.48+.46*t)
    folds+=.56*np.sin(15*x+3*t)+.18*np.cos(92*x-4*t)
    p=np.stack(np.broadcast_arrays(x[None],y[:,None]+.011*folds,z[:,None]+.008*folds),2)
    uv=np.stack(np.broadcast_arrays(.02+(x[None]-.08)*.44,DYES.v("red",.04+.29*t)),2)
    # The tongue cutout begins at .585. Keep the whole hem on the
    # uncut part of the strip so every tassel has a stitched root.
    worn=.94+.11*folds-.18*t**3+.09*np.cos(32*x+3*t)
    m.grid(CLOTH,p,uv,worn[...,None]*[1.,1.,.94],back=True)
    for edge in (p[:,1],p[:,-2]):
        tube(m,CLOTH,edge+[0,-.002,.002],.005,4,.76)
    rng=rand("seat at the sea")
    _efflorescence(m,[(-length*.48,-.231,.383),(.074,-.231,.383)],FRONT,rng,.133,True)
    for side in (-1,1):
        x=side*length*.34
        for z in (.043,.253):
            craft.member(m,(x,-.184,z),(x,.184,z),.277,.064,made.STONE,"rib",arris=.011)
        craft.member(m,(side*length*.5,-.231,.357),(side*length*.5,.231,.357),
                     .049,.137,made.STONE,"rib",arris=.011)
        craft.turned(m,(x,-.165,.147),FRONT,[(0,.081),(.022,.076),(.028,.061),
                     (.031,.043),(.056,.024)],BRZ,"plate",12)
    m.add(sailcloth())
    tube(m,ROPE.mat,p[-1],.008,5,.9)
    for y in (.195,-.197):
        for x in (.103,.563):
            craft.turned(m,(x,y,.419),Z,[(0,.015),(.053,.022),(.065,.014)],BRZ,"plate",7)
    return m


def mariner_floor():
    """Eight-point wind rose laid flush into the approach to the seat."""
    m = Mesh()
    c=np.array([0,0,.011])
    # A band of recessed woven sail, stretched between narrow bronze clamps.
    for i in (-1,1):
        x=i*.988
        craft.member(m,(x,-.407,.013),(x,.407,.013),.046,.023,BRZ,"bar",arris=.004)
        for y in (-.383,.383):
            craft.member(m,(0,y,.012),(x,y,.012),.033,.024,BRZ,"strap",arris=.003)
        for j in range(31):
            y=-.36+j*.024
            tube(m,METAL,[[x,y,.009],[x*1.044,y+.008,.014],[x*(1.086+.014*(j%3)),y,.009]],.006,4,1.11)
        for dy in (-.173,.173):
            _wave(m,np.array([i*.368,dy,.017]),np.array([i*.926,dy,.017]),.006,.007)
    x,y=np.meshgrid(np.linspace(-1,1,51),np.linspace(-.39,.39,19))
    worn=np.exp(-((x+.18)/.68)**2-((y+.25)/.33)**2)
    weave=.66+.11*np.cos(102*x+19*y)+.07*np.sin(40*x-44*y)
    wear=.23*np.sin(15*x+np.sin(19*y))+.31*np.cos(23*y+8*x)
    weave*=.86+.27*wear
    cloth=np.stack([x,y,.005+.0015*np.sin(24*x+3*y)],2)
    uv=np.stack([.49*(x+1),DYES.v("red",.05+.49*(y+.39)/.78)],2)
    m.grid(CLOTH,cloth,uv,weave[...,None]+worn[...,None]*[-.17,.02,.14])
    for a in np.linspace(0,math.tau,24,endpoint=False):
        n=np.array([math.cos(a),math.sin(a),0])
        craft.turned(m,c+.304*n,Z,[(-.007,.009),(.003,.012),(.009,.005)],
                     BRZ,"plate",5,1.38)
    # A worn disc covers the weave within the compass. The needles
    # stand clear of it, while the outside of the woven band stays red.
    craft.turned(m,(0,0,.005),Z,[(0,.271),(.004,.276),(.005,.26),(.005,0.)],
                 BRZ,"plate",40,.71)
    a=np.linspace(0,math.tau,41)
    for j,r in enumerate((.246,.281)):
        tube(m,METAL,c+r*np.c_[np.cos(a),np.sin(a),0*a],.009,4,1.2)
    g=Mesh()
    _star(g,np.zeros(3),.253,Z)
    m.add(g,c,scale=(1,1,.31))
    # A blackened narrow channel and eight triangular inserts break up
    # the solid bronze face, with four cardinal needles reaching the hem.
    for i in range(16):
        a=(i+.5)*math.pi/8
        n=np.array([math.cos(a),math.sin(a),0])
        b=np.cross(Z,n)
        r=.31 if i%2 else .259
        tri=np.array([c+n*.097-b*.011,c+n*r,c+n*.097+b*.011])
        m.poly(METAL,tri+.004*Z,None,(.46,.67,.63) if i%2 else (1.34,1.08,.71))
    return m


def _efflorescence(m,line,normal,R,reach=.16,hanging=False):
    """Foam-like beds following the mortar line and isolated long seepage trails."""
    line=np.asarray(line)
    across=unit(line[-1]-line[0])
    sign=-1 if hanging else 1
    length=math.dist(*line[[0,-1]])
    n=max(6,round(length*32))
    t=np.linspace(0,length,n)
    centres=line[0]+t[:,None]*across
    # Wet seams run in broad uneven beds. Individual runs are rounded
    # and narrower than the stain that feeds them.
    field=np.array([R.uniform(.12,.98) for _ in range(max(4,round(length*3)))])
    wet=np.interp(t,np.linspace(0,length,len(field)),field)
    v=wet*(.86+.072*np.sin(t*33))+np.array([R.uniform(-.048,.048) for i in t])
    # A porous scalloped bloom settles flush against the masonry.
    # Broader stains travel along the joint, with no unsupported threads.
    offsets=np.array([-.28,-.15,-.042,.07,.21,.37,.64])
    depth=np.array([-.012,.004,.011,.016,.010,.004,-.009])
    seep=.18+v*.61
    for _ in range(round(length*1.7)):
        a=R.uniform(.02,length-.02)
        seep+=R.uniform(.28,.98)*np.exp(-((t-a)/R.uniform(.038,.142))**2)
    fade=np.clip(np.minimum(t,length-t)/.11,0,1)
    seep*=.19+.81*fade
    p=centres[:,None]+normal*(depth[:,None]*(.39+v[:,None,None])-.037*(1-fade[:,None,None]))
    p+=Z*sign*(seep[:,None]*offsets*reach)[:,:,None]
    uv=np.stack(np.broadcast_arrays(t[:,None]*1.2,offsets[None]*.18),2)
    tone=np.array([.29,.44,.74,.96,.77,.54,.33])
    c=(.29+v[:,None,None]*.94)*tone[None,:,None]*[1.,.93,.74]
    m.grid(ASH,p,uv,c,back=np.dot(np.cross(Z*sign,across),normal)<0)


def urn_mount(woven=False):
    """Permanent shrine cage around the held urn. Two floor straps bear the lid.
    Collar clears the vessel's measured shoulder. The bronze loops are fixed to it.
    """
    m=Mesh()
    r=.482 if woven else .404
    d=.407
    h=.962 if woven else 1.085
    t=np.linspace(0,math.tau,21)
    for j,z in enumerate((.087,h*.605,h*.737)):
        rx,ry=(.361,.36) if not j else (r,d)
        ring=np.c_[rx*np.cos(t),ry*np.sin(t),0*t+z]
        tube(m,METAL,ring,.022,4,1.43)
        if j==1:
            for side in (-1,1):
                tube(m,METAL,ring+Z*(.063*h+side*.046*np.sin(t*6))[:,None],.014,4,1.43)
    for side in (-1,1):
        tube(m,METAL,[(side*x,0,z) for x,z in ((.342,0),(.358,.129),(r,.291),
             (r,h*.74),(r,.89),(.26,h+.03))],.024,6,1.07)
        # Close each grip between the cap and its own upright. The
        # rowers stand .86 apart, so both hooks stay inside the band.
        a=np.linspace(0,1,22)
        x=.251+(r-.251)*(1-(1-a)**3)
        z=h+.024+.03*np.sin(math.pi*a)-.239*a*a
        p=np.c_[side*x,.069*np.sin(math.pi*a),z]
        tube(m,METAL,p,.019,7,1.31)
        for u in (p[0],p[-1]):
            craft.turned(m,u-[0,.034,0],(0,1,0),[(0,.023),(.01,.032),(.059,.032),(.073,.019)],
                         BRZ,"plate",9,1.29)
    lid=Mesh()
    craft.turned(lid,0*Z,Z,[(0,.269),(.036,.285),(.058,.237),(.096,.221),
                    (.144,.119),(.148,.065),(.206,.07),(.233,.026)],BRZ,"plate",16,1.21)
    for z,rad in ((.04,.282),(.103,.222),(.157,.076)):
        craft.turned(lid,z*Z,Z,[(-.01,rad),(0,rad+.012),(.009,rad-.023)],
                     BRZ,"strap",16,1.48,cap=True)
    m.add(lid,h*Z,scale=(1,1,.19 if woven else .93))
    return m


def octant():
    """A map shelf bolted across a shallow blind niche and its brass dial."""
    m=Mesh()
    # A pinned hook reaching out from the keystone bears the red pendant.
    craft.member(m,(-.51,.21,2.255),(-.51,-.40,2.255),.052,.052,BRZ,"bar",arris=.005)
    craft.member(m,(-.51,.159,2.092),(-.51,-.236,2.255),.036,.032,BRZ,"strap",arris=.004)
    for z in (1.395,):
        craft.member(m,(-.665,-.148,z),(.665,-.148,z),.634,.118,made.STONE,"rib",arris=.022)
        m.solid((0,-.148,z),(1.33,.634,.118))
        for x in (-.544,.544):
            craft.member(m,(x,.032,z-.18),(x,-.391,z-.047),.116,.113,BRZ,"strap",arris=.014)
    g=Mesh()
    _orrery(g,-.24,1.454,.205)
    m.add(g,(0,-.883,0))
    p=np.array([.332,-.22,1.747])
    craft.turned(m,p+[0,.096,0],FRONT,[(0,.263),(.06,.274),(.09,.24)],BRZ,"plate",16)
    craft.member(m,p,p+[0,.387,0],.105,.106,BRZ,"bar",arris=.008)
    for i,a in enumerate(np.linspace(0,math.tau,48,endpoint=False)):
        n=np.array([math.sin(a),0,math.cos(a)])
        craft.member(m,p+n*(.193 if i%4==0 else .222),p+n*.25,
                     .009,.016,BRZ,"bar",arris=0.,col=.48)
    for r in (.094,.181):
        a=np.linspace(0,math.tau,37)
        tube(m,METAL,p+np.stack([r*np.sin(a),0*a,r*np.cos(a)],1),.006,4,.67)
    for i in range(12):
        a=i*math.pi/6
        n=np.array([math.sin(a),0,math.cos(a)])
        craft.turned(m,p+.149*n,FRONT,[(-.009,.01),(.013,.008)],BRZ,"plate",6,.65)
    _star(m,p,.184)
    return m


def oarsmen():
    """Three stepped sockets at the east wall. Local -x faces the seat."""
    m=Mesh()
    rng=rand("three drowned rowers")
    for i,h in enumerate((.139,.218,.166)):
        y=(i-1)*.86
        for z,depth,width,rise,band in ((.034,1.01,.856,.068,"rib"),
                                       (.062+(h-.105)/2,.91,.8,h-.105,"names"),
                                       (h-.027,.951,.848,.054,"rib")):
            craft.member(m,(0,y-width/2,z),(0,y+width/2,z),depth,rise,
                         made.STONE,band,arris=min(.009,rise*.21),seed=i)
        m.solid((0,y,h*.5),(.967,.85,h))
        for x,z in ((-.506,.043),(-.476,h-.011)):
            _efflorescence(m,[(x,y-.402,z),(x,y+.402,z)],np.array([-1.,0,0]),rng,.104,True)
        for j in (-1,1):
            p=np.array([-.462,y+j*.27,h-.049])
            craft.turned(m,p,[-1,0,0],[(0,.034),(.026,.031),(.034,.014)],BRZ,"strap",9)
    return m


def sailcloth():
    """A fraying hem doubled back on the old seat, drawn up by the two pins."""
    m=Mesh()
    rng=np.random.default_rng(47)
    u,t=np.meshgrid(np.linspace(0.,1.,49),np.linspace(0.,1.,23))
    curl=np.sin(31*u-1.3*t+1.16*np.sin(8*t+9*u))+.38*np.sin(63*u-4*t)
    bow=.031*np.sin(2*math.pi*u)**2
    wear=np.clip(.31+.33*curl+.31*t+rng.normal(0,.12,t.shape),0.,1.)
    hem=.328+.039*np.sin(12*u)+rng.uniform(-.019,.021,(1,49))
    x=.08+.505*u+.019*t*np.sin(13*u+t)
    y=-.264-.018*np.sin(t*math.pi)-(.044+.026*curl)*np.minimum(1.,t*7)
    z=.464-t*hem-.011*curl*t-bow*(1-t)*t*3.1
    # Continue directly from the folded top, with no pinholes at the turn.
    joint=np.sin(41*x[0]+2+1.2*np.sin(18*x[0]-2))*.94
    joint+=.56*np.sin(15*x[0]+3)+.18*np.cos(92*x[0]-4)
    z[0]=.464+.008*joint
    y[0]=-.265+.011*joint
    p=np.stack((x,y,z),2)
    uv=np.stack([.021+.22*u,DYES.v("red",.33+.202*t)],2)
    tone=(.77+.16*curl)[...,None]*[1.,.76,.73]+wear[...,None]*[-.33,.19,.26]
    m.grid(CLOTH,p,uv,tone,flip=True)
    for j in range(0,47,2):
        a,b=p[3,j],p[3,j+1]
        tube(m,ROPE.mat,[a,(a+b)*.5+[0,-.006,0],b],.003,3,(1.28,1.03,.69))
    for j,a in enumerate(p[-1]):
        b=a+[.012*math.sin(11*j),-.009,-rng.uniform(.022,.082)]
        tube(m,ROPE.mat,[a,(a+b)*.5+[.005,-.011,0],b],[.004,.003,.0015],4,
             col=(1.24,.69,.49) if j%4 else (1.51,1.37,.81))
    return m


def tidemark(seed,width,depth):
    """Tidal salt rooted in the paving joint. Local -y faces the room."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    # Small colonies grow into one another. Break the joint at
    # random intervals instead of stretching a strip end to end.
    from vs_tide import bloom
    for i in range(8):
        x=rng.uniform(-.47,.47)*width
        width_i=rng.uniform(.046,.135)
        reach=depth*rng.uniform(.23,.72)
        for j in range(16):
            r=rng.uniform(.006,.036)
            y=rng.beta(.86,2.1)*reach
            c=np.array([x+rng.normal(0,width_i*.46),-y,0])
            a=np.linspace(0,math.tau,7)+j
            edge=np.stack([np.cos(a),np.sin(a),0*a],1)*r
            tip=(.33+.77*max(0,1-y/.047))*r*Z
            shape=c+np.stack([edge-.009*Z,edge*.66+.72*tip,edge*.13+tip])
            m.grid(ASH,shape,shape[...,:2]*2.6,rng.uniform(.34,.91),False)
        path=np.c_[np.linspace(x-width_i*.5,x+width_i*.5,5),np.zeros(5),np.linspace(.013,.046,5)]
        bloom(m,path,FRONT,seed*100+i,.015)
    m.parts[ASH]=[(p,uv,c*[.72,.78,.67],n) for p,uv,c,n in m.parts[ASH]]
    return m


def salts_on_wall(seed=91):
    """The tide drops first from the sheltered stair wall, leaving short rills."""
    m=Mesh()
    R=rand(("wet staircase",seed))
    for x,z,width in ((-.62,3.46,1.17),(1.38,3.32,.93),(-1.54,2.64,.61),
                      (.31,1.39,1.15),(.94,.53,.91),(-.96,.81,.87)):
        for d in range(2):
            y=-.028-.008*d
            _efflorescence(m,[(x-width/2,y,z),(x+width/2,y,z)],FRONT,R,.72-.27*d,True)
        for j in range(7):
            r=R.uniform(-.5,.5)*width
            t=np.linspace(0.,1.,15)
            run=np.c_[x+r+.018*np.sin(15*t+j),-.028-.018*np.sin(t*math.pi),z-R.uniform(.13,.75)*t]
            run[[0,-1],1]=.011
            tube(m,ASH,run,.004+.016*(1-t)**2,5,(.42,.51,.33))
    return m


def residue(seed=88):
    """Little pieces of spent incense in the hollows between plates of ash."""
    rng=np.random.default_rng(seed)
    m=Mesh()
    for i in range(605):
        t=rng.uniform(0,math.tau)
        r=.653*math.sqrt(rng.random())
        height=np.interp(r*math.cos((t+math.pi/8)%(math.pi/4)-math.pi/8)/math.cos(math.pi/8),
                         [.01,.306,.6324,.74],[.46,.41,.31,.24])
        c=np.array([r*math.cos(t),r*math.sin(t),height])
        a=np.linspace(0,math.tau,5)+i
        q=rng.uniform(.005,.019)
        base=c+np.stack([q*np.cos(a),q*.75*np.sin(a),a*0-.009],1)
        p=np.stack([base,c+.23*(base-c)+q*Z])
        m.grid(ASH,p,p[...,:2]*2,rng.uniform(.19,.77),False)
    return m


def stair_salt(seed=135):
    # The raking face joins (x,z) -2.25,0 to 2.10,3.9. Its lower
    # edge rises from -.65,0 to 2.10,2.65. Clip marks to this stone.
    from vs_tide import bloom, _seep
    m=Mesh()
    rng=rand(seed)
    for j in range(8):
        x=-1.35+j*.416
        z=.895*(x+2.25)-.088
        low=max(.031,(x+.65)*.964+.07)
        length=min(rng.uniform(.16,.43),z-low-.11)
        a=np.linspace(x-rng.uniform(.063,.16),x+rng.uniform(.058,.21),18)
        top=np.c_[a,np.full_like(a,1.828),z+.89*(a-x)]
        _seep(m,top,top-Z*length*1.81,FRONT,rng)
        bloom(m,top[::4],FRONT,seed+j,.027)
    m.parts[ASH]=[(p,uv,c*[.45,.49,.38],n) for p,uv,c,n in m.parts[ASH]]
    # Close the lower arris with a row of stepped voussoirs. The bed
    # follows the soffit from the bottom of the string to the landing.
    for j in range(9):
        a,b = -.65+2.75*np.array([j,j+1])/9
        craft.member(m,(a,1.84,(a+.65)*2.65/2.75+.04),
                     (b,1.84,(b+.65)*2.65/2.75+.04),
                     .168,.14,made.STONE,"rib",arris=.014,seed=j)
    # Follow three joints beyond the underside of the string.
    for i in (1,3,6):
        x=-1.35+i*.416
        z=.895*(x+2.25)-.088
        low=max(.031,(x+.65)*.964+.07)
        t=np.linspace(0,1,22)
        for j in (0,1,2):
            phase=rng.uniform(-3.,3.)
            spread=rng.uniform(.015,.047)
            end=low+rng.uniform(.01,.27)*(z-low)
            bend=spread*np.sin(t*rng.uniform(6,19)+phase)*np.sin(t*np.pi)
            line=np.c_[x+.05*j+bend,1.842+.014*np.cos(t*math.tau+phase),z+(end-z)*t]
            line[[0,-1],1]=1.902
            tube(m,ASH,line,(.012-.007*t)*(1+.38*np.cos(25*t+phase)),4,(.55,.64,.47))
    for x,z in ((-1.11,1.01),(.16,2.11),(1.58,3.39)):
        tuft=green.fringe(.42,.38,seed+int(20*x),wind=True)
        for batch in tuft.parts.values():
            for p,uv,c,n in batch:
                p[...,2]+=.895*p[...,0]
                n[...,0]-=.895*n[...,2]
                n[:]=unit(n)
        m.add(tuft,(x,1.82,z))
    return m


def kin(seed,hand):
    """Small cast plaques under the upper board, on the back wall of the alcove."""
    m=Mesh()
    rng=rand(("family",seed))
    for i in range(3):
        x=hand*(.191+i*.344)
        h=rng.uniform(.097,.146)
        c=np.array([x,.958,.86+.17*math.cos(i*3)])
        craft.turned(m,c+[0,.111,0],FRONT,[(0,h*.88),(.104,h),(.13,h*.9),(.14,h*.79)],BRZ,"plate",12)
        g=Mesh()
        _star(g,0*Z,h*.79)
        m.add(g,c+[0,-.031,0],scale=(1,.38,1))
    return m


def rock_joint(seed, upper):
    """Pinched crusts rooted in the mortar below each offering shelf."""
    from vs_tide import bloom, _seep
    m=Mesh()
    rng=rand(("wet mortar",seed,upper))
    z=1.46 if upper else .28
    for i in range(8):
        x=rng.uniform(-1.01,1.01)
        w=rng.uniform(.047,.179)
        y=-.143
        t=np.linspace(-1.,1.,21)
        h=z-.052+rng.uniform(-.017,.014)
        p=np.c_[x+t*w,y+.001*np.sin(8*t),h+.018*np.sin(4*t+i)]
        _seep(m,p,p-Z*rng.uniform(.11,.32),FRONT,rng)
        bloom(m,p[::4],FRONT,seed*10+i,.016)
        if not upper and i%3:
            m.add(green.fringe(w*1.52,rng.uniform(.084,.213),seed+2*i),(x,y-.007,h-.024),
                  tint=(.65,.73,.52))
    m.parts[ASH]=[(p,uv,c*[.66,.76,.59],n) for p,uv,c,n in m.parts[ASH]]
    return m


def keeper():
    """Cast sea fans linking the lower socket to the bronze cage."""
    m=Mesh()
    rng=rand("first keeper")
    for i in range(8):
        a=i*math.pi/4
        axis=np.array([math.cos(a),math.sin(a),0.])
        def path(turn,z):
            # Elliptical rails narrow towards the seat of the urn.
            t=(z-.087)/.495
            rx=.361+.121*t+.108*np.sin(np.pi*t)
            ry=.36+.047*t+.098*np.sin(np.pi*t)
            return np.c_[rx*np.cos(a+turn),ry*np.sin(a+turn),z]
        t=np.linspace(0.,1.,13)
        line=path(0*t,.087+.495*t)
        tube(m,METAL,line,.017,5,(.87,1.01,.89))
        for s in (-1.,1.):
            line=path(s*.212*np.sin(math.pi*t),.087+.495*t)
            tube(m,METAL,line,.013,5,(.66,.96,.85))
            arm=path(s*.358*t,.42+.162*t*t)
            tube(m,METAL,arm,.011,5,(1.24,1.11,.91))
        c=path(np.zeros(1),np.array([.42]))[0]
        craft.turned(m,c-.022*axis,axis,[(0,.043),(.026,.053),(.039,.039),(.044,.024)],BRZ,"plate",10,
                     col=(.93,rng.uniform(.76,1.18),.77))
    return m


def brine_fingers(seed):
    """Moisture wicks into the masonry and recedes in shallow fans on the floor."""
    m = Mesh()
    rng = np.random.default_rng(seed)
    # The sill overhangs a recessed bed of small, damp footing stones.
    cuts = np.r_[-1.107, np.sort(rng.uniform(-.91,.91,4)), 1.107]
    for i,(left,right) in enumerate(zip(cuts,cuts[1:])):
        if right-left < .032:
            continue
        craft.member(m,(left,.005,.044),(right,.005,.044),.245,.155,
                     made.STONE,"rib",arris=.009,seed=seed+i,col=.74)
    # Unroll the two surfaces at their intersection. Positive distance
    # runs along the paving. Each fan has its own width and tide line.
    x,d = np.meshgrid(np.linspace(-1.105,1.105,121),
                      np.r_[np.linspace(-.16,0,10),np.linspace(.009,.42,23)])
    wet = np.zeros_like(x)
    for j in range(13):
        cx = rng.uniform(-1.12,1.12)
        spread = rng.uniform(.024,.147)+np.maximum(0,d)*rng.uniform(.07,.54)
        peak = rng.uniform(.086,.37)
        shift = rng.uniform(-.29,.29)*d+.013*np.sin(d*39+j)
        wet += np.exp(-((x-cx-shift)/spread)**2-(d/peak)**2)*rng.uniform(.52,1.48)
    grain = rng.random(x.shape)
    wet = np.minimum(wet,1.21)*np.clip((.42-d)*12,0,1)
    wet *= np.clip((1.105-abs(x))*20,0,1)
    crust = wet*(.46+.63*grain+.15*np.sin(64*x+48*d))-.31
    crust[0] = -.5
    # Keep the sides buried. A flat cross section prevents hanging sheets.
    relief = np.clip(crust,-.55,1.)*.016
    y = -.117-np.maximum(d,0)-relief*np.clip(1-d*75,0,1)
    z = np.maximum(-d,0)+relief*np.clip(1+d*75,0,1)
    p = np.stack((x,y,z),2)
    colour = (.28+.36*grain+.21*wet)[...,None]*[.86,.9,.69]
    m.grid(ASH,p,np.stack((x,d),2)*1.56,colour,flip=True)
    # Fine salt granules accumulate where surface water last evaporated.
    for j,k in np.argwhere((crust>.035)&(crust<.61)&(d>.01)&(grain>.61)):
        a = np.arange(6)*math.tau/5
        r = rng.uniform(.004,.018)
        c = p[j,k]
        edge = np.c_[np.cos(a),np.sin(a),a*0]*r
        shell = c+np.stack([edge-.012*Z,.72*edge+.18*r*Z,.24*edge+.57*r*Z])
        m.grid(ASH,shell,shell[...,:2]*2.3,rng.uniform(.51,1.04),False)
    return m
