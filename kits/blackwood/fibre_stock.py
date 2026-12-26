"""Formed fibre stock. Metres. Constructors consume no host random draws.
Hosts retain collision, anchors and a separate distant silhouette.
"""
from math import tau, pi, sin, cos, ceil
import numpy as np


def master(f):
    return getattr(f,'profile','source')!='game'


def _unit(v):
    n=np.linalg.norm(v)
    if n<1e-8:raise ValueError('coincident fibre stations')
    return v/n


def strand(f,path,radius,*,mat='cord',ends=1.,sides=9,lay=0,running=False,closed=False,phase=0.):
    """Taper a continuous shoot or lay a hawser along measured stations.
    A transported cross-section keeps the rectangular seam off bend joints.
    lay is axial travel per full turn of one of three yarns, in metres.
    """
    path=np.asarray(path,dtype=float);lean=getattr(f,'lean',False)
    if lean and not closed and len(path)>2 and radius>0:
        from fabric import lean_path
        path=lean_path(path,max(.008,.6*radius))
    if len(path)<2 or radius<=0 or ends<=0 or sides<3:raise ValueError('invalid strand')
    spans=np.linalg.norm(np.diff(path,axis=0),axis=1)
    if np.min(spans)<1.e-7:raise ValueError('collapsed span')
    distance=np.r_[0,np.cumsum(spans)]
    tangents=np.diff(path,axis=0)/spans[:,None]
    up=np.array([0.,0.,1.] if abs(tangents[0,2])<.9 else [1.,0.,0.])
    # A running line uses a metric axial chart. The cord map has seven
    # yarns across .471 m and fifteen along it. Align the repeating seam
    # to a whole number of yarns, preserving the centreline distance.
    if closed and (not running or np.ptp(path[:,2])>1.e-9 or not np.array_equal(path[0],path[-1])):
        raise ValueError('closed seizing must be a complete horizontal loop')
    if running:
        if lay or mat!='cord' or sides<8:raise ValueError('running line needs cord stock')
        yarns=max(1,round(tau*radius*7/.471))
        # Resolve the slow three-start bundle in shape. Finer yarns
        # belong to the normal map at this station spacing.
        period=4*.471
        if closed:period=distance[-1]/max(1,round(distance[-1]/.942))
    if lean:sides=min(sides,3 if radius<.009 else 5 if radius<.03 else 6)
    rings=[]
    for i,(p,h) in enumerate(zip(path,distance)):
        t=_unit(tangents[max(0,i-1)]+tangents[min(i,len(tangents)-1)])
        if closed and i==0:t=_unit(tangents[-1]+tangents[0])
        if closed and i==len(path)-1:
            rings.append(rings[0])
            break
        up=_unit(up-t*(up@t))
        across=np.cross(t,up)
        r=radius*(1+(ends-1)*h/distance[-1])
        row=[]
        for k in range(sides):
            a=tau*k/sides
            # Rotation is divided between the grid and radius so the cord
            # furrows continue through ring joins without a twisting UV cut.
            d=.923+.078*cos(3*a+3*tau*h/lay) if lay else 1.
            if running:
                d=1+.027*cos(3*a-3*tau*(h+phase)/period)
                if closed and k in (0,sides//2):d=1.
            row.append(p+(up*cos(a)+across*sin(a))*r*d)
        rings.append(row)
    circumference=3*.471/7 if lay else tau*radius
    if running:circumference=yarns*.471/7
    freq=3*.471/(15*lay) if lay else 1.
    if closed:freq=max(1,round(distance[-1]/.471))*.471/distance[-1]
    if running and sides<10 or lean and sides>3:
        from polish import rolled_normals
        rolled_normals(f,mat,rings)
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        u0,u1=distance[j:j+2]*freq+phase
        for k in range(sides):
            w0,w1=(k-1)*circumference/sides,k*circumference/sides
            f.face(mat,[a[k-1],a[k],b[k],b[k-1]],
                   uv=[(w0,u0),(w1,u0),(w1,u1),(w0,u1)])
    if closed:return
    f.face(mat,rings[0][::-1])
    f.face(mat,rings[-1])


def running_line(f,path,radius,*,closed=False,phase=0.):
    """A continuous loaded rope. Preserve tangent contacts and refine only
    long spans at about four samples per bundle crest. Keep the drum
    turns, bearings and load drop authored by the caller.
    """
    points=[path[0]]
    for p,q in zip(path,path[1:]):
        a=np.asarray(p)
        span=np.subtract(q,a)
        n=ceil(np.linalg.norm(span)/(.088 if closed else .158)) if closed or not getattr(f,'lean',False) else 1
        points.extend(a+span*(j/n) for j in range(1,n))
        points.append(q)
    strand(f,points,radius,sides=8,running=True,closed=closed,phase=phase)


def hawser(f,point,radius):
    """Sample existing anchor catenary without joints or hidden member caps."""
    span=sum(np.linalg.norm(np.subtract(point(t+.125),point(t))) for t in np.arange(0,1,.125))
    lay=7.6*radius
    if not master(f):
        # Continuous silhouette and seam. The existing tangent map carries
        # the smaller strands at game distance, without internal sleeves.
        count=ceil(span/.159)
        return strand(f,[point(i/count) for i in range(count+1)],radius,sides=10,running=True)
    count=ceil(12*span/lay)
    strand(f,[point(i/count) for i in range(count+1)],radius,lay=lay,sides=9)


def seizing(f,x,y,z,seat,r,n):
    """One skin over adjoining turns on a round pile. The two ends finish
    inside solid stock. Keep the circumferential yarns in register.
    """
    if not 0<seat<r or n<1:raise ValueError('invalid seizing')
    sides=max(14,ceil(pi/np.arccos(1-min(.5,.00155/(r+.011)))))
    light=getattr(f,'profile','source')=='game'
    if light:sides=10 if r<.16 else 12
    profile=[(z,seat)]
    for i in range(n):
        v=z+.043*i
        profile.extend(((v+.003,r),(v+.024,r+.012)) if light else ((v+.003,r),(v+.015,r+.011),(v+.034,r+.009)))
    top=z+.043*n+.003
    profile.extend(((top-.003,r),(top,seat)))
    angles=np.arange(sides)*tau/sides
    phase=7*x+11*y+13*z
    if getattr(f,'lean',False):
        # Each turn of the rope is one ridge; the rest is in the picture.
        sides=9;angles=np.arange(9)*tau/9;profile=[(z,seat)]
        for i in range(n):profile+=[(z+.043*i+.021,r+.013)]+([(z+.043*(i+1),r-.004)] if i<n-1 else [])
        profile+=[(z+.043*n+.003,seat)]
    rings=[]
    for h,R in profile:
        rings.append([(x+R*cos(a),y+R*sin(a),h+.00085*sin(2*a+phase)) for a in angles])
    stride=round(tau*(r+.006)*15/.471)*.471/15
    u=0.;turn=1.
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        v=u+turn*np.linalg.norm(np.subtract(profile[j+1],profile[j]))
        for k in range(sides):
            low,hi=stride*(k-1)/sides,stride*k/sides
            f.face('cord',(a[k-1],a[k],b[k],b[k-1]),(.142,phase%1.),
                   [(u,-low),(u,-hi),(v,-hi),(v,-low)])
        u=v
    if getattr(f,'lean',False):return
    for row,h,order in ((rings[0],z,-1),(rings[-1],top,1)):
        for k in range(sides):
            f.face('cord',[(x,y,h),row[k-1],row[k]][::order])


def blade(f,m,side,size,phase,*,broad):
    """Closed leaf. Progress from petiole to tip along a curved midrib.
    The two lobes fold back on the axis, with a smaller rib below.
    """
    s=size
    wide=1. if broad else (1.039 if master(f) else 1.285)
    depth=.69+.19*cos(phase*1.74)
    length=(1.67 if broad else 2.241)*(.95+.118*sin(phase))
    twist=.34*sin(phase*1.827)
    def pt(t,u,belly):
        width=wide*u
        x=1.375*t**.731+.123*sin(pi*t)+.76*width
        z=length*t**1.38-.608*width
        y=depth*(t+.29*sin(t*pi))+belly+twist*width*t+u*u*.123
        return (side*x*s,-y*s,-z*s)
    root=pt(0,0,0)
    tip=pt(1,0,-.052*cos(phase))
    # Shallow channels beside a raised central ridge. Edge points join
    # both faces directly. Leaf thickness is greatest at the shoulder.
    rows=[]
    lobes=((.224,.407),(.384,.548),(.499,.443),(.63,.544),(.80,.27))
    full=master(f)
    stations=lobes if broad else ((.27,.437),(.496,.517),(.737,.344))
    if not full:
        stations=((.315,.548),(.625,.516)) if broad else ((.453,.681),)
    for t,w in stations:
        w*=1+.091*cos(phase+7*t)
        offset=.127*sin(phase+t*6)
        rows.append([pt(t,-w*(1-offset),-.057),
                     pt(t,0,.11+.028*sin(pi*t)),
                     pt(t,w*(1+offset),-.073),
                     pt(t,0,.069+.019*sin(pi*t))])
    if not full:
        # Close to a tapered wedge with a broad underside. A single spine
        # keeps the folded silhouette with six or twelve faces per leaf.
        rows=[row[:3] for row in rows]
    shift=(phase%1,(phase*1.887)%1)
    # Local x-z slope makes +length cross +width face the viewer for
    # side +1. Close both faces consistently around the midrib.
    def emit(p):
        f.face(m,p[::-side],shift)
    for j in range(len(rows[0])):
        emit([root,rows[0][j],rows[0][j-1]])
        for a,b in zip(rows,rows[1:]):
            emit([a[j-1],a[j],b[j],b[j-1]])
        emit([rows[-1][j-1],rows[-1][j],tip])


def vine(f,points,diameter):
    """Taper only after entering the host. Foliage lands on actual nodes."""
    # Bury the terminal petiole in the tip. A flat cap exactly at the
    # final node loses contact at sub-millimetre packing tolerances.
    points=np.asarray(points,float).copy()
    points[-1]+=.39*diameter*_unit(points[-1]-points[-2])
    # A tucked shoot can double back as it turns over a coping. Give
    # the outgoing triangular stem a seat before the next leaf node.
    if len(points)>2:
        travel=points[2]-points[1]
        if np.linalg.norm(travel)>3*diameter:
            out=_unit(travel)
            if out@_unit(points[1]-points[0])<-.55:
                points=np.insert(points,2,points[1]+out*1.35*diameter,axis=0)
    if getattr(f,'lean',False):
        from fabric import lean_path
        points=lean_path(points,.035)         # the painted leaves cover a stem's small bends
    strand(f,points,.5*diameter,mat='moss',ends=.366,sides=(4 if diameter>.03 else 3) if getattr(f,'lean',False) else 5 if master(f) else 3)


def skin(f,rows,mat,*,paired=False):
    """Two faces of a bent mat or cloth joined at selvages and turned hem.
    Each point stores outer, inner and developed UV coordinates. Index the
    grid across the roll first, then along it. mat(i,j) picks each panel.
    """
    def panel(pts,m,back):
        # A reversed cyclic order starts the fan on the other diagonal.
        # On the coarse awning those two diagonals cross at the soft fold.
        seq=pts
        if back:seq=[pts[j] for j in (0,3,2,1)] if paired else pts[::-1]
        f.face(m,[p[back] for p in seq],uv=[p[2] for p in seq])
    def end(a,b,m):
        length=np.linalg.norm(np.subtract(a[0],b[0]))
        h=np.linalg.norm(np.subtract(a[0],a[1]))
        f.face(m,[b[0],a[0],a[1],b[1]],uv=[(length,0),(0,0),(0,h),(length,h)])
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(len(a)-1):
            m=mat(i,j)
            p=[a[j],a[j+1],b[j+1],b[j]]
            for k in (0,1):panel(p,m,k)
            if i==0:end(p[0],p[1],m)
            if i==len(rows)-2:end(p[2],p[3],m)
            if j==0:end(p[3],p[0],m)
            if j==len(a)-2:end(p[1],p[2],m)


# The pale swatches must use the same fibre response at both distances.
AWNING_STRIPES=('madder','straw')
AWNING_RUN=1.297


def striped(f,count,width,wall,bar):
    """Tension a sewn strip between transverse rollers. Last rows roll
    over the outboard spar and fall free. The facing doubles at the hem.
    """
    rows=[]
    full=master(f);lean=getattr(f,'lean',False)
    steps=8 if full else 2 if lean else 4         # the sag of each stripe needs its middle and its seams
    for i in range(count*steps+1):
        u=i/steps
        x=width*(u-count/2)
        crease=.5-.5*cos(tau*u)
        pull=.42+.27*cos(1.67*u)+.23*sin(4.83*u)
        p=[]
        # Head attachment and line of contact over the timber stay fixed.
        spans=12 if full else 4 if lean else 6
        for j in range(spans+1):
            t=j/spans
            y=(1-t)*wall[0]+t*bar[0]
            z=(1-t)*wall[1]+t*bar[1]
            z-=sin(pi*t)*(.146+.028*pull+.022*crease+.006*sin(7*t+8.96*u))
            z+=.0023*cos(tau*u)
            p.append(((x,y,z),(x,y+.0015,z-.0042),(x,AWNING_RUN*t)))
        turns=5 if full else 2 if lean else 3
        for j in range(1,turns+1):
            a=j*pi/(2*turns)
            y=bar[0]-.046*sin(a)
            z=bar[1]-.046*(1-cos(a))+.0023*cos(tau*u)
            p.append(((x,y,z),(x,y+.0042*sin(a),z-.0042*cos(a)),(x,AWNING_RUN+.046*a)))
        for j,t in enumerate((.21,.57,.83,.916,.976,1) if full else (.86,1)):
            drop=.083+.047*crease**.69+.013*pull
            y=bar[0]-.046-(.008+.013*sin(tau*u+.393*t)+.009*sin(u*4.6))*t
            z=bar[1]-.046-t*drop+.0023*cos(tau*u)
            y-=.004 if j in (3,4) else 0
            p.append(((x,y,z),(x,y+(.007 if j>=3 else .0042),z),(x,AWNING_RUN+.046*pi/2+t*drop)))
        rows.append(p)
    skin(f,rows,lambda i,j:AWNING_STRIPES[i//steps%2],paired=True)


def bent_mat(f,x0,x1,centre,height,reach,hoops):
    """Reed sheaves bent over a semicircular roof, sewn across the roll.
    The stalks run lengthwise, and two laid seizings hold each terminal.
    """
    def point(x,t,r):
        a=pi*t
        return (x,(reach+r)*cos(a),centre+(height+r)*sin(a))
    rows=[]
    full=master(f)
    n=ceil((x1-x0)/(.175 if full else .38))
    steps=72 if full else 38
    for i in range(n+1):
        p=[]
        for j in range(steps+1):
            t=j/steps
            x=x0+(x1-x0)*i/n
            if i==0 or i==n:x+=.017*sin(57*t+.21*i)+.009*cos(166*t)
            crest=.014*sin(12*pi*t+.053*i)+.008*cos(82*pi*t+.22*i)
            r=.041+crest+.004*sin(2.6*i+17*t)
            p.append((point(x,t,r+.028),point(x,t,r-.014),(t*2.423,x)))
        rows.append(p)
    skin(f,rows,lambda i,j:'rush')
    count=57 if full else 15
    for j in range(count):
        t=(j+.45)/count
        path=[]
        for i in range(n+1):
            x=x0+(x1-x0)*i/n
            if i==0 or i==n:x+=.022*cos(j*1.78+i)+.012*sin(j*3.73)
            r=.068+.014*sin(12*pi*t+.053*i)+.007*cos(82*pi*t+.22*i)
            path.append(point(x,t+.0014*sin(i*1.27+j),r))
        strand(f,path,.009+.003*sin(j*13.6),mat='rush',sides=5 if full else 3)
    for x in hoops:
        for shift in (-.018,.018):
            arc=[point(x+shift,t,.08+.014*sin(12*pi*t+.053*(x-x0)*n/(x1-x0))) for t in np.linspace(0,1,51 if full else 24)]
            def hook(sign):
                # Tuck below the rail and turn back inside the end post.
                y=sign*reach
                return [(x+shift,y+sign*d,centre+z) for d,z in
                        [(-.039,.016),(-.071,-.057),(-.051,-.112),
                         (.013,-.129),(.061,-.103),(.08,-.054)]]
            path=hook(1)+arc+hook(-1)[::-1]
            strand(f,path,.02,sides=8 if full else 6)

def faced_cloth(f,patches,depth=.0028):
    """Return a visible warp grid and its turned lining as a closed cloth.
    Incoming quads carry the visible material, ordered points and optional UV.
    Keep the chosen front triangulation and all printed coordinates.
    """
    if not np.isfinite(depth) or depth<=0:raise ValueError('Invalid lining thickness')
    patches=list(patches)
    vectors={}
    seams={}
    for mat,pts,uv in patches:
        p=np.asarray(pts)
        normal=_unit(np.cross(p[2]-p[0],p[3]-p[1]))
        for j,q in enumerate(pts):
            vectors[q]=vectors.get(q,0)+normal
            start=pts[j-1]
            if (start,q) in seams:raise ValueError('Inconsistent woven face')
            if (q,start) in seams:del seams[q,start]
            else:seams[start,q]=(mat,uv,j)
    back={q:np.array(q)-depth*_unit(n) for q,n in vectors.items()}
    order=(0,3,2,1)
    for mat,p,uv in patches:
        yield mat,p,uv
        yield mat,[back[p[i]] for i in order],None if uv is None else [uv[i] for i in order]
    for (a,b),(mat,uv,j) in seams.items():
        if uv is None:
            length=np.linalg.norm(np.subtract(a,b))
            chart=[(length,0),(0,0),(0,depth),(length,depth)]
        else:
            # On print stock turn the existing margin around the hem.
            # Preserve the artwork on both main faces.
            v=np.asarray(uv)
            inset=min(.002,depth/1.77)
            chart=[v[j],v[j-1],v[j-1]+inset*_unit(v[j-2]-v[j-1]),
                   v[j]+inset*_unit(v[(j+1)%4]-v[j])]
        yield mat,[b,a,back[a],back[b]],chart


def bind_selvage(f,first,second,*,seam_angle=None):
    """Sewn colours share cut stations across different material fields.
    The far mesh retains the submitted edge points without resampling.
    """
    target={}
    def stitch(mat,before,v):
        if mat==first:
            target.clear()
            for point,value in zip(before.reshape(-1,3),v[:,:3]):
                target[tuple(point)]=value.copy()
        if mat!=second:return
        from tooling import smooth
        affected=[]
        for index,(point,value) in enumerate(zip(before.reshape(-1,3),v[:,:3])):
            hit=target.get(tuple(point))
            if hit is not None:
                value[:]=hit
                if seam_angle is not None:affected.append(index//3)
        if seam_angle is None:return smooth(v,44)
        if not affected:return
        # A hard wood seam shares locations, not a smoothing group.
        # Preserve independent dressing on the rest of the plank.
        ids=np.unique(affected)
        triangles=v.reshape(-1,3,8)
        rows=triangles[ids]
        pos=rows[:,:,:3].astype(float)
        normal=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0])
        normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1.e-14)
        rows[:,:,3:6]=normal[:,None,:]
        smooth(rows.reshape(-1,8),seam_angle)
        triangles[ids]=rows
    if hasattr(f,'faces'):vars(f).setdefault('normal_guides',[]).append(stitch)


def woven_drop(f,point,half_count,top,*,bands,steps,depth=.0028):
    """Continuous metric warp chart for shallow draped and pointed hangings.

    Keep both sides of the original cut. Locate the outer warp from the
    rail in the flat pattern. Hem depth must not rescale the weave.
    """
    if not isinstance(half_count,int) or half_count<1 or not bands or bands[0][0]!=0:
        raise ValueError('Specify a positive half count and a material from the rail')
    starts=[a for a,_ in bands]
    if starts!=sorted(set(starts)) or starts[-1]>=1 or not all(0<t<1 for t in steps):
        raise ValueError('Use increasing band starts and internal warp stations')
    cuts=sorted(set(steps)|{a for a,_ in bands}|{1.})
    patches=[]
    for j in range(half_count*2):
        a=j/half_count-1
        b=(j+1)/half_count-1
        for u,v in zip(cuts,cuts[1:]):
            m=next(m for at,m in reversed(bands) if u>=at)
            row=[point(a,v),point(b,v),point(b,u),point(a,u)]
            patches.append((m,row,[(x,z-top) for x,y,z in row]))
    for m,p,uv in faced_cloth(f,patches,depth):
        f.face(m,p,uv=uv)


def bound_panel(corners, thickness=.01, axis=(0,1,0)):
    """Yield a front, corresponding back and bound edges for a warped mat.

    Supply a perimeter facing the viewer. The axis points into the mat.
    Both skins share the same diagonal even when the corners are not coplanar.
    """
    p=np.asarray(corners,dtype=float)
    direction=np.asarray(axis,dtype=float)
    if (p.shape!=(4,3) or direction.shape!=(3,) or not np.isfinite(p).all()
        or not np.isfinite(direction).all() or not 0<thickness<np.inf):
        raise ValueError('Expected a finite four-corner panel of positive thickness')
    n=_unit(direction)
    if np.any(np.cross(p[1:3]-p[0],p[2:]-p[0])@n>=-1.e-9):
        raise ValueError('Panel turned away from front or crossed edge')
    a,b=p-n*(thickness*.5),p+n*(thickness*.5)
    yield a
    yield b[[0,3,2,1]]
    for i in range(4):
        yield [b[i-1],b[i],a[i],a[i-1]]
