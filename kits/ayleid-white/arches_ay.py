"""Domestic repairs and carving for a family occupying three spans of the road."""
import math
import numpy as np

import bays
import works_ay as W
from lite import craft, works, parts, cliff
from lite.mesh import Mesh, Face
from stock import FLOOD, BRICK, BRONZE, F, PANE, PLASTER, TILE, TRIM, WHITE, W as OAK, PAVE, slab, sweep, unit


def oak_leaf():
    """Travel leaves present their outer face to local +Y."""
    return Mesh().add(W.oak_leaf(),yaw=math.pi)


LX, LY, LH = 9.6, 2.75, 2.35                                # half the loft's length and width, and its walls


def loft():
    """Oak frame with ochre plaster and joist ends standing out over the road."""
    m, g = Mesh(), bays.rng("loft")
    ring = [(-LX, -LY), (LX, -LY), (LX, LY), (-LX, LY)]
    wins = {0: (2.4, 5.6, 9.6, 13.4, 16.8), 1: (), 2: (3.4, 7.4, 13.8), 3: (2.75,)}
    for i in range(4):
        a, b = ring[i], ring[(i+1) % 4]
        f = Face((*a, 0), (*b, 0), (*a, LH), (*b, LH))
        f.u0 = i*1.7
        holes = [parts.outline("rect", s, .85, .92, 1.05) for s in wins[i]]
        if i==1:
            holes.append(parts.outline("rect",LY,0.,1.24,2.25))
        parts.walled(m, f, PLASTER, holes, lay=parts.Lay(f, PLASTER, ground=False), sills=[(s-.46, s+.46, .85, .7) for s in wins[i]])
        O = lambda p, q, w=.17, h=.13, r="beam0": craft.member(m, p, q, w, h, OAK, r, up=f.out, col=g.uniform(.75, 1.), seed=int(g.integers(999)), arris=.012)
        for z in (.08, LH-.09):
            if i==1 and z<2.24:
                continue
            O(f.at(0, z, .03), f.at(f.L, z, .03), .22, .16)
        if i==1:
            for s in (LY-.71,LY+.71):
                O(f.at(s,0,.06),f.at(s,LH,.06),.18,.15)
            continue
        O(f.at(0, .74, .03), f.at(f.L, .74, .03), .13, .11, "beam1")
        n = round(f.L/1.62)
        for k in range(n+1):
            s = k*f.L/n
            if all(abs(s-q) > .62 for q in wins[i]):
                O(f.at(s, .16, .03), f.at(s, LH-.16, .03), .18, .14)
            if k < n and (k*7+i) % 3 == 0:
                O(f.at(s+.1, .16, .02), f.at(s+f.L/n-.1, .70, .02), .13, .09, "beam1")
        for s in wins[i]:
            q = [(s-.46, .85), (s+.46, .85), (s+.46, 1.90), (s-.46, 1.90)]
            m.quad(PANE, *[f.at(*p, -.10) for p in q], [(0, 0), (1, 0), (1, 1), (0, 1)], 1.)
            for k in range(4):
                bays.toward(m, PLASTER, [f.at(*q[k]), f.at(*q[(k+1) % 4]), f.at(*q[(k+1) % 4], -.10), f.at(*q[k], -.10)], f.at(s, 1.4, 2), .7)
            for x in (-.52, 0, .52):
                O(f.at(s+x, .80, .0 if x else -.05), f.at(s+x, 1.96, .0 if x else -.05), .11 if x else .06, .12 if x else .06, "edge")
            O(f.at(s-.62, .80, .05), f.at(s+.62, .80, .05), .10, .20, "edge")
    for x in np.arange(-LX+.3, LX, .98):                     # joists over the road's edge, with a brace under every third
        for q in (-1, 1):
            craft.member(m, (x, q*1.6, -.12), (x, q*(LY+.47), -.12), .17, .20, OAK, "beam0", col=g.uniform(.7, .95), arris=.012)
            # The outer joist ends project past even the stone cornice.
            m.solid((x,q*(LY+.235),-.12),(.17,.47,.20))
            if round((x+LX)/.98) % 3 == 1:
                craft.bent(m, [np.array((x, q*2.14, -1.15)), np.array((x, q*2.32, -.55)), np.array((x, q*(LY+.02), -.22))], .13, .14, OAK, "beam1", up=(1, 0, 0), arris=.01)
    m.quad(OAK.mat, (-LX, LY, -.02), (LX, LY, -.02), (LX, -LY, -.02), (-LX, -LY, -.02), [(0, 0), (9, 0), (9, .24), (0, .24)], .4)
    for side in (-1,1):
        m.solid((0,side*(LY-.1),LH/2),(2*LX,.2,LH))
        m.solid((LX-.1,side*(LY+.62)/2,LH/2),(.2,LY-.62,LH))
    m.solid((-LX+.1,0,LH/2),(.2,2*LY,LH))
    return m


# The first plane interpolates between the eave and the first roof band.
LOFT_RUN = LY+.55
FIRST_BAND = LOFT_RUN*.33


def _rise(d):
    return 1.02*d+.05*max(0, .7-d)


def roof():
    """Gables above the old road. Add edge() on either eave for broken courses."""
    m,g = Mesh(),bays.rng("roof")
    ring = [(-LX,-LY),(LX,-LY),(LX,LY),(-LX,LY)]
    parts.roof(m, ring, LH, _rise, TILE, bands=(0., FIRST_BAND, 2*FIRST_BAND, LOFT_RUN+1.), over=.55, gables=(1, 3), thick=.12, soffit=OAK.mat, wall=PLASTER, tails=.7, lift=.0, verge=(OAK.mat, .02, .13))
    z = LH+_rise(LOFT_RUN)
    # Turn the skirts into both slopes without lifting the crown.
    A = np.linspace(0, math.pi, 6)
    h = -.09+.16*np.sin(A)
    h[[0,-1]] = _rise(LOFT_RUN-.17)-_rise(LOFT_RUN)-.006
    # Neighbours share a skew joint. Roll each lip down into the next
    # cap, leaving the skirt and the ends of the run on their bearings.
    seams = np.arange(-LX-.3, LX+.42, .42)
    seams[1:-1] += g.uniform(-.062,.062,len(seams)-2)
    skew = g.uniform(-.042,.042,len(seams))
    roll = g.uniform(.018,.1135,len(seams))
    for k,(start,end) in enumerate(zip(seams,seams[1:])):
        lip = end+.043+skew[k+1]*np.cos(A)
        if g.random()<.31:
            lip[g.integers(1,5)] -= g.uniform(.022,.076)
        high = roll[k]
        P = np.array([np.column_stack((x,.17*np.cos(A),z+h+rise*np.sin(A)))
                      for x,rise in ((start+skew[k]*np.cos(A)-.035,.002 if k else -.055),
                                     (start+skew[k]*np.cos(A)+.065,high),
                                     (lip,high*.72),(lip+.006,-.055))])
        # Distances along the clay, including the turned edge.
        along = np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,2],axis=0),axis=1))]
        uv = np.stack(np.broadcast_arrays(A*.17/4+g.random(),along[:,None]/4+g.random()),2)
        shade = g.uniform(.67,1.08)*np.array([.63,.97,1.,.56])[:,None]
        m.grid(TILE,P,uv,np.broadcast_to(shade,P.shape[:2]))

    for q in (-1, 1):
        m.hull([(x, y, h) for x in (-LX-.4, LX+.4) for y, h in ((q*(LY+.5), LH-.5), (q*(LY+.5), LH-.4), (0, z-.1), (0, z))])
    return m


def repairs(side):
    """Raised replacement pans over the cracked courses near the ridge.
    The edges turn under the original roof. Each patch follows its slope."""
    m,g=Mesh(),bays.rng(f"kiln ends{side}")
    section=np.linspace(-1,1,6)
    # Scattered losses and longer downhill slips follow the old water
    # channels. Leave sound pans within a run of replacement clay.
    previous=g.uniform(.84,2.87)
    for i in range(86):
        x=(i-42.5)*.222
        if side>0 and abs(x-5.)<.8:
            continue
        if g.random()<.24:
            continue
        low=g.uniform(.84,2.87)
        if g.random()<.44:
            low=np.clip(previous+g.uniform(-.29,.25),.84,2.87)
        previous=low
        for k in range(g.choice((1,1,1,2,2,3,4))):
            if low<.81:
                break
            run=g.uniform(.285,.356)
            shift=g.uniform(-.027,.027)
            height=g.uniform(.034,.096)
            chip=np.zeros_like(section)
            if g.random()<.38:
                chip[g.integers(1,5)]=g.uniform(.024,.079)
            rows=[]
            for t,h in ((0.,-.042),(.009,height),(run-.047,.015),(run,-.045)):
                d=low+t+chip*(1-t/run)
                rows.append(np.column_stack((x+.118*section+shift*t/run,side*(LOFT_RUN-d),
                            LH+1.02*d-.011+(h+.011)*np.sqrt(1-section**2))))
            # V follows the turned lip. Each crown samples a different
            # stretch of the sheet, with more soot under the overlap.
            uv=np.stack(np.broadcast_arrays((section+1)/36+g.integers(18)/18,
                             np.array([-.10,0.,run*1.3,run*1.5])[:,None]/4+g.random()),2)
            tone=g.uniform(.64,1.06)*np.array([.53,1.,.88,.61])[:,None]
            m.grid(TILE,rows,uv,np.broadcast_to(tone,(4,6)),back=side>0)
            low-=g.uniform(.207,.258)
    return m


def chimney():
    m = Mesh()
    slab(m, BRICK, -.75, -.50, .75, .50, 0, 4.6, .05)
    slab(m, BRICK, -.55, -.42, .55, .42, 4.6, 9.7, .05)
    # The overhanging corbel is visible from below on the downhill side.
    slab(m, BRICK, -.66, -.53, .66, .53, 9.7, 9.95, .05, under=True)
    slab(m, BRICK, -.55, -.42, .55, .42, 9.95, 10.2, .05)
    for q in (-1, 1):
        m.lathe(TILE, (q*.26, 0, 10.18), [(.17, 0), (.14, .1), (.13, .42), (.16, .46), (.11, .46), (.10, .2)], 9, .9)
    m.solid((0, 0, 5.1), (1.4, .95, 10.2))
    return m


def washing():
    """Fold wet cloth over the sagging cord. The two hems hang separately."""
    from stock import CLOTH
    m=Mesh()
    rope=np.array(craft.sag((-.8,0,1.75),(5.2,0,1.75),.216,36))
    craft.rope(m,rope,.012,F,sides=6)
    for x in (-.8,5.2):
        works.pole(m,(x,0,-.25),(x,0,1.85),.035,OAK,seed=int(x*4)+9)
        craft.bind(m,(x,0,1.748),(0,0,1),.04,3,F,.008,4)
    for i,(x,w,h) in enumerate(((-.44,.84,.87),(.61,.64,.61),(1.44,1.04,1.09),
                                 (2.77,.78,.74),(3.78,.92,.96))):
        u=np.linspace(0.,1.,16)
        X=x+w*u
        top=np.interp(X,rope[:,0],rope[:,2])
        wave=.024*np.sin(18*u+i)+.013*np.cos(29*u-2*i)
        points=[]
        lengths=[]
        for t in np.linspace(.44,.025,5):
            points.append(np.stack([X+.04*t,-.016+t*(wave-.046),top-h*t],1))
            lengths.append(-t)
        for a in np.linspace(math.pi,0,5):
            points.append(np.stack([X,u*0+.014*math.cos(a),top+.014*math.sin(a)],1))
            lengths.append((math.pi-a)*.014/h)
        for t in np.linspace(.037,1.,9):
            billow=.096+.047*np.cos(7*u+i)+.029*np.sin(12*u+t)
            y=.015+t**.74*(.14+wave*2)+billow*math.sin(math.pi*t)
            z=top-h*t+t**2*(.036*np.sin(8*u+i)+.73*wave)
            points.append(np.stack([X+t*(.112+.023*np.sin(6*u+i)),y,z],1))
            lengths.append(t+.044/h)
        v=(.60,.86,.36)[i%3]
        uv=np.stack(np.meshgrid(X/4+i*.2,v-.116*np.array(lengths)),2)
        shade=(.72+.18*np.sin(18*u+i)+.11*np.sin(7*u-i))
        tint=(.85+.12*np.sin(np.array(lengths)*math.pi))[:,None]*shade[None]
        m.grid(CLOTH,np.stack(points),uv,tint)
        for j in (1,-2):
            a=np.array([X[j],0.,top[j]])
            for hand in (-1,1):
                craft.member(m,a+[.009,.024*hand,.061],a+[-.012,.018*hand,-.056],
                             .021,.014,OAK,"board1",up=(0,1,0),arris=.002)
            craft.member(m,a+[.008,-.032,.044],a+[.008,.032,.044],.021,.018,
                         OAK,"board1",up=(1,0,0),arris=.002)
    return m


def bridge(seed=0):
    """The road widened to take a house, kept clear at the stair landing."""
    m = W.causeway(road=4.9,state=-1,seed=seed,earthed=False)
    # The standard causeway allows for earth heaped above the road.
    m.boxes[-1][2] -= .10
    m.boxes[-1][5] -= .20
    # Match the two projecting courses of the cornice. A visitor can
    # sidestep onto the lip from the head of the stair.
    over, height = bays.CORNICE[-1]
    for side in (-1, 1):
        m.solid((0, side*(2.8+over/2), 5.55-.42+height-.06),
                (6.3, over, .12))
    return m


def pier():
    """The clustered shafts spread out below the running ornaments."""
    m = Mesh()
    slab(m,WHITE,-.59,-.44,.59,.32,-2.44,-.12,.065,.53)
    m.solid((0,-.06,-1.28),(1.18,.76,2.32))
    for x in (-.34,0.,.34):
        y = -.245 if x==0 else -.13
        bays.spun(m,(x,y,0),[(.21,-.26,"plain"),(.21,.05,"mould"),(.172,.15,"knots"),
                            (.14,.22,"plain"),(.122,2.17,"flutes"),(.154,2.23,"plain"),
                            (.155,2.4,"script"),(.188,2.49,"mould"),(.19,2.55,"plain"),
                            (.145,2.61,"knots"),(.09,4.64 if x==0 else 3.05,"flutes"),
                            (.05,5.36 if x==0 else 3.28,"plain")],n=12)
    m.solid((0,-.13,1.28),(.96,.33,2.56))
    return m


def arch():
    """Two fillets and a running relief break out of each shaft at the spring."""
    m = Mesh()
    pts = bays.bone(5.2,5.8,18,h=-1.2)
    pts = np.vstack((pts[1:],pts[0]))
    path = np.stack((pts[:,0],0*pts[:,0]-.10,pts[:,1]),axis=1)
    t = unit(np.gradient(path,axis=0))
    out = np.stack((t[:,2],t[:,1],-t[:,0]),axis=1)
    for u,r in ((.052,.062),(.345,.051),(.397,.022)):
        a = np.arange(7)*math.tau/7
        sweep(m,WHITE,path+out*u,np.column_stack((r*np.cos(a),r*np.sin(a))),
              up=(0,-1,0),smooth=True,col=.94)
    p = path+.058*out
    q = path+.34*out
    v = np.stack((p,q),axis=1)
    d = np.cumsum(np.r_[0.,np.linalg.norm(np.diff(path,axis=0),axis=1)])/2.4
    m.grid(TRIM,v,np.stack(np.broadcast_arrays(d[:,None],bays.band("knots")),axis=2),.86)
    # Cut paired leaves from the same bed as the plait. The flanks
    # die below the face and the raised midrib catches grazing light.
    for i in range(3,len(path)-4):
        axis=unit(path[i+1]-path[i])
        normal=unit(out[i]+out[i+1])
        center=.5*(path[i]+path[i+1])+.199*normal
        half=.48*np.linalg.norm(path[i+1]-path[i])
        for sign in (-1,1):
            last=None
            for u,width,height in ((-.94,.008,.024),(-.43,.041,.078),
                                   (.14,.058,.098),(.68,.034,.062),(.99,.005,.015)):
                origin=center+axis*(half*u)+normal*sign*(.052+.061*u+.011*u*u)
                row=[origin+normal*sign*width*f+(0,-h,0)
                     for f,h in ((-1,-.014),(-.74,height*.59),(0,height),
                                 (.68,height*.49),(1,-.014))]
                if last:
                    for j in range(4):
                        bays.toward(m,WHITE,[last[j],row[j],row[j+1],last[j+1]],
                                    origin+[0,-2,0],(.73,.98,.91,.65)[j])
                else:
                    bays.toward(m,WHITE,row[:3],origin-axis,.76)
                    bays.toward(m,WHITE,[row[0],row[2],row[4]],origin-axis,.76)
                    bays.toward(m,WHITE,row[2:],origin-axis,.76)
                last=row
            for j in (1,2,3):
                bays.toward(m,WHITE,[row[0],row[j],row[j+1]],origin+axis,.81)
    return m


def apron(w=5.32):
    m = Mesh()
    for width,d,z in ((w,2.44,.28),(2.86,2.82,.14)):
        lo = -d
        y = -.02 if z>.2 else -2.44
        for i in range(4):
            x = -width/2+i*width/4
            slab(m,FLOOD,x,lo,x+width/4,y,-.22,z,.024,.85+.05*(i%3))
        m.solid((0,(y+lo)/2,(z-.22)/2),(width,y-lo,z+.22))
    return m


def _tread(m,g,width,y,d,z,step):
    """A worn lane between the cheeks, and an arris knocked back
    where boots catch it. The tail still beds under the next stone."""
    x=np.linspace(-width/2,width/2,11)
    x[1:-1]+=g.uniform(-.038,.038,len(x)-2)
    wear=np.clip(1.-(x/.77)**2,0.,1.)
    nick=g.uniform(.002,.009,len(x))
    nick[g.integers(1,len(x)-1)]+=.026
    dip=.013*wear+nick*.3
    rows=[]
    for ahead,height in ((0.,-step-.031),(0.,-.064),(nick,-.027),
                         (nick+.023,-dip),(.146,-.6*dip),(d+.009,0.)):
        rows.append(np.stack([x,x*0+y+ahead,x*0+z+height],1))
    p=np.stack(rows)
    u=x/4+g.random()
    v=g.random()+np.array([-.22,-.064,-.027,.012,.146,d])/4
    c=np.outer([.33,.57,.78,1.,.94,.61],(.49+.37*wear)*g.uniform(.84,1.09))
    c*=g.uniform(.85,1.06,c.shape)
    m.grid(FLOOD,p,np.stack(np.meshgrid(u,v),2),c)
    # Close the mass below the tread. Both sides bed into the copings.
    if z>step+.01:
        m.quad(FLOOD,(-width/2,y,-.28),(width/2,y,-.28),
               (width/2,y,z-step-.031),(-width/2,y,z-step-.031),col=.34)


def stair(rise=5.83, run=9.25, w=1.72):
    """A flight of salvaged stone, laid up solid to the two cheeks."""
    m,g = Mesh(),bays.rng("loft stair")
    n = 32
    for i in range(n):
        z,y = rise*(i+1)/n, -run+run*i/n
        _tread(m,g,w,y,run/n,z,rise/n)
        m.solid((0,y+.5*run/n,(z-.28)/2),(w,run/n,z+.28))
        for sign in (-1,1):
            x = sign*(w/2+.13)
            cap=z+g.uniform(.115,.162)
            slab(m,FLOOD,x-.135,y,x+.135,y+run/n,-.33,cap,g.uniform(.016,.042),g.uniform(.42,.81))
            m.solid((x,y+.5*run/n,(z-.19)/2),(.27,run/n,z+.47))
    return m


def porch():
    """Slope of patched tile braced from two oak posts."""
    m,g = Mesh(),bays.rng("yard porch")
    for x in (-2.38,2.38):
        craft.member(m,(x,-1.89,0),(x,-1.89,2.45),.18,.18,OAK,"beam0",up=(0,-1,0))
        craft.member(m,(x,-1.89,1.74),(x,-1.16,2.59),.12,.12,OAK,"beam1")
        craft.member(m,(x,-1.89,1.88),(x*.79,-1.89,2.42),.12,.12,OAK,"beam1")
        m.solid((x,-1.89,1.2),(.2,.2,2.4))
    craft.member(m,(-2.7,-1.89,2.42),(2.7,-1.89,2.42),.19,.18,OAK,"beam0")
    for x in np.linspace(-2.58,2.58,11):
        craft.member(m,(x,-2.55,2.35),(x,.02,3.01),.108,.13,OAK,"beam1")
    craft.member(m,(-2.69,-2.43,2.35),(2.69,-2.43,2.35),.16,.21,OAK,"beam1")
    # The barrel sheet has eighteen ribs to four metres. Seat one crest
    # on each rib, run it down the slope and lap the foot over the head
    # of the next pan. A short slip changes the lip, never the drainage.
    pitch=5.44/24
    for i in range(7):
        y=-.36*(i+1)
        for j in range(24):
            x=pitch*(j-11.5)
            d=g.uniform(-.042,.032)
            tone=g.uniform(.64,1.08)
            ends=[]
            for v in (y+d,y+.45):
                z=3.07+.26*v-.088*(v-y)
                ring=np.array([[x+pitch*a,v,z+h] for a,h in
                               ((-.505,-.038),(.505,-.038),(.505,.003),
                                (.20,.051),(-.20,.051),(-.505,.003))])
                ends.append(ring)
            a,b=ends
            m.poly(TILE,a,col=.76*tone)
            m.poly(TILE,b[::-1],col=.49*tone)
            for k in range(6):
                q=np.stack([a[k-1],b[k-1],b[k],a[k]])
                uv=None
                if k in (3,4,5):
                    uv=np.stack([q[:,0]/pitch/18,q[:,1]/.36/12],axis=1)
                m.quad(TILE,*q,uv,tone if uv is not None else .62*tone)
    m.hull([(x,y,z) for x in (-2.72,2.72) for y in (-2.52,0)
            for z in (2.96+y*.26,3.19+y*.26)])
    return m


def footing(w=1.1,d=5.6):
    m = Mesh()
    slab(m,WHITE,-w/2,-d/2,w/2,d/2,-2.44,-.15,.031,.59)
    m.solid((0,0,-1.295),(w,d,2.29))
    return m


def _flag(m,g,a,b,lo,hi,base,verge=False):
    """A split limestone flag. Broken corners, a low lip and a bearing crown."""
    from stock import FLOOD
    w,d = b-a,hi-lo
    center = np.array([(a+b)*.5,(lo+hi)*.5])
    # Two cuts per corner, sometimes with a deeper spall along the long edge.
    points = []
    for x,y,s in ((a,lo,1),(b,lo,1),(b,hi,-1),(a,hi,-1)):
        dx = 1 if x==a else -1
        cut = g.uniform(.04,.14) if g.random()>.18 else g.uniform(.16,.32)
        pair = [(x,y+s*d*cut),(x+dx*w*cut*g.uniform(.63,1.14),y)]
        points.extend(pair if dx==s else pair[::-1])
        if dx==s:
            points.append((x+dx*w*g.uniform(.4,.6),y+s*g.uniform(.002,.048)))
    outline = np.asarray(points)
    # A settling bed moves adjoining stones by much the same amount.
    # Broken margins wander farther than the centre of the walk.
    u,v=outline.T.copy()
    outline[:,0]+=.066*np.sin(v*3.2+u*.74)+.021*np.cos(u*5-v)
    outline[:,1]+=.078*np.sin(u*2.09-v*1.46)+.024*np.cos(6*u+v)
    outline+=g.uniform(-.011,.011,outline.shape)
    if verge:
        outline+=g.uniform(-.038,.038,2)
    center=outline.mean(0)
    n = len(points)
    edge = outline-center
    # Pull individual chips into the face, preserving the order around the crown.
    chip = g.random(n)**5
    top = center+edge*(1.-(.012+.038*chip[:,None])/np.linalg.norm(edge,axis=1)[:,None])
    z = g.uniform(.045,.068)-(.009 if verge else 0.)
    lip = z-.006-chip*.014+g.uniform(-.004,.004,n)
    rings = np.array([np.c_[outline,np.full(n,base)],
                      np.c_[outline,lip-g.uniform(.009,.022,n)],np.c_[top,lip]])
    tint = g.uniform(.66,.98)*np.array([1.,g.uniform(.93,1.),g.uniform(.83,1.)])
    colour = np.array([np.full(n,.29),g.uniform(.46,.76,n),.95-.23*chip])
    uv = g.random(2)+rings[:,:,:2]/3.45
    # Unroll the buried face so the normal map continues down the edge.
    uv[0] += edge*.16
    m.grid(FLOOD,rings[:,np.r_[:n,0]],uv[:,np.r_[:n,0]],
           colour[:,np.r_[:n,0],None]*tint,smooth=False)
    vertices = np.vstack([rings[2],[*center,z]])
    idx = np.array([np.arange(n),np.roll(np.arange(n),-1),np.full(n,n)]).T
    crown_uv = np.vstack([uv[2],uv[2,0]-top[0]/3.45+center/3.45])
    m.tris(FLOOD,vertices[idx],crown_uv[idx],np.r_[colour[2],1.][idx,None]*tint)


def _wash(m,g,x,y,rx,ry,count):
    """A lens of silt and the gravel left when the water recedes."""
    from stock import TRACK, FLOOD
    def mound(mat,x,y,w,d,z,col):
        # An off-centre crown on a blunt, flood-rounded shoulder.
        a=np.arange(6)*math.pi/3+g.uniform(-.24,.24,6)
        r=g.uniform(.79,1.17,6)
        dx,dy=w*r*np.cos(a),d*r*np.sin(a)
        rim=np.c_[x+dx,y+dy,np.full(6,-.025)]
        shell=np.c_[x+.78*dx,y+.8*dy,z*g.uniform(.46,.87,6)]
        pts=np.vstack([rim,shell,[x+w*.17,y-d*.22,z]])
        i=np.arange(6)
        j=(i+1)%6
        idx=np.vstack([np.stack((i,j,j+6),1),np.stack((i,j+6,i+6),1),
                       np.stack((i+6,j+6,i*0+12),1)])
        normals=pts-[x,y,-.019]
        normals[:6,2]=-.007
        normals=unit(normals/[w,d,.018+z])
        m.tris(mat,pts[idx],pts[idx,:2]/2.8,
               col*np.repeat([.43,.89,1.],(6,6,1))[idx,None]*[1.,.96,.86],normals[idx])
    mound(TRACK,x,y,rx,ry,.039,.69)
    for _ in range((count+1)//2):
        r = g.uniform(.021,.085)
        mound(FLOOD,x+rx*g.uniform(-.85,.85),y+ry*g.uniform(-.85,.85),
              r,r*g.uniform(.46,1.),.011+.4*r,g.uniform(.35,.82))


def lane(w=2.1,d=5.,seed=0):
    m,g = Mesh(),bays.rng(f"path{seed}")
    n = max(2,round(d/.55))
    cuts=np.linspace(0.,d,n+1)
    cuts[1:-1]+=g.uniform(-.103,.103,n-1)
    for i in range(n):
        lo,hi = cuts[i:i+2]
        joints = np.r_[0,np.arange(.36+.36*(i%2),w-.25,.78),w]
        joints[1:-1] += g.uniform(-.067,.067,len(joints)-2)
        for a,b in zip(joints[:-1],joints[1:]):
            _flag(m,g,a+.007,b-.007,lo+.008,hi-.006,-.11,a==0 or b==w)
            if g.random()<.44:
                _wash(m,g,a,lo,.17,.13,4)
        _wash(m,g,g.choice([0.,w]),(lo+hi)/2,.24,.41,6)
    m.solid((w/2,d/2,-.032),(w,d,.15))
    return m


def _on_way(P,x,y,radius):
    """Keep the bases of spreading plants clear of the placed walk and jetty."""
    for key,u,v,_,yaw in P.refs:
        if not (key.startswith("AyYardWay") or key in ("AyCreekWay","AyQuayWay","AyCreekJetty")):
            continue
        c,s = math.cos(yaw),math.sin(yaw)
        a,b = c*(x-u)+s*(y-v),c*(y-v)-s*(x-u)
        for px,py,_,w,d,_,turn in P.PIECES[key].boxes:
            c,s = math.cos(turn),math.sin(turn)
            if (abs(c*(a-px)+s*(b-py))<w/2+radius and
                    abs(c*(b-py)-s*(a-px))<d/2+radius):
                return True
    return False


def banks(P,soil):
    from lite.plants import KINDS
    g = bays.rng("road edge")
    for i in range(880):
        x,y = g.uniform(-35,34),g.uniform(-28,32)
        if -16.9<x<16.4 and -20<y<5 or -1<y<12 and 1<x<15:
            continue
        z = soil(x,y)
        if z<.01:
            continue
        kind = ("tree","slim","tree","banana","tallpalm","fern","leafy","shrub")[i%8]
        if y<0 and x<-16. or y<-16.:
            kind = ("fern","leafy","shrub","tree","fern")[i%5]
        t = KINDS[kind]
        h = round(g.uniform(t["least"],t["most"]),2)
        if _on_way(P,x,y,.29+.48*h*t["spread"]):
            continue
        P.plants.append(dict(id=f"shore-{i}",kind=kind,tall=h,wide=round(h*t["spread"],2),at=[x,y,z]))


def shutter(m,x,z,w=.56,h=1.18,sign=1,angle=.43,depth=.044):
    """Three half-lapped boards, a brace and two hinged straps."""
    along = np.array((sign*math.cos(angle),-math.sin(angle),0.))
    normal = np.array((-sign*math.sin(angle),-math.cos(angle),0.))
    at = lambda u,v,d: np.array([x,-depth,z+v])+along*u+normal*d
    for j in range(3):
        p = (j+.5)*w/3
        craft.member(m,at(p,0,0),at(p,h,0),w/3-.007,.05,OAK,f"board{j}",up=normal,
                     arris=.005,col=.84+j*.065)
    craft.member(m,at(.056,.18,.033),at(w-.045,h-.18,.033),.066,.035,OAK,"board3",up=normal,arris=0.)
    for y in (.149,h-.149):
        craft.member(m,at(-.03,y,.054),at(w-.018,y,.054),.063,.019,BRONZE,"strap",up=normal,arris=0.)
        craft.member(m,at(-.096,y,-.019),at(.029,y,.043),.063,.03,BRONZE,"strap",up=(0,0,1),arris=0.)
        craft.pin(m,at(0,y-.066,.05),at(0,y+.066,.05),.021,BRONZE,"worn",6)
        for u in (.106,w-.091):
            craft.pin(m,at(u,y,.059),at(u,y,.076),.013,BRONZE,"worn",5,(False,True))


def front(door=False,seed=0):
    """Brick under a broken skin of lime. The studs were salvaged for the loft."""
    import underroad_ay as U
    m,g = Mesh(),bays.rng(f"spalling{seed}")
    f = Face((-2.6,0,0),(2.6,0,0),(-2.6,0,4.65),(2.6,0,4.65))
    if door:
        holes = [parts.outline("rect",2.6,0,1.24,2.25)]
        parts.opening(m,f,holes[0],.24,WHITE,back=False)
        for s in (-1,1):
            for j in range(6):
                a = s*.749
                slab(m,WHITE,a-.123,-.132,a+.123,.04,j*.343,(j+1)*.343-.009,.013,
                     g.uniform(.68,1.01))
            m.solid((s*1.61,.1,2.31),(1.98,.2,4.62))
        m.solid((0,.1,3.425),(1.24,.2,2.35))
        for j in range(11):
            a = np.linspace(math.pi*j/11+.005,math.pi*(j+1)/11-.005,3)
            r = .94 if j==5 else .87
            x,z = np.concatenate((r*np.cos(a),.622*np.cos(a[::-1]))),np.concatenate((.66*np.sin(a),.435*np.sin(a[::-1])))
            q = np.column_stack((x,x*0-.16,z+2.0))
            m.poly(WHITE,q,col=.83+j%3*.07)
            for p,b in zip(q,np.roll(q,-1,axis=0)):
                m.quad(WHITE,b,p,p+[0,.22,0],b+[0,.22,0],col=.67)
        holes.append(U.lightscreen(m,f,2.6,3.31,1.1,.92))
        for s in (-1,1):
            shutter(m,.696*s,3.3,.44,.82,s,.24)
    else:
        holes=[U.lightscreen(m,f,2.6,1.03,1.16,1.6)]
        m.solid((0,.1,2.31),(5.2,.2,4.62))
        for s in (-1,1):
            shutter(m,.71*s,1.04,.61,1.36,s,g.uniform(.22,.81))
    import lime_ay
    sill = 3.31 if door else 1.03
    lime_ay.lime(m,f,holes,seed,sill-.115)
    if not door:
        lime_ay.ledge(m,sill)
        # Creepers leave the recessed brick bed, grip the lime and turn
        # onto the sill. Every side shoot starts on a stem node.
        c = bays.m_cover(m)
        side = -1 if seed%4<2 else 1
        for sign,span,height in ((side,1.48,1.),(-side,2.49,g.uniform(1.12,1.65)),
                                 (side,2.39,g.uniform(.48,.85))):
            path = [(sign*span,.069,.045)]
            for j in range(11):
                t = j/10
                x = span-.95*t if height==1 else span-.29*math.sin(4*t)
                path.append((sign*(x+g.uniform(-.064,.064)),-g.uniform(.021,.053),.09+t*height*.81))
            if height==1:
                path.extend([(sign*.53,-.169,.915),(sign*.42,-.206,1.01),
                             (sign*.23,-.174,1.04)])
            bays.root(m,path,.031,.92,4)
            for j in range(2,len(path)-1,2):
                node = np.array(path[j])
                x = (-1 if j%4 else 1)*g.uniform(.13,.32)
                spur = [node,node+(x*.5,-.037,.051),node+(x,-.015,.18)]
                bays.root(m,spur,.013,.84,3)
                for k,foot in enumerate(spur[:2]):
                    rise = np.array((x*(.52+k*.4),-g.uniform(.09,.24),g.uniform(.17,.41)))
                    half = np.array((g.uniform(.12,.23),g.uniform(-.033,.033),0))
                    tip = foot+rise
                    cliff.card(c,tip+half,tip-half,-rise,("fern","fern2")[k],
                               bow=-.039,N=(0,-.8,.6))
    lime_ay.relieving_arch(m,holes[-1],seed)
    return m


def upper():
    """Windows in the frame over the road have a diagonal lattice under their shutters."""
    m = Mesh()
    for j,x in enumerate((-7.2,-4.,0.,3.8,7.2)):
        # Rebate the lattice between the outer jambs and the pane at
        # 100 mm depth. Sink both cut ends of every bar into the stops.
        def stop(a,b,width):
            craft.member(m,(x+a[0],.039,a[1]),(x+b[0],.039,b[1]),width,.114,
                         OAK,"edge",up=(0,-1,0),arris=.006,col=.77,seed=j)
        for z in (.884,1.866):
            stop((-.462,z),(.462,z),.072)
        for sign in (-1,1):
            stop((sign*.429,.916),(sign*.429,1.834),.066)
            shutter(m,x+.56*sign,.86,.455,1.04,sign,.22+.32*((j+sign)%3),.125)
            for i in range(-3,4):
                y = i*.315
                a,b = max(-.43,(-.49-y)/1.33),min(.43,(.49-y)/1.33)
                if b-a<.06:
                    continue
                craft.member(m,(x+sign*a,.066,1.375+y+1.33*a),(x+sign*b,.066,1.375+y+1.33*b),
                             .022,.021,BRONZE,"bar",up=(0,-1,0),arris=0.,col=.44)
    return m


def edge(seed=0):
    """Split pan tiles project beyond the fascia in two uneven courses."""
    m,g = Mesh(),bays.rng(f"eaves{seed}")
    wear = bays.rng(f"drip{seed}")
    pitch = (_rise(FIRST_BAND)-_rise(0))/FIRST_BAND
    for j in range(2):
        for i in range(67):
            if g.random() < .072:
                continue
            # Keep both staggered courses inside the verge, bedding their
            # feet 4 mm into the plane even at the front of each pan.
            x,y = .294*(i-33)+.0495*(1-2*j),.32*j+g.uniform(-.13,-.02)
            p = np.arange(6)*math.pi/5
            cols = g.uniform(.63,1.18)
            a = np.array([[x+.149*math.cos(k),y+t,
                           _rise(0)-.004+pitch*(y+t)+.067*math.sin(k)-.016*t/.44]
                          for t in (0.,.44) for k in p]).reshape(2,6,3)
            # Spalls retreat up the slope, keeping the eave inside
            # its old profile where the hanging figs turn the edge.
            if wear.random()<.32:
                notch=wear.integers(1,5)
                loss=wear.uniform(.013,.052)
                a[0,notch]+=[0.,loss,pitch*loss-.018]
            a[:,:,2]-=wear.uniform(0.,.024)*np.sin(p)
            m.grid(TILE,a,np.stack((a[...,0],a[...,1]),axis=2)/4,cols,back=True)
            if not j:
                b = np.stack((a[0]-[0,.006,.042],a[0]),axis=0)
                m.grid(TILE,b,np.stack((b[...,0],b[...,2]),axis=2)/4,.66,back=True)
    return m


def verge(seed=0):
    """Uneven fans flanking the roots. Keep gaps between the mats."""
    m,g = Mesh(),bays.rng(f"road moss{seed}")
    c = bays.m_cover(m)
    sites = bays.rng(f"lip{seed}")
    for x,count in zip(sites.uniform([-2.51,-1.77,-.3,1.12],[-2.02,-.82,.77,2.58]),
                       sites.permutation([2,4,7,10])):
        length = g.uniform(.13,.46)+.14*count
        for j in range(count):
            offset = (j-(count-1)/2)*.151
            centre = x+offset+g.uniform(-.057,.057)
            w = g.uniform(.14,.32)
            a = np.array((centre-w,.046,-g.uniform(.029,.086)))
            b = a+(2*w,0,0)
            edge = np.array((0,-.115,-.031))
            if j%2==0:
                cliff.card(c,a+edge,b+edge,(0,.35,-a[2]),"moss",bow=-.103,N=(0,-.54,.84))
            drop = length*g.uniform(.49,1.22)/(1+abs(offset))
            trail = np.array((g.uniform(-.23,.23),-g.uniform(.21,.38),-drop))
            if g.random()<.41:
                cliff.card(c,b,a,trail,"beard",bow=-.07,N=(0,-.96,.28))
            else:
                cliff.card(c,a+trail,b+trail,-trail,"fern",bow=-.058,N=(0,-.96,.28))
            if g.random()<.29:
                continue
            foot = (a+b)/2
            rise = np.array((g.uniform(-.25,.25),g.uniform(-.35,-.18),g.uniform(.22,.51)+count*.016))
            half = np.array((g.uniform(.18,.34),g.uniform(-.04,.04),0))
            tip = foot+rise
            cliff.card(c,tip+half,tip-half,-rise,("fern","fern2")[j%2],
                       bow=-.035,N=(0,-.8,.6))
    return m


def verge_roots(seed=0):
    """Roots hooked over the same lip, branching below the stone."""
    m,g = Mesh(),bays.rng(f"road roots{seed}")
    sites = bays.rng(f"lip{seed}")
    for i,x in enumerate(sites.uniform([-2.51,-1.77,-.3,1.12],[-2.02,-.82,.77,2.58])):
        length = g.uniform(.84,1.94)
        phase,lean = g.uniform(0,math.tau),g.uniform(-.26,.26)
        path = [(x,.16,-.076),(x,.021,-.052),(x,-.033,.024),
                (x,-.09,-.012),(x,-.121,-.09)]
        for t in np.linspace(0,1,12)[1:]:
            sway = .065*(math.sin(phase+6*t)-math.sin(phase))
            path.append((x+t*lean+sway,-.121-.048*math.sin(4*t)**2,-.09-t*length))
        bays.root(m,path,g.uniform(.036,.055),.85,5)
        for j in range(1+(i+seed)%2):
            fork = np.asarray(path[g.integers(6,11)])
            reach = g.choice((-1,1))*g.uniform(.12,.27)
            drop = g.uniform(.31,.65)
            twig = [fork+(reach*(2*t-t*t),-.046*math.sin(math.pi*t),-drop*t)
                    for t in np.linspace(0,1,6)]
            bays.root(m,twig,.017,.82,4)
            start = twig[g.integers(1,4)]
            hair = [start+(-reach*.48*t,-.03*math.sin(math.pi*t),-drop*t*.69)
                    for t in np.linspace(0,1,4)]
            bays.root(m,hair,.009,.75,3)
    return m


def bend(seed=1):
    """The path from the creek turns across the traveller's line of sight."""
    m,g = Mesh(),bays.rng(f"curve {seed}")
    for j in range(16):
        d = j*.55
        x = .26*math.sin(.77*d)
        # Stop the angled course at the straight walk's western edge.
        stop = min(3.48,(6.19-1.26-(d+.55)*math.sin(.47))/math.cos(.47)-x)
        joints = np.r_[0,np.arange(.54+(j%2)*.36,stop-.29,.9),stop]
        joints[1:-1] += g.uniform(-.086,.086,len(joints)-2)
        for k,(a,b) in enumerate(zip(joints[:-1],joints[1:])):
            verge = a==0 or b==stop
            if verge and g.random()<.24:
                _wash(m,g,x+(a+b)/2,d+.27,(b-a)*.71,.47,8)
                continue
            _flag(m,g,x+a+.011,x+b-.009,d+.012,d+.54,-.36,verge)
            if verge:
                _wash(m,g,x+(a if k==0 else b),d+.27,.31,.46,4)
            elif g.random()<.64:
                _wash(m,g,x+a,d,.18,.17,2)
        m.solid((x+1.74,d+.275,-.16),(3.,.54,.37))
    return m


def mooring():
    m = Mesh()
    craft.rope(m,craft.sag((0.,0.,.59),(-1.23,.08,.98),.21,12),.019,F,sides=6)
    craft.bind(m,(-1.23,.08,.98),(0,0,1),.153,3,F)
    return m


def riverside(P,soil):
    from lite.plants import KINDS
    g = bays.rng("garden river")
    for i in range(164):
        if i<88:
            x,y = g.uniform(-27.,25.),g.uniform(5.7,20.)
            kind = ("tree","tallpalm","slim")[i%3]
        elif i<118:
            x,y = g.uniform(-10.5,-7.),g.uniform(-14.,-6.42)
            if x>-9. and y>-11.:
                continue
            kind = ("fern","leafy")[i%2]
        elif i<143:
            x,y = g.uniform(-8.75,-3.2),g.uniform(-4.13,-3.24)
            kind = ("fern","leafy")[i%2]
        else:
            x,y = g.uniform(13.09,15.43),g.uniform(-11.,-3.5)
            kind = ("fern","leafy","shrub","tree")[i%4]
        z = soil(x,y)
        if z<.012:
            continue
        t = KINDS[kind]
        h = round(g.uniform(.82,1.)*t["most"] if i<88 else g.uniform(t["least"],1.25 if kind!="tree" else 12.),2)
        if _on_way(P,x,y,.29+.48*h*t["spread"]):
            continue
        P.plants.append(dict(id=f"gardens-{i}",kind=kind,tall=h,wide=round(h*t["spread"],2),at=[x,y,z]))
