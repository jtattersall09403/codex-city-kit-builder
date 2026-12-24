"""A staggered pavement on a continuous recessed bed. Dimensions in metres.

Local Z=0 is the walking datum. Only the continuous bearing has collision.
Camber is a rise in metres at (x,y), for example where the margin
crosses a slightly proud footing. Use one grain of stone on each flag. The
bonded flags texture stays on the bedding. Joined game fields retain their
wearing stone on the distant shell so broad bands survive the switch.
"""
from math import sin, cos, hypot, isfinite, pi
from random import Random


_FACES = {'flags':'freestone', 'damp':'wet', 'splash':'worn', 'oldstone':'patina'}


def single(material, *, worn=False):
    """Choose the uninterrupted face of a single cut. Keep bond on the bed."""
    if worn and material in _FACES:
        return 'worn'
    return _FACES.get(material,material)


def fitted(f, material, cell, *dimensions, as_course=False, **settings):
    """Cut a separate wearing stone without consuming the host layout seed.

    Pass a local cell tuple. Existing unbonded materials keep their chart
    streams. The continuous substrate and distant shell are separate calls.
    """
    # Long, narrow wearing stones keep their specified section. A weathered
    # stringcourse can dip below the bed, especially near its middle.
    settings['as_course']=as_course
    cut=single(material)
    if cut==material:
        return f.box(material,*dimensions,**settings)
    parent=f.r
    try:
        f.r=Random(repr((f.key,'stone',*cell)))
        return f.box(cut,*dimensions,**settings)
    finally:
        f.r=parent


def _joints(length,pitch,stagger,rng):
    count=max(1,round(length/pitch))
    step=length/count
    yield -length/2
    if count>1:
        for i in range(1,count):
            # Half closures on alternate courses. Keep the narrowest piece
            # large enough to support the chipped corners on its own bed.
            yield (i-count*.5+rng.uniform(-.097,.097)-.45*stagger)*step
        if stagger:yield length/2-step*rng.uniform(.395,.528)
    yield length/2


def _guide(f,mat,crown):
    # The shallow lip otherwise rounds highlights all the way across a flag.
    # Only cap triangles have three crown vertices. Use their displaced planes,
    # with a remnant of the shoulder highlight on its outer edge.
    import numpy as np
    if not hasattr(f,'inset_crowns'):
        targets=f.inset_crowns={}
        def apply(material,before,v):
            if material not in targets:return
            from tooling import identify,smooth
            pts=np.concatenate(targets[material]).astype('f')
            _,ids=identify(np.vstack((pts,before.reshape(-1,3))).astype('f'))
            mask=np.isin(ids[len(pts):],ids[:len(pts)]).reshape(-1,3).all(axis=1)
            mask=np.repeat(mask,3)
            cap=v[mask]
            p=cap[:,:3].reshape(-1,3,3)
            n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            cap[:,3:6]=np.repeat(n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12),3,axis=0)
            smooth(cap,44)
            n=.94*cap[:,3:6]+.06*v[mask,3:6]
            v[mask,3:6]=n/np.linalg.norm(n,axis=1,keepdims=True)
        vars(f).setdefault('normal_guides',[]).append(apply)
    f.inset_crowns.setdefault(mat,[]).append(f.org+np.asarray(crown)@f.R.T)


def _stone(f,rng,mat,width,depth,lift,project=None,*,thin=False):
    a,b=width/2,depth/2
    tilt=rng.uniform(-.003,.003),rng.uniform(-.003,.003)
    settle=rng.uniform(-.0037,.0023)
    phase=rng.uniform(0,2*pi)
    shift=rng.random(),rng.random()
    if getattr(f,'lean',False):
        # A flat stone. The joint is a real one: the stones stop short of each other over the darker bed.
        g=.007;z=lambda x,y:(lift(x,y)+settle+tilt[0]*x/a+tilt[1]*y/b)*(.54 if thin else 1);uv=[(-a+g,-b+g),(a-g,-b+g),(a-g,b-g),(-a+g,b-g)]
        return f.face(mat,[(*project(x,y),z(x,y)) if project else (x,y,z(x,y)) for x,y in uv],shift,uv=uv)
    wear=rng.uniform(.001,.006)
    def point(x,y,z):
        if thin:z*=.54
        return (*project(x,y),z) if project else (x,y,z)
    def surface(x,y):
        return (lift(x,y)+settle+tilt[0]*x/a+tilt[1]*y/b+
                .0015*cos(16*x-7*y+phase)+.0009*sin(41*x+22*y+phase))

    # Short straight breaks at the corners, an occasional lost flake
    # bounded by two intact stations, and an individually pitched lip.
    corners=[(-a,-b),(a,-b),(a,b),(-a,b)]
    stations=[]
    for i,(x,y) in enumerate(corners):
        u,v=corners[(i+1)%4]
        length=hypot(u-x,v-y)
        chip=length>.366 and rng.random()<.49
        t=rng.uniform(.335,.665)
        scar=rng.uniform(.014,.039) if chip else 0.
        half=rng.uniform(.039,.073)/length
        points=[(t-half,0.),(t,scar),(t+half,0.)] if chip else [(t,0.)]
        size=min(.054,length*.111)
        for frac,loss in [(rng.uniform(.008,size)/length,0.),*points,(1-rng.uniform(.008,size)/length,0.)]:
            X=x+(u-x)*frac;Y=y+(v-y)*frac
            z=surface(X,Y)
            gap=rng.uniform(.0028,.0061)
            def inset(amount,height):
                return point(X*(1-amount/a),Y*(1-amount/b),height)
            stations.append((inset(gap,-.041),
                             inset(gap+.003+loss*.36,z-rng.uniform(.009,.016)-.26*loss),
                             inset(gap+rng.uniform(.007,.021)+loss,z-.16*loss)))
    # Keep one grain projection over the whole walking face. Turn the
    # grain down the skirt by measured run rather than projecting it flat.
    x,y=a*rng.uniform(-.14,.14),b*rng.uniform(-.14,.14)
    centre=point(x,y,surface(x,y)-wear)
    if thin and f.profile=='game':_guide(f,mat,[centre,*[p[2] for p in stations]])
    run=0.
    for i,p in enumerate(stations):
        q=stations[i-1]
        end=run+hypot(p[0][0]-q[0][0],p[0][1]-q[0][1])
        for j in (0,1):
            panel=[q[j],p[j],p[j+1],q[j+1]]
            f.face(mat,panel,shift,uv=[(u,v[2]) for u,v in zip((run,end,end,run),panel)])
        tri=[q[2],p[2],centre]
        f.face(mat,tri,shift,uv=[v[:2] for v in tri])
        run=end


def _validate(width,depth,thickness,pitch,stone):
    if thickness is not None and (not isfinite(thickness) or thickness<.072):
        raise ValueError('invalid bed thickness')
    if (len(pitch)!=2 or not all(map(isfinite,(width,depth,*pitch))) or
            min(width,depth)<.23 or min(pitch)<.52):
        raise ValueError('invalid pavement dimensions')
    if stone not in ('freestone','worn','basalt','ivory','wet','patina'):
        raise ValueError('use single-stone grain for set flags')


def floor(f,width,depth,thickness,*,pitch=(.899,.682),stone='worn',
          seed='floor',camber=None,hit=True,joined=False):
    """Lay a centred rectangular field. Pitch gives nominal length and course depth."""
    _validate(width,depth,thickness,pitch,stone)
    if joined and thickness<.15:raise ValueError("Bonded paving requires a deep bed")
    if hit:f.hit(0,0,-thickness/2,width,depth,thickness)
    if joined:
        # Independently warped fields need a buried bearing across their
        # cut. Keep both faces inset so neighbouring caps never coincide.
        rings=[]
        for z,b in ((-thickness,-.005),(-.072,.006),(0 if f.lod else -.017,-.005)):
            rings.append([(i*(width/2+b),j*(depth/2+b),z)
                          for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])
        # Retain the band colour with a single material group at distance.
        f.loft(stone if f.lod and f.profile=='game' else 'flags',rings)
    elif f.lod:
        f.box('flags',0,0,-thickness/2,width,depth,thickness)
    else:
        recess=.017
        f.box('flags',0,0,-(thickness+recess)/2,width,depth,thickness-recess,.009)
    if f.lod:return
    _rows(f,width,depth,pitch,stone,seed,camber)


def inset(f,width,depth,*,pitch=(.94,.94),stone='patina',seed='inset',rise=.009):
    """Lay a thin inset on an existing closed bed at local Z=0.

    The host supplies at least 20 mm of continuous bed and owns collision.
    An embedded skirt leaves room for a shallow inlaid border above.
    """
    _validate(width,depth,None,pitch,stone)
    if not .008<=rise<=.011:
        raise ValueError('invalid inset rise')
    if not f.lod:
        with f.at(z=rise):
            _rows(f,width,depth,pitch,stone,seed,None,thin=True)


def _rows(f,width,depth,pitch,stone,seed,camber,*,thin=False):
    rng=Random(str(f.key)+'/'+str(seed))
    rows=list(_joints(depth,pitch[1],False,rng))
    for j,(south,north) in enumerate(zip(rows,rows[1:])):
        joints=list(_joints(width,pitch[0],j%2,rng))
        for left,right in zip(joints,joints[1:]):
            x,y=(left+right)/2,(south+north)/2
            def lift(u,v):
                z=camber(x+u,y+v) if camber else 0.
                if not isfinite(z) or not 0<=z<=.018:raise ValueError('excessive paving camber')
                return z
            with f.at(x,y):
                _stone(f,rng,stone,right-left,north-south,lift,thin=thin)


def splayed(f,polygon,thickness,*,pitch=(.899,.682),stone='worn',
            seed='return',rise=.005):
    """Pave a convex four-sided return. Caller retains the surveyed collision.

    Use the counterclockwise wall corners beginning at the first course.
    The two ends can splay independently. Re-count closures on every course
    so the last row need not cram the first row's stones into a narrow end.
    Project in metres after cutting to maintain grain scale on the raked edges.
    """
    if len(polygon)!=4 or any(len(v)!=2 or not all(map(isfinite,v)) for v in polygon):
        raise ValueError('expected four finite paving corners')
    if not isfinite(rise) or not 0<=rise<=.018:
        raise ValueError('excessive paving rise')
    edges=[(x-polygon[i-1][0],y-polygon[i-1][1]) for i,(x,y) in enumerate(polygon)]
    lengths=[hypot(x,y) for x,y in edges]
    for i,(x,y) in enumerate(edges):
        u,v=edges[i-1]
        if u*y-v*x<=.32*lengths[i]*lengths[i-1]:
            raise ValueError('use counterclockwise convex bays without acute slivers')
    _validate(min(lengths[1::2]),min(lengths[::2]),thickness,pitch,stone)
    f.loft('flags',[[(*v,z) for v in polygon] for z in (-thickness,0 if f.lod else -.017)])
    if f.lod:return
    rng=Random(str(f.key)+'/'+str(seed))
    p,a,b,q=polygon
    def between(start,end,t):
        return (start[0]+t*(end[0]-start[0]),start[1]+t*(end[1]-start[1]))
    depth=(lengths[0]+lengths[2])*.5
    rows=list(_joints(depth,pitch[1],False,rng))
    for j,(south,north) in enumerate(zip(rows,rows[1:])):
        y=(south+north)/2
        start,end=between(p,q,.5+y/depth),between(a,b,.5+y/depth)
        width=hypot(end[0]-start[0],end[1]-start[1])
        joints=list(_joints(width,pitch[0],j%2,rng))
        for left,right in zip(joints,joints[1:]):
            x=(left+right)/2
            def project(u,v):
                t=.5+(y+v)/depth
                return between(between(p,q,t),between(a,b,t),.5+(x+u)/width)
            _stone(f,rng,stone,right-left,north-south,lambda u,v:rise,project)


def tessera(f,material,x,y,length,width,height,bed,cut,*,a=0.):
    """One pressed tile with a worn shoulder. Positive bed is embed depth."""
    if min(length,width)<.04 or min(height,bed)<.008:
        raise ValueError('invalid inset tile dimensions')
    A,B=length/2,width/2
    if getattr(f,'lean',False):
        with f.at(x,y,0,a):return f.face(material,[(-A,-B,height),(A,-B,height),(A,B,height),(-A,B,height)],((x*1.72+y*.39)%1,(y*1.51+x*.37)%1))
    edge=.0042+.0005*(cut%3)
    lost=(cut%4)
    corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
    toe=[(u*A,v*B,-bed) for u,v in corners]
    knee=[(u*A,v*B,height-edge-.001*(i==lost)) for i,(u,v) in enumerate(corners)]
    top=[(u*(A-edge-.003*(i==lost)),v*(B-edge-.002*(i==lost)),height-.0013*(i==lost))
         for i,(u,v) in enumerate(corners)]
    with f.at(x,y,0,a):
        if f.profile=='game':_guide(f,material,top)
        f.loft(material,[toe,knee,top],((x*1.72+y*.39)%1,(y*1.51+x*.37)%1),wrap=False)
