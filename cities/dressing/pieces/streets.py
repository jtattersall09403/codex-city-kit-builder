"""Street pieces: each hugs a wall within 0.4 m, so that a walk stays clear."""
import math
import numpy as np
from lite import craft
from make import chance, Z
from shapes import shape
from pieces.houses import cask, washing
from pieces.narrow import crate
from pieces.shelves import run, shells


@shape('stack of small casks', 'CaskStack', 'store', (1.12, .40, .74), tried='held barrels stand singly, 0.6 and more across: no small stack is held', rooms='beside a door, an inn\'s yard, a quay, a cellar', stand=False)
def _(k):
    r, L = .178, .36; y = -.195
    for x in (-.375, .0, .375): cask(k, (x, y, r+.018), L, r, 12, False, turn=x*7)
    for x in (-.188, .188): cask(k, (x, y, r+.018+.326), L, r, 12, False, turn=x*7)
    for y_ in (-.31, -.08):                                             # they lie on two bearers and are wedged at both ends
        k.bar((-.545, y_, .012), (.545, y_, .012), .050, .024)
        for s in (-1, 1): k.bar((s*.480, y_, .034), (s*.545, y_, .072), .045, .040, None, .9)
    if k.arg or k.poo: k.rope([(-.30, y-.06, .60), (-.375, y-.062, .39), (-.565, y-.05, .20)], .006); k.rope([(-.30, y+.05, .60), (-.375, y+.06, .39), (-.565, y+.05, .20)], .006)


@shape('stack of jars', 'JarStack', 'store', (.98, .40, .78), tried='the held pots stand singly and are things to take or to search', rooms='beside a potter\'s, an oil seller\'s or a wine shop\'s door, a yard, a quay', stand=False)
def _(k):
    A = [(1., .90, .80), (.90, .74, .60), (.96, .92, .84), (.74, .62, .54)] if not k.dun else [(.74, .46, .40), (.60, .36, .34), (.86, .70, .56), (.46, .32, .32)]
    big = [(.070, 0), (.110, .05), (.150, .15), (.156, .24), (.128, .33), (.082, .385), (.074, .405), (.094, .430)]; low = [(.075, 0), (.125, .05), (.150, .12), (.142, .20), (.100, .255), (.096, .275), (.112, .292)]
    def jar(c, pr, i, lid=None, q=1.):
        c = np.asarray(c, float); pr = [(a*q, b*q) for a, b in pr]; h, r = pr[-1][1], pr[-1][0]; k.pot(c, pr, A[i % 4], 10, band=(h*.52, h*.62, A[(i+3) % 4]) if i % 2 == 0 else None, inside=lid is None); k.solid(c[0]-.13*q, c[0]+.13*q, c[1]-.13*q, c[1]+.13*q, c[2], c[2]+h)
        if lid == 'cloth': k.turned(c+Z*(h-.012), Z, [(-.050, r*.98, .8), (-.030, r*.93, .8), (-.012, r*1.0), (.012, r*1.03), (.022, r*.7), (.026, .003)], 'cloth', 10, k.dye[i % 5], (False, False), grain=False); k.ring(c+Z*(h-.040), r*.95, .006, 'rope', 11)
        elif lid == 'wood': k.turned(c+Z*(h-.004), Z, [(0, r*1.02, .7), (.004, r*1.06), (.020, r*1.06)], 'end', 10, 1., (False, True), grain=False); k.rail((c[0]-r*.7, c[1], c[2]+h+.024), (c[0]+r*.7, c[1], c[2]+h+.024), .020)
    jar((-.32, -.215, 0), big, 0, 'cloth'); jar((.02, -.215, 0), big, 1, 'wood'); jar((.335, -.215, 0), low, 2)
    z = .455; k.board(-.47, .165, -.33, -.075, z-.026, z-.004) if not k.arg else k.slab(-.47, .165, -.33, -.075, z-.024, z-.004, 'cane', 'beam0')
    jar((-.30, -.205, z-.004), low, 3, 'cloth'); jar((.03, -.205, z-.004), low, 0, None, .92)
    p = np.array((.335, -.215, .292)); k.turned(p-Z*.006, Z, [(0, .060), (.010, .110), (.040, .140), (.046, .134, .8), (.020, .09, .6), (.012, .003, .5)], 'clay', 10, A[1], (True, False), grain=False)
    for x in (-.32, .02, .335): k.ring((x, -.215, .014), .100, .014, 'rope', 9)


@shape('stack of crates', 'CrateStack', 'store', (.96, .40, .84), tried='held crates are Nordic, 0.9 to 1.2 across', rooms='beside a shop\'s or a store\'s door, a quay, an arcade', stand=False)
def _(k):
    crate(k, -.225, -.195, 0, .50, .38, .40); crate(k, .260, -.190, 0, .42, .36, .30); crate(k, -.200, -.185, .402, .44, .34, .30); k.solid(-.47, .03, -.39, -.01, 0, .70); k.solid(.05, .47, -.37, -.01, 0, .30)
    k.basket((.26, -.19, .302), .110, .150, .17, .95, 12, 1., 'cane')      # kindling stood in a basket
    for i in range(13): a = i*2.4; q = .085*math.sqrt((i+.5)/13); o = np.array((math.cos(a), math.sin(a), 0)); b = np.array((.26, -.19, .32))+o*q; k.round([b, b+o*(.02+.05*q/.085)+Z*(.17+.12*chance(i, 3))], [.013, .010+.004*chance(i, 4)], ('beam1', 'beam0')[i % 2], 5, .85+.3*chance(i, 5), (False, True))
    # two cords made fast: up the front of both cases, over the lid and down behind, each tied off in front with its ends hanging
    for x, dx in ((-.055, -.006), (-.350, .008)):
        F = [(x+dx, -.392, .010), (x+dx*.5, -.394, .20), (x, -.392, .392), (x, -.362, .420), (x, -.362, .690), (x, -.350, .7075), (x-dx, -.185, .7085), (x-dx, -.020, .7075), (x-dx, -.008, .690), (x-dx, -.008, .02)]; k.rope(F, .0072, 1., 5, False)
        p = np.array((x, -.366, .560)); k.tie(p, Z, .020, .020, 3, .0062); [k.rope([p+(s*.006, -.008, 0), p+(s*.022, -.014, -.030), p+(s*(.018+.01*s), -.012, -.085-.02*s)], .0062, 1., 4) for s in (-1, 1)]


@shape('short street bench', 'StreetBench', 'seat', (1.00, .40, .50), tried='held benches are 1.6 m and more; Gideon\'s is stone', rooms='beside a house door, under an awning, a quay, a yard', front='-y', stand=False, sit=dict(z=.45, at=[[-.25, -.22], [.25, -.22]], faces='-y'))
def _(k):
    S = .45; W = .98
    if k.arg:                                             # a split log on two root feet
        ring = [(-.385, S-.012), (-.375, S), (-.030, S), (-.020, S-.012), (-.050, S-.075), (-.14, S-.118), (-.27, S-.118), (-.355, S-.075)]; k.plate(ring, -W/2, W/2, 'beam1')
        for s in (-1, 1):
            for y in (-.335, -.070): k.round([(s*.41, y+(.02 if y > -.2 else -.02), 0), (s*.375, y, .16), (s*.33, y*.8-.04, S-.095)], [.034, .028, .026], 'beam1', 7)
            k.round([(s*.375, -.34, .15), (s*.37, -.065, .17)], .017, 'beam0', 6); k.tie((s*.372, -.335, .155), Z, .062, .062, 3, .006); k.tie((s*.372, -.072, .165), Z, .062, .062, 3, .006)
        k.slab(-.30, .30, -.33, -.06, S-.002, S+.010, 'mat', 'braid')
    else:
        n = 2; k.deck(-W/2, W/2, -.385, -.020, S, .038, keep=False, bear=False)
        for s in (-1, 1):
            if k.imp: k.plate([(-.36, 0), (-.275, 0), (-.245, .060), (-.200, .085), (-.155, .060), (-.125, 0), (-.045, 0), (-.050, .20), (-.035, S-.036), (-.370, S-.036), (-.355, .20)], s*.38-.018, s*.38+.018)
            elif k.dun:
                for y, f in ((-.345, (0, -1)), (-.060, None)): k.upright(s*.39, y, 0, S-.036, .046, f, head=False)
                k.rail((s*.39, -.345, S-.075), (s*.39, -.06, S-.075), .030, .055, ends=(False, False)); k.rail((s*.39, -.345, .16), (s*.39, -.06, .16), .028, ends=(False, False))
            else: crate(k, s*.33, -.205, 0, .30, .32, S-.036)
        if not k.poo: k.rail((-.40, -.20, .17), (.40, -.20, .17), .030, .055, ends=(False, False)); k.board(-.40, .40, -.352, -.332, S-.092, S-.034, ends=(False, False))
        [k.pin((s*.418, -.20, .17), (s, 0, 0), .012) for s in (-1, 1)] if k.imp else None
    k.solid(-W/2, W/2, -.385, -.02, 0, S)


@shape('drying line between posts', 'DryingLine', 'store', (1.80, .40, 1.92), tried='no line, post or washing is held', rooms='along a house wall, a yard, a quay, a dyer\'s', stand=False)
def _(k):
    H = 1.88; y = -.20; X = .84
    for s in (-1, 1):
        x = s*X
        if k.arg: k.round([(x, y, 0), (x+s*.015, y+.01, .8), (x, y, 1.62), (x-s*.012, y-.05, 1.78), (x-s*.02, y-.09, H)], [.036, .031, .026, .018, .012], 'beam1', 8); k.round([(x, y, 1.60), (x+s*.03, y+.05, 1.73), (x+s*.035, y+.075, 1.82)], [.018, .014, .010], 'beam1', 6)
        elif k.poo: k.round([(x, y, 0), (x+s*.02, y, H-.06)], [.030, .024], 'beam1', 7); k.round([(x-.10*s, y, H-.16), (x+.02*s, y+.0, H-.13)], .012, 'beam0', 5)
        else: k.upright(x, y, 0, H-.03, .058); k.turned((x, y, H-.032), Z, [(0, .030), (.008, .042), (.022, .040), (.030, .024), (.050, .004)] if k.dun else [(0, .042), (.018, .044), (.030, .020), (.036, .004)], 'strap' if k.dun else 'beam0', 8, cap=(False, False), grain=None if not k.dun else False)
        # each stands in its own foot
        for q in (-1, 1): k.round([(x, y+q*.012, .30), (x, y+q*.175, .018)], .016, 'beam0', 6) if k.arg or k.poo else k.bar((x, y+q*.012, .30), (x, y+q*.170, .030), .030, .036)
        k.rail((x, y-.185, .018), (x, y+.185, .018), .045, .036); k.solid(x-.03, x+.03, y-.03, y+.03, 0, H)
        if k.arg or k.poo: k.tie((x, y, .30), Z, .074, .074, 4, .007)
        else: k.joint((x, y-.03, .32), (0, -1, 0), Z, .05)
    for (z, d, items) in ((1.70, y-.0, ((-.66, -.26, .74, 0), (-.14, .16, .46, 3), (.28, .66, .62, 1))),):
        dip = lambda x: z-.07*(1-(x/X)**2); k.rope([(x, d, dip(x)) for x in np.linspace(-X, X, 11)], .0065, 1., 5)
        for s in (-1, 1): k.tie((s*X, d, z), Z, .072, .072, 3, .0065)
        for i, (a, b, h, c) in enumerate(items):
            washing(k, ('sheet', 'towel', 'tunic')[(i*(1 if ord(k.make[0]) % 2 else 2)+ord(k.make[0]) % 3) % 3], a, b, d, dip, h, k.dye[(c+ord(k.make[0])) % 5], i+2)


@shape('rope and net on a post', 'PierPost', 'store', (.56, .40, 1.18), tried='the held mooring post is bare; a held net lies in the water', rooms='a pier, a quay, a boat yard, a fisher\'s door', stand=False)
def _(k):
    y = -.165; H = 1.14; X = -.02
    wet = [(0, .098, (.30, .34, .26)), (.05, .093, (.34, .38, .29)), (.17, .090, (.50, .52, .42)), (.24, .089, (.86, .86, .80))]      # its foot stands wet: dark, and green at the line
    if k.imp or k.dun: k.turned((X, y, 0), Z, [*wet, (.60, .086), (H-.062, .084)], 'beam0', 12, 1., (False, False)); k.turned((X, y, H-.062), Z, [(0, .080), (.004, .098), (.030, .098), (.062, .050), (.066, .004)], 'strap' if k.dun else 'beam0', 12, cap=(False, False), grain=None if k.imp else False)
    else: k.turned((X, y, 0), (.004, .003, 1), [*wet, (.55, .083), (H, .074)], 'beam1', 10, 1., (False, True))
    for i in range(9): a = i*2.4; r = .094; o = np.array((math.cos(a), math.sin(a), 0)); b = np.array((X, y, .08+.12*chance(i, 3)))+o*r; k.ribbon([b, b+o*.010-Z*.045, b+o*.006-Z*.085], [.016, .014, .004], o, 'bark', (.42, .56, .30))      # weed
    k.solid(X-.09, X+.09, y-.09, y+.09, 0, H)
    [k.round([(X, y, .83), (X+s*.12, y-.012, .885), (X+s*.215, y-.095, .975)], [.026, .023, .017], 'beam0' if s > 0 else 'beam1', 7) for s in (-1, 1)]; k.wind((X, y, .735), .084, 3, .0125, 1.); k.wind((X, y, .835), .086, 2, .0080, .9, tail=False)      # a turned hitch, and the lashing that holds the two arms
    F = k.net((X-.200, y-.104, .955), (X+.200, y-.104, .955), .64, 8, 7, .0032, k.pick(.95, .9, (.8, .62, .5), 1.), gather=.62, sag=.085); k.rope([(p[0], p[1]-.002, p[2]+.004) for p in F], .0050, .9, 4)
    for p in F[1::2]: k.turned((p[0], p[1]-.006, p[2]-.030), Z, [(0, .004), (.010, .017), (.026, .015), (.036, .004)], 'clay' if not k.dun else 'strap', 7, .9, (False, False), grain=False)
    for i, x in enumerate((-.13, .02, .15)): k.turned((X+x, y-.126-.004*i, .79-.05*(i % 2)), (1, 0, .15), [(-.030, .006), (-.020, .024), (.020, .024), (.030, .006)], 'bark', 7, (.90, .74, .50), (False, False), grain=False)
    # a coil on the ground at its foot, its end made fast to the post
    for i in range(3): k.ring((X+.16, -.205, .015+.027*i), .118-.004*i, .0145, 'rope', 13, 1., .95)
    k.rope([(X+.16+.115, -.21, .068), (X+.19, -.31, .085), (X+.05, -.300, .30), (X+.070, y-.112, .58), (X+.035, y-.106, .69), (X-.03, y-.100, .775), (X-.055, y-.074, .765)], .0125, 1., 6)


def fence(k, W, last=False):
    H = 1.10; y = -.06
    if last: k.upright(0, y, 0, H+.05, .062); k.tie((0, y, .92), Z, .078, .078, 4, .007) if k.arg or k.poo else k.turned((0, y, H+.048), Z, [(0, .034), (.014, .045), (.030, .030), (.036, .004)], 'strap' if k.dun else 'beam0', 8, cap=(False, False), grain=None if k.imp else False); return
    k.upright(-W/2+.0, y, 0, H+.05, .062); k.tie((-W/2, y, .92), Z, .078, .078, 4, .007) if k.arg or k.poo else k.turned((-W/2, y, H+.048), Z, [(0, .034), (.014, .045), (.030, .030), (.036, .004)], 'strap' if k.dun else 'beam0', 8, cap=(False, False), grain=None if k.imp else False)
    for z in (.24, .92): k.rail((-W/2, y+.022, z), (W/2, y+.022, z), .034, ends=(False, False))
    q_ = k.no; n = 26; x0, x1 = -W/2+.038, W/2-.022; X = np.linspace(x0, x1, n+1); C = [(X[i]+X[i+1])/2+.010*(chance(i, 7, q_)-.5) for i in range(n)]; broken = (6, 17, 12, 21)[q_]; missing = (4, 14) if k.poo else (9,) if k.imp else ()
    for i, c in enumerate(C):                             # reeds set side by side: no two of a thickness, joints at their own heights, hollow where they were cut, one broken, a gap where one fell out
        r = (x1-x0)/n/2*(.86+.42*chance(i, 8, q_)); h = H-.17+.19*chance(i, 5, q_)-.17*(chance(i, 11, q_) > .86); lean = .045*(chance(i, 9, q_)-.5); node = .34+.38*chance(i, 3, q_); t = .84+.32*chance(i, 2, q_); up = .004+.045*chance(i, 4, q_)**2
        if i in missing: continue
        if i == broken: h = (.70, .50, .80, .36)[q_]
        cut = [(h, r*.90, 1.05), (h+.001, r*.62, .55), (h-.030, r*.5, .10)] if i != broken else [(h, r*.8)]
        k.turned((c, y-.010, up), (lean, 0, 1), [(0, r*.95, .30), (.13, r, .84), (node-.012, r*.94, .98), (node, r*1.18, .70), *cut], 'reed', 5, (t, t, t*.94), (False, True), 1., grain=True, capcol=.10)
        if i == broken:                                   # it hangs by a strip of its own skin, or has gone and left a splintered stump
            p = np.array((c+lean*h, y-.012, h)); s_ = 1 if q_ % 2 else -1; [k.round([p-Z*.015+(.6*r*g, 0, 0), p+(.7*r*g, -.004, .025+.030*chance(g+3, q_))], [.0036, .0008], 'reed', 3, 1.1, (False, False)) for g in (-1, 0, 1)]
            if q_ != 3: l = (.27, .20, .33)[q_]; k.round([p-Z*.02, p+(s_*.010, -.030, .012), p+(s_*(.05+.02*q_), -.046, -.3*l), p+(s_*(.10+.03*q_), -.048, -l)], [r*.7, r*.8, r*.9, r*.85], 'reed', 6, .98, capcol=.15)
        if i % 4 == q_ % 4: a = 1 if chance(i, 12, q_) > .5 else -1; k.round([(c+a*.012, y-.030, 0), (c+a*.022, y-.040, .05+.09*chance(i, 13, q_))], [r*.7, r*.6], 'reed', 5, .55, (False, True), capcol=.15)       # rotted stubs at its foot
    for g, z in enumerate((.24, .92)):                    # a split cane laid over them at each rail; cord goes over the cane, down between the reeds and round the rail behind, crossed at every third or fourth reed
        ly = y-.044; k.round([(-W/2+.01, ly, z), (-W*.18, ly-.003, z+.006), (W*.2, ly-.002, z-.004), (W/2-.005, ly, z+.002)], [.012, .011, .011, .010], 'cane', 6, .95, (False, False))
        for i in range(1+(g+q_) % 2, n-1, 5):
            if i in missing: continue
            x = C[i]
            for e in (-1, 1): k.round([(x-e*.020, y+.006, z-.030), (x-e*.014, ly-.004, z-.017), (x, ly-.0155-.002*e, z), (x+e*.014, ly-.004, z+.017), (x+e*.020, y+.006, z+.030)], .0044, 'rope', 4, 1., (False, False))
            k.wind((x, y+.022, z), .022, 1, .0044, .9, (1, 0, 0), seg=6, tail=False)
            if chance(i, g, q_) > .5: k.round([(x+.002, ly-.017, z), (x+.010, ly-.018, z-.020), (x+.012, ly-.010, z-.050-.03*chance(i, g, 4))], [.0042, .0040, .0034], 'rope', 4, .95)
        k.wind((-W/2, y, z+.004), .034, 2, .0062, 1., seg=8)
    k.solid(-W/2, W/2, y-.05, y+.05, 0, H)


@shape('short reed fence', 'ReedFence', 'fixed', (1.06, .16, 1.22), tried='held fences are 3 m and more, of Nordic boards or stone', rooms='along a house wall to screen a bin, a privy or a garden bed; a yard; a jetty', wall=False, stand=False, note='it repeats at 1.00 along x and has one post, at its left: close a run with the end of reed fence at its right')
def _(k): fence(k, 1.0)


@shape('end of reed fence', 'ReedFenceEnd', 'fixed', (.10, .12, 1.22), tried='it goes with the short reed fence', rooms='at the right end of every run of reed fence', wall=False, stand=False, note='its middle line stands on the last joint')
def _(k): fence(k, 1.0, True)


@shape('handcart on its legs', 'Handcart', 'store', (1.56, .40, .80), tried='held carts are 3 m and drawn by a horse; the held wheelbarrow is a Nordic one 0.8 wide', rooms='against a wall of a street, a market, a yard, a quay: it stands lengthwise, clear of the walk', stand=False)
def _(k):
    y0, y1 = -.365, -.075; R = .255; wx = .30; bed = .46; yc = (y0+y1)/2
    for y in (y0+.02, y1-.02): k.rail((-.76, y, bed-.022+.04), (.62, y, bed-.022), .036, .040); k.round([(-.77, y, bed+.020), (-.62, y, bed+.013)], .0245, 'bark' if k.arg else 'rope' if k.poo else 'strap', 7)
    k.deck(-.44, .60, y0+.010, y1-.010, bed+.016, .018, ('for sale', 'stores'), 'baskets, sacks, a held cask on its end', ends=(True, True), bear=False)
    for x in (-.42, .58):
        for y in (y0+.02, y1-.02): k.upright(x, y, bed, bed+.24, .032)
    for y in (y0+.012, y1-.012):
        for z in ((bed+.11), (bed+.21)): k.rail((-.44, y, z), (.60, y, z), .022, .038) if not (k.arg and z < bed+.15) else k.round([(-.44, y, z), (.60, y, z)], .012, 'cane', 5)
        if k.arg: k.sheet((-.42, y, bed+.02), (.58, y, bed+.02), (.58, y, bed+.20), (-.42, y, bed+.20), 'mat') if y < -.2 else k.sheet((.58, y, bed+.02), (-.42, y, bed+.02), (-.42, y, bed+.20), (.58, y, bed+.20), 'mat')
        if k.arg: k.sheet((.58, y+.004, bed+.02), (-.42, y+.004, bed+.02), (-.42, y+.004, bed+.20), (.58, y+.004, bed+.20), 'mat', .7) if y < -.2 else k.sheet((-.42, y-.004, bed+.02), (.58, y-.004, bed+.02), (.58, y-.004, bed+.20), (-.42, y-.004, bed+.20), 'mat', .8)
    for z in (bed+.11, bed+.21): k.rail((.594, y0+.02, z), (.594, y1-.02, z), .020, .036, ends=(False, False))
    # wheels: a ring of felloes, spokes, a hub; the poor cart's are sawn from planks
    for s, y in ((-1, y0-.006), (1, y1+.024)):
        c = np.array((wx, y, R)); n = 14
        if k.poo or k.arg:
            k.turned(c-(0, .016, 0), (0, 1, 0), [(0, R*.97, .9), (.004, R), (.028, R), (.032, R*.97, .9)], 'beam1', n, 1., (False, False), grain=True)
            for q in (-1, 1): k.patch([c+(math.cos(t)*R*.97, q*.016, math.sin(t)*R*.97) for t in np.linspace(0, math.tau, n+1)[:-1]], (0, q, 0), 'board1' if k.poo else 'board0', 1.); [k.board(wx-.17, wx+.17, y+q*.016-(.014 if q < 0 else 0), y+q*.016+(0 if q < 0 else .014), R+h-.022, R+h+.022) for h in (-.10, .10)]
        else:
            A = np.linspace(0, math.tau, n+1); P = [(R*.80, -.017), (R, -.017), (R, .017), (R*.80, .017), (R*.80, -.017)]; S = k.S
            G = np.array([[c+(math.cos(a)*r, h, math.sin(a)*r) for a in A] for r, h in P]); U = np.array([[(a*R/S.metres*1., S.v('beam0', j/4)) for a in A] for j in range(5)]); k.m.grid(S.mat, G, U, 1., False, flip=True)
            k.turned(c-(0, .013, 0), (0, 1, 0), [(0, R+.0005), (0, R+.005), (.026, R+.005), (.026, R+.0005)], 'strap', n, 1., (False, False), grain=False)
            for i in range(7): a = i*math.tau/7+.2; k.round([c+(math.cos(a)*.03, 0, math.sin(a)*.03), c+(math.cos(a)*R*.82, 0, math.sin(a)*R*.82)], [.015, .011], 'beam0', 5, caps=(False, False))
        k.turned(c-(0, .034, 0), (0, 1, 0), [(0, .024), (.006, .036), (.062, .036), (.068, .024)], 'beam0', 8, .9)
    k.rail((wx, y0, R), (wx, y1, R), .040, ends=(False, False)); [k.bar((wx, y, R), (wx, y, bed-.03), .050, .030, ends=(False, False)) for y in (y0+.04, y1-.04)]
    for y in (y0+.02, y1-.02): k.upright(-.36, y, 0, bed, .038, head=False)     # it stands on two legs, braced
    k.rail((-.36, y0+.02, .14), (-.36, y1-.02, .14), .028, ends=(False, False)); k.round([(-.36, yc, .15), (.10, yc, bed-.02)], .013, 'beam0', 5) if k.arg or k.poo else k.bar((-.36, yc, .15), (.10, yc, bed-.02), .026, .026)
    k.solid(-.44, .60, y0, y1, 0, bed+.22)
    k.hang((.16, y0-.008, bed+.232), (.46, y0-.008, bed+.232), .15, 'cloth', k.dye[0], 2, .007, rows=2)


@shape('back shelves of a stall', 'StallBack', 'shelf', (1.12, .40, 1.72), tried='no shelf for a stall is held; the stalls of the Blackwood walk have a sale ledge and nothing behind it', rooms='behind a market stall, under an arcade, at a shop front', note='two stand behind one 2.27 m sale ledge')
def _(k):
    W, D, H = 1.10, .38, 1.66; x = W/2-.028; Zs = (.16, .56, .94, 1.28); dep = (.36, .34, .29, .24)
    for s in (-1, 1):
        k.upright(s*x, -.030, 0, H, .050); k.upright(s*x, -D+.028, 0, .56, .048, (0, -1), head=False)
        if k.arg or k.poo: k.round([(s*x, -D+.034, .54), (s*x, -.300, .94), (s*x, -.055, 1.52)], .017, 'beam1', 7)
        else: k.bar((s*x, -D+.030, .54), (s*x, -.050, 1.50), .036, .042)
        for z in (.16, .52): k.rail((s*x, -D+.03, z-.028), (s*x, -.03, z-.028), .030, ends=(False, False)); k.joint((s*x, -D+.03, z-.028), (0, -1, 0), Z, .050)
    for i, (z, d) in enumerate(zip(Zs, dep)):
        inn = .0 if i in (1,) else .052; k.deck(-W/2+inn, W/2-inn, -d, -.012, z, .022, ('for sale', 'stores') if i else ('stores',), ('casks, sacks and jars', 'baskets and bowls', 'jars and bottles', 'small things')[i], bear=False, ends=(i == 1, i == 1))
        if i: k.rail((-W/2+.05, -.028, z-.026), (W/2-.05, -.028, z-.026), .026, ends=(False, False)); k.round([(-W/2+inn, -d+.014, z+.030), (W/2-inn, -d+.014, z+.030)], .008, 'cane' if k.arg else 'rope' if k.poo else 'beam0', 5); [k.board(q-.007, q+.007, -d+.006, -d+.020, z, z+.034) for q in (-.24, .24)]
    k.rail((-W/2, -.030, H-.045), (W/2, -.030, H-.045), .034)
    k.sheet((-x, -.010, .56), (x, -.010, .56), (x, -.010, 1.28), (-x, -.010, 1.28), k.pick('mat', 'board0', 'paint', 'board1'), .85); k.sheet((x, -.005, .56), (-x, -.005, .56), (-x, -.005, 1.28), (x, -.005, 1.28), k.pick('cane', 'board0', 'board0', 'board1'), .8)
    k.hang((-.50, -.050, H-.030), (.50, -.050, H-.030), .20, 'cloth', k.dye[0], 7, .014, rows=3, over=.0) ; k.rope([(-.52, -.056, H-.030), (0, -.060, H-.036), (.52, -.056, H-.030)], .0065)
    if k.arg: shells(k, -x, -D-.0, .50, 3); shells(k, x, -D-.0, .50, 3)
