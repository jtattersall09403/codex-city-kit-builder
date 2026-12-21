"""Fort Thornmoth's occupied yard at the 0 m door datum, local north +Y.

Lane shoulders own the central 6.16 m. The first course falls from their
outside lip to the service datum. Cut around all four occupied buildings.
"""
from functools import partial
from math import pi, hypot
import numpy as np

from settled_flags import floor
from fibre_stock import striped
from thatching import post_binding
from market_floor import grate
from fittings import hoop

EDGE = 3.4/2 + 1.38
LIP = .092 + .016*1.38
FLAT = 4.15
LENGTH = 19.2


def _ramp(f):
    run = FLAT-EDGE
    slope = hypot(run,LIP)
    axes = np.array(((1.,0.,0.),(0.,run/slope,LIP/slope),(0.,-LIP/slope,run/slope)))
    # lanes.install ends the shoulder hull 1.253 m beyond the core,
    # while its visible skin reaches 1.38 m. Bridge that exact strip
    # with a concealed bearing, including 10 mm overlap at each end.
    gap=1.38-(.597+1.312/2)
    f.hit(0,-run/2-gap/2,-.004,4.8,gap+.020,.229)
    with f.at(z=LIP*.5,axes=axes):
        floor(f,4.8,slope,.196,pitch=(.811,.56),stone='wet',joined=True)


def _patch(f,width,depth,material):
    floor(f,width,depth,.2,pitch=(1.046,.718),stone=material,joined=True)


def _drain(f):
    for i in range(3):
        x=(i-1)*.65
        f.box('basalt',x,0,-.031,.646,.469,.089,.012)
        with f.at(x,0,-.003):
            grate(f)
    for s in (-1,1):
        f.box('patina',0,s*.186,.007,1.99,.101,.049,.012)


def _canopy(f,half,depth):
    """High cloth edge rolled over a transverse spar. Local -Y faces service."""
    for y,z in ((-depth,2.753),(depth,3.225)):
        for x in (-half,half):
            f.box('splash',x,y,.124,.319,.316,.286,.017,True)
            f.beam('drift',(x,y,.213),(x,y,z+.125),.149,rounds=10)
            f.hit(x,y,z*.5,.153,.153,z)
            post_binding(f,x,y,z-.167,.078,4)
            k=1 if x<0 else -1
            f.beam('oak',(x,y,z-.55),(x+k*.539,y,z-.05),.091,.092,.009)
        f.beam('oak',(-half-.147,y,z),(half+.147,y,z),.112,rounds=9)
    for x in (-half,half):
        f.beam('oak',(x,-depth-.041,2.65),(x,depth+.041,3.124),.096,.13,.008)
    count=round(2*half/.342)
    striped(f,count,2*half/count,(depth,3.268),(-depth,2.798))
    # Shield descending rays from treating the shade as an upper walking surface.
    f.hit(0,0,2.85,2*half,2*depth,.45)


def _seized(f):
    """Band-locked confiscation casket on a low pallet, with wire seal."""
    b=f.box
    for x in (-.44,.44):
        b('oak',x,0,.078,.129,1.068,.172,.009)
    for j in range(5):
        b('drift',0,(j-2)*.201,.188,1.411,.194,.073,.009)
    b('cedar',0,0,.6,1.257,.864,.794,.014)
    for s in (-1,1):
        for j in range(4):
            b('oak',0,s*.434,.295+.189*j,1.26,.061,.184,.006)
        b('iron',s*.466,0,.602,.083,.966,.829,.006)
    for j in range(6):
        b('cedar',(j-2.5)*.214,0,1.009,.207,.904,.053,.007)
    for x in (-.466,.466):
        b('iron',x,0,1.044,.084,.957,.043,.006)
    b('iron',0,-.483,.971,.145,.056,.192,.007)
    hoop(f,0,-.527,.901,.063,.025)
    b('madder',0,-.529,.793,.089,.056,.121,.006)
    f.hit(0,0,.522,1.411,1.07,1.064)
    f.socket('bond',0,-1.224,0)


def _drill(f):
    """Straw pell, oak buckler and tied shoulders on a braced cross-tree."""
    b=f.box
    for angle in (0,pi/2):
        with f.at(a=angle):
            b('oak',0,0,.071,1.246,.154,.158,.013)
    for s in (-1,1):
        f.beam('oak',(s*.499,0,.106),(0,0,.76),.105,.103,.013)
    from buckler import shield
    f.turn('drift',0,0,[(.039,.124),(1.981,.076)],20)
    body=[(.723,.211),(1.039,.264),(1.407,.322),(1.526,.197)]
    head=[(1.501,.145),(1.707,.206),(1.881,.175),(1.949,.058)]
    f.turn('straw',0,0,body,40)
    f.turn('wicker',0,0,head,32)
    f.beam('drift',(-.742,0,1.382),(.742,0,1.382),.124,rounds=16)
    # Fit both lips of the binding to the actual taper, including the
    # steep fall over the shoulders. Match distant angular stations.
    for z,section,n in ((.756,body,40),(1.422,body,40),(1.549,head,32)):
        h,r=zip(*section)
        start,end=np.interp([z,z+.05],h,r)
        f.turn('cord',0,0,[(z,start+.013),(z+.05,end+.013)],n)
    with f.at(.372,-.191,1.314,axes=((1,0,0),(0,0,-1),(0,1,0))):
        shield(f,practice=True)
    # Separate the target from the void below its arm. Cover both feet.
    f.hit(0,0,.071,1.246,.154,.158)
    f.hit(0,0,.071,.154,1.246,.158)
    for s in (-1,1):
        f.hit_beam((s*.499,0,.106),(0,0,.76),.105,.103)
    f.hit(0,0,.445,.237,.237,.746)
    f.hit(0,0,1.129,.604,.604,.807)
    f.hit(0,0,1.741,.382,.382,.48)
    f.hit(0,0,1.382,1.484,.124,.124)
    # Cover the rolled edge, including the forged variation past the
    # nominal 345 mm radius. Keep the space behind the disc open.
    f.hit(.372,-.153,1.382,.122,.229,.113)
    for w,h in ((.696,.496),(.496,.696)):
        f.hit(.372,-.289,1.314,w,.088,h)
    f.hit(.372,-.36,1.314,.274,.08,.274)
    f.socket('drill',0,-1.7,0)


def _receipt(f):
    """Toll officer's shelf, strapped strongbox and bronze weight tray."""
    b=f.box
    for s in (-1,1):
        b('oak',s*.635,0,.488,.167,.533,.996,.012,True)
    b('cedar',0,0,.997,1.7,.726,.102,.01,True)
    b('oak',-.421,.044,1.219,.711,.45,.35,.012)
    for s in (-1,1):
        b('iron',-.421+s*.224,.044,1.217,.042,.474,.376,.006)
    f.turn('bronze',.398,-.042,[(1.038,.174),(1.074,.172),(1.138,.251),
                                 (1.156,.25),(1.157,.221),(1.09,.139)],14)
    b('iron',-.421,-.187,1.256,.118,.061,.144,.006)
    f.socket('receipt',0,-1.376,0)


def assemble(lib,put):
    """Tile both sides with the same stock. No geometry enters the cartway."""
    lib.update(MothSlope=_ramp,MothRill=_drain,MothBonded=_seized,MothPell=_drill,
               MothLedger=_receipt,MothShade=partial(_canopy,half=2.91,depth=1.424),
               MothTollShade=partial(_canopy,half=1.254,depth=.941))
    def patch(name,x,y,w,d,stone='worn'):
        key='Moth'+name
        lib.setdefault(key,partial(_patch,width=w,depth=d,material=stone))
        put(key,x,y,0,0,'Drill pavement')
    for s in (-1,1):
        for j in range(8):
            x=(j-3.5)*4.8
            put('MothSlope',x,s*(EDGE+FLAT)/2,0,0 if s>0 else pi,'Cart margins')
            patch('Front',x,s*(FLAT+8.8)/2,4.8,8.8-FLAT)
            patch('Rear',x,s*17.275,4.8,4.15,'patina')
        for t in (-1,1):
            patch('Outer',17*t,12*s,4.4,6.4,'patina')
            patch('Cross',2.6*t,12*s,5.2,6.4)
            put('MothRill',t*16.833,12*s,0,pi/2,'Rain gullies')
            put('MothRill',t*7.365,17.109*s,0,0,'Rain gullies')
    put('MothShade',5.68,-5.987,0,pi,'Quartermaster')
    put('MothTollShade',-16.14,-6.17,0,pi,'Toll')
    put('MothLedger',-16.2,-5.826,0,pi,'Toll')
    put('MothBonded',-13.73,-6.32,0,pi,'Confiscations')
    put('MothBonded',-12.174,-7.067,0,pi,'Confiscations')
    put('MothPell',13.512,6.338,0,-pi/2,'Block practice')
    put('MothPell',13.512,4.729,0,-pi/2,'Block practice')
