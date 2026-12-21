"""Supported exterior plinth and access for a deep row of Thorn factor shops.

Native Factor axes: local x follows the continuous 6.4 m frontage bays;
+y goes into the property, the threshold and common landing are at z=0.
Depths are measured from the facade. The footing overlaps the bottom of
the existing 116 mm door and floor slabs by 16 mm. The stair descends
along -y from an opening in the front edge of the landing.
Keep a parapet at a drop and omit it where an adjoining deck is level.
"""
from math import ceil, isfinite

BAY = 6.4
PITCH = .325
MAX_RISE = .175
WIDTH = 2.
FOOT = 1.30
CHEEK = .29
BURIED = .38


def measures(depths=(6.4,5.6,4.), rise=1.615, apron=2.1, stair_x=-4.8):
    """Exact local plan and step data, independent of detail level."""
    ds = tuple(float(d) for d in depths)
    if not ds or any(not isfinite(d) or d<3.2 for d in ds):
        raise ValueError('Provide occupied depth for each bay')
    if not isfinite(rise) or not 0.2 <= rise <= 4.2:
        raise ValueError('Rise outside tested exterior range')
    if not isfinite(apron) or not 1.6 <= apron <= 4.:
        raise ValueError('A clear landing is required')
    half = BAY*len(ds)/2
    if not isfinite(stair_x) or abs(stair_x)+WIDTH/2 > half-.02:
        raise ValueError('Stair must fit inside the apron edge')
    count = ceil(rise/MAX_RISE)
    run = PITCH*count
    return dict(depths=ds, rise=float(rise), apron=float(apron), half=half,
                count=count, run=run, riseEach=rise/count, pitch=PITCH,
                plinths=[(-half+i*BAY,-apron,-half+(i+1)*BAY,d)
                         for i,d in enumerate(ds)],
                apronBounds=(-half,-apron,half,0.),
                stairBounds=(stair_x-WIDTH/2,-apron-run-FOOT,
                             stair_x+WIDTH/2,-apron),
                stairClearWidth=WIDTH-2*CHEEK, stairX=float(stair_x),
                floor=-rise, foot=FOOT, bottom=-rise-BURIED)


def _masonry(f,x0,x1,y0,y1,lo,hi,top_material=None, *, exposed=(0,1,2,3)):
    """Continuous stone bearing bed with individual exposed wall courses.

    No collision box extends beyond the authored bounds. Adjacent treads
    and the threshold touch in the packed visual stream and the box stream.
    Courses terminate at the actual step and corner, with the solid core
    left behind their joints. Near and mid share the same walk planes.
    """
    if min(x1-x0,y1-y0,hi-lo)<.004:
        return
    x,y = (x0+x1)/2,(y0+y1)/2
    w,d,h = x1-x0,y1-y0,hi-lo
    f.hit(x,y,(hi+lo)/2,w,d,h)
    # One collision hull per bearing bed, including the cap. Material
    # changes split rendering only. The surface cap is exactly level.
    cap = min(.108,h/4) if top_material else 0.
    body_top = hi-cap
    if f.lod:
        f.box('oldstone',x,y,(body_top+lo)/2,w,d,body_top-lo)
    else:
        # Recessed return behind broken joints, not behind floors.
        inset = min(.012,w/10,d/10)
        f.box('oldstone',x,y,(body_top+lo)/2,w-2*inset,d-2*inset,body_top-lo)
        # Reuse exposed front bevels only. A course inside the adjacent
        # plinth, or the back of each stone buried in its core, cannot
        # acquire a second surface merely because the near cut is used.
        sides = ((w,lambda u,v,h:(x0+u,y0+v,h)),
                 (d,lambda u,v,h:(x1-v,y0+u,h)),
                 (w,lambda u,v,h:(x1-u,y1-v,h)),
                 (d,lambda u,v,h:(x0+v,y1-u,h)))
        n = max(1,ceil((body_top-lo)/.29))
        h0=(body_top-lo)/n
        for i in range(n):
            a,b=lo+i*h0,lo+(i+1)*h0
            course='splash' if b<hi-.32 and i%3!=2 else 'oldstone'
            for side,(length,point) in enumerate(sides):
                if side not in exposed:continue
                k=max(1,ceil(length/.92))
                starts=[0.,*[length*(j+.5*(i%2))/k for j in range(1,k)],length]
                for j,(u,v) in enumerate(zip(starts,starts[1:])):
                    m=course if (i+j)%5 else 'oldstone'
                    l,r=u+.002,v-.002
                    bot,top=a+.0015,b-.0015
                    bevel=min(.006,(r-l)/6,(top-bot)/6)
                    # Front ring and tangent return into the backing plane.
                    # The outer skin has no rear face inside the core.
                    back=[point(l,inset,bot),point(r,inset,bot),
                          point(r,inset,top),point(l,inset,top)]
                    front=[point(l+bevel,0.,bot+bevel),point(r-bevel,0.,bot+bevel),
                           point(r-bevel,0.,top-bevel),point(l+bevel,0.,top-bevel)]
                    f.face(m,front)
                    for k2 in range(4):
                        j2=(k2+1)%4
                        f.face(m,[back[k2],back[j2],front[j2],front[k2]])
    if top_material:
        # Continuous underside and top plane remain across the paver seams
        # in the near skin. Keep the cap at the threshold datum.
        f.box(top_material,x,y,hi-cap/2,w,d,cap)
        if not f.lod:
            f.box('patina',x,y0+.025,hi-cap-.023,w,.05,.045,.005,
                  as_course=False)


def _guard(f,x0,x1,y0,y1,deck):
    """Low solid stone parapet, flush inside the support edge."""
    if min(x1-x0,y1-y0)<.004:return
    x,y=(x0+x1)/2,(y0+y1)/2
    w,d=x1-x0,y1-y0
    f.box('oldstone',x,y,deck+.39,w,d,.78,.012,True)
    f.box('patina',x,y,deck+.819,w,d,.14,.009,True)


def landing(f, *, depths=(6.4,5.6,4.), rise=1.615, apron=2.1,
            stair_x=-4.8, guard=False):
    """Emit the supported deck, foundation and descending stair.

    A neighbouring level paved court needs an open joint (guard=False);
    use guard=True along an exposed outer edge. Ground beyond the lower pad
    is a distinct site join. The stair cheeks are always built.
    """
    m=measures(depths,rise,apron,stair_x)
    half=m['half']; lo=m['bottom']; nz=m['riseEach']; n=m['count']
    sx=m['stairX']; y=-apron; run=m['run']; w=WIDTH/2
    # One continuous upper walking surface across all bay seams.
    _masonry(f,-half,half,y,0.,lo,0.,'flags',exposed=(0,1,3))
    # Keep street surface clear at the door slab. Do not put a second
    # coincident floor through the existing thresholds or occupied floors.
    for i,d in enumerate(m['depths']):
        x0=-half+BAY*i
        # Back and outer corner only. Side faces exposed by depth steps
        # need a full-length cut because the core of the shorter bay
        # buries the initial section. Keep the visible return in place.
        visible=(2,)+(tuple([3]) if i==0 or d>m['depths'][i-1] else ())+(tuple([1]) if i==len(m['depths'])-1 or d>m['depths'][i+1] else ())
        _masonry(f,x0,x0+BAY,0.,d,lo,-.100,exposed=visible)
        f.socket('shop-landing',x0+BAY/2,-.75,0.)
    # Continuous butt joints between treads. Their depth extends to the
    # actual plinth bottom, avoiding hanging stone over open terrain.
    for j in range(n):
        hi=-(j+1)*nz
        a,b=y-(j+1)*PITCH,y-j*PITCH
        _masonry(f,sx-w,sx+w,a,b,lo,hi,'flags',exposed=(0,1,3))
        for sign in (-1,1):
            x=sx+sign*(w-CHEEK/2)
            _guard(f,x-CHEEK/2,x+CHEEK/2,a,b,hi)
    y0=y-run
    _masonry(f,sx-w,sx+w,y0-FOOT,y0,lo,-rise,'flags')
    if guard:
        _guard(f,-half,sx-w,y,y+.25,0.)
        _guard(f,sx+w,half,y,y+.25,0.)
        for side in (-1,1):
            x=side*(half-.125)
            _guard(f,x-.125,x+.125,y,0.,0.)
    f.socket('stair-head',sx,y+.45,0.)
    f.socket('stair-foot',sx,y0-FOOT/2,-rise)
