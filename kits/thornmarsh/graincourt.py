"""Perimeter stock for a wet grain city. All masonry is laid on local Z = 0."""
from math import hypot, pi
from functools import partial


def return_wall(f, keep=False):
    """3.2 m boundary bay. Short, older dressed blocks carry a brick or lime upper."""
    b=f.box
    height=2.18 if keep else 1.05
    f.hit(0,0,height/2-.06,3.2,.45,height+.12)
    b('splash',0,0,.079,3.2,.55,.42,.02)
    for i in range(4):
        b('oldstone',(i-1.5)*.8,0,.365,.795,.493,.23,.013)
    b('brick' if keep else 'ochre',0,0,(height+.36)/2,3.2,.382,height-.49,.012)
    for i in range(5):
        b('freestone',(i-2)*.64,0,height-.075,.635,.503,.156,.014)
    for side in (-1,1):
        b('patina',1.37*side,0,height*.5,.364,.532,height,.022)
        b('ivory',1.37*side,0,height+.069,.415,.58,.154,.015)


def _arch_bed(f):
    """Recess the core behind the arrises, joining the cut stones at the crown."""
    from bearing_stock import core
    for side in (-1, 1):
        with f.at(side*.853,-.16):
            core(f,.388,.451,.205,1.736,inset=.028,stone='patina')

    # Follow the thrust line from left to right. Use one shared crown section
    # at the mitre, extending the bed through both sloping joints.
    mitre=hypot(1.,(1.1/6)/(.68*(1-(5/6)**2)))
    rows=[]
    for i in range(-6,7):
        t=1-abs(i)/6
        side=(i>0)-(i<0)
        x,z=side*.68*(1-t*t),1.75+1.1*t
        h=hypot(1.1,1.36*t)
        nx,nz=(side*1.1/h,1.36*t/h) if i else (0.,mitre)
        rows.append([(x+nx*r,-.19+y,z+nz*r) for r,y in
                     ((-.081,.133),(.080,.133),(.080,-.133),(-.081,-.133))])
    f.loft('patina',rows,wrap=False)


def burned_arch(f):
    """A surviving Barsaebic spring course reset as a service niche. Local -Y open."""
    b=f.box
    b('splash',0,0,.014,2.44,.87,.427,.031,True)
    b('oldstone',0,.181,1.424,2.279,.39,2.58,.019,True)
    for side in (-1,1):
        for i in range(5):
            b('freestone',side*.853,-.16,.363+i*.309,.388,.451,.304,.014,True)
        for i in range(6):
            t=i/6
            lo,hi=.68*(1-t*t),.68*(1-((i+1)/6)**2)
            z=1.75+1.1*t
            a=(side*lo,-.19,z)
            c=(side*hi,-.19,z+1.1/6)
            f.beam('ivory',a,c,.202,.323,.011)
        b('patina',side*.83,-.23,1.743,.492,.39,.142,.012)
    # The front shelf projects beyond the line of the surviving masonry.
    # Two corbels take its outer edge, a return course ties the springers
    # to the brickwork. A weathered coping follows the truncated rear wall.
    for side in (-1,1):
        b('patina',.398*side,-.205,.371,.211,.52,.318,.019)
        b('ivory',.398*side,-.281,.508,.263,.637,.088,.01)
        b('oldstone',1.059*side,.394,1.483,.215,.253,2.57,.011)
        b('patina',1.059*side,.39,2.652,.252,.289,.175,.015)
        b('ivory',side*.74,-.207,1.804,.275,.402,.109,.009)
    for i in range(4):
        b('patina',(i-1.5)*.587,.229,2.741,.581,.466,.12,.012)
    for z,w in ((2.29,1.94),(2.417,1.53),(2.544,1.04)):
        b('freestone',0,.398,z,w,.106,.119,.008)
    b('basalt',0,-.408,.592,1.253,.445,.147,.02,True)
    f.turn('bronze',0,-.372,[(.656,.157),(.704,.155),(.84,.325),(.865,.336),(.874,.3),(.738,.114)],18)
    _arch_bed(f)
    f.socket('offering',0,-.368,.853)


def forge_back(f):
    """Flue with an open hood and a side hearth. Leave the game workstation volume clear."""
    b=f.box
    for j in range(14):
        w=1.111 if j<6 else .798
        for i in (-1,1):
            b('brick',i*w*.25,0,-.031+.283*j,w*.5-.008,.832,.276,.009)
    f.hit(0,0,1.863,1.115,.855,4.08)
    for z in (3.391,3.786,3.97):
        b('patina',0,0,z,.976,1.008,.143,.015)
    f.loft('iron',[[(-w,-d,h),(w,-d,h),(w,.12,h),(-w,.12,h)]
                    for w,d,h in [(1.22,1.27,2.13),(1.21,1.24,2.235),(.36,.416,3.09)]])
    for s in (-1,1):
        b('basalt',1.08*s,-.476,.184,.405,.71,.584,.014)
        b('oak',1.08*s,-.53,1.248,.224,.307,1.863,.016,True)
        f.beam('iron',(1.08*s,-.59,1.583),(1.08*s,-1.14,2.139),.084,.075)
    f.socket('forge',0,-1.623,0)


def rack(f):
    for s in (-1,1):
        f.beam('drift',(s*1.01,0,-.17),(s*1.01,0,2.337),.128,rounds=9,hit=True)
        for v in (-1,1):
            f.beam('drift',(s*1.01,.51*v,-.088),(s*1.01,0,.84),.093,rounds=7)
    for z in (.56,2.151):
        f.beam('oak',(-1.14,0,z),(1.14,0,z),.096,rounds=8)
    for x in [-.81,-.54,-.27,0,.27,.54,.81]:
        f.beam('cord',(x,0,2.152),(x+.032,0,1.94),.019,rounds=5)
    f.hit(0,0,1.1,2.161,.172,2.214)


def paving(f):
    from settled_flags import floor
    floor(f,3.2,3.2,.18,seed='dock-court',joined=True)


def inventory(lib):
    from fittings import lamp
    from processional import beacon
    lib.update(ThreshWall=return_wall,KeepWall=partial(return_wall,keep=True),
               OldNiche=burned_arch,CourtLight=beacon,PairLamp=lamp,
               QuenchHood=forge_back,HideRail=rack,GrainPaving=paving)
