"""What a garrison, a keeper or a salvager sleeps on and eats at, where nothing held looks right: cots and bunks with their bedding made, and the gear that lifts a portcullis."""
import math
import numpy as np
from looks import B, F, I, W, WH, WV                                              # noqa: F401
from lite import craft, drape, hoist, joinery
from lite.mesh import Mesh
from vault import block, rnd
from stone import rod
GREY, RUST_, SEA = (.34, .33, .30), (.52, .20, .14), (.20, .33, .33)


def cot(seed=0, col=(.34, .33, .30), stripe=(.52, .20, .14)):
    """A made-up cot: a frame of hewn rails on turned feet, its tick, sheet and army blanket with a red stripe."""
    m = Mesh(); w, l = .92, 2.02
    for x in (-w/2+.05, w/2-.05):
        craft.member(m, (x, -l/2+.05, .30), (x, l/2-.05, .30), .07, .13, W, 'beam1', seed=seed, col=.8)
        for y in (-l/2+.06, l/2-.06): joinery.turn(m, (x, y, 0), (0, 0, 1), joinery.FINIALS['stack'], W, r=.055, h=.26, sides=8); joinery.finial(m, (x, y, .36), (0, 0, 1), W, 'knob', r=.05, h=.30 if y > 0 else .12)
    for y in (-l/2+.06, l/2-.06): craft.member(m, (-w/2, y, .31), (w/2, y, .31), .06, .12, W, 'beam0', seed=seed+1, col=.8)
    for z in (.50, .62): craft.member(m, (-w/2+.05, l/2-.06, z), (w/2-.05, l/2-.06, z), .03, .08, W, 'board1', seed=seed+2, col=.85)
    drape.bed(m, (0, 0, .375), l-.16, w-.03, WV, col=col, yaw=math.pi/2, seed=seed, stripes=[(.12, .17, stripe), (.20, .22, stripe)]); m.solid((0, 0, .26), (w, l, .52)); return m


def bunkbed(seed=0, col=GREY, stripe=RUST_, made=(True, True)):
    """Two army bunks one over the other, their back to a wall at y = 0, standing out to -y: squared posts with a turned knob, a board with a number, ladder rungs, each bed as its man left it."""
    m = Mesh(); g = rnd(seed, 601); L, D, H = 2.16, .98, 1.92; y = -D/2
    for x in (-L/2+.05, L/2-.05):
        for s in (-1, 1): craft.member(m, (x, y+s*(D/2-.05), 0), (x, y+s*(D/2-.05), H), .10, .10, W, 'beam0', seed=seed+int(x*9+s*4), col=.84); joinery.finial(m, (x, y+s*(D/2-.05), H), (0, 0, 1), W, 'knob', r=.058, h=.13)
        for z in (.52, .74, 1.50, 1.72): craft.member(m, (x, y-D/2+.07, z), (x, y+D/2-.07, z), .032, .15, W, 'board1', seed=seed+int(z*30), col=.86)
        m.solid((x, y, H/2), (.1, D, H))
    for k, z in enumerate((.30, 1.26)):
        for s in (-1, 1): craft.member(m, (-L/2+.06, y+s*(D/2-.045), z), (L/2-.06, y+s*(D/2-.045), z), .05, .17, W, 'board0', seed=seed+k*3+s, col=.88); [joinery.peg(m, (q*(L/2-.05), y-D/2-.002, z), (0, -1, 0), .014, W) for q in (-1, 1)]
        for i in range(7): x = -L/2+.20+i*(L-.40)/6; craft.member(m, (x, y-D/2+.05, z+.05), (x, y+D/2-.05, z+.05), .22, .026, W, f'board{i % 4}', seed=i, col=.7)
        if made[k]: drape.bed(m, (0, y, z+.07), L-.24, D-.20, WV, col=np.array(col)*g.uniform(.85, 1.2), yaw=0., seed=seed*3+k, tick_h=.12, over=.16, stripes=[(.12, .17, stripe), (.20, .22, stripe)])
        m.solid((0, y, z+.04), (L, D, .18))
    for q in (-1, 1): craft.member(m, (.66+q*.16, y-D/2-.06, .0), (.66+q*.16, y-D/2-.02, 1.42), .045, .055, W, 'beam1', seed=q+3, col=.84)
    for z in (.30, .58, .86, 1.12): rod(m, (.46, y-D/2-.045, z), (.86, y-D/2-.045, z), .017, W, 'edge', sides=6)
    return m


def seabed(seed=0, w=1.15, l=2.1, col=SEA, stripe=(.80, .72, .55)):
    """A bed with a head of turned rails, painted once, for a home and not a barrack."""
    m = Mesh(); paint = np.array([.62, .74, .70])
    for y, h in ((-l/2+.06, .62), (l/2-.06, 1.08)):
        for x in (-w/2+.05, w/2-.05): joinery.turn(m, (x, y, 0), (0, 0, 1), joinery.BALUSTERS['vase'], WH, r=.062, h=h, sides=10, col=paint); joinery.finial(m, (x, y, h), (0, 0, 1), WH, 'bud', r=.06, h=.20, col=paint)
        craft.member(m, (-w/2+.05, y, h-.07), (w/2-.05, y, h-.07), .05, .08, WH, 'beam1', seed=seed, col=paint); n = 6
        for i in range(1, n): joinery.turn(m, (-w/2+.05+(w-.1)*i/n, y, .34), (0, 0, 1), joinery.BALUSTERS['spindle'], WH, r=.022, h=h-.45, sides=6, col=paint)
        craft.member(m, (-w/2+.05, y, .33), (w/2-.05, y, .33), .05, .13, WH, 'beam1', seed=seed+1, col=paint)
    for x in (-w/2+.05, w/2-.05): craft.member(m, (x, -l/2+.06, .33), (x, l/2-.06, .33), .05, .14, WH, 'beam0', seed=seed+2, col=paint)
    drape.bed(m, (0, 0, .405), l-.22, w-.03, WV, col=col, yaw=math.pi/2, seed=seed, stripes=[(.10, .13, stripe), (.16, .24, stripe), (.27, .30, stripe)]); m.solid((0, 0, .28), (w, l, .56)); return m


def gatewinch(w=2.7, high=3.1, seed=0):
    """What lifts the portcullis, in the room over it: a slot in the floor with the grille's head in it, two posts and a beam with grooved wheels, chains down to the grille, and a drum between the posts with its handspikes."""
    m = Mesh(); v = (I.v('strap', 0), I.v('strap', 1))
    for s in (-1, 1): x = s*(w/2+.22); craft.member(m, (x, 0, 0), (x, 0, high), .28, .30, W, 'beam0', seed=s+4, col=.70); block(m, (x, 0, -.02), (.50, .56, .20), arris=.04, seed=s+2, skip='b'); craft.hoop(m, (x, 0, 1.02), (0, 0, 1), .28, .30, .09, I, 'strap'); [joinery.bracket(m, (x-s*.14, 0, high-.02), (-s, 0, 0), W, .55, .60, thick=.16, kind='ogee', col=.66)]; m.solid((x, 0, high/2), (.3, .3, high))
    craft.member(m, (-w/2-.5, 0, high+.14), (w/2+.5, 0, high+.14), .30, .32, W, 'beam1', seed=6, col=.68)
    block(m, (0, .34, 0), (w, .16, .13), arris=.03, seed=7, skip='b'); block(m, (0, -.34, 0), (w, .16, .13), arris=.03, seed=8, skip='b'); m.quad('iwearth', (-w/2+.05, -.26, .01), (w/2-.05, -.26, .01), (w/2-.05, .26, .01), (-w/2+.05, .26, .01), None, .05); m.solid((0, 0, .06), (w, .84, .13))
    for i in range(9): x = -w/2+.15+(w-.3)*i/8; m.beam('iwmetal', (x, 0, .0), (x, 0, .62), .07, .024, uvrow=v, up=(0, 1, 0))
    for z in (.30, .58): m.beam('iwmetal', (-w/2+.1, -.02, z), (w/2-.1, -.02, z), .08, .026, uvrow=v, up=(0, 1, 0), ends=True)
    for s in (-1, 1): x = s*w*.32; hoist.sheave(m, (x, 0, high-.28), (1, 0, 0), .20, .09, I, 'bar'); [craft.member(m, (x+q*.09, 0, high-.30), (x+q*.09, 0, high+.02), .03, .12, I, 'strap', arris=.004) for q in (-1, 1)]; craft.chain(m, [(x, .20, z) for z in np.linspace(high-.28, .62, 14)], I, 'bar', .11, .012); craft.chain(m, [(x, -.20, z) for z in np.linspace(high-.28, 1.22, 11)], I, 'bar', .11, .012); [craft.turned(m, (x-.10, -.06, 1.08), (1, 0, 0), [(0, .20), (.20, .20)], I, 'bar', 10)]
    craft.turned(m, (-w/2-.05, -.06, 1.06), (1, 0, 0), [(0, .13), (.10, .15), (.14, .13), (w-.04, .13), (w, .15), (w+.1, .13)], W, 'beam1', 12, .8)
    for s in (-1, 1):
        for k in range(4): a = k*math.pi/2+.35; x = s*(w/2-.22); craft.turned(m, (x, -.06+.12*math.cos(a), 1.06+.12*math.sin(a)), (0, math.cos(a), math.sin(a)), [(0, .030), (.45, .026), (.62, .034), (.66, .02)], W, 'edge', 7)
    m.solid((0, -.06, 1.06), (w-.2, .5, .5)); return m


def mess(long=3.4, seed=0):
    """The one table a company eats at, planks on sawn trestles, with a form down each side. Its top is at .775."""
    m = Mesh(); g = rnd(seed, 611); W_ = .84; n = 3
    for i in range(n): y = -W_/2+(i+.5)*W_/n; joinery.plank(m, (-long/2+g.uniform(-.03, .04), y, .745), (long/2+g.uniform(-.04, .03), y, .745), W_/n-.006, .058, W, seed=seed+i, col=g.uniform(.74, .95))
    for x in (-long/2+.45, 0, long/2-.45):
        for s in (-1, 1): craft.member(m, (x+s*.03, -s*W_*.48, 0), (x+s*.03, s*W_*.34, .70), .10, .08, W, 'beam1', seed=int(x*7)+s+30, col=.72)
        craft.member(m, (x, -W_*.44, .67), (x, W_*.44, .67), .10, .08, W, 'beam0', seed=int(x*5)+40, col=.72); joinery.peg(m, (x-.08, 0, .36), (-1, 0, 0), .016, W)
    craft.member(m, (-long/2+.30, 0, .36), (long/2-.30, 0, .36), .07, .11, W, 'beam1', seed=7, col=.72); m.solid((0, 0, .39), (long, W_, .77))
    for s in (-1, 1):
        y = s*(W_/2+.38); joinery.plank(m, (-long/2+.12, y, .42), (long/2-.12, y, .42), .29, .06, W, seed=s+9, col=.84); [joinery.plank(m, (x, y, 0), (x, y, .39), .24, .05, W, up=(1, 0, 0), seed=int(x*3)+20, col=.74) for x in (-long/2+.5, long/2-.5)]; m.solid((0, y, .23), (long-.2, .29, .46))
    return m
