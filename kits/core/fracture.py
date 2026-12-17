"""Riven masonry. The bearing, supports and collision belong to the caller."""
from math import tau, pi, sin, cos, hypot, atan2, tanh, ceil


def wrap(f,material,rows,radius,angles,*,spread=None,repeat=None):
    """Develop a stack of irregular round courses onto a single sheet.

    The first station is the back seam. Developed vertical distances include
    the cut of each spall. Reusing a from-scratch projection on each facet
    would repeat a narrow strip of the same stone around the whole drum.
    """
    n=len(rows[0])
    def ring(row):
        return row+[row[0]]
    def chart(u,v):return u,v
    if repeat is not None:
        # If a full tile or its diagonal fits the perimeter closely,
        # rotate the entire chart so the back seam lands on repeats of
        # the same texel. Develop the vertical distances at true scale.
        if repeat<=0:raise ValueError('expected positive material repeat')
        run=radius*tau
        cycles=max(1,round(run/repeat))
        a,b=min(((cycles,0),(cycles,1),(max(1,cycles-1),1)),key=lambda q:abs(run-repeat*hypot(*q)))
        length=hypot(a,b)
        if abs(length*repeat-run)<.18*run:
            def chart(u,v):
                q=u*repeat/run
                return q*a-v*b/length,q*b+v*a/length
    prior=ring(rows[0])
    height=[p[2] for p in prior]
    distance=[radius*(a-angles[0]) for a in angles]+[radius*tau]
    for j,row in enumerate(rows[1:],1):
        current=ring(row)
        level=[h+hypot(*(q[j]-p[j] for j in range(3))) for h,p,q in zip(height,prior,current)]
        following=([radius*(a-angles[0]+spread(a,j)) for a in angles]
                   +[radius*(tau+spread(angles[0],j))]) if spread else distance
        for i in range(n):
            f.face(material,[prior[i],prior[i+1],current[i+1],current[i]],
                   uv=[chart(distance[i],height[i]),chart(distance[i+1],height[i+1]),
                       chart(following[i+1],level[i+1]),chart(following[i],level[i])])
        prior,height,distance=current,level,following


def _flake(a,at,left,right,depth):
    d=atan2(sin(a-at),cos(a-at))
    t=abs(d)/(left if d<0 else right)
    # Blunt crown, steep torn end and a thin feather on the scar.
    return depth*max(0.,min(1.-.34*t,1.38*(1.-t)))


def drum(f,stone,core,z0,r0,z1,r1,*,phase=0.,seam=1.25*pi,repeat=None):
    """Tapered remnant split obliquely through the core. Dimensions in metres.

    z0/r0 fix the lower bearing. z1/r1 give the centre and nominal radius
    of the fracture. Rotate the bedding plane with phase, independent of UVs.
    Supply repeat in metres for seamless circumferential sampling when the
    material permits a close whole-tile match.
    """
    from polish import circle
    if min(r0,r1,z1-z0)<=0:raise ValueError('invalid broken drum dimensions')
    _shear(f,(stone,core),max(r0,r1),max(r0,r1),z0+.111*(z1-z0),z1+.78*min(r0,r1))
    game=getattr(f,'profile','source')=='game'
    if f.lod:n=max(16,ceil(tau*max(r0,r1)/.14))
    elif game:n=max(27,ceil(tau*max(r0,r1)/.085))
    else:n=circle(max(r0,r1),64,stone)
    r=min(r0,r1,(z1-z0)*.59)
    # Include both walls of an opened fissure in the angular sampling.
    # The fissure dies within the crown. It never splits the bearing.
    crack=phase+.42
    def angle(a):
        return abs(atan2(sin(a-crack),cos(a-crack)))
    angles=[seam+tau*i/n for i in range(n)]
    if not f.lod:
        angles=[a for a in angles if angle(a)>(.169 if game else .094)]
        offsets=(-.097,-.025,0,.018) if game else (-.061,-.022,0,.016,.052)
        angles.extend(seam+(crack+d-seam)%tau for d in offsets)
        fork=crack+.289
        angles=[a for a in angles if abs(atan2(sin(a-fork),cos(a-fork)))>(.116 if game else .079)]
        offsets=(-.021,0,.022,.097) if game else (-.053,-.015,0,.016,.054)
        angles.extend(seam+(fork+d-seam)%tau for d in offsets)
        if game:
            for u in (.138,.604,.825,.969,1.145,1.229,1.429,2.623):
                t=seam+(phase+u-seam)%tau
                if min(abs(atan2(sin(t-a),cos(t-a))) for a in angles)>.046:angles.append(t)
        angles.sort()
        n=len(angles)
    def branch(b):
        return _flake(b,.709,.015,.016,.137)
    def plane(x,y):
        u=(x*cos(phase)+y*sin(phase))/r1
        v=(y*cos(phase)-x*sin(phase))/r1
        # Two bedding planes step along a single oblique fault. A local
        # secondary layer dies into the face, leaving broad readable beds.
        return z1+r*(-.348*u-.219*v+.088*tanh(26*(u-.34*v+.18))
                 -.053*tanh(23*(v+.19*u-.21))*min(1.,max(0.,u+.51))
                 +.009*sin(6.1*v+3.4*u)+.009*cos(13.8*u-9.2*v)
                 -.068*max(0.,min(1.,39*(u-.37*v-.14),7*(v+.318),5*(.619-v)))
                 +.038*max(0.,min(1.,28*(u-.32*v-.27),11*(v+.27),6*(.55-v)))
                 +.008*cos(31*u-16*v)*sin(12*v+6*u))
    def loss(b):
        # Asymmetric spalls taper to an intact shoulder. None of these
        # scars put a saw cut through every edge station on the rim.
        return max(_flake(b,.79,.42,.24,.341),_flake(b,1.06,.116,.29,.14),
                   _flake(b,-1.81,.16,.53,.21),_flake(b,-1.28,.138,.09,.099),
                   _flake(b,2.64,.228,.19,.127),_flake(b,-2.59,.297,.17,.223),
                   _flake(b,-.597,.231,.139,.142))
    layers=[(0,0),(.46,0),(.78,.13),(.92,.4),(1.,1.)] if f.lod else [
        (0,0),(.131,0),(.251,0),(.316,0),(.442,0),(.526,0),(.629,.012),(.76,.026),(.87,.074),
        (.943,.133),(.966,.499),(.991,.65),(1.,1.)]
    if game and not f.lod:
        layers=[(0,0),(.202,0),(.297,0),(.456,0),(.544,0),(.629,.012),(.767,.026),(.931,.12),(.971,.539),(1.,1.)]
    rows=[[] for _ in layers]
    for i in range(n):
        a=angles[i]
        b=a-phase
        chip=loss(b)
        bite=r*(.057+.017*cos(4*b)+.013*sin(11*b)+.009*cos(21*b)+.66*chip)
        cut=.198*max(0.,1.-angle(a)/.021)
        fork=branch(b)
        top=plane(r1*cos(a),r1*sin(a))-r*(chip+.68*cut+.54*fork+.009*sin(16*b)-.014)
        for row,(t,w) in zip(rows,layers):
            # At the broad loss a flake peels off down the flank. Keep
            # the bottom ring intact. The fissure widens towards the lip.
            tongue=_flake(b,.916-.301*(1-t),.239,.158,.099)
            flank=tongue*min(1,max(0,(t-.29)/.27))*max(0.,1.-w)
            split=cut*.47*min(1.,max(0.,(t-.435)/.28))
            split+=fork*.44*min(1.,max(0.,(t-.531)/.276))
            weather=.018*_flake(b,-.15,.42,.19,1.)*sin(t*pi)**2
            # Mineral bleed follows the torn edge of a shallow lamina.
            # Flakes continue down the flank and end above the bed.
            weather+=.022*_flake(b,1.63-.13*t,.246,.219,1.)*min(1.,max(0.,(t-.722)/.137))
            weather+=.016*_flake(b,.208+.07*t,.123,.181,1.)*max(0.,1.-abs(t-.76)*6.)
            # Shallow scales lift along the same cleavage, then terminate
            # abruptly. The fault forks across the face of the cylinder.
            for x,y,width,thickness,depth in ((1.147,.451,.282,.204,.076),
                    (1.285,.296,.187,.153,.026),(.118,.568,.244,.312,.047),
                    (-.05,.288,.189,.146,.043),(2.41,.71,.401,.124,.039),
                    (-2.41,.638,.293,.251,.087),(-2.177,.33,.177,.164,.052),
                    (-.72,.523,.347,.166,.064),(-.58,.267,.135,.135,.037)):
                g=atan2(sin(b-x),cos(b-x))
                weather+=depth*max(0.,min(1.,1.81-abs(g)*1.81/width,
                                      2.62-abs(t-y-.27*g)*2.62/thickness))
            radius=r0+(r1-r0)*t-bite*w-r*(flank+split+weather)
            z=z0+t*(top-z0)+r*(.68*cut+.54*fork)*t*(1-t**3)
            q=atan2(sin(b-.42),cos(b-.42))
            bend=min(1.,max(0.,(1.-t)*2.58),max(0.,(t-.33)/.194))
            a0=a-.191*max(0.,min(q/.289,(.599-q)/.31))*bend
            row.append((radius*cos(a0),radius*sin(a0),z))
    # A planar cap squeezes the wall of a 65 mm split into a 4 mm
    # strip of texture. Give the two clefts angular room inside a shared
    # chart, returning the allowance gradually to the adjacent shoulders.
    def open_cut(a,at,extent):
        d=atan2(sin(a-at),cos(a-at))
        ramp=max(-1.,min(1.,d/.017))
        width=.21 if (at==crack)==(d<0) else .144
        return ramp*extent*max(0.,1.-abs(d)/width)
    def spread(a,j):
        t=layers[j][0]
        return (open_cut(a,crack,.067)*min(1.,max(0.,(t-.435)/.28))
               +open_cut(a,crack+.289,.052)*min(1.,max(0.,(t-.531)/.276)))
    wrap(f,stone,rows,(r0+r1)*.5,angles,spread=None if f.lod else spread,repeat=repeat)
    lower=rows[0]
    upper=rows[-1]
    def flat(material,poly):
        def uv(p):
            x,y,z=p
            if f.lod or z==z0:return x,y
            t=hypot(x,y)/r1
            a=atan2(y,x)
            turn=open_cut(a,crack,.086)*min(1.,max(0.,(t-.209)/.236))
            turn+=open_cut(a,crack+.289,.073)*min(1.,max(0.,(t-.325)/.264))
            return x*cos(turn)-y*sin(turn),y*cos(turn)+x*sin(turn)
        f.face(material,poly,uv=[uv(p) for p in poly])
    for i in range(n):flat(stone,[(0,0,z0),lower[i],lower[i-1]])
    last=upper
    paths=(.965,.908,.838,.719,.585,.452,.32,.188,.085)
    if game:paths=(.891,.731,.521,.311,.112)
    for t in ((.79,.46,.15) if f.lod else paths):
        inside=[]
        for a,(x,y,z) in zip(angles,upper):
            u,v=x*t,y*t
            # A low step where the side flake meets the older stone.
            h=plane(u,v)+(z-plane(x,y))*t**6+.007*r*sin(16*u/r1+7*v/r1)*t*(1.-t)
            h-=r*.18*max(0.,1.-angle(a)/.021)*(1.-t**6)*min(1.,max(0.,(t-.29)/.31))
            h-=r*.77*branch(a-phase)*(1-t**6)*min(1.,max(0.,(t-.62)/.23))
            inside.append((u,v,h))
        for i in range(n):
            flat(core,[last[i-1],last[i],inside[i],inside[i-1]])
        last=inside
    for i in range(n):flat(core,[last[i-1],last[i],(0,0,plane(0,0))])


def head(f,stone,core,width,depth,height,*,phase=0.,exposure=1.):
    """A broken, chamfered rectangular block rising along local +Z.
    Set the frame on the mating plane. The entire original bed lies on
    z=0 and the fracture remains within the source envelope. Phase rotates
    the rake of the split. Exposure controls the loss of the old arris.
    """
    if min(width,depth,height)<.05 or not 0<=exposure<=1:
        raise ValueError('invalid fracture stock')
    X,Y=width*.5,depth*.5
    _shear(f,(stone,core),X,Y,.14*height,height)
    r=min(X,Y,height)
    c=.126*r
    corners=[(-X+c,-Y),(X-c,-Y),(X,-Y+c),(X,Y-c),
             (X-c,Y),(-X+c,Y),(-X,Y-c),(-X,-Y+c)]
    def plane(x,y):
        u=x/X*cos(phase)+y/Y*sin(phase)
        v=y/Y*cos(phase)-x/X*sin(phase)
        step=tanh(19*(v-.286*u-.228))
        # A second lamina shears away from the same sloping fault.
        # Carry it across the core. Stop before the opposite arris.
        sheet=max(0.,min(1.,22*(v-.332*u+.33),14*(.223-v+.28*u),
                        8*(u+.512),6*(.658-u)))
        return height*(.678-.146*u+.082*step+.012*sin(8*v+u)
                       +.017*cos(10*u-5*v)+.007*sin(16*v-7*u)
                       -.094*sheet*exposure)
    game=getattr(f,'profile','source')=='game'
    small=min(width,depth)<.15
    levels=(((0.,0.),(1.,1.)) if f.lod else
            ((0.,0.),(.71,.14),(1.,1.)) if small else
            ((0.,0.),(.52,.032),(.781,.089),(.941,.514),(1.,1.)))
    if game and not f.lod:
        levels=((0.,0.),(.79,.117),(1.,1.)) if small else ((0.,0.),(.651,.04),(.927,.308),(1.,1.))
    rings=[[] for _ in levels]
    lengths=[0.]
    for k,(x,y) in enumerate(corners):
        a,b=corners[(k+1)%8]
        length=hypot(a-x,b-y)
        n=1 if f.lod or small else ceil(length/(.154 if game else .086))
        for j in range(n):
            t=j/n
            if j:t+=.16*sin(phase+4.1*k+2.44*j)/n
            u,v=x+(a-x)*t,y+(b-y)*t
            if j:lengths.append(start+length*t)
            else:start=lengths[-1]
            theta=atan2(v/Y,u/X)-phase
            flake=max(_flake(theta,.419,.421,.154,.27),
                      _flake(theta,.91,.13,.18,.075),
                      _flake(theta,-2.31,.15,.359,.168),
                      _flake(theta,2.31,.279,.173,.254),
                      _flake(theta,-.87,.316,.181,.189))
            loss=exposure*(flake+.024*(1.+sin(13*theta)*cos(7*theta)))
            top=plane(u,v)-height*loss*.804
            retreat=.043+loss
            for ring,(h,w) in zip(rings,levels):
                # A plate comes away from the side below the primary
                # break, dying sharply into a broad shoulder on the bed.
                lip=exposure*_flake(theta+.18*h,-1.784,.462,.23,.065)
                lip*=max(0.,1.-abs(h-.71)*3.46)
                shrink=1.-(w*retreat+lip)*r/max(X,Y)
                ring.append((u*shrink,v*shrink,h*top))
        lengths.append(start+length)
    wrap(f,stone,rings,lengths[-1]/tau,[tau*u/lengths[-1] for u in lengths[:-1]])
    def face(m,points):
        f.face(m,points,uv=[p[:2] for p in points])
    for j,p in enumerate(rings[0]):
        face(stone,[(0,0,0),p,rings[0][j-1]])
    last=rings[-1]
    if not small and not f.lod:
        # Follow the bedding seam with paired rows. A convex inner bed
        # lets the triangulation follow these rows instead of drawing a
        # fan of long ridges toward one point in the middle of every cap.
        from scipy.spatial import Delaunay
        rows=[]
        for station in range(len(last)):
            x0,y0,_=rings[0][station]
            t=.57/hypot(x0/X,y0/Y)
            u,v=x0*t,y0*t
            rows.append((u,v,plane(u,v)))
        if not game:
            half=[]
            for (x,y,z),(a,b,_) in zip(last,rows):
                u,v=.64*x+.36*a,.64*y+.36*b
                half.append((u,v,plane(u,v)+(z-plane(x,y))*.27))
            for j,p in enumerate(half):face(core,[last[j-1],last[j],p,half[j-1]])
            last=half
        for j,p in enumerate(rows):face(core,[last[j-1],last[j],p,rows[j-1]])
        for k in range(5 if game else 9):
            u=-.443+.886*k/(4 if game else 8)
            for boundary in (-.37,-.28,.176,.278):
                v=.286*u+boundary+.018*sin(u*12+phase)
                if hypot(u,v)>.511:continue
                x=X*(u*cos(phase)-v*sin(phase))
                y=Y*(v*cos(phase)+u*sin(phase))
                rows.append((x,y,plane(x,y)))
        for i,j,k in Delaunay([(x/X,y/Y) for x,y,z in rows]).simplices:
            face(core,[rows[i],rows[j],rows[k]])
        return
    paths=(.705,)
    # A displaced core avoids a fan of ridges meeting at the precise
    # centre of every break. Retain a single chart over the torn bed.
    cx=.147*X*cos(phase+.83)
    cy=.158*Y*sin(phase+.83)
    for t in (() if f.lod else paths):
        row=[]
        for x,y,z in rings[-1]:
            u,v=t*x+(1.-t)*cx,t*y+(1.-t)*cy
            row.append((u,v,plane(u,v)+(z-plane(x,y))*t**5))
        for j,p in enumerate(row):
            face(core,[last[j-1],last[j],p,row[j-1]])
        last=row
    for j,p in enumerate(last):
        face(core,[last[j-1],p,(cx,cy,plane(cx,cy))])


def terminal(f,stone,core,x,y,z,radius,thickness,depth,start,end,*,side,phase,exposure=1.):
    """End block of a circular archivolt, cut in its radial frame.
    Angles increase from spring toward crown on both halves. x,y,z
    locate the circle centre, side=+1 takes the right half of the arch.
    """
    import numpy as np
    if side not in (1,-1) or not 0<end-start<pi/2 or radius<=0:
        raise ValueError('invalid arch orientation or interval')
    s=side
    c=radius+thickness*.5
    axes=np.array([[cos(start),0,-s*sin(start)],[0,1,0],[s*sin(start),0,cos(start)]])
    with f.at(x+s*c*cos(start),y,z+c*sin(start),axes=axes):
        head(f,stone,core,thickness,depth,(end-start)*c,phase=phase,exposure=exposure)


def _shear(f,materials,w,d,lo,hi,*,rounded=False):
    """Record an oriented region on the broken surface above its intact bed."""
    if f.lod:return
    if not hasattr(f,'shears'):f.shears={}
    box=(f.org+f.R@[0.,0.,.5*(hi+lo)],f.R.copy(),(w+.009,d+.009,.5*(hi-lo)))
    for mat in set(materials):
        f.shears.setdefault(mat,[]).append(box+(True,) if rounded else box)


def _worn_corners(v):
    """Blend across chipped stone without turning an angular return inside out.

    Index by exact corner position. Taper the contribution continuously with
    the opening angle, and bound every result against the true facet normal.
    """
    import numpy as np
    from tooling import identify
    _,ids=identify(v)
    p=v[:,:3].astype(float).reshape(-1,3,3)
    a,b=(np.roll(p,i,axis=1)-p for i in (-1,1))
    cross=np.cross(a,b).reshape(-1,3)
    length=np.linalg.norm(cross,axis=1)
    if not np.all(length>0):raise ValueError("Degenerate triangle at worn edge")
    normal=cross/length[:,None]
    angle=np.arctan2(length,(a*b).sum(2).ravel())
    # Each row considers the corners welded at this vertex only.
    count=np.bincount(ids)
    begin=np.cumsum(count)-count
    order=np.argsort(ids,kind='stable')
    n=count[ids]
    i=np.repeat(np.arange(len(v)),n)
    j=order[begin[ids[i]]+np.arange(len(i))-np.repeat(np.cumsum(n)-n,n)]
    dot=np.einsum('ij,ij->i',normal[i],normal[j])
    u=np.clip((dot+.305)/.837,0,1)
    weights=angle[j]*u*u*(3-2*u)
    blended=np.zeros_like(normal)
    np.add.at(blended,i,weights[:,None]*normal[j])
    axial=np.einsum('ij,ij->i',normal,blended)
    lateral=blended-normal*axial[:,None]
    # Keep at least cos(36 degrees) of the geometric normal.
    falloff=np.maximum(np.linalg.norm(lateral,axis=1)/.7265,.000001)
    corrected=normal*np.maximum(axial,falloff)[:,None]+lateral
    d=corrected/np.linalg.norm(corrected,axis=1)[:,None]
    # A very small change in split normal creates a complete extra NIF
    # vertex. Reuse a direction within three degrees at the same position
    # when it stays inside the normal limit for this facet too.
    keep=np.arange(len(d))
    safe=(np.einsum('ij,ij->i',d[i],d[j])>=.99863)&(np.einsum('ij,ij->i',normal[i],d[j])>.809018)
    np.minimum.at(keep,i[safe],j[safe])
    v[:,3:6]=d[keep]


def sharpen(mesh,regions):
    """Rebuild just the torn faces after stock relief. Keep the common
    normal policy on the intact bearing, dressed mouldings and other stone.
    """
    import numpy as np
    from tooling import smooth
    for m,cuts in regions.items():
        if m not in mesh:continue
        v=mesh[m]
        p=v[:,:3].reshape(-1,3,3).mean(1)
        mask=np.zeros(len(p),bool)
        worn=np.zeros(len(p),bool)
        for box in cuts:
            centre,frame,half=box[:3]
            target=worn if len(box)>3 and box[3] else mask
            target|=(np.abs((p-centre)@frame)<=half).all(axis=1)
        if worn.any():
            near=worn.repeat(3)
            slab=v[near]
            _worn_corners(slab)
            v[near,3:6]=slab[:,3:6]
        if not mask.any():continue
        take=mask.repeat(3)
        slab=v[take]
        smooth(slab,17.)
        v[take,3:6]=slab[:,3:6]


def battered(f,m,x,y,profile,n=12,a=0,*,phase=0.,exposure=1.,grade=None):
    """Turned plinth with flakes at its projecting rim. Use the regular
    turned section and its UVs, keeping the shaft socket and foot untouched.
    Supply grade in local metres to cut a scoured face and return a mineral
    fillet to paving on the buried course only.
    """
    from polish import circle,cut_profile
    if f.lod:return f.turn(m,x,y,profile,n,a)
    if not 0<=exposure<=1:raise ValueError('invalid exposure')
    start=profile[0][0]
    high=profile[-1][0]
    radius=max(r for _,r in profile)
    game=getattr(f,'profile','source')=='game'
    n=max(n,ceil(tau*radius/.106)) if game else circle(radius,n,m)
    p=profile if game else cut_profile(profile,m)
    rim=max(z for z,r in p if r>.956*radius)
    amp=min(radius*.109,(high-start)*.189,(radius-profile[-1][1])*.63)*exposure
    if amp<=0:return f.turn(m,x,y,profile,n,a)
    angles=[a+tau*j/n for j in range(n)]
    if game:
        for u in (.28,.391,.492,.677,.801,1.22,1.389,2.83,2.941):
            angle=a+(phase+u-a)%tau
            if min(abs(atan2(sin(angle-b),cos(angle-b))) for b in angles)>.036:angles.append(angle)
        angles.sort()
        n=len(angles)
    # An exposed buried course is fretted where it meets paving. Insert
    # new stations only in a tall unbroken stretch of the original face.
    band={}
    if grade is not None and exposure:
        for j,((low,r0),(top,r1)) in enumerate(zip(p,p[1:])):
            span=min(radius*.223,grade-low,(top-grade)*.756)
            if span<.051:continue
            for level in (-.381,.143,.516,.96):
                h=grade+span*level
                band[h]=(span,level)
            p=[*p[:j+1],*((h,r0+(r1-r0)*(h-low)/(top-low)) for h in band),*p[j+1:]]
            break
    rings=[]
    for h,r in p:
        points=[]
        for t in angles:
            q=t-phase
            scale=max(0.,min(1.,(r-profile[-1][1])/(radius-profile[-1][1])))
            step=(h-rim)/amp
            loss=max(_flake(q,.413-step*.071,.262,.123,.564),
                     _flake(q,.574-step*.067,.085,.137,.264),
                     _flake(q,1.354-step*.097,.158,.239,.393),
                     _flake(q,2.942-step*.064,.177,.307,.336),
                     _flake(q,-1.54-step*.103,.347,.103,.771),
                     _flake(q,-.707+.077*step,.304,.181,.835),
                     _flake(q,-.52+.113*step,.097,.113,.573),
                     _flake(q,-2.377+.108*step,.162,.378,.677))
            # Rake and indentation both decay inside the shoulder.
            strike=amp*scale*max(0.,min(1.,1.15+step*.553))*(loss+.051+.037*sin(17*q+step))
            # An older strike follows the grain from the crown to the
            # projecting lower moulding. Its short shoulders fold inward.
            notch=_flake(q,.708-.047*step,.23,.18,.84)
            notch+=_flake(q,.468-.04*step,.069,.049,.49)
            strike=max(strike,amp*scale*notch*max(0.,min(1.,1.232-.196*step)))
            if h==start:strike=0.
            R=r-.876*strike
            Z=h-.576*strike
            if h in band:
                span,level=band[h]
                run=.53+.18*cos(4*q+.21)+.13*sin(13*q)+.11*cos(23*q+.71)
                chip=max(_flake(q,-.964-.217*level,.32,.198,.82),
                         _flake(q,-2.27+.106*level,.167,.203,.68),
                         _flake(q,.729+.302*level,.16,.312,.78),
                         _flake(q,2.245-.143*level,.183,.257,.9))
                wash=max(0.,1.-abs(level-.272)*1.98)
                R-=exposure*span*((.194*run+.448*chip)*wash+.179*chip*max(0,level))
                Z+=exposure*span*(run-.5)*.452
            points.append((x+R*cos(t),y+R*sin(t),Z))
        rings.append(points)
    for row,sign in ((rings[0],-1),(rings[-1],1)):
        for j in range(n):
            f.face(m,[(x,y,row[0][2]),row[j-1],row[j]][::sign])
    f.loft(m,rings,cap=False)
    if band:
        # A broken collar of packed mineral fines settles into the
        # undercut of a scoured plinth. The toe stays inside the original
        # radial envelope and disappears below the adjacent flags.
        rows=[[] for _ in range(4)]
        for t in angles:
            q=t-phase
            lobe=.37+.153*cos(5*q)+.125*sin(11*q+.48)+.097*cos(17*q-.44)
            lobe+=.241*_flake(q,-.894,.381,.192,1.)
            height=span*max(.032,min(.597,lobe-.118))*exposure
            for row,(inset,z) in zip(rows,((.71,-.484*span),(.011,-.484*span),
                    (.065+.048*cos(7*q+.8),height*.236),(.71,height*1.36))):
                R=radius-inset*span
                row.append((x+R*cos(t),y+R*sin(t),grade+z))
        wrap(f,'basalt',rows+[rows[0]],radius,angles)

def archivolt(f,m,x,y,z,r,t,depth,start,end,*,free=0,trim=False):
    """Surviving curved voussoir. Match the radial joint at each sound end.
    free=-1 rives the starting end, +1 rives the finishing end. A moulding
    breaks behind the body of the stone so it still bears on the core.
    """
    if free not in (-1,0,1) or not 0<end-start<pi/2 or min(r,t,depth)<=0:
        raise ValueError('invalid arch stock')
    from polish import edge
    R=r+t*.5
    game=getattr(f,'profile','source')=='game'
    phase=25.64*start-2.81*y+1.354*z+.667*x+(3.54*r if trim else 0.)
    C,S=cos(phase),sin(phase)
    length=R*(end-start)
    h=depth*.5
    n=ceil(length/(.159 if game else .053))
    if game and trim and not free:n=1
    if free and not game:n=max(n,6)
    if game and free:
        # Spend the low-angle arc budget on the exposed end planes.
        # A 0.19 m chord deviates less than 2 mm at a 2.82 m radius.
        step=min(.19,(.016*r)**.5)
        n=max(3,ceil(length/step))
    # Position each bevel along the original cut. The wider damage on
    # the salient corner dwindles before reaching the bearing or return.
    cut=min(.147*t,.167*depth,.147*length,edge(m,.021,min(t,depth)))
    rows=[]
    def fault(u,v):
        g=u*C-v*S
        k=u*S+v*C
        shelf=max(0.,min(1.,10*(g-.162*k+.22),6*(.511-g+.21*k),4*(.562-k)))
        bite=.148*max(0.,min(1.,6*(1.14-abs(u-.21)),6*(-v-.567)))
        exposure=.153-.082*g+.04*k+.079*tanh(17*(k-.23*g-.15))+.024*cos(g*7+k)+.135*shelf+bite
        if trim or not free:return exposure
        # Two opened bedding planes visible in the torn core. Stagger the
        # lip along the grain, thin the shallower plane at its ends and
        # let weathering recede into the broken edge without a flat clamp.
        p=v-.093*u-.043*sin(phase+3.1*u)
        lip=.085*(.76+.24*cos(phase+4*u))*tanh(22*(p+.17))
        ledge=.047*(.57+.43*cos(3.6*u))*tanh(23*(p+.552))
        # Blend the torn core into the original rim.
        band=max(0.,min(1.,(1.-max(abs(u),abs(v)))/.196))
        shear=.085*tanh(27*(u-.334*v+.029))-.075*tanh(29*(u-.215*v+.396))
        slip=.048*cos(phase-9.8*u+4.11*v)-.013*sin(22*u+1.42*v)
        opening=.64*exposure+1.18*slip-.91*lip-1.05*ledge+.083*u+.48*shear
        patch=.179+.148*tanh((opening-.161)/.148)
        rim=.71*exposure+.083*u-.065*v+.053
        return rim+band*(patch-rim)
    for j in range(n+1):
        q=j/n
        fade=((1-q) if free<0 else q) if free else 0.
        def corner(k):
            a=phase+1.626*k
            gouge=max(0.,cos(a+.8))**2*max(0.,1.-abs(q-.49-.139*sin(a))*3.68)
            spall=0.
            if free and not trim and k in (0,1):
                spall=min(.08*t,.108*depth)*(.66+.31*cos(phase+2.17*k+q*9))*fade
            return min(.319*t,.319*depth,spall+cut*(.861+.233*sin(a+8*q)+.19*cos(15*q+2*a)+1.762*gouge+.84*fade))
        d,e,g,k=map(corner,range(4))
        section=[(0,-h+d),(d,-h),(t-e,-h),(t,-h+e),
                 (t,h-g),(t-g,h),(k,h),(0,h-k)]
        if free:
            # Trace the wandering edge of the end cut. Intermediate
            # stations also carry two shallow dish-shaped hammer blows.
            points=[]
            for a,(u,v) in enumerate(section):
                points.append((u,v))
                if a%2:
                    b,c=section[(a+1)%8]
                    count=(2 if trim else 3) if game else (3 if trim else 5)
                    if not trim and a in (3,7):count=4 if game else 7
                    for i in range(1,count):
                        s=i/count
                        pinch=.19+.42*fade+.61*max(0.,1.-abs(.49-q)*3.45)*max(0.,sin(3*a+s))
                        loss=cut*pinch*(.91+.71*sin(phase+q*6+9*s))
                        if not trim and a in (3,7):
                            # A broken arris exposes the flank below a chipped upper cheek.
                            v1=(v+s*(c-v))/h
                            edge_hit=max(0.,1.-abs(v1+.371-.065*sin(phase+8*q))*3.78)
                            loss+=min(.071*t,.102*depth)*edge_hit*fade**1.7
                        if (trim and a==5) or (not trim and a==1):loss=min(.008,loss)
                        points.append((u+s*(b-u)+loss*((a==7)-(a==3)),
                                       v+s*(c-v)+loss*((a==1)-(a==5))))
            section=points
        def point(u,v,amount=0.):
            loss=fault(2*u/t-1.,v/h)+amount
            recession=(.438+.258*loss if trim else min(.365,max(.009,loss))) if free else 0.
            # Shorten the sound moulding a little to free its mating
            # joint. The other end follows the broken stone.
            retreat=.009*free*(1-fade) if trim else 0.
            a=start+(end-start)*(q-free*fade*recession+retreat)
            return x+(r+u)*cos(a),y+v,z+(r+u)*sin(a)
        if not trim and free:
            # A single broad impact carries through the upper arris.
            section=[(u,v+.093*depth*fade**3*max(0.,1.-abs(u/t-.62)*3.6)
                        *max(0.,-v/h)) for u,v in section]
        if not free and not trim and j in (0,n):
            # Withdraw the two cheeks without thinning the radial bed.
            # The joint opens onto the underlying recessed mortar.
            section=[(u,v*(1.-cut/h*(.27+.312*sin(2.36*u+phase+j)**2))) for u,v in section]
        rows.append([point(u,v) for u,v in section])
        if j and j!=n:continue
        side=1 if j else -1
        def cap(poly):
            f.face(m,[p for p,uv in poly][::side],uv=[uv for p,uv in poly][::side])
        if free==side:
            last=list(zip(rows[-1],section))
            if not trim:
                # Align short rows with the two sides of the step in
                # the opened bedding plane. Keep a convex inner patch.
                from scipy.spatial import Delaunay
                inside=[]
                def radius(u,v):
                    return ((2*u/t-1)**6+(v/h)**6)**(1./6.)
                reach=min(.775,.912*min(radius(u,v) for u,v in section))
                for u,v in section:
                    # A convex inset near the fractured edge shares all
                    # boundary stations with the existing dressed cheeks.
                    scale=reach/radius(u,v)
                    a,b=t*.5+(u-t*.5)*scale,v*scale
                    inside.append((point(a,b,-.012),(a,b)))
                for i,p in enumerate(inside):
                    cap([last[i-1],last[i],p,inside[i-1]])
                # Sample the crown and both cheeks of each raised lip.
                # The lower third remains sparse on both profiles.
                cols=8 if game else 13
                for col in range(cols):
                    column=-.66+1.32*col/(cols-1)
                    for row,horizon in enumerate((-.625,-.55,-.47,-.273,-.165,-.078,.168,.492)):
                        u=column+.024*sin(phase+row*1.688+col*4.31)
                        v=horizon+.093*u+.043*sin(phase+3.1*u)
                        if u**6+v**6>=(.936*reach)**6:continue
                        a,b=t*.5*(1.+u),h*v
                        inside.append((point(a,b),(a,b)))
                for tri in Delaunay([uv for _,uv in inside]).simplices:
                    cap([inside[q] for q in tri])
                continue
            for scale in ((.534,) if game else (.764,.381)):
                inside=[]
                for u,v in section:
                    a,b=t*.5+(u-t*.5)*scale,v*scale
                    inside.append((point(a,b,-.024*(1.-scale)),(a,b)))
                for i,p in enumerate(inside):
                    cap([last[i-1],last[i],p,inside[i-1]])
                last=inside
            centre=(point(.5*t,0.,-.024),(.5*t,0.))
            for i,p in enumerate(last):cap([last[i-1],p,centre])
        elif free:
            centre=(point(.5*t,0.),(.5*t,0.))
            last=list(zip(rows[-1],section))
            for i,p in enumerate(last):cap([last[i-1],p,centre])
        else:
            cap(list(zip(rows[-1],section)))
    f.loft(m,rows,((phase*.731)%1,(phase*.419)%1),cap=False)
    if free:
        import numpy as np
        a=start if free<0 else end
        c=R
        axes=np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
        with f.at(x+c*cos(a),y,z+c*sin(a),axes=axes):
            interval=(-.55*length,.011) if free>0 else (-.011,.55*length)
            _shear(f,[m],t*.5,depth*.5,*interval,rounded=True)
