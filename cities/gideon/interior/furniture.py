"""Gideon's own furniture: what sets a room's trade at a glance and nobody holds. Fixed things only; whatever a player takes is the game's own.

Three hands. The town's joiners: brown oak, framed and raised panels, round arches, turned posts, bronze knobs. The offices and the ships: the same joints in
darkened oak, iron straps, rope through ring bolts. The workshops: heavy legs, wedged tenons, stone and staves. Each piece is one function in its own frame:
metres, the floor (or, hung, its lowest point) at 0, its front to -y.

    python cities/gideon/interior/furniture.py                writes kits/core/furnish/made/gideon.json, the words a room's rows use
    python cities/gideon/interior/furniture.py --show OUT.jpg [word ...]      draws them
    python cities/gideon/interior/furniture.py --export DIR [word ...]   writes the models and their sheets for the taking-in (needs the kit's nif writer)
"""
import hashlib, json, math, sys
from pathlib import Path
import numpy as np
import joinery as J
from joinery import (BALUSTER, BRONZE, IRON, OAK, ROPE, ROOT, TAR, Mesh, arched, bar, boards, craft, flat, knob, panelled, peg, post, raised, side, strap, wd, weave, wool)

OUT = ROOT / 'kits/core/furnish/made/gideon.json'
PIECES = {}
STAND, REACH = .36, .2


def piece(name, like, kind, suits, tried, tops=(), front='-y', **more):
    """like: the held piece whose place it takes. tops: (height, half width, half depth, middle y, head room)."""
    def keep(f):
        PIECES[name] = dict(make=f, like=like, kind=kind, suits=suits, tried=tried, tops=tops, front=front, more=more)
        return f
    return keep


# ---------------------------------------------------------------- shops and stores
def carcass(m, w, d, h, S=OAK, top=.038, over=.03, foot=.09):
    """Four posts and the top they carry, its front edge worn round. Returns the inside of the posts."""
    x, y = w / 2 - over - .03, d / 2 - over - .03
    for i in (-1, 1):
        for j in (-1, 1):
            wd(m, i * x - .03, i * x + .03, j * y - .03, j * y + .03, 0, h - top, S)
    boards(m, -w / 2, w / 2, -d / 2, d / 2, h - top, h, 3, S)
    wd(m, -w / 2 + .012, w / 2 - .012, -d / 2 + .012, -d / 2 + .034, h - top - .022, h - top, S, .9)
    return x, y


def ends(m, x, y, z0, z1, S=OAK, k=1):
    """The two framed ends of a carcass, each with a raised panel."""
    for s in (-1, 1):
        q = Mesh()
        panelled(q, -y + .028, y - .028, z0, z1, -(x + .026), k, S, t=.024, rail=.07, stile=.055)
        a = s * math.pi / 2
        m.add(q, yaw=a)


@piece('bakery counter', 'small low shelf', 'shelf', 'a baker who sells from the front room', 'small low shelf (open front, nothing to show the wares on), counter (too long)',
       tops=((.86, .58, .20, -.14, None), (1.06, .56, .10, .20, None)))
def _(m):
    x, y = carcass(m, 1.26, .74, .86)
    panelled(m, -x + .03, x - .03, .07, .80, -y - .026, 3, arch=True)
    ends(m, x, y, .07, .80)
    boards(m, -x + .03, x - .03, y - .004, y + .016, .07, .80, 5, along='z')
    for i in (-1, 1):                                                                       # a slatted step at the back, for what is still warm
        side(m, [(.08, .86), (.36, .86), (.36, 1.20), (.32, 1.20), (.30, 1.10), (.10, 1.02), (.08, 1.0)], i * .585 - .011, i * .585 + .011)
    for q in np.linspace(.115, .30, 5):
        wd(m, -.575, .575, q - .015, q + .015, 1.035 + (q - .115) * .1, 1.052 + (q - .115) * .1)
    wd(m, -.575, .575, .335, .352, 1.08, 1.18)


@piece('cloth counter', 'small low shelf', 'shelf', 'a clothier or a weaver; folded lengths lie in the bays', 'small low shelf (no bays), cloth rack (no top to cut on)',
       tops=((.89, .57, .30, 0, None), (.10, .54, .26, .02, .34), (.50, .54, .26, .02, .30)))
def _(m):
    x, y = carcass(m, 1.26, .74, .89)
    ends(m, x, y, .06, .84)
    boards(m, -x + .03, x - .03, y - .004, y + .016, .06, .84, 5, along='z')
    for z in (.08, .48):
        boards(m, -x + .03, x - .03, -y + .01, y - .004, z, z + .022, 2)
        wd(m, -x + .03, x - .03, -y - .01, -y + .012, z - .025, z + .022)
    for q in (-.18, .18):
        for a, b in ((.102, .48), (.502, .84)):
            wd(m, q - .011, q + .011, -y + .01, y - .01, a, b)
    flat(m, arched(-x + .03, x - .03, .79, .85, .035), -y - .012, -y + .012)
    strap(m, (-.50, -.33, .8895), (.50, -.33, .8895), .022, .004, BRONZE)                 # the cloth yard let into the edge, notched at each quarter
    for q in np.linspace(-.5, .5, 5):
        wd(m, q - .004, q + .004, -.348, -.312, .889, .8965, OAK, .4)


@piece('panelled counter', 'counter', 'table', 'a shop or an inn; the keeper stands on the open side', 'counter (plain boards on both sides, the same in every shop)',
       tops=((.95, .92, .32, 0, None), (.40, .80, .22, -.04, .46)))
def _(m):
    x, y = carcass(m, 1.92, .74, .95, TAR)
    panelled(m, -x + .03, x - .03, .07, .89, y + .026, 4, TAR, n=1)
    boards(m, -x + .03, x - .03, y - .008, y + .003, .05, .90, 7, TAR, along='z')
    ends(m, x, y, .045, .89, TAR)
    wd(m, -.95, .95, y + .02, y + .045, 0, .07, TAR, .85)
    boards(m, -x + .03, x - .03, -y + .02, y - .002, .375, .40, 2, TAR)
    boards(m, -x + .03, x - .03, -y + .02, y - .002, .05, .072, 2, TAR)
    wd(m, -.03, .03, -y, -y + .05, .07, .91, TAR)
    flat(m, arched(-x + .03, -.03, .85, .91, .035), -y, -y + .022, TAR)
    flat(m, arched(.03, x - .03, .85, .91, .035), -y, -y + .022, TAR)
    strap(m, (-.955, .06, .935), (-.955, .34, .935), .03, .005, IRON, (-1, 0, 0))
    strap(m, (.955, .34, .935), (.955, .06, .935), .03, .005, IRON, (1, 0, 0))


@piece('drawer cabinet', 'small low shelf', 'shelf', 'an apothecary, a spice or a relic dealer', 'chest of drawers (three great drawers), cupboard (doors)',
       tops=((.82, .58, .13, -.17, None), (1.86, .56, .17, .10, None)))
def _(m):
    x, y = carcass(m, 1.26, .72, .82)
    panelled(m, -x + .03, x - .03, .07, .77, -y - .026, 2)
    ends(m, x, y, .07, .77)
    boards(m, -.58, .58, .312, .332, .80, 1.84, 5, along='z')
    for i in (-1, 1):
        wd(m, i * .59 - .012, i * .59 + .012, -.05, .335, .82, 1.82)
    boards(m, -.62, .62, -.085, .345, 1.82, 1.85, 2)
    wd(m, -.605, .605, -.07, -.05, 1.795, 1.82, OAK, .85)
    n, k, z0 = 6, 5, .835
    w, h = 1.156 / n, .955 / k
    for c in range(k + 1):
        wd(m, -.578, .578, -.05, .20, z0 + c * h - .006, z0 + c * h + .006, ends=(False, False))
    for r in range(n - 1):
        q = -.578 + (r + 1) * w
        wd(m, q - .006, q + .006, -.046, .20, z0, z0 + k * h, ends=(False, False), arris=0)
    for r in range(n):                                                                      # sixty hands a day: the drawers stand a finger's breadth in or out
        for c in range(k):
            a, b, y0 = -.578 + r * w + .008, z0 + c * h + .008, -.050 - .010 * abs(math.sin(r * 5.1 + c * 3.7)) - (.045 if (r, c) in ((1, 3), (4, 1)) else 0)
            wd(m, a, a + w - .016, y0, y0 + .10, b, b + h - .016, arris=.006, col=.92 + .1 * math.sin(r * 9 + c * 4), beam=False)
            knob(m, a + w / 2 - .008, y0, b + h / 2 - .008, .0145)


@piece('grain bins', 'dresser', 'shelf', 'meal, seed, spice or salt sold by the scoop', 'low shelf, store barrel (what is in it cannot be seen from the front)', tops=((.90, .78, .09, .19, None),))
def _(m):
    w, y0, y1, k = 1.72, -.31, .31, 4
    prof = [(y0, .08), (y1, .08), (y1, .88), (.08, .88), (y0, .56)]
    for i in range(k + 1):
        q = -w / 2 + i * w / k
        side(m, prof, q - .013, q + .013)
        side(m, [(y0 + .02, 0), (y0 + .10, 0), (y0 + .10, .085), (y0 + .02, .085)], q - .02, q + .02)
        side(m, [(y1 - .10, 0), (y1 - .02, 0), (y1 - .02, .085), (y1 - .10, .085)], q - .02, q + .02)
    boards(m, -w / 2, w / 2, y1 - .004, y1 + .016, .08, .88, 6, along='z')
    boards(m, -w / 2 - .02, w / 2 + .02, .06, y1 + .02, .88, .905, 1)
    s = np.array([0, .39, .32]) / math.hypot(.39, .32)
    for i in range(k):
        a, b = -w / 2 + i * w / k + .013, -w / 2 + (i + 1) * w / k - .013
        wd(m, a, b, y0 - .001, y0 + .021, .08, .555, beam=False)
        wd(m, a + .03, b - .03, y0 - .010, y0 + .002, .13, .50, beam=False, col=.95)
        c = (a + b) / 2                                                                   # a sloped lid on two straps, a turned grip at its lip
        n = np.cross((1, 0, 0), s)
        p = np.array([c, y0, .56]) + n * .011
        craft.member(m, p - s * .025, p + s * .475, b - a - .006, .022, OAK, f'board{i}', up=n, seed=i, col=.9 + .03 * i)
        for q in (-.12, .12):
            strap(m, p + n * .011 + s * .47 + [q, 0, 0], p + n * .011 + s * .17 + [q, 0, 0], .028, .005, IRON, n)
        J.turned(m, p + n * .008 + s * .035 - [.05, 0, 0] + n * .02, (1, 0, 0), [(0, .001), (.002, .010), (.03, .014), (.07, .014), (.098, .010), (.10, .001)], OAK, 'beam0', 6)
        for q in (-.045, .045):
            craft.pin(m, p + s * .035 + [q, 0, 0], p + s * .035 + [q, 0, 0] + n * .03, .006, OAK, 'beam0', 5, (False, True))


@piece('cooling rack', 'mid shelf', 'shelf', 'a bakehouse or a smokehouse: air goes through every shelf', 'mid shelf, open shelf (solid boards hold the damp)',
       tops=tuple((z + .022, .56, .19, 0, .34) for z in (.16, .52, .88, 1.24)) + ((1.622, .56, .19, 0, None),))
def _(m):
    for i in (-1, 1):
        for j in (-1, 1):
            wd(m, i * .62 - .028, i * .62 + .028, j * .21 - .022, j * .21 + .022, 0, 1.78 + .03 * (j > 0))
        for z in (.13, .49, .85, 1.21, 1.59):
            wd(m, i * .62 - .012, i * .62 + .012, -.23, .23, z - .022, z + .022)
            for j in (-1, 1):
                peg(m, (i * .649, j * .21, z), (i, 0, 0), r=.010)
    for z in (.16, .52, .88, 1.24, 1.60):
        for k, q in enumerate(np.linspace(-.17, .17, 5)):
            wd(m, -.66, .66, q - .021, q + .021, z - .001 * (k % 2), z + .020 + .002 * math.sin(k * 3 + z * 9))
    bar(m, (-.62, .235, .30), (.62, .235, 1.50), .045, .014, up=(0, 1, 0))
    bar(m, (.62, .249, .30), (-.62, .249, 1.50), .045, .014, up=(0, 1, 0))


# ---------------------------------------------------------------- hung on a wall
@piece('crockery rack', 'wall shelf', 'hung', 'a kitchen that has plates enough to show', 'wall shelf (one board)', tops=((.115, .53, .07, .05, .30), (.455, .53, .07, .05, None)))
def _(m):
    ring = [(.11, .02), (.11, .82), (.02, .84), (-.02, .76), (-.03, .52), (-.10, .46), (-.10, .40), (-.04, .34), (-.05, .16), (-.12, .12), (-.12, .06), (-.02, .0)]
    for i in (-1, 1):
        side(m, ring, i * .575 - .013, i * .575 + .013)
    boards(m, -.565, .565, .092, .108, .02, .80, 6, along='z')
    for z, y in ((.09, -.10), (.43, -.085)):
        wd(m, -.565, .565, y, .10, z, z + .022, beam=False)
    for z, y in ((.20, -.07), (.545, -.045)):
        wd(m, -.565, .565, y - .008, y + .008, z - .014, z + .014)
    flat(m, arched(-.565, .565, .76, .84, .03), .07, .09)
    for q in (-.38, 0, .38):
        craft.pin(m, (q, .08, .045), (q, .05, .045), .009, IRON, 'worn', 6, (False, True))


@piece('letter rack', 'wall shelf', 'hung', 'a clerk, a courier, a copyist: a hole for each name', 'wall shelf (papers slide off it)', tops=((.585, .42, .10, .01, None),))
def _(m):
    x, k = .45, 5
    for z in (.03, .21, .39):
        wd(m, -x, x, -.11, .115, z - .009, z + .009, TAR, beam=False)
    boards(m, -.50, .50, -.135, .125, .56, .582, 1, TAR)
    boards(m, -x, x, .105, .12, .03, .56, 5, TAR, along='z')
    for i in range(k + 1):
        q = -x + i * 2 * x / k
        t = .011 if i in (0, k) else .006
        wd(m, q - t, q + t, -.11 + (.0 if i in (0, k) else .02), .115, .021, .56, TAR, arris=.002, beam=False)
    flat(m, [(-x, .02), (-x, -.03), (-x + .10, -.055), (x - .10, -.055), (x, -.03), (x, .02)], .09, .112, TAR)
    for i in range(k):
        a, b = -x + i * 2 * x / k, -x + (i + 1) * 2 * x / k
        strap(m, (a + .055, -.111, .565), (b - .055, -.111, .565), .016, .003, BRONZE, (0, -1, 0))


@piece('peg shelf', 'wall shelf', 'hung', 'by a door or a bed: a ledge over a row of turned pegs', 'wall shelf, cloak pegs (one or the other)', tops=((.262, .50, .09, .01, None),))
def _(m):
    flat(m, [(-.52, .04), (-.49, 0), (.49, 0), (.52, .04), (.52, .17), (-.52, .17)], .085, .108)
    boards(m, -.56, .56, -.105, .11, .235, .26, 1)
    for i in (-1, 1):
        side(m, [(.09, .10), (.09, .235), (-.09, .235), (-.07, .20), (.02, .18), (.055, .12)], i * .42 - .013, i * .42 + .013)
    for q in np.linspace(-.42, .42, 5):
        J.turned(m, (q, .088, .085), (0, -1, .22), [(0, .014), (.012, .010), (.06, .009), (.075, .017), (.09, .014), (.094, .001)], OAK, 'beam0', 6, cap=False)


@piece('price board', 'small hanging', 'hung', 'whoever sells over a counter', 'painting, small hanging (neither can be written on)')
def _(m):
    wd(m, -.27, .27, .010, .026, .05, .75, TAR, .42, .001, beam=False)
    for i in (-1, 1):
        wd(m, i * .285 - .022, i * .285 + .022, -.004, .030, .0, .80)
    for z in (.03, .74):
        wd(m, -.265, .265, -.006, .028, z, z + .046)
    r = np.random.default_rng(4)
    signs = [((0, 0, 0, 1), (0, 1, .8, .5), (.8, .5, 0, .45)), ((0, 0, .4, 1), (.4, 1, .8, 0), (.2, .4, .6, .4)), ((0, 0, 0, 1), (0, 0, .7, 0)), ((0, 0, 0, 1), (0, 1, .7, 0), (.7, 0, .7, 1)),
             ((.35, 0, .35, 1), (0, 1, .75, 1)), ((0, 1, .35, 0), (.35, 0, .7, 1)), ((0, 0, 0, 1), (0, 1, .6, 1), (0, .5, .5, .5), (0, 0, .6, 0))]

    def chalk(x, z, a, b, thick=.0045):
        a, b = np.array(a), np.array(b)
        n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a) * thick / 2
        q = [(x + h[0], .0088, z + h[1]) for h in (a - n, b - n, b + n, a + n)]
        m.quad('cloth', *q, [(.3, .1)] * 4, .92)
    chalk(-.23, .672, (0, 0), (.46, .004), .004)
    for k, word in enumerate((6, 4, 7, 5, 6)):                                            # a word, and its price in strokes
        z, x, h = .575 - k * .108, -.235, .046
        for n in range(word):
            for a in signs[int(r.integers(0, len(signs)))]:
                chalk(x, z + .003 * r.random(), (a[0] * .030, a[1] * h), (a[2] * .030, a[3] * h))
            x += .040
        for n in range(int(r.integers(2, 5))):
            chalk(.13 + n * .024, z, (0, 0), (.007, h * 1.05), .0055)
    craft.rope(m, [(-.2, .012, .78), (-.1, .02, .90), (0, .026, .96), (.1, .02, .90), (.2, .012, .78)], .006, ROPE, sides=5)
    craft.pin(m, (0, .03, .955), (0, .0, .955), .008, IRON, 'worn', 6, (False, True))


@piece('tally board', 'small hanging', 'hung', 'a store, a hold, a watch: a peg moved for each load', 'small hanging, wall map (nothing on them counts)')
def _(m):
    boards(m, -.36, .36, .012, .034, .04, .84, 3, TAR, along='z')
    for z in (.02, .82):
        wd(m, -.38, .38, -.004, .036, z, z + .05, TAR)
        for q in (-.24, .0, .24):
            craft.pin(m, (q, .03, z + .025), (q, -.004, z + .025), .006, IRON, 'worn', 5, (False, True))
    for k, count in enumerate((3, 6, 2, 8, 5, 7)):                                         # a row to a kind of load, moved along as it comes in
        z = .16 + k * .112
        wd(m, -.33, .33, .004, .013, z - .040, z - .034, TAR, .5, 0)
        wd(m, -.335, -.265, .002, .013, z - .022, z + .030, OAK, .95 - .06 * (k % 3), .002)
        for n, q in enumerate(np.linspace(-.215, .30, 10)):
            if n < count:
                bar(m, (q, .014, z), (q + .002, -.028, z + .008), .020, .020, OAK, 1.1, arris=.003)
            else:
                peg(m, (q, .0095, z), (0, -1, 0), TAR, .008)


def hanging(m, w, L, cell, rod=.05, tails=0, seed=1, at=0.):
    """A cloth on a turned rod between two hooks: it hangs from loops, sags between them and swings forward at its foot."""
    r = np.random.default_rng(seed)
    z = L + .06
    x, s = np.linspace(-w / 2, w / 2, 33), np.linspace(0, 1, 10) ** .8
    ph, f = r.uniform(0, 6), math.tau * (3.2 / w) * .62
    P = np.empty((len(s), len(x), 3))
    for i, t in enumerate(s):
        fold = -(.012 + .040 * t) * (.5 + .5 * np.sin(1.45 * f * x + ph + .5 * math.sin(2 * t))) ** 1.6 - .012 * t * (.5 + .5 * np.sin(3.1 * f * x + 2 * ph))
        P[i] = np.column_stack((x * (1 - .015 * math.sin(math.pi * t)), .034 - .006 * t + fold, np.full(len(x), z - .020 - (L - .020) * t) + (.010 * np.sin(f * x + ph) if i else -.020 * np.abs(np.sin(np.linspace(0, 5 * math.pi, len(x)))))))
    P[..., 1] = np.minimum(P[..., 1], .038)
    wool(m, P, cell, at=at)
    T, U, C, N = m.parts['cloth'][-1]                      # the hollows of the folds are darker than what stands out
    C = np.array(C, float)
    C *= np.clip(1.06 - (T[..., 1] + .03) / .065 * .55, .45, 1.06)[..., None]
    m.parts['cloth'][-1] = (T, U, C, N)
    J.turned(m, (-w / 2 - .07, .018, z), (1, 0, 0), [(0, .001), (.004, .015), (.02, .020), (.035, .012), (w + .105, .012), (w + .12, .020), (w + .136, .015), (w + .14, .001)], OAK, 'beam0', 7, cap=False)
    for q in np.linspace(-w / 2 + .03, w / 2 - .03, 6):
        craft.turns(m, (q, .018, z), (1, 0, 0), .034, .034, 2, .008, ROPE)
    for q in (-w / 2 - .02, w / 2 + .02):
        craft.member(m, (q, .046, z + .02), (q, .0, z - .017), .016, .006, IRON, 'bar', arris=.001)


NOCLOTH = 'small hanging (forty-six rooms had it), tapestry (too wide for a pier between two windows)'


@piece('red wall cloth', 'small hanging', 'hung', 'a household with some money', NOCLOTH)
def _(m): hanging(m, .70, 1.0, 'red', seed=2)


@piece('striped wall cloth', 'small hanging', 'hung', 'anyone by the water: it was an awning once', NOCLOTH)
def _(m): hanging(m, .74, .96, 'blue', seed=3, at=.06)


@piece('ochre wall cloth', 'small hanging', 'hung', 'marsh dye on town wool', NOCLOTH)
def _(m): hanging(m, .66, .98, 'ochre', seed=5)


@piece('rush wall mat', 'small hanging', 'hung', 'poor or plain rooms: it keeps the damp off the bed', NOCLOTH)
def _(m):
    x, z = np.linspace(-.35, .35, 6), np.linspace(1.02, .03, 7)
    weave(m, [[(a, .022 + .006 * math.sin(a * 9 + b * 5), b) for a in x] for b in z])
    for q in (1.03, .03):
        J.turned(m, (-.40, .016, q), (1, 0, 0), [(0, .001), (.002, .013), (.798, .012), (.80, .001)], OAK, 'beam0', 6, cap=False)
        for a in np.linspace(-.32, .32, 7):
            craft.turns(m, (a, .016, q), (1, 0, 0), .032, .032, 1, .006, ROPE)
    craft.rope(m, [(-.33, .016, 1.035), (-.16, .022, 1.10), (0, .026, 1.13), (.16, .022, 1.10), (.33, .016, 1.035)], .006, ROPE, sides=5)
    craft.pin(m, (0, .034, 1.128), (0, .004, 1.128), .008, IRON, 'worn', 6, (False, True))


LIES = .020                                             # a floor's boards and slates stand up to 16 mm over the height people walk at: a rug lies over them


def turned(m, part, row, up, left):
    """The edge of a floor cloth, turned down to the floor from the points `row`, with the cloth's own colour there."""
    row = np.asarray(row, float)
    foot = row * (1, 1, 0) + (0, 0, .001)
    m.grid(part, np.stack((row, foot)) if left else np.stack((foot, row)), np.stack((up, up)), 1.)


def floor_cloth(m, w, d, cell, seed=0):
    """A woven rug: two lengths sewn at the middle, each with its border and its fringe at the free end. It lies nearly flat, its sides turned down."""
    x = np.linspace(-w / 2, w / 2, 7)
    for s in (-1, 1):
        t = np.linspace(0, 1, 9)
        wave = lambda a, b: LIES + .0035 * math.sin(a * 7 + seed) * math.sin(b * 5 + seed * 1.7) * (b > .02) - .003 * (b > .99)
        P = np.array([[(-s * a + .006 * math.sin(b * 9 + seed), s * b * d / 2, wave(a, b)) for a in x] for b in t])
        U = wool(m, P, cell)
        m.parts['cloth'][-1] = up(m.parts['cloth'][-1])
        for e in (0, -1):
            turned(m, 'cloth', P[:, e], U[:, e], (s > 0) == (e == 0))


def up(row):
    """The row with every triangle's front to the ceiling."""
    P, U, C, N = row
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] < 0
    P, U, C, N = (np.where(n[:, None, None], a[:, ::-1], a) for a in (P, U, C, N))
    return P, U, C, N * np.where(N[..., 2:] < 0, -1, 1)


NORUG = 'small rug, woven rug (the same two in every house of the town)'


@piece('red floor rug', 'small rug', 'rug', 'beside a bed or before a hearth, in a house with some money', NORUG)
def _(m): floor_cloth(m, .92, 1.90, 'red', 1)


@piece('ochre floor rug', 'small rug', 'rug', 'marsh dye on town wool, before a bed', NORUG)
def _(m): floor_cloth(m, .88, 1.80, 'ochre', 4)


@piece('rush floor mat', 'small rug', 'rug', 'poor or working rooms: three strips of plaited rush sewn side by side', NORUG)
def _(m):
    for k in range(3):
        y = -.90 + .60 * k
        P = np.array([[(a + .006 * (k % 2), y + b, LIES + .003 * math.sin(a * 9 + b * 7 + k)) for a in np.linspace(-.44, .44, 7)] for b in np.linspace(0, .60, 5)])
        U = weave(m, P)
        m.parts['fibre'][-1] = up(m.parts['fibre'][-1])
        for e in (0, -1):
            turned(m, 'fibre', P[:, e], U[:, e], e == -1)
            if k == (0 if e == 0 else 2):
                turned(m, 'fibre', P[e], U[e], e == 0)
    for y in (-.90, -.30, .30, .90):
        craft.rope(m, [(a, y, LIES + .002) for a in np.linspace(-.44, .445, 6)], .008, ROPE, sides=4)


POT = .456                                              # the foot of a hung pot over its hearth: .606 over the room's floor less the hearth's .15, where Skyrim's pots hang and their cook's feet are on the floor (134 pots: within -.11 and .04 m)


@piece('pot frame', 'iron cooking pot', 'store', 'a hearth: the pot hangs from its two hooks, over the fire', 'none is held: the iron pot has two ears to hang by and nothing to hang from',
       tops=((POT, .30, .28, 0, None),), bands=(0, .05, .3, .6, POT + .71, 1.3), in_fire=True)
def _(m):
    z = POT + .84
    for i in (-1, 1):
        x = i * .385
        for j in (-1, 1):                              # each side is one bar split and splayed at its foot
            craft.bent(m, [(x, j * .13, 0), (x, j * .118, .03), (x, j * .03, .34), (x, 0, .46)], .022, .016, IRON, 'bar', arris=.002)
            bar(m, (x, j * .13 - .03, .005), (x, j * .13 + .03, .005), .04, .010, IRON)
        bar(m, (x, 0, .42), (x, 0, z - .01), .024, .024, IRON, up=(0, 1, 0))
        for j in (-1, 1):                              # the fork the cross bar lies in
            craft.bent(m, [(x, 0, z - .03), (x, j * .026, z - .008), (x, j * .028, z + .045)], .018, .010, IRON, 'bar', arris=.002)
    bar(m, (-.42, 0, z + .012), (.42, 0, z + .012), .024, .024, IRON)
    for i in (-1, 1):                                  # over the pot's two ears
        x = i * .225
        craft.bent(m, [(x, .020, z + .004), (x, .020, z + .030), (x, 0, z + .036), (x, -.020, z + .030), (x, -.020, z - .02), (x, 0, z - .045), (x, 0, POT + .715)], .012, .008, IRON, 'bar', arris=.001)


# ---------------------------------------------------------------- offices, books, worship
@piece('pigeonhole case', 'mid shelf', 'shelf', 'rolls, bonds, bills of lading: a hole to a ship or a family', 'bookcase, mid shelf (rolls roll out of them)', tops=((1.62, .88, .15, .03, None),))
def _(m):
    x, d, k, n = .90, .19, 9, 6
    for i in (-1, 1):
        wd(m, i * x - .016, i * x + .016, -d, d, .0, 1.58, TAR, beam=False)
    wd(m, -x, x, -d + .02, -d + .04, 0, .10, TAR)
    boards(m, -x - .05, x + .05, -d - .035, d + .01, 1.585, 1.62, 2, TAR)
    wd(m, -x - .03, x + .03, -d - .018, -d + .004, 1.555, 1.585, TAR, .85)
    boards(m, -x, x, d - .012, d + .004, .10, 1.58, 6, TAR, along='z', col=.8)
    zs = np.linspace(.11, 1.545, n + 1)
    for z in zs:
        wd(m, -x + .016, x - .016, -d + .004, d - .012, z - .008, z + .008, TAR, arris=.002, beam=False)
    for i in range(1, k):
        q = -x + i * 2 * x / k
        wd(m, q - .006, q + .006, -d + .012, d - .012, .11, 1.545, TAR, arris=0, beam=False)
    r = np.random.default_rng(3)
    for i in range(k):
        for a, b in zip(zs, zs[1:]):                                                       # rolls laid in, pasted labels under some
            q = -x + (i + .5) * 2 * x / k
            c = int(r.choice([0, 1, 2, 3], p=[.22, .26, .30, .22]))
            for u, w in ((-.045, .034), (.043, .033), (0, .092))[:c]:
                y0, R = -d + .02 + .05 * r.random(), .029 + .006 * r.random()
                A = np.linspace(0, math.tau, 8)[:-1]
                g = [[(q + u + R * math.cos(t), y, a + .010 + w + R * math.sin(t)) for t in A[::-1]] for y in (y0, d - .03)]
                for s in range(7):
                    t = (s + 1) % 7
                    m.quad('cloth', g[0][s], g[0][t], g[1][t], g[1][s], [(.31, .06), (.31, .10), (.36, .10), (.36, .06)], .86)
                m.poly('cloth', g[0][::-1], [(.3 + .01 * math.cos(t), .08 + .01 * math.sin(t)) for t in A], .55)


@piece('clerk\'s high desk', 'desk', 'table', 'a counting house: he stands to it all day', 'desk (a sitter\'s)', tops=((1.12, .52, .075, .215, None),))
def _(m):
    x, y = .52, .27
    for i in (-1, 1):
        side(m, [(-y - .025, 0), (-y + .035, 0), (-y + .035, .86), (-y - .025, .86)], i * x - .026, i * x + .026, TAR)
        side(m, [(y - .035, 0), (y + .025, 0), (y + .025, 1.06), (y - .035, 1.06)], i * x - .026, i * x + .026, TAR)
        side(m, [(-y - .03, .84), (y + .03, .84), (y + .03, 1.09), (.13, 1.09), (-y - .03, .97)], i * (x + .028) - .012, i * (x + .028) + .012, TAR)
        wd(m, i * x - .018, i * x + .018, -y, y, .15, .20, TAR)
    wd(m, -x, x, -y - .012, -y + .024, .24, .285, TAR)                                      # the rail his heel has worn
    wd(m, -x, x, y - .02, y + .014, .15, .20, TAR)
    flat(m, arched(-x - .016, x + .016, .80, .965, .05), -y - .024, -y, TAR)
    for q in (-.25, .25):
        wd(m, q - .20, q + .20, -y - .032, -y - .020, .865, .94, TAR, 1.1, .005, beam=False)
        knob(m, q, -y - .032, .90, .012)
    boards(m, -x, x, y, y + .02, .84, 1.09, 2, TAR)
    s = np.array([0, .43, .12]) / math.hypot(.43, .12)
    n = np.cross((1, 0, 0), s)
    p = np.array([0, -y - .05, .965])
    for i in range(2):
        a = p + s * (.0 + i * .235)
        craft.member(m, a + s * .116 - [x + .06, 0, 0], a + s * .116 + [x + .06, 0, 0], .231, .024, TAR, f'board{i + 1}', up=n, seed=i, col=.95)
    craft.member(m, p + s * .012 + n * .02 - [x, 0, 0], p + s * .012 + n * .02 + [x, 0, 0], .02, .024, TAR, 'beam0', up=n)
    boards(m, -x - .06, x + .06, .135, y + .035, 1.085, 1.112, 1, TAR)
    for q in (-.30, 0, .30):
        J.turned(m, (q, y + .015, 1.11), (0, 0, 1), [(0, .012), (.02, .007), (.06, .009), (.085, .007)], BRONZE, 'worn', 6, cap=False)
    craft.member(m, (-x, y + .015, 1.198), (x, y + .015, 1.198), .012, .012, BRONZE, 'bar', arris=.002)


@piece('lectern', 'night table', 'table', 'one book kept open: a temple, a court, a singer, a copyist', 'desk, end table (flat, and a sitter\'s)', tops=((1.055, .20, .05, .13, None),))
def _(m):
    for a in (0, math.pi / 2):
        c, s = math.cos(a), math.sin(a)
        for i in (-1, 1):
            q = Mesh()
            flat(q, [(.02, .0), (.23, 0), (.24, .045), (.20, .07), (.12, .085), (.06, .15), (.02, .16)], -.028, .028)
            m.add(q, yaw=a + (0 if i > 0 else math.pi))
    post(m, 0, 0, .10, 1.0, [(0, .050), (.05, .050), (.07, .036), (.11, .052), (.16, .040), (.36, .046), (.52, .036), (.78, .030), (.84, .046), (.88, .034), (.93, .044), (1, .044)], sides=10)
    for i in (-1, 1):
        side(m, [(-.12, .955), (.14, .955), (.14, 1.03), (-.14, .955 + .0)], i * .10 - .012, i * .10 + .012)
    s = np.array([0, .36, .145]) / math.hypot(.36, .145)
    n = np.cross((1, 0, 0), s)
    p = np.array([0, -.20, .935])
    craft.member(m, p + s * .19 - [.26, 0, 0], p + s * .19 + [.26, 0, 0], .38, .022, OAK, 'board2', up=n, seed=4)
    craft.member(m, p + s * .012 + n * .022 - [.25, 0, 0], p + s * .012 + n * .022 + [.25, 0, 0], .022, .030, OAK, 'beam0', up=n, seed=2)
    boards(m, -.26, .26, .10, .195, 1.035, 1.055, 1)
    r = p + n * .012                                                                        # the open book is chained: `fixed`
    for i in (-1, 1):
        G = []
        for t in (.05, .33):
            G.append([r + s * t + [i * w, 0, 0] + n * h for w, h in ((.004, .014), (.03, .034), (.08, .032), (.13, .024), (.165, .012))])
        U = [[(.30 + .02 * k, .04 + .1 * j) for k in range(5)] for j in range(2)]
        m.grid('cloth', np.array(G), np.array(U), .96, flip=i < 0)
        for a, b in ((G[0], 1), (G[1], -1)):
            low = [q - n * (np.dot(q - r, n)) for q in a]
            for k in range(4):
                Q = [low[k], low[k + 1], a[k + 1], a[k]]
                m.quad('cloth', *(Q if i * b > 0 else Q[::-1]), [(.3, .05), (.32, .05), (.32, .06), (.3, .06)], .72)
        for k in range(9):                                                                 # lines of script
            t = .30 - k * .027
            w = .10 - .03 * abs(math.sin(k * 5 + i))
            a = [r + s * t + [i * .035, 0, 0] + n * .0365, r + s * t + [i * (.035 + w), 0, 0] + n * (.0365 - .10 * w)]
            Q = [a[0] - s * .004, a[1] - s * .004, a[1] + s * .004, a[0] + s * .004]
            m.quad('cloth', *(Q if i > 0 else Q[::-1]), [(.3, .06)] * 4, .22)
        craft.member(m, r + s * .04 + [i * .085, 0, 0] + n * .003, r + s * .34 + [i * .085, 0, 0] + n * .003, .176, .008, TAR, 'board0', up=n, col=.7)
    craft.chain(m, craft.sag((.15, .10, .99), (.03, .046, .80), .10, 8), IRON, 'bar', .045, .005)


@piece('panelled settle', 'long bench', 'seat', 'an inn, a waiting room, a guild: its back keeps the draught off', 'long bench, back bench (no back, or a low one)', sit=((-.42, -.04), (.42, -.04)), seat=.45, width=1.62)
def _(m):
    x = .84
    for i in (-1, 1):
        side(m, [(-.27, 0), (.23, 0), (.23, 1.30), (.17, 1.34), (.12, 1.30), (.10, .92), (.03, .80), (-.16, .74), (-.23, .70), (-.23, .66), (-.17, .62), (-.20, .40), (-.27, .10)], i * x - .019, i * x + .019)
        peg(m, (i * (x + .019), -.10, .42), (i, 0, 0))
        peg(m, (i * (x + .019), .16, 1.20), (i, 0, 0))
    boards(m, -x + .019, x - .019, -.27, .16, .425, .452, 2)
    wd(m, -x + .019, x - .019, -.235, -.21, .09, .425, OAK, beam=False)
    for q in (-.42, 0, .42):
        raised(m, q - .19, q + .19, .13, .40, -.2365, sink=.001, lift=.009)
    panelled(m, -x + .019, x - .019, .452, 1.24, .16, 4, arch=True, rail=.07)
    boards(m, -x + .019, x - .019, .189, .20, .10, 1.22, 5, col=.8)
    wd(m, -x - .035, x + .035, .115, .235, 1.24, 1.272)
    flat(m, [(-.35, 1.272), (.35, 1.272), (.24, 1.33), (0, 1.36), (-.24, 1.33)], .16, .19)


@piece('panelled screen', 'cloth rack', 'store', 'a bed in a room others walk through, a bath, a vestry', 'cloth rack, tapestry (one can be seen through, one needs a wall)')
def _(m):
    P = [(-.80, .10), (-.27, -.10), (.27, .10), (.80, -.10)]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        q = Mesh()
        L = math.dist(a, b) - .012
        top = 1.78
        panelled(q, -L / 2, L / 2, .06, 1.02, -.016, 1, t=.032, stile=.05, rail=.06)
        k = Mesh()
        panelled(k, -L / 2, L / 2, .06, 1.02, -.016, 1, t=.004, stile=.05, rail=.06)
        q.add(k, yaw=math.pi)
        for s in (-1, 1):
            wd(q, s * L / 2 - .025 - .025 * s, s * L / 2 + .025 - .025 * s, -.018, .018, 0, top)
        flat(q, arched(-L / 2 + .05, L / 2 - .05, top - .13, top, .09), -.014, .014)
        J.turned(q, (-L / 2 + .05, 0, top - .15), (1, 0, 0), [(0, .008), (L - .10, .008)], OAK, 'beam0', 6, cap=False)
        n = 9
        x, z = np.linspace(-L / 2 + .055, L / 2 - .055, n), np.array([top - .14, top - .3, 1.3, 1.03])
        G = [[(u, .010 * math.sin(u * 44 + i) * (.5 + .5 * j / 3), w) for u in x] for j, w in enumerate(z)]
        wool(q, G, 'linen' if i != 1 else 'linen', .92, at=.1 * i)
        m.add(q, at=((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0), yaw=math.atan2(b[1] - a[1], b[0] - a[0]))
    for x, y in P[1:3]:
        for z in (.30, 1.45):
            J.turned(m, (x, y, z), (0, 0, 1), [(0, .011), (.07, .011)], BRONZE, 'worn', 6)


@piece('offering table', 'dresser', 'table', 'a shrine room or a vestry', 'end table, narrow table (kitchen tables)', tops=((.92, .60, .20, 0, None),))
def _(m):
    w, y = .56, .17
    for i in (-1, 0, 1):
        for j in ((-1, 1) if i else (-1,)):
            post(m, i * w, j * y, .10, .80, [(0, .040), (.06, .040), (.09, .026), (.14, .036), (.80, .029), (.84, .040), (.89, .028), (.94, .044), (1, .044)], sides=10)
    boards(m, -.64, .64, -.24, .24, 0, .055, 2)
    boards(m, -.61, .61, -.215, .215, .055, .10, 2)
    boards(m, -.58, .58, .14, .16, .10, .80, 5, along='z', col=.9)
    for a, b in ((-w, 0), (0, w)):
        flat(m, arched(a + .02, b - .02, .68, .82, .10, 8), -.19, -.155)
    for i in (-1, 1):
        side(m, [(-.19, .74), (.19, .74), (.19, .82), (-.19, .82)], i * .575 - .014, i * .575 + .014)
    boards(m, -.63, .63, -.235, .235, .82, .862, 2)
    boards(m, -.66, .66, -.26, .26, .862, .92, 1)
    strap(m, (-.62, -.262, .892), (.62, -.262, .892), .032, .005, BRONZE, (0, -1, 0))
    for q in np.linspace(-.5, .5, 7):
        J.turned(m, (q, -.263, .892), (0, -1, 0), [(0, .012), (.006, .011), (.011, .001)], BRONZE, 'worn', 7, cap=False)


@piece('court rail', 'long bench', 'store', 'where the public must stop: a court, a bank', 'long bench, counter (it must be seen through)')
def _(m):
    x = .96
    for i in (-1, 1):
        wd(m, i * x - .045, i * x + .045, -.045, .045, 0, .98, TAR)
        J.turned(m, (i * x, 0, .98), (0, 0, 1), [(0, .046), (.012, .046), (.022, .026), (.05, .048), (.08, .050), (.105, .036), (.118, .001)], TAR, 'beam0', 10)
        side(m, [(-.16, 0), (.16, 0), (.15, .05), (.06, .09), (.045, .2), (-.045, .2), (-.06, .09), (-.15, .05)], i * x - .028, i * x + .028, TAR)
    wd(m, -x, x, -.030, .030, .10, .165, TAR)
    wd(m, -x, x, -.052, .052, .86, .905, TAR, arris=.012)
    wd(m, -x, x, -.030, .030, .825, .86, TAR)
    for q in np.linspace(-x + .16, x - .16, 9):
        post(m, q, 0, .165, .825, BALUSTER, TAR, 8)


# ---------------------------------------------------------------- whose room it is: the council, the temple, the Company, the Ring
def paint(m, ring, y, cell='linen', col=1.):
    """One colour of a painted sheet, facing -y: ring of (x, z), counter-clockwise from the front, a hair before what it lies on."""
    ring = np.asarray(ring, float)
    if (ring[:, 0] * np.roll(ring[:, 1], -1) - np.roll(ring[:, 0], -1) * ring[:, 1]).sum() < 0:
        ring = ring[::-1]
    v = 1 - J.cloth.cells(J.CLOTH)[cell][1] - .068                                           # the part of the cloth that has no band
    lo, d = ring.min(0), max(float(np.ptp(ring, axis=0).max()), 1e-6)
    m.poly('cloth', np.column_stack((ring[:, 0], np.full(len(ring), y), ring[:, 1])), np.column_stack((ring[:, 0] / J.cloth.METRES, v + (ring[:, 1] - lo[1]) / d * .055)), col)


def roll(m, a, b, r, col=.86, tied=True):
    """A rolled paper from a to b, open at its ends, a tape round its middle."""
    a, b = np.array(a, float), np.array(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    u = np.cross(t, (0, 0, 1.))
    u /= np.linalg.norm(u)
    w = np.cross(u, t)
    A = np.linspace(0, math.tau, 9)[:-1]
    ring = lambda p, q: [p + q * (math.cos(k) * u + math.sin(k) * w) for k in A]
    P, Q = ring(a, r), ring(b, r)
    for i in range(8):
        j = (i + 1) % 8
        m.quad('cloth', P[j], P[i], Q[i], Q[j], [(.31, .06), (.31, .10), (.60, .10), (.60, .06)], col)
    for R, c, s in ((P, a, -1), (Q, b, 1)):
        I = [p * .5 + c * .5 - s * t * .012 for p in R]                                      # wound: the end goes in towards its middle
        for i in range(8):
            j = (i + 1) % 8
            q = (R[i], R[j], I[j], I[i])
            m.quad('cloth', *(q if s > 0 else q[::-1]), [(.31, .06), (.31, .10), (.33, .10), (.33, .06)], col * .72)
        m.poly('cloth', I if s > 0 else I[::-1], [(.3 + .01 * math.cos(k), .08 + .01 * math.sin(k)) for k in A], col * .4)
    if tied:
        c = (a + b) / 2
        for i, (p, q) in enumerate(zip(ring(c - t * .008, r + .0015), ring(c + t * .008, r + .0015))):
            n = (i + 1) % 8
            p1, q1 = ring(c - t * .008, r + .0015)[n], ring(c + t * .008, r + .0015)[n]
            m.quad('cloth', p1, p, q, q1, [(.31, .81), (.31, .83), (.33, .83), (.33, .81)], .9)


@piece('roll rack', 'wall shelf', 'hung', 'the council and its court: what was decided, rolled, tied and kept in sight', 'letter rack, pigeonhole case (letters, not records; the case stands on the floor)')
def _(m):
    zs = (.10, .36, .62)
    for i in (-1, 0, 1):
        wd(m, i * .52 - .022, i * .52 + .022, .088, .112, 0, .92, TAR)
        for z in zs:                                                                         # an arm with a lifted end, so that nothing rolls off
            side(m, [(.09, z - .06), (.09, z), (-.10, z), (-.115, z + .055), (-.135, z + .055), (-.125, z - .025), (.02, z - .035)], i * .52 - .013, i * .52 + .013, TAR)
    for z in (.02, .85):
        wd(m, -.60, .60, .078, .100, z, z + .045, TAR)
    r = np.random.default_rng(21)
    for t, z in enumerate(zs):
        n = (4, 3, 4)[t]
        for k in range(n):
            q, L, x = .045 - k * .047 if k < 3 else .022, r.uniform(.40, .59), r.uniform(-.09, .09)
            h = z + .023 if k < 3 else z + .064
            L = min(L, .60 - abs(x))
            roll(m, (x - L, q, h), (x + L, q, h), .0225, .62 + .32 * r.random())


@piece('sea chart', 'wall map', 'hung', 'a house that lives by ships: its own water, drawn large', 'wall map (all of Tamriel and no harbour in it), painting (a ship and no course)')
def _(m):
    sea(m, .98, 1.36)


@piece('narrow sea chart', 'tapestry', 'hung', 'the same house, where the wall seen from the door is a narrow one', 'tapestry, small hanging (cloth, and nothing on them says ships)')
def _(m):
    sea(m, .60, 1.46)


def sea(m, X, Z):
    """A framed chart of the bay, 2X wide and Z high."""
    paint(m, [(-X + .05, .05), (X - .05, .05), (X - .05, Z - .05), (-X + .05, Z - .05)], .018, 'linen', 1.12)
    flat(m, [(-X + .03, .03), (X - .03, .03), (X - .03, Z - .03), (-X + .03, Z - .03)], .022, .036, OAK, .7)
    for z in (0, Z - .06):
        wd(m, -X, X, -.012, .036, z, z + .06, OAK, arris=.012)
    for i in (-1, 1):
        wd(m, i * (X - .03) - .03, i * (X - .03) + .03, -.010, .036, .055, Z - .055, OAK, arris=.012)
        for z in (.03, Z - .03):
            strap(m, (i * (X - .10), -.0125, z), (i * X, -.0125, z), .062, .004, BRONZE, (0, -1, 0))
    # the bay: land west, north and east of it, the river mouths let into the north shore, islands in the south
    E = lambda x, z: (x * (X - .06), .06 + z * (Z - .12))
    west = [(-1, .30), (-.80, .34), (-.72, .46), (-.60, .50), (-.58, .60), (-.46, .64), (-.40, .74), (-.31, .77), (-.29, 1), (-1, 1)]
    mid = [(-.25, 1), (-.27, .76), (-.12, .73), (-.02, .79), (.10, .75), (.14, .83), (.12, 1)]
    east = [(.17, 1), (.19, .82), (.30, .74), (.33, .62), (.46, .58), (.44, .46), (.60, .40), (.62, .26), (.76, .20), (.80, .06), (1, 0), (1, 1)]
    isles = [[(-.36, .30), (-.24, .26), (-.16, .32), (-.22, .40), (-.33, .39)], [(.06, .44), (.14, .42), (.17, .50), (.09, .52)], [(.22, .16), (.33, .13), (.37, .21), (.27, .24)], [(-.62, .12), (-.52, .10), (-.50, .17), (-.60, .19)]]
    for ring in (west, mid, east, *isles):
        P = np.array([E(*p) for p in ring])
        c = P.mean(0)
        paint(m, P, .0168, 'ochre', .74)
        for a, b in zip(ring, ring[1:] + ring[:1]):                                          # the shore, inked
            if max(abs(a[0]), abs(b[0])) < .999 or a[0] != b[0]:
                if a[1] == b[1] == 1:
                    continue
                p, q = np.array(E(*a)), np.array(E(*b))
                n = np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p) * .0045
                paint(m, [p - n, q - n, q + n, p + n], .0158, 'red', .28)
    o = np.array(E(-.02, .20))
    for k in range(16):                                                                      # courses run from the rose over the open water
        t = k * math.tau / 16 + .1
        d = np.array([math.cos(t), math.sin(t)])
        L = min((X - .07 - abs(o[0])) / max(abs(d[0]), .01), ((Z - .07 - o[1]) if d[1] > 0 else (o[1] - .07)) / max(abs(d[1]), .01), .62 * X / .98)
        n = np.array([-d[1], d[0]]) * .0016
        paint(m, [o - n, o + d * L - n, o + d * L + n, o + n], .0172, 'red', .8)
    for k in range(8):
        t = k * math.tau / 8
        d, L = np.array([math.cos(t), math.sin(t)]), (.125 if k % 2 == 0 else .075) * X / .98
        n = np.array([-d[1], d[0]])
        paint(m, [o, o + d * L * .28 - n * L * .2, o + d * L], .0150, 'red', .28)
        paint(m, [o, o + d * L, o + d * L * .28 + n * L * .2], .0150, 'red', 1.05)


@piece('sample case', 'small low shelf', 'shelf', 'a merchant house: a box from each hold, open for a buyer\'s hand', 'low shelf, crate (nothing on them shows what the house sells)')
def _(m):
    x, S = .62, TAR
    for i in (-1, 1):
        side(m, [(-.29, 0), (-.24, 0), (-.24, .74), (.24, .92), (.24, 0), (.29, 0), (.29, 1.05), (-.29, .83)], i * (x + .015) - .018, i * (x + .015) + .018, S)
        wd(m, i * (x + .015) - .014, i * (x + .015) + .014, -.25, .25, .10, .16, S)
    boards(m, -x, x, -.24, .25, .15, .172, 3, S)
    wd(m, -x, x, -.285, -.262, .70, .82, S)
    wd(m, -x, x, .262, .285, .12, 1.05, S, .9, beam=False)
    k = (.22 / .58)
    Y = lambda t: -.265 + .53 * t
    top = lambda y: .815 + (y + .265) * k
    m.quad(S.mat, (-x, -.262, .735), (x, -.262, .735), (x, .262, .735 + .524 * k), (-x, .262, .735 + .524 * k), [(0, .1), (1, .1), (1, .2), (0, .2)], .5)
    for t in (0, .5, 1):
        side_y = Y(t)
        wd(m, -x, x, side_y - .008, side_y + .008, top(side_y) - .085, top(side_y) + .006, S, 1.05, beam=False)
    for q in np.linspace(-x, x, 6)[1:-1]:
        side(m, [(-.262, top(-.262) - .085), (.262, top(.262) - .085), (.262, top(.262) + .002), (-.262, top(-.262) + .002)], q - .006, q + .006, S)
    w = 2 * x / 5
    goods = [('cloth', .80, 1.0), ('cloth', .485, .62), ('fibre', .3, .8), ('cloth', .0, .75), ('slab', .3, 1.25), ('cloth', .485, 1.), ('oak', .3, .7), ('cloth', .80, .62), ('fibre', .5, .5), ('cloth', .0, .35)]
    r = np.random.default_rng(12)
    for n, (mat, v, c) in enumerate(goods):                                                   # grain, salt, dyestuff, resin, cut cloth: heaped to the rim
        a, b = -x + (n % 5) * w + .010, -x + (n % 5 + 1) * w - .010
        y0, y1 = (Y(0) + .012, Y(.5) - .012) if n < 5 else (Y(.5) + .012, Y(1) - .012)
        g = np.empty((5, 5, 3))
        for i, s in enumerate(np.linspace(0, 1, 5)):
            for j, u in enumerate(np.linspace(0, 1, 5)):
                y = y0 + (y1 - y0) * s
                rise = .045 * math.sin(math.pi * s) * math.sin(math.pi * u) + (r.uniform(-.004, .006) if 0 < i < 4 and 0 < j < 4 else 0)
                g[i, j] = (a + (b - a) * u, y, top(y) - .035 + rise)
        U = np.stack(np.broadcast_arrays(np.linspace(.3, .42, 5)[None], (1 - v - np.linspace(.02, .07, 5))[:, None] if mat == 'cloth' else np.linspace(v, v + .08, 5)[:, None]), -1)
        m.grid(mat, g, U, c)
    boards(m, -x - .02, x + .02, .20, .30, 1.045, 1.067, 1, S)
    for q in np.linspace(-x + w / 2, x - w / 2, 5):                                           # a bronze plate to each
        strap(m, (q - .035, -.2855, .775), (q + .035, -.2855, .775), .03, .003, BRONZE, (0, -1, 0))


@piece('votive stand', 'candle stand', 'store', 'a temple: a light for everyone who asked for something', 'candle stand, table candle (one person\'s light)')
def _(m):
    W = ((-.17, .52, 9), (0, .72, 8), (.17, .92, 9))
    for i in (-1, 1):
        bar(m, (i * .50, -.24, .0), (i * .50, .22, .90), .030, .014, IRON, up=(1, 0, 0))
        bar(m, (i * .50, .23, .0), (i * .50, .23, .93), .026, .026, IRON)
        bar(m, (i * .50, -.24, .03), (i * .50, .23, .03), .026, .014, IRON, up=(1, 0, 0))
        for y, z, _n in W[:2]:
            bar(m, (i * .50, y - .05, z - .012), (i * .50, .23, z - .012), .014, .022, IRON, up=(0, 0, 1))
    bar(m, (-.50, .23, .20), (.50, .23, .20), .022, .014, IRON)
    r = np.random.default_rng(31)
    for y, z, n in W:
        strap(m, (-.53, y, z - .006), (.53, y, z - .006), .124, .012, BRONZE)
        for j in (-1, 1):
            bar(m, (-.535, y + j * .062, z + .002), (.535, y + j * .062, z + .002), .008, .028, BRONZE, 1.1)
        for k, q in enumerate(np.linspace(-.46, .46, n)):
            if r.random() < .12:                                                              # a stub, burnt to its cup
                L = .018
            else:
                L = .06 + .15 * r.random()
            f, X = .016 + .006 * r.random(), q + r.uniform(-.012, .012)
            m.lathe('cloth', (X, y, z), [(f * 1.9, 0), (f * 1.03, .016), (f * .98, L - .002), (f * .7, L), (.0004, L - .007)], 6, .96, vscale=9., wraps=.02)
            pale(m)
            for t in r.uniform(0, math.tau, 1 if L > .10 else 0):                                # where it ran over and set
                b = L * r.uniform(.35, .75)
                m.lathe('cloth', (X + f * math.cos(t), y + f * math.sin(t), z + b), [(.0006, 0), (.0048, .007), (.0028, L - b - .003)], 3, .96, vscale=9., wraps=.01)
                pale(m)
            craft.pin(m, (X, y, z + L - .008), (X + .004, y, z + L + .016), .0024, IRON, 'worn', 3, (False, True))


# ---------------------------------------------------------------- the boats and the harbour
@piece('chart table', 'desk', 'table', 'a master or a pilot; the rim holds things in a swell', 'desk (things slide off it at sea)', tops=((.835, .56, .32, 0, None),))
def _(m):
    x, y = .50, .26
    for i in (-1, 1):
        side(m, [(-.06, .06), (.06, .06), (.045, .30), (.06, .66), (-.06, .66), (-.045, .30)], i * x - .035, i * x + .035, TAR)
        side(m, [(-.30, 0), (.30, 0), (.29, .045), (.10, .09), (-.10, .09), (-.29, .045)], i * x - .042, i * x + .042, TAR)
        side(m, [(-.30, .70), (.30, .70), (.30, .645), (.12, .60), (-.12, .60), (-.30, .645)], i * x - .042, i * x + .042, TAR)
        strap(m, (i * (x + .035), 0, .10), (i * (x + .035), 0, .24), .05, .006, IRON, (i, 0, 0))
    wd(m, -x - .12, x + .12, -.022, .022, .30, .38, TAR)
    for i in (-1, 1):                                                                      # a wedge through each tenon
        bar(m, (i * (x + .065), 0, .26), (i * (x + .062), 0, .43), .022, .030, OAK, .9, up=(0, 1, 0))
    wd(m, -.60, .60, -.33, .33, .70, .714, TAR, beam=False)
    for a, b, c, d in ((-.62, .62, -.35, -.33), (-.62, .62, .33, .35), (-.62, -.60, -.33, .33), (.60, .62, -.33, .33)):
        wd(m, a, b, c, d, .70, .80, TAR)
    for q in (-.30, .30):
        wd(m, q - .27, q + .27, -.36, -.348, .715, .785, TAR, 1.12, .005, beam=False)
        for u in (-.12, .12):
            knob(m, q + u, -.36, .75, .011)
    boards(m, -.64, .64, -.37, .37, .80, .832, 4, TAR)
    for a, b, c, d in ((-.655, .655, -.385, -.365), (-.655, .655, .365, .385), (-.655, -.635, -.365, .365), (.635, .655, -.365, .365)):
        wd(m, a, b, c, d, .795, .858, TAR, 1.05)
    for i in (-1, 1):
        for j in (-1, 1):
            strap(m, (i * .657, j * .28, .826), (i * .657, j * .384, .826), .04, .004, BRONZE, (i, 0, 0))


@piece('bench locker', 'long bench', 'seat', 'a cabin or a hold: he sits on what he owns', 'long bench, household chest (one shuts nothing away, one is not a seat)', sit=((-.34, -.04), (.34, -.04)), seat=.45, width=1.3)
def _(m):
    x, y = .65, .24
    for i in (-1, 1):
        for j in (-1, 1):
            wd(m, i * x - .03, i * x + .03, j * y - .025, j * y + .025, 0, .42, TAR)
        boards(m, i * x - .012, i * x + .012, -y + .02, y - .02, .06, .42, 2, TAR, along='y')
    for k in range(2):
        for j in (-1, 1):
            wd(m, -x + .03, x - .03, j * y - .012 + .006 * j, j * y + .012 + .006 * j, .06 + k * .18, .238 + k * .18, TAR, beam=False)
    boards(m, -x - .045, x + .045, -y - .045, y + .035, .42, .452, 2, TAR)
    for q in (-.40, .40):
        strap(m, (q, y + .01, .4515), (q, -y - .02, .4515), .04, .006)
        strap(m, (q, -y - .0185, .40), (q, -y - .0185, .20), .036, .006, IRON, (0, -1, 0))
    strap(m, (0, -y - .0185, .415), (0, -y - .0185, .27), .055, .007, IRON, (0, -1, 0))
    craft.hoop(m, (0, -y - .036, .30), (0, 1, 0), .034, .045, .012, IRON, 'bar')


def pale(m):
    """The last thing laid in cloth is wax or paper: one plain patch of the undyed linen."""
    P, U, C, N = m.parts['cloth'][-1]
    m.parts['cloth'][-1] = (P, U * 0 + [.3, .1] + (P[..., :1] % .05) * [1, 0], C, N)


def cask(m, c, L, r, S=OAK, n=14, col=1., chalk=False):
    """A cask lying along x: staves with a joint between each two, a sunk head with a bung, six hoops."""
    t = np.linspace(0, 1, 7)
    R = r * (.86 + .14 * np.sin(math.pi * t))
    A = np.linspace(0, math.tau, n + 1) + .2
    P = np.array([[(c[0] - L / 2 + L * u, c[1] + q * math.cos(a), c[2] + q * math.sin(a)) for a in A] for u, q in zip(t, R)])
    for k in range(n):
        row = BOARDS_[k % 4]
        va, vb = S.v(row, .04), S.v(row, .62)
        U = [[(L * u / S.metres + k * .31, va if s == 0 else vb) for s in (0, 1)] for u in t]
        m.grid(S.mat, P[:, k:k + 2], U, col * (.80 + .2 * abs(math.sin(k * 7.7))), smooth=True)
    for s, q in ((-1, 0), (1, -1)):
        e = c[0] + s * L / 2
        rim = P[q][:-1]
        inn = np.array([(e, c[1] + (y - c[1]) * .88, c[2] + (z - c[2]) * .88) for _, y, z in rim])
        deep = inn - [s * .035, 0, 0]
        for k in range(n):
            j = (k + 1) % n
            for a, b in ((rim, inn), (inn, deep)):
                Q = [a[k], a[j], b[j], b[k]]
                m.quad(S.mat, *(Q if s > 0 else Q[::-1]), [(.1, S.v('end', .4)), (.12, S.v('end', .4)), (.12, S.v('end', .5)), (.1, S.v('end', .5))], col * (.8 if b is inn else .5))
        w = 2 * r * .76
        va, vb = S.v('board1', 0), S.v('board1', 1)
        F = deep if s > 0 else deep[::-1]
        m.poly(S.mat, F, [(z / S.metres, va + (vb - va) * (.5 + (y - c[1]) / w * .95)) for _, y, z in F], col * .8)
        wd(m, *sorted((e - s * .035, e - s * .020)), c[1] - r * .74, c[1] + r * .74, c[2] - .045, c[2] + .045, S, col)
    for u in (.035, .16, .30, .70, .84, .965):
        q = np.interp(u, t, R) + .003
        a, b = u - .022, u + .022
        qa, qb = np.interp(a, t, R) + .004, np.interp(b, t, R) + .004
        # on the staves' own corners, so that no stave stands out through it
        G = np.array([[(c[0] - L / 2 + L * w, c[1] + q * math.cos(k), c[2] + q * math.sin(k)) for k in A] for w, q in ((a, qa - .006), (a, qa), (b, qb), (b, qb - .006))])
        m.grid('metal', G, [[(r * k / IRON.metres, IRON.v('strap', v)) for k in A] for v in (0., .1, .9, 1.)], 1., smooth=False)
    J.turned(m, (c[0], c[1], c[2] + r - .012), (0, 0, 1), [(0, .030), (.028, .026), (.030, .001)], TAR, 'end', 7, cap=False)


BOARDS_ = J.BOARDS


@piece('lashed casks', 'low shelf', 'store', 'a hold, a wharf store: two casks chocked and roped for sea', 'store barrel (stands on end; nobody ships one so)')
def _(m):
    for y in (-.32, .32):
        cask(m, (0, y, .37), .98, .29, TAR if y > 0 else OAK, col=.95)
    for x in (-.31, .31):
        flat(k := Mesh(), [(-.70, 0), (.70, 0), (.70, .09), (.62, .20), (.55, .145), (.32, .085), (.09, .145), (0, .20), (-.09, .145), (-.32, .085), (-.55, .145), (-.62, .20), (-.70, .09)], -.05, .05, TAR)
        m.add(k, at=(x, 0, 0), yaw=math.pi / 2)
    for x in (-.17, .19):                                                                   # over both casks and down to a ring at each side
        pts = []
        for y, s in ((-.32, -1), (.32, 1)):
            A = np.linspace(math.pi * 1.02, math.pi * .22, 8) if s < 0 else np.linspace(math.pi * .78, -.02 * math.pi, 8)
            pts += [(x + .01 * math.sin(a * 3), y + .312 * math.cos(a), .37 + .312 * math.sin(a)) for a in A]
        pts = [(x, -.655, .06)] + pts + [(x, .655, .06)]
        craft.rope(m, pts, .013, ROPE)
        craft.lashing(m, (x, -.632, .20), (0, 0, 1), .034, .034, 5, .010, ROPE, up=(1, 0, 0))
        for y in (-.655, .655):
            strap(m, (x - .05, y, .004), (x + .05, y, .004), .06, .007)
            A = np.linspace(0, math.tau, 9)
            craft.rope(m, [(x + .035 * math.cos(a), y, .044 + .035 * math.sin(a)) for a in A], .007, craft.Stock('metal', J.metal.rows(0), J.metal.METRES, 'iron'), 'worn', 5)


@piece('cargo rack', 'mid shelf', 'shelf', 'a hold or a receiving store: rails and rope keep the load in', 'mid shelf, open shelf (nothing holds the load)', tops=((.352, .84, .25, 0, .50), (.972, .84, .25, 0, None)))
def _(m):
    x, y = .90, .29
    for i in (-1, 0, 1):
        for j in (-1, 1):
            wd(m, i * x - .04, i * x + .04, j * y - .035, j * y + .035, 0, 1.44, TAR)
        for z in (.28, .90):
            wd(m, i * x - .030, i * x + .030, -y, y, z - .04, z + .03, TAR)
    for z in (.31, .93):
        for k, q in enumerate(np.linspace(-y + .05, y - .05, 5)):
            wd(m, -x - .03, x + .03, q - .048, q + .048, z, z + .040 + .003 * math.sin(k * 5 + z), TAR)
        for j in (-1, 1):
            wd(m, -x - .05, x + .05, j * (y + .045) - .012, j * (y + .045) + .012, z + .13, z + .20, TAR)
            for i in (-1, 0, 1):
                peg(m, (i * x, j * (y + .057), z + .165), (0, j, 0), TAR, .012)
    for z, a in ((.31, .56), (.93, .46)):                                                   # a line woven between the posts from ring to ring
        for s, (p, q) in enumerate(((-x + .04, -.04), (.04, x - .04))):
            k = 5
            pts = [(p + (q - p) * i / k, -y - .045, z + (.22 if i % 2 == s % 2 else a - .06)) for i in range(k + 1)]
            craft.rope(m, pts, .009, ROPE, sides=5)
            for b in pts:
                J.turned(m, (b[0], -y - .058, b[2]), (0, 1, 0), [(0, .018), (.026, .018)], TAR, 'end', 6)
        for j in (-1,):
            wd(m, -x, x, j * y - .055, j * y - .035, z + a - .075, z + a - .045, TAR)


@piece('net frame', 'hide frame', 'station', 'whoever knots or mends nets', 'drying net, hide frame (a net hung up, not one being made)')
def _(m):
    x = .62
    for i in (-1, 1):
        J.turned(m, (i * x, .02, 0), (0, 0, 1), [(0, .030), (.9, .027), (1.80, .022)], OAK, 'beam0', 7)
        bar(m, (i * x, .30, 0), (i * x, .035, 1.05), .045, .040)
        bar(m, (i * x, -.22, .02), (i * x, .30, .02), .05, .04)
        for z in (.34, 1.66):
            craft.lashing(m, (i * x, .012, z), (0, 0, 1), .075, .095, 4, .008, ROPE, up=(0, 1, 0))
    for z, r in ((1.66, .024), (.34, .021)):
        J.turned(m, (-x - .13, -.03, z), (1, 0, 0), [(0, .001), (.004, r), (2 * x + .256, r * .92), (2 * x + .26, .001)], OAK, 'beam1', 7)
    r = np.random.default_rng(2)
    n, k = 9, 8                                                                             # done to two thirds: the last rows are still open loops
    zz = lambda i, j: 1.63 - j * .115 - .03 * math.sin(math.pi * i / n) * j / k
    P = {(i, j): ((-x + .10) + (2 * x - .20) * (i + (.5 if j % 2 else 0)) / n * (1 - .015 * j), -.035 + .02 * math.sin(i * 1.3 + j), zz(i, j)) for i in range(n + 1) for j in range(k + 1)}
    end = lambda i: k - 2 + (i > 2) + (i > 6)
    for (i, j), p in P.items():
        for q in ((i + (0 if j % 2 == 0 else 1), j + 1), (i - (1 if j % 2 == 0 else 0), j + 1)):
            if q in P and j < end(i):
                craft.rope(m, [p, P[q]], .0038, ROPE, sides=3, tail=False)
    craft.rope(m, [P[(n, end(n))], (.50, -.05, .72), (.56, -.02, .40), (.55, .01, .34)], .0045, ROPE, sides=4)


# ---------------------------------------------------------------- workshops
def legs(m, x, y, h, w, S=OAK, splay=.05, low=.16):
    """Four square legs that stand out at the foot, tied by rails tenoned through and wedged."""
    for i in (-1, 1):
        for j in (-1, 1):
            bar(m, (i * (x + splay), j * (y + splay), 0), (i * x, j * y, h), w, w, S, up=(0, 1, 0), arris=.006)
        q = splay * (1 - low / h)
        wd(m, i * (x + q) - w * .28, i * (x + q) + w * .28, -y - q - w * .75, y + q + w * .75, low - .035, low + .035, S)
    return x + splay * (1 - low / h)


@piece('cutting slab', 'work table', 'table', 'fish, meat or roots cut wet: a stone top with a lip that drains', 'work table, small table (wood stays wet)', tops=((.875, .62, .28, 0, None),))
def _(m):
    q = legs(m, .52, .22, .76, .085)
    wd(m, -q, q, -.03, .03, .12, .19)
    for j in (-1, 1):
        wd(m, -.60, .60, j * .22 - .03, j * .22 + .03, .70, .77)
    r = np.random.default_rng(6)
    ring = [(-.70, -.33), (-.30, -.345), (.12, -.335), (.55, -.345), (.70, -.32), (.76, -.05), (.76, .05), (.70, .30), (.40, .345), (0, .335), (-.42, .345), (-.70, .31), (-.72, 0)]
    G = [np.array([(x * s, y * s, z + (r.uniform(-.004, .004) if 0 < i < 3 else 0)) for x, y in ring]) for i, (s, z) in enumerate(((.965, .765), (1., .785), (1.005, .850), (.985, .885)))]
    k = mesh_uv = lambda P: P[:, :2] / 4 + [.3, .2]
    for a, b in zip(G, G[1:]):
        for i in range(len(ring)):
            j = (i + 1) % len(ring)
            u = i * .07
            m.quad('slab', a[i], a[j], b[j], b[i], [(u, a[i][2] / 4), (u + .07, a[j][2] / 4), (u + .07, b[j][2] / 4), (u, b[i][2] / 4)], .95)
    inn = np.array([(x * .90, y * .84, .885) for x, y in ring])
    inn[5:7, 0] = .757
    low = np.array([(x * .87, y * .79, .868) for x, y in ring])
    low[5:7] = (.748, -.022, .862), (.748, .022, .862)
    for a, b in ((G[-1], inn), (inn, low)):
        for i in range(len(ring)):
            j = (i + 1) % len(ring)
            m.quad('slab', a[i], a[j], b[j], b[i], [tuple(q[:2] / 4 + [.3, .2]) for q in (a[i], a[j], b[j], b[i])], .95 if a is G[-1] else .75)
    m.poly('slab', low, low[:, :2] / 4 + [.3, .2], .82)
    m.poly('slab', G[0][::-1], G[0][::-1][:, :2] / 4, .6)


def tub(m, z0, h, r0, r1, S=OAK, n=20, col=1., inner=.028, level=.72, dye=None):
    """A coopered tub: staves, two hoops, a rim you can lay a hand on, and what is in it."""
    A = np.linspace(0, math.tau, n + 1)
    ring = lambda r, z, d=0: np.array([(r * math.cos(a), r * math.sin(a), z + (d * math.sin(k * 5.3) if d else 0)) for k, a in enumerate(A)])
    lip = ring(r1, z0 + h, .006)
    lip[-1] = lip[0]
    out, li, lo = ring(r0, z0), ring(r1 - inner, z0 + h), ring(r0 + (r1 - r0) * level - inner, z0 + h * level)
    for k in range(n):
        row, c = J.BOARDS[k % 4], col * (.78 + .22 * abs(math.sin(k * 4.9)))
        a, b = S.v(row, .05), S.v(row, .60)
        o = k * .23
        H = h / S.metres
        m.quad(S.mat, out[k], out[k + 1], lip[k + 1], lip[k], [(o, a), (o, b), (o + H, b), (o + H, a)], [c * .62, c * .62, c, c])
        m.quad(S.mat, lip[k], lip[k + 1], li[k + 1], li[k], [(o, a), (o, b), (o + .015, b), (o + .015, a)], c * 1.1)
        m.quad(S.mat, li[k], li[k + 1], lo[k + 1], lo[k], [(o, a), (o, b), (o + H * .3, b), (o + H * .3, a)], c * .6)
    for t in (.16, .74):
        r = r0 + (r1 - r0) * t
        J.turned(m, (0, 0, z0), (0, 0, 1), [(h * t - .024, r - .004), (h * t - .024, r + .005), (h * t + .024, r + .006), (h * t + .024, r - .002)], IRON, 'strap', n, cap=False)
    if dye is not None:
        m.poly('slab', lo[:-1], lo[:-1, :2] / 4 + .4, dye)
    m.poly(S.mat, out[:-1][::-1] + [0, 0, .02], [(x / S.metres, S.v('board0', .5 + y * .4)) for x, y, _ in out[:-1][::-1]], .5)


@piece('dye vat', 'fish basket', 'station', 'a dyer: cloth steeps in it and is wrung on the post', 'store barrel, great urn (too narrow to work cloth in)')
def _(m):
    for i in (-1, 1):
        for j in (-1, 1):
            wd(m, i * .27 - .035, i * .27 + .035, j * .27 - .035, j * .27 + .035, 0, .20)
        wd(m, i * .27 - .03, i * .27 + .03, -.36, .36, .20, .255)
    boards(m, -.35, .35, -.35, .35, .255, .285, 5)
    tub(m, .285, .52, .33, .385, dye=np.array([.62, .16, .13]))
    for i in (-1, 1):                                                                       # the wringing bar rests across the rim
        wd(m, i * .37 - .022, i * .37 + .022, -.045, .045, .60, .90)
    J.turned(m, (-.45, 0, .875), (1, 0, 0), [(0, .001), (.004, .021), (.04, .024), (.08, .016), (.82, .016), (.86, .024), (.896, .021), (.90, .001)], OAK, 'beam0', 7, cap=False)
    x, s = np.linspace(-.21, .16, 11), np.array([-1., -.5, -.12, 0, .12, .5, 1.])
    G = [[(u + .012 * math.sin(6 * t + u * 9), t * .05 + .022 * np.sign(t) + .012 * math.sin(u * 40) * abs(t), .897 - .27 * abs(t) ** 1.3 - .012 * math.sin(u * 23) * abs(t)) for u in x] for t in s]
    wool(m, G, 'red', .9)


@piece('candle frame', 'cloth rack', 'station', 'a chandler: rods of candles hang here between dips', 'cloth rack, resin strings (nothing shows how a candle is made)')
def _(m):
    for i in (-1, 1):
        for j in (-1, 1):
            wd(m, i * .52 - .024, i * .52 + .024, j * .22 - .024, j * .22 + .024, 0, 1.42)
        for z in (.16, .84, 1.36):
            wd(m, i * .52 - .015, i * .52 + .015, -.27, .27, z, z + .05)
    wd(m, -.52, .52, -.02, .02, .165, .205)
    boards(m, -.50, .50, -.20, .20, .205, .225, 3)
    r = np.random.default_rng(9)
    for t, (z, n) in enumerate(((1.41, 4), (.89, 3))):
        for q in np.linspace(-.17, .17, n):
            J.turned(m, (-.60, q, z + .010), (1, 0, 0), [(0, .001), (.003, .010), (1.197, .010), (1.20, .001)], OAK, 'beam0', 5, cap=False)
            if t and q > .1:
                continue
            for x in np.linspace(-.42, .42, 9):                                            # each thicker than the last dip, thickest at the foot
                f = .0105 + .0025 * r.random() + .003 * t
                L = .235 + .02 * r.random()
                X = x + r.uniform(-.008, .008)
                m.lathe('cloth', (X, q, z - .045 - L), [(.002, 0), (f, .018), (f * .9, L * .6), (f * .5, L), (.002, L + .01)], 5, .94, vscale=9., wraps=.02)
                pale(m)
                craft.rope(m, [(X, q, z - .045), (X, q, z + .004)], .0022, ROPE, sides=3, tail=False)


@piece('linen press', 'cloth rack', 'station', 'a weaver, a dyer, a binder: a day under the screw and it lies flat', 'cloth rack, crate (weight without a screw)', tops=())
def _(m):
    x = .36
    for i in (-1, 1):
        side(m, [(-.24, 0), (.24, 0), (.23, .06), (.09, .10), (-.09, .10), (-.23, .06)], i * x - .045, i * x + .045)
        wd(m, i * x - .038, i * x + .038, -.055, .055, .10, 1.40)
        post(m, i * x, 0, 1.40, 1.50, [(0, .036), (.2, .03), (.6, .042), (.95, .02), (1, .001)])
    wd(m, -x - .10, x + .10, -.075, .075, 1.18, 1.32, arris=.01)
    boards(m, -.33, .33, -.23, .23, .40, .455, 2)
    wd(m, -x - .08, x + .08, -.04, .04, .32, .40)
    for i in (-1, 1):
        bar(m, (i * (x + .06), -.05, .36), (i * (x + .06), .05, .36), .022, .05)
    z = .456                                                                               # folded lengths, each a little out of true
    for k, (cell, h) in enumerate((('linen', .035), ('blue', .030), ('linen', .032), ('red', .036), ('linen', .030))):
        u0, v0, u1, v1 = J.cloth.cells(J.CLOTH)[cell]
        w, d, o = .27 - .008 * k, .185 - .004 * (k % 3), .006 * math.sin(k * 4)
        A = [(-w, -d), (w, -d), (w, d), (-w, d)]
        lo = [(a + o, b, z + .001) for a, b in A]
        hi = [(a * .985 + o, b * .98, z + h) for a, b in A]
        mid = [(a * 1.012 + o, b * 1.015, z + h * .55) for a, b in A]
        for a, b in ((lo, mid), (mid, hi)):
            for i in range(4):
                j = (i + 1) % 4
                m.quad('cloth', a[i], a[j], b[j], b[i], [(.1 + .1 * i, 1 - v0 - .02), (.2 + .1 * i, 1 - v0 - .02), (.2 + .1 * i, 1 - v0 - .035), (.1 + .1 * i, 1 - v0 - .035)], .78 if b is mid else .95)
        m.quad('cloth', *hi, [(.1, .9 - v0), (.23, .9 - v0), (.23, .99 - v0), (.1, .99 - v0)], .95)
        z += h
    boards(m, -.32, .32, -.22, .22, z, z + .04, 2)
    wd(m, -.10, .10, -.10, .10, z + .04, z + .075)
    n = 26
    A = np.linspace(0, math.tau * 9, n * 2 + 1)
    prof = [(0, .030)] + [(.004 + k * .028 + d, r) for k in range(21) for d, r in ((0, .024), (.014, .033))] + [(.605, .030)]
    J.turned(m, (0, 0, z + .07), (0, 0, 1), prof, OAK, 'beam0', 8)
    J.turned(m, (0, 0, 1.335), (0, 0, 1), [(0, .055), (.05, .055), (.052, .03), (.06, .001)], OAK, 'beam0', 8)
    J.turned(m, (-.27, 0, 1.36), (1, 0, 0), [(0, .001), (.004, .016), (.05, .019), (.20, .013), (.34, .013), (.49, .019), (.536, .016), (.54, .001)], OAK, 'beam1', 7, cap=False)


@piece('weigh beam', 'cloth rack', 'station', 'a toll house, a tally house, a fish store: nothing passes unweighed', 'hanging scales (for a pinch, not for a sack)')
def _(m):
    side(m, [(-.24, 0), (.24, 0), (.22, .06), (.07, .11), (-.07, .11), (-.22, .06)], -.045, .045, TAR)
    wd(m, -.30, .30, -.04, .04, 0, .07, TAR)
    wd(m, -.04, .04, -.04, .04, .07, 1.62, TAR)
    for s in (-1, 1):
        bar(m, (0, s * .19, .07), (0, s * .03, .46), .034, .034, TAR, up=(1, 0, 0))
    post(m, 0, 0, 1.62, 1.72, [(0, .04), (.2, .028), (.6, .042), (.95, .02), (1, .001)], TAR)
    bar(m, (0, .03, 1.53), (0, -.13, 1.53), .035, .05, TAR)
    y = -.10
    craft.pin(m, (0, y - .03, 1.50), (0, y + .02, 1.50), .012, IRON, 'worn', 6)
    craft.bent(m, [(-.40, y, 1.455), (-.2, y, 1.475), (0, y, 1.49), (.2, y, 1.475), (.40, y, 1.455)], .018, .042, IRON, 'bar', arris=.002)
    bar(m, (0, y, 1.50), (.008, y, 1.60), .012, .006, BRONZE)
    for i, z in ((-1, .80), (1, .74)):
        x = i * .385
        for a in (0, math.tau / 3, 2 * math.tau / 3):
            bar(m, (x, y, 1.45), (x + .150 * math.cos(a + .5), y + .150 * math.sin(a + .5), z + .035), .007, .007, IRON)
        m.lathe('metal', (x, y, z), [(.001, 0), (.09, .004), (.150, .022), (.165, .040), (.158, .040), (.142, .028), (.08, .012), (.001, .010)], 14, 1., vscale=4., wraps=1)
        P, U, C, N = m.parts['metal'][-1]
        a, b = BRONZE.rows['plate']
        m.parts['metal'][-1] = (P, np.stack([U[..., 0], 1 - (a + (b - a) * (.2 + U[..., 1] % .5))], -1), C, N)
    for k, (r, h) in enumerate(((.05, .07), (.038, .055), (.028, .04))):                    # the town's stamped weights, chained to the post
        m2 = [(0, r), (h, r), (h + .006, r * .85), (h + .008, r * .3), (h + .03, r * .3), (h + .032, .001)]
        J.turned(m, (.385 + (-.07, .03, .08)[k], y + (.02, -.06, .05)[k], .757 + .01 * (k > 0)), (0, 0, 1), m2, BRONZE, 'worn', 8, cap=False)


# ---------------------------------------------------------------- seats
@piece('rush chair', 'chair', 'seat', 'a kitchen, a poor room, a workshop', 'chair (thirty-nine rooms had the same one)', front='+y', sit=((0, 0),), seat=.44, round=True)
def _(m):
    for i in (-1, 1):
        J.turned(m, (i * .205, .19, 0), (0, 0, 1), [(0, .015), (.05, .019), (.40, .020), (.455, .020), (.47, .012), (.475, .001)], OAK, 'beam0', 7)
        J.turned(m, (i * .175, -.18, 0), (i * .012, -.075, 1), [(0, .015), (.05, .019), (.86, .017), (.88, .011), (.91, .019), (.93, .012), (.935, .001)], OAK, 'beam1', 7)
        for z in (.14, .28):
            J.turned(m, (i * .180, -.19, z), (i * .065, 1, 0), [(0, .009), (.19, .013), (.385, .009)], OAK, 'beam0', 6, cap=False)
    for z in (.17, .30):
        J.turned(m, (-.205, .19, z), (1, 0, 0), [(0, .009), (.205, .013), (.41, .009)], OAK, 'beam0', 6, cap=False)
    for z, h in ((.58, .055), (.71, .06), (.84, .075)):
        y = -.18 - .075 * z
        craft.bent(m, [(-.178, y, z), (-.09, y - .020, z + .004), (0, y - .028, z + .006), (.09, y - .020, z + .004), (.178, y, z)], .012, h, OAK, 'beam0', arris=.004)
    s = np.linspace(-1, 1, 9)                                                               # four wedges of rush meet in the middle of the seat
    def at(u, v):
        x = u * (.212 + .012 * v) if v > 0 else u * (.212 + .012 * v)
        r = max(abs(u), abs(v))
        return (x, .005 + v * .200, .452 - .020 * (1 - r) ** .8 - (.018 if r > .99 else 0))
    a, b = J.fibre.rows()['cane']
    for k in range(4):
        G, U = [], []
        for p in np.linspace(0, 1, 6):
            G.append([at(*{0: (q * (1 - p), -1 + p), 1: (1 - p, q * (1 - p)), 2: (-q * (1 - p), 1 - p), 3: (-1 + p, -q * (1 - p))}[k]) for q in s])
            U.append([(q * (1 - p) * .11 + .3 * k, 1 - (a + (b - a) * (.05 + .55 * p))) for q in s])
        m.grid('fibre', G, U, .95)
        E = np.array([G[0], np.array(G[0]) * [1, 1, 0] + [0, 0, .405]])
        m.grid('fibre', E, [U[0], [(u, v - .02) for u, v in U[0]]], .75, flip=True)
    m.quad('fibre', at(-1, -1)[:2] + (.405,), at(-1, 1)[:2] + (.405,), at(1, 1)[:2] + (.405,), at(1, -1)[:2] + (.405,), [(0, .2), (0, .25), (.2, .25), (.2, .2)], .4)


@piece('panel chair', 'chair', 'seat', 'the head of a house, an office, whoever is being waited for', 'chair (thirty-nine rooms had the same one), fine chair', front='+y', sit=((0, .02),), seat=.45, round=True)
def _(m):
    for i in (-1, 1):
        post(m, i * .235, .205, .0, .64, [(0, .022), (.04, .024), (.10, .015), (.16, .024), (.34, .020), (.40, .024), (.62, .024), (.66, .015), (.82, .022), (.96, .018), (1, .018)], TAR)
        side(m, [(-.25, 0), (-.20, 0), (-.195, .46), (-.225, .98), (-.27, .98), (-.245, .46)], i * .235 - .022, i * .235 + .022, TAR)
        bar(m, (i * .235, .245, .655), (i * .235, -.22, .675), .052, .030, TAR, arris=.010)
        wd(m, i * .235 - .013, i * .235 + .013, -.21, .19, .07, .11, TAR)
        wd(m, i * .235 - .013, i * .235 + .013, -.21, .19, .37, .425, TAR)
    wd(m, -.22, .22, .195, .22, .07, .11, TAR)
    flat(m, arched(-.215, .215, .35, .425, .035), .198, .220, TAR)
    wd(m, -.22, .22, -.235, -.21, .07, .11, TAR)
    boards(m, -.262, .262, -.215, .240, .425, .452, 2, TAR)
    k = Mesh()
    panelled(k, -.213, .213, .47, .93, 0, 1, TAR, n=1, t=.024, rail=.055, stile=.045, arch=True)
    boards(k, -.213, .213, -.034, -.024, .47, .93, 2, TAR, along='z')
    for mat, rows in k.parts.items():                                                       # leant back with its posts
        for n, (P, U, C, N) in enumerate(rows):
            rows[n] = (P + np.stack([P[..., 0] * 0, -.200 - .058 * (P[..., 2] - .46), P[..., 2] * 0], -1), U, C, N)
    m.add(k)
    flat(m, [(-.265, .965), (.265, .965), (.24, 1.0), (.12, 1.035), (0, 1.045), (-.12, 1.035), (-.24, 1.0)], -.268, -.232, TAR)


@piece('turned stool', 'high stool', 'seat', 'a workbench or a counter', 'high stool (twenty-seven rooms had it), stool (a marsh stump)', front='+y', sit=((0, 0),), seat=.60, round=True)
def _(m):
    m.lathe('oak', (0, 0, .565), [(.001, 0), (.15, 0), (.172, .010), (.176, .024), (.165, .036), (.10, .030), (.001, .026)], 14, .95, vscale=2.4, wraps=1)
    P, U, C, N = m.parts['oak'][-1]
    m.parts['oak'][-1] = (P, np.stack([P[..., 0] / 2 + .3, OAK.v('board2', .5 + P[..., 1] / .4)], -1), C, N)
    for k in range(3):
        a = k * math.tau / 3 + math.pi / 2
        d = np.array([math.cos(a), math.sin(a), 0])
        J.turned(m, d * .20, -d * .095 + [0, 0, .57], [(0, .014), (.04, .017), (.12, .012), (.15, .019), (.30, .016), (.48, .020), (.53, .013), (.575, .013)], OAK, 'beam0', 7, cap=False)
        b = (a + math.tau / 3)
        e = np.array([math.cos(b), math.sin(b), 0])
        p, q = d * .168 + [0, 0, .19], e * .168 + [0, 0, .19]
        L = np.linalg.norm(q - p)
        J.turned(m, p, q - p, [(0, .008), (L / 2, .012), (L, .008)], OAK, 'beam1', 6, cap=False)


@piece('low bookrest table', 'end table', 'table', 'a sitter who reads or mends by one lamp', 'end table (twenty-six rooms had it)', tops=((.72, .40, .30, 0, None),))
def _(m):
    x, y = .36, .25
    for i in (-1, 1):
        for j in (-1, 1):
            post(m, i * x, j * y, 0, .56, [(0, .022), (.04, .026), (.10, .017), (.18, .028), (.55, .022), (.86, .017), (.90, .028), (1, .028)])
            wd(m, i * x - .029, i * x + .029, j * y - .029, j * y + .029, .56, .69)
        wd(m, i * x - .014, i * x + .014, -y, y, .585, .69)
        J.turned(m, (i * x, -y, .12), (0, 1, 0), [(0, .010), (y, .015), (2 * y, .010)], OAK, 'beam0', 6, cap=False)
    J.turned(m, (-x, 0, .12), (1, 0, 0), [(0, .010), (x, .015), (2 * x, .010)], OAK, 'beam0', 6, cap=False)
    wd(m, -x, x, y - .014, y + .014, .585, .69)
    wd(m, -x + .03, x - .03, -y - .016, -y + .010, .60, .682, beam=False)
    raised(m, -.26, .26, .612, .672, -y - .017, sink=.001, lift=.008, bev=.015)
    knob(m, 0, -y - .025, .642, .014)
    boards(m, -.46, .46, -.35, .35, .69, .72, 3)


# ---------------------------------------------------------------- measured, checked, drawn
def model(name):
    return 'GidFurn' + ''.join(w.capitalize() for w in name.replace("'", '').split())


def shorter(name, of, x, y=1., suits=None):
    """The same joinery made for less room: its posts and boards keep their heights, its length and depth do not."""
    p = PIECES[of]

    def make(m):
        q = Mesh()
        p['make'](q)
        for mat, rows in q.parts.items():
            for P, U, C, N in rows:
                n = N / [x, y, 1.]
                m._put(mat, P * [x, y, 1.], U, C, n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9))
    more = dict(p['more'])
    if 'sit' in more:
        more['sit'] = ((0., more['sit'][0][1] * y),) if x < .8 else more['sit']
        more['width'] = more['width'] * x
    PIECES[name] = {**p, 'make': make, 'suits': suits or p['suits'], 'tops': tuple((h, a * x, b * y, c * y, e) for h, a, b, c, e in p['tops']), 'more': more}


shorter('short cargo rack', 'cargo rack', .60, .80, 'a narrow hold')
shorter('small casks', 'lashed casks', .74, .74, 'a narrow hold: two half casks')
shorter('small cutting slab', 'cutting slab', .66, .84, 'a shed or a stair foot, where fish is cut')
shorter('small candle frame', 'candle frame', .66, .90, 'a chandler with one room')
shorter('small cooling rack', 'cooling rack', .66, .86, 'a kitchen or a smokehouse with little wall')
shorter('short counter', 'panelled counter', .64, .86, 'a shop of one room: the seller behind it, the buyer before it')
shorter('small linen press', 'linen press', .76, .84, 'a weaver or a dyer with one room')


ONLY_CUT_DOWN = {'panelled counter', 'candle frame', 'cutting slab', 'cargo rack', 'linen press'}      # no room holds these at full length, only the shorter ones made from them
for _name in ONLY_CUT_DOWN:
    del PIECES[_name]


def build(name):
    m = Mesh()
    PIECES[name]['make'](m)
    J.openness(m)
    b, T = backs(name, m)                       # a face whose back can be seen gets its second face; what is smaller is a joint met edge on
    seen = {i for i in b if np.linalg.norm(np.cross(T[i][1] - T[i][0], T[i][2] - T[i][0])) / 2 > .02}
    n = 0
    for k, rows in m.parts.items():
        for j, (P, UV, C, N) in enumerate(rows):
            i = [v - n for v in range(n, n + len(P)) if v in seen]
            n += len(P)
            if i:
                rows[j] = tuple(np.concatenate([a, a[i][:, ::-1] * f]) for a, f in ((P, 1), (UV, 1), (C, 1), (N, -1)))
    return m


def triangles(m):
    return np.concatenate([r[0] for rows in m.parts.values() for r in rows])


def cut(T, a, b):
    """The parts of triangles between two heights, as the points of each."""
    out = []
    for t in T[(T[..., 2].max(1) > a) & (T[..., 2].min(1) < b)]:
        p = list(t)
        for z, s in ((a, 1), (b, -1)):
            q = []
            for u, v in zip(p, p[1:] + p[:1]):
                du, dv = s * (u[2] - z), s * (v[2] - z)
                if du >= 0:
                    q.append(u)
                if du * dv < 0:
                    q.append(u + (v - u) * du / (du - dv))
            p = q
        if len(p) > 2:
            out.append(np.array(p)[:, :2])
    return out


BANDS = (0, .05, .3, .6, .9, 1.3, 1.9)
BEARS = None


def entry(name):
    """The piece as kits/core/furnish/table.json words one, measured off the model."""
    from shapely import MultiPoint, get_parts, unary_union
    held = json.loads((ROOT / 'kits/core/furnish/table.json').read_text())['pieces']
    q, m = PIECES[name], build(name)
    T = triangles(m)
    T = T - [0, 0, T[..., 2].min()]
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    h = float(hi[2])
    out = dict(form=f'made:gideon:{model(name)}', model=model(name), kind=q['kind'], suits=q['suits'], like=q['like'], made=f"tried: {q['tried']}", size=np.round(hi - lo, 3).tolist(),
               middle=np.round((lo + hi)[:2] / 2, 3).tolist(), front=q['front'], culture='imperial', wealth=[1, 3])
    B = [b for b in q['more'].get('bands', BANDS) if b == 0 or b < h - .02] + [round(h, 3)]
    if q['more'].get('in_fire'):
        out['in_fire'] = True                          # iron made to stand in a fire: kits/core/furnish/check.py lets it
    out['layers'] = []
    for a, b in zip(B, B[1:]):
        g = unary_union([MultiPoint(p).convex_hull.buffer(.006, quad_segs=1) for p in cut(T, a, b)], grid_size=1e-5).buffer(.02, quad_segs=1).buffer(-.02, quad_segs=1).simplify(.012)
        o = [np.round(np.array(p.exterior.coords)[:-1], 3).tolist() for p in get_parts(g) if p.area > .0004]
        if o:
            out['layers'].append(dict(z=[float(a), float(b)], outlines=o))
    out['tops'] = [dict(z=z, outline=[[-x, c - y], [x, c - y], [x, c + y], [-x, c + y]], head=head) for z, x, y, c, head in q['tops']]
    if q['kind'] in ('table', 'shelf', 'station'):
        out['use'] = [dict(side='-y', stand=[0., round(float(lo[1]) - STAND, 3)])]
    if q['kind'] == 'table' and 'bears' in held[q['like']]:
        out['bears'] = held[q['like']]['bears']
    if q['kind'] == 'seat':
        s = 1 if q['front'] == '+y' else -1
        e = round(s * (float(hi[1] if s > 0 else -lo[1]) + REACH), 3)
        at = [list(p) for p in q['more']['sit']]
        out['sit'] = dict(z=q['more']['seat'], at=at, faces=q['front'])
        out['enter'] = [dict(side=q['front'], stand=[p[0], e]) for p in at]
        if q['more'].get('round'):
            out['enter'] += [dict(side='+x', stand=[round(float(hi[0]) + REACH, 3), 0.]), dict(side='-x', stand=[round(float(lo[0]) - REACH, 3), 0.])]
    out['triangles'] = int(m.count)
    out['digest'] = hashlib.sha1(np.round(T, 3).tobytes()).hexdigest()[:12]
    return name, out, len(m.parts)


def backs(name, m=None):
    """Triangles whose back somebody could see, from eyes all round the piece, a wall behind what hangs or stands against one: lite.faces.backs."""
    from lite.faces import backs as find
    m, q = m or build(name), PIECES[name]
    T = triangles(m)
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    base = 1.55 if q['kind'] == 'hung' else 0.
    eyes = [(r * math.cos(a), r * math.sin(a), z - base) for r in (1.2, 1.9) for z in (.9, 1.35, 1.75) for a in np.linspace(0, math.tau, 20, endpoint=False)]
    eyes = [e for e in eyes if not (q['kind'] == 'hung' and e[1] > lo[1] - .15)]
    n = len(T)
    if q['kind'] == 'hung':
        y = hi[1] + .001
        T = np.concatenate([T, [[(-4, y, -3), (4, y, -3), (4, y, 4)], [(-4, y, -3), (4, y, 4), (-4, y, 4)]]])
    else:
        T = np.concatenate([T, [[(-4, -4, 0), (4, -4, 0), (4, 4, 0)], [(-4, -4, 0), (4, 4, 0), (-4, 4, 0)]]])
    thin = np.concatenate([np.full(len(r[0]), k in J.TWO) for k, rows in m.parts.items() for r in rows])      # their material shows both sides
    return [i for i in find(T, eyes) if i < n and not thin[i]], T


def write():
    from multiprocessing import Pool
    with Pool(4) as p:
        R = p.map(entry, PIECES)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(dict(about="Gideon's own furniture, measured off its models by cities/gideon/interior/furniture.py. `like`: the held piece whose place it takes; `made`: what was tried first.",
                                   city='Gideon', by='cities/gideon/interior/furniture.py', pieces={n: e for n, e, _ in R}), separators=(',', ':')).replace('},"', '},\n"') + '\n')
    for n, e, k in R:
        print(f"{n:22} {e['triangles']:5} triangles {k} sheets  {e['size']}{'   OVER' if e['triangles'] > 4000 else ''}")


def show(out, names=None, cols=4, cell=(2.1, 2.0), px=520, lens=55):
    """Pieces on one floor by one lamp and a window: each alone, larger than it will ever be seen."""
    from lite.inside import Inside
    from PIL import Image
    J.draw()
    names = names or list(PIECES)
    s = Inside(J.SKINS, J.SHEETS, (), ambient=.55)
    s.hard, s.both = {'cloth'}, s.both | J.TWO
    f = Mesh()
    f.quad('slab', (-60, -9, 0), (60, -9, 0), (60, 2, 0), (-60, 2, 0), None, .9)
    s.piece('floor', f.merged())
    s.place('floor')
    pics = []
    for i, n in enumerate(names):
        m = build(n)
        s.piece(n, m.merged())
        lo, hi = m.bounds()
        q = PIECES[n]
        x, z = i * 6. - 40, .5 if q['kind'] == 'hung' else 0
        s.place(n, (x, 0, z), math.pi + .5 if q['front'] == '+y' else .5)
        s.lamp((x - 1.3, -1.8, 2.5), (1., .84, .64), 95, .22)
        s.lamp((x + 1.9, -.9, 2.1), (.80, .88, 1.), 42, .5)
        r = np.linalg.norm(hi - lo)
        c = np.array([x, 0, z + (lo[2] + hi[2]) / 2])
        d = r * lens / 36 * 1.02
        p = Path(out).with_suffix(f'.{i}.jpg')
        s.shoot(p, c + [0, -d, d * .32], c, lens, (px, px), 40, .75)
        pics.append(Image.open(p).copy())
        p.unlink()
    sheet = Image.new('RGB', (cols * px, -(-len(pics) // cols) * px))
    for i, p in enumerate(pics):
        sheet.paste(p, (i % cols * px, i // cols * px))
    sheet.save(out, quality=88)


SOLID = dict(metal='metal', cloth='cloth', fibre='cloth', slab='stone')


def export(folder, names=None):
    """The models and their sheets as the game reads them: every piece, or the ones named."""
    from lite import dds, nif
    J.draw()
    folder, held, rows, used = Path(folder), json.loads(OUT.read_text())['pieces'], [], set()
    for n in names or PIECES:
        m = build(n)
        used |= set(m.merged())
        # what is walked into: each outline of the measured table, stood up over its own height
        hulls = [[(x, y, z) for x, y in o for z in L['z']] for L in held[n]['layers'] for o in L['outlines'] if len(o) > 2]
        rows.append(dict(path=folder / 'meshes/Argonia/Gideon' / f'{model(n)}.nif', name=model(n), parts=m.merged(), hulls=hulls))
    looks = {k: dict(sheet=f'furn_{k}', gloss=float(v[2]), spec=float(v[3]), solid=SOLID.get(k, 'wood'), two=k in J.TWO) for k, v in J.SKINS.items()}
    n = nif.write(rows, 'Argonia\\Gideon', looks)
    to = folder / 'textures/Argonia/Gideon'
    for f in dds.pack(J.SHEETS, to, sorted(used)):          # the city's own sheets have some of these names
        (to / f).replace(to / f'furn_{f}')
    return n


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--show']:
        show(a[1], [n for n in PIECES if any(w in n for w in a[2:])] if a[2:] else None)
    elif a[:1] == ['--export']:
        export(a[1], [n for n in PIECES if any(w in n for w in a[2:])] if a[2:] else None)
    elif a[:1] == ['--backs']:
        for n in PIECES:
            b, T = backs(n)
            if b:
                print(n, len(b), 'faces seen from behind, first at', np.round(T[b[:3]].mean(1), 2).tolist())
    else:
        write()
