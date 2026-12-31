"""Drowned stonework. The ledge and stair have zero at the top and face +Y."""
import math
import numpy as np

import bays
import works_ay as W
from lite import craft, parts
from lite.mesh import Face, Mesh
from stock import BRONZE, SILVER, SILT, TRIM, WHITE, PAVE, WELK, slab, sweep, unit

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


def flight(width=2.4, n=8, rise=.15, depth=.25):
    """A projecting stone flight on a deep ashlar foundation."""
    m = Mesh()
    for i in range(n):
        top = -(i+1)*rise
        slab(m, PAVE, -width/2, i*depth, width/2, (i+1)*depth, top-rise, top, .012, .82)
        slab(m, TRIM, -width/2, i*depth, width/2, (i+1)*depth, -4.5, top-rise, .008, .64, row=bays.band('flutes'))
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
    for h, d in ((water+.07, .095), (water+.17, .045)):
        a = np.linspace(-span/2, span/2, 53)
        z = h+g.uniform(-d*.52, d*.42, len(a))
        G = np.stack([np.stack((a, a*0+y, z+v), 1) for y, v in ((.055, d*.25), (.116, d*.15), (.143, -d*.38), (.08, -d))])
        m.grid(SILT, G, np.stack((G[..., 0]/2, G[..., 2]*1.8), -1), .69, True)
    for _ in range(17):
        bays.block(m, (g.uniform(-span/2, span/2), .132, water+g.uniform(.03, .11)), g, g.uniform(.03, .086), SILT, .9)
    return m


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
    slab(m,TRIM,-.61,-.61,.61,.61,8.79,9.,.034,row=bays.band("knots"))
    return m


def oil_jar(scale=1.):
    """Wide silvered bowls nested in carved marble petals, all one fitted vessel."""
    m = Mesh()
    import court_ay
    # Hammered silver swells behind the petals, with a rolled lip.
    prof = [(.18,0,.5),(.255,.06,.62),(.33,.23,.78),(.355,.29,.88),
            (.36,.39,.93),(.349,.48,.86),(.325,.55,.81),(.287,.61,.84),
            (.237,.662,.91),(.19,.69,.73),(.19,.717,.58),(.232,.728,.91),
            (.243,.745,1.),(.23,.758,.78),(.253,.78,.94),(.25,.8,1.),
            (.205,.8,.8),(.19,.765,.66),(.17,.69,.45),(.24,.62,.41),
            (.29,.48,.48),(.25,.25,.38),(.001,.12,.32)]
    court_ay._silver(m,(0,0,0),[(r*scale,z*scale,c) for r,z,c in prof],36)
    court_ay._cuff(m,(0,0,.696*scale),.208*scale,32)
    bays.spun(m, (0, 0, 0), [(r*scale, z*scale, k) for r, z, k in ((.22, 0, "plain"), (.24, .055, "mould"), (.23, .09, "plain"), (.35, .24, "wells"), (.362, .34, "wells"))], 20)
    for i in range(10):
        a = math.tau*i/10
        p = [np.array((r*math.cos(a), r*math.sin(a), z))*scale for r, z in ((.23, .08), (.36, .23), (.382, .34), (.37, .46), (.31, .55))]
        sweep(m, TRIM, p, np.array([(.092, 0), (.04, .026), (0, .045), (-.04, .026), (-.092, 0)])*scale, up=(math.cos(a), math.sin(a), 0), row=bays.band('plain'), scale=[.35, .92, 1, .6, .04])
    import bloom_ay as bloom
    for i in range(10):
        a=math.tau*(i+.5)/10
        d=np.array([math.cos(a),math.sin(a),0.])
        path=np.array([d*r+[0,0,z] for r,z in ((.34,.32),(.365,.39),(.35,.48),(.33,.54),(.284,.62),(.228,.675))])
        bloom.bead(m,path*scale,.012*scale,WHITE,d,.81,[1.,1.,.87,.81,.92,.73],n=6)
        bloom.folio(m,path[1]*scale,path[-1]*scale,d,.037*scale,.049*scale,.01,WHITE,.78,5)
    m.solid((0, 0, .4*scale), (.64*scale, .64*scale, .8*scale))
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
    m.solid((0,-.235,.68),(w,.1,.51))
    return m


def cup(live=True):
    m = Mesh()
    bays.spun(m, (0, 0, 0), [(.21, 0, 'plain'), (.2, .07, 'mould'), (.114, .11, 'plain'), (.12, .18, 'flutes'), (.23, .245, 'wells'), (.27, .345, 'wells'), (.23, .34, 'plain'), (.08, .23, 'plain')], 16)
    import bloom_ay as bloom
    for i in range(12):
        a=math.tau*i/12
        d=np.array((math.cos(a),math.sin(a),0.))
        bloom.folio(m,d*.107+[0,0,.092],d*.244+[0,0,.436+.034*(i%2)],d,.071,.071,.058,WHITE,.98)
    if live:
        W.crystal(m, (0, 0, .24), .64, .135, (.39, .06))
        W.crystal(m, (-.09, .06, .25), .33, .075, (-.25, .2))
    for j,(_,_,c,_) in enumerate(m.parts.get(WELK,())):
        c*=np.array([.19,.68,1.])*(.14,.39,.07,.29,.55,.18)[j%6]
    m.solid((0, 0, .17), (.36, .36, .34))
    return m


EYE_PROJECTION = .097
EYE_DROP = .117
EYE_RADIUS = .045


def hook(eye=True, seed=1, projection=.34):
    """Wall fitting includes the bronze loop. Adjustable projection, 6 mm section for the 40 × 40 × 10 mm ring (Skyrim.esm 0877AB). The loose ring is recorded separately."""
    m = Mesh()
    craft.bent(m, [(0, -.03, 0), (0, .185, 0), (0, .30, -.076), (0, .397, -.066), (0, .435, .02)], .046, .044, BRONZE, "bar", up=(1, 0, 0), arris=.006)
    craft.bent(m, [(.084*math.cos(a), .02, .084*math.sin(a)) for a in np.linspace(0, math.tau, 15)], .028, .028, BRONZE, "bar", up=(0, 1, 0), arris=.004)
    if not eye:
        m.add(W.drape(8, seed, (.47, 1.01), .052), (0, .235, .02))
    for rows in m.parts.values():
        for p,_,_,normals in rows:
            p[...,1]*=projection/.34
            normals[...,1]*=.34/projection
            normals/=np.maximum(1e-9,np.linalg.norm(normals,axis=-1,keepdims=True))
    if eye:
        m.add(W.drape(8, seed, (.47, 1.01), .052), (-.32, .09, .01))
        craft.bent(m, [(0, .047, 0), (-.32, .047, 0), (-.32, .134, .036)], .036, .036, BRONZE, "bar", arris=.004)
        # Keep the wire round and turn it through the hanging ring.
        craft.bent(m, [(0., projection+EYE_RADIUS*math.cos(a), -EYE_DROP+EYE_RADIUS*math.sin(a))
                       for a in np.linspace(0, math.tau, 25)], .006, .006, SILVER, "bar", up=(1, 0, 0), arris=.002)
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
            bays.block(m,p,g,g.uniform(.021,.085),FLOOD,g.uniform(.54,.89))
        roots._ivy(m,g,at,d,.27,g.uniform(.22,.75))
        if i%2:
            roots._canopy(bays.m_cover(m),g,at,.23)
    return m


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
    for side in (-1,1):
        for j in range(5):
            x=1.39-.174*j
            bloom.folio(m,(side*1.43,.039,4.31),(side*x,.044,5.92-.062*j),
                        (0,1,0),.084,.11,.053,WHITE,.88,9)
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
        m.grid(FLOOD,p,np.stack(np.meshgrid(x/4,np.linspace(.06,.12,len(dy))),2),c)
    y=n*depth
    top=-n*rise-.225
    for i in range(3):
        x=i*width/3-width/2
        slab(m,FLOOD,x,y-.15,x+width/3,y+.052,-4.5,top,.026,.57)
        for j in range(6):
            bays.block(m,(x+g.random()*width/3,y-.012,top-.075),g,.067,SILT,.7)
    m.solid((0,y-.049,(top-4.5)/2),(width,.202,4.5+top))
    return m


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
