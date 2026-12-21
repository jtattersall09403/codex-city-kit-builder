"""Arnesian six-rise shore stair and mooring. +Y runs out to the river.

Origin is the brink of the upper walk, at the surveyed water datum.
A re-fit changes the bottom landing and the bed. The upper walk stays put.
"""
from math import pi, sin

import boarding
from fibre_stock import seizing, strand
import marshboats
from stone import _ashlar
import waterside
from worked import mooring_post

WIDTH = 3.60
GOING = .338
WALK = 1.50
EDGE = 3.15
REACH = EDGE + .827
PILE_Y = EDGE - .18


def rises(water):
    if not -.045 <= water <= .05:
        raise ValueError('Stair needs a different number of rises')
    return (WALK - .468 - water) / 6


def course(f, y0, y1, top, height, offset, material):
    seams = (-WIDTH/2, -.58+offset, .58+offset, WIDTH/2)
    with f.at(a=pi):
        for left,right in zip(seams,seams[1:]):
            x = (left+right)/2
            _ashlar(f, -x, -(y0+y1)/2, top-height/2,
                    right-left, y1-y0, height, .012, -1 if x>0 else 1, material)


def wave(f, span, cycles):
    """Short relief on the green cheek return. The nosing faces local -Y."""
    f.box('malachite',0,.008,0,span,.054,.201,.009)
    rings = []
    n = (8 if f.lod else 16 if f.profile=='game' else 44)*cycles
    for i in range(n+1):
        x = (i/n-.5)*(span-.018)
        z = .048*sin(i/n*cycles*2*pi)
        edge = [(-.009,-.022),(-.009,.022),(-.036,.022),(-.036,-.022)]
        if not f.lod:
            edge = [(-.009,-.022),(-.009,.022),(-.031,.022),(-.039,.014),
                    (-.039,-.014),(-.031,-.022)]
        rings.append([(x,y,z+h) for y,h in edge])
    f.loft('ironred',rings,wrap=True)


def stair(f, bed, water=0.):
    rise = rises(water)
    if not -4 <= bed <= water-.45:
        raise ValueError('Out of foundation range')
    low = water + .468
    # Battered work would foul the logs. Keep the coping proud of the plinth.
    f.box('basalt', 0, (EDGE-1.6)/2, (low-.316+bed)/2,
          WIDTH-.09, EDGE+1.51, low-.316-bed, .027)
    course(f,-1.60,EDGE-.022,low-.166,.177,-.15,'basalt')
    for j in range(7):
        start = -1.6 if j==0 else (j-1)*GOING
        end = j*GOING if j<6 else EDGE
        top = WALK - j*rise
        # Backs overlap the bed. Each nose overhangs its support.
        if j<6:
            h = top-low
            f.box('basalt',0,(start+end)/2,low-.17+h/2,
                  WIDTH-.042,end-start-.012,h+.012,.008)
        course(f,start,end,top,.176,(-1)**j*.155,'patina' if j>=5 else 'freestone')
        f.hit(0,(start+end)/2,(top+bed)/2,WIDTH,end-start,top-bed)
    # Painted cheek bands return down the sides of the stairs.
    for s in (-1,1):
        x = s*1.58
        for j in range(3):
            start = (j*2-1)*GOING if j else -1.6
            end = (j*2+1)*GOING
            base = WALK-(2*j+1)*rise-.024
            crown = WALK-2*j*rise+.355
            depth = end-start
            y = (start+end)/2
            f.box('basalt',x,y,(base+crown-.15)/2,.422,depth,crown-.15-base,.014)
            f.box('ironred',x,y,crown-.125,.428,depth,.065,.008)
            f.box('freestone',x,y,crown-.054,.44,depth,.108,.012)
            if j==2:
                with f.at(x,end,crown-.263,pi):
                    wave(f,.426,2)
                with f.at(x+s*.211,y-.009,crown-.263,s*pi/2):
                    wave(f,depth-.024,3)
            f.hit(x,y,(base+crown)/2,.44,depth,crown-base)
    f.socket('walk',0,-1.60,WALK,-pi/2)
    f.socket('landing',0,EDGE,low,pi/2)


def berth(f, bed, water=0.):
    """Two through-posts and paired painters, clear of the central shoe."""
    low = water + .468
    with f.at(0,REACH,water):
        marshboats.raft(f)
        # Return both mat edges under the cross-trees. Stop on either
        # side of the boarding rail to leave the tread bedding intact.
        for side in (-1,1):
            spans = [(-1.405,1.405)] if side==1 else [(-1.405,-.57),(.57,1.405)]
            for start,end in spans:
                path = [(start+(end-start)*i/9,side*.722,.151) for i in range(10)]
                if f.lod:
                    f.beam('cord',path[0],path[-1],.042,rounds=6)
                else:
                    strand(f,path,.022,running=True,sides=10)
    with f.at(0,EDGE,low):
        boarding.shoe(f,True)

    def place(key,x,y,z,angle):
        with f.at(x,y,z,angle):
            waterside.fitted(key)(f)

    for s in (-1,1):
        x = s*1.48
        crown = low+.704
        mooring_post(f,'drift',x,PILE_Y,low,shaft=.113,head=.144,height=.704,embed=low-bed)
        f.hit(x,PILE_Y,(bed+crown)/2,.256,.256,crown-bed)
        if f.lod:
            f.turn('cord',x,PILE_Y,[(low+.421,.121),(low+.553,.121)],8)
        else:
            seizing(f,x,PILE_Y,low+.421,seat=.089,r=.115,n=3)
        # Replaceable vertical rubbing staves bridge the gap to the first log.
        # Their shoulders sit against the coping. Both iron dogs return into it.
        u = s*1.08
        f.box('oak',u,EDGE+.0105,water+.036,.119,.126,.704,.013)
        for dz in (-.23,.255):
            f.box('iron',u,EDGE-.001,water+dz,.144,.164,.052,.006)
        p = (x,PILE_Y+.106,low+.497)
        q = (s*1.407,REACH-.716,water+.201)
        f.socket('shoreBitt',*p)
        waterside.line(place,p,q,diameter=.044)


def landing(f, *, bed=-1.35, water=0.):
    stair(f,bed,water)
    berth(f,bed,water)
