"""Dralas Tomb. The wave on the founder’s stone repeats above the six households."""
import math
import numpy as np
import vs_island as I
import vs_made as M
import vs_mound as D
import vs_relief as relief
from lite import cover, wares
from vs_stock import DYES, ROPE, CLOTH, LAMP, FLOOR, sweep, Mesh, Face, Z, WALL, TRIM, METAL, BRZ, block, craft, egg, rand, row, tube, unit


def _swell(m, a, b, height, gauge):
    """Three bronze wave crests set into the green field."""
    t = np.linspace(0.,1.,10)[:,None]
    for i in range(3):
        crest = (.44+.09*i)*np.sin(math.pi*t)+.17*i
        tube(m,METAL,a+(b-a)*t+Z*height*crest,gauge,5,1.54)


def frieze():
    m=D.cornice()
    R=rand("salt wind")
    for i in range(-2,3):
        x=i*.543
        craft.member(m,(x-.27,-.168,-.19),(x+.27,-.168,-.19),.066,.211,
                     BRZ,"plate",arris=.009,col=(.64,.96,.9))
        a=np.array([x-.25,-.204,-.267])
        _swell(m,a,a+[.50,0,0],.163,.01)
        for s in (-1,1):
            craft.turned(m,(x+s*.21,-.199,-.127),I.FRONT,
                         [(0,.025),(.017,.021),(.024,.008)],BRZ,"strap",7,1.38)
        for z in (-.337,-.09):
            block(m,(x,-.154,z),(.538,.144,.058),R,col=1.21,solid=False)
    return m


def tablet(i,h):
    w=.45 if i==3 else .356
    m=M.tablet(w,h,.04,40+i)
    f=Face((-w/2,0,-.2),(w/2,0,-.2),(-w/2,.04,h),(w/2,.04,h))
    o=egg(w/2,.19,w-.064,h-.065,foot=.96,n=8)
    tube(m,TRIM,f.at(o[:,0],o[:,1],.013),.018,6,1.32)
    size=.45*w
    z=h+.115-size
    relief.fan(m,f,w/2,z,.033,size,7,.98)
    craft.turned(m,f.at(w/2,z,.005),f.out,
                 [(0,.032),(.028,.031),(.041,.014)],BRZ,"strap",10,1.44)
    # Each gap between the name and the crown holds a growing stem.
    foot=.245
    t=np.linspace(0,1,11)
    wave=lambda q:.033*np.sin(q*5+i*.73)*np.sin(q*math.pi)
    stem=f.at(w/2+wave(t),foot+(z-foot)*t,.018)
    sweep(m,TRIM,stem,.029-.008*t,.027-.008*t,f.out,1.52,band="plain")
    for j in range(3 if h<.7 else 5):
        for sign in (-1,1):
            t0=.022+j*(.185 if h<.7 else .156)+(.044 if sign<0 else 0)
            v=np.linspace(0,1,6)
            dx=wave(t0)*(1-v)+sign*w*.30*np.sin(v*1.86)
            dz=(.24-.018*j)*(v**1.5)
            p=f.at(w/2+dx,foot+(z-foot)*(t0+dz),.018+.008*np.sin(math.pi*v))
            sweep(m,TRIM,p,[.007,.023,.043,.039,.022,.004],[.023,.034,.042,.038,.029,.008],
                  f.out,1.23+.12*(j%2),band="plain")
    craft.member(m,(-w*.455,-.019,.041),(w*.455,-.019,.041),.087,.066,M.STONE,
                 "rib",arris=.011,col=1.23)
    return m


def shrine(seed):
    """Two little cast memorials fixed behind the beaker, opposite the held urn."""
    # A single oversized cast for the guard, paired adults at the
    # healer's seat and the smaller, closely grouped children's casts.
    portraits={
        1: ((-.44,.88,.194),(.25,.74,.168),(.67,.41,.101)),
        2: ((-.55,.52,.16),(.06,.93,.21),(.57,.46,.16)),
        3: ((-.61,.41,.12),(-.26,.63,.145),(.29,.89,.207),(.67,.48,.11)),
        5: ((-.07,1.05,.229),),
        6: ((-.36,.87,.20),(.37,.79,.201)),
        7: ((-.65,.37,.114),(-.32,.5,.143),(.09,.62,.16),(.5,.56,.146))}
    m=I.tier(seed,memorials=portraits[seed])
    side=1 if seed<4 else -1
    q=Mesh()
    I._urn_relief(q,side*.34,.68+.062*(seed%4),.19,seed)
    I._urn_relief(q,side*.771,.41+.061*(seed%3),.141,seed+1)
    # One more badge high against the masonry. It clears the small
    # offerings on the front half of the ledge.
    I._urn_relief(q,side*.022,.46+.047*(seed%3),.112,seed+2)
    m.add(q,(0,-.04,-1.179))
    # Patinated wave mouldings turn back over the lower niches.
    for j in (-1,1):
        foot=np.array([j*.49,.847,1.08])
        _swell(m,foot-[.452,0,0],foot+[.452,0,0],.216,.016)
        for dx in (-.452,.452):
            at=foot+[dx,0,0]
            craft.member(m,at,at+[0,.24,0],.055,.064,BRZ,"bar",arris=.006)
    # Vary the size of the central bronze memorial among the households.
    # The backing stays at its original depth and its tenon remains seated.
    for p,uv,c,n in m.parts[METAL]:
        if p[:,:,2].min()>1.45 and abs(p[:,:,0]).max()<.31:
            p[:,:,2]=1.459+(p[:,:,2]-1.459)*(.83+.046*(seed%5))
            n[:,:,2]/=.83+.046*(seed%5)
            n[:]=unit(n)
    for z,d,h in ((.051,.33,.099),(.127,.284,.061),(1.31,.275,.052)):
        craft.member(m,(-1.195,-.009,z),(1.195,-.009,z),d,h,M.STONE,"rib",arris=.013)
    m.solid((0,-.077,.14),(2.22,.133,.28))
    m.solid((0,-.077,1.376),(2.22,.133,.168))
    return m


def mount(case):
    m=Mesh()
    # The woven travelling case fills its cage. The small local stone
    # vessels take narrower hoops and a lower socket below the lid.
    scale={None:(1,1,1),"48":(.61,.71,.73),"49":(.56,.65,.905)}
    m.add(I.urn_mount(True),scale=scale[case])
    return m


def altar():
    """Octagonal altar. A broken arris below a level top for the passage papers."""
    m,R=Mesh(),rand("seven crossings")

    def rim(x,y,z,cut):
        return np.array([(-x+cut,-y,z),(x-cut,-y,z),(x,-y+cut,z),(x,y-cut,z),
                         (x-cut,y,z),(-x+cut,y,z),(-x,y-cut,z),(-x,-y+cut,z)])

    def course(x,y,z,h,cut,tint):
        lo=rim(x-.017,y-.017,z,cut)
        hi=rim(x-.029,y-.029,z+h,cut)
        # Knocked corners and nicks occur on the lower bevel, never on the bed.
        for i in range(8):
            j=(i+1)%8
            n=max(5,round(math.dist(lo[i],lo[j])/.052))
            t=np.linspace(0,1,n)[:,None]
            bottom=lo[i]+(lo[j]-lo[i])*t
            top=hi[i]+(hi[j]-hi[i])*t
            jitter=np.array([R.uniform(-.014,.014) for k in t])[:,None]
            jitter=np.clip(jitter,-.015,min(.014,(h-.058)*.39))
            jitter[[0,-1]]=0
            if h>.11:
                for k in range(3,n-1,6):
                    jitter[k,0]=max(-.024,jitter[k,0]-R.uniform(.012,.026))
            edge=rim(x,y,z+.031,cut)
            a=edge[i]+(edge[j]-edge[i])*t
            normal=unit(np.cross(lo[j]-lo[i],Z))
            p=np.stack([bottom,a+jitter*(normal+Z),a+Z*(h-.058)+jitter*(normal-Z),top])
            uv=np.stack(np.broadcast_arrays(t.T*math.dist(lo[i],lo[j])*.5,
                        row("plain",np.array([.96,.78,.26,.06]))[:,None]),-1)
            shade = np.clip(1.+jitter*8.,.52,1.13)
            m.grid(TRIM,p,uv,shade[None,:,:]*np.array([.72,.92,1.11,1.02])[:,None,None]*np.ones(3)*tint,False)
        m.poly(TRIM,lo[::-1],None,.49)
        m.poly(WALL,hi,None,tint)
        m.solid((0,0,z+h/2),(2*x,2*y,h))

    course(1.386,.668,0,.141,.229,1.06)
    course(1.318,.608,.127,.066,.219,1.28)
    course(1.366,.646,.515,.071,.205,1.17)
    course(1.38,.66,.572,.138,.131,1.36)
    m.solid((0,0,.35),(2.58,1.142,.36))
    return m


def panels():
    m,R=Mesh(),rand("panelwork")
    x,y,z,cut=1.29,.571,.173,.217
    P=np.array([(-x+cut,-y,z),(x-cut,-y,z),(x,-y+cut,z),(x,y-cut,z),
                (x-cut,y,z),(-x+cut,y,z),(-x,y-cut,z),(-x,-y+cut,z)])
    for i,a in enumerate(P):
        b=P[(i+1)%8]
        n=unit(np.cross(b-a,Z))
        m.quad(TRIM,a,b,b+Z*.36,a+Z*.36,None,.72)
        count=3 if i in (0,4) else 1
        for j in range(count):
            left=a+(b-a)*j/count
            right=a+(b-a)*(j+1)/count
            u=unit(right-left)
            c=left+n*.009+Z*.179
            d=right+n*.009+Z*.179
            craft.member(m,c,d,.038,.314,BRZ,"plate",arris=.014,col=(.68,.92,.9))
            _swell(m,left+u*.042+n*.032+Z*.053,right-u*.042+n*.032+Z*.053,.246,.017)
            block(m,left+n*.021,(.072,.067,.352),R,yaw=math.atan2(u[1],u[0]),solid=False)
            for z in (.025,.321):
                off=n*.044+Z*z
                craft.member(m,left+off,right+off,.041,.046,M.STONE,"a",arris=.007,col=1.24)
            craft.pin(m,c,c+n*.055,.021,BRZ,"plate",heads=(False,True),col=1.24)
    return m


def sill(seed):
    """The lower part of a household shrine, proud of the urn ledge."""
    m,R=Mesh(),rand(f"sill{seed}")
    for k,(z,d,h) in enumerate(((.002,.30,.116),(.102,.252,.108),(.198,.214,.066))):
        count=5 if k%2 else 4
        length=2.47/count
        for j in range(count):
            x=-1.235+length*(j+.5)
            block(m,(x,-d/2+.016,z),(length-.009,d+R.uniform(-.014,.015),h),
                  R,col=R.uniform(.94,1.25),solid=False)
    m.solid((0,-.125,.119),(2.47,.25,.238))
    for sign in (-1,1):
        for z,b,d,h in ((0,.446,.476,.158),(.147,.381,.386,.147),(.28,.325,.36,.092)):
            block(m,(sign*1.326,-.099,z),(b,d,h),R,solid=False)
        m.solid((sign*1.326,-.11,.17),(.4,.407,.34))
    # The arch springs from behind the caps. Separate voussoirs follow the
    # egg-shaped opening all the way over the recessed family ledge.
    path=egg(0,.28,2.35,2.36,foot=.94,n=16)[1:]
    t=unit(np.gradient(path,axis=0))
    path=path+.189*t[:,[1,0]]*[1,-1]
    p=np.c_[path[:,0],np.full(len(path),.021),path[:,1]]
    for j in range(0,len(path)-1,3):
        q=p[j:j+4].copy()
        q[0]+=.002*unit(q[1]-q[0])
        q[-1]+=.002*unit(q[-2]-q[-1])
        sweep(m,TRIM,q,.136,R.uniform(.146,.17),I.FRONT,R.uniform(.94,1.24),band="plain")
    return m


def cloth(runner=False, w=1.54, h=1.67):
    """Madder silk drawn up at the nails, losing its warp in unequal tassels."""
    if runner:
        w,h=.85,.58
    m=Mesh()
    if runner:
        # The runner turns over the ledge in front of the offering rectangle.
        m.add(wares.cloth([(-.425,.017,.104),(.425,.017,.104),(.435,-.126,.104),
                           (-.435,-.126,.104)],DYES,"red",sag=0.,hem="roll",
                          thick=.008,col=(.93,.64,.51),held=True,seed=17))
        craft.member(m,(-.45,-.095,.054),(.45,-.095,.054),.048,.073,BRZ,"strap",arris=.007)
    else:
        m=M.banner(w,h,torn=True)
        del m.parts[CLOTH]
    rng=np.random.default_rng(225 if runner else 8)
    niche=not runner and w==1.03 and h==2.19
    count=69
    if niche:
        # Measure the cuts on the flat silk. The broad centre stays whole,
        # even where the heat has eaten up both sides of its lower border.
        rows,cols=np.indices((37,count))
        u=cols/68
        v=rows/36
        hem=np.interp(cols[0],[0,3,7,12,15,19,23,29,33,38,41,46,51,55,60,64,66,68],
                      [21,25,19,13,16,22,18,24,26,29,25,27,22,19,29,32,36,30])
        hem+=rng.uniform(-1.5,1.5,count)
        # Draw both corners to points on the pole and the long tie.
        # Pack more silk into each pin than into the open span. The
        # outermost two warps turn back down just beyond the heads.
        span=np.clip((cols-2)/64,0,1)
        bow=4*span*(1-span)
        gathered=span-.095*np.sin(math.tau*span)
        x=w*(gathered-.5)*64/68+.007*(cols-2-64*span)
        slack=v*(.62+.38*v)
        drop=.53*span+.42*bow*(1-.42*slack)+1.62*slack
        drop+=.031*np.abs(cols-2-64*span)
        # Radiating pleats open into the belly. The ridges between
        # them dip lower towards the right as the lower tie takes load.
        crease=np.zeros_like(u)
        for arm,phase in ((u-2/68,.4),(66/68-u,-.7)):
            angle=np.arctan2(1.4*v,.044+arm)
            crease+=np.sin(14*angle+phase)*np.exp(-6*arm-2*v)
        roll=np.sin(42*v/(.46+.67*bow)+3.4*span-1.2)*bow*np.exp(-3*v)
        fold=np.sin(27*u+2.4*np.cos(7*v+3*u))+.41*np.sin(59*u-8*v+np.sin(9*v))
        fold*=1-np.exp(-6*v)
        crease*=1-np.exp(-24*v)
        # The free ends twist back around the surviving selvages.
        x+=drop*(drop-.53)*(.027+.008*np.sin(7*drop+9*u))
        d=.18+.15*bow+.068*slack+.105*roll+.092*crease+.058*fold
        p=np.stack((x,-d,-drop),2)
        repeat=np.interp(v,[0,1/3,2/3,1],[.028,.553,.028,.553])
        uv=np.stack((.002+.846*u,DYES.v("red",repeat)),2)
        nap=np.clip(.5+.3*np.cos(23*u-20*v)+rng.normal(0,.21,u.shape),0,1)
        shade=np.clip(.67+.32*fold+.52*roll+.43*crease+.33*nap,.25,1.24)
        tint=shade[...,None]*[1.04,.51,.47]
        # The lining turns out along the bias of a rent. Wider burns
        # split the edge while only small punctures reach the middle.
        cuts=rows-hem
        for j,k,a,b,lean in ((12,15,3.5,3.9,3.),(21,10,1.4,1.1,.7),
                             (29,21,1.6,2.5,1.6),(39,13,2.1,1.4,-1.8),
                             (54,18,5.,5.3,-2.6),(62,25,1.3,2.8,.4),
                             (1,16,2.6,2.7,.8),(67,26,2.,2.6,-.5)):
            along=(rows-k)/b
            across=(cols-j-lean*along-.44*np.sin(rows*2+j))/a
            cuts=np.maximum(cuts,(1-np.hypot(across,along))*a)
        lip=np.exp(-((cuts+.45)/1.2)**2)
        p[:,:,1]-=lip*(.024+.013*np.sin(cols+rows))
        tint+=lip[...,None]*[.37,.35,.26]+(v*nap)[...,None]*[.16,.27,.23]
        tube(m,ROPE.mat,p[0]+[0,-.005,0],.009,3,col=(1.4,.96,.54))
        # Overcast the rolled edge with short diagonal stitches. Work
        # along the actual turn of the cloth so each end bites into it.
        for j in range(2,66,2):
            a=p[0,j]
            b=.58*p[0,j+1]+.42*p[1,j+1]
            tube(m,ROPE.mat,[a,(a+b)*.5+[0,-.014,0],b],.0036,3,
                 col=(1.62,1.11,.58) if j%6 else (1.15,.26,.21))
        m.grid(CLOTH,p,uv,tint,True,flip=True)
        P,U,C,N=m.parts[CLOTH].pop()
        # Use the same diagonal as the flipped grid so every filament
        # starts on surviving silk, including at a torn corner.
        ids=np.arange(rows.size).reshape(rows.shape)
        quad=np.stack((ids[1:,:-1],ids[1:,1:],ids[:-1,1:],ids[:-1,:-1]),2)
        faces=quad[:,:,[0,1,2,0,2,3]].reshape(-1,3)
        keep=cuts.ravel()[faces].mean(1)<0
        # A cut can maroon a single triangle between two missing rows.
        # Keep triangles sharing a full edge with the rest of the weave.
        edge=faces[:,[[0,1],[1,2],[2,0]]]
        _,indices=np.unique(edge.min(2)*ids.size+edge.max(2),return_inverse=True)
        key=indices.reshape(-1,3)
        keep&=(np.bincount(key[keep].ravel(),minlength=key.max()+1)[key]>1).any(1)
        m.tris(CLOTH,P[keep],U[keep],C[keep],N[keep])
        loose=np.intersect1d(faces[keep],faces[~keep])
        # A few intact wefts still span a tear. Match its two lips on
        # the same pick, leaving slack where the warp has pulled free.
        for k,j in ((11,21),(12,39),(13,39),(15,55),(16,55),(17,55),(19,53),(21,29)):
            ends=loose[loose//count==k]%count
            left,right=ends[ends<j],ends[ends>j]
            if not len(left) or not len(right) or right[0]-left[-1]>12:
                continue
            a,b=p[k,[left[-1],right[0]]]
            mid=.5*(a+b)+[0,-.018,-.012*(k%4+1)]
            tube(m,ROPE.mat,[a,.35*a+.65*mid,.23*b+.77*mid,b],.0027,3,
                 col=(1.53,.89,.55))
        for idx in rng.choice(loose,min(82,len(loose)),replace=False):
            k,j=divmod(idx,count)
            a=p[k,j]
            reach=rng.uniform(.039,.192) if k>=hem[j]-1 else rng.uniform(.022,.089)
            curl=rng.uniform(-.032,.032)
            b=a+[curl,-.014,-reach]
            path=[a,a+[curl*.3,-.024,-.38*reach],b]
            tube(m,ROPE.mat,path,[.0045,.003,.0008],3,
                 col=(1.32,.81,.48) if j%4==0 else (1.03,.29,.22))
        # Fasten the fringe along exposed, downward-facing edges only.
        exposed=np.bincount(key[keep].ravel(),minlength=key.max()+1)[key]==1
        for start,end in edge[keep[:,None]&exposed]:
            k,j=divmod(start,count)
            if end%count<=j or k<hem[j]-2:
                continue
            a,b=p.reshape(-1,3)[[start,end]]
            cover.fringe(m,b,a,(.08*math.sin(j),-.19,-1),rng.uniform(.049,.156),
                         I.FRONT,ROPE,(1.03,.31,.31),rng,lift=.005)
    else:
        u=np.linspace(0,1,count)
        # Pull the worn hem up from the bottom between surviving tassels.
        ends=(.89+.045*np.sin(u*21)+rng.uniform(-.04,.044,count))
        for x,deep,b in ((.115,.13,.012),(.28,.22,.019),(.62,.14,.025),(.85,.16,.02)):
            ends-=deep*np.exp(-((u-x)/b)**2)
        if not runner:
            ends-=.212*np.exp(-((u-.53)/.064)**2)
        v=np.linspace(0,1,31)[:,None]
        t=v*.58+v**2*(ends[None]-.58)
        u=u[None]
        fold=np.sin(36*u+.91*np.sin(6*t))+ .47*np.sin(61*u-3.8*t)
        if w<1.2 and not runner:
            # Wind lifts the detached half. The two remaining nails hold
            # tight pleats while the rest of the cloth bellies out.
            fold+=.42*np.sin(84*u+2*t)*np.cos(12*t)+.51*np.sin(16*u-4*t)
        gather=np.minimum(1.,t*5)
        x=w*(u-.5)*(1+.048*gather)+w*.022*t*np.sin(18*u+2*t)
        d=(.123 if runner else .18)+.053*t+fold*(.031 if runner else .069)*gather
        if runner:
            d+=.037*np.sin(4*t)
        z=(.105 if runner else 0)-h*t-.023*np.sin(4*math.pi*u)**2*(1-t)
        p=np.stack([x,-d,z],2)
        uv=np.stack(np.broadcast_arrays(.008+u*.234,DYES.v("red",.044+.46*t)),-1)
        # The sill has wicked damp up both lengths of silk. Broken
        # warp threads open into narrow holes just above the tassels.
        wear=np.clip(t+.11*np.sin(36*u+7*t)+rng.normal(0,.076,t.shape),0,1)
        tint=(.85+.21*fold-.25*wear)[...,None]*[1.04,.57,.51]
        tint+=wear[...,None]**3*[.055,.12,.09]
        # Fold crests lose their red first, especially at the sharp return
        # over the offering table. Knotted areas retain a darker dye.
        abrasion=np.clip(.48*fold+.18*np.cos(75*u-36*t)+.4*wear,0,1)
        if runner:
            abrasion=np.maximum(abrasion,.94*np.exp(-((t-.087)/.066)**2))
        tint+=abrasion[...,None]**2*[-.38,.43,.36]
        if w<1.2 and not runner:
            # A pin has pulled out above the fire. The loose panel hangs
            # from the two surviving corners in a diagonal catenary.
            sag=np.sin(np.pi*u)**1.3*(1.62-.99*u)
            for anchor in (.029,.971):
                spread=.049+.19*t
                wave=(u-anchor)/spread
                p[:,:,1]+=.037*np.cos(17*wave)*np.exp(-wave**2-3*t)*np.minimum(1.,t*18)
            p[:,:,2]-=.28*sag*(1-.43*t)+.21*u*(1-.65*t)
            p[:,:,1]-=.084*t*np.cos(12*u+3*t)+.059*np.sin(14*t+4*u)*t
            p[:,:,0]+=.048*t*t*np.sin(24*u+8*t)
            tint+=np.clip((v-.74)*3.8,0,1)[...,None]*[.13,.27,.19]
            wear=np.clip(.42+.39*np.cos(27*u-21*t)+rng.normal(0,.38,t.shape),0,1)
            tint*=.61+.65*wear[...,None]
            tint+=np.maximum(.0,wear-.69)[...,None]*[.16,.39,.32]
            # Pale broken wefts still hanging on to the two sides of a tear.
            for j in (8,19,36,42,58):
                for i in range(0,6,1):
                    a=p[-1,j-3+i]
                    b=a+np.array([.032*math.cos(j+i),-.039,-.133-.026*(i*j%7)])
                    path=[a,a*.66+b*.34+[.011,-.016,0],a*.24+b*.76+[-.017,0,0],b]
                    tube(m,ROPE.mat,path,[.005,.004,.003,.0009],4,col=(1.23,.65,.38))
        if runner or w>=1.2:
            # The silk has slipped on the second and fourth pins. The
            # cascade starts below the fixed selvage and loosens at the hem.
            fan=np.sin(4*math.pi*u)**2
            slack=np.sin(math.pi*u)*np.sin(8*t+6*u)
            p[:,:,2]-=(.021 if runner else .071)*fan*(1-t)
            p[:,:,1]-=gather*(.031 if runner else .072)*(1+slack+.38*np.sin(55*u-13*t))
            p[:,:,0]+=(.039 if runner else .063)*t*slack
            # Worn, unevenly bleached patches over the ridges.
            dye=.55+.17*np.sin(31*u+11*t)+.21*np.cos(16*t-9*u)+.19*wear
            tint*=dye[...,None]*[.79,.71,.82]
            tint+=np.clip((abrasion+.38*wear-.59),0,1)[...,None]*[.19,.18,.24]
        m.grid(CLOTH,p,uv,tint,True,flip=True)
        P,U,C,N=m.parts[CLOTH].pop()
        centre=P.mean(axis=1)
        x,z=centre[:,0]/w+.5,((.105 if runner else 0)-centre[:,2])/h
        holes=np.full(len(x),np.inf)
        for i in range(22):
            a,b=rng.uniform(.04,.96),rng.uniform(.32,.85)
            d=((x-a)/rng.uniform(.004,.017))**2+((z-b)/rng.uniform(.017,.056))**2
            holes=np.minimum(holes,d)
        keep=holes>(2.6 if w<1.2 and not runner else 1.)
        C[holes<2.2]*=[1.22,1.54,1.48]
        m.tris(CLOTH,P[keep],U[keep],C[keep],N[keep])
        if runner or w>=1.2:
            # Pale linen stitches remain where the metal heads have
            # abraded the warp. Let individual loops stand proud.
            for j in range(1,count-2,2):
                a,b=p[2,j],p[2,j+1]
                tube(m,ROPE.mat,[a,(a+b)*.5+[0,-.008,-.004],b],.0027,3,
                     col=(1.62,1.27,.76) if j%7 else (.61,.22,.14))
            for j in (2,18,34,50,66):
                line=p[:5,j]+[0,-.004,0]
                tube(m,ROPE.mat,line,.0042,3,col=(1.42,.98,.64))
        for j in range(count-1):
            a,b=p[-1,j],p[-1,j+1]
            cover.fringe(m,b,a,(.08*math.sin(j),-.19,-1),rng.uniform(.061,.154)*(1 if runner else 1.54),
                         I.FRONT,ROPE,(1.03,.31,.31),rng,lift=.005)
            if j%3==0:
                end=a+[.015,-.022,-rng.uniform(.045,.169)]
                craft.rope(m,[a,(end+a)*.5+[.01,0,0],end],.005,ROPE,sides=4,col=(1.12,.32,.29),tail=False)
    for j in ((2,66) if niche else (2,18,34,50,66)):
        a=p[0,j]
        if w<1.2 and not runner and j in (2,66):
            tube(m,METAL,[(a[0],-.18,.025),a],.015,7,col=1.74)
        craft.turned(m,a+[0,.058,0],I.FRONT,[(0,.015),(.046,.016),(.061,.028),
                     (.071,.028),(.083,.012)],BRZ,"plate",9,col=1.31)
    return m


def star():
    """Chain and piercing made for the star above the crossing papers."""
    from vs_bank import star_screen
    m=M.lamp("star",3.18,True)
    m.add(star_screen(),(0,0,-3.02))
    for p,uv,c,n in m.parts[LAMP]:
        c*=[.91,.50,.31]
    return m


def capital():
    """Jointed facing on the vault rib, projecting clear of the scalloped courses."""
    m=D.capital()
    r=4./math.cos(math.pi/8)-.08
    q=np.linspace(0,1.22,11)
    for j,(a,b) in enumerate(zip(q,q[1:])):
        t=np.linspace(a+.0007,b-.0007,4)
        p=np.stack((0*t,4.11*np.cos(t)-r,3.395+2.66*np.sin(t)),1)
        n=unit(np.stack((0*t,-2.66*np.cos(t),-4.11*np.sin(t)),1))
        sweep(m,TRIM,p,.282-.048*t,.245-.038*t,n,.98+.09*(j%2),band="rib")
        if j in (1,3,6,8):
            t=np.linspace(a-.011,a+.011,3)
            p=np.stack((0*t,4.11*np.cos(t)-r,3.395+2.66*np.sin(t)),1)
            n=unit(np.stack((0*t,-2.66*np.cos(t),-4.11*np.sin(t)),1))
            sweep(m,TRIM,p,.31-.048*t,.273-.038*t,n,1.21,band="plain")
    return m


def crossing_tiles(radius=2.045, count=60):
    """Two courses of inlaid porphyry. Opposed wedges make the broken waves."""
    m,R=Mesh(),rand("waves at Dralas")
    for i in range(count):
        a=(i+.5)*math.tau/count
        width=math.pi/count
        for j in range(2):
            r=radius+.093*j
            # A broad darker path passes through the two kneeling places.
            wear=abs(math.sin(a))**.38
            t=np.linspace(-1,1,5)
            d=a+width*t
            arc=np.c_[np.cos(d),np.sin(d),0*d]
            offset=.042*(1-abs(t))*(-1 if i%2 else 1)
            p=arc*(r+offset[:,None])
            q=p+.09*arc
            h=R.uniform(.009,.015)*(.76+.24*wear)
            centre=(p[2]+q[2])*.5
            face=np.vstack((p,q[::-1],p[0]))
            erosion=np.array([R.uniform(.018,.067) for _ in face])
            erosion[-1]=erosion[0]
            top=face+(centre-face)*erosion[:,None]
            levels=np.stack([face-.004*Z,top+h*.65*Z,top+.041*(centre-top)+h*Z])
            col=np.array((.98,.74,.51) if (i+j)%2 else (.38,.61,.58))*R.uniform(.71,1.14)*(.73+.27*wear)
            uv=levels[...,:2]*1.31
            m.grid(FLOOR,levels,uv,col,False,back=True)
            tile=levels[-1,:-1][::-1]
            m.poly(FLOOR,tile,tile[:,:2]*1.31,col)
    return m


def kneeling_stones():
    """The inner apron, worn pale at the two steps up to the tablets."""
    m,R=Mesh(),rand("kneeling at Dralas")
    for i in range(24):
        start=(i+.012)*math.pi/12
        stop=(i+.988)*math.pi/12
        arc=np.linspace(start,stop,6)
        spoke=np.stack([np.cos(arc),np.sin(arc),0*arc],1)
        wear=abs(spoke[:,1])**8
        courses=np.array([.48,.514,1.11,1.46,1.62,1.65])
        stone=spoke[None]*courses[:,None,None]
        stone[:,0]+=(stone[:,1]-stone[:,0])*R.uniform(.015,.12)
        stone[:,-1]+=(stone[:,-2]-stone[:,-1])*R.uniform(.015,.12)
        height=np.full((6,6),.011)
        height[[0,-1],:]=.001
        height[:,[0,-1]]=.001
        stone[:,:,2]=height*(1-.38*wear)
        uv=stone[...,:2]*R.uniform(.31,.54)+[R.random(),R.random()]
        rub=wear[None]*np.array([.0,.0,.22,.5,.11,0])[:,None]
        shade=(.45+height*38+rub)*R.uniform(.77,1.12)
        m.grid(WALL,stone,uv,shade[...,None]*[.91,.78,.67],False,flip=True)
    return m


def wrap(width=.84, length=.55):
    """Red silk spread under the sorting, the ends doubled back."""
    m=Mesh()
    x,y=np.meshgrid(np.linspace(-.5,.5,31),np.linspace(-.5,.5,19))
    edge=np.maximum(abs(x)*2,abs(y)*2)**8
    ridge=np.sin(31*x+24*y+1.6*np.sin(15*x-3*y))
    z=.008+.023*edge*(1+ridge)+.009*edge*np.cos(36*y+11*x)**2
    p=np.stack([width*x+.033*edge*np.sin(23*y),length*y+.026*edge*np.sin(30*x),z],2)
    uv=np.stack([x+.5,DYES.v("red",.28+y*.51)],2)
    m.grid(CLOTH,p,uv,(.61+.09*np.sin(35*x+11*y))[...,None]*[1.,.91,.85])
    for hem in [p[0],p[-1]]:
        tube(m,METAL,hem,.004,4,.87)
    # The robbers pushed the loose folds to the far side, away
    # from the measured space they use for sorting the fittings.
    u,v=np.meshgrid(np.linspace(0,1,45),np.linspace(0,1,19))
    ripple=np.sin(27*u+4*v+.92*np.sin(12*v-7*u))
    roll=np.sin(math.pi*v)**.75
    z=.006+roll*(.042+.021*ripple+.013*np.cos(41*u-14*v))
    x=-.394-.26*v+.034*roll*np.cos(13*v+17*u)
    y=(u-.5)*(.52+.19*v)+.032*roll*np.sin(24*u+3*v)
    fabric=np.stack((x,y,z),2)
    uv=np.stack((.027+u*.44,DYES.v("red",.15+v*.36)),2)
    m.grid(CLOTH,fabric,uv,(.57+.19*ripple)[...,None]*[1.,.81,.86])
    for hem in (fabric[:,0],fabric[:,-1],fabric[-1]):
        tube(m,METAL,hem,.003,4,.82)
    # The end beside the near chest trails toward the aisle in two
    # folds. Keep it off the sorting rectangle and the fallen chain.
    t,u=np.meshgrid(np.linspace(0,1,27),np.linspace(0,1,19))
    fold=np.sin(16*u+2*np.sin(6*t+u))
    x=.18+.184*u+.11*t+.017*np.cos(t*9+u*2)
    y=-.248-.375*t+.028*np.sin(16*u+5*t)
    z=.008+np.sin(t*np.pi)**.7*(.036+.022*fold+.007*np.cos(t*19+u))
    tail=np.stack((x,y,z),2)
    uv=np.stack((.12+t*.45,DYES.v("red",.12+u*.39)),2)
    m.grid(CLOTH,tail,uv,(.74+.24*fold)[...,None]*[.97,.73,.78])
    for hem in (tail[0],tail[-1],tail[:,-1]):
        tube(m,METAL,hem,.003,4,.93)
    return m


def ambulatory():
    """Fan-cut stones run from the crossing to the eight walls of the vault."""
    m,R=Mesh(),rand("Six mourning households")
    # Stagger the joints as the stones widen towards the niches. Each
    # radial seam crosses the circular inlay on the way to a pier.
    for side in range(8):
        a=side*math.pi/4
        normal=np.array((math.cos(a),math.sin(a),0.))
        tangent=np.array((-normal[1],normal[0],0.))
        for row,n in enumerate((4,5,5,6)):
            joints=np.linspace(-1,1,n+1)
            for i in range(1,n):
                joints[i]+=R.uniform(-.084,.084)
            def point(u,v):
                spoke=normal+math.tan(math.pi/8)*u*tangent
                return (1-v)*2.215*unit(spoke)+v*4.*spoke
            for left,right in zip(joints,joints[1:]):
                path=[]
                for u,v in ((left,row),(right,row),(right,row+1),(left,row+1)):
                    path.append(point(u,v/4))
                edge=[]
                for i,p in enumerate(path):
                    q=path[(i+1)%4]
                    edge.extend((p+(q-p)*R.uniform(.025,.17),q+(p-q)*R.uniform(.023,.15)))
                edge=np.array(edge)
                centre=edge.mean(axis=0)
                # Chips expose the bedding near an outside corner.
                chip=np.array([R.uniform(.022,.124) for _ in edge])[:,None]
                top=edge+(centre-edge)*chip
                h=R.uniform(.003,.007)
                layers=np.stack((edge-.009*Z,top+h*Z))
                layers=np.concatenate((layers,layers[:,:1]),axis=1)
                col=np.array(R.choice(((.75,.71,.77),(.83,.74,.65),(.72,.61,.57))))*R.uniform(.72,1.15)
                uv=layers[...,:2]*R.uniform(.26,.53)+[R.random(),R.random()]
                m.grid(WALL,layers,uv,col*.38,False)
                m.poly(WALL,layers[1,:-1],uv[1,:-1],col)
    return m
