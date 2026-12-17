"""Riven masonry. The bearing, supports and collision belong to the caller."""
from math import tau, pi, sin, cos, hypot, atan2, tanh, ceil


def wrap(f,material,rows,radius,angles,*,spread=None):
    """Develop a stack of irregular round courses onto a single sheet.

    The first station is the back seam. Developed vertical distances include
    the cut of each spall. Reusing a from-scratch projection on each facet
    would repeat a narrow strip of the same stone around the whole drum.
    """
    n=len(rows[0])
    def ring(row):
        return row+[row[0]]
    prior=ring(rows[0])
    height=[p[2] for p in prior]
    distance=[radius*(a-angles[0]) for a in angles]+[radius*tau]
    for j,row in enumerate(rows[1:],1):
        current=ring(row)
        level=[h+hypot(*(q[j]-p[j] for j in range(3))) for h,p,q in zip(height,prior,current)]
        following=([radius*(a-angles[0]+spread(a,j)) for a in angles]
                   +[radius*(tau+spread(angles[0],j))]) if spread else distance
        for i in range(n):
            a,b=distance[i:i+2]
            c,d=following[i:i+2]
            f.face(material,[prior[i],prior[i+1],current[i+1],current[i]],
                   uv=[(a,height[i]),(b,height[i+1]),
                       (d,level[i+1]),(c,level[i])])
        prior,height,distance=current,level,following


def _flake(a,at,left,right,depth):
    d=atan2(sin(a-at),cos(a-at))
    t=abs(d)/(left if d<0 else right)
    # Blunt crown, steep torn end and a thin feather on the scar.
    return depth*max(0.,min(1.-.34*t,1.38*(1.-t)))


def drum(f,stone,core,z0,r0,z1,r1,*,phase=0.,seam=1.25*pi):
    """Tapered remnant split obliquely through the core. Dimensions in metres.

    z0/r0 fix the lower bearing. z1/r1 give the centre and nominal radius
    of the fracture. Rotate the bedding plane with phase, independent of UVs.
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
                   _flake(b,2.64,.228,.19,.127))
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
                    (-.05,.288,.189,.146,.043),(2.41,.71,.401,.124,.039)):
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
    wrap(f,stone,rows,(r0+r1)*.5,angles,spread=None if f.lod else spread)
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
        return height*(.682-.146*u+.076*step+.018*sin(8*v+u)
                       +.012*cos(10*u-5*v)+.009*sin(16*v-7*u))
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
                      _flake(theta,-2.31,.15,.359,.168))
            loss=exposure*(flake+.024*(1.+sin(13*theta)*cos(7*theta)))
            top=plane(u,v)-height*loss*.804
            retreat=.043+loss
            for ring,(h,w) in zip(rings,levels):
                shrink=1.-w*retreat*r/max(X,Y)
                ring.append((u*shrink,v*shrink,h*top))
        lengths.append(start+length)
    wrap(f,stone,rings,lengths[-1]/tau,[tau*u/lengths[-1] for u in lengths[:-1]])
    def face(m,points):
        f.face(m,points,uv=[p[:2] for p in points])
    for j,p in enumerate(rings[0]):
        face(stone,[(0,0,0),p,rings[0][j-1]])
    last=rings[-1]
    paths=(.705,) if small else (.791,.431) if game else (.902,.693,.401)
    for t in (() if f.lod else paths):
        row=[(t*x,t*y,plane(t*x,t*y)+(z-plane(x,y))*t**5) for x,y,z in rings[-1]]
        for j,p in enumerate(row):
            face(core,[last[j-1],last[j],p,row[j-1]])
        last=row
    for j,p in enumerate(last):
        face(core,[last[j-1],p,(0,0,plane(0,0))])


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


def _shear(f,materials,w,d,lo,hi):
    """Record an oriented region on the broken surface above its intact bed."""
    if f.lod:return
    if not hasattr(f,'shears'):f.shears={}
    for mat in set(materials):
        f.shears.setdefault(mat,[]).append((f.org+f.R@[0.,0.,.5*(hi+lo)],
                                            f.R.copy(),(w+.009,d+.009,.5*(hi-lo))))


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
        for centre,frame,half in cuts:
            mask|=(np.abs((p-centre)@frame)<=half).all(axis=1)
        if not mask.any():continue
        take=mask.repeat(3)
        slab=v[take]
        smooth(slab,17.)
        v[take,3:6]=slab[:,3:6]


def battered(f,m,x,y,profile,n=12,a=0,*,phase=0.,exposure=1.):
    """Turned plinth with flakes at its projecting rim. Use the regular
    turned section and its UVs, keeping the shaft socket and foot untouched.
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
                     _flake(q,-1.54-step*.103,.347,.103,.771))
            # Rake and indentation both decay inside the shoulder.
            strike=amp*scale*max(0.,min(1.,1.15+step*.553))*(loss+.051+.037*sin(17*q+step))
            # An older strike follows the grain from the crown to the
            # projecting lower moulding. Its short shoulders fold inward.
            notch=_flake(q,.708-.047*step,.23,.18,.84)
            notch+=_flake(q,.468-.04*step,.069,.049,.49)
            strike=max(strike,amp*scale*notch*max(0.,min(1.,1.232-.196*step)))
            if h==start:strike=0.
            R=r-.876*strike
            points.append((x+R*cos(t),y+R*sin(t),h-.576*strike))
        rings.append(points)
    for row,sign in ((rings[0],-1),(rings[-1],1)):
        for j in range(n):
            f.face(m,[(x,y,row[0][2]),row[j-1],row[j]][::sign])
    f.loft(m,rings,cap=False)
