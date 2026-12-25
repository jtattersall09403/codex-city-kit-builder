"""Raised dry-island quay and joined timber work-bay stock. Local z=0 tread.

No legacy stock change; one low/high surveyed native bed pair for each foot.
Marine shafts delegate to reed_stilt. Dry masonry pier + seated timber post
is an explicit alternate, not a rescaled marine pile. Native doors separate.
"""
from math import ceil,isfinite,pi
import numpy as np
from reed_stilt import _boards,_pile
from stilt_links import support_stations,end_lock
from worked import mooring_post
from quaywork import wear_sill
from swept_tile import roll

def bank_head(f,x,y,low,high,top,water,guard=False):
    if not all(map(isfinite,(low,high,top,water))) or not -7<=low<=high<=-.19 or high-low>1.6:
        raise ValueError('Unproved bearing; survey the full native footprint')
    if low<=water+.10:
        if low>-.8:raise ValueError('Marine bearing too shallow for proven pile')
        _pile(f,x,y,low,top,water,guard)
        return 'marine'
    # The native raster low ensures entire footing intersects earth;
    # masonry spans ground and caps the actual timber shoe.
    bottom=low-.36
    cap=min(-.49,max(low+.43,-1.16))
    if cap<bottom+.22 or top-cap<.19:raise ValueError('Insufficient grade for supported cap')
    base_top=cap-.13
    # Dark continuous bonded core with staggered dressed courses around
    # it. The actual negative-space mortar lips show stacked stone even
    # at the reduced cut, while each course bears on the shared centre.
    H=base_top-bottom
    f.box('oldstone',x,y,(bottom+base_top)/2,.532,.532,H,.004,False)
    f.hit(x,y,(bottom+base_top)/2,.58,.58,H)
    n=max(1,ceil(H/.255))
    for j in range(n):
        zl=bottom+j*H/n;zu=bottom+(j+1)*H/n
        for side in (-1,1):
            a=j*pi/2
            with f.at(x,y,(zl+zu)/2,a):
                f.box('splash',side*.149,0,0,.282,.58,zu-zl-.008,.011)
    # Cap sits 20 mm into the settled stone work, and the timber shoe
    # projects 35 mm through its seat. Mid retains identical contact.
    f.box('patina',x,y,cap-.063,.60,.60,.166,.012,True)
    f.box('drift',x,y,(cap-.035+top)/2,.36,.36,top-cap+.035,.015,True,exposed='crosscut')
    if guard:
        # Square hewn posts with visible recessed iron ties and physical
        # pegs. No vanished circular rope collar at mid distance.
        for z in (.43,.79):
            for q in (-1,1):
                f.box('iron',x+q*.184,y,z,.019,.371,.048,.004)
                f.box('iron',x,y+q*.184,z,.371,.019,.048,.004)
            if not f.lod:
                for q in (-1,1): f.beam('oak',(x+q*.175,y,z),(x+q*.198,y,z),.047,rounds=7)
    f.socket('bearing',x,y,cap,0)
    return 'dry-head'

def stations(width,length,rows=None):
    # The masonry toe stays strictly inside each physical foot envelope.
    pts=support_stations(width,length,rows)
    return [(float(np.clip(x,-width/2+.32,width/2-.32)),float(np.clip(y,-length/2+.32,length/2-.32))) for x,y in pts]

def deck(f,*,width,length,beds,water=-2.4,guard=None,rows=None,work=False,lap=('north',)):
    pts=stations(width,length,rows)
    if len(pts)!=len(beds) or guard not in (None,'east','west'):
        raise ValueError('Exact survey and known open edges required')
    xs=sorted(set(x for x,y in pts));ys=sorted(set(y for x,y in pts))
    n=len(f.hulls)
    _boards(f,width,length,min(2.6,width*.43))
    # Native seam continuity at both sibling interfaces, including 90° turn.
    assert len(f.hulls)==n+1
    f.hulls[n][3]+=.012;f.hulls[n][4]+=.012
    end_lock(f,width,length,.142,('drift','oak','endgrain'))
    # 6.1 m span floats to opposite sides of a shared exact seam after
    # independent F32 transforms: 81 misses in the 1 mm seam coupon.
    # A recessed one-sided tongue bridges that numerical and physical gap.
    # Top is 19 mm below walking plane; no coplanar duplicate top faces.
    if not set(lap)<=set(('north','east','south','west')):raise ValueError('Unknown mating edge')
    for side in lap:
        if side in ('north','south'):
            s=1 if side=='north' else -1
            f.box('drift',0,s*(length/2-.009),-.030,width-.008,.038,.020,.001)
        else:
            s=1 if side=='east' else -1
            f.box('drift',s*(width/2-.009),0,-.030,.038,length-.008,.020,.001)
    for x in xs:f.box('drift',x,0,-.245,.278,length,.230,.012,True)
    for y in ys:f.box('drift',0,y,-.396,width-.068,.290,.224,.012,True)
    edge=xs[-1] if guard=='east' else xs[0] if guard=='west' else None
    for (x,y),(low,high) in zip(pts,beds):
        g=x==edge
        bank_head(f,x,y,low,high,.97 if g else -.272,water,g)
        # Bracing ties into post only above masonry head. The selected
        # dry cap is computed identically in bank_head; avoid the former
        # unsupported knee where the grade rises.
        cap=min(-.49,max(low+.43,-1.16)) if low>water+.10 else low
        heel=max(cap+.1,-1.42)
        if heel<-.64 and x in (xs[0],xs[-1]):
            nxt=xs[1] if x==xs[0] else xs[-2]
            f.beam('drift',(x,y,heel),(x+.42*(nxt-x),y,-.43),.154,.16,.01,True)
    if edge is not None:
        for z in (.46,.825):
            f.beam('drift',(edge,-length/2,z),(edge,length/2,z),.112,.114,.008,True)
    # Fixed bitt in the outer freight strip, well outside reserved walks.
    # Fitted actual working line not claimed until a measured ship arrives.
    if work:
        x=width/2-.82;y=length*.19
        mooring_post(f,'drift',x,y,0.,shaft=.112,head=.149,height=.57,embed=.078)
        f.hit(x,y,.246,.212,.212,.648)
        f.socket('tie',x,y,.407,pi/2)
    f.socket('arrival',0,-length/2,0);f.socket('departure',0,length/2,0)

def bay(f,*,width=3.05,kind='screen',material='ochre'):
    """Independent clear doorway or screened window within a modular bay.
    Local -Y public side, infill to +Y; vertical party returns use solid bay.
    The 3.05 m pitch adjusts framing, never the door bore dimensions.
    """
    if not 2.4<=width<=3.2 or kind not in ('door','cargo','screen','solid') or material not in ('ochre','wicker','plaster'):
        raise ValueError('Unproved timber frontage profile')
    b=f.box;H=3.25;W=width/2
    half={'door':.72,'cargo':.85,'screen':.55,'solid':0.}[kind]
    low=0 if kind in ('door','cargo','solid') else 1.08
    top=2.36 if kind in ('door','cargo') else 2.20
    # Each half-post ends on the mating station; no face separation.
    for s in (-1,1):
        x=s*(W-.082)
        # Dressed stone socket protects the upright foot from splash;
        # paired half-columns share their station in a repeated frontage.
        b('splash',x,.055,.144,.164,.434,.30,.012,True)
        b('patina',x,.055,.307,.164,.46,.087,.007,True)
        b('drift',x,.055,(.285+H)/2,.164,.35,H-.285+.02,.015,True)
        for z in (.52,2.79):
            b('iron',x,-.132,z,.164,.033,.061,.005)
            if not f.lod:
                f.beam('bronze',(x,-.145,z),(x,-.167,z),.032,rounds=6)
    def infill(x0,x1,z0,z1):
        if x1-x0<.004 or z1-z0<.004:return
        b(material,(x0+x1)/2,.218,(z0+z1)/2,x1-x0,.274,z1-z0,.012,True)
    if kind=='solid':
        infill(-W,W,0,H)
    else:
        infill(-W,-half,0,H);infill(half,W,0,H)
        infill(-half,half,top,H)
        if low:infill(-half,half,0,low)
        for s in (-1,1):
            b('oak',s*(half+.071),.105,(low+top)/2,.14,.346,top-low,.012,True)
        b('drift',0,.055,top+.092,2*half+.29,.422,.184,.014,True,exposed='crosscut')
        if kind=='screen':
            # Real depth and a small-bore fixed timber grille. No fake black
            # shadow panel: rear room fixture remains spatially legible.
            for j in range(5):
                x=(j-2)*.182
                b('oak',x,.085,(low+top)/2,.052,.116,top-low,.005,True)
            for z in (1.44,1.88):b('oak',0,.062,z,2*half,.13,.063,.006,True)
            b('drift',0,-.025,low-.066,2*half+.36,.35,.132,.012,True)
        else:
            b('oak',0,.04,-.016,2*half+.14,.44,.064,.006,True,exposed='crosscut')
            f.socket('load',0,.103,.016)
    b('drift',0,.08,H-.03,width,.40,.225,.014,True)
    # A deep fascia and seated projection of the load-bearing corner
    # beam catch ordinary daylight; relief comes from the physical cap.
    b('drift',0,-.095,H-.19,width,.19,.122,.008)
    if not f.lod:
        for x in (-W+.12,0.,W-.12):
            b('oak',x,-.225,H-.06,.154,.275,.152,.007,exposed='crosscut')
            b('endgrain',x,-.369,H-.06,.094,.013,.096,.003)

    # Foot member stops at door bore; all other bases are continuous.
    for s in (-1,1):
        l=W-half if kind!='screen' else W
        if kind=='solid':l=W
        b('drift',s*(W-l/2),.10,.18,l,.44,.22,.014,True)
        if kind!='solid':
            x=s*(W-.174)
            # Angle braces seat into lintel and post, above 2.35 m.
            f.beam('oak',(x,.035,2.40),(s*max(half+.18,W-.66),.035,3.14),.135,.17,.012,True)
            if not f.lod:
                f.beam('oak',(x,-.105,2.51),(x,-.15,2.51),.058,rounds=7)
    f.socket('left',-W,0,0);f.socket('right',W,0,0)

def roof(f,*,width=6.1,depth=8.2,party='north',projection=.37):
    """Low two-slope tile roof on seated wall plates; local long X.
    Party edge at local +Y or -Y retains exact valley with adjacent roof.
    """
    if not 5.9<=width<=6.5 or not 7.8<=depth<=8.3 or party not in ('north','south',None):
        raise ValueError('Unproved folded work roof')
    W=width/2;D=depth/2;rise=1.28;H=3.29
    for s in (-1,1):
        t=D+(0 if party==('north' if s==1 else 'south') else projection)
        def p(x,v,z=0):return x,s*v,H+rise*(1-v/t)+z
        # Top solid substrate. The same closed bed in near & mid carries
        # squared eave roll and occasional roof repair; no flying tiles.
        loop=[p(-W,0),p(W,0),p(W,t),p(-W,t)][::(-1 if s<0 else 1)]
        f.loft('smoked',[[(*v[:2],v[2]+dz) for v in loop] for dz in (-.102,0)],wrap=False)
        # Physical rafter and plate, underneath the actual bed.
        for x in (-W+.12,-W/2,0,W/2,W-.12):
            f.beam('drift',p(x,0,-.15),p(x,t,-.15),.13,.15,.01,True)
        f.beam('drift',p(-W,D,-.21),p(W,D,-.21),.18,.19,.012,True)
        f.beam('drift',p(-W,t,-.115),p(W,t,-.115),.17,.16,.01)
        # Distinct projecting rafter feet on the outside edge; keep party
        # valley clean; fascia is an actual timber strip under ceramic.
        if t>D:
            for x in np.linspace(-W+.14,W-.14,8):
                q=p(x,t,-.125)
                f.box('oak',*q,.15,.19,.13,.009,exposed='crosscut')
        n=ceil(width/.23)
        for j in range(n):
            x=-W+(j+.5)*width/n
            stations=[p(x,i*t/4,.017) for i in range(5)]
            if f.lod:roll(f,stations,.109,foot=.072,crest=.047)
            else:
                for a,b in zip(stations,stations[1:]):f.beam('smoked',a,b,.112,rounds=7)
    f.beam('smoked',(-W,0,H+rise+.048),(W,0,H+rise+.048),.18,rounds=8)

def valley(f,*,length=6.1,start_z=3.292):
    """Open zinc/bronze-darkened clay-lined shared valley, local +Y high.
    Its ends match over actual neighbour roofs; no fake ground drain.
    """
    if not 5.9<=length<=6.3:raise ValueError('Unproved valley pitch')
    # Lower end line gently falls south by 1.0%. Liner fits inside both
    # actual sloping tiled beds. Side tabs sit above the low ceramic edge.
    # Opaque dark fired channel stem with positive physical seating.
    for side in (-1,1):
        p=[(0,-length/2,start_z),(side*.21,-length/2,start_z+.085),
           (side*.21,length/2,start_z+.085+length*.01),(0,length/2,start_z+length*.01)]
        if side<0:p=p[::-1]
        # Actual seating wedge returns down through both roof skins.
        # High end rises 122mm across two modules. Without this curb the
        # upper valley would hang above tiles by ~70mm.
        f.loft('drift',[[(*v[:2],3.225) for v in p],[(*v[:2],v[2]-.045) for v in p]],wrap=False)
        f.loft('smoked',[[(*v[:2],v[2]+z) for v in p] for z in (-.055,0)],wrap=False)
    f.socket('outfall',0,-length/2,start_z)
    f.socket('infall',0,length/2,start_z+length*.01)
