"""Independently placeable paving furniture. Dimensions are in metres.

Centre the piece on the highest sample of its paving bed. X runs along
the curb and -Y faces traffic. The stones bed below the datum and the
bars span a recessed, dark invert. These are surface inlets on continuous
paving, not holes through the terrain or entrances to another cell.
"""
from functools import partial, wraps
from math import pi, tau, cos, sin, ceil, hypot, exp
from weathering import Loss, variant

def _stock(kind,radius):
    guard=kind=='guard'
    return dict(kind=kind,radius=radius,height=.67 if guard else .04,
                embed=.10 if guard else .045,max_delta=.045 if guard else .015)

KIT={
    'DrainSlot':_stock('drain',.402),
    'DrainShell':_stock('drain',.322),
    'QuayScupper':_stock('drain',.428),
    'CoverRound':_stock('cover',.330),
    'CoverGrid':_stock('cover',.356),
    'RubStone':_stock('guard',.237),
    'RubPost':_stock('guard',.215),
}

def _peen(f,x,y,z,r=.012,m='iron'):
    # A square-shank pin worked over the washer. Align the peened diamond
    # to the same face as the casting, including on the vertical cheeks.
    if f.lod:return
    from polish import diamond
    diamond(f,m,x,y,z,((r*.86,-.007),(r,.001),(r*.69,.004),(r*.32,.005)))

def _bed(f,a,b,stone,limit,*,round_plan=False):
    """Broken bedding stones and packed joints. a,b measure the metal half spans.
    The exposed edge dies below paving level even on the low side of a seat.
    """
    compact=getattr(f,"profile","source")=="game"
    outline=[]
    if round_plan:
        n=16 if f.lod or f.lean else 100
        for j in range(n):
            u,v=cos(tau*j/n),sin(tau*j/n)
            outline.append((u,v))
    else:
        corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
        for (u,v),(x,y) in zip(corners,corners[1:]+corners[:1]):
            n=3 if f.lod or f.lean else ceil(hypot(a*(x-u),b*(y-v))/.018)
            outline.extend((u+(x-u)*i/n,v+(y-v)*i/n) for i in range(n))
    r=f.r
    phase=r.random()*tau
    # Spaced stone repairs and the approach of a silted wheel track depend
    # only on the stock key. Do not vary an instanced mesh on placement.
    fault=r.randint(5,8)
    track=r.uniform(-.6,.6)*a
    width=r.uniform(.019,.042)
    shift=(r.random(),r.random())
    bands=[]
    keep=set()
    for i,(u,v) in enumerate(outline):
        x,y=u*a,v*b
        def point(dist,h):
            return (x+dist*u,y+dist*v,h)
        # Keep even the splayed corners and their relief inside the original
        # radial clearance. The buried skirt provides the required embedment.
        space=(limit-.006-hypot(x,y))/hypot(u,v)
        if f.lod:
            # A 12-sided rebate can recede by 9.3 mm at mid-chord,
            # in addition to its taper. Keep the low ring over stone.
            toe=min(space,.062)
            bands.append(([point(-.018 if round_plan else -.012,.020),point(.020,.020),
                           point(toe,-.0065),point(toe,-.069)],(stone,stone,'earth')))
            continue
        t=i*tau/len(outline)
        wash=max(0,cos(t*9+phase+.49*sin(17*t)))**5
        # Narrow mortar beds interrupt the lip. Recess the shared end of
        # each pair of stones and carry the same break through the shoulder.
        seam=(i+int(phase*5))%max(1,round(len(outline)/fault))
        crack=1 if seam==0 else .25 if seam==1 else 0
        rough=r.uniform(-1,1)
        sink=max(-.006,.003*cos(4*t+phase)+.0013*rough-.008*crack-.003*wash)
        # Strike the repair flush. A broken stone arris remains close
        # to the frame. A broader, continuous fillet of rammed fines
        # reaches below even the worst permitted 15 mm crossfall.
        chip=.004*crack+.003*wash
        rim=max(.013,.021+.002*sin(15*t+phase)+.0014*rough-chip)
        joint=rim+.003+.001*wash+.002*crack
        # Gentle lobes independent of the chips in the rim
        # carry the contact patch across the lower stones. The fillet fans
        # out along a worn track on the traffic side without growing a lip.
        trail=max(0,-v)*exp(-((x-track)/(2.2*width))**2)
        spread=.075+.013*cos(5*t+phase)+.008*sin(11*t+1.53*phase)+.041*trail
        toe=min(space,spread)
        if compact and round_plan:
            # The radial allowance is narrower than the usual wash fan.
            # Compress its range into the available annulus instead of
            # clipping every lobe to exactly the same circle.
            flow=min(1,max(0,.46+(spread-.075)/.034+.16*sin(19*t+phase)))
            toe=joint+.017+(space-joint-.017)*flow
        def bank(t):return joint+t*(toe-joint)
        face='basalt' if seam==0 else ('worn' if wash>.34 else stone)
        bands.append(([
            point(-.010,.017),point(.003,.020+.46*sink),
            point(.008,.023+.69*sink),point(rim-.003,.022+sink),
            point(rim,.017+.47*sink),point(joint,.016+.2*sink),
            point(bank(.18),.014+.32*sink),
            point(bank(.56),.007+.001*sin(9*t+phase)),
            point(toe,-.0065),point(toe,-.069)],
            ('basalt','worn',face,face,'basalt','wet','basalt','basalt','earth')))
        if f.lean:bands[-1]=([bands[-1][0][j] for j in (0,4,7,8)],('worn' if seam else 'basalt',face,'basalt'));continue
        if compact:
            # Select stations after creating the full outline. Retain the
            # same crossfall, silt fans and broken joints as the master.
            if seam==0:keep.update(((i-1)%len(outline),i,(i+1)%len(outline)))
            if i%3==0 or wash>.42 or (abs(u)==1 and abs(v)==1):keep.add(i)
            points,_=bands[-1]
            if round_plan:points[7]=point(bank(.46),.0056+.0006*sin(9*t+phase))
            bands[-1]=([points[j] for j in (0,2,4,5,7,8,9)],
                       ('worn',face,'basalt','wet','basalt','earth'))
    if keep:bands=[bands[i] for i in sorted(keep)]
    for j,(p,finishes) in enumerate(bands):
        q=bands[j-1][0]
        for k,m in enumerate(finishes):
            pts=[q[k],q[k+1],p[k+1],p[k]]
            f.face(m,pts,shift,uv=[pt[:2] for pt in pts] if k<len(finishes)-1 else None)

def _frame(f,w,d,m):
    # Rebated socket and the two through rails. Drop the end bars between
    # them so rain can enter from either side of the paving.
    f.box('shadow',0,0,.008,w-.024,d-.024,.023,.003)
    for s in (-1,1):
        f.box(m,0,s*(d-.036)/2,.015,w,.036,.029,.004)
        f.box(m,s*(w-.036)/2,0,.015,.036,d-.063,.028,.004)
        for t in (-1,1):
            _peen(f,t*(w-.049)/2,s*(d-.036)/2,.029,.013,
                  'bronze' if m=='iron' else 'iron')

def _settled(build):
    # Common fitting datum. The lower ironwork still clears the uncut
    # paving by about 5 mm at the bottom of the grate openings.
    @wraps(build)
    def place(f,**options):
        with f.at(z=-.014):build(f,**options)
    return place

@_settled
def slot(f,*,quay=False):
    # The broad quay variant catches straw on two runs of sloped teeth.
    # The street grate has narrow parallel slots and a repaired end cramp.
    w,d=(.734,.367) if quay else (.712,.303)
    a,b=w-.086,d-.081
    _bed(f,a/2,b/2,'basalt' if quay else 'patina',KIT['QuayScupper' if quay else 'DrainSlot']['radius'])
    _frame(f,a,b,'iron')
    n=10 if quay else 13
    span=a-.071
    if quay:f.box('iron',0,0,.022,span+.017,.036,.019,.003)
    for j in range(1,n):
        x=span*(j/n-.5)
        if quay:
            for s in (-1,1):
                f.beam('iron',(x-.022,0,.022),(x+.021,s*(b/2-.026),.022),.027,.019,.003)
        else:f.box('iron',x,0,.02,.022,b-.045,.022,.003)
    if not f.lod:
        for s in (-1,1):
            x=(.171 if quay else .22)*s
            # Through straps seated on the long frame. Both tails disappear
            # into the setting stone outside the rebated edge.
            y=s*(b/2-.004)
            f.box('iron',x,y,.014,.041,.064,.038,.005)
            _peen(f,x,y,.032,.01)

@_settled
def grid(f):
    # Removable inlaid lattice. One direction of flat bar laps the other.
    _bed(f,.201,.201,'patina',KIT['CoverGrid']['radius'])
    _frame(f,.402,.402,'bronze')
    for i in range(-3,4):
        x=i*.045
        f.box('iron',x,0,.016,.021,.359,.02,.003)
        f.box('iron',0,x,.023,.359,.019,.016,.003)
    for s in (-1,1):
        for t in (-1,1):_peen(f,s*.135,t*.135,.031,.01,'bronze')

def _casting(f,m,section,n):
    # Give both visible edges of the cover seam a common phase and
    # less than 1 mm chord recession, even at maximum diameter.
    if getattr(f,"profile","source")=="game" and not f.lod:
        from polish import turned
        if f.lean:
            k=8 if n<=12 else 14;rings=[[(r*cos(i*tau/k),r*sin(i*tau/k),z) for i in range(k)] for z,r in (section[-2:] if n>12 and len(section)>2 else section)]
            f.loft(m,rings,cap=False,wrap=False);return f.face(m,rings[-1]) if section[-1][1]>=section[0][1] or n<=12 or m!='iron' or len(section)==2 else None
        return turned(f,m,0,0,section,16 if n<=12 else 40,0)
    f.turn(m,0,0,section,n)

def _pan(f,rad,stone):
    # A splayed stone shoulder beds the cast-iron rebate. The dark
    # backing sits below all the openwork, clear of the parent paving.
    _bed(f,rad-.042,rad-.042,stone,rad+.015,round_plan=True)
    _casting(f,'iron',[(.006,rad-.042),(.027,rad-.047),(.028,rad-.074),(.015,rad-.077)],24)
    _casting(f,'shadow',[(.011,rad-.072),(.019,rad-.072)],24)

@_settled
def shell(f):
    # A fluted scallop grate. Each rib starts in the transverse hinge
    # and ends on the cast ring, following a fan instead of a cartwheel.
    _pan(f,.306,'patina')
    r=.237
    for i in range(13):
        a=(.074+i/12*.852)*tau-pi/2
        f.beam('iron',(0,-.115,.02),(r*cos(a),r*sin(a),.02),.022,.019,.002)
    f.box('iron',0,-.129,.021,.106,.064,.022,.004)
    for x in (-.034,.034):
        f.box('bronze',x,-.181,.021,.022,.117,.019,.004)
        _peen(f,x,-.129,.032)
    for a in (0,pi/2,pi):
        _peen(f,.245*cos(a),.245*sin(a),.028,.013,'bronze')

@_settled
def round_cover(f):
    # A fitted inspection plate. Closed sectors between the radial ribs
    # distinguish the cover from an open drain. The two lifting eyes are
    # cast slots under a bar, not projecting handles.
    _pan(f,.315,'patina')
    _casting(f,'iron',[(.013,.229),(.025,.227)],22)
    for i in range(8):
        with f.at(a=tau*i/8):
            f.box('iron',0,.127,.025,.024,.189,.012,.003)
            if i in (2,6):
                f.box('shadow',0,.151,.025,.067,.033,.009,.004)
                f.box('bronze',0,.151,.031,.084,.012,.009,.002)
            else:_peen(f,0,.193,.031,.013,'bronze')
            _peen(f,0,.254,.028,.012)
    _casting(f,'bronze',[(.019,.058),(.031,.057),(.034,.05)],12)
    if not f.lod:
        with f.at(a=pi/4):f.box('iron',0,0,.033,.053,.053,.008,.003)

def rub_stone(f):
    # A wheel is turned aside by the batter of the nose. A shallow hollow
    # worn across it is subtracted by the shared loss operator on the near mesh.
    f.box('basalt',0,0,-.044,.316,.331,.177,.008)
    f.hit(0,0,.033,.282,.303,.308)
    f.hit(0,.036,.263,.237,.209,.361)
    rings=[]
    for z,w,front,back,c in ((.022,.144,-.151,.151,.041),
            (.089,.145,-.147,.153,.047),(.175,.139,-.117,.153,.048),
            (.329,.119,-.058,.142,.043),(.425,.109,-.017,.134,.032),
            (.451,.089,.012,.117,.021)):
        rings.append([(x,y,z) for x,y in ((-w+c,front),(w-c,front),(w,front+c),
            (w,back-c),(w-c,back),(-w+c,back),(-w,back-c),(-w,front+c))])
    f.loft('freestone',rings,(.071,.829))
    if f.lod:return
    # The iron staple arrests a split through the back corner.
    f.box('iron',.023,.062,.449,.099,.022,.013,.003)
    for x in (-.022,.067):
        f.box('iron',x,.062,.429,.014,.022,.048,.003)
        _peen(f,x,.062,.453,.008)

def rub_post(f):
    # Circular shoulder and shrunk tyre. The neck narrows above wheel
    # height so the cart cannot catch a projecting square corner.
    f.turn('basalt',0,0,[(-.139,.198),(.054,.198),(.095,.182),
           (.139,.167),(.384,.122),(.442,.119),(.49,.134),(.54,.126),
           (.583,.104),(.615,.066),(.63,.026)],16)
    f.hit(0,0,.014,.299,.299,.277)
    f.hit(0,0,.346,.22,.22,.508)
    f.turn('iron',0,0,[(.386,.128),(.395,.136),(.461,.132),(.468,.123)],12)
    if f.lod:return
    for i in range(6):
        with f.at(a=tau*i/6):
            f.beam('iron',(0,-.125,.428),(0,-.141,.428),.03,rounds=7)
    f.box('iron',0,.129,.433,.064,.019,.089,.006)

def register(lib):
    """Register all statics and return their conservative placement bounds."""
    lib.update(DrainSlot=slot,DrainShell=shell,QuayScupper=partial(slot,quay=True),
        CoverGrid=grid,CoverRound=round_cover,
        RubStone=variant('RubStone',rub_stone,[
            Loss('freestone',(.008,-.104,.217),(0,1,-.29),(.142,.076,.086),.019,.023,42)]),
        RubPost=variant('RubPost',rub_post,[
            Loss('basalt',(-.051,-.145,.211),(.3,1,0),(.102,.079,.121),.018,.023,45)]))
    return KIT
