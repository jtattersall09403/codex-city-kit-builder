"""Dres household tally mat. Metres, X along the rod, +Y faces the room.

The wall face is Y=0, Z=0 is the centre fringe's lower datum. Two fixed
bronze footplates enter the wall. Noninteractive soft trim, host owns collision.
No changes to the host RNG or interactive socket registry.
"""
from math import cos, sin, tau, pi, sqrt
from fibre_stock import strand

KEY = 'DresTallyMat'
PLATES = ((-.485, 0., .630), (.485, 0., .630))
TURNS = (-.368, 0., .368)


def _reed(f):
    # A closed corrugated textile. Colour courses share exact edges,
    # including the four twin-coloured chevrons. No overlay triangles.
    count = 24 if f.lod else 80
    width = .9/count

    def column(i):
        x = -.45+i*width
        high = 1.-abs((i*8/count)%2-1.)
        crest = .057*high
        raised = .004*(i%2) + .0007*sin(2.36*i)
        foot = .004*(1-cos(1.917*i))
        return [(x, .063+raised, foot),
                (x, .063+raised, .032+crest),
                (x, .063+raised, .073+crest),
                (x, .063+raised, .103+crest),
                (x, .063+raised, .518+.002*cos(i*2.123))]

    def back(p):
        return (p[0], .042, p[2])

    # Centre each stem's warp on a diagonal of the plain teal lozenge
    # ground. Vary dye and fibre phase. The pale diamond borders stay off
    # the stalks. A grouped mid stem samples only the same ground.
    for i in range(count):
        a, b = column(i), column(i+1)
        mid = (a[0][0]+b[0][0])*.5
        phase = ((i*17)%37)/37
        def teal(quad):
            uv = []
            for x,y,z in quad:
                u = mid-x
                uv.append(((z+u)/sqrt(2), (z-u)/sqrt(2)))
            f.face('lozenge',quad,(.125+phase,phase),uv=uv)
        for k,m in enumerate(('cord','madder','cord','lozenge')):
            q = [b[k],a[k],a[k+1],b[k+1]]
            if m=='lozenge':
                teal(q)
            else:
                f.face(m,q,(phase,0.))
        # Narrow returns close the uneven fringe and bind the head.
        f.face('cord',[a[0],b[0],back(b[0]),back(a[0])])
        f.face('lozenge',[b[-1],a[-1],back(a[-1]),back(b[-1])])
        # The return has a vertex at every dye boundary. Carry each
        # through the rear fan so relief cannot open a slit at its edge.
        if i == 0:
            teal([back(b[0]),back(b[-1]),*map(back,reversed(a))])
        elif i == count-1:
            teal([back(a[0]),*map(back,b),back(a[-1])])
        else:
            teal([back(a[0]),back(b[0]),back(b[-1]),back(a[-1])])
    for i in (0,count):
        p = column(i)
        for a,b in zip(p,p[1:]):
            q = [a,back(a),back(b),b]
            f.face('cord',q if i==0 else q[::-1])


def _metal(f):
    # Axis along X. Eight stations at either end form a rolled stop and
    # capture the socket stem. Flanges seat 9 mm into the receiving lime.
    profile = [(.446,.018),(.451,.022),(.461,.022),(.467,.018),
               (.496,.018),(.503,.031),(.515,.031),(.520,.023)]
    if f.lod:
        profile = [(.493,.018),(.502,.031),(.520,.026)]
    rod = [(-x,r) for x,r in reversed(profile)]+profile
    sides = 6 if f.lod else 10
    angles = [tau*i/sides for i in range(sides)]
    f.loft('bronze',[[(x,.052+r*cos(t),.630+r*sin(t)) for t in angles]
                      for x,r in rod])
    socket = [(-.009,.038),(.006,.038),(.015,.022),(.056,.016)]
    for x,_,z in PLATES:
        f.loft('bronze',[[(x+r*cos(t),y,z-r*sin(t)) for t in angles]
                          for y,r in socket])


def _turn(f,x):
    # Bent hide turns behind the reed, over the rod, and down the face.
    # The inner radius bears against the shaft, the exposed tab is stitched.
    n = 4 if f.lod else 6
    def ring(y,z,dy,dz):
        return [(x+a,y+t*dy,z+t*dz) for a,t in
                ((-.031,-1),(.031,-1),(.031,1),(-.031,1))]
    path = [ring(.040,.469,.005,0),ring(.038,.519,.005,0)]
    for i in range(n+1):
        t = pi*i/n
        path.append(ring(.052-.022*cos(t),.630+.022*sin(t),
                         .005*cos(t),-.005*sin(t)))
    path += [ring(.070,.518,-.005,0),ring(.069,.462,-.005,0)]
    f.loft('umber',path,wrap=False)
    for sign in (-1,1):
        # Both thread runs pass into the hide. Offset the crossing.
        y=.075+sign*.001
        path = [(x+u, depth, .490+sign*u) for u,depth in
                ((-.020,.068),(-.016,y),(.016,y),(.020,.068))]
        strand(f,path,.004,sides=4)


def tally(f):
    _reed(f)
    _metal(f)
    for x in TURNS:
        _turn(f,x)
    for h in (.201,.397):
        for dz in ((0.,) if f.lod else (-.006,.006)):
            strand(f,[(-.452,.066,h+dz),(0.,.066,h+dz-.004),
                      (.452,.066,h+dz)],.009 if f.lod else .0065,
                   sides=4 if f.lod else 6,phase=h+dz)
    for h in (.302,.477):
        strand(f,[(-.451,.065,h),(.451,.065,h)],.0035,sides=4,phase=h)
    # The hide and cord use different relief fields. Keep the depth of
    # the woven joints registered in their own local frame after packing.
    origin,axes = f.org.copy(),f.R.copy()
    def register(material,before,packed):
        if material not in ('cord','madder','lozenge','umber','smoked'):
            return
        source = before.reshape(-1,3)
        p = (source-origin)@axes
        mask = ((abs(p[:,0])<.456)&(p[:,1]>.026)&(p[:,1]<.084)&
                (p[:,2]>-.001)&(p[:,2]<.662))
        normal = axes[:,1]
        d = (packed[mask,:3]-source[mask])@normal
        packed[mask,:3] -= d[:,None]*normal
        # The rear course and the return use different materials.
        # Give the thin rear fan its exact planar bearing. Relief can
        # otherwise retract a shared point on just one side of the weld.
        if material in ('lozenge','cord'):
            rear = mask & (abs(p[:,1]-.042)<1.e-5)
            packed[rear,:3] = source[rear]
    f.normal_guides = [*getattr(f,'normal_guides',()),register]


def makers():
    return {KEY:tally}
