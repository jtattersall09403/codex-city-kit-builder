"""Imperial wall and tower remains. Metres above the bailey, front at -Y.

Use a common scarp grid of 6.4 m. A height trace is the surviving wall, not
an extra crenellation band. Partial arches grow out of the surviving jamb.
"""
import settled_flags
from math import pi, sin, cos, ceil
from functools import partial
from random import Random

# Surveyed from the front towards the right, back, then left. The four
# corner heights are SW, SE, NE, NW. On each face a positive number is an
# intact arch crown. A signed pair leaves a springing on the corresponding side.
TOWERS = {
    'KeepBelfry': (6.84, (15.33, 17.74, 9.12, 14.67), (14.88, (-1, 11.53), 0, 13.42)),
    'KeepRiven': (4.24, (5.23, 9.63, 13.41, 6.88), ((1, 7.11), 9.57, (-1, 8.13), 0)),
    'KeepBeacon': (5.64, (14.27, 12.55, 7.42, 15.16), (12.27, (1, 6.78), (1, 9.34), 13.26)),
    'KeepStub': (2.72, (6.17, 3.62, 4.43, 8.54), (0, 0, 0, (1, 5.15))),
    'KeepOratory': (4.95, (11.97, 13.27, 7.34, 5.23), (10.91, (-1, 8.45), 0, 0)),
}

# Eight nominal 0.8 m bays. Descending traces stop inside a real broken
# course. Different depth traces let the common rampart turn a corner.
WALLS = {
    'RuinFall':   (6.48, 5.92, 3.76, 2.18, 1.54, 1.19, 2.26, 3.51),
    'RuinRake':   (3.47, 3.11, 3.89, 4.09, 5.25, 6.83, 6.61, 7.52),
    'RuinScarp':  (8.08, 6.81, 6.61, 7.03, 6.49, 5.86, 4.31, 3.59),
    'RuinTooth':  (5.84, 7.41, 6.36, 6.04, 7.21, 5.96, 6.49, 6.28),
    'RuinBreach': (4.12, 2.72, 1.49, 1.12, 1.17, 2.31, 3.65, 6.12),
    'RuinLoophole': (6.95, 6.62, 8.18, 7.32, 7.41, 6.28, 5.93, 6.12),
    'RuinGate':   (7.93, 7.21, 6.36, 5.48, 5.62, 6.74, 7.95, 8.81),
}


def stone(f, rng, x, y, z, w, d, h, mat='patina', bite=.18):
    """A split, pitched stone. The sole sits below its bed to key it in."""
    if f.lod:
        f.box(mat, x, y, z+h*.43, w, d, h)
        return
    # Bond cuts belong on the wall below this split fragment.
    if mat in ('oldstone','splash'):mat=settled_flags.single(mat)
    c = min(w,d)
    cut = [c*rng.uniform(.083,.282) for _ in range(4)]
    a,b,c,e = cut
    points = [(a-w/2,-d/2),(w/2-b,-d/2),(w/2,b-d/2),(w/2,d/2-c),
              (w/2-c,d/2),(e-w/2,d/2),(-w/2,d/2-e),(-w/2,a-d/2)]
    dx,dy = rng.uniform(-.09,.09)*w, rng.uniform(-.08,.08)*d
    tilt = rng.uniform(-bite,bite)
    foot, top = [], []
    for u,v in points:
        foot.append((x+u,y+v,z-.071*h-.009))
        k = rng.uniform(.74,.99)
        loss = tilt*2*u/w+rng.uniform(-bite*.68,bite*.34)
        top.append((x+u*k+dx,y+v*k+dy,z+h*(1+loss)))
    shift=(rng.random(),rng.random())
    if f.lean:foot,top=foot[::2],top[::2]
    f.loft(mat,[foot,top],shift,False)
    if f.lean:f.face(mat,foot[::-1],shift);return f.face(mat,top,shift)
    f.face(mat,foot[::-1],shift)
    crest = (x+dx,y+dy,z+h*1.044)
    for i,p in enumerate(top):
        f.face(mat,[top[i-1],p,crest],shift)


def fracture(f,rng,left,right,y,d,bed,heights,*,face=True):
    """A bonded core ending in two broken lifts and an exposed rubble heart."""
    pitch = (right-left)/len(heights)
    for i,high in enumerate(heights):
        x = left+(i+.5)*pitch
        h = high-bed
        if h < .086:
            continue
        cap = min(.431+rng.uniform(-.072,.068),h)
        depth = d+rng.uniform(-.043,.062)
        if h > cap+.016:
            f.box('oldstone',x,y,bed+(h-cap)*.5-.018,pitch+.013,depth,h-cap+.036)
        # Split cap lifts into a surviving dressed face, recessed fill and
        # a returning inner skin. Stagger the cracks through the thickness.
        if f.lod:
            f.box('patina',x,y,high-cap*.56,pitch+.008,d,cap)
            continue
        stone(f,rng,x,y,high-cap,pitch+.025,depth*.994,cap*.85,'oldstone')
        for s in (-1,1):
            z = high-cap*.512
            stone(f,rng,x,y+s*d*.342,z,pitch+.029,d*.362,
                  cap*rng.uniform(.45,.86),'patina' if s<0 else 'oldstone',.24)
        for j in range(3):
            r = rng.uniform(.128,.34)
            stone(f,rng,x+pitch*(j-1)*.29,y+rng.uniform(-.146,.146)*d,
                  high-cap*.311,r,r*rng.uniform(.69,1.28),r*.883,
                  rng.choice(('patina','oldstone','splash')),.34)
        # Return the fractured core down the torn edge. The narrow stones
        # sit in the exposed section instead of floating outside the wall.
        if not face:
            continue
        for s in (-1,1):
            k = i+s
            if 0 <= k < len(heights):
                start = max(bed,heights[k])
            else:
                continue
            if high-start < .61:
                continue
            rows = ceil((high-start)/.435)
            for j in range(rows):
                size = (high-start)/rows
                z = start+size*j
                stone(f,rng,x+s*pitch*.48,y+rng.uniform(-.12,.12),z,
                      pitch*rng.uniform(.31,.64),d*rng.uniform(.48,.94),size,
                      'oldstone' if j%3 else 'patina',.24)


def arch(f,y,spring,r,rise,d,*,side=0,weather=False):
    """Relieving arch or partly standing springing, with returning reveals."""
    n = 7 if f.lod else 15
    count = n if not side else (2 if f.lod else 4)
    for j in range(count):
        i = n-1-j if side<0 else j
        a,b = i*pi/n,(i+1)*pi/n
        w = .398 if abs(i-n//2) else .478
        if side and j==count-1:
            if side<0:
                a += .049
            else:
                b -= .049
        proj = .055+.034*cos(i*3.8)
        arc = [(t,u) for t,u in [(a,0),(a,w),(b,w),(b,0)]]
        damp=weather and i in (0,1,4,9,10,13)
        f.slab('splash' if damp else 'patina' if i%4 else 'freestone',
               [((r+u)*cos(t),spring+(rise+u)*sin(t)) for t,u in arc],y,d+proj*2)
        if not f.lod and not (weather and i in (2,3,9,10,11,14)):
            f.slab('freestone',[((r+.06+.247*u)*cos(t),spring+(rise+.06+.247*u)*sin(t))
                                for t,u in arc],y-d*.5-.082,.091)
        if not side:
            # Fill to a common bed above the arch without a rectangular
            # lintel passing through the opening.
            l,h = (r+w-.071)*cos(a), (r+w-.071)*cos(b)
            base = spring+rise+.54
            f.slab('oldstone',[(h,spring+(rise+w-.077)*sin(b)),
                                (l,spring+(rise+w-.077)*sin(a)), (l,base),(h,base)],y,d-.047)


def lancet(f,y,base,top,width,d):
    """Narrow opening and recessed returns through a standing wall panel."""
    r = .298
    spring = top-.819
    sill = max(base+.549,spring-1.819)
    f.box('oldstone',0,y,(base+sill)/2,width,d,sill-base+.034)
    for s in (-1,1):
        f.box('oldstone',s*(width*.5+r)*.5,y,(top+sill)*.5,
              width*.5-r,d,top-sill+.019)
        if not f.lod:
            f.box('patina',s*(r+.098),y,(spring+sill)*.5,.218,d+.183,spring-sill+.043,.017)
    f.box('patina',0,y,sill-.06,1.25,d+.247,.211,.016)
    f.arch('patina',0,y,spring,r,.221,d+.165,9,.406)
    f.box('oldstone',0,y,top-.221,.724,d,.48)


def tower(f,bed,corners,openings):
    """Build the complete shell, preserving the bearing faces on the podium."""
    if len(corners)!=4 or len(openings)!=4 or not 2.25<=bed<=8 or min(corners)<bed:
        raise ValueError('Provide four tower corners and faces above the common bed.')
    rng = Random(f.key+'/face')
    for j,eye in enumerate(openings):
        left,right = corners[j],corners[(j+1)%4]
        with f.at(a=j*pi/2):
            y,d = -2.904,1.051
            # Slit windows in selected lower rooms.
            if bed>4 and j in (0,3):
                lancet(f,y,-.816,bed,6.41,d)
            else:
                f.box('oldstone',0,y,(bed-.816)/2,6.41,d,bed+.85)
            f.hit(0,y,(bed-.816)/2,6.41,d,bed+.816)
            f.box('splash',0,y,.421,6.46,d+.131,.942,.018)
            f.box('patina',0,y,bed-.073,6.57,d+.276,.291,.019)
            if not f.lod:
                for i in (-2,-1,1,2):
                    f.box('patina',i*.968,y-.561,bed-.41,.273,.34,.604,.018)
                    f.box('freestone',i*.968,y-.579,bed-.231,.398,.406,.186,.019)
            # One bonded corner pier per return. An intact cap survives only
            # where the adjoining parapet still reaches the same course.
            x = -2.898
            f.box('oldstone',x,y,left*.49,1.324,1.335,left*.98+.172,.022)
            f.hit(x,y,left/2,1.323,1.331,left)
            for z in (.69,bed-.109,bed+3.428,bed+7.58):
                if z<left-.453:
                    f.box('patina',x,y,z,1.54,1.555,.357,.021)
                    if not f.lod:
                        f.box('freestone',x,y,z+.211,1.439,1.438,.113,.014)
            fracture(f,rng,x-.689,x+.693,y,1.334,left*.98,
                     [left+.182,left+rng.uniform(.212,.669)],face=False)
            if not eye:
                h = [left-.452,left-1.41,bed+.234,bed+.076,bed+.32,right-2.121,right-.801]
                fracture(f,rng,-2.624,2.624,y,d,bed,[max(bed+.128,k) for k in h])
                continue
            side,spring = eye if isinstance(eye,tuple) else (0,eye-1.852)
            rise,r = 1.852,1.257
            if spring<bed+.648 or (not side and min(left,right)<spring+.57):
                raise ValueError('An arch needs both springing stones.')
            for sign,h in ((-1,left),(1,right)):
                u,v = (-2.677,-r) if sign<0 else (r,2.677)
                if side and side!=sign:
                    fracture(f,rng,u,v,y,d,bed,[bed+.218,bed+.52] if sign==1 else [bed+.52,bed+.218])
                    continue
                f.box('oldstone',(u+v)/2,y,(bed+spring)/2,v-u,d,spring-bed+.053)
                f.box('freestone',sign*(r+.142),y,(bed+spring)/2,.295,d+.147,spring-bed+.062,.019)
                f.box('patina',sign*(r+.311),y,spring,.707,d+.349,.321,.017)
                f.hit((u+v)*.5,y,(bed+spring)/2,v-u,d,spring-bed)
                top = spring+rise+.54 if not side else spring+.213
                a = (u if sign<0 else r+.276)
                b = (v-.276 if sign<0 else v)
                fracture(f,rng,a,b,y,d,spring,[max(spring+.211,h-.42),max(spring+.158,top-.241)]
                         [::1 if sign<0 else -1],face=False)
            arch(f,y,spring,r,rise,d,side=side)
            if not side:
                crown = spring+rise+.49
                fracture(f,rng,-1.721,1.721,y,d,crown,
                         [crown+k for k in (.187,.624,.471,1.13,.646)],face=False)
            else:
                fracture(f,rng,-r,r,y,d,bed,[bed+.52,bed+.178,bed+.13,bed+.294],face=False)


def wall(f,trace,*,window=False):
    """An 8-stone station curtain wall. Preserve the 6.4 m bearing grid."""
    if len(trace)!=8 or min(trace)<.991 or max(trace)>12:
        raise ValueError('Expected eight elevations between 0.991 and 12 metres.')
    rng = Random(f.key+'/loss')
    d = 1.36
    z = min(trace)-.465
    if window:
        lancet(f,0,-.719,z,6.4,d)
    else:
        f.box('oldstone',0,0,(z-.719)*.5,6.401,d,z+.725)
    f.hit(0,0,(z-.719)*.5,6.401,d,z+.719)
    for i,h in enumerate(trace):
        if h-z>.35:
            f.hit(.8*(i-3.5),0,(z+h-.136)*.5,.8,d,h-z-.136)
    fracture(f,rng,-3.2,3.2,0,d,z,trace)
    for s,h in ((-1,trace[0]),(1,trace[-1])):
        x = s*2.769
        cap = min(5.31,h-.241)
        f.box('oldstone',x,0,cap*.5,.829,1.934,cap+.031,.017,True)
        f.box('oldstone',x,0,.482,.979,2.311,1.046,.018)          # a dry hill: the stain of the water line is the city wall's
        for v in (.998,3.842,cap):
            if v<=cap+.01 and abs(v-cap)>.344 or v==cap:
                f.box('patina',x,0,v,.947,2.138,.267,.018)
    # The string course breaks where the parapet went down.
    for i in range(8):
        if trace[i] > 5.37:
            x=.8*(i-3.5)
            f.box('patina',x,0,5.045,.808,1.563,.254,.012)
            if not f.lod:
                f.box('freestone',x,-.731,4.753,.211,.21,.396,.018)


def register_parts(lib):
    lib['KeepWard'] = watch
    lib['RuinHaunch'] = haunch
    lib['RuinScree'] = scree
    for key,profile in TOWERS.items():
        lib[key] = partial(tower,bed=profile[0],corners=profile[1],openings=profile[2])
    for key,trace in WALLS.items():
        lib[key] = partial(wall,trace=trace,window=key=='RuinLoophole')

def watch(f):
    """A climbable shell of the old ducal seat. The open dogleg at the
    crown clears two full runs above the last covered landing. Each stair
    quarter-turn rests on two exterior walls and the square central newel.
    """
    n,run,rise = 14,2.112,.16
    from tower_masonry import pier
    top = 8*rise*n
    rng = Random(f.key+'/parapet')
    pier(f,0,0,(top-.52)/2,run,run,top+.37,.013,core=True,landing=8*rise)
    # The coping on the four batter walls projects under the perimeter.
    # Bed the margin higher where it bears on those stones.
    from settled_flags import floor
    def margin(x,y):
        return .016*max(0,min(1,(max(abs(x),abs(y))-2.097)/.299))
    floor(f,5.734,5.74,.378,camber=margin)
    f.socket('entry',1.858,-3.588,.012,0)
    f.socket('crown',-1.89,1.89,top,.5*pi)
    for j in range(4):
        with f.at(a=j*pi/2):
            y,d = -3.077,.726
            if not j:
                for x,w in [(-1.241,4.393),(3.075,.729)]:
                    f.box('oldstone',x,y,2.31,w,d,5.62,.017,True)
                f.box('oldstone',1.838,y,4.541,1.802,d,1.164,.017,True)
                for s in (-1,1):
                    if f.lod:
                        f.box('patina',1.834+s*.909,y,1.313,.234,d+.274,2.64)
                    f.hit(1.834+s*.909,y,1.313,.234,d+.274,2.64)
                    f.box('freestone',1.834+s*.967,y,2.568,.294,d+.363,.212,.019)
                with f.at(x=1.834):
                    arch(f,y,2.62,.792,.857,d,weather=True)
                doorway_weather(f,rng)
                # Preserve the approach bearing. The visible threshold
                # ends against the first course instead of passing under it.
                if f.lod:
                    f.box('flags',1.834,y,-.181,1.87,1.263,.37,.012,True)
                else:
                    f.hit(1.834,y,-.181,1.87,1.263,.37)
                    # The adjacent corner spur stands 19 mm above the ring.
                    with f.at(1.834,-3.287,.022):
                        floor(f,1.87,.843,.388,pitch=(2,1),seed='sill',
                              camber=lambda x,y:.013,hit=False)
            # Arrowslits follow the landings, illuminating each turn. The
            # interior reveal sits flush with the stair-facing wall.
            z = 0 if j else 5.12
            f.hit(0,y,(z+top)*.5,6.86,d,top-z)
            levels = []
            for i in range((j-1)%4,15,4):
                entry = i*1.28+.86
                if entry+2.158>top or entry<z:
                    continue
                levels.append(entry)
                head = entry+1.634
                f.box('oldstone',0,y,(z+entry)*.5,6.873,d,entry-z+.016)
                for x,w in ((-2.836,1.21),(.991,4.891)):
                    f.box('oldstone',x,y,entry+1.095,w,d,2.203)
                x = -1.846
                for s in (-1,1):
                    f.box('patina',x+s*.471,y-.09,entry+.817,.192,d+.15,1.649)
                f.arch('patina',x,y-.082,head,.378,.181,d+.128,7,.364)
                f.box('patina',x,y-.085,entry-.083,1.238,d+.142,.178,.014)
                f.box('oldstone',x,y,head+.462,.806,d,.272)
                z = entry+2.17
            f.box('oldstone',0,y,(top+z)*.5,6.879,d,top-z+.018)
            for s in (-1,1):
                offset=2.744 if j==0 and s==1 and not f.lod else 0
                pier(f,s*3.093,y-.199,top*.48+offset*.5,.742,.769,top*.96+.334-offset,.015)
            for z in (.694,5.12,10.24,15.36,top-.121):
                spans = [(0,7.102)]
                if any(h-.518<z<h+2.325 for h in levels):
                    spans = [(-2.979,1.162),(1.149,4.804)]
                if j==0 and z<1:
                    f.box('splash',-1.262,y-.141,z*.47,4.38,d+.249,.982,.019)
                    continue
                for cx,w in spans:
                    f.box('patina' if z>1 else 'splash',cx,y-.143,z,w,d+.272,.319 if z>1 else 1.526,.016)
                    if z>1 and not f.lod:
                        f.box('freestone',cx,y-.235,z+.217,w-.016,d+.098,.131,.014)
            # Paired corbels project to support the wider parapet.
            for i in range(7):
                x = (i-3)*1.003
                f.box('patina',x,-3.669,top-.567,.412,.489,.614)
                if not f.lod:
                    f.box('freestone',x,-3.706,top-.289,.563,.676,.253,.023)
            f.box('patina',0,-3.339,top-.063,7.826,1.16,.339,.019)
            parapet(f,rng,j,top)
    # Core forms the inner guard wall. No floor intersects a rising flight.
    for i in range(n+1):
        with f.at(a=(i+1)*pi/2):
            z = 8*rise*i
            if i:
                f.box('flags',-1.9,-1.9,z-.153,1.697,1.697,.306,.013,True)
            else:
                # The paved floor already forms the first landing.
                f.hit(-1.9,-1.9,z-.153,1.697,1.697,.306)
            if i==n:
                continue
            if f.lod:
                f.slab('patina',[(-1.06,z-.24),(1.06,z+1.04),(1.06,z+1.28),(-1.06,z)],-1.893,1.688)
                continue
            for k in range(8):
                x=run*((k+.5)/8-.5)
                h=z+rise*(k+1)
                # Recess the riser 10 mm below the walking datum. Keep full collision.
                f.hit(x,-1.893,h-.204,.271,1.689,.408)
                f.box('patina',x,-1.893,h-.209,.271,1.689,.398)
                settled_flags.fitted(f,'flags',(i,k),x-.009,-1.889,h-.039,.273,1.687,.08,.009)
    f.box('flags',-.842,-.001,top-.141,3.804,2.127,.281,.014,True)
    f.box('flags',-.865,-1.907,top-.141,3.75,1.708,.281,.014,True)
    f.box('flags',1.871,-2.141,top-.126,1.743,1.187,.252,.014,True)
    f.box('flags',1.871,-1.298,top-.058,1.743,.516,.116,.012,True)
    for j in range(2):
        with f.at(a=-j*pi/2):
            f.hit(0,.982,top+.427,2.076,.181,.852)
            if f.lod:
                f.box('oldstone',0,.982,top+.427,2.076,.181,.852)
                f.box('patina',0,.982,top+.886,2.114,.276,.147)
                continue
            f.box('splash',0,.982,top+.173,2.076,.202,.362,.008)
            f.box('oldstone',0,.982,top+.566,2.049,.18,.461,.015)
            for i in range(4):
                x=(i-1.5)*.523
                h=.089 if j and i==2 else .178
                stone(f,rng,x,.982,top+.781,.537,.27,h,'patina',.112)
            x = -.192 if j else .337
            spoil(f,rng,x,1.038,top+.921,.537,.056)
            rosette(f,rng,x,1.055,top+.918,.174)
            seep(f,rng,x+.074,1.119,top+.902,.589)


def ascent():
    """Continuous nominal walking line through KeepWard, in local coordinates."""
    yield (1.89,-5.049,0)
    for j in range(15):
        a=(j+1)*pi/2
        z=j*1.28
        points=[(-1.89,z)]
        if j<14:
            points.extend([(-1.056,z),(1.056,z+1.28)])
        for x,h in points:
            yield (x*cos(a)+1.89*sin(a),x*sin(a)-1.89*cos(a),h)
    yield (-1.89,-1.89,z)

def haunch(f):
    """Tower shoulder crossing the 0.4 m offset at the satellite's podium."""
    f.box('oldstone',0,0,-.033,1.695,.543,9.82,.013,True)
    f.box('splash',0,0,-4.531,1.816,.58,2.47,.018)
    for z in (-.29,.918,3.873,4.87):
        f.box('patina',0,0,z,1.771,.606,.243,.017)

def scree(f):
    """A broken facing slumped out of its bedding toward +Y."""
    rng = Random(f.key+'/fall')
    for j in range(8):
        h = .269+.34*sin((j+.5)*pi/8)
        with f.at((j-3.5)*.469,rng.uniform(-.15,.02),-.168,rng.uniform(-.22,.22)):
            stone(f,rng,0,0,0,.681,.913,h,'oldstone',.238)
            if not f.lod:
                for i in (-1,1):
                    stone(f,rng,.124*i,-.15,h*.562,.336,.573,
                          h*rng.uniform(.387,.823),rng.choice(('patina','splash')),.418)
    if not f.lod:
        for j in range(31):
            c = rng.uniform(.179,.52)
            with f.at(rng.uniform(-2.18,2.14),rng.uniform(.14,1.24),-.13,rng.random()*pi):
                stone(f,rng,0,0,0,c,rng.uniform(.6,1.33)*c,c*.834,
                      rng.choice(('patina','oldstone','splash')),.39)

def rosette(f,rng,x,y,z,size,count=7):
    """Tiny splayed ferns at a leaking joint. Twisted leaves share a root."""
    if f.lod:
        return
    for i in range(count):
        a=(i+rng.uniform(-.26,.26))*2*pi/count
        w=rng.uniform(.061,.151)*size
        l=rng.uniform(.46,.93)*size
        u=rng.uniform(.216,1.21)*size
        t=rng.uniform(-.31,.56)*size
        def point(reach,h,spread=0):
            return (x+reach*cos(a)-spread*sin(a),y+reach*sin(a)+spread*cos(a),z+h)
        leaf=[point(0,0),point(.32*l,.79*u,w),point(.69*l,u,.63*w),
              point(l,.49*u+t),point(.51*l,u*.937,-w)]
        for j in range(1,4):
            tri=[leaf[0],leaf[j],leaf[j+1]]
            f.face('moss',tri)
            f.face('moss',tri[::-1])


def spoil(f,rng,x,y,z,w,rise):
    """Thin raised mat following the shoulder of a coping, bedded into stone."""
    if f.lod:
        return
    for i in range(5):
        d=w*rng.uniform(.21,.36)
        p=x+(i-2)*w*.168
        v=y+rng.uniform(-.045,.045)
        h=z+rise*rng.uniform(.34,.781)
        x0=d*.68
        y0=d*.41
        foot=[(p-x0,v,z-.126),(p,v-y0,z-.111),(p+x0,v,z-.126),(p,v+y0,z-.111)]
        for a,b in zip(foot,foot[1:]+foot[:1]):
            f.face('moss',[a,b,(p,v,h)])


def seep(f,rng,x,y,z,depth,sign=1):
    """A small finger of growth descending the wet face from its broken joint."""
    if f.lod:
        return
    n=max(2,ceil(depth/.115))
    p=(x,y,z)
    root=(x,y-sign*.218,z-.179)
    strand=[root,p,(x-.032,y,z),(x-.032,root[1],root[2])]
    f.sheet('moss',strand)
    for i in range(n):
        d=depth*(i+1)/n
        q=(x+.076*sin(1.+i*.713),y+sign*(.012+.036*sin(i*.517)),z-d)
        u=rng.uniform(.03,.073)
        e,g=(.022,.018) if getattr(f,'lean',False) else (.009,0.)         # half the leaves are gone: a wider stem, set askew, shows from the side as well as the front
        strand=[p,q,(q[0]-e,q[1]-sign*g,q[2]),(p[0]-e,p[1]-sign*g,p[2])]
        f.sheet('moss',strand)
        for s in (-1,1):
            p0,p1,p2=q
            u*=.78 if (i+s//2)%2 else 1.06
            if s<0:
                p0,p1,p2=[a*.431+b*.569 for a,b in zip(p,q)]
            blade=[q,(p0+s*u,p1+sign*.57*u,p2+.28*u),
                   (p0+s*1.389*u,p1+sign*1.149*u,p2-1.658*u),
                   (p0+.21*s*u,p1+sign*.98*u,p2-1.272*u)]
            if getattr(f,'lean',False) and (i+s//2)%2:continue         # leaves by turns, not in pairs
            f.sheet('moss',blade)
        p=q


def doorway_weather(f,rng):
    """Salt-darkened lower springers, lost arch beads and open pointing."""
    if f.lod:
        return
    for s in (-1,1):
        x=1.834+s*.917
        for k in range(7):
            h=.368
            d=.147+rng.uniform(-.014,.044)
            mat='splash' if k in (0,1,3+(s>0)) else 'patina'
            # Full-depth return joints, with two missing outer noses.
            if k==(5 if s<0 else 3):
                stone(f,rng,x,-3.016,.022+h*k,.271,.844,h,mat,.114)
            else:
                stone(f,rng,x,-3.103,.022+h*k,.272,1.068,h+.038,mat,.087)
    for x,y,z,w in ((.938,-3.623,.735,.211),(2.719,-3.512,1.491,.307),
                    (2.348,-3.538,3.411,.396),(1.624,-3.537,3.832,.335)):
        spoil(f,rng,x,y,z,w,.062)
        rosette(f,rng,x,y,z,.187)
    for x,z,d in ((1.244,3.63,.582),(1.534,3.832,1.058),(2.719,2.678,.822),
                  (2.854,2.524,1.421),(2.553,3.42,.336)):
        seep(f,rng,x,-3.593,z,d,-1)
    # At the dressed shoulder, expose rain-streaked courses down to the apron.
    for j in range(6):
        x=3.094+rng.uniform(-.016,.016)
        y=-3.276+rng.uniform(-.035,.032)
        mat=('splash','splash','splash','patina','oldstone','oldstone')[j]
        if j==3:
            stone(f,rng,x,y,.431*j,.752,.789,.467,mat,.144)
        else:
            f.box(mat,x,y,.218+.431*j,.763,.784,.458,.019)
    stone(f,rng,2.988,-3.692,-.149,.479,.352,.232,'splash')
    rosette(f,rng,2.816,-3.624,.449,.217)
    rosette(f,rng,2.915,-3.64,.443,.166)
    rosette(f,rng,2.906,-3.781,.041,.415)
    spoil(f,rng,2.948,-3.756,.038,.604,.097)


def parapet(f,rng,j,top):
    """The crown retains most of the battlement. Two breaches expose its fill."""
    f.box('oldstone',0,-3.217,top+.424,7.544,1.058,.869,.018,True)
    if f.lod:
        f.box('patina',0,-3.256,top+.852,7.634,1.122,.188)
    else:
        # Weathering is strongest below the lost backs of the coping stones.
        for i in range(8):
            x=.948*(i-3.5)
            washed=(i-2*j)%5 in (1,2)
            if washed:
                stone(f,rng,x,-2.706,top+.034,.978,.159,.621,'splash',.188)
            depth=1.084
            if j==1 and i==3 or j==3 and i==6:
                depth=.68
                spoil(f,rng,x,-2.768,top+.854,.703,.078)
                rosette(f,rng,x,-2.768,top+.859,.374)
            stone(f,rng,x,-3.256,top+.789,.968,depth,.179,
                  'splash' if washed and i%3 else 'patina',.188)
            if washed:
                spoil(f,rng,x-.155,-2.813,top+.934,.498,.074)
                if i%2:
                    seep(f,rng,x,-2.61,top+.848,.637)
                else:
                    rosette(f,rng,x-.217,-2.801,top+.939,.296)
    for i in range(4):
        x=(i-2)*1.615
        if j==1 and i==2 or j==3 and i==1:
            heights=(top+1.454,top+1.181) if j==1 else (top+1.275,top+1.62)
            fracture(f,rng,x-.476,x+.48,-3.215,.991,top+.858,heights,face=False)
            rosette(f,rng,x+.157,-2.949,heights[1]-.059,.381)
            continue
        cap=top+1.843
        if (j+i)%3==0 and not f.lod:
            f.box('oldstone',x,-3.216,top+1.256,1.043,.996,.762,.021,True)
            for s in (-1,1):
                stone(f,rng,x+s*.258,-3.216,top+1.564,.533,.98,
                      .245 if s<0 else .35,'patina',.219)
            rosette(f,rng,x-.314,-2.862,top+1.774,.192)
            continue
        f.box('oldstone',x,-3.216,top+1.387,1.043,.996,1.018,.021,True)
        stone(f,rng,x,-3.229,cap,1.164,1.124,.213,'patina')
        if i==j and not j==2:
            spoil(f,rng,x,-2.841,cap+.182,.83,.045)
            seep(f,rng,x-.202,-2.653,cap+.148,.472)
