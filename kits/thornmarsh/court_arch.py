"""Stone barrel under the right-hand shop roof. Nominal bay 9.6 x 9.6 m."""
from math import sin, cos, pi
import fittings


def vault(f, *, deep=True, single=False):
    # At the shop joint the party wall occupies 190 mm of the bay.
    # Front and rear springers sit inside the footprint of the last roof.
    depth = (3.2 if single else 9.6) if deep else 1.6
    half, radius = 4.61, 3.89
    spring, rise = (3.53, 2.34) if deep else (2.79, 1.81)
    top = 6.81 if deep else 5.32
    n = 9 if f.lod else 21
    arc = [(radius*cos(i*pi/(2*n)), spring+rise*sin(i*pi/(2*n))) for i in range(n+1)]
    for side in (-1,1):
        def section(x,z):
            return [(side*u,y,z) for u,y in
                    ((x,0),(half,0),(half,depth),(x,depth))][::side]
        stations = [(radius,-.12),*arc]
        f.loft('oldstone',[section(x,z) for x,z in stations])
        for (x,z),(u,h) in zip(stations,stations[1:]):
            lip=(x+u)/2
            f.hit(side*(half+lip)/2,depth/2,(z+h)/2,half-lip,depth,h-z)
    crest=spring+rise
    f.box('ochre',0,depth/2,(crest+top)/2,2*half,depth,top-crest+.007,0,True)
    if deep:
        f.box('splash',half+.095,depth/2,3.37,.19,depth,6.84,.008,True)
    for y,turn in ((0,0),(depth,pi)):
        with f.at(y=y,a=turn):
            for side in (-1,1):
                for z,h,w,d,m in [(.289,.685,.742,.59,'splash'),(.68,.124,.774,.621,'bronze'),
                                   ((spring+.49)/2,spring-.88,.654,.481,'patina'),
                                   (spring-.244,.216,.727,.583,'basalt'),
                                   (spring-.076,.163,.824,.689,'ivory')]:
                    f.box(m,side*4.216,0,z,w,d,h,.016)
                with f.at(side*4.216,-.233,2.3):
                    fittings.lamp(f)
            for r,t,dy,d,m in [(radius-.038,.338,-.042,.472,'patina'),
                              (radius+.30,.075,-.046,.35,'bronze'),
                              (radius+.375,.181,0,.366,'ivory')]:
                f.arch(m,0,dy,spring,r,t,d,19,rise=rise+r-radius,key=m=='patina')
            f.box('oldstone',0,-.032,top-.095,2*half,.366,.193,.016,drip=True)
            if deep:
                for side in (-1,1):
                    for j in range(3):
                        x=side*(2.87+.52*j)
                        z=top-.57
                        f.slab('bronze',[(x-.22,z-.22),(x+.22,z-.22),(x,z+.204)],-.021,.069)
                        f.slab('shadow',[(x-.157,z-.161),(x+.157,z-.161),(x,z+.13)],-.051,.031)
    if deep and not single:
        for y in (3.2,6.4):
            f.arch('basalt',0,y,spring,radius-.088,.196,.347,19,rise=rise-.088)
            for s in (-1,1):
                f.box('basalt',s*radius,y,spring/2,.179,.349,spring,.015,True)
    f.socket('entry',0,0,0)
    f.socket('exit',0,depth,0,pi)
