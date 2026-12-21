"""Enclosed backs for the six-metre Dres merchants' frontage.

Use the Factor pivot, without altering the load socket or the wall face.
A neighbour's depth declares a joint along the exact x=±3.2 m plane.
Both halves bear on that plane; only the exposed part receives weather
courses. The rear facade and coping never exceed the reserved depth.
"""
from math import isfinite, pi
from dres_bay import REAR
from house import BAY, RISE
from quarries import pane

H = 2 * RISE + .56
REAR_WALL = .64
PARTY = .24
END = .46
TOP = 6.872
SILL = .116
DRAIN = (-.126,.126,6.780,7.085)


def _depth(value):
    if not isfinite(value) or not 3.6 <= value <= 12.8:
        raise ValueError("Factor needs 3.6 to 12.8 metres behind its weather face")
    return float(value)


def _solid(f, m, x0, x1, y0, y1, z0, z1):
    """Unbevelled contact planes, with identical collision and both cuts."""
    f.box(m, (x0+x1)/2, (y0+y1)/2, (z0+z1)/2,
          x1-x0, y1-y0, z1-z0, hit=True)


def _coping(f,x0,x1,y0,y1,along_x):
    # Full conservative collision; near joints have a buried bedding course.
    # A single mid cap retains the profile and the continuous material.
    h=.148
    x,y=(x0+x1)/2,(y0+y1)/2
    w,d=x1-x0,y1-y0
    if f.lod:
        f.box('oldstone',x,y,7.363,w,d,h,0,True)
        return
    n=max(1,round((w if along_x else d)/.68))
    f.hit(x,y,7.363,w,d,h)
    f.box('oldstone',x,y,7.35,w-.008,d-.008,.122,0,as_course=False)
    lo,hi=(x0,x1) if along_x else (y0,y1)
    length=(hi-lo)/n
    for j in range(n):
        at=lo+(j+.5)*length
        f.box('oldstone',at if along_x else x,y if along_x else at,7.363,
              length-.006 if along_x else w,d if along_x else length-.006,
              h,.004,as_course=False)


def _quoins(f,side,depth):
    # Stone bond returns around the corner of the recessed rear body.
    # Alternate widths within the reserved lot; the projection is 42 mm.
    for low,high in ((.675,3.255),(3.405,6.599)):
        n=2 if f.lod else 7
        step=(high-low)/n
        for j in range(n):
            z=low+(j+.5)*step
            r=.28 if j%2 else .39
            f.box('oldstone',side*(BAY-.075-r/2),depth-.163,z,r,.098,
                  step-.008,.004,as_course=False)
            f.box('oldstone',side*(BAY-.085),depth-.164-r/2,z,.168,r,
                  step-.008,.004,as_course=False)


def _end_wall(f, sign, y0, y1, exposed):
    if y1-y0 < 1e-6:
        return
    width = END if exposed else PARTY
    outside = sign * BAY
    inside = sign * (BAY-width)
    x0,x1 = sorted((outside,inside))
    if not exposed:
        _solid(f,'ochre',x0,x1,y0,y1,0,H)
        _coping(f,x0,x1,y0,y1,False)
        return
    # The continuous core remains behind the sloping weather courses.
    edge = sign*(BAY-.116)
    _solid(f,'ochre',*sorted((edge,inside)),y0,y1,0,H)
    # The face is solid, not a decal or a second unbound surface on the core.
    levels = [0,.6,1.18,3.4,6.62,H]
    def ring(z):
        a = sign * (BAY-.116*(z/H))
        return [(x,y,z) for x,y in ((a,y0),(edge,y0),(edge,y1),(a,y1))][::-sign]
    f.loft('ochre',[ring(z) for z in levels])
    for lo,hi in zip(levels,levels[1:]):
        a = sign * (BAY-.116*((lo+hi)/2/H))
        if abs(a-edge) > 1e-6:
            f.hit((a+edge)/2,(y0+y1)/2,(lo+hi)/2,
                  abs(a-edge),y1-y0,hi-lo)
    run = y1-y0
    # A returned stone plinth and two bands, entirely inside the plot.
    for z,h,m,inset,thickness in [
        (.25,.5,'splash',.086,.164),
        (.554,.108,'patina',.086,.164),
        (3.33,.13,'oldstone',.072,.142),
        (6.67,.126,'patina',.095,.19),
        (6.811,.16,'madder',.102,.186),
        (6.932,.084,'bronze',.102,.192)]:
        f.box(m,sign*(BAY-inset),(y0+y1)/2,z,thickness,run,h,.009)
    # Cap spans the weather face, core and roof edge; carry to front sill.
    _coping(f,x0,x1,y0,y1,False)


def _rear_wall(f,depth,neighbours):
    # Wall rear face in an outward-facing local frame. The 64 cm thick
    # wall includes a deep rebate and a glazed pierced opening at each lift.
    moments=[(1.18,2.21),(RISE+1.18,RISE+2.21)]
    x0,x1=[side*(BAY-.115 if n is None or n<=depth-REAR_WALL else BAY)
           for side,n in zip((-1,1),neighbours)]
    mid=(x0+x1)*.5
    width=x1-x0
    for side,x,n in zip((-1,1),(x0,x1),neighbours):
        if n is not None and n>depth-REAR_WALL:
            continue
        # The corner return closes the rear thickness inside its side plane.
        # Body is recessed behind the plinth and the terminal courses.
        y0=depth-REAR_WALL
        inner=side*(BAY-.075)
        _solid(f,'ochre',*sorted((x,inner)),y0,depth-.164,0,H)
        for lo,hi in ((.668,3.265),(3.395,6.607)):
            _solid(f,'ochre',*sorted((inner,side*BAY)),y0,depth-.164,lo,hi)
        for z,y,L,h,m in [
            (.28,(y0+depth-.009)/2,REAR_WALL-.009,.56,'splash'),
            (.603,(y0+depth-.009)/2,REAR_WALL-.009,.112,'patina'),
            (3.33,(y0+depth-.032)/2,REAR_WALL-.032,.13,'oldstone'),
            (6.67,(y0+depth-.004)/2,REAR_WALL-.004,.126,'patina'),
            (6.811,(y0+depth-.032)/2,REAR_WALL-.032,.16,'madder'),
            (6.932,(y0+depth-.031)/2,REAR_WALL-.031,.084,'bronze'),
            (7.363,(y0+depth)/2,REAR_WALL,.148,'oldstone')]:
            f.box(m,side*(BAY-.059),y,z,.118,L,h,.008 if z in (.603,7.363) else 0,
                  hit=z>7.,as_course=False)
        _solid(f,'ochre',*sorted((x,side*(BAY-.06))),y0,depth-.164,6.607,H)
        _quoins(f,side,depth)

    windows=[-1.63,1.63]
    half=.33
    dx,dX,dz,dZ=DRAIN
    xs=sorted([x0,windows[0]-half,windows[0]+half,dx,dX,windows[1]-half,windows[1]+half,x1])
    ys=[depth-REAR_WALL,depth-.164]
    zs=sorted([0,*moments[0],*moments[1],dz,dZ,H])
    voids=[(x-half,x+half,lo,hi) for x in windows for lo,hi in moments]+[DRAIN]
    # A continuous wall grid with the high scupper actually pierced.
    # All adjacent cells share displaced edge vertices exactly.
    for i,(z,Z) in enumerate(zip(zs,zs[1:])):
        occupied=[]
        for j,(a,b) in enumerate(zip(xs,xs[1:])):
            opening=any(a>=l-1e-8 and b<=r+1e-8 and z>=lo-1e-8 and Z<=hi+1e-8
                        for l,r,lo,hi in voids)
            if opening:
                for x,sign in ((a,1),(b,-1)):
                    f.face('ochre',[(x,ys[0],z),(x,ys[1],z),
                                   (x,ys[1],Z),(x,ys[0],Z)][::sign])
                for h,sign in ((z,1),(Z,-1)):
                    f.face('ochre',[(a,ys[0],h),(b,ys[0],h),
                                   (b,ys[1],h),(a,ys[1],h)][::sign])
                continue
            for y,sign in ((ys[0],-1),(ys[1],1)):
                f.face('ochre',[(a,y,z),(a,y,Z),(b,y,Z),(b,y,z)][::sign])
            if i in (0,len(zs)-2):
                h,sign=(zs[0],-1) if i==0 else (zs[-1],1)
                f.face('ochre',[(a,ys[0],h),(b,ys[0],h),
                               (b,ys[1],h),(a,ys[1],h)][::sign])
            if occupied and abs(occupied[-1][1]-a)<1e-8:
                occupied[-1][1]=b
            else:
                occupied.append([a,b])
        for x,sign in ((x0,-1),(x1,1)):
            f.face('ochre',[(x,ys[0],z),(x,ys[1],z),
                           (x,ys[1],Z),(x,ys[0],Z)][::sign])
        for a,b in occupied:
            f.hit((a+b)/2,sum(ys)/2,(z+Z)/2,b-a,ys[1]-ys[0],Z-z)
    # Mouth, not a faux black square: collar leaves a clear aperture into
    # the roof trough. The wall hole and cornice slots persist at mid.
    cy=depth-.117
    for sign in (-1,1):
        f.box('oldstone',sign*(dX+.045),cy,(dz+dZ)/2,.090,.19,dZ-dz+.08,.006,as_course=False)
    for z in (dz-.04,dZ+.04):
        f.box('oldstone',0,cy,z,2*dX+.18,.19,.08,.006,as_course=False)
    f.socket('rear-drain',0,depth-.022,dz,pi)
    for lo,hi in moments:
        for x in windows:
            # Actual cut, fixed infill and raised brow. Player cannot pass
            # through a decorative rear window. Daylight rendering still
            # treats the glazing as a material until native engine fitting.
            pane(f,x,depth-.407,(lo+hi)/2,2*half+.034,.084,hi-lo+.034,
                 hit=True,visible=1,shift=(.15,.24),bed=.023)
            for s in (-1,1):
                f.box('oldstone',x+s*(half+.059),depth-.192,(lo+hi)/2,
                      .133,.284,hi-lo+.024,.012)
            f.box('patina',x,depth-.163,lo-.056,1.026,.303,.136,.015,drip=True)
            f.box('oldstone',x,depth-.185,hi+.035,.89,.281,.117,.012)
            for z,v in ([(hi+.20,.196)] if f.lod else [(hi+.20,.196),(hi+.34,.10)]):
                f.box('ochre',x,depth-.163,z,v,.076,.112,.006)
            f.box('bronze',x,depth-.344,(lo+hi)/2,.046,.055,hi-lo,.006)
            f.box('oak',x,depth-.342,(lo+hi)/2,2*half,.052,.054,.006)
    # Thick foot, worn ledge, subdued colour cornice and a full coping.
    for z,h,m,y,d in [
        (.28,.56,'splash',depth-.233,.448),
        (.603,.112,'patina',depth-.238,.458),
        (3.33,.13,'oldstone',depth-.222,.38),
        (6.67,.126,'patina',depth-.267,.526),
        (6.811,.16,'madder',depth-.252,.438),
        (6.932,.084,'bronze',depth-.263,.486),
        (7.363,.148,'oldstone',depth-.328,.656)]:
        # Rear ends meet the side caps rather than overhanging the plot.
        if m=='splash' and not f.lod:
            n=4
            for j in range(n):
                f.box(m,x0+(j+.5)*width/n,y,z,width/n-.006,d,h,.012,
                      exposed=True)
            # Seal the fine recesses between the ashlar blocks.
            f.box('oldstone',mid,y-.06,z,width,d-.132,h)
        elif z>7.:
            _coping(f,x0,x1,y-d/2,y+d/2,True)
        elif z+h/2>dz and z-h/2<dZ:
            # Interrupt the decorative band for the scupper opening.
            for a,b in ((x0,dx),(dX,x1)):
                f.box(m,(a+b)/2,y,z,b-a,d,h,.01)
            for low,hi in ((z-h/2,min(dz,z+h/2)),(max(dZ,z-h/2),z+h/2)):
                if hi>low:
                    f.box(m,0,y,(low+hi)/2,2*dX,d,hi-low,.006)
        else:
            f.box(m,mid,y,z,width,d,h,.01)


def _floors(f,depth):
    # Foundation supplied separately. The underside equals the Factor sill.
    _solid(f,'oldstone',-BAY,BAY,REAR,depth,-SILL,0)
    x = BAY-.156
    end = depth-.322
    # Upper lift deck seats into every side wall. Floor top remains a datum.
    _solid(f,'oldstone',-x,x,REAR,end,RISE-.28,RISE-.039)
    _solid(f,'oak',-x,x,REAR,end,RISE-.039,RISE)
    for a in (() if f.lod else (-2.16,-1.08,0,1.08,2.16)):
        f.beam('oak',(a,REAR,RISE-.32),(a,end,RISE-.32),.164,.196,.008)
    # Flat terraced roof, slight fall towards a stone trough at the back.
    # No roof access has been authored: the roof is closed.
    y0,y1=REAR,end
    def plane(y):
        return TOP-.092*(y-y0)/(y1-y0)
    for j in range(4 if not f.lod else 2):
        n=4 if not f.lod else 2
        a,b=-x+2*x*j/n,-x+2*x*(j+1)/n
        # No exposed strip at joints; the shared contact is exact.
        f.loft('flags',[[(u,y,plane(y)+z) for u,y in ((a,y0),(b,y0),(b,y1),(a,y1))]
                        for z in (-.21,0)])
    # Slightly stepped conservative roof collision follows the slab, with
    # no false obstruction in the occupied storey below it.
    for k in range(4):
        y,Y=y0+(y1-y0)*k/4,y0+(y1-y0)*(k+1)/4
        f.hit(0,(y+Y)/2,plane((y+Y)/2)-.105,2*x,Y-y,.21)
    # The trough joins the central open rear scupper. Water beyond the
    # building is a site drainage decision.
    for side in (-1,1):
        f.box('oldstone',side*(x+DRAIN[1])/2,y1-.079,plane(y1)+.023,
              x-DRAIN[1],.155,.069,.01)
    f.box('patina',0,y1-.255,plane(y1)+.005,2*x,.068,.031,.005)


def back(f, depth, left=None, right=None):
    """Build a complete rear shell. Neighbour arguments are local left/right."""
    d = _depth(depth)
    neighbours = [_depth(n) if n is not None else None for n in (left,right)]
    end = d-REAR_WALL
    _floors(f,d)
    for side,other in zip((-1,1),neighbours):
        cut = REAR if other is None else min(end,other)
        _end_wall(f,side,REAR,cut,False)
        _end_wall(f,side,cut,end,True)
    _rear_wall(f,d,neighbours)
    # Interior binding and back boundary datums, separate from load door.
    # Each half has floor planes on which later room-specific furnishing
    # and a measured internal stair can be planned.
    for level,z in enumerate((0,RISE)):
        f.socket('back-floor-'+str(level),0,(REAR+end)/2,z)
    f.socket('rear-bearing',0,d,0,pi)
