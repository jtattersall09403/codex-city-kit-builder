"""Original old foundation stock: a later wall rests on surviving ashlar.
Local metres, x end planes ±3.2, street at z=0, drain falls toward -Y.
These are modular historical interpretations; no claimed named ancient site.
The drainage bore is continuous in visual and collision mesh. The stripwise
conservative collision keeps small-object access, not a human navigation route.
"""
from math import sin,pi
from functools import partial

SPAN=6.4
HALF=SPAN/2
FOOT=.74
TOP=2.65
BASE=-.24
OPEN=.425
SPRING=.65
RISE=.50
SILL=.04
SLOPE=.022
CUTS=12

def _width(z,r=0.):
    """Pointed curve sampled at exactly the same heights in bore and core."""
    return (OPEN+r)*max(0.,1-min(1.,max(0.,(z-SPRING)/(RISE+r)))**1.82)

def _flat(f,m,a,b,z0,z1,y0,y1,bevel=0.):
    if b-a<.003:return
    f.box(m,(a+b)/2,(y0+y1)/2,(z0+z1)/2,b-a,y1-y0,z1-z0,bevel,
          as_course=False)

def _xz(f,material,poly,y0,y1):
    """Convex cross-section CCW in x-z, extruded in -Y to a visible bearing face."""
    # A crown half can collapse one edge; remove repeated neighbours.
    poly=[p for i,p in enumerate(poly) if p!=poly[i-1]]
    if len(poly)<3:return
    area=sum(x*w-z*u for (x,z),(u,w) in zip(poly,poly[1:]+poly[:1]))
    if abs(area)<1e-8:return
    if area<0:poly=poly[::-1]
    f.loft(material,[[(x,y,z) for x,z in poly] for y in (y1,y0)],wrap=False)

def _hood(f,y0,y1,lo,hi,margin,drain):
    """Solid backing outside the widest cutout, with no invisible occluding slab."""
    n=1 if hi<=SPRING else max(1,round(CUTS*(hi-lo)/RISE))
    zs=[lo+(hi-lo)*i/n for i in range(n+1)]
    # Preserve all actual arch segment endpoints in the supporting leaf.
    zs=sorted(set(zs+([z for z in (SPRING,SPRING+RISE) if lo<z<hi] if drain else [])))
    for a,b in zip(zs,zs[1:]):
        p,q=(_width(a,margin),_width(b,margin)) if drain else (0.,0.)
        for s in (-1,1):
            _xz(f,'oldstone',[(s*p,a),(s*HALF,a),(s*HALF,b),(s*q,b)],y0,y1)

def _rim(f):
    """Cut pale arch with real staggered joints and doubled stepped archivolt.
    All dress stones lap the structural leaf; it is never a suspended outline.
    """
    for s in (-1,1):
        for y,inner,outer,m in [(-.678,0.,.147,'ivory'),
                                (-.651,.147,.221,'freestone'),
                                (-.617,.221,.271,'ivory')]:
            # Full flat-footed springer. Step back to the wet dressed shoulder.
            for a,b in [(SILL,.32),(.32,SPRING)]:
                _flat(f,m,s*(OPEN+inner) if s==1 else -OPEN-outer,
                      s*(OPEN+outer) if s==1 else -OPEN-inner,
                      a,b,y,-.57 if f.lod and not inner else -.54,.006 if not f.lod else 0.)
            n=CUTS//2 if f.lod else 8
            for i in range(n):
                t,u=i/n,(i+1)/n
                # Continuous behind the shallow visible bed seam.
                def p(t,d):
                    return (s*(OPEN+d)*(1-t**1.82),SPRING+(RISE+d)*t)
                a,b,c,d=p(t,inner),p(t,outer),p(u,outer),p(u,inner)
                pts=[a,b,c,d]
                k=.022 if f.lod else .035
                centre=(sum(x for x,z in pts)/4,sum(z for x,z in pts)/4)
                tile=[(x+(centre[0]-x)*k,z+(centre[1]-z)*k) for x,z in pts]
                # Face blocks separate at the joint; setback preserves core closure.
                _xz(f,m,tile,y,-.57 if f.lod and not inner else -.54)
        # Squared impost takes the out-thrust, visible alongside three steps.
        _flat(f,'patina',s*.53 if s>0 else -.74,s*.74 if s>0 else -.53,
              .565,.68,-.705,-.55,.008)

def _band(f,z0,z1,inner,depth,rows,m,b,offset=0.):
    """Actual masonry courses in front of their recessed mortar bed."""
    for s in (-1,1):
        a,bound=inner,HALF
        if a>=bound:continue
        length=bound-a
        n=max(1,round(length/rows))
        xs=[a]+[a+length*i/n+offset*sin(i*4.2+s+z0*13.89) for i in range(1,n)]+[bound]
        for i,(u,v) in enumerate(zip(xs,xs[1:])):
            # End plane is left exact for the adjacent module.
            x0,x1=(s*u,s*v) if s>0 else (-v,-u)
            x0+=0. if x0==-HALF else .004
            x1-=0. if x1==HALF else .004
            zlo,zhi=z0+.003,z1-.003
            phase=9.83*x0+23.17*z0+1.33*s
            depth_i=depth+.005*sin(phase)
            stone='ivory' if m=='freestone' and sin(phase)>.81 else m
            shift=((.31*sin(phase)+.5)%1,(.36*sin(phase*1.77)+.5)%1)
            cut=.009 if f.lod else b*(1+.18*sin(i*9.8+s))
            pts=[(x0,zlo),(x1,zlo),(x1,zhi),(x0,zhi)]
            def wear(i):return cut*(1+.43*sin(phase+2.13*i))
            u,v,w,t=(wear(i) for i in range(4))
            front=[(x0+(u if x0!=-HALF else 0.),zlo+u),
                   (x1-(v if x1!=HALF else 0.),zlo+v),
                   (x1-(w if x1!=HALF else 0.),zhi-w),
                   (x0+(t if x0!=-HALF else 0.),zhi-t)]
            rings=[[(x,-.52,z) for x,z in pts],
                  [(x,-depth_i+cut,z) for x,z in pts],
                  [(x,-depth_i,z) for x,z in front]]
            f.loft(stone,rings,shift,cap=not f.lod,wrap=False)
            if f.lod:f.face(stone,rings[-1],shift)

def _ledge(f,z0,z1,opening=0.,depth=.72,m='freestone',segments=.90,bed=True):
    for s in (-1,1):
        a,b=opening,HALF
        # Exact continuous top/bottom and plinth bed, with visible shallow
        # front segmentation. Keep joins only in the exposed raised lip.
        lo,hi=(a,b) if s>0 else (-b,-a)
        if bed:_flat(f,m,lo,hi,z0,z1,-depth+.008,-.57 if opening and f.lod else -.53,0.)
        n=max(1,round((b-a)/segments))
        for i in range(n):
            u,v=a+(b-a)*i/n,a+(b-a)*(i+1)/n
            lo,hi=(u,v) if s>0 else (-v,-u)
            inset=.003
            lo+=inset if lo!=-HALF else 0.
            hi-=inset if hi!=HALF else 0.
            zlo,zhi=z0+.004,z1-.004
            # Front and short side returns on the continuous bedding. The
            # back face is wholly inside the bed; omit it in both cuts.
            f.face(m,[(lo,-depth,zlo),(hi,-depth,zlo),(hi,-depth,zhi),(lo,-depth,zhi)])
            q=-depth+.012
            if not f.lod:
                f.face(m,[(lo,q,zlo),(lo,-depth,zlo),(lo,-depth,zhi),(lo,q,zhi)])
                f.face(m,[(hi,-depth,zlo),(hi,q,zlo),(hi,q,zhi),(hi,-depth,zhi)])
            f.face(m,[(lo,-depth,zhi),(hi,-depth,zhi),(hi,q,zhi),(lo,q,zhi)])
            f.face(m,[(lo,q,zlo),(hi,q,zlo),(hi,-depth,zlo),(lo,-depth,zlo)])


def _face(f,drain):
    # Three substantial steps survive below the later wall. They terminate at
    # the jamb and support the springer; the open invert has a separate bed.
    o=OPEN if drain else 0.
    for a,b,d,m in ((-.075,.12,.73,'splash'),(.12,.244,.706,'freestone'),(.244,.34,.68,'patina')):
        _ledge(f,a,b,opening=o,depth=d,m=m)
    # Fine older horizontal courses; stop at the outline of the archivolt.
    for a,b,m in ((.34,.65,'freestone'),(.65,.966,'freestone'),(.966,1.29,'freestone')):
        inner= _width(a,.271) if drain else 0.
        # The backing is exposed beside the changing arch profile. Tie fine
        # trapezoidal springer shoulders to the ashlar field.
        if drain and a>=SPRING:
            q=_width(b,.271)
            for s in (-1,1):
                _xz(f,m,[(s*inner,a),(s*(inner+.014),a),(s*(inner+.014),b),(s*q,b)],-.635,-.53)
        _band(f,a,b,inner,.648,1.01,m,.015,.042)
    if drain:_rim(f)
    # Broken capping at the changes of period. Keep a solid seated bed; the
    # fragments are recessed into coarse repairs so neither is floating.
    for a,b,d in ((1.29,1.39,.666),(1.39,1.505,.684)):
        _ledge(f,a,b,opening=0.,depth=d,m='patina')
    for a,b in [(-2.20,-1.77),(.86,1.24)]:
        _flat(f,'oldstone',a,b,1.291,1.532,-.691,-.548,.016)
    for z0,z1 in ((1.505,1.89),(1.89,2.255),(2.255,2.46)):
        # Large later blocks with weather setback, slight batter reflected
        # by diminishing face projection. Texture continuity between cuts.
        depth=.623-.052*(z0-1.505)
        _band(f,z0,z1,0.,depth,1.02,'oldstone',.019,.102)
    # Interrupted ancient moulding re-used in the repair. Lower strip and
    # worn raised drip line with broken gaps and different surviving lengths.
    for a,b,z in [(-2.57,-1.58,1.909),(-1.46,-.72,1.926),(-.10,.61,1.909),(.75,1.15,1.94)]:
        _xz(f,'freestone',[(a,z),(b,z),(b-.035,z+.103),(a+.027,z+.097)],-.648,-.574)
        _xz(f,'freestone',[(a+.018,z),(b-.018,z),(b-.042,z+.038),(a+.036,z+.051)],-.671,-.61)
    _ledge(f,2.46,2.53,depth=.649,m='patina',bed=False)
    _ledge(f,2.53,2.65,depth=.682,m='oldstone',bed=False)

def foundation(f,*,drain=True):
    """6.4 m module; use own endpoint/upper and drain sockets for placement."""
    # Continuous buried levelling bed and sloping dressed invert with a genuine
    # fall. Its maximum z is also the collision floor (conservative by 29mm).
    _flat(f,'splash',-HALF,HALF,BASE,0.,-.74,.74,0.)
    d=.74
    y0,y1=-d,d
    f.loft('oldstone',[[(-HALF,y0,-.01),(HALF,y0,-.01),(HALF,y1,-.01),(-HALF,y1,-.01)],
                       [(-HALF,y0,SILL),(HALF,y0,SILL),(HALF,y1,SILL+(y1-y0)*SLOPE),(-HALF,y1,SILL+(y1-y0)*SLOPE)]],wrap=False)
    f.hit(0,0,(BASE+SILL+2*d*SLOPE)/2,SPAN,2*d,SILL+2*d*SLOPE-BASE)
    # Core old wall closes all course joints from behind. Exact aperture
    # segments are shared between visual and stripwise conservative collision.
    if drain:
        _hood(f,-.57,.57,SILL,SPRING,0.,True)
        _hood(f,-.57,.57,SPRING,SPRING+RISE,0.,True)
        _flat(f,'oldstone',-HALF,HALF,SPRING+RISE,1.52,-.57,.57)
        for z0,z1 in ((SILL,.34),(.34,SPRING)):
            h=1.48 if z0==SILL else 1.37
            for s in (-1,1):f.hit(s*(HALF+OPEN)/2,0,(z0+z1)/2,HALF-OPEN,h,z1-z0)
        for i in range(CUTS):
            a,b=SPRING+RISE*i/CUTS,SPRING+RISE*(i+1)/CUTS
            w=_width(b)
            for s in (-1,1):f.hit(s*(HALF+w)/2,0,(a+b)/2,HALF-w,1.37,b-a)
        f.hit(0,0,(SPRING+RISE+1.52)/2,SPAN,1.37,1.52-SPRING-RISE)
    else:
        _flat(f,'oldstone',-HALF,HALF,SILL,1.52,-.57,.57)
        f.hit(0,0,(SILL+1.52)/2,SPAN,1.48,1.52-SILL)
    # Battered later wall: keep continuous supporting core at the coping,
    # including all original foundation shoulders and butt planes.
    f.loft('oldstone',[[(-HALF,-y,z),(HALF,-y,z),(HALF,y,z),(-HALF,y,z)]
                       for y,z in ((.574,1.515),(.529,2.462))],wrap=False)
    _flat(f,'patina',-HALF,HALF,2.461,2.53,-.641,.641)
    _flat(f,'oldstone',-HALF,HALF,2.53,TOP,-.674,.674)
    f.hit(0,0,(1.52+2.46)/2,SPAN,1.23,2.46-1.52)
    f.hit(0,0,(2.46+TOP)/2,SPAN,1.384,TOP-2.46)
    _face(f,drain)
    with f.at(a=pi):_face(f,drain)
    import numpy as np
    o,R=f.org.copy(),f.R.copy()
    def guide(mat,before,v):
        original=before.reshape(-1,3)
        if f.lod:
            # Reuse the landing mid-plane guide: retain the bevel, the
            # true course joint and lip without subpixel relief folds.
            v[:,:3]=original
            n=np.cross(before[:,1]-before[:,0],before[:,2]-before[:,0])
            v[:,3:6]=np.repeat(n/np.linalg.norm(n,axis=1,keepdims=True),3,axis=0)
            return
        local=(original-o)@R
        ends=np.isclose(abs(local[:,0]),HALF,atol=1e-5)
        # Adjacent assets have independent material-relief seeds. Keep all
        # three coordinates of the mating planes; different y values can
        # leave a pinhole even with x held exactly.
        v[ends,:3]=original[ends]
        crowns=np.isclose(local[:,2],TOP,atol=1e-5)
        p=(v[crowns,:3]-o)@R
        p[:,2]=TOP
        v[crowns,:3]=p@R.T+o
    vars(f).setdefault('normal_guides',[]).append(guide)
    f.socket('left',-HALF,0,0,pi)
    f.socket('right',HALF,0,0)
    f.socket('bearing',0,0,TOP)
    if drain:
        f.socket('outflow',0,-d,SILL,-pi/2)
        f.socket('inflow',0,d,SILL+2*d*SLOPE,pi/2)

def inventory(lib):
    lib.update(OldFoundationDrain=foundation,OldFoundationPlain=partial(foundation,drain=False))
