"""Cargo-turn socket and two crank stations. Metres, water toward local -Y.

Zero is the paving under the pivot. Each cut is a single static pose.
The dropped end of the line and crank retain Blackwood's named sockets.
"""
from math import isfinite, pi, tau

import cranelift
from stone import _ashlar

SEAT = .286
REACH = 4.65
PICK = 3.21
CARRY = 5.11
REST = 4.27


def _stop(f):
    # Knee over an iron shoe. A split bronze key bites into the lower race.
    f.box('iron',0,-1.398,.18,.159,.135,.092,.012)
    f.box('bronze',0,-1.378,.203,.094,.147,.041,.008)
    if not f.lod:
        f.turn('bronze',0,-1.414,[(.218,.031),(.243,.03),(.251,.023)],8,game_error=.002)


def _relief(f,count=3):
    # Read the stepped red river above the lower green course in both cuts.
    f.box('malachite',0,-1.417,.084,count*.944,.061,.127,.009)
    for k in range(count):
        x=(k-(count-1)/2)*.903
        ledge=[(-.446,.062),(-.158,.062),(-.158,.101),(.158,.101),
               (.158,.062),(.446,.062)]
        # Mitred returns give the relief a continuous top without T-junctions.
        rings=[]
        for j,(u,v) in enumerate(ledge):
            turn=[0,-1,-1,1,1,0][j]
            rings.append([(x+u+turn*h,y,v+h) for y,h in
                          ((-1.439,-.016),(-1.439,.016),(-1.462,.016),(-1.462,-.016))])
        f.loft('ironred',rings,wrap=not f.lod)


def _cheeks(f):
    # Keep a dressed stone crown above the panel heads at both cuts.
    for i in range(4):
        with f.at(a=i*pi/2):
            if f.lod:
                for x in (-.716,0,.716):
                    f.box('freestone',x,-.768,.451,.196,.157,.545)
                for x in (-.361,.361):
                    f.arch('freestone',x,-.767,.473,.256,.091,.169,7,.162)
            with f.at(0,.487,.738):
                _relief(f,2)
            f.box('freestone',0,-.923,.889,1.934,.092,.045,.008)


def seat(f):
    """Fixed square bed. Three 160 mm rises on each of the two working faces."""
    f.box('basalt',0,0,.049,2.844,2.844,.222,.016)
    f.hit(0,0,.049,2.864,2.864,.222)
    f.turn('iron',0,0,[(.143,1.367),(.179,1.367),(.197,1.333)],40,game_error=.0027)
    f.turn('bronze',0,0,[(.186,1.338),(.213,1.348),(.235,1.337),(.242,1.308)],
           40,game_error=.0027)
    # Four crossing chords follow the low collar without a full square lip.
    for j in range(4):
        with f.at(a=j*pi/4):
            f.hit(0,0,.193,1.02,2.496,.084)
        with f.at(a=j*pi/2):
            _relief(f)
            for off in (-1,1):
                with f.at(a=off*tau/16):
                    _stop(f)
    for side in (-1,1):
        with f.at(a=0 if side==1 else pi):
            for j,(lo,hi,h) in enumerate(((1.415,2.375,.48),(2.375,2.721,.32),(2.721,3.067,.16))):
                x=(lo+hi)/2
                _ashlar(f,x,.341,h/2-.02,hi-lo+.003,1.308,h+.04,.012,1,
                        'patina' if j else 'freestone')
                f.hit(x,.341,h/2-.02,hi-lo,1.308,h+.04)
            f.socket('crankStand',1.895,.341,.48,pi)
    f.socket('bearing',0,0,SEAT)


def _rig_collision(f,drop):
    # Stock supplies the plinth, mast, drum cheeks and wheel volumes.
    f.hit(0,0,.935,1.642,1.633,.116)
    f.hit(0,.341,1.597,.82,.642,.642)
    f.hit(0,.341,1.597,1.82,.143,.143)
    f.hit(.861,.341,1.787,.076,.114,.519)
    f.hit(1.026,.341,2.003,.39,.128,.128)
    arm=lambda y: 4.545+.36*(.412-y)
    head=arm(-REACH)+.435
    for y,z in ((.412,4.98),(-REACH,head)):
        f.hit(0,y,z,.556,.488,.48)
    end=-REACH+.398
    v=-REACH+1.061
    f.hit_beam((0,.401,arm(.401)),(0,end,arm(end)),.35,.424)
    f.hit_beam((0,-.462,1.81),(0,v,arm(v)-.076),.311,.357)
    for s in (-1,1):
        f.hit_beam((s*.61,-.307,1.061),(s*.194,-.421,2.273),.192,.196)
        f.hit(0,-REACH+s*.223,(drop+head)/2,.062,.062,head-drop)
    f.hit(0,-REACH,drop-.06,.426,.48,.64)
    f.hit(0,-REACH,drop-.641,.142,.432,.54)


def crane(f, *, swing=0., drop=REST):
    """One arrested position. The half-turn crosses local +X, away from boarding."""
    if not isfinite(swing) or not 0<=swing<=pi or not isfinite(drop) or not PICK<=drop<=CARRY:
        raise ValueError('Outside the working arc or lift')
    seat(f)
    with f.at(z=SEAT,a=swing):
        cranelift.davit(f,REACH,drop)
        # Stock hook marks the metal. Reserve an eye centre above its inner curl.
        f.socket('sling',0,-REACH,drop-.803)
        _cheeks(f)
        _rig_collision(f,drop)
