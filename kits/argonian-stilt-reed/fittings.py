"""Fittings of brick, iron, wood and cord that are looked at from a step away: a stove and its pipe, a niche, a hoist, a padded seat, a carpet, a net thrown down, a catch under it, a packed crate.
hang.py gives the older names to some of them.

    fittings.pipe(m, [(0, 0, 1), (0, 0, 2), (0, .4, 2.4)], .085)       # sheet iron in lengths, a gored elbow at each bend
    fittings.carpet(1.3, 2.0)                                            # knotted in steps, fringed, lying on z = 0
    fittings.netheap(1.0, .7, .35)                                       # a wet net where it was dropped, its head-rope and corks
All metres; what stands does so on z = 0, what is on a wall has its back at y = 0 and looks to -y."""
import handworn
import mason
import weave
from stock import *  # noqa: F403
from lite import grown  # noqa: E402
from stock import BEAST, COPPER, DYES, GOODS, IRON, REED, WHITE, WOOD, Mesh, V, Z, beasts, chance, craft, math, np, unit, wares, works

CLAYPOT = mason.CLAYS
BLACKED = np.array([.60, .64, .68])          # iron that is blacked and used every day: no rust
RUST = np.array([1., .74, .56])
WET = [np.array(c) for c in ((.17, .15, .21), (.34, .18, .12), (.13, .15, .22), (.44, .27, .18), (.22, .19, .20), (.30, .24, .22))]          # mussel and clam, wet
SHELLS = [np.array(c) for c in ((1., .90, .78), (.86, .66, .54), (.74, .74, .72), (1., .78, .62), (.60, .52, .50))]
SOFT = craft.Stock("SrCloth", {"sail": (float(DYES.rows["sail"][0])*.72+float(DYES.rows["sail"][1])*.28, float(DYES.rows["sail"][0])*.45+float(DYES.rows["sail"][1])*.55)}, DYES.metres, "cloth")          # the middle of the undyed cloth: takes any dye as a tint


def rivet(m, p, n, r=.009, col=1.):
    """A flat round head on a face that looks along n. 8 triangles."""
    n = unit(n)
    a = unit(np.cross(n, V(.3, .5, .81)))
    b = np.cross(n, a)
    q = [p+(a*math.cos(t)+b*math.sin(t))*r for t in np.arange(4)*math.pi/2+.4]
    e = [p+(a*math.cos(t)+b*math.sin(t))*r*.55+n*r*.6 for t in np.arange(4)*math.pi/2+.4]
    u, v = .37, float(IRON.v("worn", .5))
    k = [(u, v), (u+.01, v), (u+.01, v+.004), (u, v+.004)]
    m.quad(IRON.mat, *e, k, col, [n]*4)
    for i in range(4):
        j = (i+1) % 4
        m.quad(IRON.mat, q[i], q[j], e[j], e[i], k, np.asarray(col)*.8, [unit(q[i]-p), unit(q[j]-p), n, n])


def pipe(m, path, r=.085, long=.50, col=RUST, sides=10, seed=0, seam=True, sheet=None, rusted=None):
    """A stove's pipe of rolled sheet along a path: each length slips over the next with a rolled lip and a ring of rivets, bends are cut in three gores. sheet: (stock, row) of another metal than iron.
    rusted: (stock, row) of the metal where wet stands: its lips, its seams and its bends' laps."""
    R = chance(("pipe", seed))
    metal, row = sheet or (IRON, "plate")
    P = [V(*p) for p in path]
    pts, bend = [P[0]], [False]
    for i in range(1, len(P)-1):
        a, b = unit(P[i]-P[i-1]), unit(P[i+1]-P[i])
        t = min(1.7*r, .45*np.linalg.norm(P[i]-P[i-1]), .45*np.linalg.norm(P[i+1]-P[i]))
        if a @ b > .995:
            continue
        for k in range(4):
            s = k/3
            pts.append((P[i]-a*t)*(1-s)**2+P[i]*2*s*(1-s)+(P[i]+b*t)*s*s)
            bend.append(k < 3)
    pts.append(P[-1])
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        d, L = unit(b-a), np.linalg.norm(b-a)
        if bend[k]:
            craft.turned(m, a-d*.030, d, [(0, r*1.03), (.018, r*1.045), (.022, r*1.085), (.030, r*1.085), (.034, r*1.01), (L+.060, r*.99)], metal, row, sides, np.asarray(col)*R.uniform(.62, .9), False)
            continue
        n = max(1, round(L/long))
        for i in range(n):
            s = L/n*i
            c = np.asarray(col)*np.array([1., R.uniform(.88, 1.06), R.uniform(.80, 1.1)])*R.uniform(.72, 1.)
            craft.turned(m, a+d*s, d, [(0, r*1.05), (.006, r*1.10), (.016, r*1.10), (.022, r*1.045), (.050, r*1.04), (.054, r), (L/n, r*.985)], metal, row, sides, c, False)
            if rusted:
                craft.turned(m, a+d*s, d, [(-.004, r*1.02), (.005, r*1.112), (.017, r*1.112), (.026, r*1.05), (.040, r*1.044)], *rusted, sides, OXIDE*R.uniform(.62, .95), False)
            f, x, y = craft.frame(a, b)
            for j in range(4):
                t = j*math.tau/4+.3
                o = x*math.cos(t)+y*math.sin(t)
                rivet(m, a+d*(s+.036)+o*r*1.035, o, .0085, .9)
            if seam:          # the fold where the sheet was closed
                o = x*math.cos(.9+i*.4)+y*math.sin(.9+i*.4)
                craft.member(m, a+d*(s+.055)+o*r*.985, a+d*(s+L/n-.01)+o*r*.975, .012, .010, IRON, "bar", arris=0, up=o, col=c*.9)


def collar(m, at, r, n=Z, wide=.16, col=RUST, sides=14, metal=IRON):
    """The plate where a pipe goes through planks: a flange with its bolts, and a cone that sheds the wet."""
    n = unit(n)
    craft.turned(m, at, n, [(0, r+wide), (.008, r+wide), (.012, r+wide-.012), (.018, r+.05), (.075, r+.012), (.085, r+.002)], metal, "plate", sides, np.asarray(col)*.8, False)
    f, x, y = craft.frame(at, V(*at)+n)
    for j in range(7):
        t = j*math.tau/7
        rivet(m, V(*at)+n*.012+(x*math.cos(t)+y*math.sin(t))*(r+wide*.72), n, .012, .9)


def stove(w=1.0, d=.62, h=.72, pipe_=2.4, bend=(0., .0), seed=0, brick="SrBrick", pot=False, through=None):
    """A brick stove: real courses round a fire mouth with a brick arch, coals on a grate behind it, a stone kerb and an iron plate with its lids. `fires`: the coals. through: where the pipe leaves
    the room at `pipe_`, the way that skin faces into the room: its plate is bolted there."""
    m = Mesh()
    R = chance(("stove", seed))
    half, foot, spring = .175, .13, .30
    y0 = -d/2
    dark = np.array([.30, .24, .20])
    for x in (-1, 1):
        m.box(brick, (x*(w/2+half)/2, 0, 0), (w/2-half, d, h), col=.52)
    m.box(brick, (0, 0, 0), (2*half, d, foot), col=dark, skip="b")
    m.box(brick, (0, d*.20, foot), (2*half, d*.60, h-foot), col=dark*.5)
    m.box(brick, (0, y0+.10, spring+.105), (2*half, .20, h-spring-.105), col=.50)
    for x in (-1, 1):          # its sides, blackened
        q = [V(x*half, y0, foot), V(x*half, y0+.22, foot), V(x*half, y0+.22, h*.6), V(x*half, y0, h*.6)]
        m.quad(brick, *(q if x < 0 else q[::-1]), None, dark*.8)
    gone = lambda s, z: not (abs(s-w/2) < half+.03 and foot-.02 < z < spring+.02 or ((s-w/2)/(half+.125))**2+((z-spring)/.235)**2 < 1 and z > spring-.02)
    soot = lambda P: np.clip(1-.62*np.exp(-((P[:, 0]/.26)**2+((P[:, 2]-spring-.12)/.20)**2))-.18*(P[:, 2] < .07), .2, 1)[:, None]*np.ones(3)
    mason.laid(m, (-w/2, y0), (w/2, y0), 0, h, gone, .072, .22, .020, .012, soot, seed, bed=False)
    for a, b, s in (((-w/2, d/2), (-w/2, y0), 1), ((w/2, y0), (w/2, d/2), 2)):
        mason.laid(m, a, b, 0, h, None, .072, .22, .020, .012, soot, seed+s, bed=False)
    mason.arch(m, (0, y0, spring), half, .10, .105, .12, .034, 9, stock=mason.CLAYS, col=np.array([.86, .60, .54]), seed=seed, key=False, e=.007, joint=brick)
    for x in (-1, 1):          # corners set in stone
        mason.bar(m, (x*(half+.045), y0-.028, foot-.03), (x*(half+.045), y0-.028, spring), .085, .10, mason.CLAYS, 3, e=.008, col=(.62, .44, .40), seed=seed+x)
    # what burns: ash, a grate, coals and two billets
    weave.embers(m, 2*half*.94, .20, foot+.012, seed, 2, at=(0, y0+.12))
    for k in range(6):
        craft.member(m, (-half+.03+k*(2*half-.06)/5, y0+.03, foot+.055), (-half+.03+k*(2*half-.06)/5, y0+.21, foot+.055), .012, .014, IRON, "bar", arris=0, col=(.9, .5, .35))
    craft.member(m, (-half, y0+.035, foot+.050), (half, y0+.035, foot+.050), .016, .020, IRON, "bar", arris=0, col=.8)
    # its door, folded back on its hinges
    hinge = V(half+.075, y0-.055, foot-.02)
    o = unit(V(.86, -.50, 0))
    up = np.cross(Z, o)
    craft.member(m, hinge+o*.155+Z*.0, hinge+o*.155+Z*.34, .29, .012, IRON, "plate", arris=.003, up=up, col=RUST*.85)
    for z in (.055, .285):
        craft.member(m, hinge-o*.03+Z*z-up*.010, hinge+o*.28+Z*z-up*.010, .010, .034, IRON, "strap", arris=0, col=RUST)
        craft.turned(m, hinge+Z*(z-.03), Z, [(0, .013), (.06, .013)], IRON, "bar", 6, .9)
        for t in (.05, .15, .25):
            rivet(m, hinge+o*t+Z*z-up*.017, -up, .009)
            rivet(m, hinge+o*t+Z*z+up*.007, up, .009)
    craft.rope(m, [hinge+o*.25+Z*.15+up*.01, hinge+o*.25+Z*.155+up*.05, hinge+o*.25+Z*.19+up*.05, hinge+o*.25+Z*.195+up*.01], .007, IRON, "bar", sides=5, tail=False)
    # the top: a kerb of worn stones and the plate let into it
    for a, b, q in (((-w/2-.03, y0-.045), (w/2+.03, y0-.045), (0, -1, 0)), ((-w/2-.045, d/2), (-w/2-.045, y0-.03), (-1, 0, 0)), ((w/2+.045, y0-.03), (w/2+.045, d/2), (1, 0, 0))):
        mason.bar(m, (*a, h+.032), (*b, h+.032), .075, .13, out=q, e=.012, col=(.70, .66, .60), seed=seed+int(q[0]*3), long=.42)
        back = V(*q)*-.13          # their tops
        P = [V(*a, h+.068), V(*b, h+.068), V(*b, h+.068)+back, V(*a, h+.068)+back]
        m.quad(WHITE, *P, np.array([(p[0]/4+p[1]/4+.1, .965+(p @ V(*q))*.0+.02*(i > 1)) for i, p in enumerate(P)]), np.array([.66, .62, .56]))
    craft.member(m, (-w/2+.08, .015, h+.056), (w/2-.08, .015, h+.056), d-.14, .022, IRON, "plate", arris=.004, up=Z, col=BLACKED)
    for x, q in ((-w*.24, .135), (w*.03, .105))[int(pot):]:
        z = h+.067
        craft.turned(m, (x, -.01, z), Z, [(0, q+.018), (.008, q+.016), (.010, q+.004), (.004, q), (.004, q-.004), (.012, q-.010), (.014, .02), (.015, .004)], IRON, "plate", 14, BLACKED*1.1)
        craft.member(m, (x-.045, -.01, z+.022), (x+.045, -.01, z+.022), .012, .010, IRON, "bar", arris=0)
    if pot:          # a cast pot let into the plate, for good
        x, z = -w*.32, h+.060
        craft.turned(m, (x, -.01, z), Z, [(0, .150), (.03, .158), (.10, .165), (.135, .150), (.150, .152), (.165, .172), (.175, .172), (.170, .150), (.10, .148)], IRON, "plate", 18, BLACKED, False)
        craft.turned(m, (x, -.01, z+.10), Z, [(0, .150), (.001, .003)], GOODS, "heap" if "heap" in GOODS.rows else "sack", 14, (.62, .44, .26))
        for q in (-1, 1):
            craft.rope(m, [V(x+q*.155, -.045, z+.12), V(x+q*.215, -.040, z+.13), V(x+q*.215, .020, z+.13), V(x+q*.155, .025, z+.12)], .010, IRON, "bar", sides=6, tail=False)
    z = h+.065
    p = V(w*.33, d*.12, z)
    collar(m, p, .088, Z, .05)
    top = pipe_
    P = [p, p+Z*.80] if abs(bend[0])+abs(bend[1]) > .02 else [p]
    if len(P) > 1:
        P.append(V(p[0]+bend[0], p[1]+bend[1], max(z+1.0, top-.45)))
    P.append(V(p[0]+bend[0], p[1]+bend[1], top))
    pipe(m, P, .083, sides=10, seed=seed)
    if through is not None:
        n = unit(V(*through))
        collar(m, P[-1]+n*.05, .110, n, .07)
    f, q = P[0]+Z*.34, V(0, -1, 0)          # the damper's handle
    craft.rope(m, [f+q*.08, f+q*.14, f+q*.15+Z*.05], .007, IRON, "bar", sides=5, tail=False)
    # a hearth stone with what has fallen on it
    mason.bar(m, (-w*.42, y0-.34, .018), (w*.42, y0-.34, .018), .045, .30, out=(0, -1, 0), e=.010, col=(.52, .48, .44), seed=seed+9, long=.5)
    m.quad(WHITE, V(-w*.42, y0-.34, .040), V(w*.42, y0-.34, .040), V(w*.42, y0, .040), V(-w*.42, y0, .040), [(.1, .955), (.1+w*.2, .955), (.1+w*.2, .985), (.1, .985)], np.array([[.50, .47, .43]]*2+[[.22, .20, .19]]*2))
    for k in range(9):
        a, s = V(R.uniform(-.26, .26), y0-R.uniform(.05, .30), .040), R.uniform(.010, .022)
        craft.turned(m, a, V(R.uniform(-.3, .3), R.uniform(-.3, .3), 1), [(0, s), (s*.8, s*.8), (s*1.3, .003)], WOOD, "beam0", 5, .22)
    for k in range(6):          # and its wood, split, at its side
        i, j = k % 3, k//3
        a = V(w/2+.13+.115*i+.05*j, y0+.04+R.uniform(0, .05), .055+.092*j)
        b = a+V(R.uniform(-.02, .02), d-.14-R.uniform(0, .08), 0)
        c = np.array([1., .90, .74])*R.uniform(.68, .93)
        craft.member(m, a, b, .10, .085, WOOD, "beam%d" % (k % 2), arris=.022, up=unit(V(R.uniform(-.7, .7), 0, 1)), col=c, seed=k)
    m.solid((0, 0, h/2), (w, d, h))
    m.fires = [dict(kind="coals", at=[0, y0+.11, foot+.10], width=.22, light=True, fixture="the stove's fire mouth", light_at=[0, y0-.30, .45])]
    return m


OXIDE = np.array([.50, .46, .44])          # over handworn.RUSTY
SHEET = np.array([.62, .60, .60])          # a stove's pipe that has been blacked and has rusted through it since
OLD_RED = [np.array(c) for c in ((.60, .42, .38), (.74, .54, .47), (.48, .34, .34), (.38, .31, .34), (.84, .66, .58), (.62, .47, .38))]          # bricks that a fire has aged


def pot(m, at, r=.17, h=None, ears=True, bail=False, full=(.20, .13, .09), yaw=0.):
    """An iron pot on three feet with a rolled lip, two ears and, if asked, a bail that has fallen to one side. full: the colour of what is in it, None for empty."""
    h = h or r*1.15
    at = V(*at)
    x, y = V(math.cos(yaw), math.sin(yaw), 0), V(-math.sin(yaw), math.cos(yaw), 0)
    for k in range(3):
        a = yaw+.5+k*math.tau/3
        d = V(math.cos(a), math.sin(a), 0)
        craft.member(m, at+d*r*.62+Z*.05, at+d*r*.70, .024, .024, IRON, "bar", arris=0, col=BLACKED*.7)
    craft.turned(m, at+Z*.028, Z, [(0, .003), (.004, r*.52), (h*.16, r*.84), (h*.42, r), (h*.66, r*.99), (h*.82, r*.90), (h*.86, r*.93), (h*.90, r*1.02), (h*.94, r*1.03), (h*.95, r*.93), (h*.80, r*.84), (h*.60, r*.86)], IRON, "plate", 13, BLACKED*.75)
    craft.turned(m, at+Z*(.028+h*.40), Z, [(0, r*1.0), (.004, r*1.02), (.010, r*1.02), (.014, r*1.0)], IRON, "plate", 13, BLACKED*.9, False)
    if full is not None:
        craft.turned(m, at+Z*(.028+h*.70), Z, [(0, r*.88), (.004, r*.4), (.010, .003)], CLAYPOT, "all", 14, full)
    if ears:
        for s in (-1, 1):
            q = [at+x*s*r*a+Z*(.028+h*b) for a, b in ((.90, .84), (1.16, .92), (1.20, .74), (.98, .62))]
            craft.rope(m, q, .009, IRON, "bar", sides=5, tail=False, col=BLACKED)
    if bail:
        q = [at+x*r*1.0*math.cos(a)+y*r*.86*math.sin(a)+Z*(.028+h*.90+.03*math.sin(a)) for a in np.linspace(0, math.pi, 9)]
        craft.rope(m, q, .006, IRON, "bar", sides=5, tail=False, col=BLACKED*1.2)


def kettle(m, at, r=.13, yaw=0.):
    """A squat iron kettle: shoulder, lid with its knob, a spout that swells at its root, and a bail standing up."""
    at = V(*at)
    x = V(math.cos(yaw), math.sin(yaw), 0)
    craft.turned(m, at, Z, [(0, .003), (.004, r*.80), (r*.25, r*.98), (r*.55, r*1.02), (r*.86, r*.90), (r*1.06, r*.62), (r*1.10, r*.50), (r*1.14, r*.52), (r*1.18, r*.50), (r*1.28, r*.24), (r*1.32, r*.07), (r*1.42, r*.06), (r*1.46, r*.13), (r*1.56, r*.11), (r*1.60, .003)], IRON, "plate", 13, BLACKED*.75)
    beasts.bone(m, [at+x*r*.80+Z*r*.42, at+x*r*1.22+Z*r*.62, at+x*r*1.45+Z*r*.98, at+x*r*1.72+Z*r*1.16], [r*.24, r*.16, r*.11, r*.10], IRON, "plate", 8, col=BLACKED*.8)
    q = [at+x*r*.74*math.cos(a)*(1+.22*math.sin(a))+Z*(r*.95+r*1.05*math.sin(a)) for a in np.linspace(0, math.pi, 11)]
    craft.rope(m, q, .0075, IRON, "bar", sides=6, tail=False, col=BLACKED*1.1)


def slab(m, at, size, yaw=0., col=1., seed=0):
    """A kerb stone cut by hand: flat top, chamfered edge, sharp to its neighbour, a corner knocked off. at: the middle of its foot. 34 triangles."""
    R = chance(("slab", seed))
    w, d, h = size
    c, s = math.cos(yaw), math.sin(yaw)
    put = lambda x, y, z: V(at[0]+c*x-s*y, at[1]+s*x+c*y, at[2]+z)
    X, Y = w/2, d/2
    k = [R.uniform(.006, .016) for _ in range(4)]
    k[R.randrange(4)] = R.uniform(.022, .034)
    O = []
    for (x, y), e in zip(((-X, -Y), (X, -Y), (X, Y), (-X, Y)), k):
        sx, sy = math.copysign(1, x), math.copysign(1, y)
        p, q = (x-sx*e, y), (x, y-sy*e)
        O += [q, p] if sx*sy > 0 else [p, q]
    O = np.array(O)
    O = O[np.argsort(np.arctan2(O[:, 1]/Y, O[:, 0]/X))]
    e = .0085
    I = O*(1-e/X, 1-e/Y)
    u0, v0, s_ = mason.calm(chance(("slab", seed)), .22, .22)
    uv = lambda q: (u0+q[0]/4*s_, v0+(q[1]+q[2])/4*s_)
    n = len(O)
    T = [(*q, h+R.uniform(-.002, .002)) for q in I]
    tone = lambda P: np.asarray(col(np.array(P)) if callable(col) else col, float)
    top = [put(*q) for q in T]
    m.poly("SrWhite", top, [uv(q) for q in T], tone(top))
    for i in range(n):
        j = (i+1) % n
        for (a, b), lit, up in ((((*O[i], h-e), (*O[j], h-e)), .86, True), (((*O[i], 0.), (*O[j], 0.)), .62, False)):
            q = [a, b, T[j], T[i]] if up else [a, b, (*O[j], h-e), (*O[i], h-e)]
            P = [put(*r) for r in q]
            m.quad("SrWhite", *P, [uv(r) for r in q], tone(P)*lit)


def hearth(w=1.30, d=.86, h=.80, low=.40, pipe_=2.68, bend=(0., .0), seed=0, through=None, pots=True, coals=95):
    """A ship's open hearth of brick: a low bed of coals in front, kerbed with stone, a kettle over it on an iron trivet; behind it a ledge as high as `h` for the pots, where the pipe goes up; under the bed a
    hole with split wood in it. Poker and tongs lean at its end. Faces -y, its back at +d/2. `fires`: the coals. through: as fittings.stove."""
    import galley          # it hangs its food by `hang`, which is made of these fittings
    m = Mesh()
    R = chance(("hearth", seed))
    y0, ym, y1 = -d/2, -d/2+d*.56, d/2          # front, the foot of the ledge, the back
    x0, x1 = -w/2, w/2
    fa, fb = x0+.30, x0+.30+w*.44          # the bed of coals from left to right
    ha, hb = x1-.50, x1-.10          # the wood hole
    dark = np.array([.24, .20, .18])
    kerb = .055
    top = low-kerb
    # bodies behind the bricks
    m.box("SrBrick", ((x0+ha)/2, (y0+ym)/2+.02, 0), (ha-x0-.02, ym-y0-.04, top-.09), col=dark)
    m.box("SrBrick", ((hb+x1)/2, (y0+ym)/2+.02, 0), (x1-hb-.02, ym-y0-.04, top-.09), col=dark)
    m.box("SrBrick", ((ha+hb)/2, ym-.03, 0), (hb-ha, .06, top-.09), col=dark*.5)
    m.box("SrBrick", (.01, (ym+y1)/2+.015, 0), (w-.05, y1-ym-.05, h-.02), col=dark)
    m.box("SrBrick", (0, (y0+ym)/2+.02, top-.09), (w-.05, ym-y0-.05, .05), col=dark*.6)
    glow = lambda P: np.exp(-(((P[:, 0]-(fa+fb)/2)/.34)**2+((P[:, 2]-low-.10)/.26)**2))[:, None]
    smoke = lambda P: np.exp(-((P[:, 0]-(fa+fb)/2)/(.20+.55*np.clip(P[:, 2]-low, 0, 1)))**2)[:, None]*np.clip(1.15-.5*(P[:, 2:3]-low)/max(.1, h-low), 0, 1)*(P[:, 2:3] > low-.1)*(.80+.20*np.sin(P[:, 0:1]*23+P[:, 2:3]*31))
    soot = lambda P: np.clip(1-.86*smoke(P)-.30*(P[:, 2:3] < .06), .10, 1)*np.array([.92, .88, .86])
    def laid(a, b, za, zb, keep=None, s=0, c=soot):
        a, b = V(*a, za), V(*b, za)
        galley.brickwork(m, a, b-a, Z, np.linalg.norm(b-a), zb-za, keep, c, seed*9+s, fine=s == 5)
    laid((x0, y0+.02), (x1, y0+.02), 0, top, lambda s, z: not (ha-x0-.01 < s < hb-x0+.01 and z < top-.13), 0)
    laid((x0+.02, y1), (x0+.02, ym+.02), 0, h-.005, None, 1)
    galley.brickwork(m, V(x0+.02, ym+.02, h-.016), (1, 0, 0), (0, 1, 0), w-.02, y1-ym-.02, None, lambda P: np.clip(1-.55*np.exp(-((P[:, 0]-.10)**2+(P[:, 1]-(ym+y1)/2)**2)/.05), .2, 1)[:, None]*np.array([.74, .68, .64]), seed*9+7, out=(.006, .014))
    laid((x0+.02, ym), (x0+.02, y0), 0, top, None, 2)
    m.quad("SrBrick", V(x1-.004, y0+.02, 0), V(x1-.004, ym, 0), V(x1-.004, ym, top), V(x1-.004, y0+.02, top), None, .55)          # the end by the berth is seen from nowhere near
    m.quad("SrBrick", V(x1-.004, ym, 0), V(x1-.004, y1, 0), V(x1-.004, y1, h-.05), V(x1-.004, ym, h-.05), None, .55)
    laid((x0, ym+.02), (x1, ym+.02), low-.02, h-.005, None, 5)
    # the wood hole: an iron lintel, split logs with their ends out
    craft.member(m, (ha-.05, y0+.03, top-.105), (hb+.05, y0+.03, top-.105), .07, .022, IRON, "strap", arris=.003, col=RUST)
    for k, (x, z, r_, half, turn, far) in enumerate(((.050, .050, .050, False, 0., .10), (.160, .058, .058, False, 0., .19), (.275, .050, .050, False, 0., .13), (.375, .045, .045, False, 0., .22), (.105, .145, .052, True, .25, .15), (.215, .148, .050, False, 0., .08), (.325, .135, .060, True, -.35, .17), (.170, .232, .042, False, 0., .05))):
        galley.log(m, V(ha+x-.02, y0-far, z), V(ha+x-.02+R.uniform(-.02, .02), ym-.10, z+R.uniform(0, .012)), r_, seed*9+k, half, turn)
    # kerb and ledge: cut stones, no two of a length
    pale = np.array([.44, .435, .43])
    ash = lambda P: np.clip(1-.55*glow(P), .25, 1)*pale
    def row(a, b, across, z, n, s, along="x"):
        S = np.r_[a, np.sort([a+(b-a)*(j+R.uniform(-.2, .2))/n for j in range(1, n)]), b]
        for i, (p, q) in enumerate(zip(S, S[1:])):
            c = ((p+q)/2, sum(across)/2) if along == "x" else (sum(across)/2, (p+q)/2)
            size = (q-p-.008, across[1]-across[0]) if along == "x" else (across[1]-across[0], q-p-.008)
            mason.rock(m, V(*c, z-.012), (*size, kerb+.016+R.uniform(0, .014)), R.uniform(-.03, .03), (R.uniform(-.03, .03), R.uniform(-.05, .05)), lambda P, k_=np.array([1., R.uniform(.94, 1.04), R.uniform(.84, 1.)])*R.uniform(.70, 1.20): ash(np.asarray(P).reshape(-1, 3))*k_, seed*50+s+i, 3, 6., .11)
    row(x0-.025, x1+.025, (y0-.03, y0+.105), top, 6, 0)
    row(y0+.11, ym+.01, (x0-.02, fa), top, 2, 10, "y")
    row(y0+.11, ym+.01, (fb, x1+.02), top, 3, 20, "y")
    # coals in ash, and what burns on them
    A, B = np.linspace(fa-.01, fb+.01, 8), np.linspace(y0+.10, ym+.01, 6)
    G = np.array([[V(x, y, top-.022+.022*math.sin(9*x+4*y)*math.cos(7*y)) for x in A] for y in B])
    m.grid(mason.STONE.mat, G, G[..., :2]/4+V(.22, .80), np.array([[np.array([.42, .38, .36])*(.55+.6*min(1, min(i, 7-i, j, 5-j)*.6)) for i in range(8)] for j in range(6)]), True)
    c, ry = V((fa+fb)/2, (y0+.10+ym)/2, top), (ym-y0-.10)/2
    bed = Mesh()
    handworn.coalbed(bed, (fb-fa)*.94, 2*ry*.94, top+.004, seed, coals, .42, small=.72 if coals > 150 else .95)
    m.add(bed, (c[0], c[1], 0))
    m.fires = [*(getattr(m, "fires", None) or []), dict(at=[float(c[0]), float(c[1]), float(top+.04)], size=.24, kind="embers", role="cook")]
    if pots:          # trivet and kettle; what stands loose on its ledges is laid by goods rows
        tz = top+.150
        craft.rope(m, [c+V(.115*math.cos(a), .115*math.sin(a), tz-top) for a in np.linspace(0, math.tau, 15)], .009, IRON, "bar", sides=5, tail=False, col=BLACKED)
        for k in range(3):
            a = .4+k*math.tau/3
            e = V(math.cos(a), math.sin(a), 0)
            craft.rope(m, [c+e*.115+Z*(tz-top), c+e*.135+Z*.06, c+e*.16-Z*.015], .008, IRON, "bar", sides=5, tail=False, col=BLACKED)
            craft.member(m, c+e*.115+Z*(tz-top), c+Z*(tz-top), .010, .010, IRON, "bar", arris=0, col=BLACKED)
        kettle(m, c+Z*(tz-top+.010), .118, 2.5)
    # fire irons on the floor against its end
    for k, (x, y, l) in enumerate(((x1+.055, y0+.10, .70), (x1+.075, y0+.19, .64))):
        a, b = V(x+.05, y, .006), V(x-.005, y+.02, l)
        craft.rope(m, [a, a+(b-a)*.5+V(.004, 0, 0), b], .0075, IRON, "bar", sides=6, tail=False, col=BLACKED*1.1)
        if k == 0:          # the poker's ring and its hook
            craft.rope(m, [b+V(0, .022*math.sin(t), .022-.022*math.cos(t)) for t in np.linspace(0, math.tau, 9)], .006, IRON, "bar", sides=5, tail=False, col=BLACKED)
            craft.rope(m, [a+Z*.05, a+V(0, .03, .045), a+V(0, .045, .02)], .006, IRON, "bar", sides=5, tail=False, col=BLACKED)
        else:          # tongs: a second leg from their rivet, and the flat bits
            craft.rope(m, [a+V(0, .05, 0), a+(b-a)*.62, b+V(0, -.035, .02)], .0070, IRON, "bar", sides=6, tail=False, col=BLACKED*1.1)
            rivet(m, a+(b-a)*.62+V(.010, 0, 0), (1, 0, 0), .014)
    # the pipe, a base ring at its foot
    P = V(.10, (ym+y1)/2+.01, h)
    if pipe_ > h+.2:
        bx, by = bend
        knee = h+(pipe_-h)*.42
        path = [P-Z*.02, V(P[0], P[1], knee)] + ([V(P[0]+bx, P[1]+by, knee+max(abs(bx), abs(by))*1.1), V(P[0]+bx, P[1]+by, pipe_)] if (bx or by) else [V(P[0], P[1], pipe_)])
        pipe(m, path, .088, .46, np.array([1.25, 1.18, 1.10]), 18, seed, sheet=(handworn.FLUE, "plate"), rusted=(handworn.FLUE, "strap"))
        craft.turned(m, P, Z, [(0, .150), (.010, .150), (.016, .118), (.040, .104), (.048, .090)], handworn.FLUE, "plate", 18, (.70, .62, .56), False)
        if through is not None:
            collar(m, V(*path[-1])-Z*.0, .088, through, .11, (.95, .84, .76), 20, handworn.FLUE)
    m.solid((0, (y0+ym)/2, top/2), (w, ym-y0, top))
    m.solid((0, (ym+y1)/2, h/2), (w, y1-ym, h))
    return m


def hearth_parts(m):
    """Separate a finished hearth by trade, splitting oversized courses in draw order.
    Keep collision once on the masonry and the light once on the coals."""
    parts, sizes = {}, {}
    for sheet, rows in m.parts.items():
        group = ("coals" if sheet in ("SrRiver", "SrCoals") else
                 "bricks" if sheet in ("SrBrick", "SrHearth") else
                 "pipe" if sheet == "SrFlue" else "gear")
        i = 0
        for P, U, C, N in rows:
            while True:
                key = group if not i else group+str(i)
                if key not in parts:
                    parts[key] = Mesh()
                    parts[key].fires = []
                    sizes[key] = 0
                if sizes[key]+len(P) < 6000:
                    break
                if len(P) >= 6000:
                    raise ValueError("one hearth surface exceeds a model")
                i += 1
            parts[key]._put(sheet, P, U, np.clip(C, 0., 1.14), N)
            sizes[key] += len(P)
    parts["bricks"].boxes, parts["bricks"].hulls = m.boxes, m.hulls
    parts["coals"].fires = m.fires
    return parts


def trunk(w=.95, d=.52, h=.50, seed=0, wood=WOOD, col=.86):
    """A plank chest that has been about: a flat lid of three boards standing over its body, iron bands that go round both, corner plates, a hasp with its ring, and a rope becket at each end. Faces -y."""
    m = Mesh()
    R = chance(("trunk", seed))
    lid = h-.095
    for s in (-1, 1):
        for k in range(3):
            z = .025+(lid-.03)*(k+.5)/3
            craft.member(m, (-w/2, s*(d/2-.012), z), (w/2, s*(d/2-.012), z), (lid-.03)/3-.004, .024, wood, works.BOARDS[(k+s) % 4], up=(0, s, 0), arris=.004, col=col*R.uniform(.82, 1.05), seed=seed+k+s*4)
            craft.member(m, (s*(w/2-.012), -d/2+.02, z), (s*(w/2-.012), d/2-.02, z), (lid-.03)/3-.004, .024, wood, works.BOARDS[(k+s+2) % 4], up=(s, 0, 0), arris=.004, col=col*R.uniform(.78, 1.), seed=seed+k+s*9)
        craft.member(m, (-w/2+.02, s*(d/2-.05), .016), (w/2-.02, s*(d/2-.05), .016), .07, .032, wood, "beam1", arris=.004, col=col*.7)
    for k in range(3):          # the lid
        y = -d/2-.012+(d+.024)*(k+.5)/3
        craft.member(m, (-w/2-.016, y, h-.018), (w/2+.016, y, h-.018), (d+.024)/3-.004, .036, wood, works.BOARDS[k], arris=.006, col=col*R.uniform(.9, 1.08), seed=seed+k+30)
    for s in (-1, 1):
        craft.member(m, (-w/2-.016, s*(d/2+.004), h-.060), (w/2+.016, s*(d/2+.004), h-.060), .056, .020, wood, "beam0", up=(0, s, 0), arris=.004, col=col*.95)
        craft.member(m, (s*(w/2+.006), -d/2, h-.060), (s*(w/2+.006), d/2, h-.060), .056, .020, wood, "beam0", up=(s, 0, 0), arris=.004, col=col*.95)
    def iron(a, b, up, wd=.066, t=.014):          # a strap, its two edges rubbed to bright metal
        a, b, o = V(*a), V(*b), unit(up)
        x = np.cross(o, unit(b-a))
        for s_ in (-1, 1):
            k = np.linspace(0, 1, 2)
            w_ = [.0035+.0035*abs(math.sin(q*9+a[0]*31+s_)) for q in k]
            for i_ in range(len(k)-1):
                P = [a+(b-a)*k[i_+e]+x*s_*(wd/2-.0022-v*w_[i_+e])+o*(t/2+.0006) for e, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
                m.quad(IRON.mat, *(P if np.cross(P[1]-P[0], P[2]-P[0]) @ o > 0 else P[::-1]), [(.3+q_ @ unit(b-a)/2, float(IRON.v("worn", .5))) for q_ in P], np.array([1.14, 1.10, 1.04]))
        craft.member(m, a, b, wd, t, IRON, "worn" if t < .014 else "plate", arris=.0025 if np.linalg.norm(b-a) > .24 else 0, up=up, col=.95 if t >= .014 else .62)

    for x in (-w*.30, w*.30):
        f, b = -d/2-.016, d/2+.016
        iron((x, f+.013, .02), (x, f+.013, lid-.002), (0, -1, 0))
        iron((x, f-.001, lid+.004), (x, f-.001, h+.002), (0, -1, 0))
        iron((x, f, h+.003), (x, b, h+.003), (0, 0, 1))
        for z in np.linspace(.05, lid-.04, 4):          # two rivets abreast, all the way
            for e in (-.016, .016):
                rivet(m, V(x+e, f+.006, z), (0, -1, 0), .0105, 1.12)
        for y in np.linspace(f+.04, b-.04, 5):
            for e in (-.016, .016):
                rivet(m, V(x+e, y, h+.010), Z, .0105, 1.12)
    for s in (-1, 1):          # corners
        iron((s*(w/2-.024), -d/2-.004, .004), (s*(w/2-.024), -d/2-.004, lid-.002), (0, -1, 0), .056)          # an angle up each corner, and a foot to it
        iron((s*(w/2+.004), -d/2+.024, .004), (s*(w/2+.004), -d/2+.024, lid-.002), (s, 0, 0), .056)
        for z in (.046,):
            iron((s*(w/2-.125), -d/2-.007, z), (s*(w/2+.006), -d/2-.007, z), (0, -1, 0), .084, .0139)
            iron((s*(w/2+.007), -d/2-.007, z), (s*(w/2+.007), -d/2+.125, z), (s, 0, 0), .084, .0139)
        iron((s*(w/2-.10), -d/2-.016, h-.055), (s*(w/2+.024), -d/2-.016, h-.055), (0, -1, 0), .070, .0139)          # and one on the lid's own corner
        iron((s*(w/2+.020), -d/2-.018, h-.055), (s*(w/2+.020), -d/2+.09, h-.055), (s, 0, 0), .070, .0139)
        for e, z in ((.024, .30), (.024, .18), (.024, .032), (.066, .060), (.105, .034)):
            rivet(m, V(s*(w/2-e), -d/2-(.013 if z < .08 else .010), z), (0, -1, 0), .0100, 1.12)
            rivet(m, V(s*(w/2+(.013 if z < .08 else .010)), -d/2+e, z), (s, 0, 0), .0100, 1.12)
        for e in (.016, .075):
            rivet(m, V(s*(w/2-e), -d/2-.022, h-.055), (0, -1, 0), .0095, 1.12)
        craft.rope(m, [V(s*(w/2+o), y, h*z) for y, z, o in ((-.10, .62, .0), (-.09, .56, .035), (0, .47, .055), (.09, .56, .035), (.10, .62, .0))], .013, REED, sides=6, col=.9)
    nail_plate(m, (0, -d/2-.002, lid-.085), (0, -1, 0), Z, .185, .170, .010, 0, .8)          # the lock's plate, its keyhole, the hasp that comes down over it, staple and ring
    for x in (-.066, .066):
        for z in (-.062, .062):
            rivet(m, V(x, -d/2-.012, lid-.085+z), (0, -1, 0), .0095, 1.12)
    iron((0, -d/2-.019, h+.006), (0, -d/2-.020, h-.075), (0, -1, 0), .092)          # the hasp's own plate on the lid, then the hasp
    for x in (-.032, .032):
        rivet(m, V(x, -d/2-.027, h-.050), (0, -1, 0), .0095, 1.12)
    iron((0, -d/2-.033, h-.03), (0, -d/2-.022, lid-.110), (0, -1, 0), .054)
    craft.turned(m, (0, -d/2-.020, lid-.100), (0, -1, 0), [(0, .030), (.008, .030), (.009, .004)], IRON, "plate", 12, .8)
    for z in (h-.035, lid+.012):
        rivet(m, V(0, -d/2-.030, z), (0, -1, 0), .009, .95)
    craft.rope(m, [V(.027*math.sin(a), -d/2-.040, lid-.118+.027*math.cos(a)) for a in np.linspace(0, math.tau, 13)], .0065, IRON, "bar", sides=6, tail=False, col=.95)
    m.solid((0, 0, h/2), (w, d, h))
    return m


def niche(w=.62, h=1.05, up=1.05, d=.26, seed=0):
    """A niche out of a drowned villa: a hollow of brick, round at its back and closed over by a quarter of a dome, in a frame of cut stone with its keystone. Back at y = 0, sill at z = up."""
    m = Mesh()
    r = w/2
    zs = up+h-r-.16
    A = np.linspace(0, math.pi, 13)
    low = [[V(-r*math.cos(a), -d+(d-.012)*math.sin(a), z) for a in A] for z in np.linspace(up, zs, 6)]
    dome = [[V(-r*math.cos(a)*math.cos(e), -d+(d-.012)*math.sin(a)*math.cos(e), zs+r*.98*math.sin(e)) for a in A] for e in np.linspace(0, 1.52, 7)[1:]]
    G = np.array(low+dome)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[0], axis=0), axis=1))]
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 6], axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(s[None]/4+.31, t[:, None]/4+.22), -1)
    deep = np.sin(A)[None, :]*np.r_[np.full(6, 1.), np.linspace(1.05, 1.3, 6)][:, None]
    m.grid("SrBrick", G, uv, np.clip(1-.50*deep, 0, 1)[..., None]*np.array([.98, .92, .86]), True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ V(1, -1, 0) < 0))
    P = [V(-r, -d, up), V(r, -d, up), *[V(r*math.cos(a), -d+(d-.012)*math.sin(a), up) for a in A[1:-1]]]
    m.poly(WHITE, P, [(p[0]/4+.4, .965+p[1]*.05) for p in P], (.66, .62, .54))
    pale = np.array([.93, .88, .78])
    for q in (-1, 1):
        mason.bar(m, (q*(r+.075), -d-.02, up), (q*(r+.075), -d-.02, zs-.055), .15, d+.02, n=3, col=pale, seed=seed+q, e=.012, wander=.12)
        mason.bar(m, (q*(r+.085)-.105, -d-.045, zs-.026), (q*(r+.085)+.105, -d-.045, zs-.026), .058, d+.045, n=1, col=pale, seed=seed+5*q, e=.010)
    mason.arch(m, (0, -d, zs), r, r, .165, d, .022, 11, col=pale, seed=seed, e=.012, gap=.007)
    mason.bar(m, (-r-.21, -d-.10, up-.045), (r+.21, -d-.10, up-.045), .10, d+.10, n=3, col=pale, seed=seed+8, e=.014)
    q = [V(-r-.21, -d-.10, up+.003), V(r+.21, -d-.10, up+.003), V(r+.21, 0, up+.003), V(-r-.21, 0, up+.003)]
    m.quad(WHITE, *q, [(.2, .92), (.2+w/4+.1, .92), (.2+w/4+.1, .985), (.2, .985)], pale*np.array([[.98], [.98], [.62], [.62]]))
    mason.bar(m, (-r-.12, -d-.03, up-.125), (r+.12, -d-.03, up-.125), .058, d+.03, n=3, col=pale*.92, seed=seed+11, e=.012)
    for x in (-r*.62, r*.62):          # two stepped corbels carry it
        for k, (z, o) in enumerate(((-.20, .86), (-.29, .60), (-.38, .34))):
            mason.bar(m, (x-.065, -(d+.03)*o, up+z), (x+.065, -(d+.03)*o, up+z), .088, (d+.03)*o, n=1, col=pale*(.92-.08*k), seed=seed+20+k, e=.016)
    return m


def hoist(l=2.2, drop=1.0, seed=0, straps=.85):
    """A beam in iron straps with a sheave in its block, a chain and a forged hook: the beam along x at z = 0."""
    m = Mesh()
    craft.member(m, (-l/2, 0, 0), (l/2, 0, 0), .16, .20, WOOD, "beam0", arris=.022, col=.88, seed=seed)
    n = max(2, round(l/straps))
    for i in range(n):          # strap, bolts and nut
        x = -l/2+(i+.5)*l/n
        if abs(x) < .16:
            x = .22
        craft.hoop(m, (x, 0, 0), (1, 0, 0), .165, .205, .055, IRON, "strap", col=RUST)
        for s in (-1, 1):
            for z in (-.055, .055):
                craft.turned(m, (x, s*.090, z), (0, s, 0), [(0, .015), (.010, .015), (.014, .008), (.022, .008), (.023, .002)], IRON, "worn", 6, .9)
    for s in (-1, 1):          # the block: two cheeks under a saddle over the beam
        craft.member(m, (0, s*.088, .13), (0, s*.088, -.12), .07, .012, IRON, "strap", arris=0, up=(0, 1, 0), col=RUST)
        craft.member(m, (0, s*.060, -.10), (0, s*.052, -.36), .11, .026, WOOD, "board1", arris=.008, up=(0, 1, 0), col=.70)
        craft.member(m, (0, s*.076, -.10), (0, s*.068, -.37), .036, .010, IRON, "strap", arris=0, up=(0, 1, 0), col=RUST)
    craft.member(m, (0, -.095, .116), (0, .095, .116), .07, .014, IRON, "strap", arris=0, col=RUST)
    craft.turned(m, (0, -.036, -.26), (0, 1, 0), [(0, .104), (.010, .106), (.022, .078), (.050, .078), (.062, .106), (.072, .104)], IRON, "plate", 16, RUST*.8)
    craft.turned(m, (0, -.095, -.26), (0, 1, 0), [(0, .010), (.004, .022), (.186, .022), (.190, .010)], IRON, "worn", 8, .9)
    craft.chain(m, [V(.082, 0, -.26), V(.082, 0, -.26-drop)], IRON, "bar", .075, .013, col=RUST)
    craft.chain(m, [V(-.082, 0, -.26), V(-.082, 0, -.26-drop*.55), V(-.10, .02, -.26-drop*.72)], IRON, "bar", .075, .011, col=RUST*.9)
    P = V(.082, 0, -.28-drop)
    craft.turned(m, P-Z*.075, Z, [(0, .018), (.014, .032), (.046, .032), (.060, .016), (.085, .012)], IRON, "worn", 8, .85)
    A = np.linspace(.42*math.pi, -1.12*math.pi, 11)
    H = [P-Z*.07, P-Z*.11, *[P+V(.075*math.cos(a), 0, -.205+.080*math.sin(a)) for a in A]]
    H.append(H[-1]+V(-.012, 0, .035))
    craft.rope(m, H[:-1], .019, IRON, "bar", sides=7, tail=False, col=.85)
    craft.turned(m, H[-2], H[-1]-H[-2], [(0, .019), (.03, .012), (.055, .002)], IRON, "bar", 7, .85)
    return m


def pad(w, d, h=.12, col=(.46, .13, .11), tufts=(3, 2), seed=0):
    """A stuffed cushion with buttons drawn down into it and a cord round its seam; its foot at z = 0."""
    m = Mesh()
    nx, ny = max(9, tufts[0]*4+1), max(7, tufts[1]*4+1)
    X, Y = np.linspace(-1, 1, nx), np.linspace(-1, 1, ny)
    B = [((i+.5)/tufts[0]*2-1, (j+.5)/tufts[1]*2-1) for i in range(tufts[0]) for j in range(tufts[1])]
    U, T = np.meshgrid(X, Y)
    f = np.maximum(0, 1-np.abs(U)**6)**.5*np.maximum(0, 1-np.abs(T)**6)**.5
    dip = sum(np.exp(-(((U-a)*w/2)**2+((T-b)*d/2)**2)/.032**2) for a, b in B)
    fold = .10*np.abs(np.sin(U*tufts[0]*math.pi/2+math.pi/2*(tufts[0] % 2 == 0)))*np.abs(np.sin(T*tufts[1]*math.pi/2+math.pi/2*(tufts[1] % 2 == 0)))
    H = h*(.45+f*(.45+fold-.34*np.clip(dip, 0, 1)))
    G = np.stack([U*w/2, T*d/2, H], -1)
    c = np.asarray(col)*(1-.42*np.clip(dip, 0, 1)-.18*(1-f))[..., None]
    uv = np.stack([U*w/8+.3+seed*.17, np.asarray(SOFT.v("sail", (T+1)/2*min(1, d/.45)))], -1)
    m.grid(SOFT.mat, G, uv, c, True)
    S = G*np.array([1, 1, 0])
    rim = np.concatenate([G[0], G[1:, -1], G[-1, :-1][::-1], G[1:-1, 0][::-1]])
    foot = np.concatenate([S[0], S[1:, -1], S[-1, :-1][::-1], S[1:-1, 0][::-1]])*np.array([.96, .96, 1])
    rim, foot = np.r_[rim, rim[:1]], np.r_[foot, foot[:1]]
    s = np.arange(len(rim))*.02
    v0, v1 = float(SOFT.v("sail", .1)), float(SOFT.v("sail", .3))
    m.grid(SOFT.mat, np.array([foot, rim]), np.array([np.stack([s, np.full(len(s), v0)], -1), np.stack([s, np.full(len(s), v1)], -1)]), np.array([np.full(rim.shape, .45), np.full(rim.shape, .9)])*np.asarray(col), True)
    keep = [i for i in range(len(rim)) if i % 2 == 0]
    craft.rope(m, [rim[i]*np.array([1.01, 1.01, 1.]) for i in keep], .008, REED, sides=4, tail=False, col=(.95, .72, .40))
    for a, b in B:
        craft.turned(m, (a*w/2, b*d/2, h*.50), Z, [(0, .014), (.006, .012), (.009, .003)], COPPER, "worn", 6, 1.)
    return m


def carpet(w=1.3, l=2.0, seed=0, knot=.034, field=(.54, .17, .14), pale=(.92, .80, .58), deep=(.20, .27, .33), gold=(.78, .50, .22)):
    """A carpet knotted in steps: a border of keys between guard lines, three stepped lozenges in a field strewn with small crosses, worn along its middle and fringed at both ends. Lies on z = 0,
    its length along y. Knots of one colour in a row are one strip."""
    m = Mesh()
    R = chance(("carpet", seed))
    nx, ny = round(w/knot), round(l/knot)
    nx += 1-nx % 2
    p = R.uniform(0, 6)
    X, Y = np.linspace(-w/2, w/2, nx+1), np.linspace(-l/2, l/2, ny+1)
    z = lambda x, y: .012+.006*math.sin(3*y+p)*math.sin(2.3*x+1)+.022*math.exp(-((x-w/2)/.07)**2)*max(0, math.sin(2.2*y+p))+.020*math.exp(-((y+l/2)/.06)**2)*max(0, math.sin(4*x+p))
    P = np.array([[V(x+.012*math.sin(2*y+p), y, z(x, y)) for x in X] for y in Y])
    C = [np.array(c) for c in (field, pale, deep, gold)]
    key = ("1111110", "1000010", "1011010", "1001110")          # one turn of the border, from its outer edge in

    def knots(i, j):
        e = min(i, nx-1-i, j, ny-1-j)
        t = i if min(j, ny-1-j) == e else j
        if e < 8:
            return (2, 1, 2)[e] if e < 3 else (3 if key[e-3][t % 7] == "1" else 0) if e < 7 else 1
        n = max(1, round((ny-16)/18))
        u, v = abs(i-(nx-1)/2)//2*2, abs(((j-8+.5)/(ny-16)*n) % 1-.5)*(ny-16)/n//2*2
        r = u+v
        if r < 13:
            return 1 if r < 1 else 0 if r < 3 else 3 if r < 5 else 2 if r < 11 else 1
        a, b = (i-(nx-1)//2) % 8, j % 8
        return 1 if (a, b) == (4, 4) else 3 if abs(a-4)+abs(b-4) == 1 else 0
    q, col, uvs = [], [], []
    s = lambda y: float(SOFT.v("sail", abs((y/.42) % 2-1)*.94+.03))
    worn = lambda i, j: .24*math.exp(-(X[i]/(w*.24))**2)*(.5+.5*math.sin(5*Y[j]+p))
    for j in range(ny):
        i = 0
        while i < nx:
            k, n = knots(i, j), i+1
            while n < nx-3 and i > 2 and n-i < 9 and knots(n, j) == k:
                n += 1
            f = R.uniform(.90, 1.)*(.90+.10*math.sin(j*1.9)*math.sin(j*.7+p))
            c = [np.clip(C[k]*(1-worn(a, j))+np.array([.62, .54, .42])*worn(a, j), 0, 1)*f for a in (i, n)]
            q.append([P[j, i], P[j, n], P[j+1, n], P[j+1, i]])
            col.append([c[0], c[1], c[1], c[0]])
            uvs.append([(a/4, s(b)) for a, b in ((X[i], Y[j]), (X[n], Y[j]), (X[n], Y[j+1]), (X[i], Y[j+1]))])
            i = n
    q, col, uvs = (np.array(a)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, k) for a, k in ((q, 3), (col, 3), (uvs, 2)))
    m.tris(SOFT.mat, q, uvs, col, None)
    for e in (0, -1):          # tassels
        s = -1 if e == 0 else 1
        for i in range(0, nx):
            x = -w/2+(i+.5)*w/nx
            a = V(x, s*l/2, P[e, i][2])
            b = V(x+R.uniform(-.018, .018), s*(l/2+R.uniform(.055, .085)), .006)
            t = np.array([a-V(.010, 0, 0), a+V(.010, 0, 0), b+V(.006, 0, 0), b-V(.006, 0, 0)])
            t = t if s < 0 else t[::-1]
            t = t if np.cross(t[1]-t[0], t[2]-t[0])[2] > 0 else t[::-1]
            m.quad(SOFT.mat, *t, [(.3, .0+float(SOFT.v("sail", .4)))]*4, np.array(pale)*R.uniform(.6, .9))
    return m


def rolled(l=1.3, r=.09, turns=3, field=(.54, .17, .14), pale=(1., .86, .60), deep=(.24, .30, .36), seed=0):
    """A carpet rolled and tied, along z from 0: its spiral shows at the ends."""
    m = Mesh()
    C = [np.array(c) for c in (deep, field, pale, field, deep, field, pale, deep)]
    S = np.linspace(0, l, 17)
    A = np.linspace(0, math.tau, 13)
    for i, (a, b) in enumerate(zip(S, S[1:])):
        c = C[(i*5 if i % 3 else 2) % len(C)] if 1 < i < 14 else C[(i+1) % 3]
        G = np.array([[V(r*math.cos(t)*(1+.03*math.sin(3*t+z*4)), r*math.sin(t), z) for t in A] for z in (a, b)])
        m.grid(SOFT.mat, G, np.array([[(t*r/4, float(SOFT.v("sail", .2+.5*(z-a)/(b-a)))) for t in A] for z in (a, b)]), c*(.92 if i % 2 else 1), True)
    T = np.linspace(.6, math.tau*turns, 9*turns)
    for z, s in ((0, -1), (l, 1)):
        for e, c in ((0, deep), (1, pale)):
            o = r/turns/math.tau
            for t0, t1 in zip(T, T[1:]):
                p = [V(o*t*k*math.cos(t), o*t*k*math.sin(t), z+s*.001) for t, k in ((t0, 1), (t1, 1))]+[V((o*t-r/turns*(.45))*math.cos(t), (o*t-r/turns*.45)*math.sin(t), z-s*.010) for t in (t1, t0)]
                if e == 0:
                    p = [V((o*t-r/turns*f)*math.cos(t), (o*t-r/turns*f)*math.sin(t), z-s*h) for t, f, h in ((t0, .40, .012), (t1, .40, .012), (t1, 1., .012), (t0, 1., .012))]
                p = p if (np.cross(p[1]-p[0], p[2]-p[0])[2] > 0) == (s > 0) else p[::-1]
                m.quad(SOFT.mat, *p, [(.3, float(SOFT.v("sail", .5)))]*4, np.array(c)*(.8 if e else .3))
    for z in (l*.24, l*.74):
        craft.bind(m, (0, 0, z), Z, r*1.02, 3, REED, .010, sides=12)
    return m


def heap_of(w, d, h, seed=0, folds=9., bump=.055):
    """The height of a soft heap over (x, y): a mound with folds that run out from it."""
    R = chance(("heap", seed))
    p, q, a0 = R.uniform(0, 6), R.uniform(0, 6), R.uniform(0, 3)

    def f(x, y):
        r = math.hypot(x/(w/2), y/(d/2))
        a = math.atan2(y/d, x/w)
        e = 1+.13*math.sin(2*a+p)+.09*math.sin(3*a+q)
        t = min(1, r/e)
        k = max(0., 1-t*t)
        s = abs(math.sin(a*folds/2+1.6*t+q))
        return h*k**.75*(.72+.20*math.sin(3.1*x/w+p)*math.cos(2.7*y/d+a0)+.28*s*min(1, 2*t))+bump*s*(k > 0)*min(1, 3*(1-t)+.25), t
    return f


def netting(m, f, w, d, cell=.07, r=.0045, col=(.62, .56, .44), out=1., seed=0, step=None):
    """Cords crossing slantwise over a height f(x, y) -> (z, how far out 0..1), drawn into a net's lozenges, knots left to the eye."""
    R = chance(("netting", seed))
    n = math.ceil((w+d)/cell/2)
    k = step or cell*.98
    for s in (-1, 1):
        for i in range(-n, n+1):
            run, L = [], []
            for j in range(-n, n+1):
                x, y = (i+j)*cell/2*1.25, s*(j-i)*cell/2
                x += .010*math.sin(y*23+seed)
                if abs(x) > w/2 or abs(y) > d/2:
                    if len(run) > 1:
                        L.append(run)
                    run = []
                    continue
                z, t = f(x, y)
                if t >= out:
                    if len(run) > 1:
                        L.append(run)
                    run = []
                    continue
                run.append(V(x, y, z+r*1.5))
            if len(run) > 1:
                L.append(run)
            for q in L:
                craft.rope(m, q, r, REED, sides=3, tail=False, col=np.asarray(col)*R.uniform(.72, 1.))


def netheap(w=1.0, d=.75, h=.34, seed=0, cell=.082, corks=7, col=(.60, .54, .42), r=.0055, folds=9., rough=.055):
    """A wet net where it was dropped: folds over folds, the last of them a net one sees through, its head-rope wound over it with the corks on."""
    m = Mesh()
    R = chance(("netheap", seed))
    flat = h < .3*w**.5*.8          # thrown down, not heaped: many small folds that run out and lie on each other
    f = heap_of(w, d, h, seed, 19., .050) if flat else heap_of(w, d, h, seed, folds, rough)
    na = 53 if flat else 29
    # nothing beneath but more of the net: a low one is seen through to the boards, a high one down to a dark heart
    for k, (q, t, c) in enumerate(((.30, .06, .62),) if flat else ((.62, .05*w, .55),)):
        netting(m, lambda x, y: (f(x*1.06+t, y*1.06-t)[0]*q+.004, f(x*1.12+t, y*1.12-t)[1]), w*1.3, d*1.3, cell*(.96 if flat else 1.7), r, np.asarray(col)*c, .985, seed+k+3)
    A, T = np.linspace(0, math.tau, na), np.linspace(.02, .95 if flat else 1.25, 10)          # the folds beneath, dark and wet, out to where the heap ends
    G, C = np.zeros((10, na, 3)), np.zeros((10, na, 3))
    for i, a in enumerate(A):
        for j, t in enumerate(T):
            x, y = t*w/2*math.cos(a), t*d/2*math.sin(a)
            z, e = f(x, y)
            while e >= .985 and t > .1:
                t -= .02
                x, y = t*w/2*math.cos(a), t*d/2*math.sin(a)
                z, e = f(x, y)
            G[j, i] = V(x*.80, y*.80, z*.62-.012 if j < 9 else -.005)
            C[j, i] = np.asarray(col)*(.10+.16*min(1, z/max(h, .01))+.05*(i % 2))
    u = np.stack([np.broadcast_to(A[None]*w/8, (10, na)), np.asarray(SOFT.v("sail", np.broadcast_to(np.linspace(0, 1, 10)[:, None], (10, na))))], -1)
    if not flat:
        m.grid(SOFT.mat, G, u, C, True)
    netting(m, f, w*1.3, d*1.3, cell, r, col, .985, seed)
    A = np.linspace(0, (2.6 if flat else 4.6)*math.pi, 40)
    P = []
    for i, a in enumerate(A):
        q = .90-(.40 if flat else .55)*i/39+(.13 if flat else .06)*math.sin((2.3 if flat else 3)*a+seed)
        x, y = q*w/2*math.cos(a), q*d/2*math.sin(a)
        P.append(V(x, y, f(x, y)[0]+.014))
    craft.rope(m, P, .009 if flat else .011, REED, sides=5, col=(.95, .86, .66))
    for k in range(corks):
        i = 2+int((k+.5)*36/corks)
        t = unit(P[i+1]-P[i-1])
        craft.turned(m, P[i]-t*.035+Z*.012, t, [(0, .012), (.008, .022), (.050, .022), (.058, .012)] if flat else [(0, .016), (.010, .030), (.060, .030), (.070, .016)], WOOD, "beam0", 8, np.array([1., .74, .48])*R.uniform(.75, 1.))
    m.solid((0, 0, h*.3), (w*.7, d*.7, h*.6))
    return m


def shell(m, at, r, yaw=0., tilt=.3, kind=0, col=None, seed=0):
    """A clam or a scallop lying on its lip: a ribbed fan, 48 triangles; kind 1 a whelk, kind 2 a mussel or a clam, shut."""
    R = chance(("shell", seed))
    c = np.asarray(SHELLS[seed % len(SHELLS)] if col is None else col)
    at = V(*at)
    x, y = V(math.cos(yaw), math.sin(yaw), 0), V(-math.sin(yaw), math.cos(yaw), 0)
    if kind == 1:
        T = np.linspace(0, 1, 7)
        P = [at+x*r*(1.3*(t-.5))+Z*r*.42 for t in T]
        craft.turned(m, P[0], x, [(0, .002), (r*.35, r*.13), (r*.42, r*.10), (r*.70, r*.30), (r*.78, r*.25), (r*1.1, r*.46), (r*1.35, r*.30), (r*1.6, r*.10)], BEAST, "shell", 8, c)
        return
    if kind == 2:
        n, w = 13, R.uniform(.34, .42)          # high and smooth, its growth in rings, a pale worn beak where it is hinged
        A = np.linspace(0, math.tau, n)
        up = unit(Z+x*tilt*.45+y*R.uniform(-.35, .35))
        x = unit(x-up*(x @ up))
        y = np.cross(up, x)
        L_ = (1., .93, .72, .40, .06)
        G = np.array([[at+x*r*(.62*q*math.cos(a)*(1+.16*math.cos(a))-.36*(1-q))+y*r*w*q*math.sin(a)*(1-.22*math.cos(a))+up*r*(.02+.40*(1-q**2.6)**.62) for a in A] for q in L_])
        beasts.skin(m, G, BEAST, "shell", out=up, tone=np.array([[c*k]*n for k in (.7, 1.25, .85, 1.1)]+[[c*1.4+.16]*n]))
        return
    n = 9
    A = np.linspace(-1.25, 1.25, n)
    G, C = [], []
    for k, q in enumerate((.10, .55, .88, 1.0)):
        G.append([at+x*r*q*math.sin(a)+y*r*(q*math.cos(a)-.45)+Z*r*(.52*math.sin(math.pi*min(1, .12+.80*q))+(.05 if i % 2 else 0)*q+tilt*(q*math.cos(a)-.45)*.4) for i, a in enumerate(A)])
        C.append([c*(1.-.28*(i % 2 == 0))*(1-.25*(k == 2)) for i in range(n)])
    G = np.array(G)
    beasts.skin(m, G, BEAST, "shell", out=Z, tone=np.array(C))
    # its lower edge, so no light shows beneath
    e = G[-1]
    m.grid(BEAST.mat, np.array([e, e*np.array([1, 1, 0])+V(0, 0, at[2])]), np.array([[(.1+i*.004, .4+k*.01) for i in range(n)] for k in range(2)]), c*.35, True, flip=True)


def catch(w=1.2, d=.46, h=.13, seed=0, n=50):
    """Shell of three kinds heaped wet on a table, whose top is z = 0, under a fine net held down by its corks."""
    m = Mesh()
    R = chance(("catch", seed))
    g = lambda x, y: h*max(0., 1-(abs(x)/(w*.50))**2.2-(abs(y)/(d*.50))**2.2)**.85
    q = []
    while len(q) < n:
        x, y = R.uniform(-w*.46, w*.46), R.uniform(-d*.46, d*.46)
        if g(x, y) > .003 and all(math.hypot(x-a, y-b) > .058 for a, b in q) or R.random() < .01:
            q.append((x, y))
    X, Y = np.linspace(-w*.47, w*.47, 13), np.linspace(-d*.47, d*.47, 7)
    G = np.array([[V(x, y, max(.002, g(x, y)-.020)) for x in X] for y in Y])
    m.grid(BEAST.mat, G, G[..., :2]/4+V(.2, .3), (.20, .18, .16), True)
    for k, (x, y) in enumerate(q):
        shell(m, (x, y, max(.0, g(x, y)-.018)), R.uniform(.078, .108), R.uniform(0, 6.3), R.uniform(-.8, .8), 1 if k % 15 == 3 else 0 if k % 13 == 6 else 2, None if k % 15 == 3 or k % 13 == 6 else WET[k % len(WET)], R.randrange(99))
    f = lambda x, y: (g(x, y)+.030+.014*abs(math.sin(9*x+3*y))-.05*(abs(y) > d*.47), 0.)
    netting(m, f, w*.98, d*1.02, .100, .0032, (.50, .56, .46), seed=seed)
    for s in (-1, 1):
        P = [V(x, s*d*.50, .012+.010*math.sin(8*x)) for x in np.linspace(-w*.5, w*.5, 9)]
        craft.rope(m, P, .008, REED, sides=4, col=.8)
        for x in np.linspace(-w*.40, w*.40, 5):
            craft.turned(m, (x-.028, s*d*.50, .026), (1, 0, 0), [(0, .012), (.008, .022), (.048, .022), (.056, .012)], WOOD, "beam0", 7, np.array([1., .70, .44])*R.uniform(.8, 1.))
    return m


def amphora(m, at, axis=Z, h=.62, r=.14, col=(.92, .70, .52), sides=14):
    """A jar of the old town with a foot, a neck and two ears."""
    from stock import CLAY
    pot = craft.Stock(CLAY, dict(all=(.05, .30)), 4., "stone")
    f, x, y = craft.frame(at, V(*at)+unit(axis))
    craft.turned(m, at, axis, [(0, r*.16), (h*.03, r*.24), (h*.05, r*.18), (h*.16, r*.52), (h*.34, r*.90), (h*.50, r), (h*.64, r*.86), (h*.74, r*.46), (h*.80, r*.30), (h*.92, r*.28), (h*.955, r*.42), (h*.99, r*.42), (h*1., r*.30), (h*.93, r*.2)], pot, "all", sides, col)
    for z in (.44, .56):
        craft.turned(m, V(*at)+f*h*z, axis, [(0, r*.97), (.004, r*1.02), (.014, r*1.02), (.018, r*.97)], pot, "all", sides, np.asarray(col)*.45, False)
    for s in (-1, 1):
        P = [V(*at)+f*h*a+x*s*r*b for a, b in ((.90, .26), (.915, .55), (.86, .72), (.76, .74), (.66, .80))]
        craft.rope(m, P, r*.085, pot, "all", sides=5, tail=False, col=np.asarray(col)*.92)


def packed(w=.70, d=.50, h=.36, seed=0):
    """An open crate in straw with a sealed jar of the old town and two smaller ones lying in it."""
    m = Mesh()
    R = chance(("packed", seed))
    box = wares.crate("roots", WOOD, GOODS, w, d, h, seed+2)
    box.parts.pop(GOODS.mat, None)          # straw in it, not roots
    m.add(box)
    X, Y = np.linspace(-w/2+.03, w/2-.03, 9), np.linspace(-d/2+.03, d/2-.03, 7)
    G = np.array([[V(x, y, h-.035+.13*max(0, 1-(x/(w*.5))**2)*max(0, 1-(y/(d*.5))**2)+R.uniform(0, .025)) for x in X] for y in Y])
    m.grid(SOFT.mat, G, np.stack([G[..., 0]/4+.2, np.asarray(SOFT.v("sail", .1+.8*(G[..., 1]/d+.5)))], -1), (.84, .68, .40), True)
    for k in range(170):          # straw, stalk by stalk, some of it sticking out
        a = V(R.uniform(-w*.47, w*.47), R.uniform(-d*.47, d*.47), 0)
        a[2] = h-.022+.13*max(0, 1-(a[0]/(w*.5))**2)*max(0, 1-(a[1]/(d*.5))**2)
        t = R.uniform(0, 6.3)
        b = a+V(math.cos(t)*R.uniform(.06, .15), math.sin(t)*R.uniform(.06, .15), R.uniform(-.03, .09) if k < 50 else R.uniform(-.012, .012))
        o = unit(np.cross(b-a, Z))*.006
        m.quad(REED.mat, a-o, a+o, b+o*.5, b-o*.5, [(.2, float(REED.v("cane", .3))), (.2, float(REED.v("cane", .4))), (.3, float(REED.v("cane", .4))), (.3, float(REED.v("cane", .3)))], np.array([1., .86, .54])*R.uniform(.7, 1.))
    amphora(m, (-w*.36, -d*.12, h+.06), (1, .35, .22), .56, .125)
    amphora(m, (w*.10, d*.30, h+.05), (-.2, .10, 1.), .30, .085, (.62, .74, .66))
    return m


def nail_plate(m, at, out, along, l, w, t=.010, bolts=2, col=.62):
    """A forged plate on a face, `at` its middle on the wood: corners clipped, edges bevelled, square bolts standing on round washers."""
    at, n, a = V(*at), unit(out), unit(along)
    b = np.cross(n, a)
    k = w*.22
    O = [(-l/2+k, -w/2), (l/2-k, -w/2), (l/2, -w/2+k), (l/2, w/2-k), (l/2-k, w/2), (-l/2+k, w/2), (-l/2, w/2-k), (-l/2, -w/2+k)]
    P = lambda x, y, z, f=1.: at+a*x*f+b*y*f+n*z
    uv = lambda x, y: (x/IRON.metres+.64, float(IRON.v("plate", .5+.8*y/max(w, .05)/2)))
    top, rim = [P(x, y, t, .95) for x, y in O], [P(x, y, 0) for x, y in O]
    m.poly(IRON.mat, top, [uv(x, y) for x, y in O], col)
    for i in range(8):
        j = (i+1) % 8
        m.quad(IRON.mat, rim[i], rim[j], top[j], top[i], [uv(*O[i]), uv(*O[j]), uv(*O[j]), uv(*O[i])], col*1.35)
    for q in np.linspace(-1, 1, bolts)*(l/2-k-.012) if bolts > 1 else (0.,):
        craft.turned(m, P(q, 0, t-.001), n, [(0, .021), (.003, .020), (.004, .010)], IRON, "plate", 10, col*.7)
        craft.member(m, P(q, 0, t), P(q, 0, t+.013), .019, .019, IRON, "worn", arris=.003, up=unit(a+b*.3), col=.85)


def brace(m, foot, head, out, w=.12, wood=WOOD, curve=.16, plates=True, col=.9, forged=False):
    """A grown knee from a post to a beam, with an iron plate and its bolts at each end."""
    a, b = V(*foot), V(*head)
    o = V(*out)
    n = 7
    P = [a+(b-a)*t+(V(*[(b-a)[0], (b-a)[1], 0])*-1+Z*0)*curve*math.sin(math.pi*t) for t in np.linspace(0, 1, n)]
    craft.bent(m, P, w, w*1.1, wood, "beam0", up=o, arris=.018, col=col, fine=True)
    if plates:
        for p, q in ((P[0], P[1]), (P[-1], P[-2])):
            d = unit(q-p)
            for s in (-1, 1):
                c = p+unit(o)*s*(w/2+.006)
                if forged:          # a plate beaten from bar, black and pitted, its corners cut, two square-headed bolts on their washers
                    nail_plate(m, c+d*.07+unit(o)*s*.001, unit(o)*s, d, .20, .084, .011)
                    continue
                craft.member(m, c-d*.03, c+d*.17, .075, .010, IRON, "strap", arris=0, up=unit(o), col=RUST)
                for t in (.02, .12):
                    rivet(m, c+d*t+unit(o)*s*.006, unit(o)*s, .014, .95)


def rope_hank(m, at, r=.10, long=.42, n=5, t=.012, col=1., seed=0):
    """Rope made up for a hook: long turns, and a few round their middle."""
    R = chance(("hank", seed))
    at = V(*at)
    for k in range(n):
        a = R.uniform(-.25, .25)
        P = [at+V(r*.55*math.sin(q)*math.cos(a)+.012*(k-n/2), r*.4*math.sin(q)*math.sin(a)-.02-.010*(k % 2), -long/2+long/2*math.cos(q)*R.uniform(.94, 1.03)) for q in np.linspace(0, math.tau, 15)]
        craft.rope(m, P, t, REED, sides=5, tail=False, col=col)
    craft.bind(m, at-Z*long*.36+V(0, -.02, 0), Z, r*.42, 4, REED, t, sides=9, col=np.asarray(col)*.9)


def web(m, at, u, v, r=.34, seed=0):
    """A spider's web across a corner, from `at` out along u and v: a few threads and the rounds between them."""
    R = chance(("web", seed))
    at, u, v = V(*at), unit(u), unit(v)
    A = np.linspace(0, math.pi/2, 5)
    D = [(u*math.cos(a)+v*math.sin(a))*r*R.uniform(.7, 1.1) for a in A]
    c = np.array([.9, .88, .82])
    for d in D:
        craft.rope(m, [at, at+d], .0016, REED, sides=3, tail=False, col=c)
    for t in (.28, .46, .64, .84):
        for a, b in zip(D, D[1:]):
            craft.rope(m, [at+a*t, at+(a+b)*t*.46, at+b*t], .0013, REED, sides=3, tail=False, col=c*.9)


def case(w=.9, d=.6, h=.5, seed=0, cord=True, col=1.):
    """A shut packing case of split boards in battens, corded, with rope handles: what waits on a quay. About 260 triangles."""
    m = Mesh()
    R = chance(("case", seed))
    n = max(2, round(h/.17))
    tone = lambda: np.asarray(col)*np.array([1., R.uniform(.86, .96), R.uniform(.70, .86)])*R.uniform(.62, 1.)
    m.box("SrDark", (0, 0, .02), (w-.05, d-.05, h-.05), col=.25, skip="b")
    for k in range(n):
        z = (k+.5)*h/n
        for a, b, o in (((-w/2, -d/2), (w/2, -d/2), (0, -1, 0)), ((w/2, d/2), (-w/2, d/2), (0, 1, 0)), ((-w/2, d/2), (-w/2, -d/2), (-1, 0, 0)), ((w/2, -d/2), (w/2, d/2), (1, 0, 0))):
            craft.member(m, (*a, z), (*b, z+R.uniform(-.004, .004)), h/n-.004, .022, WOOD, "board%d" % R.randrange(4), arris=0, up=o, col=tone(), seed=R.randrange(999))
    for k in range(max(2, round(d/.2))):
        q = max(2, round(d/.2))
        craft.member(m, (-w/2-.012, -d/2+(k+.5)*d/q, h), (w/2+.012, -d/2+(k+.5)*d/q, h), d/q-.010, .024, WOOD, "board%d" % (k % 4), arris=0, col=tone(), seed=k+seed)
    for x in (-1, 1):
        for y in (-1, 1):
            craft.member(m, (x*(w/2-.03), y*(d/2+.018), 0), (x*(w/2-.03), y*(d/2+.018), h), .07, .022, WOOD, "beam1", arris=0, up=(0, y, 0), col=tone(), seed=x+y)
        P = [V(x*(w/2+.012), -.11, h*.70), V(x*(w/2+.05), -.06, h*.60), V(x*(w/2+.055), .06, h*.60), V(x*(w/2+.012), .11, h*.70)]
        craft.rope(m, P, .012, REED, sides=4, tail=False)
    if cord:
        for x in (-w*.22, w*.22):
            craft.rope(m, [V(x, -d/2-.035, 0), V(x, -d/2-.035, h*.97), V(x, -d/2+.04, h+.028), V(x, d/2-.04, h+.028), V(x, d/2+.035, h*.97), V(x, d/2+.035, 0)], .012, REED, sides=4, tail=False)
    m.solid((0, 0, h/2), (w, d, h))
    return m


def cases(places, seed=0):
    """Cases stood and stacked: places is a list of (x, y, z, turn, (w, d, h))."""
    m = Mesh()
    for k, (x, y, z, a, q) in enumerate(places):
        m.add(case(*q, seed=seed+k), (x, y, z), a)
    return m


def furled(l=6., r=.17, seed=0, ties=9, col=(.46, .40, .30)):
    """A net or a sail rolled up along a spar that lies on x at z = 0, hanging a little under it, thick and thin between its ties, ends of it loose."""
    m = Mesh()
    R = chance(("furled", seed))
    X = np.linspace(-l/2, l/2, 6*ties+1)
    A = np.linspace(0, math.tau, 9)
    p = R.uniform(0, 6)
    G, C = [], []
    for i, x in enumerate(X):
        e = abs(math.sin(math.pi*i/6))
        k = r*(.55+.45*e)*(1+.16*math.sin(3.7*x+p))*min(1., .35+(l/2-abs(x))/(l*.12))
        G.append([V(x, k*math.cos(a), -k*.75+k*math.sin(a)*(1.15 if math.sin(a) < 0 else .8)) for a in A])
        C.append([np.asarray(col)*(.62+.38*e)*(1-.22*(j % 2)) for j in range(9)])
    m.grid(SOFT.mat, np.array(G), np.array([[(x/4, float(SOFT.v("sail", abs(j/4-1)))) for j in range(9)] for x in X]), np.array(C), True, flip=True)
    for i in range(1, ties):
        craft.bind(m, V(X[6*i], 0, -r*.18), (1, 0, 0), r*.62, 2, REED, .014, sides=8)
    for s in (-1, 1):          # the net's own cords round it
        for q in range(3):
            craft.rope(m, [V(x, r*.98*math.cos(s*x*4.2+q*2.1), -r*.6+r*.98*math.sin(s*x*4.2+q*2.1)) for x in np.linspace(-l*.44, l*.44, round(l*4.5))], .010, REED, sides=3, tail=False, col=(.9, .82, .62))
    for k in range(5):
        x = R.uniform(-l*.4, l*.4)
        craft.rope(m, [V(x, 0, -r), V(x+.04, .02, -r-R.uniform(.2, .4)), V(x+.02, .05, -r-R.uniform(.5, .9))], .012, REED, sides=3, tail=False)
    return m


def proproots(n=9, r=1.3, high=1.3, seed=0, col=(.72, .62, .50)):
    """The stilt roots of a mangrove that was cut: a stub on its arches, each root leaving it higher up or lower, forking once, and going into the mud at z = 0."""
    m = Mesh()
    R = chance(("props", seed))
    c = np.asarray(col)
    grown.root(m, [(0, 0, high*.55), (.02, .01, high*.8), (.06, .03, high*1.05), (.10, .06, high*1.25)], .105, .125, WOOD, "beam0", None, c, seed=seed, sides=12, tip=False)
    for k in range(n):
        a = k*math.tau/n+R.uniform(-.25, .25)
        e = V(math.cos(a), math.sin(a), 0)
        L, z = r*R.uniform(.62, 1.1), high*R.uniform(.66, 1.05)
        side = V(-e[1], e[0], 0)*R.uniform(-.22, .22)*L
        P = [e*.03+Z*(z+.03), e*L*.18+side*.1+Z*(z*1.0+.05), e*L*.40+side*.3+Z*(z*.90+.03), e*L*.68+side*.8+Z*z*.60, e*L*.90+side+Z*z*.18, e*L+side-Z*.20]
        t = R.uniform(.040, .066)
        grown.root(m, P, t, t*.55, WOOD, "beam0", None, c*R.uniform(.75, 1.05), seed=seed*20+k, flare=.5)
        for q, w_ in ((.45, 1), (.72, -1))[:1+(k % 2)]:          # its forks
            f = P[2]*(1-q)+P[3]*q
            g = e*L*(.50+.4*q)-side*1.3-V(-e[1], e[0], 0)*L*R.uniform(.15, .34)*w_
            grown.root(m, [f, (f+g)/2+Z*.06, V(g[0], g[1], f[2]*.25), V(g[0], g[1], -.15)], t*.62, t*.30, WOOD, "beam0", None, c*R.uniform(.70, 1.), seed=seed*20+k+9)
    m.solid((0, 0, high*.45), (r*.33, r*.33, high*.9))
    return m
