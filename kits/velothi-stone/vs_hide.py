"""What the Dunmer of Thornmarsh put up themselves: hide sewn over hoops, stone cut square, terraces with no bend in them.

    hide_dome(r, h)      a netch-hide house, lit through: its door is a low porch of stone and hoop
    barn(w, d, h)        a square stone barn with a slab roof
    hide_room(r, h)      the inside of a hide dome
"""
from vs_stock import *  # noqa: F401,F403
from vs_stock import ASH, WALL, TRIM, FLOOR, METAL, HIDE, PLANK, BRZ, WOOD, DARK, ROPE, FIBRE, CUT, Face, Mesh, Polygon, block, box, craft, curve, damp, egg, faced, math, mesh, np, parts, rand, row, sh, strip, sweep, tube, unit
import vs_tower as T

STONE = craft.Stock(TRIM, dict(a=CUT["plain"], end=CUT["plain"]), 2., "stone")


def _join(m,bay,split,inside,seed):
    """A rolled vertical return. Saddle stitches draw both edges into the same rib."""
    rng=np.random.default_rng(seed)
    for k,(a,b) in enumerate(zip(bay,bay[1:])):
        # Follow successive cuts across the bay. A splice on the
        # inside follows the straight binding of the smoke liner.
        bottom,top=(split,split) if inside else split[k:k+2]
        d=b[top]-a[bottom]
        along=unit(d)
        across=unit(a[bottom+1]-a[bottom-1])
        normal=unit(np.cross(across,along))*(-1 if inside else 1)
        t=np.linspace(0.,1.,7)
        crease=np.sin(math.pi*t)
        waviness=rng.uniform(-.029,.029)*crease+.007*np.sin(4*math.pi*t)
        line=a[bottom]+t[:,None]*d+waviness[:,None]*across
        # Seat both edges in the hide and wrinkle the raised middle.
        x=np.linspace(-1,1,5)[:,None,None]
        relief=.046+.009*np.sin(5*math.pi*t)
        lap=line+.082*x*across+((1-x*x)*relief[:,None]-.009)*normal
        # The cut-out fringe of the cloth sheet leaves gaps across a
        # narrow binding. Use opaque grain for the folded leather.
        uv=np.stack(np.broadcast_arrays(t*.62,.4+x[...,0]*.065),2)
        shade=np.array([.31,.61,.47,.76,.36])[:,None,None]*[.93,.46,.19]
        m.grid(ASH,lap,uv,np.repeat(shade,len(t),axis=1),flip=not inside)
        for j in range(1,7,2):
            s=across*(.092 if inside else .142)+along*(.026 if inside else .055)*(-1)**(j//2)
            c=line[j]
            depth,width,arch=(.029,.36,.069) if inside else (.146,.62,.059)
            if not inside:
                # A sinew pulled taut over the rolled leather, buried at both ends.
                q=np.linspace(-1,1,5)[:,None]
                path=c+q*s+normal*(.051-.165*q*q)
                tube(m,ASH,path,.012,3,(1.12,.74,.39))
                continue
            tube(m,ASH,[c-s-depth*normal,c-width*s+arch*normal,
                             c+width*s+arch*normal,c+s-depth*normal],
                 .014,4,(1.19,.88,.57) if j!=5 else (.63,.35,.17))


def _cuts(i,course,r,count):
    # Adjacent odd pieces are sewn on the bias. No joint crosses a rib.
    offset=i+course+round(10*r)
    start=2+offset%3
    # Follow a triangle edge, including on the most slack skins.
    return [min(4,start+(j if offset%4!=1 else 0)) for j in range(count)]


def joins(r,h,wall,course,inside=False,seed=0,n=14):
    """Optional lacing for one whole course on either side of the hide."""
    G=_canopy(Mesh(),r,h,wall,n,inside,rand(("netch",r,h,seed)))
    m=Mesh()
    lo,hi=((0,1),(1,3),(3,6))[course]
    for i in range(n):
        if i==0 and lo<3:
            continue
        skin=G[lo:hi+1,6*i:6*i+7]
        cut=2+(i+course)%3 if inside else _cuts(i,course,r,len(skin))
        _join(m,skin,cut,inside,412+i*5+course)
    return m


def _puckers(m,skin,uv,shade,seed):
    """Tension ridges drawn in from alternating sides, leaving bay edges intact."""
    rng=np.random.default_rng(seed)
    def corners(a):
        return np.stack((a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]),2)
    p=corners(skin)
    tex=corners(uv)
    c=corners(shade[...,None])
    axis=unit(np.cross(p[:,:,1]-p[:,:,0],p[:,:,3]-p[:,:,0]))
    low=rng.uniform(.08,.26,p.shape[:2])
    v=np.where(rng.random(low.shape)>.5,low,1-low)
    u=rng.uniform(.17,.82,low.shape)
    w=np.stack([(1-u)*(1-v),(1-u)*v,u*v,u*(1-v)],2)[...,None]
    def centre(a):
        return np.sum(a*w,axis=2)
    def fan(a,q):
        return np.stack([a,np.roll(a,-1,axis=2),np.broadcast_to(q[:,:,None],a.shape)],3)
    peak=centre(p)+rng.uniform(.018,.047,u.shape)[...,None]*axis
    tint=centre(c)*rng.uniform(.69,.94,(*u.shape,1))
    col=fan(c,tint)*[1.,.93,.83]
    m.tris(HIDE,fan(p,peak),fan(tex,centre(tex)),col)


def _canopy(m, r, h, wall, n, inside, R):
    """Six cuts between ribs. The first bay ends at the porch head."""
    sign = -1 if inside else 1
    a = -math.pi/2-math.pi/n+np.linspace(0, math.tau, 6*n+1)
    radial = np.stack([np.cos(a), np.sin(a), np.zeros_like(a)], 1)
    t = np.linspace(0, math.pi/2, 10)
    radius = np.maximum(.36, r/math.cos(math.pi/n)*np.cos(t)**.8)
    height = wall+h*np.sin(t)
    G = radius[:, None, None]*radial + height[:, None, None]*T.Z_
    for i in range(n):
        bay = G[:, 6*i:6*i+7]
        # Seat the foot on the straight stone edge. Above it the wet skin
        # draws in between the timbers by up to a hand's breadth.
        u = np.linspace(0, 1, 7)
        sag = R.uniform(.055, .115)*np.sin(2*t)[:, None]*np.sin(math.pi*u)
        bay -= sag[..., None]*radial[6*i:6*i+7]
        bay[0] = np.linspace(bay[0, 0], bay[0, -1], 7)
        if not inside:
            # Tension peaks at the laces. Carry the same distortion through
            # the patch, folded seam and skin by moving their shared stations.
            phase=np.sin(11*t[:,None]+i+3*r+u*9)
            pull=np.sin(math.pi*u)*np.sin(t[:,None]*2)
            # Alternate broad slack panels with hard-drawn ones, keeping
            # the upper and lower ends of each detachable course in place.
            slack=np.sin(math.pi*u)*np.array([0,0,1,0,.76,1,0,.29,.29,0])[:,None]
            bay-=slack[...,None]*(.072+.066*math.sin(7*i+r))*radial[6*i:6*i+7]
            bay+=pull[...,None]*(.081*phase[...,None]*radial[6*i:6*i+7]
                                +.074*np.cos(16*u+i+t[:,None]*4)[...,None]*T.Z_)
        start = 3 if i == 0 else 0
        # Courses meet the folded laps at the hoop stations. Take a
        # different pair of skins and reverse the grain in alternate bays.
        first=int(R.random()*3)
        reverse=R.random()<.5
        shade = (.96+.10*np.sin(2*t)-.15*np.cos(t))[:, None]*(1-.24*np.abs(2*u-1)**3)
        if inside:
            # Smoke collects under the crown. Faint differences between
            # cured pieces survive the light passing through the skin.
            smoke=.77-.23*np.sin(t[:,None])**4
            wear=.91+.064*np.sin(11*u+i)*np.cos(7*t[:,None]+.33*i)
            shade*=smoke*wear*(.86+.14*math.sin(5*i+.17)**2)
        else:
            stain=.88+.12*np.sin(15*u+i)*np.cos(9*t[:,None]+i)
            shade=shade[...,None]*stain[...,None]*[.94,.63,.38]
        for j,(lo,hi) in enumerate(((0,1),(1,3),(3,6),(6,9))):
            if lo<start:
                continue
            v=np.linspace(0,1,hi-lo+1)[:,None]
            # Move the vertical join by a sixth of a bay in alternate
            # courses. Both long edges remain exactly under the ribs.
            split=(2+(i+j)%3)/6
            across=np.interp(u,[0.,split,1.],[0.,.5,1.])
            if j==3:
                across=u*.5
            if (i+j)%2:
                across=1-across
            row=(first+j)%3
            uv=np.stack(np.broadcast_arrays(across,(row+(1-v if reverse else v))/3),-1)
            skin=bay[lo:hi+1]
            if not inside:
                # Lay out each skin at physical scale, unrelated to the
                # angle of its lacing. Centre each row on the same axis.
                arcs=np.linalg.norm(np.diff(skin,axis=1),axis=2)
                x=np.cumsum(np.pad(arcs,((0,0),(1,0))),axis=1)
                x-=x[:,3:4].copy()
                y=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(skin[:,3],axis=0),axis=1))]
                angle=.41*math.sin(i*13+j*7+r)
                c,s=math.cos(angle),math.sin(angle)
                uv=np.stack(np.broadcast_arrays(x,y[:,None]),-1)@np.array([[c,-s],[s,c]])/2.48
                # Outdoor seams are modelled. Sample a single clear panel of
                # the sheet between the woven borders for each piece.
                lo_uv=uv.min(axis=(0,1))
                span=uv.max(axis=(0,1))-lo_uv
                uv=(uv-lo_uv)/span*[.404,.265]+[.048+.5*((i+j)%2),.034+row/3]
            if inside and r==4.6:
                # Project the broad farmhouse liner at constant scale. Cut
                # the crown from a single flat piece rather than squeezing
                # a whole strip of stitches into the narrow end of each bay.
                if j==3:
                    uv=skin[...,:2]*.118
                else:
                    depth=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(skin[:,3],axis=0),axis=1))]
                    tangent=unit(skin[0,-1]-skin[0,0])
                    uv=np.stack(np.broadcast_arrays(skin@tangent,depth[:,None]),2)*.26
                uv+=np.array([.31*i,.417*j])
            tone=.84+.14*math.sin(i*11+j*4+r*3)
            if inside and j<3:
                _puckers(m,skin,uv,shade[lo:hi+1]*tone,71*i+13*j)
            else:
                colour=shade[lo:hi+1]*tone
                if not inside:
                    colour=colour*np.array([1.,.85+.24*math.cos(i*7+j),.92+.31*math.sin(i+3*j)])
                m.grid(HIDE,skin,uv,colour,back=inside)

    # Take the spars, lashings and spreaders from the actual hide stations.
    for i in range(0, 6*n, 6):
        c = G[:, i]+sign*.043*(radial[i]*np.cos(t)[:, None]+T.Z_*np.sin(t)[:, None])
        sizes = np.linspace(.108, .066, len(c))*R.uniform(.96, 1.04)
        tube(m, PLANK, c, sizes, 6, R.uniform(.54, .69))
        craft.turned(m, c[0]-.08*T.Z_, T.Z_, [(0, .134), (.17, .134), (.21, .104)], BRZ, "plate", 7)
        for j in (1, 3, 6):
            craft.bind(m, c[j], c[j+1]-c[j-1], sizes[j], 3, ROPE, rope=.024, sides=6)
    if inside:
        for j in (3, 6):
            tube(m, PLANK, G[j, ::3]-.07*radial[::3]-.045*T.Z_, .041, 5, .64)
    return G


def _porch(m, G, r, inside):
    """Match every vertex of the open bay to one on the egg. The roof and
    both cheeks therefore end exactly on the hide, even on a small hut."""
    w, h, y = (2.3, 3., -r-1.) if inside else (2.5, 3.3, -r-1.1)
    p = egg(0, 0, w, h, foot=.98, n=3)
    xz = np.roll(p, -1, axis=0)
    front = np.column_stack([xz[:, 0], np.full(len(p), y), xz[:, 1]])
    foot = G[0, [6, 0]].copy()
    foot[:, 2] = 0
    rear = np.vstack([foot[0], G[:3, 6], G[3, 6::-1], G[2::-1, 0], foot[1]])
    # Split the hide at both hoops. A single diagonal spanning a twisted
    # porch panel otherwise cuts through the bent timber at its shoulder.
    stations = np.array([0., .04, .64, 1.])[:, None, None]
    shell = front+stations*(rear-front)
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(front, axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(run, shell[..., 1]-y), -1)
    for sl, mat in ((slice(0, 2), WALL), (slice(1, -1), HIDE), (slice(-2, None), WALL)):
        m.grid(mat, shell[:, sl], uv[:, sl]/mesh.TILE[mat], .87, back=not inside)
    for seat in shell[1:-1]:
        normal = unit(np.cross(rear-front, np.gradient(seat, axis=0)))
        # Leave a third of the spar radius bedded in the skin.
        hoop = seat+(-.052 if inside else .052)*normal
        tube(m, PLANK, hoop, .078, 6, .61, cap=True)
        for j in (2, -3):
            craft.bind(m, hoop[j], hoop[j+1]-hoop[j-1], .078, 3, ROPE, rope=.022)
    x = w/2 if inside else -w/2
    f = Face((x, y, 0), (-x, y, 0), (x, y, h), (-x, y, h))
    o = egg(w/2, 0, *T.DOOR)
    faced(m, f, WALL, Polygon(p+[w/2, 0]), [o], tint=damp(0., 1.))
    parts.opening(m, f, o, .42, TRIM, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.8, inner=.4)
    m.parts[METAL][-1] = tuple(v*.12 if i == 2 else v for i, v in enumerate(m.parts[METAL][-1]))
    T.surround(m, f, o, .22, .10, "web")
    # The separate door leaf owns collision at 16 cm into the reveal.
    for s in (-1, 1):
        m.hull([(s*x, yy, z) for yy, lo, hi in ((y, .76, w/2), (-r, .76, max(.84, foot[0, 0])))
                for x in (lo, hi) for z in (0., 2.7)])
    m.solid((0, y+.28, 2.85), (1.6, .56, .28))
    return front[[0, -1]]


def _house(r, h, wall, seed, n, inside):
    m, R = Mesh(), rand(("netch", r, h, seed))
    G = _canopy(m, r, h, wall, n, inside, R)
    P = G[0, :-1:6, :2]
    # Start at the right jamb and leave the final edge for the porch.
    P = np.roll(P, -1, axis=0)
    ring = P[::-1] if inside else P
    for a, b in zip(ring, ring[1:]):
        base = 0 if inside else -.4
        f = Face((*a, base), (*b, base), (*a, wall), (*b, wall))
        faced(m, f, WALL, cuts=(.4,), tint=damp(0., 1.), turn=R.random())
        if inside:
            m.solid(f.at(f.L/2, (wall+2.4)/2, -.15), (f.L+.1, .3, wall+2.4), f.yaw())
    parts.ringstrip(m, ring, wall-.14, wall, .10, TRIM, strip("rib" if inside else "scallop"),
                    flags=[1]*(n-1)+[0], col=1.05, back=.20)
    front = _porch(m, G, r, inside)
    z = wall+h
    if inside:
        footprint = np.vstack([np.column_stack([P, np.zeros(n)]), front[::-1]])
        m.poly(FLOOR, footprint, None, .92)
        m.hull([(*p[:2], zz) for p in footprint[:-2] for zz in (-.3, 0)])
        m.hull([(*p[:2], zz) for p in footprint[[0, -3, -2, -1]] for zz in (-.3, 0)])
        craft.turned(m, (0, 0, z-.21), T.Z_, [(0, .52), (.10, .55), (.25, .48),
                     (.25, .36), (0, .36), (0, .52)], BRZ, "plate", 16, cap=False)
        m.poly(HIDE, G[-1, :-1][::-1], None, 1.2)
    else:
        craft.turned(m, (0, 0, z-.14), T.Z_, [(0, .53), (.14, .56), (.25, .39), (.32, .35)], BRZ, "plate", 12)
        # A bent smoke horn with a rolled lip and a dark throat.
        path = np.array([(0, 0, z+.14), (0, 0, z+.36), (0, -.08, z+.56),
                         (0, -.24, z+.73), (0, -.46, z+.84)])
        tube(m, METAL, path, [.31, .29, .26, .24, .245], 10, .86)
        axis = unit(path[-1]-path[-2])
        craft.turned(m, path[-1]-.045*axis, axis, [(0, .26), (.08, .27), (.08, .21),
                     (-.1, .20)], BRZ, "plate", 10, cap=False)
        craft.turned(m, path[-1]-.16*axis, axis, [(0, .22), (.03, .22)], BRZ, "plate", 10, col=.08)
        m.hull([(*p, zz) for p in P for zz in (-.4, wall)])
        m.hull(G[::3, :-1:6].reshape(-1, 3))
    return m


def hide_dome(r=4., h=4.4, wall=.9, seed=0):
    """Stone foot, sewn netch hide and bent smoke horn. The door faces -y."""
    return _house(r,h,wall,seed,14,False)


def flue_collar():
    """Bolted base with rolled bands. Set at the crown of the smoke hole."""
    m=Mesh()
    z=0.
    for i in range(14):
        a=i*math.tau/14
        p=np.array([.53*math.cos(a),.53*math.sin(a),z-.055])
        craft.turned(m,p,T.Z_,[(0,.054),(.133,.051),(.151,.027)],BRZ,"strap",7)
    for level,radius in ((-.04,.56),(.08,.51),(.23,.39)):
        t=np.linspace(0,math.tau,35)
        tube(m,METAL,np.c_[radius*np.cos(t),radius*np.sin(t),t*0+z+level],.029,6,1.51)
    return m


def hide_room(r=3.6, h=3.9, wall=1.0, seed=0, n=14):
    """The room under the hide, with its short porch at -y."""
    return _house(r, h, wall, seed, n, True)


def _roof_slab(m, top, uv, broken, R):
    """Expose the beds and chipped fractures of a roof over a loft."""
    A, B, C, D = top
    outlines = [top]
    if broken:
        outlines = []
        for left, right, end, start in ((A, B, C, D), (B, A, D, C)):
            edge = []
            bias = R.uniform(.33, .39)
            for t in (0., .27, .47, .78, 1.):
                a, b = left+t*(start-left), right+t*(end-right)
                edge.append(a+(b-a)*(bias+R.uniform(-.055, .055)))
            outlines.append([left, *edge, start])
        outlines[1].reverse()
    # Use one planar UV mapping across both remnants.
    basis = np.array([B-A, D-A])
    tex = np.array([uv[1], uv[3]])-uv[0]
    for points in outlines:
        X = np.asarray(points)
        if np.linalg.norm(X[-1]-X[-2]) < .001:
            X = X[:-1]
        U = uv[0]+(X-A)@np.linalg.pinv(basis)@tex
        Y = X-[0, 0, .16]
        m.poly(FLOOR, X, U, R.uniform(.85, 1.02))
        m.poly(FLOOR, Y[::-1], U[::-1], .50)
        for k in range(len(X)):
            length = math.dist(X[k-1], X[k])
            m.quad(TRIM, Y[k-1], Y[k], X[k], X[k-1],
                   [(0, row("plain", .85)), (length/2, row("plain", .85)),
                    (length/2, row("plain", .1)), (0, row("plain", .1))], R.uniform(.65, .93))
        m.hull(np.vstack([X, Y]))


def _barn_buttress(m, f, s, head, R):
    """Battered stone pier with headers let into the leaning wall."""
    # One dressed stone per bed, sized to the plain band on the trim sheet.
    # The shoulder and coping project over the narrower upper courses.
    foot, neck = -.4, head-.42
    count = max(2, math.ceil((neck-foot)/STONE.tall("a")))
    beds = np.r_[np.linspace(foot, neck, count+1), head-.26, head]
    extent = []
    for j, (lo, hi) in enumerate(zip(beds, beds[1:])):
        t = j/count
        width, projection = .73-.11*t, .43-.09*t
        bond = j % 3 == 1
        if j == count:
            width, projection = .72, .385
        elif j == count+1:
            width, projection = .82, .455
        elif bond:
            width += .052
        # Seat the backs in the masonry. Keep a small overlap between beds
        # behind the chamfers so there is no daylight through a joint.
        embed = .18 if bond else .09
        projection += R.uniform(-.009, .009)
        offset = R.uniform(-.01, .01)
        ends = [f.at(s+offset+side*width/2, (lo+hi)/2-foot, (projection-embed)/2)
                for side in (-1, 1)]
        craft.member(m, *ends, projection+embed, hi-lo+.006, STONE, "a",
                     arris=R.uniform(.018, .032), col=R.uniform(.81, 1.01)*(.78 if lo < .35 else 1.))
        if j in (0, count-1):
            z = foot if j == 0 else head
            extent.extend(f.at(s+side*width/2, z-foot, d)
                          for side in (-1, 1) for d in (-.06, projection))
    m.hull(extent)


def barn(w=7., d=9., h=4.2, rise=1.6, holes=0, seed=0, vents=True):
    """Square cut, straight, no curve but the door. Door to -y. Its roof is slabs on a low pitch, its ends hipped by one stone."""
    m, R = Mesh(), rand(f"barn{w}{d}{seed}")
    a, b = w/2, d/2
    C = [(-a, -b), (a, -b), (a, b), (-a, b)]
    for i in range(4):
        p, q = np.array(C[i]), np.array(C[(i+1) % 4])
        f = Face((*p, -.4), (*q, -.4), (*(p*.985), h), (*(q*.985), h))
        hs = []
        if i == 0:
            o = egg(f.L/2, .4, *T.DOOR)
            hs = [o]
            parts.opening(m, f, o, .42, TRIM, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.8, inner=.4)
            m.parts[METAL][-1] = tuple(v*.12 if k == 2 else v for k, v in enumerate(m.parts[METAL][-1]))
            T.surround(m, f, o, .30, .14, "web")
        elif vents:
            for s in np.linspace(f.L*.2, f.L*.8, 3):
                o = np.array([(s-.16, h-.6), (s+.16, h-.6), (s+.16, h+.10), (s-.16, h+.10)])
                hs.append(o)
                parts.opening(m, f, o, .4, TRIM, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.7, inner=.3)
                m.parts[METAL][-1] = tuple(v*.08 if k == 2 else v for k, v in enumerate(m.parts[METAL][-1]))
                # A deep sill sheds water clear of the air slot. Keep
                # the top below the continuous cornice on the return.
                for level,depth,width in ((h-.653,.29,.766),(h+.145,.19,.657)):
                    craft.member(m,f.at(s-width/2,level,.041),f.at(s+width/2,level,.041),
                                 depth,.104,STONE,"a",arris=.018)
                for side in (-1,1):
                    u=s+.225*side
                    craft.member(m,f.at(u,h-.605,.022),f.at(u,h+.105,.022),
                                 .119,.158,STONE,"a",arris=.014)
        faced(m, f, WALL, None, hs, (1., 2.), tint=damp(0., 1.7), turn=i*.3)
        for s in ([.45, f.L-.45] if i in (0, 2) else np.linspace(.45, f.L-.45, 4)):      # straight buttresses, level heads
            _barn_buttress(m, f, s, h*.78, R)
    Q = np.array(C)*.985
    parts.ringstrip(m, Q, h-.36, h, .16, TRIM, strip("rib"), col=1.05, back=.1)
    ov = .42
    A, B = a+ov, b+ov
    ridge = [np.array([0, -B+A*.85, h+rise]), np.array([0, B-A*.85, h+rise])]
    corners = [np.array([x*A/a*1., y*B/b*1., h]) for x, y in C]
    planes = [([corners[0], corners[1]], [ridge[0], ridge[0]]), ([corners[1], corners[2]], [ridge[0], ridge[1]]), ([corners[2], corners[3]], [ridge[1], ridge[1]]), ([corners[3], corners[0]], [ridge[1], ridge[0]])]
    for i, ((p, q), (s, t)) in enumerate(planes):
        n = 5
        for j in range(n):                                  # lapped courses of slab, each with a lip
            u0, u1 = j/n, (j+1)/n
            P = [p+(s-p)*u0, q+(t-q)*u0, q+(t-q)*u1, p+(s-p)*u1]
            up = np.array([0, 0, .13])
            L = np.linalg.norm(P[1]-P[0])
            X = [P[0]+up, P[1]+up, P[2]+up*.3, P[3]+up*.3]
            uv = [(np.dot(x-p, unit(q-p))/4+j*.27+i*.4, u0*1.1+k*.24) for x, k in zip(X, (0, 0, 1, 1))]
            if holes > 0:
                _roof_slab(m, X, uv, i < holes and j in (1, 2), R)
                continue
            # Break the full-width lip into individual stones. Keep the
            # narrow apex whole and overlap the bed of the next course.
            count=max(1,round(L/1.42))
            for k in range(count):
                lift=up*R.uniform(-.19,.29)
                l,r=k/count,(k+1)/count
                slab=[X[a]+t*(X[b]-X[a])+lift for a,b,t in
                      ((0,1,l),(0,1,r),(3,2,r),(3,2,l))]
                tex=[np.array(uv[a])+t*(np.array(uv[b])-uv[a]) for a,b,t in
                     ((0,1,l),(0,1,r),(3,2,r),(3,2,l))]
                colour=R.uniform(.67,1.13)
                if np.linalg.norm(slab[2]-slab[3])>.01:
                    m.quad(FLOOR,*slab,tex,colour)
                else:
                    m.tris(FLOOR,slab[:3],tex[:3],colour)
                left,right=slab[:2]
                m.quad(TRIM,left-up*1.34,right-up*1.34,right,left,
                       [(0,row("plain",.6)),(L/count/2,row("plain",.6)),
                        (L/count/2,row("plain",.2)),(0,row("plain",.2))],colour)
                for left,right in ((slab[0],slab[3]),(slab[2],slab[1])):
                    m.quad(FLOOR,left,right,right-up*.61,left-up*.61,col=colour*.65)
    if holes > 0:
        # The lost slabs expose the loft deck and the undersides of their neighbours.
        m.poly(FLOOR, [(*xy, h) for xy in Q], None, .38)
    else:
        m.poly(FLOOR, [c-[0, 0, .03] for c in corners[::-1]], None, .4)
        # Bed the uneven first course in a continuous stone fascia.
        parts.ringstrip(m,np.array(C),h-.112,h+.072,.257,TRIM,strip("rib"),col=.78,back=.17)
    craft.member(m, ridge[0]+[0, -.2, .10], ridge[1]+[0, .2, .10], .42, .22, STONE, "a", arris=.03, col=1.1)
    for p in corners:
        r_ = ridge[0] if p[1] < 0 else ridge[1]
        craft.member(m, p+[0, 0, .14], r_+[0, 0, .08], .30, .16, STONE, "a", arris=.02, col=1.05)
    # Recess the central solid behind the leaf and return both jambs.
    m.solid((0, .23, h/2-.2), (w, d-.46, h+.4))
    for s in (-1, 1):
        m.solid((s*(a+.76)/2, -b+.23, h/2-.2), (a-.76, .46, h+.4))
    m.solid((0, -b+.23, (h+2.71)/2), (1.52, .46, h-2.71))
    if holes <= 0:
        m.hull([*corners, *ridge])
    return m


def hoop_fence(L=4., h=1.0, seed=0):
    m, R = Mesh(), rand(f"fence{L}{seed}")
    n = round(L/1.3)
    for i in range(n+1):
        x = i*L/n
        craft.member(m, (x, 0, -.4), (x+R.uniform(-.05, .05), R.uniform(-.05, .05), h+.12), .10, .10, WOOD, "beam0", arris=.012, up=(0, 1, 0))
    for z in (h*.45, h*.92):
        for i in range(n):
            craft.member(m, (i*L/n-.1, .07, z+R.uniform(-.03, .03)), ((i+1)*L/n+.1, .07, z+R.uniform(-.03, .03)), .05, .09, WOOD, f"board{i % 4}", arris=.008)
    m.solid((L/2, 0, h/2), (L, .2, h))
    return m
