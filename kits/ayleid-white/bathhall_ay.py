"""Drowned stonework. The ledge and stair have zero at the top and face +Y."""
import math
import numpy as np

import bays
import works_ay as W
from lite import craft, parts
from lite.mesh import Face, Mesh
from stock import TUFA, FLOOD, BRONZE, SILVER, SILT, TRIM, WHITE, PAVE, WELK, slab, sweep, unit

def sluice_bay(opening=.1, rise=3.2):
    """The displaced door hangs at the high water mark. Silt has packed its sill."""
    m = bays.wall("plain", 1)
    m.add(W.sluice(opening), (0, .32, rise))
    m.add(W.silt(-2.5, 0, 2.5, 2.4, lambda x, y: (rise+.48)*math.exp(-((x/1.68)**2+(y/1.15)**2)), 5), (0, .01, 0))
    return m


def throat(width=2.46, height=5.74):
    """The tall mouth catches light over water. The second bay drops underwater."""
    m, t = Mesh(), bays.T
    f = bays.face(z1=6.)
    o = bays.bone(width, height, n=15, s=1.5)
    parts.panel(m, f, WHITE, [o], tint=bays.tone)
    parts.band(m, f, o, .18, .095, TRIM, bays.band("knots"))
    q = Face((-1.5, -t, 0), (1.5, -t, 0), (-1.5, -t, 6), (1.5, -t, 6))
    parts.panel(m, q, WHITE, [o], tint=bays.tone)
    P = np.roll(o, -1, axis=0)
    for a, b in zip(P, P[1:]):
        A, B = f.at(*a), f.at(*b)
        bays.toward(m, TRIM, (A, B, B-(0, t, 0), A-(0, t, 0)), (0, 0, 2))
    for sign in (-1, 1):
        m.solid((sign*(.75+width/4), -t/2, 3.), (1.5-width/2, t, 6.))
    m.solid((0, -t/2, (height+6)/2), (width, t, 6-height))
    return m


def _salt(m, height, seed=0, everywhere=False):
    """Set the scale in real metres. Carry the salt across the turned edges."""
    for mat,parts in list(m.parts.items()):
        if mat not in (WHITE,FLOOD,TRIM,PAVE,SILT):
            continue
        rest=[]
        for p,uv,c,n in parts:
            use=np.ones(len(p),bool) if everywhere else (p[...,2].mean(axis=1)<height)
            if not use.all():
                rest.append((p[~use],uv[~use],c[~use],n[~use]))
            if not use.any():
                continue
            q=p[use]
            # Project each triangle on its widest plane to keep sockets circular.
            axes=np.argmax(abs(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])),axis=1)
            face=np.arange(len(q))[:,None]
            uv=np.stack([q[face,np.arange(3),(axes[:,None]+k)%3] for k in (1,2)],2)
            uv+=np.array([.312*seed,.709*seed])
            m.tris(TUFA,q,uv,np.clip(.26+.83*c[use],0.,1.),n[use])
        if rest:
            m.parts[mat]=rest
        else:
            del m.parts[mat]
    return m


def flight(width=2.4, n=8, rise=.15, depth=.25):
    """A projecting stone flight on a deep ashlar foundation."""
    m = Mesh()
    for i in range(n):
        top = -(i+1)*rise
        slab(m, TUFA, -width/2, i*depth, width/2, (i+1)*depth, top-rise, top, .012, .82)
        slab(m, WHITE, -width/2, i*depth, width/2, (i+1)*depth, -4.5, top-rise, .008, .56)
        m.solid((0, (i+.5)*depth, (top-4.5)/2), (width, depth, top+4.5))
    return m


def scallops(seed=0, span=3., water=-.35):
    """Lily cusps between the rolled edge and a double fringe of dried mud."""
    m, g = Mesh(), bays.rng("scales"+str(seed))
    n = round(span/.375)
    for j in range(n):
        centre = span*((j+.5)/n-.5)
        for sign in (-1, 1):
            path = [(centre+sign*x*span/n, .093, z) for x, z in ((.49, water-.06), (.44, -.23), (.29, -.15), (0, -.074))]
            sweep(m, TRIM, path, [(.028, 0), (.021, .018), (0, .043), (-.018, .017), (-.027, 0)], up=(0, 1, 0), row=bays.band("mould"))
        for sign in (-1,1):
            # Round the inner cusp over a second narrow bead.
            t=np.linspace(0.,1.,8)
            x=centre+sign*span/n*.433*(1.-t**2.1)**.72
            z=water-.077+.301*t
            p=np.stack([x,.121+.01*np.sin(math.pi*t),z],1)
            sweep(m,WHITE,p,[(.015,0),(.012,.017),(0,.021),(-.012,.017),(-.015,0)],up=(0,1,0))
    for h, d in ((water+.07, .095), (water+.17, .045)):
        a = np.linspace(-span/2, span/2, 53)
        z = h+g.uniform(-d*.52, d*.42, len(a))
        G = np.stack([np.stack((a, a*0+y, z+v), 1) for y, v in ((.055, d*.25), (.116, d*.15), (.143, -d*.38), (.08, -d))])
        m.grid(SILT, G, np.stack((G[..., 0]/2, G[..., 2]*1.8), -1), .69, True)
    # Freshly exposed shell beds follow the return into the arch.
    for j in range(28):
        a=np.linspace(0.,math.tau,6+j%3)
        x=g.uniform(-span/2+.045,span/2-.045)
        z=water+g.uniform(.014,.156)
        orbit=np.stack([np.cos(a),a*0,.81*np.sin(a)],1)
        w=g.uniform(.012,.034)
        shell=orbit*w*np.array([1.,.89,.42,.31])[:,None,None]+np.array([x,.117,z])
        shell[...,1]+=np.array([-.041,.036,.057,.028])[:,None]
        uv=np.stack(np.meshgrid(a*.014,[.01,.025,.035,.042]),2)
        m.grid(WHITE,shell,uv,np.broadcast_to(np.array([.33,.55,.68,.23])[:,None],shell.shape[:2]),back=True)
    for _ in range(17):
        bays.block(m, (g.uniform(-span/2, span/2), .132, water+g.uniform(.03, .11)), g, g.uniform(.03, .086), SILT, .9)
    return _salt(m,-.04,seed)


def grille(seed=0, broken=True):
    """Eight bronze lilies within a stepped marble throat, daylight beyond."""
    import roots_ay as roots
    m, g = Mesh(), bays.rng(f"wheel {seed}")
    def polar(a,r,z):
        return (r*math.cos(a),r*math.sin(a),z)
    def circle(r,z):
        return [polar(a,r,z) for a in np.linspace(0,math.tau,37)]
    m.poly(WHITE,[(-1.5,1.5,0),(1.5,1.5,0),(1.5,-1.5,0),(-1.5,-1.5,0)],
           None,.85,[circle(1.42,0)[:-1]])
    # Follow the underside inwards then turn up into the well.
    for r,z,s,h,key in [(1.47,0,1.43,-.09,"mould"),(1.43,-.09,1.31,-.09,"knots"),
                         (1.31,-.09,1.25,-.035,"mould"),(1.25,-.035,1.25,.13,"flutes"),
                         (1.25,.13,1.32,.22,"mould"),(1.32,.22,1.32,.46,"wells")]:
        P=np.array([circle(r,z),circle(s,h)])
        uv=np.stack(np.meshgrid(np.linspace(0,5,37),bays.band(key)),2)
        m.grid(TRIM,P,uv,.81,True,back=True)
    m.grid(WHITE,np.array([circle(1.32,.46),circle(1.47,2.32)]),
           np.stack(np.meshgrid(np.linspace(0,2,37),[0,.46]),2),.82,True,back=True)
    m.poly(WELK,circle(1.48,2.31)[-2::-1],None,.64)
    for r,d in ((1.21,.085),(.92,.036),(.215,.072),(.136,.031)):
        craft.bent(m,circle(r,-.048),d,.063,BRONZE,"bar",arris=.005)
    for i in range(8):
        a=math.tau*i/8
        for sign in (-1,1):
            P=[polar(a+sign*t,r,-.044) for r,t in
               ((.21,0),(.41,.23),(.62,.287),(.78,.249),(.91,.156),(1.21,0))]
            if broken and i==3:
                P=[(*P[2][:2],-.29),(*P[3][:2],-.12),*P[4:]]
            craft.bent(m,P,.046,.056,BRONZE,"bar",arris=.005)
        craft.bent(m,[polar(a,r,z) for r,z in ((1.31,-.04),(1.,-.07),(.78,-.12),(.63,-.15))],
                   .056,.06,BRONZE,"bar",arris=.006,taper=.32)
    for i in (1,2,3,8,9,13,17):
        a=math.tau*i/18
        d=roots.direction(a)
        at=1.27*d+[0,0,.09]
        roots._canopy(bays.m_cover(m),g,at,.33)
        roots._ivy(m,g,at,-d,.26,g.uniform(.56,2.06))
    return m


def ledge_lily():
    """The pool order meets a square abacus below the coffers."""
    import bath_ay
    m=bath_ay.lily(8.02,.28,lean=0.,waterline=4.15,seed=31)
    # Narrow stains remain in the flutes after each flood retreats.
    def tide(p,n):
        x,y,z=p.T
        theta=np.arctan2(y,x)
        deep=(.5-.5*np.cos(12*theta))**1.3
        drift=.52+.28*np.sin(7*theta+1.4*z)+.19*np.sin(19*theta-2.1*z)
        s=np.clip((6.8-z)*.47+.26*deep,0.,1.)*drift
        return 1.-s[:,None]*[.59,.39,.67]
    m.shade(tide)
    slab(m,TRIM,-.61,-.61,.61,.61,8.79,9.,.034,row=bays.band("knots"))
    return m


def oil_jar(scale=1., pattern="lily"):
    """Repoussé oil vessels with a common bearing, rolled silver lip and foot."""
    from stock import CHASED
    from scipy.interpolate import PchipInterpolator

    # Radius at seven heights. Keep the full shoulder of the broad petalled
    # bowl, drop the weight of the bronze flask and wind the tall ribs to the lip.
    lobes, twist, radii = {
        "spiral": (10, .51, (.213,.298,.357,.367,.341,.273,.204)),
        "lily": (8, 0., (.213,.284,.336,.351,.343,.294,.204)),
        "flute": (7, -.12, (.213,.292,.337,.318,.277,.199,.174)),
    }[pattern]
    m=Mesh()
    a=np.linspace(0,math.tau,8*lobes+1 if lobes<10 else 61)
    t=np.linspace(0.,1.,17)[:,None]
    z=.104+.582*t
    r=PchipInterpolator([0,.16,.34,.5,.67,.84,1],radii)(t)
    angle=a+twist*(3*t*t-2*t*t*t)
    wave=.5-.5*np.cos(lobes*a)
    fold=wave**(.52 if pattern=="flute" else 1.24)
    bulge=np.sin(math.pi*t)**1.25
    wear=bays.rng(f"oil {scale} {pattern}").uniform(-1,1,angle.shape)
    wear[:,-1]=wear[:,0]
    radius=r+bulge*(.052*fold-.015+.0024*wear)
    if pattern=="lily":
        # Raise each folded leaf from the wall of the bowl. The sheet
        # carries two flowers, with the bronze midrib down either centre.
        phase=np.abs((a*lobes/math.tau)%1-.5)
        leaf=np.clip((.14+.68*t-.279)/.394,0.,1.)
        opening=np.sin(math.pi*leaf)**.68
        margin=phase-.368*opening
        radius+=opening*(.021*np.exp(-(margin/.084)**2)
                         -.009*np.exp(-((margin-.095)/.063)**2))
    p=np.stack([radius*np.cos(angle),radius*np.sin(angle),z+.002*wear*bulge],2)
    # Darken the channels and let the tarnish collect in broken patches near the foot.
    oxide=np.clip(.31+.24*np.sin(3*angle+7*z)+.23*wear+.39*np.exp(-6*t),0,1)
    tint=(1-oxide[...,None]*[.63,.38,.30])*(1-.54*bulge*(1-fold))[...,None]
    if pattern=="lily":
        uv=np.stack(np.broadcast_arrays(lobes*a/(2*math.tau),.14+.68*t),2)
        m.grid(CHASED,p*scale,uv,tint)
    else:
        # Turn the grain back at the edge of the hammered row. A single
        # surface keeps both the normals and the tarnish across the belly.
        metal=SILVER if pattern=="spiral" else BRONZE
        v=metal.v("plate",.05+.90*np.abs(1.-(t[:,0]*4)%2))
        uv=np.stack(np.meshgrid(4*a/math.tau,v),2)
        m.grid(metal.mat,p*scale,uv,tint)

    # Carry the file across the roll, even where two stations share a height.
    # Use the actual length of the section rather than projecting by height.
    def turned(section, start, metal, row, repeats):
        rr,zz,shade=np.array(section).T
        length=np.r_[0.,np.cumsum(np.hypot(np.diff(rr),np.diff(zz)))]
        v=metal.v(row,.98-.96*length/length[-1])
        q=np.stack(np.broadcast_arrays(rr[:,None]*np.cos(start),rr[:,None]*np.sin(start),zz[:,None]),2)
        uv=np.stack(np.meshgrid(repeats*a/math.tau,v),2)
        m.grid(metal.mat,q*scale,uv,np.broadcast_to(shade[:,None],q.shape[:2]))

    # The underside does not consume most of the narrow foot strip.
    # Project it in its own plane, then wrap the moulding lip to lip.
    sole=.196*np.stack([np.cos(a[:-1]),np.sin(a[:-1]),np.zeros_like(a[:-1])],1)[::-1]
    m.poly(BRONZE.mat,sole*scale,np.stack([sole[:,0],BRONZE.v("plate",.5+2*sole[:,1])],1),.29)
    turned([(.196,0.,.35),(.245,.059,.83),(.244,.077,1.),(.213,.104,.47)],
           a,BRONZE,"plate",3)
    neck=radii[-1]
    lip=neck+.05
    turned([(neck,.686,.43),(neck,.709,.55),(lip-.009,.72,.86),(lip,.729,1.),(lip-.004,.737,.7),
            (lip-.013,.754,.48),(lip-.009,.771,.82),(lip,.779,.91),(lip-.003,.8,1.),(neck+.009,.8,.82)],
           a+twist,SILVER,"plate",2)
    turned([(neck+.009,.8,.82),(neck-.022,.696,.45),(radii[4]-.071,.52,.26),
            (.266,.31,.24),(.155,.109,.13),(0.,.098,.1)],a+twist,SILVER,"plate",2)

    # Raised bronze midribs end inside the silver. On the flask pick out
    # the grooves in silver instead, leaving the broad lobes uninterrupted.
    step=(len(a)-1)//lobes
    metal=SILVER if pattern=="flute" else BRONZE
    for j in range(0,len(a)-1,step):
        k=j+(0 if pattern=="flute" else step//2)
        path=p[1:-1,k]
        radial=unit(path*[1.,1.,0.])
        taper=np.sin(math.pi*t[1:-1,0])**.7
        sweep(m,metal.mat,(path+(.008*taper-.007)[:,None]*radial)*scale,
              np.array([[-.013,-.005],[.013,-.005],[0.,.012]])*scale,
              up=radial,scale=taper,smooth=True,row=metal.v("bar",[.03,.97]))
    m.solid((0,0,.4*scale),(.64*scale,.64*scale,.8*scale))
    return m


def rest(w=1.6):
    """A pierced stone seat with a folded crest and returning arms."""
    from stock import FLOOD
    import bloom_ay as bloom
    m=W.bench(w)
    for side in (-1,1):
        x=side*(w/2-.073)
        d=np.array([side,0.,0.])
        # The loop springs out of the seat and returns around an opening.
        P=[(x,y,h) for y,h in ((-.19,.43),(-.23,.62),(-.22,.82),(-.16,.87),
                               (-.095,.73),(.055,.69),(.168,.64),(.195,.55),
                               (.17,.49),(.12,.475),(.07,.52),(.094,.57))]
        bloom.bead(m,P,.064,FLOOD,d,.92,n=10,depth=1.16)
        for sign in (-1,1):
            bloom.bead(m,np.array(P)+sign*d*.071,.017,WHITE,d,.89,n=6)
        for k in (0,1,2):
            bloom.folio(m,(x,-.195,.458),(x,-.11+.108*k,.678-k*.021),
                        (0,1,0),.048,.036,.01,WHITE,.91)
        arch=np.array([(side*r*w,-.239,h) for r,h in
                       ((.458,.45),(.46,.86),(.42,.922),(.34,.933),(.23,.909),
                        (.15,.954),(.072,1.054),(0.,1.096))])
        bloom.bead(m,arch,.053,FLOOD,n=9)
        bloom.bead(m,arch+[0.,.043,-.052],.031,WHITE,n=7)
        # Fan ribs meet at the lower rail with daylight between them.
        for k in range(4):
            u=np.linspace(0.,1.,8)
            a=side*w*(.093+.089*k)
            x0=side*w*(.211+.061*k)
            z=.43+u*(.588-.097*math.sin(k*.94))
            p=np.stack([x0+(a-x0)*u**1.64,-.239+.036*np.sin(u*math.pi),z],1)
            bloom.bead(m,p,.037,WHITE,n=6)
            bloom.folio(m,p[1],p[-2],(0,1,0),.059,.032,.035,FLOOD,.97)
        foot=side*w*.34
        for sign in (-1,1):
            bloom.folio(m,(foot,.166,.015),(foot+.073*sign,.198,.369),
                        (0,1,0),.074,.031,.026,FLOOD,.91)
        slab(m,TRIM,foot-.126,-.21,foot+.126,.21,0.,.074,.017,.81,row=bays.band('mould'))
        m.solid((x,0,.559),(.13,.4,.26))
    bloom.folio(m,(0,-.225,.408),(0,-.228,1.11),(0,1,0),.136,.041,.012,WHITE,.92,12)
    # A small running braid is picked out on the front lip between the arm returns.
    for turn in (-1.,1.):
        x=np.linspace(-.433*w,.433*w,35)
        p=np.stack([x,x*0+.232,.384+turn*.014*np.sin(10*math.pi*x/w)],1)
        bloom.bead(m,p,.011,FLOOD,tone=.82,n=5)
    for side in (-1,1):
        q=[(0.,-.183,.53),(.027*side,-.149,.68),(.069*side,-.142,.79),
           (.051*side,-.142,.933),(0.,-.174,1.038)]
        bloom.bead(m,q,.012,FLOOD,n=4)
    m.solid((0,-.235,.68),(w,.1,.51))
    return m


def cup(live=True):
    m = Mesh()
    bays.spun(m,(0,0,0),[(.226,0,'plain'),(.226,.037,'mould'),(.206,.053,'plain'),
                         (.183,.065,'wells'),(.121,.079,'mould'),(.087,.115,'plain'),
                         (.08,.21,'flutes'),(.109,.225,'mould'),(.091,.249,'plain'),
                         (.114,.28,'mould'),(.207,.33,'wells'),(.266,.395,'wells'),
                         (.259,.416,'mould'),(.221,.399,'plain'),(.08,.31,'plain')],28)
    import bloom_ay as bloom
    for i in range(12):
        a=math.tau*i/12
        d=np.array((math.cos(a),math.sin(a),0.))
        # Chase a trough inside each outer petal and a sharp return along both edges.
        t=np.linspace(0.,1.,10)
        r=.098+.173*t+.067*np.sin(math.pi*t)+.026*t**6
        h=.259+(.31+.076*(i%2))*t-.042*t**6
        v=np.array([-d[1],d[0],0.])
        p=r[:,None]*d+h[:,None]*[0.,0.,1.]
        w=.003+.079*np.sin(math.pi*t**1.12)**.76
        u=np.array([-1.,-.81,-.62,0.,.62,.81,1.,0.,-1.])
        b=np.array([0.,.23,-.08,.42,-.08,.23,0.,-.39,0.])
        q=p[:,None]+w[:,None,None]*(u[:,None]*v+b[:,None]*d)
        uv=np.stack(np.meshgrid(u*.035+.21,t*.132),2)
        m.grid(WHITE,q,uv,(.54+.42*t[:,None])*(.78+.83*b))
        if not i%2:
            ray=math.cos(a+.26)*np.array([1.,0,0])+math.sin(a+.26)*np.array([0.,1.,0])
            bloom.folio(m,ray*.095+[0,0,.28],ray*.163+[0,0,.512],ray,.057,.049,.027,TRIM,.72,6)
        bloom.folio(m,d*.174+[0,0,.054],d*.081+[0,0,.198],d,.038,.033,.018,WHITE,.91,5)
        v=np.array([-d[1],d[0],0.])
        P=q[:,3]
        bloom.bead(m,P,.011,WHITE,v,.91,.34+.76*np.sin(math.pi*t),n=4)
    m.shade(lambda p,n: (1.-np.clip(.46-1.49*p[:,2]+.11*np.cos(40*p[:,1]),0.,.48)[:,None]*[.96,.79,1.]))
    if live:
        W.crystal(m, (0, 0, .31), .57, .135, (.39, .06))
        W.crystal(m, (-.09, .06, .32), .31, .075, (-.25, .2))
    for j,(_,_,c,_) in enumerate(m.parts.get(WELK,())):
        c*=np.array([.14,.52,1.])*(.046,.31,.025,.15,.44,.09)[j%6]
    m.solid((0, 0, .17), (.36, .36, .34))
    return m


EYE_PROJECTION = .087
EYE_DROP = .117
EYE_RADIUS = .045


def hook(eye=True, seed=1, projection=.34, *, recess=0.):
    """Wall fitting includes the bronze loop. Adjustable projection, 6 mm section for the 40 × 40 × 10 mm ring (Skyrim.esm 0877AB). The loose ring is recorded separately."""
    m = Mesh()
    if eye:
        import bloom_ay as bloom
        from stock import BARK
        # A turned hook grows from a six-lobed backplate. The wire eye
        # crosses the loose ring at right angles, through the hole.
        pr=projection
        curve=[(0,-.018,.0),(0,.046,.018),(0,.069,.022),(0,pr,.014),
               (0,pr+.021,-.013),(0,pr+.018,-.053),(0,pr,-.072),
               (0,pr-.017,-.061),(0,pr-.015,-.041)]
        craft.bent(m,curve,.033,.032,BRONZE,"worn",up=(1,0,0),arris=.011,taper=.48)
        a=np.linspace(0.,math.tau,37)
        r=.093+.018*np.cos(6*a)
        b=np.stack([r*np.cos(a),a*0+.029,r*np.sin(a)],1)
        bloom.bead(m,b,.012,BRONZE.mat,tone=.89,n=6)
        for ang in a[:-1:6]:
            d=np.array([math.cos(ang),0.,math.sin(ang)])
            bloom.folio(m,(0.,.029,0.),.112*d+[0.,.029,0.],(0,1,0),.034,.018,.004,BRONZE.mat,.92,6)
        # Secondary peg follows a low arc back to the wall. Keep the tassels
        # in front of the stone from the turn over the pin to the frayed ends.
        t=np.linspace(0.,1.,17)
        rail=np.stack([+.32*t,.034+.064*t,.033*np.sin(2*math.pi*t)],1)
        craft.bent(m,rail,.027,.024,BRONZE,"bar",arris=.008)
        # A single rounded pin curls from the seat of the cords into the scroll.
        bend=np.linspace(0.,math.pi/2,7)
        neck=np.stack([bend*0+.32,.094+.036*np.sin(bend),.036*(1.-np.cos(bend))],1)
        t=np.linspace(0,1,24)
        turn=5.4*t
        scroll=np.stack([.32+.037*(1.-np.cos(turn)),.13-.029*t*t,.054+.042*np.sin(turn)],1)
        pin=np.vstack([(.32,-.024,0.),neck,scroll])
        bloom.bead(m,pin,.018,BRONZE.mat,(1,-1,1),.86,np.r_[1.,1.+.28*np.cos(bend)**4,1.-.79*t],n=9)
        g=bays.rng(f"bathing cords {seed}")
        for j in range(13):
            length=g.uniform(.44,.95)
            phase=g.uniform(0,math.tau)
            u=np.linspace(0.,1.,23)
            x=+.307+.024*math.sin(phase)+.02*np.sin(10*u+phase)+.023*u*np.sin(17*u+j)
            y=.101+.019*np.cos(phase+8*u)+.01*np.sin(19*u+j)
            p=np.stack([x,y,.018-length*u],1)
            grip=np.array([.32+.012*math.sin(j),.076+.021*math.cos(j),.009])
            p+=(grip-p[0])*np.exp(-9*u[:,None])
            bloom.bead(m,p,g.uniform(.005,.012),BARK,(0,1,0),g.uniform(.56,.93),1.-.94*u**4,n=5)
        # Silver binding on the shank.
        for k in (3,7,11,14):
            a=np.linspace(0.,math.tau,12)
            p=rail[k]+.018*np.stack([0*a,np.sin(a),np.cos(a)],1)
            craft.bent(m,p,.005,.005,SILVER,"bar",up=(1,0,0),arris=.001)
        craft.bent(m,[(0.,pr+EYE_RADIUS*math.cos(a),-EYE_DROP+EYE_RADIUS*math.sin(a))
                      for a in np.linspace(0,math.tau,25)],.006,.006,SILVER,"bar",up=(1,0,0),arris=.002)
        # Tarnish settles at the wall and under the hand-worn upper edge.
        for p,_,c,n in m.parts[BRONZE.mat]:
            oxide=np.clip(.65-.32*n[...,2]-.33*np.sin(92*p[...,0]+53*p[...,2])
                          -.18*np.sin(164*p[...,1])+1.6*(.04-p[...,1]),0.,1.)
            c*=1.-oxide[...,None]*[.62,.43,.55]
        return m
    craft.bent(m, [(0, -.03-recess, 0), (0, .185, 0), (0, .30, -.076), (0, .397, -.066), (0, .435, .02)], .046, .044, BRONZE, "bar", up=(1, 0, 0), arris=.006)
    craft.bent(m, [(.084*math.cos(a), .009-recess, .084*math.sin(a)) for a in np.linspace(0, math.tau, 15)], .028, .028, BRONZE, "bar", up=(0, 1, 0), arris=.004)
    m.add(W.drape(8, seed, (.47, 1.01), .052), (0, .235, .02))
    for rows in m.parts.values():
        for p,_,_,normals in rows:
            p[...,1]*=projection/.34
            normals[...,1]*=.34/projection
            normals/=np.maximum(1e-9,np.linalg.norm(normals,axis=-1,keepdims=True))
    return m


def lily_wall():
    """A recessed stem flanked by two folded leaves beneath the blind arch."""
    m=bays.wall("arch")
    for side in (-1,1):
        for x,z,w,h in ((.0,1.,.24,1.61),(.075,1.1,.56,.94),(.09,.84,.66,.63)):
            t=np.linspace(0,1,17)
            run=x+w*np.sin(t*math.pi)*.63
            if x:
                run+=w*t*.82
            P=np.stack([side*run,np.full_like(t,-.186),z+t*h],1)
            sweep(m,TRIM,P,[(-.092,0),(-.067,.025),(-.056,.042),
                            (-.043,.011),(0,.079),(.043,.011),(.056,.042),(.067,.025),(.092,0)][::-1],
                  up=(0,1,0),row=bays.band("mould"),scale=.12+.88*np.sin(t*math.pi)**.65)
        spine=[(side*x,-.184,z) for x,z in ((.22,.53),(.13,.77),(.046,1.),(.0,1.84))]
        sweep(m,TRIM,spine,[(-.055,0),(-.03,.055),(0,.07),(.03,.055),(.055,0)][::-1],
              up=(0,1,0),row=bays.band("flutes"),scale=[1.,.91,.75,.08])
    return m


def water_base(seed=0, radius=.28, level=4.15):
    """A submerged foot at the old parapet level, now thick with calcified shells."""
    from stock import FLOOD
    import roots_ay as roots
    import bloom_ay as bloom
    g=bays.rng(f"mineral {seed}")
    m=Mesh()
    a=np.linspace(0,math.tau,41)
    h,r,l=np.array([(-.59,1.06,.39),(-.46,1.28,.52),(-.39,1.72,.48),(-.34,1.85,.83),
                    (-.29,1.84,.72),(-.25,1.62,.47),(-.21,1.61,.36),(-.19,1.73,.7),
                    (-.08,1.74,.91),(.02,1.67,.74),(.05,1.42,.34),(.14,1.41,.61),
                    (.18,1.57,.65),(.21,1.63,.84),(.245,1.61,.71),(.29,1.31,.57),
                    (.32,1.22,.42),(.39,1.32,.88),(.417,1.26,.75),(.43,.96,.67)]).T
    scars=g.random((len(h),len(a)))**5
    scars[:,-1]=scars[:,0]
    R=r[:,None]*radius-.033*scars
    H=h[:,None]+level-.028*scars
    p=np.stack([R*np.cos(a),R*np.sin(a),H],2)
    tide=np.clip(.72+.18*np.cos(a*7)-1.28*(H-level)+.24*scars,0,1)
    color=l[:,None,None]*(1-tide[...,None]*[.73,.52,.86])*(1-.47*scars[...,None])
    m.grid(FLOOD,p,np.stack([a*.125+.0*H,H/4],2),color)
    for i in range(12):
        d=roots.direction(math.tau*i/12)
        at=radius*1.31*d+[0,0,level+.32]
        bloom.folio(m,at,at-.117*d+[0,0,g.uniform(.21,.86)],d,.071,.049,.037,FLOOD,.75)
        for j in range(2):
            z=g.uniform(-.062,.36)
            p=d*radius*(1.69-z)+[0,0,level+z]+g.uniform(-.081,.081,3)
            bays.block(m,p,g,g.uniform(.011,.027),FLOOD,g.uniform(.54,.89))
        roots._ivy(m,g,at,d,.27,g.uniform(.22,.75))
        if i%2:
            roots._canopy(bays.m_cover(m),g,at,.23)
    # Pitted rings of limpet shells harden around the splash line.
    for j in range(30):
        theta=g.uniform(0,math.tau)
        d=roots.direction(theta)
        v=roots.direction(theta+math.pi/2)
        z=g.uniform(.14,.242)
        c=d*radius*1.557+[0,0,level+z]
        a=np.linspace(0,math.tau,6+j%4)
        a[1:-1]+=g.uniform(-.14,.14,len(a)-2)
        edge=np.cos(a)[:,None]*v+np.sin(a)[:,None]*[0.,0.,1.]
        w=g.uniform(.008,.019)
        P=c+np.array([-.018,.022,.029,.017])[:,None,None]*d+w*np.array([1.,.78,.46,.31])[:,None,None]*edge
        uv=np.stack(np.meshgrid(a*.016,[0.,.012,.019,.024]),2)
        m.grid(WHITE,P,uv,np.broadcast_to(np.array([.26,.59,.75,.31])[:,None],P.shape[:2]))
    return _salt(m,level+.364,seed)


def dive_frame():
    """Fold the arch around the throat with three carved returns and a keystone."""
    import bloom_ay as bloom
    from stock import FLOOD
    m=Mesh()
    outline=bays.bone(2.46,5.74,n=21,h=0.)
    p=np.vstack((outline[1:],outline[0]))
    N=unit(np.gradient(p,axis=0)[:,::-1]*[1,-1])
    run=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    D,Y,C=np.array([(-.015,-.43,.36),(-.033,-.39,.72),(-.028,-.21,.9),
                    (-.057,-.18,.72),(-.056,-.1,.39),(-.071,-.07,.62),
                    (-.082,.09,.91),(-.053,.17,.95),(-.018,.158,.82),(.008,.12,.41),
                    (.044,.106,.53),(.057,.148,.86),(.09,.151,1.),(.123,.121,.42),
                    (.14,.118,.55),(.169,.172,.94),(.182,.177,.82),(.199,.137,.47),
                    (.232,.11,.72),(.25,.021,.73)]).T
    xz=p+D[:,None,None]*N
    xz[...,0]=np.clip(xz[...,0],-1.498,1.498)
    P=np.stack([xz[...,0],Y[:,None]+0*xz[...,0],xz[...,1]],2)
    line=np.r_[0.,np.cumsum(np.hypot(np.diff(D),np.diff(Y)))]
    hue=C[:,None,None]*(1.-np.clip(4.86-P[...,2],0,1)[...,None]*[.64,.46,.72])
    m.grid(FLOOD,P,np.stack(np.meshgrid(run/4,line/4),2),hue)
    # Carry the point of the submerged doorway up into the wall above it.
    for side in (-1,1):
        for j in range(3):
            t=np.linspace(0.,1.,14)
            x=side*(1.445-.106*j)*(1.-t**2.4)**.72
            z=4.51+(2.07-.122*j)*t
            p=np.stack([x,.042+.038*t,z],1)
            bloom.bead(m,p,.078 if not j else .041,FLOOD,tone=.67+.33*t,n=7)
        # Bend a second fine line over the hood, joined to the shoulders.
        for k in range(2):
            t=np.linspace(0.,1.,15)
            x=side*(1.404-.11*k)*(1.-t**3)**.65
            z=4.33+(.33+.24*k)*t+1.78*t**.6
            stem=np.stack([x,.081+.017*np.sin(math.pi*t),z],1)
            bloom.bead(m,stem,.025,WHITE,n=5)
        for j in range(4):
            u=side*(.085+.235*j)
            start=np.array([side*.021,.073,5.88+.066*j])
            tip=np.array([u,.077,6.65-.105*j])
            bloom.folio(m,start,tip,(0,1,0),.063,.071,.023,WHITE,.88,9)
            s=np.linspace(0.,1.,9)
            line=start+s[:,None]*(tip-start)
            line[:,1]+=.102*np.sin(math.pi*s)+.023*s**4
            bloom.bead(m,line,.014,FLOOD,n=4)
    return m


def stair_lip(width=2.4,n=8,depth=.25,rise=.15):
    """Worn nosings and a broad submerged shelf at the last riser."""
    from stock import FLOOD
    m=Mesh()
    g=bays.rng("marble flight")
    for i in range(n):
        y=(i+1)*depth
        z=-(i+1)*rise
        x=np.linspace(-width/2,width/2,23)
        dy,dz,shade=np.array([(-.106,.007,.74),(-.015,.009,.89),(.026,-.008,.78),
                              (.04,-.036,.85),(.031,-.058,.57),(.019,-.072,.48),
                              (.031,-.093,.71),(-.002,-.112,.57)]).T
        chips=g.uniform(0,1,(len(dy),len(x)))**4
        p=np.stack([x+0*chips,y+dy[:,None]-.026*chips,
                    z+dz[:,None]-.016*chips],2)
        c=shade[:,None,None]*(1-.48*chips[...,None])*[.67,.85,.64]
        seam=np.argmin(np.abs(x-g.uniform(-.64,.64)))
        p[:,seam,2]-=g.uniform(.008,.022)
        c[:,seam]*=.43
        m.grid(FLOOD,p,np.stack(np.meshgrid(x/4+g.uniform(0.,1.),np.linspace(.06,.12,len(dy))+i*.18),2),c)
    return _salt(m,0.)


def landing(width=2.4):
    """Three paving blocks and four declining steps on a submerged foundation."""
    from stock import FLOOD
    m=Mesh()
    g=bays.rng("pool landing")
    for j in range(5):
        y=2.+max(0,j-1)*.255+(.79 if j else 0.)
        dy=.255 if j else .79
        h=-1.35-.15*j
        joints=[-width/2,-.45+.17*(j%2),.46-.19*(j%2),width/2]
        for a,b in zip(joints,joints[1:]):
            slab(m,TUFA,a,y,b,y+dy,-4.5,h-g.uniform(.0,.016),.028,g.uniform(.52,.78))
            t=np.linspace(0.,1.,14)
            x=a+(b-a)*t
            drift=g.uniform(-.012,.012,(5,len(t)))
            p=np.stack([x+0*drift,y+dy+drift+np.array([-.07,.01,.035,.019,-.047])[:,None],
                        h+.013*np.sin(8*t+j)+drift-np.array([.041,.043,.072,.104,.113])[:,None]],2)
            m.grid(FLOOD,p,np.stack(np.meshgrid(x+.37*j,np.linspace(.09,.013,5)+.213*j),2),
                   (.76+drift*9.)[...,None]*[.69,.84,.61])
        m.solid((0,y+dy/2,(h-4.5)/2),(width,dy,4.5+h))
    return _salt(m,0.)


def coffer_rose(seed=0):
    """A raised central flower surrounded by four pairs of folded leaves."""
    from stock import FLOOD
    import bloom_ay as bloom
    m=Mesh()
    g=bays.rng(f"bath rose {seed}")
    for i in range(8):
        a=i*math.pi/4
        u=np.array([math.cos(a),math.sin(a),0])
        d=np.array([0,0,-1.])
        at=np.array([0.,0.,.421])
        bloom.folio(m,at+u*.045,at+u*.443,d,.112,.082,.067,WHITE,.84)
        for sign in (-1,1):
            v=np.cross(u,d)*sign
            b=u*.48-d*.28
            tip=u*.805+v*.246-d*.29
            bloom.folio(m,b,tip,d,.071,.059,.065,FLOOD,.72,5)
    for i in range(4):
        u=np.array([math.cos(i*math.pi/2),math.sin(i*math.pi/2),0])
        v=np.cross(u,[0.,0.,1.])
        for r,z in ((1.2,.012),(.84,.147),(.469,.294)):
            p=np.linspace(-r,r,7)
            P=r*u+p[:,None]*v+np.array([0.,0.,z])
            P[:,2]-=g.random(len(p))*.016
            bloom.bead(m,P,.047,FLOOD,(0,0,-1),g.uniform(.64,.93),n=6)
    def soil(p,n):
        x,y,z=p.T
        f=np.clip(.16+.22*np.cos(11*x+2*y)+.17*np.sin(13*y+3*x)+.27*z,0.,.67)
        return 1.-f[:,None]*[.68,.53,.74]
    m.shade(soil)
    return m


def well_growth(seed=0):
    """Trails led from the sunlit drum to several breaks in the wheel."""
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"water trails {seed}")
    for j in (0,1,2,6,7,8,11,12):
        a=math.tau*j/13
        d=roots.direction(a)
        v=roots.direction(a+math.pi/2)
        for k in range(2):
            span=g.uniform(1.2,3.37)
            t=np.linspace(0.,1.,14)
            p=(1.31-.36*np.sin(1.76*t)-.16*k*t)[:,None]*d+v*(.13*np.sin(8*t+j))[:,None]
            p[:,2]=.42-span*t
            roots._root(bays.m_cover(m),p,.041*(1.-.95*t),5,a,.72)
            for idx in (3,6,9):
                roots._ivy(m,g,p[idx],-d,g.uniform(.14,.29),g.uniform(.42,.86))
            if not k:
                roots._canopy(bays.m_cover(m),g,p[4],.39)
    return m


def inner_portal():
    """A receding order within the arch, damp at each successive spring."""
    from stock import FLOOD
    import bloom_ay as bloom
    import roots_ay as roots
    m=Mesh()
    g=bays.rng("inner throat")
    for j in range(2):
        a=bays.bone(2.32-.17*j,5.475-.12*j,n=19,h=0.)
        p=np.vstack((a[1:],a[0]))
        P=np.column_stack([p[:,0],np.full(len(p),-.69-.96*j),p[:,1]])
        t=np.clip((p[:,1]-4.03)*2,.27,.82)
        bloom.bead(m,P,.121,FLOOD,tone=t,n=9)
        bloom.bead(m,P+[0,.105,.0],.052,WHITE,tone=t,n=6)
        for side in (-1,1):
            # Above the swimmer, return the rib into the passage ceiling.
            for k in (0,1):
                a=side*(1.03+.111*k)
                Q=np.array([[a,-.71-.96*j,4.37],[a*.81,-.72-.96*j,4.78],
                            [a*.51,-.62-.96*j,5.12],[a*.29,-.4-.96*j,5.73],
                            [a*.26,-.38-.96*j,6.03]])
                bloom.bead(m,Q,.062,WHITE,n=6)
    for side in (-1,1):
        for k in range(6):
            b=np.array([side*(1.407-.091*k),.134,5.73-.093*k])
            roots._ivy(m,g,b,np.array([0.,1.,0.]),.18,g.uniform(.41,1.98))
    return m


def capital_collar(seed=1):
    """A short curled order below the slab and the vine in its neck."""
    from stock import FLOOD
    import bloom_ay as bloom
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"upper leaf {seed}")
    for i in range(12):
        a=i*math.tau/12
        d=roots.direction(a)
        v=roots.direction(a+math.pi/2)
        t=np.linspace(0.,1.,11)
        r=.235+.224*t**2+.177*t**6
        z=7.081+.98*t-.31*t**8
        P=r[:,None]*d+z[:,None]*[0,0,1]
        side=.123*np.sin(t*2.76)**.64+.011
        W=np.array([-1,-.88,-.63,0,.63,.88,1.])
        h=np.array([0.,.49,-.11,.54,-.11,.49,0.])
        Q=P[:,None]+side[:,None,None]*(W[:,None]*v+h[:,None]*d)
        uv=np.stack(np.meshgrid(.043*W+.13*i,t*.27),2)
        color=np.broadcast_to([.62,.95,.86,1.,.86,.95,.62],Q.shape[:2])
        m.grid(WHITE,Q,uv,color)
        m.grid(WHITE,Q,uv,color*.91,back=True)
        bloom.bead(m,Q[:,3],.017,WHITE,d,.79,n=4)
        if i%3==0:
            roots._ivy(m,g,P[6],d,.29,g.uniform(.58,1.72))
    return m


def wet_panel(seed=0):
    """A blind reredos above the changing line, with a central lily and wet drips."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"wall water {seed}")
    for side in (-1,1):
        for i in range(3):
            t=np.linspace(0.,1.,15)
            x=side*(.784-.071*i)*(1.-t**3)**.7
            z=.51+(3.38-.22*i)*t
            P=np.stack([x,.037+.036*t,z],1)
            bloom.bead(m,P,.054 if i==0 else .032,FLOOD,n=6)
        for i in range(4):
            p=(side*(.15+.09*i),.036,2.22-.16*i)
            q=(side*(.061+.242*i),.052,3.36-.27*i)
            bloom.folio(m,p,q,(0,1,0),.114,.058,.032,WHITE,.87,9)
        for i in range(4):
            x=side*(1.243+.043*i)
            at=np.array([x,.082,g.uniform(2.1,3.14)])
            roots._ivy(m,g,at,np.array([0.,1.,0.]),.221,g.uniform(.52,.91))
    return m


def warm_canopy(span=2.72, spring=2.15):
    """A shallow pointed arch above the ring. Leave clear wall around the bronze pin."""
    import bloom_ay as bloom
    import roots_ay as roots
    from stock import FLOOD
    g=bays.rng("warm water stain")
    m=Mesh()
    for side in (-1.,1.):
        for i in range(3):
            t=np.linspace(0.,1.,19)
            x=side*(span*.5-.084*i)*(1.-t**2.75)**.78
            z=spring+(1.84-.152*i)*t
            p=np.stack([x,.043+.027*t,z],1)
            bloom.bead(m,p,(.071,.029,.048)[i],FLOOD,n=7)
        for i in range(5):
            p=(0.,.039,2.31+.13*i)
            q=(side*(.96-.215*i),.073,2.50+.224*i)
            bloom.folio(m,p,q,(0,1,0),.144,.078,.041,WHITE,.89,10)
        for i in range(4):
            at=np.array([side*(1.23+.051*i),.078,2.82-.11*i])
            roots._ivy(m,g,at,np.array([0.,1.,0.]),.152,g.uniform(.35,.57))
    return m


def flood_grain(m):
    """Give tall blank stone faces enough samples to carry interrupted mineral streaks."""
    from stock import FLOOD
    for mat in (WHITE,TRIM):
        for j,(tri,uv,c,n) in enumerate(list(m.parts.get(mat,()))):
            if not len(tri):
                continue
            tall=np.ptp(tri[...,2],axis=1)>.78
            if not tall.any():
                continue
            m.parts[mat][j]=tuple(a[~tall] for a in (tri,uv,c,n))
            data=[a[tall] for a in (tri,uv,c,n)]
            # Bisect the long dimension first to preserve the chisel marks on a slender flute.
            for _ in range(3):
                order=np.linalg.norm(data[0]-np.roll(data[0],-1,axis=1),axis=2).argmax(1)
                ix=(order[:,None]+np.arange(3))%3
                for k,q in enumerate(data):
                    a,b,c=q[np.arange(len(q))[:,None],ix].transpose(1,0,2)
                    mid=(a+b)*.5
                    data[k]=np.concatenate([np.stack([a,mid,c],1),np.stack([mid,b,c],1)])
            if mat==WHITE:
                p=data[0]
                data[1]=np.stack([p[...,0]+p[...,1],p[...,2]],2)/4
            m.tris(FLOOD if mat==WHITE else mat,*data[:3],unit(data[3]))
        if mat in m.parts:
            m.parts[mat]=[row for row in m.parts[mat] if len(row[0])]
            if not m.parts[mat]:
                del m.parts[mat]


def _braided_wall():
    """Sink the crossed strands into a shallow bed under the ring and robe pegs."""
    m=bays.wall(carved=True)
    for rows in m.parts.values():
        for p,_,_,normal in rows:
            # Retain the full bearing depth of the plinth and cornice.
            if p[...,2].min()>1.3 and p[...,2].max()<1.6:
                p[...,1]*=.4
                normal[...,1]/=.4
                normal[:]=unit(normal)
    return m


def _wall_fan(m, rise):
    """Paired stems springing from the drum edges on each side of a drowned bay."""
    # The pointed leaves fold into the backing at either end and along each edge.
    t=np.linspace(0.,1.,7)[:,None]
    arch=np.sin(math.pi*t)
    for hand in (-1,1):
        for i in range(3):
            width=(.082+.021*i)*(.026+.974*arch**.68)
            # Broad root, then three distinct tips. The lower tier opens
            # upwards, the returning leaves in the second tier bend down.
            x=hand*(1.30-(1.30-.41*i)*t**(1.48+.41*i)+width*[-1.,-.22,1.])
            z=.065+(1.37-.043*i)*t
            if rise<-bays.UP:
                z=bays.UP-z
            y=-.006+arch*(.085-.011*i)*[0.,1.,0.]
            p=np.stack(np.broadcast_arrays(x,y,z),2)
            uv=np.stack([p[...,0]/4,(p[...,2]-rise)/4],2)
            tone=(.87+.13*arch)*[.51,1.24,.74]
            m.grid(FLOOD,p,uv,tone,back=(hand>0)!=(rise<-bays.UP))


def mineral_line(place, level):
    """Carry the same flood height over adjoining shafts, wall panels and returns.
    Leave the shared dry modules intact for the other halls.
    """
    from copy import deepcopy
    for j,(key,x,y,z,a) in enumerate(place.refs):
        if z>level+(3.5 if key.startswith(("AyPierUp","AyStripTop")) else 2.) or y<7 or not key.startswith(("AyPier","AyWall","AyStrip","AyLilyWall","AyBathPier")):
            continue
        rise=level-z
        name=f"AyTarnish{round(100*rise)+100}_{key[2:]}"
        if name not in place.PIECES:
            braided=key=="AyWallPlain0" and rise<0
            m=_braided_wall() if braided else deepcopy(place.PIECES[key])
            if key=="AyStripMid" and rise<0:
                _wall_fan(m,rise)

            def skin(p,n):
                u,v,h=p.T
                # Damp travels further up vertical grooves than across the projecting arrises.
                thread=.5+.5*np.sin(19*u+13*v+.34*np.sin(h*3))
                bloom=.5+.5*np.sin(4*u-6*v+2*h)
                t=h-rise-.24*bloom-.43*thread**3
                wet=np.clip(1.-.61*t,0.,1.)*(.79+.21*thread)
                salt=np.exp(-14*(t-.37)**2)
                lichen=(.18+.78*thread)*(.29+.71*bloom)*np.clip(1.42-.19*t,.21,1)
                if key.startswith(("AyPier","AyBathPier")):
                    streak=.5+.5*np.sin(47*u-37*v+1.22*np.sin(h*4))
                    lichen+=.31*streak*bloom
                return ((1.-wet[:,None]*[.47,.39,.56])*(1.-lichen[:,None]*[.79,.56,.84])
                        +salt[:,None]*[.28,.23,.16])
            if key.startswith("AyPierUp"):
                import bloom_ay as bloom
                low,high,n=(0.,math.pi,7) if key.endswith("Half") else (
                    (0.,math.pi/2,4) if key.endswith("In") else (-math.pi/2,math.pi,9))
                # Split the shaft at mid-height for damp shading. A braided
                # shoulder frames the return under the next drum.
                del m.parts[TRIM]
                profile=[(.42,0.,"plain"),(.34,.052,"mould"),(.30,.10,"mould"),
                         (.30,.69,"flutes"),(.30,1.28,"flutes"),(.34,1.32,"mould"),(.39,1.34,"mould"),
                         (.395,1.465,"knots"),(.42,1.50,"mould")]
                bays.spun(m,(0,0,0),profile,n,low,high)
                for angle in np.linspace(low,high,n+1)[1:-1]:
                    d=np.array([math.cos(angle),math.sin(angle),0.])
                    t=np.linspace(0.,1.,6)
                    p=(.292+.019*np.sin(math.pi*t))[:,None]*d+(.078+1.253*t)[:,None]*[0,0,1]
                    bloom.bead(m,p,.029,FLOOD,d,.86,.64+.36*np.sin(math.pi*t),n=5)
            flood_grain(m)
            if braided:
                m.parts[FLOOD].extend(m.parts.pop(WHITE))
            m.shade(skin)
            if rise>0.:
                _salt(m,rise+.182)
            place.PIECES[name]=m
        place.refs[j]=(name,x,y,z,a)


def plunge_marker(width=1.54):
    """Inlaid arrows of light on the lintel over the flooded connecting passage."""
    import bloom_ay as bloom
    from stock import FLOOD
    m=Mesh()
    t=np.linspace(0.,1.,14)
    for side in (-1,1):
        for i in range(4):
            x=side*width*.5*t*(1.-.107*i)
            z=.12+.154*i+(.822-.067*i)*np.sin(t*1.47)
            p=np.stack([x,.048+.04*np.sin(t*math.pi),z],1)
            bloom.bead(m,p,.062 if not i else .046,FLOOD,n=7)
            bloom.bead(m,p+[0,.053,.012],.016,WHITE,n=5)
        for i in range(4):
            x=side*width*(.23+.066*i)
            bloom.folio(m,(x,.02,.09),(x+side*.21,.055,.55+.111*i),
                        (0,1,0),.088,.071,.042,WHITE,.87,8)
    # Set the head into the lintel with its point just above the surface.
    W.crystal(m,(0.,.051,0.),.53,.114,(0,.18))
    for p,_,_,n in m.parts[WELK]:
        p[:]=p*[-1.,1.,-1.]+[0.,0.,1.041]
        n[:]*=[-1.,1.,-1.]
    return m


def gallery_crown(seed=0):
    """A half order on the ledge wall, in front of the old shallow cup."""
    from stock import FLOOD
    import bloom_ay as bloom
    import roots_ay as roots
    m=Mesh()
    g=bays.rng(f"gallery leaf {seed}")
    for i in range(7):
        theta=(i+.5)*math.pi/7
        d=roots.direction(theta)
        v=roots.direction(theta+math.pi/2)
        # The leading edge folds under itself just below the ceiling.
        z=np.array([3.28,3.47,3.68,3.86,4.02,4.14,4.19,4.15,4.06,3.99,4.034])
        z[4:]+=g.uniform(-.059,.041)
        r=np.array([.312,.364,.403,.501,.635,.741,.81,.845,.836,.767,.723])
        width=np.array([.01,.052,.093,.121,.137,.171,.179,.166,.126,.072,.013])
        path=r[:,None]*d+z[:,None]*[0.,0.,1.]
        normal=unit(np.cross(v,np.gradient(path,axis=0)))
        u=np.array([-1.,-.84,-.61,-.37,0.,.37,.61,.84,1.,0.,-1.])
        h=np.array([0.,.29,.014,-.08,.34,-.08,.014,.29,0.,-.44,0.])
        p=path[:,None]+width[:,None,None]*(u[:,None]*v+normal[:,None]*h[:,None])
        uv=np.stack(np.meshgrid(.067*u+.118*i,np.linspace(0.,.41,len(z))),2)
        tone=(.71+.24*np.sin(np.linspace(0,math.pi,len(z))))[:,None]*(.78+.76*h)
        m.grid(WHITE,p,uv,tone)
        bloom.bead(m,p[:,4],.017,WHITE,v,.91,n=5)
        for side in (-1,1):
            for j in (2,3,4,5):
                P=[p[j,4],p[j+1,4+side]+d*.021,p[j+2,4+side*3]]
                bloom.bead(m,P,.011,WHITE,v,.87,n=4)
        if i<6:
            ray=roots.direction(theta+math.pi/14)
            bloom.folio(m,.342*ray+[0.,0.,3.72],.63*ray+[0.,0.,4.48],ray,
                        .133,.109,.014,WHITE,.89,8)
        for side in (-1,1):
            t=np.linspace(0.,1.,9)
            q=.019*side*np.sin(t*math.pi)
            stem=(.273+.087*t)[:,None]*d+q[:,None]*v+(1.54+2.14*t)[:,None]*[0.,0.,1.]
            bloom.bead(m,stem,.021,FLOOD,d,.75+.15*t,n=5)
    def aged(p,n):
        x,y,z=p.T
        ribs=np.cos(14*np.arctan2(y,x)+.34*np.sin(z*4.51))
        fleck=np.sin(32*x+21*y+4*z)
        soil=np.clip(.36+.27*ribs+.24*fleck-.19*n[:,2],0.,1.)
        return 1.-soil[:,None]*[.47,.36,.53]
    m.shade(aged)
    return m


def tidal_colony(seed=0):
    """Fans of little shells wedge one another apart in the sheltered joints."""
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng(f"tide colony {seed}")
    for j in range(14):
        a=(j+g.uniform(.19,.87))*math.tau/14
        d=roots.direction(a)
        v=roots.direction(a+math.pi/2)
        h=g.uniform(.031,.298)
        at=d*np.interp(h,[.031,.12,.21,.298],[.43,.386,.44,.353])+[0,0,h]
        roots._canopy(bays.m_cover(m),g,at,.18)
        roots._ivy(m,g,at,d,.165,g.uniform(.13,.51))
        for k in range(7):
            o=at+g.normal(0,.035)*v+[0.,0.,g.normal(0,.031)]
            w=g.uniform(.008,.019)
            arc=np.linspace(0.,math.tau,9)
            a0=g.uniform(.45,1.14)
            ring=(np.cos(arc)[:,None]*v+a0*np.sin(arc)[:,None]*[0,0,1.])
            ring[1:-1]*=g.uniform(.79,1.14,(7,1))
            q=o+w*(np.array([-.66,.66,1.19,.89])[:,None,None]*d+
                   np.array([.8,1.,.55,.29])[:,None,None]*ring)
            q[2:]+=g.uniform(-.014,.014)*v
            uv=np.stack(np.meshgrid(arc*.014,[.02,.039,.045,.061]),2)
            tint=np.broadcast_to([.37,.82,.99,.17],(len(arc),4)).T*g.uniform(.58,.93)
            m.grid(FLOOD if k%4==0 else WHITE,q,uv,tint)
    return _salt(m,1.,seed)


def folded_scrolls():
    """Pairs of inward turning volutes return through the gallery crown."""
    from stock import FLOOD
    import bloom_ay as bloom
    import roots_ay as roots
    m=Mesh()
    for i in range(7):
        a=(i+.5)*math.pi/7
        d=roots.direction(a)
        v=roots.direction(a+math.pi/2)
        for sign in (-1,1):
            t=np.linspace(0.,1.,19)
            spiral=np.maximum(0.,(t-.29)/.71)
            h=spiral*math.tau*1.04
            radius=.128-.099*spiral
            x=.65+.219*np.minimum(t/.29,1.)+.056*spiral
            y=sign*(.062+radius*.53*np.sin(h))*(.37+.63*np.minimum(t/.29,1.))
            z=3.68+.422*np.minimum(t/.29,1.)-radius*np.cos(h)
            p=d*x[:,None]+v*y[:,None]+z[:,None]*[0.,0.,1.]
            # Enter from the outer rib and follow the roll back towards the neck.
            p[:6]=np.linspace(d*.391+[0,0,3.57],p[5],6)
            bloom.bead(m,p,.022,FLOOD,d,.94,.56+.63*np.sin(t*math.pi),n=7)
            bloom.bead(m,p[5:]+.021*d,.009,WHITE,d,.81,n=4)
        if i<6:
            ray=roots.direction(a+math.pi/14)
            bloom.folio(m,.41*ray+[0,0,3.61],.61*ray+[0,0,4.25],ray,
                        .082,.148,.074,FLOOD,.84,8)
    return m


def crust_band(seed=0,span=3.):
    """A broken tide shelf on the front of the raised platform."""
    from stock import FLOOD
    import roots_ay as roots
    g=bays.rng(f"old tide {seed}")
    m=Mesh()
    t=np.linspace(-span/2,span/2,89)
    bed=.06+.039*np.cos(t*11+seed)+.032*np.sin(t*21+seed)
    erosion=g.uniform(-.023,.028,(6,len(t)))
    y=np.array([.034,.129,.166,.187,.151,.071])[:,None]+erosion
    h=np.array([-.103,-.034,.006,.043,.071,.112])[:,None]+bed+erosion
    p=np.stack([t+0*y,y,h],2)
    uv=np.stack([t/2+0*y,h*.56],2)
    tone=np.array([.34,.42,.49,.71,.58,.33])[:,None]+erosion*3
    m.grid(FLOOD,p,uv,tone[...,None]*[.53,.62,.44],back=True)
    for j in range(21):
        x=g.uniform(-span/2+.055,span/2-.055)
        o=np.array([x,.16,np.interp(x,t,bed)+.047])
        roots._ivy(m,g,o,np.array([0.,1.,0.]),g.uniform(.061,.181),g.uniform(.067,.231))
        if j%3==0:
            roots._canopy(bays.m_cover(m),g,o,.147)
        for k in range(5):
            a=np.linspace(0.,math.tau,7)
            s=g.uniform(.009,.035)
            c=o+[g.uniform(-.047,.047),.009,g.uniform(-.035,.032)]
            orbit=np.stack([np.cos(a),a*0,np.sin(a)*g.uniform(.71,1.24)],1)
            Q=c+s*orbit*np.array([.89,1.,.54,.31])[:,None,None]
            Q[...,1]+=np.array([-.037,.009,.024,.013])[:,None]
            uv=np.stack(np.meshgrid(a*.011,[.02,.038,.054,.062]),2)
            m.grid(WHITE,Q,uv,np.broadcast_to([.35,.61,.82,.26],(7,4)).T*g.uniform(.62,.94),back=True)
    return _salt(m,1.,seed)


def _limpets(m,centres,axes,radii,g):
    """Packed colonies of small ribbed cones. The centres sink into stone."""
    from stock import FLOOD
    # Six shallow ribs, with perturbed lip and dark open centre.
    up=np.array([0.,0.,1.])
    for o,d,r in zip(centres,axes,radii):
        tangent=unit(np.cross(d,up))
        vertical=unit(np.cross(d,tangent))
        a=np.linspace(0,math.tau,7)
        a[1:-1]+=g.uniform(-.31,.31,5)
        oval=g.uniform(.63,1.03)
        ring=np.cos(a)[:,None]*tangent+oval*np.sin(a)[:,None]*vertical
        spread=np.array([1.32,1.,.48,.23])[:,None,None]
        rise=np.array([-.91,.37,.82,.42])[:,None,None]
        P=o+r*(ring*spread+rise*d)
        P[2:]+=r*g.uniform(-.34,.34)*tangent
        uv=np.stack(np.meshgrid(a*.011,[.02,.039,.055,.061]),2)+g.uniform(0.,1.,2)
        tone=np.broadcast_to(np.array([.21,.54,.96,.13])[:,None],(4,7))*g.uniform(.57,.95)
        m.grid(FLOOD if g.random()<.35 else WHITE,P,uv,tone)


def reef(seed=0,r=.28):
    """Broken ridges left by successive high waters on the rounded pedestal."""
    from stock import FLOOD
    import roots_ay as roots
    g=bays.rng(f"reefs {seed}")
    m=Mesh()
    for i in range(9):
        t=np.linspace(-1.,1.,13)
        centre=i*math.tau/9
        a=centre+t*g.uniform(.24,.51)
        d=np.stack([np.cos(a),np.sin(a),t*0],1)
        z=(.164,.225,.08)[i%3]+.038*np.sin(4*t+i)+.012*g.normal(size=len(t))
        rad=r*np.interp(z,[0.,.052,.14,.18,.25,.3],[1.66,1.41,1.41,1.57,1.61,1.31])
        path=d*(rad+.013)[:,None]+z[:,None]*[0,0,1]
        # Bed the underside behind the stone, letting the upper seam break into shelves.
        q=np.array([-.079,.029,.043,.032,-.096])[:,None,None]*d
        p=path+q+np.array([-.059,-.039,.001,.036,.052])[:,None,None]*[0,0,1.]
        p+=g.uniform(-.008,.008,p.shape)
        tone=np.broadcast_to([.23,.44,.66,.72,.31],(13,5)).T
        m.grid(FLOOD,p,np.stack(np.meshgrid(t*.09,np.arange(5)*.026),2),tone[...,None]*[.69,.78,.44])
        _limpets(m,p[2,1:-1],d[1:-1],g.uniform(.009,.018,11),g)
        if i%2==0:
            roots._canopy(bays.m_cover(m),g,p[3,6],.158)
    return _salt(m,.29,seed)


def limpet_frieze(seed=0,span=3.):
    """Small mats enter from the front rim of a dressed ledge and the scallop joints."""
    import roots_ay as roots
    from stock import FLOOD
    g=bays.rng(f"shelf {seed}")
    m=Mesh()
    for j in range(8):
        x=span*((j+.5)/8-.5)
        p=np.array([x,.09,-.059])
        for side in (-1,1):
            t=np.linspace(0.,1.,7)
            q=p+[0,.054,0]+np.stack([side*(.034+.151*t**.78),.012*np.cos(4*t),-.011-.207*t],1)
            q+=g.uniform(-.009,.009,q.shape)
            _limpets(m,q,np.tile([0.,1.,0.],(7,1)),g.uniform(.009,.026,7),g)
            if g.random()<.62:
                roots._ivy(m,g,q[0],np.array([0.,1.,0.]),g.uniform(.075,.163),g.uniform(.112,.33))
        for k in range(2):
            u=p+[g.uniform(-.14,.14),-.018,.046]
            roots._canopy(bays.m_cover(m),g,u,g.uniform(.052,.17))
    return m


def spring_crust(corner=False):
    """Clinging shells at the spring of the swim arches and the neighbouring wall piers."""
    from stock import FLOOD
    import roots_ay as roots
    g=bays.rng("swim spring "+str(corner))
    m=Mesh()
    a=np.linspace(-math.pi/2 if corner else 0.,math.pi,43)
    for j in range(2):
        d=np.stack([np.cos(a),np.sin(a),a*0],1)
        z=.082+.24*j+.073*np.sin(9*a)+.058*np.cos(5*a+j)
        y=.303 if corner else (.42 if j==0 else .508)
        p=d*y+z[:,None]*[0.,0.,1.]
        p=p+np.array([-.109,.033,.072,.038,-.097])[:,None,None]*d
        p+=np.array([-.145,-.099,.012,.084,.114])[:,None,None]*[0.,0.,1.]
        p+=g.uniform(-.014,.014,p.shape)
        tone=np.broadcast_to([.25,.48,.73,.62,.33],(43,5)).T
        m.grid(FLOOD,p,np.stack(np.meshgrid(a*.096,np.arange(5)*.04),2),tone[...,None]*[.52,.71,.34])
        _limpets(m,p[2],d,g.uniform(.009,.024,len(d)),g)
        for k in range(3,42,4):
            roots._ivy(m,g,p[3,k],d[k],.177,g.uniform(.17,.48))
            if k%3==0:
                roots._canopy(bays.m_cover(m),g,p[3,k],.21)
    return _salt(m,.411)
