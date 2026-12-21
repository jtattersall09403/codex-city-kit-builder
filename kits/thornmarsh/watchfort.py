"""Square toll fort. Datum 0 is the yard. Posts and masonry key below grade.

The western rising beam is shown open. Retain the lower pivot and catch as
reference sockets for a future animated replacement. All roles are site-local.
"""
from functools import partial
from math import cos, sin, pi, tau

from cranelift import axle, lead
from thatching import post_binding


def _merlon(f,x,y,z):
    f.box('ashlar',x,y,z+.413,.902,.529,.847,.022,True,exposed='both')
    f.box('patina',x,y,z+.858,.96,.603,.105,.017,drip=True)


def _panel(f, span=4):
    """Key a grey Imperial bay into the square corner and jamb stocks."""
    b=f.box
    b('ashlar',0,0,1.237,span,1.651,6.71,hit=True,exposed='both')
    b('splash',0,0,-.396,span,1.916,2.183,.021,True)
    b('patina',0,0,.704,span,2.042,.152,.021)
    b('worn',0,0,4.591,span,1.941,.207,.023,True)
    b('ashlar',0,-.698,4.974,span,.469,.616,.016,True)
    b('patina',0,-.704,5.277,span,.546,.093,.013)
    for x in (-span*.25,span*.25):
        _merlon(f,x,-.701,5.288)
        b('freestone',x,-.903,4.364,.309,.352,.271,.021)
        b('patina',x,-.851,4.153,.232,.284,.193,.016)
    for side in (-1,1):
        # The edge stones alternate their bonded ends with the next course.
        for j in range(6):
            w=.283 if j%2 else .461
            b('freestone' if j%3 else 'worn',side*(span-w)*.5,-.828,
              1.082+j*.613,w-.011,.164,.607,.014)
    for s in (-1,1):
        f.socket('joint',s*span/2,0,4.695)


def _tower(f):
    """Four-faced flanking block with projecting machicolation and slit reveals."""
    b=f.box
    # Preserve the original core and all load-bearing caps; four shallow
    # blind arrow recesses replace the surface-applied dark slit. Their
    # continuous stone back is structural fill, not an inaccessible room.
    # Main and middle boxes overlap 18 mm behind the lintels; the side
    # bands leave only a 240 mm slot at the face, narrowed to 176 mm by
    # the dressed jamb. Shared core supports all four inner reveals.
    low,high=-2.253,6.901
    a,A=4.845,6.045
    half,back,slot=2.09,1.73,.12
    for z,Z in ((low,a+.018),(A-.018,high)):
        b('ashlar',0,0,(z+Z)/2,4.18,4.18,Z-z,hit=True,exposed='both')
    z,h=(a+A)/2,A-a
    b('ashlar',0,0,z,2*back,2*back,h,hit=True,exposed='both')
    for sign in (-1,1):
        for hand in (-1,1):
            b('ashlar',hand*(half+slot)/2,sign*(half+back)/2,z,
              half-slot,half-back,h,hit=True,exposed='both')
            b('ashlar',sign*(half+back)/2,hand*(back+slot)/2,z,
              half-back,back-slot,h,hit=True,exposed='both')
    b('splash',0,0,-.31,4.556,4.556,2.265,.031,True)
    b('patina',0,0,.871,4.704,4.704,.228,.021)
    b('worn',0,0,6.831,4.785,4.785,.312,.024,True)
    for angle in (0,pi/2,pi,-pi/2):
        with f.at(a=angle):
            for s in (-1,1):
                for i in range(8):
                    w=.444 if i%2 else .583
                    b('freestone',s*(2.199-w/2),-2.079,1.296+.664*i,w,.212,.65,.014)
                for x in (.489,1.538):
                    b('patina',s*x,-2.136,6.541,.37,.505,.328,.021)
                    b('ashlar',s*x,-2.063,6.294,.291,.367,.21,.017)
            b('ashlar',1.934,-1.934,7.217,.487,.487,.573,.015,True)
            _merlon(f,1.934,-1.934,7.494)
            b('ashlar',0,-1.941,7.211,3.427,.467,.579,.012,True)
            _merlon(f,0,-1.934,7.481)
            b('worn',0,-1.734,5.445,.177,.016,1.112)
            for s in (-1,1):
                b('worn',s*.216,-2.105,5.445,.256,.208,1.117,.016)
            for z in (4.834,6.057):
                b('patina',0,-2.122,z,.822,.256,.161,.011)


def _pennant(f):
    """Spliced cane, bound-together tails and open cord hems. No Imperial flag."""
    f.turn('drift',0,0,[(-.327,.104),(.4,.091),(2.746,.052),(2.915,.037)],12)
    for z in (.133,1.674,2.617):
        post_binding(f,0,0,z,.089 if z<1 else .057,3)
    for j,m in enumerate(('straw','madder','wicker')):
        def point(u,v):
            return (u*1.613,.177*sin(u*tau+.17*j)*u,
                    2.747-.318*j-.311*u+v*(.247-.227*u)+.073*sin(7*u)*u)
        n=6 if f.lod else 17
        for i in range(n):
            t,T=i/n,(i+1)/n
            f.sheet(m,[point(t,-.5),point(T,-.5),point(T,.5),point(t,.5)])
        for edge in (-.5,.5):
            lead(f,[point(i/n,edge) for i in range(n+1)],.019)


def _gate(f, kind):
    """Repeated radial joints over a dry 6.88 m cart or 4.36 m foot throat."""
    b=f.box
    west=kind=='watch'
    small=kind=='water'
    radius=2.18 if small else 3.44
    half=4. if small else 6.
    depth=4.136 if west else 2.097
    spring,rise=(2.762,1.279) if small else (3.829,1.969)
    deck=5.14 if small else (7.754 if west else 6.77)
    for s in (-1,1):
        cx=s*(radius+half)/2
        span=half-radius
        b('ashlar',cx,0,(deck-2)/2,span,depth,deck+2,hit=True,exposed='both')
        b('splash',cx,0,-.548,span+.102,depth+.286,2.429,.021,True)
        b('patina',cx,0,.666,span+.129,depth+.361,.165,.021)
        for t in (-1,1):
            for i in range(6):
                h=(spring-.738)/6
                b('freestone',s*(radius+.202),t*depth*.5,.738+(i+.5)*h,.426,.358,h-.01,.017)
            b('patina',s*(radius+.312),t*depth*.5,spring-.105,.759,.426,.188,.017)
            b('worn',s*(half-.31),t*depth*.5,(deck+.48)/2,.618,.33,deck-.724,.023)
            if west:
                b('shadow',s*4.702,t*(depth*.5+.017),4.985,.251,.035,1.015)
                for hand in (-1,1):
                    b('patina',s*4.702+hand*.23,t*(depth*.5+.062),4.985,.207,.144,1.082,.012)
    count=11 if f.lod else 23
    for i in range(count):
        a,A=i*pi/count,(i+1)*pi/count
        x,X=radius*cos(a),radius*cos(A)
        z,Z=spring+rise*sin(a),spring+rise*sin(A)
        f.slab('ashlar',[(x,z),(x,deck),(X,deck),(X,Z)],0,depth)
        base=min(z,Z)
        f.hit((x+X)/2,0,(deck+base)/2,x-X,depth,deck-base)
    for sign in (-1,1):
        y=sign*depth*.5
        f.arch('freestone',0,y,spring,radius,.437,.386,21,rise=rise)
        f.arch('patina',0,y,spring,radius+.441,.128,.244,21,rise=rise+.435,key=False)
        b('ivory',0,y,spring+rise+.373,.414,.534,.686,.038)
        b('worn',0,y,deck-.109,2*half,.59,.27,.024)
        b('ashlar',0,y-sign*.146,deck+.311,2*half,.418,.644,.015,True)
        for i in range(-int(half/2),int(half/2)+1):
            x=i*(2*half-1.12)/(2*int(half/2))
            _merlon(f,x,y-sign*.154,deck+.622)
            b('patina',x,y,deck-.39,.312,.451,.313,.022)
    if west:
        # Canted timber oriel over the arch. Bearing ends lie in the masonry.
        for x in (-2.18,-1.087,0,1.087,2.18):
            b('oak',x,-2.486,6.692,.21,1.233,.234,.018)
            if abs(x)>1.1:
                f.beam('oak',(x,-2.025,5.901),(x,-3.015,6.681),.152,.148,.009)
        b('oak',0,-2.528,6.846,4.728,1.127,.142,.011,True)
        for i in range(-2,3):
            b('oak',i*1.115,-2.971,7.474,.161,.156,1.167,.012)
        for i in range(4):
            x=(i-1.5)*1.115
            b('shadow',x,-2.293,7.423,.968,.096,1.114)
            b('cedar',x,-2.971,7.157,.958,.113,.494,.018)
        with f.at(a=pi/2):
            f.slab('smoked',[(-3.337,7.952),(-1.921,8.396),(-1.921,8.569),(-3.337,8.136)],0,4.946)
        for i in range(17):
            x=(i-8)*.291
            f.beam('smoked',(x,-3.363,8.133),(x,-1.94,8.574),.103,rounds=6)
        f.socket('toll_guard',4.45,3.80,0)
        f.socket('cart_wait',0,-7.,0)
    f.socket('passage',0,0,0)


def _bar(f,closed=False):
    """The same arm rotates about the axle. Retain the two posts in both states."""
    b=f.box
    for s in (-1,1):
        y=s*3.85
        b('splash',0,y,.054,.522,.522,.818,.019,True)
        for x in (-.15,.15):
            b('oak',x,y,.968,.134,.316,1.266,.013,True)
            b('iron',x,y,1.479,.161,.333,.078,.007)
        b('iron',0,y,.921,.427,.262,.172,.019)
    # The catch saddle top is 1.007. The dropped arm bears on that
    # surface at z=1.116-.109 and projects 80 mm beyond its centre.
    axes=((1,0,0),(0,0,1),(0,-1,0)) if closed else None
    with f.at(0,-3.85,1.116,axes=axes):
        b('oak',0,0,3.54,.151,.218,8.48,.013,True)
        b('iron',0,0,-.466,.275,.374,.597,.016)
        for i in range(9):
            b('iron' if i%2==0 else 'madder',0,0,.215+i*.881,.171,.247,.102,.004)
    axle(f,'iron',-3.85,1.116,[(-.365,.112),(.365,.112)])
    for x in (-.364,.364):
        axle(f,'bronze',-3.85,1.116,[(x-.031,.139),(x+.031,.139)])
    f.socket('pivot',0,-3.85,1.116)
    f.socket('catch',0,3.85,1.116)


def _shrine(f):
    b=f.box
    for z,w,d,h in ((.035,1.792,1.139,.148),(.168,1.584,.942,.133),
                    (.438,1.37,.813,.421),(.693,1.581,.921,.126)):
        b('freestone',0,0,z,w,d,h,.023,True)
    b('ashlar',0,.229,1.41,1.194,.278,1.346,.017,True)
    b('patina',0,.061,1.344,.916,.089,1.166,.011)
    for x in (-.637,.637):
        f.turn('ivory',x,-.181,[(.713,.158),(.842,.15),(.898,.098),
                (1.777,.088),(1.887,.127),(1.992,.164)],14)
        f.hit(x,-.181,1.367,.211,.211,1.296)
    b('freestone',0,-.054,2.054,1.659,1.051,.186,.017)
    f.slab('ashlar',[(-.813,2.131),(.813,2.131),(0,2.594)],-.026,.837)
    for s in (-1,1):
        f.beam('patina',(s*.905,-.496,2.101),(0,-.496,2.607),.121,.213,.008)
        f.beam('bronze',(0,-.085,1.858),(.238*s,-.085,1.386),.052,.067,.006)
        f.beam('bronze',(0,-.085,.922),(.238*s,-.085,1.386),.052,.067,.006)
    # Stem rivets cross the shadow gap into the backing. Preserve a
    # thin reveal behind the relief so the corners cast separate shadows.
    for x,z in ((0,1.858),(-.238,1.386),(.238,1.386),(0,.922)):
        f.beam('bronze',(x,.132,z),(x,-.123,z),.076,rounds=8)
    b('bronze',0,-.026,1.389,.102,.142,.212,.011)
    f.socket('shrine',0,-1.45,0)
    f.socket('captain',10.15,-.95,0)


def _bench(f):
    b=f.box
    for x in (-.754,.754):
        for y in (-.27,.27):
            b('oak',x,y,.438,.133,.151,.89,.012)
        b('oak',x,0,.226,.187,.743,.118,.013)
        b('oak',x,0,.812,.163,.821,.139,.013)
    b('oak',0,0,.272,1.908,.119,.142,.012)
    for i in (-1,0,1):
        b('cedar',0,.273*i,.924,1.993,.268,.113,.012)
    b('iron',-.734,-.073,.997,.323,.406,.041,.009)
    b('iron',-.734,-.157,1.091,.174,.25,.159,.017)
    f.hit(0,0,.493,1.994,.83,.986)
    f.socket('workbench',0,0,0)
    f.socket('use',0,-1.23,0)
    f.socket('quartermaster',-1.35,-1.18,0)


def _stone(f):
    b=f.box
    for s in (-1,1):
        b('oak',s*.238,0,.439,.131,1.101,.146,.011)
        for t in (-1,1):
            f.beam('oak',(s*.238,t*.487,0),(s*.238,0,.801),.123,.112,.008)
        b('iron',s*.238,0,.798,.178,.213,.172,.018)
    for y in (-.348,.348):
        b('oak',0,y,.264,.675,.112,.114,.011)
    axle(f,'freestone',0,.812,[(-.118,.368),(-.094,.392),(.094,.392),(.118,.368)])
    axle(f,'iron',0,.812,[(-.356,.056),(.423,.056)])
    f.beam('iron',(.404,0,.812),(.404,.193,.812),.058,rounds=7)
    axle(f,'cedar',.193,.812,[(.384,.045),(.599,.045)])
    f.hit(0,0,.418,.701,1.121,.836)
    f.hit(0,0,.945,.233,.711,.495)
    f.socket('grindstone',0,0,0)
    f.socket('use',0,-1.23,0)


def assemble(lib,put,*,closed=False):
    """Walls at ±20 m. South is continuous. Gate orientation faces out."""
    stock={'MothBay':_panel,'MothTower':_tower,'MothReeds':_pennant,
           'MothWatch':partial(_gate,kind='watch'),
           'MothEast':partial(_gate,kind='east'),
           'MothWater':partial(_gate,kind='water'),
           'MothBar':partial(_bar,closed=closed),'MothShrine':_shrine,'MothBench':_bench,'MothStone':_stone}
    # Each return from the 8 m postern block to the corner spans four 3.5 m bays.
    stock['MothReturn']=partial(_panel,span=3.5)
    for name,fn in stock.items():
        lib.setdefault(name,fn)
    for s in (-1,1):
        for t in (-1,1):
            put('MothTower',s*20,t*20,0,0,'Rampart')
            for i in range(3):
                put('MothBay',s*20,t*(8+4*i),0,s*pi/2,'Rampart')
            if s<0:
                put('MothReeds',s*20,t*20,6.967,.263,'Rampart')
        for i in range(4):
            put('MothReturn',s*(5.75+3.5*i),20,0,pi,'Rampart')
        put('MothReeds',-20,s*4.56,7.754,.271,'Gatehouse')
    for i in range(9):
        put('MothBay',4*(i-4),-20,0,0,'Rampart')
    put('MothWatch',-20,0,0,-pi/2,'Gatehouse')
    put('MothEast',20,0,0,pi/2,'East gate')
    put('MothWater',0,20,0,pi,'Postern')
    put('MothBar',-23.30,0,0,0,'Toll')
    put('MothShrine',-4,5.7,0,0,'Yard')
    put('MothBench',6.4,-5.8,0,pi,'Store yard')
    put('MothStone',3.8,-5.8,0,pi,'Store yard')
