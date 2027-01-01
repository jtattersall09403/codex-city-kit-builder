"""Stone and tackle for the high landings. All rigging is fixed to the work."""
from vs_stock import (BRZ, DARK, ROPE, TRIM, WOOD, Face, Mesh, block, craft,
                      math, np, parts, rand, strip, unit)
from vs_made import STONE, Z, planks
from vs_relief import fan
import vs_tower as T
import vs_wall as W


def _shell_boss(m, centre, seed):
    """Alternating raised reeds and green hollows round a hammered pin."""
    rng=np.random.default_rng(seed)
    t=np.linspace(0,math.tau,25)[:,None]
    rib=np.cos(12*t)
    rs=np.array([.024,.063,.142,.175,.191,.205,.212,.203])[None,:]
    a=t+.32*np.sin(rs*14)
    r=rs*(1+.032*rib)
    relief=np.array([.171,.162,.125,.081,.124,.119,.082,-.11])
    high=relief+rib*np.array([.003,.014,.028,.013,.001,.001,.001,.001])
    p=np.stack([r*np.cos(a),-high,r*np.sin(a)],2)+centre
    uv=np.stack(np.broadcast_arrays(t*.32,BRZ.v("plate",.13+rs*3.5)),2)
    # Only the rubbed crests and the turned lip still show bright bronze.
    patina=np.array([.37,1.52,1.23])
    bright=np.array([1.85,1.58,.94])
    k=np.clip(.49+.46*rib+.23*np.sin(t*3)+rng.uniform(-.09,.09,r.shape),0,1)
    k[:,4:7]=[.47,.98,.46]
    k[:,-1]=.19
    k[-1]=k[0]
    m.grid(BRZ.mat,p,uv,patina+k[...,None]*(bright-patina),False)
    craft.turned(m,centre,(0,-1,0),[(.064,.036),(.147,.046),(.163,.043),
                 (.18,.012)],BRZ,"plate",12,1.67)


def _joint_moss(m, centre, w, depth, seed):
    """Dark cushions over a joint with narrow rootlets trailing down the riser."""
    from vs_stock import ASH
    import vs_green as green
    rng=np.random.default_rng(seed)
    u=np.linspace(-.5,.5,13)
    roll=.5+.27*np.sin(14*u+seed)+rng.uniform(-.21,.21,len(u))
    run=.37+roll*.64
    z=np.array([-.068,-.004,.039,.017,-.045,-.059,-.07])[:,None]
    z=z*run-depth*roll*np.array([0,0,0,0,0,.76,1.])[:,None]
    y=np.array([.12,.062,.016,-.018,-.033,-.019,.047])[:,None]*run
    p=centre+np.stack([np.broadcast_to(u*w,z.shape),y,z],2)
    # The ash field gives the damp bed a fine granular surface. The
    # runner fibres above carry their own grain down the hanging ends.
    uv=np.stack([p[...,0]*1.6,(p[...,1]+p[...,2])*1.6],2)
    c=np.array([.11,.17,.046])*np.array([.31,.76,1.24,1.,.79,.54,.24])[:,None,None]
    m.grid(ASH,p,uv,c*(roll[None,:,None]+.49),True,back=True)
    if w>.8:
        m.add(green.fringe(w,depth+.27,seed+301),centre)
        for j in (2,6,10):
            green._runner(m,p[2,j],rng.uniform(-.26,.27),.16,
                          rng.uniform(.31,.79),rng)
    # Narrow grass at the root of the cushion, with irregular dry ends.
    for _ in range(4):
        k=rng.integers(2,len(u)-2)
        foot=p[2,k]-[0,0,.023]
        a=rng.uniform(-1.41,1.41)
        h=rng.uniform(.056,.187)
        axis=h*np.array([np.sin(a),-np.cos(a),0])
        side=.012*np.array([np.cos(a),np.sin(a),.14])
        tip=foot+axis*.79+Z*h*rng.uniform(.35,1.05)
        bend=foot+axis*.26+Z*h*.69
        blade=np.array([[foot-side,foot+side],[bend-side*.86,bend+side*.86],
                        [tip-side*.05,tip+side*.05]])
        uv=np.stack([blade[...,2],ROPE.v("bark",np.tile([.36,.52],(3,1)))],2)
        shade=np.array([.29,.88,1.34])[:,None,None]*np.array([.44,.84,.23])
        for back in (False,True):
            m.grid(ROPE.mat,blade,uv,np.broadcast_to(shade,blade.shape),back=back)


def _knocked(m, centre, size, seed):
    """The outer stones of the cheek take strikes at a different height on each tread."""
    from vs_stock import FLOOR
    rng=np.random.default_rng(seed)
    w,d,h=size
    x,y=w*.5,d*.5
    u=rng.uniform(-x*.55,x*.55)
    # Keep the break on the projecting lip and behind the line of the corner.
    ring=np.array([[-x,-y],[u-.062,-y],[u,-y],[u+.052,-y],[x,-y],
                   [x,0],[x,y],[-x,y],[-x,0]])
    loss=rng.uniform(.018,.056,len(ring))
    loss[2]=rng.uniform(.065,.125)
    p=np.zeros((4,len(ring),3))
    p[...,:2]=ring*(1-loss[:,None]*np.array([0.,0.,.46,.79])[:,None,None]/[x,y])
    p[...,2]=np.array([0.,h,h,h])[:,None]-loss*np.array([0.,1.43,.52,.09])[:,None]
    p+=centre
    loop=np.r_[0:len(ring),0]
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(ring[loop],axis=0),axis=1))]
    uv=np.stack(np.broadcast_arrays(arc[None,:],p[:,loop,2]),2)/3+rng.random(2)
    c=np.array([[.33,.38,.23],[.61,.64,.49],[1.07,1.02,.91],[.81,.85,.69]])
    tint=c[:,None]*rng.uniform(.73,1.17,(1,len(ring),1))
    m.grid(FLOOR,p[:,loop],uv,tint[:,loop],False)
    m.poly(FLOOR,p[-1],p[-1,:,:2]/3,.86)
    m.poly(FLOOR,p[0,::-1],p[0,::-1,:2]/3,.41)


def landing(back=.5):
    """A rider can turn on the head. Catch the exposed corners with keyed stones."""
    width = 3.2+16*back
    m = W.stepped(width, 9, .75, back, climb=False)
    R = rand("landing")
    for i in range(9):
        r = width/2-i*back
        z = .75*i
        parts.ringstrip(m, T.square(2*r), z+.49, z+.57, .076, TRIM, strip("plain"), col=.64, back=.09)
        for x in (-1, 1):
            for y in (-1, 1):
                centre = x*(r-.17), y*(r-.17), z+.015
                block(m, centre, (.61,.61,.58), R, solid=False)
                block(m, (*centre[:2], z+.56), (.68,.68,.22), R, solid=False)
        if i < 8:
            for sign in (-1, 1):
                n = math.ceil((r-1.55)/1.13)
                step = (r-1.55)/n
                for j in range(n):
                    x = sign*(1.35+step*(j+.5))
                    block(m, (x,-r+.17,z+.57), (step-.023,.57,R.uniform(.202,.24)), R, solid=False)
        if i < 6:
            for sign in (-1,1):
                spread=min(1.66,r-1.51)
                _joint_moss(m,[sign*(r-.51*spread),-r-.119,z+.774],
                            spread,.24+.18*(i%3),44+i*7+sign)
        if i in (0,3,6):
            for sign in (-1,1):
                f = Face((-r,-r-.14,z), (r,-r-.14,z), (-r,-r-.14,z+.6), (r,-r-.14,z+.6))
                fan(m, f, r+sign*(r-.17), .06, .068, .39, 7)
                _shell_boss(m,[sign*(r-.19),-r-.202,z+.263],13*i+sign+1)
    return m


def stair():
    m = W.stair(2.45, 27, .25, .30, seed=2, worn=True)
    R = rand("great flight")
    for s in (-1, 1):
        x = 1.435*s
        for i in range(27):
            y = i*.30
            h = .42+(y+.25)*6.75/8.35
            _knocked(m,(x,y+.12,h-.18),(.49,.34,R.uniform(.409,.45)),22*i+s+1)
            if i%5==2:
                _joint_moss(m,[x,y-.047,h+.222],.42,.17,87*i+s)
            # Heel stones flanking the worn centre.
            block(m, (s*1.05,y+.13,i*.25+.14), (.34,.315,.13), R, solid=False)
        for i in (0, 9, 18, 26):
            y = i*.3
            h = i*.25
            block(m, (x,y,h-.18), (.63,.58,1.13), R, solid=False)
            block(m, (x,y,h+.91), (.7,.64,.17), R, solid=False)
            block(m, (x,y,h+1.07), (.51,.46,.14), R, solid=False)
            f = Face((x-.3,y-.30,h), (x+.3,y-.30,h), (x-.3,y-.30,h+1), (x+.3,y-.30,h+1))
            fan(m, f, .30, .59, .077, .28, 5)
    return m


def bridge(L, rise, sag, seed, w=1.4):
    """Follow the plank joints. Both rails tie to the uprights above projecting cleats."""
    m = planks(L, w, sag, seed, rise=rise)
    R = rand(f"planks{L}{seed}")
    X = np.linspace(0, L, math.ceil(L/3.1)+1)
    for i in range(1,len(X)-1):
        X[i] += R.uniform(-.15,.15)
    heights = rise*X/L-sag*(1-(X/L*2-1)**2)
    for x,z in zip(X,heights):
        craft.member(m,(x,-w*.64,z-.117),(x,w*.64,z-.117),.14,.18,DARK,"beam1",arris=.013)
    for side in (-1,1):
        y = side*(w/2-.055)
        prev = None
        for i,(x,z) in enumerate(zip(X,heights)):
            p = (x,y,z+.56)
            craft.turns(m,p,Z,.092,.092,3,.014,ROPE)
            craft.turns(m,(x,y+side*.126,z-.117),(0,1,0),.14,.18,3,.018,ROPE)
            if prev is not None:
                # A bight of the hauling rope hangs to dry on the upper rail.
                if (i+side+seed)%2:
                    loop = np.linspace(0,math.tau,20)
                    fall = R.uniform(.34,.92)
                    t = np.c_[x+.13*np.cos(loop),y+side*(.112+.036*np.sin(3*loop)),
                              z+.56-fall*(1-np.sin(loop))*.5]
                    craft.rope(m,t,.021,ROPE,sides=6,tail=False)
                    craft.rope(m,[p,t[5],t[4]],.022,ROPE,sides=5,tail=False)
                craft.rope(m,craft.sag(prev,p,R.uniform(.09,.17),7),.024,ROPE,sides=5,tail=False)
            if (seed+i+side)%3:
                a = np.array([x,y+side*.125,z-.19])
                craft.rope(m,[a,a+[.043,side*.075,-.09],a+[.032,side*.095,-.25],
                              a+[R.uniform(-.11,.11),side*.12,R.uniform(-.69,-.36)]],.017,ROPE,sides=5)
            prev = p
    return m


def lip():
    m = T.lip(deep=1.6)
    # Two gilt tusks rise out of the lip and curl over the egg-shaped
    # door. Their feet bracket the clear route between the uprights.
    from vs_stock import curve, tube, METAL
    for hand in (-1,1):
        rail=curve([(hand*1.18,-.09,.03),(hand*1.2,-.136,.83),
                    (hand*1.14,-.126,1.97),(hand*.82,-.19,2.63),
                    (hand*.47,-.15,3.04),(hand*.53,-.067,3.55)],5)
        t=np.linspace(0,1,len(rail))
        radius=.114-.093*t**3
        tube(m,METAL,rail,radius,9,(1.64,1.35,.93),cap=True)
        for j in (1,8,13,17,21):
            r=radius[j]
            axis=unit(rail[j+1]-rail[j-1])
            craft.turned(m,rail[j],axis,[(-.064,r*.94),(-.046,r+.016),
                         (.03,r+.022),(.049,r*.97)],BRZ,"strap",9,1.69,cap=False)
            craft.member(m,rail[j],rail[j]+[0,.27,0],.076,.071,BRZ,"bar",arris=.009)
            craft.turned(m,rail[j]-[0,r,0],(0,-1,0),[(0,.059),(.031,.067),
                         (.056,.043),(.072,.014)],BRZ,"plate",8,1.8)
    for w,d,z,h,k in [(2.72,1.68,-.23,.14,"rib"), (2.46,1.49,-.39,.18,"names"),
                      (2.16,1.29,-.53,.14,"a"), (1.99,1.08,-.63,.11,"rib")]:
        craft.member(m,(-w/2,-d/2,z),(w/2,-d/2,z),d,h,STONE,k,arris=.024)
    for x in (-.83,.83):
        craft.member(m,(x,-.18,-1.39),(x,-.18,-.54),.67,.59,STONE,"a",arris=.046)
        f = Face((x-.4,-.32,-1.5),(x+.4,-.32,-1.5),(x-.4,-.32,0),(x+.4,-.32,0))
        fan(m,f,.4,.23,.21,.62,9)
    return m


def crown(w, count, over, hook, corners):
    """Stone sleeves sit on the four rising ribs, below the inward turn."""
    v = w-T.STEP*count
    fat = w/9.6*.35+.65
    m = Mesh()
    for z,h,out,band in [(-.67,.12,.21,"plain"),(-.52,.29,.25,"rib"),(-.205,.14,.33,"plain")]:
        parts.ringstrip(m,T.square(v),z,z+h,out,TRIM,strip(band),col=.96,back=.09)
        # The broken roof can be reached from the slope. Support each
        # ledge from its return to its nose, leaving the middle open.
        edge=v/2+out
        inside=v/2-.09
        for hand in (-1,1):
            offset=hand*(edge+inside)*.5
            m.solid((0,offset,z+h*.5),(2*edge,edge-inside,h))
            m.solid((offset,0,z+h*.5),(edge-inside,2*inside,h))
    for i in corners:
        radial = unit([*T.square(2)[(i+2)%4],0])
        for q,offset,slope in [(.07,.082,.28/over),(.32,.16,0),(.62,-.10*hook,-1.35*hook/over),(.86,-.62*hook,-3*hook/over)]:
            width = .62*fat*(1-.86*q**1.5)
            depth = .62*fat*(1-.80*q**1.5)
            axis = unit(Z+radial*slope)
            out = unit(radial-Z*slope)
            p = radial*(v/math.sqrt(2)+offset)+Z*(over*q)-out*.42*depth
            craft.hoop(m,p,axis,width,depth,.22*width,STONE,"rib",up=out,gauge=.046)
            craft.hoop(m,p+axis*.168*width,axis,width,depth,.082*width,BRZ,"strap",up=out,gauge=.029)
    return m


def cradle():
    """The packers' trestle with a bolted top rail for the riding shell."""
    m = Mesh()
    craft.member(m,(-1.36,0,2.53),(1.36,0,2.53),.16,.16,WOOD,"beam1",arris=.014)
    for x in (-1.14,1.14):
        for side in (-1,1):
            a,b = np.array([x,.64*side,0]),np.array([x,0,2.57])
            craft.member(m,a,b,.14,.13,DARK,"beam0",arris=.009)
            craft.hoop(m,a+(b-a)*.09,b-a,.14,.13,.16,BRZ,"strap")
        craft.member(m,(x,-.51,.74),(x,.51,.74),.116,.1,WOOD,"beam1")
        craft.turns(m,(x,0,2.53),(1,0,0),.2,.18,6,.018,ROPE)
        m.solid((x,0,.4),(.16,1.06,.8))
    # Lash a roll of hide to the transverse foot rail. Two straps go
    # all the way round it and back through the rail. The seam is uppermost.
    from vs_stock import CLOTH, DYES, tube, noise2
    a,t = np.meshgrid(np.linspace(0,math.tau,49),np.linspace(-.54,.54,37))
    b = np.exp(-((abs(t)-.30)/.049)**2)
    radius = .202-.032*b+.003*np.cos(17*a+26*t)+.007*np.sin(5*a+13*t)+.009*np.sin(27*t)
    radius += .014*np.sin(9*a+4*t)*np.clip((abs(t)-.36)*6,0,1)
    # Roll ends seat in the same plane as the coiled selvedge.
    x,z = 1.36,.78
    p = np.stack((x+radius*np.cos(a),t,z+radius*np.sin(a)),2)
    uv = np.stack((.125+.084*t,DYES.v("hide",.28+.064*a)),2)
    # Interrupted tooling under the buckle and salt-darkened belt marks.
    tooling = np.exp(-((abs(t)-.415-.024*np.sin(14*a))/.013)**2)
    tone = .91+.28*noise2(np.cos(a)*8+17*t,8*np.sin(a),41)-.26*b
    tone += .09*np.sin(18*a+21*t)-.37*tooling
    m.grid(CLOTH,p,uv,tone[...,None]*[1.15,.79,.63],True,flip=True)
    for side in (1,-1):
        for i in (4,6):
            line = p[i if side==1 else -1-i]
            tube(m,ROPE.mat,line,.005,4,(1.51,1.08,.63))
        for k in range(0,48,3):
            line = [p[j if side==1 else -1-j,l] for j,l in ((4,k),(6,k+1),(4,k+3))]
            tube(m,DARK.mat,line,.006,4,1.07)
    for s in (-1,1):
        end = np.array([x,.54*s,z])
        edge = p[-1 if s>0 else 0,:-1]
        m.poly(CLOTH,edge[::-s],np.stack((.125+(edge[:,0]-x)*.22,
               DYES.v("hide",.47+(edge[:,2]-z)*.86)),1),[.87,.61,.39])
        turn = np.linspace(0,math.tau*3.6,86)
        r = np.linspace(.035,.188,len(turn))
        spiral = end+np.stack((r*np.cos(turn),turn*0+s*.007,r*np.sin(turn)),1)
        tube(m,DARK.mat,spiral,.012,5,.94)
        # The flat back of each belt follows the timber.
        angle = np.linspace(-2.,2.,18)
        strap = [(1.064,s*.3,.724),*[(x+.194*np.cos(q),s*.3,z+.194*np.sin(q)) for q in angle],
                 (1.064,s*.3,.81),(1.064,s*.3,.724)]
        craft.bent(m,strap,.031,.086,DARK,"board2",up=(0,1,0),arris=.004)
        for y in (.3*s-.064,.3*s+.064):
            craft.member(m,(1.557,y,.716),(1.557,y,.843),.023,.028,BRZ,"plate",arris=.004)
        for h in (.716,.843):
            craft.member(m,(1.557,.3*s-.076,h),(1.557,.3*s+.076,h),.026,.025,BRZ,"plate",arris=.004)
        craft.member(m,(1.569,.3*s,.724),(1.569,.3*s,.799),.013,.016,BRZ,"bar",arris=0.)
        # The surplus tongue folds over the buckle and hangs clear of the roll.
        t = np.linspace(0,1,14)
        tail = np.stack([1.548+.067*np.sin(t*2.8)+.032*t,
                         s*(.30+.032*t*t),.849-.26*t**1.6],1)
        craft.bent(m,tail,.016,.065,DARK,"board2",up=(0,1,0),arris=.003)
        for off in (-.026,.026):
            tube(m,ROPE.mat,tail+[.009,off,0],.0026,4,(1.34,.83,.44))
    # A folded lip and two courses of saddle stitching under the straps.
    for i in (-1,0):
        tube(m,DARK.mat,p[i],.009,5,.77)
    for k in (10,12):
        tube(m,ROPE.mat,p[:,k],.006,4,(1.27,.97,.61))
    for a,b in zip(p[::3,10],p[::3,12]):
        tube(m,ROPE.mat,[a,a+[.004,.01,.011],b+[.004,.02,.007],b],.004,4,1.21)
    m.solid((x,0,z),(.34,1.06,.35))
    return m


def lightwell():
    """The hood projects from a sloping tower wall. A socket under the key holds the chain."""
    m = Mesh()
    for radius,depth,height,key in [(1.15,.46,.22,"a"),(1.28,.53,.08,"rib"),
                                    (1.38,.32,.16,"names"),(1.5,.23,.08,"a")]:
        t = np.linspace(0,math.tau,33)
        path = np.stack((radius*np.cos(t),radius*np.sin(t)*.05-depth*.37,radius*np.sin(t)),1)
        craft.bent(m,path,height,depth,STONE,key,up=(0,-1,0),arris=.012)
    craft.member(m,(0,0,1.25),(0,-.79,1.25),.36,.41,STONE,"rib",arris=.043)
    craft.turned(m,(0,-.60,1.07),-Z,[(0,.16),(.055,.15),(.095,.055)],BRZ,"plate",9)
    return m


def ruts():
    """Two iron rims pushed the silt aside. Mud dries first on the torn lips."""
    from vs_stock import TRACK, noise2

    m = Mesh()
    rng = np.random.default_rng(811)
    # Run the fine rows along the compressed shoulders of the two tracks.
    # The axle width stays fixed as the cart turns towards the stairs.
    y = np.linspace(-20., -6., 177)[:, None]
    centre = 1.74+.64*np.sin((y+14)*.23)+.052*np.sin(y*1.63)
    offsets = np.array([.19,.38,.53,.62,.69,.735,.78,.82,.87,.919,.97,1.03,1.12,1.24])
    rows = []
    for sign, edge in ((-1, -.7), (1, 4.3)):
        road = centre+sign*offsets
        shoulder = road[:, -1:]
        margin = shoulder+(edge-shoulder)*np.array([.32,.65,1.])
        side = np.hstack([road,margin])
        rows.append(side[:, ::sign])
    x = np.hstack([rows[0],centre,rows[1]])
    y = np.broadcast_to(y,x.shape)
    # Leave patches of bare paving between the dried ridges, and a second
    # fainter gouge from a wheel that slipped up the bank.
    d = np.abs(x-centre)-.82+.037*np.sin(1.92*y+3*x)+.024*np.sin(4.31*y+x)
    fine = noise2(12*x,8*y,52)
    wash = noise2(3*x,2*y,33)
    broad = noise2(x,y,4)
    wheel = np.exp(-(d/(.103+.039*wash))**2)
    ridge = np.exp(-((abs(d)-.162-.046*fine)/.112)**2)
    slip = np.exp(-((d-.33-.071*np.sin(2*y))/.084)**2)*np.clip(.34-wash,0,1)
    h = .024+.091*broad+.066*wash+.037*fine
    # A chipped wheel leaves a short compression every turn. Churn
    # the raised rims independently of the two packed wheel beds.
    tread = np.cos(y*23.+d*7.+fine*1.8)
    h += .014*tread*wheel+.038*ridge*rng.uniform(-1.,1.,wheel.shape)
    h += (.066+.121*fine+.037*np.cos(y*11+5*wash))*ridge-.056*slip-(.078+.022*np.cos(1.2*y))*wheel
    rim = np.minimum.reduce([x+.7,4.3-x,y+20.,-6.-y])
    edge = .19*rim-.125+.12*wash+.082*fine
    z = np.clip(np.minimum.reduce([h,edge,.35*rim-.05]),-.095,.142)
    p = np.stack([x,y,z],2)
    dry = np.clip(.51+.65*broad+.41*fine+.42*ridge-.85*wheel-.36*slip,0,1)
    colour = [.39,.33,.26]+dry[...,None]*[.75,.74,.71]
    # Follow the actual bank length through the deep cuts. Average
    # neighbouring rows so the grain stays continuous across the track.
    width = np.linalg.norm(np.diff(p,axis=1),axis=2)
    width = (width+2*np.roll(width,1,0)+2*np.roll(width,-1,0))/5
    along = np.cumsum(np.column_stack([x[:,0],width]),axis=1)
    m.grid(TRACK,p,np.stack((along,y),2)/3.,colour)

    # Small clusters of broken crust on the shoulders. Sink the skirt of
    # each flake into the actual triangle below, even on the steep banks.
    q = m.parts[TRACK][0][0]
    mid = q.mean(1)
    dist = abs(mid[:,0]-1.74-.64*np.sin((mid[:,1]+14)*.23)-.052*np.sin(mid[:,1]*1.63))-.82
    wet = np.abs(dist)
    weight = (.15+np.exp(-((wet-.19)/.125)**2))*(mid[:,2]>.008)*(wet>.072)
    weight *= .05+np.clip(noise2(6*mid[:,0],3*mid[:,1],21)+.14,0,1)
    n = 909
    chosen = rng.choice(len(q),n,replace=False,p=weight/weight.sum())
    c = mid[chosen,None,:]
    a = rng.uniform(0.,math.tau,(n,1))+np.arange(5)*math.tau/5
    scale = 1.+.91*rng.random((n,1))**3
    r = scale*rng.uniform(.018,.078,(n,1))*rng.uniform(.58,1.32,(n,5))
    xy = c[:,:,:2]+np.stack([r*np.cos(a),r*np.sin(a)*.8],2)
    base = np.dstack([xy,np.broadcast_to(c[:,:,2]-.073,r.shape)])
    top = np.dstack([xy,c[:,:,2]+scale*rng.uniform(.003,.02,r.shape)])
    top = .78*top+.22*c
    peak = np.broadcast_to(c+scale[:,:,None]*rng.uniform([-.012,-.012,.011],[.012,.012,.022],c.shape),top.shape)
    right = np.roll(top,-1,1)
    faces = np.stack([np.stack([base,np.roll(base,-1,1),right],2),
                      np.stack([base,right,top],2),np.stack([top,right,peak],2)],2)
    tint = rng.uniform(.49,1.03,(n,1,1,1,1))*[1.12,.94,.86]
    tint = tint*np.array([.76,.88,1.04])[None,None,:,None,None]
    tri = faces.reshape(-1,3,3)
    # Project on the flake itself so a steep broken side retains its grain.
    u = unit(tri[:,1]-tri[:,0])
    normal = unit(np.cross(u,tri[:,2]-tri[:,0]))
    uv = tri@np.stack((u,np.cross(normal,u)),axis=2)*.48
    m.tris(TRACK,tri,uv,np.broadcast_to(tint,faces.shape).reshape(tri.shape))
    return m


def pennon(w=.76,h=6.8,seed=1):
    """Gathered warp at the rod. One heavy tongue and two lighter, tattered streamers."""
    from vs_stock import CLOTH, DYES, noise2
    from vs_made import banner
    m = banner(w,h,torn=True)
    del m.parts[CLOTH]
    rng = np.random.default_rng(seed)
    phase = rng.uniform(-1.4,1.4)
    wind = -1 if seed%2 else 1
    warp = np.linspace(0,1,45)
    ends = np.interp(warp,[0,.07,.12,.2,.25,.29,.35,.39,.47,.56,.6,.68,.78,.86,.92,1],
                     [.46,.72,.61,.85,.74,.54,.71,.59,.96,.87,.98,.66,.49,.73,.55,.39])
    ends += rng.uniform(-.018,.019,len(warp))
    ends = np.convolve(np.pad(ends,1,mode="edge"),[.23,.54,.23],"valid")
    # Two splits begin below the woven band. Keep matching vertices on
    # either side of a split until it reaches the wind.
    for j,(lo,hi) in enumerate([(0,13),(13,30),(30,44)]):
        u = warp[None,lo:hi+1]
        # Keep weft courses almost level. Let a frayed edge interrupt them
        # instead of stretching a whole course to the tip of a rent.
        t = np.linspace(0,1,145)[:,None]
        v = t+0*u
        ripple = noise2(21*u,49*v,seed+3)
        v += .0017*ripple*np.minimum(t*30,1)
        fold = np.sin(32*u+2.7*v+phase)+.42*np.cos(53*u-6*v)
        billow = np.sin(v*7.1+phase)
        # The warp fans out from three ties. Small creases travel
        # down from the rail and die away on the free ends.
        pleat=np.sin(88*u+2.34*np.sin(9*v+phase)+v*7)
        spread = .36+.91*(1-np.exp(-11*v))
        pull = np.maximum(0,v-.43)
        twist = pull*(j-1)
        x = w*(u-.5)*spread+wind*(.29*billow*v+.51*v*v)
        x += twist*(.76+.32*np.cos(v*9+j))+.006*fold*np.sin(v*14)*spread
        out = .18+.065*fold*(1-np.exp(-42*v))+.49*v+.24*v*np.sin(v*11+phase+4*u)
        out += .022*pleat*np.sqrt(np.maximum(0.,np.sin(np.pi*v)))+.12*np.sin(16*v+phase)*v
        out += pull*(.59+j*.37)+.19*twist*np.sin(v*17)
        out += (.024*ripple+.018*np.sin(178*v+17*u+fold*1.9))*np.minimum(v*13,1)
        x += .004*ripple
        z = -v*h+.089*v*np.sin(9*u+7*v)+.36*twist*np.sin(11*v)
        p = np.stack([x,-out,z],2)
        # A narrow woven border survives only at the head of the dye.
        # Mirror the woven field at whole courses, preserving the narrow
        # border only at the rod. Long tails need several cloth widths.
        dye = .21+.48*(1-abs((t*12)%2-1))+.014*ripple
        dye = np.where(t<1/12,.042+7.776*t,dye)
        uv = np.stack(np.broadcast_arrays(u*.78+.005,DYES.v("red",dye)),-1)
        col = (.88+.18*fold+.14*pleat+.12*np.cos(v*33+4*u))[...,None]*[1.39,.42,.38]
        faded = noise2(u*15,v*23,seed+7)
        col *= (.92+.32*faded+.27*ripple)[...,None]*[.91,.91,1.19]
        col += np.clip(faded-.13,0,1)[...,None]*[.18,.21,.15]
        q = Mesh()
        q.grid(CLOTH,p,uv,col,flip=True)
        # Ragged voids grow along runs in the weave. Keep one unbroken
        # length of cord in each tail, with yarn hanging from the splits.
        xyz,st,c,n = q.parts[CLOTH][0]
        # Discard courses crossing the bolt end before sampling the rents.
        inside = ~np.isin(xyz[:,:,2],p[:,:,2][v>1]).any(axis=1)
        xyz,st,c,n = (a[inside] for a in (xyz,st,c,n))
        keep = np.ones(len(xyz),bool)
        d = -xyz[:,:,2].mean(1)/h
        s = (st[:,:,0].mean(1)-.005)/.78
        mid = (lo+hi)/88
        keep &= d < np.interp(s,warp,ends)
        for i in range(9):
            side = (-1)**i
            cx = mid+side*rng.uniform(.052,.157)
            cy = rng.uniform(.10,.67)
            notch = s-cx+.027*np.sin(43*d+phase+i)
            cut = (notch/rng.uniform(.019,.048))**2+((d-cy)/rng.uniform(.056,.128))**2
            keep &= (cut>rng.uniform(.69,1.33,len(d)))|(abs(s-mid)<.029)
        # Discard any isolated scrap cut free between two holes. Adjacent
        # triangles must share an edge, not just a corner, to carry tension.
        faces = np.flatnonzero(keep)
        ids = np.unique(xyz[keep].reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,3)
        edges,neighbours = {},[[] for _ in faces]
        for index,(u0,u1,u2) in enumerate(ids):
            for a,b in ((u0,u1),(u1,u2),(u2,u0)):
                other = edges.pop((b,a),None)
                if other is None:
                    edges[a,b] = index
                else:
                    neighbours[index].append(other)
                    neighbours[other].append(index)
        stack = [0]
        keep[:] = False
        while stack:
            index = stack.pop()
            if not keep[faces[index]]:
                stack.extend(neighbours[index])
                keep[faces[index]] = True
        # The exposed warp along a rent bleaches before the sound dye.
        edge_ids=np.unique([x for e in edges for x in e])
        wear=np.isin(ids,edge_ids)
        c[faces]*=np.where(wear[...,None],np.array([.73,1.57,1.62]),1.)
        m.parts.setdefault(CLOTH,[]).append((xyz[keep],st[keep],c[keep],n[keep]))
        # Fibres can only start on surviving triangles. Each attached
        # filament turns with the wind and tapers into a single thread.
        from vs_stock import tube
        rng_edge = np.random.default_rng(seed*31+j)
        kept = set(np.flatnonzero(keep[faces]))
        for (a,b),index in edges.items():
            if index not in kept or rng_edge.random()>.34:
                continue
            root = xyz[faces[index],np.flatnonzero(ids[index]==a)[0]]
            if root[2]>-.14*h:
                continue
            fall = rng_edge.uniform(.028,.196)
            t = np.linspace(0.,1.,4 if fall < .11 else 6)
            curl = rng_edge.uniform(-.18,.18)*np.sin(5*t)
            curve = root+fall*np.stack([wind*(.25*t*t+curl),-.22*t+curl*.64,-t],1)
            tube(m,ROPE.mat,curve,.0047-.0038*t,3,(1.19,.43,.34))
    for x in (-.135*w,0,.135*w):
        craft.turns(m,(x,-.18,.02),(1,0,0),.063,.063,3,.011,ROPE)
    return m


def broken_coping(w=4.8, seed=18):
    """On the south run of an unfinished tower. Six risers follow T.head."""
    import vs_green as green
    import vs_root as root
    m=Mesh()
    rng=np.random.default_rng(seed)
    r=w/2
    span=w/6
    for j in range(6):
        h=.45+.31*(5-j)
        x=-r+span*(j+.5)
        _knocked(m,(x,-r+.23,h-.143),(span-.018,.62,.29),seed+j)
        # The chips seat in the exposed edge of the vertical joint.
        for i in range(4):
            dx=rng.uniform(-.28,.28)*span
            z=h+.011+rng.uniform(-.061,.051)
            block(m,(x+dx,-r+rng.uniform(-.047,.029),z),
                  (rng.uniform(.085,.216),.146,rng.uniform(.066,.13)),
                  rand((seed,j,i)),yaw=rng.uniform(-.5,.5),solid=False)
        if j not in (2,3):
            m.add(green.fringe(.92,.67+.36*(j%3),seed+j),(x,-r-.076,h+.095))
        if j in (0,1,4):
            line=[(x-.21,-r+.32,h-.06,.064),(x,-r-.02,h+.14,.052),
                  (x+.09,-r-.17,h+.08,.058),(x+.22,-r-.137,h-.24,.035),
                  (x+.36,-r-.105,h-.39,.026),(x+.42,-r+.13,h-.55,.008)]
            root._limb(m,rng,line,6,3)
    return m


def rain_joint(seed,drop):
    """A joint below an overflowing spout, local -y facing the street."""
    import vs_green as green
    from vs_scarp import _moss, _tangle
    m = Mesh()
    rng = np.random.default_rng(seed)
    front = np.array([0.,-1.,0.])
    _moss(m,rng,np.array([0.,.011,-.065]),front,1.67,.71)
    for j in range(3):
        at = np.array([-.51+.5*j,.018,.009])
        _tangle(m,rng,at,front,drop*rng.uniform(.53,1.25),rng.uniform(.68,1.26))
        m.add(green.fringe(.69,drop*rng.uniform(.29,.81),seed+j*71,wind=True),at)
    # Glossy new shoots emerge just above the wet line.
    for j in range(16):
        root = np.array([rng.uniform(-.79,.79),.047,-.042])
        green._leaf(m,root,rng.uniform(-1.29,1.29),rng.uniform(.31,.79),.21,rng,wind=True)
    return m


def tread_wash(seed):
    """Collapsed ridges of mud in front of the flight and on the two wheel tracks."""
    from vs_stock import TRACK
    m = Mesh()
    rng = np.random.default_rng(seed)
    for j in range(45):
        y = rng.uniform(-16.56,-7.08)
        centre = 1.74+.64*math.sin((y+14)*.23)+.052*math.sin(y*1.63)
        x = centre+(-1)**j*rng.uniform(.87,1.27)
        if j%4==0:
            x,y = rng.uniform(-1.48,1.48),rng.uniform(-8.87,-7.34)
        u,v = np.meshgrid(np.linspace(-1.,1.,9),np.linspace(-1.,1.,14))
        width = rng.uniform(.067,.27)
        length = rng.uniform(.18,.73)
        a = x+width*u+.07*np.sin(3*v+j)+.052*v
        b = y+length*v
        h = rng.uniform(.044,.109)*(1-u*u)*(1-v*v)
        h += rng.uniform(-.009,.02,u.shape)-.017*(u**4+v**4)
        p = np.stack([a,b,h],2)
        m.grid(TRACK,p,p[...,:2]/4.,rng.uniform(.47,1.52,(*u.shape,1))*[1.05,.95,.86])
    return m
