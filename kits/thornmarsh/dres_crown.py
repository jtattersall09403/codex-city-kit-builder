"""Independent tapered stone pylon, local -Y street face and a level passage.
The gold-coloured bronze wings are crest masonry, independent of heraldry.
"""
from math import pi, sin
from dres_bay import BATTER, _skin

DEPTH = 4.8
SPRING = 2.38
PEAK = 6.8


def _bore(z):
    return 1.55*(1-(max(0.,z-SPRING)/(PEAK-SPRING))**1.9)


def _shell(f):
    n = 8 if f.lod else 16
    cuts = [0,.38,.83,SPRING]+[SPRING+(PEAK-SPRING)*i/n for i in range(1,n+1)]
    def section(z, a):
        b = 3-.125*z
        d = BATTER*z
        return [(a,d,z),(b,d,z),(b,DEPTH-d,z),(a,DEPTH-d,z)]
    for s in (-1,1):
        # The arch curves through the full depth. A solid course bridges
        # both halves above the seam, closing any view to the sky.
        f.loft('plaster',[[(s*x,y,z) for x,y,z in section(z,_bore(z))][::s]
                          for z in cuts])
        for z,h in zip(cuts,cuts[1:]):
            a = _bore((z+h)/2)
            b = 3-.125*(z+h)/2
            f.hit(s*(a+b)/2, DEPTH/2,(z+h)/2,b-a,DEPTH-BATTER*(z+h),h-z)
    f.loft('plaster',[section(z,-3+.125*z) for z in (PEAK,8.15,9.57)])
    f.hit(0,DEPTH/2,8.18,4.,3.33,2.8)
    # No external step. The adjacent pavement terminates at the mouth.
    f.loft('oldstone',[[(-1.61,0,z),(1.61,0,z),(1.61,DEPTH,z),(-1.61,DEPTH,z)]
                        for z in (-.18,0)])
    f.hit(0,DEPTH/2,-.09,3.22,DEPTH,.18)


def _facing(f):
    n = 7 if f.lod else 13
    for s in (-1,1):
        # Staged archivolt. A recessed dark band between the returning
        # intrados and pale outer hood, with raised alternating voussoirs.
        for material,lo,hi,projection in [('oldstone',-.045,.165,.355),
                                         ('shadow',.15,.315,.133),
                                         ('bronze',.274,.33,.215),
                                         ('ivory',.322,.607,.285)]:
            def pt(i,d):
                t = i/n
                return (s*(1.55+d)*(1-t**1.9),SPRING+(PEAK-SPRING+1.34*d)*t)
            for i in range(n):
                q = [pt(i,lo),pt(i,hi),pt(i+1,hi),pt(i+1,lo)]
                d = projection+(.029*sin(4*i) if material=='ivory' else 0.)
                _skin(f,material,q[::s],d,d+.093)
            _skin(f,material,[(s*(1.55+lo),0),(s*(1.55+hi),0),pt(0,hi),pt(0,lo)][::s],
                  projection,projection+.053)
        f.hit(s*1.836,-.022,1.19,.671,.428,2.38)
        for row in range(2):
            f.box('splash',s*2.557,-.032,.194+row*.386,.816,.355,.385,.014,exposed=True)
        f.box('ivory',s*2.536,-.04,.839,.791,.472,.149,.016,drip=True)
        for x,z,r in [(2.39,2.89,.118),(1.541,6.73,.164),(.786,8.476,.177),(1.34,8.476,.177)]:
            _skin(f,'shadow',[(s*(x-r),z),(s*(x+r),z),(s*x,z+.49)][::s],.037,.086)
        # Struck bronze studs at the ends of the red crown course.
        if not f.lod:
            for j in range(5):
                f.box('bronze',s*(.218+.355*j),.696,9.667,.085,.162,.132,.009)
    _skin(f,'bronze',[(0,7.76),(.319,8.418),(0,9.086),(-.319,8.418)],.122,.192)
    _skin(f,'shadow',[(0,7.975),(.161,8.418),(0,8.842),(-.161,8.418)],.151,.1)


def _crest(f):
    for z,w,m,h in [(9.453,3.96,'ivory',.169),(9.663,3.82,'madder',.262),
                    (9.863,4.02,'bronze',.181),(10.02,3.91,'oldstone',.151)]:
        f.box(m,0,DEPTH/2,z,w,w-.43,h,.016)
    f.hit(0,DEPTH/2,9.735,3.98,3.55,.709)
    with f.at(0,DEPTH/2,10.08):
        f.box('bronze',0,0,.405,.628,.718,.892,.046,True)
        for s in (-1,1):
            def slab(m,points,y,d):
                f.slab(m,[(s*x,z) for x,z in points][::s],y,d)
            # Two swept vanes lap onto the central boss. Stepped feathers
            # below the vane and a raised spine keep the tips legible.
            slab('bronze',[(.15,.492),(2.115,1.025),(2.345,1.591),(.15,.983)],0,.456)
            f.hit_beam((s*.16,0,.724),(s*2.207,0,1.313),.449,.501)
            for i in range(4):
                x = .278+.432*i
                h = .504+.271*(x-.15)
                slab('bronze',[(x,h-.272),(x+.332,h-.19),(x+.462,h+.246),(x,h+.129)],0,.333)
            for side in (-1,1):
                slab('shadow',[(.36,.741),(2.049,1.199),(2.111,1.346),(.36,.87)],side*.228,.063)
                if not f.lod:
                    for i in range(4):
                        x = .484+.437*i
                        h = .83+.273*(x-.36)
                        slab('bronze',[(x,h-.146),(x+.087,h-.12),(x+.145,h+.062),(x+.055,h+.034)],
                             side*.25,.079)
            f.slab('bronze',[(0,.379),(.416,.849),(0,1.349),(-.416,.849)],s*.257,.291)
            f.slab('shadow',[(0,.613),(.211,.864),(0,1.127),(-.211,.864)],s*.413,.067)


def crown(f):
    _shell(f)
    _facing(f)
    with f.at(0,DEPTH,0,pi):
        _facing(f)
    _crest(f)
    f.socket('street',0,0,0)
    f.socket('court',0,DEPTH,0,pi)
