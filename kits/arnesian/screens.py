"""Fixed rush blinds, hung against a lintel with its outward face at y=0.

The origin is the height of the head pole. +Z points up, -Y towards the
street. All measurements are in metres. The two corbels require solid work
behind both wall sockets. This stock supplies no activator or moving leaf.
"""
from math import cos, isfinite, pi, sin, tau

from fibre_stock import master, skin, strand
from worked import loft_grain


def _fixings(f, half, peg, full):
    # A round rod beds slightly into two cleats. Two loops wrap each cleat
    # and pole. The tenons extend 50 mm into the jambs.
    steps = 8 if f.lod else 16 if full else 12
    length = half + .214
    stations = [(-length, .034),(-length+.009, .039),(-peg,.039),
                (0,.038),(peg,.039),(length-.009,.039),(length,.034)]
    if f.lod:
        stations = [(-length,.039),(0,.039),(length,.039)]
    # The axial chart runs along the grain and both cuts show growth rings.
    rings = [[(x,-.175+r*sin(tau*i/steps),-.003*(1-(x/peg)**2)-r*cos(tau*i/steps))
              for i in range(steps)] for x,r in stations]
    loft_grain(f,'cedar',rings,(.137,.572),True)
    for sign in (-1, 1):
        x = sign*peg
        f.socket('wall', x, 0, -.218)
        # One shaped knee cut along the grain from heel to seat. Carry
        # the cheek arris around the concave throat. See carpenter.knee.
        rows = []
        cuts = 3 if f.lod else 14 if full else 7
        stations = [(-.257, -.077)]
        for i in range(cuts+1):
            t = pi*.5*i/cuts
            stations.append((-.211+.14*sin(t), -.255+.178*cos(t)))
        stations.append((.05, -.255))
        for y, foot in stations:
            bottom, top = foot, -.032
            a, b = x-.051, x+.051
            border = [(a,bottom),(a,top),(b,top),(b,bottom)]
            if not f.lod:
                border = [(a,bottom+.006),(a,top-.006),(a+.006,top),(b-.006,top),
                          (b,top-.006),(b,bottom+.006),(b-.006,bottom),(a+.006,bottom)]
            rows.append([(u, y, z) for u,z in border])
        f.loft('cedar', rows)
        # Upset head on a pin running into the solid backing.
        pin = [(-.057,.016),(-.079,.023),(-.09,.023),(-.101,.016),(-.105,.006)]
        if f.lod:
            pin = [(-.057,.017),(-.094,.022),(-.105,.009)]
        f.loft('bronze', [[(x+r*cos(tau*i/steps),y,-.218+r*sin(tau*i/steps))
                           for i in range(steps)] for y,r in pin])
        if not f.lod:
            for hand in (-1, 1):
                def tie(y,z):
                    return x + hand*(.02 + .048*z), y, z
                path = [tie(-.15,-.066),tie(-.165,-.083),tie(-.206,-.083),
                        tie(-.222,-.074),tie(-.222,-.036)]
                path += [tie(-.175-.044*cos(a), .044*sin(a))
                         for a in (0, .54, 1.04, 1.57, 2.19, 2.73, pi)]
                path += [tie(-.133,-.034),tie(-.132,-.074),tie(-.139,-.085),
                         tie(-.169,-.077)]
                strand(f,path,.01,sides=7 if full else 4)


def blind(f, width=1.4, drop=1.16, *, seed=17, wear=.7):
    """Hang a split-rush roll. Drop is the vertical distance between axes.

    Wear controls the bow of the mat and edge irregularity. The rail and the
    bearing shoulders never move. Use as a fixed privacy screen with a wall
    or sill behind it. Avoid placing this stock across a doorway.
    """
    if not (.85 <= width <= 1.85 and .64 <= drop <= 1.9 and
            0 <= wear <= 1 and isfinite(seed)):
        raise ValueError('Expected a finite seed, width .85–1.85, drop .64–1.9, wear 0–1')
    half = width/2
    peg = half + .111
    full = master(f) and not f.lod
    _fixings(f, half, peg, full)
    # Head, mat and weighted roll. The two projecting knees own small
    # separate heel boxes to preserve the clear volume behind the blind.
    f.hit(0, -.175, -.015, width+.417, .104, .121)
    f.hit(0, -.17, -drop/2, width, .064, drop)
    f.hit(0, -.236, -drop, width+.018, .164, .164)
    for side in (-1, 1):
        f.hit(side*peg, -.042, -.145, .102, .118, .222)
    f.socket('roll', 0, -.236, -drop)
    # A repeating split culm pitches at 18 mm. Each crest sweeps across
    # the four fields between ties. Both skins share a metric fibre chart
    # and the same triangles across a twist. J runs right to left, I down.
    phase = seed * 2.183
    cross = 2 if f.lod else 12 if full else 4
    steps = 4 if full else 2
    picks = round((drop-.024)/.018)
    courses = 4 if f.lod else steps*picks
    def sheet(x,t,rise,edge=0):
        spring = sin(pi*t)
        skew = sin(11*t+phase+3*x)
        z = -.019 - (drop-.019)*t + .009*spring*skew
        y = -.164 - (.010+.013*wear)*spring*(.76+.2*cos(6*x+phase))
        x += wear*spring*(.004*sin(10*t+phase) + .002*edge)
        return x, y-rise, z
    rows = []
    for i in range(courses+1):
        row = []
        for k in range(cross+1):
            x = half - width*k/cross
            t = i/courses
            crest = .5 if f.lod else .5-.5*cos(tau*i/steps)
            rise = crest*(.0054+.0013*sin(i*1.11+x*2+phase))
            x,y,z = sheet(x,t,rise,sin(2.4*i+x))
            row.append(((x,y,z),(x,y+.011+rise*1.7,z),(z, -x)))
        rows.append(row)
    skin(f, rows, lambda i,j: 'rush', paired=True)
    # The mat winds toward the viewer. Keep the rear tangent embedded
    # under the hanging stock and leave the spiral visible at each end.
    span = half+.01
    strand(f, [(-span, -.236, -drop), (0, -.236, -drop),
               (span, -.236, -drop)], .08, mat='rush',
           sides=8 if f.lod else 32 if full else 16)
    if not f.lod:
        for sign in (-1,1):
            path = []
            for i in range(29):
                angle = i*pi/7
                r = .018+.051*i/28
                path.append((sign*(span+.001),-.236-r*cos(angle),-drop-r*sin(angle)))
            strand(f,path,.009,mat='rush',sides=6 if full else 4)
    # Catch the roll with two paired load cords and three single bindings.
    # Preserve every line at mid. Return each binding over the head.
    loops = 8 if f.lod else 24 if full else 12
    wraps = 4 if f.lod else 9 if full else 6
    runs = 3 if f.lod else 21 if full else 10
    for j in (-2,-1,0,1,2):
        x = j*(half-.027)/2
        path = [(x,-.155,0)] + [(x,-.175-.044*cos(i*pi/wraps),.044*sin(i*pi/wraps))
                for i in range(wraps,-1,-1)]
        path.append((x,-.199,-.04))
        path += [sheet(x,i/runs,.009) for i in range(1,runs)
                 if i/runs < 1-.125/drop]
        path.append((x,-.182,-drop+.115))
        path += [(x,-.236-.085*sin(i*tau/loops),-drop+.085*cos(i*tau/loops))
                 for i in range(3*loops//4+1)]
        path += [(x,-.143,-drop+.065),(x,-.129,-.015),(x,-.149,.006)]
        strand(f,path,.009 if not f.lod else .012,sides=3 if f.lod else 7 if full else 4)
        if abs(j)==1 and not f.lod:
            # Short second wrap, tucked into the roll at both ends.
            turn = [(x+.023,-.236,-drop+.068)]
            turn += [(x+.022,-.236-.085*sin(i*tau/loops),-drop+.085*cos(i*tau/loops))
                     for i in range(3*loops//4+1)]
            turn.append((x+.022,-.171,-drop+.017))
            strand(f,turn,.009,sides=4)
    # The pull hangs below the right-hand binding. Let the tassel flare
    # off the loaded knot and finish each strand at its own length.
    x,z = half-.027,-drop
    strand(f,[(x,-.236,z-.078),(x+.006,-.239,z-.115),
              (x+.002,-.237,z-.139)],.012,sides=4 if f.lod else 7)
    strand(f,[(x+.006,-.239,z-.103),(x+.006,-.238,z-.127)],
           .023,ends=.87,sides=4 if f.lod else 8)
    for i in range(1 if f.lod else 7):
        angle = i*tau/7
        strand(f,[(x+.005,-.238,z-.12),
                  (x+.029*sin(angle),-.236+.021*cos(angle),z-.191-.012*cos(5*angle))],
               .014 if f.lod else .006,ends=.7,sides=3)
