"""Fort Thornmoth's north postern. Local +Y runs to the river.

An Imperial causeway carries the postern over a low bank. The Archwardens
have kept the stone and added a pile-supported walk, a watch lamp and
reed-cord colours at the foremast of a shallow-draught sailing wherry.
"""
from math import pi, sin

import portcraft
import thorn_water
import tidal
import waterside

WATER = thorn_water.WATER
EDGE = 26.
LANDING = EDGE + 4 + 4 + 3.2
WATCH = 'Thornmoth watch boat'
PIER = 'Thornmoth jetty'
# Feet, in local metres. Follow the off-centre boarding shoe. End in the
# well clear of both thwart knees, beneath the high lead of the standing rig.
PATH = [[0,20,0],[0,25.93,0],[0,26.9,-.48],[0,37.174,-.48],
        [0,38.032,-1.032],[-.342,38.68,-1.032],[-.342,39.37,-1.032],
        [-.342,39.89,-1.043],[-.342,40.08,-1.37],[-.342,40.43,-1.37]]


def apron(f):
    """6.65 m of cambered flags with a half-buried breast at the cut bank."""
    from footway import flag
    from random import Random
    r = Random(f.key)
    f.hit(0,3.325,-.21,3.10,6.65,.42)
    f.box('basalt',0,3.325,-.097,3.10,6.65,.128)
    f.box('ashlar',0,2.35,-.312,3.08,4.70,.432,.013)
    # A pier below the last 2 m. The surveyed bank crosses at 25.21
    # on centre, from 25.34 to 25.07 across the full width.
    f.box('splash',0,5.67,-2.31,3.10,1.96,4.36,.014,True)
    with f.at(0,6.65,0,pi):
        tidal.tide(f,0,0,WATER,3.10,r)
    for i in range(9):
        n = 4+i%2
        edges = [-1.55]+[-1.55+3.10*k/n+r.uniform(-.075,.075) for k in range(1,n)]+[1.55]
        for l,h in zip(edges,edges[1:]):
            with f.at((l+h)/2,(i+.5)*6.65/9,r.uniform(.004,.012)):
                flag(f,'wet' if i>6 else 'worn',h-l-.006,6.65/9-.006,
                     track=.8 if abs(l+h)<2 else .33,depth=.083,field=True)
    for s in (-1,1):
        for j in range(4):
            with f.at(s*1.45,2.025+(j+.5)*1.14,0,pi/2):
                tidal.riser(f,'wet',0,0,.089,1.134,.184,.226,r,field=True)


def wherry(f):
    """A reefed spar, two thwarts and reed colours lashed to the existing mast."""
    from estuary import binding
    from marshboats import dugout
    length,beam,_ = portcraft.CRAFT['Wherry']
    dugout(f,length,beam)
    station,span = .309*length,.368*beam
    # Mount both stays on the aft thwart pins. These run a metre higher
    # at the head than the ferry's leads, clear of a standing crew at the
    # gunwale even with 16-unit raster cells and two cells of erosion.
    rise = 1.0
    for side in (-1,1):
        x = side*station
        f.beam('oak',(x,-span,.32),(x,span,.32),.104,.117,.012)
        f.box('drift',x,0,.366,.36,beam*.702,.093,.008)
        for t in (-1,1):
            f.beam('cedar',(x,t*span,.358),(x-.451*side,t*(span+.105),.202),.097,.086,.009)
            f.turn('drift',x,t*span,[(.132,.061),(.528,.059),(.568,.084)],8)
    f.beam('drift',(.318*length,.118,.49),(.318*length,beam*.641,.49),.096,rounds=8)
    for side in (-1,1):
        portcraft.cord(f,(-station,side*.024,4.51+rise),(station,side*span,.493),.038,.088)
    with f.at(-station,0,0):
        f.turn('drift',0,0,[(-.192,.081),(.37,.094),(4.59+rise,.061),(4.744+rise,.034)],8)
        f.beam('oak',(-.314,-.098,1.103),(.31,-.089,3.73),.104,rounds=8)
        binding(f,0,0,.462,.093,3)
        binding(f,0,-.061,2.348,.122,4)
        binding(f,0,0,4.381+rise,.069,3,seat=.046)
    with f.at(-station,0,rise):
        for i,(z,length,drop) in enumerate(((4.664,1.517,.311),(4.301,1.073,.486))):
            binding(f,0,0,z-.052,.064 if i==0 else .070,2)
            # Shallow folds along the fly. The halyard and the two wattle
            # strips run beyond the forestays on the outer face.
            def point(t):
                return (.036+length*t,.024+.364*t+.118*sin(8*t)*t,
                        z-drop*t+.045*t*sin(6*t))
            prev = None
            count = 6 if f.lod else 16
            for j in range(count+1):
                t = j/count
                x,y,h = point(t)
                v = (x,y,h-(.233-.204*t))
                if prev is not None:
                    a,b = prev
                    f.sheet('madder' if i else 'rush',[a,(x,y,h),v,b])
                    f.beam('cord',a,(x,y,h),.016,rounds=5)
                prev = (x,y,h),v
    # A removable inboard tread catches the 333 mm drop from the
    # boarding shoe to the well. Bear both feet on the sealed sole.
    for x in (-.836,.145):
        f.box('oak',x,-.385,.176,.086,.181,.133,.009)
    f.box('drift',-.342,-.385,.259,1.218,.232,.069,.008,True)
    for x in (-.836,.145):
        f.turn('iron',x,-.385,[(.213,.017),(.298,.019)],6)
    f.socket('watch',-.342,0,.124)


def assemble(lib,put):
    """Complete modular installation. Positional offsets are in the fort frame."""
    stock = {}
    portcraft.register_parts(stock)
    stock.update(ThornShoreway=thorn_water._shoreway, Walk=tidal.walk,
                 WatchWherry=wherry, WatchApron=apron)
    def place(key,x,y,z=0,a=0):
        if key.startswith('Painter_'):
            lib[key] = waterside.fitted(key)
        else:
            lib[key] = stock[key]
        put(key,x,y,z,a,section=WATCH if key=='WatchWherry' else PIER)

    place('WatchApron',0,19.35)
    place('ThornShoreway',0,EDGE)
    place('Walk',0,EDGE+6,WATER+1.02)
    def berth(key,x=0,y=0,z=0,a=0):
        place('WatchWherry' if key=='Wherry' else key,x,LANDING+y,WATER+z,a)
    portcraft.landing(berth,craft='Wherry',light=True,host=True)
