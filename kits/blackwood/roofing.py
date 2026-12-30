"""Reusable lapped terra-cotta roofing, metres.

pan replaces blocks.pan. eaves replaces joinery.eaves on an existing bed
whose upper surface lies about 32 mm above local zero. For a single face
work with local X along the eave, Y upslope, Z out, then use tiles with
bed equal to the top Z of the sheathing. top is the width at the ridge,
zero for a triangular hip. Provide a ridge or hip roll over any cut ends.

A longitudinal taper tucks the head of one cover under the next. Exposed
starters and crests have inner returns. Buried game backs can share
the sheathing. Every piece uses its own kiln phase and developed
UV in metres. The site sampler handles edge wear on the exposed arrises.
"""
from functools import partial
from math import pi, cos, sin, hypot
import numpy as np
# Field tiles without the thickness of their mouths, for a city built by docs/cost.md. A kit turns it on.
SLENDER=False


def _lap(f,mat,phase,mouth,lip,bore,head,heel,u,v,a,b,chip,crest,eased,closed):
    """Keep every exposed outer arris. Fewer stations down the covered
    bore and in the uphill lap. Pair unlike arcs without T junctions.
    """
    n=len(mouth)-1
    full=list(range(n+1))
    # Crest legs remain straight. Recessed heads keep the angular cuts
    # of the leg springers as well as both feet.
    shadow=([0,*range(1,n,2),n] if crest else list(range(0,n+1,2)))
    back=shadow if crest else list(range(0,n+1,3))
    inner=shadow
    if not closed:
        back=full
        inner=sorted(set([*shadow,n]))
    if chip>0:
        pos=chip+int(crest)
        inner=sorted(set([*inner,pos]))
    front=inner if eased else full
    if eased:
        # Keep the lit starter bore at the full eighteen cuts
        # while the narrow bevel uses the coarser shadow stations.
        inner=full
    def stitch(p,q,A,B,s,t,flip=False):
        i=j=0
        while i<len(A)-1 or j<len(B)-1:
            x=A[i];y=B[j]
            dx=x+A[i+1] if i+1<len(A) else 3*n
            dy=y+B[j+1] if j+1<len(B) else 3*n
            pts=[p[x]];uv=[s[x]]
            if dx<=dy:
                i+=1;pts.append(p[A[i]]);uv.append(s[A[i]])
            if dx>=dy:
                j+=1;pts.append(q[B[j]]);uv.append(t[B[j]])
            pts.append(q[y]);uv.append(t[y])
            if flip:pts.reverse();uv.reverse()
            f.face(mat,pts,phase,uv)
    outer=[(u[j],x[1]-a) for j,x in enumerate(mouth)]
    headuv=[(x,b-a) for x in u]
    stitch(mouth,head,full,back,outer,headuv,True)
    def radial(points):return [(x,z)for x,y,z in points]
    if eased:
        stitch(mouth,lip,full,front,radial(mouth),radial(lip))
    stitch(lip,bore,front,inner,radial(lip),radial(bore))
    if not closed:return
    stitch(bore,heel,inner,back,[(x,bore[j][1]-a)for j,x in enumerate(v)],[(x,b-a)for x in v])
    stitch(head,heel,back,back,[(x,z)for x,y,z in head],[(x,z)for x,y,z in heel],True)
    for j in (0,n):
        end=[mouth[j]]+([lip[j]] if eased else [])+[bore[j],heel[j],head[j]]
        f.face(mat,end if j==0 else end[::-1],phase)


def _roll(f,x,a,b,base,r,mat,*,starter=False,crest=False,divisions=None,tail_radius=None,stream=None,terminal=False,return_bore=False):
    """A splayed barrel section, fired with a swept lip. The visible mouths
    and crests are solid shells. Only a field course with both ends in lap
    can share its hidden back with the roof bed at game resolution.
    """
    if b<=a+.014 or r<.035:raise ValueError("Short barrel cut")
    game=getattr(f,"profile","source")=="game"
    # Draw at the original gauge to leave following courses, joints and
    # fastenings on the same seed even when the render tolerance changes.
    gauge=divisions or (18 if crest else 12 if starter else 10 if a<.95 else 5)
    rng=f.r if stream is None else stream
    phase=(rng.random(),rng.random())
    strike=rng.randrange(1,gauge) if rng.random()<(.54 if starter or crest else .093) else -1
    lean=rng.uniform(-.005,.005)
    wear=[rng.uniform(-.002,.002) for _ in range(gauge+1)]
    n=gauge
    if game:
        n=(16 if starter else 12) if crest else 11 if starter else (6 if a<.95 else 5)
    # Spend stations on the projecting arris. The head in the overlap
    # needs one chord per three mouth cuts. No T-junctions on either skin.
    fan=starter and not crest
    if fan:n=18 if game else 33
    if game and f.lod and crest and starter and divisions:
        n=divisions
    if game and getattr(f,'compact_hip',False) and not terminal and not f.lod:
        # Keep both terminal crest sections full. The rest of each run
        # still has a crown, the original gauge and a separate chipped lip.
        # Twelve eave stations have four buried uphill stations, and the
        # broad crest still carries independent vertical legs.
        if fan:n=12
        elif crest and not starter:n=8
        elif not crest:n=4
    if game and SLENDER and not terminal and not f.lod:n=8 if fan or crest else 5
    chip=max(1,min(n-1,round(strike*n/gauge))) if strike>0 else -1
    thick=.022 if crest else .016
    end=r-(.029 if crest else .019) if tail_radius is None else tail_radius
    closed=starter or crest or not game or return_bore
    eased=starter or crest and not game
    mouth=[];head=[];bore=[];heel=[];lip=[]
    for j in range(n+1):
        t=pi*j/n
        if fan and j%3:t+=.093*pi/n*sin(11*j+23*phase[0])
        c,s=cos(t),sin(t)
        cut=(.031 if crest else .021) if j==chip else 0.
        bite=0.
        if fan:
            # A blade drag and drying oval follow the mould. Let a chip
            # feather off into adjacent angular cuts at unequal rates.
            bite=.00107*sin(3*t+phase[0]*12)+.00057*cos(7*t+phase[1]*17)
            if chip>0:
                d=(j-chip)*18/n
                depth=.010+.012*phase[1]
                cut=depth*max(0,1.-abs(d)**1.43/(1.48+(.63 if d>0 else 0)))
        cut=min(cut,(b-a)*.35)
        y=min(b-.009,a+cut+lean*c+wear[round(j*gauge/n)])
        if fan:y=min(b-.009,y+.0034*sin(4*t+phase[0]*21)+.0016*cos(9*t+phase[1]*9))
        R=r-.33*cut+bite
        inside=r-thick+.81*bite
        if not closed and tail_radius is None and divisions is None:
            # Carry the hidden return into the preceding roll, even at
            # the midpoint of the long upper chords after displacement.
            inside=max(.35*r,r-.029)
        # The overlying cover receives the tail. Narrow barrels retain a
        # clear bore down to their final station.
        tail=end-min(thick*.79,end*.56)
        e=min(.0041 if crest else .0033,(R-inside)*.29) if eased else 0.
        mouth.append((x+R*c,y+e,base+R*s))
        lip.append((x+(R-e)*c,y,base+(R-e)*s))
        bore.append((x+inside*c,y+.003,base+inside*s))
        head.append((x+end*c,b,base+end*s))
        heel.append((x+tail*c,b,base+tail*s))
    if game and not f.lod and not closed and getattr(f,'compact_hip',False):
        # Four equal chords turn by 45 degrees, just over the stock
        # ceramic hard edge. Roll only the outer span, never the lip.
        from polish import rolled_normals
        rolled_normals(f,mat,[mouth,head])
    if crest:
        # Extend both legs through the pan valleys with continuous corners.
        for row in (mouth,lip,bore,head,heel):
            row.insert(0,(*row[0][:2],base-.124))
            row.append((*row[-1][:2],base-.124))
        n+=2
    def span(row):
        return np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.asarray(row)[:,[0,2]],axis=0),axis=1))]
    u=span(mouth)
    v=span(bore)
    # Use the established rolled starter at an exposed ridge end.
    pan=not closed and tail_radius is None and divisions is None
    if game and pan and (SLENDER or getattr(f,'lean',False)) and not f.lod:
        # Above the first course the 16 mm of clay at a mouth is less than a pixel from any place a person can
        # stand. The barrel keeps its crown and its step over the course below. Its mouth is closed by one dark face.
        # Five faces round the crown: at 36 degrees apart they still shade as one curve; four do not.
        for i in range(n):
            f.face(mat,[mouth[i+1],mouth[i],head[i],head[i+1]],phase,
                   [(u[i+1],mouth[i+1][1]-a),(u[i],mouth[i][1]-a),(u[i],b-a),(u[i+1],b-a)])
        f.face('smoked',[(q[0],q[1]+.006,q[2]) for q in mouth],phase)
        return
    if game and (fan or crest and not starter or pan) and not terminal:
        return _lap(f,mat,phase,mouth,lip,bore,head,heel,u,v,a,b,chip,crest,eased,closed)
    for j in range(n):
        k=j+1
        A,B=mouth[j],mouth[k]
        C,D=lip[j],lip[k]
        E,F=bore[j],bore[k]
        U,V=u[j],u[k]
        # Keep one development over every facet of the outer face.
        if fan:
            low=j-j%3
            high=low+3
            tail_ids=([low],[low,high],[high])[j%3]
        else:
            tail_ids=[j,k]
        f.face(mat,[B,A]+[head[t] for t in tail_ids],phase,
               [(V,B[1]-a),(U,A[1]-a)]+[(u[t],b-a) for t in tail_ids])
        x0=A[1]-a;x1=B[1]-a
        if eased:
            x0-=1.414*(A[1]-C[1]);x1-=1.414*(B[1]-D[1])
            f.face(mat,[A,B,D,C],phase,[(U,A[1]-a),(V,B[1]-a),(V,x1),(U,x0)])
        t0=np.linalg.norm(np.subtract(C,E))
        t1=np.linalg.norm(np.subtract(D,F))
        f.face(mat,[C,D,F,E],phase,[(U,x0),(V,x1),(V,x1-t1),(U,x0-t0)])
        if closed:
            f.face(mat,[E,F]+[heel[t] for t in tail_ids[::-1]],phase,
                   [(v[j],E[1]-a),(v[k],F[1]-a)]+[(v[t],b-a) for t in tail_ids[::-1]])
            if len(tail_ids)==2:
                h,l=tail_ids
                endface=[head[l],head[h],heel[h],heel[l]]
                f.face(mat,endface,phase,[(p[0],p[2]) for p in endface])
    if closed:
        for j in (0,n):
            quad=[mouth[j]]+([lip[j]] if eased else [])+[bore[j],heel[j],head[j]]
            f.face(mat,quad if j==0 else quad[::-1],phase)

    if terminal and crest:
        # A folded stop, recessed just inside the last ridge. Both end
        # faces and the swept return belong to one closed ceramic section.
        radius=end-.006
        rows=[]
        for y in (b-.027,b-.006):
            row=[(x+radius*cos(t),y,base+radius*sin(t)) for t in np.linspace(pi,0,n-1)]
            rows.append([(row[0][0],y,base-.113),*row,(row[-1][0],y,base-.113)])
        f.loft(mat,rows,phase)


def _flat(f,left,right,y,lb,rb,z,mat,starter):
    # Rolled mouth over a tapering head. Extend the exposed side returns
    # all the way to the bearing with no free corner or T-junction.
    phase=(f.r.random(),f.r.random())
    tilt=f.r.uniform(-.004,.004)
    a=(left,y-tilt,z+.022)
    b=(right,y+tilt,z+.022)
    c=(right,rb,z+.003)
    d=(left,lb,z+.003)
    u=(left,y-tilt+.003,z+.003)
    v=(right,y+tilt+.003,z+.003)
    f.face(mat,[a,b,c,d],phase,[p[:2] for p in (a,b,c,d)])
    f.face(mat,[u,v,b,a],phase)
    if starter or getattr(f,'profile','source')!='game':
        p=(left,lb,z-.009)
        q=(right,rb,z-.009)
        f.face(mat,[u,p,q,v],phase)
        f.face(mat,[a,d,p,u],phase)
        f.face(mat,[c,b,v,q],phase)
        f.face(mat,[d,c,q,p],phase)


# The tiled picture (baked.py): 12 covers across and 9 courses up, at the gauge of the real tiles.
LANES,COURSES,GAUGE=12,9,(.312,.42)
SHEET=COURSES*GAUGE[1]


def tile_patch(f):
    """The patch of real tiles the picture is taken from. It repeats: whoever paints it lays copies all round."""
    pitch,gauge=GAUGE;rng=f.r
    colour=lambda p:'smoked' if rng.random()<p else 'fired'
    for lane in range(LANES):
        x=(lane+.5)*pitch
        for i in range(COURSES):
            a=i*gauge+rng.uniform(-.009,.009);_flat(f,x,x+pitch,a,a+gauge+.03,a+gauge+.03,.035,colour(.167),True)
            a=i*gauge+rng.uniform(-.021,.009);_roll(f,x,a,(i+1)*gauge+.03,.039,min(pitch*.31,.081)+rng.uniform(-.005,.005),colour(.157),starter=True,divisions=16)


def sheeted(f):
    import baked
    return getattr(f,'profile','source')=='game' and not f.lod and baked.has('rooftile')


# Under the picture the face follows the rows of covers and pans up the whole slope: eight triangles a row, however long it is.
RIPPLE=((.25,0.),(.38,.066),(.62,.066),(.75,0.))          # part of a lane across, metres over the pan


def ripple(u):
    """For the painter: the way the rippled face looks at u metres across, (x, z) of its normal."""
    s=[(RIPPLE[-1][0]-1,0.),*RIPPLE,(RIPPLE[0][0]+1,0.)];x=np.asarray(u)/GAUGE[0]%1;k=np.clip(np.searchsorted([p[0] for p in s],x,'right')-1,0,len(s)-2)
    dx=np.array([(q[0]-p[0])*GAUGE[0] for p,q in zip(s,s[1:])]);dz=np.array([q[1]-p[1] for p,q in zip(s,s[1:])]);n=np.hypot(dx,dz);return (-dz/n)[k],(dx/n)[k]


def _cut(p,at,edge,keep):
    """The part of a flat outline on one side of a line up the slope."""
    out=[]
    for a,b in zip(p,p[1:]+p[:1]):
        s,t=(at(a)[0]-edge)*keep,(at(b)[0]-edge)*keep
        if s>=0:out.append(a)
        if s*t<0:w=s/(s-t);out.append(tuple(i+(j-i)*w for i,j in zip(a,b)))
    return out


def tile_sheet(f,corners,at,foot=None):
    """A run of roof with the tiled picture. at(point) gives covers across and courses up, both counted from the eave's corner.
    foot is the height of the board the lowest edge stands over: the mouths of the covers there are closed down to the pans."""
    # Two roofs of one house never show the same tiles side by side.
    n=sum(map(ord,f.key))+7*len(f.faces['rooftile']);a,b=n*5%LANES,n*7%COURSES;corners=[tuple(map(float,c)) for c in corners]
    us=[at(c)[0] for c in corners];low=min(at(c)[1] for c in corners);line=[(min(us)-1,.033),(max(us)+1,.033)] if f.org[2]>14 else [(k+u,h) for k in range(int(min(us))-1,int(max(us))+2) for u,h in RIPPLE]          # fourteen metres up the covers over the first course are drawn by the sheet's own map
    for (u,h),(w,g) in zip(line,line[1:]):
        p=_cut(corners,at,u,1);p=_cut(p,at,w,-1) if len(p)>2 else p
        if len(p)<3:continue
        rise=lambda c:h+(g-h)*min(1,max(0,(at(c)[0]-u)/(w-u)));q=[(x,y,z+rise((x,y,z))) for x,y,z in p]
        f.face('rooftile',q,uv=[((s+a)/LANES*SHEET,(t+b)/COURSES*SHEET) for s,t in map(at,p)])
        if h==g and h:
            e=sorted((c for c in p if at(c)[1]<low+1e-6),key=lambda c:at(c)[0])
            if len(e)>1:
                m=abs(e[-1][0]-e[0][0])*.54*(len(line)>2);l,r=e[0],e[-1];f.face('smoked',[(l[0]-m,l[1]+.003,l[2]),(r[0]+m,r[1]+.003,r[2]),(r[0],r[1]+.003,r[2]+h),(l[0],l[1]+.003,l[2]+h)])


def rafter(f,m,p,q,w,d,_=0):
    """A rafter's foot under the eave: its bed, two cheeks and the sawn end. Its back is against the roof, its head in the wall."""
    (x,y,z),(_,Y,Z)=p,q;L=hypot(Y-y,Z-z);c,s=(Y-y)/L,(Z-z)/L;h=d/2;w=w/2;shift=(f.r.random(),f.r.random())
    at=lambda i,j,e:(x+i*w,(Y if e else y)-j*h*s,(Z if e else z)+j*h*c)
    f.face(m,[at(-1,-1,1),at(1,-1,1),at(1,-1,0),at(-1,-1,0)],shift,[(-w,L),(w,L),(w,0),(-w,0)])
    for i in (-1,1):f.face(m,[at(i,-1,0),at(i,-1,1),at(i,1,1),at(i,1,0)][::-i],shift,[(-h,0),(-h,L),(h,L),(h,0)][::-i])
    f.face('endgrain',[at(-1,-1,0),at(1,-1,0),at(1,1,0),at(-1,1,0)],(.5,.5),[(-w,-h),(w,-h),(w,h),(-w,h)])


def eave_cover(f,x,a,b,base,r,mat):
    """A cover of the first course: a thick mouth, the bore dark. Its head sinks under the sheet."""
    high=f.org[2]>9 or f.plain_above is not None or f.key.startswith('Pan')          # the narrow roofs ride six to thirteen metres up
    # The roofs of houses are never under five metres up.
    n=2 if f.org[2]>14 else 3 if high or f.key.startswith(('Pan','Belvedere','Hip','Pitch','Gable')) else 6;rng=f.r;phase=(rng.random(),rng.random());thick=.017;lean=rng.uniform(-.006,.006);t=[pi*j/n for j in range(n+1)]
    arc=lambda r,y,z:[(x+r*cos(q),y+lean*cos(q),z+r*sin(q)) for q in t]
    out,bore,head=arc(r,a,base),arc(r-thick,a+.002,base),arc(r*.86,b,base-.034);u=[r*q for q in t]
    for j in range(n):
        k=j+1;f.face(mat,[out[k],out[j],head[j],head[k]],phase,[(u[k],0),(u[j],0),(u[j],b-a),(u[k],b-a)])
        if not high:f.face(mat,[out[j],out[k],bore[k],bore[j]],phase)
    f.face('smoked',out if high else bore,phase)           # ten metres overhead the thickness of a tile's lip is not a pixel


def sheet_field(f,W,end,H,pitch,n):
    """A lean-to against a wall that runs askew: its first course real, the tiled picture above it up to the wall."""
    slope=hypot(1,pitch);step=(W-.16)/n;roof=lambda y,h:H+pitch*(y-.5)+h;rng=f.r;first=.482+.40/slope
    tile_sheet(f,[(x,y,roof(y,.055)) for x,y in ((0,first),(W,first),(W,end(W)-.1),(0,end(0)-.1))],lambda p:((p[0]-.08)/step,(p[1]-.482)*slope/GAUGE[1]))
    for x,s in ((0,1),(W,-1)):f.face('fired',[(x,first,roof(first,0)),(x,end(x)-.1,roof(end(x)-.1,0)),(x,end(x)-.1,roof(end(x)-.1,.055)),(x,first,roof(first,.055))][::-s])
    f.face('smoked',[(0,first,roof(first,.0)),(W,first,roof(first,.0)),(W,first,roof(first,.055)),(0,first,roof(first,.055))])
    f.face('fired',[(0,.482,roof(.482,.034)),(W,.482,roof(.482,.034)),(W,first+.02,roof(first,.012)),(0,first+.02,roof(first,.012))]);f.face('smoked',[(0,.482,roof(.482,.002)),(W,.482,roof(.482,.002)),(W,.482,roof(.482,.034)),(0,.482,roof(.482,.034))])
    axis=np.array([[1,0,0],[0,1/slope,-pitch/slope],[0,pitch/slope,1/slope]])
    with f.at(0,.5,H,axes=axis):
        for j in range(n):eave_cover(f,.08+(j+.5)*step,(-.063+rng.uniform(-.02,.01))*slope,(first-.5)*slope+.05,.02,.084+rng.uniform(-.004,.005),'smoked' if rng.random()<.2 else 'fired')


def _sheeted(f,width,slope,*,bed,top,spacing,course,overhang):
    """One slope: the first course real, and the tiled picture on a flat face from under its heads to the ridge."""
    count=max(1,round(width/spacing));pitch=width/count;rows=max(1,round(slope/course));gauge=slope/rows;rng=f.r
    half=lambda y:width/2 if top==width else width/2-(width-top)/2*y/slope
    lift=lambda y:bed+.046-.010*y/slope;start=gauge-.075
    line=[(-half(start),start),(half(start),start),(top/2,slope),(-top/2,slope)][:4 if top else 3]
    tile_sheet(f,[(x,y,lift(y)) for x,y in line],lambda p:((p[0]+width/2)/pitch,(p[1]+overhang)/gauge))
    h=half(start);f.face('smoked',[(-h,start+.004,bed+.01),(h,start+.004,bed+.01),(h,start,lift(start)),(-h,start,lift(start))])
    if top==width:
        for s in (-1,1):f.face('fired',[(s*h,start,bed),(s*h,slope,bed),(s*h,slope,lift(slope)),(s*h,start,lift(start))][::s])
    a,h,k=-overhang,width/2+.006,half(gauge);p=[(-h,a,bed+.026),(h,a,bed+.026),(k,gauge,bed+.007),(-k,gauge,bed+.007)];q=[(-h,a+.003,bed+.004),(h,a+.003,bed+.004),(h,.03,bed-.004),(-h,.03,bed-.004)];phase=(rng.random(),rng.random())
    f.face('fired',p,phase);f.face('fired',[q[0],q[1],p[1],p[0]],phase);f.face('fired',q[::-1],phase)
    for s,e in ((0,3),(1,2)):f.face('fired',[p[s],p[e],q[s]][::1 if s==0 else -1],phase)
    for lane in range(count):
        x=(lane+.5)*pitch-width/2
        if half(gauge*.5)<abs(x):continue
        eave_cover(f,x,a+rng.uniform(-.021,.009),gauge+.02,bed+.008,min(pitch*.31,.081)+rng.uniform(-.005,.005),'smoked' if rng.random()<.18 else 'fired')


def tiles(f,width,slope,*,bed=.032,top=None,spacing=.312,course=.42,overhang=.063,dark=False,return_second=False,projecting=False):
    """Dress an existing roof plane. The hidden water barrier belongs to the host."""
    top=width if top is None else top
    if min(width,slope,spacing,course)<=0 or not 0<=top<=width:
        raise ValueError('Expected positive roof dimensions and a ridge within the eaves')
    if f.lod:return
    if sheeted(f):return _sheeted(f,width,slope,bed=bed,top=top,spacing=spacing,course=course,overhang=overhang)
    count=max(1,round(width/spacing))
    pitch=width/count
    rows=max(1,round(slope/course))
    gauge=slope/rows
    rng=f.r
    def stop(x):
        # Cut through the support line, sheltered under the hip roll.
        return slope if top==width else min(slope,slope*(width-2*abs(x))/(width-top))
    def colour(prob):
        return 'smoked' if rng.random()<(1.-prob if dark else prob) else 'fired'
    # Pans span from one barrel to the next, including partial edge pans.
    for lane in range(count+1):
        l=max(-width/2-.006,(lane-.5)*pitch-width/2)
        r=min(width/2+.006,(lane+.5)*pitch-width/2)
        end=stop((l+r)/2)
        for i in range(rows):
            a=i*gauge-overhang+rng.uniform(-.009,.009)
            if a>end-.058:break
            # Cut each end against the hip, leaving the small point behind the roll.
            lb=max(a+.024,min(stop(l),(i+1)*gauge+.018))
            rb=max(a+.024,min(stop(r),(i+1)*gauge+.018))
            # Mitres can expose the underside of the shortened pan
            # beyond its neighbour, even high on the hip.
            cut=projecting and min(lb,rb)<(i+1)*gauge+.018
            _flat(f,l,r,a,lb,rb,bed+.004,colour(.167),not i or cut)
    for lane in range(count):
        x=(lane+.5)*pitch-width/2
        r=min(pitch*.31,.081)+rng.uniform(-.003,.003)
        end=stop(x)
        for i in range(rows):
            a=i*gauge-overhang+rng.uniform(-.021,.009)
            if a>end-.054:break
            b=min((i+1)*gauge+.015,end)
            _roll(f,x,a,b,bed+.008,r+rng.uniform(-.002,.002),
                  colour(.157 if i else .184),starter=not i,return_bore=return_second and i==1)


def eaves(f,L,slope):
    """Drop-in for the rectangular shed and pitched roofs."""
    tiles(f,L,slope)


def _crest(f,length,distant='clay'):
    if f.lod:
        f.beam(distant_map(f,distant),(0,0,0),(0,length,0),.296,rounds=8)
        return
    n=max(1,round(length/.398));lean=getattr(f,'lean',False)
    for i in range(n):
        if lean:
            # A run of ridge tiles, each stepping over the next: five faces round, a real lip, no bore but at the two ends.
            a=length*i/n-.033+f.r.uniform(-.006,.006);b=(i+1)*length/n+.02;r=f.r.uniform(.181,.188);m='smoked' if f.r.random()<.21 else 'fired';s=(f.r.random(),f.r.random());run=pi*r/5
            k=3 if f.org[2]>9 or f.key.startswith(('Pan','Belvedere','Hip','Pitch','Gable')) else 5;run=pi*r/k
            row=lambda r,y,z=0:[(-r,y,-.173+z)]+[(r*cos(pi-j*pi/k),y,-.049+z+r*sin(j*pi/k)) for j in range(k+1)]+[(r,y,-.173+z)]
            if f.org[2]>14:k=1;run=1.2*r;row=lambda r,y,z=0:[(-r,y,-.173),(-.6*r,y,.8*r-.049),(.6*r,y,.8*r-.049),(r,y,-.173)]          # three faces, the steps of the lap kept
            p,q,e=row(r,a),row(r-.029,b),row(r-.03,a);u=[-k/2*run-.124]+[(j-k/2)*run for j in range(k+1)]+[k/2*run+.124]
            from polish import rolled_normals
            rolled_normals(f,m,[p,q])
            for j in range(k+2):
                f.face(m,[p[j],p[j+1],q[j+1],q[j]],s,[(u[j],0),(u[j+1],0),(u[j+1],b-a),(u[j],b-a)])
                if k==5 or 0<j<k+1 and f.org[2]<14:f.face(m,[p[j+1],p[j],e[j],e[j+1]],s)
            if i==0:f.face('smoked',e[::-1])
            if i==n-1:f.face(m,q)
            continue
        a=length*i/n-.033+f.r.uniform(-.006,.006)
        _roll(f,0,a,(i+1)*length/n+.02,-.049,f.r.uniform(.181,.188),
              'smoked' if f.r.random()<.21 else 'fired',starter=i==0,crest=True,terminal=i==n-1)


def ridge(f,length,height,*,distant='clay'):
    """Lay the terminal roll along X, centred at Y=0."""
    with f.at(-length*.5,0,height,-pi/2):
        _crest(f,length,distant)


def _rivet(f,anchor,normal,r=.016):
    """Short peened fixing with an embedded shank, no hidden back cap."""
    z=np.array(normal,float)
    z/=np.linalg.norm(z)
    x=np.cross([0,0,1],z)
    x/=np.linalg.norm(x)
    with f.at(*anchor,axes=np.stack([x,np.cross(z,x),z],axis=1)):
        if getattr(f,'lean',False):
            q=[(r*cos(j*pi/2),r*sin(j*pi/2),0) for j in range(4)]
            for j in range(4):f.face('bronze',[q[j-1],q[j],(0,0,.013)])
            return
        ring=[(r*cos(j*pi/3),r*sin(j*pi/3)) for j in range(6)]
        foot=[(x,y,-.025) for x,y in ring]
        crown=[(.9*x,.9*y,.006) for x,y in ring]
        f.loft('bronze',[foot,crown],cap=False)
        for j in range(6):f.face('bronze',[crown[j-1],crown[j],(0,0,.012)])


def compact_hips(lib,keys):
    """Opt into a coarser sequence of near tile cuts only on selected game hips."""
    import re
    selected=set(keys)
    if selected-lib.keys() or any(not re.fullmatch(
            r'Hip[1-9][0-9]*x[1-9][0-9]*|ArcadeRoof[1-9][0-9]*|WatchRoof|QuayCanopy',k)
            for k in selected):
        raise ValueError('Unknown or unsupported hip')
    def wrap(build):
        def apply(f):
            if f.lod or f.profile!='game':
                return build(f)
            previous=getattr(f,'compact_hip',None)
            f.compact_hip=True
            try:
                return build(f)
            finally:
                if previous is None:del f.compact_hip
                else:f.compact_hip=previous
        return apply
    return {**lib,**{k:wrap(lib[k]) for k in selected}}


def fired_roof_keys(layout):
    """Exact supported roof pieces from an assembled layout. Others stay unchanged."""
    import re
    return {key for key,*_ in layout if re.fullmatch(
        r'MarketWalk|Hip[1-9][0-9]*x[1-9][0-9]*|BackCourt[0-9a-f]{12}|Pan[1-3]',key)}


def fired_distant(lib,keys):
    """Copy a registry, reusing the near ceramic substrate only at game distance."""
    selected=set(keys)
    if selected-lib.keys() or selected!=fired_roof_keys((k,) for k in selected):
        raise ValueError('Unknown or unsupported distant roof')
    def wrap(build):
        def apply(f):
            if not f.lod or f.profile!='game':
                return build(f)
            previous=getattr(f,'distant_ceramic',None)
            f.distant_ceramic='fired'
            try:
                return build(f)
            finally:
                if previous is None:del f.distant_ceramic
                else:f.distant_ceramic=previous
        return apply
    return {**lib,**{k:wrap(lib[k]) for k in selected}}


def distant_map(f,material='clay'):
    if material=='clay' and f.lod:
        return getattr(f,'distant_ceramic',material)
    return material


def _far_pans(f,L,*,width=3.2,top=None,bed=.031,lower=(0.,0.),spacing=.312,lap=0.,projecting=False):
    """Two-pitch covers with staggered laps. The sheathing seals the buried side.
    The ridge can narrow to a point. The eave may follow a scribed rear cut.
    """
    if width<.176 or L-max(lower)<.19:return
    top=width if top is None else top
    rows=max(1,round((L-sum(lower)*.5)/.42))
    dz=bed-.031
    def side(x):return lower[0]+(lower[1]-lower[0])*(x/width+.5)
    def half(y):return max(.002,width*.5+(top-width)*.5*y/L-.001)
    count=max(1,min(round(width/spacing),int(width/.18)))
    pitch=width/count
    for lane in range(count):
        x=(lane-(count-1)*.5)*pitch
        low=max(side(x-.08),side(x+.08))
        high=L if top==width else L*min(1.,(width-2*(abs(x)+.081))/(width-top))
        if high-low<.128:continue
        # Follow the projecting starter. Seat the lower chord inside
        # the pan, with the uphill part still inside the roof bed.
        start=low+(-.069 if projecting else .002)
        stops=[low+(L-low)*i/rows for i in range(1+(lane*7+1)%5,rows,5)]
        for end in [y for y in stops if y<high-.125]+[high]:
            y=high-.036 if end==high else end+.018
            angle=11*lane+23*round(rows*(end-low)/(L-low))
            crown=.120+.007*sin(angle)
            foot=.038 if projecting and start<low else .026
            u,v,w=[(x+a,start,z+dz) for a,z in ((-.08,foot),(0,crown),(.08,foot))]
            r,s,t=[(x+a,y,z+dz) for a,z in ((-.071,.026),(0,.091),(.071,.026))]
            phase=(sin(angle),cos(angle))
            # Carry the scattered dark kiln marks onto individual
            # runs. A whole row of dark pans would stripe the slope.
            mat='smoked' if projecting and sin(angle*1.31)<-.89 else 'fired'
            for face in ((u,v,s,r),(v,w,t,s),(u,w,v)):
                f.face(mat,face,phase)
            if projecting and start<low:
                f.face(mat,(u,r,t,w),phase)
            if end==high:f.face(mat,(r,s,t),phase)
            start=end-.007+.003*sin(angle)
    for i in range(rows):
        # Share a single pan row across all cover lanes. Limit the cut at
        # each mitre to the actual slope span and wrap both exposed sides.
        starter=projecting and i==0
        a=-.063 if starter else i*L/rows+.001
        b=min(L+lap,(i+1)*L/rows+.008)
        def edge(y,z):
            return tuple((x,y+side(x)*(1-y/L),z+dz) for x in (-half(max(0,y)),half(max(0,y))))
        low=edge(a,.038 if starter else .028)
        lip=edge(a,.056+.002*sin(i*5))
        heel=edge(b,.029)
        phase=(cos(i*3),sin(i*3))
        if starter:
            # Return the drip into the bed under the first course.
            back=edge(.028,.026)
            f.face('fired',(low[0],back[0],back[1],low[1]),phase)
            f.face('fired',(low[0],heel[0],back[0]),phase)
            f.face('fired',(low[1],back[1],heel[1]),phase)
        f.face('fired',(low[0],low[1],lip[1],lip[0]),phase)
        f.face('fired',(lip[0],lip[1],heel[1],heel[0]),phase)
        for j in (0,1):
            cut=(low[j],lip[j],heel[j])
            f.face('fired',cut if j==0 else cut[::-1],phase)


def bearing(f,width,slope,top=None,bed=0.,thick=.16):
    """What carries a person on one roof face, in the frame of its sheet.

    A terrace or a wall walk is a step from many eaves, so a roof without a solid drops the walker into the house.
    A tapering face takes three boxes, each as wide as the face is at its middle.
    """
    top=width if top is None else top
    n=1 if abs(top-width)<.01 else 3
    for i in range(n):
        f.hit(0,(i+.5)*slope/n,bed+.03-thick/2,width+(top-width)*(i+.5)/n,slope/n,thick)


def pan(f,d,*,distant='clay'):
    """Common 3.2 m roof unit. Unchanged parcel pitch, gable and seam datums."""
    # Reuse the dominant near pan map only where a distant clay atlas
    # would be an additional dependency. Its repeat differs, so choose
    # the finish before packing. The near roof stays unchanged.
    distant=distant_map(f,distant)
    if distant not in ('clay','fired'):raise ValueError('Unknown distant pan finish')
    if d not in (1,2,3):raise ValueError('Expected one to three bays of depth')
    H=1.18*d+.68
    W=1.6*d+.393
    L=hypot(H,W)
    for side in [0,pi]:
        with f.at(a=side):
            with f.at(0,-W,0,axes=np.array([[1,0,0],[0,W/L,-H/L],[0,H/L,W/L]])):
                # Butt boards extend past the seam to retain cover after relief.
                layer=[(-1.607,0),(1.607,0),(1.607,L+.025),(-1.607,L+.025)]
                f.loft(distant if f.lod else 'smoked',
                       [[(x,y,z) for x,y in layer] for z in [-.135,.031]])
                tiles(f,3.2,L,bed=.031)
                bearing(f,3.2,L,bed=.031)
                if f.lod and distant=='fired':
                    _far_pans(f,L,lap=.008)
            f.beam('oak',(-1.6,-W+.037,-.103),(1.6,-W+.037,-.103),.218,.189,.007)
            if not f.lod:
                for j in range(6):
                    x=3.2*((j+.5)/6-.5)
                    (partial(rafter,f) if f.lean else f.beam)('oak',(x,-W,-.239),(x,-W+.62,-.11),.151,.159,.009)
                    _rivet(f,(x,-W-.015,-.252),(0,-1,0),.018)
    ridge(f,3.2,H,distant=distant)
    for s in (-1,1):f.socket('seam',s*1.6,0,H)


def register(lib,*,distant='clay'):
    for d in (1,2,3):
        lib['Pan'+str(d)]=lambda f,d=d:pan(f,d,distant=distant)


def _weatherbed(f,width,slope,top,bed,thickness):
    """A folded lower course, returning into the covered roof bed.
    Keep the upper sheet continuous over the porch. Tuck the lower
    board's back inside it, so neither return exposes a coplanar face.
    """
    from math import ceil
    length=min(.84,slope*.46)
    start=length-.049
    def half(y):return .5*(width+(top-width)*(y/slope))
    overlap=.011
    outline=[(-half(start)-overlap,start),(half(start)+overlap,start),(top/2,slope)]
    if top:outline.append((-top/2,slope))
    f.loft('smoked',[[(x,y,z) for x,y in outline] for z in (bed-thickness,bed)])
    cuts=max(3,ceil(width/.53))
    rings=[]
    for j in range(cuts+1):
        t=2*j/cuts-1.
        x=t*width*.5
        tooth=.009+.0024*sin(x*7.18)+.0012*sin(x*18.84)
        bow=.0028+.0022*cos(x*6.1)+.0015*sin(x*25.49)
        root=bed-thickness
        section=[(0.,root+tooth),(tooth,root),
                 (length*.39,root-bow),(length,root+.009),
                 (length,bed-.009),(0.,bed)]
        rings.append([(t*half(y),y,z) for y,z in section])
    # The two mitres change length along X. Develop the section only
    # in the YZ plane so the tile scale stays constant across the soffit.
    strips=f.faces['smoked']
    base=len(strips)
    f.loft('smoked',rings,wrap=False)
    a=np.asarray(rings)
    steps=np.linalg.norm((a-np.roll(a,1,axis=1))[:,:,1:],axis=2)
    walk=np.cumsum(steps,axis=1)-steps[:,:1]
    prev=np.roll(walk,1,axis=1)
    walk[:,0]=prev[:,0]+steps[:,0]
    uv=np.stack([prev[:-1],walk[:-1],walk[1:],prev[1:]],axis=2)
    # Fabric.loft emits both caps, then the side quads in ring order.
    for i,row in enumerate(uv.reshape(-1,4)):
        _,local,_=strips[base+2+i]
        local[:,1]=local[:,0]
        local[:,0]=row
        local[:,2]=0.


def sheet(f,width,slope,*,top=None,bed=.031,thickness=.166,m='clay',return_second=False,projecting=False):
    """A weather barrier and courses for a single pitched, shed or hip face."""
    top=width if top is None else top
    if not 0<=top<=width or thickness<=0 or min(width,slope)<=0:
        raise ValueError('Invalid face or sheathing dimensions')
    # On pitched hip planes the lower skin is seen between the wall
    # and fascia. Keep the long cuts under cover on the inboard section.
    if (not f.lod and not f.lean and getattr(f,'profile','source')=='game' and top<width
            and width>=1.6 and slope>=1.45 and thickness>=.08):
        _weatherbed(f,width,slope,top,bed,thickness)
    else:
        outline=[(-width/2,0),(width/2,0),(top/2,slope)]
        if top: outline.append((-top/2,slope))
        far=distant_map(f,m)
        f.loft(far if f.lod else 'smoked',
               [[(x,y,z) for x,y in outline] for z in (bed-thickness,bed)])
        if f.lod and far=='fired':_far_pans(f,slope,width=width,top=top,bed=bed,projecting=projecting)
    tiles(f,width,slope,bed=bed,top=top,dark=m=='umber',return_second=return_second,projecting=projecting)


def seam(f,p,q,*,projecting=False):
    """Flared caps over a rising hip. p is the eave end of the joint."""
    a=np.asarray(p,dtype=float)
    axis=np.asarray(q)-a
    length=np.linalg.norm(axis)
    horizontal=hypot(*axis[:2])
    if horizontal<=1.e-6:raise ValueError('A hip needs a horizontal span')
    y=axis/length
    x=np.array([axis[1],-axis[0],0])/horizontal
    z=np.cross(x,y)
    with f.at(*a,axes=np.stack([x,y,z],axis=1)):
        if projecting and f.lod:
            # The crest straddles both weather beds. A round pole
            # leaves a sightline below the caps at a glancing angle.
            # Carry both legs down from the shoulder to the roof.
            # Keep the hollow mouth where the two eaves meet.
            # Overlap the batten above it without shifting timber UVs.
            from random import Random
            lead=min(.398,length*.45)
            mat=distant_map(f,'clay')
            _roll(f,0,-.033,lead+.02,-.049,.184,mat,starter=True,
                  crest=True,divisions=6,stream=Random(str((p,q))))
            rings=[]
            n=max(1,round((length-lead)/1.2))
            pitch=(length-lead)/n
            for i in range(n):
                tail=length+.02 if i==n-1 else lead+(i+1)*pitch-.053
                for v,r in ((lead+i*pitch-.033,.184),(tail,.157)):
                    rings.append([(-r,v,-.17),(-r,v,-.049),
                                  (-.707*r,v,.707*r-.049),(0,v,r-.049),
                                  (.707*r,v,.707*r-.049),(r,v,-.049),(r,v,-.17)])
            f.loft(mat,rings)
        else:
            _crest(f,length)


def hip(f,w,d,z,h,ridge,m='clay',*,lined=False,return_second=False,projecting=False):
    """Four adjoining faces. kit.hip argument order and framing dimensions."""
    # Second-row barrels can show their insides over the starter course
    # on a steep roof viewed from under a projecting eave.
    if min(w,d,h)<=0 or not 0<=ridge<w or m not in ('clay','umber'):
        raise ValueError('A hipped tile roof needs a ridge shorter than its long side')
    # Limit the returned starter and rafter cut to opted-in game roofs.
    projecting=projecting and f.profile=='game'
    for j in range(4):
        with f.at(z=z,a=j*pi/2):
            width,depth=(w,d) if j%2==0 else (d,w)
            end=ridge if j%2==0 else 0.
            inset=0. if j%2==0 else ridge/2
            run=depth/2-inset
            L=hypot(run,h)
            with f.at(0,-depth/2,0,axes=np.array([[1,0,0],[0,run/L,-h/L],[0,h/L,run/L]])):
                sheet(f,width,L,top=end,bed=0.,thickness=.142,m=m,return_second=return_second,projecting=projecting)
                # A lined roof is the ceiling of a room that has its own solids.
                if not lined:bearing(f,width,L,end)
                if lined and not f.lod:
                    from loftboards import lining
                    lining(f,width,L,end,h,.142,j)
            f.beam('oak',(-width/2,-depth/2,-.17),(width/2,-depth/2,-.17),.22,.18,.016,exposed=True)
            seam(f,(-width/2,-depth/2,.062),(-end/2,-inset,h+.062),projecting=projecting)
            if not f.lod or projecting:
                if f.lod:state=f.r.getstate()
                for i in range(int(width/.53)):
                    x=-width/2+.26+i*.53
                    (partial(rafter,f) if f.lean else f.beam)('cedar',(x,-depth/2,-.219),(x,-depth/2+.74,-.081),.106,.124,.009)
                if f.lod:f.r.setstate(state)
    if ridge:seam(f,(-ridge/2,0,z+h+.068),(ridge/2,0,z+h+.068),projecting=projecting)


def flashing(f,p,q,out,*,rise=.135,drop=.119,gauge=.472,m='iron'):
    """Lapped folded soakers at any straight roof-to-wall cut.

    p and q follow the wall at the finished *tile crown*, lower end first.
    out is the full apron vector laid on the roof, e.g. (0,-.30,-.24).
    Allow 160–220 mm beyond a cheek, 280–340 mm downhill beyond a sill.
    The foot tucks down into the pans. Keep the root 10–20 mm inside the
    wall and the hem 35 mm clear of the fascia. Leave 45 mm end cover.
    """
    a=np.array(p,float)
    axis=np.array(q,float)-a
    L=np.linalg.norm(axis)
    b=np.array(out,float)
    width=hypot(*b[:2])
    sense=axis[0]*b[1]-axis[1]*b[0]
    if abs(sense)<1.e-5 or min(width,rise,drop,gauge)<.025:
        raise ValueError('Flashing needs a positive return across the wall')
    if f.lod:return
    n=max(1,round(L/gauge))
    # Retain the raised crease, pan apron, folded hem and end laps.
    for i in range(n):
        start=i*L/n-(.046 if i else 0)
        end=(i+1)*L/n
        phase=(f.r.random(),f.r.random())
        profile=[(-.011,rise),(.022,rise),(.022,.036),(.053,.012),
                 (width-.014,.006),(width,-.012),(width,-drop),
                 (width-.018,-drop-.004)]
        ends=[]
        for j,t in enumerate([start,end]):
            pts=[a+axis*(t/L)+b*(x/width)+np.array([0,0,z+.013*(1-j)])
                 for x,z in profile]
            ends.append(pts)
        left,right=ends
        for k in range(len(profile)-1):
            poly=[left[k],left[k+1],right[k+1],right[k]]
            f.face(m,poly if sense<0 else poly[::-1],phase)
        # Pin the tucked return to the wall above the water path.
        pin=a+axis*((start+.27*(end-start))/L)+b*(.022/width)+[0,0,rise*.71+.009]
        _rivet(f,pin,[b[0],b[1],0],.011)
        # Standing seam on the overlapped sheet, folded under at the eave.
        for k in (1,2,3,4,5):
            x,y=left[k],left[k+1]
            shift=np.array([0,0,-.027])-axis*.009/L
            poly=[x,x+shift,y+shift,y]
            f.face(m,poly if sense<0 else poly[::-1],phase)
        # A greater drop closes the exposed end cheeks against the pans.
        for edge,sign in ((left,-1),(right,1)):
            if (sign<0 and i) or (sign>0 and i<n-1):
                continue
            for k in (3,4):
                x,y=edge[k],edge[k+1]
                v=np.array([0,0,-drop])
                poly=[x,x+v,y+v,y]
                f.face(m,poly if sign*sense>0 else poly[::-1],phase)


variants={}
def fitted(key):
    """Recover the exact flashing from a placement, even in a new process."""
    import re
    hit=re.fullmatch(r'Soaker(Pan|Pitch|End|Hip)([1-9][0-9]?)_([0-9]+)_([0-9]+)',key)
    if not hit:raise ValueError('invalid dormer fitting '+key)
    kind,d,step,phase=hit.groups()
    size=int(d)
    pitch=int(step)*.0001
    station=int(phase)*.0001-.2
    if size>40 or not .26<pitch<.36 or abs(station)>pitch/2+.0001:raise ValueError('invalid tile station')
    g=_grade(size,kind.lower())[0]
    return lambda f:_apron(f,g,.432 if size==1 else .681,.272 if size==1 else .339,pitch,station)


def _apron(f,g,w,lip,pitch,station):
    """Dress iron over each starter roll. station locates a roll from centre."""
    width=w+.082
    front=-.044-lip
    scale=hypot(1,g)
    if f.lod:
        with f.at(0,front,.055+front*g,axes=np.array([[1,0,0],[0,1/scale,-g/scale],[0,g/scale,1/scale]])):
            f.box('iron',0,lip*scale/2,.026,2*width,lip*scale,.055)
        return
    # The standing locks sit between barrels. Cut the iron at a full roll,
    # dress down into the flat, then turn 12 mm back under the leading lip.
    n=round(width/pitch)+2
    centres=[station+j*pitch for j in range(-n,n+1)]
    breaks=[x+t for x in centres for t in
            (-.113,-.097,-.089,-.077,-.055,-.029,0,.029,.055,.077,.089,.097,.113)]
    def height(x):
        r=min(abs(c-x) for c in centres)/.097
        return .036+.077*max(0,1-r*r)**.61
    cuts=[-width]+[x+pitch/2 for x in centres if abs(x+pitch/2)<width-.209]+[width]
    for i,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
        phase=(f.r.random(),f.r.random())
        def line(x):
            h=height(x)
            welt=.007*max(0,1-abs(x-lo)/.016) if i else 0.
            # The fold is made on top of the sheet, clear of the tile crown.
            def vertex(y,t):
                return (x,y,.055+g*y+scale*t+welt)
            return [vertex(-.036,.168),vertex(-.066,.171),vertex(-.066,.133),
                    vertex(-.094,.118),vertex(front+.147,.114),
                    vertex(front+.058,.04+.65*h),vertex(front+.014,h+.007),
                    vertex(front,h),vertex(front+.001,h-.009),vertex(front+.014,h-.009)]
        span=[lo]+sorted([x for x in breaks if lo+.003<x<hi-.003]+([lo+.016] if i else []))+[hi]
        columns=list(map(line,span))
        for j in range(len(columns[0])-1):
            # Preserve stations through the flat too. T-junctions here
            # would open a pinhole after the common relief pass.
            for left,right in zip(columns,columns[1:]):
                a,b,c,d=left[j],left[j+1],right[j+1],right[j]
                f.face('iron',[a,b,c,d],phase)
        # Close the two exposed ends and the standing locks between sheets.
        for edge,side in [(columns[0],-1),(columns[-1],1)]:
            if side==1 and hi!=width:continue
            if side<0 and i:
                # Mate to the actual edge of the adjoining panel.
                feet=[(x,y,z-.007) for x,y,z in edge]
                indices=range(1,7)
            else:
                feet=[(x,y,.055+g*y+scale*(height(x)-.012)) for x,y,z in edge]
                indices=range(3,7)
            for j in indices:
                face=[edge[j],feet[j],feet[j+1],edge[j+1]]
                f.face('iron',face if side<0 else face[::-1],phase)
        _rivet(f,((lo+hi)*.5,-.066,.055-.066*g+.152*scale),(0,-1,0),.011)


def _grade(d,kind):
    """Slope, horizontal projection at the eave, upper face of the bed."""
    if kind=='pan':return (1.18*d+.68)/(1.6*d+.393),.393,.031
    if kind=='pitch':return (1.23*d+.62)/(1.6*d+.574),.574,.0315
    if kind=='hip':return 1.46*d/(1.6*d+.52),.52,0.
    if kind=='end':return 1.46*d/(1.6*d-.09),.52,0.
    raise ValueError('Expected pan, pitch, hip or end face')


def dormer_pose(A,x,d,levelZ,kind='pan',n=None,*,centre=0):
    """Use with compose, domestic and palace, in the host building frame."""
    if n is None:n=d
    if kind=='hip' and n<d:kind='end'
    size=min(n,d) if kind=='end' else d
    g,edge,bed=_grade(size,kind)
    inset=.514 if size==1 else .710
    z=inset*g+bed*hypot(1,g)-.055
    width=3.2*n+dict(pan=0.,hip=1.04,end=1.04,pitch=.988)[kind]
    pitch=3.2/round(3.2/.312) if kind=='pan' else width/round(width/.312)
    # Preserve the station of every roll under a cut, even across a bay seam.
    step=round(pitch*10000)
    station=(-(x+width/2))%pitch
    phase=(round(station*10000)%step)-round(step/2)+2000
    key='Soaker'+kind.title()+str(size)+'_'+str(step)+'_'+str(phase)
    variants[key]=fitted(key)
    y=centre-1.6*d-edge+inset
    A('Dormer'+kind.title()+str(size),x,y,levelZ+z)
    A(key,x,y,levelZ+z)


def register_dormers(lib,max_depth=3):
    lib['Dormer']=dormer
    for kind in ('pan','pitch','hip','end'):
        for d in range(1,max_depth+1):
            lib['Dormer'+kind.title()+str(d)]=lambda f,k=kind,d=d:dormer(f,d,k)


def dormer(f,d=2,kind='pan'):
    """Unscaled lunettes. Match the cheek and rear valley to the host grade."""
    g=_grade(d,kind)[0]
    low=d==1
    # The one-deep roof needs a lower, single-light opening under its ridge.
    w,eave,peak=(.432,.738,1.028) if low else (.681,1.405,2.057)
    y0=-.043
    rear=(peak+.158-.055)/g
    apron=.055+.108*hypot(g,1)
    light=.277 if low else .474
    sill=.263 if low else .293
    lintel=eave-.084
    glazing=(lintel+sill)*.5
    height=lintel-sill
    f.box('plaster',0,(rear+y0)*.5,eave*.5,2*w,rear-y0,eave+.074,.014)
    f.box('quarry',0,-.072,glazing,2*light-.022,.112,height)
    for x in ((-light,light) if low else (-light,0,light)):
        f.box('cedar',x,-.134,glazing,.084,.138,height+.046,.006)
    for z in ((sill,lintel) if low else (sill,glazing,lintel)):
        f.box('oak',0,-.144,z,2*light+.193,.197,.093,.009)
    # The narrow cheek fills the triangular portion between plaster and ridge.
    f.slab('patina',[(-w,eave-.019),(w,eave-.019),(0,peak-.014)],
           (rear+y0)*.5-.009,rear-y0+.018)
    yend=min((eave-.108-apron)/g,rear)
    ybase=-.044
    for s in (-1,1):
        flashing(f,(s*(w-.009),ybase,apron+g*ybase),
                 (s*(w-.009),yend,apron+g*yend),(s*.176,0,0))

    # Each small roof projects over the cheeks and meets the host above
    # the window, covering the cut end of the cheek flashing.
    run=w+.16
    rise=peak-eave
    L=hypot(run,rise)
    front=-.362
    for j in (-1,1):
        with f.at(a=j*pi/2):
            with f.at(j*(front+rear)*.5,-run,eave,
                      axes=np.array([[1,0,0],[0,run/L,-rise/L],[0,rise/L,run/L]])):
                sheet(f,rear-front,L,bed=.041,thickness=.126)
            f.beam('oak',(j*front,-run,eave-.031),(j*front,0,peak-.033),.133,.141,.011)
            f.beam('cedar',(j*front,-run+.061,eave-.077),
                   (j*rear,-run+.061,eave-.077),.121,.159,.008)
    seam(f,(0,front-.058,peak+.027),(0,rear,peak+.027))

def cover_between(f,mouth,tail,r,mat,*,starter=False,run=0):
    """One radial tile on a sloped or fanning roof between arbitrary stations."""
    y=np.subtract(tail,mouth)
    length=np.linalg.norm(y)
    if not .035<=r<=.15 or length<.15:raise ValueError('Unsuitable barrel tile')
    y=y/length
    x=np.cross(y,[0.,0.,1.])
    if np.linalg.norm(x)<.01:raise ValueError('An upright roll needs an explicit ridge')
    x=x/np.linalg.norm(x)
    z=np.cross(x,y)
    # One return material shared with the dark rows. Raising only the
    # exposed mouth resolution limits cost over the entire roof.
    n=18 if starter else 12 if run<.95 else 7
    with f.at(*(mouth-y*run),axes=np.column_stack((x,y,z))):
        _roll(f,0,run,run+length,0,r,mat,starter=starter,divisions=n)
