"""Quay House kitchen stock. Metres, Z up, rear wall Y=0, working face -Y.

The recessed pad replaces 155 mm of floor. Continue the flue through the
ceiling. Leave the native cooking station, effects and loose goods separate.
"""
from math import isfinite
from random import Random
from types import SimpleNamespace

from tsonac_bay import hook
from weathering import block
from polish import stud


def _width(clear):
    if not isfinite(clear) or not 1.80 <= clear <= 2.10:
        raise ValueError('Expected 1.80 to 2.10 metres between the shoes')
    return clear/2


def prep_surface(clear=1.84):
    """Local candidate top. Exclude the rounded edge, hot cheek and wall."""
    x = _width(clear)+.9
    return dict(id='cold-prep',signature='STAT',supportZ=.91,
                surfaceThicknessMetres=.146,normal=[0,0,1],polygons=[[
        [x+dx,y,.91] for dx,y in ((-.47,-.91),(.47,-.91),(.47,-.36),(-.47,-.36))
    ]],clearHeight=.64)


def _worktop(f, r, green, red):
    x = r+.9
    # The wall pier ties into the fire jamb. The two returns cantilever in
    # three steps. Leave the floor recess between them open to the cook.
    f.box('basalt',x-.038,-.226,.102,1.147,.452,.228,.016,hit=True,as_course=False)
    f.box('basalt',x-.086,-.201,.499,1.216,.389,.592,.017,hit=True)
    for sign in (-1,1):
        at=x+sign*.38
        for i,(front,z) in enumerate(((.55,.34),(.718,.514),(.894,.688))):
            f.box('freestone',at,-(front+.316)/2,z,.198+.021*i,front-.316,
                  .185,.015,hit=True,as_course=False)
        if not f.lod:
            # Three stepped lozenges set into the tips of the brackets.
            for dz,dy in ((.34,-.55),(.514,-.718),(.688,-.894)):
                f.slab(green,[(at-.054,dz),(at,dz-.053),(at+.054,dz),(at,dz+.053)],dy,.028)
    f.box('freestone',x,-.635,.837,1.18,.72,.146,.021,hit=True,as_course=False)
    f.socket('prep',x,-.635,.91)
    # Retain a true bearing through the shared relief pass, including the
    # corner vertices shared by the edge bevel.
    org=f.org.copy()
    axes=f.R.copy()
    def bearing(mat,before,v):
        if mat!='freestone':
            return
        xyz=before.reshape(-1,3)
        u,y,z=((xyz-org)@axes).T
        top=(abs(z-.91)<.00001)&(abs(u-x)<.591)&(abs(y+.635)<.361)
        v[top,:3]=xyz[top]
        cap=top.reshape(-1,3).all(1).repeat(3)
        v[cap,3:6]=axes[:,2]
    vars(f).setdefault('normal_guides',[]).append(bearing)
    # Bed the painted string on the back wall. Carry both rows over the
    # counter, high enough to leave the entire cold top unobstructed.
    f.box('basalt',x-.079,-.167,1.42,1.259,.318,1.355,.021,hit=True)
    f.box('freestone',x-.044,-.194,1.971,1.221,.367,.356,.018,hit=True)
    f.box(red,x-.02,-.376,2.046,1.155,.055,.046,.006)
    if f.lod:
        f.box(green,x-.02,-.382,1.93,1.152,.072,.169)
    else:
        for j in range(2):
            for i in range(13):
                f.box(green,x-.02+(i-6)*.089,-.379,1.889+j*.087,.085,.072,.082,.005)



def _fireback(f, r, rng):
    # The staggered tiles die into the continuous backing behind the jambs.
    # Use the same face on both cuts. The buried returns can drop out at mid.
    f.box('basalt',0,-.082,1.082,2*r+.45,.164,2.17,.009)
    f.hit(0,-.101,1.082,2*r+.45,.202,2.17)
    z0=0
    for j in range(11):
        z1=(j+1)*.193+rng.uniform(-.013,.013)
        edges=[-r-.09]+[(i+.5*(j%2))*r/3+rng.uniform(-.02,.02)
                         for i in range(-2-j%2,3)]+[r+.09]
        for a,b in zip(edges,edges[1:]):
            front=-.202+rng.uniform(0,.005)
            m='smoked' if abs(a+b)<.64+.089*j+rng.uniform(-.27,.27) or j==0 else 'fired'
            def tile(y, gap):
                return [(a+gap,y,z0+gap),(b-gap,y,z0+gap),
                        (b-gap,y,z1-gap),(a+gap,y,z1-gap)]
            face=tile(front,.008)
            if not f.lod:
                f.loft(m,[tile(-.15,.001),face],cap=False)
            f.face(m,face)
        z0=z1


def _jamb(f, r, sign, rng, red):
    x=sign*(r+.155)
    f.box('basalt',x,-.843,.114,.31,1.434,.244,.019,hit=True)
    f.box('freestone',x,-.804,.277,.286,1.359,.104,.013,as_course=False)
    last=.32
    for i in range(5):
        top=1.588 if i==4 else .32+(i+1)*.254+rng.uniform(-.029,.029)
        depth=1.272+rng.uniform(-.009,.009)
        block(f,'freestone',x,-.126-depth/2,(last+top)/2,.261,depth,top-last+.008,
              .019,(-sign,-1),pitch=.096)
        last=top
    f.hit(x,-.803,.277,.286,1.36,.105)
    f.hit(x,-.766,.952,.261,1.28,1.272)
    f.box('iron',x,-1.401,.95,.234,.069,.288,.009)
    def plaque(m,u,v,z,w,d,h,b):
        f.box('iron',x+.218*u,-1.427+.094*v,.95+.31*z,.218*w,.094*d,.31*h,b*.22)
    hook(SimpleNamespace(box=plaque),0,0,-sign)
    if not f.lod:
        for dx in (-.093,.093):
            for z in (.831,1.069):
                stud(f,'iron',(x+dx,-1.42,z),(x+dx,-1.45,z),.024,compact=True)
    f.box(red,x,-.816,1.622,.279,1.38,.086,.009,as_course=False)
    f.box('freestone',x,-.837,1.726,.307,1.423,.139,.018)
    f.hit(x,-.838,1.687,.307,1.424,.213)
    f.box('basalt',x,-.814,1.964,.289,1.36,.403,.009,hit=True,as_course=False)


def _lintel(f, r, green, red):
    length=2*r+.62
    f.box('freestone',0,-1.414,2.23,length,.31,.38,.024)
    f.hit(0,-1.437,2.23,length,.356,.38)
    f.box(red,0,-1.561,2.099,length-.032,.068,.041,.006)
    # Fit the merchant porch scroll to two shallow sockets, separated by a
    # raised central bud. The coloured strokes rise from the dark recessed bed.
    for sign in (-1,1):
        def fit(m,u,v,z,w,d,h,b):
            f.box(green if m=='patina' else m,sign*(r+.115)/2+r*1.21*u,
                  -1.541+.21*v,2.253+.371*z,r*1.21*w,.21*d,.371*h,b*.46,
                  as_course=False)
        hook(SimpleNamespace(box=fit),0,0,-sign)
        x=sign*(r+.18)
        for z in (2.184,2.312):
            f.slab(green,[(x-.069,z),(x,z-.059),(x+.069,z),(x,z+.059)],-1.569,.061)
    f.slab(red,[(-.072,2.257),(0,2.135),(.072,2.257),(0,2.379)],-1.58,.068)


def _hood(f, r):
    # Three folded skirts and return seams. The collision follows the steps
    # conservatively but leaves the entire central chimney open.
    def loop(w,d,z):
        return [(-w,-.79-d,z),(w,-.79-d,z),(w,-.79+d,z),(-w,-.79+d,z)]
    def tier(z0,z1,w,d,u,v,n):
        bottom=loop(w,d,z0)
        f.loft('iron',[bottom,loop(w,d,z0+.044),loop(w-.028,d-.024,z0+.044),
                      loop(u,v,z1),loop(u-.027,v-.027,z1),loop(w-.06,d-.056,z0),bottom],
               cap=False,wrap=False)
        for sign in (-1,1):
            f.hit(0,-.79+sign*(v+d-.027)/2,(z0+z1)/2,2*w,d-v+.027,z1-z0)
            f.hit(sign*(w+u-.027)/2,-.79,(z0+z1)/2,w-u+.027,2*(v-.027),z1-z0)
            f.beam('iron',(sign*(w-.088),-.79-d+.023,z0+.033),
                   (sign*(u-.033),-.79-v,z1),.035,.023,.004)
        if not f.lod:
            for i in range(n):
                x=(2*i/(n-1)-1)*(w-.066)
                stud(f,'iron',(x,-.79-d+.014,z0+.021),(x,-.79-d-.014,z0+.021),.021,compact=True)
    tier(2.147,2.363,r+.278,.765,r+.006,.598,12)
    tier(2.35,2.573,r+.039,.629,.633,.475,9)
    tier(2.56,2.775,.663,.505,.356,.29,7)
    rim=loop(.361,.298,2.759)
    f.loft('iron',[rim,loop(.361,.298,2.924),loop(.392,.322,2.924),
                   loop(.392,.322,2.96),loop(.319,.257,2.96),loop(.319,.257,2.759),rim],
           cap=False,wrap=False)
    for sign in (-1,1):
        f.hit(sign*.35,-.79,2.86,.062,.522,.2)
        f.hit(0,-.79+sign*.285,2.86,.762,.056,.2)
    f.socket('flue',0,-.79,2.96)


def hearth(f, clear=1.84, *, seed=18, painted=True):
    r=_width(clear)
    rng=Random(seed)
    green,red=('malachite','ironred') if painted else ('freestone','basalt')
    f.box('basalt',0,-.81,-.0775,2*r+.62,1.62,.155,.014,hit=True)
    f.socket('cook',0,-.91,0)
    _fireback(f,r,rng)
    for sign in (-1,1):
        _jamb(f,r,sign,rng,red)
    with f.at(0,0,-.26):
        _lintel(f,r,green,red)
    _hood(f,r)
    _worktop(f,r,green,red)
