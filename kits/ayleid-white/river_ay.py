"""The cooks on the old road. Coordinates in metres from the foot of the eating table."""
import math
import numpy as np

import bays
from lite import craft, wares, works
from lite.mesh import Mesh
from stock import BRICK, BRONZE, F, SILT, TRIM, W, PAVE, WHITE, WORN, slab
import works_ay


def _calyx(m, x, z, root, lip, height, n, colour):
    """Each rib of the salvaged bell opens into a curled leaf under its rim."""
    for i in range(n):
        a = math.tau*i/n
        fan = []
        for h, r, bulge, width in ((0,root-.015,0,.18),(.36,root,.05,.76),
                                   (.70,lip-.072,.11,.95),(.92,lip-.034,.071,.61),
                                   (1,lip-.02,0,.16)):
            t = a+np.array([-.97, .06, 1])*width*math.pi/n
            radius = r+np.array([0,bulge,0])
            fan.append(np.stack([x+radius*np.cos(t), radius*np.sin(t),
                                 np.full(3,z+height*h)], -1))
        v = np.linspace(*bays.band("plain"),5)
        u = i*.125+np.array([0,.026,.054])
        uv = np.stack(np.broadcast_arrays(u,v[:,None]), -1)
        for j in range(2):
            m.grid(TRIM,np.array(fan)[:,j:j+2],uv[:,j:j+2],
                   colour*np.tile([.68,1.13,.72],(5,1))[:,j:j+2])


def _till(m, half, colour):
    """Two shallow drawers carried on the shelf. The weighing stone faces +y."""
    for side in (-1,1):
        x = side*(half-.023)
        for i in (-1,1):
            craft.member(m,(x,.126*i,.206),(x,.126*i,.607),.246,.046,W,"board1",
                         up=(1,0,0),seed=i+7,col=colour*.83)
        # Twin knees seat in the flutes and bear under the two shelf boards.
        # The cross strap turns up over both edges within the exposed end.
        seat = side*(half+.052)
        for hand in (-1,1):
            y = hand*.135
            craft.bent(m,[(side*(half+.208),y,.361),(side*(half+.176),y,.196),
                          (side*(half+.14),y,.139),(side*(half+.025),y,.139)],
                       .044,.020,BRONZE,"strap",up=(1,0,0),col=.68)
            craft.pin(m,(side*(half+.216),y,.318),(side*(half+.189),y,.318),
                      .009,BRONZE,"worn",heads=(False,True))
        craft.bent(m,[(seat,y,z) for y,z in ((-.271,.214),(-.271,.171),
                   (-.251,.1555),(.251,.1555),(.271,.171),(.271,.214))],
                   .055,.014,BRONZE,"strap",up=(0,1,0),col=.77)
        craft.pin(m,(seat,-.278,.193),(seat,.278,.193),.009,BRONZE,"worn")
    craft.member(m,(-half,0,.624),(half,0,.624),.51,.05,W,"board0",col=colour)
    for z in (.221,.406):
        craft.member(m,(-half+.034,0,z),(half-.034,0,z),.473,.022,W,
                     "board1",seed=3,col=.58)
    for j,z in enumerate((.312,.501)):
        for y in (-.241,.253):
            craft.member(m,(-half+.044,y,z),(half-.044,y,z),.041,.18,W,
                         f"board{j}",seed=j,col=colour*(1-.16*j))
        for side in (-1,1):
            x = side*(half-.11)
            craft.member(m,(x,.278,z-.089),(x,.278,z+.089),.052,.015,BRONZE,
                         "strap",end="bar",up=(0,1,0),col=.79)
            for dz in (-.058,.058):
                craft.pin(m,(x,.26,z+dz),(x,.29,z+dz),.008,BRONZE,"worn")
        craft.turned(m,(0,.27,z),(0,1,0),[(0,.071),(.012,.067),(.02,.031),
                      (.044,.021),(.056,.041),(.068,.036)],BRONZE,"plate",12)
        craft.bent(m,[(x,y,z+dz) for x,y,dz in
                      ((-.023,.308,.008),(-.056,.322,-.009),(-.054,.348,-.047),
                       (0,.353,-.068),(.054,.348,-.047),(.056,.322,-.009),(.023,.308,.008))],
                   .016,.017,BRONZE,"worn",up=(0,0,1))


def _fire_course(m, radius, colour, g):
    """Bed both courses into a dark continuous core. Canted lips face the coals."""
    m.lathe(BRICK,(0,0,0),[(radius+.032,-.03),(radius+.032,.216),
            (radius-.051,.216),(radius-.051,.12)],32,col=.26,smooth=False)
    for j in range(2):
        for i in range(14):
            a = (i+.5*j)*math.tau/14
            r = radius+g.uniform(.063,.093)
            z = .104+.137*j+g.uniform(-.008,.009)
            low = -.03 if j==0 else .103
            inside = radius-.096
            # Each paired bevel retreats at the joint as well as at the lip.
            profile = [(inside+.015,low),(r-.02,low),(r,low+.015),
                       (r,z-.022),(r-.025,z),(inside+.022,z-.006),
                       (inside,z-.032),(inside+.005,low+.013)]
            material = BRICK if (i+2*j)%4 else WHITE
            side = np.array([(d*math.cos(t),d*math.sin(t),h)
                             for d,h in profile
                             for t in (a-.218,a+.218)]).reshape(-1,2,3)
            c = colour*g.uniform(.69,1.)
            for k,tint in enumerate((.5,.71,1.,1.14,.86,.57,.39,.35)):
                u,v = side[k-1]
                p,q = side[k]
                m.quad(material,u,v,q,p,None,c*tint)
            for pts in (side[:,0],side[::-1,1]):
                for k in range(1,len(pts)-1):
                    tri = pts[[0,k,k+1]]
                    uv = np.column_stack([np.linalg.norm(tri[:,:2],axis=1),tri[:,2]])/4
                    m.tris(material,tri,uv,c*.58)


def _runner(m, centre, width, depth, height, drop, dye=1, seat_span=None):
    """Both free ends follow the eased stone, with a border and knotted warp.
    Use the six facets of the hollow bench for its bearing, flat for a slab."""
    from stock import CLOTH
    x = np.linspace(centre-width/2,centre+width/2,25)
    top = np.full_like(x,height)
    if seat_span:
        cuts = np.linspace(-seat_span/2,seat_span/2,7)
        x = np.unique(np.r_[x,cuts[(cuts>x[0]) & (cuts<x[-1])]])
        top = height-np.interp(x,cuts,.022*np.sin(np.linspace(0,math.pi,7))**2)
    u = (x-centre)/width
    for side in (-1,1):
        wave = .024*np.sin(28*u+side)+.017*np.cos(13*u+.4)
        rows = []
        for dist,dz in ((0,.003),(depth/2-.027,.003),(depth/2-.008,-.006),
                        (depth/2+.006,-.019),(depth/2+.008,-.035)):
            rows.append(np.stack([x,np.full_like(x,side*dist),top+dz],1))
        for t in np.linspace(.08,1,9):
            sway = .046+wave+.012*np.sin(17*u+t*5)
            y = depth/2+.008+t*sway
            z = top-.035-t*(drop-.035)+t*t*(wave*.6+.027*u*side)
            rows.append(np.stack([x+.034*t*side,y*side,z],1))
        points = np.array(rows)
        v = np.interp(np.arange(len(rows)),[0,1,4,12],[.02,.37,.43,.818])
        uv = np.stack(np.meshgrid(x/4+.36,(dye+v)/4),2)
        tint = 1.+np.linspace(0,1,len(rows))[:,None]*(wave*6-.14)
        m.grid(CLOTH,points,uv,tint,flip=side<0)
        for j,p in enumerate(points[-1,1:-1:2]):
            craft.rope(m,[p,p+[.002,side*.002,-.014],
                          p+[.005*math.sin(j),side*.008,-.043-.01*math.cos(j*9)]],
                       .004,F,sides=3,tail=False,col=.84)


def boiler(radius=.227, hook=.84, colour=.47):
    """Riveted cauldron with a captive bail. Hook saddle at (0,0,hook)."""
    m = Mesh()
    profile = [(0,.49),(.04,.72),(.14,.88),(.33,.97),(.52,1),
               (.79,.96),(.88,.91),(.94,.96),(1,.95),(1,.87),
               (.92,.86),(.74,.9),(.49,.93),(.26,.86),(.12,.61)]
    floor = hook-2.07*radius
    craft.turned(m,(0,0,floor),(0,0,1),np.asarray(profile)*radius,BRONZE,
                 "plate",24,col=colour)
    m.shade(lambda p,n:.22+.72*np.clip((p[:,2]-floor)/radius,0,1))
    for h,r in ((.67,.99),(.914,.939)):
        craft.turned(m,(0,0,floor+h*radius),(0,0,1),
                     [(0,r*radius-.008),(.009,r*radius+.005),(.016,r*radius-.009)],
                     BRONZE,"worn",24,col=.69,cap=False)
    pivot = floor+.78*radius
    for hand in (-1,1):
        craft.turned(m,(.92*radius*hand,0,pivot),(hand,0,0),
                     [(0,.05),(.016,.05),(.028,.021),(.05,.019),(.052,.032),(.063,.027)],
                     BRONZE,"worn",10,col=.7)
    # Turn the bow across the hook to catch in its throat.
    bow = [((radius+.028)*math.cos(a),0,pivot+(hook+.012-pivot)*math.sin(a))
           for a in np.linspace(0,math.pi,21)]
    craft.bent(m,bow,.024,.025,BRONZE,"bar",up=(1,0,0),col=.56)
    return m


def fire_irons(span=2.24, high=1.206):
    """Fix two rails to the coping. Keep the middle open for the rear tripod leg."""
    m = Mesh()
    for hand in (-1,1):
        x = hand*.31*span
        z = high-.076
        for dx in (-.17,.17):
            craft.turned(m,(x+dx,-.25,z),(0,-1,0),
                         [(0,.048),(.039,.046),(.057,.026),(.134,.021)],
                         BRONZE,"plate",10,col=.82)
        craft.turned(m,(x-.23,-.37,z),(1,0,0),
                     [(0,.03),(.025,.034),(.04,.021),(.42,.021),(.435,.034),(.46,.03)],
                     BRONZE,"bar",10,col=.61)
        for i in (-1,1):
            u = x+.087*i
            end = z-(.49+.108*i+.038*hand)
            craft.bent(m,[(u,-.337,z-.04),(u,-.337,z+.012),(u,-.358,z+.034),
                          (u,-.391,z+.029),(u,-.403,z+.002),(u,-.406,end)],
                       .021,.019,BRONZE,"bar",up=(0,1,0),col=.52)
            craft.turned(m,(u,-.406,z-.082),(0,0,-1),
                         [(0,.019),(.025,.024),(.13,.019),(.145,.026),(.162,.019)],
                         W,"beam1",8,col=.82)
            if hand<0:
                # Rake and two-pronged fork. Both flare at their forged ends.
                for k in ((-1,1) if i<0 else (-2,-1,0,1,2)):
                    craft.bent(m,[(u,-.406,end+.012),(u+.028*k,-.414,end-.046),
                                  (u+.031*k,-.464,end-.083)],
                               .018,.022,BRONZE,"worn",up=(1,0,0),taper=.44,col=.62)
            else:
                # Cupped ladle and broad shallow skimmer, mouths towards the fire.
                r = .074+.019*i
                craft.turned(m,(u,-.406,end-r*.65),(0,-1,0),
                             np.array([(0,.31),(.09,.68),(.26,.93),(.44,1),
                                       (.46,.88),(.3,.79),(.13,.4)])*[r*(1-.51*i),r],
                             BRONZE,"plate",14,col=.78)
    return m


def sweepings(seed=1, size=1., burnt=False):
    """A small pocket of mud with spalled chips, leaves or spent charcoal."""
    from arches_ay import _wash
    from processional_ay import _chips
    from roots_ay import _fallen
    m,g = Mesh(),bays.rng(f"yard pocket {seed}")
    for j in range(5):
        a,b = g.normal(0.,(.23,.09))
        _wash(m,g,a,b,g.uniform(.09,.31),g.uniform(.064,.19),3)
    for i in range(18):
        r = g.uniform(.017,.064)
        p = np.array([*g.normal(0.,(.31,.115)),-.006])
        _chips(m,g,p,(r,.64*r,.027),g.uniform(.44,.97),4)
        if not burnt:
            _fallen(m,g,p+[r*.48,0.,.012],np.array([0.,0.,1.]),g.uniform(.037,.094))
    return Mesh().add(m,scale=(size,size,.84),tint=.26 if burnt else .86)


def drying_rail(span=2.76, high=1.85, seed=3):
    """Two wiping cloths folded over a rail on the outside of the shade.
    Local x joins post centres. The post axes pass through y=0."""
    from stock import CLOTH
    m = Mesh()
    y = -.185
    for sign in (-1,1):
        x = sign*(span/2+.012)
        craft.member(m,(x,.044,high-.052),(x,y-.07,high-.052),.057,.061,
                     W,"beam0",seed=seed+sign)
        craft.bent(m,[(x,0,high-.26),(x,y+.075,high-.072),(x,y,high-.049)],
                   .037,.043,W,"beam1",up=(0,1,0))
        craft.bind(m,(x,0,high-.073),(0,0,1),.068,4,F)
        craft.crossing(m,(x,y,high-.02),(1,0,0),(0,1,0),(0,0,1),.026,.034,F)
    craft.turned(m,(-span/2-.11,y,high),(1,0,0),[(0,.029),(span+.22,.029)],
                 W,"beam1",10)
    for i,(dx,width,fall) in enumerate(((-.29,.21*span,.63),(.025,.293*span,.79))):
        u = np.linspace(-.5,.5,25)
        x = dx*span+width*u
        rows = []
        for side in (-1,1):
            depth = fall if side<0 else fall*.59
            for t in np.linspace(1,.04,10):
                fold = .051+.028*np.sin(24*u+seed+t)+.018*np.sin(38*u+2*i)
                rows.append(np.stack([x+.049*t*side,y+side*(.03+fold*t**.61),
                                  high-depth*t+t*t*(.064*u+.017*np.cos(17*u+i))],1))
            if side==-1:
                for a in np.linspace(math.pi,0,7):
                    rows.append(np.stack([x,x*0+y+.03*math.cos(a),x*0+high+.03*math.sin(a)],1))
            else:
                rows[-10:] = rows[-10:][::-1]
        v = np.interp(np.arange(len(rows)),[0,10,16,26],[.81,.055,.015,.65])
        uv = np.stack(np.meshgrid(x/4+.47,(i+v)/4),2)
        m.grid(CLOTH,np.array(rows),uv,np.tile(.89+.18*np.sin(24*u+seed),(len(rows),1)))
        for j in (1,-2):
            for hand in (-1,1):
                craft.member(m,(x[j],y+.019*hand,high+.091),
                             (x[j]-.014,y+.035*hand,high-.046),.024,.014,
                             W,"board0",up=(0,1,0),arris=.002)
            craft.pin(m,(x[j],y-.036,high+.061),(x[j],y+.036,high+.061),
                      .009,BRONZE,"bar")
    return m


def knees(w=3.60,d=2.76,high=2.88,fall=.35):
    """Socket the canopy uprights in salvaged capitals and brace both rails."""
    m = Mesh()
    for sx in (-1,1):
        # The west side screens the late sun. Cut the east fringe short by the smoke.
        q = sx*(w/2-.074)
        a,b = -d/2+.25,d/2-.25
        z = high-.12-.25*fall/d
        low = 2.11+.09*sx
        m.add(wares.mat([(q,a,high-fall-.12+.25*fall/d),(q,b,z),
                         (q+.055*sx,b-.034,low+.095),(q+.033*sx,a+.02,low)],
                        F,sag=.04,fringe=.093,out=(sx,0,0),seed=11+sx))
        for sy in (-1,1):
            x,y = sx*w/2,sy*d/2
            h = high-(fall if sy<0 else 0)
            foot=(x+.024*sx,y+.024*sy,0)
            bays.spun(m,foot,[(.145,-.035,"plain"),(.142,.072,"plain"),
                      (.112,.105,"mould"),(.097,.21,"flutes"),(.115,.25,"knots"),
                      (.11,.28,"mould"),(.038,.28,"plain")],12,col=.78)
            craft.turned(m,(*foot[:2],.267),(0,0,1),
                         [(0,.081),(.039,.066),(.062,.069)],BRONZE,"strap",10,col=.73)
            for axis,end in enumerate(((x-.57*sx,y-.104*sy,h),
                                       (x-.104*sx,y-.58*sy,h-.12-.58*sy*fall/d))):
                start = np.array([x,y,h-.49-.09*axis])
                works.pole(m,start,end,.041,W,col=.85,seed=axis+4)
                craft.bind(m,start*.2+np.array(end)*.8,end-start,.04,3,F,.01)
            craft.bind(m,(x,y,h-.51),(0,0,1),.073,5,F,.012)
    return m


def plinth(w=1.24, d=1.14, height=.78, colour=.91):
    """A column base turned upside down. The squared stone takes a full setting."""
    m = Mesh()
    h = height-.15
    bays.spun(m,(0,0,0),[(.39,-.026,"plain"),(.38,.04,"plain"),(.3,.09,"mould"),
        (.29,h-.23,"flutes"),(.32,h-.16,"mould"),(.45,h-.09,"knots"),
        (.46,h-.035,"plain"),(.51,h+.01,"mould")],24,col=colour)
    _calyx(m,0,h-.27,.293,.46,.235,16,colour)
    slab(m,WORN,-w/2,-d/2,w/2,d/2,h,height,.027,colour,under=True)
    _runner(m,-.094,.416,d,height,.43)
    m.solid((0,0,h/2),(.68,.68,h))
    m.solid((0,0,h+.075),(w,d,.15))
    return m


def _counter_lip(m,w,d,colour,g):
    """Vary the outer arris only. Keep the entire goods plane at .93."""
    a,b = w/2+.02,d/2+.02
    corners = np.array([[-a,-b],[a,-b],[a,b],[-a,b]])
    top = corners-.012*np.sign(corners)
    for i,start in enumerate(corners):
        end = corners[(i+1)%4]
        length = np.linalg.norm(end-start)
        n = max(6,round(length/.105))
        u = np.linspace(0,1,n+1)
        u[1:-1] += g.uniform(-.38,.38,n-1)/n
        wear = .002+.009*g.random(n+1)**2
        wear[g.integers(1,n)] = .019
        wear[[0,-1]] = .009
        outer = start+u[:,None]*(end-start)
        inner = top[i]+u[:,None]*(top[(i+1)%4]-top[i])
        edge = outer-(outer-inner)*wear[:,None]*36
        P = np.array([np.c_[outer,np.full(n+1,.866)],
                      np.c_[edge,.919-wear],np.c_[inner,np.full(n+1,.93)]])
        uv = np.stack(np.broadcast_arrays(length*u,P[:,:,2]),-1)/bays.TILE[WORN]
        tone = colour*np.outer([.54,.97,1.08],1-17*wear)
        m.grid(WORN,P,uv,tone)
    m.quad(WORN,*[(*p,.93) for p in top],None,colour)
    m.quad(WORN,*[(*p,.866) for p in corners[::-1]],None,.6*colour)


def weighing(w=2.35, d=.82, colour=.84):
    """A lintel on two capitals. Its recessed lower board stays clear of high water."""
    m,g = Mesh(),bays.rng("weighing stone")
    for x in (-w*.33,w*.33):
        # Scour the projecting foot, keeping the joint to the shaft fixed.
        angle = np.linspace(0,math.tau,19)
        radial = np.stack([np.cos(angle),np.sin(angle)],1)
        loss = g.uniform(.002,.019,19)
        loss[g.integers(18)] = .036
        loss[-1] = loss[0]
        foot = np.array([np.c_[x+r*radial[:,0],r*radial[:,1],z+0*angle]
                         for r,z in ((.29,-.04),(.31-loss*.5,.047-loss*.44),
                                     (.301-loss,.081-loss*.71),(.22,.16))])
        uv = np.stack(np.broadcast_arrays(.30*angle,foot[:,:,2]),-1)/bays.TILE[WORN]
        m.grid(WORN,foot,uv,colour*np.outer([.31,.66,1.08,.91],1-loss*13))
        bays.spun(m,(x,0,0),[(.22,.16,"plain"),(.19,.53,"flutes"),(.26,.59,"plain"),
                  (.32,.66,"knots"),(.33,.73,"mould")],18,col=colour)
        _calyx(m,x,.46,.203,.322,.224,12,colour)
        m.solid((x,0,.36),(.49,.49,.72))
    end = w*.33-.245
    for i in (-1,1):
        craft.member(m,(-end,i*.135,.19),(end,i*.135,.19),.26,.055,W,"board1",seed=i+2)
    _till(m,w*.33-.348,colour)
    slab(m,TRIM,-w/2,-d/2,w/2,d/2,.72,.875,.018,colour,under=True,row=bays.band("script"))
    _counter_lip(m,w,d,colour,g)
    m.solid((0,0,.825),(w,d,.21))
    return m


def cook(radius=.53, height=1.94, colour=.78):
    """Fixed masonry, with a three-pole suspension over the bed of ash."""
    m, g = Mesh(), bays.rng("pot-hook")
    _fire_course(m,radius,colour,g)
    m.poly(SILT,[(radius*math.cos(a),radius*math.sin(a),.13) for a in np.arange(18)*math.tau/18],None,.20)
    m.solid((0,0,.115),(1.19,1.19,.23))
    for n in range(3):
        a=math.tau*n/3+math.pi/2
        foot=np.array([(radius+.23)*math.cos(a),(radius+.23)*math.sin(a),-.13])
        works.pole(m,foot,-.13*foot+[0,0,height+.17],.056,W,seed=n,col=.57)
        axis = -.13*foot+[0,0,height+.17]-foot
        craft.turned(m,foot+.09*axis,axis,[(0,.062),(.025,.069),(.113,.058),
                     (.13,.064),(.152,.061)],BRONZE,"strap",10,col=.55)
    craft.bind(m,(0,0,height-.08),(0,0,1),.099,5,F,.016)
    m.add(boiler(),yaw=math.pi/2)
    craft.chain(m,[(0,0,height-.09),(0,0,1.032)],BRONZE,"bar",link=.135,bar=.015,col=.45)
    craft.bent(m,[(x,0,z+.192) for x,z in ((.012,.813),(.034,.854),(.02,.879),
               (-.015,.88),(-.036,.854),(-.03,.814),(.027,.755),(.044,.701),
               (.032,.664),(-.009,.648),(-.054,.664),(-.066,.71))],
               .024,.03,BRONZE,"bar",up=(1,0,0),taper=.62,col=.64)
    return m


def windbreak(w=2.48, courses=8):
    m = Mesh()
    for j in range(courses):
        n=5+j%2
        edge=np.linspace(-w/2,w/2,n+1)
        if j%2:
            edge[1:-1]=np.linspace(-.4*w,.4*w,5)
        for i,(a,b) in enumerate(zip(edge,edge[1:])):
            slab(m,BRICK,a,-.20,b,.2,j*.137-.04,(j+1)*.137-.04,.008,.72+.05*((j+i)%4))
    h=courses*.137-.04
    slab(m,TRIM,-w/2-.06,-.28,w/2+.06,.28,h,h+.15,.021,.91,True,bays.band("knots"))
    # Darken the inner joints and flare the heel against a kick from the fire.
    m.shade(lambda p,n: 1-.64*np.exp(-((p[:,0]/.69)**2+(p[:,2]/.86)**2))*(p[:,1]<0))
    for side in (-1,1):
        x = side*(w/2-.123)
        for y,depth,z,t,row in ((-.116,.30,-.031,.18,"plain"),
                                (-.094,.266,.17,h-.15,"flutes"),
                                (-.103,.322,h-.16,h+.009,"knots")):
            slab(m,TRIM,x-depth/2,y-depth/2,x+depth/2,y+depth/2,z,t,.014,.76,
                 under=True,row=bays.band(row))
    m.add(fire_irons(w-.24,h+.15))
    m.solid((0,0,h/2+.07),(w,.47,h+.16))
    return m


def court(width=7.60, depth=6.2, colour=.82):
    """Reused road slabs. Stagger the joints below the feet of the table."""
    m, g = Mesh(), bays.rng("river apron")
    for j in range(8):
        ends=np.linspace(-width/2,width/2,8+j%2)
        ends[1:-1]+=g.uniform(-.13,.13,len(ends)-2)
        y=depth*(j/8-.5)
        for i,(a,b) in enumerate(zip(ends,ends[1:])):
            from stock import FLOOD
            mat=FLOOD if (2*i+3*j)%7 in (1,2,4) else PAVE
            slab(m,mat,a,y,b,y+depth/8,-.23,g.uniform(-.012,0),
                 g.uniform(.01,.026),colour*g.uniform(.43,1.06))
    m.solid((0,0,-.115),(width,depth,.23))
    return m


def seat(side=1):
    """Granite seats reused beside the cook fire, blackened below the lip."""
    from stock import FLOOD
    m=works_ay.bench()
    for p,uv,c,n in m.parts[WHITE]:
        x,y,z=p.transpose(2,0,1)
        wear=np.clip(.27+.44*(z>.41)+.23*np.sin(x*8+1.2*y)+.19*np.sin(x*25-10*y),.17,1.)
        c*=wear[...,None]*[1.,.93,.82]
    _runner(m,-.19*side,.65 if side>0 else .86,.46,.445,.22,2 if side>0 else 1,1.6)
    m.parts[FLOOD]=m.parts.pop(WHITE)
    return m


def yard(p,x,y,z,*,prefix="",owner="the family",shade=True):
    """Allow 7.6 by 6.2 m, counter north, dining approach south, hearth east."""
    from sets import CATALOGUE
    def put(key,make,u,v):
        p.put(key,make,x+u,y+v,z)
    z += .045
    put("AyRiverApron",court,.95,.95)
    if shade:
        p.put("AyRiverTowels",drying_rail,x-1.80,y,z,-math.pi/2)
        put("AyRiverKnees",knees,0,0)
        put("AyRiverMat",lambda:works.canopy(3.60,2.76,F,"mat",W,F,high=2.88,seed=9),0,0)
    for i,(u,v,turn,size) in enumerate(((-1.82,-1.4,.45,.96),(-1.97,.49,1.59,.83),
            (1.91,-1.31,1.1,.8),(1.74,.74,1.61,.72),(-.32,-.15,-.98,.69),
            (.87,-1.38,.08,.68),(3.42,.25,.13,1.12),(3.97,.87,1.66,.86),
            (2.54,1.56,-.33,.66))):
        p.put(f"AyYardSweep{i}",lambda i=i,size=size:sweepings(i,size,i>=6),
              x+u,y+v,z,turn)
    put("AyYardFirePit",cook,3.35,.85)
    p.fires.append(dict(id=prefix+"yard-fire",kind="cook",at=[x+3.35,y+.85,z+.14],
                        width=.79,light=True,fixture="AyYardFirePit"))
    put("AyRiverShield",windbreak,3.35,2.02)
    for i in (-1,1):
        p.thing(prefix+("west" if i<0 else "east"),"AySmokeBench"+("W" if i<0 else "E"),lambda i=i:seat(i),
                x+(1.77 if i<0 else 1.93)*i,y,z,i*math.pi/2,role="seat",size=(1.6,.46,.44),
                why="The family share a bench on either side of the old capital.",
                tried="The held seats have timber legs that rot in flood water.",owner=owner)
    for row,make,key,offset,top,size in zip(CATALOGUE["people"]["gideon-frontier"]["rooms"]["yard"]["stations"],
            (plinth,weighing),("AyInvertedCapital","AyRiverCounter"),(0.,3.4),
            ((1.14,1.04,.78),(2.24,.74,.93)),((1.24,1.14,.78),(2.39,.86,.93)),strict=True):
        name=prefix+row["id"]
        p.thing(name,key,make,x,y+offset,z,math.pi if offset else 0.,top=top,size=size,owner=owner,
                why=row["why"],tried="The held tables lack the carved stones of the ruined causeway.")
        p.goods(name,row["items"],row["why"],row["goods"],"some",owner)
    for side,word in (("left","tall jar"),("right","tied sack")):
        p.held(prefix+side,word,"store",{"at":prefix+"weighing","side":side,"gap":.14},
               "Creek water and a sack of chips from the road, for washing salvage.",owner=owner,must=True)
    p.held(prefix+"fuel","short firewood","store",
           {"at":prefix+"east","side":"back","gap":.08,"slide":1.},
           "A day's dry oak sheltered by the outer seat, beside the fire.",owner=owner)
    p.free.append(dict(id=prefix+"stair",at="zone:yard",wall="e",why="Keep the side open where the stair to the old road passes the fire."))
    return p
