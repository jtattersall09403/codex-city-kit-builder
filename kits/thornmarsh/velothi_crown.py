"""Thorn Velothi tapered, occupied crown shaft and segmented roof.

The radius is the plinth envelope, not the decorated door approach.
Floor/socket datum z=0, wall top/eave datum shaft. Both cuts preserve
the same chamber, pointed openings, bearing ring and meridian ribs.
Gold uses old bronze sheet, blue uses existing peacock glaze. No insignia.
"""
from math import pi,tau,cos,sin,asin,acos,ceil,hypot
from fabric import unit
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,box

START=pi/2


def dimensions(radius,shaft,cap):
    if not 1.85<=radius<=3.4 or not 4.6<=shaft<=9.3 or cap not in ('blue','gold'):
        raise ValueError('Outside crown trial dimensions')
    if shaft<2.97+.58+.45:raise ValueError('Door, vent and wall head require clearance')
    return dict(radius=float(radius),shaft=float(shaft),cap=cap,base=.91*radius,
                eave=.72*radius,dome=.79*radius,rise=(.83 if cap=='blue' else .75)*radius,
                wall=.42,half=.72 if radius<2.4 else .80,spring=1.93,peak=2.97)


def _outer(d,z):
    t=np.clip(z/d['shaft'],0,1)
    return d['base']+(d['eave']-d['base'])*t


def _inner(d,z):
    return _outer(d,z)-d['wall']


def _xyz(d,t,z,offset=0,inside=False):
    r=(_inner if inside else _outer)(d,z)+offset
    return np.array([r*cos(t),r*sin(t),z])


def _door(d):
    cuts=[0.,d['spring'],*[d['spring']+(d['peak']-d['spring'])*t for t in np.linspace(.1,1,10)]]
    def half(z):
        t=max(0.,(z-d['spring'])/(d['peak']-d['spring']))
        return asin(max(0.,d['half']*(1-t**1.33))/_inner(d,z))
    a=1.5*pi
    q=[(a+half(z),z) for z in cuts]+[(a-half(z),z) for z in cuts[-2::-1]]
    return Polygon(q)


def _openings(d):
    door=_door(d);h=d['shaft']
    vent_z=max(d['peak']+.38,h*.68)
    small=.27/d['base']
    vents=[]
    for i in (-1,0,1):
        a=1.5*pi+i*small*2.7
        vents.append(Polygon([(a-small/2,vent_z),(a+small/2,vent_z),(a,vent_z+.25)]))
    for i in (-1,1):
        a=1.5*pi+i*.86
        low=h*.55;hi=min(h-.81,low+1.025);w=.25/d['base']
        vents.append(Polygon([(a-w/2,low),(a+w/2,low),(a+w/2,hi-.21),(a,hi),(a-w/2,hi-.21)]))
    return door,vents


def _triangles(poly):
    for g in sh.get_parts(poly):
        if g.geom_type!='Polygon' or g.area<1e-9:continue
        for q in sh.get_parts(sh.constrained_delaunay_triangles(g)):
            xyz=np.asarray(q.exterior.coords)[:3]
            yield xyz if q.exterior.is_ccw else xyz[::-1]


def _emit(f,d,mat,poly,inside=False,offset=0):
    for q in _triangles(poly):
        if inside:q=q[::-1]
        p=[_xyz(d,a,z,offset,inside) for a,z in q]
        f.face(mat,p,uv=[(d['base']*(a-START),z) for a,z in q])


def _stone_shell(f,d):
    r,h=d['radius'],d['shaft'];door,vents=_openings(d)
    holes=sh.union_all([door,*vents])
    n=(36 if f.lod else 60) if r<2.5 else (48 if f.lod else 72)
    # Angular chart and band subdivisions maintain the true curvature,
    # with identical hole curves on both sides of this thick shell.
    levels=sorted({0.,.33,.69,.92,1.20,d['spring'],d['peak'],
                   h-.73,h-.22,h,*[float(q) for q in np.linspace(1.2,h,max(4,ceil(h/(.68 if f.lod else .43))))]})
    for a,b in zip(np.linspace(START,START+tau,n+1),np.linspace(START,START+tau,n+1)[1:]):
        for z,k in zip(levels,levels[1:]):
            surf=box(a,z,b,k).difference(holes)
            if surf.area<1e-9:continue
            mat='splash' if k<=.69 else 'oldstone' if k<=.92 else 'ashlar'
            _emit(f,d,mat,surf)
            _emit(f,d,'freestone',surf,True)
    for hole in (door,*vents):
        q=list(hole.exterior.coords)
        for (a,z),(b,k) in zip(q,q[1:]):
            if z==k==0:continue
            f.face('freestone',[_xyz(d,a,z),_xyz(d,a,z,inside=True),
                                _xyz(d,b,k,inside=True),_xyz(d,b,k)])
    # Close the top bed across the entire wall. Its plane is the actual
    # seat for the profiled cornice and the dome, not an implied roof.
    for a,b in zip(np.linspace(START,START+tau,n+1),np.linspace(START,START+tau,n+1)[1:]):
        f.face('patina',[_xyz(d,a,h,inside=True),_xyz(d,a,h),_xyz(d,b,h),
                         _xyz(d,b,h,inside=True)])
    # Door surrounds are shallow, tapered radial voussoir insets. The
    # thick returning reveals above are real open geometry.
    metric=sh.affinity.scale(door,xfact=d['base'],origin=(1.5*pi,0))
    border=metric.buffer(.31,join_style='mitre').difference(metric.buffer(.095,join_style='mitre'))
    border=border.intersection(box(START,0.,START+tau,h))
    # Scaling around the door axis preserves angular placement.
    border=sh.affinity.scale(border,xfact=1/d['base'],origin=(1.5*pi,0))
    # Clip in z bands to give readable actual stone joints.
    for j,(z,k) in enumerate(zip(np.linspace(0,d['peak']+.3,11),np.linspace(0,d['peak']+.3,11)[1:])):
        area=border.intersection(box(START,z+.003,START+tau,k-.003))
        _emit(f,d,'freestone' if j%4 else 'patina',area,offset=.078)
        # Return every visible trim wedge edge into the wall core.
        for piece in sh.get_parts(area):
            if piece.geom_type!='Polygon':continue
            for loop in (piece.exterior,*piece.interiors):
                q=list(loop.coords)
                for (a0,z0),(a1,z1) in zip(q,q[1:]):
                    f.face('freestone',[_xyz(d,a0,z0,-.006),_xyz(d,a1,z1,-.006),
                                       _xyz(d,a1,z1,.078),_xyz(d,a0,z0,.078)])
    # Inner arch lip follows the aperture at the recessed rear of
    # the thick reveal, with a restrained return. It does not narrow
    # the clear opening or overlap the exterior voussoir course.
    lip=metric.buffer(.094,join_style='mitre').difference(metric)
    lip=lip.intersection(box(START,0.,START+tau,h))
    lip=sh.affinity.scale(lip,xfact=1/d['base'],origin=(1.5*pi,0))
    for j,(z,k) in enumerate(zip(np.linspace(0,d['peak']+.3,14),np.linspace(0,d['peak']+.3,14)[1:])):
        area=lip.intersection(box(START,z+.002,START+tau,k-.002))
        _emit(f,d,'worn' if j%5 else 'freestone',area,offset=.035)
        for piece in sh.get_parts(area):
            if piece.geom_type!='Polygon':continue
            q=list(piece.exterior.coords)
            for (a0,z0),(a1,z1) in zip(q,q[1:]):
                f.face('freestone',[_xyz(d,a0,z0,-.004),_xyz(d,a1,z1,-.004),
                                   _xyz(d,a1,z1,.035),_xyz(d,a0,z0,.035)])
    # An inset stone frame at the interior reveal. Actual ring follows
    # the carve rather than using an applied texture or solid false door.
    inner=sh.affinity.scale(metric.buffer(.15,join_style='mitre').difference(metric),
                            xfact=1/d['base'],origin=(1.5*pi,0)).intersection(box(START,0.,START+tau,h))
    _emit(f,d,'patina',inner,True,offset=-.021)
    # Dark recessed inner bronze tracery in two small lancets.
    for vent in vents[-2:]:
        x0,z0,x1,z1=vent.bounds;a=(x0+x1)/2
        p=_xyz(d,a,z0+.016,inside=True);q=_xyz(d,a,z1-.14,inside=True)
        f.beam('bronze',p,q,.034,.039,.006)
        # Cross the lower opening with two seated lattice braces.
        for t in (.28,.57):
            z=z0+t*(z1-z0)
            f.beam('bronze',_xyz(d,x0+.008,z,inside=True),
                   _xyz(d,x1-.008,z,inside=True),.032,.036,.004)
    # Low-frequency collision chords. Keep the doorway as a real open
    # path; the small high vents can be sealed in the collision stream.
    # Use full ring above the peak. Below it the conservative widest
    # angular door span of each band remains clear.
    def gap(z):
        t=max(0.,(z-d['spring'])/(d['peak']-d['spring']))
        return asin(max(0.,d['half']*(1-t**1.33))/_inner(d,z)) if z<d['peak'] else 0.
    cuts=[0.,1.0,d['spring'],2.18,2.38,2.58,d['peak'],*np.linspace(d['peak'],h,max(2,ceil((h-d['peak'])/1.15))+1)[1:]]
    for z,k in zip(cuts,cuts[1:]):
        g=max(gap(z),gap(k))+.015 if z<d['peak'] else 0.
        # Keep panel chord width about .48m.
        m=max(14,ceil(2*pi*_outer(d,z)/.65))
        ang=np.linspace(1.5*pi+g,1.5*pi+tau-g,m+1)
        ri=min(_inner(d,z),_inner(d,k));ro=max(_outer(d,z),_outer(d,k))
        for a,b in zip(ang,ang[1:]):
            c=(a+b)/2;cx,cy=cos(c),sin(c)
            width=2*ro*sin((b-a)/2)+.006
            lo=ri*cos((b-a)/2)-.004;hi=ro+.007
            with f.at((lo+hi)/2*cx,(lo+hi)/2*cy,(z+k)/2,c-pi/2):
                f.hit(0,0,0,width,hi-lo,k-z)


def _stone_lip(f,d,poly,offset,mat):
    # Every projected face is backed to the shell by a real return.
    _emit(f,d,mat,poly,offset=offset)
    for piece in sh.get_parts(poly):
        if piece.geom_type!='Polygon':continue
        for loop in (piece.exterior,*piece.interiors):
            q=list(loop.coords)
            for (a,z),(b,k) in zip(q,q[1:]):
                f.face(mat,[_xyz(d,a,z,-.006),_xyz(d,b,k,-.006),
                            _xyz(d,b,k,offset),_xyz(d,a,z,offset)])

def _worked_bands(f,d):
    r,h=d['radius'],d['shaft']
    door,vents=_openings(d)
    # Preserve trim envelope and real apertures. The projected band and
    # framing may not cross the carve into the passage.
    clear=sh.union_all((door.buffer(.33/r),*[v.buffer(.12/r) for v in vents]))
    n=max(20,ceil(tau*r/.44))
    # Low raised collars comprise curved metre-scale weathered blocks.
    # Adjacent beds and head joints expose the true backing, not air.
    for row,(lo,hi) in enumerate(((.018,.31),(.318,.63),(.641,.824))):
        for i in range(n):
            a=START+(i+.5*(row%2))*tau/n;b=a+tau/n
            # Wrap the joint at a true angular seam.
            for shift in (0,-tau):
                poly=box(a+.003/r,lo,b-.003/r,hi)
                if shift:poly=sh.affinity.translate(poly,xoff=shift)
                poly=poly.intersection(box(START,lo,START+tau,hi)).difference(clear)
                if poly.area<1e-7:continue
                # Narrow chamfer on a lower bed and a recessed footing.
                # Darker weathering on irregular blocks merges into the
                # shared stone; no hard painted line at the deck datum.
                m='oldstone' if row<2 else 'patina'
                
                lip=(.047 if row<2 else .028)
                _stone_lip(f,d,poly,lip,m)
    # Flanking cut-stone lozenges: pairs of recessed geometric fields,
    # without faction crest or authored religious symbol. Repeated
    # mouldings are placed against actual unperforated shell.
    z=h*.47+.16;w=.43/r
    for sign in (-1,1):
        t=1.5*pi+sign*.87
        outer=box(t-w/2,z-.225,t+w/2,z+.225)
        inner=outer.buffer(-.044/r if r>0 else -.02)
        if outer.intersects(clear):continue
        _stone_lip(f,d,outer.difference(inner),.044,'freestone')
        # Small central field surrounded by carved seat. Keep recess
        # darker than the raised outer rim.
        _stone_lip(f,d,inner,.014,'worn')
        diamond=Polygon([(t,z-.15),(t+w*.29,z),(t,z+.15),(t-w*.29,z)])
        relief=diamond.difference(diamond.buffer(-.022/r))
        _stone_lip(f,d,relief,.035,'patina')

def _disc(f,r,lo,hi,m,collision=True):
    f.turn(m,0,0,[(lo,r*.997),(lo+.022,r),(hi-.018,r),(hi,r-.018)],48)
    # Exact top height; small chord approximation at the exposed perimeter.
    if not collision:return
    n=24
    ys=np.linspace(-r,r,n+1)
    for a,b in zip(ys,ys[1:]):
        w=2*np.sqrt(max(0,r*r-max(abs(a),abs(b))**2))
        if w>.009:f.hit(0,(a+b)/2,(lo+hi)/2,w,b-a,hi-lo)


def _foundation(f,d,steps):
    r=d['radius']
    _disc(f,r,-.34,-.16,'oldstone',True)
    _disc(f,r-.08,-.16,0.,'oldstone')
    # Projecting circular drip seat, weathered foot below.
    f.turn('patina',0,0,[(-.079,r-.107),(-.057,r-.072),(-.029,r-.072),(-.003,r-.14)],48)
    # Walking cap on the full load-bearing plinth, shares the exact level.
    f.turn('flags',0,0,[(-.025,r-.09),(0,r-.09)],48)
    if steps:
        w=2*d['half']+.68
        f.box('oldstone',0,-r-.25,-.25,w,.56,.18,.012,True)
        f.box('patina',0,-r+.07,-.17,w,.46,.34,.012,True)
    f.socket('entry',0,-d['base']-.17,0.)
    f.socket('heart',0,-.25,0.)
    f.socket('bearing',0,0,d['shaft'])


def _z_ring(f,mat,r0,r1,z0,z1,n,offset=0):
    ring=lambda r,z:[(r*cos(t),r*sin(t),z) for t in np.linspace(START,START+tau,n,endpoint=False)]
    f.loft(mat,[ring(r0,z0),ring(r1,z1)],cap=False)


def _gilt_turn(f,profile,*,rings=0,cap=True):
    # The authored sections have their own shoulder/fillet stations.
    # Size the angular cut against error, avoiding an unbounded
    # generic turned-stock expansion for the 12 repeated cuffs.
    r=max(r for z,r in profile)
    error=.004 if f.lod else .0025
    n=max(rings or 12,ceil(pi/acos(max(-1.,1-error/max(r,.01)))))
    pts=[[(rr*cos(a),rr*sin(a),z) for a in np.linspace(START,START+tau,n,endpoint=False)]
         for z,rr in profile]
    f.loft('gilt',pts,cap=cap)

def _cornice(f,d):
    h,r=d['shaft'],d['radius'];n=48 if f.lod else 72
    # Stacked masonry seat and blue enamel frieze under profiled stone.
    a,b=h-.64,h-.25
    r0=_outer(d,a)+.028;r1=_outer(d,b)+.029
    _z_ring(f,'glaze',r0,r1,a,b,n)
    for z in (a-.023,b+.022):
        rr=_outer(d,z)+.045
        _gilt_turn(f,[(z-.025,rr),(z,rr+.014),(z+.028,rr)],rings=48 if f.lod else 72,cap=False)
    f.turn('patina',0,0,[(h-.22,_outer(d,h-.22)),(h-.18,d['dome']+.045),
                          (h-.10,d['dome']+.093),(h-.035,d['dome']+.071),
                          (h+.018,d['dome']-.025)],64)
    # Gold-coloured leading in 24 small pointed panels on the dark band.
    # Two tapered strips cross the profile at the peak, with seated ends.
    for i in range(24):
        theta=START+tau*(i+.5)/24;span=tau*.48/24
        pts=[(theta-span,a+.017),(theta-span*.92,a+.14),
             (theta-span*.57,b-.08),(theta,b-.035),
             (theta+span*.57,b-.08),(theta+span*.92,a+.15),(theta+span,a+.04)]
        for (u,z),(v,k) in zip(pts,pts[1:]):
            def profile(t,z):
                # Broad base set into enamel; small rounded centre
                # catches daylight at human-height oblique views.
                center=_xyz(d,t,z,.043)
                tangent=np.array([-sin(t),cos(t),0.]);normal=np.array([cos(t),sin(t),0.])
                return [center+tangent*o+np.array([0.,0.,o*.38])+normal*lift
                        for o,lift in [(-.023,-.005),(-.017,.014),(0.,.027),(.017,.014),(.023,-.005)]]
            A,B=profile(u,z),profile(v,k)
            for j in range(4):f.face('gilt',[A[j],A[j+1],B[j+1],B[j]])


def _roof(f,d):
    h,R,H=d['shaft'],d['dome'],d['rise']
    mat='glaze' if d['cap']=='blue' else 'gilt'
    n=48 if f.lod else 72
    # Continuous fired/metal substrate. Shallow worked head laps at
    # each course. The rib matches these exact sloping stations.
    top=1.49
    phis=sorted({0.,top,*np.linspace(0,top,11 if f.lod else 17),
                 *[top*i/8 for i in range(1,8)],
                 *[top*i/8+.022 for i in range(1,8)]})
    def p(theta,t,lift=0.):
        # Radius and z normal components follow the ellipse.
        norm=np.array([cos(t)/R,sin(t)/H])
        norm/=np.linalg.norm(norm)
        r=R*cos(t)+lift*norm[0]
        return np.array([r*cos(theta),r*sin(theta),h+H*sin(t)+lift*norm[1]])
    def skin(t):
        return .028 if any(abs(t-top*i/8)<1e-6 for i in range(1,8)) else 0.
    for a,b in zip(phis,phis[1:]):
        for i in range(n):
            u,v=START+i*tau/n,START+(i+1)*tau/n
            # A true sheet lap, diffuse variation and material joints.
            f.face(mat,[p(u,a,skin(a)),p(v,a,skin(a)),p(v,b,skin(b)),p(u,b,skin(b))],
                   uv=[(R*(u-START),H*a),(R*(v-START),H*a),(R*(v-START),H*b),(R*(u-START),H*b)])
    # Underlying ceiling excludes sky leaks between wall and cap.
    f.turn('patina',0,0,[(h-.044,R-.055),(h+.018,R-.055)],64)
    # Rounded raised meridian ribs, welded to every lap contour.
    for j in range(12):
        theta=START+j*tau/12
        prev=None
        for t in phis:
            w=min(.052,.19*R*cos(t))
            ang=w/max(.01,R*cos(t))
            section=[p(theta+ang*s,t,skin(t)+v) for s,v in [(-1,-.008),(-.53,.035),(0,.057),(.53,.035),(1,-.008)]]
            if prev is not None:
                for i in range(4):f.face('gilt',[prev[i],prev[i+1],section[i+1],section[i]])
            prev=section
        foot=p(theta,.038,.018)
        axis=unit(p(theta,.16)-p(theta,.025))
        tangent=np.array([-sin(theta),cos(theta),0.])
        normal=np.cross(axis,tangent)
        with f.at(*foot,axes=np.column_stack((tangent,normal,axis))):
            _gilt_turn(f,[(-.012,.048),(.013,.071),(.046,.072),
                              (.077,.052),(.119,.052),(.137,.061),(.16,.057)],rings=10 if f.lod else 14)
    # Closed apex and seated restrained finial, independent of heraldry.
    z=h+H*sin(top);r=R*cos(top)
    _gilt_turn(f,[(z-.035,r+.02),(z+.038,r+.048),(z+.089,r*.96),
                      (z+.14,.105),(z+.20,.13),(z+.24,.15),(z+.28,.13),(z+.32,.105),(z+.37,.075),
                      (z+.43,.09),(z+.50,.053),(z+.77,.015)],rings=24 if f.lod else 36)
    # Non-walkable roof collision. Chord boxes following the actual
    # meridian, not a rectangular block occupying the chamber.
    bands=np.linspace(0,top,9)
    for a,b in zip(bands,bands[1:]):
        rr=R*cos(a);n=max(8,ceil(tau*rr/.8))
        for i in range(n):
            theta=START+tau*(i+.5)/n
            A=p(theta,a,-.055);B=p(theta,b,-.055)
            along=(B-A)/np.linalg.norm(B-A)
            tangent=np.array([-sin(theta),cos(theta),0.])
            normal=np.cross(along,tangent)
            axes=np.column_stack((tangent,normal,along))
            with f.at(*((A+B)/2),axes=axes):
                f.hit(0,0,0,2*rr*sin(pi/n)+.018,.14,np.linalg.norm(B-A)+.018)
    f.hit(0,0,z+.09,2*r+.07,2*r+.07,.29)


def pavilion(f,*,radius=2.,shaft=6.,cap='blue',steps=False):
    d=dimensions(radius,shaft,cap)
    def bearing(mat,before,vertices):
        xyz=before.reshape(-1,3)
        seated=(abs(xyz[:,2])<1e-7)|(abs(xyz[:,2]-d['shaft'])<1e-7)
        vertices[seated,:3]=xyz[seated]
        if mat in ('gilt','glaze','bronze') :
            cap=xyz[:,2]>=d['shaft']-.66
            vertices[cap,:3]=xyz[cap]
    vars(f).setdefault('normal_guides',[]).append(bearing)
    _foundation(f,d,steps)
    _stone_shell(f,d)
    _worked_bands(f,d)
    _cornice(f,d)
    _roof(f,d)
