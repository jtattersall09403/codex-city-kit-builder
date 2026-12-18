"""A leaning Imperial signal tower and its dry approaches. Local front is -Y.

The shaft and lantern have settled bodily. The rebuilt stair treads stay
level with gravity and follow the changing centre of the cylinder. Coords in
metres. No functioning door iron survives and the landing has no city link.
"""
import settled_flags
from math import pi,tau,sin,cos,tan,ceil,atan2
import numpy as np
from breach import stone,rosette,spoil,seep

LEAN=pi/20
RISE=.164
N=44
TURN=tau/40
HEIGHT=N*RISE
TILT=np.array([[cos(LEAN),0,-sin(LEAN)],[0,1,0],[sin(LEAN),0,cos(LEAN)]])


def wedge(f,m,a,b,r,R,z,h,lip=.018,bond=False):
    """A radially cut ashlar with a true rake on each of the two beds."""
    def ring(d,k):
        u,v=a+d/R,b-d/R
        q=((u,r+d),(u,R-d),(v,R-d),(v,r+d))
        if bond:
            q=((u,r+d),(u,R-d-.038),(u+.039/R,R-d),(v-.039/R,R-d),
               (v,R-d-.038),(v,r+d))
        return [(s*cos(t),s*sin(t),k) for t,s in q]
    rings=[ring(0,z),ring(0,z+h)]
    if lip and not f.lod:
        rings=[ring(lip,z),ring(0,z+lip),ring(0,z+h-lip),ring(lip,z+h)]
    if not bond:
        f.loft(m,rings,(f.r.random(),f.r.random()))
        return
    f.face(m,rings[0][::-1])
    f.face(m,rings[-1])
    # A continuous cylindrical chart across all courses and return arrises.
    for low,high in zip(rings,rings[1:]):
        for j in range(len(low)):
            face=[low[j-1],low[j],high[j],high[j-1]]
            if j in (2,3,4):
                mid=(a+b)/2
                uv=[(4.11*(mid+((atan2(y,x)-mid+pi)%tau-pi)),z0) for x,y,z0 in face]
                f.face(m,face,uv=uv)
            else:
                f.face(m,face)


def opening(f,y,rise,spring,r,d,w,*,lost=(),side=0,head=None):
    """Bonded ring, optionally stopped at a surviving springer."""
    count=15 if r>1 else 9
    if f.lod:count=7 if r>1 else 5
    rng=f.r
    for i in range(count):
        if side and (i>=count//3 if side>0 else i<count-count//3):
            continue
        a,b=i*pi/count,(i+1)*pi/count
        key=i==count//2
        h=w*(1.21 if key else 1)
        front=.117 if key else rng.uniform(.021,.089) if i not in lost else .004
        def cut(mat,v0,v1,c,t,gap):
            outline=[((r+v)*cos(theta),spring+(rise+v)*sin(theta))
                     for v,theta in ((v0,a+gap),(v1,a+gap),(v1,b-gap),(v0,b-gap))]
            f.slab(mat,outline,c,t)
        cut('worn' if i%4 else 'patina',0,h,y,d+front*2,.002)
        if not f.lod and i not in lost:
            cut('patina' if key else 'worn',.021,w*.818,y-d/2-front,.113,.006)
            cut('patina',.047,.118,y-d/2-front-.043,.084,.002)
        if head:
            # The return reaches the arch and fills to the unbroken course.
            L=(r+w-.038)*cos(a);R=(r+w-.038)*cos(b)
            f.slab('worn',[(R,spring+(rise+w-.046)*sin(b)),
                               (L,spring+(rise+w-.046)*sin(a)),(L,head),(R,head)],
                   y+.072,d-.168)


def throat(f):
    """Two deep chain-bonded jambs return into the shaft."""
    y=-3.547
    for s in (-1,1):
        f.hit(s*1.528,y,.654,.613,1.166,3.439)
        if f.lod:
            f.box('wet',s*1.537,y,.661,.618,1.183,3.49)
        else:
            for i in range(8):
                z=-1.131+.443*i
                depth=1.173+f.r.uniform(-.077,.076)
                if s==1 and i in (4,5):depth-=.192
                m='splash' if i<3 else 'wet' if i!=6 else 'patina'
                stone(f,f.r,s*1.523,y+.084*(i in (4,5)),z,.651,depth,.491,m,.067)
                if i>1 and (s<0 or i<5):
                    f.box('wet',s*1.281,-4.088,z+.211,.157,.247,.443,.024)
            f.box('wet',s*1.474,y,2.385,.663,1.293,.186,.018)
            f.box('patina',s*1.421,y,2.311,.581,1.219,.136,.012)
        f.box('worn',s*1.633,y+.072,3.196,.42,.941,1.888)
    opening(f,y,1.365,2.342,1.214,1.107,.395,lost=(1,2,4,13),head=4.163)
    for i in range(4):
        f.box('worn',(i-1.5)*.877,y,4.351,.884,.952,.417,.023)
    f.hit(0,y,4.149,3.506,.984,.852)
    if not f.lod:
        for x,z in ((1.57,1.093),(-1.481,1.014),(-.886,3.743),(1.323,3.291)):
            rosette(f,f.r,x,-4.151,z,.177)
            spoil(f,f.r,x,-4.156,z,.367,.079)


def loop(f,z,t):
    # Arrowslit in a single 15-degree sector.
    y=-3.675
    r=.193
    for s in (-1,1):
        f.box('wet',s*.389,y,z+t*.5,.404,.944,t+.025)
        if not f.lod:
            for i in range(3):
                f.box('wet',s*.278,y-.403,z+(i+.5)*(t-.303)/3,
                      .166,.211,(t-.303)/3-.009,.013)
    f.arch('patina',0,y,z+t-.373,r,.145,1.064,7,.204)
    f.box('wet',0,y,z+t-.054,.39,.954,.161)
    f.box('patina',0,y,z-.012,.682,1.117,.146,.012)


def shaft(f):
    # Course boundaries relative to the displaced tower centre.
    heights=(-1.261,-.412,.238,.922,1.612,2.342,3.054,3.818,4.527,5.267,6.009,6.692,7.219)
    step=tau/24
    for j in range(24):
        a=j*step
        start=8 if j in (0,1,23) else 0
        slot=j in (3,5,7,9,11,13,15,17,19,21)
        with f.at(a=a):
            z=heights[start]
            if j==2:
                f.hit(0,-3.866,(7.211+z)*.5,.879,.469,7.211-z)
            else:
                f.hit(0,-3.73,(7.211+z)*.5,.984,.766,7.211-z)
            if slot:
                loop(f,heights[6],heights[9]-heights[6])
            if f.lod:
                for l,h in ([(z,heights[6]),(heights[9],7.219)] if slot else [(z,7.219)]):
                    f.box('oldstone',0,-3.671,(l+h)*.5,1.061,.875,h-l)
            if not start and not f.lod:
                if j not in (2,8,18):
                    stone(f,f.r,0,-4.047,.041,1.051,.838,.556,'splash',.25)
                if j%3:
                    rosette(f,f.r,.195,-4.198,.465,.347)
                    spoil(f,f.r,0,-4.281,.413,.764,.127)
                if j%2 and j not in (1,23):
                    # Rank weed in the wet foot of the wall, away from the entrance.
                    sedge(f,-.214+.09*(j%5),-4.492,-.171,.682)
                    sedge(f,.331-.07*(j%3),-4.611,-.203,.473)
        if not f.lod:
            for k in range(start,12):
                if slot and 6<=k<9:continue
                z=heights[k];h=heights[k+1]-z
                # Long courses alternate with headers, stopping at a reveal.
                def seam(q):
                    q%=24
                    if q in (2,23) or k in (6,7,8) and q in (3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22):
                        return 0
                    return .042*(-1 if k%2 else 1)+.041*sin(q*1.941+k*2.611)
                u=a-pi/2
                left,right=u-.5*step+seam(j),u+.5*step+seam(j+1)
                mat='wet' if k<3 else 'worn'
                wedge(f,mat,left-.000571,right+.000571,3.586 if j==2 else 3.254,
                      4.18-.012*k+f.r.uniform(-.026,.031),z-.002,h+.004,.042,bond=True)
        with f.at(a=a):
            if j not in (1,2,17,18):
                f.box('wet',0,-4.043,6.839,.319,.434,.653,.022)
                if not f.lod:
                    f.box('patina',0,-4.109,7.081,.458,.435,.221,.019)
            f.box('wet',0,-3.793,7.249,1.133,1.036,.282,.021)
            if not f.lod and j in (2,6,9,12,14,17,20,22,23):
                sedge(f,.152,-4.181,7.342,.591)
                spoil(f,f.r,.269,-4.153,7.357,.593,.091)
                for dx in (-.293,-.059,.211,.389):
                    seep(f,f.r,dx,-4.307,7.332,f.r.uniform(.645,2.131),-1)
    with f.at(x=.195):throat(f)


def lantern(f):
    """A ring of ten lookout bays, three reduced to parapet level."""
    full=(0,1,3,4,5,8)
    piers={j%10 for i in full for j in (i,i+1)}
    pitch=tau/10
    for j in range(10):
        with f.at(a=j*pitch):
            f.box('worn',0,-3.655,7.654,2.422,.746,.733,.021,True)
            f.box('patina',0,-3.635,7.961,2.489,.835,.193,.012)
            if j in full:
                opening(f,-3.549,.789,9.486,.797,.631,.24,lost=(2,4) if j%2 else (),head=10.538)
                for k in range(4):
                    stone(f,f.r,(k-1.5)*.523,-3.547,10.438,.56,.725,
                          .166+.143*(k==1)+.167*(j==5),'wet',.26)
            elif j in (2,9):
                opening(f,-3.549,.789,9.486,.797,.631,.24,side=1 if j==9 else -1)
            if j in (2,6,7,9) and not f.lod:
                sedge(f,.271,-3.424,8.002,.588)
                spoil(f,f.r,-.051,-3.643,8.021,.837,.102)
        with f.at(a=(j-.5)*pitch):
            h=9.517 if j in piers else 8.496
            f.hit(0,-3.736,(h+8)*.5,.685,.717,h-8)
            if f.lod:
                f.box('wet',0,-3.74,(h+8)*.5,.686,.722,h-8)
            else:
                n=4 if h>9 else 2
                for i in range(n):
                    z=7.93+(h-7.93)*i/n
                    f.box('worn',f.r.uniform(-.033,.031),-3.738,z+(h-7.93)/n/2,
                          f.r.uniform(.683,.735),.769,(h-7.93)/n+.006,.033)
            f.box('patina',0,-3.741,h-.058,.772,.809,.193,.014)
            if h>9:
                f.box('wet',0,-3.747,h+.039,.819,.854,.154,.016)
                if j in (0,2,4,6,9):
                    stone(f,f.r,0,-3.743,h+.051,.579,.73,.593,'wet',.267)


def stairs(f):
    """Level treads pinned into the inner skin of the tilted wall."""
    f.turn('flags',0,0,[(-.291,3.491),(.013,3.491)],28)
    f.hit(0,0,-.135,4.924,4.924,.282)
    for i in range(8):
        with f.at(a=i*pi/4):
            f.hit(0,-2.527,-.151,2.312,1.345,.32)
    for i in range(N):
        z=(i+1)*RISE
        a=(i-N+.5)*TURN
        with f.at(-z*tan(LEAN),0,0,a):
            z0=-.246 if i<13 else z-.33
            wedge(f,'wet',-.5*TURN-.003,.5*TURN+.003,1.053 if i>7 else 1.259,3.42,z0,z-z0,.011)
            f.hit(2.289 if i<8 else 2.191,0,(z0+z)*.5,2.052 if i<8 else 2.263,.398,z-z0)
            if not f.lod:
                wedge(f,settled_flags.single('flags'),-.5*TURN-.005,.5*TURN+.005,1.018 if i>7 else 1.247,3.342,z-.062,.071,.009)
            if i>=10:
                f.box('wet',1.073,0,z+.339,.205,.239,.778,.012,True)
                f.box('patina',1.059,0,z+.786,.267,.274,.129,.013)
    with f.at(-HEIGHT*tan(LEAN),0,HEIGHT):
        f.turn('flags',0,0,[(-.31,1.174),(.006,1.174)],16)
        f.hit(0,0,-.151,1.818,1.827,.309)
        for j in range(22):
            a=(j+.5)*TURN
            with f.at(a=a):
                wedge(f,'flags' if f.lod else settled_flags.single('flags'),-.5*TURN-.001,.5*TURN+.001,1.016,3.471,-.34,.349,.016)
                f.hit(2.183,0,-.16,2.249,.458,.328)
        # Low kerb on the down-stair side.
        with f.at(a=22*TURN):
            f.box('wet',2.302,0,.367,2.058,.238,.824,.017,True)
            f.box('patina',2.309,0,.811,2.097,.273,.149,.018)
        f.socket('boss',-.243,1.836,.017)
        f.socket('lookout',-2.147,.933,.017)


def drum(f):
    with f.at(axes=TILT):
        shaft(f)
        lantern(f)
    stairs(f)
    f.socket('mouth',0,-4.136,0)

def apron(f):
    # Broken returns are bonded to both cheeks of the portal.
    f.box('flags',0,-4.371,-.161,3.11,4.689,.321,.019,True)
    for s in (-1,1):
        with f.at(s*2.841,-4.726,0,-s*.864):
            heights=[.737,1.139,1.692,2.516,2.997,3.359] if s<0 else [1.986,2.119,1.732,1.086,.583,.484]
            for j,h in enumerate(heights):
                x=.56*(j-2.5)
                n=ceil((h+.19)/.421)
                pitch=(h+.19)/n
                for i in range(n):
                    z=-.19+i*pitch
                    if i+1==n:
                        stone(f,f.r,x,0,z,.618,.899,pitch,'worn')
                        if not f.lod:
                            stone(f,f.r,x,-.132,h-.135,.373,.42,.24,'wet',.27)
                    else:
                        f.box('wet' if i<2 else 'worn',x,0,z+pitch*.5,.573,
                              .846+f.r.uniform(-.057,.053),pitch+.018,.021)
                f.hit(.56*(j-2.5),0,h*.456,.571,.793,h)
                if not f.lod and j!=1:
                    stone(f,f.r,.557*(j-2.5),-.363,-.139,.601,.42,.564,'splash')
                    sedge(f,.553*(j-2.5),-.451,.221,.617)
        if not f.lod:
            for i in range(8):
                w=f.r.uniform(.25,.695)
                stone(f,f.r,s*(1.438+f.r.uniform(.142,1.273)),-6+f.r.uniform(-.329,.737),
                      -.229,w,w*f.r.uniform(.58,1.2),w*.59,'wet')
            for i in range(5):
                stone(f,f.r,s*1.442,-6.08+.672*i,-.198,.53,.712,.281,'patina',.183)
            for i in range(14):
                stone(f,f.r,s*(1.13+f.r.uniform(.243,2.232)),-6.142+f.r.uniform(-.782,.981),
                      -.175,.244,.313,.139,'splash',.31)


def register_parts(lib):
    lib.update(WatchDrum=drum,WatchApron=apron,DeltaGrade=grade,DeltaSeat=seat,
               DeltaPier=jetty,DeltaTip=lambda f:jetty(f,True),DeltaWreck=wreck,DeltaCellar=cache_seat)


RUN=6.30
DROP=3.006
PITCH=3.64
START=10.62
LANDING=2.48
HIDE=23.
DEPTH=1.58


def article(A,shore=True,cache=True,start=START,bays=2,distance=HIDE,depth=DEPTH,wreck=False):
    """Seat the drum at dry ground Z. Survey landing west, cache east.

    Rotate the complete group to face the bank. The first stair crests
    flank the tower at +/-start. Landing is 6.012 m below the sill.
    Terrain and optional interior are authored separately at each site.
    """
    if type(shore)!=bool or type(cache)!=bool:
        raise ValueError('shore and cache must be booleans')
    if (shore or cache) and (not isinstance(start,(float,int)) or not 8<=start<=32):
        raise ValueError('set the crest 8 to 32 metres from the tower')
    A('WatchDrum')
    A('WatchApron')
    if shore:bank(A,start,bays,wreck)
    if cache:hide(A,distance,depth,start)


def world_routes(layout):
    from fabric import frame
    for key,x,y,z,a,group,u,v,w in layout:
        if key!='WatchDrum':continue
        transform=frame(a)@np.diag([u,v,w])
        origin=np.array([x,y,z])
        parts={}
        for row in layout:
            if row[5]!=group:continue
            pos=np.linalg.solve(transform,np.subtract(row[1:4],origin))
            parts.setdefault(row[0],[]).append(pos)
        if 'WatchApron' not in parts:continue
        shore='DeltaTip' in parts
        cache='DeltaCellar' in parts
        start=min((abs(p[0]) for p in parts.get('DeltaGrade',[]) if abs(p[2])<.001),default=START)
        bays=1+len(parts.get('DeltaPier',[]))
        distance,_,dz=parts['DeltaCellar'][0] if cache else (HIDE,0,-DEPTH)
        for name,points in routes(shore,cache,start,bays,distance,-dz).items():
            yield group+' '+name,[(transform@p+origin).tolist() for p in points]


def routes(shore=True,cache=True,start=START,bays=2,distance=HIDE,depth=DEPTH):
    """Local test paths through spiral, trestles and the dry cache approach.

    The last four bank points interpolate the surveyed Watch contour.
    Test against the receiving site before relying on terrain support.
    """
    foot=start+2*RUN+LANDING
    line=[(0,-6,0),(0,-2.171,0)]
    for i in range(N+1):
        z=i*RISE
        angle=(i-N)*TURN
        line.append((-z*tan(LEAN)+2.119*cos(angle),2.119*sin(angle),z))
    x=-HEIGHT*tan(LEAN)
    line.extend([(x+1.915,1.174,HEIGHT),(x-.243,1.836,HEIGHT),(x-2.147,.933,HEIGHT)])
    paths={'lantern':line}
    if shore:
        paths['landing']=[(0,-6,0),(0,-7.43,-.128),(-5.631,-7.43,-.128),
                          (-7.421,-4.301,-.128),(-7.525,0,-.128),(-min(8.445,start-.213),0,0),
                          (-start,0,0),(-start-RUN,0,-DROP),(-foot+RUN,0,-DROP),
                          (-foot,0,-2*DROP),(-foot-bays*PITCH+.754,0,-2*DROP)]
    if cache:
        paths['cache']=[(0,-6,0),(0,-7.43,-.128),(5.163,-7.43,-.128),
                        (7.433,-5.337,-.128),(min(8.653,start-.142),-5.337,0),
                        (start,-5.337,0),(start+RUN,-5.337,-DROP)]
        gap=distance-.86-start-RUN
        for x,y,z in [(17.633,-5.303,-3.111),(19.46,-3.617,-2.467),
                      (21.361,-2.413,-1.801),(22.14,-2.117,-1.801)]:
            t=(x-START-RUN)/(HIDE-.86-START-RUN)
            paths['cache'].append((start+RUN+gap*t,y,z+t*(DEPTH-depth)))
        paths['cache'].append((distance-.86,-1.334,-depth))
    return paths

def sedge(f,x,y,z,size):
    """Bent river sedge growing from a common tuft."""
    if f.lod:return
    for i in range(13):
        a=tau*i/13+f.r.uniform(-.19,.19)
        d=size*f.r.uniform(.17,.69)
        h=size*f.r.uniform(.48,1.24)
        w=size*f.r.uniform(.019,.048)
        def p(u,v,b):
            return (x+d*u*cos(a)-w*b*sin(a),y+d*u*sin(a)+w*b*cos(a),z+h*v)
        rows=[[p(0,0,-1),p(0,0,1)],[p(.28,.78,-.786),p(.28,.78,.786)]]
        tip=p(1,f.r.uniform(.63,1.19),.53)
        for face in ([*rows[0],*rows[1][::-1]],[*rows[1],tip]):
            f.face('moss',face)
            f.face('moss',face[::-1])


def grade(f):
    """An eighteen-riser stone bank flight descending +X. Repeat between seats."""
    pitch=RUN/18
    rise=DROP/18
    for i in range(18):
        x=(i+.5)*pitch
        z=-(i+1)*rise
        f.box('worn',x,0,z-.884,pitch+.008,2.741,1.766,0,True)
        if f.lod:continue
        f.box('wet' if i%6==5 else 'worn',x-.011,0,z-.083,
              pitch+.012,2.85,.208,.017)
        for s in (-1,1):
            if (i+s)%6!=2:
                stone(f,f.r,x,1.402*s,z-.209,pitch+.018,.461,f.r.uniform(.195,.414),'wet')
    for s in (-1,1):
        for j in (0,4,9,14,17):
            x=(j+.5)*pitch
            z=-(j+1)*rise
            f.box('splash',x,s*1.537,z-1.041,.459,.458,2.802,.017,True)
            stone(f,f.r,x,s*1.537,z+.286,.538,.567,.194,'worn')
            if not f.lod and (s+j)%3:
                sedge(f,x-.217,s*1.439,z+.042,.463)
            if not f.lod:
                stone(f,f.r,x,s*1.773,z-1.694,.862,.631,1.638,'splash',.21)
                sedge(f,x,s*1.716,z-.25,.754)


def seat(f):
    f.box('splash',-LANDING/2,0,-.774,LANDING+.043,2.832,1.382,0,True)
    for i in range(4):
        x=-(i+.5)*LANDING/4
        f.box('worn',x,0,-.078,LANDING/4+.003,2.794,.175,.02,True)
        for s in (-1,1):
            stone(f,f.r,x,1.41*s,-.216,.643,.415,.348,'wet')
    f.socket('footing',0,0,0)


def pile(f,x,y,skew,h):
    """An old mooring driven out of square, its top bruised by the ram."""
    n=6 if f.lod else 9
    def section(z,r,loss=False):
        return [(x+skew*z+r*cos(i*tau/n),y+.037*z+r*sin(i*tau/n),
                 z+(f.r.uniform(-.055,.058) if loss else 0)) for i in range(n)]
    rings=[section(-5.43,.191),section(-.12,.189),section(h,.181,True)]
    f.loft('drift',rings)
    f.hit(x,y,(h-3.2)/2,.314,.332,3.2+h)
    if f.lod:return
    if h>.358:
        for i in range(3):
            z=.086+.039*i
            f.loft('cord',[section(z-.021,.19),section(z,.217),section(z+.021,.199)])
    for j in range(2):
        a=j*pi
        seep(f,f.r,x-.033,y+.168*cos(a),-.191,.808,1 if j==0 else -1)


def jetty(f,tip=False):
    """One pile trestle with cross bracing. Keep the worn centre passable."""
    dx=PITCH/14
    if not f.lod:
        for t in (-.52,0,.52):
            f.box('drift',PITCH*.5,t,-.207,PITCH+.045,.172,.175,.009)
    for s in (-1,1):
        y=s*1.312
        pile(f,.123,y,.045*s,.303 if s<0 else .719)
        if tip:
            pile(f,PITCH-.083,y,-.119*s,.941 if s<0 else .522)
        f.box('drift',PITCH/2,s*1.091,-.221,PITCH+.19,.221,.291,.013)
        for j in (-1,1):
            f.beam('drift',(.088,y+j*.115,-.817-j*.562),
                   (PITCH+.061-(.137 if tip else 0),y+j*.115,-.817+j*.562),.146,.143)
    for i in range(14):
        p=(i+.5)*dx
        h=f.r.uniform(-.021,.022)
        if f.lod:continue
        start=-1.25-f.r.uniform(-.065,.113)
        end=1.25+f.r.uniform(-.065,.122)
        if i in (4,10):end-=.15
        if i in (6,7):start+=.224
        # A split outer arris, retaining the two bearing lines below each board.
        outline=[(p-dx*.48,start),(p+dx*.23,start-.051),(p+dx*.47,start+.113),
                 (p+dx*.47,end),(p-dx*.41,end+.044)]
        f.loft('drift',[[(*pt,h-.139) for pt in outline],[(*pt,h) for pt in outline]])
    if f.lod:f.box('drift',PITCH*.5,0,-.078,PITCH,2.527,.156)
    f.hit(PITCH*.5,0,-.071,PITCH+.007,2.428,.139)
    f.socket('in',0,0,0)
    f.socket('out',PITCH,0,0)
    if tip:
        # Reserved for separate objects. Two loads clear of the 0.914 m worn centre,
        # and a line to the standing downstream pile for one small hull below.
        f.socket('stow.1',1.164,-.861,0)
        f.socket('stow.2',2.548,.842,0)
        f.socket('mooring',PITCH-.083,1.312,.522)


def wreck(f):
    """The lost outer bays beyond a tip. No deck and no route. Piles only collide."""
    # Two pairs at the old pitch, snapped or racked over by the current.
    for x,y,skew,h in ((PITCH-.118,-1.312,.071,-.611),(PITCH-.064,1.312,-.158,.384),
                       (2*PITCH+.212,-1.312,.196,.142),(2*PITCH-.173,1.312,.049,-.873)):
        pile(f,x,y,skew,h)
    # One stringer still hangs from the tip and trails into the channel.
    f.beam('drift',(-.031,1.091,-.221),(PITCH-.412,1.176,-1.262),.221,.291,.013)
    f.hit(PITCH*.25,1.12,-.49,PITCH*.5,.26,.62)
    if f.lod:return
    f.beam('drift',(PITCH-.118,-1.197,-.941),(PITCH+1.493,-1.197,-1.356),.146,.143)
    for x,z,a in ((.371,-.186,.13),(.652,-.268,-.21),(1.268,-.449,.34)):
        # Last boards cling to the fallen stringer at their own angles.
        with f.at(x,.931,z,a):
            f.box('drift',0,0,0,.243,.862+.171*sin(7*x),.118,.012)
    for x,y in ((PITCH-.118,-1.312),(PITCH-.064,1.312),(2*PITCH+.212,-1.312),(2*PITCH-.173,1.312)):
        for j in range(3):
            a=j*tau/3+x
            seep(f,f.r,x-.26+.19*cos(a),y+.2*sin(a),-.93,f.r.uniform(.31,.66),1 if sin(a)>0 else -1)


def cache_seat(f):
    """Independent flush bearing around a working 2.326 × 1.95 m trap."""
    # Masonry stops at the clear 2.016 × 1.656 m ladder shaft.
    for s in (-1,1):
        f.box('splash',s*1.334,0,-.543,.652,3.29,.879,.017,True)
        f.box('splash',0,s*1.2365,-.543,2.016,.817,.879,.017,True)
        f.box('worn',s*1.382,0,-.128,.558,3.242,.235,.018,True)
        f.box('wet',0,s*1.282,-.124,2.245,.682,.237,.018,True)
    for i in range(7):
        x=(i-3)*.459
        z=.62+.34*sin(i*1.943)
        stone(f,f.r,x,1.545,-.198,.521,.611,z,'splash')
        if i%3:
            stone(f,f.r,x,1.615,z-.396,.464,.479,.401,'wet')
        sedge(f,x,1.663,z-.368,.634)
        if not f.lod:
            for s in (-1,1):
                stone(f,f.r,s*1.726,x,-.477,.569,.541,.616,'splash')
                sedge(f,s*1.758,x,-.071,.479)
    f.socket('trap',0,0,0)
    f.socket('approach',-.86,-1.334,0)


def bank(A,start=START,bays=2,wreck=False):
    """The top socket lies at the edge of the first descent, landing faces -X.

    wreck adds the ruined outer bays beyond the tip for a pier that once ran further.
    """
    if not isinstance(start,(float,int)) or not 8<=start<=32:
        raise ValueError('set the crest 8 to 32 metres from the tower')
    if type(bays)!=int or not 1<=bays<=8:
        raise ValueError('a landing needs 1 to 8 trestles')
    A('DeltaSeat',-start,0,0,pi)
    A('DeltaGrade',-start,0,0,pi)
    A('DeltaSeat',-start-RUN-LANDING,0,-DROP,pi)
    A('DeltaGrade',-start-RUN-LANDING,0,-DROP,pi)
    for j in range(bays):
        A('DeltaTip' if j+1==bays else 'DeltaPier',-start-2*RUN-LANDING-j*PITCH,0,-2*DROP,pi)
    if wreck:A('DeltaWreck',-start-2*RUN-LANDING-bays*PITCH,0,-2*DROP,pi)


def hide(A,distance=HIDE,depth=DEPTH,start=START):
    if not 0<=depth<=2.75 or not start+RUN+3.6<=distance<=40:
        raise ValueError('place the trap beyond the lower bank at a surveyed dry level')
    A('DeltaGrade',start,-5.337)
    A('DeltaSeat',start,-5.337)
    A('DeltaCellar',distance,0,-depth)
    A('Hatch',distance,0,-depth)
