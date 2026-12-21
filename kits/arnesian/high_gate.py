"""Stone-Sleeper watch threshold. Local walk descends from -Y to +Y.

The upper walk is at zero. Repeat a whole fitted run, keeping the head,
each shoulder and the stair as separate items for independent reuse.
"""
from dataclasses import dataclass
from math import cos, sin, pi, tau, isfinite, hypot

import stone
from surface import soffit, cap_joints


@dataclass(frozen=True)
class Fit:
    span: float=5.16
    rises: int=5
    going: float=.355
    rise: float=.170
    shoulder: float=2.68

    def __post_init__(self):
        if (type(self.rises)!=int or not 4<=self.rises<=6 or
                not all(map(isfinite,(self.span,self.shoulder,self.going,self.rise))) or
                not 4.58<=self.span<=5.25 or not 2.50<=self.shoulder<=2.88 or
                not .335<=self.going<=.39 or not .148<=self.rise<=.178):
            raise ValueError('Outside the watch gate section')

    @property
    def centre(self):
        return self.span/2-.53

    @property
    def bed(self):
        return self.shoulder+.51

    @property
    def toe(self):
        return .927+(self.rises-1)*self.going

    def treads(self):
        yield -1.451,.927,0.
        for i in range(1,self.rises):
            start=.927+(i-1)*self.going
            yield start,start+self.going,-i*self.rise
        yield self.toe,self.toe+1.64,-self.rises*self.rise


def shoulder(f, fit, hand):
    """Origin on the paving at a pier centre. Project both ledges inwards."""
    if hand not in (-1,1):
        raise ValueError('Expected left or right shoulder')
    from landing import wave
    stone.pier(f,.80,.82,fit.shoulder,seed=31+hand,wear=.89,reveal=-hand,weathered=True)
    # The separate weathered collar hulls meet on exact planes. A small
    # continuous core closes rounding cracks at the Havok readback scale.
    f.hit(0,0,fit.shoulder/2,.65,.65,fit.shoulder-.11)
    for x,y,angle,width in [(0,-.441,0,.91),(0,.441,pi,.91),
                            (.431,0,pi/2,.88),(-.431,0,-pi/2,.88)]:
        with f.at(x,y,fit.shoulder-.264,angle):
            wave(f,width,1)
    for offset,width,depth,z,h in [
            (.082,1.112,1.018,.119,.248),(.134,1.253,1.098,.370,.300)]:
        x=-hand*offset
        stone._ashlar(f,x,0,fit.shoulder+z,width,depth,h,.029,-hand,'patina')
        f.hit(x,0,fit.shoulder+z,width,depth,h)
    f.socket('beam_seat',0,0,fit.bed)


def _boss(f, mat, x, y, z, w, h, depth):
    n=10 if f.lod else 20 if f.profile=='game' else 48
    faces=[(y+.017,1.),(y-depth,.92)] if f.lod else [
        (y+.017,1.),(y-depth*.61,.99),(y-depth,.86)]
    f.loft(mat,[[(x+w*r*cos(i*tau/n),d,z+h*r*sin(i*tau/n)) for i in range(n)]
                for d,r in faces])


def _eye(f, x, half):
    """Wedge-shaped low relief with a dark returning groove under the brow."""
    n=8 if f.lod else 20 if f.profile=='game' else 52
    def ridge(mat, path, base, tip, thickness):
        rows=[]
        for i in range(n+1):
            t=2*i/n-1
            z=path(t)
            h=thickness*(1-.28*t*t)
            cross=[(base,-h),(base,h),(tip,h),(tip,-h)]
            if not f.lod:
                cross=[(base,-h),(base,h),(tip+.009,h),(tip,h*.72),
                       (tip,-h*.72),(tip+.009,-h)]
            rows.append([(x+t*half,y,z+q) for y,q in cross])
        f.loft(mat,rows,wrap=True)
    # A low stone eye with a flat back. Sweep positive X with YZ sections.
    iris=.443
    def upper(t):
        return iris+.185*(1-t*t)-.020
    def lower(t):
        return iris-.133*(1-t*t)-.020
    field=[]
    for i in range(n+1):
        t=1.94*(i/n-.5)
        field.append([(x+half*t,y,z) for y,z in
                      ((-.426,lower(t)),(-.426,upper(t)),(-.482,upper(t)),(-.482,lower(t)))])
    f.loft('freestone',field,wrap=True)
    ridge('basalt',lower,-.428,-.501,.030)
    ridge('basalt',upper,-.426,-.505,.085)
    ridge('ironred',upper,-.498,-.551,.061)
    _boss(f,'basalt',x,-.480,iris,.191,.159,.027)
    _boss(f,'malachite',x,-.504,iris,.160,.143,.028)
    _boss(f,'basalt',x,-.530,iris,.041,.115,.024)


def _tail(f, length, hand):
    """The raised brow turns up into a cut spiral over the outer shoulder."""
    rows=[]
    n=12 if f.lod else 30 if f.profile=='game' else 64
    path=[]
    for i in range(n+1):
        t=i/n
        if t<.5:
            # Two cubic arcs make the same swoop at both scales.
            v=t*2
            a,b,c,d=(.283,.547),(.325,.458),(.359,.232),(.404,.446)
        else:
            v=(t-.5)*2
            a,b,c,d=(.404,.446),(.45,.658),(.488,.408),(.452,.383)
        w=1-v
        x,z=[w**3*j+3*w*w*v*k+3*w*v*v*l+v**3*m for j,k,l,m in zip(a,b,c,d)]
        path.append((length*x,z))
    for i,(x,z) in enumerate(path):
        u=i/n
        x1,z1=path[max(0,i-1)]
        x2,z2=path[min(n,i+1)]
        d=hypot(x2-x1,z2-z1)
        dx,dz=(z1-z2)/d,(x2-x1)/d
        h=.061-.026*u
        cross=[(-.442,-h),(-.442,h),(-.565,h),(-.565,-h)]
        if not f.lod:
            cross=[(-.442,-h),(-.442,h),(-.553,h),(-.565,h*.74),
                   (-.565,-h*.74),(-.553,-h)]
        rows.append([(hand*(x+dx*r),y,z+dz*r) for y,r in cross])
    # Reverse stations on the left to preserve the outward winding.
    f.loft('ironred',rows[::hand],wrap=True)


def head(f, fit):
    """Continuous dressed beam. Carved eyes face the uphill approach."""
    length=fit.span
    soffit(f,length,.862,.97,.82)
    # Recess the joints into a single uninterrupted ground. Return the
    # weather face around both ends and along the downhill side.
    f.box('patina',0,.018,.467,length-.026,.803,.605,.017)
    for hand in (-1,1):
        x=hand*(length/4)
        f.box('malachite',x,-.402,.457,length/2-.008,.104,.566,.015)
        _eye(f,hand*length*.201,length*.147)
        _tail(f,length,hand)
        f.socket('bearing',hand*fit.centre,0,0)
    _boss(f,'basalt',0,-.445,.463,.281,.264,.049)
    _boss(f,'ironred',0,-.491,.463,.239,.222,.064)
    _boss(f,'basalt',0,-.552,.463,.043,.143,.021)
    # Back the crown joints and stagger the coping over the painted stones.
    f.box('basalt',0,-.019,.813,length-.088,.868,.214,.015)
    start=-length/2
    for end in [*cap_joints(length,41),length/2]:
        x=(start+end)/2
        stone._ashlar(f,x,-.052,.855,end-start-.005,1.032,.237,.021,
                      -1 if x<0 else 1,'patina')
        start=end
    f.hit(0,0,.09,length,.862,.18)
    f.hit(0,-.052,.46,length,1.,.566)
    f.hit(0,-.052,.855,length,1.032,.237)


def walk(f,fit):
    """Broad upper and lower walks with a series of solid, supported treads."""
    bottom=-fit.rises*fit.rise-.343
    width=fit.span
    inner=fit.centre-.511
    for i,(a,b,z) in enumerate(fit.treads()):
        y=(a+b)/2
        h=z-bottom
        f.box('basalt',0,y,bottom+(h-.010)/2,width-.036,b-a-.018,h-.010,.012)
        f.hit(0,y,(bottom+z)/2,width,b-a,h)
        if i==0:
            for side in (-1,1):
                # Continuous plinth below each entire foot.
                x=side*fit.centre
                f.box('patina',x,0,-.114,1.026,1.152,.258,.022,True)
                for lo,hi in ((a,-.569),(.569,b)):
                    f.box('patina',x,(lo+hi)/2,-.083,1.025,hi-lo,.166,.014)
        limit=inner if i==0 else width/2
        # Stagger the transverse joints and bridge them underneath the
        # wearing surface. The stepped core stops short of the visible edge.
        rows=3 if i==0 else 2 if i==fit.rises else 1
        for j in range(rows):
            shift=(-1)**(i+j)*.142
            depth=(b-a)/rows
            t=a+(j+.5)*depth
            count=3 if i==0 else 5
            ends=[-limit]+[(2*k/count-1)*limit+shift for k in range(1,count)]+[limit]
            for left,right in zip(ends,ends[1:]):
                x=(left+right)/2
                if not i or i==fit.rises or abs(x)>inner:
                    f.box('freestone' if i else 'patina',x,t,z-.097,
                          right-left-.003,depth-.003,.194,.012)
                else:
                    with f.at(x,t,z,pi):
                        stone._ashlar(f,0,0,-.097,right-left-.003,depth+.006,.194,.014,
                                      1 if x<0 else -1,'freestone')
    # Solid stepped parapets run from the downstream faces of both piers
    # to the second landing. Offset the cap joints against the courses.
    for side in (-1,1):
        x=side*fit.centre
        end=fit.toe+.786
        for k in range(0,fit.rises+1,2):
            a=.449 if k==0 else .927+(k-1)*fit.going
            b=end if k+2>fit.rises else .927+(k+1)*fit.going
            z=-k*fit.rise
            height=.847
            low=z-fit.rise-.06
            t=(a+b)/2
            d=b-a
            f.box('patina',x,t,(low+z+height-.128)/2,.469,d,z+height-.128-low,.022)
            f.box('malachite',x,t,z+height-.170,.475,d,.103,.011)
            f.box('freestone',x,t,z+height-.069,.516,d,.144,.017)
            f.hit(x,t,(low+z+height)/2,.516,d,z+height-low)
    f.socket('uphill',0,-1.451,0,-pi/2)
    f.socket('downhill',0,fit.toe+1.64,-fit.rises*fit.rise,pi/2)
    for side in (-1,1):
        f.socket('pier',side*fit.centre,0,0)
