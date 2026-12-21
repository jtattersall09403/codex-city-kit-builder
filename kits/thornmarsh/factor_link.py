"""A short masonry screen joining the merchant arch to a party pier.

Length is measured between the two bearing planes. The screen is solid
above an open crossing and can seat against existing masonry at each end.
Keep doors and the descending stair outside the support envelopes.
"""
from math import cos, sin, pi, isfinite


def link(f, length, thickness=.7, height=7.4):
    if not isfinite(length) or not 3.2 <= length <= 6.4:
        raise ValueError('Link needs a 3.2–6.4 m bearing span')
    if not .58 <= thickness <= 1.2 or not 5 <= height <= 8.:
        raise ValueError('Link section outside tested size')
    # Centre the passage under the span. Piers bear from the floor,
    # full-width haunches carry the breastwork.
    half=length/2
    r=half-.67
    spring=2.47
    rise=1.02
    crest=spring+rise
    n=6 if f.lod else 14
    for side in (-1,1):
        def ring(x,z):
            return [(side*u,v,z) for u,v in ((x,-thickness/2),
                (half,-thickness/2),(half,thickness/2),(x,thickness/2))][::side]
        arc=[(r*cos(i*pi/2/n), spring+rise*sin(i*pi/2/n)) for i in range(n+1)]
        steps=[(r,0.),*arc]
        f.loft('oldstone',[ring(x,z) for x,z in steps])
        for (x,z),(X,Z) in zip(steps,steps[1:]):
            if Z>z:
                bar=(x+X)/2
                f.hit(side*(half+bar)/2,0,(z+Z)/2,half-bar,thickness,Z-z)
        for y in (-thickness/2,thickness/2):
            for z in (.22,.54,2.39):
                f.box('splash' if z<.4 else 'patina',side*(half-.335),y,z,
                      .65,.11,.41 if z<.4 else .12,.01)
    f.box('ochre',0,0,(crest+height-.26)/2,length,thickness,height-.26-crest,0,True)
    for turn in (0,pi):
        with f.at(a=turn):
            f.arch('oldstone',0,-thickness/2-.09,spring,r,.245,.18,12 if f.lod else 18,rise=rise)
            # Match the shop cornice and the short vault's geometric vent
            # panels. Keep the niches shallow and the high band continuous.
            for z,mat,h,d in ((6.67,'patina',.126,.16),(6.811,'madder',.16,.125),
                               (6.932,'bronze',.084,.145)):
                if z+h/2 < height-.3:
                    f.box(mat,0,-thickness/2-.035,z,length,d,h,.009)
            if height>6.6:
                for x in (-.69,0.,.69):
                    z=5.75; radius=.24
                    outer=[(x-radius-.058,z-.13),(x+radius+.058,z-.13),(x,z+.33)]
                    inner=[(x-radius,z-.08),(x+radius,z-.08),(x,z+.24)]
                    f.slab('oldstone',outer,-thickness/2-.075,.09)
                    f.slab('shadow',inner,-thickness/2-.09,.038)
    for z,mat,width in ((height-.255,'patina',thickness+.15),(height-.13,'oldstone',thickness+.24)):
        f.box(mat,0,0,z,length,width,.22,.015,True if mat=='oldstone' else False)
    f.socket('passage',0,0,0)
    f.socket('bearing',-half,0,0,pi)
    f.socket('bearing',half,0,0)
