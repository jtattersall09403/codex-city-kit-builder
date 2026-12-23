"""Optional collision fit for weathered Arnesian stone.

Wrap a pier, cornice or paired front at fabrication. Keep the original
visual recipe, socket frame and random stream. The source builder owns
its cuts. Dimensions are metres in each new box's own coordinate system.
"""
from functools import wraps

import numpy as np


def _box(source, lo, hi):
    # Local limits relative to the original box centre. An additive
    # transform here also works when the host has already been rotated.
    lo=np.asarray(lo)
    hi=np.asarray(hi)
    if not np.all(hi>lo):
        raise ValueError('Collapsed contact section')
    rot=np.asarray(source[6:]).reshape(3,3)
    pos=source[:3]+rot@((lo+hi)*.5)
    return [*pos,*(hi-lo),*source[6:]]


def _trim(source, side=0., front=0., base=0., crown=0.):
    x,y,z=np.asarray(source[3:6])*.5
    return _box(source,(-x+side,-y+front,-z+base),(x-side,y-front,z-crown))


def _pier(stock):
    heights=[b[5] for b in stock]
    if not np.allclose(heights[:2]+heights[3:],[.246,.114,.132,.134,.065,.134]):
        raise ValueError('Expected seven weathered pier courses')
    # Keep the straight shaft and passage widths. Ease the square edges
    # of the six projecting bands. The necking starts 6 mm lower, taking
    # the place of the rolled upper edge of the wider stone below it.
    return [_trim(b,.0015,.0015,base=-.006 if i==4 else 0.,
                  crown=.006 if i==3 else 0.) if i!=2 else list(b)
            for i,b in enumerate(stock)]


def _head(stock):
    beam,relief,coping=stock
    if not np.allclose([b[5] for b in stock],[.18,.56,.232]):
        raise ValueError('Expected a weathered beam, relief and coping')
    length,depth,height=beam[3:6]
    half=length*.5
    b=depth*.5
    # Width of the actual cut. The score runs out into a flat bearing
    # over 108 mm at each extremity. Place the stop near the middle
    # of the transition towards the groove. Very short heads retain their flat bearing.
    stop=half-.975
    out=[]

    def span(left,right,front,back,recess):
        out.append(_box(beam,(left,front,-height*.5+recess),
                              (right,back,height*.5)))

    side=half-.0015
    if stop<.065:
        span(-side,side,-b+.003,b-.004,0.)
    else:
        # Continuous front and back lands. Adjacent boxes overlap below
        # the dressed shoulders and over the two uncut pier beds.
        span(-side,side,-b+.003,-b+.113,0.)
        span(-side,side,b-.082,b-.004,0.)
        span(-side,-stop,-b+.065,b-.065,0.)
        span(stop,side,-b+.065,b-.065,0.)
        # Three beds follow the central cut. Allow for the actual wear
        # and both sloping shoulders of the groove on the coarse shell.
        for left,right,z in [(-b+.103,-.028,.010),(-.028,.024,.031),
                             (.024,b-.072,.010)]:
            span(-stop-.003,stop+.003,left,right,z)
    # Transfer the underside of the overhanging coping to the narrower
    # course below it. Both boxes meet on the very same plane.
    out.extend([_trim(relief,.0015,crown=-.016),_trim(coping,.003,.003,base=.016)])
    return out


def fitted(build):
    """Wrap a weathered stone builder without changing its palette or mesh.

    Example usage is fitted(stone.cornice)(f, length=4.2, weathered=True).
    For an assembled sample, wrap the variant that already owns its losses.
    """
    @wraps(build)
    def create(f,*args,**kwargs):
        start=len(f.hulls)
        sockets=len(f.sockets)
        build(f,*args,**kwargs)
        roles=tuple(socket[0] for socket in f.sockets[sockets:])
        source=f.hulls[start:]
        if roles==('bed',) and len(source)==7:
            result=_pier(source)
        elif roles==('bearing','bearing') and len(source)==3:
            result=_head(source)
        elif roles==('bed','bed','bearing','bearing') and len(source)==17:
            result=_pier(source[:7])+_pier(source[7:14])+_head(source[14:])
        else:
            raise ValueError('Expected a weathered pier, cornice or complete front')
        f.hulls[start:]=result
    return create
