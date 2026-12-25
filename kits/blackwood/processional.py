"""Two pitched stone flights around a measured, mitred landing.

Positive local Y climbs. Distances are metres. The abutments are backed
by the existing earthwork and their relieving arches retain a solid web.
"""
from math import atan2,cos,sin,pi,hypot,ceil,tan
import numpy as np
from fabric import around

CENTRE=2.265
BAY=1.8
RISE=.795
FLARE=.445

def tread(f,phase):
    # Alternating bond and a projecting bullnose keep every riser legible
    # through the far mesh. The top bearing surface is the collision datum.
    f.hit(0,0,-.301,4.82,.364,.602)
    B=f.box
    # Carry the core to 11 mm below the crown. Alternating lip joints
    # otherwise sight through the full run into the next riser.
    B('oldstone',0,.005,-.61325,4.81,.358,1.2045)
    # Recessed bed under the lip. Dress the exposed joint returns only.
    for j in range(6):
        x=(j-2.5)*.802
        f.slab('basalt',[(x-.401,-.166),(x+.401,-.166),(x+.401,-.068),
                         (x+.395,-.054),(x-.394,-.054),(x-.401,-.066)],-.143,.082)
    widths=[.805]*6 if not phase else [.4025]+[.805]*5+[.4025]
    x=-2.415
    for j,w in enumerate(widths):
        x+=w/2
        B('worn' if (j+phase)%4==1 else 'patina',x,.017,-.046,w-.004,.331,.092,.009)
        B('freestone',x,-.158,-.031,w-.003,.092,.062,.008)
        x+=w/2

def cheek(f,splay=0):
    # Each section carries five pitches. The bearing stones run continuously
    # over the stepped support, including through both splayed returns.
    slope=RISE/BAY
    x0=splay*FLARE
    # Hull centres stay on the retaining line instead of shearing Havok boxes.
    for j in range(5 if splay else 1):
        count=5 if splay else 1
        u=(j+.5)/count
        h=RISE*u+.757
        f.hit(x0*(1-u),BAY*u,(h-8.93)/2,.489,BAY/count,h+8.93)
    axes=np.array([[1.,-x0/BAY,0.],[0.,1.,0.],[0.,slope,1.]])
    with f.at(x0,0,0,axes=axes):
        B=f.box
        # The coping rake is real. The wall web beneath is laid in level
        # courses. Three courses rise per repeat and half the texture width
        # fits a bay. Adjacent bays keep the same joint phase on both hands.
        start=len(f.faces['oldstone'])
        B('oldstone',0,.9,-4.46,.483,1.807,9.812,.011)
        web=f.faces['oldstone']
        for k in range(start,len(web)):
            p,chart,shift=web[k]
            if np.ptp(chart[:,1])<1 or np.ptp(chart[:,2])<1:continue
            side=1 if chart[:,0].mean()>0 else -1
            chart[:,2]=(chart[:,2]+chart[:,1]*slope)/RISE
            chart[:,1]*=2/BAY
            web[k]=(p,chart,(0,.011))
        B('ashlar',0,.9,.39,.5,1.798,.471,.01)
        for i in range(3):
            B('basalt',0,.3+.6*i,.614,.531,.601,.059,.008)
            B('patina',0,.3+.6*i,.112,.546,.601,.15,.01)
            B('patina',0,.3+.6*i,.69,.597,.597,.137,.012)
            B('freestone',0,.3+.6*i,.782,.633,.596,.079,.011)

def relieving(f):
    # Bed the voussoirs against an unbroken stone web. Two courses project
    # from it to form a shadowed recess rather than a traversable tunnel.
    B=f.box
    f.arch('patina',0,-.062,1.538,1.296,.231,.227,13,1.056)
    f.arch('freestone',0,-.087,1.538,1.534,.068,.194,15,1.287,False)
    # Recess a damp, horizontally coursed tympanum behind the ring.
    # Follow its actual elliptical intrados. The side facing the street
    # is 45 mm proud of the core, behind the springing and its shoulders.
    web=[(-1.302,-.14),(1.302,-.14)]
    web.extend((1.302*cos(t),1.538+1.062*sin(t)) for t in np.linspace(0,pi,14))
    f.slab('splash',web,-.009,.082)
    B('basalt',0,-.089,.158,2.622,.232,.583,.021)
    B('worn',0,-.114,.487,2.668,.273,.122,.013)
    B('patina',0,-.104,.573,2.634,.248,.071,.007)
    f.hit(0,-.097,.226,2.625,.255,.789)
    for s in (-1,1):
        B('oldstone',1.432*s,-.037,.665,.341,.259,1.783,.014)
        B('patina',1.432*s,-.083,1.47,.437,.297,.193,.012)
        B('basalt',1.432*s,-.051,.192,.452,.356,.561,.018)
        B('patina',1.432*s,-.092,.511,.454,.343,.114,.012)
        f.hit(1.432*s,-.07,.692,.352,.282,1.865)

def beacon(f):
    f.hit(0,0,.039,.756,.756,.438)
    B=f.box
    f.hit(0,0,.698,.672,.672,1.697)
    for m,w,h,z in [('basalt',.756,.318,-.011),('patina',.701,.119,.19),
                    ('ashlar',.606,.714,.557),('basalt',.68,.092,.918),
                    ('patina',.767,.117,1.003),('freestone',.692,.082,1.088)]:
        if f.lean:m='patina'                                  # the pedestal is of one stone: one draw
        B(m,0,0,z,w,w,h,.015)
    from light_stock import four_light
    four_light(f)

def threshold(f):
    f.hit(0,0,-.316,5.459,1.17,.632)
    bed,rib=('patina','patina') if f.lean else ('oldstone','freestone')          # a lean one is all of one stone: one draw
    f.box(bed,0,0,-.346,5.459,1.17,.572)
    for j in range(8):
        x=(j-3.5)*.682
        f.box('patina',x,0,-.038,.679,1.159,.074,.009)
        for s in (-1,1):f.box(rib,x,.459*s,.001,.677,.077,.025,.004)

def landing_face(f,width,height):
    """Battered shoulders directly under the lantern piers. Local -Y faces out."""
    if width<1.19 or height<1.24:return
    B=f.box
    half=width/2
    # Course ends turn the corner and thicken into the two jambs.
    for sign in (-1,1):
        x=sign*(half-.203)
        toe=min(.614,height*.28)
        B('damp',x,-.119,.5*toe-.138,.581,.534,toe+.276,.023)
        B('worn',x,-.119,toe+.042,.567,.528,.122,.014)
        f.hit(x,-.133,height*.49,.44,.335,height+.26)
        if height>1.3:
            f.loft('ashlar',[[(x+u*w,-d if v<0 else .087,z)
                              for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                             for z,w,d in ((toe+.087,.242,.321),(height-.333,.19,.168))])
        B('patina',x,-.077,height-.331,.523,.399,.151,.014)
        B('freestone',x,-.111,height-.203,.591,.473,.119,.014)
    B('patina',0,-.061,height-.079,width+.174,.384,.189,.016)
    B('basalt',0,-.072,height+.028,width+.087,.314,.069,.009)
    B('damp',0,-.052,.072,width-.38,.232,.598,.016)
    B('worn',0,-.082,.383,width-.374,.316,.126,.011)
    # The small barred opening is a closed former weep chamber. Its blind
    # back is keyed into the retaining core, with water staining on the sill.
    if width<1.72 or height<2.34:return
    r=min(1.033,half-.62)
    rise=min(r*.94,height*.28)
    spring=.456+.476*(height-.999)
    span=r+.183
    f.arch('patina',0,-.079,spring,r,.166,.224,11,rise)
    for sign in (-1,1):
        x=sign*(r+.086)
        B('patina',x,-.078,(spring+.426)*.5,.175,.218,spring-.417,.009)
        B('freestone',x,-.092,spring-.064,.246,.286,.115,.01)
    B('damp',0,-.073,.513,2*span,.222,.142,.009)
    B('basalt',0,-.098,.611,2*span+.032,.356,.104,.013)
    # The arch seats against a darker jointed wall. A narrow square drain
    # interrupts that backing, keeping the voussoirs above in full relief.
    contour=[(-r,.585),(r,.585)]+[(r*cos(t),spring+rise*sin(t)) for t in np.linspace(0,pi,14)]
    f.slab('splash',contour,-.006,.084)
    mouth=min(.938,r*1.61)
    B('basalt',0,-.067,.945,mouth,.093,.693,.013)
    B('shadow',0,-.116,.917,mouth*.82,.026,.509)
    B('wet',0,-.224,.664,mouth,.151,.021,.004)
    for x in np.linspace(-.32,.32,5)*mouth:
        B('iron',x,-.153,.945,.038,.048,.609,.004)
    B('iron',0,-.164,1.011,mouth,.04,.043,.005)
    B('worn',0,-.132,1.278,mouth+.215,.278,.127,.014)

def gutter_x(y):
    """Clear the splayed stone cheek and the outside pavement on both hands."""
    return 3.343-.273*min(1.,max(0.,(y-.621)/.968))

def runoff(f):
    """Shallow cross drain and two silt traps at the bottom threshold."""
    B=f.box
    # The road meets the channel from the south at z=0. The damp invert
    # lies 25 mm below the raised edging, entirely above the existing road.
    f.hit(0,-1.35,-.046,6.791,.521,.142)
    B('basalt',0,-1.349,-.044,6.808,.448,.098)
    for i in range(10):
        x=(i-4.5)*.676
        for sign in (-1,1):
            B('worn' if i%4 else 'wet',x,-1.35+sign*.187,-.024,.672,.127,.116,.009)
        B('wet',x,-1.349,.007,.678,.259,.016)
        B('iron',x-.322,-1.349,.023,.038,.284,.022,.003)
        for j in range(6):
            B('iron',x+(j-2.5)*.1,-1.349,.023,.032,.274,.027,.003)
    for sign in (-1,1):
        # A stone return covers the exposed corner of the stair apron.
        B('patina',3.006*sign,-.546,-.086,.254,1.152,.215,.012,True)
        B('wet',3.348*sign,-.513,-.075,.448,1.115,.17,.013)
        B('iron',3.141*sign,-.536,.019,.036,1.237,.033,.004)
        B('worn',3.724*sign,-.562,-.061,.304,1.116,.187,.014)
        B('basalt',3.417*sign,-1.351,-.061,.391,.482,.167,.016)
        # The silt box drops alongside the first treads into the lower yard.
        # Broken bands of wash and damp stone bracket its wet centreline.
        # Develop stone courses between surveyed break stations. The
        # collision boxes follow the centreline in short horizontal slices.
        stops=(-.007,.621,1.105,1.589,2.313,3.037,3.761)
        for j,(start,end) in enumerate(zip(stops,stops[1:])):
            y=(start+end)/2
            d=end-start
            z=-.017-.019*(y-.307)
            x=sign*gutter_x(y)
            shear=sign*(gutter_x(end)-gutter_x(start))/d
            with f.at(x,y,z,axes=np.array(((1,shear,0),(0,1,0),(0,-.019,1)))):
                B('wet' if j in (1,2,5) else 'worn',0,0,-.114,.733,d+.006,.204,.014)
                B('wet',0,0,-.009,.336,d+.004,.027,.004)
                for side in (-1,1):
                    B('wet',.259*side,0,0,.204,d+.012,.029,.003)
                    B('patina' if j%3 else 'worn',.259*side,0,-.064,.189,d-.003,.195,.013)
            n=4 if shear else 1
            for part in range(n):
                sy=start+(part+.5)*d/n
                f.hit(sign*gutter_x(sy),sy,z-.075-.019*(sy-y),.733+abs(shear)*d/n,d/n+.002,.182)
        # Inset removable grate over the service pocket closest to the lamp.
        for j in range(8):
            B('iron',sign*3.343,.043+j*.078,.002-j*.0015,.393,.031,.036,.004)
        B('basalt',gutter_x(3.806)*sign,3.806,-.129,.743,.18,.143,.012)
        # Triangular haunch at the splayed return. Keep every joint away
        # from the first tread's actual bearing surface.
        for j in range(4):
            near=j*.397;far=near+.394
            outer=gutter_x(far)-.345
            inner=2.882-j*.112
            B('wet' if j==1 else 'worn',sign*(outer+inner)/2,(near+far)/2,
              -.102-.017*j,outer-inner,.394,.221,.009)


def hinge(f,half,l,r,height=3.9):
    # Developed width X follows each end tangent. V interpolates between
    # the two mitres. No superposed rectangular seats at the inside corner.
    c=cos(half);s=sin(half)
    def xy(x,v):
        return (c*x+s*(l+(r-l)*v),-c*l+s*x+v*((r+l)*c-2*s*x))
    def slab(m,u,w,v,t,z,h):
        ring=[xy(x,y) for x,y in [(u,v),(w,v),(w,t),(u,t)]]
        f.loft(m,[[(x,y,q) for x,y in ring] for q in [z-h,z]])
    slab('oldstone',-2.479,2.479,0,1,-.062,height+.648)
    slab('basalt',-2.46,2.46,0,1,-.023,.128)
    for i in range(14):
        for j in range(10):
            m='freestone' if i in (1,12) or j in (0,9) else (
                'fired' if i in (2,11) or j in (1,8) else ('worn' if (i+j)%2 else 'patina'))
            slab(m,(i-7)*.35+.002,(i-6)*.35-.002,j*.1+.001,(j+1)*.1-.001,0,.046)
    # End strips overlap the central collision slab. All three share Z.
    for side,d in [(-1,l),(1,r)]:
        with f.at(*xy(0,0 if side<0 else 1),0,-side*half):
            f.hit(0,-side*d*.5,-.359,4.94,d,.718)
    f.hit(0,0,-.36,4.598,1.165,.72)
    for sign in (-1,1):
        p=np.array(xy(sign*CENTRE,0))
        q=np.array(xy(sign*CENTRE,1))
        d=np.linalg.norm(q-p);v=(q+p)*.5
        with f.at(*v,0,atan2(*(q-p)[::-1])-pi/2):
            f.box('ashlar',0,0,.159-height/2,.509,d,height+.988,.01,True)
            with f.at(sign*.254,0,-height-.027,sign*pi/2):
                landing_face(f,d,height)
            f.box('basalt',0,0,.643,.536,d,.071,.007)
            for k in range(4):
                y=d*(k-1.5)/4
                f.box('patina',0,y,.705,.596,d/4-.004,.134,.013)
                f.box('freestone',0,y,.793,.628,d/4-.005,.079,.009)

def register(lib):
    lib.update(ProcessionTread=lambda f:tread(f,0),ProcessionBond=lambda f:tread(f,1),
               ProcessionCheek=cheek,ProcessionLeft=lambda f:cheek(f,-1),
               ProcessionRight=lambda f:cheek(f,1),ProcessionLamp=beacon,
               ProcessionArch=relieving,ProcessionSeat=threshold,ProcessionRunoff=runoff)

variants={}
# The seven-station layout build takes: the lower flight's foot and head, the turning
# landing, then the upper flight's foot and head, between an approach and an exit station.
LOWER,BEND,UPPER=slice(1,3),3,slice(4,6)
def from_plan(A,axis,ivy=True):
    """Foot, lower flight end, bend, upper flight start, head, in local XYZ."""
    axis=np.asarray(axis,float)
    if axis.shape!=(5,3) or not np.isfinite(axis).all():raise ValueError('Five 3D stations required')
    if np.ptp(axis[1:4,2])>.0001:raise ValueError('Landing must be level')
    segments=np.diff(axis[:,:2],axis=0)
    lengths=np.linalg.norm(segments,axis=1)
    if min(lengths)<1.2 or max(lengths[1:3])>2.4:raise ValueError('Check landing approaches')
    unit=segments/lengths[:,None]
    if min(unit[0]@unit[1],unit[2]@unit[3])<.9999 or unit[1]@unit[2]<.77:
        raise ValueError('Approaches must be tangent to their flights and turn under 39 degrees')
    build(variants,A,[axis[0],*axis,axis[-1]],ivy=ivy)

def returns(lib,A,head,ends,section=(),margin=0.):
    """Carry both head lanterns into the platform parapet as pedestal walls.

    head is the upper flight as two plan stations, its foot then its head
    (points[UPPER] of a build layout).
    ends maps a hand (-1 left, 1 right, looking up) to the last two plan
    stations of the parapet run that stops at the stair, far then near.
    section lists the plain retaining courses below that run as material,
    outward and inward face from the rail line, low and high Z from the
    platform. margin paves that width beside a cheek cut into the platform.
    """
    p,q=(np.asarray(v,float) for v in head)
    a=atan2(*(q-p)[1::-1])-pi/2
    c,s=cos(a),sin(a);seats=[]
    for sign,(far,near) in sorted(ends.items()):
        E,F=[np.array([(v[0]-q[0])*c+(v[1]-q[1])*s,(v[1]-q[1])*c-(v[0]-q[0])*s]) for v in (near,far)]
        e=(E-F)/np.linalg.norm(E-F)
        if abs(e[0])<.2:raise ValueError('Parapet must cross the cheek line')
        t=(sign*CENTRE-E[0])/e[0]
        if t<0:raise ValueError('Parapet overruns the stair cheek')
        X=E+t*e
        line=[E,X,np.array([sign*CENTRE,0.])]
        line=[v for i,v in enumerate(line) if i==0 or np.linalg.norm(v-line[i-1])>.05]
        if len(line)<2:continue
        if len(line)>2 and section:
            # Report each blind bay as a retaining seat: station, level, bearing with the fall on its right, length.
            o=np.array([e[1],-e[0]])*(-1 if e[0]<0 else 1)
            # Seat the cut half a metre under the cheek, or the land grid leaves soil proud of its outer face.
            end=E+e*max(0,(sign*(CENTRE-.36)-E[0])/e[0])
            mid=(E+end)/2
            seats.append(tuple(map(float,(q[0]+mid[0]*c-mid[1]*s,q[1]+mid[0]*s+mid[1]*c,q[2],atan2(o[0]*c-o[1]*s,-(o[0]*s+o[1]*c)),np.linalg.norm(end-E)))))
        from hashlib import sha256
        spec=np.round([sign,margin,*np.ravel(line),*e,*[v for row in section for v in row[1:]]],6)
        key='ProcessionReturn'+sha256(spec.astype('<f8').tobytes()+repr([row[0] for row in section]).encode()).hexdigest()[:10]
        lib[key]=lambda f,sign=sign,line=line,e=e:pedestal(f,sign,line,e,section,margin)
        A(key,q[0],q[1],q[2],a)
    return seats

def pedestal(f,sign,line,e,section,margin):
    # A level die 1.047 m high replaces the raked coping where the flight
    # passes the retaining line. Each leg is one mitred plan quad per course.
    def ribbon(hw):
        left=[]
        for i,v in enumerate(line):
            n=[np.array([-d[1],d[0]])/np.linalg.norm(d) for d in (v-line[max(i-1,0)],line[min(i+1,len(line)-1)]-v) if np.linalg.norm(d)>0]
            m=sum(n)/np.linalg.norm(sum(n))
            left.append(m*hw/(m@n[0]))
        return [(v+w,v-w) for v,w in zip(line,left)]
    def course(m,ring,low,high):
        f.loft(m,[[(x,y,z) for x,y in ring] for z in (low,high)])
    for m,hw,low,high in (('patina',.3,-.02,.16),('ashlar',.245,-.12,.885),('worn',.268,.585,.668),('basalt',.265,.885,.925)):
        for (l0,r0),(l1,r1) in zip(ribbon(hw),ribbon(hw)[1:]):course(m,[r0,r1,l1,l0],low,high)
    for (l0,r0),(l1,r1),v,w in zip(ribbon(.3),ribbon(.3)[1:],line,line[1:]):
        length=np.linalg.norm(w-v)
        n=1 if f.lod else max(1,round(length/.62))
        for j in range(n):
            u,t=(j+.004/length*(j>0))/n,(j+1-.004/length*(j<n-1))/n
            course('freestone',[r0+(r1-r0)*u,r0+(r1-r0)*t,l0+(l1-l0)*t,l0+(l1-l0)*u],.925,1.047)
        with f.at(*(v+w)/2,0,atan2(*(w-v)[::-1])):f.hit(0,0,.52,length,.49,1.05)
    # Blind retaining bay from the parapet end to the outer cheek face.
    o=np.array([e[1],-e[0]]);hand=o[1]>0
    if hand:o=-o
    # Let the bay 150 mm into the cheek. Cut flush, a 0.1 m slit opened past the cheek end.
    E=line[0];cut=sign*(CENTRE-.0085)
    def reach(offset):
        base=E+o*offset
        return base+e*max(0,(cut-base[0])/e[0])
    if len(line)>2:
        for m,front,back,low,high in section:
            ring=[E+o*front,reach(front),reach(-back),E-o*back]
            if hand:ring=ring[::-1]
            course(m,ring,low,high)
        if section:
            span=np.linalg.norm(reach(0)-E);depth=min(row[3] for row in section)
            with f.at(*(E+reach(0))/2,0,atan2(e[1],e[0])):f.hit(0,0,depth/2,span,.966,-depth)
    # Flags over the excavated strip beside a cheek that enters the platform.
    if len(line)<3 or margin<=0 or line[1][1]>-.3:return
    edge=lambda x:E[1]+(x-E[0])*e[1]/e[0]-.1
    n=max(2,round(margin/.46))
    xs=sorted(sign*(CENTRE+.1+k*(margin-.1)/n) for k in range(n+1))
    whole=[(xs[0],edge(xs[0])),(xs[-1],edge(xs[-1])),(xs[-1],.06),(xs[0],.06)]
    course('oldstone',whole,-1.25,-.09);course('basalt',whole,-.09,-.034)
    for j,(u,v) in enumerate(zip(xs,xs[1:])):
        low=max(edge(u),edge(v))
        f.hit((u+v)/2,(low+.06)/2,-.3,v-u,.06-low,.624)
        if f.lod:
            course('patina',[(u,edge(u)),(v,edge(v)),(v,.06),(u,.06)],-.034,.012);continue
        stops=[None,*np.arange(low+.31+.35*(j%2),-.3,.7),.06]
        for k,(start,end) in enumerate(zip(stops,stops[1:])):
            m='freestone' if j in (0,len(xs)-2) else ('worn' if (j+k)%3==1 else 'patina')
            near=[(u+.002,edge(u)),(v-.002,edge(v))] if start is None else [(u+.002,start+.002),(v-.002,start+.002)]
            course(m,[*near,(v-.002,end-.002),(u+.002,end-.002)],-.034,.012)

def build(lib,A,points,*,ivy=True):
    """points is the seven-station layout: approach, LOWER flight, BEND, UPPER flight, exit."""
    register(lib)
    bearings=[]
    bottom=points[LOWER][0][2]
    for tier,flight in enumerate((LOWER,UPPER)):
        p,q=map(np.asarray,points[flight])
        dx,dy,H=q-p
        L=hypot(dx,dy);a=atan2(dy,dx)-pi/2
        bearings.append(a)
        if H<=0:raise ValueError('Climb must rise')
        count=ceil(H/.81)
        n=5*count;d=L/n;h=H/n
        if not .12<h<.18 or not .302<d<.46:raise ValueError('Check processional flight pitch')
        def at(k,u,v,z,b=0,*scale):
            x,y=around(u,v,a)
            A(k,p[0]+x,p[1]+y,p[2]+z,a+b,*scale)
        for j in range(n):
            spread=FLARE*max(0,1-(j+.5)/5) if not tier else 0
            at('ProcessionTread' if j%2==0 else 'ProcessionBond',0,(j+.5)*d,
               (j+1)*h+.026,0,1+spread/2.415,d/.36,1)
        for sign in [-1,1]:
            for j in range(count):
                k='ProcessionCheek'
                if j==0 and not tier:k='ProcessionLeft' if sign<0 else 'ProcessionRight'
                at(k,sign*CENTRE,5*d*j,5*h*j+.04,0,1,5*d/BAY,5*h/RISE)
            at('ProcessionLamp',sign*(CENTRE+(0 if tier else FLARE)),0,.024)
            at('ProcessionLamp',sign*CENTRE,L,H+.024)
            for j in ([2.5,4.45] if tier else [3.7]):
                if j+1>count or (not tier and j*5*h<2.78):continue
                at('ProcessionArch',sign*(CENTRE+.248),j*d*5,
                   (.033 if not tier else bottom-p[2]+.01),sign*pi/2)
            if ivy and count>=3:
                # Root against the exposed outside band just below its cap.
                # Keep the walking face free and stop short of lamp bases.
                for cut,width,drop in ((.32,.39,.86),(.79,.31,1.08)) if tier else ((.58,.43,1.16),):
                    station=cut if sign==1 else 1-cut
                    at('Ivy',sign*(CENTRE+.291),station*L,H*station+.536,sign*pi/2,
                       width,.78,min(drop,(H*station+.25)/1.6))
        if not tier:at('ProcessionRunoff',0,0,0)
        at('ProcessionSeat',0,L+.545 if tier else -.545,(H if tier else 0)+.022,0,.916 if tier else 1.061)
    a,b=bearings
    l,r=[np.linalg.norm(np.subtract(v,points[BEND])[:2]) for v in (points[LOWER][1],points[UPPER][0])]
    from hashlib import sha256
    turn=atan2(sin(a-b),cos(a-b))
    height=points[BEND][2]-bottom
    key='ProcessionHinge'+sha256(np.round([turn,l,r,height],7).astype('<f8').tobytes()).hexdigest()[:10]
    lib[key]=lambda f:hinge(f,turn/2,l,r,height)
    x,y,z=points[BEND]
    A(key,x,y,z+.027,a-turn/2)
