"""Original flowering market stele. Local metres: pavement datum z=0.

Eight-faced planted curb, true retained soil, battered chamfered shaft,
geometric cut relief and jade-in-bronze mineral bands. No heraldry.
Geometry and planting vary only with the stable stock key; the envelope,
soil contact, walk restrictions and attachment sockets remain identical.
"""
from math import sin,cos,tan,pi,sqrt
from random import Random
import numpy as np
from fibre_stock import vine
import shapely as sh
from shapely.geometry.polygon import orient

RADIUS=2.50
RESERVE=2.65
HEIGHT=3.85
COPING=2.30 # apothem; circumradius 2.49
T=tan(pi/8)
SOIL=.432
INSIDE=1.965 # planter inside apothem
CURB=.536

def octagon(r,z):
    return [(r*cos(pi/8+i*pi/4),r*sin(pi/8+i*pi/4),z) for i in range(8)]

def chamfer(h,z,c=.13):
    return [(-h+c,-h,z),(h-c,-h,z),(h,-h+c,z),(h,h-c,z),
            (h-c,h,z),(-h+c,h,z),(-h,h-c,z),(-h,-h+c,z)]

def _wedge(f,mat,a,b,z0,z1,lo=-1.,hi=1.,joint=.0):
    """One mitred planted curb course. x fraction along the inner/outer faces."""
    def ring(z,A,B,l,h):
        return [(l*A*T,-A,z),(h*A*T,-A,z),(h*B*T,-B,z),(l*B*T,-B,z)]
    # Main exposed band, slightly chamfered top/bottom and individual joints.
    delta=.008 if not f.lod else .002
    # Shrink only stone sides, with continuous recessed mortar behind.
    l=lo+joint;h=hi-joint
    f.loft(mat,([ring(z0,a,b,l,h),ring(z1,a,b,l,h)] if f.lod else
                [ring(z0,a-delta,b+delta,l,h),ring(z0+delta,a,b,l,h),
                 ring(z1-delta,a,b,l,h),ring(z1,a-delta,b+delta,l,h)]),wrap=False)

def _diamond(f,x,z,y,r,w=.035):
    # Mineral is a true plate. Bronze surround four distinct sloped faces.
    ring=lambda r,Y:[(x-r,Y,z),(x,Y,z-1.38*r),(x+r,Y,z),(x,Y,z+1.38*r)]
    f.loft('bronze',[ring(r,y+.032),ring(r,y-.01),ring(r-w,y-.016)],cap=False,wrap=False)
    f.loft('quarry',[ring(r-w,y-.006),ring(r-w,y-.018)],wrap=False)

def _ring_collision(f):
    # Four long bars rotated inside the octagon, with the square
    # middle filled. Union covers the retained earth from every approach.
    A=COPING-.010
    for i in range(4):
        with f.at(a=i*pi/4):
            f.hit(0,0,CURB/2,2*A*T,2*A,CURB)

def _curb(f):
    # Actual buried retainment, soil cap no coplanar material overlay.
    f.loft('earth',[octagon((INSIDE+.025)/cos(pi/8),-.02),
                    octagon((INSIDE+.025)/cos(pi/8),SOIL)])
    for i in range(8):
        with f.at(a=i*pi/4):
            # recessed continuous bed. Coping sits above.
            f.loft('splash',[[(-A*T,-A,z),(A*T,-A,z),(B*T,-B,z),(-B*T,-B,z)]
                             for z,A,B in [(-.025,2.243,INSIDE+.012),(.47,2.243,INSIDE+.012)]],wrap=False)
            # two keyed load courses; preserve bond and silhouette in mid.
            for j,(l,h) in enumerate(((0,.206),(.211,.423))):
                n=3 if j==0 else 4
                for k in range(n):
                    _wedge(f,'patina' if (i+j+k)%4 else 'basalt',2.267,INSIDE,l,h,
                            -1+2*k/n,-1+2*(k+1)/n,.004)
            # physically raised geometric keys, shoulder blocks and mineral pier.
            for s in (-1,1):
                for j in range(2):
                    f.box('patina',s*(.39+.30*j),-2.266,.321,.241,.074,.114,.009,as_course=False)
            f.box('basalt',0,-2.275,.276,.320,.090,.435,.012)
            _diamond(f,0,.267,-2.331,.133,.032)
            for k in range(2):
                _wedge(f,'patina',COPING,INSIDE-.04,.423,CURB,-1+k,-.0+k,.003)
    _ring_collision(f)

def _shaft_core(f,m,prof):
    f.loft(m,[chamfer(h,z,c) for z,h,c in prof],wrap=False)

def half(z):
    return 1.13-(z-.76)*.133

def _stone(f,i,z0,z1,l,h,mat,proj=.019):
    # Battered dressed stone sector: same bearing as the shaft core,
    # four exposed stations with actual changed profile at edges.
    d=.011 if not f.lod else .003
    def ring(z,ext,L,H):
        w=half(z)
        return [(L*(w-.15),-w-ext,z),(H*(w-.15),-w-ext,z),
                (H*(w-.15),-w+.067,z),(L*(w-.15),-w+.067,z)]
    with f.at(a=i*pi/2):
        f.loft(mat,([ring(z0,proj,l,h),ring(z1,proj,l,h)] if f.lod else
                [ring(z0,proj-d,l,h),ring(z0+d,proj,l,h),
                 ring(z1-d,proj,l,h),ring(z1,proj-d,l,h)]),wrap=False)

def _band(f,z):
    # Geometric stepped meander. Horizontal bar links both ends; relief
    # uses face-following separate closed solid strips with real depth.
    a=half(z)
    for i in range(4):
        with f.at(a=i*pi/2):
            f.box('basalt',0,-a+.005,z,2*(a-.145),.086,.275,.008,as_course=False)
            for j in range(4):
                x=(j-1.5)*(a-.16)/2.
                w=(a-.16)/2.65
                pts=[(x-w/2,z-.082),(x+w/2,z-.082),(x+w/2,z+.082),
                     (x-w/2,z+.082),(x-w/2,z-.017),(x+.025,z-.017),(x+.025,z+.018)]
                # One joined relief plate. Union the bend instead of
                # co-planar boxes overlapping at each corner.
                poly=orient(sh.LineString(pts).buffer(.027,cap_style=2,join_style=2),sign=1)
                y=-a-.071; back=-a-.035
                edge=list(poly.exterior.coords)[:-1]
                for tri in sh.constrained_delaunay_triangles(poly).geoms:
                    q=list(orient(tri,sign=1).exterior.coords)[:-1]
                    f.face('patina',[(xx,y,zz) for xx,zz in q])
                for ring in [poly.exterior,*poly.interiors]:
                    q=list(ring.coords)
                    for (xx,zz),(XX,ZZ) in zip(q,q[1:]):
                        f.face('patina',[(xx,back,zz),(XX,back,ZZ),
                                         (XX,y,ZZ),(xx,y,zz)])
            # continuous trim with dropped edge.
            for s in (-1,1):
                f.box('patina',0,-a-.035,z+s*.157,2*(a-.134),.102,.049,.005,as_course=False)

def _shaft(f):
    _shaft_core(f,'splash',[(.38,1.225,.13),(.65,1.225,.13),(.687,1.18,.13)])
    _shaft_core(f,'patina',[(.681,1.194,.14),(.745,1.194,.14),(.765,1.13,.13)])
    _shaft_core(f,'oldstone',[(.755,half(.755)-.01,.13),(2.73,half(2.73)-.01,.13)])
    # Actual laid stone course faces across all four battered sides;
    # diagonal corner continuously bonded into core.
    z=[.766,1.045,1.36,1.68,2.0,2.31,2.555,2.73]
    for i in range(4):
        for j,(lo,hi) in enumerate(zip(z,z[1:])):
            n=3 if j%2 else 2
            for k in range(n):
                _stone(f,i,lo+.004,hi-.004,-1+2*k/n+.004,-1+2*(k+1)/n-.004,
                       'basalt' if (i+j+k)%5==0 else 'patina',.017)
    _band(f,1.04)
    _band(f,2.38)
    _shaft_core(f,'patina',[(2.67,.898,.14),(2.705,1.054,.14),(2.82,1.054,.14),
                           (2.865,.986,.14)])
    _shaft_core(f,'basalt',[(2.86,.99,.14),(2.976,.845,.13),(3.41,.845,.13)])
    # The mineral panel is a recessed row of jade lozenges in a bronze
    # surround, fewer complete panels per face than in the small fountain.
    for i in range(4):
        with f.at(a=i*pi/2):
            f.box('quarry',0,-.842,3.18,1.401,.048,.410,.008,as_course=False)
            for j in range(-2,3):
                _diamond(f,j*.271,3.18,-.885,.128,.022)
    _shaft_core(f,'patina',[(3.409,.854,.13),(3.47,.913,.13),(3.54,1.025,.14),
                           (3.596,1.08,.14),(3.744,1.08,.14),(3.756,1.064,.14)])
    _shaft_core(f,'basalt',[(3.752,.871,.11),(3.83,.871,.11),(HEIGHT,.851,.11)])
    # Stable conservative tapered stacked collision; never changes across cuts.
    for lo,hi,w in [(.38,.765,1.18),(.765,1.36,1.09),(1.36,2.,1.00),
                    (2.,2.73,.89),(2.73,2.865,1.034),(2.865,3.41,.845),(3.41,HEIGHT,1.044)]:
        f.hit(0,0,(lo+hi)/2,w*2,w*2,hi-lo)

def _leaf(f,root,tip,width,seed):
    """Closed creased leaf with one continuous midrib and two thin lips."""
    r=np.array(root,float);t=np.array(tip,float)
    side=np.cross(t-r,[0,0,1.])
    if np.linalg.norm(side)<1e-5:side=np.array([1.,0,0])
    side*=width/np.linalg.norm(side)
    mid=.46*r+.54*t
    normal=np.cross(side,t-r);normal/=np.linalg.norm(normal)
    p=mid+normal*.023; q=mid-normal*.009
    mat='moss' if seed%5==0 else 'leaf'
    # Choose ordered ring corresponding to the upper/outer normal.
    ring=[r,mid+side,t,mid-side]
    for i in range(4):
        f.face(mat,[ring[i-1],ring[i],p])
        f.face(mat,[ring[i],ring[i-1],q])

def _flower(f,p,theta,scale):
    # An attached five-petal closed bud whose face is tilted out of the wall.
    # Fixed small mass; no back-to-back identical triangles.
    from fabric import frame
    guide=np.array([[1.,0.,0.],[0.,-.30,-sqrt(.91)],[0.,sqrt(.91),-.30]])
    with f.at(*p,axes=guide@frame(theta)):
        for k in range(5):
            with f.at(a=k*2*pi/5):
                r=lambda z:[(0.,0.,z),(.060*scale,-.038*scale,z+.025*scale),
                           (.106*scale,-.025*scale,z+.055*scale),
                           (.114*scale,.025*scale,z+.057*scale),
                           (.060*scale,.038*scale,z+.025*scale)]
                if f.lod:
                    # Retain a thick, mounted silhouette with a folded
                    # crown and one closed reverse rather than five walls.
                    P=np.array(r(-.004*scale))[[0,1,2,4]]
                    H=np.array([.065*scale,0.,.043*scale])
                    for j in range(4):
                        f.face('madder',[P[j-1],P[j],H])
                    f.face('madder',P[::-1])
                else:
                    f.loft('madder',[r(-.006*scale),r(.008*scale)],wrap=False)
        f.box('amber',0,0,.018*scale,.035*scale,.035*scale,.032*scale,0,as_course=False)

def _plants(f):
    rng=Random(f.key+'/stele-plants')
    # Three asymmetrical rooted vines rise along actual battered sides.
    for i,x in ((0,-.70),(1,.64),(2,-.52)):
        with f.at(a=i*pi/2):
            zs=[SOIL-.019,.72,.96,1.23,1.46,1.72,1.96,2.20,2.42,2.66] if i==0 else [SOIL-.019,.83,1.12,1.40,1.71,2.02,2.31,2.56]
            nodes=[]
            for j,z in enumerate(zs):
                # At the foot vine is in soil. Along the face the shoulder
                # keys and z-band require a 110-130 mm clearance.
                y=-1.46 if j==0 else -half(max(.76,z))-.128
                # Diagonal trained growth crosses the face, avoids crown.
                u=x*(1-.95*j/(len(zs)-1))+.27*sin(j*.47+i*.35)
                nodes.append([u,y,z])
            vine(f,nodes,.068 if i==0 else .053)
            f.socket('root-vine-'+str(i),*nodes[0])
            for j,node in enumerate(nodes[1:],1):
                f.socket('vine-node-'+str(i)+'-'+str(j),*node)
                p=np.asarray(node)
                for sign in (-1,1):
                    # Short diagonal branch, each leaf rooted to its end,
                    # subordinate stems joined physically to the main vine.
                    end=p+[sign*.209,-.073,.098+(.053 if j%2==0 else 0)]
                    f.beam('moss',p,end,.022)
                    for k in range(2 if f.lod else 3):
                        a=p+(end-p)*(.55+.18*k)
                        tip=a+[sign*(.15+.045*rng.random()),-.083,-.05+.11*(-1)**k]
                        _leaf(f,a,tip,.077,j+i+k+sign)
                    if j%2==0 or (sign+j+i)%3==0:
                        _flower(f,end,j*2.4+sign,.97+.17*sin(j+i))
                if not f.lod:
                    _leaf(f,p,p+[.07,-.16,.15],.067,j+i)
    # Lower planted ring: 12 short leafy clumps preserve root and soil.
    # Crown envelope and approach are protected even when rotated.
    for i in range(12):
        a=i*pi/6+.07*sin(i*5)
        with f.at(a=a):
            p=np.array([0.,-1.70,SOIL-.018])
            f.socket('root-bed-'+str(i),*p)
            for k in range(3 if f.lod else 6):
                theta=(k/(3 if f.lod else 6))*2*pi
                end=p+[.29*cos(theta),.21*sin(theta),.32+.19*rng.random()]
                _leaf(f,p,end,.064,k+i)
            if i%3==0:
                end=p+[.07,-.10,.31]
                f.beam('moss',p,end,.014,rounds=3)
                _flower(f,end,i,.8)

def stele(f):
    _curb(f)
    _shaft(f)
    _plants(f)
    f.socket('base',0,0,0)
    f.socket('soil-level',0,0,SOIL)
    # Eight gardener positions outside the planted bed, facing inwards.
    # No native activator, seat, loot or gameplay assertions.
    for i in range(8):
        with f.at(a=i*pi/4):f.socket('gardener-'+str(i),0,-(RESERVE+.52),0)
