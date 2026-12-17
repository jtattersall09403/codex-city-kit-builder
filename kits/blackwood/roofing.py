"""Reusable lapped terra-cotta roofing, metres.

pan replaces blocks.pan. eaves replaces joinery.eaves on an existing bed
whose upper surface lies about 32 mm above local zero. For a single face
work with local X along the eave, Y upslope, Z out, then use tiles with
bed equal to the top Z of the sheathing. top is the width at the ridge,
zero for a triangular hip. Provide a ridge or hip roll over any cut ends.

A longitudinal taper tucks the head of one cover under the next. Only
the projecting first course bears an inner return. Broad buried backs
share the sheathing. Every piece uses its own kiln phase and developed
UV in metres. The site sampler handles edge wear on the exposed arrises.
"""
from math import pi, cos, sin, hypot
import numpy as np


def _roll(f, x, a, b, base, r, mat, *, starter=False, crest=False, lining="smoked", divisions=None):
    """Cover tile along +Y. Mouth at a, covered end at b."""
    # Keep crown and eave silhouette chord errors near 0.7 mm.
    # Near overlaps receive an intermediate gauge over the lower 950 mm.
    n=divisions or (18 if crest else 12 if starter else 10 if a<.95 else 5)
    thickness=.022 if crest else .016
    rng=f.r
    phase=(rng.random(),rng.random())
    # Confine impact wear to a single arris.
    chip=rng.randrange(1,n) if rng.random() < (.54 if starter or crest else .093) else -1
    lean=rng.uniform(-.005,.005)
    end=r-(.029 if crest else .019)
    front=[];head=[];bore=[];returning=[]
    for j in range(n+1):
        t=pi*j/n
        notch=(.031 if crest else .021) if j==chip else 0
        y=a+notch+lean*cos(t)+rng.uniform(-.002,.002)
        R=r-.33*notch
        front.append((x+R*cos(t),y,base+R*sin(t)))
        bore.append((x+(r-thickness)*cos(t),y+.004,base+(r-thickness)*sin(t)))
        head.append((x+end*cos(t),b,base+end*sin(t)))
        if starter:
            returning.append((x+(end-.004)*cos(t),min(b,y+.162),base+(end-.004)*sin(t)))
    for j in range(n):
        u,v=(n-j-1)*pi*r/n,(n-j)*pi*r/n
        p,q=front[j+1],front[j]
        f.face(mat,[p,q,head[j],head[j+1]],phase,[(u,p[1]-a),(v,q[1]-a),(v,b-a),(u,b-a)])
        f.face(mat,[q,p,bore[j+1],bore[j]],phase,[(v,thickness),(u,thickness),(u,0),(v,0)])
        if starter:
            f.face(lining,[bore[j],bore[j+1],returning[j+1],returning[j]],phase,
                   [(v,0),(u,0),(u,.16),(v,.16)])
    # At the eave the underside and both feet are visible from the street.
    if starter:
        for j in (0,n):
            quad=[front[j],bore[j],returning[j],head[j]]
            f.face(mat,quad if j==0 else quad[::-1],phase)

    if crest:
        # Deep feet close the hollow where a crest crosses pan valleys.
        for j in (0,n):
            u,v=front[j],head[j]
            pts=[u,(*u[:2],base-.124),(*v[:2],base-.124),v]
            f.face(mat,pts if not j else pts[::-1],phase)
        # The folded tail is visible at an unpaired hip termination.
        f.face(mat,head[::-1],phase)


def _flat(f,left,right,y,lb,rb,z,mat,starter):
    # Roll the lip over the head of the lower pan. The next cap shelters
    # the long joint. Keep the underside only where it passes the eave.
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
    if starter:
        p=(left,min(.061,lb),z-.003)
        q=(right,min(.061,rb),z-.003)
        f.face('smoked',[u,p,q,v],phase)
        for top,low,foot,k in ((a,u,p,0),(b,v,q,1)):
            stop=(foot[0],foot[1],z+.016)
            poly=[low,top,stop,foot]
            f.face(mat,poly if not k else poly[::-1],phase)


def tiles(f,width,slope,*,bed=.032,top=None,spacing=.312,course=.42,overhang=.063,dark=False):
    """Dress an existing roof plane. The hidden water barrier belongs to the host."""
    top=width if top is None else top
    if min(width,slope,spacing,course)<=0 or not 0<=top<=width:
        raise ValueError('Expected positive roof dimensions and a ridge within the eaves')
    if f.lod:return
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
            _flat(f,l,r,a,lb,rb,bed+.004,colour(.167),not i)
    for lane in range(count):
        x=(lane+.5)*pitch-width/2
        r=min(pitch*.31,.081)+rng.uniform(-.003,.003)
        end=stop(x)
        for i in range(rows):
            a=i*gauge-overhang+rng.uniform(-.021,.009)
            if a>end-.054:break
            b=min((i+1)*gauge+.015,end)
            _roll(f,x,a,b,bed+.008,r+rng.uniform(-.002,.002),
                  colour(.157 if i else .184),starter=not i)


def eaves(f,L,slope):
    """Drop-in for the rectangular shed and pitched roofs."""
    tiles(f,L,slope)


def _crest(f,length):
    if f.lod:
        f.beam('clay',(0,0,0),(0,length,0),.296,rounds=8)
        return
    n=max(1,round(length/.398))
    for i in range(n):
        a=length*i/n-.033+f.r.uniform(-.006,.006)
        _roll(f,0,a,(i+1)*length/n+.02,-.049,f.r.uniform(.181,.188),
              'smoked' if f.r.random()<.21 else 'fired',starter=i==0,crest=True)


def ridge(f,length,height):
    """Lay the terminal roll along X, centred at Y=0."""
    with f.at(-length*.5,0,height,-pi/2):
        _crest(f,length)


def _rivet(f,anchor,normal,r=.016):
    """Short peened fixing with an embedded shank, no hidden back cap."""
    z=np.array(normal,float)
    z/=np.linalg.norm(z)
    x=np.cross([0,0,1],z)
    x/=np.linalg.norm(x)
    with f.at(*anchor,axes=np.stack([x,np.cross(z,x),z],axis=1)):
        ring=[(r*cos(j*pi/3),r*sin(j*pi/3)) for j in range(6)]
        foot=[(x,y,-.025) for x,y in ring]
        crown=[(.9*x,.9*y,.006) for x,y in ring]
        f.loft('bronze',[foot,crown],cap=False)
        for j in range(6):f.face('bronze',[crown[j-1],crown[j],(0,0,.012)])


def pan(f,d):
    """Common 3.2 m roof unit. Unchanged parcel pitch, gable and seam datums."""
    if d not in (1,2,3):raise ValueError('Expected one to three bays of depth')
    H=1.18*d+.68
    W=1.6*d+.393
    L=hypot(H,W)
    for side in [0,pi]:
        with f.at(a=side):
            with f.at(0,-W,0,axes=np.array([[1,0,0],[0,W/L,-H/L],[0,H/L,W/L]])):
                # Butt boards extend past the seam to retain cover after relief.
                layer=[(-1.607,0),(1.607,0),(1.607,L+.025),(-1.607,L+.025)]
                f.loft('clay' if f.lod else 'smoked',
                       [[(x,y,z) for x,y in layer] for z in [-.135,.031]])
                tiles(f,3.2,L,bed=.031)
            f.beam('oak',(-1.6,-W+.037,-.103),(1.6,-W+.037,-.103),.218,.189,.007)
            if not f.lod:
                for j in range(6):
                    x=3.2*((j+.5)/6-.5)
                    f.beam('oak',(x,-W,-.239),(x,-W+.62,-.11),.151,.159,.009)
                    _rivet(f,(x,-W-.015,-.252),(0,-1,0),.018)
    ridge(f,3.2,H)
    for s in (-1,1):f.socket('seam',s*1.6,0,H)


def register(lib):
    for d in (1,2,3):
        lib['Pan'+str(d)]=lambda f,d=d:pan(f,d)


def sheet(f,width,slope,*,top=None,bed=.031,thickness=.166,m='clay'):
    """A weather barrier and courses for a single pitched, shed or hip face."""
    top=width if top is None else top
    if not 0<=top<=width or thickness<=0 or min(width,slope)<=0:
        raise ValueError('Invalid face or sheathing dimensions')
    outline=[(-width/2,0),(width/2,0),(top/2,slope)]
    if top: outline.append((-top/2,slope))
    f.loft(m if f.lod else 'smoked',
           [[(x,y,z) for x,y in outline] for z in (bed-thickness,bed)])
    tiles(f,width,slope,bed=bed,top=top,dark=m=='umber')


def seam(f,p,q):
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
        _crest(f,length)


def hip(f,w,d,z,h,ridge,m='clay'):
    """Four adjoining faces. kit.hip argument order and framing dimensions."""
    if min(w,d,h)<=0 or not 0<=ridge<w or m not in ('clay','umber'):
        raise ValueError('A hipped tile roof needs a ridge shorter than its long side')
    for j in range(4):
        with f.at(z=z,a=j*pi/2):
            width,depth=(w,d) if j%2==0 else (d,w)
            end=ridge if j%2==0 else 0.
            inset=0. if j%2==0 else ridge/2
            run=depth/2-inset
            L=hypot(run,h)
            with f.at(0,-depth/2,0,axes=np.array([[1,0,0],[0,run/L,-h/L],[0,h/L,run/L]])):
                sheet(f,width,L,top=end,bed=0.,thickness=.142,m=m)
            f.beam('oak',(-width/2,-depth/2,-.17),(width/2,-depth/2,-.17),.22,.18,.016)
            seam(f,(-width/2,-depth/2,.062),(-end/2,-inset,h+.062))
            if not f.lod:
                for i in range(int(width/.53)):
                    x=-width/2+.26+i*.53
                    f.beam('cedar',(x,-depth/2,-.219),(x,-depth/2+.74,-.081),.106,.124,.009)
    if ridge:seam(f,(-ridge/2,0,z+h+.068),(ridge/2,0,z+h+.068))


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
        _roll(f,0,run,run+length,0,r,mat,starter=starter,lining='umber',divisions=n)
