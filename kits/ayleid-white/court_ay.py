"""Silver mounts, pierced ceiling and catch drain for the square courts."""
from dataclasses import replace
import math

import numpy as np

import bays
import bloom_ay as B
import works_ay as W
from lite import craft
from lite.mesh import Mesh
from sheets import stains
from stock import RAIN, DARK, FLOOD, CHASED, SILVER, TRIM, WASH, WELK, WHITE, WORN, sweep, unit


def _base(h, state):
    """A worn square dado with an outward-opening split calyx on each face."""
    m = Mesh()
    g = bays.rng("mount"+state)
    profile = [(.45, 0), (.45,.087), (.43,.116), (.369,.12), (.352,.15),
               (.33,.16), (.33,h-.143), (.365,h-.101), (.4,h-.097),
               (.4,h-.058), (.374,h-.042), (.369,h-.01), (.355,h)]
    r, z = np.array(profile).T
    # Carry a fracture across both sides of the bevel. Keep the bearing flat.
    t = np.array([-1,-.89,-.37,.25,.86,1])
    for i in range(4):
        face = Mesh()
        wear = g.random((len(z),len(t)))**5
        wear[:,[0,-1]] = 0
        y = r[:,None]-.019*wear
        y[5:7] = .33
        x = -r[:,None]*t
        Z = z[:,None]-.009*wear
        Z[[0,5,6,-1]] = z[[0,5,6,-1],None]
        P = np.stack([x,y,Z],2)
        shade = np.array([.31,.82,1,.66,1,.68,.69,.94,.57,.99,.66,.94,1.])
        tone = (shade[:,None]*(1-.48*wear))[...,None]*[1,.92,.75]
        # The moulding projects further than it rises. Wrap grain over
        # each sloping shoulder at the same scale as the vertical dado.
        run=np.vstack([np.zeros(len(t)),np.cumsum(np.hypot(np.diff(y,axis=0),np.diff(Z,axis=0)),axis=0)])
        uv = np.stack([x,run],2)/4+g.random(2)
        for j in range(len(z)-1):
            if j==5:
                continue
            face.grid(FLOOD,P[j:j+2],uv[j:j+2],tone[j:j+2])
        face.quad(WHITE,P[5,0],P[5,-1],P[6,-1],P[6,0], None, (.87,.79,.66))
        for sign in (-1,1):
            u = np.linspace(0,1,7)
            path = np.stack((sign*(.025+.3*u**2.8), .33+.005*u,
                             .15+(h-.266)*u),1)
            B.bead(face,path,.032,FLOOD,n=5,taper=.79+.47*u)
            B.folio(face,(sign*.064,.325,.167),(sign*.306,.33,h-.158),
                    (0,1,0),.062,.023,mat=FLOOD,n=5,shallow=True)
        u,v,U,V = stains.cells()[g.choice(["dry","moss-2","run-white"])]
        face.quad(WASH,(.32,.333,.161),(-.32,.333,.161),(-.32,.333,h-.144),(.32,.333,h-.144),
                  [(u,v),(U,v),(U,V),(u,V)],.79)
        m.add(face,yaw=math.pi*i/2)
    for k,level in ((0,0),(-1,h)):
        a = r[k]
        p = [(-a,-a,level),(a,-a,level),(a,a,level),(-a,a,level)]
        m.poly(FLOOD,p if k else p[::-1],col=.78 if k else .42)
    m.solid((0,0,h/2),(.74,.74,h))
    return m


def _silver(m, center, profile, n=12, band=None, chase=None):
    """Turn the shaft and rolled edges. Each stop gives radius, level and tarnish."""
    r,z,c = np.array(profile).T
    t = np.linspace(0, math.tau, n+1)
    p = np.stack([r[:,None]*np.cos(t), r[:,None]*np.sin(t),
                  np.broadcast_to(z[:,None],(len(r),len(t)))],2)
    # Unroll by distance over the moulding so even a flat ledge has grain.
    run = np.r_[0., np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
    phase = 3.13*center[0]+.52*center[2]+.46
    # Tarnish survives in the necks and in patches between rubbed arrises.
    wear = np.cos(3*t+phase+z[:,None]*1.7)+.48*np.sin(5*t+9*z[:,None]-phase)
    rub = np.clip(.73*c[:,None]**1.5+.22*wear+.15*c[:,None],.14,1.)
    tone = rub[...,None]*[.95,.99,1.]
    if run[-1] > .5:
        # The shaft runs lengthwise down the silver plate. Keep the UV seam
        # clear of the narrower edge rows of the atlas.
        uv = np.stack(np.broadcast_arrays(phase+run[:,None]*1.6,
                                          SILVER.v("plate",.97-.94*t/math.tau)),2)
        m.grid(SILVER.mat,p+center,uv,tone)
        return
    # Lay the paired chased leaves between the two rolls of each shoe.
    # Smaller knuckles use just the hammered field of the silver plate.
    if chase is not None:
        uv = np.stack(np.meshgrid(2*t/math.tau+phase, chase),2)
        m.grid(CHASED,p+center,uv,tone*[.92,.97,1.])
        return
    uv = np.stack(np.meshgrid(phase+t*max(r)*2.2,
                               SILVER.v("plate",.97-.94*run/run[-1])),2)
    if band is None:
        m.grid(SILVER.mat,p+center,uv,tone)
        return
    # Abrasion brightens the two rolls but leaves the inset strap dark.
    for part in (slice(None,band+1),slice(band+1,None)):
        for j in np.arange(len(r))[part][:-1]:
            sl = slice(j,j+2)
            m.grid(SILVER.mat,p[sl]+center,uv[sl],tone[sl])
    strap = np.stack(np.meshgrid(t*r[band],SILVER.v("bar",[.02,.98])),2)
    m.grid(SILVER.mat,p[band:band+2]+center,strap,(.29,.36,.43))


def _cuff(m, center, radius, n):
    r = radius
    _silver(m,center,[(r,-.039,.52),(r+.018,-.039,1.),(r+.022,-.032,1.),
                      (r+.017,-.025,.62),(r+.017,.025,.79),(r+.022,.032,1.),
                      (r+.018,.039,1.),(r,.039,.84),(r,-.039,.52)],n,band=3)


def _chain(m, start, end):
    """Welded eye and alternating links, ending at the collar on the flags."""
    start, end = np.asarray(start), np.asarray(end)
    axis = unit(end-start)
    side = unit(np.cross(axis,[0,0,1]))
    a = np.linspace(0,math.tau,7)
    step = np.linalg.norm(end-start)/8
    for i,c in enumerate(np.linspace(start,end,9)):
        q = side if i%2 else np.cross(axis,side)
        path = c+step*(.74*np.cos(a[:,None])*axis+.38*np.sin(a[:,None])*q)
        sweep(m,SILVER.mat,path,[(-.005,0),(0,-.005),(.005,0),(0,.005)],
              up=np.cross(axis,q),row=SILVER.v("bar",[.02,.98]),smooth=True)


def mount(height=.72, reach=1.72, state="standing"):
    """Paired sockets, a neck band and two ankle rings. Body supplied at intake.

    +y faces the viewer. One removed set leaves its silver shoes behind. The
    fallen variant lies on its front with both pins pulled over towards the floor.
    """
    m = _base(height,state)
    fallen = state=="fallen"
    pins = Mesh()
    # Twice the sampling density on rivet heads, within the plain plate row.
    rivet = replace(SILVER,metres=.5)
    for x in (-.135,.135):
        _silver(pins,(x,-.06,0),[(.092,-.045 if fallen else -.008,.35),(.092,.013,.98),(.087,.017,.32),(.08,.019,.93),(.078,.029,.96),
                (.069,.058,.29),(.068,.065,.55),(.074,.074,.96),(.067,.083,1),(.026,.083,.72),(.026,.006,.22)],n=18,
                chase=[.007,.07,.1,.14,.21,.79,.84,.9,.94,.975,.995])
        if state=="empty":
            pins.poly(DARK,[(x+.03*math.cos(a),-.06+.03*math.sin(a),.01)
                            for a in np.arange(12)*math.tau/12],col=.21)
            continue
        _silver(pins,(x,-.06,0),[(.027,.06,.58),(.027,.093,1),(.022,.106,.98),
                (.022,.15,.7),(.022,reach*.52,.91),(.022,reach-.29,.76),(.022,reach-.08,1),(.018,reach-.035,.98),(0,reach,.97)],n=12)
        for z in (reach*.52,reach-.24):
            _silver(pins,(x,-.06,z),[(.022,-.046,.38),(.048,-.027,.74),(.052,-.02,1),
                    (.048,.018,.39),(.047,.021,.89),(.05,.026,.98),(.022,.036,.97)],band=2)
        _cuff(pins,(x,.029,.14),.071,20)
        # Two rolled knuckles and the darker pivot on the outer cheek.
        post=(x+math.copysign(.087,x),.029,.14)
        _silver(pins,post,[(.012,-.039,.56),(.019,-.034,.84),(.018,-.004,.58),
                         (.014,0,.29),(.019,.004,.85),(.018,.034,.67),(.012,.039,1.)],8)
        # The eye for the ankle pin is riveted through the rolled front lip.
        _silver(pins,(x,.113,.14),[(.009,-.049,.33),(.017,-.04,.97),
                 (.012,-.032,.73),(.012,.032,.78),(.018,.041,1.),(.011,.047,.91),(0,.048,.51)],8)
        craft.pin(pins,(x-.026,.11,.14),(x+.026,.11,.14),.019,rivet,"plate",sides=8)
    if not fallen:
        if state!="empty":
            _cuff(pins,(0,-.06,reach-.24),.117,22)
            craft.pin(pins,(0,.04,reach-.24),(0,.097,reach-.24),.02,rivet,"plate",sides=8)
            m.solid((0,-.06,height+reach/2),(.31,.08,reach))
        return m.add(pins,(0,0,height))
    m = Mesh().add(W.tilt(m,"x",-math.pi/2),(0,-.32,.45))
    # Both rods bent at their shoes. The collar has torn away on its tether.
    pitch = math.asin(.425/reach)
    m.add(W.tilt(pins,"x",-math.pi/2-pitch),(0,height-.32,.45))
    y = height-.32+(reach-.24)*math.cos(pitch)
    _cuff(m,(-.525,y+.11,.047),.117,22)
    _chain(m,(-.153,y,.145),(-.408,y+.079,.052))
    m.solid((0,height-.32+reach/2,.32),(.34,reach,.20))
    return m


def oculus(radius=4., side=9., throat=1.7, *, runoff=False):
    """A pierced square ceiling with a rolled drip, a carved frieze and a splayed well."""
    m = Mesh()
    g = bays.rng("court rain")
    a = np.linspace(0,math.tau,97)
    xy = np.column_stack([np.cos(a),np.sin(a)])
    square = xy*(side/2/np.max(abs(xy),axis=1))[:,None]
    # From the soffit to the open lip. Wear at each arris follows the same
    # rain tracks up the bore, leaving the more sheltered runs nearly whole.
    section = [(0,0,.7),(-.11,-.055,.47),(-.14,-.19,.74),(-.061,-.255,.4),
               (-.088,-.35,.77),(-.197,-.39,.82),(-.259,-.329,1),(-.334,-.268,.69),
               (-.197,-.241,.42),(-.194,.114,.81),(-.295,.155,.61),(-.364,.222,1),
               (-.294,.267,.82),(-.152,.298,.56),(-.038,throat-.166,.91),
               (-.119,throat-.089,.67),(-.13,throat-.028,.94),(-.104,throat,1)]
    r,z,lum = np.array(section).T
    wet = np.clip(.4+.27*np.cos(a*7)+.31*np.sin(a*3)+g.normal(0,.27,len(a)),0,1)
    nick = wet*g.random((len(r),len(a)))**4
    nick[:,0] = nick[:,-1]
    wet[0] = wet[-1]
    R = radius+r[:,None]+.061*nick
    Z = z[:,None]-.032*nick
    P = np.concatenate([R[...,None]*xy,Z[...,None]],2)
    C = lum[:,None,None]*(1-wet[None,:,None]*[.56,.49,.66])*(1-.49*nick[...,None])*[1,.91,.72]
    # Draw the damp front in the limestone itself. Adjacent courses share
    # streaks, with narrow dark beds downwind of the projecting folios.
    tracks=.41+.26*np.sin(13*a)+.15*np.sin(29*a)+.17*np.cos(7*a)
    age=np.clip((tracks[None,:]-.15)*(1.07+.28*np.cos(3*z[:,None]+a)),0,1)
    C*=1-age[...,None]*[.83,.75,.93]
    C[13:15]*=1.-np.clip(tracks[None,:,None],0.,1.)*[.51,.48,.67]
    if runoff:
        return _runoff(P,xy,g)
    soffit = np.stack([P[0],np.column_stack([square,np.zeros(len(a))])])
    m.grid(FLOOD,soffit,soffit[...,:2]/4,.66)
    run = np.r_[0,np.cumsum(np.hypot(np.diff(r),np.diff(z)))]
    for i in range(len(r)-1):
        row = {2:"knots",8:"script",11:"mould"}.get(i)
        v = bays.band(row) if row else run[i:i+2]/4
        uv = np.stack(np.meshgrid(a*radius/4,v),2)
        m.grid(TRIM if row else WHITE,P[i:i+2],uv,C[i:i+2],back=True)
    for i in range(0,96,4):
        direction = np.r_[xy[i],0]
        B.folio(m,direction*(radius+.34),direction*(radius-.15)-(0,0,.362),
                (0,0,-1),g.uniform(.21,.31),.17,mat=WHITE,tone=.78-.28*wet[i],n=5,shallow=True)
    # A separate interior has no sky. Let the wall end at the coping and
    # light the space beyond with a single cloudy patch of the daylight stone.
    edge = P[-1]
    sky = np.column_stack([xy*radius*1.16,np.full(len(a),throat+radius*1.5)])
    vault = np.stack([edge,sky])
    m.grid(WELK,vault,vault[...,:2]*.0015+[.342,.322],.95,back=True)
    m.poly(WELK,sky[-2::-1],sky[-2::-1,:2]*.0015+[.342,.322],.95)
    return m


def _runoff(P,xy,g):
    m=Mesh()
    # Dark hairline returns along the bed of the high course. Interpolate
    # across the actual flat facets so the narrow runnels cannot float.
    for i in range(96):
        if i%4 and g.random()>.42:
            continue
        joint=i%4==0
        width=.047 if joint else g.uniform(.085,.24)
        x=.013 if joint else g.uniform(.16,.59)
        f=np.array([0.,.09,.38,.72,1.])[None]
        t=np.array([0.,.09,.21,.38,.49,.67,.74,.86,1.])[:,None]
        u=x+width*f*(.62+.37*t)
        if not joint:
            u+=.034*np.sin(t*10+i)+.076*(1-t)
        v=t if joint else 1-(1-t)*g.uniform(.50,.99)
        q=P[13:15,i,None,:]+u[...,None][:,None]*(P[13:15,i+1,None,:]-P[13:15,i,None,:])
        stone=q[:,0]+v[...,None]*(q[:,1]-q[:,0])
        stone[:,:,:2]-=.003*xy[i]
        tone=np.array([.61,.28,.17,.38,.59]) if joint else np.array([.57,.36,.28,.42,.62])
        colour=(tone*(1-.59*v)*g.uniform(.81,1.27))[...,None]*[.79,.73,.44]
        m.grid(FLOOD,stone,np.stack([u*.25,stone[...,2]],2)/4+g.random(2),colour,back=True)
    return m


def archivolt(radius=4., height=1.7):
    """Two courses of voussoirs, a recessed bed and an undercut water table."""
    m=Mesh()
    g=bays.rng("court crown")
    for top in (False,True):
        offsets=[(.075,.01),(.18,.055),(.177,.089),(.212,.099),(.215,.139),
                 (.182,.151),(.16,.201),(.163,.217),(.088,.226)]
        # Leave daylight through the open throat. The lower band projects
        # beyond the writing at the spring of the well.
        dyes=np.array([.29,.66,.31,.68,.93,.57,.81,1.,.49])
        for i in range(24):
            a=(np.linspace(.012,.988,5)+i+.5*top)*math.tau/24
            depth,h=np.array(offsets).T
            loss=g.random((len(h),len(a)))**4
            edge=g.uniform(.001,.013)
            r=radius-depth[:,None]-(.0 if top else .29)+loss*.026
            z=h[:,None]+(height-.246 if top else .195)-loss*.014-edge
            P=np.stack([r*np.cos(a),r*np.sin(a),z],2)
            run=np.r_[0,np.cumsum(np.hypot(np.diff(depth),np.diff(h)))]
            uv=np.stack(np.meshgrid(a*radius/4,run/4),2)+g.random(2)
            drip=.49+.22*np.sin(13*a)+.29*np.sin(32*a)
            drip[0]=.98
            drip[-1]=.93
            c=(dyes[:,None]*(1-.65*loss)*g.uniform(.77,1.06))[...,None]*(1-drip[:,None]*[.54,.45,.70])
            m.grid(WHITE,P,uv,c,back=True)
            for j in (0,-1):
                m.poly(WHITE,P[::-1,j] if j else P[:,j],col=.32)
    return m


def throat(radius=.46, span=3.):
    """Wet stone pitched towards a fluted drain and a recessed grille."""
    m = Mesh()
    a = np.linspace(0,math.tau,65)
    xy = np.column_stack([np.cos(a),np.sin(a)])
    edge = xy*(span/2/np.max(abs(xy),axis=1))[:,None]
    rim = xy*(radius+.14)
    t = np.array([0,.23,.65,1])[:,None,None]
    p = rim+t*(edge-rim)
    P = np.concatenate([p,np.zeros((*p.shape[:2],1))],2)
    shade = np.clip(.36+.47*t+.081*np.sin(9*a[:,None])+ .09*np.cos(27*a[:,None]),.17,.86)
    m.grid(RAIN,P,P[...,:2]/4,shade*[.82,.79,.74],back=True)
    import roots_ay as roots
    g=bays.rng("channel-under-the-rain")
    for cluster in (.43,1.8,3.2,4.29,5.13,5.41):
        for _ in range(g.integers(5,14)):
            at=roots.direction(cluster+g.normal(0,.21))*g.uniform(.55,.89)
            roots._fallen(m,g,at+(0,0,.014),np.array([0,0,1]),g.uniform(.021,.069))
    section = [(radius+.14,0),(radius+.108,.008),(radius+.103,.015),(radius+.066,.013),
               (radius+.058,.005),(radius+.019,.014),(radius,.001),(radius,-.052),(radius,-.21)]
    m.lathe(WORN,(0,0,0),section,n=64,col=[.5,.76,.93,.85,.34,.88,.72,.44,.16])
    m.poly(DARK,[(*q,-.21) for q in radius*xy[:-1]],col=.12)
    for i in range(32):
        x,y = xy[i*2]
        craft.pin(m,(x*radius,y*radius,-.21),(x*radius,y*radius,-.01),
                  .016,W.BRONZE,"worn",sides=6)
    for x in np.linspace(-.87*radius,.87*radius,9):
        d = math.sqrt(radius**2-x**2)
        craft.member(m,(x,-d,-.112),(x,d,-.112),.032,.065,W.BRONZE,"bar",arris=.004)
    m.solid((0,0,-.26),(span,span,.5))
    return m


def _bed_lotus(mesh):
    """Cut each ribbon along the actual flag shoulders, leaving the sump whole."""
    import shapely as sh
    flags = [sh.box(-1.49,-1.49,1.49,1.49)]
    for x in (-3,0,3):
        for y in (-3,0,3):
            if x == y == 0:
                continue
            for row in range(4):
                v = y-1.5+row*.75
                cuts = [-1.5,-1.155,-.39,.39,1.155,1.5]
                if row%2:
                    cuts = [-1.5,-1.155,-.75,0,.75,1.155,1.5]
                flags.extend(sh.box(x+a+.005,v+.005,x+b-.005,v+.745)
                             for a,b in zip(cuts,cuts[1:]))
    tree = sh.STRtree(flags)
    out = Mesh()
    for mat,(xyz,uv,col,_) in mesh.merged().items():
        planes = sh.polygons(xyz[...,:2])
        source, tile = tree.query(planes, predicate="intersects")
        clipped = sh.intersection(planes[source],tree.geometries[tile])
        tris, index = sh.get_parts(sh.constrained_delaunay_triangles(clipped),return_index=True)
        xy = sh.get_coordinates(sh.orient_polygons(tris)).reshape(-1,4,2)[:,:3]
        which = source[index]
        # Carry the chase marks and changes of colour across new cut points.
        corners = xyz[which,:,:2]
        weights = np.linalg.solve(np.swapaxes(corners[:,1:]-corners[:,:1],1,2),
                                  np.swapaxes(xy-corners[:,:1],1,2)).transpose(0,2,1)
        blend = np.concatenate([1-weights.sum(axis=2,keepdims=True),weights],axis=2)
        out.tris(mat,blend@xyz[which],blend@uv[which],blend@col[which])
    return out


def inlay(outer=3.55, inner=.59, petals=8, quarter=None):
    """Dark stone leaf outlines with narrow, burnished edging set into the flags."""
    m = Mesh()
    wet = quarter is not None
    g = bays.rng(f"court-joints-{quarter}")
    t = np.linspace(0.,1.,37 if wet else 24)
    r = inner+(outer-inner)*t
    indices = np.arange(petals) if not wet else np.arange(2)+2*quarter
    for a in indices*math.tau/petals:
        for sign in (-1,1):
            u = a+sign*.88*math.pi/petals*np.sin(t*math.pi)
            xy = np.stack([r*np.cos(u),r*np.sin(u)],1)
            normal = unit(np.gradient(xy,axis=0)[:,::-1]*[1,-1])
            w = .011+.071*np.sin(t*math.pi)**.68
            # Six faces from one worn shoulder to the other, flush at each side.
            s = np.array([-1,-.91,-.73,0,.73,.91,1])[:,None]
            z = np.array([0,.009,.008,.011,.008,.009,0])[:,None]+(.001 if sign>0 else 0)
            P = np.concatenate([xy+normal*(s*w)[...,None],np.broadcast_to(z,(len(s),len(t)))[...,None]],2)
            tone=.53
            if wet:
                # The metal and dark stone lie in one plane just clear of the
                # ground. Interrupt the edge only where the stone has spalled.
                wear=g.random(P.shape[:2])**11
                P[:,:,2]=.0014+.00035*sign-.0005*wear
                P[:,:,:2]-=normal*.003*(wear*s)[...,None]
                tone=(.22-.17*wear)*(.9+.13*np.cos(14*r+a))
            for j,k in ((0,1),(1,2),(2,4),(4,5),(5,6)):
                Q = P[j:k+1]
                if j in (1,4):
                    uv = np.stack(np.meshgrid(r,SILVER.v("bar",[.01,.99])),2)
                    m.grid(SILVER.mat,Q,uv,1.-.8*wear[j:k+1] if wet else .62,back=True)
                else:
                    m.grid(RAIN if wet and j!=2 else WORN,Q,Q[...,:2]/3.2,tone[j:k+1] if wet else tone,back=True)
    if wet and quarter:
        return _bed_lotus(m)
    ring_start = len(m.parts.get(WORN, ()))
    m.lathe(WORN,(0,0,0),[(outer+.062,0),(outer+.05,.005),(outer-.03,.005),
                           (outer-.04,0)],n=128,col=[.43,.68,.64,.43])
    if wet:
        for pos,*_ in m.parts[WORN][ring_start:]:
            pos[...,2] = .00065
        return _bed_lotus(m)
    return m


def order():
    """A fluted shaft cinched below the recurved petal returns."""
    m=B.shaft(6.,.422)
    for xyz,_,c,_ in m.parts[WHITE]:
        a=np.arctan2(xyz[...,1],xyz[...,0])
        c*=1-.34*(.5-.5*np.cos(12*a))[...,None]**3
    m.lathe(TRIM,(0,0,4.07),[(.32,-.103),(.39,-.097),(.435,-.077),
         (.436,-.046),(.415,-.034),(.406,-.028),(.406,.027),(.44,.037),
         (.446,.052),(.438,.078),(.397,.09),(.354,.09)],n=48,
         col=[.33,.69,1.,.95,.46,.69,.84,.73,1.,.99,.68,.44])
    # Capillary rise at the foot and narrower runnels from the petal collar.
    for mat in (WHITE,TRIM):
        for xyz,uv,c,_ in m.parts.get(mat,()):
            angle=np.arctan2(xyz[...,1],xyz[...,0])
            z=xyz[...,2]
            runs=.5+.27*np.cos(11*angle+.24*z)+.23*np.cos(6*angle-.76*z)
            stain=np.exp(-z*1.54)+.75*runs**2*np.exp(-abs(z-4.6)*.76)
            c*=1.-np.clip(stain,0.,1.)[...,None]*[.58,.47,.69]
    return m

def sheaf():
    """Narrow leaves under the great petals. Each starts inside the neck ring."""
    m=Mesh()
    for j in range(14):
        a=math.tau*(j+.5)/14
        u=np.array([math.cos(a),math.sin(a),0])
        v=np.array([-u[1],u[0],0])
        t=np.linspace(0.,1.,12)
        length=.79 if j%2 else .66
        r=.371+.139*t+.074*t**3+.043*np.sin(t*math.pi)-.123*t**7
        centre=r[:,None]*u+(4.063+length*t[:,None])*[0,0,1]
        x=np.array([-1,-.88,-.73,-.38,0,.38,.73,.88,1])
        relief=np.array([-.052,.009,.015,.002,.043,.002,.015,.009,-.052])
        span=.034+.089*np.sin(t*math.pi*.74)-.088*t**5
        P=centre[:,None]+span[:,None,None]*(x[:,None]*v+relief[:,None]*u*7.)
        col=np.array([.36,.94,1.03,.55,.87,.55,1.03,.94,.36])
        uv=np.stack(np.meshgrid(x*.03+j*.19,t*.21),2)
        m.grid(WHITE,P,uv,col[None,:]*(.61+.36*t[:,None]),True)
    return m


def polished(seed):
    """The same bearings as the choir flags, with a rain-slick middle course."""
    m=W.choir_paving(seed)
    m.parts[RAIN]=m.parts.pop(FLOOD)+m.parts.pop(W.PAVE)
    return m


def sill(seed, length=1.85, height=.135):
    """The continuous marble bed which keeps the silver sockets above runoff."""
    from processional_ay import _pitted
    from stock import slab
    m=Mesh()
    g=bays.rng(f"raised rank {seed}")
    a=length*.5
    slab(m,WHITE,-a+.002,-.542,a-.002,.542,-.015,height,.015,.74)
    m.solid((0,0,height/2),(length-.004,1.11,height))
    # A dark throat under the projecting thumb mould. Half the exposed
    # thickness turns out towards the drain before returning to the bed.
    y,z=np.array([(.53,-.008),(.565,.012),(.56,.031),(.544,.045),
                  (.557,.067),(.576,.079),(.579,.102),(.57,.119),(.525,height)]).T
    for sign in (-1,1):
        t=np.linspace(-a+.004,a-.004,21)
        loss=g.random((len(z),len(t)))**6
        loss[[0,-1]]=0
        X=np.broadcast_to(t*sign,loss.shape)
        P=np.stack([X,sign*(y[:,None]-.021*loss),z[:,None]-.012*loss],2)
        tone=np.array([.28,.58,.64,.27,.32,.79,.95,.71,.82])[:,None]
        c=(tone*(1-.51*loss))[...,None]*[1.,.93,.76]
        _pitted(m,FLOOD,P[:,::-1],P[:,::-1,::2]/4,c[:,::-1],g,22,.009,True)
        for end in (0,-1):
            m.poly(WHITE,P[:,end] if end else P[::-1,end],col=.58)
    return m


def tracery(outer=3.55):
    """Two tendrils climb out of one floor petal and meet the ring.
    The metal is interrupted at the joints in precisely the way the petals are.
    Repeat this eighth of the design about the sump.
    """
    m=Mesh()
    t=np.linspace(0.,1.,38)
    for side in (-1,1):
        # The loop crosses one shoulder, leaving the other in the parent lead.
        start=1.68
        r=start+(outer-start)*t
        phi=.88*math.pi/8*np.sin((r-.59)/(outer-.59)*math.pi)
        a=side*(phi+.19*np.sin(t*math.pi)*np.cos(2.72*t))
        xy=np.stack([r*np.cos(a),r*np.sin(a)],1)
        normal=unit(np.gradient(xy,axis=0)[:,::-1]*[1,-1])
        width=.009+.028*np.sin(math.pi*t)**.74
        profile=np.array([-1.,-.69,0.,.69,1.])[:,None]
        xy=xy+normal*(profile*width)[...,None]
        z=np.full((*xy.shape[:2],1),.00204+side*.00011)
        P=np.concatenate([xy,z],axis=2)
        for j,k in ((0,1),(1,3),(3,4)):
            Q=P[j:k+1]
            if j==1:
                m.grid(WORN,Q,Q[...,:2]/3.2,.22,back=True)
            else:
                uv=np.stack(np.meshgrid(r,SILVER.v("bar",[.01,.99])),2)
                m.grid(SILVER.mat,Q,uv,.86,back=True)
    return m


def sprig(index):
    # The floor joints are rectilinear. Rotate the design before clipping.
    m=Mesh()
    for i in range(2):
        m.add(tracery(),yaw=(2*index+i)*math.pi/4)
    return _bed_lotus(m)


def lined_arch():
    """A smooth bone arch with the marks of the silver workshop in its reveal."""
    m=bays.wall('door',segments=24)
    p=bays.bone(1.62,2.95,n=24)
    p=np.vstack((p[1:],p[0]))
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    normal=unit(np.gradient(p,axis=0)[:,::-1]*[-1,1])
    # The curved inner arris is burnished by the loads passing through.
    section=np.array([(.07,-.009,.44),(.066,.022,.73),(.043,.036,.95),
                      (.029,.034,.88),(.022,.012,.54),(-.006,.008,.43),
                      (-.026,.022,.82),(-.047,.026,.98),(-.053,.008,.64),
                      (-.066,.004,.33),(-.078,.017,.59),(-.093,.017,.78),
                      (-.107,.004,.38),(-.123,.002,.32),(-.136,.009,.66)])
    for far in (False,True):
        y,d,shade=section.T
        if far:
            y=-bays.T-y
        xz=p[None]+d[:,None,None]*normal
        P=np.stack([xz[...,0],np.broadcast_to(y[:,None],xz.shape[:2]),xz[...,1]],2)
        hue=(.48+.52*np.clip(P[...,2],0,1))*shade[:,None]
        run=np.r_[0,np.cumsum(np.hypot(np.diff(y),np.diff(d)))]
        # Moving along the arch at the right foot goes up. Reversing
        # depth at the far end also reverses the winding.
        m.grid(WHITE,P,np.stack(np.meshgrid(length/4,run/4),2),hue,back=not far)
    for i in range(0,len(length)-1,2):
        pairs=p[i:i+3]+normal[i:i+3]*.005
        P=np.stack([np.column_stack((pairs[:,0],np.full(3,v),pairs[:,1])) for v in (-.136,-.364)])
        uv=np.stack(np.meshgrid(length[i:i+3]/4,bays.band("knots")),2)
        m.grid(TRIM,P,uv,.70,back=True)
    return m


def undercut(radius=4.):
    """Fluted drip under the spring. Three round mouldings die into the conge."""
    m=Mesh()
    a=np.linspace(0.,math.tau,193)
    r,z,tone=np.array([(.024,-.012,.48),(.033,-.076,.57),(.007,-.108,.32),
                 (-.018,-.116,.38),(-.027,-.177,.73),(-.057,-.213,1.),
                 (-.092,-.235,.82),(-.14,-.234,.39),(-.14,-.275,.74),
                 (-.164,-.302,.88),(-.187,-.314,.64),(-.22,-.31,.31)]).T
    v=.5+.5*np.cos(48*a)
    edge=np.exp(-np.square((z+.181)/.063))
    damp=np.clip(.31+.24*np.cos(7*a)+.28*np.sin(17*a)+.16*np.sin(34*a),0,1)
    radial=radius+r[:,None]+.022*v*edge[:,None]
    P=np.stack([radial*np.cos(a),radial*np.sin(a),z[:,None]-.006*damp],2)
    c=tone[:,None,None]*(1-damp[:,None]*[.78,.68,.91])*(.71+.29*v[:,None])
    uv=np.stack(np.meshgrid(a*radius/4,np.r_[0,np.cumsum(np.hypot(np.diff(r),np.diff(z)))]/4),2)
    m.grid(FLOOD,P,uv,c,back=True)
    return m
