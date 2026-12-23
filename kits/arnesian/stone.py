"""Dressed Arnesian ashlar and weather cornices. Local metres, front -Y.

The red relief and green ground borrow freestone colour and normal maps.
The caller supplies the position, including the elevation of the bed.
"""
from math import cos, isfinite, pi, sin
import random

import bearing_stock
from weathering import block


def _range(value, low, high):
    if not isfinite(value) or not low <= value <= high:
        raise ValueError(f'Expected {low}..{high}, got {value}')


def _ashlar(f,x,y,z,w,d,h,r,side,material='freestone'):
    if not f.lod:
        block(f,material,x,y,z,w,d,h,r,(side,-1),pitch=.096)
        return
    # Keep the bedding shadow across the four faces at mid distance.
    # Inset the outer ring at each bed, retaining the full bearing.
    rings=[[(x+a*(w/2-inset),y+b*(d/2-inset),z+dz)
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
           for dz,inset in ((-h/2,r),(-h/2+r,0),(h/2-r,0),(h/2,r))]
    f.loft(material,rings,wrap=True)


def _rosary(f, width, depth, z, ground, weathered):
    """Square green stones around the capital, backed by a dark core."""
    if f.lod:
        f.box(ground,0,0,z,width,depth,.146)
        return
    bearing_stock.core(f,width,depth,z-.076,z+.076,inset=.038)
    for index in range(4):
        # The front and rear stones carry round both exposed corners.
        with f.at(a=index*pi/2):
            span,reach=(width,depth) if index%2==0 else (depth-.147,width)
            count=max(2,round(span/.142))
            pitch=span/count
            for i in range(count):
                x=(i+.5)*pitch-span/2
                if weathered:
                    from surface import neck_tile
                    neck_tile(f,ground,x,-reach/2,z,pitch-.005)
                else:
                    f.box(ground,x,-reach/2+.034,z,pitch-.005,.068,.146,.013)


def pier(f, width=.68, depth=.72, height=2.42, *, seed=1, wear=.6, painted=True, reveal=1, weathered=False):
    """Jointed shaft with a stepped foot, necking and double abacus.

    Width and depth specify the shaft. Capital and foot project 70 mm
    per side. The bearing is the nominal bed of the lintel. The eased
    top projects 6 mm through this plane to seat the beam.
    """
    _range(width,.46,.96)
    _range(depth,.52,.96)
    _range(height,1.8,3.75)
    _range(wear,0,1)
    rng=random.Random(seed)
    neck=height-.465
    lifts=round((neck-.36)/.397)
    datum=.36
    step=(neck-.36)/lifts
    # Put the second worked face on the return into the opening.
    if reveal not in (-1,1):
        raise ValueError("Expected a left or right return")
    stone='patina' if weathered else 'freestone'
    f.box('patina',0,0,.123,width+.14,depth+.14,.246,.022)
    f.box(stone,0,0,.301,width+.076,depth+.076,.132,.015)
    for i in range(lifts):
        end=.36+step*(i+1)+(rng.uniform(-.025,.025) if i+1<lifts else 0.)
        face=rng.uniform(.002,.016)*wear
        _ashlar(f,0,-face/2,(datum+end)*.5,
              width,depth+face,end-datum+.009,.016+.016*wear,
              reveal,stone)
        datum=end
    # Two dressed sill stones bear on the shaft. Their joint stops at
    # a recessed pad that carries the green course on all four sides.
    bearing_stock.pad(f,width,depth,neck-.012,neck+.136)
    for side in (-1,1):
        f.box(stone,side*(width+.14)/4,0,neck+.064,
              (width+.14)/2-.006,depth+.14,.138,.021)
    _rosary(f,width+.044,depth+.044,neck+.201,'malachite' if painted else 'patina',weathered)
    red='ironred' if painted else 'freestone'
    f.box(red,0,0,neck+.301,width+.088,depth+.088,.074,.012)
    f.box(red,0,0,neck+.4,width+.14,depth+.14,.142,.021)
    profile=[(0,.36,.14),(.36,neck,0),(neck,height,.14)]
    if weathered:
        profile=[(0,.246,.14),(.246,.36,.076),(.36,neck,0),
                 (neck,neck+.132,.14),(neck+.132,neck+.266,.044),
                 (neck+.266,neck+.331,.088),(neck+.331,height,.14)]
    for base,top,extra in profile:
        f.hit(0,0,(base+top)/2,width+extra,depth+extra,top-base)
    f.socket('bed',0,0,height)


def _ribbon(f,span,front,cycles,phase,wear,colour):
    """Two keyed relief stones per wave, meeting at the crest and trough."""
    pitch=span/cycles
    n=7 if f.lod else 14 if f.profile=='game' else 36
    for section in range(cycles*2):
        rings=[]
        for i in range(n+1):
            t=i/n
            x=-span/2+(section+t)*pitch/2
            theta=pi*(section+t)
            tool=wear*(.005*sin(24*x+phase)+.0033*cos(51*x-phase))
            z=.459-.135*cos(theta)+tool
            depth=.048+tool
            radius=.077+.024*sin(theta)**2-.5*tool
            if not f.lod and i in (0,n):
                # Work back the visible nose at each joint. Keep the
                # stop ends buried in the stone below the rising face.
                x+=.003 if i==0 else -.003
                depth-=.011
                radius-=.005
            cross=[(.021,-radius),(.021,radius),(-depth,radius),(-depth,-radius)]
            if not f.lod:
                cross=[(.021,-radius),(.021,radius),(-depth+.017,radius),
                       (-depth+.004,radius-.006),(-depth,radius-.021),
                       (-depth-.004,-radius+.016),(-depth+.004,-radius+.005),
                       (-depth+.017,-radius)]
            rings.append([(x,front+y,z+h) for y,h in cross])
        f.loft(colour,rings,wrap=True)
    # One stone eye inside a dark ring beneath each arch.
    for i in range(cycles):
        x=-span/2+(i+.5)*pitch
        for mat,r,drive in [('basalt',.139,.019),('freestone',.099,.049)]:
            sides=8 if f.lod else 14 if f.profile=='game' else 30
            sections=[(.015,r),(-drive+.015,r),(-drive,r-.017)] if not f.lod else [(.015,r),(-drive,r-.006)]
            f.loft(mat,[[(x+r0*cos(j*2*pi/sides),front+y,.34+r0*sin(j*2*pi/sides))
                          for j in range(sides)] for y,r0 in sections])


def cornice(f, length=3.6, depth=.75, *, seed=1, wear=.6, painted=True, weathered=False):
    """Load-bearing carved head with a segmented projecting rain lip.

    Full section 0.972 m high. The lower beam spans without a joint.
    Mount in a wall or on paired piers under the two bed sockets.
    """
    _range(length,1.85,4.8)
    _range(depth,.54,.79)
    _range(wear,0,1)
    rng=random.Random(seed)
    cycles=max(2,round(length/1.2))
    pitch=length/cycles
    if weathered:
        from surface import soffit
        soffit(f,length,depth,seed*1.774,wear)
    else:
        f.box('freestone',0,0,.09,length,depth,.18,.017,exposed=True)
    front=-depth/2-.03
    # Back both open facing joints and the joints between drip stones.
    f.box('basalt',0,0,.541,length-.046,depth-.060,.748,.009)
    ground='malachite' if painted else 'patina'
    colour='ironred' if painted else 'freestone'
    for i in range(cycles):
        x=-length/2+(i+.5)*pitch
        block(f,ground,x,front+.057,.461,pitch-.006,.114,.584,.016,
              (-1 if x<0 else 1,-1),pitch=.096)
    _ribbon(f,length-.036,front,cycles,rng.uniform(0,2*pi),wear,colour)
    # Keep the coping joints off the face joints. The lip projects
    # 101 mm beyond the green ground over the nose of the raised wave.
    from surface import cap_joints
    last=-length/2
    for end in [*cap_joints(length,seed),length/2]:
        x=(last+end)*.5
        _ashlar(f,x,-.0655,.856,end-last-.006,depth+.131,.232,
              .021+.017*wear,-1 if x<0 else 1,'patina' if weathered else 'freestone')
        last=end
    for sign in (-1,1):
        f.socket('bearing',sign*(length*.5-.42),0,0)
    if weathered:
        f.hit(0,0,.09,length,depth,.18)
        f.hit(0,-.04,.46,length,depth+.02,.56)
        f.hit(0,-.0655,.856,length,depth+.131,.232)
    else:
        f.hit(0,-.0655,.486,length,depth+.131,.972)
