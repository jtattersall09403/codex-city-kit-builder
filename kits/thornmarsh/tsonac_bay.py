"""Tsonac market entrance stonework. Metres. Open through both ends.

The shell owns floor and any inner doors. Hold a 6.4 m pitch across X,
spring the vault from a 2.4 m long bed, face the market towards -Y.
The ridge fin and open-jawed river mask are architectural carving.
"""
from math import pi, sin, cos
from weathering import silt_line


def hook(f, x, z, sign):
    """Inward stepped scroll, leaving the dark ground visible down the cut."""
    f.box('basalt', x, -.12, z, .83, .29, .64, .022)
    path = [(-.36, .26), (.35, .26), (.35, -.25),
            (-.22, -.25), (-.22, .072), (.145, .072), (.145, -.079)]
    for i, ((a,b),(c,d)) in enumerate(zip(path,path[1:])):
        f.box('patina', x+sign*(a+c)/2, -.275, z+(b+d)/2,
              abs(c-a)+(.09 if a == c else .01), .14-.004*i,
              abs(d-b)+(.09 if b == d else .01), .01)


def mask(f):
    """A projecting pair of jaws. Recessed teeth return into a dark throat."""
    b = f.box
    b('patina',0,-.16,4.38,1.26,.51,1.21,.095)
    b('basalt',0,-.39,4.13,.87,.29,.45,.023)
    b('patina',0,-.47,3.91,.78,.65,.17,.04)
    b('patina',0,-.49,4.41,.97,.74,.31,.042)
    b('bronze',0,-.791,4.49,.78,.19,.117,.023)
    b('patina',0,-.46,4.684,.52,.42,.33,.045)
    for side in (-1,1):
        x = side*.455
        f.beam('patina',(x,-.29,4.68),(x,-.569,4.68),.44,rounds=12)
        f.beam('quarry',(x,-.55,4.68),(x,-.601,4.68),.274,rounds=12)
        if not f.lod:
            f.beam('bronze',(x,-.576,4.68),(x,-.63,4.68),.112,rounds=10)
            b('basalt',side*.235,-.86,4.39,.145,.044,.082,.01)
            for i in range(3):
                depth = .22 if i==2 else .118
                x=side*(.071+.139*i)
                # Hexagonal stone pegs. Keep the tip blunt and the root
                # embedded in the overbite, with the point tipped out.
                f.loft('quarry', [[(x+r*cos(k*pi/3), y+r*sin(k*pi/3), z)
                                   for k in range(6)]
                                  for y,z,r in ((-.82,4.27-depth,.014),(-.793,4.289,.069))])
        f.beam('patina',(side*.18,-.357,4.81),(side*.855,-.303,5.056),.18,.48,.026)
        for i in range(5):
            angle = .27+i*.265
            dx,dz = side*cos(angle),sin(angle)
            def pt(r,y):
                return (dx*r,y,4.312+dz*r)
            f.beam('patina',pt(.41,-.137),pt(1.34,-.123),.234,.26,.02)
            if not f.lod:
                f.beam('quarry',pt(.765,-.259),pt(1.245,-.246),.117,.054,.009)
                f.beam('bronze',pt(1.26,-.25),pt(1.33,-.25),.208,.05,.009)
        f.beam('bronze',(side*.56,-.12,4.19),(side*.56,-.351,4.19),.25,rounds=10)


def crown(f):
    """Segmental barrel with a recessed continuous bed behind the ring joints."""
    b = f.box
    n = 14 if f.lod else 32
    # Slab accepts a convex perimeter in XZ. Back the facing stones with
    # one uninterrupted tympanum so the through route stays fully shaded.
    f.slab('oldstone',[(2.92*cos(i*pi/n),3.52+2.23*sin(i*pi/n))
                       for i in range(n+1)],1.205,2.39)
    f.arch('basalt',0,1.20,3.54,2.79,.27,2.43,21,rise=2.08,key=False)
    f.arch('patina',0,.025,3.54,2.62,.41,.344,19,rise=1.9)
    # Stepped winged crest socketed into the keystone.
    b('patina',0,.178,5.91,.323,.5,.79,.023)
    b('bronze',0,.15,6.3,.49,.37,.24,.024)
    for s in (-1,1):
        for i in range(3):
            b('patina',s*(.344+.271*i),.165,6.31+.091*i,.32,.283,.221,.018)
            b('quarry',s*(.344+.271*i),.016,6.31+.091*i,.23,.061,.092,.008)
        # Shelf and outer bracket carried by the impost below.
        b('basalt',s*2.447,.072,3.89,1.21,.405,.727,.024)
        hook(f,s*2.62,3.886,s)
        b('patina',s*2.244,.094,4.285,1.123,.46,.133,.021)
        if not f.lod:
            for i in range(4):
                x = 1.03+.195*i
                h = .36+.28*(3-i)
                b('basalt',s*x,.008,3.55+h/2,.18,.103,h,.012)
    mask(f)


def porch(f):
    """Open arcade end. Clear centre 3.2 x 2.7 m on both mesh streams."""
    b = f.box
    for s in (-1,1):
        x = s*2.437
        f.hit(x,1.132,1.447,1.434,2.56,3.09)
        b('oldstone',x,1.20,1.426,1.09,2.28,2.904)
        b('splash',x,1.105,.158,1.45,2.594,.542,.026,exposed=True)
        b('patina',x,1.123,.512,1.391,2.53,.179,.019)
        with f.at(x,0,0,pi):
            silt_line(f,.686,.192,41+11*s)
        if f.lod:
            b('oldstone',x,1.16,1.614,1.21,2.44,2.052)
        else:
            for j in range(6):
                m='basalt' if j<2 else 'patina'
                b(m,x,1.177, .764+j*.341,1.24,2.49+.02*sin(j*7+s),.338,.019)
            for edge in (-1,1):
                b('basalt',x+edge*.518,-.105,1.622,.163,.129,2.09,.02)
            for i in range(2):
                hook(f,x,1.166+i*.839,s*(-1)**i)
        b('basalt',x,1.14,2.718,1.393,2.592,.197,.028)
        b('patina',x-s*.097,1.11,2.884,1.707,2.617,.164,.02)
    b('basalt',0,1.101,3.167,6.358,2.619,.45,.02)
    b('patina',0,1.079,3.45,6.389,2.708,.2,.022)
    if not f.lod:
        for i in range(-7,8):
            b('patina',i*.409,-.211,3.159,.357,.103,.276,.016)
            b('quarry',i*.409,-.27,3.159,.145,.043,.124,.009)
    f.hit(0,1.1,3.20,6.36,2.61,.77)
    # A stepped collision cover follows the barrel and leaves the route open.
    for i in range(5):
        w = 6.06*(1-((i+.5)/5)**2)**.5
        f.hit(0,1.15,3.775+.47*i,w,2.56,.47)
    crown(f)
    f.socket('passage',0,0,0)
    f.socket('passage',0,2.4,0,pi)
