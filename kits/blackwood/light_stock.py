"""Folded six-light oil case. Metres from the wick, +Z up.

Use an explicit number of stiles at both distances. A circular lathe is
suitable for the oil reservoir, pin and neck, never the pane perimeter.
"""
from math import pi, tau, cos, sin, sqrt
import numpy as np

def ring(f,metal,profile,*,n=6,ease=.092):
    """Folded polygon with tangential bends, soft raised shoulders and rolled edge."""
    angles=np.arange(n)*tau/n
    corners=np.column_stack([np.cos(angles),np.sin(angles)])
    points=[]
    for i,q in enumerate(corners):
        if f.lod:
            points.append(q)
            continue
        left=corners[i-1]-q
        right=corners[(i+1)%n]-q
        for t in (0.,.25,.5,.75,1.):
            points.append(q+ease*((1-t)**2*left+t*t*right))
        for t in (.29,.5,.71):
            points.append(q+t*right+.005*sin(2*pi*t)**2*q)
    a=np.array(points)
    rings=[]
    for z,r in profile:
        rings.append(np.column_stack([r*a,np.full(len(a),z)]))
    for row,s in ((rings[0],-1),(rings[-1],1)):
        p=(0,0,row[0,2])
        for i in range(len(a)):f.face(metal,[p,row[i-1],row[i]][::s])
    f.loft(metal,rings,cap=False)

def panes(f,low,high,*,n=6,thick=.0052):
    """Low and high are pairs of elevation and radius at the corner.
    Stop 5 mm inside the stile. Crown each panel independently. Glazed
    stock is opaque, so side edges are closed and the inner bed is solid.
    """
    z0,r0=low
    z1,r1=high
    w=sin(pi/n);k=cos(pi/n)
    for i in range(n):
        with f.at(a=tau*(i+.5)/n):
            def p(u,t,d=0):
                r=r0+(r1-r0)*t
                swell=(.00198+.00084*cos(i*4.3))*(1-u*u)*sin(t*pi)
                x=r*k+swell*(1+.224*sin(3.9*u+9.22*t+i))+d
                return (x,u*(r*w-.005),z0+t*(z1-z0))
            if f.lod:
                f.face('amber',[p(-1,0),p(1,0),p(1,1),p(-1,1)])
                continue
            rows=[]
            shift=((.173*i+.381)%1,(.839*i+.197)%1)
            for t in (0,.162,.331,.5,.668,.842,1):
                r=r0+(r1-r0)*t
                rows.append([(p(u,t),(u*(r*w-.005),t*(z1-z0))) for u in (-1,-.667,-.333,0,.333,.667,1)])
            for a,b in zip(rows,rows[1:]):
                for j in range(len(a)-1):
                    pos,uv=zip(a[j],a[j+1],b[j+1],b[j])
                    f.face('amber',pos,shift,uv)
            # Edge stations are coincident with the front grid.
            rim=rows[0][:-1]+[r[-1] for r in rows[:-1]]+rows[-1][:0:-1]+[r[0] for r in rows[:0:-1]]
            back=[(x-thick,y,z) for (x,y,z),_ in rim]
            center=p(0,.5,-thick-.002)
            for j,(corner,_) in enumerate(rim):
                f.face('amber',[corner,rim[j-1][0],back[j-1],back[j]])
                f.face('amber',[center,back[j],back[j-1]])

def band(f,metal,points,width,depth):
    """A swaged strap in a radial plane, continuously swept around a bend."""
    v=np.array(points)
    rows=[]
    for p,tangent in zip(v,np.gradient(v,axis=0)):
        norm=np.cross([0,1,0],tangent)
        norm/=np.linalg.norm(norm)
        lat=np.cross(tangent,norm)
        lat/=np.linalg.norm(lat)
        rows.append([p+.5*(norm*depth*a+lat*width*b) for a,b in
           ((1,-.53),(1,.53),(.55,1),(-.55,1),(-1,.53),(-1,-.53),(-.55,-1),(.55,-1))])
    f.loft(metal,rows)

def cage(f,low,high,*,n=6):
    """Fold the ribs over the corner joints. The guards and apexes share the glass datum."""
    panes(f,low,high,n=n)
    a,b=low
    c,d=high
    for i in range(n):
        with f.at(a=tau*i/n):
            if f.lod:
                f.beam('iron',(b,0,a),(d,0,c),.029)
                continue
            def r(t):return b+(d-b)*t
            def pt(t):return (r(t)+.001,0,a+(c-a)*t)
            band(f,'iron',[pt(t) for t in (0,.16,.5,.84,1)],.029,.026)
            for t in (.096,.904):
                x,y,z=pt(t)
                f.beam('bronze',(x+.008,0,z),(x+.018,0,z),.014,rounds=8)
        if f.lod:continue
        with f.at(a=tau*(i+.5)/n):
            k=cos(pi/n);w=sin(pi/n)
            for s in (-1,1):
                def arc(u):
                    t=.023+.18*u**.84
                    return [k*r(t)+.0033,s*(w*r(t)-.002)*sin(u*pi*.5),a+(c-a)*t]
                band(f,'iron',[arc(u) for u in (0,.15,.33,.5,.667,.84,1.)],.009,.011)
            # Bronze keeper pin through the lower guard.
            f.beam('bronze',(k*b-.003,0,a+.013),(k*b+.012,0,a+.013),.017,rounds=7)

def reflector(f,n=6):
    """Folded brass lining returned into the iron. The front lip and the
    concave face below the hood are visible from the street. The central
    opening remains clear of the glass stiles.
    """
    profile=[(.15,.158),(.14,.16),(.139,.167),(.143,.177),(.147,.179),
             (.155,.179),(.164,.176),(.171,.184),(.179,.204),(.184,.215),
             (.188,.215),(.19,.206),(.176,.177),(.15,.166)]
    if n not in (4,6):raise ValueError('Use a four or six fold reflector')
    game=getattr(f,'profile','source')=='game'
    if n==4:
        profile=[(1.641,.24),(1.631,.236),(1.624,.249),(1.627,.276),
                 (1.631,.302),(1.635,.304),(1.639,.296),(1.641,.261)]
    elif game:
        profile=[(.149,.158),(.139,.163),(.144,.178),(.158,.179),
                 (.173,.189),(.184,.216),(.19,.211),(.174,.174)]
    if game:
        pts=[(cos(tau*j/n),sin(tau*j/n))for j in range(n)]
    else:
        from polish import cut_profile
        # Round the bends of the same six folds as the oil case.
        corners=np.array([(cos(tau*j/n),sin(tau*j/n))for j in range(n)])
        pts=[]
        for j,q in enumerate(corners):
            for t in (0.,.25,.5,.75,1.):
                pts.append(q+(.092 if n==6 else .042)*((1-t)**2*(corners[j-1]-q)+t*t*(corners[(j+1)%n]-q)))
        profile=cut_profile(profile,'bronze')
    rows=[[(x*r,y*r,z) for x,y in pts]for z,r in profile]
    f.loft('bronze',rows+rows[:1],(.365,.437),cap=False)

def lantern(f,wall=False,*,eye=.434):
    if getattr(f,'profile','source')=='game':
        from game_light import lantern as cut
        return cut(f,wall,eye)
    from fittings import hoop
    if not wall:
        f.beam('iron',(0,0,.405),(0,0,.604),.038,rounds=6)
        f.beam('bronze',(0,-.032,.425),(0,.032,.425),.041,rounds=8)
        eye=.443
    # Ring across the bracket. Keep the lower segment buried in the neck.
    radius=(eye-.316+.011)/2
    hoop(f,0,0,.316+radius,radius,.022,'iron')
    if f.lod:
        ring(f,'iron',[(-.217,.13),(-.192,.164),(-.15,.155)])
        ring(f,'iron',[(.145,.177),(.189,.203),(.212,.218),(.291,.058),(.344,.041)])
    else:
        ring(f,'iron',[(-.219,.133),(-.217,.149),(-.212,.154),(-.201,.154),(-.191,.158),(-.187,.165),
          (-.182,.166),(-.177,.16),(-.173,.153),(-.15,.15),(-.147,.146)])
        ring(f,'bronze',[(-.176,.151),(-.174,.157),(-.167,.157),(-.165,.153)])
        ring(f,'iron',[(.143,.171),(.147,.177),(.163,.178),(.17,.183),
           (.174,.187),(.181,.187),(.186,.181)])
        reflector(f)
        ring(f,'iron',[(.177,.166),(.188,.2),(.191,.212),(.195,.219),
           (.202,.22),(.207,.217),(.209,.207),(.211,.195),(.23,.155),
           (.258,.109),(.28,.082),(.295,.074),(.301,.069)])
        for j in range(6):
            with f.at(a=tau*j/6):
                band(f,'bronze',[(x,0,z) for x,z in
                    [(.212,.206),(.192,.211),(.152,.23),(.107,.258),(.08,.28),(.071,.296)]],.008,.009)
        # Pierced upper skirt around the dark chimney.
        f.turn('iron',0,0,[(.293,.05),(.34,.044)])
        for j in range(12):
            with f.at(a=tau*j/12):
                f.box('bronze',.058,0,.316,.009,.009,.043,.002)
        f.turn('iron',0,0,[(.331,.046),(.334,.074),(.341,.073),(.345,.043)])
    # A spun iron oil cup with two raised shoulders. Leave a waist below
    # the undercut lower shoulder and roll the separate brass foot back in.
    if f.lod:
        f.turn('bronze',0,0,[(-.302,.022),(-.29,.031),(-.27,.026),(-.26,.049),(-.25,.042),(-.24,.071),(-.211,.059)],12)
    else:
        f.turn('iron',0,0,[(-.297,.022),(-.283,.022),(-.278,.026),(-.271,.027),(-.267,.037),
        (-.263,.049),(-.256,.049),(-.253,.042),(-.247,.042),(-.242,.067),
        (-.237,.071),(-.229,.071),(-.225,.061),(-.215,.072)])
    if not f.lod:
        f.turn('bronze',0,0,[(-.302,.019),(-.3,.026),(-.296,.032),(-.29,.032),(-.287,.029),(-.285,.021)])
        f.turn('bronze',0,0,[(-.242,.066),(-.239,.073),(-.235,.074),(-.233,.069)])
        f.turn('iron',0,0,[(-.228,.09),(-.226,.103),(-.222,.106),(-.215,.108)])

    cage(f,(-.161,.131),(.157,.156))
    f.socket('light',0,0,0)

def four_light(f):
    """Foot-mounted beacon. Preserve the square foot, wick and lantern socket."""
    if getattr(f,'profile','source')=='game':
        from game_light import four_light as cut
        return cut(f)
    for m,w,h,z in [('bronze',.467,.053,1.149),('iron',.402,.106,1.202),('iron',.444,.057,1.663)]:
        f.box(m,0,0,z,w,w,h,.008)
    with f.at(a=pi/4):
        panes(f,(1.245,.229),(1.647,.229),n=4)
        if not f.lod:reflector(f,4)
        if f.lod:
            ring(f,'iron',[(1.685,.325),(1.724,.342),(1.887,.099),(1.91,.067)],n=4)
        else:
            ring(f,'iron',[(1.685,.315),(1.701,.334),(1.709,.344),(1.721,.344),
              (1.729,.337),(1.739,.31),(1.758,.263),(1.815,.177),(1.879,.101),(1.899,.091),(1.91,.067)],n=4,ease=.042)
            for i in range(4):
                with f.at(a=i*pi/2):
                    band(f,'bronze',[(x,0,z) for x,z in
                        ((.338,1.721),(.306,1.739),(.258,1.758),(.174,1.815),(.099,1.879),(.089,1.899))],.011,.012)
    for j in range(4):
        with f.at(a=j*pi/2):
            f.box('iron',.171,-.17,1.447,.039,.039,.454,.004)
            if f.lod:continue
            for d in [-1,1]:
                y=-.17-d*.0048
                f.beam('iron',(-.158,y,1.446+d*.197),(.158,y,1.446-d*.197),.021,.019,.003)
            f.beam('bronze',(0,-.177,1.446),(0,-.194,1.446),.035,rounds=8)
    f.turn('bronze',0,0,[(1.872,.041),(1.922,.074),(1.938,.073),(1.987,.046),(2.018,.023)],8)
    f.socket('light',0,0,1.445)
