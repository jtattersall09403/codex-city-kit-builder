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
    from tower import facing
    m = Mesh(); v = (I.v('strap', 0), I.v('strap', 1))
    for s in (-1, 1): x = s*(w/2+.22); craft.member(m, (x, 0, 0), (x, 0, high), .28, .30, W, 'beam0', seed=s+4, col=.70); block(m, (x, 0, -.02), (.50, .56, .20), arris=.04, seed=s+2, skip='b'); [joinery.bracket(m, (x-s*.14, 0, high-.02), (-s, 0, 0), W, .55, .60, thick=.16, kind='ogee', col=.66)]; m.solid((x, 0, high/2), (.3, .3, high))
    craft.member(m, (-w/2-.5, 0, high+.14), (w/2+.5, 0, high+.14), .30, .32, W, 'beam1', seed=6, col=.68)
    [block(m, (-w/2+(i+.5)*w/5, s_*.35, -.05), (w/5-.008, .22, .18), arris=.032, jag=.006, seed=i+7*(s_ > 0), skip='b', col=(.82+.05*((i*3+s_) % 5))) for i in range(5) for s_ in (-1, 1)]; [block(m, (s_*(w/2+.06), 0, -.05), (.14, .50, .18), arris=.032, seed=17+s_, skip='b') for s_ in (-1, 1)]
    for s_ in (-1, 1):                                                       # the slot goes down between two faces of cut stone, dark at the foot
        q_ = Mesh(); facing(q_, 'iwstone', [(-w/2, 0, -1.5), (w/2, 0, -1.5), (w/2, 0, .02), (-w/2, 0, .02)], (0, -1, 0), None, .5); __import__('stone').faced(q_, lambda P: (P[:, 0], P[:, 2], -P[:, 1]), lambda s, z, d: np.column_stack((s, -np.asarray(d), z)), 31+s_, tol=.01, col=.62, proud=(.008, .020)); m.add(q_, (0, s_*.26, 0), 0 if s_ > 0 else math.pi)
    m.quad('iwearth', (-w/2, -.27, -1.5), (w/2, -.27, -1.5), (w/2, .27, -1.5), (-w/2, .27, -1.5), None, .04); [facing(m, 'iwstone', [(s_*w/2, -.27, -1.5), (s_*w/2, .27, -1.5), (s_*w/2, .27, .02), (s_*w/2, -.27, .02)], (-s_, 0, 0), None, .3) for s_ in (-1, 1)]; [craft.hoop(m, (s_*(w/2+.22), 0, z_), (0, 0, 1), .28, .30, .06, I, 'strap', col=.9) for s_ in (-1, 1) for z_ in (.34, 1.52)]; m.solid((0, 0, .06), (w, .84, .13))
    for i in range(9): x = -w/2+.15+(w-.3)*i/8; m.beam('iwmetal', (x, 0, .0), (x, 0, .62), .07, .024, uvrow=v, up=(0, 1, 0))
    for z in (.30, .58): m.beam('iwmetal', (-w/2+.1, -.02, z), (w/2-.1, -.02, z), .08, .026, uvrow=v, up=(0, 1, 0), ends=True)
    [craft.turned(m, (-w/2+.15+(w-.3)*i/8, -.034, z), (0, -1, 0), [(0, .022), (.012, .018), (.018, .004)], I, 'worn', 7) for i in range(9) for z in (.30, .58)]; [craft.turned(m, (-w/2+.15+(w-.3)*i/8, 0, .61), (0, 0, 1), [(0, .046), (.016, .050), (.034, .046), (.045, .02)], I, 'plate', 8, .9) for i in range(9)]
    for s in (-1, 1): x = s*w*.32; wheel(m, (x, 0, high-.28), .215); [craft.member(m, (x+q*.09, 0, high-.30), (x+q*.09, 0, high+.02), .03, .12, I, 'strap', arris=.004) for q in (-1, 1)]; craft.chain(m, [*[(x, .19, z) for z in np.linspace(.60, high-.28, 14)], *[(x, .19*math.cos(v), high-.28+.19*math.sin(v)) for v in np.linspace(.4, math.pi-.4, 5)], *[(x, -.19, z) for z in np.linspace(high-.28, 1.20, 11)]], I, 'bar', .12, .015); craft.turned(m, (x-.10, -.06, 1.08), (1, 0, 0), [(0, .150), (.20, .150)], W, 'beam0', 12, .6); craft.rope(m, [(x-.095+.19*t, -.06+.163*math.cos(t*14*math.pi), 1.08+.163*math.sin(t*14*math.pi)) for t in np.linspace(0, 1, 85)], .0165, F, sides=5, tail=False, col=.8)
    craft.turned(m, (-w/2-.05, -.06, 1.06), (1, 0, 0), [(0, .13), (.10, .15), (.14, .13), (w-.04, .13), (w, .15), (w+.1, .13)], W, 'beam1', 12, .8)
    for s in (-1, 1):
        for k in range(4): a = k*math.pi/2+.35; x = s*(w/2-.22); craft.turned(m, (x, -.06+.12*math.cos(a), 1.06+.12*math.sin(a)), (0, math.cos(a), math.sin(a)), [(0, .030), (.24, .026), (.36, .034), (.40, .02)], W, 'edge', 7)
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


CLOTHS = ((.86, .80, .66), (.80, .74, .62), (.34, .44, .50), (.56, .26, .18), (.46, .46, .28), (.72, .62, .44))


def washing(m, a, b, n=5, seed=0, sag=.22, long=(.5, .95), wide=(.45, .85), ends=True):
    """Washing on a rope from a to b: each cloth hangs in its own folds from two pegs or three, some with a worn border. ends: an iron eye where the rope is made fast."""
    g = rnd(seed, 54); a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b-a)); u = (b-a)/L; at = lambda t: a+(b-a)*t-[0, 0, sag*4*t*(1-t)]; craft.rope(m, craft.sag(a, b, sag, 9), .010, F); t = .07; i = 0
    if ends: [rod(m, p-u*s*.10, p+u*s*.05, .013) for p, s in ((a, 1), (b, -1))]
    while i < n and t < .92:
        w = g.uniform(*wide)/L; e = min(t+w, .97); c = np.array(CLOTHS[int(g.integers(6))])*g.uniform(.8, 1.1); band = np.array(CLOTHS[int(g.integers(6))])*.8 if g.random() < .45 else None; p, q = at(t)-[0, 0, .012], at(e)-[0, 0, .012]
        drape.curtain(m, p, q, g.uniform(*long), WV, col=tuple(c), folds=g.uniform(2.6, 4.2), deep=.035, seed=int(g.integers(999)), row='linen' if g.random() < .6 else 'wool', band=None if band is None else tuple(band)); k = 3 if w*L > .6 else 2
        for j in range(k): x = p+(q-p)*(.03+.94*j/(k-1)); craft.member(m, x+[0, 0, .045], x-[0, 0, .055], .020, .026, W, 'edge', seed=j, col=1.05)
        t = e+g.uniform(.04, .16)/L+max(0, (.90-e)/max(1, n-i)-w); i += 1
    return m


def rug(w=1.3, l=2.1, seed=0, col=(.46, .17, .12), stripes=((.05, .10, (.70, .58, .36)), (.13, .18, (.14, .20, .22)), (.21, .25, (.70, .58, .36)), (.28, .38, (.58, .30, .14)), (.41, .45, (.70, .58, .36)), (.48, .53, (.14, .20, .22)), (.72, .76, (.70, .58, .36)), (.80, .90, (.14, .20, .22)), (.95, 1.01, (.70, .58, .36)))):
    """A woven rug on a floor, its stripes at both ends, its warp knotted in a fringe, rucked here and there. Long in y; its middle is the origin."""
    m = Mesh(); g = rnd(seed, 631); nr = max(12, round(l/.030)); nc = max(8, round(w/.044)); k = g.uniform(-.3, .3)*l          # thick weft beaten down row on row: every row a ridge, every stitch its own colour
    def at(x, y, up): return np.stack((x+.012*np.sin(5*y+seed), y, .022+.006*np.sin(3.1*y+1.3*x+seed)+.005*np.sin(7*x+2*y+seed*2)+.026*np.exp(-((y-k-.25*x)/.08)**2)*np.clip(x/w+.5, 0, 1)+up), -1)
    Y_ = np.linspace(-l/2, l/2, nr+1); X_ = np.linspace(-w/2, w/2, nc+1); xm, ym = (X_[1:]+X_[:-1])/2, (Y_[1:]+Y_[:-1])/2; CX, CY = np.meshgrid(xm, ym); d = (l/2-np.abs(CY))/(l*.5); tint = np.broadcast_to(np.array(col), CX.shape+(3,)).copy()
    for a, b, c in stripes: tint[(d >= a) & (d <= b)] = c
    bx = np.abs(((CX/w+.5)*4 % 1)-.5)*2
    for y0 in np.linspace(-l*.27, l*.27, 3): v_ = np.round(np.abs(CY-y0)/.04)*.04/.15; tint[(v_+bx < 1.05) & (np.abs(CY-y0) < .15)] = np.array(stripes[0][2])*.96; tint[(v_+bx < .55) & (np.abs(CY-y0) < .15)] = np.array(stripes[1][2])
    sd = w/2-np.abs(CX); bd = min(.15, w*.13); T_2 = np.array(stripes[0][2]); D_2 = np.array(stripes[1][2]); in_ = (sd < bd) & (np.abs(CY) < l/2-.10)          # a border up each side: a dark band between two pale lines, lozenges in it
    tint[in_] = D_2; tint[in_ & ((np.abs(sd-bd) < .024) | (sd < .024))] = T_2*.95; tint[in_ & (np.abs(sd-bd*.52)/(bd*.30)+np.abs(((CY/.17+.5) % 1)-.5)*2 < .95)] = np.array(col)*1.15
    tint[:, (0, -1)] = np.array(stripes[1][2])*.9; tint = tint*g.uniform(.84, 1.10, (nr, 1, 1))*g.uniform(.92, 1.06, (nr, nc, 1))*(1-.14*np.exp(-(CX/(.3*w))**2))[..., None]
    PX, PY = np.meshgrid(X_, Y_); LOW = at(PX, PY, -.004); HIGH = at(PX[:-1], (PY[:-1]+PY[1:])/2, .007); T_, U_, C_ = [], [], []; v0, v1 = WV.v('wool', .08), WV.v('wool', .92)
    for a_, b_, sh_ in ((LOW[:-1], HIGH, .80), (HIGH, LOW[1:], 1.)):
        q = np.stack((a_[:, :-1], a_[:, 1:], b_[:, 1:], b_[:, :-1]), 2).reshape(-1, 4, 3); u = np.broadcast_to(X_/.45, (nr, nc+1)); va = np.broadcast_to(np.linspace(v0, v1, 6)[np.arange(nr) % 5][:, None], (nr, nc)); vb = va+(v1-v0)/10; uv = np.stack((np.stack((u[:, :-1], va), -1), np.stack((u[:, 1:], va), -1), np.stack((u[:, 1:], vb), -1), np.stack((u[:, :-1], vb), -1)), 2).reshape(-1, 4, 2); ix = np.array([[0, 1, 2], [0, 2, 3]]); T_.append(q[:, ix].reshape(-1, 3, 3)); U_.append(uv[:, ix].reshape(-1, 3, 2)); C_.append(np.repeat(np.repeat(tint.reshape(-1, 3)*sh_, 2, 0)[:, None], 3, 1))
    m.tris('iwweave', np.concatenate(T_), np.concatenate(U_), np.clip(np.concatenate(C_), 0, 1.1)); ny = nr+1; P = LOW+[0, 0, .004]; Y = PY
    for s in (0, -1): drape._fray(m, P[s], np.array([0, -1. if s == 0 else 1., -.05]), WV, np.array([.74, .66, .48]), g, .11, out=np.array([0, 0, 1.]))
    for s in (0, -1): Q = P[:, s]; m.grid('iwweave', np.stack((Q, Q*[1, 1, 0])), np.stack((np.stack((Y[:, 0]/2, np.full(ny, WV.v('wool', .1))), -1), np.stack((Y[:, 0]/2, np.full(ny, WV.v('wool', .14))), -1))), .35, True)
    return m


def banner(w=.95, drop=1.75, seed=0, col=(.42, .10, .08), band=(.66, .52, .26)):
    """A garrison's old colours on a turned staff, held off the wall at y = 0 by two irons: heavy wool gone dull, a gold border, its foot in rags."""
    m = Mesh(); y = -.12; craft.turned(m, (-w/2-.16, y, 0), (1, 0, 0), [(0, .01), (.03, .038), (.07, .022), (.10, .020), (w+.22, .020), (w+.25, .022), (w+.29, .038), (w+.32, .01)], W, 'beam1', 8, .9); [rod(m, (x, .03, .02), (x, y, .0), .012) for x in (-w/2-.02, w/2+.02)]
    drape.curtain(m, (-w/2, y, -.03), (w/2, y, -.03), drop, WV, col=col, folds=2.6, deep=.03, seed=seed, band=band, rings=F, out=(0, -1, 0)); return m


def strung(n=7, long=(.25, .62), wide=.55, seed=0):
    """Cords from a beam with what somebody has threaded on them: net floats, shells with a hole in them, a bottle's neck, a bunch of dried weed at the foot. z = 0 is the beam's underside."""
    m = Mesh(); g = rnd(seed, 653)
    for i in range(n):
        x, y = (i-(n-1)/2)*wide/max(1, n-1)+g.uniform(-.02, .02), g.uniform(-.05, .05); L = g.uniform(*long); craft.rope(m, [(x, y, .03), (x+.004, y, -L*.5), (x, y+.004, -L)], .005, F, sides=4, tail=False, col=.9); z = -.07
        while z > -L+.05:
            k = int(g.integers(3)); c = (np.array([1.5, 1.42, 1.25]), np.array([.86, .66, .44]), np.array([1.2, .86, .70]))[k]*g.uniform(.8, 1.1); pr = ([(0, .006), (.012, .030), (.020, .034), (.028, .012)], [(0, .014), (.012, .030), (.046, .030), (.058, .014)], [(0, .004), (.014, .020), (.034, .027), (.050, .010)])[k]; craft.turned(m, (x, y, z), (g.uniform(-.25, .25), g.uniform(-.25, .25), -1), pr, W if k == 1 else B if k == 2 else craft.Stock('iwdress', {q: (0., .5) for q in W.rows}, 4.2, 'stone'), 'beam0' if k != 2 else 'worn', 8, c); z -= g.uniform(.075, .15)
        craft.turned(m, (x, y, -L), (0, 0, -1), [(0, .006), (.03, .022), (.10, .030), (.15, .008)], W, 'edge', 7, np.array([.62, .58, .36]))
    return m


def hungcage(r=.44, h=1.25, drop=.8, seed=0, tilt=.0):
    """A beast's travelling cage slung on a chain: hoops and ribs of flat iron, every crossing riveted, a domed head drawn into a ring, a plate for its floor. z = 0 is the hook it hangs from; it hangs `drop` lower."""
    from watch import strap, ironring
    m = Mesh(); g = rnd(seed, 651); z1 = -drop-.30; z0 = z1-h; n = 10; rad = lambda q: np.array([q[0], q[1], .001]); craft.chain(m, [(0, 0, z) for z in np.linspace(.0, -drop, max(3, int(drop/.10)))], I, 'bar', .19, .034)
    [craft.bent(m, [(.115*math.cos(v), 0, -drop-.06+.115*math.sin(v)) for v in np.linspace(0, math.tau, 21)], .052, .052, I, 'bar', up=(0, 1, 0), arris=.016)]; craft.turned(m, (0, 0, -drop-.26), (0, 0, 1), [(0, .11), (.03, .13), (.07, .07), (.12, .03)], I, 'plate', 10)
    for i in range(n):
        a = math.tau*i/n; D = np.array([math.cos(a), math.sin(a), 0]); Q = [D*r+[0, 0, z0], D*r+[0, 0, z1-.28]]+[D*r*math.cos(v)+[0, 0, z1-.28+.28*math.sin(v)] for v in np.linspace(.3, 1.35, 4)]; strap(m, Q, .042, .014, lambda q: np.array([q[0], q[1], .001+max(0, q[2]-z1+.28)*1.6]), g.uniform(.75, 1.05))
        for z in (z0+.03, z0+h*.38, z1-.30): craft.turned(m, D*(r+.016)+[0, 0, z], D, [(0, .017), (.010, .013), (.014, .003)], I, 'worn', 6)
    for z, w in ((z0+.03, .07), (z0+h*.38, .05), (z1-.30, .06)): strap(m, [(math.cos(a)*(r+.014), math.sin(a)*(r+.014), z) for a in np.linspace(0, math.tau, 21)], w, .013, rad, g.uniform(.8, 1.))
    craft.turned(m, (0, 0, z0-.01), (0, 0, 1), [(0, r*.98), (.02, r*1.01), (.03, r*.98)], I, 'plate', 20, .8); m.solid((0, 0, (z0+z1)/2), (r*1.5, r*1.5, h)); return m


def wheel(m, at, R=.22, wide=.10, stock=None):
    """A chain wheel on an axle along x: two rims with a groove between them, six spokes, a boss with a pinned axle."""
    st = stock or I; x, y, z = at; craft.turned(m, (x-wide/2, y, z), (1, 0, 0), [(0, R*.84), (.002, R), (.020, R*1.02), (.034, R*.88), (wide-.034, R*.88), (wide-.020, R*1.02), (wide-.002, R), (wide, R*.84), (wide-.012, R*.80), (.012, R*.80), (0, R*.84)], st, 'plate', 22, .92, cap=False)
    for k in range(6): v = math.tau*k/6+.3; craft.member(m, (x, y, z), (x, y+math.cos(v)*R*.84, z+math.sin(v)*R*.84), .022, .046, st, 'bar', arris=.005, col=.9)
    craft.turned(m, (x-wide*.72, y, z), (1, 0, 0), [(0, .012), (.01, .030), (.03, .034), (.045, .058), (wide*1.44-.045, .058), (wide*1.44-.03, .034), (wide*1.44-.01, .030), (wide*1.44, .012)], st, 'worn', 12)


def pulley(reach=.62, seed=0):
    """A wheel for a chain in a forked iron bracket on a stone corbel: at a wall or a pier at y = 0, out to -y; the chain falls from y = -reach-.2. Its zero is the wheel's middle."""
    m = Mesh(); R = .25; y = -reach; block(m, (0, -.16, -.62), (.44, .42, .24), arris=.05, seed=seed, skip='', jag=.008, col=.9); block(m, (0, -.24, -.38), (.52, .60, .20), arris=.05, seed=seed+1, skip='', jag=.008)
    for s in (-1, 1): craft.member(m, (s*.10, -.02, -.10), (s*.10, y-.10, .0), .028, .09, I, 'strap', arris=.006); craft.member(m, (s*.10, -.02, -.20), (s*.10, y+.06, -.03), .024, .05, I, 'strap', arris=.005); [craft.turned(m, (s*.115, yy, zz), (s, 0, 0), [(0, .022), (.014, .016), (.018, .004)], I, 'worn', 6) for yy, zz in ((-.10, -.10), (-.34, -.06), (y, .0))]
    craft.turned(m, (-.055, y, 0), (1, 0, 0), [(0, R*.90), (.004, R), (.024, R*1.02), (.040, R*.84), (.070, R*.84), (.086, R*1.02), (.106, R), (.110, R*.90)], B, 'plate', 22, np.array([.80, 1., .92]))
    for s in (-1, 1):
        for k in range(5): v = math.tau*k/5; craft.member(m, (s*.056, y, 0), (s*.056, y+math.cos(v)*R*.86, math.sin(v)*R*.86), .016, .05, B, 'bar', arris=.004, col=np.array([.9, 1., .9]))
        craft.turned(m, (s*.05, y, 0), (s, 0, 0), [(0, .075), (.02, .07), (.035, .045), (.06, .04), (.065, .01)], B, 'worn', 10)
    return m


def panrail(wide=1.5, seed=0, z=1.95, n=7):
    """A cook's rail: a flat iron on two scrolled irons, and from it, on hooks, pans, a skimmer, ladles and a colander of old copper, each beaten out of round."""
    m = Mesh(); g = rnd(seed, 661); y = -.13; cop = lambda: np.array([1.35, .86, .60])*g.uniform(.7, 1.1); craft.member(m, (-wide/2, y, z), (wide/2, y, z), .012, .04, I, 'strap', arris=.003)
    for s in (-1, 1): craft.bent(m, [(s*wide*.44, .01, z-.16), (s*wide*.44, -.05, z-.13), (s*wide*.44, -.10, z-.05), (s*wide*.44, y, z)], .03, .012, I, 'strap'); craft.turned(m, (s*wide/2, y, z), (s, 0, 0), [(0, .018), (.02, .032), (.05, .02), (.07, .004)], I, 'worn', 7)
    for i in range(n):
        x = -wide/2+(i+.5)*wide/n; k = ('pan', 'ladle', 'pot', 'pan', 'skimmer', 'pan', 'ladle', 'pot')[(i+seed) % 8]; yy = y-.03; craft.rope(m, [(x, y, z+.02), (x, yy, z), (x, yy, z-.06)], .006, I, tail=False) if False else rod(m, (x, yy, z+.02), (x, yy, z-.07), .006); c = cop(); L = g.uniform(.22, .34)
        if k == 'pot': r = g.uniform(.10, .13); rod(m, (x-r, yy-.02, z-.16), (x, yy, z-.06), .005); rod(m, (x+r, yy-.02, z-.16), (x, yy, z-.06), .005); craft.turned(m, (x, yy-.03, z-.16-r*1.5), (0, 0, 1), [(0, r*.75), (.02, r*.95), (r*.8, r*1.02), (r*1.4, r*.96), (r*1.5, r*1.06), (r*1.52, r*.9), (r*.3, r*.8)], B, 'plate', 14, c)
        else:
            r = {'pan': g.uniform(.105, .15), 'ladle': .055, 'skimmer': .075}[k]; craft.member(m, (x, yy, z-.05), (x, yy, z-.05-L), .020, .007, I if k == 'pan' else B, 'strap' if k == 'pan' else 'bar', arris=.002, col=1. if k == 'pan' else c); q = np.array([x, yy+.012, z-.05-L-r*.92]); deep = {'pan': .045, 'ladle': .05, 'skimmer': .012}[k]
            craft.turned(m, q, (0, -1, 0), [(0, .004), (.001, r*.86), (deep*.4, r*.97), (deep, r), (deep+.006, r*1.03), (deep+.007, r*.95), (deep*.45, r*.88), (.008, r*.80), (.007, .002)], B, 'plate', 16, c)
    return m


def colours(seed=0, r=.36, long=2.3, col=(.40, .09, .07)):
    """What hangs in every hall of the Legion: a bronze boss with a wreath and a beaded rim, two ceremonial pikes crossed behind it and pinned to the wall with straps, a swallow-tailed pennon at each head. All of it is one fitting, bolted on."""
    m = Mesh(); g = rnd(seed, 671)
    for s in (-1, 1):
        d = np.array([s*.60, 0, .80]); a, b = -d*long/2+[0, -.05-.02*(s > 0), 0], d*long/2+[0, -.05-.02*(s > 0), 0]; craft.turned(m, a, d, [(0, .008), (.06, .020), (.10, .019), (long-.30, .017), (long-.28, .028), (long-.24, .028), (long-.22, .018)], W, 'beam1', 8, .82); e = a+d*(long-.22); w_ = np.array([d[2], 0, -d[0]])
        for f in (-1, 1): [__import__('tower').facing(m, 'iwmetal', [e+w_*.012*q, e+d*.10+w_*.055*q, e+d*.34, e+[0, f*.010, 0]+d*.10], (0, f, 0), [(0, I.v('worn', .1)), (.1, I.v('worn', .9)), (.34, I.v('worn', .5)), (.1, I.v('worn', .5))], 1.2) for q in (-1, 1)]
        for t in (.30, .66): p = a+d*long*t; craft.member(m, p-w_*.05+[0, -.012, 0], p+w_*.05+[0, -.012, 0], .045, .012, I, 'strap', arris=.003)
        p = a+d*(long-.36); q = p+np.array([-s*.34, 0, -.10]); drape.curtain(m, p, q, .42, WV, col=col, folds=3., deep=.02, seed=seed+s, band=(.66, .52, .26), out=(0, -1, 0))
    craft.turned(m, (0, -.045, 0), (0, -1, 0), [(0, r*.98), (.02, r), (.035, r*.93), (.03, r*.86), (.045, r*.60), (.065, r*.40), (.060, r*.34), (.095, r*.22), (.115, r*.10), (.12, .004)], B, 'plate', 26, np.array([1.15, 1.0, .74]))
    for i in range(22): v = math.tau*i/22; craft.turned(m, (math.cos(v)*r*.965, -.075, math.sin(v)*r*.965), (0, -1, 0), [(0, .016), (.008, .015), (.016, .004)], B, 'worn', 6, 1.2)
    for i in range(18): v = math.tau*i/18+.1; q = np.array([math.cos(v), 0, math.sin(v)])*r*.73+[0, -.085, 0]; t = np.array([-math.sin(v), 0, math.cos(v)])*.075+np.array([math.cos(v), 0, math.sin(v)])*(.028 if i % 2 else -.028); o = np.cross(t, (0, 1, 0))*.30; __import__('tower').facing(m, 'iwmetal', [q-t, q+o, q+t, q-o], (0, -1, 0), [(0, B.v('worn', .5)), (.07, B.v('worn', .9)), (.14, B.v('worn', .5)), (.07, B.v('worn', .1))], np.array([1.1, 1.1, .8]))
    return m


def shipwheel(r=.46, seed=0):
    """The wheel off a wreck, hung on two iron dogs: eight turned spokes with their grips, a rim of three felloes bound in bronze, the boss with the ship's star on it."""
    m = Mesh(); y = -.10; rim = [(r*math.cos(v), y, r*math.sin(v)) for v in np.linspace(0, math.tau, 25)]
    for i in range(8): v = math.tau*i/8+.2; d = np.array([math.cos(v), 0, math.sin(v)]); craft.turned(m, np.array([0, y, 0])+d*.07, d, [(0, .020), (.06, .026), (.10, .016), (r*.50, .024), (r*.70, .016), (r-.10, .020), (r+.02, .018), (r+.05, .014), (r+.10, .024), (r+.17, .020), (r+.20, .006)], WH, 'beam1', 8, .82)
    for q, t, c, st, row in ((0, .05, .8, WH, 'beam0'), (.026, .018, np.array([1., 1., .8]), B, 'strap')): [craft.member(m, np.array(a)-[0, q, 0], np.array(b)-[0, q, 0], t if q == 0 else .010, .075 if q == 0 else .030, st, row, seed=i, col=c, up=craft.unit(np.array([(a[0]+b[0])/2, 0, (a[2]+b[2])/2])), arris=.008 if q == 0 else .002) for i, (a, b) in enumerate(zip(rim, rim[1:]))]
    craft.turned(m, (0, y+.05, 0), (0, -1, 0), [(0, .085), (.03, .10), (.08, .10), (.09, .07), (.105, .055), (.115, .004)], B, 'plate', 14, np.array([1.05, 1., .75])); [rod(m, (s*r*.55, .02, -r*.84), (s*r*.55, y-.06, -r*.80), .014) for s in (-1, 1)]; return m


def hungnet(seed=0, w=2.2, d=1.3, drop=.55):
    """A net slung from four hooks under a ceiling, its belly heavy with floats: z = 0 is the beams' underside."""
    from lite import netting
    m = Mesh(); g = rnd(seed, 641); H = [np.array([x*w/2, y*d/2+g.uniform(-.06, .06), -.05]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; P = netting.hammock(m, *H, netting.stock('iwnet'), sag=drop*.55, rope=F, seed=seed, two=True, load=[(g.uniform(.3, .7), g.uniform(.3, .7), .10) for _ in range(3)])
    for h in H: rod(m, h-[0, 0, .01], h+[0, 0, .12], .010); craft.bind(m, h, (0, 0, 1), .018, 3, F, .007)
    a, b = P.shape[:2]
    for _ in range(9): p = P[int(g.integers(a//4, 3*a//4+1)), int(g.integers(b//5, 4*b//5+1))]; craft.turned(m, p+[0, 0, .012], (g.uniform(-1, 1), g.uniform(-1, 1), .5), [(0, .02), (.02, .045), (.07, .045), (.09, .02)], W, 'edge', 7, g.uniform(.8, 1.2))
    return m


def boat(l, b, d, *a, **k):
    """`works.boat` with its bottom boards laid, so that no water shows in it: a floor a hand over the keel."""
    from lite import cover, works
    m = works.boat(l, b, d, *a, **k); cover.boards(m, (-l*.34, -b*.30), (1, 0), (0, 1), l*.68, b*.60, .345, W, wide=.19, thick=.03, col=.62, over=.0); X = np.linspace(-.47, .47, 13); w_ = lambda t: b*.44*(1-abs(2*t)**2.6)
    for p, q in zip(X, X[1:]): m.quad('iwearth', (p*l, -w_(p), .335), (q*l, -w_(q), .335), (q*l, w_(q), .335), (p*l, w_(p), .335), None, .30)          # and beside them the silt of the bilge, up to the planking
    return m


def shelf(wide=1.2, deep=.28, high=1.45, seed=0, boards=1):
    """A wall shelf as a joiner makes it: thick boards with a rolled lip on sawn scroll brackets, a rail at the back. Its tops are at `high` and every .42 over it, where `dress.shelf` has them."""
    m = Mesh(); g = rnd(seed, 691)
    for b in range(boards):
        z = high+.42*b; c = g.uniform(.78, .98); joinery.plank(m, (-wide/2, -deep/2-.01, z-.027), (wide/2, -deep/2-.01, z-.027), deep, .054, W, seed=seed+b, col=c); craft.member(m, (-wide/2-.012, -deep-.014, z-.030), (wide/2+.012, -deep-.014, z-.030), .030, .070, WH, 'beam1', seed=seed+b+3, col=c*.82, arris=.010); craft.member(m, (-wide/2, -.018, z-.115), (wide/2, -.018, z-.115), .034, .085, WH, 'beam0', seed=seed+b+5, col=c*.8); m.solid((0, -deep/2, z-.02), (wide, deep, .04))
        for s in np.linspace(-1, 1, 2 if wide < 1.5 else 3): joinery.bracket(m, (s*(wide/2-.15), -.02, z-.054), (0, -1, 0), WH, deep*.94, .33, thick=.078, kind='scroll', col=c*.86)
    return m


def chartboard(w=1.25, h=.85, seed=0):
    """A boarded panel in a moulded frame, screwed to the wall, with a keeper's charts pinned over one another on it, their corners curling, and red cord from wreck to wreck. Its zero is its middle."""
    from tower import facing
    m = Mesh(); g = rnd(seed, 697); n = 5
    for i in range(n): z = -h/2+(i+.5)*h/n; craft.member(m, (-w/2, -.025, z), (w/2, -.025, z), .03, h/n-.004, W, f'board{i % 4}', seed=i, col=g.uniform(.5, .7))
    for a, b in (((-w/2-.03, -h/2), (w/2+.03, -h/2)), ((-w/2-.03, h/2), (w/2+.03, h/2)), ((-w/2, -h/2), (-w/2, h/2)), ((w/2, -h/2), (w/2, h/2))): craft.member(m, (a[0], -.045, a[1]), (b[0], -.045, b[1]), .06, .07, WH, 'beam1', seed=int(a[0]*9), col=.72, up=(0, -1, 0))
    P_ = []
    for i, (x, z, ww, hh, t) in enumerate(((-.27, .05, .58, .46, .03), (.30, .13, .42, .34, -.06), (.24, -.22, .50, .30, .04), (-.38, -.27, .26, .22, -.1))):
        ww, hh = ww*w/1.25, hh*h/.85; c = np.array([.86, .76, .56])*g.uniform(.82, 1.02); k = 7; U, V = np.meshgrid(np.linspace(-.5, .5, k), np.linspace(-.5, .5, k)); X = x*w/1.25+(U*ww*math.cos(t)-V*hh*math.sin(t)); Z = z*h/.85+(U*ww*math.sin(t)+V*hh*math.cos(t)); Y = -.048-.006*i-.045*np.clip(U-V-.62, 0, 1)**1.3*2-.006*np.sin(5*U+i); G = np.stack((X, Y, Z), -1); m.grid('iwlime', G, np.stack((U*ww/2, V*hh/2), -1), np.repeat((c*(1-.25*(np.maximum(np.abs(U), np.abs(V)) > .45))[..., None]), 1, -1), True)
        on = lambda u, v, d=.003: np.array([x*w/1.25+u*ww*math.cos(t)-v*hh*math.sin(t), -.054-.006*i-d, z*h/.85+u*ww*math.sin(t)+v*hh*math.cos(t)]); q = [on(u, .18*math.sin(u*9+i)+.12*math.sin(u*23+i*2)) for u in np.linspace(-.42, .42, 15)]
        for a, b in zip(q, q[1:]): d = craft.unit(np.cross(b-a, (0, 1, 0)))*.0035; facing(m, 'iwearth', [a-d, b-d, b+d, a+d], (0, -1, 0), None, .5)
        for _ in range(7): p = on(g.uniform(-.4, .4), g.uniform(-.38, .38)); facing(m, 'iwearth', [p+[-.007, 0, 0], p+[0, 0, -.007], p+[.007, 0, 0], p+[0, 0, .007]], (0, -1, 0), None, np.array([2.2, .5, .4])*.6)
        for u, v in ((-.45, .45), (.45, .45)): p = on(u, v); craft.turned(m, p, (0, -1, 0), [(0, .004), (.008, .011), (.014, .003)], B, 'worn', 6)
        P_.append(on(g.uniform(-.3, .3), g.uniform(-.2, .2), .012))
    for a, b in zip(P_, P_[1:]): craft.rope(m, [a, (a+b)/2+[0, -.01, -.02], b], .003, F, col=np.array([1.2, .35, .25]), tail=False)
    return m


def pot(m, at, s=1.15):
    """An iron pot on its bail, hung from a crane's hook .55 over its foot."""
    q = np.asarray(at, float); craft.turned(m, q, (0, 0, 1), [(h*s, r*s) for h, r in ((0, .05), (.012, .11), (.07, .165), (.15, .18), (.23, .158), (.25, .172), (.262, .168), (.25, .145), (.10, .15))], I, 'plate', 16, .62); [rod(m, q+[k*.165*s, 0, .235*s], q+[0, 0, .46*s], .007) for k in (-1, 1)]; rod(m, q+[0, 0, .45*s], q+[0, 0, .62], .009)


def collar(m, at, w, d, tall=.09, t=.014):
    """An iron band round a squared post: four flat bars that meet at its corners."""
    x, y, z = at; [craft.member(m, (x-w/2-t, y+s*(d/2+t/2), z), (x+w/2+t, y+s*(d/2+t/2), z), t, tall, I, 'strap', arris=.002) for s in (-1, 1)]; [craft.member(m, (x+s*(w/2+t/2), y-d/2-t, z), (x+s*(w/2+t/2), y+d/2+t, z), t, tall, I, 'strap', arris=.002) for s in (-1, 1)]
