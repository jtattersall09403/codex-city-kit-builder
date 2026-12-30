"""Reed dressings, in metres. Keep support poles and collision on the host.
All roof fields use U across the sheaves and V down their length.
"""
from math import pi, tau, sin, cos, hypot, ceil
from random import Random
import numpy as np


def _unit(v):
    return v/np.linalg.norm(v)


def _reed(f,m,path,r,n=5,*,loop=False,guide=(0,0,1)):
    """Stroke a bent stalk or a continuous waling, with grain along its axis."""
    path=np.asarray(path)
    if f.profile=='game' and np.max(r)<.03:n=min(n,4)
    if f.lean:
        n=min(n,3 if np.max(r)<.04 else 4 if np.max(r)<.05 else 5)          # a cord on a roof: three sides
        if loop and len(path)>24:path=path[::ceil(len(path)/(36 if np.ptp(path[:,0])>5 else 20))]
        elif not loop and np.isscalar(r) and len(path)>2:
            from fabric import lean_path
            path=lean_path(path,max(.03,.6*r))
    radii=[r]*len(path) if np.isscalar(r) else r
    rings=[]
    for j,p in enumerate(path):
        t=_unit(path[(j+1)%len(path) if loop else min(len(path)-1,j+1)]
                -path[j-1 if loop else max(0,j-1)])
        x=_unit(np.cross(t,guide))
        y=np.cross(t,x)
        rings.append([p+radii[j]*(cos(k*tau/n)*x+sin(k*tau/n)*y) for k in range(n)])
    if not loop:
        f.face(m,rings[0][::-1]); f.face(m,rings[-1])
    length=0
    if loop:
        path=np.vstack([path,path[0]])
        rings.append(rings[0])
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        end=length+np.linalg.norm(path[j+1]-path[j])
        width=tau*radii[j]/n
        for i in range(n):
            u,v=(i-1)*width,i*width
            f.face(m,[a[i-1],a[i],b[i],b[i-1]],uv=[(u,length),(v,length),(v,end),(u,end)])
        length=end


def _bundle(f,point,mid,width,front,back,reach,depth,scale,rng,*,edge=False,returned=False):
    """One conical or straight sheaf. The head tucks under the next course.
    point(u,v,lift) follows the support, and v increases toward the gutter.
    """
    shift=(rng.random(),rng.random())
    mat='rush'
    skew=rng.uniform(-.027,.027)
    # Rounded shoulders, shallow hollows between neighbouring bunches.
    positions=(-.55,-.386,-.193,.039,.202,.349,.55) if edge else (-.551,-.21,-.115,.171,.551)
    lift=depth*rng.uniform(.91,1.13)
    profiles=[]
    for k,u in enumerate(positions):
        x=mid+width*u
        v=front+reach+skew*u+(rng.uniform(-.052,.067) if edge else rng.uniform(-.039,.05))
        z=lift*(1.074-.511*u*u)+rng.uniform(-.027,.024)
        profiles.append((point(x,v,z),point(x,v-rng.uniform(.018,.091),z-depth*rng.uniform(.473,.796)),
                         point(x,back,.024),u*width*scale,v))
    for a,b in zip(profiles,profiles[1:]):
        A,L,P,u,t=a; B,K,Q,v,w=b
        f.face('straw' if (v-u)<.04 and rng.random()<.36 else mat,[A,B,Q,P],shift,[(u,0),(v,0),(v,(w-back)*1.25),(u,(t-back)*1.25)])
        # The twisted cut face between splint and heel can expose its back.
        # Thorn's returned eaves need the same fan on both sides of the lip.
        lip = f.sheet if returned and edge else f.face
        lip('rush',[L,K,B,A],shift,[(u,0),(v,0),(v,depth),(u,depth)])
        if edge:
            d=point(mid+u/scale,front-.14,-.026)
            e=point(mid+v/scale,front-.14,-.026)
            heel = f.sheet if returned else f.face
            heel('rush',[K,L,d,e],shift)
    for side,(p,l,b,u,t) in enumerate((profiles[0],profiles[-1])):
        # A gap between two overlapping bunches can expose either side
        # of the triangular cheek, even high on the slope.
        cheek = f.sheet if returned else f.face
        cheek(mat,[p,l,b][::1 if side else -1],shift)
    # Tear narrow splints from actual cut points. Vary the drop, width,
    # rake and fibre tint without making rectangular patches.
    for j,(A,_,P,m,t) in enumerate(profiles):
        if j==0 or (not edge and rng.random()<.33):continue
        x=mid+m/scale
        d=rng.uniform(.037,.21 if edge else .138)
        q=width*rng.uniform(.024,.073)
        pt=point(x+rng.uniform(-q,q),t+d,lift*rng.uniform(.42,.92))
        b=point(x-q,t+rng.uniform(-.019,.036),lift*1.04)
        tip=point(x+q*.64,t+d*.841,lift*rng.uniform(.447,.795))
        tint='straw' if rng.random()<.205 else mat
        if returned:
            # Opposite fans over the same diagonal even on a twisted splint.
            f.sheet(tint,[A,b,pt,tip],shift)
        else:
            f.face(tint,[A,b,pt,tip],shift)
            if edge:
                f.face(mat,[tip,pt,b,A],shift)
        if edge:
            # Short split ends turn down from the visible lip. Do not let
            # them become wide, flat triangular tabs at eye level.
            for side in ((-1,1) if scale!=1 else ()):
                a=x+width*side*.061
                w=width*rng.uniform(.013,.023)
                s=t+rng.uniform(.049,.127)
                z=lift*rng.uniform(-.632,.174)
                B=point(a+w,t-.014,lift*.918)
                C=point(a-w,s,z)
                D=point(a+w*.84,s+.003,z+(.019 if side>0 else .037))
                f.face(mat,[A,C,D,B],shift)
                f.face(mat,[B,D,C,A],shift)


# The thatched picture (kits/materials/baked.py): twelve sheaves across and five courses up.
SHEAVES,COURSES,GAUGE=12,5,(.30,.72)
SHEET=COURSES*GAUGE[1]


def patch(f):
    """The patch of real sheaves the picture is taken from, on a flat bed. It repeats."""
    w,g=GAUGE;rng=Random('thatch/patch');pt=lambda u,v,z:(u,SHEET-v,z)
    f.face('rush',[(-1,-1,-.02),(SHEAVES*w+1,-1,-.02),(SHEAVES*w+1,SHEET+1,-.02),(-1,SHEET+1,-.02)])
    for j in range(COURSES):
        for i in range(SHEAVES):
            _bundle(f,pt,(i+.5+.362*j)*w%(SHEAVES*w),w,(j+1)*g,j*g-.07,rng.uniform(.03,.13),.16,1,rng)


def painted(f):
    import baked
    return f.lean and baked.has('thatch')


def _loose():
    from leafsheet import enabled
    return enabled()


def _course(f,pt,rows,cells,*,skin=None,under=False,flip=False):
    """One course of the roof: the picture from the ragged lower lip up to under the next course, and the lip's own cut face.
    rows is [(u, lip v, head v)] along the course; cells counts sheaves along u from the first station."""
    skin=skin or f.face;g=GAUGE[1];shift=(sum(map(ord,f.key))*.137%1,0.)
    for (a,p,r,za,ca),(b,q,s,zb,cb) in zip(rows,rows[1:]):
        c=lambda n:n/SHEAVES*SHEET;d=lambda v,top:(v-top)/COURSES/g*SHEET
        k=[pt(a,p,za),pt(b,q,zb),pt(b,s,.03),pt(a,r,.03)];uv=[(c(ca),-d(p,r)),(c(cb),-d(q,s)),(c(cb),0),(c(ca),0)]
        o=slice(None,None,-1) if flip else slice(None)
        skin('thatch',k[o],shift,uv[o]);low=-.05 if under else .0
        skin('rush',[k[1],k[0],pt(a,p-.07,low),pt(b,q-.07,low)][o])
        if _loose():
            # Reeds that worked loose hang over the lip and break its line.
            w=(.25,.5) if int(ca*7)%2 else (.5,.25);v,h=(.17,-.13) if under else (.20,.075)
            f.face('leafcards',[pt(a,p+v,h),pt(b,q+v,h),pt(b,q-.05,zb+.007),pt(a,p-.05,za+.007)][o],uv=[(w[0],0),(w[1],0),(w[1],.499),(w[0],.499)][o])
        if under:skin('rush',[pt(b,q-.07,low),pt(a,p-.07,low),pt(a,p-.3,-.159),pt(b,q-.3,-.159)][o])         # and its underside, back to the bed


# The continuous mat, the applied patterned band and the tied ribs share a datum.
_TIERS=(4.918,4.199,3.414,2.665,1.989,1.398,.913,.584)


def _rise(a,r):
    lift=max(0,(r-3.22)/1.7)
    crown=max(0,1.49-r)
    return (6.922-.784*r+.138*lift*lift+.414*crown**1.83
            +(.053*sin(3*a+.4*r)+.036*cos(7*a-.88*r))*min(1,r*.86)
            +(.085*cos(12*a)+.059*cos(5*a))*lift)


def _polar(a,r,z):
    return (r*sin(a),-r*cos(a),z)


def _pt(a,r,h=0):
    return _polar(a,r,_rise(a,r)+h)


def _loop(f,a0,r,z,thick,m='cord',*,wave=0,n=48):
    if f.lean:wave,n=0,36         # the lay of the cord is in its picture
    if f.profile=='game' and n>60:n=n*2//3      # 144 to 96, 84 to 56: whole waves of four points still
    _reed(f,m,[_pt(a0+tau*j/n,r+wave*sin(j*pi*.5),
                    z+wave*cos(j*pi*.5)) for j in range(n)],thick,5,loop=True)


def _round_bed(f):
    # No giant turned block. The underside wraps beneath the eave and comes
    # back up to a recessed smoke baffle. Every lower arris has full cover.
    count=24 if f.lod or painted(f) else 72
    for j in range(count):
        a,b=tau*j/count,tau*(j+1)/count
        def ring(t):
            if f.lod:
                p=[]
                for r in _TIERS[:-1]:
                    p.extend([_pt(t,r+.101,.026),_pt(t,r+.091,.166)])
                return [_pt(t,4.81,-.065),*p,_pt(t,.443,.064)]
            return [_pt(t,4.851,-.058),_pt(t,4.896,.075),
                    *[_pt(t,r,-.014) for r in _TIERS[1:]],_pt(t,.432,.005)]
        p,q=ring(a),ring(b)
        for i in ((0,) if painted(f) else range(len(p)-1)):         # the mat above is under the painted courses
            f.face('rush',[p[i],q[i],q[i+1],p[i+1]])
        # Follow the bell on the underside too. A straight soffit chord
        # would pass through the cove and obscure the middle bindings.
        lower=[4.85,3.412,1.989,1.398,.913,.584,.432]
        for outer,inner in zip(lower,lower[1:]):
            f.face('rush',[_pt(b,outer,-.159),_pt(a,outer,-.159),
                           _pt(a,inner,-.159),_pt(b,inner,-.159)])
        for u,v,r,w in [(a,b,4.85,0),(b,a,.432,-1)]:
            p0,p1=(p[w],q[w]) if not w else (q[w],p[w])
            f.face('rush',[_pt(u,r,-.159),_pt(v,r,-.159),p1,p0])
        f.face('shadow',[q[-1],p[-1],(0,0,6.671)])


def _crown(f,rng):
    # A ring of split rush stakes opens round a dark, recessed smoke throat.
    n=14 if f.lod else 18 if f.lean else 32
    for j in range(n):
        a=j*tau/n
        b=a+rng.uniform(-.042,.042)
        tip=7.72+.109*cos(3*a)+rng.uniform(-.146,.162)
        radius=.627+rng.uniform(-.092,.061)+.049*sin(7*a)
        _reed(f,'rush' if j%3 else 'straw',[_pt(a,.525,-.088),_polar(a,.428,7.145),
              _polar(b,radius,tip)],(.062,.044,.031),3 if f.lod else 9,guide=(1,0,0))
    for j in range(1 if f.lod else 3 if f.lean else 5):
        z=7.118 if f.lod else 6.994+.072*j
        r=.517+.017*abs(2-j)
        _reed(f,'cord' if j!=1 else 'drift',[_polar(t,r+.009*sin(10*t+j),
              z+.019*sin(3*t)+.008*cos(12*t+j)) for t in np.arange(18 if f.lod else 54)*tau/(18 if f.lod else 54)],
              .102 if f.lod else .046,4 if f.lod else 6,loop=True)


def round_thatch(f,home=True):
    """Round house or open shelter, with fixed rafter and pier sockets."""
    rng=Random('rush/'+f.key)
    _round_bed(f)
    _crown(f,rng)
    if f.lod:return
    for j,(r,s) in enumerate(zip(_TIERS,_TIERS[1:])):
        if painted(f):
            # Each course steps over the next in the outline; the sheaves on it are the picture's.
            n=round(tau*r/(.34 if not j else .62));total=round(tau*r/GAUGE[0]);cut=[rng.uniform(.0,.1) if j else rng.uniform(.016,.179)+.066*cos(5*tau*i/n)-.081*cos(12*tau*i/n) for i in range(n)];lift=[(.178 if j<4 else .143)*rng.uniform(.9,1.1) for _ in cut]
            _course(f,_pt,[(tau*i/n,r+.03+cut[i%n],s-.06,lift[i%n],total*i/n) for i in range(n+1)],total,under=not j);continue
        count=round(tau*r/.302)
        for k in range(count):
            a=tau*(k+.362*j)/count
            reach=(rng.uniform(.016,.179)+.066*cos(5*a)-.081*cos(12*a)) if not j else rng.uniform(.063,.165)
            _bundle(f,_pt,a,tau/count,r,s-.071,reach,.178 if j<4 else .143,r,rng,edge=not j)
    # Hip poles follow the tiers rather than cutting through the reed mat.
    for j in range(12):
        a=tau*j/12
        path=[_pt(a+.004*sin(r*3),r,.159 if r>1.36 else .122)
              for r in (4.968,4.6,4.22,3.77,3.42,3.06,2.67,2.281,1.991,1.63,1.397,1.184,.914,.691,.527)]
        _reed(f,'drift',path,.059,7)
    for r,z in [(4.46,.165),(1.776,.18),(1.123,.145)]:
        n=144 if r>2 else 84
        _loop(f,0,r,z,.057,'drift',n=n)
        for j in ((1,) if f.lean else (-1,1)):
            _loop(f,0,r+j*.05,z+.032,.036,wave=.018*j,n=n)
        for j in range(12):
            a=tau*j/12
            for s in ((1,) if f.lean else (-1,1)):
                path=[_pt(a+t*.118/r,r+s*t*.114,z+.106*(1-t*t)) for t in ((-1,0,1) if f.lean else (-1,-.62,0,.62,1))]
                _reed(f,'cord',path,.028,5)


def pattern(f,name):
    """Lay the stays over each hip, tucking the returns under each course."""
    if f.lod:return
    def radius(a):
        if name=='Fork':return 3.821-.187*cos(6*a)
        if name=='Ripple':return 2.315-.084*cos(12*a)
        # The stay leads up to the next rib, then runs down to a low knot.
        u=(3*a/pi)%1
        return 2.371+.724*(1-abs(2*u-1))
    def lay(a,r):
        w=next(((r-v)/(u-v) for u,v in zip(_TIERS,_TIERS[1:]) if v<=r<=u),0.)
        # Rise over the lower edge of the next thatching course and each
        # rafter. The returning strand works under the lip of the binding.
        mat=.061+.126*w+.111*max(0,1-abs(w-.074)/.166)
        seat=.202 if name=='Fork' else .197
        return max(mat,seat-.14*r*abs(sin(6*a)))
    count=168
    for side in (-1,1):
        path=[]
        for i in range(count):
            a=tau*i/count
            twist=side*.027*sin(i*pi*.5)
            r=radius(a)+side*.022+twist*.57
            path.append(_pt(a,r,lay(a,r)+side*.012*cos(i*pi*.5)))
        _reed(f,'drift' if side<0 else 'cord',path,.031,5,loop=True)
    for j in range(12):
        a=tau*j/12
        r=radius(a)
        for s in (-1,1):
            path=[_pt(a+t*.099/r,r+s*t*.11,.266-.169*t*t)
                  for t in (-1,-.54,0,.54,1)]
            _reed(f,'cord',path,.019,5)
    # Woven collars sit below the upright sheaf. Each finish has its own lay.
    count={'Spate':19,'Ripple':16,'Fork':13}[name]
    for j in range(count):
        a=tau*j/count
        lay=1 if name=='Spate' or (name=='Fork' and j%2) else -1
        b=a+lay*.152
        _reed(f,'drift',[_polar(a,.578,6.887),_polar(b,.539,7.338),
                          _polar(b+.012,.64,7.449+.123*sin(6*a))],(.041,.041,.033),5,guide=(1,0,0))


def hem(f):
    """A separate rotatable fringe. Tuck beneath the load-bearing eave."""
    from fibre_stock import strand,master
    full=master(f)
    rng=Random('rotated/fringe/'+f.key)
    slim=painted(f);turns=48 if f.lod else 96 if slim else 191
    if slim:
        # The ragged lip itself, a picture of cut reeds with see-through gaps, in two rows: the back one hangs lower in the shade.
        from leafsheet import enabled
        n=48 if enabled() else 0
        def lip(a,d,z):return _polar(a,5.054-.089*cos(12*a)+.082*sin(7*a)+d,3.114+.111*cos(12*a)+z)
        for row,(top,d,drop,off) in enumerate(((-.03,-.10,.50,.37),(.045,.03,.42,0.))):
            for j in range(n):
                a,b=((j+off+k)*tau/n for k in (0,1));u=(.25,.5) if (j+row)%2 else (.5,.25)
                f.face('leafcards',[lip(a,d+.05,top-drop),lip(b,d+.05,top-drop),lip(b,d,top),lip(a,d,top)],uv=[(u[0],0),(u[1],0),(u[1],.499),(u[0],.499)])
    for j in range(turns):
        a=tau*j/turns
        r=5.054-.089*cos(12*a)+.082*sin(7*a)
        height=3.114+.111*cos(12*a)
        n=1 if f.lod else 2 if slim else 4
        for i in range(n):
            b=a+(i-n*.5)*.0068
            s=r+rng.uniform(-.026,.088)
            w=.068 if f.lod else rng.uniform(.00061,.00198)
            reach=rng.uniform(.105,.332)+.064*sin(9*a)
            bend=rng.uniform(-.009,.011)
            left,right=[],[]
            for d,z,x,q in [(4.663,height+.198,0,1),(s,height+rng.uniform(-.069,.047),bend,1),
                             (s+.067,height-reach,bend*1.4,.522)]:
                left.append(_polar(b+x-w*q,d,z))
                right.append(_polar(b+x+w*q,d,z+.016))
            m='straw' if rng.random()<.103 else 'rush'
            phase=(rng.random(),rng.random())
            if not f.lod:
                # The 12-fold high points line up on each installed rotation.
                # Set the cut end inside the mat before turning down.
                path=[_polar(b,4.638,3.397+.095*cos(12*b)),
                      _polar(b+.45*bend,4.807,.5*(3.338+height)+.024),
                      *(np.mean(pts,axis=0) for pts in zip(left[1:],right[1:]))]
                # Keep the original cluster centres and random sequence.
                # Pair short adjacent cuts, then spend the saved stations
                # on visible changes in direction of the trailing growth.
                if slim or (i+j)%2==0:
                    if not full:del path[1]
                    strand(f,path,max(.006,w*5)*(2.6 if slim else 1.86),mat=m,
                           sides=3,ends=.398)
                continue
            # The distant silhouette is visible underneath and across
            # the water. Fold each cut into a closed eave section. The
            # single reed group avoids a second shape for two straw tips.
            for cut in (left,right):
                x,y,z=cut[1]
                z=max(z,cut[2][2]+.101)
                cut[1]=(x,y,z)
            f.loft('rush',[left,right],phase,wrap=False)

        # Salt and trailing moss break up the waterline, especially by the ribs.
        if f.lod or rng.random()>.157+.105*sin(8*a):continue
        for i in range(rng.randint(1,4) if slim else rng.randint(2,6)):
            b=a+rng.uniform(-.032,.032)
            r0=r+rng.uniform(-.081,.028)
            w=rng.uniform(.00094,.0022)
            drop=rng.uniform(.351,.752)
            path=[_polar(b,4.638,3.397+.095*cos(12*b))]
            branches=[]
            # A weighted fall over the wet edge. Retain the root phase,
            # sample the turn and let reduced lateral motion carry the tip.
            for k in range(9):
                t=k/8
                c=b+.008*sin(t*5.6+i)*t
                s=r0-.254*(1-t)**5+.055*sin(3*t)
                h=height-.031+.311*(1-t)**5-drop*t
                path.append(_polar(c,s,h))
                if k in (2,4,6):
                    tip=_polar(c+rng.uniform(-.016,.012),s+rng.uniform(-.028,.038),h-rng.uniform(.116,.197))
                    if k!=4 and (full or k==2 or drop>.642):
                        base=np.array(path[-1])
                        # Tangent run-out before the free end turns down.
                        elbow=.46*base+.54*np.array(tip)+np.array([0,0,.015])
                        branches.append((base,elbow,tip))
            if not full:
                # Keep the whole drop at doubled resolution where it bends.
                # Remove alternate points only on nearly straight spans.
                keep=[]
                for j0,pt in enumerate(path):
                    if j0 in (2,4,6,8):
                        a0,b0=map(np.asarray,(path[j0-1],path[j0+1]))
                        t0=np.clip(np.dot(pt-a0,b0-a0)/np.dot(b0-a0,b0-a0),0,1)
                        if np.linalg.norm(pt-a0-(b0-a0)*t0)<.0063:continue
                    keep.append(pt)
                path=keep
            if slim:
                # A hanging strip, seen from both sides, narrowing to its tip.
                from fabric import lean_path
                path=lean_path(path,.03);t=np.array([cos(b),sin(b),0.]);m=len(path)-1
                for h,(p,q) in enumerate(zip(path,path[1:])):
                    u,v=(.03+3*w)*(1-.8*h/m),(.03+3*w)*(1-.8*(h+1)/m);f.sheet('moss',[p-t*u,p+t*u,q+t*v,q-t*v],(rng.random(),rng.random()))
                continue
            strand(f,path,.006+w*3,mat='moss',sides=4 if full else 3,ends=.26)
            for frond in branches:
                strand(f,frond,.0057,mat='moss',sides=3,ends=.23)



def _straight(f,pt,width,head,foot,rows,rng,*,outshut=False,returned=False):
    """Dress a bay of pitched or lean-to roofing, supported on existing poles."""
    skin = f.sheet if returned else f.face
    compact = returned and f.profile=="game"
    count=round(width/.255)
    pitch=width/count
    step=(foot-head)/rows
    for j in range(rows):
        edge=j==0
        v=foot-step*j
        if painted(f):
            n=max(2,round(width/(.36 if edge else .7)));top=head if j==rows-1 else v-step-.06;flip=np.cross(np.subtract(pt(.1,v,0),pt(0,v,0)),np.subtract(pt(0,v-.1,0),pt(0,v,0)))[2]<0
            _course(f,pt,[((i/n-.5)*width,v+.03+rng.uniform(.0,.09)+(.039*cos(3.19*(i/n-.5)*width+j)),top,(.173 if edge else .148)*rng.uniform(.9,1.1),count*.85*i/n) for i in range(n+1)],count,skin=skin,under=edge,flip=flip);continue
        if f.lod and outshut:
            # Distant sheaves break across the pole bays. Keep a deeper cut
            # at the eave where the near roof folds round the rain stop.
            n=max(2,round(width/(.281 if edge else 2.35)))
            phase=(rng.random(),rng.random())
            lap=.045 if j+1<rows else 0.
            stations=[]
            for i in range(n+1):
                u=(i/n-.5)*width
                reach=(.143 if edge else .085)+rng.uniform(-.036,.042)
                crest=(.173 if edge else .143)+rng.uniform(-.024,.021)
                cut=rng.uniform(-.183,-.039) if edge else -.04
                if compact and edge:
                    # End the continuous mat higher. Loose ends below it
                    # must expose the gaps in the silhouette.
                    cut*=.62
                toe=pt(u,v+reach+(rng.uniform(-.105,.019) if edge else -.018),cut)
                nose=pt(u,v+reach,crest)
                headlap=pt(u,v-step-lap,.021)
                drift=rng.uniform(-.047,.047)
                # Slight grain splay within each combed section. Join the UV
                # run over the edge and follow the folded heel back under.
                stations.append(((toe,nose,headlap),((u+drift*.5,cut-crest),(u,0),
                                                   (u+drift,(step+reach+lap)*1.1))))
            for (left,L),(right,R) in zip(stations,stations[1:]):
                for i in (1,0):
                    skin('rush',[left[i],right[i],right[i+1],left[i+1]],phase,
                           [L[i],R[i],R[i+1],L[i+1]])
            if compact and edge:
                # Root every tooth on the toe segment. Keep the original
                # draws for all higher courses, including the ridge.
                fringe=Random(str(phase))
                for i,((left,_),(right,_)) in enumerate(zip(stations,stations[1:])):
                    a,b=np.array(left[0]),np.array(right[0])
                    splits=(0.,fringe.uniform(.19,.46),fringe.uniform(.56,.88),1.)
                    for lo,hi in zip(splits,splits[1:]):
                        u=width*((i+fringe.uniform(lo,hi))/n-.5)
                        tip=pt(u,v+fringe.uniform(.154,.236),fringe.uniform(-.214,-.131))
                        skin('rush',[a+(b-a)*lo,tip,a+(b-a)*hi],phase)
            continue
        if f.lod:
            outline=[pt(-width/2,v+.097,.123),pt(width/2,v+.097,.123),
                     pt(width/2,v-step,.026),pt(-width/2,v-step,.026)]
            f.face('rush',outline)
            f.face('rush',[pt(-width/2,v+.097,-.038),pt(width/2,v+.097,-.038),outline[1],outline[0]])
            continue
        for i in range(count):
            x=(i+.5)*pitch-width*.5
            reach=rng.uniform(.022,.107)+.039*cos(3.19*x+j)
            _bundle(f,pt,x,pitch,v,head if j==rows-1 else v-step-.086,reach,
                    .173 if edge else .148,1,rng,edge=edge,returned=returned)
    # Combine each pair of cross bindings into a low folded ridge.
    # Both skirts run back into the mat to seat it on the flared verge.
    if compact and f.lod:
        for t in (.244,.731):
            v=foot-(foot-head)*t
            for i in range(3):
                a,b=(width*(k/3-.5) for k in (i,i+1))
                for s in (-1,1):
                    skin('drift',[pt(a,v,.207),pt(b,v,.207),
                                  pt(b,v+s*.061,.002),pt(a,v+s*.061,.002)])
    if f.lod:return
    # Cut reed ends wrap over the rain stop at the foot of each bay.
    ends=ceil(width/(.09 if painted(f) else .031))
    for i in range(ends):
        x=(i+rng.uniform(.143,.885))*width/ends-width/2
        w=rng.uniform(.008,.029)*(1.6 if painted(f) else 1)
        v=foot+rng.uniform(.068,.201)
        h=rng.uniform(-.247,-.092)
        a=rng.uniform(.042,.164)
        base=[pt(x-w,foot-.147,.022),pt(x,foot-.155,.072),pt(x+w,foot-.125,.051)]
        fold=[pt(x-w,v-.028,a),pt(x,v+.02,a+.019),pt(x+w,v-.026,a-.023)]
        tip=pt(x+rng.uniform(-w,w),v+.049,h)
        m='straw' if rng.random()<.134 else 'rush'
        phase=(rng.random(),rng.random())
        if painted(f):
            f.sheet(m,[base[1],fold[0],tip,fold[2]],phase);continue
        # Retain all three folds and the closed point. A single root
        # under the bunch replaces the two broad shoulder quads.
        for j in range(2):
            if compact:
                skin(m,[base[1],fold[j],fold[j+1]],phase)
            else:
                skin(m,[base[j],fold[j],fold[j+1],base[j+1]],phase)
            skin(m,[fold[j],tip,fold[j+1]],phase)
        skin('rush',[fold[2],tip,fold[0]],phase)
    # External battens compress the reed mat. At every crossing a figure-eight
    # lashing is pinned round the thinner cane keeper.
    keepers=max(2,round(width/.635))
    anchors=[(i+.5)*width/keepers-width/2 for i in range(keepers)]
    for x in anchors:
        path=[pt(x+.009*sin(i*1.4),head+(foot-head)*i/(2*rows),.118)
              for i in range(2*rows+1)]
        _reed(f,'drift',path,.041,5 if compact else 6)
    n=round(width/.119)
    for t in (.244,.731):
        v=foot-(foot-head)*t
        if f.lean:
            _reed(f,'drift',[pt((i/3-.5)*(width+.012),v,.185) for i in range(4)],.037,5)
        for side in (() if f.lean else (-1,1)):
            path=[pt((i/n-.5)*(width+.012),v+side*.028+.014*cos(i*1.9)*side,
                     .179+.016*sin(i*1.9)*side) for i in range(n+1)]
            _reed(f,'cord' if side<0 else 'drift',path,.029,4 if compact else 5)
        for x in anchors:
            for sign in (-1,1):
                path=[pt(x+.098*k,v+.095*k*sign,.231-.113*k*k) for k in (-1,-.6,0,.6,1)]
                _reed(f,'cord',path,.018,4)


def gable(f,side):
    """X across the slope, Y along the 2.4 m stock module. Preserve ridge at 5.931."""
    def pt(u,v,z):
        warp=.026*sin(2*tau*u/2.4+v)+.019*cos(3*tau*u/2.4-1.913*v)
        return (side*v,side*u,5.954-1.062*v+z+warp)
    _straight(f,pt,2.4,0,3.672,5,Random(f.key+str(side)))


def lean(f,width,front,lift):
    """Lay the rain face between the existing stops and behind the back plate."""
    def pt(u,v,z):
        return (u,-v,lift(u,-v)+.181+z)
    corners=[(-width/2,-front),(width/2,-front),(width/2,-.233),(-width/2,-.233)]
    # The original laths form the only underlay at the head and eave.
    f.loft('rush',[[pt(u,v,z) for u,v in corners] for z in (-.169,0.)])
    _straight(f,pt,width,-.214,-front,round(abs(front)/.763),Random(f.key+'/shed'),outshut=True)


def post_binding(f,x,y,z,r,n,*,buried=None):
    """Continuous wound joint, omitting the buried caps of adjacent turns."""
    if f.lod:return
    count=30 if f.profile!='game' else 9 if f.lean else 10
    last=None
    # For the game a turn is a crest and a hollow; its shoulder is the normal map's.
    for k in ((0,n*3) if f.lean else range(n*3+1) if f.profile!='game' else [v for v in range(n*3+1) if v%3!=1]):
        radius=r+(.008 if f.lean else -.013 if k%3==0 else .011)
        ring=[]
        for j in range(count):
            a=tau*j/count
            h=z+.043*k/3+.005*cos(3*a+k*.243)
            ring.append((x+radius*cos(a),y+radius*sin(a),h))
        if last:
            for i in range(count):
                # A solid wall may surround the return. Keep the stations on
                # both sides of the bed and preserve the complete UV development.
                if buried is not None and f.profile=='game':
                    band=(last[i-1],last[i],ring[i],ring[i-1])
                    if all(buried(*p) for p in band):
                        continue
                u,v=tau*r*(i-1)/count,tau*r*i/count
                lo,hi=.043*was/3,.043*k/3
                f.face('cord',[last[i-1],last[i],ring[i],ring[i-1]],uv=[(u,lo),(v,lo),(v,hi),(u,hi)])
        last=ring;was=k
    path=[(x+.053*t,y-r-.007,z+.043*n*(1-t)/2) for t in (-1,-.5,0,.5,1)]
    _reed(f,'cord',path,.017,5)


def purlin(f,a,b,r,n):
    """Pole bedded in thatch. Native grain follows the length, including the
    short pared shoulder beside each cross-cut. Keep ends on module datums.
    """
    if f.lod:
        f.beam('drift',a,b,r*2,rounds=9)
        return
    a=np.array(a)
    b=np.array(b)
    axis=_unit(b-a)
    u=_unit(np.cross((0,0,1),axis))
    v=np.cross(axis,u)
    span=np.linalg.norm(b-a)
    phase=.455*a[0]+.166*a[1]+a[2]
    shift=(phase%1,(phase*1.61)%1)
    # Only the 1.4 mm ripple changes down a purlin. At 0.215 rad/m a
    # 700 mm span costs <4 microns of axial sag. Keep both shoulders
    # and all original ring stations around the exposed circumference.
    spacing=.70 if f.profile=='game' else .231
    rings=[]
    for y,d in [(0,-.006),*((t,0) for t in np.linspace(.009,span-.009,1+ceil(span/spacing))),(span,-.006)]:
        ring=[]
        for j in range(n):
            t=tau*j/n
            width=r+d+.0018*sin(3*t+phase)+.0014*sin(7*t+.314*phase+.215*y)
            ring.append(a+y*axis+width*(cos(t)*u+sin(t)*v))
        rings.append((y,ring))
    for (s,p),(t,q) in zip(rings,rings[1:]):
        for j in range(n):
            lo,hi=(j-1)*tau*r/n,j*tau*r/n
            f.face('drift',[p[j-1],p[j],q[j],q[j-1]],shift,[(lo,s),(hi,s),(hi,t),(lo,t)])
    for y,p in (rings[0],rings[-1]):
        order=1 if y else -1
        uv=[(.184+r*cos(tau*j/n),.184+r*sin(tau*j/n)) for j in range(n)]
        f.face('endgrain',p[::order],uv=uv[::order])
