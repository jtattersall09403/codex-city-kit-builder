"""Tsonac masonry returns for a 3.60 m painted head.

Metres. Enter from -Y towards +Y. Floor and pier beds are at z=0.
Keep the screen and all moving or interactive fittings in other statics.
"""
from math import isfinite, pi


def _range(value,low,high):
    if not isfinite(value) or not low<=value<=high:
        raise ValueError(f'Expected {low}..{high}, got {value}')


def shop(f, *, depth=3.2, centre=1.70):
    """Wall contact specimen. The bent service route continues through the rear.

    The right reveal takes a 1.40 m mat across a 1.32 m opening. Two
    50 mm tenons bed on the continuous jambs, clear of the lintel joint.
    Leave a separate fitting on the screen seat at local yaw -pi/2.
    """
    _range(depth,3.05,4.65)
    _range(centre,1.58,depth-1.26)

    def jamb(start,stop):
        run=stop-start
        y=(start+stop)/2
        # Inner faces receive the shutter knees, with the bedding joint
        # below the sill. Extend down through the floor to close the seam.
        f.box('splash',-y,.341,.196,run,.686,.474,.012,exposed='both')
        f.box('ashlar',-y,.34,1.486,run,.68,2.128,.012,exposed='both')
        f.hit(-y,.34,1.255,run,.68,2.59)

    # Return into the heel of the two stone piers. The side sheets are
    # intentionally inset from the outside ends of the main capitals.
    with f.at(-1.08,0,0,pi/2):
        jamb(-depth-.018,-.32)
    with f.at(1.08,0,0,-pi/2):
        jamb(.32,centre-.66)
        jamb(centre+.66,depth+.018)
        f.box('splash',-centre,.345,.355,1.347,.671,.796,.016,True,exposed='both')
        # Timber tenons run into the two jambs. The actual header is
        # shouldered between them so there is no joint across either peg.
        f.box('patina',-centre,.344,2.035,1.346,.683,.210,.012,True)
        f.box('ashlar',-centre,.345,2.337,1.341,.672,.410,.012,True,exposed='both')
        # Single dressed limestone sill supported by two stepped brackets.
        f.box('patina',-centre,.14,.8075,1.54,1.19,.145,.014,True)
        for hand in (-1,1):
            t=-centre+.548*hand
            f.box('freestone',t,-.113,.671,.187,.286,.153,.013,True)
            f.box('patina',t,-.053,.544,.158,.168,.118,.009,True)
        f.socket('screen',-centre,0,2.15)
    # The wall turns across the back. Give the service opening a clear
    # 1.64 m return and bed a single header on both sides.
    for a,b in [(-1.745,-1.02),(.62,1.745)]:
        x=(a+b)/2
        f.box('ashlar',x,depth+.33,1.11,b-a,.66,2.30,.014,True,exposed='both')
    f.box('patina',0,depth+.327,2.398,3.51,.68,.296,.015,True,exposed=True)
    f.socket('service',-.20,depth+.66,0,pi)


def ceiling(f, *, depth=3.2, centre=1.70):
    """Stone fill behind the broad rear of the lintel, above two cedar ties."""
    _range(depth,3.05,4.65)
    _range(centre,1.58,depth-1.26)
    sill=centre
    y0=.319
    y1=depth+.677
    span=y1-y0
    centre=(y0+y1)/2
    # The lower plate bears directly on the two masonry returns. Key
    # the broad rear face of the painted lintel into this backing.
    f.box('ashlar',0,centre,2.869,3.49,span,.68,.012,True)
    f.box('patina',0,centre,3.272,3.568,span+.025,.151,.017,True)
    for x in (-.48,.48):
        f.box('cedar',x,centre,2.502,.14,span,.104,.011,True)
    for y in (.615,depth*.55,depth-.155):
        f.box('cedar',0,y,2.411,2.43,.174,.108,.011,True)
    # Return the light over the rear opening in a double hood.
    f.box('patina',-.2,depth-.06,2.336,1.947,.177,.152,.009,True)
    f.box('freestone',-.2,depth-.083,2.434,2.003,.235,.074,.009,True)
    for hand in (-1,1):
        # A paired door stop makes the service turn legible, with a
        # 55 mm set-in on the wall side of the actual door clearance.
        f.box('patina',-.20+hand*.857,depth-.054,1.135,.127,.148,2.277,.011,True)
        f.box('freestone',-.20+hand*.86,depth-.058,.132,.145,.163,.279,.010,True)
    # Carry the stone counter to the floor, exposing the two brackets.
    f.box('splash',.985,sill,.211,.484,1.407,.489,.012,True,exposed=True)
    f.box('ashlar',1.045,sill,.596,.18,1.441,.301,.010,True)


def apron(f, *, depth=3.2, rise=.14, tread=.475, gutter=-.08, seed=24):
    """Two broad steps, one split rain course and the service walk behind.

    Keep collision continuous over the 54 mm drain. Water flows towards
    negative Y, off the two risers to the wet street at z=-2*rise.
    """
    from settled_flags import floor
    _range(depth,3.05,4.65)
    _range(rise,.10,.16)
    _range(tread,.38,.58)
    _range(gutter,-.24,.24)
    # The fitted field starts behind the dressed threshold. A continuous
    # side plinth supports the entire foot of each masonry upright.
    with f.at(0,(depth+2.05-.39)/2,0):
        floor(f,3.63,depth+2.05+.39,.395,stone='worn',seed=seed,joined=True)
    for hand in (-1,1):
        f.box('patina',hand*1.405,-.048,-.192,.81,1.08,.407,.019,True)
    toe=-.36-2*tread
    for k in range(2):
        back=-.36-k*tread
        front=back-tread
        z=-k*rise
        # Recessed, pitched waterway. It laps the bed of the lower step.
        # The walking plane bridges it without trapping moving actors.
        f.hit(0,(front+back)/2,z-.15,2.04,tread+.014,.30)
        f.box('basalt',0,(front+back)/2,z-.168,2.042,tread+.016,.221,.008)
        f.loft('wet', [[(gutter+dx,y,h+dz) for dx,dz in
                       ((-.052,-.083),(-.052,0),(.052,0),(.052,-.083))]
                      for y,h in ((front-.012,z-.045),(back+.008,z-.016))])
        for left,right in ((-1.013,gutter-.027),(gutter+.027,1.013)):
            mid=(left+right)*.5 +(.074 if k else -.043)
            for a,b in ((left,mid-.003),(mid+.003,right)):
                f.box('patina',(a+b)/2,(back+front)/2-.006,z-.086,
                      b-a,tread+.029,.172,.013,as_course=False)
        f.socket('runoff',gutter,front,z-.045)
    # Extend the road sample laterally to the two occupied adjoining bays.
    edge=toe-1.51
    with f.at(0,(edge-.19)/2,-2*rise):
        floor(f,11.,-.19-edge,.26,pitch=(1.07,.66),stone='wet',seed=seed+1,joined=True)
    f.socket('walk',-.2,toe-.36,-2*rise)
    f.socket('walk',-.2,.012,0)


def passage(f, *, depth=3.2):
    """Recess behind the service leaf. A roofed turn exits on the right."""
    _range(depth,3.05,4.65)
    f.box('ashlar',-1.305,depth+1.321,1.10,.588,1.38,2.36,.015,True)
    f.box('basalt',0,depth+2.135,1.10,3.235,.366,2.36,.015,True)
    f.box('basalt',0,depth+1.421,2.38,3.27,1.574,.24,.013,True)
    # Step down from the market crown into the lower service course.
    f.box('patina',0,depth+1.457,2.54,3.31,1.656,.116,.012,True)
    f.socket('walk',1.56,depth+1.303,0,-pi/2)


def neighbour(f):
    """Short piece of adjacent occupied frontage, on the same 3.60 m pitch."""
    import stone
    f.box('splash',0,0,.291,3.616,.81,1.189,.013,True,exposed=True)
    f.box('ashlar',0,0,1.648,3.616,.787,1.562,.012,True,exposed=True)
    with f.at(z=2.418):
        stone.cornice(f,seed=6,weathered=True)


def counter_room(f, *, depth=3.2):
    """Receiving room behind the blind. Access from the service turn."""
    _range(depth,3.05,4.65)
    # Side walls lap the rear nose and the long front of the passage.
    run=depth+.12
    middle=.36+run/2
    f.box('ashlar',3.884,middle,1.24,.384,run,2.596,.014,True,exposed='both')
    # A second portal makes the turn into the room passable. Keep
    # both jambs inside the room depth and carry a full lintel above.
    for a,b in [(1.727,2.057),(3.408,4.005)]:
        f.box('ashlar',(a+b)/2,depth+.327,1.10,b-a,.66,2.294,.014,True,exposed=True)
    f.box('patina',2.866,depth+.327,2.377,2.278,.66,.284,.014,True)
    f.box('flags',2.903,(depth+2.05+.345)/2,-.163,2.232,depth+1.705,.308,.012,True)
    f.box('ashlar',2.89,(depth+.668+.337)/2,2.831,2.339,depth+.331,.656,.02,True)
    f.box('patina',2.896,(depth+.68+.311)/2,3.239,2.406,depth+.369,.195,.015,True)
    # The short return leaves the 1.29 m service mouth free to pass.
    f.box('ashlar',3.85,depth+1.28,1.116,.34,1.958,2.353,.012,True)
    f.box('basalt',2.755,depth+2.143,1.10,2.335,.365,2.36,.014,True)
    f.box('patina',2.752,depth+1.401,2.372,2.295,1.55,.25,.013,True)
