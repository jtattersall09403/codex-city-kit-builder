"""The Orma's standing stones, worn at hand or heel, and one later iron chest.

Origin under the middle of a piece, +Y facing a user. A few centimetres of
bearing are reserved around all overhanging lips. Measurements in metres.
"""
import math
import numpy as np

from lite import craft
from lite.mesh import Mesh
from stock import ORT, WORN, SILVER, slab


def bench(width=2.35, depth=.91, high=.70):
    """The seat bends round a ring, its outer edge rising into a low back."""
    m = Mesh()
    # Return the nose beneath the knees. Leave a recess for the heels and
    # two shallow worn seats behind the continuous hand-polished edge.
    y,z,tone = np.array([
        (.21,0,.62),(.179,.11,.78),(.149,.32,.62),(.166,.42,.56),
        (.193,.458,.69),(.23,.484,.89),(.247,.51,.98),(.25,.554,1.),
        (.24,.601,1.),(.22,.627,1.),(.188,.64,1.),(.134,.641,.98),
        (.035,.632,.94),(-.092,.62,.91),(-.177,.625,.88),(-.216,.642,.83),
        (-.247,.682,.84),(-.267,.747,.9),(-.282,.856,.95),(-.30,.94,.98),
        (-.327,.981,1.),(-.367,1.,1.),(-.401,.998,1.),(-.44,.968,.96),
        (-.457,.92,.91),(-.46,.834,.87),(-.445,.45,.79),(-.46,0,.6)
    ]).T[:,:,None]
    # The roll broadens across each end, then dips where a hand slides
    # down from the back. Keep the foot of the stone on its setting line.
    X = np.r_[-1.,-.995,-.983,-.964,np.linspace(-.94,.94,55),.964,.983,.995,1.]
    scars = ((-.734,.012,.8),(-.36,.018,.56),(-.113,.011,1.),(.288,.012,.64),(.712,.014,.92))
    X = np.sort(np.r_[X,[x for centre,w,_ in scars for x in (centre-w,centre,centre+w)
                         if np.min(abs(X-x))>.005]])
    end = np.interp(abs(X),[.9,.94,.964,.983,.995,1.],[0,.004,.011,.026,.049,.09])
    worn = np.exp(-((X+.51)/.23)**2)+.76*np.exp(-((X-.46)/.28)**2)
    grain = np.sin(14*X+5*z)+.53*np.cos(39*X-9*y)
    Y = .28*X**2+y-end*(y+.10)*4.1+.004*grain+.079*abs(X)**14
    Z = z*(1-.055*X**8-end+.006*grain)-.036*worn*np.exp(-((y+.04)/.17)**4)*z
    # A low rise for the palm just inside the rounded ends. Carry it up
    # the back so that the seat has a hollow where the two meet.
    palm = np.exp(-((abs(X)-.925)/.102)**2)*np.exp(-((y+.096)/.224)**2)
    Z += .255*palm*z*np.clip((1-z)*3.5,0,1)
    Z += .075*abs(X)**10*np.exp(-((z-.61)/.145)**2)
    # Local spalls along the nose, widest at the crown. Let the cut run
    # obliquely under the lip and fade into the two knee hollows.
    lip = np.exp(-((z-.591)/.069)**2)*np.clip((y-.115)/.09,0.,1.)
    cut = sum(k*np.exp(-((X-x+.073*(z-.591))/w)**2) for x,w,k in scars)
    scar = lip*cut
    Y -= .03*scar+.011*worn*lip
    Y += .031*abs(X)**10*np.exp(-((z-.37)/.1)**2)
    Z -= .028*scar+.023*worn*lip
    Y = np.where(z==0,.28*X**2+y,np.clip(Y,-.46,.53))
    Z = np.where(z==0,0.,np.minimum(Z,1.))
    # Dark beds remain at the base of the back and inside broken arrises.
    stain = .095*np.sin(63*X+17*y)+.067*np.cos(122*X-13*z)+.052*np.sin(86*X+24*z)
    shade = tone*(.61+stain+.063*grain+.15*worn+.38*lip+.13*palm-.81*scar)
    G = np.stack(np.broadcast_arrays(X*width/2,Y*depth,Z*high),-1)
    # Measure the sheet over both bends, including under the rolled lip.
    u = np.r_[0,np.cumsum(np.hypot(np.diff(X)*width/2,.28*depth*np.diff(X**2)))]
    v = np.r_[0,np.cumsum(np.hypot(depth*np.diff(y[:,0]),high*np.diff(z[:,0])))]
    uv = np.stack(np.broadcast_arrays(u,v[:,None]),-1)/3.2
    # Keep one continuous normal where the rough edge gives way to
    # the pair of smooth hollows. Let the bedding run across the lip.
    skin = Mesh()
    skin.grid(ORT,G,uv,shade.clip(.18,1.),back=True)
    p,t,c,n = skin.parts[ORT][0]
    along = t[...,1].mean(1)*3.2
    polish = (along>v[11]) & (along<v[15])
    m.tris(WORN,p[polish],t[polish],c[polish],n[polish])
    stone = t[~polish]@np.array([[0.,1.],[-1.,0.]])
    m.tris(ORT,p[~polish],stone,c[~polish],n[~polish])
    for i in (0,-1):
        P = G[:,i]
        m.poly(ORT,P if i==-1 else P[::-1])
    m.grid(ORT,G[[-1,0]],G[[-1,0],:,:2]/3.2,.55,back=True)
    for x in (-.38,0.,.38):
        m.solid((x*width,depth*((x*2)**2*.28-.09),high*.32),(width*.31,depth*.63,high*.64))
    return m


def _hollow(m,x,profile,n,seed=0,squash=1.):
    """Follow the cut round the rim and down the inside of a sounding stone."""
    r,z,shade = np.asarray(profile).T[:,:,None]
    a = np.linspace(0,math.tau,n+1)
    # The chisel wanders a little between the foot and the head. Keep the
    # axis, first bed and uppermost edge level, including on the inner return.
    wave = np.sin(3*a+seed+3*z)+.6*np.cos(5*a-7*z)
    radius = r*(1+.016*wave*(z>z.min())*(r<r.max()))
    P = np.stack(np.broadcast_arrays(x+radius*np.cos(a),squash*radius*np.sin(a),z),-1)
    if squash != 1.:
        # Retain the vessel's fifteen-sided footing and bounding flats.
        P[1,1::2] = (P[1,:-1:2]+P[1,2::2])/2
        P[...,0] = np.maximum(P[...,0],x-r.max()*math.cos(math.tau/n))
    P[:,-1]=P[:,0]  # Join at exactly the same point across the UV seam.
    run = np.r_[0,np.cumsum(np.hypot(np.diff(r[:,0]),np.diff(z[:,0])))]
    uv = np.stack(np.broadcast_arrays(a*r.max()+.83*seed,run[:,None]+.69*seed),-1)/3.2
    m.grid(WORN,P,uv,shade*(1+.04*wave))


def _plinth(m,width):
    """Keep flat beds above and below, easing the stone under the wrists."""
    # A quarter circle at each corner and a handful of points across
    # each long side to let small losses bite into the front edge.
    rings = []
    for inset,height in ((0,0),(.006,.138),(.011,.284),(.021,.326),(.042,.351),(.067,.36)):
        loop = []
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            a = (i+np.linspace(0,1,5))*math.pi/2
            centre = np.array([sx*(width/2-.13),sy*.21])
            loop.extend(centre+(.13-inset)*np.column_stack((np.cos(a),np.sin(a))))
            if not i%2:
                for x in sx*np.linspace(width/2-.13,.13-width/2,10)[1:-1]:
                    gap = .017*np.exp(-((x+.24)/.14)**2)+.009*(1+math.sin(16*x))
                    wear = gap*math.exp(-((height-.326)/.046)**2)
                    loop.append([x,sy*(.34-inset-wear)])
        rings.append([(*point,height) for point in loop+[loop[0]]])
    P = np.array(rings)
    run = np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[0],axis=0),axis=1))]
    uv = np.stack(np.broadcast_arrays(run,P[...,2]),-1)/3.2
    m.grid(ORT,P,uv,np.broadcast_to(np.array([.62,.84,.91,.95,1.,1.])[:,None],P.shape[:2]))
    m.poly(ORT,P[-1,:-1])
    m.poly(ORT,P[0,-2::-1],col=.55)


def bars(n=7, width=1.94, high=2.12):
    """A graded comb of resonating stone bars resting in cut sockets."""
    m = Mesh()
    _plinth(m,width)
    m.solid((0,0,.18),(width,.68,.36))
    for i,x in enumerate(np.linspace(-width*.41,width*.41,n)):
        top = high-(high-.84)*.69*i/(n-1)
        r = min(.089,.35*width/n)
        # Count the pitch by touch. Cut the rings from the bar itself,
        # preserving the full thickness of the shaft between the rings.
        profile = [(0,.34,.44),(r*1.25,.34,.52),(r*1.16,.38,.72),(r,.425,.91)]
        for j in range(1+i%3):
            z = .48+.068*j
            profile.extend([(r,z,.81),(1.16*r,z+.018,1.),(1.16*r,z+.03,.98),
                            (r,z+.047,.74)])
        profile.extend([(r,.74,.94),(.98*r,(top+.74)/2,.97),(1.02*r,top-.09,.99),
                        (1.04*r,top-.027,1.),(.98*r,top-.006,1.),(.85*r,top,.96),
                        (.71*r,top-.012,.79),(.63*r,top-.051,.43),
                        (.64*r,top-.23,.08),(0,top-.26,.04)])
        _hollow(m,x,profile,max(9,min(14,93//n)),i)
        slab(m,ORT,x-.048,.087,x+.048,.266,.348,.388,.009,.63,under=True)
        m.solid((x,0,(top+.36)/2),(2*r,2*r,top-.36))
    return m


def low_table(width=1.64, depth=.95, high=.58):
    """Low common stone. A square bearing on a slightly bulging foot."""
    m = Mesh()
    m.lathe(ORT,(0,0,0),[(width*.33,0),(width*.35,.10),(width*.27,.19),(width*.32,high-.14)],18,1.,.68)
    slab(m,WORN,-width/2,-depth/2,width/2,depth/2,high-.16,high,.071,under=True)
    # Vary the width of the bevel without moving the bearing plane.
    for p,uv,_,n in m.parts[WORN]:
        top = p[...,2]==high
        x,y = p[...,0],p[...,1]
        x[top] += .012*np.sign(y[top])
        y[top] -= .016*np.sign(x[top])
        if top.any():
            uv[...] = p[...,:2]/2.4
            a,b = np.diff(p,axis=1).transpose(1,0,2)
            normal = np.cross(a,b)
            n[:] = (normal/np.linalg.norm(normal,axis=1,keepdims=True))[:,None]
    m.solid((0,0,(high-.14)/2),(.58*width,.42,high-.14))
    m.solid((0,0,high-.075),(width,depth,.15))
    return m


def niche(width=1.18, depth=.60, high=.88):
    """The projecting sill of a hand hollow, with room for two soft shoes."""
    m = Mesh()
    slab(m,ORT,-width*.4,-depth*.42,width*.4,depth*.42,0,high-.11,.058)
    slab(m,WORN,-width/2,-depth/2,width/2,depth/2,high-.15,high,.043,under=True)
    m.solid((0,0,high/2),(.84*width,.87*depth,high))
    return m


def bed(width=2.06, depth=.89, high=.32):
    """A shallow oval rest hollowed at the shoulder."""
    m = Mesh()
    m.lathe(ORT,(0,0,0),[(width*.42,0),(width*.5,high*.44),(width*.48,high*.84),
                          (width*.43,high),(width*.38,high*.95),(.02,high*.78)],24,.9,depth/width)
    # The hollow is cut across one bed. A radial unwrap would pinch at
    # the centre and drag the grain lengthwise over the oval shoulder.
    p,uv,_,_ = m.parts[ORT][0]
    top = p[...,2].min(axis=1)>=high*.78-1e-6
    uv[top] = p[top,:,:2]/1.6
    m.solid((0,0,high*.43),(.86*width,.78*depth,high*.86))
    return m


def feel(high=.78):
    """A narrow neck into which a finger fits to change the hum."""
    m = Mesh()
    # Three ridges lead the thumb up the shoulder to the open throat.
    profile = [(0,0,.52),(.18,0,.68),(.194,.027,.82),(.202,.08,.88),
               (.257,.219,.91),(.28,.299,.96),(.288,.37,.93),
               (.279,.475,.94),(.261,.56,.91),(.232,.63,.94),(.182,.701,.94),
               (.137,.756,.87),(.113,.79,.8)]
    for j in range(3):
        r = (.107,.09,.08)[j]
        z = .803+j*.055
        profile.extend([(r,z,.82),(r+.01,z+.013,.99),(r+.009,z+.026,.98),
                        (r-.005,z+.042,.82)])
    profile.extend([(.08,.97,.94),(.079,.988,1.),(.066,1.,1.),(.049,.996,.93),
                    (.042,.98,.82),(.043,.90,.52),(.054,.84,.32),(.092,.771,.18),
                    (.188,.609,.13),(.228,.47,.09),(.199,.31,.08),(.112,.16,.06),
                    (0,.145,.05)])
    _hollow(m,0,[(r,z*high,t) for r,z,t in profile],30,squash=.9)
    m.solid((0,0,high*.37),(.44,.4,high*.74))
    return m


def chest(width=1.3, depth=.81, high=.82):
    """The Conclave's later iron strongbox with waterproof folded edges."""
    m = Mesh()
    a,b = width*.46,depth*.45
    for h,z in ((high*.72,high*.36),(.18*high,high*.84)):
        craft.member(m,(-a,0,z),(a,0,z),b*2,h,SILVER,"plate",end="plate",arris=.024,col=.30)
    for x in (-a,-a*.54,a*.54,a):
        craft.bent(m,[(x,-b-.017,.018),(x,-b-.017,high*.91),(x,-b+.04,high*.96),
                      (x,b-.04,high*.96),(x,b+.017,high*.91),(x,b+.017,.018)],
                   .074,.038,SILVER,"strap",up=(1,0,0),arris=.005,col=.59)
    for z in (high*.095,high*.68,high*.82):
        for sign in (-1,1):
            craft.member(m,(-a-.03,sign*b,z),(a+.03,sign*b,z),.046,.055,SILVER,"bar",arris=.004,col=.52)
    craft.member(m,(0,b+.027,high*.49),(0,b+.027,high*.93),.16,.04,SILVER,"worn",up=(0,1,0),col=.65)
    # Hinge knuckles straddle the lid joint. The hasp folds over an
    # iron staple with a loose drop ring on the visitor's side.
    for q in (-1,1):
        x = q*.54*a
        for i in (-1,0,1):
            craft.turned(m,(x+i*.073,-b-.03,.735*high),(1,0,0),
                         [(-.035,.033),(.035,.033)],SILVER,"bar",8,.8)
        for t in (1.,1/.54):
            for z in (.18,.54,.85):
                craft.pin(m,(x*t,-b-.034,z*high),(x*t,b+.034,z*high),
                          .018,SILVER,"worn")
        craft.member(m,(q*a,-b+.02,.735*high),(q*a,b-.02,.735*high),
                     .032,.036,SILVER,"bar",col=.76)
    craft.turned(m,(0,b+.015,.62*high),(0,1,0),[(0,.06),(.10,.057)],SILVER,"bar")
    angles = np.linspace(0,math.tau,20)
    craft.bent(m,[(.085*math.sin(t),b+.092,.62*high-.095+.086*math.cos(t))
                  for t in angles],.03,.033,SILVER,"worn",up=(0,1,0),arris=.005)
    craft.pin(m,(0,b,.62*high),(0,b+.115,.62*high),.032,SILVER,"worn")
    m.solid((0,0,.47*high),(width,depth,.94*high))
    return m
