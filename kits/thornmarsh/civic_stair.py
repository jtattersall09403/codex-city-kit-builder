"""Cut stone stair in metres. Centre line X=0, first riser Y=0, positive Y climbs.

The separate landing fits between repeats. The substrate allowance is 1.5 m
below tread height. Kerbs and the returned drip moulding stay outside the run.
"""
import numpy as np

RISE = .175
PITCH = .325
COUNT = 24
WIDTH = 8.
REST = 1.6
RUN = COUNT*PITCH
CLIMB = COUNT*RISE


def _edge(f, length, climb, divisions):
    # Shear just the masonry, as in processional.cheek. Havok gets an
    # orthogonal box for each side with its top parallel to the coping.
    slope = climb/length
    pitch = length/divisions
    c = 1/(1+slope**2)**.5
    axes = np.array([[1,0,0],[0,1,0],[0,slope,1.]])
    rot = np.array([[1,0,0],[0,c,-slope*c],[0,slope*c,c]])
    for side in (-1,1):
        x = side*(WIDTH/2+.38)
        with f.at(x,0,0,axes=axes):
            b = f.box
            b('oldstone',0,length/2,-.48,.633,length,2.07,.009)
            b('basalt',0,length/2,.558,.649,length,.155,.01)
            for j in range(divisions):
                y=(j+.5)*pitch
                b('patina',0,y,.715,.696,pitch-.004,.188,.017)
                b('freestone',0,y,.84,.731,pitch-.005,.078,.012)
                if not f.lod:
                    b('basalt',0,y,.26,.652,pitch-.007,.326,.011)
                    b('patina',0,y,.426,.688,pitch-.004,.092,.01)
                    b('quarry',0,y,.311,.672,pitch*.59,.069,.007)
        # End cuts on a rotated thick wall would foul the adjacent flight.
        # Keep the collision web vertical, with a thin sloping cap.
        for j in range(divisions):
            f.hit(x,(j+.5)*pitch,slope*(j+.5)*pitch-.328,.66,pitch,1.98)
        with f.at(x,length/2,climb/2+.742,axes=rot):
            f.hit(0,0,0,.726,length/c,.268*c)


def _mid_rise(f,y,z,depth,row):
    """A cut at distance keeps the nosing's real profile and course shadows.

    The visible backing runs behind the 19 mm overhang. Split its single
    planar front into a lower stone course and a recessed darker washed
    course under the lip, without adding coplanar overlay geometry.
    """
    a=WIDTH/2+.088
    b=y+depth+.01
    low=z-1.498
    top=z-.008
    # Same oldstone bearing block as the near/previous mid bed.
    faces=[
        [(-a,y,low),(-a,b,low),(a,b,low),(a,y,low)],
        [(-a,y,top),(a,y,top),(a,b,top),(-a,b,top)],
        [(-a,b,low),(-a,b,top),(a,b,top),(a,b,low)],
        [(-a,y,low),(-a,y,top),(-a,b,top),(-a,b,low)],
        [(a,y,low),(a,b,low),(a,b,top),(a,y,top)],
        [(-a,y,low),(a,y,low),(a,y,z-.116),(-a,y,z-.116)]]
    for face in faces:
        f.face('oldstone',face)
    f.face('basalt',[(-a,y,z-.116),(a,y,z-.116),(a,y,top),(-a,y,top)])
    # Three long aggregate panels retain staggered joints (the near cut
    # represents all six or seven actual blocks). 19mm projection equals
    # the near nose and an 8mm recessed tread bed supports the joints.
    widths=[2.72]*3 if row%2==0 else [1.36,2.72,2.72,1.36]
    x=-WIDTH/2-.08
    for i,w in enumerate(widths):
        f.box('freestone' if (row+3*i)%7==0 else 'patina',
              x+w/2,y+depth/2-.010,z-.026,w-.005,depth+.018,.052,
              as_course=False)
        x+=w


def _bed(f,y,z,depth,row):
    half = WIDTH/2
    # Let the bed continue 10 mm under the next rise. Butt joints opened
    # after world transformation at the third landing in both packed streams.
    f.hit(0,y+depth/2+.005,z-.75,WIDTH+.16,depth+.01,1.5)
    # Flight only. Rest geometry and every near cut retain the exact previous stock.
    if f.lod and depth==PITCH:
        _mid_rise(f,y,z,depth,row)
        return
    # Carry a recessed bed behind the broken joints and under each lip.
    f.box('oldstone',0,y+depth/2+.005,z-.753,WIDTH+.176,depth+.01,1.49)
    if f.lod:
        f.box('patina',0,y+depth/2,z-.053,WIDTH+.16,depth,.106)
        return
    widths = [1.36]*6 if row%2==0 else [.68]+[1.36]*5+[.68]
    x = -half-.08
    for i,w in enumerate(widths):
        material = 'freestone' if (row+3*i)%7==0 else 'patina'
        # A 19 mm projecting nose covers the bevel and the mortar return.
        # A 4 mm lip left a disconnected walk band on the 76 mm Recast grid.
        f.box(material,x+w/2,y+depth/2-.010,z-.054,w-.005,depth+.018,.108,
              .009,as_course=False)
        x += w


def flight(f):
    for i in range(COUNT):
        _bed(f,i*PITCH,(i+1)*RISE,PITCH,i)
    _edge(f,RUN,CLIMB,8)
    f.socket('foot',0,0,0)
    f.socket('head',0,RUN,CLIMB)


def landing(f):
    for i in range(4):
        _bed(f,i*REST/4,0,REST/4,i)
    _edge(f,REST,0,2)
    # Raised corners carry the bowls. Keep insertion points on the shoulders.
    for side in (-1,1):
        x = side*(WIDTH/2+.38)
        f.box('basalt',x,.8,.908,.719,.84,.2,.017,True)
        f.box('patina',x,.8,1.04,.693,.767,.098,.01,True)
        f.turn('bronze',x,.8,[(1.081,.23),(1.145,.194),(1.305,.357),
                               (1.346,.364),(1.348,.309),(1.151,.133)],16)
        f.socket('brazier',x,.8,1.238)
