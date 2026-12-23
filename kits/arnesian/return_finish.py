"""Street-facing bonded returns and a contrasting service reveal. Metres, front -Y."""
import random

import return_course
import surface


def _facing(f,x0,x1,z0,z1,depth,seed):
    # Close each stone against a recessed, shared backing. Preserve the
    # worked bevel in the distant cut so rain can break at every bed.
    rng=random.Random(seed)
    shift=(rng.random(),rng.random())
    lip=rng.uniform(.013,.024)
    def loop(y,b):
        x,z=x0+b,z0+b
        u,v=x1-b,z1-b
        if f.lod:
            return [(x,y,z),(u,y,z),(u,y,v),(x,y,v)]
        cut=lip*.94
        return [(x+cut,y,z),(u-cut,y,z),(u,y,z+cut),(u,y,v-cut),
                (u-cut,y,v),(x+cut,y,v),(x,y,v-cut),(x,y,z+cut)]

    heel=loop(-.317 if f.lod else -.303,0.)
    edge=loop(-depth+lip,0.)
    front=loop(-depth,lip)
    if not f.lod:
        front=[(x+rng.uniform(-.004,.004),y,z+rng.uniform(-.004,.004))
               for x,y,z in front]
    rings=[heel,front] if f.lod else [heel,edge,front]
    f.loft('patina',rings,shift,cap=False,wrap=False)
    f.face('patina',heel[::-1],shift)
    centre=((x0+x1)*.5,-depth,(z0+z1)*.5)
    for i,p in enumerate(front):
        f.face('patina',[front[i-1],p,centre],shift)


def flank(f,*,hand):
    """Opaque flank below a separate 3.60 m head placed at z = 2.418."""
    if hand not in (-1,1):
        raise ValueError('Expected left or right bond')
    rng=random.Random(307+hand*95)
    # Rear plane meets the receiving room. Preserve the lower course's
    # collision step and fit the actual stone face within its envelope.
    f.box('patina',0,.015,1.062,3.614,.758,2.732,.009,as_course=False)
    f.hit(0,0,.291,3.616,.81,1.189)
    f.hit(0,0,1.648,3.616,.787,1.562)
    beds=[-.304,.109,.506,.876,1.266,1.658,2.047,2.429]
    for i,(low,high) in enumerate(zip(beds,beds[1:])):
        offset=.5 if i%2==(hand==1) else 0.
        joints=[-1.80]+[(j+offset)*.90+rng.uniform(-.123,.123)
                         for j in range(-1-int(offset>0),2)]+[1.80]
        for a,b in zip(joints,joints[1:]):
            reach=(.405 if high<=.876 else .3935)+rng.uniform(-.005,.009)
            _facing(f,a+.003,b-.003,low+.003,high-.003,reach,rng.randrange(1<<30))


def runoff(hand):
    """Water spreads below individual coping joints. Let runoff follow the exposed beds."""
    if hand not in (-1,1):
        raise ValueError('Expected left or right bond')
    tracks=[]
    for i,x in enumerate(surface.cap_joints(3.6,6)):
        # Both heads are from the same stock. The lower mortar drives
        # runoff sideways at different beds before splash reaches the foot.
        reach=(2.3,4.6,1.35,3.5)[i if hand==1 else 3-i]
        bend=.132*hand*(-1)**i
        tracks.append([[-.3,x+bend,-.4,.4,.06,2.7,.23],
                       [.20,x+bend,-.4,.25,.06,reach,.21],
                       [.85,x+bend,-.4,.078,.05,reach,.18],
                       [1.26,x+bend*.45,-.4,.067,.05,reach,.24],
                       [1.65,x+bend*.45,-.4,.060,.05,1,.16],
                       [2.05,x,-.4,.071,.05,reach*.80,.15],
                       [2.43,x,-.4,.062,.05,reach,.18]])
    return dict(base=.96,exclude=['basalt'],plumes=tracks)


def ceiling(f,*,depth=3.2,centre=1.70):
    """Existing counter roof, with a protected limestone inner door surround."""
    return_course.ceiling(f,depth=depth,centre=centre)
    # Return a hand-width over the existing stops. The soffit of the
    # outer lintel clears the 2.175 m crown of the walk test.
    for hand in (-1,1):
        x=-.20+hand*.846
        f.box('freestone',x,depth-.146,1.214,.152,.082,2.068,.012,True,exposed=True)
        f.box('freestone',x,depth-.16,.128,.177,.096,.292,.013,True)
        f.box('freestone',x,depth-.15,2.186,.180,.118,.141,.011,True)
    f.box('freestone',-.20,depth-.156,2.291,1.914,.151,.096,.014,True)
    f.box('freestone',-.20,depth-.189,2.349,1.969,.153,.053,.009,True)


def shelter(*,depth=3.2):
    """The frame sits under cover. Splash reaches its foot and exposed ends."""
    return dict(base=.24,exclude=['splash','ashlar','cedar','patina'],
                plumes=[[[0.,-.2+hand*.846,depth-.14,.13,.104,2.35,.15],
                         [.31,-.2+hand*.846,depth-.14,.10,.08,1.,.10],
                         [.52,-.2+hand*.846,depth-.14,.083,.068,.24,.07]]
                        for hand in (-1,1)])
