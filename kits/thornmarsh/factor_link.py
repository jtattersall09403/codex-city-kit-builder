"""A short masonry screen joining the merchant arch to a party pier.

Length is measured between the two bearing planes. The screen is solid
above an open crossing and can seat against existing masonry at each end.
Keep doors and the descending stair outside the support envelopes.
"""
from math import cos, sin, pi, isfinite, ceil


def _shoulder(f, mat, y, width, zlo, zhi, strips, *, flat_bottom=False,
              collide=False, bevel=0):
    """Keep a continuous weathering band along a measured lowered shoulder.

    In the sloping strip a solid loft carries the same plan as the regular
    cap. Collision boxes use conservative bounded horizontal sections; the
    non-walkable top differs from the visual plane by at most strip slope *
    one section width. A roof interface is independently checked on assembly.
    """
    for x,X,drop,Drop in strips:
        if X<=x+1e-6:continue
        if abs(drop-Drop)<1e-8:
            top=zhi-drop
            bottom=zlo if flat_bottom else zlo-drop
            f.box(mat,(x+X)/2,y,(top+bottom)/2,X-x,width,
                  top-bottom,bevel,collide)
        else:
            plan=[(x,y-width/2),(X,y-width/2),(X,y+width/2),(x,y+width/2)]
            drops=(drop,Drop,Drop,drop)
            f.loft(mat,[[(u,v,zlo if flat_bottom else zlo-d)
                       for (u,v),d in zip(plan,drops)],
                        [(u,v,zhi-d) for (u,v),d in zip(plan,drops)]],wrap=False)
            if collide:
                n=max(1,ceil(abs(drop-Drop)/.04))
                for i in range(n):
                    a,b=i/n,(i+1)/n
                    lo=x+(X-x)*a;hi=x+(X-x)*b
                    d0=drop+(Drop-drop)*a;d1=drop+(Drop-drop)*b
                    top=zhi-max(d0,d1)
                    bottom=zlo if flat_bottom else zlo-min(d0,d1)
                    if top>bottom+1e-6:f.hit((lo+hi)/2,y,(top+bottom)/2,
                                              hi-lo,width,top-bottom)


def link(f, length, thickness=.7, height=7.4, *, west_shoulder=None):
    if not isfinite(length) or not 3.2 <= length <= 6.4:
        raise ValueError('Link needs a 3.2–6.4 m bearing span')
    if not .58 <= thickness <= 1.2 or not 5 <= height <= 8.:
        raise ValueError('Link section outside tested size')
    # Centre the passage under the span. Piers bear from the floor,
    # full-width haunches carry the breastwork.
    half=length/2
    strips=None
    if west_shoulder is not None:
        low,flat,taper=map(float,west_shoulder)
        if not all(isfinite(v) for v in (low,flat,taper)) or not 5.95<=low<height-.05 or min(flat,taper)<.2 or flat+taper>length/2-.7:
            raise ValueError('West shoulder outside bearing/cornice limits')
        drop=height-low
        strips=[(-half,-half+flat,drop,drop),(-half+flat,-half+flat+taper,drop,0.),
                (-half+flat+taper,half,0.,0.)]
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
    if strips is None:
        f.box('ochre',0,0,(crest+height-.26)/2,length,thickness,height-.26-crest,0,True)
    else:
        _shoulder(f,'ochre',0,thickness,crest,height-.26,strips,flat_bottom=True,collide=True)
    for turn in (0,pi):
        with f.at(a=turn):
            f.arch('oldstone',0,-thickness/2-.09,spring,r,.245,.18,12 if f.lod else 18,rise=rise)
            # Match the shop cornice and the short vault's geometric vent
            # panels. Keep the niches shallow and the high band continuous.
            for z,mat,h,d in ((6.67,'patina',.126,.16),(6.811,'madder',.16,.125),
                               (6.932,'bronze',.084,.145)):
                if z+h/2 < height-.3:
                    if strips is None:
                        f.box(mat,0,-thickness/2-.035,z,length,d,h,.009)
                    else:
                        oriented=strips if turn==0 else [(-X,-x,D,d0) for x,X,d0,D in strips[::-1]]
                        _shoulder(f,mat,-thickness/2-.035,d,z-h/2,z+h/2,oriented,bevel=.009)
            if height>6.6:
                for x in (-.69,0.,.69):
                    z=5.75; radius=.24
                    outer=[(x-radius-.058,z-.13),(x+radius+.058,z-.13),(x,z+.33)]
                    inner=[(x-radius,z-.08),(x+radius,z-.08),(x,z+.24)]
                    f.slab('oldstone',outer,-thickness/2-.075,.09)
                    f.slab('shadow',inner,-thickness/2-.09,.038)
    for z,mat,width in ((height-.255,'patina',thickness+.15),(height-.13,'oldstone',thickness+.24)):
        if strips is None:
            f.box(mat,0,0,z,length,width,.22,.015,True if mat=='oldstone' else False)
        else:
            _shoulder(f,mat,0,width,z-.11,z+.11,strips,collide=mat=='oldstone',bevel=.015)
    f.socket('passage',0,0,0)
    f.socket('bearing',-half,0,0,pi)
    f.socket('bearing',half,0,0)
