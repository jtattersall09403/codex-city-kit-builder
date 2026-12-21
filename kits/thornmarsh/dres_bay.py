"""Thorn street stock, pair of 3.2 m axes. Party planes x = ±3.2.
Retreat the weather face 90 mm per vertical metre. A straight interior
lining stops at y = 1.06. The separate load leaf seats in the deep reveal.
"""
from math import sin, pi
from house import BAY, RISE

BATTER = .090
REAR = 1.06
HALF = .75
HEAD = 2.30


def _skin(f, material, outline, projection, depth):
    """Convex cut in elevation. Front is battered, positive depth runs into wall."""
    f.loft(material, [[(x, z*BATTER-projection+t, z) for x, z in outline]
                      for t in (depth, 0.)], wrap=False)


def _wall(f, x0, x1, bottom):
    h = 2*RISE+.56
    # Additional bands at splash height preserve the low-level deposit.
    rings = [[(x0, BATTER*z, z), (x1, BATTER*z, z), (x1, REAR, z), (x0, REAR, z)]
             for z in ([bottom, h] if bottom else [0, .64, 1.18, h])]
    f.loft('ochre', rings)
    # Conservative backing and a thin inclined face; join under the cope.
    for i in range(3):
        lo = bottom+(h-bottom)*i/3
        hi = bottom+(h-bottom)*(i+1)/3
        a = hi*BATTER+.018
        f.hit((x0+x1)/2, (REAR+a)/2, (hi+lo)/2, x1-x0, REAR-a, hi-lo)
    f.hit_beam(((x0+x1)/2, bottom*BATTER+.163, bottom),
               ((x0+x1)/2, h*BATTER+.163, h), x1-x0, .323)


def _lancet(f, x, base, radius, spring, rise, thickness, *, door=False):
    """Two runs of voussoirs, thicker at the pointed crown."""
    n = 3 if f.lod else 6
    def point(t, d):
        return (x+(radius+d)*(1-t**1.87), spring+(rise+d)*t)
    # Keep both reveals continuous across the join to the jamb blocks.
    for s in (-1, 1):
        def station(t, d):
            u, z = point(t, d)
            return (x+s*(u-x), z)
        def jamb(d, z):
            return (x+s*(radius+d), z)
        def cut(points, depth):
            _skin(f, 'oldstone', points[::s], depth, depth+.058)
        for i in range(n):
            t, u = i/n, (i+1)/n
            body = [station(t, 0), station(t, thickness), station(u, thickness), station(u, 0)]
            cut(body, .16+.018*sin(5*i+s))
        cut([jamb(0,base), jamb(thickness,base), station(0,thickness), station(0,0)], .155)
    # A glazed head behind the arch. The entrance below the impost is empty.
    sill = HEAD if door else base
    edge = [point(i/n, .013) for i in range(n+1)]
    edge = [(a,b) for a,b in edge if b>sill]
    start = (sill-spring)/rise if door else 0.
    foot = radius+.013 if not door else (radius+.013)*(1-start**1.87)
    outline = [(x-foot,sill), (x+foot,sill)] + edge + [(2*x-u,z) for u,z in edge[-2::-1]]
    _skin(f, 'shadow', outline, .039, .086)
    for t in (-.65, 0., .65):
        dx = foot*t
        z = spring+rise*(1-abs(dx)/radius)**(1/1.87)
        f.beam('bronze', (x+dx, BATTER*sill-.063, sill), (x+dx, BATTER*z-.063, z), .047, .065)
    if not door:
        f.box('patina',x,base*BATTER-.097,base,2*(radius+thickness)+.079,.366,.134,.012)
        for level in (.39,.96):
            f.box('oak',x,(base+level)*BATTER-.1,base+level,2*radius+.063,.075,.055,.006)


def _shade(f, z):
    """Sag between ironwood outriggers. Turn the free edge down past its spar."""
    span = .964
    for s in (-1,1):
        f.beam('oak',(span*s,.09*z+.085,z-.056),(span*s,-1.28,z-.522),.078,.079,.008)
        f.beam('oak',(span*s,.09*z+.04,z-.68),(span*s,-.72,z-.385),.071,.062,.007)
    # Set the spar back inside the folded edge, allowing the full
    # inward travel of the loose hem at its tightest fold.
    f.box('oak',0,-1.159,z-.505,2.048,.069,.073,.008)
    n = 6 if f.lod else 16
    def path(i):
        t = i/n
        sag = .132*sin(pi*t)
        x = span*(2*t-1)
        edge = z-.45-.009*sin(33*t)
        return [(x,z*.09+.012,z), (x,-.53,z-.231-sag), (x,-1.241,edge),
                (x,-1.244+.031*sin(34*t),edge-.133-.39*sag)]
    for i in range(n):
        l, r = path(i), path(i+1)
        for j in range(3):
            f.sheet('madder', [l[j],r[j],r[j+1],l[j+1]])
        if not f.lod:
            f.beam('bronze',l[-1],r[-1],.016,.014)


def factor(f, *, sheltered=()):
    """DresFactor, two lifts with blind crest, ready for streets.leaf.

    Sheltered selects party sides next to a load-bearing link arch.
    Omit both loose shades at that side, because the masonry occupies the
    projected shade volume. The window, door, frame and party-wall geometry
    retain their dimensions. Callers must independently confirm a dry, passable
    join and clearance against the actual surrounding triangles.
    """
    sheltered=tuple(sheltered)
    if any(s not in (-1,1) for s in sheltered) or len(set(sheltered))!=len(sheltered):
        raise ValueError("Sheltered factor sides must be unique -1 or +1")
    _wall(f,-HALF,HALF,HEAD)
    f.socket('load',0,.455,0)
    # Bed into both jambs and meet street and inner landing at z=0.
    width = HALF+.034
    f.loft('oldstone', [[(-width,0,z),(width,0,z),(width,REAR,z),(-width,REAR,z)]
                        for z in (-.116,0.)])
    f.hit(0,REAR/2,-.058,2*width,REAR,.116)
    for s in (-1,1):
        _wall(f,*sorted([s*BAY,s*HALF]),0)
        f.socket('left' if s<0 else 'right',s*BAY,0,0)
        # Splash course and worn drip ledge, split at the clear opening.
        width = BAY-HALF
        m = s*(BAY+HALF)/2
        f.hit(m,.044,.31,width,.511,.62)
        for row in range(2):
            count = 1 if f.lod else 3+row
            for i in range(count):
                u = m+((i+.5)/count-.5)*width
                f.box('splash',u,.038+row*.023,.132+.293*row,
                      width/count-.006,.505,.29,.014,exposed=True)
        f.box('patina',m,.032,.611,width-.01,.541,.098,.009,drip=True)
        with f.at(2.127*s):
            _lancet(f,0,.92,.577,1.914,.72,.111)
            _lancet(f,0,3.95,.517,4.914,.91,.114)
            if s not in sheltered:
                _shade(f,3.359)
                _shade(f,6.234)
        # Tapered plaster wind-cheeks at party lines.
        f.loft('ochre', [[(x*s,y,z) for x,y in [(a,b),(3.18,b),(3.18,b+.49),(a,b+.49)]][::s]
                         for z,a,b in [(.632,2.713,-.145),(6.795,2.854,.461)]])
        f.hit_beam((s*2.977,.065,.632),(s*2.977,.664,6.795),.397,.393)
        f.box('oak',s*(HALF+.047),.464,HEAD/2,.097,.23,HEAD,.008)
    _lancet(f,0,0,.986,1.768,1.57,.228,door=True)
    f.box('oak',0,.443,HEAD+.061,1.694,.31,.12,.009)
    # Recessed triangular vents under the parapet with raised lips.
    for x,z,r in [(0,5.14,.36),(-.447,4.421,.229),(.447,4.421,.229)]:
        def tri(d):
            return [(x-r-d,z-.51*d),(x+r+d,z-.51*d),(x,z+1.68*r+1.11*d)]
        a,b = tri(0),tri(.086)
        _skin(f,'shadow',a,.024,.073)
        for i in range(3):
            _skin(f,'oldstone',[b[i-1],b[i],a[i],a[i-1]],.103,.17)
    for z,m,d,h in [(6.67,'patina',.757,.126),(6.811,'madder',.589,.16),
                    (6.932,'bronze',.643,.084),(7.363,'oldstone',.668,.148)]:
        f.box(m,0,.807,z,2*BAY,d,h,.011)
