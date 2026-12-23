"""Original dimension gauges used only inside this test. No native models or textures."""
from math import tau, sin, cos, pi
from fibre_stock import strand
from trade_sign import Carrier

# All converted at 70 units/metre. Beam extents from the game's sign fixture.
C = Carrier(142*.6/70,22*.6/70,18*.6/70,33.2*1.69/70,4.3*1.69/70,.039)
TOP = 3.06
SIGN = -.68
LAMP = .297
LAMP_HEIGHT = 2.84


def backing(f):
    """Pale lintel courses set in front of blind backing."""
    f.box('basalt',0,.22,3.338,13.95,.32,4.41)
    f.hit(0,.19,3.338,13.95,.38,4.41)
    for i in range(11):
        n=9 if i%2 else 12
        for j in range(n):
            w=13.95/n
            f.box('patina' if i==1 else 'freestone',w*(j+.5-n/2),.09,
                  1.341+i*.397,w-.006,.18,.391,.019)
    f.box('malachite',0,-.018,3.49,13.95,.10,.122,.011)
    f.box('ironred',0,-.031,3.588,13.95,.132,.079,.009)


def carrier(f):
    c=C
    # A straight, squared timber of the provisional dimensions. The actual
    # King of the Murkmire beam requires a second seating pass against the host.
    f.box('cedar',0,c.root-c.length/2,-c.height/2,c.breadth,c.length,c.height,
          .009,hit=True,exposed='crosscut')
    _,y,z=c.centre
    for hand in (-1,1):
        # The game script uses a long native rope. Only its exposed portion
        # is present in this gauge, the remaining length fits inside the pair.
        knot=y+hand*.22
        tie=-c.height+1/70
        strand(f,[(0,knot,tie),(0,knot,tie-.094),(0,knot,tie-.263)],.016,
               sides=5 if f.lod else 8)
    # Three tapered bone lengths on a narrow carrier just inside the two ties.
    y0=c.root-.05
    strand(f,[(0,y0,-c.height-.01),(0,y0-.178,-c.height-.01)],.017,
           mat='cedar',sides=5 if f.lod else 8)
    for i,span in enumerate((.193,.261,.208)):
        y1=y0-.022-.066*i
        strand(f,[(0,y1,-c.height),(.002,y1,-c.height-.101)],.008,sides=4)
        f.turn('ivory',0,y1,[(-c.height-.097-span,.009),(-c.height-.085-span,.019),
                             (-c.height-.127,.012),(-c.height-.092,.024)],9)


def _paint(f,x):
    """Temporary hand-built silhouette for a bowl and one drop on the sap gauge."""
    def stroke(points,width):
        strand(f,[(x,y,z) for y,z in points],width,mat='iron',sides=4 if f.lod else 7)
    n=8 if f.lod else 20
    stroke([(.215*cos(i*pi/n),-.051-.133*sin(i*pi/n)) for i in range(n+1)],.018)
    for i in range(n):
        a,b=i*pi/n,(i+1)*pi/n
        f.face('iron',[(x+.002,0,-.061),(x+.002,.215*cos(b),-.051-.133*sin(b)),
                       (x+.002,.215*cos(a),-.051-.133*sin(a))])
    stroke([(-.234,-.051),(0,-.063),(.234,-.051)],.015)
    stroke([(-.082,-.192),(0,-.203),(.079,-.197)],.016)
    # Swelling sap drop on the same centreline. One warm ochre dab.
    points=[(0,.012),(.047,.023),(.071,.076),(.031,.153),(0,.228),
            (-.034,.153),(-.072,.076),(-.048,.026)]
    stroke(points+[points[0]],.015)
    # Local +X face. Fan from an interior point as the outline has shoulders.
    for a,b in zip(points[-1:]+points[:-1],points):
        f.face('amber',[(x+.005,0,.082),(x+.004,*a),(x+.004,*b)])


def disc(f):
    """Inert checking solid, carrying an approximate motif solely for sightlines."""
    _,y,z=C.centre
    r=C.diameter/2
    d=C.thickness
    n=24 if f.lod else 48 if f.profile=='game' else 104
    with f.at(0,y,z):
        for hand in (-1,1):
            with f.at(a=pi if hand<0 else 0):
                # Both unpainted backs meet on x=0. The turned edge rolls
                # back under the bound rush rim on the visible face.
                profile=[(0.,r-.034),(.021,r-.015),(d-.018,r-.014),(d-.005,r-.031)]
                def loop(x,rad):
                    return [(x,rad*cos(tau*i/n),rad*sin(tau*i/n)) for i in range(n)]
                f.loft('wicker',[loop(x,rad) for x,rad in profile],cap=False)
                rim=loop(d-.005,r-.031)
                for i,p in enumerate(rim):
                    q=rim[i-1]
                    f.face('wicker',[(d,0,0),q,p],uv=[(0,0),q[1:],p[1:]])
                for depth,radius,gauge in [(d-.029,r-.017,.017),(d-.007,r-.038,.014)]:
                    path=loop(depth,radius)
                    strand(f,path+path[:1],gauge,sides=4 if f.lod else 7)
                if not f.lod:
                    for i in range(16):
                        angle=i*tau/16
                        shape=[(d-.053,r-.008),(d-.027,r+.003),(d-.002,r-.019),
                               (d+.006,r-.046),(d-.012,r-.064)]
                        strand(f,[(u,v*cos(angle),v*sin(angle)) for u,v in shape],
                               .006,sides=5)
                _paint(f,d+.004)
