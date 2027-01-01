"""Free walls, courts, stairs, pits and what has fallen from them.

    run(12, 4.5, state="worn")       a wall from (0, 0) to (12, 0), its outer face to -y: whole, worn, broken, stub
    paving(outline, z)               black slabs over any outline, with stones gone and a kerb
    stair(w, n)   stepped(w, n)      a flight; the great block people got down on
    fall(r, n)                       what fell: blocks in a heap
    pit(r, deep)                     a round pit with a ramp down its side
"""
from vs_stock import *  # noqa: F401,F403
from vs_stock import WALL, TRIM, FLOOR, CUT, Face, Mesh, Polygon, block, box, craft, damp, egg, faced, math, mesh, noise2, np, parts, ragged, rand, row, sh, strip, unit
import vs_tower as T

STATES = dict(whole=(1., 1.), worn=(.98, .72), broken=(.95, .22), stub=(.34, .08))


def _cap(m, base, size, rng):
    """Close the underside of a projecting cap where it overhangs the wall."""
    block(m, base, size, rng, mat=FLOOR)
    x, y, z = base
    w, d, h = size
    # Seat the underside just inside the chipped rim. Its corners reach
    # past the maximum jitter of the lower four vertices of block().
    e = .021*min(h, 1.)
    a, b = w/2+e, d/2+e
    m.quad(FLOOR, (x-a,y-b,z+e), (x-a,y+b,z+e),
           (x+a,y+b,z+e), (x+a,y-b,z+e), None, .63)


def run(L, h=4.5, state="whole", thick=.8, gate=None, seed=0, whole=0., cap=True, niches=0, top=None, coping=False):
    """gate: (where, wide, high). whole: the share at the left that still stands. niches: blind arches on its outer face."""
    m, R = Mesh(), rand(f"run{L}{h}{state}{seed}")
    b = h*.018
    f = Face((0, 0, 0), (L, 0, 0), (0, b, h), (L, b, h))
    hi, lo = STATES[state]
    hs = []
    if gate:
        o = egg(gate[0], 0, gate[1], gate[2])
        hs.append(o)
    top = top or ([(0, h), (L, h)] if state == "whole" else ragged(L, h*hi, h*lo, seed+17, whole=whole))
    if gate and state != "whole":                           # the gate stands: the wall over it is held up by its own arch
        top = [(s, max(z, gate[2]+.75) if gate[0]-gate[1]/2-.8 < s < gate[0]+gate[1]/2+.8 else z) for s, z in top]
        top = [q for i, q in enumerate(top)]
    T.broken(m, f, top, thick, hs, tint=damp(0., 1.7), turn=R.random(), returns=coping)
    if coping:
        for (a,z),(end,h1) in zip(top,top[1:]):
            if abs(z-h1)>.01 or end-a<.2:
                continue
            n=math.ceil((end-a)/1.32)
            w=(end-a)/n
            for i in range(n):
                _cap(m,(a+(i+.5)*w,thick/2+b*z/h,z-.018),
                      (w+.13/n,thick+.22,.206),R)

    for i in range(niches):
        s = L*(i+.5)/niches
        z = min(z for a, z in top if abs(a-s) < 1.3) if any(abs(a-s) < 1.3 for a, z in top) else h
        if z < 3.4 or gate and abs(s-gate[0]) < gate[1]/2+1.47:
            continue
        # A darker fitted slab behind the raised frame interrupts the wall
        # courses. The name band sits on it, just clear of the moulding.
        o = egg(s, .5, 1.7, 2.7, n=3)
        T.surround(m, f, o, .20, .16, "rib", notch=False)
        m.poly(FLOOR, f.at(o[:,0], o[:,1], .018), (o+[i*.83,0])/3, .63)
        u = (i*.29 + seed*.19) % 1
        band = [f.at(s+x,y,.027) for x,y in ((-.81,1.59),(.81,1.59),(.81,2.09),(-.81,2.09))]
        m.quad(TRIM, *band, [(u,row("names",1)), (u+.81,row("names",1)),
                            (u+.81,row("names")), (u,row("names"))], .97)
    if gate:
        w = Face((0, 0, 0), (L, 0, 0), (0, b, h), (L, b, h))
        parts.opening(m, w, hs[0], thick, TRIM, back=False, col=.85, inner=.85)
        T.surround(m, f, hs[0], .34, .16, "web")
        g = Face((L, thick, 0), (0, thick, 0), (L, thick-b, h), (0, thick-b, h))
        T.surround(m, g, egg(L-gate[0], 0, gate[1], gate[2]), .34, .16, "rib")
    if state == "whole" and cap and not coping and all(z == h for _,z in top):
        T.shells(m, (0, b+.17), (L, b+.17), h-.045, high=.845, each=1.05, thick=.30, seed=seed)
        P = [(0, b, h), (L, b, h), (L, thick, h), (0, thick, h)]
        m.quad(FLOOR, *P, None, .9)
    return m


def paving(outline, z=0., seed=0, gone=.06, kerb=True, mat=FLOOR, thick=.35, cell=2.2, col=1., deep=.10):
    """Slabs over an outline (counter-clockwise, metres). z: a height or z(x, y). gone: the share of stones that are missing, down to the bed."""
    m, R = Mesh(), rand(f"paving{seed}")
    g = Polygon(outline).buffer(0)
    zf = z if callable(z) else (lambda x, y: np.zeros(np.shape(x))+z)
    x0, y0, x1, y1 = g.bounds
    holes = []
    for _ in range(int(gone*g.area/.7)):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        q = sh.affinity.rotate(box(x-R.uniform(.3, .6), y-R.uniform(.25, .45), x+R.uniform(.3, .6), y+R.uniform(.25, .45)), R.uniform(-4, 4))
        if g.buffer(-.4).contains(q) and all(q.distance(o) > .2 for o in holes):
            holes.append(q)
    s = g.difference(sh.union_all(holes)) if holes else g
    X, Y = np.arange(math.floor(x0/cell)*cell, x1, cell), np.arange(math.floor(y0/cell)*cell, y1, cell)
    for x in X:
        for y in Y:
            q = s.intersection(box(x, y, x+cell, y+cell))
            for p in sh.get_parts(q):
                if p.geom_type != "Polygon" or p.area < .002:
                    continue
                p = sh.geometry.polygon.orient(p)
                rs = [np.array(r.coords)[:-1] for r in (p.exterior, *p.interiors)]
                A = np.concatenate(rs)
                P = np.c_[A, zf(A[:, 0], A[:, 1])]
                e = np.clip(np.array([g.exterior.distance(sh.Point(a)) for a in A])/.9, 0, 1)
                C = (.70+.30*e)*(1+.10*noise2(A[:, 0], A[:, 1], seed))*col
                k = np.cumsum([len(r) for r in rs])[:-1]
                S = np.split(P, k)
                m.poly(mat, S[0], A/4, C, S[1:])
    for q in holes:
        q = sh.geometry.polygon.orient(q)
        c = np.array(q.exterior.coords)
        for a, b in zip(c, c[1:]):
            P = [(*b, float(zf(*b))), (*a, float(zf(*a))), (*a, float(zf(*a))-deep), (*b, float(zf(*b))-deep)]
            m.quad(TRIM, *P, [(0, row("plain", .2)), (.4, row("plain", .2)), (.4, row("plain", .5)), (0, row("plain", .5))], .6)
    c = np.array(sh.geometry.polygon.orient(sh.segmentize(g, 2.4)).exterior.coords)
    if kerb:
        for a, b in zip(c, c[1:]):
            d = np.linalg.norm(b-a)
            if d < .3:
                continue
            n = np.array([(b-a)[1], -(b-a)[0]])/d
            zz = float(zf(*((a+b)/2)))
            block(m, (*((a+b)/2+n*.10), zz-thick), (d-.02, .34, thick+.05), R, mat=mat, yaw=math.atan2(*(b-a)[::-1]), solid=True)
    from lite import collide
    collide.slab(m, g, zf, thick)
    return m


def stair(w=2.4, n=8, rise=.19, tread=.34, cheeks=True, seed=0, broken_=(), worn=False):
    """A flight that climbs to +y from (0, 0, 0); cheeks: a low wall each side."""
    m, R = Mesh(), rand(f"stair{w}{n}{seed}")
    for i in range(n):
        if i in broken_:
            continue
        z, y = i*rise, i*tread
        if worn:
            # Two scuffed hollows at the nosing. Every course has its
            # own pair of knock-outs but keeps the full rear bearing.
            for side in (-1,1):
                u=np.linspace(.004,w/2,15)
                wear=np.exp(-((u-R.uniform(.38,.61))/.24)**2)
                knock=np.exp(-((u-R.uniform(.09,1.1))/.08)**2)
                wear=.032*wear+.045*knock
                x=u*side
                front=y-.01+wear*.41
                lip=z+rise-wear
                levels=[(front,z-.12+0*u),(front,lip-.043),
                        (front+.019,lip-.012),(front+.051,lip),
                        (y+tread+.048+0*u,z+rise+0*u)]
                points=np.array([np.stack([x,b,c],1) for b,c in levels])
                v=np.cumsum(np.linalg.norm(np.diff(points,axis=0,prepend=points[:1]),axis=2),axis=0)
                uv=np.stack([points[...,0]*.67+R.random(),v*.67+R.random()],2)
                tint=np.array([.58,.86,1.21,1.,.79])[:,None,None]*np.array([1.,.94,.86])
                m.grid(FLOOR,points,uv,np.broadcast_to(tint,points.shape),False,flip=side<0)
                for ix in (0,-1):
                    q=np.vstack([points[:,ix], [x[ix],y+tread+.048,z-.12]])
                    m.poly(FLOOR,q if (side==1)==(ix==0) else q[::-1],None,.67)
            continue
        k = max(1, round(w/1.3))
        for j in range(k):
            block(m, (-w/2+(j+.5)*w/k, y+tread*.5+.04, z-.12), (w/k-.012, tread+.10, rise+.12), R, solid=False)
    L, H = n*tread, n*rise
    m.hull([(x, y, z) for x in (-w/2, w/2) for y, z in ((0, 0), (0, -.4), (L, H), (L, -.4))])
    if cheeks:
        for s in (-1, 1):
            x = s*(w/2+.21)
            P = np.array([(x, -.25, -.4), (x, -.25, .42), (x, L, H+.42), (x, L, -.4)])
            for o, q in ((-.2, 1), (.2, -1)):
                Q = P+[o, 0, 0]
                m.poly(WALL, Q[::1] if q > 0 else Q[::-1], None, .85)
                m.parts[WALL][-1]
            for a, b, t in ((P[1], P[2], 1.1), (P[0], P[1], .85)):
                d = np.linalg.norm(b-a)/2
                m.quad(TRIM, a+[-.2, 0, 0], a+[.2, 0, 0], b+[.2, 0, 0], b+[-.2, 0, 0], [(0, row("rib", 1)), (0, row("rib")), (d, row("rib")), (d, row("rib", 1))], t)
            m.hull([p+[o, 0, 0] for p in P for o in (-.2, .2)])
    return m


def stepped(w=5., n=5, rise=.62, back=.62, seed=0, climb=True):
    """The great stepped block: n courses, each set back; one side has treads a foot can use. Its head is w-2*back*(n-1) wide."""
    m, R = Mesh(), rand(f"stepped{w}{n}")
    for i in range(n):
        v = w-2*back*i
        z = i*rise
        A = T.square(v)
        B = A*(1-.03/v*2)
        for k in range(4):
            j = (k+1) % 4
            f = Face((*A[k], z-(.5 if i == 0 else 0)), (*A[j], z-(.5 if i == 0 else 0)), (*B[k], z+rise-.16), (*B[j], z+rise-.16))
            faced(m, f, WALL, turn=i*.23+k*.37, tint=damp(0., 1.4))
        parts.ringstrip(m, B, z+rise-.17, z+rise, .05, TRIM, strip("rib"), col=1.05, back=back+.1 if i < n-1 else .3)
        m.solid((0, 0, z+rise/2-(.25 if i == 0 else 0)), (v, v, rise+(.5 if i == 0 else 0)))
    v = w-2*back*(n-1)-.5
    m.quad(FLOOR, (-v/2, -v/2, n*rise), (v/2, -v/2, n*rise), (v/2, v/2, n*rise), (-v/2, v/2, n*rise), None, 1.)
    if climb:                                               # half steps between the courses, on the south
        for i in range(n):
            y = -(w/2-back*i)
            k = 2
            for j in range(k):
                block(m, (0, y-.62*(1-(j+1)/3)+.0+(-.0), i*rise-(.0 if i else .3)), (1.7, .24+.2*(k-j)*.0+.22, rise*(j+1)/3+(.0 if i else .3)), R)
    return m


def _spalled(m, centre, size, yaw, tilt, colour, seed):
    """Fallen voussoir with a rain-blackened base and chipped shoulder."""
    w,d,h=size
    rng=np.random.default_rng(seed)
    x,y=w/2,d/2
    e=min(.07,x*.27,y*.29,h*.26)
    q=np.array([[-x+e,-y],[x-e,-y],[x,-y+e],[x,y-e],
                [x-e,y],[-x+e,y],[-x,y-e],[-x,-y+e]])
    pts=[]
    for j,(a,b) in enumerate(zip(q,np.roll(q,-1,axis=0))):
        n=5 if j%2==0 else 1
        pts.extend(a+(b-a)*t/n for t in range(n))
    pts=np.array(pts)
    n=len(pts)
    # Different arris losses at each strike. Keep the lower course
    # intact where the rubble can be used as a step.
    loss=rng.uniform(.36,1.21,n)
    loss[rng.integers(n,size=3)]=1.76
    rise=np.array([np.zeros(n),h-e*1.31*loss,h-e*.42*loss,h-e*.09*loss])
    inset=e*np.array([.04,.01,.39,1.])[:,None]*loss
    xy=pts*(1-inset[...,None]/[x,y])
    p=np.concatenate([xy,rise[...,None]],2)
    arc=np.r_[0.,np.cumsum(np.linalg.norm(pts-np.roll(pts,-1,axis=0),axis=1))]
    uv=np.stack(np.broadcast_arrays(arc/4,rise[:,np.r_[0:n,0]]/4),2)+rng.random(2)
    shade=np.array([[.42,.49,.31],[.76,.79,.65],[1.12,1.11,.97],[.94,.93,.86]])
    shades=colour*shade[:,None]*rng.uniform(.84,1.14,(1,n,1))
    c,s=math.cos(tilt),math.sin(tilt)
    rotation=np.array([[1.,0,0],[0,c,s],[0,-s,c]])
    part=Mesh()
    loop=np.r_[0:n,0]
    part.grid(FLOOR,p[:,loop]@rotation,uv,shades[:,loop],False)
    lid=p[-1]
    apex=np.array([0.,0.,h+.004])
    top=np.stack([lid,np.roll(lid,-1,axis=0),np.broadcast_to(apex,lid.shape)],1)
    part.tris(FLOOR,top@rotation,top[...,:2]/4+rng.random(2),colour)
    part.poly(FLOOR,p[0,::-1]@rotation,p[0,::-1,:2]/4,.46)
    if min(w,d)>.34:
        part.hull(np.vstack([p[0],p[-1]])@rotation)
    m.add(part,centre,yaw)


def fall(r=2., n=14, seed=0, big=1., *, spalled=False):
    """Blocks as they fell, the great ones underneath."""
    m, R = Mesh(), rand(f"fall{r}{n}{seed}")
    for i in range(n):
        a, q = R.uniform(0, math.tau), r*math.sqrt(R.random())*(1 if i > n*.3 else .6)
        s = big*(R.uniform(.55, 1.05) if i < n*.4 else R.uniform(.25, .6))
        z = max(0, (.5*(1-q/r))*big)*R.random()-.14*s
        centre=(q*math.cos(a),q*math.sin(a),z)
        size=(s*R.uniform(1.,1.5),s*R.uniform(.6,.9),s*R.uniform(.45,.7))
        yaw,col,tilt=R.uniform(0,6),R.uniform(.7,1.05),R.uniform(-.45,.45)
        if spalled:
            _spalled(m,centre,size,yaw,tilt,col,seed*100+i)
        else:
            block(m,centre,size,R,yaw=yaw,tilt=tilt,col=col,solid=s>.4)
    return m


def pit(r=6., deep=7., wide=1.7, turns=.92, n=36, seed=0):
    """A round pit in black stone: a kerb of shells, a ramp down its wall, a floor. The ground is at z = 0; the hole in the ground is r+.3 wide."""
    m, R = Mesh(), rand(f"pit{r}")
    A = np.linspace(0, math.tau, n+1)
    c, s = np.cos(A), np.sin(A)
    zs = np.linspace(-deep, 0., 4)
    P = np.array([[(r*a, r*b, z) for a, b in zip(c, s)] for z in zs])
    uv = np.stack(np.broadcast_arrays((A*r/4)[None], (zs/4)[:, None]), -1)
    m.grid(WALL, P, uv, np.array([.42, .6, .8, 1.])[:, None, None]*np.ones((4, n+1, 3)), True, flip=True)
    P = np.array([[(q*a, q*b, .0+.12) for a, b in zip(c, s)] for q in (r, r+.75)])
    m.grid(TRIM, P, np.stack(np.broadcast_arrays((A*r/2)[None], np.array([row("web"), row("web", 1)])[:, None]), -1), 1.05, True, flip=True)
    for q, f in ((r, True), (r+.75, False)):
        P = np.array([[(q*a, q*b, z) for a, b in zip(c, s)] for z in (-.35, .12)])
        m.grid(TRIM, P, np.stack(np.broadcast_arrays((A*r/2)[None], np.array([row("plain", .9), row("plain", .1)])[:, None]), -1), .9, True, flip=f)
    q = [(r*a, r*b, -deep) for a, b in zip(c[:-1], s[:-1])]
    m.poly(FLOOR, q, None, .6)
    m.solid((0, 0, -deep-.2), (2*r, 2*r, .4))
    k = round(n*turns)
    a = np.linspace(0, math.tau*turns, k+1)
    z = -deep*np.linspace(0, 1, k+1)**1.
    top = np.array([[(q*math.cos(t), -q*math.sin(t), h) for q in (r, r-wide)] for t, h in zip(a, z)])
    uv = np.stack(np.broadcast_arrays((a*r/4)[:, None], np.array([0, wide/4])[None]), -1)
    m.grid(FLOOR, top, uv, .9, True, flip=False)
    foot = np.array([[(p[0], p[1], p[2]), (p[0], p[1], max(-deep, p[2]-.9))] for p in top[:, 1]])
    m.grid(WALL, foot, np.stack([np.broadcast_to((a*(r-wide)/4)[:, None], (k+1, 2)), foot[..., 2]/4], -1), .8, True, flip=False)
    under = np.array([[(p[0], p[1], max(-deep, p[2]-.9)) for p in u[::-1]] for u in top])
    m.grid(WALL, under, uv, .4, True, flip=False)
    for i in range(k):
        m.hull([p+np.array([0, 0, d]) for p in (*top[i], *top[i+1]) for d in (0, -.5)])
    for i in range(0, n, 1):                                # the wall is solid behind its face
        b = (A[i]+A[i+1])/2
        L = 2*(r+.5)*math.sin(math.pi/n)
        m.solid(((r+.5)*math.cos(b), (r+.5)*math.sin(b), -deep/2+.05), (1., L, deep+.1), b)
    return m


def pier(width, depth, height, cap=.28, ledge=.12, seed=0):
    """Dressed pier, local +x across the road. The top includes the cap."""
    if min(width, depth) <= 2*ledge or height <= cap:
        raise ValueError("pier must be wider than the ledges and taller than the cap")
    m = Mesh()
    r = rand(f"pier{seed}")
    a, b = width/2-ledge, depth/2-ledge
    foot = [(-a,-b), (a,-b), (a,b), (-a,b)]
    h = height-cap
    for p, q in zip(foot, foot[1:]+foot[:1]):
        f = Face((*p,0), (*q,0), (*p,h), (*q,h))
        faced(m, f, WALL, cuts=(h*.5,), turn=r.random())
    m.solid((0,0,h/2), (2*a,2*b,h))
    _cap(m, (0,0,h-.03), (width,depth,cap+.03), r)
    parts.ringstrip(m, foot, h-.19, h, ledge*.65, TRIM, strip("rib"), back=.06)
    return m


def shoulder(span=3.56, h=1.64, seed=63):
    """Returns behind a high relief. Centre on the lintel above the clear opening."""
    m=Mesh()
    rng=rand(f"shoulder{seed}")
    for j in range(5):
        offset=.15 if j%2 else -.15
        z=j*h/5
        for side in (-1,1):
            lo=offset
            hi=side*(span*.5+.12-.027*j)
            mid=(lo+hi)*.5
            block(m,(mid,.38,z), (abs(hi-lo),.64,h/5+.012),rng,
                  mat=WALL,solid=False,col=rng.uniform(.67,.84))
    return m
