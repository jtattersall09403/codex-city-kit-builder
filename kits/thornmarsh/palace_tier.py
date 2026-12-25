"""Occupied Dres palace tier and fitted crown bearing, in metres.

Origin is the lower threshold, +Y enters the property. The roof is the
next occupied walk datum. A taller pylon stands on two masonry bearings
which continue through the tier to its footing. Door leaves are separate.
"""
from math import ceil, isfinite, pi, sin, hypot, atan2
from dres_bay import BATTER, _skin
from dres_crown import _crest, DEPTH as CROWN_DEPTH
from factor_landing import _masonry, _guard
from quarries import pane

WALL=.76
DECK=.27
GUARD=1.06
STAIR_WIDTH=2.5
STAIR_GOING=.325
MAX_RISE=.175


def profile(height):
    if not isfinite(height) or not 3.2<=height<=4.2:
        raise ValueError('Tier height outside tested lift')
    return height-1.12,height-.54


def stair_dimensions(height,depth):
    n=ceil(height/MAX_RISE)
    run=n*STAIR_GOING
    head=min(1.6,depth-run-.15)
    if head<1.2:
        raise ValueError('Side stair needs a full turning landing')
    return n,run,head


def _box(f,m,x0,x1,y0,y1,z0,z1,hit=True):
    if min(x1-x0,y1-y0,z1-z0)>1e-5:
        f.box(m,(x0+x1)/2,(y0+y1)/2,(z0+z1)/2,
              x1-x0,y1-y0,z1-z0,0,hit)


def _arch(z,r,spring,peak):
    return max(0.,r*(1-(max(0.,z-spring)/(peak-spring))**1.82))


def _bar(f,m,a,b,w,d,*,cap=True):
    """Small straight dressed section with exact cut ends and material UV."""
    basis=f._beam_frame(a,b)
    if basis is None:return
    point,L,axes=basis
    with f.at(*point,axes=axes):
        f.loft(m,[[(-w/2,-d/2,z),(w/2,-d/2,z),(w/2,d/2,z),(-w/2,d/2,z)] for z in (0.,L)],
               cap=cap,wrap=False)


def _fanlight(f,x,radius,spring,peak,sill,y,d):
    """Dark glazing in a cut pointed rebate. Spokes lap the cut perimeter."""
    n=4 if f.lod else 12
    zs=[sill+(peak-sill)*i/n for i in range(n+1)]
    right=[(x+_arch(z,radius,spring,peak),z) for z in zs]
    outline=right+[(2*x-u,z) for u,z in right[-2::-1]]
    f.slab('shadow',outline,y,d)
    yy=y-d/2-.015
    # Lower horizontal bar and six radial members. Each ends in the
    # real masonry rebate; a dark opaque mesh supplies the closed light.
    foot=_arch(sill,radius,spring,peak)
    f.box('oak',x,yy,sill+.022,2*foot,.055,.044,.004)
    for sign in (-1,1):
        for t in ((.37,.68) if f.lod else (.24,.49,.76)):
            z=sill+(peak-sill)*t
            u=x+sign*_arch(z,radius,spring,peak)
            _bar(f,'bronze',(x,yy,sill+.024),(u,yy,z),.027,.034)
    _bar(f,'bronze',(x,yy,sill+.024),(x,yy,peak),.028,.036)
    if not f.lod:
        for side in (-1,1):
            for (u,z),(U,Z) in zip(right,right[1:]):
                _bar(f,'oak',(x+side*(u-x),yy,z),(x+side*(U-x),yy,Z),.046,.052,cap=False)


def _front(f,l,r,x,radius,kind,height):
    spring,peak=profile(height)
    if kind=='arcade':spring-=.56
    elif kind=='window':spring-=.41
    top=height-DECK
    sill=.84 if kind=='window' else 0.
    if not l+.44<x-radius or not x+radius<r-.44:
        raise ValueError('Opening needs seated jambs')
    n=10
    cuts=sorted(set([0.,.58,sill,spring,*[spring+(peak-spring)*i/n for i in range(1,n+1)],top]))
    for lo,hi in zip(cuts,cuts[1:]):
        if hi-lo<1.e-6:continue
        opening=lo>=sill-1.e-6 and hi<=peak+1.e-6
        w=[_arch(z,radius,spring,peak) if opening else 0. for z in (lo,hi)]
        spans=[[(l,x-v) for v in w],[(x+v,r) for v in w]] if opening else [[(l,r)]*2]
        for span in spans:
            f.loft('plaster', [[(a,BATTER*z+.022,z),(b,BATTER*z+.022,z),
                               (b,WALL,z),(a,WALL,z)] for (a,b),z in zip(span,(lo,hi))])
            # Larger lower bore avoids conservative collision obstructing
            # the clear head. Front batter follows each actual course.
            a=max(p[0] for p in span); b=min(p[1] for p in span)
            y=BATTER*(lo+hi)*.5+.022
            if b>a:f.hit((a+b)/2,(y+WALL)/2,(hi+lo)/2,b-a,WALL-y,hi-lo)
    # Real dark splash courses and worn drip ledge, split at each bore.
    ranges=[(l,r)] if sill>.62 else [(l,x-radius),(x+radius,r)]
    for a,b in ranges:
        for j in range(2):
            count=1 if f.lod else max(1,ceil((b-a)/.85))
            for k in range(count):
                w=(b-a)/count
                f.box('splash',a+(k+.5)*w,.073,.145+.29*j,w-.004,.278,.287,.011,
                      exposed=not f.lod)
        f.box('patina',(a+b)/2,.071,.625,b-a,.304,.108,.008,drip=not f.lod)
    # Thick returned voussoirs on the measured pointed shoulder.
    number=10 if not f.lod else 4
    for sign in (-1,1):
        def pt(t,d):
            return (x+sign*(radius+d)*(1-t**1.82),spring+(peak-spring+d*.66)*t)
        for d0,d1,m,projection in ((0.,.24,'oldstone',.14),(.24,.312,'ivory',.09)):
            _skin(f,m,[(x+sign*(radius+d0),sill),(x+sign*(radius+d1),sill),
                       pt(0,d1),pt(0,d0)][::sign],projection,projection+.13)
            for i in range(number):
                t,T=i/number,(i+1)/number
                _skin(f,m,[pt(t,d0),pt(t,d1),pt(T,d1),pt(T,d0)][::sign],
                      projection+(0 if f.lod else .009*sin(i*4.21)),projection+.12)
    # Ribs and individual jamb stones: ensure the darker course reads
    # through the shadow of a full reveal, and keep the same silhouette
    # and volumes in the mid cut. Their bearing is the existing wall face.
    for sign in (-1,1):
        n=1 if f.lod else max(2,ceil((spring-sill)/.45))
        for i in range(n):
            z0=sill+(spring-sill)*i/n
            z1=sill+(spring-sill)*(i+1)/n
            a=x+sign*(radius+.016); b=x+sign*(radius+.228)
            _skin(f,'oldstone',[(a,z0+.004),(b,z0+.004),(b,z1-.004),(a,z1-.004)][::sign],.159,.24)
        z=spring-.045
        f.box('oldstone',x+sign*(radius+.161),BATTER*z-.085,z,.354,.345,.098,.009)
    if kind=='door':
        # Standard separate 1.48 x 2.28 native leaf, behind stone reveal.
        leafW=.75; leafH=2.29; y=.632
        for sign in (-1,1):
            f.box('oak',x+sign*(leafW+.057),y,leafH/2,.114,.255,leafH,.008,True)
            a,b=sorted((x+sign*(leafW+.114),x+sign*radius))
            _box(f,'plaster',a,b,.48,WALL,0.,min(spring,leafH))
            for lo,hi in zip(cuts,cuts[1:]):
                if lo<spring-1.e-6 or lo>=leafH:continue
                hi=min(hi,leafH)
                w=_arch((lo+hi)/2,radius,spring,peak)
                a,b=sorted((x+sign*(leafW+.06),x+sign*w))
                if w>leafW+.06:_box(f,'plaster',a,b,.48,WALL,lo,hi)
        f.box('oak',x,y,leafH+.047,1.72,.26,.094,.009,True)
        hh=peak-leafH
        _fanlight(f,x,radius,spring,peak,leafH,y,.105)
        f.hit(x,y,leafH+hh/2,1.55,.105,hh)
        f.socket('load',x,.70,0)
    elif kind=='window':
        pane(f,x,.493,(sill+spring)/2,2*radius,.073,spring-sill,
             hit=True,visible=1,shift=(.12,.31),bed=.023)
        _fanlight(f,x,radius,spring,peak,spring,.48,.074)
        f.hit(x,.48,(spring+peak)/2,2*radius,.073,peak-spring)
        f.box('patina',x,.17,sill-.06,2*radius+.35,.49,.12,.012,drip=not f.lod)
    else:
        f.socket('arcade',x,.48,0)


def _walls(f,width,depth,height):
    top=height-DECK
    for sign in (-1,1):
        a,b=sorted((sign*width/2,sign*(width/2-WALL)))
        _box(f,'plaster',a,b,WALL,depth-WALL,0,top)
    _box(f,'plaster',-width/2,width/2,depth-WALL,depth,0,top)
    # Upper edge frieze and restrained corner stone bond.
    for y,turn in ((0,0),(depth,pi)):
        with f.at(y=y,a=turn):
            for z,h,m,d in ((height-.48,.16,'oldstone',.32),(height-.32,.125,'madder',.26),
                             (height-.21,.09,'bronze',.30),(height-.085,.17,'oldstone',.35)):
                f.box(m,0,.09 if turn else BATTER*z-.052,z,width,d,h,.009)
    for sign in (-1,1):
        for y in (.22,depth-.22):
            n=3 if f.lod else 7
            for j in range(n):
                z0=.69+(top-.79)*j/n; z1=.69+(top-.79)*(j+1)/n
                f.box('oldstone',sign*(width/2-.16),y,(z0+z1)/2,
                      .36,.34+.11*(j%2),z1-z0-.008,.006,as_course=False)


def _rail(f,a,b,height):
    """Carved open rail: actual apertures, conservative guard collision."""
    L=hypot(b[0]-a[0],b[1]-a[1])
    if L<.3:return
    angle=atan2(b[1]-a[1],b[0]-a[0])
    with f.at((a[0]+b[0])/2,(a[1]+b[1])/2,height,a=angle):
        n=max(1,round(L/1.72))
        f.box('oldstone',0,0,.10,L,.34,.2,.012)
        # Cap stones are bonded over the panel piers. The return is
        # unchanged, and the mid cut keeps all primary bars and apertures.
        if f.lod:f.box('oldstone',0,0,.94,L,.39,.22)
        else:
            for i in range(n):
                left=-L/2+i*L/n;right=left+L/n
                _bar(f,'oldstone',(left+.002,0,.94),(right-.002,0,.94),.22,.39)
        f.box('patina',0,0,.79,L,.31,.11,.009)
        f.hit(0,0,GUARD/2,L,.34,GUARD)
        for j in range(n+1):
            x=-L/2+L*j/n
            f.box('oldstone',x,0,.532,.30,.40,1.064,.012)
            # Physical collar on the pier seat and upper cap.
            if not f.lod:_bar(f,'oldstone',(x,0,.802),(x,0,.878),.32,.40)
        for i in range(n):
            l=-L/2+L*i/n+.15;r=-L/2+L*(i+1)/n-.15
            if r<=l:continue
            # Two closely joined diamond panels share the intermediate
            # stone rib, without creating a disconnected floating bar.
            centers=[l,(l+r)/2,r] if r-l>.65 else [l,r]
            for a,b in zip(centers,centers[1:]):
                for sign in (-1,1):
                    _bar(f,'oldstone',(a,0,.192 if sign>0 else .82),
                           (b,0,.82 if sign>0 else .192),.082,.15,cap=False)
                if not f.lod:_bar(f,'bronze',((a+b)/2,-.073,.452),((a+b)/2,-.073,.56),.108,.052)
            if len(centers)==3 and not f.lod:_bar(f,'oldstone',(centers[1],0,.192),(centers[1],0,.82),.09,.16,cap=False)


def _side_stair(f,width,depth,height):
    n,run,landing=stair_dimensions(height,depth)
    x=width/2+STAIR_WIDTH/2;l,r=x-STAIR_WIDTH/2,x+STAIR_WIDTH/2
    for j in range(n):
        y=j*STAIR_GOING; hi=(j+1)*height/n
        _masonry(f,l,r,y,y+STAIR_GOING,-.116,hi,'flags',exposed=(0,1,3))
        for s in (-1,1):
            if s<0 and j==n-1:continue # top tread meets the roof
            X=x+s*(STAIR_WIDTH/2-.14)
            if not f.lod:
                _guard(f,X-.14,X+.14,y,y+STAIR_GOING,hi)
            else:
                # Same collision and same full volume. Remove the
                # coincident internal cap faces beneath the stone coping.
                A=[(X-.14,y),(X+.14,y),(X+.14,y+STAIR_GOING),(X-.14,y+STAIR_GOING)]
                f.loft('oldstone',[[(*p,z) for p in A] for z in (hi,hi+.78)],cap=False)
                f.face('oldstone',[(*p,hi) for p in A[::-1]])
                f.loft('patina',[[(*p,z) for p in A] for z in (hi+.749,hi+.889)],cap=False)
                f.face('patina',[(*p,hi+.889) for p in A])
                f.hit(X,y+STAIR_GOING/2,hi+.39,.28,STAIR_GOING,.78)
                f.hit(X,y+STAIR_GOING/2,hi+.819,.28,STAIR_GOING,.14)
    _masonry(f,l,r,run,run+landing,-.116,height,'flags',exposed=(1,2,3))
    _rail(f,(r-.17,run),(r-.17,run+landing),height)
    _rail(f,(l,run+landing-.17),(r-.17,run+landing-.17),height)
    f.socket('stair-foot',x,-.55,0)
    f.socket('stair-head',x,run+.55,height)
    return run,run+landing


def tier(f,width=16.,depth=9.6,height=3.4,*,openings=None,pylon_x=3.65,
         pylon_width=8.6,pylon_depth=5.7,stair=True,parapet=True,gallery=False):
    """Occupied tier coupon with actual arcade or native door bores.

    Opening tuples specify centre x, radius and door/window/arcade.
    Pylon piers may be omitted in alternative occupied levels.
    """
    spring,peak=profile(height)
    if not all(map(isfinite,(width,depth))) or not 6.4<=width<=25.6 or depth<4.7:
        raise ValueError('Width/depth outside tested stock')
    if pylon_x is not None and (abs(pylon_x)+pylon_width*.5>width*.5+1.e-6
                                or pylon_depth>=depth-WALL):
        raise ValueError('Pylon outside tier bearing')
    if openings is None:
        openings=[(-5.45,1.03,'door'),(-1.85,1.05,'arcade'),(3.65,1.28,'arcade')] if pylon_x is not None else [(-width*.25,.92,'door'),(width*.25,.70,'window')]
    openings=sorted(openings)
    edges=[-width/2,*[(a[0]+b[0])/2 for a,b in zip(openings,openings[1:])],width/2]
    for (x,r,kind),a,b in zip(openings,edges,edges[1:]):
        if kind not in ('door','window','arcade'):raise ValueError('Unknown opening')
        _front(f,a,b,x,r,kind,height)
    _walls(f,width,depth,height)
    _box(f,'flags',-width/2,width/2,0,depth,-.116,0)
    _box(f,'oldstone',-width/2,width/2,0,depth,height-DECK,height-.084)
    _box(f,'flags',-width/2,width/2,0,depth,height-.084,height)
    if pylon_x is not None:
        h=pylon_width/2;r=pylon_width*.253
        for s in (-1,1):
            a,b=sorted((pylon_x+s*r,pylon_x+s*(h-.09)))
            _box(f,'plaster',a,b,WALL,pylon_depth-.02,0,height-DECK)
        f.socket('pylon-bearing',pylon_x,0,height)
    for x in [-width/2+.45,width/2-.45]:
        # Projecting eaves outlet on the cornice. The future roof-gutter
        # assembly must connect at its seat; no drainage is yet claimed.
        z=height-.08
        f.box('oldstone',x,-.11,z,.31,.71,.11,.012)
        for sign in (-1,1):
            f.box('patina',x+sign*.125,-.11,z+.11,.06,.71,.15,.005)
        f.box('oldstone',x,-.41,z-.22,.42,.26,.12,.008)
        f.box('splash',x,-.025,z-.43,.24,.29,.35,.008)
    access=_side_stair(f,width,depth,height) if stair else None
    if parapet:
        front=(-width/2+.14,width/2-.14)
        if pylon_x is not None:
            m=pylon_width/2;clear=pylon_width*.253
            runs=[(front[0],pylon_x-m+.12),
                  (pylon_x-clear+.05,pylon_x+clear-.05),
                  (pylon_x+m-.12,front[1])]
        else:runs=[front]
        for a,b in runs:
            if b>a+.3:_rail(f,(a,.18),(b,.18),height)
        _rail(f,(-width/2+.18,.18),(-width/2+.18,depth-.18),height)
        _rail(f,(-width/2+.18,depth-.18),(width/2-.18,depth-.18),height)
        for a,b in ((.18,access[0]-.18),(access[1],depth-.18)) if access else ((.18,depth-.18),):
            if b>a+.3:_rail(f,(width/2-.18,a),(width/2-.18,b),height)
    if gallery:
        # Upper range shade over an actual occupied gallery.
        for j in range(4):
            x=-width/2+.27+j*(width-.54)/3
            f.box('oak',x,-1.1,1.48,.21,.21,2.96,.01,True)
            f.beam('oak',(x,-1.1,2.43),(x,-.21,2.97),.152,.168,.008)
            f.box('oldstone',x,-1.1,.13,.31,.31,.26,.01,True)
            # Fixed capitals and twin carved knee braces join actual wood.
            f.box('oak',x,-1.1,2.69,.33,.34,.19,.018)
            f.box('bronze',x,-1.1,2.54,.245,.246,.038,.006)
            # Joined cap plate and small raised keyed timber carving.
            if not f.lod:
                f.box('oak',x,-1.1,2.79,.37,.37,.076,.005)
                for u in (-.09,.09):
                    f.box('shadow',x+u,-1.274,2.69,.104,.027,.088)
                    f.box('bronze',x+u,-1.292,2.70,.061,.023,.053)
            for sign in (-1,1):
                f.beam('oak',(x,-1.1,2.41),(x+min(.37,width/2-abs(x)-.045)*sign,-1.1,2.91),.112,.123,.009)
        f.box('oak',0,-1.1,3.,width,.18,.23,.009,True)
        # Visible longitudinal soffit joists, no new decorative sockets
        # unless rooted to the timber frame. Actual occupied canopy volume
        # stays unchanged in both cuts.
        for i in range(max(2,round(width/(.58 if not f.lod else 1.15)))+1):
            count=max(2,round(width/(.58 if not f.lod else 1.15)))
            x=-width/2+width*i/count
            f.beam('oak',(x,-1.28,2.91),(x,.21,3.21),.08,.098,.005)
            if not f.lod:
                f.box('oak',x,-1.245,2.905,.13,.19,.12,.005)
                f.box('oak',x,-1.223,2.844,.105,.14,.046,.005)
        f.loft('smoked',[[(-width/2,-1.37,2.94+dz),(width/2,-1.37,2.94+dz),
                          (width/2,.25,3.28+dz),(-width/2,.25,3.28+dz)] for dz in (-.125,0)])
        # Rotated slab axes: the wide dimension must stay across the
        # gallery, the slope follows Y/Z only (hit_beam's automatic roll
        # would turn the wide dimension into a vertical obstruction).
        L=hypot(1.62,.34); c=1.62/L;v=.34/L
        with f.at(0,-.56,3.05,axes=((1,0,0),(0,c,-v),(0,v,c))):
            f.hit(0,0,0,width,L,.125)
    f.socket('room',0,depth-.96,0)
    f.socket('court',0,depth-.96,height)


def pylon(f,width=8.6,depth=5.7,height=15.3):
    """Tall fitted crest arch; existing bronze crest reused unchanged."""
    if not all(map(isfinite,(width,depth,height))) or not 6.8<=width<=9.6 or not 4.7<=depth<=6.4 or not 12.4<=height<=16.:
        raise ValueError('Pylon proportions outside tested range')
    offset=height-11.694; body_top=9.57+offset
    peak=body_top-2.8; spring=2.65
    base=.253*width;pad=.27;half=width*.5-.09
    taper=(half-1.99)/body_top
    batter=max(.035,(depth-3.5-2*pad)/(2*body_top))
    def bore(z):
        return max(0.,base*(1-(max(0.,z-spring)/(peak-spring))**1.90))
    def outer(z):return half-taper*z
    def ring(z,a,b):
        y=pad+batter*z
        return [(a,y,z),(b,y,z),(b,depth-y,z),(a,depth-y,z)]
    levels=[0.,.46,.82,spring,*[spring+(peak-spring)*i/16 for i in range(1,17)]]
    for sign in (-1,1):
        f.loft('plaster',[[(sign*x,y,z) for x,y,z in ring(z,bore(z),outer(z))][::sign] for z in levels])
        for lo,hi in zip(levels,levels[1:]):
            m=(lo+hi)/2;a=bore(lo);b=outer(hi);y=pad+batter*m
            if b>a:f.hit(sign*(a+b)/2,depth/2,m,b-a,depth-2*y,hi-lo)
    f.loft('plaster',[ring(z,-outer(z),outer(z)) for z in (peak,peak+1.2,body_top)])
    f.hit(0,depth/2,(peak+body_top)/2,2*outer(body_top),depth-2*(pad+batter*body_top),body_top-peak)
    # Exact battered cladding operation from original Dres crown. Shear
    # applies only to visual cut surfaces; collision is independent above.
    axes=((1,0,0),(0,1,batter-BATTER),(0,0,1))
    for turn,y in ((0,0),(pi,depth)):
        with f.at(0,y,0,a=turn):
            for sign in (-1,1):
                def pt(t,d):
                    return (sign*(base+d)*(1-t**1.90),spring+(peak-spring+1.28*d)*t)
                with f.at(y=pad,axes=axes):
                    for m,a,b,projection in (('oldstone',-.025,.18,.19),
                                               ('shadow',.18,.27,.115),
                                               ('ivory',.27,.58,.172)):
                        _skin(f,m,[(sign*(base+a),0),(sign*(base+b),0),pt(0,b),pt(0,a)][::sign],projection,projection+.12)
                        n=8 if f.lod else 16
                        for i in range(n):
                            t,T=i/n,(i+1)/n
                            _skin(f,m,[pt(t,a),pt(t,b),pt(T,b),pt(T,a)][::sign],
                                      projection+(0 if f.lod else .008*sin(i*3.14)),projection+.12)
                w=half-base
                for j in range(2):
                    f.box('splash',sign*(base+w/2),pad+.09,.205+j*.39,w-.06,.35,.39,.013,
                          exposed=not f.lod)
                f.box('oldstone',sign*(base+w/2),pad+.09,.842,w-.08,.49,.16,.012,drip=not f.lod)
                with f.at(y=pad,axes=axes):
                    for j,x in enumerate((1.28,1.68)):
                        z=body_top-1.40; d=.17-.025*j
                        _skin(f,'shadow',[(sign*(x-d),z),(sign*(x+d),z),(sign*x,z+.34)][::sign],.045,.082)
    # Horizontal ashlar bands with matched mitres on all four tapered
    # facades. Each strip is seated against the actual wall plane; the
    # archivolt cuts each run short, preserving the passage and trim.
    rails=[(body_top*.40,.40,True),(body_top*.68,.18,False)]
    def side_plane(f,z,m,a,b,sign):
        l,r=a,b
        if r<=l:return
        f.loft(m,[[(sign*x,y,Z) for x,y in [(outer(Z)-.045,l),(outer(Z)+.04,l),
              (outer(Z)+.04,r),(outer(Z)-.045,r)]][::sign] for Z in z],wrap=False)
    for center,h,ornament in rails:
        lo,hi=center-h/2,center+h/2
        # At each cut the outer arch lip is taken from its profile.
        t=max(0.,(lo-spring)/(peak-spring+1.28*.58))
        wall_start=(base+.58)*(1-t**1.90)+.032
        ends=[(wall_start,outer(hi)+.035)]
        for turn,yy in ((0,0),(pi,depth)):
            with f.at(0,yy,0,a=turn):
                with f.at(y=pad,axes=axes):
                    for sign in (-1,1):
                        a,b=ends[0]
                        if b-a<=.09:continue
                        for zl,zh,pro,m in ((lo,hi,.052,'oldstone'),(lo-.064,lo,.087,'ivory'),(hi,hi+.064,.087,'ivory')):
                            # Constant end short of taper at high course.
                            end=outer(zh)+.04
                            _skin(f,m,[(sign*a,zl),(sign*end,zl),
                                       (sign*end,zh),(sign*a,zh)][::sign],pro,pro+.08)
                        if ornament:
                            count=max(1,round((b-a)/.28)); step=(b-a)/count
                            for i in range(count):
                                u=a+(i+.5)*step; dx=step*.44
                                outline=[(sign*(u-dx),center),(sign*u,lo+.023),
                                         (sign*(u+dx),center),(sign*u,hi-.023)][::sign]
                                if f.lod:f.face('shadow',[(X,Z*BATTER-.066,Z) for X,Z in outline])
                                else:_skin(f,'shadow',outline,.066,.031)
                                # Outer crest on each facing diamond.
                                if not f.lod:
                                    _skin(f,'bronze',[(sign*(u-dx*.44),center),(sign*u,center-.057),
                                         (sign*(u+dx*.44),center),(sign*u,center+.057)][::sign],.078,.018)
        for sign in (-1,1):
            a=pad+batter*hi-.04;b=depth-a
            for zl,zh,m in ((lo,hi,'oldstone'),(lo-.064,lo,'ivory'),(hi,hi+.064,'ivory')):
                side_plane(f,(zl,zh),m,a,b,sign)
            if ornament:
                count=max(1,round((b-a)/.40)); step=(b-a)/count
                for i in range(count):
                    y=a+(i+.5)*step; d=step*.36
                    # Set the diagonal faces on the shared battered
                    # side surface. Add only 12mm raised relief.
                    outline=[(y-d,center),(y,lo+.07),(y+d,center),(y,hi-.07)]
                    if f.lod:f.face('shadow',[(sign*(outer(z)+.051),u,z) for u,z in outline][::sign])
                    else:f.loft('shadow',[[(sign*(outer(z)+q),u,z) for u,z in outline][::sign]
                                         for q in (.032,.051)],wrap=False)
                    if not f.lod:
                        f.loft('bronze',[[(sign*(outer(z)+q),u,z) for u,z in [
                            (y-d*.4,center),(y,center-.056),(y+d*.4,center),(y,center+.056)]][::sign]
                                         for q in (.045,.059)],wrap=False)
    with f.at(0,depth*.5-CROWN_DEPTH*.5,offset):
        _crest(f)
    for yy,sign in ((depth*.5-1.79,-1),(depth*.5+1.79,1)):
        for i in range(7):
            u=(i-3)*.50; zz=body_top-.13
            # Cut insets; keep short individual bars to avoid concave
            # fan tessellation and preserve the measured crown bearing.
            f.box('shadow',u,yy,zz-.12,.36,.05,.235,.005)
            for xx,z,w,h in ((u,zz-.25,.36,.04),(u-.16,zz-.13,.04,.20),
                             (u+.16,zz-.13,.04,.20),(u+.035,zz+.005,.25,.04),
                             (u,zz-.145,.04,.12),(u+.05,zz-.18,.10,.04)):
                # A 4cm relief bar sits over 12m above the street; its
                # direct prism survives the LOD without bevel microtriangles.
                depth=.08; Y=yy+sign*.021
                f.loft('oldstone',[[ (xx-w/2,Y-depth/2,Z),
                                      (xx+w/2,Y-depth/2,Z),
                                      (xx+w/2,Y+depth/2,Z),
                                      (xx-w/2,Y+depth/2,Z)] for Z in (z-h/2,z+h/2)],wrap=False)
    f.socket('entry',0,0,0)
    f.socket('exit',0,depth,0,pi)
