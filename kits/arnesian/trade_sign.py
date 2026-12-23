"""Wall receiver and lamp for a hanging disc. Local front -Y, z=0 at beam top.

The six native hanging objects are owned by the sign placement. These kit
parts provide their wall connection and the neighbouring light separately.
"""
from dataclasses import dataclass
from math import isfinite, sin, cos, radians

from light_stock import lantern
from metalstock import pin
from polish import stud


@dataclass(frozen=True)
class Carrier:
    """Local measurements after scale. Supply the winning meshes at installation."""
    length: float
    breadth: float
    height: float
    diameter: float
    thickness: float   # depth of each disc, paired back to back
    inset: float       # positive, measured inward from receiver face

    def __post_init__(self):
        if (not all(isfinite(v) for v in vars(self).values()) or
                not 1.16<=self.length<=1.28 or not .13<=self.breadth<=.221 or
                not .12<=self.height<=.182 or not .76<=self.diameter<=.86 or
                not .045<=self.thickness<=.125 or not .03<=self.inset<=.05):
            raise ValueError('Carrier dimensions outside the tested seat')

    @property
    def root(self):
        return -.108+self.inset

    @property
    def centre(self):
        r=self.diameter/2
        return 0.,self.root-self.length+.02+r,-self.height-.12-r

    def low(self, angle):
        """Lower bound of a rigid doubled disc about the two beam ties."""
        if not isfinite(angle) or abs(angle)>30:
            raise ValueError('Expected a trial angle in degrees, up to 30 either way')
        a=radians(abs(angle))
        return -self.height-(.12+self.diameter)*cos(a)-self.thickness*sin(a)


def receiver(f, carrier):
    """Stone socket block. The four pins run into a load-bearing wall at y=0."""
    if not isinstance(carrier,Carrier):
        raise TypeError('Measured carrier required')
    centre=-carrier.height/2
    f.box('patina',0,-.028,centre,.44,.16,.305,.019)
    f.hit(0,-.028,centre,.44,.16,.305)
    f.socket('wall',0,0,centre)
    for side in (-1,1):
        x=.16*side
        for row in (-1,1):
            z=centre+row*.086
            pin(f,'bronze',(x,.146,z),(x,-.118,z),.024)
            stud(f,'bronze',(x,-.111,z),(x,-.137,z),.046,rounds=8)
            f.socket('peg',x,0,z)
    f.socket('beam_top',0,carrier.root,0)
    x,y,z=carrier.centre
    f.socket('disc_axis',x,y,z)
    for sign in (-1,1):
        f.socket('tie',0,y+sign*.22,-carrier.height)
    f.socket('chime_start',0,carrier.root-.05,-carrier.height)


def oil_lamp(f):
    """Shared six-pane case. The wall strap receives three deep anchor pins."""
    f.socket('wall',0,0,0)
    f.box('iron',0,-.031,-.171,.145,.15,.638,.013)
    f.hit(0,-.031,-.171,.145,.15,.638)
    f.beam('iron',(0,.017,0),(0,-.531,0),.061,.064,.007)
    f.hit(0,-.257,0,.061,.548,.064)
    f.beam('bronze',(0,-.488,0),(0,-.541,0),.083,rounds=8)
    for z in (.084,-.183,-.411):
        pin(f,'iron',(0,.143,z),(0,-.113,z),.027)
        stud(f,'bronze',(0,-.102,z),(0,-.134,z),.053,rounds=7)
        f.socket('peg',0,0,z)
    # A folded stay with an open eye between the diagonal and arm.
    rows=[]
    for i in range(17 if not f.lod else 9):
        t=i/(16 if not f.lod else 8)
        a=7.68*t
        r=.089-.068*t
        rows.append([(x,-.181-(r+q)*cos(a),-.095+(r+q)*sin(a)) for x,q in
                     ((-.009,.009),(.009,.009),(.009,-.009),(-.009,-.009))])
    f.loft('iron',rows)
    f.beam('iron',(0,-.104,-.328),(0,-.321,-.014),.032,.034)
    f.hit_beam((0,-.104,-.328),(0,-.321,-.014),.032,.034)
    with f.at(0,-.422,-.46):
        lantern(f,True,eye=.495)
    f.hit(0,-.422,-.47,.436,.379,.585)
    f.hit(0,-.422,-.12,.158,.086,.24)
