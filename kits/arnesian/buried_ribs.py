"""Blind niche and through rib. Independent foundation stones, local front -Y.

Distances are metres. The origin is the centre of the foot at the floor.
The spring is the nominal abacus plane. Each half ends on a shared mitre.
"""
from math import cos, isfinite, sin, tau
from random import Random

import bearing_stock
import weathering


def _limits(**ranges):
    for name, (value, lo, hi) in ranges.items():
        if not isfinite(value) or not lo <= value <= hi:
            raise ValueError(f'{name} must be between {lo} and {hi} m')


def _point(r, spring, rise, side, t, q, y):
    # The Dres lancet station equation, with the street wall's batter removed.
    # Moving both the rise and radius by q preserves a pointed crown mitre.
    return (side * (r+q)*(1-t**1.87), y, spring+(rise+q)*t)


def _ring(f, material, r, spring, rise, width, face, back, rng, wear, *, fluted=False):
    """Recess a continuous bearing behind the joints of individual voussoirs."""
    n = 7 if fluted else 6
    stations = 4 if f.profile == 'game' else 12
    spacing = .020
    for side in (-1, 1):
        def section(t, profile):
            return [_point(r, spring, rise, side, t, q, y) for q, y in profile[::side]]

        # One dark bed seals vertical joints. Leave a shoulder behind each
        # visible edge and join the two haunches on their centre plane.
        bed = [(spacing,face+.038),(width-spacing,face+.038),
               (width-spacing,back-.038),(spacing,back-.038)]
        length = (12 if fluted else 10) if f.lod else n*stations
        if f.lod:
            # Keep a narrow 3-station joint in the continuous low cut.
            # A plain sweep loses the radial shadows and all measured teeth.
            low = []
            for i in range(4*n+1):
                k = i%4
                t = ((i//4)+(0,.065,.5,.935)[k])/n
                recess = (.009 if fluted else .012) if k==0 and 0<i<4*n else 0
                nose = face+.007+recess
                low.append(section(t,[(recess,nose),(width-recess,nose),
                                      (width,back),(0,back)]))
            f.loft(material,low,wrap=True)
        else:
            f.loft(material,[section(j/length,bed) for j in range(length+1)],wrap=True)

        for i in range(0 if f.lod else n):
            tooth = rng.uniform(.003,.016)*wear
            phase = rng.uniform(0,6.28)
            rings = []
            for k in range(stations+1):
                end = k in (0,stations)
                # Tighten the arris over the last 11–17 mm of each joint.
                # A bevel spread over the entire end facet shows as a scallop
                # on the intrados. Keep the apex mitre and seating axis intact.
                lip = .055
                u = 0 if k==0 else 1 if k==stations else lip+(1-2*lip)*(k-1)/(stations-2)
                t = (i+u)/n
                edge = (.008 if fluted else .013) if end and t not in (0.,1.) else 0
                disturbance = wear*(.003*sin(t*69+phase)+.002*cos(t*46+phase))
                nose = face+edge+tooth+disturbance
                h = .017+disturbance
                a,b = edge, width-edge
                profile = [(a+h,nose),(b-h,nose),(b,nose+h),(b,back-edge-h),
                               (b-h,back-edge),(a+h,back-edge),(a,back-edge-h),(a,nose+h)]
                rings.append(section(t,profile))
            f.loft(material,rings,shift=(phase%1,tooth*34),wrap=True)

        if fluted:
            for q in (.083,width-.083):
                # Raised ribs return around the shaft. Keep both rolls in the
                # low cut so the pair retains its shadow and edge silhouette.
                count = 5 if f.lod else 8 if f.profile=='game' else 16
                rings = []
                for i in range(length+1):
                    t = i/length
                    rad = .058+wear*.0025*cos(47*t+q*33)
                    profile = [(q+rad*cos(j*tau/count),
                                face+.020+rad*sin(j*tau/count)) for j in range(count)]
                    rings.append(section(t,profile))
                f.loft(material,rings,wrap=True)


def _pier(f, spring, width, depth, rng, wear):
    """Stepped post, with two engaged rolls facing the chamber."""
    cap = width+.112
    f.box('ivory',0,0,.115,cap,depth+.12,.230,.021)
    f.box('ivory',0,0,.279,width+.055,depth+.065,.113,.014)
    # A second shoulder carries the engaged shafts at the toe.
    for sign in (-1,1):
        x=sign*(width*.5-.083)
        for z,h,w,d in [(.104,.208,.184,.154),(.267,.13,.168,.122),(.388,.126,.155,.113)]:
            f.box('ivory',x,-depth/2,z,w,d,h,.015)
    stop = spring-.251
    bearing_stock.core(f,width,depth,.308,stop+.034,stone='ivory')
    lo = .329
    count = round((stop-lo)/.348)
    for i in range(count):
        hi = stop if i==count-1 else .329+(stop-.329)*(i+1)/count+rng.uniform(-.03,.03)
        loss = rng.uniform(.006,.021)*wear
        f.box('ivory',0,loss/2,(hi+lo)/2,width,depth-loss,hi-lo+.004,.015)
        lo = hi
    for sign in (-1,1):
        x = sign*(width*.5-.083)
        f.turn('ivory',x,-depth*.5+.012,[(.418,.070),(.469,.069),(.49,.059),
                                       (stop-.086,.059),(stop-.041,.069),(stop+.016,.07)],10)
        f.box('ivory',x,-depth*.5,stop+.062,.146,.146,.139,.014)
        f.box('ivory',x,-depth*.5,spring-.034,.167,.165,.122,.014)
    f.box('ivory',0,0,stop+.043,width+.054,depth+.09,.112,.015)
    f.box('ivory',0,0,stop+.135,cap-.045,depth+.047,.088,.01)
    f.box('ivory',0,0,spring-.031,cap,depth+.12,.100,.017)
    for a,b,w,d in [(0,.45,cap,depth+.154),(.45,stop,width,depth+.105),
                   (stop,spring,cap,depth+.164)]:
        f.hit(0,0,(a+b)/2,w,d,b-a)
    f.socket('rib_bed',0,0,spring)


def rib(f, span=2.2, spring=2.1, rise=1.26, depth=.52, *, seed=3, wear=.52):
    """Pale Ayleid pointed rib. Span measures the clear opening at the foot."""
    _limits(span=(span,2.,2.8),spring=(spring,2.,2.7),rise=(rise,1.2,1.84),
            depth=(depth,.46,.68),wear=(wear,0.,1.))
    rng = Random(seed)
    width = .338
    r = (span+.112)/2
    for side in (-1,1):
        x = side*(r+width/2)
        with f.at(x):
            _pier(f,spring,width,depth,rng,wear)
        # The collision chords stop inside the impost and overlap at the apex.
        def centre(t):
            return _point(r,spring,rise,side,t,width/2,0)
        for i in range(4):
            a = centre(i/4)
            b = centre((i+1)/4)
            start = [v-(w-v)*.07 for v,w in zip(a,b)]
            end = [w+(w-v)*.07 for v,w in zip(a,b)]
            f.hit_beam(start,end,width,depth+.046)
    _ring(f,'ivory',r,spring,rise,width,-depth/2,depth/2,rng,wear,fluted=True)
    f.socket('rib_crown',0,0,spring+rise+width)


def _leaf(f, sill, radius):
    """Blind raised stone on the back. Endpoints fit within the archivolt."""
    count = 10 if f.lod else 18
    rings = []
    for i in range(count+1):
        t = i/count
        x = .009+radius*(1-abs(2*t-1)**1.87)
        z = sill+.13+1.056*t
        nose = -.158-.028*sin(t*tau*.5)
        profile = [(-x,-.123),(-.92*x,nose),(0,nose-.017),(.92*x,nose),(x,-.123),
                   (x,-.018),(-x,-.018)]
        rings.append([(u,y,z) for u,y in profile])
    f.loft('basalt',rings,wrap=True)


def niche(f, width=2.30, sill=.72, spring=1.32, *, seed=7, wear=.78):
    """Velothi nested recess. No offerings, scripted activation or emitters."""
    _limits(width=(width,2.18,2.58),sill=(sill,.64,.89),spring=(spring,1.3,1.62),
            wear=(wear,0.,1.))
    rng=Random(seed)
    top=spring+1.748
    # Hidden mortar behind alternate courses. Each course keys into the core.
    f.box('basalt',0,.25,top/2,width-.034,.37,top,.014)
    # A single soot-dark back slab fills the centre. The relief keys into it.
    f.box('basalt',0,.001,(sill+spring+1.08)/2,width-1.00,.163,
          spring+1.09-sill,.015)
    f.hit(0,.17,top/2,width,.53,top)
    for i in range(8):
        z=top*(i+.5)/8
        n = 2+i%2
        for j in range(n):
            face = -.048-rng.uniform(.002,.024)*wear
            f.box('basalt',width*((j+.5)/n-.5),(face+.154)/2,z,
                  width/n-.004,.154-face,top/8-.004,.014)
    for i in range(2):
        h=(sill-.136)*.5
        n = 3-i
        for j in range(n):
            x=(j+.5-n/2)*width/n
            weathering.block(f,'basalt',x,-.165,h*(i+.5),width/n-.004,.525,h+.006,.018,
                             (-1 if x<0 else 1,-1),pitch=.093)
    f.hit(0,-.187,sill/2,width,.53,sill)
    span=width-.708
    for side in (-1,1):
        f.box('basalt',side*(width+span)/4,-.20,sill-.066,(width-span)/2,.51,.148,.015)
        f.box('patina',side*span/4,-.242,sill-.068,span/2-.003,.748,.146,.019)
    f.hit(0,-.242,sill-.068,span,.748,.146)
    with f.at(0,-.236):
        bearing_stock.core(f,span,.712,sill-.163,sill-.027,inset=.024)
    # Interlocked facings. The second ring is farther forward than the first.
    r=width/2-.537
    for radius,thick,rise,face in ((r,.229,1.04,-.338),
                                                (r+.222,.261,1.238,-.452)):
        for side in (-1,1):
            x=side*(radius+thick*.5)
            h=(spring-sill)/2
            for i in range(2):
                f.box('basalt',x,(face+.04)/2,sill+(i+.5)*h,thick,.04-face,h+.008,.019)
            f.box('basalt',x,(face+.005)/2,spring-.029,thick+.047,.074-face,.098,.014)
        _ring(f,'basalt',radius,spring,rise,thick,face,.043,rng,wear)
    for side in (-1,1):
        f.box('basalt',side*(r+.247),-.233,spring-.03,.51,.56,.127,.017)
        f.hit(side*(r+.247),-.193,(sill+spring+.85)/2,.49,.498,spring+.85-sill)
    f.hit(0,-.162,spring+1.15,width-.286,.458,.607)
    _leaf(f,sill,r*.394)
    f.socket('sill',-.277,-.371,sill+.005)
